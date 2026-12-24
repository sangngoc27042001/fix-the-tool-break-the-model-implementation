#!/bin/zsh
# Step 3 coding of the 599 non-golden generalization events with an input: DeepSeek V4.1 Flash, scope + trigger prompts v10, 3 runs, averaged.
# The 267 golden events take their golden labels; the 2 events with no input go to the human.
H="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/002_generalization_candidates"
E="/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set"
D="$H/runs/2026-12-23_step3_deepseek"
cd "$E"
run() { python3 src/run_chat.py --model deepseek/deepseek-v4.1-flash-1214 --prompts prompts_v10 --keys-file "$D/keys_to_code.txt" --max-tokens 24000 --workers 32 --max-usd 6 --run "$D/run$1" 2>&1 | tail -1 | sed "s/^/run$1: /"; }
run 1 & run 2 &
wait
run 3
python3 src/average_runs.py --out "$D/avg3" "$D/run1" "$D/run2" "$D/run3"
python3 -c "
import json
for r in ['run1','run2','run3']: print(r, 'cost', round(sum(json.loads(l).get('cost_usd') or 0 for l in open('$D/'+r+'/raw.jsonl')),3))"
echo finished
