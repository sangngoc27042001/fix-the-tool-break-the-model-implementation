# 002 generalization candidates: pipeline (run in order)
1. `01_find_inside_pairs.py`: A->B pairs among the 8,260 PRs by rewritten lines -> `data/inside_rewrite_pairs.csv`
2. `02_find_outside_pairs.py`: B PRs outside the 8,260, from git first-parent history -> `data/outside_rewrite_pairs.csv`
3. `03_build_b_rows.py [MAXLINES=1000]`: one row per B with its candidate A's -> `data/b_rows.json` (copy it to `runs/<run>/input/`)
4. `04_screen_b_rows.py --run runs/<run>`: LLM screening -> `screen/`
5. `05_code_scope.py --run runs/<run>`: LLM scope coding on yes/maybe -> `coding/`
`status.py <progress.json> [--watch]`: progress bar. `lib_prs.py`: shared helpers. Needs `OPENAI_API_KEY` and the vLLM tunnel on localhost:8000.

# Step 1 screening model: Gemini Decision 2

## Model choice

We tested 10 chat models and 7 decision models from OpenRouter on the Step 1 question (is PR B a patch generalization of an earlier fix A?). Nine chat models and four decision models ran on all 368 golden cases; Claude Opus 5.5 (chat) and three decision models (GPT-6 Luna Decisions, HeyGen Decision 1, Solar Decide) ran only on a 100-case subset and were not taken further. **Gemini Decision 2 gave the best accuracy, F1 and Cohen's κ, and it was cheaper than every chat model.** The decision models that cost less (Jev 1.16, Perplexity Decider v1.3, Drex Max v2) reached κ 0.38–0.46.

Experiment code, runs and reports: `../experiments/exp01_which-llm-screens-like-the-golden-set/` (comparison table: `reports/gemini_decision_vs_chat_2026-12-21.md`).

## Golden set

368 cases (`golden_step1/`), a simple random sample of the 8,512 candidate B rows, sized with Cochran's formula for a 95% confidence level and a ±5% margin of error. The labels are Claude Opus drafts revised through four review rounds under the Step 1 prompt v2 and Sang's codebook decisions (see `golden_step1/CHANGES_v2.md`): 47 yes, 321 no. Human verification of the remaining uncertain cases is in progress (`golden_step1/golden_step1_review.csv`, columns `human_*`).

## Results on the 368 golden cases

Prompt: `../spec/proposal/idea4/prompts/step1_screening/system_prompt_in_use.md` (= v2). `yes` = yes score above 50. Each model answered 366 cases; the 2 inputs over 300,000 characters were not sent.

| Model | Type | Accuracy | Precision | Recall | F1 | Specificity | κ | TP | FP | FN | TN | Cost, 368 cases | $ / case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gemini Decision 2** | decision | **0.945** | 0.814 | 0.745 | **0.778** | 0.975 | **0.747** | 35 | 8 | 12 | 311 | **$0.47** | **0.0013** |
| Claude Haiku 5.5 | chat | 0.893 | 0.553 | 0.894 | 0.683 | 0.893 | 0.623 | 42 | 34 | 5 | 285 | $1.03 | 0.0028 |
| Gemini 3.8 Flash | chat | 0.926 | **0.885** | 0.489 | 0.630 | **0.991** | 0.593 | 23 | 3 | 24 | 316 | $5.67 | 0.0155 |
| DeepSeek V4.1 Flash 1214 | chat | 0.839 | 0.442 | **0.979** | 0.609 | 0.818 | 0.525 | 46 | 58 | 1 | 261 | $0.69 | 0.0019 |

The chat models shown are the one with the highest F1 (Claude Haiku 5.5), the most precise (Gemini 3.8 Flash) and the cheapest with good ranking (DeepSeek V4.1 Flash 1214).

## Confidence thresholds

Routing rule (HITL workflow, one model): a case keeps Gemini Decision 2's label when its confidence (the probability of the chosen label, 0.5–1.0) is at or above the threshold; otherwise a human labels it. κ below compares the resulting labels with the golden labels, assuming the human gives the golden label. The 2 oversized cases always go to a human.

| Target κ | Lowest threshold | κ reached | Sent to a human | Accepted automatically | Wrong accepted labels |
|---|---|---|---|---|---|
| 0.81 | 0.630 | 0.819 | 17 (4.6%) | 351 | 14 |
| 0.85 | 0.690 | 0.857 | 28 (7.6%) | 340 | 11 |
| 0.90 | 0.735 | 0.911 | 41 (11.1%) | 327 | 7 |

With no human review (threshold 0.5) κ is 0.747. Thresholds were searched in steps of 0.005.

## Procedure for the 8,512 rows

Gemini Decision 2 is deterministic for a given input: two runs of the same question on the 368 cases gave identical scores for every case. We therefore run it **once** per row, with the prompt in use, and send every row whose confidence is below the chosen threshold to a human for relabelling. The served model version is logged per answer (`served_model`) so that a later model update can be detected.

## Results on the 8,512 rows

On the 368-case golden set, the lowest confidence threshold that reaches the target κ 0.90 is **0.735**. We ran Gemini Decision 2 once on all 8,512 B rows (`10_decide_gemini_all.py`, run `runs/2026-12-21_gemini-decision-2_all-8512/`) and applied that threshold (`11_review_load.py`):

| | Rows |
|---|---|
| Accepted automatically (confidence ≥ 0.735) | 7,712: 526 yes, 7,186 no |
| **Left for human review** (confidence < 0.735) | **798 (9.4%)**: 765 low-confidence rows and 33 rows over 300,000 characters that were not sent |

All 798 rows were verified by a human (Sang, 2026-12-21). The human review changed **174 of the 765** Gemini labels in the queue (22.7%) and labelled the 33 oversized rows. The 368 golden-set rows keep their golden labels; this changed 16 rows (7 accepted automatically, 9 in the queue). Two PRs accepted automatically as `yes` (Kilo-Org/kilocode #3262, google-gemini/gemini-cli #1252) were then excluded: both are merged on GitHub, but their merge commits are not reachable in the local full clones, so the code before and after B cannot be built for the later steps (`excluded_no_merge_commit.csv`). **Final labels: 8,510 rows, 866 yes and 7,644 no** (`runs/2026-12-21_gemini-decision-2_all-8512/final_labels.csv`).

Caveats:
- The thresholds were fitted on the same 368 cases, so on the full set κ may come out somewhat lower; a threshold a little above the table value leaves a margin.
- One review round re-checked only cases where Gemini Decision 2 said yes and the golden set said no, which favours Gemini Decision 2; its 12 misses were not re-checked in that round.
- The golden labels are not yet fully human-verified; the thresholds should be re-checked after the human review.
- The 7,712 automatically accepted rows were not reviewed; their expected agreement with a human is the κ 0.90 estimated on the golden set. In the queue, the reviewer overruled 22.7% of Gemini's low-confidence labels.
- For about 3% of the issue-closing B rows, a spot check of 150 rows found that the crawled PR diff contains files that B's merge commit does not touch; all labels so far were made from those inputs.

# Step 2 taxonomy building: TnT-LLM Phase 1

## Method

For the 866 generalization PRs (Step 1 `yes` rows with a best candidate A), we build the categories of `trigger_location` and `trigger_basis` bottom-up with Phase 1 of TnT-LLM (Wan et al., 2024, [arXiv:2403.12173](https://arxiv.org/abs/2403.12173)). The prompts contain no candidate categories.

1. **Best A per B** (`15_best_A.py`): the only candidate A, the golden-set A, Claude Opus's pick from the review queue, or a Claude Sonnet subagent pick for the 272 rows with several candidates (`runs/2026-12-22_best-A_sonnet/generalization_pairs.csv`).
2. **Input per event** (`16_build_step2_inputs.py`, `runs/2026-12-22_step2_inputs/`): PR B and PR A (titles, descriptions), the lines of A that B changed, and the code of the functions B changed before B (G−, parent commit) and after B (G+, merge commit), read from git. Files with A's lines, or with A's code moved there, come first.
3. **Summaries** (`17_summarise_step2.py`, prompt `2a_summarise.md`): one call per event writes a free-text summary of each field, quoting the trigger condition from the G+ code.
4. **Generation, update and review** (`18_taxonomy_step2.py`, prompts `2b_generate.md`, `2c_update.md`, `2d_review.md`): the summaries in a fixed random order are split into minibatches; the first builds two category tables, each later batch updates them (with a count of events per category), and a final call reviews them.

`trigger_location` means where the decision that makes the repair action run sits **relative to the code that performs the repair action** (not the application layer, the kind of statement or the number of places). A first run with the looser wording "where in the code" gave 11 overlapping location categories and was discarded.

## Hyper-parameters

| Parameter | Value |
|---|---|
| Summary model | `deepseek/deepseek-v4.1-flash-1214` (OpenRouter) |
| Generation, update and review model | `anthropic/claude-opus-5.5` (OpenRouter) |
| `summary_length` | 60 words per field |
| `explanation_length` | 30 words |
| `batch_size` | 50 summaries (18 batches: 17 of 50, 1 of 16) |
| `max_num_clusters` | 12 per field (no minimum) |
| `cluster_name_length` / `cluster_description_length` | 5 / 30 words |
| `suggestion_length` | 40 words |
| Temperature | 0.2 |
| Event order | random, seed 2026 |
| Calls | 1 generate, 18 updates (batch 1 again, to give every category a count), 1 review |
| Real cost (OpenRouter `usage.cost`) | summaries $1.37, taxonomy $2.48 |

**Choice of models.** Both models were taken from the most used models on OpenRouter (top weekly ranking, 2026-12-22), and each fits the demands of its stage:
- **Summaries: `deepseek/deepseek-v4.1-flash-1214`.** Summarising is a reading task with one call per event (866 calls), so a cheap model is enough, and the code quote in every summary makes its output checkable. It had already run on our inputs in exp01 (366 of the 368 golden cases answered, $0.0019 per case). A 20-event pilot checked the output before the full run: 87% of the quoted code fragments appear verbatim in the G+ code (89% over all 866 events), and only 2 summaries said "not shown".
- **Generation, update and review: `anthropic/claude-opus-5.5`**, the most capable of the five most used models that week. This stage reasons over 50 summaries and two category tables at once, and its output defines the categories for the whole study; it needs only 20 calls, so the strongest model costs little ($2.48). TnT-LLM likewise uses a strong LLM (GPT-4) to generate the taxonomy.
- Claude Opus also drafted the golden labels of Step 1; the taxonomy's dependence on it is checked by the human review of the categories.

## Results

Runs: `runs/2026-12-22_step2a_deepseek-v4.1-flash_loc-v2_all/` (summaries) and `runs/2026-12-22_step2bcd_taxonomy_opus-5.5_loc-v2/` (taxonomy). The `count` column is the number of events Opus estimated to fit each category during the update rounds. It shows the rough size of a category; it is **not a label**. The events are labelled again on these categories in Step 3. Both fields are multi-label, so counts sum to more than 866.

**`trigger_location`** (6 categories)

| # | Category | Description | Count |
|---|---|---|---|
| 1 | Same function as action | Decision sits in the same function, method, hook, workflow step, lifecycle body, or inline callback that performs the repair action inline, typically as a guard before it. | 661 |
| 2 | Caller invoking action implementation | Decision sits in code that conditionally calls a separate function or module implementing the action, or that selects at setup which repair implementation to install. | 178 |
| 3 | Separate predicate helper | A dedicated helper, predicate method, or helper module computes the decision and returns a result. The action site calls it and acts on that result. | 181 |
| 4 | Separate error-classification layer | Error, stream-validation, or response mapping code classifies a failure into a retryable error type, separate from the code that performs the retry or recovery. | 16 |
| 5 | Upstream parameter-passing code | Upstream code computes a flag, limit, output, or argument and passes it to the action code. The action code applies it without making the original decision. | 64 |
| 6 | Declarative rules or prompt text | Decision is encoded as data or text, such as permission maps, policy files, pattern tables, or LLM prompt rules, which separate consuming code or an agent evaluates. | 23 |

**`trigger_basis`** (12 categories)

| # | Category | Description | Count |
|---|---|---|---|
| 1 | Errors, HTTP, network properties | Uses caught or returned errors (class, code, message) or HTTP status codes, headers, method, and URL. Also uses network connection properties such as peer address. | 146 |
| 2 | Model, provider, auth identity | Uses the model name or prefix, model catalog metadata such as release date, provider kind, backend type, or authentication type to decide. | 111 |
| 3 | Configured settings and flags | Uses user or project configuration values, secrets, feature or experiment flags, or setting-derived thresholds and options, read directly by the deciding code. | 148 |
| 4 | Environment variables and platform | Uses process environment variables, OS or compile-time target platform, runner environment, or terminal identification to decide. | 86 |
| 5 | Filesystem existence, contents, paths | Uses whether files or directories exist, their contents or modes, or the structure and containment of file paths and names. | 87 |
| 6 | Input text syntactic patterns | Uses the lexical form of input strings or tokens, such as key codes, prefixes, regex matches, comment markers, or command words. | 175 |
| 7 | Object structure and shape | Uses roles, part types, field presence, or runtime value types of messages, events, payloads, response objects, or imported module exports. | 154 |
| 8 | Parse or lookup outcome | Uses whether parsing, resolution, or a map or set lookup succeeded, or returned an empty or missing value. Excludes lexical pattern tests on input text. | 154 |
| 9 | Counts, sizes, durations, attempts | Uses numeric quantities such as token, line, or byte counts, list lengths, retry attempts, elapsed time, or deadlines compared against limits. | 140 |
| 10 | Caller-supplied flags and options | Uses explicit boolean flags or option arguments passed by the caller to the deciding function, rather than configuration or environment it reads directly. | 95 |
| 11 | Permission, trust, approval state | Uses authorization results, workspace trust, sender or group approval, author association, or permission and approval modes. | 45 |
| 12 | Runtime entity state | Uses in-memory state of runtime entities: session identity or history, task or agent status, process liveness, pending queues or drafts, editor cursor, or schedules. | 168 |

- The taxonomy was reviewed and confirmed by a human (Sang, 2026-12-22), unchanged. It is stored as the main taxonomy in `../spec/proposal/idea4/taxonomy/`.

# Step 3 coding model: DeepSeek V4.1 Flash

## Model choice

We tested the candidate models empirically on the Step 3 golden set (`../experiments/exp02_which-model-codes-scope-location-basis-like-the-golden-set/`). **DeepSeek V4.1 Flash** (`deepseek/deepseek-v4.1-flash-1214`, OpenRouter) gave the best balance of performance and price. It outperforms Gemini Decision 2 mainly on **scope** and **trigger location**: scope needs the model to list the situations that run the repair before and after B and compare them, and location needs it to trace the decision path across functions (callers, helpers, flags passed in). Both require step-by-step reasoning over the code, which Gemini Decision 2 does not do. On basis, which mostly asks what kind of information a condition reads, the two are close.

| Model | Scope κ | Location κ | Basis κ | Real cost per run, 267 events |
|---|---|---|---|---|
| **DeepSeek V4.1 Flash** (3 runs averaged) | **0.566** | **0.612** | **0.743** | $1.7–1.9 |
| Gemini Decision 2 (best of nine question versions) | 0.453 | 0.546 | 0.707 | $0.67 |
| Claude Haiku 5.5 (medium reasoning) | 0.403 | 0.426 | 0.565 | $1.32 |

DeepSeek uses two calls per PR, a scope prompt and a trigger prompt (`../experiments/exp02_.../prompts_v10/`).

## Golden set

267 events (`golden_step3/golden_step3_final.csv`), a simple random sample of the 866 generalization events, sized with Cochran's formula (95% confidence, ±5% margin, N = 866). The labels were drafted by Claude Opus subagents and then reviewed, corrected and accepted by Sang, with the codebook decisions S1–S6 and K1–K3 (`../spec/proposal/idea4/prompts/step3_coding/reviewer_decisions.md`; every label change is in `golden_step3/CHANGES_step3.md`). Scope: expanded 209, bidirectional 23, preserved 21, contracted 7, unknown 7.

## Repeated runs

DeepSeek V4.1 Flash is not deterministic: the same scope prompt gave scope κ from 0.47 to 0.62 across three runs, and single trigger runs ranged 0.59–0.62 (location) and 0.69–0.71 (basis). We therefore run it three times per event and average the scores: for each event and label, the mean of the three runs' probabilities (score / 100); the label is the value with the highest mean (scope) or a mean above 0.5 (a location or basis category). The confidence used for routing is that mean probability.

## Cohen's κ against the golden set

All three fields: 3 runs of DeepSeek V4.1 Flash on all 267 events (scope prompt v10, trigger prompt v10), probabilities averaged per event (`../experiments/exp02_.../runs/_avg3_all-v10`).

| Field | κ, 3 runs averaged | κ of the single runs |
|---|---|---|
| `scope` | **0.566** (accuracy 0.831) | 0.584, 0.547, 0.550 |
| `trigger_location` | **0.612** (mean over 6 categories) | 0.598, 0.621, 0.589 |
| `trigger_basis` | **0.743** (mean over all 12 categories) | 0.693, 0.710, 0.690 |

## Confidence thresholds

HITL routing: an item keeps DeepSeek's label when its confidence is at or above the threshold of its field; otherwise a human labels it (for location and basis, an event goes to the human when any of its categories is below the threshold). κ below assumes the human gives the golden label. Confidences are from the 3-run average. A field's κ is the mean κ over all its categories (6 for location, 12 for basis).

| Target κ | Scope: threshold (events to human) | Location: threshold (events to human) | Basis: threshold (events to human) |
|---|---|---|---|
| 0.70 | 0.635 (29, 11%) | 0.620 (79, 30%) | none needed (0, 0%) |
| 0.81 | 0.870 (61, 23%) | 0.805 (166, 62%) | 0.635 (124, 46%) |
| 0.85 | 0.885 (73, 27%) | 0.870 (195, 73%) | 0.705 (161, 60%) |
| 0.90 | 0.915 (122, 46%) | 0.905 (235, 88%) | 0.800 (193, 72%) |

Averaging three runs raised κ for location and basis (single runs 0.59–0.62 and 0.69–0.71) and gave finer confidences, so fewer events go to the human for the same target than with one run (e.g. location at κ 0.81: 166 instead of 236; basis at κ 0.90: 193 instead of 253).

To keep consistency high while limiting the manual effort, we select the **target κ of 0.81** for all three fields: thresholds 0.870 (scope), 0.805 (location) and 0.635 (basis).

Caveats:
- The scope prompts were tuned, and the codebook rules K1–K3 settled, after comparing with DeepSeek on these 267 events, so these κ values and thresholds are somewhat optimistic for the full set.
- The thresholds were fitted on the same 267 events.
- The 3 runs: run 1 = scope v10 run 1 with the trigger answers of the v8 full run (the v8 and v10 trigger prompts are identical); runs 2 and 3 = scope v10 runs 2 and 3 with two new trigger runs. Running the full set needs 3 runs × 2 calls per event; 32 parallel workers ran without OpenRouter rate limits.

# Step 3 results

The 267 golden PRs keep their golden labels. DeepSeek V4.1 Flash coded the other 599 PRs: 3 full runs (real cost $11.67; $4.11 + $3.89 + $3.66), averaged per PR. Three PRs failed in every run (their code contains literal `<think>`/`</thinking>` tags that broke the model's output); these 3 PRs went to the human with all three fields.

With the confidence thresholds selected (target κ 0.81), **475 PRs**, about **780 field-items**, remained for manual review:
- 472 of the 596 coded PRs had at least one field below its threshold: 144 scope items, 370 location items and 257 basis items (771 field-items; the location and basis items hold 994 category-level yes/no decisions);
- plus the 3 PRs without a usable answer (9 field-items).

The review followed the codebook (`../spec/proposal/idea4/prompts/step3_coding/reviewer_decisions.md`), extended during the review with decisions R1–R26 on the recurring patterns of the uncertain items.

After review, **281 PRs** and **354 field-items** changed against DeepSeek's labels (57 scope, 162 location and 135 basis field-items; 418 changed decisions in all: 57 scope values and 361 location/basis categories). The 3 PRs without an answer were labelled in full.

Final labels: `runs/2026-12-23_step3_deepseek/step3_final_labels.csv` (866 PRs; `scope_source` and `trigger_source` give the source of each field). Review decisions: `runs/2026-12-23_step3_deepseek/review/decisions.csv`.

| Scope | PRs |
|---|---|
| expanded | 707 |
| preserved | 60 |
| bidirectional | 56 |
| contracted | 35 |
| unknown | 8 |

