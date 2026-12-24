# exp01: which LLM screens generalization PRs like the golden set?

A side experiment for Step 1 of the labelling plan (`spec/proposal/idea4/labelling-and-taxonomy-plan.md`). It runs the Step 1 screening prompt on the 368 golden-set cases with several OpenRouter models. It compares each model's `yes`/`no` label with the golden set, and it logs the tokens used and the money spent.

## Compared against

The baseline is the golden set in `../../002_generalization_candidates/golden_step1/`. It has two kinds of labels, and every result must say which one it uses:

| `--ref` | Labels | Status |
|---|---|---|
| `opus` (default) | Claude Opus draft labels, all 368 cases (28 yes, 340 no) | **not human-verified** |
| `human` | Sang's labels in `golden_step1_review.csv`, rows with `human_verified=1` | grows as the review goes on |

While the reference is Opus, the metrics measure agreement with Opus, not correctness. For that reason Opus is not in the model list.

## Two model groups

| Group | Models (`src/models.json`) | Runner | How a label is made |
|---|---|---|---|
| `llm` (chat models) | Gemini 3.8 Flash, DeepSeek V4 Pro 0813, DeepSeek V4 Flash 0731, GPT-6 Luna, GLM 5.3 FlashX, DeepSeek V4.1 Flash 1214, GPT-6 Luna Pro, MiniMax M3.1 Flash, Claude Haiku 5.5 | `src/run_models.py` | Step 1 prompt as system prompt; the reply's `yes` score > 50 |
| `decision` (OpenRouter Decisions API) | GPT-6 Luna Decisions, Gemini Decision 2, Jev 1.16, HeyGen Decision 1, Solar Decide | `src/run_decisions.py` | one true/false (`noul`) question whose instructions are the Step 1 prompt without its score and JSON-output parts (saved as `decision_question.json`); probability > 0.5; yes score = 100 × probability |

**Views.** `models.json` → `views` holds named comparison sets over a group's existing answers. A view never reruns a model. `small_cheap` = DeepSeek V4.1 Flash 1214, GPT-6 Luna, MiniMax M3.1 Flash and Claude Haiku 5.5 (llm group). Use `--view small_cheap` with `evaluate.py`, `threshold_sweep.py` and `agreement.py`; the outputs get a `_small_cheap` suffix. Report: `reports/small_cheap_2026-12-20.md`.

Both groups get the same case input, share one engine (`src/runner.py`) and write the same per-case log, so `progress.py` and `evaluate.py` work on either run folder. Each group has its own run folder, because the runs are guarded on their own setting (prompt and params, or the decision question).

## Layout

```
exp01_which-llm-screens-like-the-golden-set/
├── .env               OPENROUTER_API_KEY=...  (yours; ignored by git, never share)
├── src/
│   ├── models.json      the two groups: model ids, params, prompt size limit
│   ├── common.py        paths, reference labels, verdict parser, .env loader
│   ├── runner.py        shared engine: scope, resume, guard, retries, budget, logging
│   ├── run_models.py    group llm (chat completions)
│   ├── run_decisions.py group decision (Decisions API)
│   ├── make_subset.py   28 yes + 72 random no, with weights
│   ├── progress.py      monitor a run (read-only)
│   ├── evaluate.py      accuracy, precision, recall, F1, specificity, kappa, tokens, cost
│   ├── threshold_sweep.py  metrics when yes = yes score > t, for several t
│   └── agreement.py     pairwise Cohen's kappa between models (and the Opus drafts), with a heatmap
├── reports/             short write-ups, e.g. agreement_2026-12-20.md (model-to-model agreement)
└── runs/<run_name>/
    ├── subset.json      the 100-case subset with weights
    ├── config.json      setting (guarded), models, prices, scopes run
    ├── system_prompt.md / decision_question.json   what was sent
    ├── raw/<model>.jsonl one line per attempt: label, yes score, tokens, cost, latency, error
    └── results/         metrics_<scope>_<ref>.csv / .md, predictions_<scope>_<ref>.csv
```

## Run

```bash
cd implementation_v2/experiments/exp01_which-llm-screens-like-the-golden-set
python3 src/run_models.py    --run runs/2026-12-20_llm-group      [--dry] [--max-usd 4] [--scope full]
python3 src/run_decisions.py --run runs/2026-12-20_decision-group [--dry] [--max-usd 1] [--scope full]
python3 src/progress.py      --run runs/<run> [--watch 10]
python3 src/evaluate.py      --run runs/<run> [--scope full] [--ref human]
```

- **Retries.** Each request: up to 8 HTTP attempts (rate limit, 5xx, timeout) with 5–120 s backoff or `Retry-After`, and a 10-minute wall-clock deadline. Then up to `--retry-rounds` (default 2) extra passes over cases that still failed; a chat answer cut off by the output limit is retried with `max_tokens` doubled (cap 64k). Chat models get only the params they support (GPT-6 Luna Pro takes no temperature); `sent_params` records what was sent.
- **Money and tokens.** Every attempt is logged with its tokens and OpenRouter's billed `usage.cost`, and the totals count every attempt, failed ones included.
- **One answer per model and case.** A run folder keeps one answer per (model, case), whatever scope produced it. Moving from `subset` to `full` therefore sends only the missing cases; reruns retry errors only. `--max-usd` caps the spend of one invocation per model.
- **Comparability guard.** A run refuses to continue if the prompt, the params or the prompt limit differ from its `config.json`; start a new run folder for a changed setup.
- **Subset metrics** (`make_subset.py`): stratified on the Opus draft label, all metrics weighted back to the full golden set (no-case weight 340/72); recall and specificity need no weights.
- **Input.** The same text as the Qwen screening (`08_build_golden_inputs.py`), with the Step 1 prompt `golden_step1/step1_system_prompt.md`. Inputs over 300,000 characters are not sent, as in the screening pipeline. That skips 2 cases (142 and 153), which count as unanswered.
- **Label.** `yes` when the model's `yes` score is above 50. An answer with no parsable verdict is an error, and it is counted as unanswered.
- **Metrics.** The positive class is `yes`. `coverage` = answered / 368, and `acc_strict` counts unanswered cases as wrong. The golden set has few positives (about 28), so precision, recall and F1 move a lot with each case.
- **Cost.** This is OpenRouter's own usage accounting (`usage.cost`). When it is missing, the cost is estimated from list prices, and `cost_estimated_cases` counts those cases.
- **What is sent.** The prompt and the PR texts and diffs of public repositories. No researcher data and no identifying headers.

Dry-run estimate for the 5 chosen models: about $4 for the 100-case subset, and about $10 more to extend to all 368. Reasoning models can produce far more output tokens than the estimate assumes.
