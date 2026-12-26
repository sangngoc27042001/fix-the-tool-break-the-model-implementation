"""Step 2: collect the opencode answers into tables.
  python3 02_classify/collect.py [--work 02_classify/full/work] [--tag run1]
Writes:
  data/step2_pairs.csv    one row per (B, C): label, probabilities, need_review_again, broken behaviour, reason, review note
  data/regressions.csv    one row per eligible B (90-day window): has_regression, regression C's, flagged
  results/step2_counts.md counts (pairs by label, B with a regression, flagged for review)
"""
import argparse, csv, datetime as dt, glob, json, pathlib, collections
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
ap = argparse.ArgumentParser(); ap.add_argument("--work", default=str(H / "full" / "work")); ap.add_argument("--tag", default="run1"); a = ap.parse_args()
CUTOFF = dt.datetime(2026, 12, 9, 23, 59, 59, tzinfo=dt.timezone.utc); W = 90
pairs = {f"{p['repo'].replace('/', '__')}__B{p['B']}__{p['C'].replace('#', '').replace(':', '_')}": p for p in csv.DictReader(open(H / "full" / "pairs.csv"))}
rows = []
for pid, p in pairs.items():
    f = pathlib.Path(a.work) / pid / f"{a.tag}.json"
    r = json.load(open(f)) if f.exists() else {}
    ans = r.get("answer") or {}; pr = ans.get("p")
    LABS = ["regression", "incomplete_generalization", "other_defect_in_B", "unrelated"]
    malformed = not isinstance(pr, dict) or len(ans.get("reason") or "") < 200
    if isinstance(pr, list) and len(pr) == 4: pr = dict(zip(LABS, pr))   # list in the prompt's order
    if not isinstance(pr, dict): pr = {}
    if ans and malformed: ans = {**ans, "need_review_again": True, "review_note": (ans.get("review_note") or "") + " [auto-flag: malformed p or short reason]"}
    rows.append(dict(key=p["key"], repo=p["repo"], B=p["B"], C=p["C"], signals=p["signals"], days=p["days"], C_title=p["title"],
                     label=ans.get("label", "NO_ANSWER"), p_regression=pr.get("regression"), p_incomplete=pr.get("incomplete_generalization"),
                     p_other_defect=pr.get("other_defect_in_B"), p_unrelated=pr.get("unrelated"),
                     need_review_again=ans.get("need_review_again", True), broken_behavior=ans.get("broken_behavior", ""),
                     reason=ans.get("reason", "") or r.get("final_text", ""), review_note=ans.get("review_note", ""),
                     seconds=r.get("seconds"), error=r.get("error")))
    rv = pathlib.Path(a.work) / pid / "review_sonnet.json"
    if rv.exists():
        v = json.load(open(rv))
        rows[-1].update(review_label=v.get("final_label"), review_confidence=v.get("confidence"), review_agrees=v.get("agrees_with_first"),
                        review_still_unsure=v.get("still_unsure"), review_reason=v.get("reason"), review_broken_behavior=v.get("broken_behavior"),
                        review_n_checks=len(v.get("checks_run") or []), final_label=v.get("final_label"), final_source="sonnet_review")
    ov = pathlib.Path(a.work) / pid / "review_opus.json"
    if ov.exists():
        v = json.load(open(ov))
        rows[-1].update(opus_label=v.get("final_label"), opus_confidence=v.get("confidence"), opus_agrees_with=v.get("agrees_with"),
                        opus_needs_human=v.get("needs_human"), opus_decisive_point=v.get("decisive_point"), opus_reason=v.get("reason"),
                        final_label=v.get("final_label"), final_source="opus_adjudication", review_still_unsure=bool(v.get("needs_human")))
    else:
        rows[-1].update(opus_label="", opus_confidence="", opus_agrees_with="", opus_needs_human="", opus_decisive_point="", opus_reason="")
    if not rv.exists():
        rows[-1].update(review_label="", review_confidence="", review_agrees="", review_still_unsure="", review_reason="", review_broken_behavior="",
                        review_n_checks="", final_label=rows[-1]["label"], final_source="qwen4_agent")
HUM = {(h["key"], h["C"]): h for h in csv.DictReader(open(H / "human_decisions.csv"))} if (H / "human_decisions.csv").exists() else {}
for r in rows:
    h = HUM.get((r["key"], r["C"]))
    r["regression_kind"] = ""
    if h:
        r.update(final_label=h["final_label"], final_source="human", review_still_unsure=False, regression_kind=h["regression_kind"], human_note=h["note"])
    else:
        r["human_note"] = ""
with open(RQ2 / "data" / "step2_pairs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)

meta = {(m["repo"], m["number"]): m["merged_at"] for m in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/pr_metadata.csv"))}
evs = list(csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv")))
elig = [e for e in evs if (CUTOFF - dt.datetime.fromisoformat(meta[(e["repo"], e["B"])].replace("Z", "+00:00"))).days >= W]
byB = collections.defaultdict(list)
for r in rows: byB[r["key"]].append(r)
out = []
for e in elig:
    rs = byB.get(e["key"], []); reg = [r for r in rs if r["final_label"] == "regression" and str(r["review_still_unsure"]) != "True"]   # precision: pending human decisions do not count
    out.append(dict(key=e["key"], repo=e["repo"], B=e["B"], n_candidates=len(rs), has_regression=int(bool(reg)),
                    regression_C=";".join(r["C"] for r in reg), regression_flagged=int(any(str(r["review_still_unsure"]) == "True" or (str(r["need_review_again"]) == "True" and r["final_source"] != "sonnet_review") for r in reg)),
                    any_flagged=int(any(str(r["need_review_again"]) == "True" for r in rs)), no_answer=sum(r["label"] == "NO_ANSWER" for r in rs)))
with open(RQ2 / "data" / "regressions.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)

fin = collections.Counter(r["final_label"] for r in rows); rev = [r for r in rows if r["review_label"]]; opus = [r for r in rows if r["opus_label"]]
lab = collections.Counter(r["label"] for r in rows); fl = collections.Counter(r["label"] for r in rows if str(r["need_review_again"]) == "True")
nB = len(out); nreg = sum(o["has_regression"] for o in out); nreg_sure = sum(o["has_regression"] and not o["regression_flagged"] for o in out)
L = ["# Step 2 counts: classification of candidate pairs (90-day window)", "",
     f"{len(rows)} pairs, {nB} eligible generalization PRs B. Classifier: opencode sub-agent, Qwen4-35B-A3B (local vLLM).", "",
     "| Label | Pairs | Flagged need_review_again |", "|---|---|---|"]
L += [f"| {k} | {n} | {fl[k]} |" for k, n in lab.most_common()]
L += ["", f"B with at least one `regression` pair: **{nreg} of {nB} ({100 * nreg / nB:.1f}%)**; "
      f"of these, {nreg_sure} have at least one regression pair not flagged for review.",
      f"B with no candidate at all: {sum(o['n_candidates'] == 0 for o in out)}.",
      f"Pairs flagged for review: {sum(fl.values())} of {len(rows)}. Pairs without an answer: {lab['NO_ANSWER']}."]
L += ["", "## After the Sonnet second review", "",
      f"{len(rev)} flagged pairs reviewed (flagged `regression` pairs, plus flagged others with p_regression >= 0.2); "
      f"Sonnet agreed with the first label on {sum(str(r['review_agrees']) == 'True' for r in rev)}. "
      f"{len(opus)} pairs (Sonnet still unsure, plus Gemini #21487) were adjudicated by Opus (high effort); Opus marks {sum(str(r['opus_needs_human']) == 'True' for r in opus)} as needing a human.", "",
      "| Final label | Pairs |", "|---|---|"] + [f"| {k} | {n} |" for k, n in fin.most_common()]
L += ["", f"B with at least one final `regression` pair: **{nreg} of {nB} ({100 * nreg / nB:.1f}%)**; "
      f"{nB - nreg - sum(o['n_candidates'] == 0 for o in out)} B have candidates but no regression; {sum(o['n_candidates'] == 0 for o in out)} have no candidate."]
(RQ2 / "results" / "step2_counts.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
