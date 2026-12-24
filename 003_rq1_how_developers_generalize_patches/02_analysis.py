"""RQ1 analysis: how do developers generalize existing patches?
  python3 02_analysis.py
Inputs: final Step 3 labels of the 866 generalization PRs (002_generalization_candidates) and data/pr_metadata.csv.
Outputs: data/rq1_events.csv (one row per PR) and results/*.csv + results/tables.md.
Statistics: Wilson 95% CI for shares; two-sided Fisher exact test with Benjamini-Hochberg FDR for associations."""
import csv, json, math, pathlib, re, collections, itertools, statistics
from datetime import datetime
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parent
LAB = ROOT / "002_generalization_candidates/runs/2026-12-23_step3_deepseek/step3_final_labels.csv"
TAX = ROOT / "spec/proposal/idea4/taxonomy"
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1] for l in open(TAX / f).read().strip().split("\n")[2:]]
LOC = [("loc_" + slug(n), n) for n in cats("taxonomy_location.md")]; BAS = [("bas_" + slug(n), n) for n in cats("taxonomy_basis.md")]
SCOPES = ["expanded", "bidirectional", "contracted", "preserved", "unknown"]
AGENT = {"Kilo-Org/kilocode": "Kilo Code", "OpenHands/OpenHands": "OpenHands", "QwenLM/qwen-code": "Qwen Code", "aaif-goose/goose": "Goose",
         "anomalyco/opencode": "OpenCode", "google-gemini/gemini-cli": "Gemini CLI", "openai/codex": "Codex", "cline/cline": "Cline", "charmbracelet/crush": "Crush"}

def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0, c - h), min(1, c + h)
def fisher(a, b, c, d):   # two-sided, table [[a,b],[c,d]]
    n = a + b + c + d; r1, c1 = a + b, a + c
    pr = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p0 = pr(a); lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p0 * (1 + 1e-9)))
def bh(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); q = [0] * m; prev = 1
    for rank, i in reversed(list(enumerate(order, 1))): prev = min(prev, ps[i] * m / rank); q[i] = prev
    return q
def odds(a, b, c, d): return ((a + .5) * (d + .5)) / ((b + .5) * (c + .5))
pct = lambda x: f"{100 * x:.1f}%"

# ---------- dataset ----------
meta = {(r["repo"], int(r["number"])): r for r in csv.DictReader(open(H / "data/pr_metadata.csv"))}
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
isbot = lambda m: m["author_type"] == "Bot" or m["author"].endswith("[bot]") or m["author"].endswith("-bot")
E = []
for r in csv.DictReader(open(LAB)):
    repo = r["key"].split("#")[0]; b = int(r["key"].split("#B")[1]); a = int(r["best_A"]); mb, ma = meta[(repo, b)], meta[(repo, a)]
    e = dict(key=r["key"], repo=repo, agent=AGENT[repo], B=b, A=a, scope=r["scope"])
    for c, _ in LOC + BAS: e[c] = int(r[c] == "yes")
    e["n_loc"] = sum(e[c] for c, _ in LOC); e["n_bas"] = sum(e[c] for c, _ in BAS)
    e["golden"] = int(r["scope_source"].startswith("golden"))
    e["B_author"], e["A_author"] = mb["author"], ma["author"]; e["same_author"] = int(mb["author"] == ma["author"])
    e["B_bot"] = int(isbot(mb)); e["lag_days"] = round((ts(mb["merged_at"]) - ts(ma["merged_at"])).total_seconds() / 86400, 2)
    e["B_lines"] = int(mb["additions"]) + int(mb["deletions"]); e["B_files"] = int(mb["changed_files"])
    e["leaves"] = int(e["scope"] in ("contracted", "bidirectional")); e["enters"] = int(e["scope"] in ("expanded", "bidirectional"))
    E.append(e)
with open(H / "data/rq1_events.csv", "w", newline="") as f: w = csv.DictWriter(f, list(E[0])); w.writeheader(); w.writerows(E)
N = len(E); G = [e for e in E if e["golden"]]
R = H / "results"; md = [f"# RQ1 results ({N} generalization PRs)\n", "Shares with Wilson 95% CI. Golden = the 267 PRs of the random golden sample (human labels), used as a robustness check.\n"]
def save(name, rows):
    with open(R / name, "w", newline="") as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)

# ---------- 1. sample ----------
by_repo = collections.Counter(e["agent"] for e in E)
pop = collections.Counter(AGENT[r["repo"]] for r in csv.DictReader(open(ROOT / "001_data_crawling/data/population_prs.csv")))
rows = [dict(agent=a, generalization_prs=by_repo[a], share=round(by_repo[a] / N, 4), issue_closing_prs=pop.get(a, 0)) for a in sorted(by_repo, key=lambda x: -by_repo[x])]
save("t1_sample_by_agent.csv", rows)
md += ["## 1. Sample\n", "| Agent | Generalization PRs | Share | Issue-closing PRs (population) |", "|---|---|---|---|"] + [f"| {r['agent']} | {r['generalization_prs']} | {pct(r['share'])} | {r['issue_closing_prs']} |" for r in rows] + [""]

# ---------- 2. scope ----------
rows = []
for s in SCOPES:
    k = sum(e["scope"] == s for e in E); p, lo, hi = wilson(k, N); kg = sum(e["scope"] == s for e in G); pg = kg / len(G)
    rows.append(dict(scope=s, n=k, share=round(p, 4), ci_low=round(lo, 4), ci_high=round(hi, 4), golden_n=kg, golden_share=round(pg, 4)))
save("t2_scope.csv", rows)
md += ["## 2. Scope evolution\n", "| Scope | PRs | Share [95% CI] | Golden sample share |", "|---|---|---|---|"] + [f"| {r['scope']} | {r['n']} | {pct(r['share'])} [{pct(r['ci_low'])}, {pct(r['ci_high'])}] | {pct(r['golden_share'])} |" for r in rows]
k_leave = sum(e["leaves"] for e in E); p, lo, hi = wilson(k_leave, N)
md += ["", f"Some real situations leave (contracted or bidirectional): {k_leave} PRs, {pct(p)} [{pct(lo)}, {pct(hi)}].", ""]
rows = []
for a in sorted(by_repo, key=lambda x: -by_repo[x]):
    sub = [e for e in E if e["agent"] == a]; n = len(sub); d = {s: sum(e["scope"] == s for e in sub) for s in SCOPES}
    pl, lol, hil = wilson(sum(e["leaves"] for e in sub), n)
    rows.append(dict(agent=a, n=n, **d, leaves_share=round(pl, 4), leaves_ci_low=round(lol, 4), leaves_ci_high=round(hil, 4)))
save("t3_scope_by_agent.csv", rows)
md += ["| Agent | n | expanded | bidirectional | contracted | preserved | unknown | leaves share [95% CI] |", "|---|---|---|---|---|---|---|---|"] + \
      [f"| {r['agent']} | {r['n']} | {r['expanded']} | {r['bidirectional']} | {r['contracted']} | {r['preserved']} | {r['unknown']} | {pct(r['leaves_share'])} [{pct(r['leaves_ci_low'])}, {pct(r['leaves_ci_high'])}] |" for r in rows] + [""]

# ---------- 3/4. location and basis ----------
def prevalence(fields, label, fname, title):
    rows = []
    for c, n in fields:
        k = sum(e[c] for e in E); p, lo, hi = wilson(k, N); pg = sum(e[c] for e in G) / len(G)
        rows.append(dict(category=n, field=c, n=k, share=round(p, 4), ci_low=round(lo, 4), ci_high=round(hi, 4), golden_share=round(pg, 4)))
    rows.sort(key=lambda r: -r["n"]); save(fname, rows)
    md.extend([f"## {title}\n", "Multi-label: a PR can have several categories, so shares do not sum to 100%.\n", "| Category | PRs | Share [95% CI] | Golden sample share |", "|---|---|---|---|"] +
              [f"| {r['category']} | {r['n']} | {pct(r['share'])} [{pct(r['ci_low'])}, {pct(r['ci_high'])}] | {pct(r['golden_share'])} |" for r in rows])
    cnt = collections.Counter(e[label] for e in E)
    md.append("\nCategories per PR: " + ", ".join(f"{k}: {cnt[k]} ({pct(cnt[k] / N)})" for k in sorted(cnt)) + f"; mean {statistics.mean(e[label] for e in E):.2f}.\n")
    combos = collections.Counter(" + ".join(n for c, n in fields if e[c]) or "(none)" for e in E)
    save(fname.replace(".csv", "_combinations.csv"), [dict(combination=k, n=v, share=round(v / N, 4)) for k, v in combos.most_common()])
    md.extend(["Most common combinations:\n", "| Combination | PRs | Share |", "|---|---|---|"] + [f"| {k} | {v} | {pct(v / N)} |" for k, v in combos.most_common(8)] + [""])
    co = []
    for (c1, n1), (c2, n2) in itertools.combinations(fields, 2):
        a = sum(e[c1] and e[c2] for e in E); b = sum(e[c1] and not e[c2] for e in E); c = sum(e[c2] and not e[c1] for e in E); d = N - a - b - c
        co.append(dict(cat1=n1, cat2=n2, both=a, odds_ratio=round(odds(a, b, c, d), 3), p=fisher(a, b, c, d)))
    for r, q in zip(co, bh([r["p"] for r in co])): r["q_bh"] = q
    save(fname.replace(".csv", "_cooccurrence.csv"), co)
prevalence(LOC, "n_loc", "t4_location.csv", "3. Trigger location")
prevalence(BAS, "n_bas", "t5_basis.csv", "4. Trigger basis")

# ---------- 5. location x basis ----------
rows = []
for (cl, nl), (cb, nb) in itertools.product(LOC, BAS):
    a = sum(e[cl] and e[cb] for e in E); b = sum(e[cl] and not e[cb] for e in E); c = sum(e[cb] and not e[cl] for e in E); d = N - a - b - c
    rows.append(dict(location=nl, basis=nb, both=a, share_of_location=round(a / max(1, a + b), 4), odds_ratio=round(odds(a, b, c, d), 3), p=fisher(a, b, c, d)))
for r, q in zip(rows, bh([r["p"] for r in rows])): r["q_bh"] = q
save("t6_location_x_basis.csv", rows)
sig = sorted([r for r in rows if r["q_bh"] < 0.05], key=lambda r: -r["odds_ratio"])
md += ["## 5. Location × basis (associations with BH q < 0.05)\n", "| Location | Basis | PRs with both | OR | q |", "|---|---|---|---|---|"] + \
      [f"| {r['location']} | {r['basis']} | {r['both']} | {r['odds_ratio']:.2f} | {r['q_bh']:.3g} |" for r in sig] + [""]

# ---------- 6. scope x location/basis ----------
rows = []
known = [e for e in E if e["scope"] != "unknown"]
for c, n in LOC + BAS:
    a = sum(e[c] and e["leaves"] for e in known); b = sum(e[c] and not e["leaves"] for e in known); cc = sum(not e[c] and e["leaves"] for e in known); d = sum(not e[c] and not e["leaves"] for e in known)
    rows.append(dict(category=n, field="location" if c.startswith("loc_") else "basis", n_with=a + b, leaves_with=round(a / max(1, a + b), 4), leaves_without=round(cc / max(1, cc + d), 4), odds_ratio=round(odds(a, b, cc, d), 3), p=fisher(a, b, cc, d)))
for r, q in zip(rows, bh([r["p"] for r in rows])): r["q_bh"] = q
save("t7_leaving_by_category.csv", rows)
md += ["## 6. Which generalizations drop situations? (contracted or bidirectional vs expanded or preserved; unknown excluded)\n",
       "| Field | Category | PRs with it | Leaves, with | Leaves, without | OR | p | q (BH) |", "|---|---|---|---|---|---|---|---|"] + \
      [f"| {r['field']} | {r['category']} | {r['n_with']} | {pct(r['leaves_with'])} | {pct(r['leaves_without'])} | {r['odds_ratio']:.2f} | {r['p']:.3g} | {r['q_bh']:.3g} |" for r in sorted(rows, key=lambda r: r["p"])] + [""]
for lab, key in (("Number of location categories", "n_loc"), ("Number of basis categories", "n_bas")):
    md.append(f"{lab} and leaving: " + "; ".join(f"{k}: {sum(e['leaves'] for e in known if e[key]==k)}/{sum(1 for e in known if e[key]==k)}" for k in sorted({e[key] for e in known})) + ".")
md.append("")

# ---------- 7. who, when, how big ----------
lag = sorted(e["lag_days"] for e in E); q1, med, q3 = (lag[int(len(lag) * x)] for x in (.25, .5, .75))
sa = sum(e["same_author"] for e in E); bots = sum(e["B_bot"] for e in E)
lines = sorted(e["B_lines"] for e in E); files = sorted(e["B_files"] for e in E)
qs = lambda v: (v[int(len(v) * .25)], v[int(len(v) * .5)], v[int(len(v) * .75)])
md += ["## 7. Who generalizes, when, and how big\n",
       f"- Same author as A: {sa} of {N} ({pct(sa / N)}, 95% CI [{pct(wilson(sa, N)[1])}, {pct(wilson(sa, N)[2])}]). B authored by a bot account: {bots} ({pct(bots / N)}).",
       f"- Time from A's merge to B's merge: median {med:.0f} days (IQR {q1:.0f}–{q3:.0f}); within 7 days: {pct(sum(x <= 7 for x in lag) / N)}; within 30 days: {pct(sum(x <= 30 for x in lag) / N)}; over 180 days: {pct(sum(x > 180 for x in lag) / N)}.",
       f"- Size of B: median {qs(lines)[1]} changed lines (IQR {qs(lines)[0]}–{qs(lines)[2]}), {qs(files)[1]} files (IQR {qs(files)[0]}–{qs(files)[2]}).", ""]
rows = []
for lab, f in (("same author as A", lambda e: e["same_author"]), ("B within 30 days of A", lambda e: e["lag_days"] <= 30), ("B over the median size", lambda e: e["B_lines"] > qs(lines)[1])):
    a = sum(f(e) and e["leaves"] for e in known); b = sum(f(e) and not e["leaves"] for e in known); c = sum(not f(e) and e["leaves"] for e in known); d = sum(not f(e) and not e["leaves"] for e in known)
    rows.append(dict(factor=lab, n_with=a + b, leaves_with=round(a / max(1, a + b), 4), leaves_without=round(c / max(1, c + d), 4), odds_ratio=round(odds(a, b, c, d), 3), p=fisher(a, b, c, d)))
save("t8_leaving_by_context.csv", rows)
md += ["| Factor | PRs with it | Leaves, with | Leaves, without | OR | p |", "|---|---|---|---|---|---|"] + [f"| {r['factor']} | {r['n_with']} | {pct(r['leaves_with'])} | {pct(r['leaves_without'])} | {r['odds_ratio']:.2f} | {r['p']:.3g} |" for r in rows] + [""]
lag_by = {s: sorted(e["lag_days"] for e in E if e["scope"] == s) for s in SCOPES}
md.append("Median lag by scope: " + "; ".join(f"{s} {v[len(v)//2]:.0f} days (n={len(v)})" for s, v in lag_by.items() if v) + ".\n")
(R / "tables.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
