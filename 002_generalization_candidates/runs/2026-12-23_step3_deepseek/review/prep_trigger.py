"""Write T_partNN_items.json: events uncertain in location and/or basis, ~22 per part, with the uncertain categories and DeepSeek's answers."""
import csv,json,collections
name=lambda k:k.replace("/","__").replace("#","__")
INP="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/002_generalization_candidates/runs/2026-12-22_step2_inputs/inputs"
R=[{j["key"]:j for j in map(json.loads,open(f"../run{i}/raw.jsonl")) if not j.get("error")} for i in (1,2,3)]
A={j["key"]:j["p"] for j in map(json.loads,open("../avg3/raw.jsonl"))}
rows=[r for r in csv.DictReader(open("uncertain_items.csv")) if r["field"] in ("trigger_location","trigger_basis")]
ev=collections.defaultdict(list); grp={}
for r in rows:
    ev[r["key"]].append(r)
    if r["field"]=="trigger_location" or r["key"] not in grp: grp.setdefault(r["key"],r["batch_group"])
keys=sorted(ev,key=lambda k:(grp[k],k))
out=[]
for k in keys:
    items=[{"field":r["field"],"category_slug":r["item"],"deepseek_mean_p":round(A[k][r["item"]],2),"deepseek_runs_p":[R[i][k]["p"][r["item"]] for i in range(3)]} for r in ev[k]]
    ds=[{"changed_condition":R[i][k]["trigger_answer"].get("changed_condition"),"repair_action":R[i][k]["trigger_answer"].get("repair_action"),"notes":R[i][k]["trigger_answer"].get("notes"),"evidence":R[i][k]["trigger_answer"].get("evidence")} for i in range(3)]
    out.append({"key":k,"group":grp[k],"input":f"{INP}/{name(k)}.txt","uncertain_items":items,"deepseek_runs":ds})
n=22; parts=[out[i:i+n] for i in range(0,len(out),n)]
for i,p in enumerate(parts,1): json.dump(p,open(f"T_part{i:02d}_items.json","w"),indent=1)
print(len(out),"events in",len(parts),"parts; items",sum(len(e["uncertain_items"]) for e in out))
