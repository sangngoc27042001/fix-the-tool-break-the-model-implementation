import json,sys,subprocess,re,csv
R="./"
pop={ (r['repo'],r['pr_number']):r for r in csv.DictReader(open("population_prs.csv"))}
def sha_for(repo,pr):
    g="raw/repos/"+repo.replace('/','_')+".git"
    o=subprocess.run(["git","-C",g,"log","--all","--format=%h","--grep=(#%s)$"%pr,"-n1"],capture_output=True,text=True).stdout.strip()
    return g,o
COND=re.compile(r'\b(if|else|match|when|unless|\?\?|===|!==|&&|\|\||includes|startsWith|cfg|case|instanceof)\b|=>\s*\{?\s*$')
def lines(diff,sign,n=14,skiptests=True):
    out=[];cur=''
    for l in diff.split('\n'):
        if l.startswith('diff --git'): cur=l
        if skiptests and re.search(r'test|spec|\.md',cur): continue
        if l.startswith(sign) and not l.startswith(sign*3) and COND.search(l) and len(l.strip())>8:
            out.append(l[:150])
    return out[:n]
def show(repo,orig,gen,n=12):
    g,sh=sha_for(repo,orig)
    print("="*100); print(repo,"ORIG #%s"%orig,sh, pop.get((repo,orig),{}).get('pr_title'),pop.get((repo,orig),{}).get('merged_at'))
    print("      GEN  #%s"%gen,pop.get((repo,gen),{}).get('pr_title'),pop.get((repo,gen),{}).get('merged_at'))
    if sh:
        od=subprocess.run(["git","-C",g,"show","--format=","-U0",sh],capture_output=True,text=True).stdout
        print(" ORIG files:",re.findall(r'^diff --git a/(\S+)',od,re.M)[:6])
        print(" ORIG added cond-lines:"); [print("   ",l) for l in lines(od,'+',n)]
        print(" ORIG removed cond-lines:"); [print("   ",l) for l in lines(od,'-',6)]
    d=json.load(open("diffs/%s__%s.json"%(repo.replace('/','__'),gen)))
    print(" GEN files:",d['files_in_diff'][:6])
    print(" GEN added cond-lines:"); [print("   ",l) for l in lines(d['diff'],'+',n)]
    print(" GEN removed cond-lines:"); [print("   ",l) for l in lines(d['diff'],'-',n)]
if __name__=="__main__":
    show(sys.argv[1],sys.argv[2],sys.argv[3])
