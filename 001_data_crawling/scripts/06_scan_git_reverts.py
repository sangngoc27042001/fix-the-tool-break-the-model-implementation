"""Step 6: scan every branch of the 9 bare clones for revert commits committed at or before config.CUTOFF.
Copied from implementation/008_rq2_patch_induced_issues/scripts/scan_git_reverts.py; parsing unchanged,
plus the cut-off filter on the committer date.
Writes data/git_reverts.jsonl: one line per revert commit with the SHAs and quoted title it reverts.
Usage: python3 scripts/06_scan_git_reverts.py"""
import json, os, re, subprocess
from datetime import datetime, timezone
from config import AGENTS, CUTOFF, DATA, RAW
cut = datetime.fromisoformat(CUTOFF.replace("Z", "+00:00"))
out = open(os.path.join(DATA, "git_reverts.jsonl"), "w"); n = late = 0
for repo in AGENTS:
    g = os.path.join(RAW, "repos", repo.replace("/", "_") + ".git")
    log = subprocess.run(["git", "-C", g, "log", "--all", "-i", "--grep=revert", "--format=%H%x1f%cI%x1f%an%x1f%B%x1e"],
                         capture_output=True, text=True).stdout
    for rec in log.split("\x1e"):
        rec = rec.strip("\n")
        if not rec: continue
        sha, date, author, msg = rec.split("\x1f", 3)
        if datetime.fromisoformat(date.replace("Z", "+00:00")).astimezone(timezone.utc) > cut:
            late += 1; continue
        title = msg.strip().split("\n")[0]
        shas = re.findall(r"reverts? commit ([0-9a-f]{7,40})", msg, re.I)
        quoted = re.findall(r'^revert(?:s|ed)?:?\s*"(.+)"\s*$', title, re.I) or re.findall(r'revert(?:s|ed)?:?\s*"(.+?)"', msg, re.I)
        branch_nums = re.findall(r"/revert-(\d+)-", title)          # GitHub "Revert" button branch: revert-<PR#>-...
        quoted_nums = [int(n) for q in quoted for n in re.findall(r"\(#(\d+)\)\s*$", q)]
        if not (shas or quoted or branch_nums or re.match(r"revert", title, re.I)): continue
        out.write(json.dumps({"repo": repo, "sha": sha, "date": date, "author": author, "title": title,
                              "reverted_shas": shas, "reverted_titles": quoted,
                              "reverted_pr_nums": sorted({int(n) for n in branch_nums} | set(quoted_nums)), "msg": msg[:2000]}) + "\n"); n += 1
print("revert commits:", n, "| skipped (after cut-off):", late)
