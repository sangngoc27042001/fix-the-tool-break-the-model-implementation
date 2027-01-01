# Step 5 on all 866 PRs: blind detection + verification (DeepSeek V4.1 Flash), 2026-12-28/29

All counts below are **verifier verdicts only** (DeepSeek, `agent_task_verify.md`). None has passed the planned second review (Sonnet, then the user). Per-PR data: `all866_per_pr.csv` (script: `summarize_all866.py`).

## Setup

- **Pipeline.** `pipeline.py blind` with blind prompt v2 and the verify stage. One blind run per PR. 6 agents in parallel, sandboxed.
- **Model.** `deepseek/deepseek-v4.1-flash-1214` via OpenRouter in opencode, with reasoning on at the provider-default effort. That default is **high**: OpenRouter model metadata gives `default_enabled: true, default_effort: "high"` (accessed 2026-12-29), and opencode sent no override (`variant: "default"`).
- **Counting rule** (user decision, 2026-12-28): a PR counts as a Step 5 regression if at least one G− → G+ transition has verifier verdict `regression` **and** input realism `realistic`.
  - Transitions judged `regression` with a merely `plausible` input (198) are not counted.

| Run | PRs | Stage limit | When | Cost |
|---|---|---|---|---|
| `all866` | 838 (stopped by the $50 spend guard) | 30 min | 2026-12-28 10:11 to 2026-12-29 07:05 | $50.11 |
| `retry60` | the 29 cases of `all866` stopped by the time limit | 60 min | 2026-12-29 09:06–11:43 | $8.12 |
| `rest28` | the 28 PRs the spend guard cut off | 30 min | 2026-12-29 16:32–17:33 | $1.55 |
| `rest28r` | the 1 case of `rest28` stopped by the time limit (Codex #15946) | 60 min | 2026-12-29 17:34–17:50 | $0.03 |
| **Total** | **866** | | | **$59.81** |

The 60-minute retries replace the 30-minute results. Median stage time: 3.7 min for blind and 1.4 min for verify.

## Coverage

| Outcome | PRs |
|---|---|
| Transitions found (at least one G− pass → G+ fail, reproduced) | 698 |
| No transition (all preservation tests pass on both versions) | 158 |
| No final result: the agent did not finish its report after 3 resumes | 7 |
| Timed out twice (30 min, then 60 min): Qwen Code #4333, #7028, #10427 | 3 |
| **Total** | **866** |

The 10 PRs without a result are counted below as "no regression found" (user decision, 2026-12-29). The 7 no-final-result cases are Kilo Code #7690 and #16455, Goose #5825, OpenHands #18394, Qwen Code #6216 and #18672, and Gemini CLI #15060.

## Transitions and verdicts

- **Unit.** One (PR, preservation test) pair: a test the blind agent wrote for B that passes twice on G− and fails twice on G+.
- **Tests.** Median 10 per PR; the prompt asks for 4–10.
- **Transitions.** 3,251 in total.

| Verifier verdict | Transitions |
|---|---|
| intended change | 2,507 (77.1%) |
| regression, realistic input | **389** (12.0%) |
| regression, plausible input (not counted) | 198 (6.1%) |
| unrealistic input | 151 (4.6%) |
| unclear / flaky or environment | 6 |

Several pairs in one PR can come from the same broken behaviour. So 389 counts test pairs, not distinct regressions.

## PRs with a Step 5 regression

**228 of 866 PRs (26.3%, Wilson 95% CI 23.5–29.4%).**

Most of these PRs have a single counted regression: 133 have 1, 56 have 2, and 39 have 3 or more.

| Agent | PRs | Step 5 regression PRs | Share | History regression PRs (Step 2) |
|---|---|---|---|---|
| Qwen Code | 281 | 47 | 16.7% | 27 |
| Gemini CLI | 196 | 74 | 37.8% | 25 |
| OpenCode | 111 | 23 | 20.7% | 13 |
| OpenHands | 97 | 28 | 28.9% | 12 |
| Goose | 72 | 29 | 40.3% | 6 |
| Codex | 55 | 13 | 23.6% | 2 |
| Kilo Code | 40 | 11 | 27.5% | 2 |
| Cline | 9 | 1 | 11.1% | 0 |
| Crush | 5 | 2 | 40.0% | 0 |

## Comparison with the history-based labels (Step 2)

The comparison base is the 87 PRs with a confirmed regression in Step 2 (`data/regressions.csv`).

| | Step 5 regression | No Step 5 regression |
|---|---|---|
| **Step 2 regression** (87) | 41 | 46 |
| **No Step 2 regression** (779) | 187 | 592 |

- **Recall against the history labels is 41 of 87 (47%) at PR level.** This counts any counted regression in the PR, *not* necessarily the same behaviour that the later fix C repaired. In the 20-PR pilot, where the mechanism was checked by hand, DeepSeek found the known mechanism in 6 of 10.
- **History-labelled PRs where the blind run found no transition at all:** 6 of 87. In 40 others it found differences, but the verifier judged them intended, or the input only plausible or unrealistic.
- **187 PRs have a Step 5 regression with no regression in the history.** If they survive review, history-based detection misses most regressions. In the pilot, DeepSeek confirmed more regressions on normal PRs than either Qwen4 run; that could be better coverage or a more lenient verifier, and only the review can tell which.

## Caveats

1. **Verifier verdicts only.** Every counted regression still needs the second review (Sonnet, then the user).
2. **One blind run per PR.** The pilot showed run-to-run variability: two runs together found 7 of 10 known regressions, against 6 of 10 for one.
3. **The agent chooses what to test.** It tests only functions B edits, with about 10 tests regardless of PR size. A PR without a counted regression means "none found by these tests", not "none exists".
4. **Agent mix.** The per-agent shares mix repository size, test infrastructure and how easily the blind agent can build each project (Rust and large TypeScript repos time out more often).
5. **Coverage.** 10 PRs have no result.

## Next steps

1. Second review of the 389 counted pairs (228 PRs): Sonnet first, then the user for disagreements. Also group the pairs into distinct regressions per PR.
2. Optional: Sonnet review of a sample of the 198 "plausible" pairs, to estimate what the realism rule drops.
3. After the review, write the 2c results: the share of generalization PRs with an executed regression, and its overlap with the history-based count.

## Second review (DeepSeek V4.1 Flash, effort max, v3 setup), 2026-12-29

**Setup.** All 228 PRs and 389 counted pairs: the 20 pilot PRs from `review_pilot_v3`, plus `review_rest208`.
- Prompt: `agent_task_review.md`, with the tightened intent rule and the stay-in-folder rule.
- Sandbox: a separate profile per PR.
- Cost: $0.29 (pilot) + $2.65 (208 PRs) = **$2.94**.
- Merged by `summarize_review.py`, which writes `review228_pairs.csv` and `review228_for_user.md`.

**Outcome:**

| | Count |
|---|---|
| Pairs confirmed | **309 of 389** (79%) |
| PRs with at least one confirmed regression | **187 of 866** (21.6%) |
| Distinct regressions (pairs grouped by shared cause) | 231 |
| History-regression PRs still confirmed | 38 of the 41 found in Step 5 (lost: Kilo Code #13859, OpenHands #19999, OpenCode #7962) |

**Why the 80 rejected pairs were rejected:**

| Reason | Pairs |
|---|---|
| unsound test | 64 |
| intended | 5 |
| input plausible / unrealistic / synthetic | 9 |
| other | 2 |

**Pairs for the user's decision: 113** (`review228_for_user.md`):
- 76 rejected;
- 4 rejected and flagged;
- 33 confirmed but flagged `need_review_again`.

These numbers become final only after the user's decisions.
