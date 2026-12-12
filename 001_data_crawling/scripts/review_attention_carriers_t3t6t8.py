#!/usr/bin/env python3
"""D6-v2 stage 2: hand-adjudicated behaviour-carrier path set per repo, then
walk default-branch history on each carrier path and resolve the associated PR.

The carrier set below is NOT the output of a path-name regex. Every entry was
read at HEAD before being included; the `kind` column records the axis the
project forks the carrier along, and `note` records why a tempting path was
excluded. Known recall limit: GraphQL history(path:) does not follow renames,
so carriers that moved are undercounted.
"""
import json, subprocess, time, urllib.request, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "review_attention" / "carriers_t3t6t8"
OUT.mkdir(parents=True, exist_ok=True)

# kind: identity = forked along "who the counterpart is" (provider / model / model class)
#       shared   = one copy reaching every counterpart
#       other    = carrier forked along an axis that is not the counterpart
# ---------------------------------------------------------------------------
# T3 / T6 / T8 carriers (ROADMAP 1.8 typology). Hand-read at HEAD, same rules
# as the T1 spec. `kind` records the axis the project forks the carrier along:
#   identity = forked on who the counterpart is (provider / model / model family)
#   shared   = one copy reaching every run
#   other    = forked on an axis that is NOT the counterpart (role, tool, mode,
#              edit format, agent type, workflow)
#   mixed    = one file holding both a shared base and identity-forked variants
#   ui       = the behaviour-carrying text is typed by the end user and stored
#              outside the repository; what IS in the repo is only the field
#              declaration. These rows are counted but never enter the
#              within-PR attention analysis, because the carrier is not in the diff.
# ---------------------------------------------------------------------------
TYPE = {
  "run-llama/llama_index": "T3", "FoundationAgents/MetaGPT": "T3",
  "crewAIInc/crewAI": "T3", "microsoft/autogen": "T3",
  "langchain-ai/langchain": "T3", "OpenBMB/ChatDev": "T3",
  "assafelovic/gpt-researcher": "T8", "stanford-oval/storm": "T8",
  "vanna-ai/vanna": "T8",
  "FlowiseAI/Flowise": "T6", "langflow-ai/langflow": "T6",
}

CARRIERS = {
  "run-llama/llama_index": ("main", [
    ("llama-index-core/llama_index/core/prompts/default_prompt_selectors.py", "identity",
     "selects COHERE_* templates via is_cohere_model; provider-specific prompt set, "
     "silently None when the cohere package is absent"),
    ("llama-index-core/llama_index/core/prompts/default_prompts.py", "shared", "default prompt text"),
    ("llama-index-core/llama_index/core/prompts/chat_prompts.py", "other", "forked on chat vs completion API shape"),
    ("llama-index-core/llama_index/core/agent/react/prompts.py", "other", "forked on agent loop type"),
    ("llama-index-core/llama_index/core/agent/workflow/prompts.py", "other", "forked on agent loop type"),
  ]),
  "FoundationAgents/MetaGPT": ("main", [
    ("metagpt/prompts", "other", "one prompt module per ROLE: product_manager, sales, architect, team_leader, swe_agent, ..."),
    ("metagpt/roles", "other", "role classes carrying profile/goal/constraints/instruction text"),
  ]),
  "crewAIInc/crewAI": ("main", [
    ("lib/crewai/src/crewai/utilities/prompts.py", "shared", "prompt assembly"),
    ("lib/crewai/src/crewai/translations/en.json", "shared", "the prompt slices themselves"),
  ]),
  "microsoft/autogen": ("main", [
    ("python/packages/autogen-agentchat/src/autogen_agentchat/teams/_group_chat/_magentic_one/_prompts.py",
     "other", "forked on team/orchestrator type"),
    ("python/packages/autogen-ext/src/autogen_ext/agents/web_surfer/_prompts.py", "other", "forked on agent type"),
  ]),
  "langchain-ai/langchain": ("master", [
    ("libs/core/langchain_core/prompts", "shared", "prompt template machinery shared by every integration"),
  ]),
  "OpenBMB/ChatDev": ("main", [
    ("yaml_instance", "other", "workflow YAML carrying the role prompts; forked on scenario. "
     "NOTE: the CompanyConfig/RoleConfig.json layout described in the ChatDev paper is "
     "NOT present at HEAD -- searched and not found, recall unknown"),
    ("yaml_template", "other", "workflow template"),
  ]),
  "assafelovic/gpt-researcher": ("main", [
    ("gpt_researcher/prompts.py", "mixed",
     "ONE file holding the shared PromptFamily base AND model-specific subclasses "
     "GranitePromptFamily / Granite3PromptFamily / Granite33PromptFamily, chosen by "
     "get_prompt_family() over a closed PromptFamilyEnum with a default fallback"),
  ]),
  "stanford-oval/storm": ("main", [
    ("knowledge_storm/storm_wiki/modules", "other", "forked on pipeline stage; prompt text inline in modules"),
    ("knowledge_storm/collaborative_storm/modules", "other", "forked on pipeline stage"),
  ]),
  "vanna-ai/vanna": ("main", [
    ("src/vanna/core/system_prompt", "shared", "base.py + default.py system prompt"),
  ]),
  "FlowiseAI/Flowise": ("main", [
    ("packages/components/nodes/prompts", "ui",
     "node definitions declaring a `template` string field with rows/placeholder: the prompt "
     "text is typed by the end user and persisted in the DB, never in the repo"),
    ("packages/components/src/followUpPrompts.ts", "shared", "built-in follow-up prompt text"),
  ]),
  "langflow-ai/langflow": ("main", [
    ("src/backend/base/langflow/base/prompts", "ui", "prompt field machinery; user supplies the text"),
    ("src/backend/base/langflow/initial_setup/starter_projects", "ui", "starter flows shipped as data"),
  ]),
}

QUERY = """
query($owner:String!,$name:String!,$ref:String!,$path:String!,$cursor:String,$n:Int!){
  rateLimit{ cost remaining }
  repository(owner:$owner,name:$name){
    ref(qualifiedName:$ref){ target{ ... on Commit {
      history(first:$n, path:$path, after:$cursor){
        pageInfo{ hasNextPage endCursor }
        nodes{ oid committedDate
          associatedPullRequests(first:2){ nodes{ number merged mergedAt repository{ nameWithOwner } } } }
      } } }
    }
  }
}
"""

TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

def post(q, variables):
    body = json.dumps({"query": q, "variables": variables}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json",
                 "User-Agent": "d6-carriers"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def page(owner, name, branch, path, cursor, n):
    """One history page; shrink n on a server-side timeout."""
    for size in [n, 50, 25, 10, 5]:
        for t in range(3):
            try:
                d = post(QUERY, {"owner": owner, "name": name,
                                 "ref": f"refs/heads/{branch}", "path": path,
                                 "cursor": cursor, "n": size})
                if "data" not in d or d["data"] is None:
                    raise RuntimeError(json.dumps(d.get("errors", d))[:160])
                hist = d["data"]["repository"]["ref"]["target"]["history"]
                return hist, size
            except Exception as e:
                m = str(e)[:90]
                if "502" in m or "504" in m or "timed out" in m.lower():
                    break
                print(f"      retry {t+1} n={size}: {m}", flush=True)
                time.sleep(3 * (t + 1))
        print(f"      shrinking below n={size}", flush=True)
    return None, 0


OUTF = OUT / "carrier_commits.jsonl"
DONE = OUT / "paths.done"
done_paths = set(DONE.read_text().splitlines()) if DONE.exists() else set()

fh = OUTF.open("a")
dfh = DONE.open("a")
rows = [json.loads(l) for l in OUTF.open()] if OUTF.exists() else []
for repo, (branch, specs) in CARRIERS.items():
    owner, name = repo.split("/")
    if not specs:
        print(f"{repo}: NO CARRIER FOUND BY THIS SEARCH (recall unknown)", flush=True)
        continue
    for path, kind, note in specs:
        key = f"{repo}\t{path}"
        if key in done_paths:
            print(f"  skip {repo} {path} (done)", flush=True)
            continue
        cursor, n, size, npages = None, 0, 100, 0
        while True:
            hist, size = page(owner, name, branch, path, cursor, size)
            if hist is None:
                print(f"  !! {repo} {path}: unrecoverable, recorded as partial", flush=True)
                break
            for c in hist["nodes"]:
                prs = [p for p in c["associatedPullRequests"]["nodes"]
                       if p["merged"] and p["repository"]["nameWithOwner"] == repo]
                row = {"repo": repo, "carrier_path": path, "kind": kind, "note": note, "atype": TYPE.get(repo, "?"),
                       "oid": c["oid"], "committedDate": c["committedDate"],
                       "pr": prs[0]["number"] if prs else None,
                       "pr_mergedAt": prs[0]["mergedAt"] if prs else None}
                rows.append(row)
                fh.write(json.dumps(row, separators=(",", ":")) + "\n")
                n += 1
            fh.flush()
            if not hist["pageInfo"]["hasNextPage"]:
                dfh.write(key + "\n"); dfh.flush()
                break
            cursor = hist["pageInfo"]["endCursor"]
            npages += 1
            if npages >= 3:
                print(f"    (stopped at {n} commits: page cap)", flush=True)
                dfh.write(key + "\n"); dfh.flush()
                break
            time.sleep(2.5)
        print(f"  {repo} {path} [{kind}]: {n} commits", flush=True)
        time.sleep(2.5)
fh.close(); dfh.close()

by_repo = collections.Counter(r["repo"] for r in rows)
prs = collections.defaultdict(set)
for r in rows:
    if r["pr"]:
        prs[r["repo"]].add(r["pr"])
print("\n=== carrier commits / distinct carrier PRs per repo ===")
for repo in CARRIERS:
    print(f"{repo:32s} commits={by_repo.get(repo,0):5d}  prs={len(prs.get(repo,set())):5d}")
print("TOTAL distinct carrier PRs:", sum(len(v) for v in prs.values()))
