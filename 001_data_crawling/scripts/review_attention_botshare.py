#!/usr/bin/env python3
"""D6-v2: per-repo share of review activity produced by project-deployed AI
reviewers, measured on a recent window of merged PRs.

Repo-level pagination with review authors inlined is ~1 rate-limit point per
100 PRs, two orders of magnitude cheaper than per-PR queries, so this covers a
wide window cheaply. The window is the most RECENT merged PRs, which is a
recency-biased sample of each repo's history -- reported as such.
"""
import json, subprocess, time, urllib.request, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "review_attention" / "botshare"
OUT.mkdir(parents=True, exist_ok=True)
PAGES = int(sys.argv[1]) if len(sys.argv) > 1 else 6

# T1 = coding-agent harness (depth layer); T3/T6/T8 = breadth layer.
# Denominators are reported per layer and never pooled.
REPOS_BY_TYPE = {
    "T1": ["openai/codex", "anomalyco/opencode", "QwenLM/qwen-code", "OpenHands/OpenHands",
           "Kilo-Org/kilocode", "google-gemini/gemini-cli", "aaif-goose/goose", "cline/cline",
           "RooCodeInc/Roo-Code", "continuedev/continue", "charmbracelet/crush", "Aider-AI/aider"],
    "T3": ["langchain-ai/langchain", "run-llama/llama_index", "crewAIInc/crewAI",
           "microsoft/autogen", "FoundationAgents/MetaGPT", "OpenBMB/ChatDev"],
    "T8": ["assafelovic/gpt-researcher", "vanna-ai/vanna", "stanford-oval/storm"],
    "T6": ["langflow-ai/langflow", "FlowiseAI/Flowise"],
}
REPO_TYPE = {r: t for t, rs in REPOS_BY_TYPE.items() for r in rs}
REPOS = [r for rs in REPOS_BY_TYPE.values() for r in rs]

QUERY = """
query($owner:String!,$name:String!,$cursor:String,$n:Int!){
  rateLimit{ cost remaining }
  repository(owner:$owner,name:$name){
    pullRequests(states:MERGED, first:$n, after:$cursor, orderBy:{field:CREATED_AT,direction:DESC}){
      pageInfo{ hasNextPage endCursor }
      nodes{ number mergedAt
        reviews(first:50){ totalCount nodes{ author{ login } state } }
        reviewThreads(first:50){ totalCount nodes{ path
          comments(first:1){ nodes{ author{ login } } } } } }
    }
  }
}
"""
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

def post(v):
    body = json.dumps({"query": QUERY, "variables": v}).encode()
    r = urllib.request.Request("https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json",
                 "User-Agent": "d6-botshare"})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.loads(f.read())

for repo in REPOS:
    owner, name = repo.split("/")
    path = OUT / f"{owner}_{name}.jsonl"
    if path.exists():
        print(f"skip {repo}"); continue
    cursor, n, size = None, 0, 100
    with path.open("w") as fh:
        for _ in range(PAGES):
            d = hist = None
            for sz in [size, 50, 25]:
                for t in range(3):
                    try:
                        d = post({"owner": owner, "name": name, "cursor": cursor, "n": sz})
                        hist = d["data"]["repository"]["pullRequests"]; size = sz
                        break
                    except Exception as e:
                        m = str(e)[:80]
                        if any(x in m for x in ("502", "504", "403")):
                            time.sleep(10); continue
                        print(f"   {m}"); time.sleep(5)
                if hist: break
            if not hist:
                print(f"  !! {repo}: page failed, stopping early"); break
            for node in hist["nodes"]:
                node["_repo"] = repo
                node["_atype"] = REPO_TYPE[repo]
                fh.write(json.dumps(node, separators=(",", ":")) + "\n")
            n += len(hist["nodes"])
            if not hist["pageInfo"]["hasNextPage"]: break
            cursor = hist["pageInfo"]["endCursor"]
            time.sleep(0.4)
    print(f"DONE {repo}: {n} most-recent merged PRs", flush=True)
