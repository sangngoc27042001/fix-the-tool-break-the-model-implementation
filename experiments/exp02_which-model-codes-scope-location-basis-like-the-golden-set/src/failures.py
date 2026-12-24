"""List the events where a chat run disagrees with the Step 3 golden set, with both sides' reasoning, for prompt iteration.
  python3 src/failures.py --run runs/<run> [--out <file>] [--keys-out <file>]
Golden reasoning comes from 002_generalization_candidates/golden_step3/opus/<NAME>.json (scenario lists, trigger quote, evidence, notes).
--keys-out writes the keys of every event that fails any field (or was not answered), one per line, for a rerun with run_chat.py --keys-file."""
import argparse, csv, json, os, pathlib, re
EXP = pathlib.Path(__file__).resolve().parent.parent; H = EXP.parent.parent / "002_generalization_candidates"
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--out"); ap.add_argument("--keys-out"); ap.add_argument("--keys-file"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else EXP / a.run
G = {r["key"]: r for r in csv.DictReader(open(H / "golden_step3/golden_step3_final.csv"))}
if a.keys_file: G = {k: G[k] for k in (l.strip() for l in open(a.keys_file)) if k in G}
last = {}
for l in open(RUN / "raw.jsonl"): j = json.loads(l); last[j["key"]] = j
name = lambda k: k.replace("/", "__").replace("#", "__"); SV = ["preserved", "expanded", "contracted", "bidirectional", "unknown"]
out, failkeys, n = [], [], {"scope": 0, "loc": 0, "bas": 0, "unanswered": 0}
for k, g in G.items():
    j = last.get(k)
    if not j or j.get("error"): n["unanswered"] += 1; failkeys.append(k); continue
    p = j["p"]; gold = json.load(open(H / "golden_step3/opus" / f"{name(k)}.json"))
    s = {v: p[f"scope_{v}"] for v in SV}; ms = max(s, key=s.get); lines = []
    if ms != g["scope"]:
        n["scope"] += 1; sa = j["scope_answer"]
        lines.append(f"  SCOPE golden {g['scope']} / model {ms}\n    model action: {sa.get('repair_action')}\n    model left: {sa.get('left')}\n    model entered: {sa.get('entered')}\n    model notes: {sa.get('notes')} {sa.get('missing_code')}\n"
                     f"    golden before: {gold.get('scenarios_before')}\n    golden after: {gold.get('scenarios_after')}\n    golden notes: {gold.get('notes')}")
    for pre, fld in (("loc", "trigger_location"), ("bas", "trigger_basis")):
        diff = [(c, g[c], "yes" if p[c] > 0.5 else "no") for c in g if c.startswith(pre + "_") and g[c] != ("yes" if p[c] > 0.5 else "no")]
        if diff:
            n[pre] += 1; ta = j["trigger_answer"]
            gy = [d["value"] for d in gold[fld] if d["score"] > 50]
            lines.append(f"  {fld.upper()} wrong: " + "; ".join(f"{c[4:]} golden {x} model {y}" for c, x, y in diff) + f"\n    golden yes: {gy}\n    model condition: {str(ta.get('changed_condition'))[:300]}\n    model notes: {ta.get('notes')}\n"
                         f"    golden trigger_after: {str(gold.get('trigger_after'))[:300]}\n    golden evidence: {[e.get('value') + ': ' + str(e.get('quote'))[:80] for e in gold.get('evidence', []) if e.get('field') == fld][:6]}")
    if lines: failkeys.append(k); out.append(f"### {k}\n" + "\n".join(lines))
txt = f"events {len(G)}; failing scope {n['scope']}, location {n['loc']}, basis {n['bas']}, unanswered {n['unanswered']}; events failing anything {len(failkeys)}\n\n" + "\n\n".join(out)
(open(a.out, "w").write(txt) if a.out else print(txt))
if a.keys_out: open(a.keys_out, "w").write("\n".join(failkeys) + "\n")
print(txt.split("\n")[0])
