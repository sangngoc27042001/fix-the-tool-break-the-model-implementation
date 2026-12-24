# exp01 results (full): Step 1 screening vs the golden set

**Compared against:** golden-set labels v2 (Claude Opus drafts, revised under prompt v2 after review; not human-verified). Reference cases: 368 (47 yes, 321 no). Positive class: `yes`.



Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.

| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| google/gemini-decision-2 | 366/368 | 0.932 | 0.75 | 0.702 | 0.725 | 0.966 | 0.686 | 0.927 | 4,839,016 | 0 | 0.48 | 0.0013 |

Total spent in this run: $0.48, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; cases where OpenRouter returned no cost are estimated from list prices (0 cases).
