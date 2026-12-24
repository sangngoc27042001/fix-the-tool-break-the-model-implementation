# Pilot evidence report for Paper 3

2026-12-12. **This is a standalone pilot evidence report, not an appendix to the proposal.** It exists for two reasons and no others: to show that what §3 of the proposal describes really is happening, and to show that the quantities §7 of the proposal sets out to measure can be obtained from public data at an acceptable cost.

**Not one number in here is a result.** The corpus is a convenience sample, and the recall of the automatic criterion is unknown and structurally low. Under this project's rule they can serve as motivation and as feasibility evidence only; **not one of them goes into the proposal body.** The only pilot material the proposal body keeps is concrete instances, namely the full timeline of one issue and a few maintainers' own words, and it carries no aggregate number at all.

**The corresponding proposal**: `../05-proposal/PAPER3-benchmark-base-rate-zh.md` / `-en.md`.

---

## 1. What this round of evidence was meant to confirm

Three things. **One**, whether the gap shows up in the repository records: maintainers say in prose that the model is part of the implementation, yet not one of the tables, labels or status fields can express that. **Two**, how much the benchmark's inclusion rule (an issue must end in a developer-committed patch) leaves behind across the closed population of one repository, and whether that quantity can be obtained from public data at all. **Three**, how much obtaining it costs, and where it goes wrong.

Findings: the first is visible; the second can be obtained, at a cost under one day; the third exposed a structural problem. **The recall of the automatic criterion is far below that of manual review, and the reason is not how well the regular expressions are written. It is that none of GitHub's three close reasons expresses a judgement about reproduction.** That decides directly that the full study has to treat manual coding as authoritative and use the automatic instrument only as a candidate generator.

## 2. Sampling frame (it is a convenience sample, and that is said up front)

### 2.1 Corpus and instruments

| Item | Value |
|---|---|
| Repositories | 64 = 45 systems of this kind (T1 coding assistants 14 / T2 general frameworks 15 / T3 browser and computer operation 5 / T4 applications with this kind of loop 4 / T5 vertical domains 5 / T6 voice 2) + 4 controls that are not systems of this kind (`BerriAI/litellm`, `Portkey-AI/gateway`, `ollama/ollama`, `vllm-project/vllm`) + 15 traditional development tools |
| Closed-issue population | **484,341** (the sum of `issues(states:CLOSED).totalCount` across repositories) |
| Actually fetched | **124,508** (capped at 2,500 per repository, `CREATED_AT DESC`): systems of this kind 78,954 / controls 8,054 / traditional 37,500 |
| Common-window subset | closing time falling between 2025-01-01 and 2026-12-11: **65,138 / 7,738 / 16,117** |
| Instrument | `gh api graphql`, 100 per page, taking `number/title/body/createdAt/closedAt/stateReason/labels(first:10)/comments(last:3)`; a second pass takes `closedByPullRequestsReferences(first:5, includeClosedPrs:true)` |
| Scripts | `001_data_crawling/scripts/d12_issue_reproducibility/`: `fetch_issues.py`, `fetch_fixprs.py`, `fetch_templates.py`, `classify.py`, `report.py`, `final.py` |
| Data on disk | `001_data_crawling/data/d12_issue_reproducibility/`: `repos.txt`, `tiers.json`, `repo_check.tsv`, `templates.json.gz`, `template_fields.json`, `classified.jsonl.gz` (124,508 lines), `final_agg.json`. **Every table can be recomputed from `classified.jsonl.gz`** |
| Not on disk | the raw corpus with bodies and comments (about 156 MB) sits in a scratchpad and **will be cleaned up**; refetching takes about 40 minutes |
| Repository renames | `sst/opencode`→`anomalyco/opencode`, `block/goose`→`aaif-goose/goose`, `OpenInterpreter/open-interpreter`→`openinterpreter/openinterpreter`, `geekan/MetaGPT`→`FoundationAgents/MetaGPT` (64 after deduplication). The old names still return 200, so **the source recorded will be the wrong one** |

**⚠ Three ways this sampling frame is one of convenience**: the cap of 2,500 per repository in reverse creation order makes the window shorter for high-traffic repositories; the three strata are badly unbalanced in repository count and in size (45 / 4 / 15); and the median window start differs widely across the three strata (systems of this kind start more than two years later than the traditional development tools), so automated triage is not equally available in each. The main results have been recomputed inside the common window, where the direction did not change but the magnitudes did. Even so, the same calendar window is not the same project maturity. **The full study has to switch to a defined sampling frame; §7 of the proposal says how.**

## 3. The aggregate numbers observed

### 3.1 Share of each disposition mechanism (common window, 95% Wilson intervals, which are intervals on a pilot sample and not estimates for a population)

| Group | N | explicitly "cannot reproduce" | "needs more information" | closed after long inactivity |
|---|---|---|---|---|
| **systems of this kind (T1–T6)** | 65,138 | **1.81%** [1.71, 1.91] | **1.10%** [1.03, 1.19] | **16.73%** [16.44, 17.01] |
| controls that are not systems of this kind | 7,738 | 1.85% [1.57, 2.17] | 3.24% [2.87, 3.66] | 19.63% [18.76, 20.53] |
| **traditional development tools** | 16,117 | **4.00%** [3.71, 4.32] | **4.01%** [3.72, 4.32] | **8.65%** [8.23, 9.09] |

**Comparison on the whole corpus, with no window restriction**: 1.63% [1.54,1.72] against 2.76% [2.60,2.93] for "cannot reproduce"; 16.07% against 5.63% for long inactivity. **The direction is the same, and the gap is wider inside the common window.**

### 3.2 Stratified by automatic closing bot (a confounder, reported in pairs)

Criterion: the repository has ≥5 issues whose last 3 comments include a bot author and whose body contains `stale`/`inactivity`/`no activity`.

| Group | Has a bot | Repositories | N | closed after long inactivity | explicitly "cannot reproduce" |
|---|---|---|---|---|---|
| systems of this kind | no | 25 | 36,739 | **6.40%** | **2.47%** |
| systems of this kind | yes | 20 | 42,215 | **24.48%** | **0.90%** |
| traditional development tools | no | 10 | 25,000 | 2.12% | 2.10% |
| traditional development tools | yes | 5 | 12,500 | 12.67% | **4.08%** |

**Adoption rate**: systems of this kind 20/45 = 44%, traditional 5/15 = 33%, controls 2/4. **The same stratification runs in the opposite direction on traditional software.**

### 3.3 Whether reports and templates can pin the implementation down

| Group | N | wrote down an identifiable model identifier | **of those, cannot be pinned to one specific version** |
|---|---|---|---|
| systems of this kind | 65,138 | 12,276 (**18.8%**) | **92.2%** [91.7, 92.6] |
| controls that are not systems of this kind | 7,738 | 3,444 | 95.0% [94.2, 95.7] |
| traditional development tools | 16,117 | **54 (0.3%)** | 96.3% [87.5, 99.0] (**n is too small; do not interpret**) |

| Group | Repositories | no bug template | asks for a model identifier | asks for the provider | **asks for anything that pins the model down** |
|---|---|---|---|---|---|
| **systems of this kind** | **45** | 5 | **14** | 6 | **0** |
| controls that are not systems of this kind | 4 | 0 | 1 | 0 | **1 (`vllm-project/vllm`, `temperature` and `top_p`)** |
| traditional development tools | 15 | 0 | 0 | 0 | 0 |

**One self-correction**: a loosely defined regular expression once matched "snapshot/dated" in `anthropics/claude-code` and `continuedev/continue`, and **those were morphological false positives on `outdated documentation`**. After tightening it, the count on the side of systems of this kind is 0.

### 3.4 How much the inclusion rule leaves behind (common window)

The rule = `stateReason == COMPLETED` **and** at least one linked PR merged.

| Group / type | N | Meets the rule |
|---|---|---|
| **T1 coding assistants** | 29,825 | **19.1%** |
| T2 general frameworks | 21,102 | **36.9%** |
| **T3 browser and computer operation** | 2,490 | **10.6%** |
| T4 applications with this kind of loop | 7,555 | 31.6% |
| **T5 vertical domains** | 967 | **14.3%** |
| T6 voice | 3,199 | 29.6% |
| systems of this kind, total | 65,138 | 26.41% [26.07, 26.75] |
| controls that are not systems of this kind | 7,738 | 29.61% [28.60, 30.63] |
| **traditional development tools** | 16,117 | **37.78%** [37.03, 38.53] |

**The product (the number used in §5)**: the nearest neighbour's 50/201 = 24.9% is computed only after the rule "closed with a developer-committed patch" has been applied (see A·9). T1 19.1% × 24.9% ≈ **4.8%**; T3 10.6% × 24.9% ≈ 2.6%; the total 26.4% × 24.9% ≈ **6.6%**. **This product can serve as an order of magnitude and nothing more, because four restrictions hold at once.** The two factors come from different corpora (the other is a set of 18 repositories with a different type composition, not the same pile). The two factors are not independent, since an issue that has a patch is probably easier to reproduce to begin with, which makes this an optimistic upper bound rather than a point estimate. The two measurement definitions are close without being the same ("a merged PR" against "a developer-committed patch"). And the two factors are not the same kind of thing: the outcome variable behind 50/201 is whether an investigator can rebuild a failure-triggering test, which is a quantity about what one research team can do with five hundred person-hours, not a quantity about whether this issue can still be reproduced in the world, so the product multiplies a property of a population by a property of research effort. One coincidence is recorded here as well, so that nobody misuses it: in the pilot, 26.4% of the systems of this kind survive the filter, and the reproduction rate the nearest neighbour computes among those that already meet the condition is 24.9%. The two being almost equal is pure coincidence; the mechanisms differ, and neither corroborates the other.

**One external comparison from the same family**: an MCP repair benchmark reports that of 452 relevant closed issues, **220 (48.7%) can be verified as fixed**. Its criterion is looser than this table's ("can be verified as fixed" against "completed plus a merged PR"), so **the two cannot be compared directly**; but it sits above even the traditional-development-tools arm of this table, which shows how sensitive this quantity is to the criterion.

## 4. Instrument self-check

### 4.1 Manual precision check (two rounds, one coder, no kappa, no recall estimate)

| Round | Sample | Result |
|---|---|---|
| round one | 25 "cannot reproduce" hits from the corpus of systems of this kind | clear true positives 17 / clear false positives 4 / uncertain 4 (**about 68%**). Two kinds of false positive: (a) `OpenHands/OpenHands#9036`, where *"Running it via this tutorial **does not work for me**"* was matched by `works for me`, a missed negation; (b) `cline/cline#5431`, where *"...**this works for me** in WSL2+Cline+Deepseek/Claude"* is a user confirming that a workaround works, **the opposite of what `WORKSFORME` means in Bugzilla** |
| correction | — | `works for me` **was taken out of the core criterion as a whole class**, listed separately as a low-precision signal and given a negative look-ahead guard; a recall hole was filled by adding `cannot/unable to **replicate**` (exposed by `agno-agi/agno#8689`, *"closing, as unable to replicate and due to inactivity"*) |
| round two | 12 from systems of this kind + 12 traditional | **comparable precision on both arms, and zero clear false positives** (on the side of systems of this kind, 8 clear true positives / 4 uncertain; on the traditional side, 7–8 clear true positives). **Comparable precision on the two arms is the precondition for the A·4 comparison to hold** |

**Still missing**: two-annotator labelling, Cohen's kappa, and an estimate of recall.

### 4.2 A sense of scale for the recall gap (the three numbers must not be subtracted from or compared with one another)

| Measurement definition | Value |
|---|---|
| this study's automatic instrument, counted over all closed issues (systems of this kind) | **1.81%** |
| Rehman et al., manual, counted over their filtered set of 128 unresolved issues | **27/128 = 21.1%** |
| Erfani Joorabchi et al., manual plus a field query, counted over 188,319 Bugzilla/Jira reports | **17%** (4%–28% by repository) |

All three together show one thing and nothing else: **none of GitHub's close reasons (`completed` / `not_planned` / `duplicate`) expresses a judgement about reproduction, whereas Bugzilla has `WORKSFORME`, a resolution-status field that can be queried directly. That instrument does not carry over.**

### 4.3 Approaches tried that do not hold (published alongside, so the next person need not repeat them)

| Approach | Why it does not hold | What to try next |
|---|---|---|
| grep the message text of revert commits for "migration / cleanup / corruption" | the instrument is wrong: most of the 14 hits are morphological false positives (`revert "Update flake.lock"` matches on the lock file) | already replaced by the issue body and the close reason |
| building the research question on the share of "cannot reproduce" | the approach works, but **the result runs opposite to the expectation** (1.81% < 4.00%), and the reason is structural | manually code the disposition reason on a stratified sample to estimate recall; stratify by issue type |
| using `works for me` as a core criterion | in GitHub prose it mostly means "this workaround works for me", the opposite of its Bugzilla meaning, and it also misses negations | already removed as a whole class, with a negation guard added |
| automatically attributing a case to "the model or the provider changed" | only about 1% of the corpus of systems of this kind matches, and **the precision has not been validated** | take a stratified sample from the filtered-out side and manually code the four attribution classes |
| a loosely defined regular expression deciding whether a template asks for a snapshot | morphological false positives on `outdated documentation` | already tightened to dated snapshots / `temperature` / `seed` / `top_p` / an explicit request for the snapshot name |
| naively reading a 4-digit suffix as a dated snapshot | it swallows the context length (`llama3-70b-8192`) | changed to requiring the 4 digits to parse as a valid MMDD, or `20\d{6}` / an ISO date |


## 5. What this report concludes

**They can be obtained.** All four quantities (the share of each disposition mechanism, the bot stratification, whether reports and templates can pin the implementation down, and how much the inclusion rule leaves behind) can be computed from public GitHub data, at a cost under one day, and can be recomputed once the data are on disk.

**But the recall shortfall is structural, not an engineering shortfall.** GitHub has only three close reasons, completed / not_planned / duplicate, and none of them expresses a judgement about reproduction, so that judgement is visible only when somebody happens to write it into prose. No automatic instrument can therefore tell "the judgement was never made" apart from "the judgement was made but never written down". Two rounds of precision checking brought precision to a comparable level on both arms, **but comparable precision does not imply comparable recall**, and recall has still not been calibrated.

**So the one thing this report supports is this: those quantities are worth measuring properly, on a defined sampling frame, with manual coding as the authority.** It supports no conclusion whatever about how hard systems of this kind are to reproduce.

## 6. Data and scripts

Scripts: `001_data_crawling/scripts/d12_issue_reproducibility/` (`fetch_issues.py`, `fetch_fixprs.py`, `fetch_templates.py`, `classify.py`, `report.py`, `final.py`). On disk: `001_data_crawling/data/d12_issue_reproducibility/`, where `classified.jsonl.gz` (124,508 lines) can recompute every table in this report. The raw corpus with bodies and comments is about 156 MB, still in a temporary directory, and will be cleaned up; refetching takes about 40 minutes.
