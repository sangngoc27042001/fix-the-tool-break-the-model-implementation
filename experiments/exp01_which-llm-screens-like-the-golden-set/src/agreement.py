"""Pairwise agreement between models (and the Opus drafts): Cohen's kappa and raw agreement for every pair.
  python3 src/agreement.py --runs runs/2026-12-20_llm-group runs/2026-12-20_decision-group [--out reports/agreement] [--threshold 50]
Labels: yes when yes_score > threshold (50 = each model's own verdict). Only cases that every rater labelled are used.
Weighting: if the runs have the same subset.json, each case carries its subset weight (no-cases 340/72), so kappa estimates
agreement on the full 368-case golden set; --unweighted gives the plain sample kappa.
Writes <out>.csv (long form: pair, kappa, agreement, both-yes counts) and <out>_kappa.png (heatmap)."""
import argparse, csv, json, os, pathlib
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--runs", nargs="+", required=True); ap.add_argument("--out", default="reports/agreement")
ap.add_argument("--threshold", type=float, default=50); ap.add_argument("--unweighted", action="store_true"); ap.add_argument("--no-opus", action="store_true"); ap.add_argument("--view", help="only the models of this view in models.json"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else C.EXP / p
SHORT = {"google/gemini-3.8-flash": "Gemini 3.8 Flash", "deepseek/deepseek-v4-pro-0813": "DS V4 Pro", "deepseek/deepseek-v4-flash-0731": "DS V4 Flash",
         "openai/gpt-6-luna": "GPT-6 Luna", "z-ai/glm-5.3-flashx": "GLM 5.3 FlashX", "deepseek/deepseek-v4.1-flash-1214": "DS V4.1 Flash",
         "openai/gpt-6-luna-pro": "GPT-6 Luna Pro", "openai/gpt-6-luna-decisions": "Luna Decisions*", "google/gemini-decision-2": "Gemini Decision 2*",
         "typesafe/jev-1.16": "Jev 1.16*", "heygen/heygen-decision-1": "HeyGen Decision 1*", "upstage/solar-decide": "Solar Decide*", "minimax/minimax-m3.1-flash": "MiniMax M3.1 Flash", "anthropic/claude-haiku-5.5": "Claude Haiku 5.5", "OPUS": "Opus drafts (ref)"}

labels, groups, wt = {}, {}, None
for r in a.runs:
    run = P(r)
    if (run / "subset.json").exists() and not a.unweighted:
        w = {x["case"]: x["weight"] for x in json.load(open(run / "subset.json"))["cases"]}
        if wt is not None and w != wt: raise SystemExit("runs use different subsets; use --unweighted or runs with the same subset.json")
        wt = w
    grp = (json.load(open(run / "config.json")).get("setting") or {}).get("group", "llm")
    for f in sorted((run / "raw").glob("*.jsonl")):
        last = {}
        for l in open(f): j = json.loads(l); last[j["case"]] = j
        m = next(iter(last.values()))["model"]
        if a.view and m not in C.view_models(a.view): continue
        groups[m] = grp
        labels[m] = {c: (j["yes_score"] > a.threshold) for c, j in last.items() if j.get("yes_score") is not None}
if not a.no_opus:
    ref, _ = C.reference("opus"); labels["OPUS"] = {c: l == "yes" for c, l in ref.items()}; groups["OPUS"] = "reference"
common = set.intersection(*(set(v) for v in labels.values()))
if wt is not None: common &= set(wt)
w = {c: (wt or {}).get(c, 1.0) for c in common}; W = sum(w.values())
models = [m for m in labels if m != "OPUS"] + ([] if a.no_opus else ["OPUS"])

def pair(x, y):
    p11 = sum(w[c] for c in common if labels[x][c] and labels[y][c]) / W; p00 = sum(w[c] for c in common if not labels[x][c] and not labels[y][c]) / W
    px = sum(w[c] for c in common if labels[x][c]) / W; py = sum(w[c] for c in common if labels[y][c]) / W
    po = p11 + p00; pe = px * py + (1 - px) * (1 - py); k = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    return dict(kappa=round(k, 3), agreement=round(po, 3), yes_rate_a=round(px, 3), yes_rate_b=round(py, 3),
                both_yes_n=sum(1 for c in common if labels[x][c] and labels[y][c]))

rows = []
for i, x in enumerate(models):
    for y in models[i + 1:]:
        rows.append(dict(a=x, b=y, group_a=groups[x], group_b=groups[y], **pair(x, y)))
out = P(a.out); out.parent.mkdir(parents=True, exist_ok=True)
with open(f"{out}.csv", "w", newline="") as f: wr = csv.DictWriter(f, list(rows[0])); wr.writeheader(); wr.writerows(rows)
K = {(r["a"], r["b"]): r["kappa"] for r in rows}; K.update({(r["b"], r["a"]): r["kappa"] for r in rows})

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
names = [SHORT.get(m, m) for m in models]; n = len(models)
M = [[1.0 if i == j else K[(models[i], models[j])] for j in range(n)] for i in range(n)]
fig, ax = plt.subplots(figsize=(0.62 * n + 3, 0.55 * n + 2)); im = ax.imshow(M, vmin=-0.2, vmax=1, cmap="Blues")
ax.set_xticks(range(n)); ax.set_xticklabels(names, rotation=45, ha="right", fontsize=8); ax.set_yticks(range(n)); ax.set_yticklabels(names, fontsize=8)
for i in range(n):
    for j in range(n): ax.text(j, i, f"{M[i][j]:.2f}", ha="center", va="center", fontsize=6.5, color="white" if M[i][j] > 0.6 else "black")
ax.set_title(f"Cohen's kappa between raters (yes = yes score > {a.threshold:g}; * = decision model)", fontsize=9)
fig.colorbar(im, fraction=0.03); fig.tight_layout(); fig.savefig(f"{out}_kappa.png", dpi=160)
json.dump(dict(models=models, short=[SHORT.get(m, m) for m in models], groups=groups, n_cases=len(common), weighted=wt is not None,
               threshold=a.threshold, yes_rate={m: round(sum(w[c] for c in common if labels[m][c]) / W, 3) for m in models}),
          open(f"{out}_meta.json", "w"), indent=1)
print(f"{len(models)} raters, {len(common)} common cases, weighted={wt is not None}; wrote {out}.csv, {out}_kappa.png")
