"""Merge the Claude Opus draft labels of the Step 3 golden set (267 events) into one review file.
  python3 19_merge_golden_step3.py
Reads golden_step3/golden_step3_sample.csv and golden_step3/opus/<NAME>.json (Step 3 prompt in use). Writes golden_step3/golden_step3_review.csv:
one row per event with the scope value and scores, one column per location and basis category (draft yes/no = score > 50, and the score),
the trigger quotes, the agent's own uncertainty flag and reason, the computed uncertainty reasons, and empty human_* columns.
A row is uncertain when the agent says so, or any category scores 35-65, or the top scope score is below 60, or a trigger quote is missing.
review_priority: 1 = a main label is in doubt (top scope score < 60, no G+ trigger quote, or no location / basis category above 60);
2 = three or more categories score 35-65; 3 = other uncertain rows; 4 = not uncertain. Rows are sorted by priority.
If golden_step3/priority1_decisions_S1-S6.csv exists, its revisions (Sang's decisions S1-S6, spec/.../step3_coding/reviewer_decisions.md) are applied:
scope_revised, basis_all_no (S6: every basis category set to no in the bas_* label columns), decision_rule, decision_note, still_unclear.
The draft scope and scores are kept unchanged."""
import csv, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; G = H / "golden_step3"; T = H.parent / "spec/proposal/idea4/taxonomy"
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1] for l in open(T / f).read().strip().split("\n")[2:]]
LOC, BAS = cats("taxonomy_location.md"), cats("taxonomy_basis.md")
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
name = lambda k: k.replace("/", "__").replace("#", "__")
rows, missing, badnames = [], [], set()
for s in csv.DictReader(open(G / "golden_step3_sample.csv")):
    p = G / "opus" / f"{name(s['key'])}.json"
    if not p.exists(): missing.append(s["key"]); continue
    j = json.load(open(p)); r = dict(key=s["key"], B_url=s["B_url"], best_A=s["best_A"], A_url=s["A_url"])
    sc = {d["value"]: d["score"] for d in j.get("scope", [])}; top = max(sc, key=sc.get) if sc else ""
    r.update(scope=top, scope_score=sc.get(top, ""), **{f"scope_{v}": sc.get(v, "") for v in ["preserved", "expanded", "contracted", "bidirectional", "unknown"]})
    why = []
    if top and sc[top] < 60: why.append(f"scope top score {sc[top]}")
    for fld, names in (("trigger_location", LOC), ("trigger_basis", BAS)):
        got = {d["value"]: d["score"] for d in j.get(fld, [])}; badnames |= set(got) - set(names)
        for c in names:
            v = got.get(c); pre = "loc" if fld == "trigger_location" else "bas"
            r[f"{pre}_{slug(c)}"] = "" if v is None else ("yes" if v > 50 else "no"); r[f"{pre}_{slug(c)}_score"] = "" if v is None else v
            if v is None: why.append(f"{pre}: '{c}' missing")
            elif 35 <= v <= 65: why.append(f"{pre}: '{c}' {v}")
    if not j.get("trigger_after"): why.append("trigger at G+ not quoted")
    tops = {pre: max([v for k, v in r.items() if k.startswith(pre + "_") and k.endswith("_score") and v != ""] or [0]) for pre in ("loc", "bas")}
    main = (top and sc[top] < 60) or not j.get("trigger_after") or tops["loc"] <= 60 or tops["bas"] <= 60
    nband = sum(1 for w_ in why if w_.startswith(("loc:", "bas:")))
    r.update(trigger_before=j.get("trigger_before") or "", trigger_after=j.get("trigger_after") or "",
             scenarios_before=" | ".join(j.get("scenarios_before") or []), scenarios_after=" | ".join(j.get("scenarios_after") or []),
             agent_uncertain=int(bool(j.get("uncertain"))), agent_uncertain_reason=j.get("uncertain_reason", ""),
             uncertain=int(bool(j.get("uncertain")) or bool(why)), uncertain_why="; ".join(why),
             review_priority=1 if main else 2 if nband >= 3 else 3 if (j.get("uncertain") or why) else 4, notes=j.get("notes", ""), extra_context=j.get("extra_context", ""),
             human_scope="", human_location="", human_basis="", human_note="")
    rows.append(r)
D = {d["key"]: d for d in csv.DictReader(open(G / "priority1_decisions_S1-S6.csv"))} if (G / "priority1_decisions_S1-S6.csv").exists() else {}
for r in rows:
    d = D.get(r["key"], {})
    r.update(scope_revised=d.get("inferred_scope", r["scope"]), basis_all_no=d.get("basis_all_no", "0"), decision_rule=d.get("rule", ""),
             decision_note=d.get("note", ""), still_unclear=d.get("still_unclear", ""))
    if r["basis_all_no"] == "1":
        for c in BAS: r[f"bas_{slug(c)}"] = "no"
rows.sort(key=lambda r: r["review_priority"])
if rows:
    with open(G / "golden_step3_review.csv", "w", newline="") as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"labelled {len(rows)} of {len(rows) + len(missing)}; missing {len(missing)}; uncertain {sum(r['uncertain'] for r in rows)} (agent said so: {sum(r['agent_uncertain'] for r in rows)})")
print("review priority:", {k: sum(r["review_priority"] == k for r in rows) for k in (1, 2, 3, 4)})
if badnames: print("category names not in the taxonomy:", sorted(badnames))
for fld, pre, names in (("location", "loc", LOC), ("basis", "bas", BAS)):
    print(fld + ":", ", ".join(f"{c} {sum(r[f'{pre}_{slug(c)}'] == 'yes' for r in rows)}" for c in names))
print("scope (revised):", {v: sum(r["scope_revised"] == v for r in rows) for v in ["preserved", "expanded", "contracted", "bidirectional", "unknown"]})
print("scope (draft):", {v: sum(r["scope"] == v for r in rows) for v in ["preserved", "expanded", "contracted", "bidirectional", "unknown"]})
