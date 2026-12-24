# RQ1 results (866 generalization PRs)

Shares with Wilson 95% CI. Golden = the 267 PRs of the random golden sample (human labels), used as a robustness check.

## 1. Sample

| Agent | Generalization PRs | Share | Issue-closing PRs (population) |
|---|---|---|---|
| Qwen Code | 281 | 32.5% | 1986 |
| Gemini CLI | 196 | 22.6% | 1864 |
| OpenCode | 111 | 12.8% | 1019 |
| OpenHands | 97 | 11.2% | 1523 |
| Goose | 72 | 8.3% | 720 |
| Codex | 55 | 6.3% | 286 |
| Kilo Code | 40 | 4.6% | 627 |
| Cline | 9 | 1.0% | 119 |
| Crush | 5 | 0.6% | 116 |

## 2. Scope evolution

| Scope | PRs | Share [95% CI] | Golden sample share |
|---|---|---|---|
| expanded | 707 | 81.6% [78.9%, 84.1%] | 78.3% |
| bidirectional | 56 | 6.5% [5.0%, 8.3%] | 8.6% |
| contracted | 35 | 4.0% [2.9%, 5.6%] | 2.6% |
| preserved | 60 | 6.9% [5.4%, 8.8%] | 7.9% |
| unknown | 8 | 0.9% [0.5%, 1.8%] | 2.6% |

Some real situations leave (contracted or bidirectional): 91 PRs, 10.5% [8.6%, 12.7%].

| Agent | n | expanded | bidirectional | contracted | preserved | unknown | leaves share [95% CI] |
|---|---|---|---|---|---|---|---|
| Qwen Code | 281 | 243 | 10 | 10 | 18 | 0 | 7.1% [4.7%, 10.7%] |
| Gemini CLI | 196 | 151 | 21 | 10 | 13 | 1 | 15.8% [11.4%, 21.6%] |
| OpenCode | 111 | 93 | 7 | 3 | 6 | 2 | 9.0% [5.0%, 15.8%] |
| OpenHands | 97 | 73 | 9 | 6 | 6 | 3 | 15.5% [9.6%, 24.0%] |
| Goose | 72 | 61 | 3 | 1 | 7 | 0 | 5.6% [2.2%, 13.4%] |
| Codex | 55 | 45 | 2 | 1 | 5 | 2 | 5.5% [1.9%, 14.8%] |
| Kilo Code | 40 | 31 | 3 | 3 | 3 | 0 | 15.0% [7.1%, 29.1%] |
| Cline | 9 | 7 | 0 | 1 | 1 | 0 | 11.1% [2.0%, 43.5%] |
| Crush | 5 | 3 | 1 | 0 | 1 | 0 | 20.0% [3.6%, 62.5%] |

## 3. Trigger location

Multi-label: a PR can have several categories, so shares do not sum to 100%.

| Category | PRs | Share [95% CI] | Golden sample share |
|---|---|---|---|
| Same function as action | 677 | 78.2% [75.3%, 80.8%] | 70.0% |
| Separate predicate helper | 356 | 41.1% [37.9%, 44.4%] | 38.6% |
| Caller invoking action implementation | 322 | 37.2% [34.0%, 40.5%] | 30.7% |
| Upstream parameter-passing code | 148 | 17.1% [14.7%, 19.7%] | 14.6% |
| Declarative rules or prompt text | 98 | 11.3% [9.4%, 13.6%] | 7.5% |
| Separate error-classification layer | 55 | 6.3% [4.9%, 8.2%] | 9.0% |

Categories per PR: 1: 330 (38.1%), 2: 341 (39.4%), 3: 141 (16.3%), 4: 49 (5.7%), 5: 5 (0.6%); mean 1.91.

Most common combinations:

| Combination | PRs | Share |
|---|---|---|
| Same function as action | 216 | 24.9% |
| Same function as action + Caller invoking action implementation | 120 | 13.9% |
| Same function as action + Separate predicate helper | 84 | 9.7% |
| Separate predicate helper | 66 | 7.6% |
| Same function as action + Caller invoking action implementation + Separate predicate helper | 58 | 6.7% |
| Same function as action + Upstream parameter-passing code | 38 | 4.4% |
| Caller invoking action implementation | 26 | 3.0% |
| Caller invoking action implementation + Separate predicate helper | 25 | 2.9% |

## 4. Trigger basis

Multi-label: a PR can have several categories, so shares do not sum to 100%.

| Category | PRs | Share [95% CI] | Golden sample share |
|---|---|---|---|
| Object structure and shape | 299 | 34.5% [31.4%, 37.8%] | 28.5% |
| Runtime entity state | 220 | 25.4% [22.6%, 28.4%] | 24.3% |
| Configured settings and flags | 198 | 22.9% [20.2%, 25.8%] | 16.5% |
| Input text syntactic patterns | 198 | 22.9% [20.2%, 25.8%] | 23.6% |
| Parse or lookup outcome | 196 | 22.6% [20.0%, 25.5%] | 18.4% |
| Errors, HTTP, network properties | 179 | 20.7% [18.1%, 23.5%] | 24.7% |
| Caller-supplied flags and options | 179 | 20.7% [18.1%, 23.5%] | 19.1% |
| Counts, sizes, durations, attempts | 135 | 15.6% [13.3%, 18.2%] | 15.0% |
| Model, provider, auth identity | 131 | 15.1% [12.9%, 17.7%] | 14.6% |
| Filesystem existence, contents, paths | 127 | 14.7% [12.5%, 17.2%] | 13.5% |
| Environment variables and platform | 105 | 12.1% [10.1%, 14.5%] | 11.6% |
| Permission, trust, approval state | 47 | 5.4% [4.1%, 7.1%] | 4.9% |

Categories per PR: 0: 16 (1.8%), 1: 260 (30.0%), 2: 247 (28.5%), 3: 200 (23.1%), 4: 86 (9.9%), 5: 32 (3.7%), 6: 20 (2.3%), 7: 4 (0.5%), 8: 1 (0.1%); mean 2.33.

Most common combinations:

| Combination | PRs | Share |
|---|---|---|
| Object structure and shape | 50 | 5.8% |
| Errors, HTTP, network properties | 46 | 5.3% |
| Model, provider, auth identity | 42 | 4.8% |
| Input text syntactic patterns | 39 | 4.5% |
| Runtime entity state | 23 | 2.7% |
| Filesystem existence, contents, paths | 19 | 2.2% |
| (none) | 16 | 1.8% |
| Model, provider, auth identity + Configured settings and flags | 16 | 1.8% |

## 5. Location × basis (associations with BH q < 0.05)

| Location | Basis | PRs with both | OR | q |
|---|---|---|---|---|
| Separate error-classification layer | Errors, HTTP, network properties | 51 | 60.87 | 1.25e-31 |
| Upstream parameter-passing code | Caller-supplied flags and options | 98 | 15.26 | 1.65e-40 |
| Separate error-classification layer | Counts, sizes, durations, attempts | 21 | 3.80 | 0.000242 |
| Declarative rules or prompt text | Permission, trust, approval state | 12 | 2.99 | 0.0215 |
| Declarative rules or prompt text | Input text syntactic patterns | 42 | 2.94 | 6.46e-05 |
| Upstream parameter-passing code | Configured settings and flags | 53 | 2.21 | 0.000959 |
| Caller invoking action implementation | Runtime entity state | 110 | 2.04 | 0.000146 |
| Separate predicate helper | Configured settings and flags | 108 | 2.03 | 0.000242 |
| Same function as action | Runtime entity state | 189 | 1.95 | 0.00822 |
| Upstream parameter-passing code | Counts, sizes, durations, attempts | 35 | 1.93 | 0.0215 |
| Same function as action | Object structure and shape | 253 | 1.84 | 0.00534 |
| Caller invoking action implementation | Caller-supplied flags and options | 84 | 1.67 | 0.0186 |
| Upstream parameter-passing code | Input text syntactic patterns | 22 | 0.55 | 0.047 |
| Declarative rules or prompt text | Runtime entity state | 10 | 0.32 | 0.00102 |
| Separate error-classification layer | Model, provider, auth identity | 2 | 0.25 | 0.047 |
| Separate error-classification layer | Filesystem existence, contents, paths | 0 | 0.05 | 0.00182 |

## 6. Which generalizations drop situations? (contracted or bidirectional vs expanded or preserved; unknown excluded)

| Field | Category | PRs with it | Leaves, with | Leaves, without | OR | p | q (BH) |
|---|---|---|---|---|---|---|---|
| basis | Configured settings and flags | 196 | 19.9% | 7.8% | 2.92 | 8.18e-06 | 0.000147 |
| location | Separate predicate helper | 351 | 14.0% | 8.3% | 1.79 | 0.00937 | 0.0843 |
| basis | Permission, trust, approval state | 47 | 21.3% | 10.0% | 2.51 | 0.0247 | 0.104 |
| basis | Caller-supplied flags and options | 176 | 15.3% | 9.4% | 1.76 | 0.0277 | 0.104 |
| location | Caller invoking action implementation | 319 | 7.5% | 12.4% | 0.58 | 0.0288 | 0.104 |
| basis | Runtime entity state | 217 | 13.4% | 9.7% | 1.45 | 0.128 | 0.383 |
| basis | Counts, sizes, durations, attempts | 134 | 14.2% | 9.9% | 1.52 | 0.168 | 0.432 |
| location | Declarative rules or prompt text | 96 | 14.6% | 10.1% | 1.55 | 0.216 | 0.485 |
| basis | Filesystem existence, contents, paths | 127 | 13.4% | 10.1% | 1.40 | 0.275 | 0.55 |
| location | Upstream parameter-passing code | 145 | 12.4% | 10.2% | 1.26 | 0.459 | 0.82 |
| basis | Model, provider, auth identity | 130 | 12.3% | 10.3% | 1.25 | 0.536 | 0.82 |
| basis | Errors, HTTP, network properties | 177 | 11.9% | 10.3% | 1.19 | 0.583 | 0.82 |
| location | Same function as action | 670 | 10.3% | 11.7% | 0.85 | 0.592 | 0.82 |
| basis | Parse or lookup outcome | 195 | 11.3% | 10.4% | 1.11 | 0.694 | 0.892 |
| basis | Object structure and shape | 296 | 10.1% | 10.8% | 0.93 | 0.816 | 0.895 |
| location | Separate error-classification layer | 53 | 11.3% | 10.6% | 1.15 | 0.818 | 0.895 |
| basis | Environment variables and platform | 104 | 9.6% | 10.7% | 0.92 | 0.865 | 0.895 |
| basis | Input text syntactic patterns | 197 | 10.2% | 10.7% | 0.95 | 0.895 | 0.895 |

Number of location categories and leaving: 1: 30/329; 2: 39/338; 3: 17/139; 4: 4/48; 5: 1/4.
Number of basis categories and leaving: 0: 0/16; 1: 14/258; 2: 29/244; 3: 21/198; 4: 16/85; 5: 7/32; 6: 3/20; 7: 0/4; 8: 1/1.

## 7. Who generalizes, when, and how big

- Same author as A: 198 of 866 (22.9%, 95% CI [20.2%, 25.8%]). B authored by a bot account: 36 (4.2%).
- Time from A's merge to B's merge: median 39 days (IQR 11–94); within 7 days: 19.4%; within 30 days: 43.6%; over 180 days: 8.4%.
- Size of B: median 298 changed lines (IQR 102–711), 6 files (IQR 3–12).

| Factor | PRs with it | Leaves, with | Leaves, without | OR | p |
|---|---|---|---|---|---|
| same author as A | 198 | 11.1% | 10.4% | 1.08 | 0.793 |
| B within 30 days of A | 374 | 12.8% | 8.9% | 1.51 | 0.0734 |
| B over the median size | 423 | 12.8% | 8.5% | 1.57 | 0.0462 |

Median lag by scope: expanded 41 days (n=707); bidirectional 30 days (n=56); contracted 24 days (n=35); preserved 37 days (n=60); unknown 56 days (n=8).

