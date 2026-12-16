import json,sys,subprocess,re,csv
pop={ (r['repo'],r['pr_number']):r for r in csv.DictReader(open("population_prs.csv"))}
def filt(diff,n,skip=r'(test|spec|\.md|\.lock|\.snap|changeset|\.responses|\.json)'):
    out=[];keep=True
    for l in diff.split('\n'):
        if l.startswith('diff --git'):
            keep=not re.search(skip,l,re.I); 
            if keep: out.append(l.split(' b/')[-1].join(['## ','']))
            continue
        if not keep or l.startswith(('index','---','+++','new file','deleted file')): continue
        out.append(l[:160])
    return '\n'.join(out[:n])
repo,orig,gen,no,ng=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
g="raw/repos/"+repo.replace('/','_')+".git"
if re.fullmatch(r'\d+',orig):
    sh=subprocess.run(["git","-C",g,"log","--all","--format=%h","--grep=(#%s)$"%orig,"-n1"],capture_output=True,text=True).stdout.strip()
else: sh=orig
print("#"*90)
print("ORIG",repo,orig,sh,pop.get((repo,orig),{}).get('pr_title'))
print(subprocess.run(["git","-C",g,"show","-s","--format=%ci | %s",sh],capture_output=True,text=True).stdout.strip())
od=subprocess.run(["git","-C",g,"show","--format=","-U1",sh],capture_output=True,text=True).stdout
print(filt(od,no))
d=json.load(open("diffs/%s__%s.json"%(repo.replace('/','__'),gen)))
print("-"*40,"GEN",gen,pop.get((repo,gen),{}).get('pr_title'),pop.get((repo,gen),{}).get('merged_at'))
print(filt(d['diff'],ng))
