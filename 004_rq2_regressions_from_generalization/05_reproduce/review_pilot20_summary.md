# Second-review pilot: DeepSeek V4.1 Flash at effort max, 20 PRs (2026-12-29)

## Setup

- **Reviewer.** `review.py` with `agent_task_review.md`. Model: `deepseek/deepseek-v4.1-flash-1214#max`. A captured request body confirmed `"reasoning_effort": "max"`; the earlier runs sent no effort, so OpenRouter's default `high` applied.
- **Inputs.** Per PR: G− and G+ rebuilt from the bare clone, B's diff and description, the saved preservation test, and the counted pairs with the first verifier's evidence. The reviewer is told not to trust that evidence. It reads and searches only, without building or running anything.
- **Questions per pair.** Sound test? Realistic input? Unintended? Then `confirmed_regression`, `not_regression` or `unclear`, a `need_review_again` flag, and a grouping into distinct regressions.
- **Sample.** 20 of the 228 PRs, with 34 counted pairs:
  - the 13 PRs from the earlier 20-PR pilot that are among the 228;
  - 7 random others (seed 20261229, `keys_review_pilot20.txt`).

## Cost and time

| | |
|---|---|
| Cost | **$0.41** for 20 PRs ($0.020 per PR), so **about $4.70 for all 228** |
| Tokens | 2.6 M input + 24.7 M served from cache; 0.13 M output + 0.47 M reasoning; 493 steps |
| Time | median 1.5 min per PR (max 28.7 min); about 30 min wall time at 6 in parallel |

## Verdicts

- **23 of 34 pairs confirmed (68%) and 11 rejected.** The 23 confirmed pairs form 15 distinct regressions in 14 PRs.
- `need_review_again` was set on only 2 pairs.

## Reference check: the 6 PRs with a known regression in the history

**Comparison base.** The broken behaviour that the later fix C repaired, from `data/step2_pairs.csv`.

| PR | Known regression (fixed by C) | Counted pair tests it? | Reviewer |
|---|---|---|---|
| Qwen Code #8472 | `tool_choice` stripped for non-Qwen models with reasoning effort (C #8488 and others) | yes | **confirmed** ✓ |
| Gemini CLI #21487 | `resolveToRealPath` no longer falls back on errors (C #21984) | yes | **confirmed** ✓ |
| Gemini CLI #17311 | explicit MCP server env vars sanitized away (C #18840, a revert; C #18837) | yes, 2 pairs | **rejected as intended** ✗ |
| OpenHands #5576 | `FinishTool` gains `parameters={}` and Anthropic rejects it (C #5989, a revert) | yes | **rejected as intended** ✗ |
| Kilo Code #10952 | default `.kilo/plans` directory no longer created (C #11505) | yes (1 of 2 pairs) | **rejected as intended** ✗ |
| Goose #10366 | thinking moved in replayed history (C #11837) | yes | **rejected (unsound, intended)** ✗ |

**The reviewer keeps 2 of 6 known regressions and rejects 4.** The first verifier had counted all 6. For all 4 rejections the reason is the same: the change "follows directly from B's goal". Yet the developers later reverted or fixed it.

The prompt rule *"A change that follows directly from B's stated goal counts as intended, even if B's tests do not cover this exact input"* produces exactly this error. B deliberately edits the code, but the effect on these inputs is a side effect that the developers did not want.

## What this means

1. **Cost is no obstacle:** about $4.70 for the full 228.
2. **As written, the review step lowers recall on known regressions** from 6/6 to 2/6. On the other 14 PRs there is no reference, so its precision gain cannot be measured.
3. **The intent rule needs a fix before the full run.** Count a change as intended only if B's description, tests or comments state **this specific** behaviour change. A deliberate edit whose effect on other inputs B does not mention counts as unintended.
4. **Rerun the same 20 PRs** with the revised rule (about $0.40). The check: does the reviewer keep the 6 known regressions while still rejecting obvious non-regressions, such as Codex #15917's informational stdin notice or Qwen Code #10032's deliberate deduplication?

---

## Rerun with the tightened intent rule (user decision, 2026-12-29)

**Rule change** in `agent_task_review.md`:
- `intended` only if B's description, tests or comments state *this specific* behaviour change, and the reviewer must quote it;
- `unintended` if B deliberately edits the code but does not mention the effect on this input.

**Two runs on the same 20 PRs:**
- **v2:** the new rule only.
- **v3:** the new rule, plus "stay inside the case folder", plus **sandbox isolation**: a per-case profile denies reading other case folders and run logs.
  - **Why v3 was needed.** In v2, two reviewers (Qwen Code #4943, Goose #10366) listed or read *other* cases' folders, apparently looking for an output example. Qwen Code #4943 read another PR's `review.json`. In v1, Gemini CLI #26339 tried to.
  - **v3 isolation check.** No such reads in v3: a test showed sibling reads, sibling writes and run-log reads all fail with "Operation not permitted".

| | v1 (old rule) | v2 (new rule) | **v3 (new rule + isolation)** |
|---|---|---|---|
| Cost (20 PRs) | $0.41 | $0.40 | **$0.29** |
| Pairs confirmed | 23 / 34 | 29 / 34 | **30 / 34** |
| Known regressions kept (6 PRs, 8 reference pairs) | 2 PRs | 5 PRs | **6 PRs (all 8 pairs)** |
| `need_review_again` | 2 | – | 1 |

**v3 rejects 4 pairs**, each for a reason that does not depend on intent:

| PR | Reason for rejection |
|---|---|
| Qwen Code #1284 | G− **crashed** (TypeError) and G+ returns a validation error, so nothing that worked broke |
| Qwen Code #10032 | the test asserts an undocumented array multiplicity that no caller observes |
| Gemini CLI #26339, pair 1 | only an internal handler return value changes |
| Gemini CLI #26339, pair 2 | Escape was a no-op on G−, so no previously working behaviour |

**Codex #15917** (the new informational stdin notice) is now confirmed but flagged `need_review_again`, so it goes to the user.

**Run-to-run variation.** Between v2 and v3, 3 of 34 pairs changed verdict (Qwen Code #4943, Goose #10366, one Gemini CLI #26339 pair). That is about 9%, which is the remaining noise of a single review run.

**Takeaways:**
1. With the tightened rule the reviewer **keeps all known regressions**, but it **filters little**: it confirms 88% of the verifier's pairs. Its main value is grouping (distinct regressions) and catching clear non-regressions: crash fixes, internal-only differences, behaviour that did not work before.
2. **Precision on the other pairs remains unmeasured.** No reference exists for them, so the user's decisions on disputed and flagged pairs are the only precision check.
3. **Full run cost:** about $3.30 for 228 PRs at the v3 rate ($0.0145 per PR).
