#!/bin/bash
# Stops the all866 pipeline if OpenRouter spend since the baseline exceeds LIMIT (USD). Checks every 5 min; logs to ~/rq2-repro/spend_guard.log.
LIMIT=${LIMIT:-50}; RUN=${RUN:-all866}; K=$(cat ~/rq2-repro/home/.config/opencode/openrouter_key); B=$(awk '{print $NF}' ~/rq2-repro/openrouter_baseline_$RUN.txt)
while pgrep -f "${PAT:-pipeline.py blind --run $RUN( |$)}" >/dev/null || [ "${FIRST:-1}" = 1 ]; do FIRST=0
  U=$(curl -s -m 20 https://openrouter.ai/api/v1/key -H "Authorization: Bearer $K" | python3 -c "import json,sys; print(json.load(sys.stdin)['data']['usage'])" 2>/dev/null)
  if [ -n "$U" ]; then S=$(python3 -c "print(round($U-$B,3))"); echo "$(date '+%F %T') spend \$$S" >> ~/rq2-repro/spend_guard.log
    if python3 -c "import sys; sys.exit(0 if $U-$B > $LIMIT else 1)"; then echo "$(date '+%F %T') LIMIT \$$LIMIT EXCEEDED: stopping pipeline" >> ~/rq2-repro/spend_guard.log
      pkill -f "${PAT:-pipeline.py blind --run $RUN( |$)}"; pkill -f "opencode run --standalone"; exit 1; fi; fi
  sleep 300; done
