# Which generalizations regress? Step 5 labels vs all characteristics (2026-12-29)

**Setup**
- **Denominator.** All 866 PRs; for scope tests, the 858 PRs with a known scope.
- **Tests.**
  - Two-sided Fisher exact test of each characteristic against the rest.
  - q is the Benjamini–Hochberg-corrected p within each family: scope 5 tests, categories 18, shape 4, agent 9, context 4.
  - Cochran–Armitage trend test for size quarters.
  - Cochran–Mantel–Haenszel test for scope **controlled for agent**.
- **Script and tables.** Script: `analyze_step5_characteristics.py`; full tables: `../results/step5_characteristics.md`.
- **Labels.** Two Step 5 sets, both before the user's decisions:
  - **A, verifier:** 228 PRs.
  - **B, reviewer:** 187 PRs.
- **Reference.** The history labels (Step 2, 87 PRs).

**Characteristics tested (40):**
- scope evolution (5 contrasts);
- 18 trigger location and basis categories;
- shape of the change: situations enter, 2+ trigger locations, 3+ trigger bases, more files than the median;
- agent (9);
- context: same author as A, size, lag A→B, bot author;
- size quarters.

## Group A: verifier, 228 PRs (26.3%)

**Significant after correction (q < 0.05): only the agent.**

| Characteristic | With | Without | OR | q |
|---|---|---|---|---|
| Qwen Code | 16.7% | 30.9% | 0.45 | **0.0001** |
| Gemini CLI | 37.8% | 23.0% | 2.03 | **0.0003** |
| Goose | 40.3% | 25.1% | 2.02 | **0.023** |

**Not significant:**

| Characteristic | Result |
|---|---|
| Bidirectional | 39.3% vs 25.4%, OR 1.91, p = 0.028, q = 0.14. Controlled for agent: MH OR 1.63, p = 0.12. |
| Drops some scope | OR 1.44, q = 0.33 |
| Separate predicate helper | lower (21.6% vs 29.6%), q = 0.17 |
| Any other category | q ≥ 0.52 |
| Shape, context, size | no effect (trend p = 0.41) |

## Group B: reviewer, 187 PRs (21.6%)

**Significant after correction: only the agent.**

| Characteristic | With | Without | OR | q |
|---|---|---|---|---|
| Qwen Code | 13.2% | 25.6% | 0.44 | **0.0002** |
| Gemini CLI | 30.6% | 19.0% | 1.89 | **0.003** |
| Goose | 33.3% | 20.5% | 1.95 | **0.048** |

**Borderline (q 0.05–0.06):**

| Characteristic | Result |
|---|---|
| Bidirectional | 35.7% vs 20.6%, OR 2.16, q = 0.056. Controlled for agent: MH OR 1.84, p = 0.055. |
| B authored by a bot | 5.6% vs 22.3%, OR 0.25, q = 0.051 (only 36 PRs) |

**Not significant:**

| Characteristic | Result |
|---|---|
| Drops some scope | OR 1.45, q = 0.42 |
| Runtime entity state | lower, p = 0.018, q = 0.23 |
| Input text patterns | higher, p = 0.049, q = 0.23 |
| Shape, context, size | no effect (trend p = 0.64) |

## Compared with the history labels (87 PRs)

| Characteristic | History | A (228) | B (187) |
|---|---|---|---|
| Bidirectional | OR 3.08, **q = 0.011**; agent-controlled p = 0.003 | OR 1.91, q = 0.14; agent-controlled p = 0.12 | OR 2.16, q = 0.056; agent-controlled p = 0.055 |
| Drops some scope | OR 2.16, **q = 0.04** | q = 0.33 | q = 0.42 |
| Size (lines) | **trend p < 0.0001**; above median OR 2.70, q = 0.0002 | none | none |
| More files than median | OR 2.04, **q = 0.008** | none | none |
| Agent | **none** (all q ≥ 0.79) | **Qwen Code low; Gemini CLI, Goose high** | **same** |

## Takeaways

1. **Bidirectional scope is the only PR characteristic with a consistent direction in all three label sets.** Bidirectional PRs regress about twice as often. The effect holds when controlled for agent, but under execution it is only borderline (B: p = 0.055). Contracted PRs do not share it, so "drops some scope" as a whole is not significant under execution.
2. **Under execution, the agent (repository) is the strongest factor; in the history it plays no role.** This points to a **method effect**: how easily the blind agent builds and tests each repository. It may not be a real difference in how often PRs regress. It is consistent with the time limits we saw, which mostly hit Qwen Code and Rust repositories.
3. **Size and number of files predict history regressions but not executed ones.** Either larger PRs get more follow-up and more recorded fixes in the history (a detection effect), or our roughly 10 tests per PR cover large PRs less densely.
4. **No trigger category is associated with regressions** in any label set after correction.
5. **Caveats:**
   - LLM labels from before the user's decisions (113 pairs, 50 PRs whose label can change);
   - one blind run per PR;
   - small groups (contracted 35, bot 36, Crush 5, Cline 9) have little power.
