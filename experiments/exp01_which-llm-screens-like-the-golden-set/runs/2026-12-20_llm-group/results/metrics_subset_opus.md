# exp01 results (subset): Step 1 screening vs the golden set

**Compared against:** Claude Opus draft labels (not human-verified). Reference cases: 100 (28 yes, 72 no). Positive class: `yes`.

**Subset:** 100 of 368 cases, stratified on the Opus draft label (all 28 yes, 72 random no, seed 20261220). All metrics are weighted back to the full golden set (no-cases weight 4.722); tp/fp/fn/tn are weighted counts. Recall rests on about 28 positives and the false-positive rate on 72 negatives, so treat differences of a few points as noise.

Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.

| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5 | 100/100 | 0.966 | 0.726 | 0.893 | 0.801 | 0.972 | 0.782 | 0.966 | 1,989,080 | 67,403 | 9.30 | 0.0930 |
| google/gemini-3.8-flash | 100/100 | 0.962 | 1.0 | 0.5 | 0.667 | 1.0 | 0.649 | 0.962 | 1,430,144 | 156,127 | 1.66 | 0.0164 |
| anthropic/claude-haiku-5.5 | 100/100 | 0.868 | 0.341 | 0.786 | 0.476 | 0.875 | 0.413 | 0.868 | 1,989,080 | 142,475 | 0.27 | 0.0027 |
| deepseek/deepseek-v4.1-flash-1214 | 100/100 | 0.782 | 0.259 | 1.0 | 0.411 | 0.764 | 0.33 | 0.782 | 1,329,462 | 306,625 | 0.19 | 0.0019 |
| deepseek/deepseek-v4-flash-0731 | 100/100 | 0.776 | 0.245 | 0.929 | 0.387 | 0.764 | 0.303 | 0.776 | 1,358,231 | 565,196 | 0.25 | 0.0024 |
| z-ai/glm-5.3-flashx | 100/100 | 0.738 | 0.216 | 0.929 | 0.35 | 0.722 | 0.259 | 0.738 | 1,237,551 | 493,109 | 1.02 | 0.0100 |
| deepseek/deepseek-v4-pro-0813 | 100/100 | 0.705 | 0.205 | 1.0 | 0.34 | 0.681 | 0.245 | 0.705 | 1,294,637 | 303,247 | 2.35 | 0.0233 |
| openai/gpt-6-luna-pro | 100/100 | 0.699 | 0.193 | 0.929 | 0.32 | 0.681 | 0.222 | 0.699 | 4,134,645 | 318,972 | 0.43 | 0.0042 |
| openai/gpt-6-luna | 100/100 | 0.651 | 0.175 | 0.964 | 0.296 | 0.625 | 0.192 | 0.651 | 1,207,299 | 125,929 | 0.19 | 0.0019 |
| minimax/minimax-m3.1-flash | 100/100 | 0.564 | 0.148 | 1.0 | 0.259 | 0.528 | 0.145 | 0.564 | 1,252,225 | 302,768 | 0.27 | 0.0026 |

Total spent in this run: $15.94, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; cases where OpenRouter returned no cost are estimated from list prices (0 cases).
