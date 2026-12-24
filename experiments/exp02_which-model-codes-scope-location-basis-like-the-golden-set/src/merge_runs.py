"""Estimate full-set scores during iteration: combine a base run with later runs on subsets (later runs override the base for their events).
  python3 src/merge_runs.py --out runs/_est_<name> runs/<base> runs/<round1> [runs/<round2> ...]
Writes <out>/raw.jsonl and config.json; score it with src/evaluate.py. An estimate only: events not re-run keep the base answer."""
import argparse, json, os, pathlib, shutil
EXP = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("runs", nargs="+"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else EXP / p
d = {}
for r in a.runs:
    for l in open(P(r) / "raw.jsonl"):
        j = json.loads(l)
        if not j.get("error"): d[j["key"]] = j
out = P(a.out); out.mkdir(parents=True, exist_ok=True)
with open(out / "raw.jsonl", "w") as f:
    for j in d.values(): f.write(json.dumps(j, ensure_ascii=False) + "\n")
json.dump({"merged_from": a.runs, "started": "2026-12-22 00:00:00"}, open(out / "config.json", "w"), indent=1); print(len(d), "events ->", out)
