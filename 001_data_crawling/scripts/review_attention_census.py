#!/usr/bin/env python3
"""D6-v2 stage 1: census of every merged PR in the 12 crawled repos, with
aggregate review-attention counts (reviews / reviewThreads / issue comments),
churn, changedFiles, mergeCommit oid and reviewDecision.

Page size adapts downward on 502 (GitHub times out aggregate counts on wide pages).
Writes one JSONL per repo under data/review_attention/census/, plus a .done marker
so the script is idempotent and resumable.
"""
import json, subprocess, time, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "review_attention" / "census"
OUT.mkdir(parents=True, exist_ok=True)

# smallest first, so partial results are usable early
REPOS = [
    ("Aider-AI", "aider"), ("charmbracelet", "crush"), ("continuedev", "continue"),
    ("RooCodeInc", "Roo-Code"), ("cline", "cline"), ("aaif-goose", "goose"),
    ("google-gemini", "gemini-cli"), ("Kilo-Org", "kilocode"), ("OpenHands", "OpenHands"),
    ("QwenLM", "qwen-code"), ("anomalyco", "opencode"), ("openai", "codex"),
]

QUERY = """
query($owner:String!,$name:String!,$cursor:String,$n:Int!){
  rateLimit{ cost remaining resetAt }
  repository(owner:$owner,name:$name){
    pullRequests(states:MERGED, first:$n, after:$cursor, orderBy:{field:CREATED_AT,direction:ASC}){
      pageInfo{ hasNextPage endCursor }
      nodes{
        number createdAt mergedAt changedFiles additions deletions
        author{ login } mergeCommit{ oid } reviewDecision
        reviews{ totalCount } reviewThreads{ totalCount } comments{ totalCount }
      }
    }
  }
}
"""

TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

# optional shard: `script.py 0 3` processes repos 0,3,6,... so several workers
# can run side by side. The .done markers keep each worker idempotent.
import sys
if len(sys.argv) == 3:
    _i, _k = int(sys.argv[1]), int(sys.argv[2])
    REPOS = [r for n, r in enumerate(REPOS) if n % _k == _i]
    print(f"shard {_i}/{_k}: {[f'{o}/{n}' for o, n in REPOS]}", flush=True)


def post(variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + TOKEN,
                 "Content-Type": "application/json",
                 "User-Agent": "d6-review-attention-census"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def fetch_page(owner, name, cursor, n):
    """Return (data, page_size_used). Halves n on server-side timeout."""
    sizes = [n, 50, 25, 10]
    for size in sizes:
        for t in range(4):
            try:
                d = post({"owner": owner, "name": name, "cursor": cursor, "n": size})
                if "errors" in d and not (d.get("data") or {}).get("repository"):
                    raise RuntimeError(json.dumps(d["errors"])[:200])
                return d, size
            except Exception as e:
                msg = str(e)[:130]
                if "502" in msg or "timeout" in msg.lower() or "504" in msg:
                    break  # drop to a smaller page
                time.sleep(4 * (t + 1))
                print(f"    retry {t+1} n={size}: {type(e).__name__} {msg}", flush=True)
        print(f"    page too wide at n={size}, shrinking", flush=True)
    raise SystemExit(f"gave up on {owner}/{name} cursor={cursor}")


total_pts = 0
for owner, name in REPOS:
    tag = f"{owner}_{name}"
    if (OUT / f"{tag}.done").exists():
        print(f"skip {owner}/{name} (done)", flush=True)
        continue
    cursor, n, pages, size = None, 0, 0, 100
    t0 = time.time()
    with (OUT / f"{tag}.jsonl").open("w") as fh:
        while True:
            d, size = fetch_page(owner, name, cursor, size)
            rl = d["data"]["rateLimit"]
            total_pts += rl["cost"]
            conn = d["data"]["repository"]["pullRequests"]
            for node in conn["nodes"]:
                node["_repo"] = f"{owner}/{name}"
                fh.write(json.dumps(node, separators=(",", ":")) + "\n")
            n += len(conn["nodes"]); pages += 1
            if pages % 25 == 0:
                print(f"  {owner}/{name}: {n} PRs / {pages} pages / n={size} / "
                      f"rl={rl['remaining']} / {time.time()-t0:.0f}s", flush=True)
            if not conn["pageInfo"]["hasNextPage"]:
                break
            cursor = conn["pageInfo"]["endCursor"]
            if rl["remaining"] < 200:
                print(f"  low quota ({rl['remaining']}), sleeping 300s", flush=True)
                time.sleep(300)
            time.sleep(0.3)
    (OUT / f"{tag}.done").write_text(str(n))
    print(f"DONE {owner}/{name}: {n} merged PRs, {pages} pages, {time.time()-t0:.0f}s", flush=True)

print(f"ALL DONE. points consumed this run: {total_pts}", flush=True)
