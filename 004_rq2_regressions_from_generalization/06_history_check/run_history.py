"""2a, confirmation by the GitHub record: for each regressing PR (final labels), does a later change C found by the stored
90-day signals (data/candidates.csv, crawl cutoff 2026-12-09) record the same broken behaviour as a regression found by testing?
Blind to the Step 2 labels: the agent sees only B/A (Step 2 input, part 1), the regressions (revealing tests) and C (Step 2 input, part 2).
  RQ2_MODEL='openrouter/deepseek/deepseek-v4.1-flash-1214#max' python3 06_history_check/run_history.py --run history_check [--workers 6]
Writes runs/<run>/<case>/history.json (+ case.md, logs). Resumable."""
import argparse, collections, concurrent.futures as cf, csv, json, pathlib, re, shutil, sys, time
HERE = pathlib.Path(__file__).resolve().parent; RQ2 = HERE.parent; sys.path.insert(0, str(RQ2 / "05_reproduce"))
import pipeline as P, review as RV        # RV.agent installs the per-case isolated sandbox into P
P.H = HERE                                  # runs/ and logs go to 06_history_check/runs
INPUTS = {}
for sub in ("pilot", "full", "young"):
    for p in (RQ2 / "02_classify" / sub / "work").glob("*/input.md"): INPUTS.setdefault(p.parent.name, p)

def load():
    F = [r for r in csv.DictReader(open(RQ2 / "05_reproduce/review228_final_pairs.csv")) if r["final_regression"] == "1"]
    regs = collections.defaultdict(lambda: collections.defaultdict(list)); extra = collections.Counter()
    for r in F:
        g = r["group"]
        if not g: extra[r["key"]] += 1; g = f"X{extra[r['key']]}"   # ungrouped revealing test = its own regression
        regs[r["key"]][g].append(r)
    cands = collections.defaultdict(list)
    for c in csv.DictReader(open(RQ2 / "data/candidates.csv")):
        if c["key"] in regs and int(c["days"]) <= 90: cands[c["key"]].append(c)
    return regs, cands

def pid(c): return f"{c['repo'].replace('/', '__')}__B{c['B']}__{c['C'].replace('#', '').replace(':', '_')}"
def strip_clone(s): return re.sub(r"^CLONE \(bare git repository, read-only\):.*\n", "", s, flags=re.M)

def build(d, key, regs, cands):
    d.mkdir(parents=True, exist_ok=True); part1 = None; cs = []
    for c in cands:
        txt = INPUTS[pid(c)].read_text(); i = txt.find("# Part 2. C (the later change)")
        part1 = part1 or strip_clone(txt[:i]).replace("# Candidate pair\n", "", 1); fn = f"C_{c['C'].replace('#', '').replace(':', '_')}.md"
        (d / fn).write_text(f"# C = {c['C']} (signals: {c['signals']}; {c['days']} days after B's merge)\n\n" + strip_clone(txt[i:])); cs.append((c["C"], fn))
    L = [f"# {key}\n", part1.replace("# Part 1. ", "# "), "\n# Regressions found by testing\n"]
    for g, rows in regs.items():
        L.append(f"## {g}\n\n**What users lose:** {rows[0]['what_users_lose'] or '(not stated)'}\n")
        for r in rows:
            L.append(f"- **Test:** {r['test']}\n  - Input: {r['input']}\n  - G− (before B): {r['Gminus']}\n  - G+ (after B): {r['Gplus']}")
        L.append("")
    L += ["# Later changes C", ""] + [f"- {c} → `{fn}`" for c, fn in cs]
    L += ["", "# Pairs to judge (one entry each in history.json)", ""] + [f"- ({g}, {c})" for g in regs for c, _ in cs]
    (d / "case.md").write_text("\n".join(L) + "\n"); return len(regs) * len(cs)

def run_case(a, key, regs, cands):
    case = key.replace("/", "__").replace("#", "__"); out = HERE / "runs" / a.run / case
    if (out / "status.json").exists(): return
    d = P.W / "pipeline" / a.run / case; t0 = time.time(); n = build(d, key, regs[key], cands[key])
    P.log(a.run, case=case, event="history_start", pairs=n)
    r = P.run_with_resume(a.run, case, d, TASK, "history.json", "verify", a.max_resumes, a.timeout, "history")
    hv = json.loads((d / "history.json").read_text()) if r["final"] else {}
    P.log(a.run, case=case, event="history_done", verdicts=",".join(c.get("verdict", "?") for c in hv.get("candidates", [])), **r)
    out.mkdir(parents=True, exist_ok=True)
    for f in ["history.json", "case.md"] + [p.name for p in d.glob("history_[0-9].jsonl")]:
        if (d / f).exists(): shutil.copy(d / f, out / f)
    (out / "status.json").write_text(json.dumps({"done": True, "key": key, "pairs": n, "history": r, "minutes": round((time.time() - t0) / 60, 1)}, indent=1))
    shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-resumes", type=int, default=2); ap.add_argument("--timeout", type=int, default=1800); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--build-only", action="store_true"); a = ap.parse_args()
    regs, cands = load(); keys = sorted(cands)[: a.limit or None]
    print(f"regressing PRs {len(regs)}; with signals {len(cands)}; regressions there {sum(len(regs[k]) for k in cands)}; "
          f"pairs {sum(len(regs[k]) * len(cands[k]) for k in cands)}")
    if a.build_only:
        d = HERE / "preview" / keys[0].replace("/", "__").replace("#", "__"); print(build(d, keys[0], regs[keys[0]], cands[keys[0]]), d); sys.exit()
    (HERE / "runs" / a.run).mkdir(parents=True, exist_ok=True); TASK = (HERE / "agent_task_history.md").read_text()
    json.dump({"model": P.MODEL, "args": vars(a), "task_sha": __import__("hashlib").sha256(TASK.encode()).hexdigest()[:12],
               "started": time.strftime("%Y-%m-%d %H:%M:%S")}, open(HERE / "runs" / a.run / "config.json", "w"), indent=1)
    P.log(a.run, event="run_start", cases=len(keys), workers=a.workers)
    def safe(k):
        try: run_case(a, k, regs, cands)
        except Exception as e:
            c = k.replace("/", "__").replace("#", "__"); P.log(a.run, case=c, event="case_error", error=f"{type(e).__name__}: {e}"[:300])
            o = HERE / "runs" / a.run / c; o.mkdir(parents=True, exist_ok=True); (o / "status.json").write_text(json.dumps({"done": True, "key": k, "stage": "case_error"}))
            shutil.rmtree(P.W / "pipeline" / a.run / c, ignore_errors=True)
    with cf.ThreadPoolExecutor(a.workers) as ex: list(ex.map(safe, keys))
    P.log(a.run, event="run_end")
