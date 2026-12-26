# Step 1 counts: candidate corrections

Crawl cutoff 2026-12-09. 866 generalization PRs B. A candidate is one (B, C) pair; C is a later PR, or an issue with no closing PR.

## By window

| Window | Eligible B (full window before cutoff) | Candidate pairs | B with ≥1 candidate | Share of eligible B |
|---|---|---|---|---|
| 30 days | 782 | 961 | 427 | 54.6% |
| 90 days | 614 | 965 | 389 | 63.4% |
| 180 days | 427 | 861 | 301 | 70.5% |

## By signal (90-day window, eligible B only)

| Signal | Candidate pairs | B with ≥1 | Pairs found only by this signal |
|---|---|---|---|
| a_revert | 5 | 4 | 3 |
| b_xref_pr | 169 | 122 | 107 |
| b_xref_issue | 115 | 84 | 92 |
| b_ref_commit | 6 | 6 | 1 |
| c_trace | 750 | 342 | 689 |
| d_reopen | 2 | 2 | 2 |

## Candidates per eligible B (90 days)

| Candidates | B |
|---|---|
| 0 | 225 |
| 1 | 165 |
| 2 | 86 |
| 3 | 56 |
| 4 | 28 |
| 5 | 23 |
| 6 | 14 |
| 7 | 4 |
| 8 | 6 |
| 9 | 2 |
| 10 | 2 |
| 11 | 1 |
| 12 | 2 |

## All B, any time up to the cutoff (no window, no eligibility rule)

Release/changelog PRs dropped by title: 104 pairs. 1789 candidate pairs over 605 B; within 180 days: 1777.
