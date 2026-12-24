"""Acquire immutable public source archives selected from connector PR metadata."""
import concurrent.futures, hashlib, io, json, tarfile
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = Path('/tmp/ac-pilot-A')
TASKS = [('QwenLM/qwen-code',3315,'head_sha'),('QwenLM/qwen-code',3590,'base_sha'),
         ('QwenLM/qwen-code',3590,'head_sha'),('QwenLM/qwen-code',3682,'head_sha'),
         ('QwenLM/qwen-code',3882,'head_sha'),('anomalyco/opencode',2633,'head_sha'),
         ('anomalyco/opencode',2780,'base_sha'),('anomalyco/opencode',2780,'head_sha')]

def get(task):
    repo,n,side=task
    pr=json.loads((HERE/'evidence'/f'{repo.replace("/","_")}__{n}__pr.json').read_text())['pull_request']
    sha=pr[side]; dest=ROOT/f'{repo.split("/")[1]}-{n}-{side.split("_")[0]}'
    url=f'https://codeload.github.com/{repo}/tar.gz/{sha}'
    if not dest.exists():
        data=urlopen(Request(url,headers={'User-Agent':'research-reproduction-pilot'}),timeout=120).read()
        staging=ROOT/f'extract-{sha}';staging.mkdir(parents=True,exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as tf:tf.extractall(staging,filter='data')
        children=list(staging.iterdir());assert len(children)==1
        children[0].rename(dest);staging.rmdir()
        archive_sha=hashlib.sha256(data).hexdigest()
    else:archive_sha='cached'
    return dict(repo=repo,pr=n,side=side,sha=sha,path=str(dest),url=url,archive_sha256=archive_sha)

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records=list(pool.map(get,TASKS))
    (HERE/'sources.json').write_text(json.dumps(records,indent=2)+'\n')
    for r in records:print(r['path'],r['sha'],flush=True)
