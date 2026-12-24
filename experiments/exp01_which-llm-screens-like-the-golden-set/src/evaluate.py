"""Score each model's Step 1 labels against the golden set, with tokens and money spent.
  python3 src/evaluate.py --run runs/<run_name> [--ref opus|human] [--scope subset|full]
--scope subset : only the cases in subset.json, weighted back to the full golden set (default when subset.json exists)
--scope full   : all 368 cases, unweighted (cases a model has not answered count as unanswered)
--ref opus  : Claude Opus draft labels for all 368 cases (NOT human-verified; default until Sang's review is done)
--ref human : Sang's labels, only rows with human_verified=1
Positive class = yes (B is a generalization PR). Metrics use the cases where the model gave a label;
`coverage` says how many that is, and `acc_strict` counts a missing label as wrong.
Writes results/metrics_<scope>_<ref>.csv / .md and results/predictions_<scope>_<ref>.csv."""
import argparse, csv, json, os, pathlib
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--ref", default="opus", choices=["opus", "human"])
ap.add_argument("--scope", choices=["subset", "full"]); ap.add_argument("--view", help="only the models of this view in models.json (e.g. small_cheap)"); a = ap.parse_args()
VIEW = C.view_models(a.view); TAG = f"_{a.view}" if a.view else ""
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run; RES = RUN / "results"; RES.mkdir(exist_ok=True)
ref, ref_desc = C.reference(a.ref)
wt, sub = {}, None
SCOPE = a.scope or ("subset" if (RUN / "subset.json").exists() else "full")
if SCOPE == "subset":   # stratified subset: score only its cases, weighted back to the full golden set
    sub = json.load(open(RUN / "subset.json")); wt = {x["case"]: x["weight"] for x in sub["cases"]}; ref = {c: l for c, l in ref.items() if c in wt}
if not ref: raise SystemExit(f"no reference labels for --ref {a.ref}")
div = lambda x, y: x / y if y else float("nan")

def kappa(tp, fp, fn, tn):
    n = tp + fp + fn + tn; po = div(tp + tn, n)
    pe = div((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn), n * n); return div(po - pe, 1 - pe)

rows, preds = [], {}
for f in sorted((RUN / "raw").glob("*.jsonl")):
    recs, attempts = {}, []
    for l in open(f): j = json.loads(l); recs[j["case"]] = j; attempts.append(j)   # labels: last record per case wins; money and tokens: every attempt
    model = next(iter(recs.values()))["model"]; tp = fp = fn = tn = 0.0; miss = n_ans = 0
    if VIEW is not None and model not in VIEW: continue
    for case, gold in ref.items():
        p = (recs.get(case) or {}).get("label"); preds.setdefault(case, {})[model] = p or ""
        if p not in ("yes", "no"): miss += 1; continue
        w = wt.get(case, 1.0); n_ans += 1
        tp += w * (p == "yes" and gold == "yes"); fp += w * (p == "yes" and gold == "no"); fn += w * (p == "no" and gold == "yes"); tn += w * (p == "no" and gold == "no")
    n = tp + fp + fn + tn; prec = div(tp, tp + fp); rec = div(tp, tp + fn); W = sum(wt.get(c, 1.0) for c in ref)
    allr = attempts; errs = [r for r in recs.values() if r.get("error")]
    rows.append(dict(model=model, n_ref=len(ref), answered=n_ans, coverage=round(div(n_ans, len(ref)), 3),
        accuracy=round(div(tp + tn, n), 3), precision=round(prec, 3), recall=round(rec, 3), f1=round(div(2 * prec * rec, prec + rec), 3), specificity=round(div(tn, tn + fp), 3),
        kappa=round(kappa(tp, fp, fn, tn), 3), acc_strict=round(div(tp + tn, W), 3), tp=round(tp, 1), fp=round(fp, 1), fn=round(fn, 1), tn=round(tn, 1),
        errors=len(errs), too_long=sum("prompt_too_long" in (r.get("error") or "") for r in errs),
        prompt_tokens=sum(r.get("prompt_tokens") or 0 for r in allr), completion_tokens=sum(r.get("completion_tokens") or 0 for r in allr),
        reasoning_tokens=sum(r.get("reasoning_tokens") or 0 for r in allr),
        cost_usd=round(sum(r.get("cost_usd") or 0 for r in allr), 4),
        cost_per_case_usd=round(div(sum(r.get("cost_usd") or 0 for r in allr), max(1, sum(1 for r in allr if r.get("prompt_tokens")))), 5),
        cost_estimated_cases=sum(r.get("cost_source") == "estimated_from_list_price" for r in allr),
        mean_latency_s=round(div(sum(r.get("latency_s") or 0 for r in allr), len(allr)), 1), attempts=len(allr)))
rows.sort(key=lambda r: (-(r["f1"] if r["f1"] == r["f1"] else -1), r["cost_usd"]))
cols = list(rows[0]) if rows else []
with open(RES / f"metrics_{SCOPE}_{a.ref}{TAG}.csv", "w", newline="") as f: w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
models = [r["model"] for r in rows]
with open(RES / f"predictions_{SCOPE}_{a.ref}{TAG}.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["case", "reference"] + models)
    for case, gold in ref.items(): w.writerow([case, gold] + [preds.get(case, {}).get(m, "") for m in models])
pos = sum(v == "yes" for v in ref.values())
subnote = (f"**Subset:** {len(ref)} of 368 cases, stratified on the Opus draft label (all {sub['strata']['yes']['sampled']} yes, {sub['strata']['no']['sampled']} random no, seed {sub['seed']}). "
           f"All metrics are weighted back to the full golden set (no-cases weight {sub['weights']['no']:.3f}); tp/fp/fn/tn are weighted counts. "
           "Recall rests on about 28 positives and the false-positive rate on 72 negatives, so treat differences of a few points as noise.") if sub else ""
md = [f"# exp01 results ({SCOPE}{', view ' + a.view if a.view else ''}): Step 1 screening vs the golden set", "",
      f"**Compared against:** {ref_desc}. Reference cases: {len(ref)} ({pos} yes, {len(ref) - pos} no). Positive class: `yes`.", "",
      subnote, "",
      "Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.", "",
      "| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
md += [f"| {r['model']} | {r['answered']}/{r['n_ref']} | {r['accuracy']} | {r['precision']} | {r['recall']} | {r['f1']} | {r['specificity']} | {r['kappa']} | {r['acc_strict']} | {r['prompt_tokens']:,} | {r['completion_tokens']:,} | {r['cost_usd']:.2f} | {r['cost_per_case_usd']:.4f} |" for r in rows]
md += ["", f"Total spent in this run: ${sum(r['cost_usd'] for r in rows):.2f}, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; "
       f"cases where OpenRouter returned no cost are estimated from list prices ({sum(r['cost_estimated_cases'] for r in rows)} cases)."]
(RES / f"metrics_{SCOPE}_{a.ref}{TAG}.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
