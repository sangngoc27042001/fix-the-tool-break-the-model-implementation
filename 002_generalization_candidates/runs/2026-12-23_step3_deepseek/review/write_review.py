"""Merge <tag>_part*_draft.json into <tag>_draft_ordered.json and <tag>_review.md; print a compact table.
usage: python3 write_review.py <tag> "<question>" """
import json,csv,glob,sys
tag,question=sys.argv[1],sys.argv[2]
pairs={r["key"]:r for r in csv.DictReader(open("../../2026-12-22_best-A_sonnet/generalization_pairs.csv"))}
items={x["key"]:x for f in sorted(glob.glob(f"{tag}_part*_items.json")) for x in json.load(open(f))}
D=[d for f in sorted(glob.glob(f"{tag}_part*_draft.json")) for d in json.load(open(f))]
assert set(d["key"] for d in D)==set(items), set(items)^set(d["key"] for d in D)
D.sort(key=lambda d:(d["certainty"]!="lean", d["key"]))
L=[f"# Scope batch {tag} ({len(D)} events)","",f"Question: {question}","","Leave 'Your answer' empty to accept the suggestion.",""]
for i,d in enumerate(D,1):
    k=d["key"]; ds=",".join(r["scope"] for r in items[k]["deepseek_runs"])
    L+=[f"## {i}. {k} ({d['certainty']}): suggest **{d['suggest']}**","",f"- B: {pairs[k]['B_url']}  A: {pairs[k]['A_url']}",f"- Repair action: {d['repair_action']}",f"- Why: {d['why']}",f"- Evidence: `{d['evidence']}`",f"- Rule: {d['rule']}; DeepSeek runs: {ds}","- Your answer: ",""]
open(f"{tag}_review.md","w").write("\n".join(L)); json.dump(D,open(f"{tag}_draft_ordered.json","w"),indent=1)
for i,d in enumerate(D,1): print(f"{i}|{d['key']}|{d['suggest']}|{d['certainty']}|{d['rule']}|{d['why'][:260]}")
