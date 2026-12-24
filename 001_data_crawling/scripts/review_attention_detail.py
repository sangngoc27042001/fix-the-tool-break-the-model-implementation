#!/usr/bin/env python3
"""D6-v2 stage 3: per-PR review detail for the within-PR design.

Reads a task file of {"repo":..,"pr":..} lines and fetches, for each PR, the
file list and the review-thread paths, so a PR can be split into the hunks that
landed on a behaviour carrier and the hunks that landed on ordinary code.
Also pulls review authors (bot share), reviewRequests, commits.totalCount,
reviewDecision and statusCheckRollup.

Usage: review_attention_detail.py <tasks.jsonl> <out.jsonl> [batch]
"""
import json, subprocess, sys, time, urllib.request, pathlib

TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

PR_FRAG = """
    number createdAt mergedAt additions deletions changedFiles
    author{ login } reviewDecision
    reviewRequests{ totalCount }
    comments{ totalCount }
    commits(last:1){ totalCount nodes{ commit{
      statusCheckRollup{ state contexts(first:0){ totalCount } } } } }
    reviews(first:100){ totalCount nodes{ author{ login } state submittedAt
      comments(first:0){ totalCount } } }
    reviewThreads(first:100){ totalCount nodes{ path line isResolved isOutdated
      comments(first:1){ totalCount nodes{ author{ login } createdAt } } } }
    files(first:100){ totalCount nodes{ path additions deletions } }
"""


def build(batch):
    parts = ["query{ rateLimit{ cost remaining resetAt }"]
    for i, (repo, pr) in enumerate(batch):
        owner, name = repo.split("/")
        parts.append(f'p{i}: repository(owner:"{owner}",name:"{name}")'
                     f'{{ pullRequest(number:{pr}){{{PR_FRAG}}} }}')
    parts.append("}")
    return "\n".join(parts)


def post(q):
    body = json.dumps({"query": q}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json",
                 "User-Agent": "d6-detail"})
    with urllib.request.urlopen(req, timeout=150) as r:
        return json.loads(r.read())


def run(batch):
    """Fetch a batch, halving on server timeout."""
    try:
        d = post(build(batch))
        if "data" not in d or d["data"] is None:
            raise RuntimeError(json.dumps(d.get("errors", d))[:200])
        return d
    except Exception as e:
        if len(batch) == 1:
            print(f"    FAIL {batch[0]}: {str(e)[:140]}", flush=True)
            return None
        mid = len(batch) // 2
        print(f"    split {len(batch)} -> {mid}+{len(batch)-mid} ({str(e)[:70]})", flush=True)
        out = {"data": {"rateLimit": {"cost": 0, "remaining": -1}}}
        k = 0
        for half in (batch[:mid], batch[mid:]):
            d = run(half)
            if d:
                for i in range(len(half)):
                    if f"p{i}" in d["data"]:
                        out["data"][f"p{k}"] = d["data"][f"p{i}"]
                    k += 1
            else:
                k += len(half)
        return out


tasks_path, out_path = sys.argv[1], sys.argv[2]
BATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 8
tasks = [(j["repo"], j["pr"]) for j in
         (json.loads(l) for l in open(tasks_path) if l.strip())]

done = set()
if pathlib.Path(out_path).exists():
    for l in open(out_path):
        try:
            j = json.loads(l)
            done.add((j["_repo"], j["number"]))
        except Exception:
            pass
tasks = [t for t in tasks if t not in done]
print(f"{len(tasks)} PRs to fetch (resumed, {len(done)} already on disk)", flush=True)

t0, n, pts = time.time(), 0, 0
with open(out_path, "a") as fh:
    for off in range(0, len(tasks), BATCH):
        batch = tasks[off:off + BATCH]
        d = run(batch)
        if d is None:
            continue
        rl = d["data"].get("rateLimit") or {}
        pts += rl.get("cost", 0)
        for i, (repo, pr) in enumerate(batch):
            node = (d["data"].get(f"p{i}") or {}).get("pullRequest")
            if not node:
                continue
            node["_repo"] = repo
            fh.write(json.dumps(node, separators=(",", ":")) + "\n")
            n += 1
        fh.flush()
        if off % (BATCH * 20) == 0:
            rem = rl.get("remaining", -1)
            print(f"  {n}/{len(tasks)} PRs, pts={pts}, rl={rem}, {time.time()-t0:.0f}s", flush=True)
            if 0 <= rem < 200:
                print("  low quota, sleeping 300s", flush=True); time.sleep(300)
        time.sleep(0.25)
print(f"DONE {n} PRs, points={pts}, {time.time()-t0:.0f}s", flush=True)
