#!/bin/bash
# Step 5: bare clones (all branches) of the 9 population repos, for revert detection (06_scan_git_reverts.py).
# A clone has history up to the clone time; 06 keeps only commits committed at or before the cut-off.
# Usage: bash scripts/05_clone_repos.sh      (re-running fetches updates into existing clones)
set -euo pipefail
D="$(cd "$(dirname "$0")/.." && pwd)/data/raw/repos"; mkdir -p "$D"
date -u +%Y-%m-%dT%H:%M:%SZ >> "$D/CLONED_UTC.txt"
for r in QwenLM/qwen-code google-gemini/gemini-cli OpenHands/OpenHands anomalyco/opencode aaif-goose/goose \
         Kilo-Org/kilocode openai/codex cline/cline charmbracelet/crush; do
  g="$D/${r/\//_}.git"
  for attempt in 1 2 3 4 5; do  # large clones can drop on a network error: retry from scratch
    if [ -d "$g" ] && git -C "$g" rev-parse --verify -q HEAD >/dev/null; then
      git -C "$g" fetch --quiet --prune origin '+refs/heads/*:refs/heads/*' && break
    else
      rm -rf "$g"; git clone --quiet --bare "https://github.com/$r.git" "$g" && break
    fi
    echo "retry $attempt $r"; sleep 30
  done
  echo "$r $(git -C "$g" rev-list --all --count) commits"
done
