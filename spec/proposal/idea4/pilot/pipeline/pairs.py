import json, re, collections, glob
DATA="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/001_data_crawling/data"
rows={ (r["repo"],r["pr"]):r for r in json.load(open("features.json"))}
def files_of(repo,n):
    u=json.load(open(f"{DATA}/units/{repo.replace('/','__')}__{n}.json"))
    return {(f.get("filename") or f.get("path") or str(f)) if isinstance(f,dict) else str(f) for f in u["files"]}
BAD=re.compile(r"^(docs?|ci|chore|release|build|style|test|deps|bump)\b|release/|maintenance|^feat\(.*\): (add|support)",re.I)
pairs=[]
for (repo,n),r in rows.items():
    if not r["refs"] or BAD.search(r["title"]): continue
    size=r["additions"]+r["deletions"]
    if size<15 or size>800 or r["nontest_files"]==0: continue
    fb=files_of(repo,n)
    for o in map(int,r["refs"].split("|")):
        if (repo,o) not in rows: continue
        ro=rows[(repo,o)]
        if BAD.search(ro["title"]): continue
        fo=files_of(repo,o)
        ov=len(fb&fo)
        if ov==0: continue
        sc=ov+2*(r["cue_followup"]>0)+2*(r["cue_generalize"]+r["cue_widen"]+r["cue_narrow"]>0)+(r["cond_rem"]>0 and r["cond_add"]>0)+2*(r["moved_lines"]>=4)+(r["reverted"]>0 or ro["reverted"]>0)*2
        pairs.append(dict(repo=repo,later=n,orig=o,overlap=ov,score=sc,area=r["area"],later_title=r["title"],orig_title=ro["title"],
                          later_merged=r["merged_at"],orig_merged=ro["merged_at"],size=size))
print(len(pairs))
pairs.sort(key=lambda p:-p["score"])
json.dump(pairs,open("pairs.json","w"),indent=1)
c=collections.Counter(p["repo"] for p in pairs);print(c)
for p in pairs[:45]:
    print(f'{p["repo"].split("/")[1][:9]:9} {p["orig"]:>6}->{p["later"]:<6} s={p["score"]:<2} ov={p["overlap"]:<2} {p["area"][:10]:10} {p["orig_title"][:42]} || {p["later_title"][:48]}')
