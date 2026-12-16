#!/usr/bin/env bash
# Fetch full issue (all comments), PR metadata (+review comments, files, commits) and full diff for one case.
# Usage: fetch_case.sh <owner/repo> <pr> <issue>
set -euo pipefail
REPO="$1"; PR="$2"; ISSUE="$3"
OUT="$(cd "$(dirname "$0")/.." && pwd)/raw/$(echo "$REPO" | tr '/' '_')__pr${PR}"
mkdir -p "$OUT"
gh issue view "$ISSUE" -R "$REPO" --json number,title,body,author,state,stateReason,createdAt,closedAt,labels,comments > "$OUT/issue_${ISSUE}.json"
gh pr view "$PR" -R "$REPO" --json number,title,body,author,state,mergedAt,mergeCommit,baseRefName,baseRefOid,headRefOid,files,commits,comments,reviews,closingIssuesReferences > "$OUT/pr.json"
gh api "repos/$REPO/pulls/$PR/comments" --paginate > "$OUT/pr_review_comments.json"
gh pr diff "$PR" -R "$REPO" > "$OUT/pr.diff"
python3 -I - "$OUT" <<'EOF'
import json,sys,os
o=sys.argv[1]
pr=json.load(open(os.path.join(o,'pr.json')))
iss=[f for f in os.listdir(o) if f.startswith('issue_')][0]
i=json.load(open(os.path.join(o,iss)))
print(f"PR #{pr['number']} merged {pr['mergedAt']} merge={pr['mergeCommit']['oid'] if pr['mergeCommit'] else None} base={pr['baseRefOid']}")
print(f"  files={len(pr['files'])} commits={len(pr['commits'])} pr_comments={len(pr['comments'])} reviews={len(pr['reviews'])}")
print(f"Issue #{i['number']} {i['state']}/{i['stateReason']} comments={len(i['comments'])} :: {i['title'][:90]}")
for f in pr['files']: print('   ',f['path'],f"+{f['additions']}/-{f['deletions']}")
EOF
