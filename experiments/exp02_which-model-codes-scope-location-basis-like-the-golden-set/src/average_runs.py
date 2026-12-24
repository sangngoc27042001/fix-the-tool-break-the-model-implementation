"""Average several runs of the same setup: for each event and label, the mean probability over the runs that answered it.
  python3 src/average_runs.py --out runs/<avg_name> runs/<run1> runs/<run2> [runs/<run3> ...]
Writes <out>/raw.jsonl (key, p, n_runs, sd per label) and config.json; score with src/evaluate.py."""
import argparse, json, os, pathlib, statistics
EXP = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("runs", nargs="+"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else EXP / p
runs = []
for r in a.runs:
    d = {}
    for l in open(P(r) / "raw.jsonl"):
        j = json.loads(l)
        if not j.get("error"): d[j["key"]] = j["p"]
    runs.append(d)
out = P(a.out); out.mkdir(parents=True, exist_ok=True)
with open(out / "raw.jsonl", "w") as f:
    for k in sorted(set().union(*runs)):
        ps = [d[k] for d in runs if k in d]
        avg = {q: statistics.mean(p[q] for p in ps) for q in ps[0]}
        sd = {q: (statistics.pstdev([p[q] for p in ps]) if len(ps) > 1 else 0.0) for q in ps[0]}
        f.write(json.dumps({"key": k, "p": avg, "sd": sd, "n_runs": len(ps)}) + "\n")
json.dump({"averaged_runs": a.runs, "started": "2026-12-22 00:00:00"}, open(out / "config.json", "w"), indent=1)
print(f"{len(set().union(*runs))} events, {len(runs)} runs -> {out}")
