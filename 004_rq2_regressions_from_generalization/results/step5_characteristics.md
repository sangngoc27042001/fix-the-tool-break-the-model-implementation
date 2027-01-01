# Step 5 regressions by RQ1 characteristics (all 866 PRs)

Outcome per PR: at least one counted regression. **A (verifier)** = 228 PRs; **B (reviewer)** = 187 PRs (second review, before the user's decisions). Two-sided Fisher exact test; q = BH-corrected p within each family; 'unknown' scope excluded from scope tests. History (Step 2, 87 PRs) shown for comparison.

## A. Verifier (228 PRs)

### Scope evolution

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| bidirectional | 39.3% (22/56) | 25.4% (204/802) | 1.91 | 0.0279 | 0.14 |
| drops some scope (bidirectional or contracted) | 33.0% (30/91) | 25.6% (196/767) | 1.44 | 0.132 | 0.331 |
| expanded | 25.7% (182/707) | 29.1% (44/151) | 0.84 | 0.416 | 0.693 |
| preserved | 23.3% (14/60) | 26.6% (212/798) | 0.86 | 0.651 | 0.7 |
| contracted | 22.9% (8/35) | 26.5% (218/823) | 0.86 | 0.7 | 0.7 |

### Trigger location and basis (18 categories)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Separate predicate helper | 21.6% (77/356) | 29.6% (151/510) | 0.66 | 0.00962 | 0.173 |
| Model, provider, auth identity | 19.8% (26/131) | 27.5% (202/735) | 0.66 | 0.0682 | 0.518 |
| Runtime entity state | 21.8% (48/220) | 27.9% (180/646) | 0.73 | 0.092 | 0.518 |
| Input text syntactic patterns | 30.8% (61/198) | 25.0% (167/668) | 1.34 | 0.118 | 0.518 |
| Declarative rules or prompt text | 32.7% (32/98) | 25.5% (196/768) | 1.42 | 0.144 | 0.518 |
| Filesystem existence, contents, paths | 30.7% (39/127) | 25.6% (189/739) | 1.30 | 0.231 | 0.54 |
| Parse or lookup outcome | 23.0% (45/196) | 27.3% (183/670) | 0.80 | 0.232 | 0.54 |
| Counts, sizes, durations, attempts | 30.4% (41/135) | 25.6% (187/731) | 1.28 | 0.244 | 0.54 |
| Separate error-classification layer | 32.7% (18/55) | 25.9% (210/811) | 1.41 | 0.27 | 0.54 |
| Same function as action | 27.2% (184/677) | 23.3% (44/189) | 1.22 | 0.305 | 0.549 |
| Upstream parameter-passing code | 23.0% (34/148) | 27.0% (194/718) | 0.81 | 0.356 | 0.583 |
| Permission, trust, approval state | 29.8% (14/47) | 26.1% (214/819) | 1.22 | 0.61 | 0.815 |
| Caller-supplied flags and options | 27.9% (50/179) | 25.9% (178/687) | 1.11 | 0.634 | 0.815 |
| Configured settings and flags | 27.8% (55/198) | 25.9% (173/668) | 1.10 | 0.646 | 0.815 |
| Caller invoking action implementation | 25.5% (82/322) | 26.8% (146/544) | 0.93 | 0.69 | 0.815 |
| Environment variables and platform | 27.6% (29/105) | 26.1% (199/761) | 1.09 | 0.725 | 0.815 |
| Errors, HTTP, network properties | 26.8% (48/179) | 26.2% (180/687) | 1.04 | 0.85 | 0.871 |
| Object structure and shape | 26.8% (80/299) | 26.1% (148/567) | 1.04 | 0.871 | 0.871 |

### Shape of the change

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| 2+ trigger locations | 25.4% (136/536) | 27.9% (92/330) | 0.88 | 0.428 | 0.877 |
| situations enter (expanded or bidirectional) | 26.7% (204/763) | 23.2% (22/95) | 1.19 | 0.537 | 0.877 |
| 3+ trigger bases (above median 2) | 26.8% (92/343) | 26.0% (136/523) | 1.04 | 0.813 | 0.877 |
| B touches more files than median (6.0 files) | 26.0% (101/389) | 26.6% (127/477) | 0.97 | 0.877 | 0.877 |

### Agent (each vs the other agents)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Qwen Code | 16.7% (47/281) | 30.9% (181/585) | 0.45 | 7.7e-06 | **6.93e-05** |
| Gemini CLI | 37.8% (74/196) | 23.0% (154/670) | 2.03 | 6.67e-05 | **0.0003** |
| Goose | 40.3% (29/72) | 25.1% (199/794) | 2.02 | 0.00751 | **0.0225** |
| OpenCode | 20.7% (23/111) | 27.2% (205/755) | 0.71 | 0.167 | 0.375 |
| Cline | 11.1% (1/9) | 26.5% (227/857) | 0.49 | 0.458 | 0.786 |
| OpenHands | 28.9% (28/97) | 26.0% (200/769) | 1.16 | 0.542 | 0.786 |
| Crush | 40.0% (2/5) | 26.2% (226/861) | 2.00 | 0.611 | 0.786 |
| Codex | 23.6% (13/55) | 26.5% (215/811) | 0.88 | 0.752 | 0.846 |
| Kilo Code | 27.5% (11/40) | 26.3% (217/826) | 1.09 | 0.855 | 0.855 |

### Context

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| lag A->B above median (39 days) | 28.9% (125/433) | 23.8% (103/433) | 1.30 | 0.105 | 0.239 |
| B authored by a bot | 13.9% (5/36) | 26.9% (223/830) | 0.47 | 0.12 | 0.239 |
| same author as the original fix A | 23.2% (46/198) | 27.2% (182/668) | 0.81 | 0.272 | 0.362 |
| B larger than median (297 lines) | 27.3% (118/433) | 25.4% (110/433) | 1.10 | 0.589 | 0.589 |

### Scope controlled for agent (Cochran-Mantel-Haenszel, strata = agent)

| Contrast | MH odds ratio | chi2 (cc) | p |
|---|---|---|---|
| bidirectional vs rest | 1.63 | 2.38 | 0.123 |
| drops some scope vs rest | 1.29 | 0.84 | 0.361 |

### Size quarters (lines changed)

| Quarter | PRs | With a regression | Share |
|---|---|---|---|
| Q1 | 217 | 49 | 22.6% |
| Q2 | 218 | 62 | 28.4% |
| Q3 | 216 | 60 | 27.8% |
| Q4 | 215 | 57 | 26.5% |

Cochran-Armitage trend: z = 0.83, p = 0.41. Size cut points: 102, 298, 711 lines.

## B. Reviewer (187 PRs)

### Scope evolution

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| bidirectional | 35.7% (20/56) | 20.6% (165/802) | 2.16 | 0.0112 | 0.0562 |
| drops some scope (bidirectional or contracted) | 27.5% (25/91) | 20.9% (160/767) | 1.45 | 0.177 | 0.424 |
| preserved | 15.0% (9/60) | 22.1% (176/798) | 0.65 | 0.254 | 0.424 |
| contracted | 14.3% (5/35) | 21.9% (180/823) | 0.64 | 0.401 | 0.501 |
| expanded | 21.4% (151/707) | 22.5% (34/151) | 0.93 | 0.745 | 0.745 |

### Trigger location and basis (18 categories)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Runtime entity state | 15.9% (35/220) | 23.5% (152/646) | 0.62 | 0.0177 | 0.225 |
| Separate predicate helper | 18.0% (64/356) | 24.1% (123/510) | 0.69 | 0.0357 | 0.225 |
| Input text syntactic patterns | 26.8% (53/198) | 20.1% (134/668) | 1.46 | 0.0492 | 0.225 |
| Declarative rules or prompt text | 29.6% (29/98) | 20.6% (158/768) | 1.63 | 0.05 | 0.225 |
| Filesystem existence, contents, paths | 27.6% (35/127) | 20.6% (152/739) | 1.48 | 0.0807 | 0.291 |
| Model, provider, auth identity | 16.8% (22/131) | 22.4% (165/735) | 0.71 | 0.167 | 0.501 |
| Upstream parameter-passing code | 17.6% (26/148) | 22.4% (161/718) | 0.75 | 0.227 | 0.585 |
| Counts, sizes, durations, attempts | 25.2% (34/135) | 20.9% (153/731) | 1.28 | 0.305 | 0.619 |
| Separate error-classification layer | 27.3% (15/55) | 21.2% (172/811) | 1.42 | 0.31 | 0.619 |
| Same function as action | 22.3% (151/677) | 19.0% (36/189) | 1.21 | 0.369 | 0.664 |
| Parse or lookup outcome | 19.4% (38/196) | 22.2% (149/670) | 0.85 | 0.431 | 0.705 |
| Caller invoking action implementation | 20.2% (65/322) | 22.4% (122/544) | 0.88 | 0.494 | 0.741 |
| Object structure and shape | 22.4% (67/299) | 21.2% (120/567) | 1.08 | 0.665 | 0.808 |
| Caller-supplied flags and options | 20.1% (36/179) | 22.0% (151/687) | 0.90 | 0.683 | 0.808 |
| Configured settings and flags | 22.7% (45/198) | 21.3% (142/668) | 1.10 | 0.694 | 0.808 |
| Permission, trust, approval state | 23.4% (11/47) | 21.5% (176/819) | 1.15 | 0.718 | 0.808 |
| Environment variables and platform | 20.0% (21/105) | 21.8% (166/761) | 0.91 | 0.8 | 0.847 |
| Errors, HTTP, network properties | 21.2% (38/179) | 21.7% (149/687) | 0.98 | 1 | 1 |

### Shape of the change

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| situations enter (expanded or bidirectional) | 22.4% (171/763) | 14.7% (14/95) | 1.63 | 0.111 | 0.446 |
| B touches more files than median (6.0 files) | 20.3% (79/389) | 22.6% (108/477) | 0.87 | 0.455 | 0.91 |
| 2+ trigger locations | 21.3% (114/536) | 22.1% (73/330) | 0.95 | 0.799 | 1 |
| 3+ trigger bases (above median 2) | 21.6% (74/343) | 21.6% (113/523) | 1.00 | 1 | 1 |

### Agent (each vs the other agents)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Qwen Code | 13.2% (37/281) | 25.6% (150/585) | 0.44 | 2.1e-05 | **0.000189** |
| Gemini CLI | 30.6% (60/196) | 19.0% (127/670) | 1.89 | 0.000753 | **0.00339** |
| Goose | 33.3% (24/72) | 20.5% (163/794) | 1.95 | 0.0161 | **0.0483** |
| OpenCode | 17.1% (19/111) | 22.3% (168/755) | 0.74 | 0.266 | 0.444 |
| Crush | 40.0% (2/5) | 21.5% (185/861) | 2.60 | 0.295 | 0.444 |
| OpenHands | 25.8% (25/97) | 21.1% (162/769) | 1.31 | 0.296 | 0.444 |
| Codex | 18.2% (10/55) | 21.8% (177/811) | 0.82 | 0.614 | 0.779 |
| Cline | 11.1% (1/9) | 21.7% (186/857) | 0.64 | 0.693 | 0.779 |
| Kilo Code | 22.5% (9/40) | 21.5% (178/826) | 1.10 | 0.846 | 0.846 |

### Context

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| B authored by a bot | 5.6% (2/36) | 22.3% (185/830) | 0.25 | 0.0127 | 0.0506 |
| lag A->B above median (39 days) | 23.6% (102/433) | 19.6% (85/433) | 1.26 | 0.186 | 0.373 |
| same author as the original fix A | 20.2% (40/198) | 22.0% (147/668) | 0.90 | 0.624 | 0.832 |
| B larger than median (297 lines) | 21.9% (95/433) | 21.2% (92/433) | 1.04 | 0.869 | 0.869 |

### Scope controlled for agent (Cochran-Mantel-Haenszel, strata = agent)

| Contrast | MH odds ratio | chi2 (cc) | p |
|---|---|---|---|
| bidirectional vs rest | 1.84 | 3.70 | 0.0545 |
| drops some scope vs rest | 1.28 | 0.71 | 0.398 |

### Size quarters (lines changed)

| Quarter | PRs | With a regression | Share |
|---|---|---|---|
| Q1 | 217 | 42 | 19.4% |
| Q2 | 218 | 51 | 23.4% |
| Q3 | 216 | 47 | 21.8% |
| Q4 | 215 | 47 | 21.9% |

Cochran-Armitage trend: z = 0.47, p = 0.64. Size cut points: 102, 298, 711 lines.

## Reference: history (Step 2, 87 PRs)

### Scope evolution

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| bidirectional | 23.2% (13/56) | 9.1% (73/802) | 3.08 | 0.00216 | **0.0108** |
| drops some scope (bidirectional or contracted) | 17.6% (16/91) | 9.1% (70/767) | 2.16 | 0.016 | **0.04** |
| expanded | 9.1% (64/707) | 14.6% (22/151) | 0.58 | 0.0513 | 0.0855 |
| contracted | 8.6% (3/35) | 10.1% (83/823) | 0.96 | 1 | 1 |
| preserved | 10.0% (6/60) | 10.0% (80/798) | 1.06 | 1 | 1 |

### Trigger location and basis (18 categories)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Counts, sizes, durations, attempts | 16.3% (22/135) | 8.9% (65/731) | 2.02 | 0.0123 | 0.221 |
| Configured settings and flags | 13.6% (27/198) | 9.0% (60/668) | 1.61 | 0.0602 | 0.385 |
| Upstream parameter-passing code | 14.2% (21/148) | 9.2% (66/718) | 1.65 | 0.0719 | 0.385 |
| Caller-supplied flags and options | 13.4% (24/179) | 9.2% (63/687) | 1.55 | 0.0955 | 0.385 |
| Input text syntactic patterns | 13.1% (26/198) | 9.1% (61/668) | 1.52 | 0.107 | 0.385 |
| Errors, HTTP, network properties | 12.3% (22/179) | 9.5% (65/687) | 1.36 | 0.265 | 0.728 |
| Runtime entity state | 11.8% (26/220) | 9.4% (61/646) | 1.30 | 0.302 | 0.728 |
| Separate predicate helper | 9.0% (32/356) | 10.8% (55/510) | 0.82 | 0.422 | 0.728 |
| Model, provider, auth identity | 7.6% (10/131) | 10.5% (77/735) | 0.73 | 0.429 | 0.728 |
| Permission, trust, approval state | 12.8% (6/47) | 9.9% (81/819) | 1.42 | 0.46 | 0.728 |
| Object structure and shape | 11.0% (33/299) | 9.5% (54/567) | 1.18 | 0.478 | 0.728 |
| Separate error-classification layer | 12.7% (7/55) | 9.9% (80/811) | 1.41 | 0.486 | 0.728 |
| Filesystem existence, contents, paths | 8.7% (11/127) | 10.3% (76/739) | 0.86 | 0.749 | 0.971 |
| Parse or lookup outcome | 9.2% (18/196) | 10.3% (69/670) | 0.90 | 0.787 | 0.971 |
| Caller invoking action implementation | 9.6% (31/322) | 10.3% (56/544) | 0.93 | 0.815 | 0.971 |
| Environment variables and platform | 10.5% (11/105) | 10.0% (76/761) | 1.09 | 0.863 | 0.971 |
| Declarative rules or prompt text | 10.2% (10/98) | 10.0% (77/768) | 1.06 | 1 | 1 |
| Same function as action | 10.0% (68/677) | 10.1% (19/189) | 0.98 | 1 | 1 |

### Shape of the change

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| B touches more files than median (6.0 files) | 13.6% (53/389) | 7.1% (34/477) | 2.04 | 0.00202 | **0.0081** |
| 3+ trigger bases (above median 2) | 12.8% (44/343) | 8.2% (43/523) | 1.64 | 0.037 | 0.0739 |
| 2+ trigger locations | 9.7% (52/536) | 10.6% (35/330) | 0.90 | 0.727 | 0.97 |
| situations enter (expanded or bidirectional) | 10.1% (77/763) | 9.5% (9/95) | 1.03 | 1 | 1 |

### Agent (each vs the other agents)

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| Codex | 3.6% (2/55) | 10.5% (85/811) | 0.40 | 0.159 | 0.792 |
| Gemini CLI | 12.8% (25/196) | 9.3% (62/670) | 1.45 | 0.176 | 0.792 |
| Kilo Code | 5.0% (2/40) | 10.3% (85/826) | 0.56 | 0.418 | 0.903 |
| OpenHands | 12.4% (12/97) | 9.8% (75/769) | 1.34 | 0.472 | 0.903 |
| OpenCode | 11.7% (13/111) | 9.8% (74/755) | 1.25 | 0.501 | 0.903 |
| Cline | 0.0% (0/9) | 10.2% (87/857) | 0.46 | 0.61 | 0.915 |
| Qwen Code | 9.6% (27/281) | 10.3% (60/585) | 0.94 | 0.81 | 0.942 |
| Goose | 8.3% (6/72) | 10.2% (81/794) | 0.86 | 0.837 | 0.942 |
| Crush | 0.0% (0/5) | 10.1% (87/861) | 0.80 | 1 | 1 |

### Context

| Characteristic | With | Without | OR | p | q |
|---|---|---|---|---|---|
| B larger than median (297 lines) | 14.3% (62/433) | 5.8% (25/433) | 2.70 | 3.76e-05 | **0.00015** |
| B authored by a bot | 0.0% (0/36) | 10.5% (87/830) | 0.12 | 0.0419 | 0.0837 |
| same author as the original fix A | 11.1% (22/198) | 9.7% (65/668) | 1.17 | 0.591 | 0.788 |
| lag A->B above median (39 days) | 10.2% (44/433) | 9.9% (43/433) | 1.03 | 1 | 1 |

### Scope controlled for agent (Cochran-Mantel-Haenszel, strata = agent)

| Contrast | MH odds ratio | chi2 (cc) | p |
|---|---|---|---|
| bidirectional vs rest | 2.90 | 8.54 | 0.00347 |
| drops some scope vs rest | 2.06 | 4.67 | 0.0306 |

### Size quarters (lines changed)

| Quarter | PRs | With a regression | Share |
|---|---|---|---|
| Q1 | 217 | 8 | 3.7% |
| Q2 | 218 | 17 | 7.8% |
| Q3 | 216 | 28 | 13.0% |
| Q4 | 215 | 34 | 15.8% |

Cochran-Armitage trend: z = 4.54, p = 5.5e-06. Size cut points: 102, 298, 711 lines.

