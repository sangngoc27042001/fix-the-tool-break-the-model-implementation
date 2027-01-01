"""Merge the v3 second review of the 228 Step 5 regression PRs (review_pilot_v3 + review_rest208).
Writes review228_pairs.csv (one row per counted pair) and review228_for_user.md (pairs the reviewer rejected, left unclear or flagged)."""
import csv, json, pathlib, collections
H = pathlib.Path(__file__).resolve().parent; RUNS = ("review_pilot_v3", "review_rest208")
PER = {r["key"]: r for r in csv.DictReader(open(H / "all866_per_pr.csv"))}
rows, missing = [], []
for run in RUNS:
    for d in sorted((H / "runs" / run).iterdir()):
        if not (d / "status.json").exists(): continue
        st = json.loads((d / "status.json").read_text()); key = st.get("key")
        cands = json.loads((d / "review_candidates.json").read_text()) if (d / "review_candidates.json").exists() else []
        rv = json.loads((d / "review.json").read_text()) if (d / "review.json").exists() else {}
        got = {c.get("test"): c for c in rv.get("candidates", []) if isinstance(c, dict)}
        groups = {g.get("id"): g.get("what_users_lose", "") for g in rv.get("groups", []) if isinstance(g, dict)}
        if not rv: missing.append(key)
        for c in cands:
            r = got.get(c["test"], {})
            rows.append(dict(key=key, agent=PER[key]["agent"], history_regression=PER[key]["history_regression"], run=run, test=c["test"],
                             input=c.get("input", ""), Gminus=c.get("Gminus_behaviour", ""), Gplus=c.get("Gplus_instead", ""),
                             verifier_reason=(c.get("first_reviewer") or {}).get("reason", ""),
                             verdict=r.get("verdict", "missing"), sound=r.get("sound"), input_realism=r.get("input_realism"), intent=r.get("intent"),
                             need_review_again=bool(r.get("need_review_again")), group=r.get("group") or "", what_users_lose=groups.get(r.get("group"), ""),
                             reason=r.get("reason", ""), realism_evidence=r.get("realism_evidence", ""), intent_evidence=r.get("intent_evidence", "")))
with open(H / "review228_pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
V = collections.Counter(r["verdict"] for r in rows); print("PRs", len({r["key"] for r in rows}), "pairs", len(rows), dict(V), "missing reviews", missing)
conf = [r for r in rows if r["verdict"] == "confirmed_regression"]
prs = {r["key"] for r in conf}; distinct = {(r["key"], r["group"] or r["test"]) for r in conf}
print("confirmed pairs", len(conf), "| PRs with a confirmed regression", len(prs), "| distinct regressions", len(distinct))
user = [r for r in rows if r["verdict"] != "confirmed_regression" or r["need_review_again"]]
print("for the user:", len(user), dict(collections.Counter((r["verdict"], r["need_review_again"]) for r in user)))
hist = {k for k, p in PER.items() if p["history_regression"] == "1"}; print("history PRs among confirmed", len(prs & hist))
print("by agent:", dict(collections.Counter(PER[k]["agent"] for k in prs)))
with open(H / "review228_for_user.md", "w") as f:
    f.write("# Pairs for the user's decision (second review, DeepSeek max, v3)\n\nEach pair: one preservation test that passes twice on G− and fails twice on G+. "
            "Listed: every pair the reviewer did **not** confirm, plus confirmed pairs it flagged `need_review_again`. Decide `regression` or `not regression` in the last line.\n\n")
    for i, r in enumerate(user, 1):
        f.write(f"## {i}. {r['key']} ({r['agent']}{', history regression PR' if r['history_regression']=='1' else ''})\n\n"
                f"- **Test:** {r['test']}\n- **Input:** {r['input']}\n- **G− (before B):** {r['Gminus']}\n- **G+ (after B):** {r['Gplus']}\n"
                f"- **First verifier (DeepSeek, high):** regression. {r['verifier_reason']}\n"
                f"- **Second reviewer (DeepSeek, max):** **{r['verdict']}**{' (flagged for a human)' if r['need_review_again'] else ''}; sound={r['sound']}, input={r['input_realism']}, intent={r['intent']}. {r['reason']}\n"
                f"  - intent evidence: {r['intent_evidence']}\n\n**Your decision:** \n\n")
print("wrote review228_pairs.csv and review228_for_user.md")
