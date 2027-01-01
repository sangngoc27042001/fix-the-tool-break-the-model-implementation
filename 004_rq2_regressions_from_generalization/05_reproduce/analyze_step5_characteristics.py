"""Step 4 tests repeated with the Step 5 (execution) labels as outcome, on all 866 PRs.
  label A 'verifier'  : PR has >= 1 pair judged regression with realistic input by the first verifier (DeepSeek, high)  -> 228 PRs
  label B 'reviewer'  : PR has >= 1 pair confirmed by the second reviewer (DeepSeek, max, v3), before the user's decisions -> 187 PRs
Same statistics as 04_analysis.py (Fisher exact, BH within each family, Wilson CI, Cochran-Armitage for size quarters).
Writes results/step5_characteristics.md."""
import csv, math, pathlib, statistics
H = pathlib.Path(__file__).resolve().parent.parent; RQ1 = H.parent / "003_rq1_how_developers_generalize_patches"
src = (RQ1 / "02_analysis.py").read_text().split("# ---------- dataset ----------")[0]
S = {"__file__": str(RQ1 / "02_analysis.py")}; exec(compile(src, "rq1_helpers", "exec"), S)
wilson, fisher, bh, odds, LOC, BAS = S["wilson"], S["fisher"], S["bh"], S["odds"], S["LOC"], S["BAS"]
ev = {e["key"]: e for e in csv.DictReader(open(RQ1 / "data/rq1_events.csv"))}
per = {r["key"]: r for r in csv.DictReader(open(H / "05_reproduce/all866_per_pr.csv"))}
rev = {r["key"] for r in csv.DictReader(open(H / "05_reproduce/review228_pairs.csv")) if r["verdict"] == "confirmed_regression"}
hist = {r["key"]: r for r in csv.DictReader(open(H / "data/regressions.csv"))}
num = lambda x: (lambda: float(x))() if str(x).replace(".", "", 1).isdigit() else None
LABELS = {"verifier": lambda k: per[k]["step5_regression"] == "1", "reviewer": lambda k: k in rev, "history": lambda k: hist[k]["has_regression"] == "1"}

def test(rows, pred, y):
    g1 = [r for r in rows if pred(r) is True]; g0 = [r for r in rows if pred(r) is False]
    a = sum(y(r) for r in g1); b = len(g1) - a; c = sum(y(r) for r in g0); d = len(g0) - c
    return dict(n1=len(g1), a=a, s1=100 * a / len(g1), n0=len(g0), c=c, s0=100 * c / len(g0), OR=odds(a, b, c, d), p=fisher(a, b, c, d))
rows = list(ev.values())
med_lines = statistics.median(num(r["B_lines"]) for r in rows if num(r["B_lines"]) is not None)
med_lag = statistics.median(num(r["lag_days"]) for r in rows if num(r["lag_days"]) is not None)
scope = lambda s: (lambda r: None if r["scope"] == "unknown" else r["scope"] in s)
FAM = {
 "Scope evolution": [("drops some scope (bidirectional or contracted)", scope(("bidirectional", "contracted"))),
                     ("bidirectional", scope(("bidirectional",))), ("contracted", scope(("contracted",))), ("expanded", scope(("expanded",))), ("preserved", scope(("preserved",)))],
 "Trigger location and basis (18 categories)": [(n, (lambda c: lambda r: r[c] == "1")(c)) for c, n in LOC] + [(n, (lambda c: lambda r: r[c] == "1")(c)) for c, n in BAS],
 "Shape of the change": [("situations enter (expanded or bidirectional)", lambda r: None if r["scope"] == "unknown" else r["enters"] == "1"),
             ("2+ trigger locations", lambda r: int(r["n_loc"]) >= 2), ("3+ trigger bases (above median 2)", lambda r: int(r["n_bas"]) >= 3),
             (f"B touches more files than median ({statistics.median(int(r['B_files']) for r in ev.values())} files)", lambda r: int(r["B_files"]) > statistics.median(int(x["B_files"]) for x in ev.values()))],
 "Agent (each vs the other agents)": [(a, (lambda a: lambda r: r["agent"] == a)(a)) for a in sorted({e["agent"] for e in ev.values()})],
 "Context": [("same author as the original fix A", lambda r: r["same_author"] == "1"),
             (f"B larger than median ({med_lines:.0f} lines)", lambda r: None if num(r["B_lines"]) is None else num(r["B_lines"]) > med_lines),
             (f"lag A->B above median ({med_lag:.0f} days)", lambda r: None if num(r["lag_days"]) is None else num(r["lag_days"]) > med_lag),
             ("B authored by a bot", lambda r: r["B_bot"] == "1")]}
L = ["# Step 5 regressions by RQ1 characteristics (all 866 PRs)", "",
     "Outcome per PR: at least one counted regression. **A (verifier)** = 228 PRs; **B (reviewer)** = 187 PRs (second review, before the user's decisions). "
     "Two-sided Fisher exact test; q = BH-corrected p within each family; 'unknown' scope excluded from scope tests. History (Step 2, 87 PRs) shown for comparison.", ""]
for lab in ("verifier", "reviewer", "history"):
    y = lambda r, lab=lab: int(LABELS[lab](r["key"])); L += [f"## {'A. Verifier (228 PRs)' if lab=='verifier' else 'B. Reviewer (187 PRs)' if lab=='reviewer' else 'Reference: history (Step 2, 87 PRs)'}", ""]
    for fam, specs in FAM.items():
        res = [(n, test(rows, f, y)) for n, f in specs]; qs = bh([t["p"] for _, t in res])
        L += [f"### {fam}", "", "| Characteristic | With | Without | OR | p | q |", "|---|---|---|---|---|---|"]
        for (n, t), q in sorted(zip(res, qs), key=lambda z: z[0][1]["p"]):
            L.append(f"| {n} | {t['s1']:.1f}% ({t['a']}/{t['n1']}) | {t['s0']:.1f}% ({t['c']}/{t['n0']}) | {t['OR']:.2f} | {t['p']:.3g} | **{q:.3g}** |" if q < 0.05 else
                     f"| {n} | {t['s1']:.1f}% ({t['a']}/{t['n1']}) | {t['s0']:.1f}% ({t['c']}/{t['n0']}) | {t['OR']:.2f} | {t['p']:.3g} | {q:.3g} |")
        L.append("")
    L += ["### Scope controlled for agent (Cochran-Mantel-Haenszel, strata = agent)", "", "| Contrast | MH odds ratio | chi2 (cc) | p |", "|---|---|---|---|"]
    for nm, grp in (("bidirectional vs rest", ("bidirectional",)), ("drops some scope vs rest", ("bidirectional", "contracted"))):
        num_, den_, A_, E_, V_ = 0, 0, 0, 0, 0
        for ag in sorted({r["agent"] for r in rows}):
            st = [r for r in rows if r["agent"] == ag and r["scope"] != "unknown"]
            a = sum(1 for r in st if r["scope"] in grp and y(r)); b = sum(1 for r in st if r["scope"] in grp and not y(r))
            c = sum(1 for r in st if r["scope"] not in grp and y(r)); d = sum(1 for r in st if r["scope"] not in grp and not y(r)); n = a + b + c + d
            if n < 2: continue
            num_ += a * d / n; den_ += b * c / n; A_ += a; E_ += (a + b) * (a + c) / n; V_ += (a + b) * (c + d) * (a + c) * (b + d) / (n * n * (n - 1)) if n > 1 else 0
        chi = (abs(A_ - E_) - 0.5) ** 2 / V_; L.append(f"| {nm} | {num_ / den_:.2f} | {chi:.2f} | {math.erfc(math.sqrt(chi / 2)):.3g} |")
    L.append("")
    sz = sorted(num(r["B_lines"]) for r in rows); cuts = [sz[int(len(sz) * q)] for q in (0.25, 0.5, 0.75)]; band = lambda x: sum(x > c for c in cuts)
    L += ["### Size quarters (lines changed)", "", "| Quarter | PRs | With a regression | Share |", "|---|---|---|---|"]
    for i in range(4):
        g = [r for r in rows if band(num(r["B_lines"])) == i]; k = sum(y(r) for r in g); L.append(f"| Q{i+1} | {len(g)} | {k} | {100*k/len(g):.1f}% |")
    xs = [band(num(r["B_lines"])) for r in rows]; ys = [y(r) for r in rows]; n = len(rows); pb = sum(ys) / n; xb = sum(xs) / n
    z = sum((x - xb) * v for x, v in zip(xs, ys)) / math.sqrt(pb * (1 - pb) * sum((x - xb) ** 2 for x in xs))
    L += ["", f"Cochran-Armitage trend: z = {z:.2f}, p = {math.erfc(abs(z) / math.sqrt(2)):.2g}. Size cut points: {', '.join(str(int(c)) for c in cuts)} lines.", ""]
(H / "results/step5_characteristics.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
