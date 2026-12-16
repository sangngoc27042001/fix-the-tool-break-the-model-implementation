import json, re, collections, os
DATA="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/001_data_crawling/data"
rows=json.load(open("features.json")); pairs=json.load(open("pairs.json"))
BAD=re.compile(r"^(docs?|ci|chore|release|build|style|test|deps|bump)\b|release/|maintenance|^feat\(.*\): (add|support)|^feat",re.I)
GOOD=re.compile(r"^(fix|refactor|perf)",re.I)
def load(kind,repo,n): return json.load(open(f"{DATA}/{kind}/{repo.replace('/','__')}__{n}.json"))
chosen=[]  # (repo, pr, orig or None, kind)
for p in pairs:
    if p["score"]>=3: chosen.append((p["repo"],p["later"],p["orig"],"pair"))
used={(c[0],c[1]) for c in chosen}
singles=[r for r in rows if (r["repo"],r["pr"]) not in used and GOOD.search(r["title"]) and not BAD.search(r["title"])
   and 30<=r["additions"]+r["deletions"]<=700 and r["nontest_files"]>=1
   and (r["moved_lines"]>=8 or r["cue_generalize"]>0 or (r["cue_widen"]>0 and r["cond_add"]>0 and r["lit_add"]>0) or r["reverted"]>0)
   and r["area"] in ("provider-api","security-permission","platform-os","auth-network","config-settings","mcp-tools","context-memory")]
singles.sort(key=lambda r:-(r["moved_lines"]>=8)*3-(r["cue_generalize"]>0)*3-(r["reverted"]>0)*2-(r["lit_add"]>0)-(r["cond_add"]>0))
cap=collections.Counter(); 
for r in singles:
    k=(r["repo"],r["area"])
    if cap[k]>=2 or cap[r["repo"]]>=6: continue
    cap[k]+=1; cap[r["repo"]]+=1; chosen.append((r["repo"],r["pr"],None,"single"))
print(len(chosen), collections.Counter(c[0] for c in chosen))
os.makedirs("briefs",exist_ok=True)
def trim(s,n): s=s or ""; return s if len(s)<=n else s[:n]+f"\n...[truncated, {len(s)} chars total]"
index=[]
for i,(repo,n,o,kind) in enumerate(chosen,1):
    cid=f"C{i:02d}"
    u=load("units",repo,n); d=load("diffs",repo,n)
    out=[f"# Candidate {cid}: {repo} PR #{n} ({kind})", f"URL: {u['pr_url']}", f"Merged: {u['merged_at']}", f"Title: {u['pr_title']}",
         "## PR body", trim(u["pr_body"],2500)]
    for iss in u["issues"][:2]:
        out += [f"## Closed issue {iss['ref']}: {iss['title']}", trim(iss["body"],1800)]
        for c in iss["comments"][:3]: out += [f"comment by {c['author']}: "+trim(c["body"],500)]
    out += ["## Diff of this PR", trim(d["diff"],9000)]
    if o:
        uo=load("units",repo,o); do=load("diffs",repo,o)
        out += [f"# EARLIER PR #{o} (possible original repair): {uo['pr_title']}", f"URL: {uo['pr_url']}  merged {uo['merged_at']}",
                trim(uo["pr_body"],1500), "## Diff of earlier PR", trim(do["diff"],6000)]
    open(f"briefs/{cid}.md","w").write("\n".join(out))
    index.append(dict(id=cid,repo=repo,pr=n,orig=o,kind=kind,title=u["pr_title"]))
json.dump(index,open("index.json","w"),indent=1)
for x in index: print(x["id"],x["kind"],x["repo"].split("/")[1],x["pr"],x["orig"] or "",x["title"][:70])
