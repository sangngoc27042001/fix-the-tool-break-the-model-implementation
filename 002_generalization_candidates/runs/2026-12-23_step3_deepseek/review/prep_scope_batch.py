"""Write <tag>_part<n>_items.json for a scope batch group. usage: python3 prep_scope_batch.py <tag> "<batch_group>" <n_parts>"""
import csv,json,sys
tag,group,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
name=lambda k:k.replace("/","__").replace("#","__")
INP="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/002_generalization_candidates/runs/2026-12-22_step2_inputs/inputs"
R=[{j["key"]:j for j in map(json.loads,open(f"../run{i}/raw.jsonl")) if not j.get("error")} for i in (1,2,3)]
rows=sorted([r for r in csv.DictReader(open("uncertain_items.csv")) if r["batch_group"]==group],key=lambda r:r["key"])
size=-(-len(rows)//n)
for h in range(n):
    out=[]
    for r in rows[h*size:(h+1)*size]:
        k=r["key"]; ds=[]
        for x in R:
            sa=x[k]["scope_answer"]; ds.append({"scope":max(sa["scope"],key=lambda d:d["score"])["value"],"repair_action":sa.get("repair_action"),"left":sa.get("left"),"entered":sa.get("entered"),"missing_code":sa.get("missing_code"),"notes":sa.get("notes")})
        out.append({"key":k,"input":f"{INP}/{name(k)}.txt","deepseek_avg_top":r["deepseek"],"deepseek_second":r["second"],"deepseek_conf":r["conf"],"deepseek_runs":ds})
    json.dump(out,open(f"{tag}_part{h+1}_items.json","w"),indent=1); print(tag,h+1,len(out))
