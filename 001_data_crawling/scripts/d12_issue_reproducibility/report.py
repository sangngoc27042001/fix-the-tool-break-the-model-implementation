import gzip, json, collections, sys, os
D=os.path.dirname(os.path.abspath(__file__))
rows=[json.loads(l) for l in gzip.open(os.path.join(D,"classified.jsonl.gz"),"rt")]
by=collections.defaultdict(list)
for r in rows: by[(r["tier"],r["slug"])].append(r)
def pct(a,b): return "%.1f%%"%(100.0*a/b) if b else "-"
print("%-22s %-36s %6s %7s %7s %7s %7s %7s %7s %7s"%("tier","repo","N","NR","NR_hum","NEEDINF","STALE","SELFGON","MODSIDE","ND_hard"))
tieragg=collections.defaultdict(lambda: collections.Counter())
for (tier,slug),rs in sorted(by.items()):
    N=len(rs)
    c=collections.Counter()
    for r in rs:
        c["N"]+=1
        if r["nr"]: c["nr"]+=1
        if r["nr_human"]: c["nrh"]+=1
        if r["ni"]: c["ni"]+=1
        if r["st"]: c["st"]+=1
        if r["sg"]: c["sg"]+=1
        if r["ms"]: c["ms"]+=1
        if r["ndh"]: c["ndh"]+=1
        if r["models"]: c["hasmodel"]+=1
        if r["dated"]: c["dated"]+=1
    for k,v in c.items(): tieragg[tier][k]+=v
    print("%-22s %-36s %6d %7s %7s %7s %7s %7s %7s %7s"%(tier,slug,N,pct(c['nr'],N),pct(c['nrh'],N),pct(c['ni'],N),pct(c['st'],N),pct(c['sg'],N),pct(c['ms'],N),pct(c['ndh'],N)))
print()
print("%-22s %6s %7s %7s %7s %7s %7s %7s %7s | %8s %8s"%("TIER","N","NR","NR_hum","NEEDINF","STALE","SELFGON","MODSIDE","ND_hard","has_model","dated/has"))
for tier in sorted(tieragg):
    c=tieragg[tier]; N=c["N"]
    print("%-22s %6d %7s %7s %7s %7s %7s %7s %7s | %8s %8s"%(tier,N,pct(c['nr'],N),pct(c['nrh'],N),pct(c['ni'],N),pct(c['st'],N),pct(c['sg'],N),pct(c['ms'],N),pct(c['ndh'],N),pct(c['hasmodel'],N),pct(c['dated'],c['hasmodel'])))
print()
agent=collections.Counter(); ctrl=collections.Counter(); trad=collections.Counter()
for tier,c in tieragg.items():
    t = agent if tier.startswith("T") else (trad if tier=="C3-traditional" else ctrl)
    for k,v in c.items(): t[k]+=v
for nm,c in [("AGENT(T1-T6)",agent),("NONagent ctrl(C1,C2)",ctrl),("TRADITIONAL(C3)",trad)]:
    N=c["N"]
    print("%-22s %6d %7s %7s %7s %7s %7s %7s %7s | %8s %8s"%(nm,N,pct(c['nr'],N),pct(c['nrh'],N),pct(c['ni'],N),pct(c['st'],N),pct(c['sg'],N),pct(c['ms'],N),pct(c['ndh'],N),pct(c['hasmodel'],N),pct(c['dated'],c['hasmodel'])))
