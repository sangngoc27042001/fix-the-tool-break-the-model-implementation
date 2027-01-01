# Blind v2 and verification on the same 20 PRs (2026-12-27)

## Runs

- **`verify_blind20`.** The verification agent (`agent_task_verify.md`, Qwen4) checked the 17 candidates of blind v1, asking three questions:
  - reproducible (2 runs per version)?
  - realistic input (callers)?
  - unintended (B's description and tests)?
- **`blind20_v2`.** Blind prompt v2 (`agent_task_blind_v2.md`) on the same 20 PRs through `pipeline.py`. v2 tests every function B edits, crosses B's conditions, asserts on generated text, and reports differences without judging them. Every transition then goes to the same verification agent.
  - About 35 minutes for 20 PRs at 6 in parallel. 2 resumes in total; working trees deleted automatically.
  - One transition was dropped by a filter bug (`Gplus_rerun` written as free text). The bug was fixed and the transition re-verified with `pipeline.py reverify`.

## Known regressions (10 PRs): is the known regression's mechanism found and verified?

| PR | v1 (agent judges itself) | v1 + verify | v2 + verify |
|---|---|---|---|
| Gemini CLI #17311 | judged intended | – | **found** (configured MCP env vars dropped; the 2 security changes correctly judged intended) |
| Gemini CLI #21487 | found | found | **found** |
| OpenCode #13659 | found | found | **found** |
| OpenCode #10109 | found | found | **found** |
| OpenHands #5576 | missed | – | **found** (the one-line `FinishTool` side edit) |
| Qwen Code #6751 | missed | – | **found** (Qwen3 think tags parsed; no oracle existed in the history) |
| OpenHands #14316 | found | **verifier wrong: "intended"** | missed |
| Qwen Code #8472 | missed | – | area reached; judged intended (the test did not use a non-Qwen model) |
| Kilo Code #10952 | missed | – | missed (timestamp prompt text not tested) |
| Goose #10366 | missed | – | missed |
| **Found** | **4 / 10** | **3 / 10** | **6 / 10** |

Across both runs, 7 of 10 known regressions are found at least once (v2's 6 plus OpenHands #14316 from v1).

## Normal PRs (10): regressions verified by the Qwen4 verifier

| PR | v1 + verify | v2 + verify | Both runs agree |
|---|---|---|---|
| Goose #4160 (429 loses rate-limit handling) | 2 regressions | 2 regressions | ✅ |
| Qwen Code #1284 (string-typed `"True"` converted to boolean) | 2 regressions (+1 unrealistic) | 1 regression (+1 intended) | ✅ |
| Kilo Code #11249 (error shows code instead of type) | 1 regression | 1 regression (+3 intended) | ✅ |
| OpenHands #1740 (JSON with `}` in a string truncated) | 2 regressions | 0 (3 intended; different tests) | ❌ found in v1 only |
| OpenHands #6318 | 0 | 1 regression (+12 intended) | ❌ v2 only |
| Gemini CLI #18965 (Windows path label) | 1 regression ("plausible" input) | 0 (1 unrealistic, 2 intended) | ❌ conflicting realism |
| Gemini CLI #26339 | 1 regression ("plausible") | 0 (1 intended, re-verified) | ❌ |
| Qwen Code #10032, OpenCode #29991, OpenCode #7847 | 0 | 0 | ✅ none |

## What this shows

1. **v2 detects more known regressions: 6 of 10, against 4 of 10 for v1.** The gains come exactly from the v2 changes:
   - covering side edits (OpenHands #5576);
   - not letting the generator judge intent (Gemini CLI #17311).
2. **Run-to-run variability is real.** Each version finds cases the other misses (OpenHands #14316 for v1; OpenHands #1740 for v1 on normal PRs). Two runs per PR found 7 of 10.
3. **The Qwen4 verifier is useful but not final.** It sorts many transitions correctly (OpenHands #6318: 12 intended, 1 regression; Gemini CLI #17311: 1 regression, 2 intended), but it makes errors in both directions:
   - called a known regression intended (OpenHands #14316, v1);
   - probably called an intended change a regression (Kilo Code #10952: the case-insensitive mode names that B lowercases on purpose);
   - gave inconsistent realism ratings for the same kind of input across runs (Gemini CLI #18965).
4. **Normal PRs.** 3 of 10 PRs have a regression that both independent runs found and verified (Goose #4160, Qwen Code #1284, Kilo Code #11249). 3 more have one in only one run.
   - Even the conservative count suggests that history-based detection misses a substantial share of regressions.
   - These are still Qwen4 verdicts only.

## Implications for the 866 run

- **Use v2.**
- **Consider two blind runs per PR** for recall (7 of 10 against 6 of 10), at about double the cost.
- **Count a regression only after a second review** (Sonnet, then the authors) and only with a **realistic** input (not "plausible"). The Qwen4 verifier is the first filter.
