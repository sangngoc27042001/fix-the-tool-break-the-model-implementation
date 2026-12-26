# Step 2 counts: classification of candidate pairs (90-day window)

965 pairs, 614 eligible generalization PRs B. Classifier: opencode sub-agent, Qwen4-35B-A3B (local vLLM).

| Label | Pairs | Flagged need_review_again |
|---|---|---|
| unrelated | 603 | 262 |
| incomplete_generalization | 181 | 140 |
| regression | 100 | 57 |
| other_defect_in_B | 81 | 74 |

B with at least one `regression` pair: **74 of 614 (12.1%)**; of these, 50 have at least one regression pair not flagged for review.
B with no candidate at all: 225.
Pairs flagged for review: 533 of 965. Pairs without an answer: 0.

## After the Sonnet second review

122 flagged pairs reviewed (flagged `regression` pairs, plus flagged others with p_regression >= 0.2); Sonnet agreed with the first label on 103. 41 pairs (Sonnet still unsure, plus Gemini #21487) were adjudicated by Opus (high effort); Opus marks 4 as needing a human.

| Final label | Pairs |
|---|---|
| unrelated | 608 |
| incomplete_generalization | 177 |
| regression | 93 |
| other_defect_in_B | 87 |

B with at least one final `regression` pair: **74 of 614 (12.1%)**; 315 B have candidates but no regression; 225 have no candidate.
