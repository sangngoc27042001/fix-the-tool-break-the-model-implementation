"""Step 4: for every population patch and every issue it closes, fetch the GitHub timeline events that later
steps need (RQ2: links from a patch to later problems):
  PR:    merge commit, cross-references from later issues/PRs, commits that reference it
  Issue: reopen / close events, cross-references, referencing commits
Copied from implementation/008_rq2_patch_induced_issues/scripts/fetch_timelines.py; query unchanged.
Raw data keep every event up to the crawl time; events after config.CUTOFF must be dropped by the analysis
(every event has createdAt).
Writes one JSON line per node to data/raw/timelines/{prs,issues}.jsonl (resumable).
Usage: python3 scripts/04_fetch_timelines.py"""
import csv, json, os, subprocess, sys, time, urllib.request, urllib.error
from config import DATA, RAW as RAW0
POP = os.path.join(DATA, "population_prs.csv")
RAW = os.path.join(RAW0, "timelines"); os.makedirs(RAW, exist_ok=True)
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

SRC = """source { __typename
  ... on Issue { number url title body createdAt author { login } repository { nameWithOwner } }
  ... on PullRequest { number url title body createdAt mergedAt state author { login } repository { nameWithOwner } } }"""
EV = f"""totalCount pageInfo {{ hasNextPage endCursor }}
 nodes {{ __typename
  ... on CrossReferencedEvent {{ createdAt willCloseTarget actor {{ login }} {SRC} }}
  ... on ReferencedEvent {{ createdAt actor {{ login }} commitRepository {{ nameWithOwner }}
        commit {{ oid messageHeadline messageBody committedDate }} }}
  ... on ReopenedEvent {{ createdAt actor {{ login }} }}
  ... on ClosedEvent {{ createdAt actor {{ login }} closer {{ __typename ... on PullRequest {{ number url mergedAt }} ... on Commit {{ oid }} }} }} }}"""
TYPES_PR = "[CROSS_REFERENCED_EVENT, REFERENCED_EVENT]"
TYPES_IS = "[CROSS_REFERENCED_EVENT, REFERENCED_EVENT, REOPENED_EVENT, CLOSED_EVENT]"

def gql(q, var=None, tries=6):
    body = json.dumps({"query": q, "variables": var or {}}).encode()
    for t in range(tries):
        req = urllib.request.Request("https://api.github.com/graphql", body,
                                     {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            if "errors" in r and not r.get("data"):
                raise RuntimeError(r["errors"])
            return r
        except Exception as e:
            msg = str(e)
            wait = 60 if "rate" in msg.lower() or "403" in msg else 5 * (t + 1)
            print("  retry", t, msg[:200], file=sys.stderr); time.sleep(wait)
    raise RuntimeError("gave up")

def node_q(alias, owner, name, number, kind):
    if kind == "pr":
        inner = f"""pullRequest(number: {number}) {{ number mergedAt mergeCommit {{ oid }}
                    timelineItems(first: 100, itemTypes: {TYPES_PR}) {{ {EV} }} }}"""
    else:
        inner = f"""issueOrPullRequest(number: {number}) {{ __typename
                    ... on Issue {{ number createdAt closedAt state timelineItems(first: 100, itemTypes: {TYPES_IS}) {{ {EV} }} }}
                    ... on PullRequest {{ number createdAt closedAt state timelineItems(first: 100, itemTypes: {TYPES_IS}) {{ {EV} }} }} }}"""
    return f'{alias}: repository(owner: "{owner}", name: "{name}") {{ {inner} }}'

def more_pages(owner, name, number, kind, cursor):
    """fetch remaining timeline pages for one node"""
    out = []
    while cursor:
        field = "pullRequest" if kind == "pr" else "issueOrPullRequest"
        types = TYPES_PR if kind == "pr" else TYPES_IS
        frag = f"timelineItems(first: 100, after: \"{cursor}\", itemTypes: {types}) {{ {EV} }}"
        sel = frag if kind == "pr" else f"... on Issue {{ {frag} }} ... on PullRequest {{ {frag} }}"
        r = gql(f'{{ repository(owner: "{owner}", name: "{name}") {{ {field}(number: {number}) {{ {sel} }} }} }}')
        ti = r["data"]["repository"][field]["timelineItems"]
        out += ti["nodes"]; cursor = ti["pageInfo"]["endCursor"] if ti["pageInfo"]["hasNextPage"] else None
    return out

def run(kind, items, batch):
    path = os.path.join(RAW, f"{kind}s.jsonl")
    done = set()
    if os.path.exists(path):
        done = {json.loads(l)["key"] for l in open(path)}
    todo = [it for it in items if it[0] not in done]
    print(f"{kind}: {len(items)} total, {len(todo)} to fetch", flush=True)
    f = open(path, "a"); t0 = time.time()
    i = 0
    while i < len(todo):
        chunk = todo[i:i + batch]
        q = "{ rateLimit { remaining resetAt } " + " ".join(
            node_q(f"n{j}", *it[1:], kind) for j, it in enumerate(chunk)) + " }"
        try:
            r = gql(q)
        except RuntimeError:
            if batch > 1:  # shrink and retry this chunk one by one
                for it in chunk:
                    run_one(kind, it, f)
                i += len(chunk); continue
            raise
        d = r.get("data") or {}
        for j, it in enumerate(chunk):
            repo = d.get(f"n{j}") or {}
            node = repo.get("pullRequest" if kind == "pr" else "issueOrPullRequest")
            rec = {"key": it[0], "found": node is not None, "node": node}
            if node and node["timelineItems"]["pageInfo"]["hasNextPage"]:
                node["timelineItems"]["nodes"] += more_pages(*it[1:], kind, node["timelineItems"]["pageInfo"]["endCursor"])
            f.write(json.dumps(rec) + "\n")
        f.flush(); i += len(chunk)
        rl = d.get("rateLimit") or {}
        if i % (batch * 20) < batch or i >= len(todo):
            print(f"  {kind} {i}/{len(todo)}  {time.time() - t0:.0f}s  rate-remaining={rl.get('remaining')}", flush=True)
        if rl.get("remaining", 5000) < 100:
            print("  rate limit low, sleeping 10 min", flush=True); time.sleep(600)

def run_one(kind, it, f):
    try:
        r = gql("{ " + node_q("n0", *it[1:], kind) + " }", tries=3)
        repo = (r.get("data") or {}).get("n0") or {}
        node = repo.get("pullRequest" if kind == "pr" else "issueOrPullRequest")
    except RuntimeError as e:
        node = None; print("  FAILED", it[0], str(e)[:200], flush=True)
    if node and node["timelineItems"]["pageInfo"]["hasNextPage"]:
        node["timelineItems"]["nodes"] += more_pages(*it[1:], kind, node["timelineItems"]["pageInfo"]["endCursor"])
    f.write(json.dumps({"key": it[0], "found": node is not None, "node": node}) + "\n"); f.flush()

if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    rows = list(csv.DictReader(open(POP)))[:limit]
    prs = [(r["pr_url"], *r["repo"].split("/"), int(r["pr_number"])) for r in rows]
    iss = sorted({i for r in rows for i in r["issues"].split(";") if i})
    issues = [(i, *i.split("#")[0].split("/"), int(i.split("#")[1])) for i in iss]
    from datetime import datetime, timezone
    st = os.path.join(RAW, "FETCH_STARTED_UTC.txt")
    if not os.path.exists(st): open(st, "w").write(datetime.now(timezone.utc).isoformat() + "\n")
    run("pr", prs, 10)
    run("issue", issues, 10)
    print("DONE", flush=True)
