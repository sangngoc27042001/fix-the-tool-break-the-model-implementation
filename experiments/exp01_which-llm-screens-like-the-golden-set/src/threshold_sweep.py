"""How each model scores when `yes` means yes_score > t, for several cut-offs t (same weighting and reference as evaluate.py).
  python3 src/threshold_sweep.py --run runs/<run> [--ref opus|human] [--scope subset|full] [--t 50,70,80,90,95]
Writes results/thresholds_<scope>_<ref>.csv and prints F1 / precision / recall per cut-off plus the best cut-off by F1."""
import argparse, csv, json, os, pathlib
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--ref", default="opus", choices=["opus", "human"])
ap.add_argument("--scope", choices=["subset", "full"]); ap.add_argument("--t", default="50,70,80,90,95"); ap.add_argument("--view", help="only the models of this view in models.json"); a = ap.parse_args()
VIEW = C.view_models(a.view); TAG = f"_{a.view}" if a.view else ""
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run
ref, desc = C.reference(a.ref); scope = a.scope or ("subset" if (RUN / "subset.json").exists() else "full"); wt = {}
if scope == "subset": wt = {x["case"]: x["weight"] for x in json.load(open(RUN / "subset.json"))["cases"]}; ref = {c: l for c, l in ref.items() if c in wt}
T = [float(x) for x in a.t.split(",")]; div = lambda x, y: x / y if y else float("nan"); rows = []
for f in sorted((RUN / "raw").glob("*.jsonl")):
    last = {}
    for l in open(f): j = json.loads(l); last[j["case"]] = j
    model = next(iter(last.values()))["model"]
    if VIEW is not None and model not in VIEW: continue
    for t in T:
        tp = fp = fn = tn = 0.0
        for c, g in ref.items():
            y = (last.get(c) or {}).get("yes_score")
            if y is None: continue
            w = wt.get(c, 1.0); p = y > t; g = g == "yes"
            tp += w * (p and g); fp += w * (p and not g); fn += w * (not p and g); tn += w * (not p and not g)
        pr, rc = div(tp, tp + fp), div(tp, tp + fn); f1 = div(2 * pr * rc, pr + rc) if pr == pr else float("nan")
        rows.append(dict(model=model, t=t, f1=round(f1, 3), precision=round(pr, 3), recall=round(rc, 3), specificity=round(div(tn, tn + fp), 3)))
(RUN / "results").mkdir(exist_ok=True)
with open(RUN / "results" / f"thresholds_{scope}_{a.ref}{TAG}.csv", "w", newline="") as fh: w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"Compared against: {desc}; scope {scope}. Cells: F1 / precision / recall when yes = yes_score > t.")
print(f"{'model':34s}" + "".join(f"  t>{t:<5g}         " for t in T) + "  best")
for m in dict.fromkeys(r["model"] for r in rows):
    R = [r for r in rows if r["model"] == m]; best = max(R, key=lambda r: r["f1"] if r["f1"] == r["f1"] else -1)
    print(f"{m:34s}" + "".join(f"  {r['f1']:.2f}/{r['precision']:.2f}/{r['recall']:.2f}  " for r in R) + f"  t>{best['t']:g} F1 {best['f1']:.2f}")
