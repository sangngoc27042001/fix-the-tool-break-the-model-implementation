# Plan: labelling and taxonomy building for patch generalization

This plan covers the coding of PR B, the candidate generalization PR, for RQ1 of the Paper 4 proposal. It uses two kinds of task and one method for each.

| Task | What it produces | Method |
|---|---|---|
| **Labelling** | A label for each PR: is B a generalization PR, and which `trigger_location` and `trigger_basis` does it have | HITL workflow of Tavakoli and Zamani, [arXiv:2507.00543](https://arxiv.org/abs/2507.00543). It sends only the unsure samples to humans. |
| **Taxonomy building** | The label sets for `trigger_location` and `trigger_basis`, built bottom-up from the generalization PRs | Phase 1 of TnT-LLM, [arXiv:2403.12173](https://arxiv.org/abs/2403.12173) |

Terms follow the proposal. PR A is the fix PR and PR B is the generalization PR. `trigger_location` and `trigger_basis` are the two characteristics from §5.1.

## Methods

### HITL workflow (labelling)

The workflow lets several LLMs label every item, then sends an item to a human only when the LLMs look unsure. It calibrates the definition of "unsure" on a small human-labelled subset. The paper reports up to 45% less human effort.

<img src="../../images/Figure%202%3A%20HITL%20workflow%2C%20presented%20for%20one%20combination%20of%20the%20confidence%20score%20and%20standard%20deviation%20thresholds..png" alt="HITL workflow: a 10% subset goes to several LLMs; the mean confidence and its standard deviation route each label to automatic acceptance or to a human" width="900">

*Figure 1. HITL workflow (source: arXiv:2507.00543, Figure 2).*

The steps, as the paper defines them:

1. **Human baseline.** We sample a subset that represents the whole set and label it manually.
2. **LLM predictions.** Each LLM labels the same subset once. Each prediction comes with a verbalised confidence score, which the paper prefers to token probabilities.
3. **Ensemble.** The label is the majority vote of the LLMs. The confidence score is the mean over the LLMs, and its standard deviation (SD) measures disagreement between the LLMs.
4. **Candidate thresholds.** A grid of confidence thresholds and SD thresholds comes from the observed range of the scores. For example, confidence from 70% to 100% in steps of 5 and SD from 0 to 12 in steps of 2.
5. **Routing rules**, applied at each grid point:
   - mean confidence ≥ threshold and SD ≤ threshold: accept the LLM label;
   - mean confidence ≥ threshold and SD > threshold: send to a human;
   - mean confidence < threshold: send to a human, whatever the SD.
6. **Threshold choice.** For each grid point, compute the agreement between the resulting labels and the human labels, and the human effort (the share of items sent to humans). Choose the point on the Pareto front that keeps the agreement above a minimum. The minimum is a Cohen's kappa of 0.7. The paper uses a quadratically weighted kappa, but our labels are unordered, so we use the unweighted one.
7. **Final step.** Label the remaining data with the LLMs once, and apply the chosen thresholds. Items flagged for review go to humans.

### TnT-LLM Phase 1 (taxonomy building)

Phase 1 lets an LLM build a label taxonomy from a text corpus in two stages, driven by a use-case instruction.

![TnT-LLM Phase 1: the LLM summarises each text, then iteratively generates, updates and reviews the taxonomy](../../images/tnt-llm-phase1-taxonomy-generation.png)

*Figure 2. TnT-LLM Phase 1 (source: arXiv:2403.12173, Figure 2).*

1. **Summarisation.** The LLM summarises each input for the use case, for example "the location of the decision that triggers the repair action", with a fixed target length.
2. **Generation, update and review.** The summaries are split into minibatches. The first minibatch produces an initial taxonomy. Each following minibatch updates it: the LLM evaluates the taxonomy on the new data, names its problems and modifies it. After a set number of updates, a review prompt checks the format and quality, and its output is the final taxonomy.

The authors then review the taxonomy and merge or split categories.

## Steps

### Step 0: Input

The input is the list of maybe-generalization PRs, one row per PR B with its candidate PR A's. `002_generalization_candidates/PRE_CODING_COUNTS.md` gives the counts after each filter: 8,512 PR B rows, of which 2,269 lie inside the 8,260 issue-closing population and 6,243 outside it. The rows keep the code at G− and G+ (the parent commit and the merge commit of B).

### Step 1: Label whether B is a generalization PR (HITL)

- **Label.** `yes` or `no`: B generalizes the repair action of its best PR A.
- **Run.** Apply the seven HITL steps to the 8,512 rows. Sang labels a random subset of 368 rows for steps 1 to 6 (the size comes from Cochran's formula, see the decisions below), and the LLMs label the other 8,144 rows in step 7.
- **Output.** A set of rows labelled `yes`, either accepted from the LLMs or confirmed by humans. These rows are the generalization PRs for Step 2.

### Step 2: Build the taxonomy of `trigger_location` and `trigger_basis` (TnT-LLM Phase 1)

- **Corpus.** The generalization PRs from Step 1, one generalization event each (the generalizing merge together with its original repair).
- **Two taxonomies.** The method runs twice on the same corpus, once for each field, with its own use-case instruction:
  - `trigger_location`: where the decision that triggers the repair action sits in the code, at G+;
  - `trigger_basis`: which information the decision uses, at G+.
- **Bottom-up.** The prompts do not contain the proposal's candidate values. The proposal's values serve only as a comparison after the taxonomy exists (§5.1 lists caller, shared function and configuration table for location, and model name, declared capability, input property and runtime state for basis). The comparison says which proposal values the data confirms and which values the data adds.
- **Summaries.** The summary of each event must quote the condition from the code. This keeps the summaries tied to the evidence and lets a reader check them.
- **Author review.** The authors merge or split categories and write a short definition and one example for each. This produces the final label set that Step 3 uses.

### Step 3: Label `trigger_location` and `trigger_basis` (HITL)

- **Label.** Each generalization PR receives one value from the Step 2 taxonomy for `trigger_location` and one for `trigger_basis`.
- **Run.** Apply the seven HITL steps to each field separately, over all generalization PRs from Step 1. Each field gets its own thresholds, because the paper finds that the optimal thresholds depend on the task.
- **Scope.** Scope is labelled in the same step with its own two-stage procedure, described in the decisions below.
- **Output.** `trigger_location` and `trigger_basis` for every generalization PR, with the share of labels that humans verified, and the agreement with human labels for the remaining LLM-labelled items.

## Decisions already made by Sang

* **Two kinds of task, each with its own method.** Labelling uses the HITL workflow, and taxonomy building uses TnT-LLM Phase 1. The reason is that the HITL workflow cuts the human effort of labelling by sending only unsure samples to humans, and TnT-LLM builds a taxonomy from the data.
* **Step 1 gives a binary verdict, `yes` or `no`.** The earlier screening also used `maybe` and `unknown`. The reason is that the final classification we care about is whether B is a generalization PR. An unsure case now becomes a low-confidence or high-SD item that the HITL rules send to a human, so a separate `maybe` value is not needed.
* **The taxonomy of `trigger_location` and `trigger_basis` is built bottom-up.** The reason is that the last run with Qwen4 produced many new labels, so a fixed, top-down taxonomy would not fit the data. The trigger conditions in that run's output show the gap. They include the following examples, quoted from the coded events:
  * **`trigger_location`.**
    * In 85% of the generalization events, the decision sits inside the function that runs the repair action, which is none of the proposal's three locations (caller, shared function, configuration table). For example, `QwenLM/qwen-code#6021` extends a catch block in the file service that turns a `RESOURCE_NOT_FOUND` error into an ENOENT error. It extends the block from the read path to the write path, and the decision stays in the same function.
    * `aaif-goose/goose#3603` keeps the decision in a table that maps an extension id to a documentation file, and adds the id `vscode`. This case fits the proposal's configuration table.
  * **`trigger_basis`.**
    * **Command-line flag or setting.** `QwenLM/qwen-code#4943` triggers on the `--bare` flag and on `QWEN_CODE_SIMPLE=1`, and adds a `--safe-mode` flag. `QwenLM/qwen-code#3753` adds the `proxy` setting from `settings.json` next to the `--proxy` flag and the `HTTPS_PROXY` variable.
    * **Platform.** `anomalyco/opencode#9369` removes a check `ostype() === "windows"`, so the wrapper now runs on macOS and Linux as well.
    * **Error code.** `QwenLM/qwen-code#7022` triggers on an HTTP 401 response from an MCP server, and `google-gemini/gemini-cli#28716` triggers on the error codes `MODEL_CAPACITY_EXHAUSTED` and `RATE_LIMIT_EXCEEDED`.
    * **File type.** `anomalyco/opencode#5222` triggers on any file whose MIME type starts with `image/`, which adds `.svg`, `.avif` and `.tiff` to the extensions that the old code listed.
    * **Identifier of a configuration entry.** `aaif-goose/goose#3603` triggers on an extension id.
    None of the proposal's four bases names these cases directly: the closest ones are input property and declared capability.
* **`trigger_location` and `trigger_basis` are multi-label fields, and each category is labelled separately.** Each category is one yes/no question with its own confidence, so the HITL voting, confidence, SD and routing rules apply to it unchanged. Kappa is computed per category and averaged over the categories that have enough positives. A PR that receives no category goes to a human. The reason is that one PR can have several locations or bases, and a per-category label is simpler than a set-based label: it needs no new voting or agreement rule, and partial agreement between the LLMs still counts.
* **The agreement metric is Cohen's kappa with a minimum of 0.7.** Because each category is a yes/no label, we compute the kappa per category and average it. The reason is that the paper's quadratically weighted kappa penalises the distance between ordered ratings, and our categories have no order, so every disagreement counts the same. We keep the paper's minimum of 0.7. Every reported kappa must say which labels it compares against.
* **Sang builds the golden set and reviews all uncertain samples.** Sang labels the human subset, which the threshold selection uses as the golden set, and later verifies and reviews every sample that the HITL rules send to a human.
* **The human subset size comes from Cochran's formula.** The formula runs at 95% confidence (z = 1.96) and a ±5% margin of error, with the most conservative proportion p = 0.5, and with finite population correction. The first estimate is n₀ = z²·p·(1−p)/e² = 384.2. The correction n = n₀ / (1 + (n₀ − 1)/N) gives n = 368 for the 8,512 rows of Step 1. Step 3 uses the same formula, with N equal to the number of generalization PRs that Step 1 produces.
* **Scope is a top-down label, coded in two stages.** The values are the proposal's five: preserved, expanded, contracted, bidirectional and unknown.
  * **Stage 1.** The coding prompt asks the LLM for three things: the list of scenarios that trigger the repair action at G−, the same list at G+ (each list comes from its own code), and a `scope` field with its own value.
  * **Stage 2.** Code compares the two lists and derives a scope value from them:
    * *preserved*: the two lists are the same;
    * *expanded*: the G+ list has every scenario of the G− list and at least one more;
    * *contracted*: the G+ list lacks at least one scenario of the G− list and has no new one;
    * *bidirectional*: the G+ list lacks at least one scenario of the G− list and also has at least one new one;
    * *unknown*: one of the lists is empty, or the trigger code is not shown.
  * **Review.** Any disagreement on the scope field goes to Sang for relabelling. A disagreement is a case where the value derived in stage 2 differs from the `scope` field of the LLM, or where the LLMs differ from each other.
  * **Analysis.** Only the scope value enters the analysis. The two lists serve as intermediate evidence.
  * **Reason.** Two stages make the scope more precise and easier to debug.
* **The classification result is a list of dictionaries, one per value, each with a score from 0 to 100.**
  * **One-label field** (the verdict `yes` or `no`, and the scope): the scores of the values sum to 100.

    ```json
    [{"value": "yes", "score": 90}, {"value": "no", "score": 10}]
    ```

  * **Multi-label field** (`trigger_location` and `trigger_basis`): each value has its own score from 0 to 100, and the scores do not sum to 100, because each value is a binary question.

    ```json
    [{"value": "caller", "score": 70}, {"value": "shared function", "score": 80}, {"value": "configuration table", "score": 10}]
    ```
* **The prompts are split by step and stored in `implementation_v2/spec/proposal/idea4/prompts/`.** The folder has one subfolder per step (`step1_screening/`, `step2_taxonomy/`, `step3_coding/`) and a README that lists the files. The first drafts are written. Step 3 will be revised once the Step 2 taxonomies exist. The parameter values of Step 2 are set below.

* **Step 2 models and parameters (Sang, 2026-12-22).**
  * **Corpus.** The 868 generalization PRs of Step 1, one (B, best A) pair each (`002_generalization_candidates/runs/2026-12-22_best-A_sonnet/generalization_pairs.csv`).
  * **Summarisation (`2a`, one call per event): `deepseek/deepseek-v4.1-flash-1214`** (OpenRouter). Reasons: it is among the most used models on OpenRouter (top weekly ranking, 2026-12-22); it already ran on our inputs in exp01 (366 of 368 golden cases answered, $0.0019 per case); and summarising is a reading task with the code quoted as evidence, which a small model can do and the pilot checks.
  * **Taxonomy generation, update and review (`2b`, `2c`, `2d`, about 19 calls): `anthropic/claude-opus-5.5`** (OpenRouter), the most capable model among the five most used on OpenRouter that week. Reasons: this stage needs reasoning over many summaries at once, there are few calls so the cost is small, and TnT-LLM also uses its strongest model for this stage.
  * **Parameters.**

    | Parameter | Value |
    |---|---|
    | `summary_length` | 60 words per field (first set to 40; raised by Sang after the 20-event pilot) |
    | `explanation_length` | 30 words |
    | `batch_size` (generate, update) | 50 summaries, so about 17 update rounds over 868 events |
    | `max_num_clusters` | 12 per field |
    | `cluster_name_length` | 5 words |
    | `cluster_description_length` | 30 words |
    | `suggestion_length` | 40 words |

  * **Input per event.** PR B and PR A (titles and descriptions) and the code of the function(s) where the repair action is decided, taken from git at B's parent commit (G−) and B's merge commit (G+).
  * **Location definition (2026-12-22, after the first run).** `trigger_location` is where the decision sits relative to the code that performs the repair action, not the application layer, the kind of statement or the number of places (see `prompts/README.md`).
  * **Pilot.** 20 events are summarised first, and Sang checks that the summaries quote the right trigger condition before the other 848 run.

* **Main taxonomy (Sang, 2026-12-22).** Sang reviewed the Step 2 result and accepted it unchanged: 6 `trigger_location` and 12 `trigger_basis` categories, stored in `taxonomy/`. Step 3 uses `prompts/step3_coding/system_prompt_in_use.md`, which contains them.
* **Step 3 thresholds and golden set (Sang, 2026-12-22).**
  * **One confidence threshold per field** (`trigger_location`, `trigger_basis`), not per category. The threshold is the lowest one at which the **average Cohen's κ over the field's categories** reaches the target; every category of the field shares it. Reason: small categories have too few positives in the golden set to fit a threshold of their own.
  * **Golden set: 267 events**, a simple random sample (seed 2027) of the 866 generalization events that have a Step 2 input, sized with the same Cochran formula (N = 866). List: `002_generalization_candidates/golden_step3/golden_step3_sample.csv`. They are labelled only after the taxonomy review, on the final categories.

* **Step 3 golden set final (Sang, 2026-12-22).** The 267 events have labels for scope, the 6 location and the 12 basis categories in `002_generalization_candidates/golden_step3/golden_step3_final.csv`: Claude Opus drafts (medium effort, batches of 10, blind; 8 hard cases relabelled at high effort), revised with Sang's decisions S1-S6 (`prompts/step3_coding/reviewer_decisions.md`), then reviewed and accepted by Sang. The Step 3 thresholds are chosen on these labels.

## Decisions that still need an answer

1. **Which LLMs.** The HITL workflow needs several different LLMs, each with a verbalised confidence, because the SD measures disagreement between models. The local setup serves only Qwen4. We need to choose two or more further models, local or API, and check what the API option sends outside (the code of public repositories, but nothing about the researchers).
