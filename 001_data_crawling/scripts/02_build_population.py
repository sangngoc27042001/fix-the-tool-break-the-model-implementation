"""Step 2: select the population of issue-fixing patches.

Rule (unchanged from implementation/ 001 summarize.py, 004 sample_prs.py, 006 build_population.py):
  a merged PR is in the population if its title/body has a fixing keyword followed by an issue reference
  (kw_refs) AND GitHub records that issue as closed by the PR (closingIssuesReferences; a reference by number
  in the same repo also counts, to cover renamed repos).
Cut-off: only PRs merged at or before config.CUTOFF. Only the 9 agents in config.AGENTS.
Outputs:
  data/population_prs.csv   one row per patch (agent, repo, pr_number, pr_url, pr_title, merged_at, issues)
  data/summary_by_repo.csv  all 12 crawled repos: merged PRs up to the cut-off, PRs with a fixing reference,
                            PRs with a confirmed closed issue, period, in_population
Usage: python3 scripts/02_build_population.py
"""
import csv, json, os
from config import AGENTS, CUTOFF, DATA, RAW, REPOS


def load(repo):
    seen, out = set(), []
    for line in open(os.path.join(RAW, "pr_links", repo.replace("/", "__") + ".jsonl")):
        p = json.loads(line)
        if p["number"] in seen:  # a resumed crawl can repeat a page
            continue
        seen.add(p["number"]); out.append(p)
    return out


def confirmed(p):
    repo = p["repo"].lower()
    closing = {tuple(c) for c in p["closing"]}
    same = {n for r, n in closing if r == repo}
    conf = set()
    for r, n in p["kw_refs"]:
        if (r, n) in closing or n in same:
            conf.add((r if (r, n) in closing else repo, n))
    return sorted(conf)


rows, summary = [], []
for repo in REPOS:
    allp = load(repo)
    prs = [p for p in allp if p["mergedAt"] <= CUTOFF]
    conf = [(p, confirmed(p)) for p in prs]
    conf = [(p, c) for p, c in conf if c]
    summary.append({"repo": repo, "agent": AGENTS.get(repo, ""), "in_population": int(repo in AGENTS),
                    "merged_prs_crawled": len(allp), "merged_after_cutoff": len(allp) - len(prs),
                    "merged_prs": len(prs), "prs_fix_ref_in_text": sum(bool(p["kw_refs"]) for p in prs),
                    "prs_confirmed_issue": len(conf),
                    "pct_confirmed": round(100 * len(conf) / len(prs), 1) if prs else 0,
                    "distinct_issues": len({i for _, c in conf for i in c}),
                    "first_created": min(p["createdAt"] for p in prs)[:10] if prs else "",
                    "last_merged": max(p["mergedAt"] for p in prs)[:10] if prs else ""})
    if repo in AGENTS:
        for p, c in sorted(conf, key=lambda t: t[0]["number"]):
            rows.append({"agent": AGENTS[repo], "repo": repo, "pr_number": p["number"],
                         "pr_url": f"https://github.com/{repo}/pull/{p['number']}", "pr_title": p["title"],
                         "merged_at": p["mergedAt"], "issues": ";".join(f"{r}#{n}" for r, n in c)})

with open(os.path.join(DATA, "population_prs.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(DATA, "summary_by_repo.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
pop = [s for s in summary if s["in_population"]]
print(f"cut-off {CUTOFF}")
for s in summary:
    print(f"{s['repo']:28} merged {s['merged_prs']:6}  confirmed {s['prs_confirmed_issue']:5}  {'POP' if s['in_population'] else 'excluded'}")
print(f"population (9 agents): {len(rows)} patches from {sum(s['merged_prs'] for s in pop)} merged PRs")
