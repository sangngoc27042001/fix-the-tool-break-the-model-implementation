"""Figure for 2c: for each characteristic category of the generalization PR (scope, trigger
location, trigger basis), the share of its regressions with each what / why code.

Row = a characteristic category; a regression counts under every trigger location and basis
of its PR. Cell colour = share of the row's regressions with that code; number = count.
The row's most likely code (largest count, ties included) is outlined. Rows with fewer than
10 regressions are greyed out. Writes fig_heatmap.pdf and .png next to this script.
"""
import csv, collections, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

H = pathlib.Path(__file__).resolve().parents[1]
RQ1 = H.parent / "003_rq1_how_developers_generalize_patches"
src = (RQ1 / "02_analysis.py").read_text().split("# ---------- dataset ----------")[0]
S = {"__file__": str(RQ1 / "02_analysis.py")}; exec(compile(src, "rq1_helpers", "exec"), S)
LOC, BAS = S["LOC"], S["BAS"]
ev = {e["key"]: e for e in csv.DictReader(open(RQ1 / "data/rq1_events.csv"))}
A = list(csv.DictReader(open(H / "07_taxonomy/runs/tax_v2/merged/assignment_merged.csv")))
assert len(A) == 212
MIN_N = 10

ROWS = [("All regressions", None, lambda a: True)]
ROWS += [(s.capitalize(), "Scope evolution (RQ1)", (lambda s: lambda a: ev[a["key"]]["scope"] == s)(s))
         for s in ("expanded", "bidirectional", "contracted", "preserved")]
ROWS += [(n, "Trigger location (RQ1)", (lambda c: lambda a: ev[a["key"]][c] == "1")(c)) for c, n in LOC]
ROWS += [(n, "Trigger basis (RQ1)", (lambda c: lambda a: ev[a["key"]][c] == "1")(c)) for c, n in BAS]

INK, MUTED, GRID = "#1f2328", "#6b7280", "#d1d5db"
cmap = LinearSegmentedColormap.from_list("blue", ["#f5f8ff", "#bcd0f7", "#6f9be8", "#2f63c9", "#173c86"])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK})

panels = [("what", [f"W{i}" for i in range(1, 12)], "What breaks (symptom)"),
          ("why", [f"Y{i}" for i in range(1, 9)], "Why it breaks (cause)")]
names = {d: {a[d]: a[f"{d}_name"] for a in A} for d in ("what", "why")}
VMAX = 0.65

GAP = 0.45
Y, gi = [], 0
for r, (_, group, _) in enumerate(ROWS):
    if r and group != ROWS[r - 1][1]: gi += 1
    Y.append(r + GAP * gi)
fig, axes = plt.subplots(1, 2, figsize=(15.5, 10.2), gridspec_kw={"width_ratios": [11, 8], "wspace": 0.04})
for pi, (ax, (d, codes, title)) in enumerate(zip(axes, panels)):
    for r, (label, group, pred) in enumerate(ROWS):
        y = Y[r]
        g = [a for a in A if pred(a)]; n = len(g); cnt = collections.Counter(a[d] for a in g)
        top = max(cnt.values()) if cnt else 0
        small = n < MIN_N
        for c, code in enumerate(codes):
            k = cnt[code]; share = k / n if n else 0
            face = "#f3f4f6" if small else cmap(min(share / VMAX, 1))
            ax.add_patch(Rectangle((c, y), 1, 1, facecolor=face, edgecolor="white", lw=2))
            if k:
                dark = (not small) and share / VMAX > 0.55
                ax.text(c + 0.5, y + 0.5, str(k), ha="center", va="center", fontsize=8,
                        color=("white" if dark else (MUTED if small else INK)))
            if k == top and k and not small:
                ax.add_patch(Rectangle((c + 0.06, y + 0.06), 0.88, 0.88, fill=False, edgecolor=INK, lw=1.6))
    ax.set_xlim(0, len(codes)); ax.set_ylim(Y[-1] + 1, 0)
    ax.set_xticks([c + 0.5 for c in range(len(codes))],
                  [f"{code} {names[d][code]}" for code in codes], rotation=45, ha="left", va="bottom", rotation_mode="anchor")
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=175)
    for s in ax.spines.values(): s.set_visible(False)
    if pi == 0:
        labels = []
        for label, group, pred in ROWS:
            n = sum(1 for a in A if pred(a))
            labels.append(f"{label} ({n})")
        ax.set_yticks([y + 0.5 for y in Y], labels)
        for t, (label, group, pred) in zip(ax.get_yticklabels(), ROWS):
            if sum(1 for a in A if pred(a)) < MIN_N: t.set_color(MUTED)
            if group is None: t.set_fontweight("bold")
    else:
        ax.set_yticks([])

# Square brackets grouping scope / trigger location / trigger basis rows, left of the row labels.
import matplotlib.transforms as mtrans
fig.canvas.draw()
ax0 = axes[0]
inv = ax0.transAxes.inverted()
left = min(inv.transform(tl.get_window_extent().get_points())[0][0] for tl in ax0.get_yticklabels())
bx, w = left - 0.025, 0.012
tr = mtrans.blended_transform_factory(ax0.transAxes, ax0.transData)
start = 1
for r in range(2, len(ROWS) + 1):
    if r == len(ROWS) or ROWS[r][1] != ROWS[start][1]:
        y0, y1 = Y[start] + 0.1, Y[r - 1] + 0.9
        ax0.plot([bx + w, bx, bx, bx + w], [y0, y0, y1, y1], color=INK, lw=1.3, transform=tr, clip_on=False)
        ax0.text(bx - 0.012, (y0 + y1) / 2, ROWS[start][1].replace(" (RQ1)", "\n(RQ1)"), transform=tr, rotation=90, multialignment="center", ha="right", va="center",
                 fontsize=9.5, fontweight="bold", color=INK, clip_on=False)
        start = r

cax = fig.add_axes([0.40, 0.085, 0.25, 0.012])
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, VMAX * 100))
cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
cb.set_label(r"Share (%) $= \dfrac{\mathrm{regressions\ with\ this\ category\ and\ this\ PR\ characteristic}}"
             r"{\mathrm{regressions\ with\ this\ PR\ characteristic}}$" "\n" "Number in cell = regressions with both",
             fontsize=9.5, labelpad=6)
cb.outline.set_visible(False); cax.tick_params(labelsize=8, length=0)
out = H / "08_characteristics/fig_heatmap"
fig.savefig(f"{out}.pdf", bbox_inches="tight"); fig.savefig(f"{out}.png", dpi=180, bbox_inches="tight")
