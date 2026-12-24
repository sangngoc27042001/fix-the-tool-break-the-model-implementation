"""Progress of a chat or Gemini run: events answered, failing, real cost so far, speed and time left.
  python3 src/progress.py runs/<run> [--keys-file <file>] [--watch [SECONDS]]
--keys-file: the list of events the run was started on (default: the 267 golden events). --watch refreshes every SECONDS (default 20); Ctrl+C to stop."""
import argparse, csv, json, os, pathlib, time
EXP = pathlib.Path(__file__).resolve().parent.parent; H = EXP.parent.parent / "002_generalization_candidates"
ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--keys-file"); ap.add_argument("--watch", nargs="?", const=20, type=int); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else EXP / a.run
if a.keys_file: keys = [l.strip() for l in open(a.keys_file) if l.strip()]
else: keys = [r["key"] for r in csv.DictReader(open(H / "golden_step3/golden_step3_sample.csv"))]
def show():
    L = [json.loads(l) for l in open(RUN / "raw.jsonl")] if (RUN / "raw.jsonl").exists() else []
    last = {}
    for j in L: last[j["key"]] = j
    ok = sum(1 for k in keys if k in last and not last[k].get("error")); bad = sum(1 for k in keys if k in last and last[k].get("error"))
    cost = sum(j.get("cost_usd") or 0 for j in L); start = json.load(open(RUN / "config.json"))["started"] if (RUN / "config.json").exists() else None
    el = (time.time() - time.mktime(time.strptime(start, "%Y-%m-%d %H:%M:%S"))) / 60 if start else 0
    rate = len(L) / el if el > 0 else 0; left = len(keys) - ok
    eta = f"{left / rate:.0f} min" if rate and left else "-"
    bar = "#" * int(30 * ok / max(len(keys), 1)); print(f"\r[{bar:<30}] {ok}/{len(keys)} ok, {bad} failing (will retry) | attempts {len(L)} | ${cost:.3f} | {el:.0f} min elapsed, {rate:.1f}/min | ~{eta} left   ", end="", flush=True)
    return ok + bad >= len(keys) and bad == 0
if a.watch:
    try:
        while not show(): time.sleep(a.watch)
        print("\ndone")
    except KeyboardInterrupt: print()
else: show(); print()
