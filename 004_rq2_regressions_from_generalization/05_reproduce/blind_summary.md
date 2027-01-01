# Step 5 blind detection run: 10 normal + 10 regression PRs (2026-12-26)

## Setup

- **The 20 cases.**
  - 10 **normal** generalization PRs: random, stratified by repository, among PRs followed for the full 90 days with no confirmed regression (`blind_normal_keys.txt`).
  - The **same 10 regression PRs** as the smoke test.
  - Shuffled under opaque ids `case01`–`case20`. The key → group mapping is in `blind_mapping.csv`, outside the sandbox.
- **What each agent sees.** Only B: G−, G+, B's diff, B and A's descriptions with the focused diff, and B's RQ1 labels. No C, no later history, no group label (`prepare_blind.py`).
- **Agent task** (`agent_task_blind.md`):
  - write 3–8 **preservation tests** for behaviour B was not meant to change;
  - make them pass on G−, then run the same file on G+;
  - assess every pass → fail as regression, intended change or noise.
- **Agents and sandbox.** Same as the smoke test (opencode, local Qwen4, `sandbox-exec`); 6 in parallel. Wall time about 40 minutes; median 8 minutes per case, maximum 28. No resumes were needed.

## Regression group: can the blind generator find the known regression?

| Case | PR | Known regression (from history) | Blind result |
|---|---|---|---|
| case09 | OpenHands #14316 | ACP pending messages posted to a non-existent endpoint | **Found**: its test asserts the standard events URL; G+ posts to `/api/acp/...` |
| case12 | Gemini CLI #21487 | `robustRealpath` re-throws non-ENOENT errors (EISDIR) | **Found the mechanism**: ENOTDIR and ELOOP now throw; `isPathAllowed` throws instead of returning false |
| case14 | OpenCode #13659 | backslashes converted to `/` in relative paths | **Found**: `normalize("src\\app.ts")` gives `src/app.ts` on G+ |
| case15 | OpenCode #10109 | Claude via non-Anthropic SDKs gets thinking-budget variants | **Found the mechanism** (Claude on cerebras, togetherai, xai, deepinfra); the exact openai-compatible endpoint change was judged "intended" |
| case05 | Gemini CLI #17311 | configured MCP env vars stripped | **Transition found, judged intended**: tested with a secret-named variable, so it read as B's security purpose |
| case07 | Qwen Code #8472 | `tool_choice: required` stripped for non-Qwen model + effort on DashScope | **Missed**: the failing combination was never tested together |
| case16 | Goose #10366 | thinking blocks re-ordered after split tool calls | **Missed** |
| case17 | OpenHands #5576 | `FinishTool` gets `parameters={}` and Anthropic rejects it | **Missed**: tests focused on B's main config feature, not the one-line side edit |
| case18 | Kilo Code #10952 | plan-file instruction lost the timestamp prefix (prompt text) | **Missed**: the reminder wording was not asserted |
| case19 | Qwen Code #6751 | tagged-thinking parsing change (C is a revert without a test) | **Missed** |

**Detection: 4 of 10 found blind** (5 of 10 if transitions judged "intended" also count).

## Normal group: what does the generator flag on PRs with no recorded regression?

| Case | PR | Blind result | Candidate (to verify) |
|---|---|---|---|
| case03 | Qwen Code #1284 | 3 candidates | Boolean-like strings converted to booleans even for fields **declared as strings**; schema validation now fails |
| case08 | OpenHands #1740 | 2 candidates | Valid JSON with `}` inside a string value is **silently truncated** (`a} b} c` → `a`) |
| case13 | Goose #4160 (bidirectional) | 2 candidates | HTTP 429 and Google `RESOURCE_EXHAUSTED` no longer map to `RateLimitExceeded`; they lose rate-limit handling |
| case02 | Gemini CLI #26339 | 1 candidate | Input buffer cleared and not restored when the prompt is restored during tool execution |
| case10 | Kilo Code #11249 | 1 candidate | Error with `type` and `code` but no message now shows the code instead of the type |
| case20 | Gemini CLI #18965 | 1 candidate | Windows-style image path label mangled on POSIX: backslashes stripped before labelling |
| case01, case04, case06, case11 | OpenCode #29991, Qwen Code #10032, OpenCode #7847, OpenHands #6318 | none | — |

Plus 1 extra candidate in regression case12: literal `%2F..%2F` in a filename is now URI-decoded and rejected.

**6 of 10 normal PRs have candidates.** These are *candidates*, not regressions. Each still needs verification:
- is the behaviour one B should have kept (a regression), or B's intended change, or noise?
- the same review chain as Step 2, then the authors.

Several look substantive (case03, case08, case13); others may be intended or edge cases (case10, case20).

## What this shows

1. **Blind generation finds real regressions:** 4 of 10 known ones, without seeing the fix. The hits are behaviours with a clear computed output (URLs, paths, error handling, variant tables).
2. **The misses have recognisable causes:**
   - a combination of inputs that was not tested together;
   - a small side edit B barely describes;
   - behaviour in prompt text;
   - complex message ordering.

   These point to prompt improvements: test the side edits in B's diff explicitly; assert on generated prompt text; cross the inputs of B's new conditions.
3. **The agent's own assessment is the weak link.** In two regression cases (case05 and case15), the right transition was found but labelled "intended". Verification of transitions must not rely on the generating agent.
4. **Normal PRs are not clean.** 6 of 10 have candidates. If even part of them verify as real, history-based detection (Step 1–2) misses many regressions, and the 10% rate in 2a is a lower bound.

## Files

- **Scripts and prompts:** `prepare_blind.py`, `agent_task_blind.md`; `run_cases.py`, `resume_cases.py` and `monitor_cases.py`, run with `RQ2_CASEDIR=blind`.
- **Mapping and selection:** `blind_mapping.csv`, `blind_normal_keys.txt`.
- **Per-case results:** `blind_results/<case>/`, with `case.md`, `result.json`, `agent.json` and the preservation test file.
- **Full working trees:** `~/rq2-repro/blind/` (not in git).
