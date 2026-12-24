#!/usr/bin/env python3
"""Second pass: for every closed issue, how many PRs closed it, and were any merged?
This is what the agent-harness-bug benchmark line uses as its inclusion filter."""
import gzip, json, os, subprocess, sys, time
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixprs")
os.makedirs(OUT, exist_ok=True)
Q = """
query($owner:String!, $name:String!, $cursor:String) {
  rateLimit { cost remaining }
  repository(owner:$owner, name:$name) {
    issues(first:100, after:$cursor, states:CLOSED,
           orderBy:{field:CREATED_AT, direction:DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number stateReason
        closedByPullRequestsReferences(first:5, includeClosedPrs:true) {
          totalCount nodes { number merged mergedAt }
        }
      }
    }
  }
}
"""
def gql(o,n,c):
    a=["gh","api","graphql","-f","query="+Q,"-F","owner="+o,"-F","name="+n,"-F","cursor="+(c or "")]
    for i in range(4):
        p=subprocess.run(a,capture_output=True,text=True)
        if p.returncode==0:
            try: return json.loads(p.stdout)
            except Exception: pass
        else: sys.stderr.write("err %s\n"%p.stderr[:200])
        time.sleep(4*(i+1))
    return None
cap=int(os.environ.get("CAP","2500"))
for slug in [l.strip() for l in open(sys.argv[1]) if l.strip()]:
    path=os.path.join(OUT,slug.replace("/","__")+".jsonl.gz")
    if os.path.exists(path): continue
    o,n=slug.split("/"); cur=None; cnt=0; tmp=path+".part"
    with gzip.open(tmp,"wt") as f:
        while True:
            d=gql(o,n,cur)
            if not d or not d.get("data",{}).get("repository"):
                sys.stderr.write("FAIL %s\n"%slug); break
            iss=d["data"]["repository"]["issues"]
            for nd in iss["nodes"]:
                f.write(json.dumps(nd)+"\n"); cnt+=1
            if not iss["pageInfo"]["hasNextPage"] or cnt>=cap: break
            cur=iss["pageInfo"]["endCursor"]
            if d["data"]["rateLimit"]["remaining"]<200: time.sleep(300)
    os.rename(tmp,path)
    sys.stderr.write("done %s n=%d\n"%(slug,cnt))
