"""Save accepted trigger items of given categories. usage: python3 save_trigger.py <cat_slug>... [--ov key|slug=yes ...]"""
import json,csv,sys
args=sys.argv[1:]; cats=[a for a in args if not "=" in a and a!="--ov"]; ov=dict(a.split("=",1) for a in args if "=" in a)
R=json.load(open("TRIGGER_merged.json")); done={(r["key"],r["item"]) for r in csv.DictReader(open("decisions.csv"))}
n=0
with open("decisions.csv","a") as o:
    w=csv.writer(o)
    for r in R:
        if r["category"] not in cats or (r["key"],r["category"]) in done: continue
        k=f"{r['key']}|{r['category']}"; lab=ov.get(k,r["suggest"])
        fld="trigger_location" if r["category"].startswith("loc_") else "trigger_basis"
        w.writerow([r["key"],fld,r["category"],lab,"Sang override" if k in ov else "suggestion accepted by Sang","TRIGGER",r["rule"],"2026-12-24"]); n+=1
print(n,"saved; total",sum(1 for _ in open("decisions.csv"))-1)
