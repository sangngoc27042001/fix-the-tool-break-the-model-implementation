# run2: one row per B PR (B = any merged PR), screened with Qwen4

**Question per row:** is B a patch generalization of one of its candidate bug-fixing A's (A in the 8,260)?

## Inputs (`input/`)
- `b_rows.json`: 8,512 B rows. Built by `../../08_build_B_rows.py` from `../../candidates.csv` (A and B both in the 8,260) and `../../outside_all_rewrite.csv` (B outside the 8,260, read from the bare clones).
- Candidate rule: B removed at least 1 non-trivial source/config line that A added (exact text, same file).
- Filters: B title not revert/docs/ci/build/test/style/release/bump (feat and chore allowed); B at most 1,000 changed source+config lines; B merged 0-365 days after A. No condition on A's title.
- Config files (.json, .yaml, .toml) are in the diffs; tests, .md, snapshots and lock files are not.

## Prompts (`prompts/`, frozen copies)
- `screen_system_prompt_v3.md`: multi-A screening. Types: unrelated / consolidation / new_site / new_input / none. Verdict: yes / maybe / no / unknown.
- `coding_system_prompt_v1.md`: coding pass for yes/maybe rows (code at G- and G+, quoted trigger before/after).

## Outputs
- `screen/results.jsonl` (one JSON line per B, resumable), `screen/progress_results.json`
- `coding/results.jsonl`, `coding/progress_results.json`
- `logs/`: console logs of each step

## Model / serving
Qwen/Qwen4-35B-A3B-FP8 served as `qwen4` by vLLM on one GH200 (Arrhenius), temperature 0.2. See `gpu_resources/NAISS_SUPR/vllm/serve_qwen4.sbatch`.

## Scripts
`../../lib_prs.py`, `../../09_screen_B_rows.py`, `../../10_code_events.py`, `../../04_status.py`.

## Results (2026-12-17)
- Screening: 8,501/8,512 B rows done; yes 953, maybe 1,077, no 6,421, unknown 50, error 11.
- Coding pass on yes+maybe (2,030 rows): expanded 1,326, unknown 356, preserved 144, bidirectional 133, contracted 32, null 32, error 7.
- Not validated against human labels. `expanded` share (65%) looks too high; check quoted evidence before use.
- GPU job 6874621 cancelled after ~2h25m.

## Coding v2 (stricter expand rule, 2026-12-17)
- Prompt `coding_system_prompt_v2.md`: model lists old members, marks each kept/lost with a quoted G+ line; `scope_change` is derived in `10_code_events.py`, not chosen by the model. Output: `coding/v2.jsonl`.
- 2,024/2,030 rows: expanded 1,147, unknown 414, bidirectional 276, preserved 148, contracted 39, error 6 (all "no merge commit found for B").
- v1 -> v2: of 1,297 v1 `expanded` rows with a v2 result, 142 became bidirectional and 138 unknown (1,017 stayed expanded).
- Not validated against human labels. GPU job 6878640 cancelled after ~1h.
