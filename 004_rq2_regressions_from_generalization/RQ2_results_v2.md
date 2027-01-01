## RQ2. How often does patch generalization introduce regressions, and of what kinds?

Following Yin et al. [1], a *regression* is behaviour that worked before the generalizing merge and is broken after it because of the merge.

**Units.** We use four units throughout:

- A **revealing test** is a pair (PR, test) whose test passes on the code before the PR and fails on the code after it, and that is confirmed as a real break.
- A **regression** is one broken behaviour in one PR. Several revealing tests can show the same regression.
- A **regressing PR** is a generalization PR that introduces at least one regression.
- A **match** is a pair (regression, later change C) in which C records that same broken behaviour. Matches are used only in the confirmation by the GitHub record (2a).

### Method: preservation tests on G− and G+

For each generalization PR B, we take two snapshots of the repository: G−, the code just before B is merged, and G+, the code just after. From B's diff we write *preservation tests*. These are tests whose inputs B was not meant to change, so the expected result of each test is G−'s behaviour. Each test runs the same input twice on G− and twice on G+, under the same conditions. In total we write 8,343 preservation tests on 862 PRs, from 5 to 32 per PR (median 10).

Table 1 lists the four ways a test can move from G− to G+. Only a test that passes twice on G− and fails twice on G+ is a candidate. A test with mixed results on the same version is treated as flaky and is not a candidate.

**Table 1. Transitions of a preservation test from G− to G+**

| On G− (twice) | On G+ (twice) | Meaning | Candidate? |
|---|---|---|---|
| pass | pass | behaviour preserved | no |
| pass | fail | behaviour that worked before B is broken after B | **yes** |
| fail | pass | B fixes or adds the behaviour | no |
| fail | fail | the test does not hold on either version | no |

A candidate becomes a revealing test only if three conditions hold:

1. The test is sound.
2. Its input is realistic, meaning that callers or users can actually produce it.
3. The change is unintended, meaning that B's description, tests and comments do not state this behaviour change.

Revealing tests of the same PR that show the same broken behaviour are then grouped into one regression.

<!-- CHECK WORDING: the authors decided the 113 uncertain candidates; the other confirmed candidates passed the second review without an author decision. The grouping into regressions was made in the second review and has not yet been checked by the authors. -->
After review, 279 revealing tests are confirmed. They show 212 regressions in 181 regressing PRs.

### 2a. What is the prevalence, and to what extent does the GitHub record confirm it?

#### Prevalence

**181 of the 866 generalization PRs (20.9%, 95% CI 18.3–23.7%) are regressing PRs.** Table 2 gives the share by agent. It ranges from 13.5% for Qwen Code to 33.3% for Goose, among the agents with more than ten PRs.

**Table 2. Regressing PRs by agent**

| Agent | PRs | Regressing PRs | Share |
|---|---|---|---|
| Qwen Code | 281 | 38 | 13.5% |
| Gemini CLI | 196 | 56 | 28.6% |
| OpenCode | 111 | 19 | 17.1% |
| OpenHands | 97 | 24 | 24.7% |
| Goose | 72 | 24 | 33.3% |
| Codex | 55 | 10 | 18.2% |
| Kilo Code | 40 | 7 | 17.5% |
| Cline | 9 | 1 | 11.1% |
| Crush | 5 | 2 | 40.0% |
| **All** | **866** | **181** | **20.9%** |

#### Confirmation by the GitHub record

**Method.** A regression found by testing may or may not have been noticed by the project. To measure this, we look for *signs* in the project's history in the 90 days after each regressing PR is merged, a window chosen following Cabral et al. [2]. A sign is a later change C linked to B by one of four events:

- a revert of B;
- a PR, issue or commit that refers to B;
- a later fix that changes or deletes lines B added (forward SZZ [3]);
- the reopening of an issue that B closed.

The signs come from a crawl of every generalization PR, with a cutoff of 2026-12-09. A sign alone does not confirm anything, because a later change can touch B's lines or mention B for unrelated reasons. We therefore pair every regression with every later change C linked to its PR. For each pair, we decide whether C fixes, reverts, reports or discusses the same broken behaviour that the revealing tests show.
<!-- CHECK: the 356 pairs judged `different` were not checked by the author; say so in threats, or spot-check a sample. -->

**Results.** Of the 181 regressing PRs, 123 have at least one sign within 90 days; they hold 149 of the 212 regressions. In the 123 PRs, we judge 389 pairs (regression, C). We confirmed 33 pairs (matches), which cover 30 regressions in 28 regressing PRs.

> **Finding 2a.** One in five generalizations (20.9%, 181 of 866) breaks behaviour that worked before the merge. The GitHub record confirms only 30 of the 212 regressions (14.2%), in 28 of the 181 regressing PRs (15.5%), so a study based only on the project's history would greatly underestimate how often generalizations break existing behaviour.

### 2b. What kinds of regressions are introduced?

#### Method: a two-dimension taxonomy (what × why)

Empirical bug studies commonly describe each bug along more than one dimension. The most common pair is its symptom, meaning what the user observes, and its root cause, meaning what in the code produced it.

- Tan et al. [4] classify 2,060 bugs from the Linux kernel, Mozilla and Apache by root cause, impact and component, and study how these dimensions correlate.
- Zhang et al. [5] study TensorFlow program bugs and derive four symptom types and seven root-cause types.
- Islam et al. [6] classify deep learning bugs by type, root cause and impact.
- Garcia et al. [7] classify 499 autonomous vehicle bugs into 13 root causes, 20 symptoms and 18 components.

We follow the same design. A single coding scheme, built bottom-up, covers both questions of RQ2: what breaks and why. Building it as one scheme lets us relate causes to symptoms instead of building two separate taxonomies.

The unit of coding is the regression (212). Each regression receives one primary code on each of the two dimensions in Table 3. The *what* dimension describes the symptom: what users lose. It is coded from the revealing tests, their inputs, the G− and G+ results, and the description of the broken behaviour. The *why* dimension describes the cause in B: what the generalization did to break the behaviour. It is coded from B's diff at the failing code.

**Table 3. Coding dimensions**

| Dimension | Question | Coded from | Example codes |
|---|---|---|---|
| **What** (symptom) | What do users lose? | revealing tests, inputs, G− and G+ results, description of the broken behaviour | valid input rejected or misread; different request sent to the model; user setting ignored |
| **Why** (cause in B) | What did B's generalization do to break it? | B's diff at the failing code | condition now matches too much; existing code path rewritten; code runs without a needed check |

We build the scheme bottom-up, following the same procedure as RQ1. First, each regression gets a short summary of its *what* and its *why*. Then the category tables for both dimensions are generated from all 212 summaries together, each regression is given one code per dimension, and a review pass refines the tables. Last, we merge close categories into a smaller scheme (17 to 11 *what* categories, 14 to 8 *why* categories); a merge only relabels, so each earlier category goes to exactly one merged category. The authors reviewed the codes of all 212 regressions.

#### Results

Table 4 and Table 5 give the final categories.

**Table 4. What breaks (212 regressions in 181 regressing PRs)**

| id | Category | Description | Regressions | % |
|---|---|---|---|---|
| W4 | Valid input rejected or misread | Valid input (a file, a model response, an argument, a keystroke or a paste) is now rejected, not parsed, or treated as something else. | 29 | 13.7 |
| W7 | Different request sent to the model | The prompt, history, tool list, tool results or request parameters sent to the model provider change. | 29 | 13.7 |
| W8 | Wrong output or saved data | Text, files, paths, saved records, telemetry or estimates are changed, corrupted, or carry wrong or extra fields. | 28 | 13.2 |
| W2 | Failure reported wrongly or hidden | A failure gets the wrong error type, status, exit code or retry treatment, or is swallowed with no error. | 21 | 9.9 |
| W1 | Error or warning text changed | A message is reworded, duplicated or new, or has lost details; what the program does is the same. | 20 | 9.4 |
| W5 | Permission or safety decision changed | A permission, approval, sandbox, redaction or command-safety check now decides differently. | 20 | 9.4 |
| W11 | Action added or skipped | The program does something extra, or no longer does something it used to. | 19 | 9.0 |
| W3 | Operation now crashes | An operation that worked now stops with an unintended exception, crash or failed external step. | 13 | 6.1 |
| W6 | User setting ignored | A setting, command-line option, saved choice or default is ignored, overridden, or given a different priority. | 13 | 6.1 |
| W10 | Screen shows something different | The layout, visibility, colours, escape codes or timing of what the interface displays change. | 12 | 5.7 |
| W9 | Search or listing returns different items | A search, listing, glob, crawl or discovery step returns a different set of items. | 8 | 3.8 |

**Table 5. Why it breaks: what B's change did (212 regressions)**

| id | Category | Description | Regressions | % |
|---|---|---|---|---|
| Y6 | Existing code path rewritten | B rewrote an existing path, in place or through a shared helper, and it now behaves differently for existing callers. | 44 | 20.8 |
| Y1 | Condition now matches too much | B broadened a pattern, list, normalisation or branch condition, so cases B did not target now match. | 37 | 17.5 |
| Y3 | Code runs without a needed check | B removed a guard, fallback or early return, or added a step that runs on every path instead of only the targeted cases. | 33 | 15.6 |
| Y8 | Bug in the new code | B's new code has a plain logic bug unrelated to how far its condition reaches. | 24 | 11.3 |
| Y7 | Fixed value or table changed | B rewrote a fixed string, constant, format or lookup table, or left entries out of it. | 21 | 9.9 |
| Y2 | Condition now matches too little | B tightened an existing check or added a new one, so valid cases are now rejected or skipped. | 20 | 9.4 |
| Y5 | Error handling changed | B changed a catch, rethrow, wrapper or error mapping. | 19 | 9.0 |
| Y4 | Steps run in a different order | B reordered statements, checks or awaits. | 14 | 6.6 |

On the *what* side, no single category dominates. The three largest categories, "Valid input rejected or misread" (W4, 29), "Different request sent to the model" (W7, 29) and "Wrong output or saved data" (W8, 28), together cover 86 of the 212 regressions (40.6%). The other eight categories each cover between 8 and 21 regressions. W7 is specific to agents: the request sent to the model changes without any error, so the user sees only a change in the model's behaviour.

On the *why* side, three categories are about how far the generalization reaches: "Condition now matches too much" (Y1, 37), "Condition now matches too little" (Y2, 20) and "Code runs without a needed check" (Y3, 33). Together they cause 90 of the 212 regressions (42.5%). "Existing code path rewritten" (Y6) causes another 44 (20.8%), and "Bug in the new code" (Y8) causes 24 (11.3%).

Some symptoms come mostly from one cause. Figure 1 shows how many regressions each why → what pair has; for the pairs with at least 10 regressions (blue), it also gives the share of the symptom's regressions that have that cause.

**Figure 1. Regressions by cause and symptom.** Columns: *why* categories; rows: *what* categories, with the number of regressions in brackets. Bubble area and the number inside show the number of regressions with both categories. Blue bubbles are pairs with at least 10 regressions, with the share of the *what* category's regressions.

![Figure 1](07_taxonomy/fig_why_what_bubble.png)

> **Finding 2b.** The 212 regressions spread over 11 *what* categories, and the two largest categories, "Valid input rejected or misread" and "Different request sent to the model", each cover only 29 regressions (13.7%). Their causes are more concentrated: in 42.5% of the regressions (90 of 212), the cause is how far the generalization reaches, through "Condition now matches too much", "Condition now matches too little" or "Code runs without a needed check". Some symptoms also come mostly from one cause: 52.4% of the regressions that show "Failure reported wrongly or hidden" are caused by "Error handling changed", and 50.0% of those that show "Error or warning text changed" are caused by "Fixed value or table changed".

### 2c. Which characteristics of a generalization are associated with regressions?

#### Method

We test which characteristics of a generalization are associated with regressions, at two levels: whether a PR regresses, and what kind of regression it has.

**Which PRs regress (unit: PR, 866).** We use the characteristics from RQ1 and the PR metadata: scope evolution, trigger location (6 categories), trigger basis (12 categories), the shape of the change (number of trigger locations, number of trigger bases, files touched) and the context (size, same author as the original fix, time since the fix, bot author). For each characteristic, we compare the share of regressing PRs among PRs with it and PRs without it, using Fisher's exact test with Benjamini–Hochberg correction within each group of characteristics. Because agents differ in how often they regress (Table 2), we repeat every test within each agent and combine the results (Cochran–Mantel–Haenszel test), to check that no result is caused by the mix of agents.

**What kind of regression (unit: regression, 212).** We call the RQ1 labels of a regression's PR (scope class, trigger location, trigger basis) its *PR characteristics*, and its 2b labels its *what* and *why* categories. For each PR characteristic, we count how many of its regressions fall into each *what* and *why* category, and take the share:

$$\text{share} = \frac{\text{regressions with the category and the PR characteristic}}{\text{regressions with the PR characteristic}}$$

A PR can have several trigger locations and bases, so one regression can count under several of them. This part is descriptive.

#### Results

**Which PRs regress.** Only scope evolution is associated with regression: 39.3% of bidirectional PRs regress, against 19.6% of the other PRs (OR 2.67, q = 0.005; within agent, q = 0.023; Table 6). The other characteristics show no association.

**Table 6. Regressing PRs by scope evolution (each scope compared with all other PRs of known scope)**

| Scope | PRs | Regressing PRs | Share (95% CI) | OR | q |
|---|---|---|---|---|---|
| Expanded | 707 | 145 | 20.5% (17.7–23.6%) | 0.88 | 0.582 |
| Bidirectional | 56 | 22 | 39.3% (27.6–52.4%) | 2.67 | **0.005** |
| Contracted | 35 | 3 | 8.6% (3.0–22.4%) | 0.40 | 0.172 |
| Preserved | 60 | 9 | 15.0% (8.1–26.1%) | 0.68 | 0.403 |
| Unknown | 8 | 2 | 25.0% (7.1–59.1%) | – | – |
| All | 866 | 181 | 20.9% (18.3–23.7%) | | |

PRs of unknown scope are not tested.

**What kind of regression.** For some trigger bases, the most common symptom is about the same thing the trigger checks (Figure 2). For example, when the trigger checks errors, HTTP or network properties, the most common symptom is "Failure reported wrongly or hidden" (14 of 41 regressions); when it checks the model, provider or auth identity, it is "Different request sent to the model" (13 of 21). For scope, the regressions of expanded PRs have nearly the same mix as all regressions, and the other scope classes have too few regressions to show a clear profile.

**Figure 2. Likely symptom and cause for each PR characteristic.** Rows: PR characteristics from RQ1, with the number of regressions in brackets. Columns: *what* categories (left) and *why* categories (right) from 2b. Each cell shows the number of regressions with both the PR characteristic and the category; its colour is that number divided by the number of regressions with the PR characteristic.

![Figure 2](08_characteristics/fig_heatmap.png)

> **Finding 2c.** Bidirectional generalizations regress about twice as often as the others (39.3% vs 19.6%), while no other characteristic, including size, trigger location and trigger basis, is associated with whether a PR regresses. However, what the trigger checks (its trigger basis) could indicate what breaks: for example, when the trigger basis is "Model, provider, auth identity", 13 of its 21 regressions (61.9%) show the symptom "Different request sent to the model", and when it is "Errors, HTTP, network properties", 14 of its 41 regressions (34.1%) show "Failure reported wrongly or hidden".


### Threats to validity

**Labels of a few PRs.** The bidirectional result in 2c depends on the authors' review of 9 PRs whose label changed. If all 9 are dropped (178 regressing PRs) or all kept (187), bidirectional PRs still regress about twice as often as the others (33.9% and 35.7% vs about 20%), but the difference is no longer significant after correction (q = 0.078 and 0.056).

### References

[1] Z. Yin, D. Yuan, Y. Zhou, S. Pasupathy, L. Bairavasundaram. How do fixes become bugs? ESEC/FSE 2011.
[2] G. G. Cabral, L. L. Minku, E. Shihab, S. Mujahid. Class imbalance evolution and verification latency in just-in-time software defect prediction. ICSE 2019.
[3] J. Śliwerski, T. Zimmermann, A. Zeller. When do changes induce fixes? MSR 2005.
[4] L. Tan, C. Liu, Z. Li, X. Wang, Y. Zhou, C. Zhai. Bug characteristics in open source software. Empirical Software Engineering 19(6):1665–1705, 2014. doi:10.1007/s10664-013-9258-8
[5] Y. Zhang, Y. Chen, S.-C. Cheung, Y. Xiong, L. Zhang. An empirical study on TensorFlow program bugs. ISSTA 2018, 129–140. doi:10.1145/3213846.3213866
[6] M. J. Islam, G. Nguyen, R. Pan, H. Rajan. A comprehensive study on deep learning bug characteristics. ESEC/FSE 2019.
[7] J. Garcia, Y. Feng, J. Shen, S. Almanee, Y. Xia, Q. A. Chen. A comprehensive study of autonomous vehicle bugs. ICSE 2020. doi:10.1145/3377811.3380397
