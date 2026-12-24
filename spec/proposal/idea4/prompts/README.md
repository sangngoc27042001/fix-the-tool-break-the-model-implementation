# Prompts used to produce the 866 generalization PRs

These are the model prompts that produced the labels of the main set (`002_generalization_candidates/`: Step 1 `final_labels.csv`, Step 2 taxonomy, Step 3 `step3_final_labels.csv`). Placeholders in double braces (`{{...}}`) are filled by code before a prompt is sent. Earlier and tested versions are in the git history.

## Step 1: screening (is PR B a patch generalization of an earlier fix A?)

- **Model:** Gemini Decision 2 (OpenRouter Decisions API), run once on all 8,512 B rows (`10_decide_gemini_all.py`).
- **Prompt:** `step1_screening/system_prompt_in_use.md`. The Decisions API takes one true/false question, built from this prompt without its score and output-format parts; the exact question sent is `step1_screening/gemini_decision2_question.json` (SHA-256 `b25044e06143e791`, as recorded in the run's `config.json`).
- **Human review rules** for the rows below the confidence threshold: `step1_screening/reviewer_decisions.md`.

## Step 2: taxonomy (TnT-LLM Phase 1)

| Stage | Model | Prompt |
|---|---|---|
| Summaries of the 866 PRs | DeepSeek V4.1 Flash | `step2_taxonomy/2a_summarise.md`, with `{{use_case}}` = `use_case.md`, `summary_length` 60, `explanation_length` 30 |
| Generate (first batch) | Claude Opus 5.5 | `step2_taxonomy/2b_generate.md` |
| Update (later batches) | Claude Opus 5.5 | `step2_taxonomy/2c_update.md` |
| Review (final tables) | Claude Opus 5.5 | `step2_taxonomy/2d_review.md` |

`{{use_case}}` and `{{requirements}}` are filled from `use_case.md` and `requirements.md`. Other parameters: `batch_size` 50, `max_num_clusters` 12, `cluster_name_length` 5, `cluster_description_length` 30, `suggestion_length` 40. Result: `../taxonomy/` (6 location and 12 basis categories).

How the counts work in `2c_update.md`: the model reports, for each category of its output table, `batch_count` (events of the current batch that fit it) and `from_ids` (reference categories it replaces); code adds `batch_count` to the `count` of those categories, so the counts survive a merge or a rename.

## Step 3: coding scope, trigger location and trigger basis

- **Model:** DeepSeek V4.1 Flash, 3 runs on the 599 non-golden PRs, probabilities averaged per PR.
- **Prompts** (two calls per PR): `step3_coding/deepseek_v10/scope_prompt.md` and `step3_coding/deepseek_v10/trigger_prompt.md`. In the trigger prompt, `{{trigger_location_taxonomy}}` and `{{trigger_basis_taxonomy}}` are filled from `../taxonomy/` as `- **name**: description`.
- **Human review rules** (golden set and uncertain items): `step3_coding/reviewer_decisions.md` (S1–S6, K1–K3, R1–R26).
