# RQ1. How do developers generalize existing patches?

Analysis of the 866 generalization PRs from `../002_generalization_candidates` (Steps 1–3). The written result is **`RQ1_results.md`**.

## Run

```
python3 01_fetch_pr_metadata.py   # GitHub (gh, read-only): author, merge time, size of every B and its A
python3 02_analysis.py            # dataset, tables and statistics
python3 03_figures.py             # figures (PNG and PDF)
```

Python 3 with numpy and matplotlib. `01` is resumable and only needs to run once.

## Inputs

| Input | Content |
|---|---|
| `../002_generalization_candidates/runs/2026-12-23_step3_deepseek/step3_final_labels.csv` | 866 PRs: scope and 18 yes/no location and basis categories |
| `../spec/proposal/idea4/taxonomy/` | the 6 location and 12 basis categories |
| `../001_data_crawling/data/population_prs.csv` | issue-closing PRs per agent (sample table) |

## Outputs

| File | Content |
|---|---|
| `data/pr_metadata.csv` | 1,489 PRs (B's and A's): author, author type, created and merged time, lines and files changed |
| `data/rq1_events.csv` | one row per generalization PR: labels, agent, same author, lag A→B, size of B |
| `results/tables.md` | all tables in one file |
| `results/t1_sample_by_agent.csv` | PRs per agent |
| `results/t2_scope.csv`, `t3_scope_by_agent.csv` | scope evolution, overall and per agent |
| `results/t4_location*.csv`, `t5_basis*.csv` | prevalence, combinations and co-occurrence of each category |
| `results/t6_location_x_basis.csv` | location × basis associations |
| `results/t7_leaving_by_category.csv`, `t8_leaving_by_context.csv` | which categories and contexts go with dropping situations |
| `figures/fig1_scope` … `fig6_lag` | figures; `fig1` is used in `RQ1_results.md` (`fig4` belonged to Finding 1d, now commented out) |

## Methods

- Shares with Wilson 95% confidence intervals; denominators are always the 866 PRs (multi-label shares do not sum to 100%).
- Associations: two-sided Fisher's exact test, Benjamini–Hochberg correction within each family (18 category tests, 72 location × basis tests); the context tests in `t8` are uncorrected.
- "Drops situations" = scope `contracted` or `bidirectional` (codebook R2, S1/K2); `unknown` is excluded from those tests.

## Caveats (for the threats section)

- The 267 golden PRs were labelled before review rules R1–R26; the 599 others follow DeepSeek plus human review under them. Some category shares differ between the golden sample and the full set (same function 70.0% vs 78.2%, configured settings 16.5% vs 22.9%, declarative 7.5% vs 11.3%); scope shares agree closely.
- "Drops situations" is read from the code, not a verified regression (that is RQ2).
- Lag is between merge times; same author compares GitHub logins.
