# How well do the screening models agree with each other?

*exp01, 2026-12-20. Fifteen models on the Step 1 screening task (is PR B a generalization of an earlier fix A?), plus the Claude Opus draft labels as a sixteenth rater.*

## Setup

- **Raters.** 10 chat models (`llm` group) and 5 decision models (`decision` group, marked \*), plus the Opus drafts, which serve as the reference elsewhere in exp01 and are **not human-verified**. The drafts come from Claude Opus 5.5 in Claude Code; the chat group also includes Claude Opus 5.5 through OpenRouter with the plain prompt.
- **Cases.** The 100-case subset of the golden set: all 28 Opus-`yes` cases and 72 random Opus-`no` cases. Every rater labelled all 100.
- **Label.** `yes` when the rater's yes score is above 50, which is each model's own verdict.
- **Metric.** Cohen's kappa for each of the 120 pairs. Each `no` case is weighted 340/72, so a kappa estimates agreement on the full 368-case golden set. The unweighted kappas are on average 0.11 higher (range −0.06 to +0.31), and the pattern below holds for both.
- **Files.** All pairs: `agreement_2026-12-20.csv` (weighted) and `agreement_2026-12-20_unweighted.csv`. Heatmap: `agreement_2026-12-20_kappa.png`. Script: `src/agreement.py`.

![kappa heatmap](agreement_2026-12-20_kappa.png)

## Findings

**1. The raters fall into two camps that barely agree with each other.**

| Camp | Raters | Share labelled `yes` (estimated over 368) |
|---|---|---|
| Strict | Gemini 3.8 Flash, Gemini Decision 2\*, Claude Opus 5.5 (OpenRouter), Opus drafts | 4–9% |
| Lenient | the two DeepSeek V4 Flash models, DeepSeek V4 Pro, GLM 5.3 FlashX, GPT-6 Luna, GPT-6 Luna Pro, MiniMax M3.1 Flash, Jev 1.16\*, HeyGen Decision 1\* | 29–51% |

Within the strict camp, kappa is 0.52 to 0.78; the highest is OpenRouter Opus with the Opus drafts (0.78). Between the camps, it is mostly 0.07 to 0.33. The disagreement is mainly about how strict to be: the lenient camp calls `yes` for many changes that the strict camp sees as refactors, features or re-fixes. Three raters don't fit cleanly in either camp: Solar Decide\* (59% `yes`), GPT-6 Luna Decisions\* (19%) and Claude Haiku 5.5 (18%). They agree only moderately with everyone. Haiku is the least lenient of the lenient-leaning models (κ 0.29 with Gemini 3.8 Flash, 0.41 with Opus, 0.34 to 0.60 with the rest).

**2. The pairs that agree most are close relatives, or both lenient.**

| Pair | κ | Raw agreement |
|---|---|---|
| GPT-6 Luna Pro – GPT-6 Luna | 0.78 | 0.90 |
| DeepSeek V4 Flash – GLM 5.3 FlashX | 0.78 | 0.91 |
| Gemini 3.8 Flash – Gemini Decision 2\* | 0.76 | 0.98 |
| GLM 5.3 FlashX – HeyGen Decision 1\* | 0.72 | 0.88 |
| DeepSeek V4 Flash – Jev 1.16\* | 0.70 | 0.87 |
| DeepSeek V4.1 Flash – HeyGen Decision 1\* | 0.70 | 0.87 |

The two Gemini models agree with each other (0.76) more than either agrees with Opus (0.65 and 0.60), although one is a chat model and the other a decision model. The vendor seems to matter more than the interface.

**3. Agreement with the Opus drafts follows the camps.** Only Claude Opus 5.5 through OpenRouter passes the plan's κ ≥ 0.7 bar (0.78). The other strict raters come near it: Gemini 3.8 Flash 0.65 and Gemini Decision 2\* 0.60. Every lenient model is between 0.15 and 0.33.

**4. By group.** Mean pairwise kappa is 0.45 among chat models, 0.33 among decision models and 0.39 between the groups. Chat models agree a bit more with each other. The decision group is spread across both camps and includes the two outliers.

## What it means for the HITL workflow

- **Ensemble disagreement.** The HITL workflow uses majority vote and the SD of confidence across several LLMs. An ensemble drawn from both camps would disagree on most cases that one camp calls `yes`, so many items would go to a human. An ensemble from one camp agrees more, but it shares that camp's bias.
- **Which camp is right is still open.** The reference is Opus, which sits in the strict camp. If Sang's review finds that many lenient-camp `yes` cases are real generalizations, the ranking in the main results will change. The cases where the camps disagree are the most useful ones to review first.
- **Caveats.** These numbers come from 100 cases with 28 Opus-`yes`, at one cut-off (yes score above 50). Kappa moves with the cut-off, because the lenient models agree with the strict camp much more at high cut-offs; see `results/thresholds_subset_opus.csv` in each run.

## Within each group

The same kappa, computed only between models of one group. The Opus drafts are kept as the last row for reference. Files: `agreement_llm_2026-12-20.csv`, `_kappa.png`, and the same for `decision`.

### Chat models (10 models, 45 pairs; mean κ 0.45, median 0.48)

![kappa within chat models](agreement_llm_2026-12-20_kappa.png)

- **Six chat models agree fairly well with each other.** They are the three DeepSeek models, GLM 5.3 FlashX and the two GPT-6 Luna models, with κ 0.49 to 0.78 across their 15 pairs. MiniMax M3.1 Flash (κ 0.45 to 0.63 with them) and Claude Haiku 5.5 (0.40 to 0.60) sit at the edge of this cluster. The highest are GPT-6 Luna Pro and GPT-6 Luna (0.78, the same model in two modes) and DeepSeek V4 Flash and GLM 5.3 FlashX (0.78). DeepSeek V4 Pro agrees least within this cluster (0.49 to 0.64).
- **Gemini 3.8 Flash and Claude Opus 5.5 form the strict pair (κ 0.55).** Gemini agrees with the lenient chat models at only κ 0.07 to 0.29 and Opus at 0.18 to 0.48, the highest for each being Claude Haiku 5.5. With the Opus drafts, they reach 0.65 and 0.78. That is the strict-versus-lenient split again.

### Decision models (5 models, 10 pairs; mean κ 0.33, median 0.29)

![kappa within decision models](agreement_decision_2026-12-20_kappa.png)

- **Decision models agree less with each other than chat models do.** No pair reaches 0.6. The highest pairs all involve HeyGen Decision 1: with Jev 1.16 (0.56), with GPT-6 Luna Decisions (0.54) and with Solar Decide (0.49).
- **Gemini Decision 2 is the odd one out here too.** It agrees with the other four at only κ 0.08 to 0.23, but with Opus at 0.60 and with Gemini 3.8 Flash at 0.76.
- **The decision models are a mixed group.** They range from the strictest rater in the study (Gemini Decision 2) to the most lenient (Solar Decide), so an ensemble of decision models would disagree more than one of chat models.
