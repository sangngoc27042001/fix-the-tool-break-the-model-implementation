# Small, cheap chat models on Step 1 screening

*exp01, 2026-12-20. View `small_cheap` (defined in `src/models.json`): four chat models with list prices of $0.034–$0.10 per million input tokens and $0.30–$0.60 per million output tokens.*

| Model | List price in / out ($/M tokens) |
|---|---|
| DeepSeek V4.1 Flash 1214 | 0.034 / 0.60 |
| GPT-6 Luna | 0.10 / 0.50 |
| MiniMax M3.1 Flash | 0.075 / 0.30 |
| Claude Haiku 5.5 | 0.10 / 0.50 |

## Setup

- All four are in the `llm` group and share its run (`runs/2026-12-20_llm-group`): the same Step 1 prompt, temperature 0.2 where the model accepts it (GPT-6 Luna and Claude Haiku 5.5 do not) and `max_tokens` 16,000. The view reuses their answers; nothing was rerun. DeepSeek V4.1 Flash and GPT-6 Luna had already run; MiniMax M3.1 Flash and Claude Haiku 5.5 ran on 2026-12-20 for this view.
- **Cases.** The 100-case subset: all 28 Opus-`yes` and 72 random Opus-`no` cases. Each `no` case is weighted 340/72, so the metrics estimate the full 368-case golden set.
- **Compared against:** Claude Opus draft labels, **not human-verified**. Claude Haiku 5.5 comes from the same vendor as the reference, which may favour it.
- **Files.** Metrics: `runs/2026-12-20_llm-group/results/metrics_subset_opus_small_cheap.md` and `.csv`. Cut-offs: `thresholds_subset_opus_small_cheap.csv`. Agreement: `reports/agreement_small_cheap_2026-12-20.csv` and `_kappa.png`.

## Results (yes = yes score above 50)

| Model | Acc | Prec | Rec | F1 | Spec | κ vs Opus | Says yes (est.) | In tokens | Out tokens | Cost (100 cases) | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | 0.87 | 0.34 | 0.79 | **0.48** | 0.88 | **0.41** | 18% | 1,989,080 | 142,475 | $0.27 | 0.0027 |
| DeepSeek V4.1 Flash 1214 | 0.78 | 0.26 | 1.00 | 0.41 | 0.76 | 0.33 | 29% | 1,329,462 | 306,625 | $0.19 | 0.0019 |
| GPT-6 Luna | 0.65 | 0.18 | 0.96 | 0.30 | 0.63 | 0.19 | 42% | 1,207,299 | 125,929 | $0.19 | 0.0019 |
| MiniMax M3.1 Flash | 0.56 | 0.15 | 1.00 | 0.26 | 0.53 | 0.15 | 51% | 1,252,225 | 302,768 | $0.27 | 0.0026 |

These four together cost $0.92 for the 100 cases, counting every attempt including the 2-case checks; no case failed. For comparison, the strictest model in the study, Gemini 3.8 Flash, has F1 0.67 at $0.0164 per case, 6 to 9 times the price of these four.

## With a stricter cut-off

F1 / precision / recall when `yes` means a yes score above t:

| Model | t > 50 | t > 70 | t > 80 | t > 90 | Best |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash 1214 | 0.41 / 0.26 / 1.00 | **0.61 / 0.45 / 0.96** | 0.51 / 0.46 / 0.57 | 0.07 / 1.00 / 0.04 | t > 70: 0.61 |
| Claude Haiku 5.5 | 0.48 / 0.34 / 0.79 | **0.60 / 0.75 / 0.50** | 0.44 / 1.00 / 0.29 | 0.07 / 1.00 / 0.04 | t > 70: 0.60 |
| MiniMax M3.1 Flash | 0.26 / 0.15 / 1.00 | 0.35 / 0.21 / 1.00 | **0.55 / 0.40 / 0.89** | 0.19 / 1.00 / 0.11 | t > 80: 0.55 |
| GPT-6 Luna | 0.30 / 0.17 / 0.96 | 0.30 / 0.18 / 0.96 | 0.33 / 0.20 / 0.93 | 0.34 / 0.21 / 0.82 | t > 95: 0.39 |

The best cut-off was chosen on the same 100 cases it is measured on, so these F1 values are optimistic.

## Agreement within the view (Cohen's κ, weighted)

![kappa within small cheap models](agreement_small_cheap_2026-12-20_kappa.png)

| Pair | κ | Raw agreement |
|---|---|---|
| DeepSeek V4.1 Flash – GPT-6 Luna | 0.61 | 0.82 |
| DeepSeek V4.1 Flash – MiniMax M3.1 Flash | 0.52 | 0.76 |
| Claude Haiku 5.5 – DeepSeek V4.1 Flash | 0.47 | 0.80 |
| MiniMax M3.1 Flash – GPT-6 Luna | 0.46 | 0.73 |
| Claude Haiku 5.5 – GPT-6 Luna | 0.40 | 0.73 |
| Claude Haiku 5.5 – MiniMax M3.1 Flash | 0.34 | 0.66 |

Mean κ within the view is 0.46.

## Findings

1. **Claude Haiku 5.5 agrees most with Opus at the default cut-off** (F1 0.48, κ 0.41). It is the strictest of the four (18% `yes`), but still more than twice as lenient as Opus (8%). Part of this lead may come from sharing a vendor with the reference.
2. **DeepSeek V4.1 Flash 1214 is the best value.** It finds all 28 Opus-`yes` cases. With a cut-off of 70 it reaches F1 0.61, as good as Haiku's best, at $0.0019 per case.
3. **MiniMax M3.1 Flash and GPT-6 Luna are too lenient at the default cut-off.** They label 51% and 42% of cases `yes`. MiniMax recovers to F1 0.55 at a cut-off of 80. GPT-6 Luna's scores don't separate the cases well: no cut-off gets it above 0.39.
4. **The four only partly agree with each other** (κ 0.34–0.61). An ensemble of them would send many cases to a human, mostly the ones they call `yes`.
5. **Caveats.** These results come from 100 cases with 28 Opus-`yes`, so differences of a few F1 points are noise. The reference is Opus, which is stricter than all four models.
