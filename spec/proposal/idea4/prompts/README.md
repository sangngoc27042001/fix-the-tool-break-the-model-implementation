# Prompts for the labelling and taxonomy plan

The prompts follow `../labelling-and-taxonomy-plan.md`. Placeholders in double braces (`{{...}}`) are filled by code before a prompt is sent.

| Step | Folder | Purpose | Result |
|---|---|---|---|
| 1 | `step1_screening/` | Decide whether PR B is a generalization of an earlier fix A | `verdict`: a list with scores for `yes` and `no` (sum 100) |
| 2 | `step2_taxonomy/` | Build the taxonomies of `trigger_location` and `trigger_basis` bottom-up (TnT-LLM Phase 1) | Two category tables |
| 3 | `step3_coding/` | Code scope, `trigger_location` and `trigger_basis` for each generalization PR | Lists of `{"value", "score"}` dictionaries |

## Step 1: the prompt in use is `step1_screening/system_prompt_in_use.md` (= v2)

`system_prompt_in_use.md` is an exact copy of `system_prompt_v2.md` (same SHA-256). Point runs at this file. When the prompt in use changes, copy the chosen version over it and record the switch here, so every run's `config.json` (which stores the prompt hash) still says which version it used.

Reverted to v2 on 2026-12-21.

Sang reverted to v2 after the v4 test. With Gemini Decision 2 on all 368 golden cases (47 yes), the v2 question scored F1 0.78 and κ 0.75, the v3 question (v2 plus the UI rule) scored F1 0.75 and κ 0.72, and the v4 question scored F1 0.73 and κ 0.69. A repeat of the v2 run gave identical scores for all 366 cases, so Gemini Decision 2 is deterministic here and the drop under v4 is real: v4 fixed 3 of the 20 disagreements it targeted but broke 8 other cases. v3 and v4 are kept below as tested variants. Note that the golden labels already include one v3 decision (cases 155 and 140, see `golden_step1/CHANGES_v2.md`).

## Step 1, v4 (tested, not used): `step1_screening/system_prompt_v4.md`

v4 (2026-12-21) makes three small changes after reading the 20 cases where Gemini Decision 2 disagreed with the golden set (47 yes). No worked examples were added.
- **Framing cuts both ways** (Q2 opening): a refactor, rewrite or new feature can still spread A's rule, and an edit of A's lines can still leave its scope unchanged. Pattern: 8 of 12 misses were refactors or rewrites in which A's rule moved to more callers or merged copies.
- **Scope check** (after the Q2 table): name one concrete scenario in which A's action runs after B but not before; if there is one, B's motivation does not matter, and if there is none the answer is `none`. Three rules follow on moved code (count callers), replacement callers (no wider scope) and fixes inside A's lines (`none`). Pattern: 4 misses were wider triggers written for another reason; 6 of 8 false yes cases changed A's code without covering anything new.
- **Re-fix** (`none` row): a re-fix of A's mistake is `none` only when A's action still covers the same inputs.

Caveat: these patterns come from the same 368 golden cases that are used to score the models, so scores of v4 runs on this set are optimistic.

## Step 1, v3 (tested, not used): `step1_screening/system_prompt_v3.md`

v3 (2026-12-21) adds one decision by Sang, made after review 4 showed the same diffs labelled both ways (cases 132, 155, 140): **a UI rule counts as a repair action when it handles a problem** (a failure, an error or an unsafe state). Cosmetic UI/text changes (labels, wording, layout, styling) and UI rules that only display a capability or a normal state do not count. The exclusion list and Q1 say this explicitly. Everything else is as in v2.

## Step 1, v2 (current): `step1_screening/system_prompt_v2.md`

v2 (2026-12-21) applies two decisions Sang made after reviewing the golden-set disagreements (cases 225 and 240):
- **A is not rejected for being a feature.** Every A already passed the population filter (it closes an issue), so "a first-time feature" is removed from the list of non-repair actions and from Q1. A "when X, do Y" rule that A adds inside a new feature counts as a repair action.
- **An existing entry point routed through A's rule is `new_site`, even as a side part of B.** The `new_site` evidence names this pattern. A new paragraph says that a `consolidation`, `new_site` or `new_input` change counts even when it is not the main purpose of B. In the `none` row, "a first-time feature" became "new behaviour in B that does not make A's action run anywhere new".

v1 (`system_prompt.md`) is kept unchanged. The golden-set labels (`002_generalization_candidates/golden_step1/`) and all exp01 runs used v1. Runs with v2 need new run folders, because the exp01 runners refuse to mix prompts in one run.

## Step 1, v1: `step1_screening/system_prompt.md`

Rewritten from the screening prompt v4. The changes follow the plan:
- The verdict has two values, `yes` and `no`, each with a score. The values `maybe` and `unknown` are gone. A close score tells the HITL workflow that the case is unsure.
- Q1 and Q2 stay, as reasoning aids. Their answers are not labels of the study.

## Step 2: `step2_taxonomy/`

Models and parameter values (2026-12-22): see `../labelling-and-taxonomy-plan.md`, decision "Step 2 models and parameters". Summaries: `deepseek/deepseek-v4.1-flash-1214`; generation, update and review: `anthropic/claude-opus-5.5`. `summary_length` 60, `explanation_length` 30, `batch_size` 50, `max_num_clusters` 12, `cluster_name_length` 5, `cluster_description_length` 30, `suggestion_length` 40.

**Location definition v2 (Sang, 2026-12-22).** The first taxonomy run (`002_generalization_candidates/runs/2026-12-22_step2bcd_taxonomy_opus-5.5/`) produced location categories that answered three different questions at once (program layer, code construct, how many places), so they overlapped. `trigger_location` now means where the decision sits **relative to the code that performs the repair action** (the proposal's sense, §5.1), and the use case says that layer, statement kind and spread are not location. No candidate values are named, so the taxonomy stays bottom-up. Changed: `use_case.md` and the location tip in `2a_summarise.md`; the earlier texts are kept as `use_case_v1.md` and `2a_summarise_v1.md`. The summaries are rebuilt with the new definition.

The prompts follow the three TnT-LLM prompts (Wan et al., 2024, Figure 8 and the generation, update and review prompts), with these differences:
- Both fields are built **in the same call**, so each prompt outputs two tables.
- The prompts contain no candidate categories (bottom-up).

| File | TnT-LLM prompt | Notes |
|---|---|---|
| `use_case.md` | the use case | Fills `{{use_case}}` in every prompt below |
| `requirements.md` | the requirements | Fills `{{requirements}}`. It says that a field is multi-label |
| `2a_summarise.md` | summarisation (Stage 1) | One call per event. The output is a free-text version of each of the two fields |
| `2b_generate.md` | generation | First batch. Input: the summaries of the batch and the batch size |
| `2c_update.md` | update | Later batches. Input: the current batch, the batch index and size, the number of events seen so far, and the reference tables with a `count` column |
| `2d_review.md` | review | After the last update. Input: the reference tables with counts |

How the counts work in `2c_update.md`: the model reports, for each category of its output table, `batch_count` (how many events of the current batch fit it) and `from_ids` (which reference categories it replaces). Code adds `batch_count` to the `count` of the categories in `from_ids`, so that the counts survive a merge or a rename. The model also reports how many events fit no category.

Parameters: `summary_length`, `explanation_length`, `suggestion_length`, `cluster_name_length`, `cluster_description_length`, `max_num_clusters`, `batch_size` (values at the top of this section).

## Step 3: `step3_coding/system_prompt_in_use.md`

`system_prompt_in_use.md` (2026-12-22) is the draft with the two taxonomy blocks filled from the main taxonomy (`../taxonomy/`, 6 location and 12 basis categories, given as `name: description`) and the Part 2 question narrowed to the location definition v2 (relative to the code that performs the repair action). The draft below is kept unchanged.

### Draft: `step3_coding/system_prompt.md`

A draft. It has two taxonomy blocks that are filled after Step 2, and its Part 2 and Part 3 will be revised then.
- **Scope** follows the plan: stage 1 lists the scenarios at G− and at G+ separately, plus a `scope` field; stage 2 (code, not in the prompt) derives a scope value from the two lists, and a difference between that value and the `scope` field goes to Sang.
- **Format** follows the plan: scope is one-label (five scores that sum to 100), and `trigger_location` and `trigger_basis` are multi-label (one score per category, 0 to 100 each).
