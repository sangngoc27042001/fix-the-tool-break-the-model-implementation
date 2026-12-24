"""RQ1 figures (PNG and PDF in figures/), from results/*.csv and data/rq1_events.csv.
  python3 03_figures.py
Colors: reference data-viz palette (categorical slots 1-4 in fixed order, sequential blue ramp, gray for 'unknown')."""
import csv, pathlib, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
H = pathlib.Path(__file__).resolve().parent; R = H / "results"; F = H / "figures"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE = "#257de0"; SCOPE_COL = {"expanded": "#257de0", "bidirectional": "#f47230", "contracted": "#00b894", "preserved": "#f2a600", "unknown": "#b3b3b3"}
SEQ = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlecolor": TXT})
rd = lambda f: list(csv.DictReader(open(R / f)))
def save(fig, name):
    fig.savefig(F / f"{name}.png", dpi=220, bbox_inches="tight"); fig.savefig(F / f"{name}.pdf", bbox_inches="tight"); plt.close(fig)
def hbar_ci(ax, labels, p, lo, hi, n, color=BLUE):
    y = np.arange(len(labels))[::-1]
    ax.barh(y, p, height=0.62, color=color, edgecolor="white", linewidth=2, zorder=2)
    ax.errorbar(p, y, xerr=[np.array(p) - lo, np.array(hi) - p], fmt="none", ecolor=TXT, elinewidth=1, capsize=2.5, zorder=3)
    for yi, pi, hi_, ni in zip(y, p, hi, n): ax.text(hi_ + 0.012, yi, f"{100*pi:.1f}% ({ni})", va="center", color=TXT, fontsize=8)
    ax.set_yticks(y, labels); ax.xaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0)); ax.tick_params(axis="y", length=0)

# Fig 1: scope evolution
s = rd("t2_scope.csv")
fig, ax = plt.subplots(figsize=(6.2, 2.4))
hbar_ci(ax, [r["scope"] for r in s], [float(r["share"]) for r in s], [float(r["ci_low"]) for r in s], [float(r["ci_high"]) for r in s], [r["n"] for r in s])
for patch, r in zip(ax.patches, s): patch.set_facecolor(SCOPE_COL[r["scope"]])
ax.set_xlim(0, 1); ax.set_title("Scope evolution of 866 patch generalizations", loc="left")
# bracket over bidirectional + contracted: PRs in which some situations leave
names = [r["scope"] for r in s]; ys = np.arange(len(names))[::-1]
yb, yc = ys[names.index("bidirectional")], ys[names.index("contracted")]
leave_n = int(s[names.index("bidirectional")]["n"]) + int(s[names.index("contracted")]["n"])
x0 = 0.36
ax.plot([x0, x0 + 0.015, x0 + 0.015, x0], [yb + 0.3, yb + 0.3, yc - 0.3, yc - 0.3], color=TXT, linewidth=1)
bi, co = s[names.index("bidirectional")], s[names.index("contracted")]
ax.text(x0 + 0.03, (yb + yc) / 2, f"some situations leave: {leave_n} PRs ({100*leave_n/866:.1f}%)\n= bidirectional {bi['n']} ({100*float(bi['share']):.1f}%) + contracted {co['n']} ({100*float(co['share']):.1f}%)", va="center", fontsize=8, color=TXT)
ax.set_xlabel("Share of generalization PRs (95% Wilson CI)")
save(fig, "fig1_scope")

# Fig 2: trigger location and basis prevalence
loc, bas = rd("t4_location.csv"), rd("t5_basis.csv")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.15], "wspace": 0.9})
for ax, d, t in ((a1, loc, "Trigger location"), (a2, bas, "Trigger basis")):
    hbar_ci(ax, [r["category"] for r in d], [float(r["share"]) for r in d], [float(r["ci_low"]) for r in d], [float(r["ci_high"]) for r in d], [r["n"] for r in d])
    ax.set_xlim(0, 1 if d is loc else 0.5); ax.set_title(t, loc="left"); ax.set_xlabel("Share of PRs (multi-label; 95% CI)")
save(fig, "fig2_location_basis")

# Fig 3: location x basis heatmap (share of the location's PRs that also have the basis)
lb = rd("t6_location_x_basis.csv"); L = [r["category"] for r in loc]; B = [r["category"] for r in bas]
M = np.zeros((len(L), len(B))); Q = np.ones_like(M); C = np.zeros_like(M)
for r in lb: i, j = L.index(r["location"]), B.index(r["basis"]); M[i, j] = float(r["share_of_location"]); Q[i, j] = float(r["q_bh"]); C[i, j] = int(r["both"])
fig, ax = plt.subplots(figsize=(11, 3.6))
cmap = matplotlib.colors.LinearSegmentedColormap.from_list("seq", SEQ)
im = ax.imshow(M, cmap=cmap, vmin=0, vmax=max(0.8, M.max()), aspect="auto")
for i in range(len(L)):
    for j in range(len(B)):
        star = "*" if Q[i, j] < 0.05 else ""
        ax.text(j, i, f"{100*M[i,j]:.0f}{star}", ha="center", va="center", fontsize=7.5, color="white" if M[i, j] > 0.45 else TXT)
ax.set_xticks(range(len(B)), B, rotation=35, ha="right"); ax.set_yticks(range(len(L)), L); ax.tick_params(length=0)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_xticks(np.arange(-.5, len(B)), minor=True); ax.set_yticks(np.arange(-.5, len(L)), minor=True); ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="minor", length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0)); cb.outline.set_visible(False)
ax.set_title("Which information each trigger location reads (% of the location's PRs; * = association, BH q < 0.05)", loc="left")
save(fig, "fig3_location_x_basis")

# Fig 4: share of PRs where some situations leave, with vs without each category, grouped by field
t7 = rd("t7_leaving_by_category.csv")
groups = [("Trigger location", sorted([r for r in t7 if r["field"] == "location"], key=lambda r: float(r["leaves_with"]))),
          ("Trigger basis", sorted([r for r in t7 if r["field"] == "basis"], key=lambda r: float(r["leaves_with"])))]
rows, labels, heads = [], [], []
pos = 0
for gname, g in groups[::-1]:            # bottom-up: basis block at the bottom, location block on top
    for r in g: rows.append((pos, r)); labels.append(f"{r['category']} (n={r['n_with']})"); pos += 1
    heads.append((pos + 0.15, gname)); pos += 1.4
fig, ax = plt.subplots(figsize=(7.4, 6.4))
for y, r in rows:
    w, wo = float(r["leaves_with"]), float(r["leaves_without"])
    ax.plot([wo, w], [y, y], color=GRID, linewidth=2, zorder=1)
    ax.scatter(wo, y, s=36, color="white", edgecolor=TXT2, linewidth=1.2, zorder=2)
    ax.scatter(w, y, s=46, color=SCOPE_COL["bidirectional"] if float(r["q_bh"]) < 0.05 else BLUE, edgecolor="white", linewidth=1.5, zorder=3)
ax.set_yticks([y for y, _ in rows], labels); ax.tick_params(axis="y", length=0)
for y, gname in heads:
    ax.text(-0.01, y, gname, transform=matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData), ha="right", va="center", fontsize=9.5, fontweight="bold", color=TXT)
    ax.axhline(y - 0.55, color=GRID, linewidth=1, zorder=0)
ax.set_ylim(-0.7, pos - 0.6)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0)); ax.set_xlim(0, 0.25)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, label="PRs with the category"), Line2D([], [], marker="o", ls="", color=SCOPE_COL["bidirectional"], label="with the category, BH q < 0.05"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=TXT2, label="PRs without the category")], loc="lower right", frameon=False, fontsize=8)
ax.set_xlabel("Share of PRs in which some situations leave (bidirectional or contracted)")
ax.set_title("Situations leaving, with and without each category", loc="left")
save(fig, "fig4_leaving_by_category")

# Fig 5: scope by agent (100% stacked), agents with < 20 PRs folded into Other
a = rd("t3_scope_by_agent.csv"); big = [r for r in a if int(r["n"]) >= 20]; small = [r for r in a if int(r["n"]) < 20]
SC = ["expanded", "bidirectional", "contracted", "preserved", "unknown"]
if small: big.append({"agent": "Other (" + ", ".join(r["agent"] for r in small) + ")", "n": sum(int(r["n"]) for r in small), **{s: sum(int(r[s]) for r in small) for s in SC}})
fig, ax = plt.subplots(figsize=(7.6, 3.6)); y = np.arange(len(big))[::-1]; left = np.zeros(len(big))
for s in SC:
    v = np.array([int(r[s]) / int(r["n"]) for r in big])
    ax.barh(y, v, left=left, height=0.66, color=SCOPE_COL[s], edgecolor="white", linewidth=2, label=s)
    for yi, l, vi in zip(y, left, v):
        if vi >= 0.06: ax.text(l + vi / 2, yi, f"{100*vi:.0f}%", ha="center", va="center", fontsize=7.5, color="white" if s in ("expanded",) else TXT)
    left += v
ax.set_yticks(y, [f"{r['agent']} (n={r['n']})" for r in big]); ax.tick_params(axis="y", length=0)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0)); ax.set_xlim(0, 1)
ax.legend(ncol=5, loc="upper left", bbox_to_anchor=(0, -0.13), frameon=False, fontsize=8)
ax.set_title("Scope evolution by coding agent", loc="left")
save(fig, "fig5_scope_by_agent")

# Fig 6: time from A to B
E = list(csv.DictReader(open(H / "data/rq1_events.csv"))); lag = np.array([max(float(e["lag_days"]), 0.04) for e in E])
fig, ax = plt.subplots(figsize=(6.4, 2.8)); bins = np.logspace(np.log10(0.04), np.log10(lag.max() * 1.05), 28)
ax.hist(lag, bins=bins, color=BLUE, edgecolor="white", linewidth=1.5, zorder=2); ax.set_xscale("log")
med = float(np.median(lag)); ax.axvline(med, color=TXT, linewidth=1, linestyle="--"); ax.set_ylim(0, ax.get_ylim()[1] * 1.18); ax.text(med / 1.12, ax.get_ylim()[1] * 0.93, f"median {med:.0f} days", color=TXT, fontsize=8, ha="right", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.set_xticks([1/24, 1, 7, 30, 90, 365], ["1 h", "1 d", "1 wk", "1 mo", "3 mo", "1 yr"]); ax.minorticks_off()
ax.yaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True); ax.set_ylabel("PRs"); ax.set_xlabel("Time from A's merge to B's merge (log scale)")
ax.set_title("Time from the fix to its generalization", loc="left")
save(fig, "fig6_lag")
print(sorted(p.name for p in F.iterdir()))
