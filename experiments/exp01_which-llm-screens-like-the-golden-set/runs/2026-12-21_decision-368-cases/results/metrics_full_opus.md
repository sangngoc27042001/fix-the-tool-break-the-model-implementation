# exp01 results (full): Step 1 screening vs the golden set

**Compared against:** golden-set labels v2 (Claude Opus drafts, revised under prompt v2 after review; not human-verified). Reference cases: 368 (47 yes, 321 no). Positive class: `yes`.



Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.

| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| google/gemini-decision-2 | 366/368 | 0.945 | 0.814 | 0.745 | 0.778 | 0.975 | 0.747 | 0.94 | 4,693,714 | 0 | 0.47 | 0.0013 |
| nace-ai/drex-max-v2 | 366/368 | 0.811 | 0.4 | 0.936 | 0.561 | 0.793 | 0.464 | 0.807 | 3,167,240 | 13,456 | 0.19 | 0.0005 |
| perplexity/pplx-decider-v1.3:free | 366/368 | 0.757 | 0.341 | 0.957 | 0.503 | 0.727 | 0.387 | 0.753 | 4,374,647 | 366 | 0.00 | 0.0000 |
| typesafe/jev-1.16 | 366/368 | 0.749 | 0.333 | 0.957 | 0.495 | 0.718 | 0.376 | 0.745 | 4,591,191 | 8,784 | 0.10 | 0.0003 |

Total spent in this run: $0.76, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; cases where OpenRouter returned no cost are estimated from list prices (0 cases).
