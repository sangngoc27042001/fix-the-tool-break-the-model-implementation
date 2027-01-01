"""Merge runs all866 + rest28 (the 28 PRs the spend guard cut off) with their 60-minute retries retry60 and rest28r and summarise Step 5 on all 866 PRs.
Writes 05_reproduce/all866_per_pr.csv and prints the tables used in all866_summary.md.
A PR counts as 'regression (verifier)' if at least one transition has verdict == regression AND input_realism == realistic."""
import csv, json, os, pathlib, collections, statistics, math
H = pathlib.Path(__file__).resolve().parent; D = H.parent / "data"
keys = [l.strip() for l in open(H / "keys_all866.txt") if l.strip()]
cname = lambda k: k.replace("/", "__").replace("#", "__")
hist = {r["key"]: r for r in csv.DictReader(open(D / "regressions.csv"))}
def load(run, c):
    d = H / "runs" / run / c
    if not (d / "status.json").exists(): return None
    st = json.loads((d / "status.json").read_text()); cands = []
    if (d / "verify.json").exists():
        try:
            x = json.loads((d / "verify.json").read_text()); cands = x.get("candidates", []) if isinstance(x, dict) else x
            cands = [e for e in cands if isinstance(e, dict)]
        except Exception: pass
    ntests = None
    if (d / "result.json").exists():
        try:
            r = json.loads((d / "result.json").read_text()); t = r.get("tests") if isinstance(r, dict) else None; ntests = len(t) if isinstance(t, list) else None
        except Exception: pass
    return st, cands, ntests
KILLED = {l.split()[3] for f in ("case_killer.log", "case_killer_retry60.log", "case_killer_rest28.log", "case_killer_rest28r.log") if os.path.exists(os.path.expanduser("~/rq2-repro/" + f)) for l in open(os.path.expanduser("~/rq2-repro/" + f)) if "killed" in l}
rows = []
for k in keys:
    c = cname(k); src, got = "", None
    for run in ("rest28r", "retry60", "rest28", "all866"):   # 60-minute retries replace the 30-minute results
        if (H / "runs" / run / c / "status.json").exists(): src, got = run, load(run, c); break
    h = hist.get(k, {}); agent = h.get("agent", ""); hreg = h.get("has_regression") == "1"
    if got is None:
        rows.append(dict(key=k, agent=agent, source="", outcome="not_run", tests="", transitions=0, regression=0, intended=0, unrealistic=0, other=0, step5_regression=0, history_regression=int(hreg))); continue
    st, cands, nt = got; v = collections.Counter(e.get("verdict") for e in cands)
    real = sum(1 for e in cands if e.get("verdict") == "regression" and str(e.get("input_realism", "")).startswith("realistic"))
    blind_final = (st.get("blind") or {}).get("final")
    ntr = st.get("candidates") or len(cands) or 0
    if st.get("stage") == "case_error": outcome = "transitions" if cands else "case_error"
    elif not blind_final and not cands: outcome = "timeout_skipped" if c in KILLED else "no_final_result"
    else: outcome = "transitions" if ntr else "no_transition"
    bs = (st.get("blind") or {}).get("seconds"); vs = (st.get("verify") or {}).get("seconds")
    rows.append(dict(key=k, agent=agent, source=src, outcome=outcome, blind_s=bs, verify_s=vs, tests=nt if nt is not None else "", transitions=ntr,
                     regression=v["regression"], intended=v["intended_change"], unrealistic=v["unrealistic_input"],
                     other=sum(n for kk, n in v.items() if kk not in ("regression", "intended_change", "unrealistic_input")),
                     step5_regression=int(real > 0), history_regression=int(hreg), realistic_regressions=real))
with open(H / "all866_per_pr.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["key","agent","source","outcome","tests","transitions","regression","realistic_regressions","intended","unrealistic","other","step5_regression","history_regression","blind_s","verify_s"], extrasaction="ignore"); w.writeheader(); [w.writerow(r) for r in rows]
O = collections.Counter(r["outcome"] for r in rows); print("outcomes", dict(O))
run = [r for r in rows if r["outcome"] != "not_run"]
print("processed", len(run), "| transitions total", sum(r["transitions"] for r in run))
tot = collections.Counter();
for r in run: tot.update(regression=r["regression"], intended=r["intended"], unrealistic=r["unrealistic"], other=r["other"])
print("verdicts", dict(tot), "| realistic regressions", sum(r.get("realistic_regressions", 0) for r in run))
s5 = [r for r in run if r["step5_regression"]]; print("PRs step5 regression", len(s5), f"{100*len(s5)/len(run):.1f}% of processed")
tests = [r["tests"] for r in run if r["tests"] != ""]; print("tests per PR median", statistics.median(tests) if tests else "-")
print("\nper agent: agent | processed | step5 PRs | % | history PRs (Step 2, among processed)")
by = collections.defaultdict(list)
for r in run: by[r["agent"]].append(r)
for a, rs in sorted(by.items(), key=lambda x: -len(x[1])):
    n = len(rs); s = sum(r["step5_regression"] for r in rs); hh = sum(r["history_regression"] for r in rs); print(f"  {a} | {n} | {s} | {100*s/n:.1f}% | {hh}")
print("\nhistory vs step5 (processed PRs):")
ct = collections.Counter((r["history_regression"], r["step5_regression"]) for r in run)
print(f"  both {ct[(1,1)]}, history only {ct[(1,0)]}, step5 only {ct[(0,1)]}, neither {ct[(0,0)]}")
nr = [r for r in rows if r["outcome"] == "not_run"]; print("not run:", len(nr), "of which history-regression:", sum(r["history_regression"] for r in nr))
def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return 100 * (c - h), 100 * (c + h)
print("Wilson 95%% CI (processed): %.1f-%.1f" % wilson(len(s5), len(run)))
b = [r["blind_s"] / 60 for r in run if r.get("blind_s")]; v = [r["verify_s"] / 60 for r in run if r.get("verify_s")]
print("median blind %.1f min, verify %.1f min" % (statistics.median(b), statistics.median(v)))
print("no final result:", [r["key"] for r in rows if r["outcome"] == "no_final_result"])
print("timeouts:", [r["key"] for r in rows if r["outcome"] == "timeout_skipped"]); print("case_error:", [r["key"] for r in rows if r["outcome"] == "case_error"])
print("unrealistic-but-regression verdicts:", sum(r["regression"] for r in run) - sum(r.get("realistic_regressions", 0) for r in run))
