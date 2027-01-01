# RQ2. What regressions are introduced by patch generalization, and why? Plan

Status: plan only (2026-12-25). Nothing has been run yet.

## Scope and definitions

- **Unit.** One generalization event (A, B): B is one of the 866 generalization PRs from `../002_generalization_candidates` (Steps 1–3), and A is the earlier fix it generalizes. RQ1 results are in `../003_rq1_how_developers_generalize_patches/`.
- **Regression (main outcome).** Behaviour that worked before B's merge (G−) is broken after it (G+). This follows Yin et al.'s notion of a fix that breaks something which previously worked [1]. **Justification:** the user chose Yin et al.'s definition as the main line (decision of 2026-12-25), and the proposal's RQ2 framing is a pass on G− followed by a fail on G+ (proposal §5.2.1 [P]).
- **Incomplete generalization (counted, not reported).** A later change extends B's repair to more situations that B missed, and nothing that worked before is broken. It gets its own label so it is never counted as a regression, but it is not reported in the results (user decision, 2026-12-25).
- **Correction C.** A later merged change that reverts or fixes behaviour B broke.
- **Version pairs.** G− and G+ are the commits immediately before and after B's merge; C− and C+ the same around C. G− versus G+ is the main comparison, because comparing against A's version would mix in the changes made in between (proposal §5.1 [P]).

## Denominator decision (user, 2026-12-26)

- **Denominator:** all 866 generalization PRs.
- **Window:** each PR is followed for up to 90 days after its merge.
- **Newer PRs included:** the 252 PRs merged less than 90 days before the cutoff are included with their shorter observation period.
- **Threat to validity:** this shorter period goes in the threats section. Their regressions are a lower bound.
- **Main rate and sensitivity:** the rate over the 614 PRs with a full window is kept as a sensitivity result.
- **Pairs not classified:** corrections that came more than 90 days after the merge.

## Step 1. Collect candidate corrections for every B (automatic, high recall)

For each of the 866 B's, collect later changes C that may correct B, from four signals:

| Signal | How it is found | Justification |
|---|---|---|
| (a) Revert of B | `git_reverts.jsonl` (already crawled) and new `git log` scans for "revert" plus B's number or merge SHA | Reverts are the most direct signal that a change was withdrawn; open-source reverts happen within a median of 1–12 days [2]. Only 4 of the 866 B's are reverted in the existing crawl, so reverts alone are too few. |
| (b) Cross-references to B | GitHub timeline (GraphQL via `gh`, read-only): PRs and issues that mention or link to B | Developers often name the PR that caused a problem; this is the "historical report" level of evidence in the proposal (§5.2.2 [P]). |
| (c) Forward line tracing | Later PRs that modify or delete lines B added (`git log -L` / blame on B's added lines) and that are fixes (they close a bug issue or have "fix" in the title) | This is the reverse direction of the SZZ approach, which links a fix to the earlier change that touched the same lines [3]. It finds corrections that never mention B. |
| (d) Issues after B | Issues opened after B's merge that mention B's number, merge SHA, or the files and functions B changed | Covers failures reported by users before any correction is merged. |

**Follow-up window: 90 days after B's merge.** Justification:
- Cabral et al. [4] measured the time until a change is found to be defect-inducing in 10 open-source projects. Median delays were 15–416.5 days and "less than or close to 90 days … in 8 out of 10 projects". They concluded that 90 days captures about half or more of the defect-inducing changes, and that "a waiting period of 90 days can be argued to offer a good trade-off" (also citing McIntosh and Kamei's 90-day recommendation).
- Sensitivity checks at **30 days** and **180 days**:
  - 30 days covers revert-style corrections (open-source median 1–12 days [2]).
  - 180 days is the second reference line in Cabral et al.'s Fig. 2 [4].
- **Fairness rule.** A B counts in the prevalence denominator only if its whole window ended before the data cutoff. Otherwise recent B's would look safer only because they had less time. At the 2026-12-10 crawl date, 614 of 866 B's qualify at 90 days (782 at 30, 427 at 180). B's outside the denominator are still searched; their confirmed regressions enter the mechanism coding (Steps 3 and 5) but not the rate.
- Threat to state: Cabral et al.'s projects are older Java and OpenStack systems; the agent repositories move faster (median A→B lag 39 days), so 90 days is likely conservative here. This is a judgement, not a measured fact.

### Step 1 as run (2026-12-25)

- Scripts: `01_fetch_timelines.py` (GitHub GraphQL, read-only), `02_trace_lines.py` (bare clones), `03_collect_candidates.py` (merge). Counts: `results/step1_counts.md`; pairs: `data/candidates.csv`.
- **Data cutoff = crawl cutoff 2026-12-09**, as in `001`, so RQ1 and RQ2 share one snapshot. GitHub events after it are dropped.
- **Signal (d) differs from the plan.** It is implemented as "an issue B closed is reopened after B's merge". Issues that mention B are already covered by (b), because GitHub records a cross-reference whenever an issue mentions `#B`. Matching issues on B's file or function names was dropped as too noisy.
- **Fix filter for (c):** the title matches fix/bug/regress/revert/broke/restore/crash/hotfix/incorrect/wrong, or the PR closes an issue.
- **Release and changelog PRs are dropped by title** for every signal, because they list every merged PR.
- **Sanity check:** the known corrections are found. Qwen #7039 → #9196 (signals b and c); Gemini #28509 → #28607 (b and c).

**Output:** `data/candidates.csv`, one row per (B, C, signal), with dates, titles, linked issues and the overlapping files and lines.

## Step 2. Classify each candidate (LLM with a human in the loop)

Each (B, C) pair gets one label:

| Label | Meaning |
|---|---|
| `regression` | C repairs behaviour that worked on G− and is broken on G+ because of B |
| `incomplete_generalization` | C extends B's repair to situations B missed; nothing that worked is broken (counted, not reported) |
| `other_defect_in_B` | C fixes a defect in B's code that is not a previously working behaviour broken by B, e.g. a bug in a newly added path that never worked |
| `unrelated` | C does not concern B's change |

Procedure (same as Steps 1 and 3 of `002`, so that labels are comparable):
1. **Golden set.** About 100–150 candidates labelled by us, stratified by signal (a–d), so each signal's precision can be measured.
2. **Model choice.** Run 2–3 candidate LLMs on the golden set. Choose by Cohen's κ against the golden labels, and by cost. Report κ together with what it is compared against.
3. **Full run.** 3 runs, averaged. Uncertain items (confidence below the threshold for the selected target κ, as in Step 3 of `002`) go to human review, with decisions recorded in a codebook.

Inputs: B's and C's diff, titles and bodies, linked issues, and the lines where they overlap.

**Justification:**
- SZZ-style links are known to be noisy: a later change touching the same lines is not always a correction [3]. A human-checked classification is therefore needed before anything is counted.
- The κ-based model choice and the HITL thresholds reuse the procedure the RQ1 labels were built with.

**Step 2 as decided (2026-12-25, after the 10-pair pilot):**
- The classifier is an opencode sub-agent on the local model (Qwen4-35B-A3B on NAISS Arrhenius vLLM), with read-only git access to the clones (`02_classify/`).
- **No golden set and no κ.** The user judged the pilot agent good and high-recall. Each answer carries a detailed `reason` and a `need_review_again` flag; flagged pairs are reviewed by us later.
- **Codebook rules added:**
  - Unexplained reverts are counted as regressions when the agent can name, from the code, the behaviour B broke; all of them are flagged for review.
  - An input handled without hanging, crashing or erroring before B (even by rejection or fallback) that B's new code can make hang, crash or error is a regression (pilot case: Gemini #21487 → #21750).
- **Tests or docs only:** a C that changes only tests or docs is `unrelated`.

**Step 2 as run (2026-12-25):**
- **Run:** 965 pairs (90-day window); 24 agents in parallel after warm-up; first pass 2 h 8 min; 15 pairs timed out at 20 min and were retried with a 30-minute limit. All 965 answered.
- **Format repairs:** 1 answer with a trailing comma was re-parsed from the saved final text (`reparse.py`). 4 answers with a malformed `p` or a short reason were auto-flagged (`collect.py`).
- **Second review (Sonnet sub-agents, 2026-12-25).** User decision: flagged pairs are checked by Sonnet sub-agents instead of by hand.
  - **Scope:** 79 pairs: the 57 flagged `regression` pairs, plus 22 flagged others with p_regression ≥ 0.2. The other flagged pairs cannot change the regression count much.
  - **Batches:** 8 batches of about 10 pairs (`02_classify/review_sonnet/`).
  - **Rubber-stamp fix:** a first round only re-read the Qwen4 reasons (55 s for 10 pairs, 10/10 agreement). It was discarded and kept as `review_sonnet_v1_shallow.json`. The rerun required reading the full input and running at least one git check per pair, logged in `checks_run`.
  - **Outcome:** the reviewer agreed on 62 of 79. Changes: 10 regression → other_defect_in_B, 1 regression → unrelated, 4 others → regression, 2 incomplete → unrelated. 20 pairs are marked `still_unsure` for a human.
  - **Final labels:** `final_label` and `final_source` in `data/step2_pairs.csv`.
- **Third review (Opus sub-agents, high effort, 2026-12-26).** 21 pairs: the 20 Sonnet left `still_unsure`, plus Gemini #21487.
  - **Batches:** 3 batches of 7 (`02_classify/review_opus/`); each writes `review_opus.json` with `decisive_point` and `checks_run`.
  - **Agreement:** Opus agreed with both earlier reviewers on 7, with Sonnet only on 6, with Qwen4 only on 4, and with neither on 4. It marked 3 as needing a human.
  - **The user decided those 3** (`02_classify/human_decisions.csv`):
    - a build-size budget exceeded → `unrelated`;
    - a lost prompt-cache property → `regression`, tagged `non_functional`;
    - the reopened issue at the opencode #1704 revert → `regression`.
  - **Gemini #21487:** kept as `other_defect_in_B`, as both Sonnet and Opus decided (the hang is unreachable, rule 7).
  - **Codebook rule 8 added:** a lost performance or cost property counts as a regression and is marked non-functional; a CI or build policy check firing alone is `unrelated`.
  - **Label precedence:** human > Opus > Sonnet > Qwen4 (`final_source`).
- **Precision check (2026-12-26).** User priority: every pair that goes on to Step 3 must be a regression.
  - **The 43 regressions only Qwen4 had judged** went to strict Sonnet review (5 parallel sub-agents). Sonnet confirmed 41; the other 2 went to Opus.
  - **The 18 regressions resting on a Sonnet confidence below 0.65** went to Opus (high effort), which confirmed 17.
  - **Pending decisions do not count:** a pair still awaiting a human decision does not count as a regression.
  - **The user decided the last 2** (Q4 → `other_defect_in_B`, Q5 → `regression`; see `human_decisions.csv`).
  - **Result:** every final regression pair is supported by at least two of the three models or decided by the user.
- **Newer PRs (2026-12-26).** The 538 pairs of the 252 PRs observed for less than 90 days (`02_classify/young/`) went through the same chain:
  - Qwen4 agents, 24 in parallel; all 538 answered.
  - Sonnet review of all 26 regressions and 6 uncertain pairs.
  - Opus for 8 pairs (unsure, or regressions confirmed with low confidence).
  - Result: 19 regression pairs in 13 of the 252 PRs.
  - **Overall: 112 regression pairs in 87 of 866 PRs (10.0%)**; sensitivity over the 614 PRs with a full window: 74 (12.1%).
- **Results:** `data/step2_pairs.csv` (per pair, with reasons), `data/regressions.csv` (per B), `results/step2_counts.md`.

**Output:** `data/regressions.csv` with one row per B: has a regression (yes/no) and the list of C's.

**RQ2a result:** the share of eligible B's with at least one confirmed regression (Wilson 95% CI [5]), at 90 days, with the 30-day and 180-day values in a sensitivity table.

## Step 3. Code why: mechanism and scope position of each regression

Each confirmed regression gets two fields:

| Field | Values | Justification |
|---|---|---|
| **Mechanism** | Start from the proposal's four: incorrect trigger, missing companion step, wrong handling after the repair, invalid environment assumption (§5.2.3 [P]). Then open coding adds, merges or revises categories. | The proposal lists these as initial categories only. Building the final categories bottom-up from the data matches how the RQ1 location and basis categories were mined (TnT-LLM [6] plus human review). |
| **Scope position of the broken situation** | It newly entered the trigger set (over-triggering); it left the set (lost protection); or it is in both sets (the action itself changed). | These are the trigger groups of RQ4 (§6.1 [P]). They link each regression to RQ1's scope evolution and set up the test-selection study. |

The categories are coded by an LLM and reviewed by us, with a codebook, as in Step 3 of `002`.

**Output:** `data/mechanisms.csv`. **RQ2b result:** the mechanism distribution. **RQ2c result:** where the broken situations sit (entering, leaving or both).

## Step 4. Relate regressions to the RQ1 dimensions

For each eligible B, compare the regression rate between PRs with and without each feature:
- scope evolution: situations leave (bidirectional or contracted) versus not; unknown excluded;
- each of the 18 location and basis categories;
- context: same author as A or not, size of B, A→B lag.

Two-sided Fisher's exact test, with Benjamini–Hochberg correction within each family [7], exactly as in RQ1 Finding 1d.

**Justification:**
- Finding 1d showed that triggers reading configured settings let situations leave more often (19.9% vs 7.8%, OR 2.9, q = 0.0001). A situation leaving means behaviour that used to be repaired no longer is, which is the preservation risk the proposal describes (§4.3 [P]).
- Step 4 tests whether that code-level signal goes with *observed* regressions. Leaving is read from the code and can be intended, so 1d alone is a hypothesis, not evidence.
- The two motivating cases in our set (Qwen #7039, Gemini #28509) are *expanded*. So the test covers all scope classes and does not look only at PRs where situations leave.

**Output:** `results/t*_regression_by_*.csv`. **RQ2d result.**

**Step 4 as run (2026-12-26):** `04_analysis.py` → `results/step4_tables.md` and `results/t4_regression_by_*.csv`.
- **Families:** scope (5 tests), 18 categories, context (4 tests). Each is run on all 866 PRs and, as a robustness check, on the 614 with a full window.
- **Scope:** situations leaving → 17.6% vs 9.1% (OR 2.16, q = 0.04); bidirectional 23.2% vs 9.1% (q = 0.01). Both hold on the 614.
- **Size:** B larger than the median (297 lines) → 14.3% vs 5.8% (OR 2.7, q = 0.0002). It holds on the 614, and among regressions found without line tracing (26 of 31 are in large PRs), so it is not only a tracing artefact.
- **Categories:** none is significant after BH. Configured settings (Finding 1d) gives 13.6% vs 9.0% (p = 0.06).

## Step 5. Reproduce a sample to check the cause

Sample about 15–20 confirmed regressions, stratified by mechanism and scope position, including Qwen #7039 and Gemini #28509.

For each case:
1. **Build G−, G+, C− and C+** (repository checkout plus dependency install at each commit).
2. **Merge-level check.** Run the test C added (or a test written from C's issue) on G−, G+ and C+. Expected: pass, fail, pass. Justification: using the tests of the fixing commit as the oracle, failing on the faulty version and passing on the fixed one, is the standard way reproducible bug datasets confirm a real fault (Defects4J [8]).
3. **Mechanism check.** Revert only B's generalized hunks on G+ (or apply only them to G−) and rerun. Justification: this holds every other change in the merge constant, which is the proposal's "mechanism attribution" requirement (§5.2.2 [P]); isolating the failure-inducing part of a change set follows the delta-debugging idea [9].
4. **Correction check.** Check that C+ restores the behaviour and still keeps A's original repair goal (§5.2.2 [P]).
5. **Grade.** Each case gets the strongest evidence level reached: historical report, merge-level, mechanism, or correction verified (proposal §5.2.2 and §9.2 [P]).

Record the setup and run time per case. If Step 5 proves too large, it moves to RQ3 (user decision, 2026-12-25).

**Output:** `reproduction/<case>/` (scripts, logs) and `data/reproduction.csv`.

## Planned layout

```
004_rq2_regressions_from_generalization/
  plan.md                    this file
  01_collect_candidates.py   Step 1 (gh, git; read-only, no LLM cost)
  02_classify/               Step 2 prompts, golden set, runs, review
  03_mechanisms/             Step 3 coding and codebook
  04_analysis.py             Step 4 tables and statistics
  reproduction/              Step 5 cases
  data/  results/  figures/
  README.md                  run order, inputs, outputs (written after the steps run)
  RQ2_results.md             paper-style result subsection (2a–2d)
```

## Threats noted at planning time

- **Recall of the 866.** Only 2 of the proposal's 7 motivating cases are among the 866 B's; the others failed the Step 1 filters (for example, not issue-closing, or no earlier fix A found).
- **Unreported regressions.** Regressions nobody reported or corrected within the window are missed, so the rate is a lower bound.
- **Window.** The 90-day choice is borrowed from a different kind of project (see Step 1).
- **Noisy links.** SZZ-style linking is noisy [3]; Step 2's human review limits this but measures it only on the golden set.

## References

- [P] Internal proposal: `spec/05-proposal/Patch_Generalization_Research_Analysis_EN.md` (wei branch), §4.3, §5.1, §5.2, §6.1, §9.2.
- [1] Z. Yin, D. Yuan, Y. Zhou, S. Pasupathy, L. Bairavasundaram. How do fixes become bugs? ESEC/FSE 2011, pp. 26–36. DOI 10.1145/2025113.2025121.
- [2] J. Shimagaki, Y. Kamei, S. McIntosh, D. Pursehouse, N. Ubayashi. Why are commits being reverted? A comparative study of industrial and open source projects. ICSME 2016. DOI 10.1109/ICSME.2016.83. (Table II: open-source medians 1–12 days.)
- [3] J. Śliwerski, T. Zimmermann, A. Zeller. When do changes induce fixes? MSR 2005.
- [4] G. G. Cabral, L. L. Minku, E. Shihab, S. Mujahid. Class imbalance evolution and verification latency in just-in-time software defect prediction. ICSE 2019, pp. 666–676. DOI 10.1109/ICSE.2019.00076. (§IV-A and Fig. 2: 90-day waiting time.)
- [5] E. B. Wilson. Probable inference, the law of succession, and statistical inference. JASA 22(158), 1927.
- [6] M. Wan et al. TnT-LLM: Text mining at scale with large language models. KDD 2024.
- [7] Y. Benjamini, Y. Hochberg. Controlling the false discovery rate. J. R. Stat. Soc. B 57(1), 1995.
- [8] R. Just, D. Jalali, M. D. Ernst. Defects4J: A database of existing faults to enable controlled testing studies for Java programs. ISSTA 2014.
- [9] A. Zeller. Yesterday, my program worked. Today, it does not. Why? ESEC/FSE 1999.

Verified against the full text: [2] and [4] (figures quoted above). [1]: definition and bibliographic data from the abstract and DBLP. [3], [5]–[9]: standard references cited for the method only; check page numbers before the paper.
