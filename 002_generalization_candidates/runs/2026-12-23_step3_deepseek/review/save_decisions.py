"""Append accepted suggestions of a batch to decisions.csv. usage: python3 save_decisions.py <tag> <field> [overrides as key=label ...]"""
import json,csv,sys
tag,field=sys.argv[1],sys.argv[2]; ov=dict(a.split("=",1) for a in sys.argv[3:])
D=json.load(open(f"{tag}_draft_ordered.json")); done={(r["key"],r["item"]) for r in csv.DictReader(open("decisions.csv"))}
n=0
with open("decisions.csv","a") as o:
    w=csv.writer(o)
    for d in D:
        item=d.get("item",field)
        if (d["key"],item) in done: continue
        lab=ov.get(d["key"],d["suggest"]); w.writerow([d["key"],field,item,lab,"Sang override" if d["key"] in ov else "suggestion accepted by Sang",tag,d["rule"],"2026-12-23"]); n+=1
print(tag,n,"saved; total",sum(1 for _ in open("decisions.csv"))-1)
