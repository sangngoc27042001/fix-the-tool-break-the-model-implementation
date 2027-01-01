# Step 5 smoke test: reproducing 10 historical regressions (2026-12-26)

## Setup

- **Agents.** opencode, local Qwen4-35B-A3B (vLLM on NAISS Arrhenius), one agent per case, 5 in parallel.
- **Sandbox.** Each agent runs under macOS `sandbox-exec` (`~/rq2-repro/sandbox.sb`):
  - no reads of `~/.ssh`, `~/.config`, keychains, `~/.claude`, Documents, Desktop or Downloads;
  - writes only in `~/rq2-repro` and the toolchain folder;
  - network allowed for package installs.
- **Toolchains.** User-local in `~/.local/rq2-toolchains`: Node 24.24, Bun 1.5.0, Go 1.27.5, Rust (rustup), Python 3.12 (uv).
- **Per case.** Plain snapshots of **G−** (B's parent), **G+** (B) and **C+** (C), plus B's and C's diffs and the review evidence (`prepare_cases.py`).
- **Agent task.** `agent_task.md`: run C's regression test on the three versions and expect pass → fail → pass.
- **Case selection.** 10 of the 79 regression pairs whose C changed test files, spread over 6 repositories and 4 toolchains.

## Results (verdicts reviewed by us; the agent's own verdict in brackets where it differs)

| Case | Toolchain | C+ / G+ / G− | Reviewed category | Time |
|---|---|---|---|---|
| Gemini CLI #21487 → #21984 | npm / vitest | pass / fail / pass | **Reproduced** (C's test) | 2 min |
| Gemini CLI #17311 → #18840 | npm / vitest | pass / fail / pass | **Reproduced** (C's test) | 19 min |
| Qwen Code #8472 → #8488 | npm / vitest | pass / fail / pass | **Reproduced** (C's test, no adjustments) | 25 min |
| OpenHands #14316 → #14318 | Python / pytest | pass / fail / pass | **Reproduced with an agent-written property test**: C is a revert without a test; the test checks the URL a pending message is posted to. Needs human review. | 24 min |
| OpenCode #13659 → #14912 | Bun | pass / fail / fail | **Property difference; C's test encodes C's stricter contract.** Native separators kept on G−, lost on G+; G− fails C's extra leading-separator rule. | 1 min |
| Kilo Code #10952 → #11245 | Bun | pass / fail / fail | **Property difference; C's test asserts C's new prompt wording.** G− output still has timestamp-prefixed plan names. | 13 min |
| Goose #10366 → #11837 | Rust / cargo | pass / fail / fail | **Property difference; C's test asserts a layout C introduced.** Test ported to the older API (one rename). | 43 min |
| OpenHands #5576 → #5989 | Python | (no test) | **No executable oracle.** Pure revert without a test; the failure needs the Anthropic API. 1 resume after a malformed tool call. | 1 + 15 min |
| Qwen Code #6751 → #6767 | npm / vitest | [pass / fail / pass] | **No executable oracle.** Pure revert without a test; the agent's probe only asserts that B's method is absent, which is circular. Not counted as reproduced. | 24 min |
| OpenCode #10109 → #11665 | Bun | (inverse) | **No executable oracle.** Pure revert; B's deleted tests pass only on G+. The failure needs an external provider endpoint. | 38 min |

**Summary**

| Category | Cases |
|---|---|
| Reproduced with C's own test | 3 |
| Reproduced with an agent-written property test | 1 |
| Property difference; C's test encodes C's new contract | 3 |
| No executable oracle (pure revert without a test) | 3 |

Every case installed and ran on all three versions; no build failed. Wall time was about 50 minutes for 10 cases at 5 in parallel; the median case took about 21 minutes. Disk use: 37 GB in `~/rq2-repro`.

## Lessons before scaling up

1. **Select by what C adds, not what it touches.** 3 of 10 Cs were pure reverts that delete B's tests.
   - Require that C *adds* a test or test case.
   - Classify pure reverts separately ("no executable oracle") and check them by code inspection only.
2. **C's test is not always a neutral requirement.** In 3 of 10 cases it asserts C's new wording, contract or layout, so it fails on G− too.
   - Add a documented second check: when C's test fails on G− for reasons unrelated to the regression, test the **specific regressed property** named in the review evidence on all three versions.
   - Report it as a separate category, never as "reproduced with C's test".
3. **No self-invented tests without review.** One agent wrote a circular probe (it asserts that B's code is absent).
   - The task must forbid tests that only check whether B's code exists.
   - Any agent-written test is reported separately and reviewed by a human.
4. **Malformed tool calls.** Qwen4 sometimes prints a tool call as text, which ends the run. The resumer (`resume_cases.py`) continues the session; it was needed once in 10 cases.
5. **Drafts.** Agents may write a draft `result.json` early. A result counts as final only when the agent has stopped and the file is not a draft.
6. **Tunnel.** Brief stalls of the SSH-multiplexed vLLM tunnel did not affect the agents. Most of the time is spent on dependency installs, not on the model.

## Files

- **Scripts:** `prepare_cases.py`, `agent_task.md`, `run_cases.py`, `resume_cases.py`, `monitor_cases.py`.
- **Per-case results:** `smoke_results/<case>/`, with `case.md`, `result.json`, `agent.json` and `resumes.json`.
- **Full working trees and agent streams:** `~/rq2-repro/cases/` (not in git).
