## RQ2. What regressions are introduced by patch generalization, and why?

A *regression* is behaviour that worked before the generalizing merge and is broken after it because of the merge (Yin et al. [1]). We choose a window of 90 days after each merge, following Cabral et al. [2], who found that most defect-inducing changes in open-source projects are revealed within about 90 days and called this period "a good trade-off".

### Regression signals

We first search heuristically for signals of a regression. For each generalization PR B, we collect the later changes C, within 90 days, that carry at least one of four signals. This gives 1,503 candidate pairs (B, C) for 561 of the 866 PRs; the other 305 PRs have none. Each pair is then classified as a real regression or not by inspecting the code of B, the fix A it generalizes, and C.

Classifying a pair is laborious. It requires tracing the code of B, A and C back and forth through the git history, and it is harder than the labelling tasks of RQ1. We therefore follow a recall-first annotation design [4, 5, 6]: an LLM labels all pairs first, and the pairs it labels as regressions are then verified.
- **First stage.** The labeller is an agent in opencode, backed by a locally hosted Qwen4-35B-A3B with read-only access to the repositories. Qwen4-35B-A3B was the top-ranked model on the LLMCheck leaderboard [7] at the time of the experiment. Its prompt asks it to flag every uncertain case.
- **Verification.** Every pair the agent labelled a regression, and every uncertain pair with a non-negligible chance of being one, was re-checked by the authors.

**Table 1. Regression signals**

| Signal | A later change C… | Candidate pairs | Confirmed regressions |
|---|---|---|---|
| Revert | reverts B | 5 | 4 |
| Cross-reference | is a PR, issue or commit that refers to B | 636 | 60 |
| Forward line trace | is a fix that changes or deletes lines B added (forward SZZ [3]) | 964 | 81 |
| Reopened issue | reopens an issue B closed | 2 | 1 |
| **Any signal** | | **1,503** | **112** |

A pair can carry several signals, so the rows add up to more than the total. The 112 confirmed regressions come from 87 generalization PRs.

### 2a. How often generalizations introduce regressions

**87 of the 866 generalization PRs (10.0%, 95% CI 8.2–12.2%)** introduce at least one regression:
- 19 of these PRs needed two or more corrections.
- The median time from the merge to the correction is 11 days; 89 of the 112 are corrected within 30 days.
- Across agents, the share ranges from 3.6% (Codex) to 12.8% (Gemini CLI) (Table 2).

**Table 2. Generalization PRs with at least one regression**

| Agent | PRs | With a regression | Share |
|---|---|---|---|
| Qwen Code | 281 | 27 | 9.6% |
| Gemini CLI | 196 | 25 | 12.8% |
| OpenCode | 111 | 13 | 11.7% |
| OpenHands | 97 | 12 | 12.4% |
| Goose | 72 | 6 | 8.3% |
| Codex | 55 | 2 | 3.6% |
| Kilo Code | 40 | 2 | 5.0% |
| Cline | 9 | 0 | 0.0% |
| Crush | 5 | 0 | 0.0% |
| **All** | **866** | **87** | **10.0%** |

> **Finding 2a.** One in ten generalizations (10.0%, 87 of 866) breaks behaviour that worked before, within 90 days of the merge. Most of these regressions are corrected quickly (median 11 days).

### 2b. Which characteristics are associated with regressions?

We next examine which characteristics of a generalization PR are associated with a higher chance of regression. For each characteristic, we compare the share of PRs with a regression between PRs that have it and PRs that do not. The characteristics are:
- scope evolution;
- the 18 trigger location and basis categories;
- the size of the PR (lines changed);
- context: same author as the original fix, time since the fix, bot authorship.

Each comparison uses Fisher's exact test, with Benjamini–Hochberg correction. Two characteristics are significant.

**Table 3. Characteristics associated with regressions**

| Characteristic | PRs | With a regression | Share | Others | OR | q-value (BH-corrected) |
|---|---|---|---|---|---|---|
| Bidirectional scope | 56 | 13 | 23.2% | 9.1% | 3.08 | 0.011 |
| Size above the median (297 lines) | 433 | 62 | 14.3% | 5.8% | 2.70 | 0.0002 |

OR: odds ratio. q-value: the p-value of Fisher's exact test after Benjamini–Hochberg correction for multiple comparisons.

The share rises steadily with size (Table 4).

**Table 4. Regressions by size of the generalization PR**

| Lines changed | PRs | With a regression | Share |
|---|---|---|---|
| Up to 102 | 217 | 8 | 3.7% |
| 103–298 | 218 | 17 | 7.8% |
| 299–711 | 216 | 28 | 13.0% |
| 712 or more | 215 | 34 | 15.8% |

No other characteristic differs significantly. This covers the other scope classes, the 18 trigger location and basis categories, and the context characteristics.

> **Finding 2b.** Bidirectional generalizations, which reach new situations and drop old ones at the same time, regress more than twice as often as others (23.2% vs 9.1%). The share of regressions also rises with the size of the generalization, from 3.7% for the smallest quarter to 15.8% for the largest. Neither where the trigger sits (trigger location) nor what it reads (trigger basis) is significantly associated with regressions.

### 2c. Running both versions: preservation tests on G− and G+

Based on B's diff from G− to G+, the agent generates test cases for behaviour B was not meant to change. Each test runs the same input on G− and G+ under comparable conditions; its expected result is G−'s behaviour.

We have three layers. The generated test only proves that the behaviour differs between G− and G+ for that input (layer 1). It does not ensure that the input is realistic, i.e. that callers in the codebase actually pass such inputs (layer 2), or that the difference is unintended rather than B's purpose (layer 3).

### Threats to validity (for the threats section)

- **Shorter observation of recent PRs.** 252 PRs were merged less than 90 days before the data cutoff (2026-12-09) and were observed for a median of 40 days, so the share is a lower bound.
- **Only recorded regressions.** A regression counts only if a later revert, fix or issue records it.

### References

[1] Z. Yin, D. Yuan, Y. Zhou, S. Pasupathy, L. Bairavasundaram. How do fixes become bugs? ESEC/FSE 2011.
[2] G. G. Cabral, L. L. Minku, E. Shihab, S. Mujahid. Class imbalance evolution and verification latency in just-in-time software defect prediction. ICSE 2019.
[3] J. Śliwerski, T. Zimmermann, A. Zeller. When do changes induce fixes? MSR 2005.
[4] N. Pangakis, S. Wolken, N. Fasching. Automated annotation with generative AI requires validation. arXiv preprint, 2023.
[5] N. Pangakis, S. Wolken. Keeping humans in the loop: Human-centered automated annotation with generative AI. ICWSM 2025.
[6] Human-LLM collaborative annotation for screening oncology trials. (TODO: authors, venue, year)
[7] LLMCheck leaderboard, https://llmcheck.net/leaderboard (accessed 2026-12-XX).
