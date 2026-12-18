# Prompts for the labelling and taxonomy plan

The prompts follow `../labelling-and-taxonomy-plan.md`. Placeholders in double braces (`{{...}}`) are filled by code before a prompt is sent.

| Step | Folder | Purpose | Result |
|---|---|---|---|
| 1 | `step1_screening/` | Decide whether PR B is a generalization of an earlier fix A | `verdict`: a list with scores for `yes` and `no` (sum 100) |
| 2 | `step2_taxonomy/` | Build the taxonomies of `trigger_location` and `trigger_basis` bottom-up (TnT-LLM Phase 1) | Two category tables |
| 3 | `step3_coding/` | Code scope, `trigger_location` and `trigger_basis` for each generalization PR | Lists of `{"value", "score"}` dictionaries |

## Step 1: `step1_screening/system_prompt.md`

Rewritten from the screening prompt v4. The changes follow the plan:
- The verdict has two values, `yes` and `no`, each with a score. The values `maybe` and `unknown` are gone. A close score tells the HITL workflow that the case is unsure.
- Q1 and Q2 stay, as reasoning aids. Their answers are not labels of the study.

## Step 2: `step2_taxonomy/`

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

Parameters to set, with no value chosen yet: `summary_length`, `explanation_length`, `suggestion_length`, `cluster_name_length`, `cluster_description_length`, `max_num_clusters`, `batch_size`.

## Step 3: `step3_coding/system_prompt.md`

A draft. It has two taxonomy blocks that are filled after Step 2, and its Part 2 and Part 3 will be revised then.
- **Scope** follows the plan: stage 1 lists the scenarios at G− and at G+ separately, plus a `scope` field; stage 2 (code, not in the prompt) derives a scope value from the two lists, and a difference between that value and the `scope` field goes to Sang.
- **Format** follows the plan: scope is one-label (five scores that sum to 100), and `trigger_location` and `trigger_basis` are multi-label (one score per category, 0 to 100 each).
