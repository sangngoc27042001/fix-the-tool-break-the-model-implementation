#!/bin/zsh
# Shows progress of the 3 Step 3 runs every 20 s. Ctrl+C to stop.
E="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set"
D="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/002_generalization_candidates/runs/2026-12-23_step3_deepseek"
cd "$E"
while true; do
  clear; echo "Step 3 coding, DeepSeek V4.1 Flash, 599 events x 3 runs   $(date '+%H:%M:%S')"; echo
  for r in run1 run2 run3; do
    if [ -f "$D/$r/config.json" ]; then echo -n "$r "; python3 src/progress.py "$D/$r" --keys-file "$D/keys_to_code.txt"; else echo "$r not started yet (starts after run1 and run2)"; fi
  done
  echo; tail -3 "$D/run_3x.log"
  grep -q finished "$D/run_3x.log" 2>/dev/null && { echo; echo "ALL DONE"; break; }
  sleep 20
done
