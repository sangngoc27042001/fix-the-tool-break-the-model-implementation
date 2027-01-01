# Step 4: regressions by RQ1 dimensions

Outcome: generalization PR has at least one confirmed regression within 90 days (data/regressions.csv). All 866: 87 PRs; full window (614): 74. Two-sided Fisher exact test; BH correction within each family; 'unknown' scope excluded from scope tests.

## All 866 PRs (main)

### Scope evolution

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| scope = bidirectional | 23.2% (13/56) | 9.1% (73/802) | 3.08 | 0.002157 | 0.01079 |
| situations leave (bidirectional or contracted) | 17.6% (16/91) | 9.1% (70/767) | 2.16 | 0.016 | 0.04 |
| scope = expanded | 9.1% (64/707) | 14.6% (22/151) | 0.58 | 0.05127 | 0.08545 |
| scope = contracted | 8.6% (3/35) | 10.1% (83/823) | 0.96 | 1.0 | 1.0 |
| scope = preserved | 10.0% (6/60) | 10.0% (80/798) | 1.06 | 1.0 | 1.0 |

### 18 location and basis categories

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| Counts, sizes, durations, attempts | 16.3% (22/135) | 8.9% (65/731) | 2.02 | 0.01226 | 0.2208 |
| Configured settings and flags | 13.6% (27/198) | 9.0% (60/668) | 1.61 | 0.06018 | 0.3847 |
| Upstream parameter-passing code | 14.2% (21/148) | 9.2% (66/718) | 1.65 | 0.07192 | 0.3847 |
| Caller-supplied flags and options | 13.4% (24/179) | 9.2% (63/687) | 1.55 | 0.09547 | 0.3847 |
| Input text syntactic patterns | 13.1% (26/198) | 9.1% (61/668) | 1.52 | 0.1069 | 0.3847 |
| Errors, HTTP, network properties | 12.3% (22/179) | 9.5% (65/687) | 1.36 | 0.2654 | 0.7284 |
| Runtime entity state | 11.8% (26/220) | 9.4% (61/646) | 1.3 | 0.3021 | 0.7284 |
| Separate predicate helper | 9.0% (32/356) | 10.8% (55/510) | 0.82 | 0.4225 | 0.7284 |
| Model, provider, auth identity | 7.6% (10/131) | 10.5% (77/735) | 0.73 | 0.4293 | 0.7284 |
| Permission, trust, approval state | 12.8% (6/47) | 9.9% (81/819) | 1.42 | 0.4596 | 0.7284 |
| Object structure and shape | 11.0% (33/299) | 9.5% (54/567) | 1.18 | 0.4781 | 0.7284 |
| Separate error-classification layer | 12.7% (7/55) | 9.9% (80/811) | 1.41 | 0.4856 | 0.7284 |
| Filesystem existence, contents, paths | 8.7% (11/127) | 10.3% (76/739) | 0.86 | 0.7489 | 0.9705 |
| Parse or lookup outcome | 9.2% (18/196) | 10.3% (69/670) | 0.9 | 0.787 | 0.9705 |
| Caller invoking action implementation | 9.6% (31/322) | 10.3% (56/544) | 0.93 | 0.8155 | 0.9705 |
| Environment variables and platform | 10.5% (11/105) | 10.0% (76/761) | 1.09 | 0.8627 | 0.9705 |
| Same function as action | 10.0% (68/677) | 10.1% (19/189) | 0.98 | 1.0 | 1.0 |
| Declarative rules or prompt text | 10.2% (10/98) | 10.0% (77/768) | 1.06 | 1.0 | 1.0 |

### Context

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| B larger than median (297 lines) | 14.3% (62/433) | 5.8% (25/433) | 2.7 | 3.757e-05 | 0.0001503 |
| B authored by a bot | 0.0% (0/36) | 10.5% (87/830) | 0.12 | 0.04185 | 0.08371 |
| same author as the original fix | 11.1% (22/198) | 9.7% (65/668) | 1.17 | 0.5907 | 0.7875 |
| lag A->B above median (39 days) | 10.2% (44/433) | 9.9% (43/433) | 1.03 | 1.0 | 1.0 |

## 614 PRs with a full 90-day window (robustness)

### Scope evolution

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| scope = bidirectional | 26.1% (12/46) | 10.9% (61/562) | 2.95 | 0.007072 | 0.03536 |
| situations leave (bidirectional or contracted) | 21.1% (15/71) | 10.8% (58/537) | 2.25 | 0.01845 | 0.04612 |
| scope = expanded | 11.1% (55/494) | 15.8% (18/114) | 0.66 | 0.1997 | 0.3328 |
| scope = preserved | 7.0% (3/43) | 12.4% (70/565) | 0.61 | 0.4626 | 0.5782 |
| scope = contracted | 12.0% (3/25) | 12.0% (70/583) | 1.13 | 1.0 | 1.0 |

### 18 location and basis categories

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| Counts, sizes, durations, attempts | 17.8% (16/90) | 11.1% (58/524) | 1.77 | 0.07976 | 0.5411 |
| Caller-supplied flags and options | 16.9% (20/118) | 10.9% (54/496) | 1.69 | 0.08272 | 0.5411 |
| Upstream parameter-passing code | 17.3% (17/98) | 11.0% (57/516) | 1.72 | 0.09019 | 0.5411 |
| Configured settings and flags | 14.8% (22/149) | 11.2% (52/465) | 1.39 | 0.249 | 0.8093 |
| Object structure and shape | 13.7% (28/204) | 11.2% (46/410) | 1.27 | 0.3609 | 0.8093 |
| Runtime entity state | 14.2% (19/134) | 11.5% (55/480) | 1.29 | 0.3725 | 0.8093 |
| Input text syntactic patterns | 14.2% (20/141) | 11.4% (54/473) | 1.3 | 0.3785 | 0.8093 |
| Model, provider, auth identity | 9.0% (9/100) | 12.6% (65/514) | 0.71 | 0.4008 | 0.8093 |
| Errors, HTTP, network properties | 14.0% (17/121) | 11.6% (57/493) | 1.27 | 0.4388 | 0.8093 |
| Separate error-classification layer | 15.4% (6/39) | 11.8% (68/575) | 1.44 | 0.4523 | 0.8093 |
| Filesystem existence, contents, paths | 9.4% (9/96) | 12.5% (65/518) | 0.75 | 0.4946 | 0.8093 |
| Parse or lookup outcome | 13.3% (16/120) | 11.7% (58/494) | 1.18 | 0.6399 | 0.8978 |
| Separate predicate helper | 11.3% (27/238) | 12.5% (47/376) | 0.9 | 0.7043 | 0.8978 |
| Permission, trust, approval state | 13.5% (5/37) | 12.0% (69/577) | 1.24 | 0.7935 | 0.8978 |
| Declarative rules or prompt text | 12.7% (8/63) | 12.0% (66/551) | 1.12 | 0.8388 | 0.8978 |
| Environment variables and platform | 12.5% (10/80) | 12.0% (64/534) | 1.09 | 0.8549 | 0.8978 |
| Same function as action | 12.0% (58/485) | 12.4% (16/129) | 0.94 | 0.8796 | 0.8978 |
| Caller invoking action implementation | 12.3% (27/220) | 11.9% (47/394) | 1.04 | 0.8978 | 0.8978 |

### Context

| Feature | With: regression / PRs | Without | OR | p | q (BH) |
|---|---|---|---|---|---|
| B larger than median (297 lines) | 18.5% (50/271) | 7.0% (24/343) | 2.97 | 1.779e-05 | 7.115e-05 |
| B authored by a bot | 0.0% (0/16) | 12.4% (74/598) | 0.21 | 0.2396 | 0.4792 |
| same author as the original fix | 13.5% (18/133) | 11.6% (56/481) | 1.21 | 0.5491 | 0.7321 |
| lag A->B above median (39 days) | 11.9% (38/319) | 12.2% (36/295) | 0.97 | 1.0 | 1.0 |

## Size gradient (all 866 PRs, quarters of lines changed)

| Lines changed | PRs | With a regression | Share |
|---|---|---|---|
| Up to 102 | 217 | 8 | 3.7% |
| 103–298 | 218 | 17 | 7.8% |
| 299–711 | 216 | 28 | 13.0% |
| 712 or more | 215 | 34 | 15.8% |

Cochran-Armitage trend test: z = 4.54, p = 5.5e-06.

