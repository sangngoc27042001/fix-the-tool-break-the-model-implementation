"""Step 2: collect all answers and reviews into tables.
  python3 02_classify/collect.py
Pair sets (each with pairs.csv and work/<pair>/):
  full   pairs within 90 days for the 614 PRs whose 90-day window ended before the cutoff
  young  all pairs for the 252 PRs merged less than 90 days before the cutoff (observed for less than 90 days)
Label precedence per pair: human (human_decisions.csv) > Opus (review_opus.json) > Sonnet (review_sonnet.json) > Qwen4 agent (run1.json).
Precision rule: a pair counts as a regression only if its final label is `regression` and no reviewer left it pending.
Writes:
  data/step2_pairs.csv     one row per (B, C), with every reviewer's verdict and reasoning
  data/regressions.csv     one row per generalization PR (all 866): full_window, has_regression, regression C's
  results/step2_counts.md  counts over all 866 PRs (main) and over the 614 with a full window (sensitivity)
"""
import csv, datetime as dt, json, pathlib, collections
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
CUTOFF = dt.datetime(2026, 12, 9, 23, 59, 59, tzinfo=dt.timezone.utc); W = 90
LABS = ["regression", "incomplete_generalization", "other_defect_in_B", "unrelated"]
pid_of = lambda p: f"{p['repo'].replace('/', '__')}__B{p['B']}__{p['C'].replace('#', '').replace(':', '_')}"

def load(path):
    return json.load(open(path)) if path.exists() else None

rows = []
for SET in ("full", "young"):
    if not (H / SET / "pairs.csv").exists(): continue
    for p in csv.DictReader(open(H / SET / "pairs.csv")):
        d = H / SET / "work" / pid_of(p)
        r = load(d / "run1.json") or {}
        ans = r.get("answer") or {}; pr = ans.get("p")
        malformed = not isinstance(pr, dict) or len(ans.get("reason") or "") < 200
        if isinstance(pr, list) and len(pr) == 4: pr = dict(zip(LABS, pr))   # list in the prompt's order
        if not isinstance(pr, dict): pr = {}
        if ans and malformed: ans = {**ans, "need_review_again": True, "review_note": (ans.get("review_note") or "") + " [auto-flag: malformed p or short reason]"}
        row = dict(set=SET, key=p["key"], repo=p["repo"], B=p["B"], C=p["C"], signals=p["signals"], days=p["days"], C_title=p["title"],
                   label=ans.get("label", "NO_ANSWER"), p_regression=pr.get("regression"), p_incomplete=pr.get("incomplete_generalization"),
                   p_other_defect=pr.get("other_defect_in_B"), p_unrelated=pr.get("unrelated"),
                   need_review_again=ans.get("need_review_again", True), broken_behavior=ans.get("broken_behavior", ""),
                   reason=ans.get("reason", "") or r.get("final_text", ""), review_note=ans.get("review_note", ""),
                   seconds=r.get("seconds"), error=r.get("error"),
                   review_label="", review_confidence="", review_agrees="", review_still_unsure="", review_reason="", review_broken_behavior="", review_n_checks="",
                   opus_label="", opus_confidence="", opus_agrees_with="", opus_needs_human="", opus_decisive_point="", opus_reason="",
                   final_label=ans.get("label", "NO_ANSWER"), final_source="qwen4_agent", pending=False, regression_kind="", human_note="")
        v = load(d / "review_sonnet.json")
        if v:
            row.update(review_label=v.get("final_label"), review_confidence=v.get("confidence"), review_agrees=v.get("agrees_with_first"),
                       review_still_unsure=v.get("still_unsure"), review_reason=v.get("reason"), review_broken_behavior=v.get("broken_behavior"),
                       review_n_checks=len(v.get("checks_run") or []), final_label=v.get("final_label"), final_source="sonnet_review",
                       pending=bool(v.get("still_unsure")))
        v = load(d / "review_opus.json")
        if v:
            row.update(opus_label=v.get("final_label"), opus_confidence=v.get("confidence"), opus_agrees_with=v.get("agrees_with"),
                       opus_needs_human=v.get("needs_human"), opus_decisive_point=v.get("decisive_point"), opus_reason=v.get("reason"),
                       final_label=v.get("final_label"), final_source="opus_adjudication", pending=bool(v.get("needs_human")))
        rows.append(row)

HUM = {(h["key"], h["C"]): h for h in csv.DictReader(open(H / "human_decisions.csv"))} if (H / "human_decisions.csv").exists() else {}
for r in rows:
    h = HUM.get((r["key"], r["C"]))
    if h: r.update(final_label=h["final_label"], final_source="human", pending=False, regression_kind=h["regression_kind"], human_note=h["note"])
    # an unreviewed Qwen4-only regression is pending under the precision rule
    if r["final_label"] == "regression" and r["final_source"] == "qwen4_agent": r["pending"] = True
with open(RQ2 / "data" / "step2_pairs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)

meta = {(m["repo"], m["number"]): m["merged_at"] for m in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/pr_metadata.csv"))}
evs = list(csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv")))
byB = collections.defaultdict(list)
for r in rows: byB[r["key"]].append(r)
out = []
for e in evs:
    age = (CUTOFF - dt.datetime.fromisoformat(meta[(e["repo"], e["B"])].replace("Z", "+00:00"))).days
    rs = byB.get(e["key"], []); reg = [r for r in rs if r["final_label"] == "regression" and not r["pending"]]
    out.append(dict(key=e["key"], repo=e["repo"], B=e["B"], agent=e["agent"], observed_days=min(age, W), full_window=int(age >= W),
                    n_candidates=len(rs), has_regression=int(bool(reg)), n_regression=len(reg), regression_C=";".join(r["C"] for r in reg),
                    pending=sum(1 for r in rs if r["pending"])))
with open(RQ2 / "data" / "regressions.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)

def block(title, sub):
    srows = [r for r in rows if r["key"] in {o["key"] for o in sub}]
    fin = collections.Counter(r["final_label"] for r in srows); nreg = sum(o["has_regression"] for o in sub)
    return [f"## {title}", "", f"{len(sub)} generalization PRs, {len(srows)} candidate pairs.", "",
            "| Final label | Pairs |", "|---|---|"] + [f"| {k} | {n} |" for k, n in fin.most_common()] + [
            "", f"PRs with at least one regression: **{nreg} of {len(sub)} ({100 * nreg / len(sub):.1f}%)**, "
            f"{sum(o['n_regression'] for o in sub)} regression pairs. PRs with no candidate: {sum(o['n_candidates'] == 0 for o in sub)}. "
            f"Pairs still pending a decision: {sum(o['pending'] for o in sub)}.", ""]
L = ["# Step 2 counts: regressions after generalization (90-day window)", "",
     "Label precedence: human > Opus > Sonnet > Qwen4. A pair counts as a regression only if no reviewer left it pending.", ""]
L += block("All 866 generalization PRs (main; PRs merged less than 90 days before the cutoff are observed for less time)", out)
L += block("614 PRs with a full 90-day window (sensitivity)", [o for o in out if o["full_window"]])
L += block("252 PRs observed for less than 90 days", [o for o in out if not o["full_window"]])
L += ["## Second and third reviews", "",
      f"Sonnet reviewed {sum(1 for r in rows if r['review_label'])} pairs and agreed with the first label on {sum(str(r['review_agrees']) == 'True' for r in rows if r['review_label'])}. "
      f"Opus adjudicated {sum(1 for r in rows if r['opus_label'])}. Human decisions: {sum(1 for r in rows if r['final_source'] == 'human')}.",
      "", "Regression pairs by deciding reviewer: " + ", ".join(f"{k} {n}" for k, n in collections.Counter(r["final_source"] for r in rows if r["final_label"] == "regression" and not r["pending"]).most_common()) + "."]
(RQ2 / "results" / "step2_counts.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
