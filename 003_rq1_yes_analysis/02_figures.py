import csv, json, datetime, statistics as st, collections, pathlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = pathlib.Path(__file__).resolve().parent; R = list(csv.DictReader(open(H / "results/yes_events.csv"))); N = len(R)
rows = {(r["repo"], r["B"]): r for r in json.load(open(H.parent / "002_generalization_candidates/runs/run2_B-rows_2026-12-17/input/b_rows.json"))}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
C = {"expanded": "#2a6f97", "bidirectional": "#e07a1f", "unknown": "#b5b5b5", "preserved": "#6aa84f", "contracted": "#a64d79"}
SC = ["expanded", "bidirectional", "unknown", "preserved", "contracted"]
TYPE = {"new_input": "additional inputs", "new_site": "additional execution paths or stages", "consolidation": "consolidation into a shared function"}
LOC = {"inside_function": "inside the decision function\u2020", "shared_entry": "shared function", "caller": "caller", "config_table": "configuration table"}
BAS = {"data_property": "input property", "runtime_state": "runtime state", "identity": "model name", "capability": "declared capability"}
def pct(v, n): return 100 * v / n
# 1 scope by type (100% stacked)
fig, ax = plt.subplots(figsize=(8.5, 3)); types = ["new_input", "new_site", "consolidation"]
for i, t in enumerate(types):
    sub = [r for r in R if r["type"] == t]; left = 0
    for s in SC:
        w = pct(sum(r["scope"] == s for r in sub), len(sub)); ax.barh(i, w, left=left, color=C[s], label=s.capitalize() if i == 0 else None)
        if w > 6: ax.text(left + w / 2, i, f"{w:.0f}", ha="center", va="center", color="white", fontsize=9)
        left += w
ax.set_yticks(range(3)); ax.set_yticklabels([f"{TYPE[t]} (n={sum(r['type']==t for r in R)})" for t in types]); ax.invert_yaxis(); ax.set_xlabel("% of generalization events, by scope evolution"); ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.22), frameon=False, fontsize=8)
plt.tight_layout(); plt.savefig(H / "figures/fig1_scope_by_type.png", bbox_inches="tight"); plt.close()
# 2 location and basis (any-of)
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3))
for ax, col, vals, title in [(axs[0], "location", ["inside_function", "shared_entry", "caller", "config_table"], "Trigger location"), (axs[1], "basis", ["data_property", "runtime_state", "capability"], "Trigger basis")]:
    v = [pct(sum(x in r[col].split("+") for r in R), N) for x in vals]; ax.barh([(LOC if col == "location" else BAS)[x] for x in vals], v, color="#2a6f97"); ax.invert_yaxis(); ax.set_title(title, fontsize=10, loc="left")
    for i, x in enumerate(v): ax.text(x + 1, i, f"{x:.0f}%", va="center")
    ax.set_xlim(0, 100); ax.set_xlabel("% of events (values can overlap)")
plt.tight_layout(); plt.savefig(H / "figures/fig2_location_basis.png", bbox_inches="tight"); plt.close()
# 3 scope by repo
repos = [r for r, n in collections.Counter(x["repo"] for x in R).most_common() if n >= 60]
fig, ax = plt.subplots(figsize=(7, 3))
for i, rp in enumerate(repos):
    sub = [r for r in R if r["repo"] == rp]; left = 0
    for s in SC:
        w = pct(sum(r["scope"] == s for r in sub), len(sub)); ax.barh(i, w, left=left, color=C[s])
        if w > 6: ax.text(left + w / 2, i, f"{w:.0f}", ha="center", va="center", color="white", fontsize=9)
        left += w
ax.set_yticks(range(len(repos))); ax.set_yticklabels([f"{r.split('/')[1]} (n={sum(x['repo']==r for x in R)})" for r in repos]); ax.invert_yaxis(); ax.set_xlabel("% of generalization events, by scope evolution (repositories with at least 60 events)")
plt.tight_layout(); plt.savefig(H / "figures/fig3_scope_by_repo.png", bbox_inches="tight"); plt.close()
# 4 gap between A and B
t = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00")); d = []
for r in R:
    b = rows[(r["repo"], int(r["B"]))]; a = next(x for x in b["As"] if str(x["A"]) == r["best_A"]); d.append((t(b["B_merged"]) - t(a["A_merged"])).days)
fig, ax = plt.subplots(figsize=(7, 2.8)); ax.hist(d, bins=range(0, 370, 15), color="#2a6f97"); ax.axvline(st.median(d), color="#e07a1f", ls="--"); ax.text(st.median(d) + 5, ax.get_ylim()[1] * 0.9, f"median {st.median(d):.0f} d", color="#e07a1f")
ax.set_xlabel("days between the original repair and the generalizing merge"); ax.set_ylabel("generalization events"); plt.tight_layout(); plt.savefig(H / "figures/fig4_gap_days.png", bbox_inches="tight"); plt.close()
print("median gap", st.median(d), "q1", sorted(d)[N // 4], "q3", sorted(d)[3 * N // 4])
