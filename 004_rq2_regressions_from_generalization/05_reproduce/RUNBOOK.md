# Step 5 runbook

## Before each session (the user)
1. Open the SSH master: `ssh -fN arrhenius` in a terminal (password + 2FA). Claude cannot do this step.
2. Start the Qwen4 vLLM job and forward the port: `bash gpu_resources/NAISS_SUPR/vllm/qwen4_opencode.sh`.

## Then (Claude), from `implementation_v2/004_rq2_regressions_from_generalization/`
1. **Watchdog**: `python3 05_reproduce/vllm_watchdog.py`
   - It submits a successor job about 25 minutes before the current one ends, moves the port forward to it, and cancels the old job.
   - It never submits when no pipeline is running.
2. **Run**, one of:
   - verify the 17 candidates from the first blind run:
     `python3 05_reproduce/pipeline.py verify --run verify_blind20 --cases ~/rq2-repro/blind --workers 4`
   - blind v2 on the same 20 cases (to compare detection with v1):
     `python3 05_reproduce/pipeline.py blind --run blind20_v2 --keys 05_reproduce/keys_blind20.txt --workers 6`
   - all 866, batch by batch:
     `python3 05_reproduce/pipeline.py blind --run all866 --keys 05_reproduce/keys_all866_batch01.txt --workers 6`
     (then batch02 … batch09; resumable and skips done cases)
3. **Monitor**: `python3 05_reproduce/monitor_pipeline.py --run <run> --keys <keys file>`, in a Terminal window.

## What the pipeline guarantees
- **Per case:** prepare → blind tests (v2 prompt; resumed up to 3 times after malformed tool calls) → if transitions, verify in the same folder → save to `05_reproduce/runs/<run>/<case>/` → delete the working trees.
- **Waits** while vLLM is unreachable, and **pauses** while free disk is below 100 GB.
- **Sandbox:** `~/rq2-repro/sandbox.sb`. No reads of `~/.ssh`, `~/.config`, keychains, `~/.claude` or Documents; writes only in `~/rq2-repro` and the toolchains.
- **Logs:** `runs/<run>/log.jsonl` (events), `runs/<run>/config.json` (prompt hashes and arguments), `~/rq2-repro/watchdog.log`.
