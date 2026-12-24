"""Step 10: coding pass for screened rows with verdict yes/maybe: give the model the enclosing code at G- and G+ and ask for scope/location/basis with quoted conditions.
  python3 05_code_scope.py --run runs/run2_B-rows_2026-12-17 [--verdicts yes,maybe] [--limit N] [--only 6754] [--workers 16]"""
import argparse, json, os, re, sys, time, threading, subprocess, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import lib_prs as L
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--verdicts", default="yes,maybe"); ap.add_argument("--limit", type=int)
ap.add_argument("--only"); ap.add_argument("--dry", action="store_true"); ap.add_argument("--max-chars", type=int, default=300000); ap.add_argument("--prompt", default="coding_system_prompt_v2.md"); ap.add_argument("--workers", type=int, default=16); ap.add_argument("--tag", default="v2"); ap.add_argument("--src-tag", default="screen_v3")
ap.add_argument("--url", default="http://localhost:8000/v1/chat/completions"); a = ap.parse_args()
RUN = L.HERE / a.run; KEY = os.environ.get("OPENAI_API_KEY") or ("" if a.dry else sys.exit("set OPENAI_API_KEY"))
SYSTEM = (RUN / "prompts" / a.prompt).read_text()
brows = {(r["repo"], r["B"]): r for r in json.load(open(RUN / "input" / "b_rows.json"))}
scr = {}
for l in open(RUN / "screen" / f"{a.src_tag}.jsonl"):
    j = json.loads(l)
    if not j.get("error"): scr[j["key"]] = j
sel = [j for j in scr.values() if j["verdict"] in a.verdicts.split(",") and j["result"].get("best_A")]
if a.only: sel = [j for j in sel if str(j["B"]) in a.only.split(",")]
if a.limit: sel = sel[:a.limit]
FUNC = re.compile(r"^\s*(export\s+)?(async\s+)?(function|def|func|fn|class|public|private|protected|static|const\s+\w+\s*=\s*(async\s*)?\(|impl|interface)\b|^\s*(async\s+)?\w+\s*\([^)]*\)\s*(:\s*[\w<>\[\]|, ]+)?\s*\{\s*$")
def show(repo, sha, f, centers, width=45):
    """code around the given line numbers at commit sha:f: from the enclosing function start to the enclosing function end (no character cut)"""
    t = subprocess.run(["git", "-C", str(L.gitdir(repo)), "show", f"{sha}:{f}"], capture_output=True, text=True, errors="replace")
    if t.returncode: return "(file not present)"
    ls = t.stdout.split("\n"); out = []; ind = lambda s: len(s) - len(s.lstrip())
    spans = []
    for c in sorted(set(centers)):
        lo = max(0, c - width); hi = min(len(ls), c + width); start = None
        for k in range(min(c, len(ls) - 1), max(-1, c - 400), -1):
            if FUNC.match(ls[k]): lo = min(lo, k); start = k; break
        if start is not None:
            for k in range(c + 1, min(len(ls), c + 800)):
                if ls[k].strip() and ind(ls[k]) <= ind(ls[start]) and FUNC.match(ls[k]): hi = max(hi, k); break
            else: hi = max(hi, min(len(ls), c + 300))
        if spans and lo <= spans[-1][1]: spans[-1][1] = max(spans[-1][1], hi)
        else: spans.append([lo, hi])
    for lo, hi in spans: out.append("\n".join(f"{i+1}: {ls[i]}" for i in range(lo, hi)))
    return "\n...\n".join(out)
def hot_ranges(diff, hot):
    """old/new line numbers of hunks that remove a hot line"""
    res = {}
    for f, ls in L.files_of(diff).items():
        _, hs = L.hunks(ls)
        for h in hs:
            m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", h)
            if m and any(L.minus(x) and x[1:].strip() in hot.get(f, ()) for x in h.split("\n")):
                res.setdefault(f, []).append((int(m.group(1)), int(m.group(2))))
    return res
def build(j):
    r = brows[(j["repo"], j["B"])]; best = j["result"]["best_A"]; A = next((x for x in r["As"] if x["A"] == best), r["As"][0])
    bt, bb, bd = L.load(r["repo"], r["B"], r["B_title"], bool(r["B_in_population"])); at, ab, ad = L.load(r["repo"], A["A"])
    Aadd = L.added_set(ad); hot = {}
    for f, ls in L.files_of(bd).items():
        for l in ls:
            if L.minus(l) and l[1:].strip() in Aadd.get(f, ()): hot.setdefault(f, set()).add(l[1:].strip())
    sha = L.commit_of(r["repo"], r["B"])
    if not sha: raise ValueError("no merge commit found for B")
    rng = hot_ranges(bd, hot); parts = []
    for f in list(rng):
        parts.append(f"FILE {f}\nCODE BEFORE B (G−):\n{show(r['repo'], sha + '^1', f, [o for o, _ in rng[f]])}\nCODE AFTER B (G+):\n{show(r['repo'], sha, f, [n for _, n in rng[f]])}")
    bfocus, _ = L.relevant_diff(bd, hot)
    return f"PR B: #{r['B']}  {bt}\nBODY B: {L.clean_body(bb)}\nPR A (the repair B generalizes): #{A['A']}  {at}\nBODY A: {L.clean_body(ab)}\nSCREEN SAID: {j['result'].get('reason','')}\n\n" + "\n\n".join(parts) + f"\n\nDIFF B (all relevant hunks):\n{bfocus}"
def ask(u, mt=8000):
    req = urllib.request.Request(a.url, json.dumps({"model": "qwen4", "temperature": 0.2, "max_tokens": mt, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": u}]}).encode(), {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=900)); return r["choices"][0]["message"].get("content") or ""
def derive(co):
    """scope_change is computed from the model's member checks, never chosen by the model."""
    om = co.get("old_members") or []; st = [str(x.get("status")) for x in om if isinstance(x, dict)]
    entered = bool(co.get("new_members")); lost = "lost" in st
    if not co.get("old_members_known", True) or not om or "unclear" in st: return "unknown"
    return "bidirectional" if lost and entered else "contracted" if lost else "expanded" if entered else "preserved"
def work(j):
    try:
        u = build(j)
        if len(u) > a.max_chars: raise ValueError(f"prompt_too_long: {len(u)} chars (not cut; rerun later)")
        t = ask(u); m = re.search(r"\{.*\}", t, re.S)
        if not m: t = ask(u, 20000); m = re.search(r"\{.*\}", t, re.S)
        if not m: raise ValueError("no JSON")
        return {"key": j["key"], "repo": j["repo"], "B": j["B"], "screen_verdict": j["verdict"], "best_A": j["result"]["best_A"], "coding": (lambda co: {**co, "scope_change": derive(co)})(json.loads(m.group(0), strict=False))}
    except Exception as e: return {"key": j["key"], "repo": j["repo"], "B": j["B"], "error": f"{type(e).__name__}: {e}"[:300]}
if a.dry:
    import statistics as st; n = {}
    for j in sel:
        try: n[j["key"]] = len(build(j))
        except Exception as e: n[j["key"]] = str(e)[:60]
    ls = sorted(v for v in n.values() if isinstance(v, int)); print(f"rows {len(n)}  built {len(ls)}  chars median {st.median(ls):.0f}  p95 {ls[int(.95*len(ls))]}  max {ls[-1]}  over {a.max_chars}: {sum(x > a.max_chars for x in ls)}")
    print({e: sum(1 for v in n.values() if v == e) for e in {v for v in n.values() if isinstance(v, str)}}); sys.exit()
outp = RUN / "coding" / f"{a.tag}.jsonl"; prog = RUN / "coding" / f"progress_{a.tag}.json"; outp.parent.mkdir(exist_ok=True)
latest = {}
if outp.exists():
    for l in open(outp): x = json.loads(l); latest[x["key"]] = x
want = {j["key"] for j in sel}; latest = {k: v for k, v in latest.items() if k in want}
todo = [j for j in sel if j["key"] not in latest or latest[j["key"]].get("error")]
total = len(sel); t0 = time.time(); n_new = 0; lock = threading.Lock()
tally = lambda: collections.Counter("error" if x.get("error") else x["coding"].get("scope_change") for x in latest.values())
def progress(state):
    fin = sum(1 for x in latest.values() if not x.get("error")); el = time.time() - t0; rate = n_new / el if n_new and el else 0
    json.dump({"state": state, "total": total, "finished": fin, "remaining": total - fin, "verdicts": dict(tally()), "pairs_per_min": round(rate * 60, 2), "eta_min": round((total - fin) / rate / 60, 1) if rate else None,
               "elapsed_min": round(el / 60, 1), "updated": time.strftime("%H:%M:%S"), "output": str(outp)}, open(prog, "w"), indent=1)
progress("running")
with open(outp, "a") as f, ThreadPoolExecutor(a.workers) as ex:
    for fut in as_completed([ex.submit(work, j) for j in todo]):
        x = fut.result()
        with lock:
            f.write(json.dumps(x, ensure_ascii=False) + "\n"); f.flush(); n_new += 1; latest[x["key"]] = x; progress("running")
            fin = sum(1 for y in latest.values() if not y.get("error")); fr = fin / max(1, total)
            print(f"\r[{'#' * int(30 * fr)}{'.' * (30 - int(30 * fr))}] {fin}/{total} ({fr:.0%})  {dict(tally())}   ", end="", file=sys.stderr, flush=True)
progress("finished"); print(file=sys.stderr)
