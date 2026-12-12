import gzip, json, os, math, collections
D=os.path.dirname(os.path.abspath(__file__))
tiers=json.load(open(os.path.join(D,"tiers.json")))
rows=[json.loads(l) for l in gzip.open(os.path.join(D,"classified.jsonl.gz"),"rt")]
# join fixpr pass
fx={}
for fn in os.listdir(os.path.join(D,"fixprs")):
    if not fn.endswith(".jsonl.gz"): continue
    slug=fn.replace(".jsonl.gz","").replace("__","/")
    for line in gzip.open(os.path.join(D,"fixprs",fn),"rt"):
        d=json.loads(line)
        r=d["closedByPullRequestsReferences"]
        fx[(slug,d["number"])]=(r["totalCount"], any(p["merged"] for p in r["nodes"]))
def wilson(k,n,z=1.96):
    if n==0: return (0.0,0.0)
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-m)/d*100,(c+m)/d*100)
def grp(t):
    if t.startswith("T"): return "AGENT (T1-T6)"
    if t=="C3-traditional": return "TRADITIONAL (C3)"
    return "NON-AGENT ctrl (C1,C2)"
agg=collections.defaultdict(lambda: collections.Counter())
for r in rows:
    for key in (r["tier"], grp(r["tier"])):
        c=agg[key]; c["N"]+=1
        if r["nr"]: c["nr"]+=1
        if r["ni"]: c["ni"]+=1
        if r["st"]: c["st"]+=1
        if r["sg"]: c["sg"]+=1
        if r["ms"]: c["ms"]+=1
        if r["ndh"]: c["ndh"]+=1
        if r["wfm"]: c["wfm"]+=1
        if r["models"]: c["hasmodel"]+=1
        if r["dated"]: c["dated"]+=1
        if r["reason"]=="COMPLETED": c["completed"]+=1
        f=fx.get((r["slug"],r["n"]))
        if f is not None:
            c["fxknown"]+=1
            if f[0]>0: c["haspr"]+=1
            if f[1]: c["hasmerged"]+=1
            if r["reason"]=="COMPLETED" and f[1]: c["bench_eligible"]+=1
print("="*118)
print("TABLE 1 — closing verdicts, share of CLOSED issues (95% Wilson CI).  Window: most recent <=2500 closed issues/repo")
print("%-24s %7s | %-18s %-18s %-18s %-16s"%("group","N","cannot-reproduce","needs-more-info","stale/inactivity","self-resolved"))
for k in ["AGENT (T1-T6)","NON-AGENT ctrl (C1,C2)","TRADITIONAL (C3)"]:
    c=agg[k]; N=c["N"]
    def cell(x):
        lo,hi=wilson(c[x],N); return "%.2f%% [%.2f,%.2f]"%(100*c[x]/N,lo,hi)
    print("%-24s %7d | %-18s %-18s %-18s %-16s"%(k,N,cell("nr"),cell("ni"),cell("st"),cell("sg")))
print()
print("TABLE 2 — can the record even name the implementation?")
print("%-24s %8s %12s %14s %18s"%("group","N","names model","of those: dated","so: unpinnable alias"))
for k in ["AGENT (T1-T6)","NON-AGENT ctrl (C1,C2)","TRADITIONAL (C3)"]:
    c=agg[k]; N=c["N"]; hm=c["hasmodel"]; dt=c["dated"]
    lo,hi=wilson(hm-dt,hm) if hm else (0,0)
    print("%-24s %8d %11.1f%% %13s %12.1f%% [%.1f,%.1f]"%(k,N,100*hm/N,"%d/%d"%(dt,hm),100*(hm-dt)/hm if hm else 0,lo,hi))
print()
print("TABLE 3 — benchmark eligibility (AgentIssue-Bench / AgentBug-Smith inclusion filter)")
print("%-24s %8s %14s %16s %22s"%("group","N(known)","stateReason=COMPLETED","has merged fix PR","BOTH (bench-eligible)"))
for k in ["AGENT (T1-T6)","NON-AGENT ctrl (C1,C2)","TRADITIONAL (C3)"]:
    c=agg[k]; n=c["fxknown"]
    lo,hi=wilson(c["bench_eligible"],n)
    print("%-24s %8d %13.1f%% %15.1f%% %12.1f%% [%.1f,%.1f]"%(k,n,100*c["completed"]/c["N"],100*c["hasmerged"]/n,100*c["bench_eligible"]/n,lo,hi))
print()
print("TABLE 4 — per-tier")
print("%-24s %7s %7s %7s %7s %7s %7s %9s %9s"%("tier","N","NR","needinf","stale","selfgone","modside","names_mdl","benchelig"))
for t in sorted(k for k in agg if k.startswith(("T","C1","C2","C3"))):
    c=agg[t]; N=c["N"]; n=c["fxknown"] or 1
    print("%-24s %7d %6.2f%% %6.2f%% %6.2f%% %6.2f%% %6.2f%% %8.1f%% %8.1f%%"%(t,N,100*c['nr']/N,100*c['ni']/N,100*c['st']/N,100*c['sg']/N,100*c['ms']/N,100*c['hasmodel']/N,100*c['bench_eligible']/n))
json.dump({k:dict(v) for k,v in agg.items()}, open(os.path.join(D,"final_agg.json"),"w"), indent=1)
