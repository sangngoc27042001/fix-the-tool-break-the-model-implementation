"""Progress of a run: answered cases, errors, tokens and money per model. Read-only; safe while run_models.py is running.
  python3 src/progress.py --run runs/<run_name> [--scope subset|full] [--watch 10]"""
import argparse, json, os, pathlib, time
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--scope", choices=["subset", "full"])
ap.add_argument("--watch", type=float, help="refresh every N seconds (Ctrl-C to stop)"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run

def show():
    scope = a.scope or ("subset" if (RUN / "subset.json").exists() else "full")
    cases = [n for n, _ in C.cases()]
    if scope == "subset": keep = {x["case"] for x in json.load(open(RUN / "subset.json"))["cases"]}; cases = [c for c in cases if c in keep]
    cfg = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else {}
    grp = (cfg.get("setting") or {}).get("group", "llm"); allm = json.load(open(C.EXP / "src" / "models.json"))
    models = list(dict.fromkeys((cfg.get("models") or []) + allm.get(grp, {}).get("models", [])))   # run's models plus any newly added to its group
    log = RUN / "run.log"; age = time.time() - log.stat().st_mtime if log.exists() else None
    print(f"{time.strftime('%H:%M:%S')}  run {RUN.name}  group {grp}  scope {scope} ({len(cases)} cases)" + (f"  log updated {age:.0f}s ago" if age is not None else ""))
    print(f"{'model':34s} {'done':>9s} {'yes':>4s} {'no':>4s} {'err':>4s} {'in tok':>11s} {'out tok':>10s} {'cost $':>8s} {'$/case':>8s}")
    tot = 0.0
    for m in models:
        f = RUN / "raw" / f"{C.slug(m)}.jsonl"; recs = {}; att = []
        if f.exists():
            for l in open(f): j = json.loads(l); recs[j["case"]] = j; att.append(j)   # labels: last per case; money: every attempt
        R = [recs[c] for c in cases if c in recs]; ok = [r for r in R if r.get("label")]
        cost = sum(r.get("cost_usd") or 0 for r in att); tot += cost; paid = sum(1 for r in att if r.get("prompt_tokens"))
        bar = "#" * int(10 * len(ok) / max(1, len(cases)))
        print(f"{m:34s} {len(ok):4d}/{len(cases):<4d} {sum(r['label'] == 'yes' for r in ok):4d} {sum(r['label'] == 'no' for r in ok):4d} {sum(bool(r.get('error')) for r in R):4d} "
              f"{sum(r.get('prompt_tokens') or 0 for r in att):11,d} {sum(r.get('completion_tokens') or 0 for r in att):10,d} {cost:8.3f} {cost / max(1, paid):8.4f}  {bar}")
    print(f"{'total spent':>80s} ${tot:.3f}")
    errs = []
    for m in models:
        f = RUN / "raw" / f"{C.slug(m)}.jsonl"
        if f.exists():
            last = {}
            for l in open(f): j = json.loads(l); last[j["case"]] = j
            errs += [(m, j) for j in last.values() if j.get("error")]   # only cases still failing
    for m, e in errs[-3:]: print(f"  last error  {m}: {e['case'][:40]}  {e['error'][:90]}")

if a.watch:
    try:
        while True: os.system("clear"); show(); time.sleep(a.watch)
    except KeyboardInterrupt: pass
else: show()
