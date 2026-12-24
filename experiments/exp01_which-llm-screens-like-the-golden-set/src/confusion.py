"""One figure per run: a 2x2 confusion matrix for each model against the reference labels.
  python3 src/confusion.py --run runs/<run> [--ref opus|human] [--threshold 50] [--out reports/confusion_<group>]
Rows = reference (yes/no), columns = model (yes/no). Each cell shows the raw count on the run's cases and, for a subset run,
the estimate for the full golden set (no-cases weighted 340/72) in brackets. Writes <out>.png and <out>.csv."""
import argparse, csv, json, math, os, pathlib
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--ref", default="opus", choices=["opus", "human"])
ap.add_argument("--threshold", type=float, default=50); ap.add_argument("--out"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run
grp = (json.load(open(RUN / "config.json")).get("setting") or {}).get("group", "llm")
out = pathlib.Path(a.out) if a.out and os.path.isabs(a.out) else C.EXP / (a.out or f"reports/confusion_{grp}"); out.parent.mkdir(parents=True, exist_ok=True)
ref, desc = C.reference(a.ref); wt = {}
if (RUN / "subset.json").exists(): wt = {x["case"]: x["weight"] for x in json.load(open(RUN / "subset.json"))["cases"]}; ref = {c: l for c, l in ref.items() if c in wt}
SHORT = {"google/gemini-3.8-flash": "Gemini 3.8 Flash", "deepseek/deepseek-v4-pro-0813": "DeepSeek V4 Pro", "deepseek/deepseek-v4-flash-0731": "DeepSeek V4 Flash",
         "openai/gpt-6-luna": "GPT-6 Luna", "z-ai/glm-5.3-flashx": "GLM 5.3 FlashX", "deepseek/deepseek-v4.1-flash-1214": "DeepSeek V4.1 Flash",
         "openai/gpt-6-luna-pro": "GPT-6 Luna Pro", "openai/gpt-6-luna-decisions": "GPT-6 Luna Decisions", "google/gemini-decision-2": "Gemini Decision 2",
         "typesafe/jev-1.16": "Jev 1.16", "heygen/heygen-decision-1": "HeyGen Decision 1", "upstage/solar-decide": "Solar Decide"}
res = []
for f in sorted((RUN / "raw").glob("*.jsonl")):
    last = {}
    for l in open(f): j = json.loads(l); last[j["case"]] = j
    m = next(iter(last.values()))["model"]; n = {k: 0 for k in ("tp", "fn", "fp", "tn", "missing")}; e = {k: 0.0 for k in ("tp", "fn", "fp", "tn")}
    for c, g in ref.items():
        y = (last.get(c) or {}).get("yes_score")
        if y is None: n["missing"] += 1; continue
        k = ("tp" if y > a.threshold else "fn") if g == "yes" else ("fp" if y > a.threshold else "tn"); n[k] += 1; e[k] += wt.get(c, 1.0)
    f1 = 2 * n["tp"] / max(1, 2 * n["tp"] + n["fp"] + n["fn"])
    res.append(dict(model=m, **n, **{f"est_{k}": round(v, 1) for k, v in e.items()}))
res.sort(key=lambda r: -(2 * r["est_tp"] / max(1e-9, 2 * r["est_tp"] + r["est_fp"] + r["est_fn"])))
with open(f"{out}.csv", "w", newline="") as fh: w = csv.DictWriter(fh, list(res[0])); w.writeheader(); w.writerows(res)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
k = len(res); cols = min(4, k); rows = math.ceil(k / cols)
fig, axes = plt.subplots(rows, cols, figsize=(3.1 * cols, 3.0 * rows + 0.8), squeeze=False)
for ax, r in zip(axes.flat, res):
    M = [[r["tp"], r["fn"]], [r["fp"], r["tn"]]]; E = [[r["est_tp"], r["est_fn"]], [r["est_fp"], r["est_tn"]]]
    good = [[1, 0], [0, 1]]
    ax.imshow([[0.85 if good[i][j] else 0.25 for j in range(2)] for i in range(2)], cmap="RdYlGn", vmin=0, vmax=1, alpha=0.35)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{M[i][j]}" + (f"\n[{E[i][j]:.0f}]" if wt else ""), ha="center", va="center", fontsize=11, fontweight="bold" if good[i][j] else "normal")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["model yes", "model no"], fontsize=8); ax.set_yticks([0, 1]); ax.set_yticklabels(["ref yes", "ref no"], fontsize=8)
    ax.set_title(SHORT.get(r["model"], r["model"]) + (f"  (missing {r['missing']})" if r["missing"] else ""), fontsize=9.5)
for ax in list(axes.flat)[k:]: ax.axis("off")
sub = f"{len(ref)} cases" + (" (counts; [estimate for the full 368])" if wt else "")
fig.suptitle(f"{grp} group vs {desc}\nyes = yes score > {a.threshold:g}; {sub}", fontsize=10)
fig.tight_layout(); fig.savefig(f"{out}.png", dpi=160); print(f"wrote {out}.png and {out}.csv")
