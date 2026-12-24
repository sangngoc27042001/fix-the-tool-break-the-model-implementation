#!/usr/bin/env python3
"""Fetch closed issues (labels, stateReason, last comments) for a repo list via GH GraphQL.
Writes one .jsonl.gz per repo into ./issues/. Resumable: skips repos already done.
"""
import gzip, json, os, subprocess, sys, time

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "issues")
os.makedirs(OUT, exist_ok=True)

Q = """
query($owner:String!, $name:String!, $cursor:String) {
  rateLimit { cost remaining resetAt }
  repository(owner:$owner, name:$name) {
    nameWithOwner
    createdAt
    stargazerCount
    issues(first:100, after:$cursor, states:CLOSED,
           orderBy:{field:CREATED_AT, direction:DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body createdAt closedAt stateReason
        author { login }
        labels(first:10) { nodes { name } }
        comments(last:3) { totalCount nodes { createdAt body author { login } } }
      }
    }
  }
}
"""


def gql(owner, name, cursor):
    args = ["gh", "api", "graphql", "-f", "query=" + Q,
            "-F", "owner=" + owner, "-F", "name=" + name]
    if cursor:
        args += ["-F", "cursor=" + cursor]
    else:
        args += ["-F", "cursor="]
    for attempt in range(4):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0:
            try:
                return json.loads(p.stdout)
            except Exception as e:
                sys.stderr.write("JSON err %s\n" % e)
        else:
            sys.stderr.write("gh err (try %d): %s\n" % (attempt, p.stderr[:400]))
        time.sleep(5 * (attempt + 1))
    return None


def fetch_repo(slug, cap):
    owner, name = slug.split("/")
    path = os.path.join(OUT, slug.replace("/", "__") + ".jsonl.gz")
    if os.path.exists(path):
        sys.stderr.write("skip %s\n" % slug)
        return None
    cursor, n, meta = None, 0, {}
    tmp = path + ".part"
    with gzip.open(tmp, "wt") as f:
        while True:
            d = gql(owner, name, cursor)
            if d is None:
                sys.stderr.write("FAIL %s\n" % slug)
                return None
            if "errors" in d and not d.get("data", {}).get("repository"):
                sys.stderr.write("ERR %s %s\n" % (slug, json.dumps(d["errors"])[:300]))
                return None
            rl = d["data"]["rateLimit"]
            repo = d["data"]["repository"]
            if repo is None:
                sys.stderr.write("NULLREPO %s\n" % slug)
                return None
            iss = repo["issues"]
            meta = {"slug": repo["nameWithOwner"], "createdAt": repo["createdAt"],
                    "stars": repo["stargazerCount"], "closed_total": iss["totalCount"],
                    "rl_remaining": rl["remaining"], "cost": rl["cost"]}
            for nd in iss["nodes"]:
                f.write(json.dumps(nd, ensure_ascii=False) + "\n")
                n += 1
            if not iss["pageInfo"]["hasNextPage"] or n >= cap:
                break
            cursor = iss["pageInfo"]["endCursor"]
            if rl["remaining"] < 200:
                sys.stderr.write("RATE LOW (%s) pausing\n" % rl["remaining"])
                time.sleep(300)
    os.rename(tmp, path)
    meta["fetched"] = n
    with open(os.path.join(OUT, slug.replace("/", "__") + ".meta.json"), "w") as f:
        json.dump(meta, f)
    sys.stderr.write("done %s n=%d/%d cost=%s rl=%s\n" %
                     (slug, n, meta["closed_total"], meta["cost"], meta["rl_remaining"]))
    return meta


if __name__ == "__main__":
    cap = int(os.environ.get("CAP", "1200"))
    repos = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
    for slug in repos:
        fetch_repo(slug, cap)
