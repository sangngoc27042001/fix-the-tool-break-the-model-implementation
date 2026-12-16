"""Compute cheap features for every population PR (read-only on the crawled data)."""
import json, re, csv, glob, os, collections, sys
DATA = "/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/001_data_crawling/data"
OUT = "/private/tmp/claude-501/s/547073679305/scratchpad/mine"

units = {}
for p in glob.glob(f"{DATA}/units/*.json"):
    u = json.load(open(p))
    units[(u["repo"], u["pr_number"])] = u
print("units", len(units))

reverted = collections.defaultdict(list)   # (repo, pr) -> list of revert commit titles
for line in open(f"{DATA}/git_reverts.jsonl"):
    r = json.loads(line)
    for n in r.get("reverted_pr_nums", []):
        reverted[(r["repo"], int(n))].append(r["title"])
print("reverted PRs", len(reverted))

REF = re.compile(r"(?:(?<![\w/])#(\d{2,6})\b)|(?:github\.com/([\w.-]+/[\w.-]+)/pull/(\d+))")
CUES = {
 "generalize": r"\b(consolidat|unif(y|ies|ied)|centrali[sz]|generali[sz]|dedup|de-dup|single source of truth|common helper|shared (helper|util|function|module|code)|extract(s|ed)? (a |the )?(helper|function|util)|move[sd]? (the |this )?\w+ (to|into) (a )?(shared|common)|lift)",
 "followup":   r"\b(follow[- ]?up|follows (up )?#|same (bug|issue|problem|root cause|fix|class of)|similar to #|like #\d+|as in #\d+|previous(ly)? fix|earlier fix|partial fix|incomplete (fix|solution)|only handled|did(n't| not) (cover|handle)|missed|regression|re-?introduc|broke[n]? (by|in)|again)",
 "widen":      r"\b(also (apply|applies|affect|affects|need|needs)|extend(s|ed)? (to|the)|broaden|widen|more (general|generic)|instead of (only|just|hard-?coding)|not just|any provider|all providers|every provider|generic(ally)?)",
 "narrow":     r"\b(too (broad|aggressive|wide|general)|over-?match|false positive|only (for|when|on)|restrict(s|ed)? to|scope[sd]? (down|to)|narrow)",
}
CUE_RE = {k: re.compile(v, re.I) for k, v in CUES.items()}
COND = re.compile(r"(\bif\b|\belse if\b|\belif\b|\bswitch\b|\bcase\b|\bmatch\b|\bwhen\b|&&|\|\||\bunless\b)")
CONDLIT = re.compile(r"(includes\(|startsWith\(|endsWith\(|\.test\(|HasPrefix|HasSuffix|Contains\(|\.contains\(|starts_with|ends_with|=== ?['\"]|== ?['\"]|\bin \[|new Set\(\[|\[(['\"][^'\"]+['\"],\s*){2,})")
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|e2e|integration-tests?)(/|$)|\.(test|spec)\.|_test\.(go|py|rs)$|/test_")
AREAS = [
 ("provider-api", r"provider|openai|anthropic|gemini|mistral|cerebras|ollama|bedrock|azure|deepseek|dashscope|llm|model|api[- ]?(key|compat)|reasoning|stream|chunk|tool[_ -]?call|sse|schema"),
 ("security-permission", r"sandbox|permission|approv|allowlist|denylist|security|secur|shell|command|injection|trust|policy|git[_ ]?config|escape|sanitiz"),
 ("platform-os", r"windows|win32|macos|darwin|linux|wsl|powershell|path separator|\bpath\b|unicode|encoding|crlf|terminal|tty|pty"),
 ("ui-surface", r"\bui\b|tui|vscode|ide\b|webview|css|render|theme|button|dialog|react|ink\b|frontend|web app|cli flag|keybind|display|layout"),
 ("config-settings", r"config|setting|env(ironment)? var|flag|toml|yaml|json5?|default"),
 ("context-memory", r"context|compact|compress|summar|history|memory|token|truncat|session|checkpoint"),
 ("mcp-tools", r"\bmcp\b|tool|extension|plugin|skill|hook|agent"),
 ("auth-network", r"auth|oauth|login|token expir|proxy|timeout|retry|rate.?limit|network|ssl|cert"),
]
AREA_RE = [(n, re.compile(p, re.I)) for n, p in AREAS]

def split_diff(text):
    files, cur, name = {}, [], None
    for line in text.split("\n"):
        if line.startswith("diff --git "):
            if name is not None: files[name] = cur
            m = re.match(r"diff --git a/(.*) b/(.*)$", line)
            name = m.group(2) if m else line
            cur = []
        else:
            cur.append(line)
    if name is not None: files[name] = cur
    return files

def norm(l): return re.sub(r"\s+", " ", l.strip())

rows = []
pop_by_repo = collections.defaultdict(dict)
for (repo, n), u in units.items(): pop_by_repo[repo][n] = u["merged_at"]

for (repo, n), u in units.items():
    try: d = json.load(open(f"{DATA}/diffs/{repo.replace('/','__')}__{n}.json"))
    except Exception: continue
    text = d.get("diff") or ""
    files = split_diff(text)
    rem_by_file, add_by_file = {}, {}
    nontest_files = [f for f in files if not TEST.search(f)]
    cond_rem = cond_add = lit_rem = lit_add = 0
    for f, lines in files.items():
        if TEST.search(f): continue
        rem, add = set(), set()
        for l in lines:
            if l.startswith("-") and not l.startswith("---"):
                s = norm(l[1:]); 
                if len(s) >= 25: rem.add(s)
                if COND.search(l): cond_rem += 1
                if CONDLIT.search(l): lit_rem += 1
            elif l.startswith("+") and not l.startswith("+++"):
                s = norm(l[1:]); 
                if len(s) >= 25: add.add(s)
                if COND.search(l): cond_add += 1
                if CONDLIT.search(l): lit_add += 1
        rem_by_file[f], add_by_file[f] = rem, add
    moved = set()
    for fa, rem in rem_by_file.items():
        for fb, add in add_by_file.items():
            if fa != fb: moved |= (rem & add)
    text_all = (u["pr_title"] or "") + "\n" + (u["pr_body"] or "")
    cues = {k: len(rx.findall(text_all)) for k, rx in CUE_RE.items()}
    # references to earlier same-repo population PRs
    refs = set()
    for m in REF.finditer(text_all):
        if m.group(1): rn = int(m.group(1)); rr = repo
        else: rr, rn = m.group(2), int(m.group(3))
        if rr.lower() == repo.lower() and rn != n and rn in pop_by_repo[repo] and pop_by_repo[repo][rn] < u["merged_at"]:
            refs.add(rn)
    paths = " ".join(files.keys())
    area_text = (u["pr_title"] or "") + " " + paths
    areas = [a for a, rx in AREA_RE if rx.search(area_text)]
    rows.append(dict(repo=repo, pr=n, title=u["pr_title"], merged_at=u["merged_at"],
        additions=u["additions"], deletions=u["deletions"], files=len(files), nontest_files=len(nontest_files),
        moved_lines=len(moved), cond_rem=cond_rem, cond_add=cond_add, lit_rem=lit_rem, lit_add=lit_add,
        cue_generalize=cues["generalize"], cue_followup=cues["followup"], cue_widen=cues["widen"], cue_narrow=cues["narrow"],
        refs="|".join(map(str, sorted(refs))), n_refs=len(refs),
        reverted=len(reverted.get((repo, n), [])), area=areas[0] if areas else "other", areas="|".join(areas)))
json.dump(rows, open(f"{OUT}/features.json", "w"))
print("rows", len(rows))
import statistics as st
for k in ["moved_lines","n_refs","cue_generalize","cue_followup","cue_widen","cue_narrow","reverted"]:
    vals = [r[k] for r in rows]
    print(k, "nonzero:", sum(1 for v in vals if v>0), "ge8:" , sum(1 for v in vals if v>=8))
