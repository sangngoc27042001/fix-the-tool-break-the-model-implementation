"""Step 3: fetch every population patch as a unit: PR details and linked issues (GraphQL).
The diffs are fetched by 03b_fetch_full_diffs.py (relevant files in full, no size caps); the capped diff code of v1
(phases 2-3 below in v1) was removed from this script on 2026-12-10.

Copied from implementation/006_taxonomy_coding/scripts/fetch_units.py (phase 1), with the same fields and text
truncation (PR/issue body 3,000 characters, 8 issue comments of 600 characters, 60 files listed). Changes:
  - no pilot units are copied (the sample will be drawn again from this population);
  - issue comments carry created_at, and comments made after the cut-off are dropped;
Note: PR/issue title, body, labels and state are as GitHub returns them at crawl time (edits cannot be dated).
Resumable: existing files in data/units/ are skipped.
Usage: python3 scripts/03_fetch_units.py   (reads data/population_prs.csv; writes data/units/)
"""
import csv, glob, json, os, re, subprocess, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from config import CUTOFF, DATA, key
UNITS, DIFFS = os.path.join(DATA, "units"), os.path.join(DATA, "diffs")
os.makedirs(UNITS, exist_ok=True); os.makedirs(DIFFS, exist_ok=True)

PR_FRAG = """number title body url mergedAt baseRefName baseRefOid mergeCommit{oid}
 additions deletions changedFiles labels(first:10){nodes{name}}
 files(first:60){nodes{path additions deletions}}"""
IS_FRAG = """... on Issue{number title body url state stateReason createdAt labels(first:10){nodes{name}}
 comments(first:40){totalCount nodes{author{login} body createdAt}}}"""


def gql(query):
    for attempt in range(8):
        r = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout or "{}")
        except json.JSONDecodeError:
            d = {}
        if d.get("data"):
            return d["data"]
        wait = 60 if "rate limit" in (r.stderr + r.stdout).lower() else 5 * (attempt + 1)
        time.sleep(wait)
    raise RuntimeError(r.stderr[:500])


def batched(owner_repo, nums, frag, kind, size=10):
    o, n = owner_repo.split("/")
    for i in range(0, len(nums), size):
        ch = nums[i:i + size]
        body = " ".join(f"x{k}: {kind}(number:{k}){{{frag}}}" for k in ch)
        d = gql(f'query{{repository(owner:"{o}",name:"{n}"){{{body}}}}}')["repository"] or {}
        for k in ch:
            yield k, d.get(f"x{k}")


def build_unit(r, p, issue_data):
    issues = []
    for ref in r["issues"].split(";"):
        repo, num = ref.split("#")
        v = issue_data.get((repo, int(num)))
        if not v:
            issues.append({"ref": ref, "missing": True}); continue
        cs = [c for c in v["comments"]["nodes"] if (c.get("createdAt") or "") <= CUTOFF]  # comments after the cut-off are ignored
        keep = cs[:4] + (cs[-4:] if len(cs) > 8 else cs[4:])
        issues.append({
            "ref": ref, "url": v["url"], "title": v["title"], "state": v["state"], "state_reason": v["stateReason"],
            "created_at": v["createdAt"], "labels": [l["name"] for l in v["labels"]["nodes"]],
            "body": (v["body"] or "")[:3000], "comments_total": v["comments"]["totalCount"], "comments_before_cutoff_in_first_40": len(cs),
            "comments": [{"author": (c["author"] or {}).get("login"), "created_at": c["createdAt"], "body": (c["body"] or "")[:600]} for c in keep],
        })
    p = p or {}
    return {
        "agent": r["agent"], "repo": r["repo"], "pr_number": int(r["pr_number"]), "pr_url": r["pr_url"],
        "pr_title": p.get("title", r["pr_title"]), "pr_body": (p.get("body") or "")[:3000],
        "merged_at": p.get("mergedAt"), "pr_missing": not p, "additions": p.get("additions"),
        "deletions": p.get("deletions"), "changed_files": p.get("changedFiles"),
        "pr_labels": [l["name"] for l in (p.get("labels") or {}).get("nodes", [])],
        "files": [f"{f['path']} (+{f['additions']}/-{f['deletions']})" for f in (p.get("files") or {}).get("nodes", [])],
        "issues": issues,
    }


rows = list(csv.DictReader(open(os.path.join(DATA, "population_prs.csv"))))

# ---------- phase 1: details (GraphQL, 10 per query) ----------
todo = [r for r in rows if not os.path.exists(f"{UNITS}/{key(r['repo'], r['pr_number'])}.json")]
print("details to fetch:", len(todo), flush=True)
by_repo = defaultdict(list)
for r in todo:
    by_repo[r["repo"]].append(r)
for repo, rs in by_repo.items():
    for i in range(0, len(rs), 100):  # chunks of 100 PRs, each written to disk when done
        chunk = rs[i:i + 100]
        prs = dict(batched(repo, [int(r["pr_number"]) for r in chunk], PR_FRAG, "pullRequest"))
        need = defaultdict(set)
        for r in chunk:
            for ref in r["issues"].split(";"):
                ir, n = ref.split("#"); need[ir].add(int(n))
        issue_data = {}
        for ir, nums in need.items():
            for k, v in batched(ir, sorted(nums), IS_FRAG, "issueOrPullRequest"):
                issue_data[(ir, k)] = v
        for r in chunk:
            u = build_unit(r, prs.get(int(r["pr_number"])), issue_data)
            json.dump(u, open(f"{UNITS}/{key(r['repo'], r['pr_number'])}.json", "w"), ensure_ascii=False)
        print(f"details {repo} {min(i + 100, len(rs))}/{len(rs)}", flush=True)

# Diffs: see scripts/03b_fetch_full_diffs.py (relevant files kept in full, no size caps).
