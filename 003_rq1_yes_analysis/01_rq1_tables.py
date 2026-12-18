"""RQ1 tables for screened-yes generalization PRs. Reads run2 screen v3 + coding v2, writes results/*.csv and results/tables.md."""
import json, csv, collections, pathlib
H = pathlib.Path(__file__).resolve().parent; RUN = H.parent / "002_generalization_candidates/runs/run2_B-rows_2026-12-17"
rows = {(r["repo"], r["B"]): r for r in json.load(open(RUN / "input/b_rows.json"))}
def load(f):
    d = {}
    for l in open(f): r = json.loads(l); d[r["key"]] = r
    return d
scr = load(RUN / "screen/screen_v3.jsonl"); cod = load(RUN / "coding/v2.jsonl")
out = []
for k, s in scr.items():
    if s.get("verdict") != "yes" or k not in cod or cod[k].get("error"): continue
    res = s["result"]; best = res.get("best_A"); co = cod[k]["coding"]; br = rows[(s["repo"], s["B"])]
    q2 = next((a.get("q2_type") for a in res.get("candidate_As", []) if a.get("A") == best), None)
    A = next((a for a in br["As"] if a["A"] == best), br["As"][0])
    out.append({"key": k, "repo": s["repo"], "B": s["B"], "best_A": best, "B_title": br["B_title"], "A_title": A["A_title"], "type": q2,
        "scope": co.get("scope_change"), "location": "+".join(sorted(co.get("trigger_location") or [])) or "none", "basis": "+".join(sorted(co.get("trigger_basis") or [])) or "none",
        "confidence": co.get("confidence"), "B_in_population": br["B_in_population"], "n_As": len(br["As"]), "rewrite_lines": A["rewrite_lines"],
        "B_lines": br["B_added"] + br["B_removed"], "reqt": co.get("preserved_requirement_draft"), "n_old": len(co.get("old_members") or []), "n_new": len(co.get("new_members") or [])})
with open(H / "results/yes_events.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
N = len(out); md = [f"# RQ1 tables: {N} yes events with v2 coding\n"]
def tab(title, keyf, rowsel=out):
    c = collections.Counter(keyf(r) for r in rowsel); md.append(f"\n## {title}\n\n| value | n | % |\n|---|---|---|")
    for v, n in c.most_common(): md.append(f"| {v} | {n} | {100*n/len(rowsel):.0f}% |")
def cross(title, f1, f2):
    a = sorted({f1(r) for r in out}); b = sorted({f2(r) for r in out}); c = collections.Counter((f1(r), f2(r)) for r in out)
    md.append(f"\n## {title}\n\n| | " + " | ".join(map(str, b)) + " | total |\n|---|" + "---|" * (len(b) + 1))
    for x in a: md.append(f"| {x} | " + " | ".join(str(c[(x, y)]) for y in b) + f" | {sum(c[(x,y)] for y in b)} |")
tab("Type of generalization (screen)", lambda r: r["type"]); tab("Scope change (v2)", lambda r: r["scope"])
tab("Trigger location", lambda r: r["location"]); tab("Trigger basis", lambda r: r["basis"])
tab("Repo", lambda r: r["repo"]); tab("B inside the 8,260 population", lambda r: r["B_in_population"]); tab("Coder confidence", lambda r: r["confidence"])
cross("Type x scope", lambda r: r["type"], lambda r: r["scope"]); cross("Location x basis", lambda r: r["location"], lambda r: r["basis"])
cross("Type x location", lambda r: r["type"], lambda r: r["location"]); cross("Type x basis", lambda r: r["type"], lambda r: r["basis"])
cross("Repo x scope", lambda r: r["repo"], lambda r: r["scope"]); cross("Confidence x scope", lambda r: r["confidence"], lambda r: r["scope"])
tab("Number of A's per B", lambda r: min(r["n_As"], 4)); tab("A rewrite lines (best A)", lambda r: "1" if r["rewrite_lines"] == 1 else "2-4" if r["rewrite_lines"] < 5 else "5+")
(H / "results/tables.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
