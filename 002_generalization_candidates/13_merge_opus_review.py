"""Merge the Claude Code Opus (medium effort) labels of the 390 remaining queue rows into the review list.
  python3 13_merge_opus_review.py [--run runs/2026-12-21_gemini-decision-2_all-8512]
Reads <run>/review390_opus_medium/out/*.json and <run>/review_remaining_390.csv (left unchanged, so any human_label already typed
there is kept). Writes <run>/review_remaining_390_with_opus.csv with opus_label, opus_yes_score, opus_best_A (+ link), opus_q1, opus_q2,
opus_reason, opus_evidence and opus_extra_context, sorted so the rows Opus is least sure about come first; prints a summary."""
import argparse, collections, csv, json, os, pathlib
H = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--run", default="runs/2026-12-21_gemini-decision-2_all-8512"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else H / a.run; W = RUN / "review390_opus_medium"
name = lambda k: k.replace("/", "__").replace("#", "__")
rows = list(csv.DictReader(open(RUN / "review_remaining_390.csv"))); missing = []
for r in rows:
    p = W / "out" / f"{name(r['key'])}.json"
    try: j = json.load(open(p))
    except Exception: missing.append(r["key"]); j = None
    if not j: r.update(opus_label="", opus_yes_score="", opus_best_A="", opus_best_A_url="", opus_q1="", opus_q2="", opus_reason="", opus_evidence="", opus_extra_context=""); continue
    y = {v["value"]: v["score"] for v in j.get("verdict", [])}.get("yes"); best = j.get("best_A")
    c = next((x for x in j.get("candidate_As", []) if x.get("A") == best), {})
    r.update(opus_label="yes" if (y or 0) > 50 else "no", opus_yes_score=y, opus_best_A=best or "", opus_best_A_url=f"https://github.com/{r['repo']}/pull/{best}" if best else "",
             opus_q1=c.get("q1_repair_action") or "", opus_q2=c.get("q2_type") or "", opus_reason=j.get("reason", ""),
             opus_evidence=" || ".join(f"[{e.get('from')}] {e.get('quote')} -> {e.get('shows')}" for e in j.get("evidence", [])), opus_extra_context=j.get("extra_context", ""))
rows.sort(key=lambda r: (abs(float(r["opus_yes_score"]) - 50) if r["opus_yes_score"] != "" else -1))
with open(RUN / "review_remaining_390_with_opus.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
done = [r for r in rows if r["opus_label"]]; dis = [r for r in done if r["why_listed"] == "models disagree"]
print(f"rows {len(rows)}, labelled by Opus {len(done)}, missing {len(missing)} {missing[:5]}")
print("Opus labels:", dict(collections.Counter(r["opus_label"] for r in done)))
print("on the 357 disagreements: Opus sides with Gemini", sum(r["opus_label"] == r["gemini_label"] for r in dis), "| with Haiku", sum(r["opus_label"] == r["haiku_label"] for r in dis))
print("  by type:", dict(collections.Counter((r["gemini_label"], r["haiku_label"], r["opus_label"]) for r in dis)))
big = [r for r in done if r["why_listed"] != "models disagree"]; print("oversized rows:", len(big), dict(collections.Counter(r["opus_label"] for r in big)))
band = [r for r in done if 35 <= float(r["opus_yes_score"]) <= 65]; print("Opus unsure (yes score 35-65):", len(band), "| confident:", len(done) - len(band))
