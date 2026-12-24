#!/bin/zsh
# 3-run averaged scope test of prompt v2 vs prompt v10 (DeepSeek V4.1 Flash, scope-only; location/basis copied from the v8 full run)
cd "/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set"
T=runs/2026-12-22_deepseek-v4.1-flash_split-v8-final
run() { python3 src/run_chat.py --model deepseek/deepseek-v4.1-flash-1214 --prompts $1 --only-scope-with $T --max-tokens 24000 --workers 12 --run $2 --max-usd 3 2>&1 | tail -1; }
run prompts runs/2026-12-22_deepseek-v4.1-flash_scope-v2_run2 &
run prompts_v10 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run2 &
wait
run prompts runs/2026-12-22_deepseek-v4.1-flash_scope-v2_run3 &
run prompts_v10 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run3 &
wait
python3 src/average_runs.py --out runs/_avg3_scope-v2 runs/2026-12-22_deepseek-v4.1-flash_split-v2 runs/2026-12-22_deepseek-v4.1-flash_scope-v2_run2 runs/2026-12-22_deepseek-v4.1-flash_scope-v2_run3
python3 src/average_runs.py --out runs/_avg3_scope-v10 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run1 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run2 runs/2026-12-22_deepseek-v4.1-flash_scope-v10_run3
{ for r in 2026-12-22_deepseek-v4.1-flash_split-v2 2026-12-22_deepseek-v4.1-flash_scope-v2_run2 2026-12-22_deepseek-v4.1-flash_scope-v2_run3 _avg3_scope-v2 2026-12-22_deepseek-v4.1-flash_scope-v10_run1 2026-12-22_deepseek-v4.1-flash_scope-v10_run2 2026-12-22_deepseek-v4.1-flash_scope-v10_run3 _avg3_scope-v10; do
    echo "== $r"; python3 src/evaluate.py --run runs/$r | grep -E "^events|^scope:|^thresholds" | tail -3; done
  python3 -c "
import json
for r in ['2026-12-22_deepseek-v4.1-flash_scope-v2_run2','2026-12-22_deepseek-v4.1-flash_scope-v2_run3','2026-12-22_deepseek-v4.1-flash_scope-v10_run2','2026-12-22_deepseek-v4.1-flash_scope-v10_run3']:
    print(r, 'cost', round(sum(json.loads(l).get('cost_usd') or 0 for l in open('runs/'+r+'/raw.jsonl')),3))"; } > iterations/both_3x_summary.txt
echo finished >> iterations/both_3x_summary.txt
