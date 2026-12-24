"""Merge the Claude draft labels (Opus, and Sonnet for the cases Opus did not finish; column `labeller`) from golden_step1/opus/*.json into one review sheet for Sang.
The draft labels are NOT human labels: `human_label` stays empty and `human_verified` is 0 until Sang reviews the row.
Rerunning keeps what Sang already entered in human_label / human_best_A / human_note / human_verified.
  python3 09_merge_golden_labels.py  -> golden_step1/golden_step1_review.csv and golden_step1/golden_step1_drafts.jsonl"""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; G = H / "golden_step1"
man = json.load(open(G / "manifest.json"))
rows = {(r["repo"], r["B"]): r for r in json.load(open(H / "data" / "golden_step1.json"))}
out = G / "golden_step1_review.csv"; KEEP = ["human_label", "human_best_A", "human_note", "human_verified"]
old = {x["case"]: x for x in csv.DictReader(open(out))} if out.exists() else {}
url = lambda repo, n: f"https://github.com/{repo}/pull/{n}"
cols = ["id", "case", "repo", "B", "B_url", "B_title", "B_in_population", "A_list", "review_flag", "labeller", "draft_label", "draft_yes", "draft_no", "draft_best_A", "best_A_url",
        "draft_q1_q2_best_A", "draft_reason", "draft_evidence", "draft_extra_context"] + KEEP
missing, n_yes, recs = [], 0, []
with open(out, "w", newline="") as f, open(G / "golden_step1_drafts.jsonl", "w") as fj:
    w = csv.DictWriter(f, cols); w.writeheader()
    for m in man:
        r = rows[(m["repo"], m["B"])]; p = G / "opus" / f"{m['name']}.json"
        try: j = json.load(open(p))
        except Exception: j = None; missing.append(m["name"])
        d = dict(id=m["id"], case=m["name"], repo=m["repo"], B=m["B"], B_url=url(m["repo"], m["B"]), B_title=r["B_title"], B_in_population=r["B_in_population"],
                 A_list=";".join(map(str, m["A_list"])), human_verified="0")
        if j:
            sc = {v["value"]: v["score"] for v in j.get("verdict", [])}; ba = j.get("best_A")
            cand = next((c for c in j.get("candidate_As", []) if c.get("A") == ba), {})
            d.update(labeller=j.get("labeller", "").split(" ")[0], draft_label="yes" if sc.get("yes", 0) > 50 else "no", draft_yes=sc.get("yes"), draft_no=sc.get("no"), draft_best_A=ba or "",
                     best_A_url=url(m["repo"], ba) if ba else "", draft_q1_q2_best_A=f"q1={cand.get('q1_repair_action')} q2={cand.get('q2_type')} | {cand.get('action_description') or ''}" if cand else "",
                     draft_reason=j.get("reason", ""), draft_evidence=" || ".join(f"[{e.get('from')}] {e.get('quote')} -> {e.get('shows')}" for e in j.get("evidence", [])),
                     draft_extra_context=j.get("extra_context", ""))
            ctx = (d["draft_extra_context"] + " " + d["draft_reason"]).lower(); y = sc.get("yes", 0) or 0
            d["review_flag"] = ";".join(t for t, c in [("draft_yes", y > 50), ("borderline", 30 <= y <= 70),
                ("partial_read", any(k in ctx for k in ["title", "not read", "did not read", "file list", "not every"])), ("no_evidence", not j.get("evidence"))] if c)
            n_yes += d["draft_label"] == "yes"
            fj.write(json.dumps(dict(case=m["name"], repo=m["repo"], B=m["B"], labeller=j.get("labeller", "").split(" ")[0], human_verified=False, result=j), ensure_ascii=False) + "\n")
        for k in KEEP:
            if old.get(m["name"], {}).get(k): d[k] = old[m["name"]][k]
        w.writerow(d)
done = len(man) - len(missing)
print(f"{done}/{len(man)} labelled (draft)  yes={n_yes}  no={done - n_yes}  missing={len(missing)}")
if missing: print("missing:", ", ".join(missing[:20]), "..." if len(missing) > 20 else "")
