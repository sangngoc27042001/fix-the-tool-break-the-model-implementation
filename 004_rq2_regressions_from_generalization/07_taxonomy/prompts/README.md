# Prompts for the RQ2 what × why taxonomy (2b)

Adapted from the RQ1 prompts in `../../../spec/proposal/idea4/prompts/step2_taxonomy/`. Placeholders in double braces are filled by code. `{{use_case}}` and `{{requirements}}` come from `use_case.md` and `requirements.md` in every prompt.

**Unit:** one regression (212), from `../../05_reproduce/review228_final_pairs.csv` (`final_regression` = 1, grouped by PR and `group`; an ungrouped revealing test is its own regression). Each regression has a stable id (for example `r001`) used in every prompt, so assignments can be joined across calls.

**Input text per regression (`{{input_text}}` in 2a):** part 1 of the Step 2 input of B (B and A descriptions, B's diff; from `../../02_classify/*/work/*/input.md`), then the regression: its `what_users_lose` and, for each revealing test, the test name, input, G− result and G+ result. **No RQ1 labels** (scope, trigger location, trigger basis) and no reviewer verdicts are included.

## Stages

| Stage | Model | Prompt | Output |
|---|---|---|---|
| Summaries of the 212 regressions | DeepSeek V4.1 Flash | `2a_summarise.md` | `what` and `why` summaries, `one_behaviour` check |
| **Variant 1 (batches):** generate | Claude Opus 5.5 | `2b_generate.md` on batch 1 | two tables + assignment of batch 1 |
| Variant 1: update | Claude Opus 5.5 | `2c_update.md` on batches 1..N | updated tables (`from_ids`, `batch_count`) + assignment of the batch |
| Variant 1: review | Claude Opus 5.5 | `2d_review.md` on the final tables | reviewed tables (`from_ids`, `count`) |
| **Variant 2 (one prompt):** generate and assign | Claude Opus 5.5 | `2s_single.md` with all 212 summaries | two tables + assignment of all 212 |
| Variant 2: review | Claude Opus 5.5 | `2d_review.md` on its tables | reviewed tables |

Parameters: `summary_length` 60, `explanation_length` 30, `suggestion_length` 40, `cluster_name_length` 5, `cluster_description_length` 30, `batch_size` 50 (variant 1), **no limit on the number of categories**. As in RQ1, batch 1 is fed again to `2c_update.md`, so every category gets a count from the same mechanism.

## Provisional coding

There is no separate coding step. Each regression's provisional code is the category it is assigned to in the taxonomy calls:

- **Variant 1:** the assignment from the last `2c_update.md` call that saw the regression's batch, carried forward through every later `from_ids` mapping (2c and 2d). A regression is marked **for review** if its category was later split (several rows share one `from_ids`), removed (no row maps from it), or it was assigned `none`.
- **Variant 2:** the assignment from `2s_single.md`, carried through the `from_ids` of `2d_review.md`, with the same review marks.

The provisional codes are then checked manually. The two variants are compared on their tables and on the agreement of their provisional codes before one is chosen.

## Changes from RQ1

- The fields are **what** (effect on users) and **why** (cause in B) instead of trigger location and trigger basis.
- **Single-label:** exactly one category per field (`requirements.md` asks for mutually exclusive categories that cover the data).
- **No limit** on the number of categories (RQ1: at most 12 per field).
- Every generate or update call also **assigns** each regression of its input to one category per field (`<assignment>`), which gives the provisional coding.
- `2c_update.md` and `2d_review.md` allow **splits** (several rows with the same `from_ids`); `2d_review.md` also outputs `from_ids`.
- `2a_summarise.md` adds Q2 (`one_behaviour`), which checks that the revealing tests grouped into one regression show one broken behaviour.
- New prompt `2s_single.md` for variant 2.
