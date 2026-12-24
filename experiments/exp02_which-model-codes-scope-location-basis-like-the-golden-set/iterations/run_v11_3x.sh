#!/bin/zsh
# DeepSeek V4.1 Flash, prompts v11 (v10 + codebook rules R1-R16), 3 full runs on the 267 golden events, then average.
cd "/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set"
run() { python3 src/run_chat.py --model deepseek/deepseek-v4.1-flash-1214 --prompts prompts_v11 --max-tokens 24000 --workers 32 --max-usd 3 --run runs/2026-12-23_deepseek-v4.1-flash_v11_run$1 2>&1 | tail -1 | sed "s/^/run$1: /"; }
run 1 & run 2 & run 3 &
wait
python3 src/average_runs.py --out runs/_avg3_v11 runs/2026-12-23_deepseek-v4.1-flash_v11_run1 runs/2026-12-23_deepseek-v4.1-flash_v11_run2 runs/2026-12-23_deepseek-v4.1-flash_v11_run3
echo finished
