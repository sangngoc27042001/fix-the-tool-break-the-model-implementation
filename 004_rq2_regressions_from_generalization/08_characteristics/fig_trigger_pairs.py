"""Figure for 2c: trigger category -> code pairs (dot plot).

Same selection rule as 2c_analysis.py: at least 5 regressions and a share at least
1.8 times the code's share among all 212 regressions. Every pair that meets the rule
is shown. Writes fig_trigger_pairs.pdf and .png next to this script.
"""
import csv, collections, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = pathlib.Path(__file__).resolve().parents[1]
RQ1 = H.parent / "003_rq1_how_developers_generalize_patches"
src = (RQ1 / "02_analysis.py").read_text().split("# ---------- dataset ----------")[0]
S = {"__file__": str(RQ1 / "02_analysis.py")}; exec(compile(src, "rq1_helpers", "exec"), S)
LOC, BAS = S["LOC"], S["BAS"]
ev = {e["key"]: e for e in csv.DictReader(open(RQ1 / "data/rq1_events.csv"))}
A = list(csv.DictReader(open(H / "07_taxonomy/runs/tax_v2/merged/assignment_merged.csv")))
assert len(A) == 212

TRIG = [("location", c, n) for c, n in LOC] + [("basis", c, n) for c, n in BAS]
overall = {d: collections.Counter(a[d] for a in A) for d in ("what", "why")}
names = {d: {a[d]: a[f"{d}_name"] for a in A} for d in ("what", "why")}
pairs = {"what": [], "why": []}
for kind, c, n in TRIG:
    g = [a for a in A if ev[a["key"]][c] == "1"]
    for d in ("what", "why"):
        for code, k in collections.Counter(a[d] for a in g).items():
            share, base = k / len(g), overall[d][code] / 212
            if k >= 5 and share / base >= 1.8:
                pairs[d].append(dict(label=f"{n} ({kind})  →  {names[d][code]}",
                                     share=share, base=base, k=k, n=len(g), kb=overall[d][code]))
for d in pairs:
    pairs[d].sort(key=lambda p: p["share"] - p["base"])

INK, MUTED, GRID = "#1f2328", "#6b7280", "#e5e7eb"
BASE, HIT = "#9ca3af", "#2563eb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK})
rows = [len(pairs["what"]), len(pairs["why"])]
fig, axes = plt.subplots(2, 1, figsize=(8.6, 0.32 * sum(rows) + 1.6), sharex=True,
                         gridspec_kw={"height_ratios": rows, "hspace": 0.25})
for ax, d, title in zip(axes, ("what", "why"), ("What breaks (symptom)", "Why it breaks (cause)")):
    P = pairs[d]
    for i, p in enumerate(P):
        ax.plot([p["base"] * 100, p["share"] * 100], [i, i], color=BASE, lw=1.5, zorder=1, solid_capstyle="round")
        ax.scatter(p["base"] * 100, i, s=42, color=BASE, zorder=2, edgecolor="white", linewidth=1.5)
        ax.scatter(p["share"] * 100, i, s=48, color=HIT, zorder=3, edgecolor="white", linewidth=1.5)
        ax.text(p["base"] * 100 - 1.5, i, f"{p['kb']} of 212", va="center", ha="right", fontsize=8, color=MUTED)
        ax.text(p["share"] * 100 + 1.5, i, f"{p['k']} of {p['n']}", va="center", fontsize=8, color=MUTED)
    ax.set_yticks(range(len(P)), [p["label"] for p in P])
    ax.set_ylim(-0.7, len(P) - 0.3)
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold", color=INK)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(axis="y", length=0)
axes[-1].set_xlim(-9, 72); axes[-1].set_xticks(range(0, 71, 10))
axes[-1].set_xlabel("Share of regressions with this code (%)")
axes[0].scatter([], [], s=42, color=BASE, label="among all 212 regressions")
axes[0].scatter([], [], s=48, color=HIT, label="among regressions of PRs with this trigger category")
axes[0].legend(loc="lower right", frameon=False, fontsize=8)
out = H / "08_characteristics/fig_trigger_pairs"
fig.savefig(f"{out}.pdf", bbox_inches="tight"); fig.savefig(f"{out}.png", dpi=200, bbox_inches="tight")
print({d: len(p) for d, p in pairs.items()})
