"""Step 9: screen one row per B PR (with all its candidate A's) using the vLLM endpoint. Resumable; writes progress.json after every row.
  python3 04_screen_b_rows.py --run runs/run2_B-rows_2026-12-17 [--limit N] [--only 6754,7039] [--workers 16] [--tag test]"""
import argparse, json, os, re, sys, time, threading, urllib.request, collections, pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import lib_prs as L
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--limit", type=int); ap.add_argument("--only")
ap.add_argument("--workers", type=int, default=16); ap.add_argument("--tag", default="screen_v4"); ap.add_argument("--prompt", default="screen_system_prompt_v4.md"); ap.add_argument("--max-a", type=int, default=4); ap.add_argument("--dry", action="store_true"); ap.add_argument("--max-chars", type=int, default=300000)
ap.add_argument("--url", default="http://localhost:8000/v1/chat/completions"); a = ap.parse_args()
RUN = L.HERE / a.run; KEY = os.environ.get("OPENAI_API_KEY") or ("" if a.dry else sys.exit("set OPENAI_API_KEY"))
SYSTEM = (RUN / "prompts" / a.prompt).read_text()
rows = json.load(open(RUN / "input" / "b_rows.json"))
if a.only: keep = set(a.only.split(",")); rows = [r for r in rows if str(r["B"]) in keep]
if a.limit: rows = rows[:a.limit]
key = lambda r: f"{r['repo']}#B{r['B']}"

def build(r):
    bt, bb, bd = L.load(r["repo"], r["B"], r["B_title"], bool(r["B_in_population"]))
    Bc = L.counts(bd); As = r["As"][:a.max_a]; hot = {}; per_a = []
    for A in As:
        at, ab, ad = L.load(r["repo"], A["A"]); Aadd = L.added_set(ad); lines = []; files = set()
        for f, ls in L.files_of(bd).items():
            for l in ls:
                if L.minus(l) and l[1:].strip() in Aadd.get(f, ()):
                    hot.setdefault(f, set()).add(l[1:].strip()); lines.append(l[1:].strip()); files.add(f)
        per_a.append((A, at, ab, ad, list(dict.fromkeys(lines))[:40], files))
    bfocus, bdrop = L.relevant_diff(bd, hot)
    out = [f"REPO: {r['repo']}", f"PR B (later): #{r['B']}  merged {r['B_merged']}", f"TITLE B: {bt}", f"BODY B: {L.clean_body(bb)}",
           "FILES CHANGED BY B: " + ", ".join(f"{f} (+{p}/-{m})" for f, (p, m) in Bc.items()),
           "DIFF B (all relevant hunks; those that rewrite A's code come first; tests, docs, lock, generated and whitespace-only changes omitted" + (f"; omitted files: {len(bdrop)}" if bdrop else "") + "):\n" + bfocus, ""]
    for i, (A, at, ab, ad, lines, files) in enumerate(per_a, 1):
        akeep, aother = L.restrict(ad, set(L.files_of(bd))); adiff, adrop = L.relevant_diff(akeep)
        adiff += ("\n\nOTHER FILES CHANGED BY A (diff not shown, B did not touch them): " + ", ".join(f"{f} (+{p}/-{m})" for f, p, m in aother)) if aother else ""
        out += [f"CANDIDATE A{i}: #{A['A']}  merged {A['A_merged']}   (B rewrote {A['rewrite_lines']} lines that A added)", f"TITLE A{i}: {at}", f"BODY A{i}: {L.clean_body(ab)}",
                f"LINES A{i} ADDED THAT B REMOVED OR CHANGED:\n" + "\n".join(lines or ["(none)"]), f"DIFF A{i} (all relevant hunks in the files B also changed):\n{adiff}", ""]
    if len(r["As"]) > a.max_a: out.append(f"({len(r['As']) - a.max_a} more candidate A's omitted: weaker evidence)")
    return "\n".join(out)

def ask(user, mt=8000):
    req = urllib.request.Request(a.url, json.dumps({"model": "qwen4", "temperature": 0.2, "max_tokens": mt, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]}).encode(),
                                 {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=900)); return r["choices"][0]["message"].get("content") or "", r.get("usage", {})
def parse(t):
    m = re.search(r"\{.*\}", t, re.S); return json.loads(m.group(0), strict=False) if m else None
def work(r):
    try:
        u = build(r)
        if len(u) > a.max_chars: raise ValueError(f"prompt_too_long: {len(u)} chars (not cut; rerun later)")
        txt, us = ask(u); j = parse(txt) if txt else None
        if j is None: txt, us = ask(u, 20000); j = parse(txt) if txt else None
        if j is None: raise ValueError("no JSON: " + txt[:150])
        return {"key": key(r), "repo": r["repo"], "B": r["B"], "A_list": [x["A"] for x in r["As"]], "verdict": j.get("verdict"), "result": j, "tokens": us}
    except Exception as e: return {"key": key(r), "repo": r["repo"], "B": r["B"], "error": f"{type(e).__name__}: {e}"[:300]}

if a.dry:
    import statistics as st; n = [(key(r), len(build(r))) for r in rows]; ls = sorted(x[1] for x in n)
    print(f"rows {len(ls)}  chars median {st.median(ls):.0f}  p95 {ls[int(.95*len(ls))]}  max {ls[-1]}  over {a.max_chars}: {sum(x > a.max_chars for x in ls)}")
    json.dump(dict(n), open(RUN / "logs" / "dry_prompt_chars_screen.json", "w")); sys.exit()
outp = RUN / "screen" / f"{a.tag}.jsonl"; prog = RUN / "screen" / f"progress_{a.tag}.json"; outp.parent.mkdir(exist_ok=True)
latest = {}
if outp.exists():
    for l in open(outp): j = json.loads(l); latest[j["key"]] = j
want = {key(r) for r in rows}; latest = {k: v for k, v in latest.items() if k in want}
todo = [r for r in rows if key(r) not in latest or latest[key(r)].get("error")]
total = len(rows); t0 = time.time(); n_new = 0; lock = threading.Lock()
tally = lambda: collections.Counter("error" if j.get("error") else j["verdict"] for j in latest.values())
def progress(state):
    fin = sum(1 for j in latest.values() if not j.get("error")); el = time.time() - t0; rate = n_new / el if n_new and el else 0
    json.dump({"state": state, "total": total, "finished": fin, "remaining": total - fin, "verdicts": dict(tally()), "pairs_per_min": round(rate * 60, 2),
               "eta_min": round((total - fin) / rate / 60, 1) if rate else None, "elapsed_min": round(el / 60, 1), "updated": time.strftime("%H:%M:%S"), "output": str(outp)}, open(prog, "w"), indent=1)
progress("running")
with open(outp, "a") as f, ThreadPoolExecutor(a.workers) as ex:
    for fut in as_completed([ex.submit(work, r) for r in todo]):
        j = fut.result()
        with lock:
            f.write(json.dumps(j, ensure_ascii=False) + "\n"); f.flush(); n_new += 1; latest[j["key"]] = j; progress("running")
            fin = sum(1 for x in latest.values() if not x.get("error")); fr = fin / max(1, total); el = time.time() - t0; eta = (total - fin) / (n_new / el) / 60 if el else 0
            print(f"\r[{'#' * int(30 * fr)}{'.' * (30 - int(30 * fr))}] {fin}/{total} ({fr:.0%})  ETA {eta:.0f} min  {dict(tally())}   ", end="", file=sys.stderr, flush=True)
progress("finished"); print(file=sys.stderr)
