"""Step 1, part 1 (GitHub, read-only): timelines of the 866 generalization PRs B and of the issues that refer to them.
  python3 01_fetch_timelines.py
Writes (resumable; raw data keep every event, the analysis drops events after the crawl cutoff):
  data/raw/b_timelines.jsonl     per B: mergedAt, merge commit, closing issues, cross-references, referencing commits
  data/raw/ref_issues.jsonl      per issue that cross-references a B: createdAt, state, closing PRs / commits, reopen events
"""
import csv, json, pathlib, subprocess, sys, time, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RAW = HERE / "data" / "raw"; RAW.mkdir(parents=True, exist_ok=True)
EVENTS = ROOT / "003_rq1_how_developers_generalize_patches" / "data" / "rq1_events.csv"
CUTOFF = "2026-12-09T23:59:59Z"   # same as 001_data_crawling/scripts/config.py
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

SRC = """source { __typename
  ... on Issue { number url title body createdAt state author { login } repository { nameWithOwner } }
  ... on PullRequest { number url title body createdAt mergedAt state author { login } repository { nameWithOwner } } }"""
EV = f"""totalCount pageInfo {{ hasNextPage endCursor }}
 nodes {{ __typename
  ... on CrossReferencedEvent {{ createdAt willCloseTarget actor {{ login }} {SRC} }}
  ... on ReferencedEvent {{ createdAt actor {{ login }} commitRepository {{ nameWithOwner }}
        commit {{ oid messageHeadline messageBody committedDate }} }} }}"""
PRQ = f"""query($o:String!,$n:String!,$num:Int!,$c:String) {{ repository(owner:$o,name:$n) {{ pullRequest(number:$num) {{
  number title mergedAt mergeCommit {{ oid }} author {{ login }}
  closingIssuesReferences(first:20) {{ nodes {{ number }} }}
  timelineItems(first:100, after:$c, itemTypes:[CROSS_REFERENCED_EVENT, REFERENCED_EVENT]) {{ {EV} }} }} }} }}"""
ISQ = """query($o:String!,$n:String!,$num:Int!) { repository(owner:$o,name:$n) { issue(number:$num) {
  number title createdAt closedAt state stateReason author { login } labels(first:20) { nodes { name } }
  closedByPullRequestsReferences(first:10, includeClosedPrs:false) { nodes { number title mergedAt } }
  timelineItems(first:100, itemTypes:[CLOSED_EVENT, REOPENED_EVENT]) { nodes { __typename
    ... on ClosedEvent { createdAt closer { __typename ... on PullRequest { number title mergedAt } ... on Commit { oid messageHeadline } } }
    ... on ReopenedEvent { createdAt } } } } } }"""

def gql(q, var, tries=6):
    body = json.dumps({"query": q, "variables": var}).encode()
    for t in range(tries):
        req = urllib.request.Request("https://api.github.com/graphql", body, {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            if "errors" in r and not r.get("data"): raise RuntimeError(r["errors"])
            return r
        except Exception as e:
            print(f"  retry {t+1}: {str(e)[:150]}", file=sys.stderr); time.sleep(10 * (t + 1))
    raise RuntimeError("giving up")

def done(path, field="key"):
    return {json.loads(l)[field] for l in open(path)} if path.exists() else set()

def fetch_prs():
    out = RAW / "b_timelines.jsonl"; have = done(out)
    evs = list(csv.DictReader(open(EVENTS)))
    todo = [e for e in evs if e["key"] not in have]
    print(f"B timelines: {len(have)} cached, {len(todo)} to fetch")
    with open(out, "a") as f:
        for i, e in enumerate(todo, 1):
            o, n = e["repo"].split("/"); num = int(e["B"]); cur = None; node = None; items = []
            while True:
                r = gql(PRQ, {"o": o, "n": n, "num": num, "c": cur})
                pr = ((r.get("data") or {}).get("repository") or {}).get("pullRequest")
                if not pr: break
                node = node or pr; ti = pr["timelineItems"]; items += ti["nodes"]
                if not ti["pageInfo"]["hasNextPage"]: break
                cur = ti["pageInfo"]["endCursor"]
            if node: node["timelineItems"] = {"totalCount": len(items), "nodes": items}
            f.write(json.dumps({"key": e["key"], "repo": e["repo"], "B": num, "found": bool(node), "node": node}) + "\n"); f.flush()
            if i % 50 == 0: print(f"  {i}/{len(todo)}")

def fetch_issues():
    """issues that cross-reference a B after B's merge (and on or before the cutoff)"""
    out = RAW / "ref_issues.jsonl"; have = done(out); want = set()
    for l in open(RAW / "b_timelines.jsonl"):
        j = json.loads(l); pr = j["node"]
        if not pr or not pr.get("mergedAt"): continue
        for ev in pr["timelineItems"]["nodes"]:
            s = ev.get("source") or {}
            if ev["__typename"] == "CrossReferencedEvent" and s.get("__typename") == "Issue" \
               and pr["mergedAt"] < ev["createdAt"] <= CUTOFF and (s.get("repository") or {}).get("nameWithOwner") == j["repo"]:
                want.add(f"{j['repo']}#{s['number']}")
    todo = sorted(want - have); print(f"referencing issues: {len(have)} cached, {len(todo)} to fetch")
    with open(out, "a") as f:
        for i, k in enumerate(todo, 1):
            repo, num = k.split("#"); o, n = repo.split("/")
            r = gql(ISQ, {"o": o, "n": n, "num": int(num)})
            node = ((r.get("data") or {}).get("repository") or {}).get("issue")
            f.write(json.dumps({"key": k, "found": bool(node), "node": node}) + "\n"); f.flush()
            if i % 50 == 0: print(f"  {i}/{len(todo)}")

if __name__ == "__main__":
    fetch_prs(); fetch_issues()
    (RAW / "FETCHED_UTC.txt").open("a").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
