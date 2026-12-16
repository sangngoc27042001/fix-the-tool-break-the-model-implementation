import json,re,subprocess,sys,collections
R="001_data_crawling/data/"
cards=json.load(open("/private/tmp/claude-501/s/547073679305/scratchpad/mine/all_cards.json"))
out={}
for c in cards:
    if c['is_generalization']!='yes' and c['id'] not in('C11','C13','C22','C30','C34'): pass
    repo=c['repo']; pr=re.sub(r'.*#','',str(c['pr']))
    f=f"{R}diffs/{repo.replace('/','__')}__{pr}.json"
    try: d=json.load(open(f))
    except Exception as e: continue
    diff=d['diff']
    rem=[l[1:].strip() for l in diff.split('\n') if l.startswith('-') and not l.startswith('---')]
    rem=[l for l in rem if len(l)>=35 and not l.startswith(('//','*','#','import'))]
    out[c['id']]=(repo,pr,rem[:6])
json.dump(out,open("/private/tmp/claude-501/s/078483366594/scratchpad/w/rem.json","w"))
print(len(out))
