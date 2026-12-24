# exp01 results (subset): Step 1 screening vs the golden set

**Compared against:** Claude Opus draft labels (not human-verified). Reference cases: 100 (28 yes, 72 no). Positive class: `yes`.

**Subset:** 100 of 368 cases, stratified on the Opus draft label (all 28 yes, 72 random no, seed 20261220). All metrics are weighted back to the full golden set (no-cases weight 4.722); tp/fp/fn/tn are weighted counts. Recall rests on about 28 positives and the false-positive rate on 72 negatives, so treat differences of a few points as noise.

Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.

| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| google/gemini-decision-2 | 100/100 | 0.952 | 0.761 | 0.536 | 0.629 | 0.986 | 0.604 | 0.952 | 1,376,060 | 0 | 0.14 | 0.0014 |
| typesafe/jev-1.16 | 100/100 | 0.764 | 0.234 | 0.929 | 0.374 | 0.75 | 0.288 | 0.764 | 1,345,427 | 2,400 | 0.03 | 0.0003 |
| heygen/heygen-decision-1 | 100/100 | 0.73 | 0.196 | 0.821 | 0.316 | 0.722 | 0.22 | 0.73 | 1,648,128 | 0 | 0.23 | 0.0023 |
| openai/gpt-6-luna-decisions | 100/100 | 0.808 | 0.198 | 0.5 | 0.284 | 0.833 | 0.196 | 0.808 | 1,181,399 | 0 | 0.12 | 0.0012 |
| upstage/solar-decide | 100/100 | 0.487 | 0.129 | 1.0 | 0.229 | 0.444 | 0.109 | 0.487 | 1,362,839 | 100 | 0.07 | 0.0007 |

Total spent in this run: $0.58, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; cases where OpenRouter returned no cost are estimated from list prices (0 cases).
