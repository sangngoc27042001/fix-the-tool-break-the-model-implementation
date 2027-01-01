# RQ2 progress tracker

Last updated: 2026-12-29 18:00 (all 866 PRs processed; see 05_reproduce/all866_summary.md).

## Done

| # | Step | Result | Where |
|---|---|---|---|
| 1 | **Candidate corrections** from history (revert, cross-reference, forward line trace, reopened issue; 90-day window) | 1,503 (B, C) pairs for 561 of 866 PRs | `data/candidates.csv`, `01_*`–`03_*` |
| 2 | **Classification**: Qwen4 agents → Sonnet review → Opus adjudication → user decisions (precision first) | **112 regression pairs in 87 of 866 PRs (10.0%)** | `data/step2_pairs.csv`, `data/regressions.csv`, `02_classify/` |
| 3 | **2b, characteristics associated with regressions** (Fisher, BH) | Bidirectional scope 23.2% vs 9.1% (q = 0.011); size: 3.7% → 15.8% across quarters (trend p < 0.0001) | `04_analysis.py`, `results/step4_tables.md` |
| 4 | **Mechanism taxonomy** (TnT-LLM, bottom-up; no category limit; runs B and C; 9 robust + 7 new categories) | 16 provisional categories (possibly 6 themes); **awaiting user approval** | `03_mechanisms/run/combined_taxonomy.md` |
| 5 | **Smoke test: reproduce 10 historical regressions** (G−, G+, C+ with C's test; sandboxed Qwen4 agents) | 3 reproduced with C's test, 1 with an agent-written test, 3 where C's test encodes C's new contract, 3 with no oracle (reverts) | `05_reproduce/smoke_summary.md` |
| 6 | **Blind detection v1** (10 regression + 10 normal PRs; preservation tests, no C) | 4 of 10 known regressions found blind; 6 of 10 normal PRs with candidates | `05_reproduce/blind_summary.md` |
| 7 | **Pipeline for scale**: auto cleanup, resume, verify stage, vLLM watchdog, monitor | Built and tested offline | `05_reproduce/pipeline.py`, `RUNBOOK.md` |
| 8 | **Write-up** | 2a, 2b, 2c (method) in `RQ2_results.md`; RQ1 1d commented out; RQ1 per-agent number fixed | `RQ2_results.md` |
| 9 | **Verify the v1 candidates** (`verify_blind20`) | 15 of 17 confirmed by the Qwen4 verifier. 1 known regression wrongly called intended (OpenHands #14316). | `05_reproduce/v2_and_verify_summary.md` |
| 11 | **DeepSeek V4.1 Flash pilot, same 20 PRs** (`pilot_deepseek20`) | **$0.698 for 20 PRs** (about $30 for all 866), 25 min (about 18 h for 866). 6 of 10 known regressions found (a different 6 from Qwen4 v2). | `05_reproduce/pilot_deepseek20_summary.md` |
| 10 | **Blind v2 + verify on the same 20** (`blind20_v2`) | **6 of 10 known regressions found** (v1: 4). Normal PRs: 3 of 10 have a regression found and verified in both runs. | `05_reproduce/v2_and_verify_summary.md` |

## Step 5 on all 866 PRs: done (2026-12-29)

| Item | Result |
|---|---|
| Runs | `all866` (838 PRs, stopped by the $50 guard), `retry60` (29 time-limited cases at 60 min), `rest28` (the 28 cut-off PRs, user allowed $5 more), `rest28r` (1 time-limited case at 60 min). Total **$59.81**. |
| Model | DeepSeek V4.1 Flash 1214 via OpenRouter; reasoning at the provider default effort **high** (OpenRouter metadata, accessed 2026-12-29; opencode `variant: default`). |
| Coverage | 866 processed: 698 with transitions, 158 without, 10 without result (3 timed out twice, 7 no final report after 3 resumes). The 10 count as "no regression found" (user decision). |
| Verifier result (not yet reviewed) | 3,251 transitions; **389 regression pairs with realistic input in 228 PRs (26.3%, CI 23.5–29.4%)**; 198 regression pairs with only plausible input not counted. |
| vs history (87 Step 2 PRs) | 41 found here, 46 not; 187 PRs with a Step 5 regression and none in the history. |
| Summary | `05_reproduce/all866_summary.md`, per-PR `05_reproduce/all866_per_pr.csv`, script `05_reproduce/summarize_all866.py` |
| Second review (2026-12-29) | DeepSeek V4.1 Flash at effort **max** (verified in the request body), tightened intent rule, per-case sandbox isolation (v3; pilots v1–v3 in `05_reproduce/review_pilot20_summary.md`). All 228 PRs, $2.94. **309 of 389 pairs confirmed; 187 PRs (21.6%); 231 distinct regressions.** 113 pairs await the user's decision (`05_reproduce/review228_for_user.md`). Key and provider removed afterwards. |
| Key | OpenRouter key and provider removed from the sandbox after every run (last: 2026-12-29 20:25; scan clean). |
| Earlier issues | Runner crash at 389 (malformed `tests` entry; fixed, per-case errors now saved). Duplicate guard/killer after the restart (stopped). |

## Next

1. **Decided by the user (2026-12-28) for the 866 run:**
   - v2 prompt;
   - **one blind run per PR** (no second run, no sample re-run);
   - a regression counts only if the Qwen4 verifier says regression with a **realistic** input, then a Sonnet review confirms it, and the user decides disagreements.
2. **Decided (2026-12-28): DeepSeek for the 866 run.** Running (9 batches of about 100, `keys_all866_batch01–09.txt`).
3. User decision: approve the mechanism taxonomy (16 categories / 6 themes). Then final labelling of the 112 pairs plus scope position (entered / left / both).
4. Write 2c results and 2d (mechanisms and why).

## Open issues

- `RQ2_results.md` line 11 says the authors re-checked the positives. This is not yet true: they were re-checked by Sonnet and Opus, and only 5 pairs were decided by the user.
- Threats to collect for the paper:
  - no second human coder;
  - the candidate filter requires that B rewrites A's lines;
  - golden-sample shares differ from the full set;
  - recent PRs are observed for less than 90 days;
  - only recorded regressions are counted.
- The paper agent asked for confirmation of the "first study" wording, the title, and the Qwen Code #3882 → #11049 example.
