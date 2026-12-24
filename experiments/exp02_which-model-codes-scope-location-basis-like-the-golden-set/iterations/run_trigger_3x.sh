#!/bin/zsh
# 3-run average for location and basis: trigger prompt v10 (= v8) twice more; each copies its scope answer from the matching scope-v10 run,
# so scope-v10_run1 (+ v8 trigger), trigger-v10_run2, trigger-v10_run3 together give 3 runs of every field.
cd "/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set"
run() { python3 src/run_chat.py --model deepseek/deepseek-v4.1-flash-1214 --prompts prompts_v10 --only-trigger-with $1 --max-tokens 24000 --workers 32 --run $2 --max-usd 3 2>&1 | tail -1; }
run runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run2 runs/2026-12-23_deepseek-v4.1-flash_trigger-v10_run2 &
run runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run3 runs/2026-12-23_deepseek-v4.1-flash_trigger-v10_run3 &
wait
python3 src/average_runs.py --out runs/_avg3_all-v10 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run1 runs/2026-12-23_deepseek-v4.1-flash_trigger-v10_run2 runs/2026-12-23_deepseek-v4.1-flash_trigger-v10_run3
{ for r in 2026-12-22_deepseek-v4.1-flash_split-v8-final 2026-12-23_deepseek-v4.1-flash_trigger-v10_run2 2026-12-23_deepseek-v4.1-flash_trigger-v10_run3 _avg3_all-v10; do echo "== $r"; python3 src/evaluate.py --run runs/$r; done
  python3 -c "
import json
for r in ['2026-12-23_deepseek-v4.1-flash_trigger-v10_run2','2026-12-23_deepseek-v4.1-flash_trigger-v10_run3']:
    print(r, 'cost', round(sum(json.loads(l).get('cost_usd') or 0 for l in open('runs/'+r+'/raw.jsonl')),3))"; } > iterations/trigger_3x_summary.txt 2>&1
echo finished >> iterations/trigger_3x_summary.txt
