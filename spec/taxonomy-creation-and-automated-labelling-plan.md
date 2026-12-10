# Plan: taxonomy creation and automated labelling

## Agreed so far

We label each patch on two dimensions:

| Dimension | Direction | What is labelled | Taxonomy |
|---|---|---|---|
| **Issue** | Top-down | The root cause of each linked issue | Existing taxonomy from *Engineering Pitfalls in AI Coding Tools: An Empirical Study of Bugs in Claude Code, Codex, and Gemini CLI*. Building a new issue taxonomy is not a goal of this study. |
| **PR** | Bottom-up | The fix strategy: what the developer did | New taxonomy, mined from the PRs. The input is the PR only. |

The work has two phases, in this order:

1. **Taxonomy creation** for fix strategies, on a sample of PRs.
2. **Automated labelling** of all units, once the fix-strategy taxonomy is final: issues with the existing root-cause taxonomy, and PRs with the new fix-strategy taxonomy.

## Phase 1: Taxonomy creation (fix strategies)

**Sample.** About 2,000 PRs from the population (8,260 patches, `001_data_crawling/data/population_prs.csv`).

**Method.** Phase 1 (taxonomy generation) of *TnT-LLM: Text Mining at Scale with Large Language Models*. It has two stages:

1. **Summarisation.** An LLM summarises each PR. The prompt states the use case of the summary (here: the fix strategy) and a target length (e.g. 20 words).
2. **Taxonomy creation, update and review.** The summaries are split into minibatches and processed with three zero-shot prompts in sequence:
   - **Generation:** the first minibatch produces an initial taxonomy.
   - **Update:** each following minibatch updates the taxonomy. In each step the LLM:
     1. evaluates the current taxonomy on the new data;
     2. identifies problems and suggests changes;
     3. modifies the taxonomy accordingly.
   - **Review:** after a set number of updates, a review prompt checks the format and quality of the taxonomy. Its output is the final taxonomy of this phase.

![TnT-LLM Phase 1: summarise each text for the use case, then iteratively generate, update and review the label taxonomy](images/tnt-llm-phase1-taxonomy-generation.png)

*Figure 1. LLM-powered taxonomy generation (TnT-LLM, Phase 1). Source: TnT-LLM, Figure 2.*

**Author review.** The authors review the final taxonomy and merge or split categories where needed.

## Phase 2: Automated labelling

**Method.** Multi-Model Joint Data Annotation, from *Enhancing Review Classification via LLM-Based Data Annotation and Multi-Perspective Feature Representation Learning*.

![Multi-model joint annotation: each item is labelled by three models; results are exact match, partial match or no match](images/multi-model-joint-annotation-workflow.png)

*Figure 2. Multi-model joint data annotation. Source: Enhancing Review Classification via LLM-Based Data Annotation and Multi-Perspective Feature Representation Learning, Figure 2.*

Each item is labelled independently by three different models, with the same prompt. The three labels give one of three outcomes, as defined in the paper:

| Outcome | Meaning | What we do |
|---|---|---|
| **Exact match (EM)** | All three models give the same label | Store the label |
| **Partial match (PM)** | Two of the three agree | Manual labelling |
| **No match (NM)** | All three labels differ | Manual labelling |

**Manual labelling (PM and NM).** Two authors label each item independently; a third author resolves conflicts.

Note: unlike the paper, which keeps a partial-match dataset, we accept only exact matches automatically.

### Issues
Labelled with the flow above, using the existing root-cause taxonomy.

### PRs
Once the fix-strategy taxonomy is frozen, one label-assignment prompt is applied to every PR in the population, **including the PRs sampled for taxonomy creation**, with the same model, prompt, input representation and temperature (0).

Reason: every unit is labelled with the same instrument, so the taxonomy-creation sample is not treated differently from the rest.

## Open questions

1. **Phase 1: when to split a category and when to keep it.** What are the requirements for splitting, merging or keeping a category? We need one rule, used in the update prompt, the review prompt and the author review.
2. **Phase 2: models for the voting.** Apart from the suggested model, DeepSeek V4 Pro, which other models do we use to implement the three-model voting?
