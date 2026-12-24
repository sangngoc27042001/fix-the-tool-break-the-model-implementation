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
OUT = ROOT / "data" / "review_attention" / "carriers"
OUT.mkdir(parents=True, exist_ok=True)

# kind: identity = forked along "who the counterpart is" (provider / model / model class)
#       shared   = one copy reaching every counterpart
#       other    = carrier forked along an axis that is not the counterpart
CARRIERS = {
  "anomalyco/opencode": ("dev", [
    ("packages/core/src/plugin/system-prompt", "identity", "6 per-provider .txt: anthropic/gpt/gpt-6.2/gpt-astra/meta/trinity"),
    ("packages/core/src/session/runner/prompt/system.txt", "shared", "16 lines, reaches every provider"),
    ("packages/core/src/tool/patch.txt", "shared", "tool instruction text"),
    ("packages/core/src/tool/patch-grammar.txt", "shared", "tool instruction text"),
    ("packages/core/src/tool/todowrite.txt", "shared", "tool instruction text"),
    ("packages/core/src/plugin/goal", "shared", "continuation/judge/kickoff/reminder .txt"),
    ("packages/core/src/plugin/command", "shared", "automation/initialize/review .txt"),
  ]),
  "openai/codex": ("main", [
    ("codex-rs/core/gpt_5_1_prompt.md", "identity", "331 lines, opens 'You are GPT-5.1 running in the Codex CLI'"),
    ("codex-rs/core/gpt_5_2_prompt.md", "identity", "per-model system prompt"),
    ("codex-rs/core/gpt_5_codex_prompt.md", "identity", "per-model system prompt"),
    ("codex-rs/core/gpt-5.1-codex-max_prompt.md", "identity", "per-model system prompt"),
    ("codex-rs/core/gpt-5.2-codex_prompt.md", "identity", "80 lines, 'You are Codex, based on GPT-5'"),
    ("codex-rs/core/src/context", "shared", "*_instructions.rs context fragments"),
  ]),
  "aaif-goose/goose": ("main", [
    ("crates/goose/src/prompts", "mixed", "system.md shared; tiny_model_system.md forks on model capability class; subagent_system/permission_judge fork on role"),
    ("crates/oi-kit-context-management/src/prompts", "shared", "compaction prompts"),
    ("crates/oi-kit-local-inference/src/prompts", "identity", "tiny_model_system.md under the local-inference crate"),
    ("crates/goose/src/prompt_template.rs", "shared", "renderer that selects the template"),
  ]),
  "QwenLM/qwen-code": ("main", [
    ("packages/core/src/core/prompts.ts", "identity", "intra-file branches on model family: /qwen[^-]*-coder/i, coder-model, qwen-vl, Gemma 4 tool-call form"),
    ("packages/core/src/core/prompt-context-order.ts", "shared", "assembly order of the prompt"),
  ]),
  "google-gemini/gemini-cli": ("main", [
    ("packages/core/src/core/prompts.ts", "shared", "no per-model branch located at HEAD"),
    ("packages/core/src/prompts", "shared", "snippets.ts / snippets.legacy.ts / prompt-registry.ts"),
  ]),
  "Aider-AI/aider": ("main", [
    ("aider/coders/base_prompts.py", "shared", "CoderPrompts base class"),
    ("aider/coders/editblock_prompts.py", "other", "forked on EDIT FORMAT, not on counterpart"),
    ("aider/coders/udiff_prompts.py", "other", "edit format"),
    ("aider/coders/udiff_simple_prompts.py", "other", "edit format"),
    ("aider/coders/wholefile_prompts.py", "other", "edit format"),
    ("aider/coders/patch_prompts.py", "other", "edit format"),
    ("aider/coders/editblock_fenced_prompts.py", "other", "edit format"),
    ("aider/coders/editblock_func_prompts.py", "other", "edit format"),
    ("aider/coders/wholefile_func_prompts.py", "other", "edit format"),
    ("aider/coders/single_wholefile_func_prompts.py", "other", "edit format"),
    ("aider/coders/editor_diff_fenced_prompts.py", "other", "edit format"),
    ("aider/coders/editor_editblock_prompts.py", "other", "edit format"),
    ("aider/coders/editor_whole_prompts.py", "other", "edit format"),
    ("aider/coders/architect_prompts.py", "other", "role"),
    ("aider/coders/ask_prompts.py", "other", "role"),
    ("aider/coders/context_prompts.py", "other", "role"),
    ("aider/coders/help_prompts.py", "other", "role"),
    ("aider/prompts.py", "shared", "commit-message and repo-level prompts"),
    ("aider/watch_prompts.py", "shared", "watch-mode prompts"),
  ]),
  "cline/cline": ("main", [
    ("sdk/packages/shared/src/prompt/system", "other", "act.ts / yolo.ts forked on MODE, not counterpart"),
    ("sdk/packages/shared/src/prompt/cline.ts", "shared", "prompt assembly"),
    ("sdk/packages/shared/src/prompt/format.ts", "shared", "prompt formatting"),
    ("apps/vscode/src/core/prompts", "shared", "responses.ts"),
  ]),
  "RooCodeInc/Roo-Code": ("main", [
    ("src/core/prompts/system.ts", "shared", "system prompt assembly"),
    ("src/core/prompts/sections", "other", "forked on SECTION (capabilities/rules/objective/modes)"),
    ("src/core/prompts/tools", "other", "forked on TOOL, one file per native tool"),
    ("src/core/prompts/responses.ts", "shared", "reply-parsing text"),
  ]),
  "charmbracelet/crush": ("main", [
    ("internal/agent/prompts.go", "shared", "prompt assembly in Go"),
    ("internal/agent/templates", "other", "agent_*_tool.md / summary.md / title.md, forked on TOOL and task"),
    ("internal/agent/tools", "other", "one .md per tool"),
  ]),
  "continuedev/continue": ("main", [
    ("core/llm/defaultSystemMessages.ts", "shared", "global default system messages"),
    ("core/tools/systemMessageTools", "shared", "tool-call text and its parser"),
    ("core/edit/lazy/prompts.ts", "shared", "edit prompts"),
    ("core/nextEdit/templating/NextEditPromptEngine.ts", "shared", "next-edit prompt engine"),
  ]),
  "Kilo-Org/kilocode": ("main", [
    ("packages/kilo-memory/src/prompts", "other", "4 .txt forked on FUNCTION (digest/recall/save/consolidation)"),
    ("packages/core/src/session/prompt.ts", "shared", "session prompt assembly"),
    ("packages/core/src/instruction-context.ts", "shared", "instruction context"),
  ]),
  # OpenHands: HEAD tree holds only the frontend/desktop app (src/, electron/).
  # `.agents/skills/*` are repo-to-agent instruction files, not harness-own prompts.
  # Code search for "You are OpenHands" returns 0 hits on the default branch.
  # => not found by this search; recall unknown. Kept as an explicit empty entry.
  "OpenHands/OpenHands": ("main", []),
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
        cursor, n, size = None, 0, 100
        while True:
            hist, size = page(owner, name, branch, path, cursor, size)
            if hist is None:
                print(f"  !! {repo} {path}: unrecoverable, recorded as partial", flush=True)
                break
            for c in hist["nodes"]:
                prs = [p for p in c["associatedPullRequests"]["nodes"]
                       if p["merged"] and p["repository"]["nameWithOwner"] == repo]
                row = {"repo": repo, "carrier_path": path, "kind": kind, "note": note,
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
            time.sleep(0.25)
        print(f"  {repo} {path} [{kind}]: {n} commits", flush=True)
        time.sleep(0.2)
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
