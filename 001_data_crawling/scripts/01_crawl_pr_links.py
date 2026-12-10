"""Step 1: for each repo, crawl ALL merged PRs (GraphQL) with the issue references needed to select the population.
Copied from implementation/001_pilot_pr_issue_links/crawl_links.py; query and regex unchanged.
The cut-off is applied later (02_build_population.py), so the raw crawl keeps every PR merged up to the crawl time.

For every merged PR we store:
  - fix/resolve references found in title+body by regex (fix|fixes|fixed|resolve|resolves|resolved + #N / owner/repo#N / issue URL)
  - GitHub's own closingIssuesReferences (confirmed issues linked by closing keywords or manually)
Output: one JSONL per repo in OUT_DIR, plus resumable cursor file.
Usage: python3 scripts/01_crawl_pr_links.py            (all repos in config.REPOS -> data/raw/pr_links/)
"""
import json, os, re, subprocess, sys, time

QUERY = """
query($o:String!,$n:String!,$after:String){
  repository(owner:$o,name:$n){
    pullRequests(states:MERGED,first:100,after:$after,orderBy:{field:CREATED_AT,direction:ASC}){
      pageInfo{hasNextPage endCursor}
      nodes{
        number title body mergedAt createdAt
        closingIssuesReferences(first:20){
          totalCount
          nodes{number repository{nameWithOwner}}
        }
      }
    }
  }
  rateLimit{remaining resetAt}
}"""

KW = r"(?:fix|fixes|fixed|resolve|resolves|resolved)"
REF = re.compile(
    rf"\b{KW}\b\s*:?\s*(?:(?P<repo>[\w.-]+/[\w.-]+)#(?P<n1>\d+)|#(?P<n2>\d+)|https?://github\.com/(?P<urepo>[\w.-]+/[\w.-]+)/issues/(?P<n3>\d+))",
    re.I,
)


def gql(o, n, after):
    args = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"o={o}", "-f", f"n={n}"]
    if after:
        args += ["-f", f"after={after}"]
    for attempt in range(6):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0:
            d = json.loads(p.stdout)
            if "errors" not in d:
                return d["data"]
            err = str(d["errors"])[:300]
        else:
            err = p.stderr[:300]
        print(f"  retry {attempt+1} {o}/{n}: {err}", file=sys.stderr, flush=True)
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"giving up on {o}/{n} after={after}")


def refs(text, repo):
    out = []
    for m in REF.finditer(text or ""):
        r = m.group("repo") or m.group("urepo") or repo
        num = int(m.group("n1") or m.group("n2") or m.group("n3"))
        out.append([r.lower(), num])
    return out


def crawl(out_dir, full):
    o, n = full.split("/")
    base = os.path.join(out_dir, full.replace("/", "__"))
    data_f, cur_f = base + ".jsonl", base + ".cursor"
    after = open(cur_f).read().strip() if os.path.exists(cur_f) else None
    if after == "DONE":
        print(f"{full}: already done", flush=True)
        return
    pages = 0
    with open(data_f, "a") as fh:
        while True:
            d = gql(o, n, after)
            prs = d["repository"]["pullRequests"]
            for pr in prs["nodes"]:
                text = (pr["title"] or "") + "\n" + (pr["body"] or "")
                rec = {
                    "repo": full,
                    "number": pr["number"],
                    "title": pr["title"],
                    "createdAt": pr["createdAt"],
                    "mergedAt": pr["mergedAt"],
                    "kw_refs": refs(text, full.lower()),
                    "closing": [
                        [c["repository"]["nameWithOwner"].lower(), c["number"]]
                        for c in pr["closingIssuesReferences"]["nodes"]
                    ],
                    "closing_total": pr["closingIssuesReferences"]["totalCount"],
                }
                fh.write(json.dumps(rec) + "\n")
            fh.flush()
            pages += 1
            after = prs["pageInfo"]["endCursor"]
            if not prs["pageInfo"]["hasNextPage"]:
                open(cur_f, "w").write("DONE")
                break
            open(cur_f, "w").write(after or "")
            rl = d["rateLimit"]
            if pages % 10 == 0:
                print(f"{full}: {pages} pages, rate remaining {rl['remaining']}", flush=True)
            if rl["remaining"] < 50:
                wait = 60
                print(f"rate limit low, sleeping {wait}s", flush=True)
                time.sleep(wait)
    print(f"{full}: done ({pages} pages this run)", flush=True)


if __name__ == "__main__":
    from datetime import datetime, timezone
    from config import RAW, REPOS
    out_dir = os.path.join(RAW, "pr_links")
    os.makedirs(out_dir, exist_ok=True)
    stamp = os.path.join(out_dir, "CRAWL_STARTED_UTC.txt")
    if not os.path.exists(stamp):
        open(stamp, "w").write(datetime.now(timezone.utc).isoformat() + "\n")
    for full in (sys.argv[1:] or REPOS):
        crawl(out_dir, full)
    open(os.path.join(out_dir, "CRAWL_FINISHED_UTC.txt"), "w").write(datetime.now(timezone.utc).isoformat() + "\n")
