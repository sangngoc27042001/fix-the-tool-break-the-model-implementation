"""RQ2 Step 4: relate regressions to the RQ1 dimensions of each generalization PR.
  python3 04_analysis.py
Inputs: data/regressions.csv (has_regression per PR, all 866) and the RQ1 dataset (003.../data/rq1_events.csv).
Tests (same statistics as RQ1, imported from 003.../02_analysis.py helpers):
  F1 scope       situations leave (bidirectional or contracted) vs not; unknown excluded
  F2 categories  each of the 18 location and basis categories: PRs with vs without it (BH over 18 tests)
  F3 context     same author as A, size of B, lag A->B, B by a bot (BH over the family)
Each test is run on all 866 PRs (main) and on the 614 PRs with a full 90-day window (robustness: rules out
that a difference comes only from shorter observation of recent PRs).
Writes results/t4_regression_by_*.csv and results/step4_tables.md.
"""
import csv, importlib.util, math, pathlib, statistics
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parent; RQ1 = ROOT / "003_rq1_how_developers_generalize_patches"
src = (RQ1 / "02_analysis.py").read_text().split("# ---------- dataset ----------")[0]   # helpers and category lists only
S = {"__file__": str(RQ1 / "02_analysis.py")}; exec(compile(src, "rq1_helpers", "exec"), S)
wilson, fisher, bh, odds, LOC, BAS = S["wilson"], S["fisher"], S["bh"], S["odds"], S["LOC"], S["BAS"]

ev = {e["key"]: e for e in csv.DictReader(open(RQ1 / "data/rq1_events.csv"))}
reg = {r["key"]: r for r in csv.DictReader(open(H / "data/regressions.csv"))}
rows = [dict(ev[k], has_regression=int(reg[k]["has_regression"]), full_window=int(reg[k]["full_window"])) for k in ev]

def num(x):
    try: return float(x)
    except Exception: return None

def test(sub, pred, name, field):
    """compare the regression share between PRs where pred is True and False"""
    g1 = [r for r in sub if pred(r) is True]; g0 = [r for r in sub if pred(r) is False]
    a = sum(r["has_regression"] for r in g1); b = len(g1) - a; c = sum(r["has_regression"] for r in g0); d = len(g0) - c
    p1, l1, h1 = wilson(a, len(g1)); p0, _, _ = wilson(c, len(g0))
    return dict(field=field, feature=name, n_with=len(g1), reg_with=a, share_with=round(100 * p1, 1), ci_with=f"{100 * l1:.1f}-{100 * h1:.1f}",
                n_without=len(g0), reg_without=c, share_without=round(100 * p0, 1), odds_ratio=round(odds(a, b, c, d), 2), p=fisher(a, b, c, d))

def family(sub, specs):
    res = [test(sub, f, n, fld) for n, fld, f in specs]
    for r, q in zip(res, bh([r["p"] for r in res])): r["q"] = q
    for r in res: r["p"] = float(f"{r['p']:.4g}"); r["q"] = float(f"{r['q']:.4g}")
    return res

leaves = lambda r: None if r["scope"] == "unknown" else r["scope"] in ("bidirectional", "contracted")
med_lines = statistics.median(num(r["B_lines"]) for r in rows if num(r["B_lines"]) is not None)
med_lag = statistics.median(num(r["lag_days"]) for r in rows if num(r["lag_days"]) is not None)
F1 = [("situations leave (bidirectional or contracted)", "scope", leaves)] + \
     [(f"scope = {s}", "scope", (lambda s: lambda r: None if r["scope"] == "unknown" else r["scope"] == s)(s)) for s in ("expanded", "bidirectional", "contracted", "preserved")]
F2 = [(n, "trigger location", (lambda c: lambda r: r[c] == "1")(c)) for c, n in LOC] + [(n, "trigger basis", (lambda c: lambda r: r[c] == "1")(c)) for c, n in BAS]
F3 = [("same author as the original fix", "context", lambda r: r["same_author"] == "1"),
      (f"B larger than median ({med_lines:.0f} lines)", "context", lambda r: None if num(r["B_lines"]) is None else num(r["B_lines"]) > med_lines),
      (f"lag A->B above median ({med_lag:.0f} days)", "context", lambda r: None if num(r["lag_days"]) is None else num(r["lag_days"]) > med_lag),
      ("B authored by a bot", "context", lambda r: r["B_bot"] == "1")]

out = {}
for tag, sub in (("all866", rows), ("fullwindow614", [r for r in rows if r["full_window"]])):
    for fam, specs in (("scope", F1), ("categories", F2), ("context", F3)):
        res = family(sub, specs); out[(tag, fam)] = res
        with open(H / "results" / f"t4_regression_by_{fam}_{tag}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, list(res[0])); w.writeheader(); w.writerows(res)

def md(res, title):
    L = [f"### {title}", "", "| Feature | With: regression / PRs | Without | OR | p | q (BH) |", "|---|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: r["p"]):
        L.append(f"| {r['feature']} | {r['share_with']}% ({r['reg_with']}/{r['n_with']}) | {r['share_without']}% ({r['reg_without']}/{r['n_without']}) | {r['odds_ratio']} | {r['p']} | {r['q']} |")
    return L + [""]
L = ["# Step 4: regressions by RQ1 dimensions", "",
     f"Outcome: generalization PR has at least one confirmed regression within 90 days (data/regressions.csv). "
     f"All 866: {sum(r['has_regression'] for r in rows)} PRs; full window (614): {sum(r['has_regression'] for r in rows if r['full_window'])}. "
     "Two-sided Fisher exact test; BH correction within each family; 'unknown' scope excluded from scope tests.", ""]
for tag, lab in (("all866", "All 866 PRs (main)"), ("fullwindow614", "614 PRs with a full 90-day window (robustness)")):
    L += [f"## {lab}", ""]
    L += md(out[(tag, "scope")], "Scope evolution") + md(out[(tag, "categories")], "18 location and basis categories") + md(out[(tag, "context")], "Context")
# size gradient: quarters of lines changed (all 866), with a Cochran-Armitage trend test
sz = sorted(num(r["B_lines"]) for r in rows); cuts = [sz[int(len(sz) * q)] for q in (0.25, 0.5, 0.75)]
band = lambda x: sum(x > c for c in cuts)
L += ["## Size gradient (all 866 PRs, quarters of lines changed)", "", "| Lines changed | PRs | With a regression | Share |", "|---|---|---|---|"]
for i in range(4):
    g = [r for r in rows if band(num(r["B_lines"])) == i]; k = sum(r["has_regression"] for r in g)
    lo = "Up to" if i == 0 else (f"{int(cuts[i - 1]) + 1}" if i == 3 else f"{int(cuts[i - 1]) + 1}–"); hi = f" {int(cuts[0])}" if i == 0 else ("" if i == 3 else f"{int(cuts[i])}")
    L.append(f"| {lo}{hi}{' or more' if i == 3 else ''} | {len(g)} | {k} | {100 * k / len(g):.1f}% |")
xs = [band(num(r["B_lines"])) for r in rows]; ys = [r["has_regression"] for r in rows]; n = len(rows); pb = sum(ys) / n; xb = sum(xs) / n
z = sum((x - xb) * y for x, y in zip(xs, ys)) / math.sqrt(pb * (1 - pb) * sum((x - xb) ** 2 for x in xs))
L += ["", f"Cochran-Armitage trend test: z = {z:.2f}, p = {math.erfc(abs(z) / math.sqrt(2)):.2g}.", ""]
(H / "results" / "step4_tables.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
