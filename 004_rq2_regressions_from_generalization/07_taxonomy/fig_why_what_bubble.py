"""Figure for 2b (replaces Table 6): bubble chart of why x what over the 212 regressions.
x = why category, y = what category, bubble area ~ number of regressions, number inside.
Pairs with >= 10 regressions are filled blue and show the share of the what category.
Writes fig_why_what_bubble.pdf/.png next to this script."""
import csv, collections, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = pathlib.Path(__file__).resolve().parent
A = list(csv.DictReader(open(H / "runs/tax_v2/merged/assignment_merged.csv")))
assert len(A) == 212
W = [f"W{i}" for i in range(1, 12)]; Y = [f"Y{i}" for i in range(1, 9)]
wn = {a["what"]: a["what_name"] for a in A}; yn = {a["why"]: a["why_name"] for a in A}
cnt = collections.Counter((a["why"], a["what"]) for a in A)
tw = collections.Counter(a["what"] for a in A); ty = collections.Counter(a["why"] for a in A)
HI = 10
INK, MUTED, BLUE = "#1f2328", "#6b7280", "#2f63c9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK})
fig, ax = plt.subplots(figsize=(10.5, 8.2))
for i in range(len(Y)): ax.axvline(i, color="#c7ccd4", ls=(0, (1, 3)), lw=0.9, zorder=0)
for j in range(len(W)): ax.axhline(j, color="#c7ccd4", ls=(0, (1, 3)), lw=0.9, zorder=0)
S = 95  # points^2 per regression
for i, y in enumerate(Y):
    for j, w in enumerate(W):
        k = cnt[(y, w)]
        if not k: continue
        hi = k >= HI
        ax.scatter(i, j, s=k * S, facecolor=BLUE if hi else "white",
                   edgecolor=BLUE if hi else INK, lw=1.2 if hi else 0.9, zorder=2)
        if hi:
            ax.text(i, j, f"{k}\n{100*k/tw[w]:.0f}%", ha="center", va="center",
                    color="white", fontsize=8.5, fontweight="bold", linespacing=0.95, zorder=3)
        else:
            ax.text(i, j, str(k), ha="center", va="center", fontsize=8, zorder=3)
ax.set_xticks(range(len(Y)))
ax.set_xticklabels([f"{y} {yn[y]} ({ty[y]})" for y in Y], rotation=35, ha="right",
                   rotation_mode="anchor")
ax.set_yticks(range(len(W)))
ax.set_yticklabels([f"{w} {wn[w]} ({tw[w]})" for w in W])
ax.set_xlim(-0.6, len(Y) - 0.4); ax.set_ylim(len(W) - 0.4, -0.6)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.set_xlabel("Why it breaks (cause)", fontsize=11, labelpad=8)
ax.set_ylabel("What breaks (symptom)", fontsize=11, labelpad=8)
fig.tight_layout()
for ext in ("pdf", "png"): fig.savefig(H / f"fig_why_what_bubble.{ext}", dpi=200, bbox_inches="tight")
print({k: v for k, v in cnt.items() if v >= HI})
