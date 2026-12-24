import json,subprocess,csv,re,collections
R="001_data_crawling/data/"
W="/private/tmp/claude-501/s/078483366594/scratchpad/w/"
rem=json.load(open(W+"rem.json"))
cards={c['id']:c for c in json.load(open("/private/tmp/claude-501/s/547073679305/scratchpad/mine/all_cards.json"))}
merged={}
for r in csv.DictReader(open(R+"population_prs.csv")):
    merged[(r['repo'],r['pr_number'])]=r['merged_at']
res={}
for cid,(repo,pr,lines) in rem.items():
    c=cards[cid]
    if c['is_generalization']!='yes': continue
    m=merged.get((repo,pr))
    g=R+"raw/repos/"+repo.replace('/','_')+".git"
    votes=collections.Counter(); info={}
    for l in lines:
        try:
            o=subprocess.run(["git","-C",g,"log","-S"+l,"--before="+m,"--format=%h|%ci|%s"],capture_output=True,text=True,timeout=120).stdout.strip().split('\n')
        except Exception as e: continue
        o=[x for x in o if x]
        if o:
            # oldest introducing commit = last line
            votes[o[-1]]+=1
    res[cid]=votes.most_common(3)
    print(cid,repo,pr,m[:10],c['condition_kind'])
    for v,n in votes.most_common(3): print("   ",n,v[:150])
json.dump(res,open(W+"origins.json","w"))
