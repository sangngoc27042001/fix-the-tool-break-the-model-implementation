# Step 2 counts: regressions after generalization (90-day window)

Label precedence: human > Opus > Sonnet > Qwen4. A pair counts as a regression only if no reviewer left it pending.

## All 866 generalization PRs (main; PRs merged less than 90 days before the cutoff are observed for less time)

866 generalization PRs, 1503 candidate pairs.

| Final label | Pairs |
|---|---|
| unrelated | 999 |
| incomplete_generalization | 271 |
| other_defect_in_B | 121 |
| regression | 112 |

PRs with at least one regression: **87 of 866 (10.0%)**, 112 regression pairs. PRs with no candidate: 305. Pairs still pending a decision: 0.

## 614 PRs with a full 90-day window (sensitivity)

614 generalization PRs, 965 candidate pairs.

| Final label | Pairs |
|---|---|
| unrelated | 608 |
| incomplete_generalization | 177 |
| regression | 93 |
| other_defect_in_B | 87 |

PRs with at least one regression: **74 of 614 (12.1%)**, 93 regression pairs. PRs with no candidate: 225. Pairs still pending a decision: 0.

## 252 PRs observed for less than 90 days

252 generalization PRs, 538 candidate pairs.

| Final label | Pairs |
|---|---|
| unrelated | 391 |
| incomplete_generalization | 94 |
| other_defect_in_B | 34 |
| regression | 19 |

PRs with at least one regression: **13 of 252 (5.2%)**, 19 regression pairs. PRs with no candidate: 80. Pairs still pending a decision: 0.

## Second and third reviews

Sonnet reviewed 154 pairs and agreed with the first label on 126. Opus adjudicated 49. Human decisions: 6.

Regression pairs by deciding reviewer: sonnet_review 76, opus_adjudication 33, human 3.
