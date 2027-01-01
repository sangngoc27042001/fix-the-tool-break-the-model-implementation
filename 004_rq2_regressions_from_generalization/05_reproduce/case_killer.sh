#!/bin/bash
# Stops runaway agents: any case whose current stage (blind or verify) started more than MAX_MIN minutes ago gets its opencode
# processes killed (also any resume the pipeline starts afterwards). The pipeline then saves the case without a final result.
# Logs to ~/rq2-repro/case_killer.log. Runs while the all866 pipeline runs.
MAX_MIN=${MAX_MIN:-60}; RUN=${RUN:-all866}; LOG=${LOG:-$HOME/rq2-repro/case_killer.log}
while pgrep -f "${PAT:-pipeline.py blind --run $RUN}" >/dev/null; do
  for s in ~/rq2-repro/pipeline/$RUN/*/*.started; do
    [ -f "$s" ] || continue
    age=$(( ($(date +%s) - $(cut -d. -f1 "$s")) / 60 ))
    if [ $age -ge $MAX_MIN ]; then
      d=$(dirname "$s"); c=$(basename "$d")
      pids=""; for p in $(pgrep -f "opencode run --standalone"); do cwd=$(lsof -a -d cwd -p $p -Fn 2>/dev/null | grep '^n' | sed 's/^n//'); [ "$cwd" = "${d%/}" ] && pids="$pids $p"; done
      if [ -n "$pids" ]; then kill $pids 2>/dev/null; echo "$(date '+%F %T') killed $c ($(basename $s .started) stage, ${age} min)" >> "$LOG"; fi
    fi
  done
  sleep 60
done
