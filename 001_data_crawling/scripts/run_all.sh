#!/bin/bash
# Runs steps 2-6 after step 1 (crawl) and step 5 (clones) were started separately. Logs in logs/.
cd "$(dirname "$0")/.."
while [ "$(grep -lx DONE data/raw/pr_links/*.cursor 2>/dev/null | wc -l)" -lt 12 ]; do sleep 30; done
echo "STEP1 DONE"
python3 scripts/02_build_population.py > logs/02_build_population.log 2>&1 && echo "STEP2 DONE $(tail -1 logs/02_build_population.log)" || { echo "STEP2 FAILED"; exit 1; }
{ python3 scripts/03_fetch_units.py > logs/03_fetch_units.log 2>&1 && python3 scripts/03b_fetch_full_diffs.py > logs/03b_fetch_full_diffs.log 2>&1 && echo "STEP3 DONE" || echo "STEP3 FAILED"; } &
python3 scripts/04_fetch_timelines.py > logs/04_fetch_timelines.log 2>&1 && echo "STEP4 DONE" || echo "STEP4 FAILED" &
wait
while pgrep -f 05_clone_repos.sh >/dev/null; do sleep 30; done
python3 scripts/06_scan_git_reverts.py > logs/06_scan_git_reverts.log 2>&1 && echo "STEP6 DONE $(tail -1 logs/06_scan_git_reverts.log)" || echo "STEP6 FAILED"
echo "ALL DONE"
