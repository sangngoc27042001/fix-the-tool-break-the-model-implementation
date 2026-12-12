# Occupancy verdicts from four catch-up readings in full (three missed in retrieval + one uncleared backlog item)

> ⚠️ **Title scope (fixed 2026-12-12)**: the original title said "four **missed** works", which contradicts this file's own §0 — §0 states explicitly that `2611.39113` was **not** missed in retrieval (it was already on the blocking-item list; the failure type is an **uncleared backlog**), and lays down the rule that **the two must not be recorded as the same error**. The title now says "catch-up readings". **Whenever this file is cited, "missed in retrieval" refers only to `2609.20804` / `2608.08239` / `2607.28871`.**

2026-12-12. **The three that were missed in retrieval** (`2609.20804` / `2608.08239` / `2607.28871`) appear **0 times across every document in this project**; they were only added after an outside draft pointed them out. `2611.39113` is **not** 0 times — it had already appeared in `AHRQ-合并表` table 5 priority 3 and at the end of table 2 (see §0). This file gives, for each paper, the four constructs, the AHRQ verdict, the verbatim sentences it occupies, where it draws its own boundary / its self-declared limitations, and the motivation material it supplies.

**Reading level**: ✅ **all four read in full (by me)**. Retrieval: `https://arxiv.org/html/<id>v1` + a self-written HTML→text extraction (`2608.08239` additionally via the official PDF + `pdftotext -layout` to recover one paragraph truncated by MathML). Each landed in its own separate directory under the scratchpad, read-only, **no code from any of them was executed and no dependency was installed**:

| arXiv | Version / date / category | Word count (after extraction) |
|---|---|---|
| `2607.28871` | v1, 2026-07-30, **cs.SE** | 10,062 |
| `2611.39113` | v1, 2026-11-28, **cs.SE** | 30,808 |
| `2608.08239` | v1, 2026-08-08, **cs.LG** | 5,127 (+ PDF cross-read) |
| `2609.20804` | v1, 2026-09-17, **cs.AI** | 20,970 |

⛔ `2610.04921` (HarnessTester) is **out of scope for this file**; the coordinator reads it personally. This file did not retrieve, read, or cite it.

---

## 0. How these four were missed

This project completed six follow-up readings and five AHRQ rewrites today, and **still only saw these four in an outside draft**. The failure type is **insufficient search recall**, which is a different error from the "zero-hit argument" (Table 3 rule 4 already established this distinction). But taken apart honestly, the four show **four different ways of being missed, and one of them does not count as missed at all**:

| Paper | How it was missed | Diagnosis |
|---|---|---|
| `2609.20804` | 🔴 **The most serious**: the title verbatim is *"An Empirical Study of **Harness Design** for Coding Agents"*, while this project's whole repository is called `fix-the-tool-break-the-model` and D7's object of study is the harness | **Never ran a title-level exhaustive arXiv sweep on the word `harness` itself.** Only concept searches by research question (guards / policy / coverage / incomplete fixes), never a sweep by **object name** |
| `2608.08239` | **Cross-category + the evidence sits in a secondary subsection**: the category is **cs.LG**, the title is about LLM router / model switching — this project never treated routing as an adjacent field; and the one piece of evidence this project needs (temperature-0 determinism depends on serving configuration) is a **noise-floor audit** in its §4.4, not in the title and not among the top three items in its own contribution ordering | Concept search over titles/abstracts is inherently useless for "one audit subsection inside someone else's paper" |
| `2607.28871` | **Self-coined terminology**: its outcome variables are all newly coined words — `evidence role`, `bug-discriminating`, `evidence-inadequate closure`, `BSG-VA`. Searching with this project's words (assertion scope / quantifier range / regression guarding / the test that ships with the fix) could not possibly hit it | Concept search depends on terminology alignment; it fails when the other side coins its own terms |
| `2611.39113` | ⚠️ **Not a recall failure**: it was **already on priority 3 of Table 5 "blocking items before writing" in this project's `AHRQ-合并表`**, and the end of §Table 2 of that merged table already states verbatim that "`2611.39113` **has still not had its body read; its conclusions must not be cited**" | The failure type is **an uncleared backlog**, not insufficient recall. **The two must not be recorded as the same thing** |

### One actionable search improvement

> **Upgrade "concept search" into a three-dimensional listing-level exhaustive title sweep over "object name × category × month", and produce a reportable coverage ledger.**
>
> Concretely:
> 1. Fix a list of **object names** (not research-question names): `harness`, `coding agent` / `agent scaffold`, `tool loop` / `tool-use loop`, `replay` / `trajectory replay`, `determinism` / `nondeterminism`, `model switching` / `router`, `MCP server`.
> 2. Fix four categories: **cs.SE + cs.CR + cs.AI + cs.LG** (two of these four papers are not in cs.SE; that is the reason).
> 3. Each month, run one exhaustive title+abstract screen through the arXiv API: `http://export.arxiv.org/api/query?search_query=cat:cs.AI+AND+abs:harness&start=0&max_results=200`, paging until empty, **screening titles only without reading bodies**; hits go into the backlog.
> 4. **Write "which categories and which months were swept" into a coverage ledger**, and report it in the proposal.
>
> Why this is worth doing: it fixes two things at once. (a) It works against the first three ways of being missed — `2609.20804` would be hit by `harness`, `2608.08239` by cs.LG × `replay`/`determinism`, `2607.28871` by the monthly exhaustive sweep of cs.SE × `coding agent` (self-coined terms cannot block an exhaustive title sweep). (b) It produces a **reportable lower bound on recall**: "we swept titles across cs.SE/cs.CR/cs.AI/cs.LG from 2026-01 to 2026-12" — which is exactly what this project's Table 3 rule 2 requires (*any quantity whose numerator is "we searched and did not find" may only be reported as a lower bound or an interval, and must carry channel/instrument qualifiers*). Concept search can give no such qualifier, so its zero hits will forever be only corroborating evidence; whereas zero hits from a title-level exhaustive sweep carry a channel and a window, and can go into the body text.
>
> **One hard gate on the side**: the blocking-item list in Table 5 must go through a blocking check before each round of writing. `2611.39113` proves this time that "known but unread" gets summarized together with "missed in search" as if they were the same error, while the remedies for the two are completely different.

---

# I · `2607.28871` — Xu & Wu, *Validation Evidence in LLM Repair Agents: How Much of What Passes Actually Tests the Bug?*

Xiaonan Xu (Georgia Tech) & Wenjing Wu (CU Boulder). arXiv `2607.28871v1` [cs.SE] 2026-07-30. Data on Zenodo (DOI 10.5281/zenodo.21642576), **code not publicly released** (*"available from the corresponding author on reasonable request"*).

## 1.1 The four constructs

| | |
|---|---|
| **① Unit of analysis** | **One validation event** — a validation command the agent **chose to execute itself** within the trajectory, together with the working-tree snapshot at the moment it executed. Key restriction: **only events after the agent's first production edit are collected** (*"every shell command the agent issues after its first production edit is intercepted and classified"*). Four classes: project test run / scripted explicit oracle / observational probe / non-validation (the last is recorded but excluded). Second-level unit = **one rollout** (EIC and bug-discriminating evidence are two rollout-level constructs); third level = **one task** (the confirmatory estimand is a task-level paired difference). |
| **② Outcome variable** | **Evidence roles**, which the paper itself declares mutually exclusive and exhaustive (§3.4 *"The taxonomy is exhaustive, mutually exclusive..."*, see §1.2 question 4), and **declares to number seven**, determined by **two axes** together: the captured outcome + the B/S/G three-state replay results.<br>🔴 **How the seven relate to the "four cells" in ③ — what this record has pinned down and what it has not (added 2026-12-12)**:<br>· **Pinned down**: those four cells are the four roles of **positive comparable events**, defined by the pass/fail of (B, G) (see ③); `NOT_COMPARABLE` is a fifth, outside the four cells. The four cells are a **proper subset** of the seven, so "seven roles" and "four cells" are **not in contradiction** — listing the two counts side by side without stating the relation was a defect of this record, not of the paper.<br>· **This record transcribed only 5 role names**: `GOLD_ALIGNED_BUG_DISCRIMINATING`, `CANDIDATE_SPECIFIC`, `REGRESSION_ONLY`, `MISLEADING`, `NOT_COMPARABLE`.<br>· **Where the remaining two must sit can be derived from the denominators in ④**: 3,730 − 2,548 (positive comparable) − 370 (`NOT_COMPARABLE`) = **812** retained events that are neither positive comparable nor NOT_COMPARABLE, i.e. **comparable events whose captured outcome was negative** — the remaining two roles must sit on those 812. **"Two" is subtracted out of 7 − 4 − 1; it was not read from the paper.**<br>· ⚠️ **To verify: what is the complete list of the seven roles in §3.4 of the paper? What are the comparable negative-outcome events named?** No re-check was possible this round (the full-text copy used for evidence lived in a scratchpad session directory and no longer exists). **Until it is re-checked, every place that cites the count "seven" must point back to this cell.**<br>Rollout level: `bug-discriminating evidence` (contains at least one event that would fail on B), **`EIC` (evidence-inadequate closure)** = a patch was submitted + at least one positive comparable event + no bug-discriminating event at all. The confirmatory primary outcome variable = **the task-level paired difference in EIC between BCF and Static Reminder**. |
| **③ Reference (what they treat as ground truth)** | 🔴 **The developer gold fix (the benchmark's gold patch)**, plus the original buggy base. Three-state replay: **B** = buggy base + test-only patch; **S** = captured candidate; **G** = *"the buggy code with the benchmark's gold patch applied, plus the same test-only patch"*. **All** four outcome roles **of positive comparable events** are defined by the pass/fail combination of (B, G) (the S side being held fixed by the captured outcome being positive) — with no evaluable G, the event falls into `NOT_COMPARABLE` (370 events, 9.9%). **These four cells are a proper subset of the seven roles in ②, not another way of saying "seven"** (relation in ②). There is also a separate ground truth used for RQ2: **the benchmark's own official resolution verdict** (*"Official resolution is judged by each benchmark's evaluator on the submitted production patch, with agent-written test artefacts stripped before evaluation."*) |
| **④ Where the denominator comes from, and how big** | **3,730** retained post-edit validation events, of which **2,548** positive comparable; **643** observed rollouts (660 planned, 17 lost to infrastructure failures, 6/5/6 by arm); **110** tasks (55 per stratum) across **64** repositories; the two strata = **SWE-bench Verified** and **SWE-rebench**, equally weighted. Three arms × 2 repetitions per task per arm, fully crossed within-task. Confirmatory paired task count **109** (100 under the complete-pairs restriction). The two exploratory replications each run on a **shared 20-task subset**, 120 planned cells each (108 / 113 observed). Denominator of the human audit of the event classifier: **111** manually labelled events, agreement **92.8%**, 8 disagreements adjudicated by the second author. |

## 1.2 Occupancy verdict: 🔴 **partial occupancy — mainly AHRQ Category 4 (existing information does not match the question asked), with Category 1 (insufficient or imprecise information) layered on**

### On the coordinator's question 1: "its object is patches a repair agent generates for external tasks, not fixes harness maintainers write for their own product" — ✅ **holds, and more strongly than the initial judgment**

Verbatim grounds on which the initial judgment holds:

- §4.1: *"We drew tasks equally from two sources: SWE-bench Verified, a curated subset of SWE-bench with confirmed human solutions, and SWE-rebench, a dataset of GitHub issues filed after the model's training cutoff... Each task specifies a repository, a commit, an issue description, and a container image."*
- §4.2: *"All arms share one model configuration: gpt-5.6-sol in standard reasoning mode with high effort"*; the second model is gpt-5.6-terra. The code-changing party under observation is **two OpenAI models solving tasks inside an agentic loop**.

But the real difference is **one notch sharper than "external tasks vs. own product"**, and they wrote it down themselves:

> §2.2 verbatim: ***"The distinction between this body of work and the present study is one of context and agency. Deliberate test generation is an external pipeline step, executed after the agent's trajectory is complete... BSG-VA examines the agent's own spontaneous validation behaviour during the trajectory, where the agent decides what to test, when, and how, without any external instruction to produce a fail-to-pass test."***

→ What it measures is **the throwaway validation code the agent wrote spontaneously, which never entered any repository** (a test-only patch, and stripped before official evaluation). D10 measures **the test a maintainer reviewed, merged into the repository, and which became part of that repository's regression suite**. The two differ on all four dimensions of **author, whether it enters the repository, whether it was reviewed, and whether it has the character of a "self-statement"**. The D10 §5 claim that "**the test side has a property the code side does not — it is self-stated**" **simply does not hold** for this paper: a probe the agent wrote spontaneously is nobody's self-statement.

### On the coordinator's question 2: "BSG-VA requires a gold fix to exist, whereas D10's object is itself that gold fix" — ✅ **holds; it is a constructional difference**

Construct comparison (written in the nine-column table format of D10 §4):

| | `2607.28871` (BSG-VA) | **D10 / Paper ②** |
|---|---|---|
| Object is an LLM agent system | ❌ the object is **an agent solving tasks** (what gets fixed are ordinary Python-ecosystem repositories) | ✅ the party being maintained |
| Who changes the code | **the repair agent** (gpt-5.6-sol / terra) | **the maintainer** (the person who merges into the repository) |
| Author of the test | **the agent itself**, written ad hoc during the trajectory, stripped before evaluation | **the maintainer**, merged together with the fix, left in the repository |
| Unit of analysis | one validation **event** (command + working-tree snapshot) | a pair of **a fix × the test merged with it** |
| Outcome variable | evidence roles (declared to number seven; the count is not pinned down, see §1.1 ②; **binary behavioural discriminating power**: pass or fail on B) | **the domain of values of the assertion's quantifier** (four classes of source) |
| Reference | 🔴 replay against the **developer gold fix G** + the buggy base B | **the fix diff itself** (the set held by the guard / the dispatch) |
| Has a computable denominator | ✅ 3,730 events / 2,548 positive comparable / 643 rollouts / 110 tasks | ✅ number of fixes |
| AHRQ | — | **Category 4**, with **Category 1** layered on |

**Constructional reasons (two, neither relying on any word frequency)**:

1. **The reference is unavailable.** All four BSG-VA **positive comparable** outcome roles require G's replay result to be evaluable. D10's object of analysis — the fix the maintainer already merged — **is itself G**. On D10's unit, S ≡ G, so the four-cell table degenerates into two cells (B pass / B fail), the two roles `CANDIDATE_SPECIFIC` and `MISLEADING` **cannot occur by definition** (both are G-fail cells, and S ≡ G with a positive captured outcome ⇒ G must pass), and the distinction between `GOLD_ALIGNED_BUG_DISCRIMINATING` and `REGRESSION_ONLY` degenerates into "is this test fail-to-pass or not". So on D10's unit, the BSG-VA taxonomy is **not insufficiently precise; two of its cells are constructionally empty**.
   > ⚠️ **The boundary of this load-bearing argument, to be carried with it (added 2026-12-12)**: it rests on the **four-cell reading**, and those four cells are "the four roles of positive comparable events" — **not** all of the seven roles the paper declares. That the four cells are a proper subset of the seven has been pinned down (see §1.1 ②), so **the argument itself stands**; but **the complete list of the seven is not pinned down** (the ⚠️ to-verify in §1.1 ②). When citing this argument, write "the four **positive comparable** evidence roles", **not "all of its evidence roles"**.
2. **The outcome variable measures the wrong object.** Even using only the degenerate B/S two states (which **is** computable on D10's corpus), what you get is still **one binary bit: can this test tell before from after the fix**. But D10's quantity is **the domain of values of the assertion**. A test that asserts only a single literal is judged `GOLD_ALIGNED_BUG_DISCRIMINATING` as long as that literal fails on the buggy code and passes on the gold fix — **the same class as a test that ranges over an external registry**.
   > 🔴 **This is the same error as the collapse in Zhang et al. ASE'26 (`2604.08906`), only along a different axis**: Zhang collapses "is there a test" into a binary bit, Xu & Wu collapse "can it distinguish two states" into a binary bit. **Neither can resolve scope. Paper ② is squeezed from both sides, but the squeeze does not catch the quantity in the middle.** This is the strongest piece of positioning from this round.

### On the coordinator's question 4: "does it look at what cases the test declares it covers, or only at whether it can distinguish two states?" — **only the latter. Definite judgment, three pieces of verbatim evidence**

1. §3.4: ***"The taxonomy is exhaustive, mutually exclusive, and defined entirely by recorded, observable outcomes."***
2. §2.3: ***"Rather than classifying tests by static syntactic signals, as in large-scale oracle-signal audits of agent-authored test code (Banik et al., 2026), or by comparing agent tests with developer tests as monolithic suites, BSG-VA captures each event at its exact state, isolates the test-only component, and replays it on the buggy, candidate, and gold states."***
3. The event classification in §3.1 goes **entirely by command form and captured outcome**, never reading assertion content; and it also counts `observational probe` (*"output to be inspected by the model without a programmatic oracle"*) as a class of validation event — **it does not even use "is there an assertion" as a core distinction**, only the positive/negative split of the captured outcome.

→ Judgment: **"what cases this test declares it covers" is something it does not do, and it did not even retrieve the material for doing it** (the test-only patch is only applied-and-replayed as an executable whole, never parsed).

### On the coordinator's question 5: the self-statement about the three-arm experiment — ✅ verified verbatim, plus five further self-statements

The abstract sentence verifies verbatim without error: ***"Both estimates fall below the prespecified 10-percentage-point smallest effect size of interest, so practical magnitude remains uncertain."***
The §5.3 version is more detailed: ***"Both point estimates fall below the prespecified 10-percentage-point SESOI; the confidence intervals include the SESOI but do not exclude effects well below it, so the data do not resolve whether the true effects reach that threshold."***
§4.3 also guards against one thing in advance: ***"The SESOI sized the experiment; it is not a threshold for dismissing smaller observed effects."***

## 1.3 Which sentences it occupies — this project may no longer present these as new findings

🔴 **Four prohibitions, suggested for verbatim insertion into D10 §8 and D4 §7:**

**Prohibition 1 — "a passing test may not have touched the defect at all" has already been systematically measured, with a denominator, with a taxonomy the paper declares mutually exclusive and exhaustive (declared to number seven; the count is not pinned down, see §1.1 ②), and with preregistration.**
Never write "no method yet answers this question" again. Its own gap sentence (which now belongs to **it**):
> ***"How common is this pattern? No existing method answers the question, because mid-trajectory validation events have not been systematically evaluated for evidential content."***
> ***"The gap between "the agent ran a test" and "the test targeted the defect" remains unmeasured."***

**Prohibition 2 — the number "46.0%" already exists and must be cited with its full qualifiers.**
> ***"Of 2,548 positive comparable events, 46.0% are regression-only or misleading."***
> ***"At the rollout level, 23.8% of baseline runs exhibit what we call evidence-inadequate closure: the agent submitted a patch, collected positive validation results, and none of those results discriminated the reported bug from a regression-free alternative."***
> ⚠️ Qualifiers that must accompany any citation: the denominator is **positive comparable events** (2,548, i.e. 68.3% of 3,730), not all events; the object is **validation the agent wrote spontaneously**, not tests a maintainer merged; the reference is the **benchmark gold patch**.

**Prohibition 3 — "a test with discriminating power may discriminate only for this particular patch, and would reject correct fixes" has already been measured.** This one is closer to D10's Q1 than Prohibition 2:
> ***"Among events where the check fails on B and passes on the candidate (the B-fail/S-pass pattern), 26.9% also fail on the developer gold fix G. Their discriminating power is tied to implementation details of the agent's patch rather than to the defect itself: used as acceptance tests downstream, they would reject correct alternative fixes."***
> ⚠️ But note: this quantity is the **(B-fail, G-fail)** cell, not scope. It says "this test is so narrow that it rejects the gold fix", **not** "where the domain of values of this test's assertion comes from". D10's quantity remains unoccupied.

**Prohibition 4 — the sentence "a fail-to-pass test can cover only one manifestation of the issue and steer repair toward a partial patch" has already been written down (they are relaying Guo et al. 2026).**
> §2.2 verbatim: ***"A valid fail-to-pass test is still not a complete oracle: it can cover a single manifestation of the issue and steer repair toward a partial patch (Guo et al., 2026)."***
> 🔴 **Action item**: this sentence is **the qualitative version of D10's Q1**. By the ROADMAP §2 standard (*a single qualitative statement does not occupy a measurement direction*) it does not constitute occupancy, but **`Guo et al. 2607.00990` (SWE-Doctor, "Multi-Faceted Bug Reproduction Tests") must be read in full**. The phrase "multi-faceted" itself points at scope. **This is the highest-priority new search task produced this round.**

## 1.4 Where it draws its own boundary / self-declared limitations / future work — verbatim (far stronger than our claim of a blank)

**Construct validity (whole passage verbatim; all three sentences are useful to D10):**
> ***"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is incomplete or where multiple valid fixes exist."***
> ***"The EIC construct depends on the validation-event definition set before data collection; alternative definitions of what counts as a validation event would shift the prevalence estimates."***
> ***"The measurement begins at the agent's first production edit, so diagnostic commands issued during initial bug exploration fall outside the captured population. If agents produce discriminating checks before editing code, the reported non-discriminating share would overstate the trajectory-wide rate."***

→ The first sentence **is exactly D10's foothold**: they state themselves that using the gold fix as ground truth introduces noise when "multiple valid fixes exist" — whereas D10 replaces the ground truth with **the dispatch range of the fix diff itself**, which removes precisely this problem. **This is a self-statement, written by the other side, that favours us.**

**External validity:**
> ***"Both models come from a single provider and model family, and the task population draws on two Python-ecosystem benchmarks. The exploratory replications cover a shared subset with few repetitions per arm, yielding wide confidence intervals; their results are descriptive."***

**Internal validity (one self-stated sign reversal):**
> ***"Cells lost to infrastructure failures are balanced across arms in all three experiments, and the confirmatory worst-case bound preserves the sign of the effect; the second-model bound does not."***
> §8.3: ***"The second-model worst-case missingness bound can reverse the sign of the estimate."***

**The intervention's effect is self-weakened (three places, consistent):**
> §5.6: ***"Across the two studies, the reminder-only arm shows the more consistent favourable pattern; an incremental BCF advantage is established only with sol in the unconstrained loop."***
> §6.2: ***"The practical takeaway is that the cheaper intervention has the broader reach. A generic validation prompt, delivered at the right moment in the tool loop, produces a favourable shift in both models we tested and requires no replay infrastructure."***
> §7: ***"That estimate falls below the prespecified 10-percentage-point SESOI, so the direction of the effect is established while its practical magnitude is not."***

**The floor effect of the plan-execute-verify scaffold (useful to D7):**
> ***"Under a plan-execute-verify scaffold, baseline evidence-inadequate closure falls to 8.3%, a floor effect that leaves little room for either component."***
> For contrast: *"On the shared 20-task subset of the second-model replication, baseline EIC is 40.5% on gpt-5.6-terra versus 18.9% on gpt-5.6-sol."*
> → **The incidence of the same phenomenon moves between 8.3% and 40.5%, and the amount of movement is jointly determined by the scaffold and the model** — this is an independent piece of evidence for D7's "the choice of harness changes the result", and it comes from a paper that does not study harnesses.

**The code is not public (one hard consequence):**
> ***"The BSG-VA capture, replay, and analysis code used to produce every reported statistic is not publicly released; it is available from the corresponding author on reasonable request."***
> What is released on Zenodo is *"the three JSONL files behind every reported statistic"* (event / rollout / task level), **not the test-only patches themselves**.
> 🔴 **Consequence**: D10 **cannot** recompute scope on their corpus — the release contains no test code. Any plan of the form "add one dimension on top of their data" is infeasible. It must be done on our own corpus.

## 1.5 Motivation material it supplies to us

1. ⭐ **The most direct item**: the mechanism they diagnose themselves is isomorphic to the chain in D10 §2 —
   > ***"The tool loop, however, exposes no signal that distinguishes the two kinds: nothing indicates whether a passing check would also have passed on B."***
   D10's version is: **the submission interface exposes no signal for "over how large a class of inputs does this test's assertion hold"**. Same structure, different axis.
2. ⭐ **The example in their introduction can be rewritten directly into D10's Figure 1** (theirs is date formatting + locale; D10's is model identifiers + registry):
   > ***"The agent modifies the routine, then writes a test that imports the module and asserts that the output is a string. The test passes. It would also have passed on the original buggy code, because the bug was not about return types but about locale handling."***
3. **Their related work §2.3 gives a reading list this project ought to work through** (none of the following has appeared in this project; all must enter the backlog under the new search rules):
   | Citation | arXiv | Why it should be read |
   |---|---|---|
   | **Guo et al. 2026, SWE-Doctor, "Multi-Faceted Bug Reproduction Tests"** | `2607.00990` | 🔴 **highest priority** — "multi-faceted" points straight at scope; the source of Prohibition 4 |
   | Banik et al. 2026, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code* (IEEE AITest 2026) | `2606.18168` | **classifies tests by static syntactic signals** — possibly on the same axis as D10's four-class source criterion |
   | Konstantinou et al. 2026, *On the risk of coding before testing* | `2607.05139` | "tests written after seeing a wrong implementation detect fewer faults" = one of D10's mechanisms |
   | Huang et al. 2026 (ICSE'26), *Measuring the Influence of Incorrect Code on Test Generation* | — | same as above, controlled evidence |
   | Y. Ma et al. 2026, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested* | `2606.28430` | 🔴 the title is literally D10/D4's core sentence |
   | Ceka et al. 2026 (ISSTA'26), traceability of APR agents | `2506.08311` | traceability of reproduction + regression testing |
   | Lin et al. 2026 (ISSTA'26), *To Run or Not to Run* | `2606.26978` | *"failed commercial-agent runs often pass their own self-validation while failing official evaluation"* |
   | Sun et al. 2026, *SWE-Mutation* | `2605.22175` | mutation-based measures of discriminating power |
   | W. Ma et al. 2026, *Same Signal, Different Semantics* | `2605.18332` | "the same aggregate signal means different things in different frameworks" — one of D7's items |
   | Shu et al. 2026, *What Resolve Rate Hides* | `2607.06184` | trajectory-structure diagnostics |
   | Sahoo et al. 2026, *AgentLens: Lucky Pass Problem* | `2605.12925` | lucky-pass — on the same axis as D12 |
   | Hora & Robbes 2026 (MSR'26), over-mocked tests | `2602.00409` | already held by this project; cross-check |

## 1.6 Hard counts (corroborating evidence, **must not be used for the occupancy verdict**)

In the full text the word `scope` appears only as "scope" in non-methodological contexts; `quantifier`, `universally quantified`, `domain of values`, `allowlist`, `registry` get **zero hits**.
⛔ Under this project's rules this is **recorded here only as corroborating evidence**; the occupancy verdict is carried **entirely** by the four constructs of §1.1 plus the two constructional reasons of §1.2.

---

# II · `2611.39113` — Taraghi, Morovati & Khomh, *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*

Polytechnique Montréal. arXiv `2611.39113v1` [cs.SE] 2026-11-28. All three replication packages are public (empirical-study / MCP-RepairBench v1.0.0 / repair-agent v1.0.1).

**This paper clears the blocking item at priority 3 of Table 5 in `AHRQ-合并表`.**

## 2.1 The four constructs (two Phases, with different units, which must be written separately)

### Phase I (RQ1–RQ2: patterns and characteristics of developer fixes)

| | |
|---|---|
| **① Unit of analysis** | **One verified issue–repair record**, verbatim: *"The unit of analysis in this step is one verified issue–repair record."* / *"A fix-bearing issue is the unit of RQ1–RQ2 analysis."* Multi-artifact repairs are aggregated into one issue-level observation (5 issues have two artifacts). |
| **② Outcome variable** | (a) **Open-coded What / Why descriptions** → synthesized through affinity diagramming into **10 repair groups + 60 action patterns**. (b) Eight metrics in three families: structural (changed LOC / changed files / commit count / **change entropy** = Shannon H over the share of changed lines per file), process (completion latency, merged-PR duration), developer context (repository prior-commit count, global prior-commit count). |
| **③ Reference (what they treat as ground truth)** | 🔴 **A semantic repair taxonomy the authors built themselves, with no predefined labels.** Verbatim: *"Because no predefined labels exist and the codes and their boundaries evolve through batch reconciliation, an agreement coefficient calculated during the process would not measure independent application of a stable codebook. Thus, we do not report an intercoder-agreement coefficient for this formative open-coding stage."* Procedural safeguards: two authors coded independently across 11 batches (10×20 + 1×21), reconciliation meeting per batch, third-author adjudication, and a full recheck against the final codebook. On the metric side the ground truth is **GitHub REST API** timestamps / diff statistics. |
| **④ Where the denominator comes from, and how big** | The starting point is Taraghi et al.'s already-released replication artifact: **407** closed issues from **107** MCP server repos. Two-stage fix identification (API timeline → 102 candidates → 99 verified; exhaustive manual pass over 305 → a further 122) → **221 fix-bearing issues** (decomposition: 148 via PR + 73 via direct commit, 148 + 73 = 221) **/ 226 fix artifacts** (221 + 5, because the **5 issues with two artifacts each** noted in ①) → open coding retains **197** (24 excluded because the patch was too large / too diffuse / multi-purpose, with medians of **1,732.5 LOC / 16.5 files**, against 46 LOC / 2 files for those coded). Metric-specific denominators: structural 221 (197 for between-group comparison), completion latency 210 (188 between-group), merged-PR duration 148 (133 between-group), fixer experience 196 (173 between-group, excluding 25 bot fixes). Correlation analysis: **20 cross-family tests + Bonferroni**. |

### Phase II (RQ3–RQ4: the benchmark and agent evaluation)

| | |
|---|---|
| **① Unit of analysis** | **One benchmark task** (60); the second-level unit for RQ4 = **one trajectory** (*"A trajectory comprises all model interactions, tool actions, and environment observations produced during one independently initialized repair attempt"*); third level = one **evaluator query**. |
| **② Outcome variable** | pass@1 / pass@3 (resolved / 60); API cost; resource use (model responses, evaluator queries, elapsed time); tool-call counts (including per-10-responses normalization); four classes of recurring failure mechanism. |
| **③ Reference (what they treat as ground truth)** | 🔴 **Case-specific behavioral evaluators + preservation checks written by the benchmark authors**, **not** the gold patch and **not** the developer's tests. Verbatim: *"A candidate repair can therefore pass without changing the same files or reproducing the developer's diff."* / *"Neither scope is shown to the repair agent or used as an answer key. The evaluator determines whether a generated repair is successful."* Two evaluator forms: 48 runtime-behavior (executing the affected code, with external services replaced by local fakes), 12 configuration/package (checking configuration / dependency manifests / Dockerfile / documentation). |
| **④ Where the denominator comes from, and how big** | **A complete stage-by-stage screening ledger (Table 2)**: MCPCorpus **13,875** server records → Python/Jupyter **4,568** → ≥10 star & ≥10 fork **399** → deduplicated **318** → excluding the original corpus **188** → having a closed issue + merged PR **112** → manually confirmed to be genuine MCP servers **81** repos. On the issue side: **3,077** closed non-PR issues (**85** repos) → ⚠️ **To verify: which stage’s repository set are these 85?** It is 4 larger than the 81 at the preceding stage, so it **cannot be a subset of 81**; the issues may have been harvested before the manual-confirmation gate that yields 81 (e.g. at the 112 stage), or from another snapshot. The paper does not say, and this record did not transcribe it. **When citing this funnel, 3,077 must not be described as "the issues of those 81 repositories".** → classifier-judged bug-related **1,620** → rule-checked refinement **1,480** (70 repos) → 14 MCP-related clusters **452** → verified to a fix **220 (48.7%)** → initial selection of **60** candidates → case-level audit keeps **44** + replaces **16** → **released 60 tasks / 25 repos**. Release validation: each task runs the evaluator 5 times in both the buggy and the fixed state = **600/600 expected verdicts**. RQ4: 60 trajectories (pass@1), 107 executed trajectories in total under early stopping. |

## 2.2 Direct answers to the coordinator's three questions

### Question 1: **what is the classification unit of the fix patterns?**

**It is an issue-level "semantic repair operation", not a syntactic edit, not a hunk, not an AST diff.** They themselves write this difference up as the dividing line from prior work:

> §6.1 verbatim: ***"Together, these studies show that source-code changes recur across projects. However, they represent repairs through source-code hunks, AST edits, and their syntactic contexts. Our RQ1 uses a different unit of analysis. It classifies verified issue–repair records according to the operation used to resolve the reported problem rather than the individual syntax-level edits in the patch."***

The division of labour between the two levels, verbatim: *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*

Distribution (Table 4, denominator 197): Startup & Environment 44 (22.3%), Tool Execution 32 (16.2%), Tool Schema & Discovery 29 (14.7%), Documentation 28 (14.2%), External Service Integration 19 (9.6%), Connection & Transport 13 (6.6%), Tool Response Handling 13 (6.6%), Logging & Protocol Hygiene 8 (4.1%), Platform & Build Compatibility 6 (3.0%), Runtime State Management 5 (2.5%). The first four groups account for **67.5%**.

The fragmentation of action patterns (which they point out themselves; useful to D10/D4): *"Nineteen patterns occur once and 30 occur at most twice."* / *"We do not compare the 60 action patterns statistically because 19 contain only one repair and another 11 contain only two. Thus, half of the patterns have at most two observations."*

### Question 2: **does it look at the tests shipped with the fix?** — 🔴 **It circled that test out and then never measured it. This is extremely favourable to D10.**

Only Appendix A.6 touches this in the whole paper; two passages verbatim:

> ***"The complete developer-fix scope includes every change in the linked PR or commit, including implementation, tests, documentation, lockfiles, and any unrelated work submitted with the repair. The issue-specific scope includes only changes that implement, test, configure, or directly document the repair for the selected issue. It retains repair-specific tests but can exclude unrelated ignore rules, release notes, generated files, features, or work for another report."***
>
> ***"These two scopes are used to characterize the developer fixes, not to score generated patches. The repair system does not receive the developer's test changes, and a generated patch need not modify the same files as the developer repair."***

→ Judgment (three points):
1. **It defines an "issue-specific scope" and says explicitly that repair-specific tests are retained within it** — it **circled that test out of the PR on D10's behalf**, and even performed the step of "excluding changes unrelated to this issue" (9 tasks have documented exclusions).
2. **But that test is never an outcome variable.** The stated purpose of the two scopes is verbatim *"to characterize the developer fixes"* — used to report median files/LOC (complete: 2 files / 41 LOC; issue-specific: 2 files / 37.5 LOC), **reporting size only, never reading assertion content, never separating test files from implementation files**. The language/format counts in Appendix A.9 (Python 50, Markdown 11, YAML 9, TOML 6, JSON 4, Dockerfile 2, TypeScript 1, JavaScript 1, non-exclusive, 20/60 spanning classes) also **do not break out test files**.
3. **Its oracle is someone else**: a behavioral evaluator written by the benchmark authors. *"Existing tests, issue examples, and the developer fix inform these checks"* — the developer's tests are only **one of the reference inputs when constructing the evaluator**, not the ground truth itself.

### Question 3: **what are the benchmark's inclusion rules?** (directly related to Paper ③ / D12's "how much the inclusion rules filtered out")

**Non-random purposive maximum-variation selection, and they report the denominator at every stage and state explicitly that composition ≠ prevalence.** This item has the largest consequences for D12.

Inclusion criteria verbatim (§3.5.1):
> ***"Each candidate is characterized by its repository, affected MCP behavior, repair operation, anticipated method of evaluation, issue clarity and reproducibility, strength of the issue–fix evidence, MCP relevance, and potential construction risks, such as reliance on external services or platform-specific behavior."***
> Order: first take strong candidates covering each MCP behavior and repair operation → fill out 52 core tasks (favouring those with stronger evidence and those filling coverage, limiting repeats from the same repository) → then add 8 to fill external-service / connection-transport / platform-build coverage.

**🔴 They wrote "this is not a prevalence estimate" twice themselves:**
> ***"It is appropriate here because MCP-RepairBench is intended to exercise varied repair behaviors rather than reproduce their prevalence in the wider ecosystem."***
> ***"The relatively large number of Startup and Environment tasks therefore describes the composition of MCP-RepairBench and does not estimate the frequency of these repairs in MCP repositories."***
> §7.3: ***"MCP-RepairBench contains 60 tasks selected for verified issue–fix evidence, offline evaluation feasibility, and coverage variation rather than prevalence, and some repositories contribute multiple tasks."***

**The replacement ledger (Figure 2 + Table 20, 16/60)**: 11 before construction (9 because the repository page became inaccessible after collection, 1 multi-purpose repair that could not be isolated into a single case, 1 duplicating another repair), Stage A 3 (could not produce a sufficiently clear task without leaking the solution), Stage B 2 (1 whose fixed revision empirically failed to satisfy the required behavior, 1 that was the same underlying repair as a case already kept).

**The denominator of the leakage screening (A.4, directly useful for D12's "how much of the issue body is usable")**:
> ***"For the initial 60-candidate Stage A review, automated temporal screening withholds 97 of 1,117 extracted issue and discussion segments because they occur after repair development begins. Human review then flags 19 assembled inputs for solution leakage, since a timestamp cutoff cannot remove a solution disclosed earlier in the issue history."***

**The single most valuable denominator for D12**: **of 452 MCP-related closed issues only 220 (48.7%) could be verified to a fix** — that is, **more than half of closed bug issues cannot even be linked to one verifiable fix**. Note the qualifier: 452 is already a subset of 1,480 → 14 semantic clusters, so 48.7% is not an ecosystem-level proportion.

## 2.3 Occupancy verdict

### For D10 (Paper ②): **does not occupy — AHRQ Category 4 (existing information does not match the question asked)**

| Construct | It | D10 |
|---|---|---|
| Unit of analysis | ✅ same — **one verified issue–repair pair** (Phase I) | ✅ a fix × its test |
| Outcome variable | repair group / action pattern / eight structural-process-experience metrics / pass@k | **the domain of values of the assertion's quantifier** |
| Reference | self-built semantic taxonomy (Phase I) / behavioral evaluator written by the benchmark authors (Phase II) | **the dispatch range of the fix diff itself** |
| Denominator | ✅ extremely complete (221 / 197 / 60 / stage-by-stage ledger) | number of fixes |

**Constructional reason**: its unit of analysis **is exactly the pair D10 wants** (this is the closest paper this project has seen so far), but its **outcome variable is never any property of the test** — the test exists only in the one sentence "the issue-specific scope retains repair-specific tests", and contributes nothing but the size quantity median files/LOC. Enlarge its corpus tenfold and D10's quantity **still will not appear**, because no dimension of its codebook reads assertion values. By this project's Table 3 test: **it will not appear ⇒ AHRQ Category 4, and broader coverage cannot close it.**

### For D4: **does not occupy, but contributes two pieces of material**

It treats **configuration / packaging / documentation as legitimate repair targets and legitimate objects for an oracle**, and gives the internal composition of the Documentation group: *"installation-guidance clarifications and configuration-example corrections account for 19 of the 28 Documentation repairs"*, with the reason verbatim *"Users may copy these configurations directly, so an incomplete, malformed, or platform-specific example can prevent an otherwise functional server from starting."* — D4's "enumerated-list-type fix" has an isomorphic sibling here (the configuration-example-type fix).

### For D12 (Paper ③): **partial occupancy — it occupies the argument form, not the quantity**

🔴 **D12 may no longer claim that "how much a benchmark's inclusion rules filtered out is never reported".** They reported it stage by stage (the 13 intermediate steps of Table 2 + Figure 2 + Table 20), and twice stated themselves that composition ≠ prevalence.
But D12's quantity remains unoccupied: what D12 wants is **"the proportion of issues closed as can't reproduce"** (unit = issue, outcome variable = reason for closure), whereas their 48.7% is **"the proportion that can be linked to a verified fix"** (outcome variable = whether a verifiable fix artifact exists). The two quantities differ; and their 452 is already a subset filtered by semantic clustering, so it cannot produce an ecosystem-level base rate. **Category 4.**

## 2.4 Which sentences it occupies — verbatim

**Prohibition 5 — "agent repairs remove the symptom instead of fixing the behavior, and change only some of the files" has already been written down verbatim, with instances and issue links.**
> ***"Removing the symptom instead of repairing the behavior. Some candidate patches avoid the reported failure by disabling the operation involved rather than correcting it."***
> ***"Inconsistent changes across files. Some repairs require the same setting or version to be updated consistently in several files. For example, one candidate patch changed the required Python version in the continuous-integration (CI) workflow, Dockerfile, project metadata, and Renovate configuration, but left `.python-version` unchanged. The repository therefore still declared conflicting Python versions."***
> ***"Across these patterns, the agent often finds the relevant code and makes a plausible edit, but leaves part of the required behavior unchanged or introduces an incompatibility."***

**Prohibition 6 — "a passing test suite does not mean it is fixed" + "therefore the oracle must carry preservation checks" has already been institutionalized into benchmark-construction rules.**
> ***"A patch can satisfy incomplete tests while failing to restore the behavior required by the original issue, a longstanding concern in automated program repair."***
> ***"These checks can ensure, for example, that a repair does not remove a feature, hard-code one input, or fix one interface while breaking another."***
> A.6: ***"Where applicable, preservation checks and checks for incomplete repairs prevent deletion, hard-coding, or a change to only one affected interface from receiving credit for correcting a single observed symptom."***

**Prohibition 7 — "repairs in integration-boundary software must be coordinated across configuration / packaging / documentation" has already been measured, with statistical tests and effect sizes.** It may no longer be stated only qualitatively.
> ***"Repair localization must therefore follow behavior across source code, configuration, packaging, documentation, and process lifecycle rather than assuming that the faulty line and the failed interface reside in the same artifact."***
> Supporting numbers: Kruskal–Wallis is significant with medium effect on all of changed LOC (p=0.0052, η²=0.1198), changed files (p=0.0014, η²=0.1374), change entropy (p=0.0034, η²=0.1256), commits (p=0.0195, η²=0.1008); whereas **completion latency (p=0.4379) and merged-PR duration (p=0.5515) are not significant**.

**Prohibition 8 — "give a specialized tool and the model will not necessarily use it" has already been measured (and independently points the same way as `2609.20804`).**
> ***"Across all 60 first trajectories, `inspect_mcp_project` ... is invoked in 59 tasks. In contrast, `inspect_mcp_configuration` ... and `probe_mcp_stdio` ... are each invoked in only three tasks. `probe_mcp_http` ... is never invoked. The agent therefore uses general MCP project inspection routinely but rarely selects the specialized probes. Providing a specialized tool does not ensure that the model will recognize when to use it."***

## 2.5 Where it draws its own boundary / self-declared limitations — verbatim

**Construct validity:**
> ***"Linked PRs or commits may contain unrelated work, omit part of a repair, or fail to implement the reported fix. ... Undocumented or distributed repair work may nevertheless remain outside the selected artifacts."***
> ***"Because the codes changed during open coding, we do not report agreement against a stable codebook. Excluding 24 large or diffuse fixes avoids assigning speculative action patterns, but RQ1 frequencies and RQ2 group comparisons consequently describe the 197 localizable repairs rather than all 221 fixes."***
> ***"changed LOC, changed files, commit count, change entropy, completion latency, PR duration, and prior-commit counts are proxies for patch structure, process, and developer experience. They do not directly measure effort, difficulty, or MCP expertise."***

**Internal validity (RQ4's self-imposed scope limits, three sentences, useful for D7's "component-level vs monolithic"):**
> ***"The continuous-loop comparison matches the model, reasoning effort, inputs, and per-trajectory limits, but the agent and the baseline differ in prompts, controllers, tools, and feedback. It therefore estimates the difference between complete systems, not the effect of an individual component."***
> §5.5: ***"The RQ4 results describe the two complete systems on the 60 MCP-RepairBench tasks. ... The comparison therefore does not isolate the effect of one component. Comparisons with results from other repair benchmarks would require aligned tasks, models, resource limits, evaluator access, and success criteria."***
> ***"The two models also differ in reasoning support and other API behavior. Their comparison therefore measures sensitivity to the complete model condition rather than isolating the effect of knowledge cutoff or any other individual model property."***

**Benchmark and evaluator validity (the most useful passage):**
> ***"Benchmark-authored evaluators translate issue and fix evidence into behavioral contracts, and some replace credential-dependent or changing services with fixed local substitutes. These choices make evaluation reproducible and permit repairs that differ from the developer patch, but an evaluator may omit production behavior or reject an unanticipated valid repair."***
> ***"One author conducted both stages, so this audit is weaker than independent expert review. A pre-release evaluator defect was corrected and the complete release gate rerun; undetected evaluator errors may still remain."***
> ***"The LLM-assisted classification, summarization, clustering, and relevance screening used to find candidates can miss eligible tasks. Manual provenance review and validation protect the cases that reach construction, but cannot recover issues omitted earlier in the pipeline. MCP-RepairBench therefore supports reproducible evaluation of its released tasks, not complete coverage of MCP repairs."***
> ***"public issue and fix histories make it impossible to guarantee that the benchmark was absent from model training data"*** (and they actually ran a cutoff stratification: GPT-5.4-mini scores 17/25 pass@1 before the cutoff, 17/35 pass@1 after)

**External validity:**
> ***"Evaluator images target Linux/ARM64. Repeated offline execution reduces environmental drift on that platform, but does not establish the same behavior on x86-64, other kernels, or different container runtimes."***

**Future work (it names the thing right next door to what D10 is to do):**
> ***"Future work can extend MCP-RepairBench across additional repositories, programming languages, platforms, protocol versions, and integration behaviors. Independent review of task descriptions and evaluators would further strengthen future benchmark releases."***

## 2.6 Motivation material it supplies to us

1. ⭐ **The concept "integration-boundary software" is the same kind of thing as D7/D10's object, and they give a definition.** Verbatim:
   > ***"MCP servers can be viewed as integration-boundary software: their behavior is determined by contracts and interactions that extend beyond the server itself. Consequently, code that is locally valid can still fail when integrated with an MCP client or deployed in a target environment."***
   > ***"An integration boundary in this study encompasses more than MCP message exchange. It includes the point at which a server is launched from a host configuration, a generated schema becomes a model-visible tool contract, an implementation value becomes an MCP response, a transport shares an output stream with application logging, or package metadata determines whether the server can start."***
2. ⭐ **An instance of an "incomplete fix" with an issue link, isomorphic to D4's "one entry added to the list at a time"**:
   > ***"In one nearly complete repair, the agent added a command-line option for a custom browser path, read the same setting from an environment variable, and passed it to the browser. However, it represented the new field in the server's `BrowserConfig` class as a string rather than the required path type, leaving the configuration incomplete."***
3. **The success-rate cliff on the configuration/package evaluators**: runtime-behavior 32/48 (66.7%) vs configuration/package **2/12 (16.7%)** at pass@1; at pass@3 it is 36/48 vs 5/12. Their own reading: *"This result points to the need for stronger inspection and validation of configuration/package artifacts during repair."* — **the repair difficulty of non-source artifacts differs by a factor of 4 on the same benchmark with the same agent**, which is ready-made material for both D4 and D7.
4. **Adjacent work useful to this project (their §6.2, none of which has appeared in this project)**: Taraghi et al. 2026 (MCP fault taxonomy, the predecessor of this paper, **must read**), Guo et al. 2025 (MCP ecosystem measurement), Wang et al. 2026a (MCP-Bench, 28 live servers / 250 tools), Luo et al. 2025 (MCP-Universe), Yin et al. 2025 (LiveMCP-101), **Wang et al. 2026b** (differential testing of plausible SWE-bench Verified patches — **directly on the same axis as D12, must read**), Renzullo et al. 2025 + Cao et al. 2026 (surveys of inconsistent evaluation design and contamination risk in APR/code benchmarks).

## 2.7 Hard counts (corroborating evidence, **must not be used for the occupancy verdict**)

In the full text, `assertion scope`, `quantifier`, `universally quantified`, `test scope` (as an outcome variable) get **zero hits**; every substantive occurrence of `scope` is "fix scope" (complete developer-fix scope / issue-specific scope), which refers to **the set of changed files**, not the range of an assertion.
⛔ Corroborating evidence only. The verdict is carried by the four constructs of §2.1 plus §2.3's "the outcome variable is never any property of the test".

---

# III · `2608.08239` — Gonuguntla, *The Replay Gap: Static Evaluation of Model Switching in LLM Agents Scores the Wrong World*

Ashritha Gonuguntla (CMU). arXiv `2608.08239v1` [cs.LG] 2026-08-08. States itself: *"Accepted at the Efficient Reasoning Workshop, COLM 2026."* Code + all ~900 rollout trajectory data are public (GitHub `AshrithaG/replay-gap`, HuggingFace `ashritha0907/replay-gap-trajectories`).

## 3.1 The four constructs

| | |
|---|---|
| **① Unit of analysis** | **One fork (branch)** — branching at step k of an already-completed base trajectory, rebuilding the container, replaying the prefix actions, seeding the message history, and then continuing with some model until termination. Each fork point carries two arms: the **swap arm** (switch to the other model) and the **same-model control arm**. Resampling is at the **instance level** (*"each instance contributes exactly one control−swap delta per arm, so branches within an instance are never split across resamples"*). |
| **② Outcome variable** | (a) **normalized post-fork action edit distance**; (b) **% diverged**; (c) **first divergent action index** (a length-insensitive supplementary statistic); (d) 🔴 **replay validity** = *"the prefix-match fraction (share of the base's post-fork actions before first divergence — the states a replay evaluator would score correctly)"*; (e) patch metrics: file-set Jaccard / patch similarity (character-level SequenceMatcher on raw unified diff) / exact identity, **all subset-qualified**; (f) official SWE-bench resolution per arm and outcome flips; (g) exit-status distribution. |
| **③ Reference (what they treat as ground truth)** | 🔴 **The same-model control fork at the same instance and the same fork point.** Verbatim: ***"Divergence attributable to the model swap is read relative to the control."*** This is one of the cleanest reference designs this project has seen — **not** the gold fix, **not** benchmark pass/fail, but "run the same model again in the same rebuilt environment". On the outcome side it additionally uses official SWE-bench resolution; §4.5 builds yet another ground truth: **branched ground truth**, used to test the predictions of a log-stitching replay evaluator. |
| **④ Where the denominator comes from, and how big** | **6 run pairs** ({full difficulty, easy bucket, easy nudged} × {forward S→L, reverse L→S}), each run pair being **one 30-instance sweep**, with fork points at **30% and 70%** of base trajectory length, for **~900 rollouts** in total. In Table 1 each arm has **n = 88–91** branches. Control forks total **359**. Denominator of the prefix-replay fidelity check: **11,702** replayed actions across **708** branches (99.99% return-code agreement, 707/708 branches reconstructed exactly). In §4.5, n = 88–90 (it requires a seed-matched standalone run to exist for that instance).<br>🔴 ⚠️ **To verify: 708 differs by 9 from the sum of Table 1’s eight arms, 717; the difference sits on the swap side and the paper does not explain it.** How this was checked: summing the eight cells of Table 1 in §3.2 = (88+91+88+90) + (90+90+90+90) = 357 + 360 = **717**; of these the four control arms give 88+91+90+90 = **359**, which matches "control forks total 359" **exactly**; so the four swap arms give 88+90+90+90 = **358**, while 708 − 359 = **349**, putting the difference of **9** entirely on the swap side. **No legitimate aggregation rule that would account for those 9 could be found this round** (it is not rounding, and not a change of denominator unit). The two most likely readings: (a) 9 swap branches whose prefix replay did not succeed or was not included in the fidelity statistic; (b) 708 and 717 are two different branch sets under different definitions. **To verify: how is the 708-branch set defined, and how does it relate to the eight arms of Table 1?** Until that is re-checked, **708 must not be treated as "all branches", and 717 must not be used as the divisor for any fidelity ratio**. |

## 3.2 Direct answers to the coordinator's two questions

### Question 1: temperature-0 determinism depends on serving configuration — ✅ **verified verbatim, three mutually consistent statements**

**Abstract:**
> ***"Auditing the noise floor, temperature-0 "determinism" is configuration-dependent: FP8-served controls diverge on over 90% of forks while AWQ-served ones remain near-identical; and under tight budgets the stronger model more often exhausts its steps without submitting."***

**Contribution 4 (§1):**
> ***"An audit of "deterministic" evaluation. At temperature 0, control forks of our AWQ-served 14B remain near-identical (edit distance 0.16–0.23; half never diverge), while our FP8-served 4B's controls diverge on 90–96% of forks (edit distance 0.49–0.67) under identical settings — so even same-model replay is unsound on some serving stacks."***

**§4.4 (the most complete statement):**
> ***"Temperature-0 determinism is configuration-dependent: control forks of the AWQ-quantized 14B remain near-identical to their base trajectories (edit distance 0.16–0.23; half never diverge at any action), while the FP8-quantized 4B's controls diverge on 90–96% of forks (edit distance 0.49–0.67) under identical decoding settings — batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."***

**The calibration upper bound in §4.5 (equally hard; suggest citing it alongside):**
> ***"For calibration, even a model predicting itself from logs (its base patch vs. its own same-model control branch) reaches only 0.31 (FP8 4B) to 0.53 (AWQ 14B) — so any log-based evaluator is capped by serving-stack nondeterminism before the cross-model error is even added."***

**The positioning in §2 Related Work (useful to us — it says this had previously only been reported informally within the community):**
> ***"Nondeterminism in LLM serving. Batching- and kernel-induced nondeterminism at temperature 0 has been reported informally in the serving community; our same-model control forks give it an experimental floor in the agentic setting, and show it differs sharply across quantization stacks."***

🔴 **Qualifiers that must accompany any citation (they wrote them down themselves; omit them and a reviewer will catch it):**
> §6 verbatim: ***"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."***
> → The FP8 side is **Qwen3-4B-Instruct**, the AWQ side is **Qwen3-14B (thinking disabled)**. **Model size and quantization scheme changed at the same time**, so ">90% divergence under FP8" **must not** be read as "FP8 itself causes divergence", only as "between these two deployment configurations, same-model replayability at temperature 0 differs by an order of magnitude". The remaining environment qualifiers: vLLM, **a single 24GB GPU**, mini-SWE-agent (bash-only ReAct), the official per-instance Docker images of SWE-bench Verified, a **50-step budget, 28k context**, temperature 0, absolute resolution rate **0–3%**.

### Question 2: on what denominator is "only 3% of replayed states remain valid" computed — **🔴 that 3% is one arm's value, not the whole paper's**

**Construction**: `replay validity` = for each branch, "the share of the base's post-fork action sequence that precedes the first divergence", verbatim *"the prefix-match fraction (share of the base's post-fork actions before first divergence — the states a replay evaluator would score correctly)"*. The denominator is **the number of post-fork actions in that branch**, then pooled by branch within the arm.

**The eight cells of Table 1** (n is marked in each cell):

| Direction | arm | n | replay validity |
|---|---|---|---|
| up (S→L) | control@early | 88 | 27.3% |
| up | control@late | 91 | 62.7% |
| up | **swap@early** | **88** | 🔴 **3.2%** |
| up | swap@late | 90 | 34.4% |
| down (L→S) | control@early | 90 | 73.8% |
| down | control@late | 90 | 85.8% |
| down | **swap@early** | **90** | **8.0%** |
| down | swap@late | 90 | 39.4% |

→ Therefore:
- **The abstract's "only 3% of replayed states valid" = the single arm swap@early in the up direction, n=88 branches** (pooled over 3 run pairs × 30 instances).
- **The §1 contribution states an interval**: *"leaving 3–8% of replayed states valid"* — up 3.2% / down 8.0%, **the two early-swap arms**.
- **§4.1 states it as the complement**: *"a replay evaluator of an early swap scores 92–97% of post-fork decisions against a state that never occurs"*.
- **§5 gives the range over all swap arms**: *"static replay scores 92–97% of post-fork decisions against invalid states for early swaps (61–97% across all swap arms)"* — i.e. **the replay validity of all four swap arms lies between 3.2% and 39.4%**.

⚠️ **When this project cites it, it must write "3% on the early-swap arm, 3–39% across all swap arms", not "only 3% of replayed states are valid".** The latter will be precisely demolished.

## 3.3 Occupancy verdict

### For D12 (Paper ③): **partial occupancy — it occupies one sentence, not the quantity. AHRQ Category 4**

| Construct | It | D12 |
|---|---|---|
| Unit of analysis | one **fork** (instance × fork position × arm) | one **bug report / issue** |
| Outcome variable | action-level divergence / replay validity / outcome flips | the proportion of issues closed as "can't reproduce" |
| Reference | the **same-model control fork** | the issue's stated reason for closure (self-stated) |
| Denominator | 6 run pairs × 30 instances / 708 branches / 359 controls | number of issues |

**Constructional reason**: its unit is **a branch point in an execution trajectory**, which cannot produce any issue-level quantity; its reference is "run the same model again", which has nothing to do with "can the reporter/maintainer reproduce it". Multiply its instance count tenfold and D12's proportion still will not appear. **Category 4.**

### For D11 / D8 (the replay line): **does not occupy, but supplies two directly usable engineering facts**

1. 🔴 **Prefix replay at the environment level is reliable; what is unreliable is the model side.** Verbatim: *"replay fidelity: across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly ... so environment reconstruction error is not a plausible source of the divergence we report"*; Appendix B lists this per run pair, with 5 of the 6 run pairs at 100.00%.
   → **Consequence for D8/D11**: if this project does any "replay on two commits" evidence-gathering, **container/command-level environment reconstruction is not the bottleneck** (one paper has already calibrated it with 11,702 actions); the bottleneck is uncertainty on the model side. This can go straight into the methods section and save us one round of self-justification.
2. **Patch-identity metrics get silently inflated by empty-vs-empty**, and they give the correction:
   > ***"Patch-identity metrics inflate silently: when neither side submits a non-empty patch, naive patch identity scores 1.0; restricted to branch pairs where both sides submitted real patches, identity drops (e.g., 0.60–0.67 for late arms and 0.00 for early arms in the forward runs, on small n). We report all patch-level numbers subset-qualified and recommend the practice."***

## 3.4 Which sentences it occupies — verbatim

**Prohibition 9 — 🔴 "the same input does not guarantee the same output" now has an experimental floor in the agent setting, with a denominator.** This project may no longer treat it as a premise it must establish itself; it must be cited.
> ***"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."***
> ***"so even same-model replay is unsound on some serving stacks."***
> (Denominator: 6 run pairs / 359 control forks / 708 branches / 11,702 replayed actions)

**Prohibition 10 — the sentence "replay-style evaluation scores a world that never happened" has already been measured, with CIs and a zero control.**
> ***"Replay-based benchmarks score the wrong world for agentic routing"***
> ***"All five outcome flips we observe occur in swap arms — upgrades rescuing unsolved instances, a downgrade losing the sole solve — and zero occur across 359 control forks."***
> ***"Replay evaluation is structurally unable to observe any of these events, because none of them exist on the logged trajectory."***
> Paired effect sizes (still excluding zero after Bonferroni correction): up@early +0.267, up@late +0.254, down@early +0.663, down@late +0.453; 98.75% CI lower bounds +0.172 / +0.175 / +0.560 / +0.347.

**Prohibition 11 — the counterintuitive conclusion that "an informed evaluator can be worse than a constant predictor" has already been written down.**
> ***"For a null reference: the trivial always-predict-failure evaluator scores 2/5 on these same calls (it is right wherever replay hallucinated a success) — so the logged information made the stitch evaluator strictly worse than a constant predictor."***
> ⚠️ With the qualifier: *"The success count is small (five decisive events) and we claim no more than the sign of the result; but the sign is uniform, and it is the direction replay's structural blindness predicts."*

**Prohibition 12 — the reading that "raw agreement is inflated by the majority class, and what is decisive are the few minority-class calls" has already been written down.** This one is the most useful for D12's methodology.
> ***"Raw outcome agreement is 97–100% — and vacuous, since predicting universal failure is almost always right in this regime. The decisive calls tell the real story: replay predicted failure for all three switching successes that actually occurred, and both successes it did predict never materialized — 0-for-5 on every prediction where success was at stake."***

## 3.5 Where it draws its own boundary / self-declared limitations — verbatim (the whole of §6 is exceptionally disciplined)

> ***"This is a deliberately controlled pilot: one scaffold, one benchmark family, one model family (two quantized members), n=30 instances per run pair at temperature 0, and a 24 GB serving budget (28k context) that keeps absolute resolution rates low (0–3%)."***
> ***"Action-level divergence and the one-sided flip evidence do not require competent agents to be valid — replayed states are off-distribution regardless of task success — but we show the inputs to replay evaluation are invalid rather than demonstrating end-to-end router mis-ranking; measuring mis-ranking in competent regimes, with unquantized pools and a third fork position, is the immediate next step alongside OPE-corrected estimators."***
> ***"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."***
> ***"Prefix replay assumes command-level environment determinism, which we verify rather than assume (99.99% return-code agreement over 11,702 replayed actions), and the branch model inherits the base model's in-context style through the replayed prefix, which is part of the phenomenon rather than an artifact, but merits study."***

Three further self-limitations:
> §4.5: ***"We do not claim any specific published benchmark implements precisely this stitching rule; we test the assumption they share — that a model's logged performance on an instance transfers to the switched-to position — which any log-based evaluator of mid-trajectory switching must make in some form. Our result bounds what that assumption can deliver in this regime."***
> §4.3 (the "thoroughness tax" is explicitly downgraded to an observation): ***"Budgets (an observation, not yet a regularity): ... consistent with it exploring and verifying more per task, though "this budget starves this model on this stack" is an equally available reading."***
> §4.2: ***"Absolute resolution rates are low in our constrained regime (base rates 0–3%), so we report outcome flips exactly as observed"***

**The two obstacles to off-policy correction (whole passage verbatim, recovered by cross-reading the PDF — the HTML version is truncated here by MathML):**
> ***"Applying them to agentic routing raises two obstacles our data speaks to. First, horizon: over 50-step trajectories the product of per-step ratios collapses the effective sample size, precisely the regime where importance sampling is known to degenerate — and our measured divergence (first divergence at post-fork action <1 for early upgrades) says the ratios are far from 1 immediately. Second, support: an LLM policy's action space is unbounded text, so the behavior policy assigns vanishing probability to most target actions, violating the coverage assumption these estimators need. This makes branched ground truth valuable beyond measurement — it is the only way to validate whichever estimator one adopts. We report the gap here and leave estimator design to future work."***

## 3.6 Motivation material it supplies to us

1. ⭐⭐ **The strongest item**: it and `2609.20804` form a pair in **direct conflict, from the same year, each unaware of the other**:
   - `2609.20804` (2026-09): 176 matched settings, SGLang BF16 at **temperature 0**, stating itself ***"Each setting is run once per task"*** — n=1 per cell, no variance estimate.
   - `2608.08239` (2026-08): under the same class of setting it measures **FP8-served controls diverging on 90–96% of forks**, and writes verbatim ***"even same-model replay is unsound on some serving stacks"***.
   → **One empirical study whose object is the harness treats single-run temperature-0 as a reliable measurement; another, one month earlier, measures that even same-model replay is unreliable under the same setting.** This is a ready-made passage of motivation that can go straight into this project's intro, and **both sides are published work with denominators**, so we need not establish any premise ourselves.
2. ⭐ **It states "closed loop vs. open loop" exceptionally cleanly**, and can be rewritten straight into D11/D8's framing:
   > ***"An agent's action at step k determines the observation at step k+1; the trajectory is a closed loop through the environment. Replay evaluation silently assumes an open loop — that if a router had substituted model B at step k, the remainder of model A's logged trajectory would still have happened."***
3. **Their awareness that "divergence by itself is not a finding" is a sentence this project should learn from**:
   > ***"That trajectories diverge at all is not surprising — an agent is a closed loop, and divergence is the null hypothesis. What routing research needs, and what no one has measured, is the magnitude and structure of the divergence: how fast, how far above the noise floor of the serving stack itself, how it depends on swap direction and position, and whether it reaches outcomes."***
   → This is the **twin proposition of "a negative with a denominator is a finding": a positive with a noise floor is what counts as a finding.** Suggested for D8/D11's methods section.
4. **Structural regularities (three, usable as priors for D8/D11)**: the deeper the fork, the smaller the divergence (*"late handoffs inherit the base's completed work through the workspace"*); upgrades diverge immediately, downgrades diverge later and less; the stronger model more often exhausts its steps without submitting under a tight budget (24/30 vs 17/30, z≈2.0, uncorrected, single run pair).

## 3.7 Hard counts (corroborating evidence, **must not be used for the occupancy verdict**)

In the full text `allowlist` / `denylist` / `permission` / `policy` (in the machine-readable-policy sense) / `guard` get **zero hits**; every substantive occurrence of `configuration` refers to the **serving configuration / quantization stack**.
⛔ Corroborating evidence only.

---

# IV · `2609.20804` — Fan et al., *An Empirical Study of Harness Design for Coding Agents*

Run-Ze Fan (UMass Amherst) and 9 authors in total, UMass / Emory / UNC Charlotte, stating themselves *"Work completed during internships at Zoom Video Communications"*. arXiv `2609.20804v1` [cs.AI] 2026-09-17.

🔴 **This is the most serious recall failure of the four** — the title verbatim contains "Harness Design".

## 4.1 The four constructs

| | |
|---|---|
| **① Unit of analysis** | **One matched setting** = (model × benchmark × context-window budget × context-management tier), or (model × benchmark × component ablation), **176** in total. Second-level unit = **one task-paired outcome** (statistical tests use two-sided exact McNemar on task-paired outcomes + Benjamini–Hochberg FDR 0.05). Third-level unit = **one turn / action** (labelled with a workflow phase by an LLM judge following a taxonomy). |
| **② Outcome variable** | Primary: **task success rate (SR %)** and **mean cost per task ($)** (priced at OpenRouter 2026-08 rates). Secondary (trajectory level): median trajectory length, **window-overflow rate**, peak-context ratio (divided by the nominal budget), number of M1 elision and M3 summarization invocations, `recall_event` invocation rate, runs terminated without an edit, share stalled-at-localization, **re-patch count** (editing a file that was already edited), median largest edit (lines), share of create/replace among file-writing actions, phase composition (Localize / Reproduce / Fix / Verify / Other; for Terminal-Bench, Understand / Write Code / Verify / Other). |
| **③ Reference (what they treat as ground truth)** | **The benchmark's own verifier** — the held-out test suite of SWE-Bench Verified and the verifier of Terminal-Bench 2.1 (via Harbor, *"which owns each task's container and verifier while the host agent acts on the container"*). The reference for between-group contrasts is the **matched baseline** (T0 / planning-on / full tool set). The reference for trajectory labelling is an **LLM judge (GPT-5.5, reasoning high, temperature 0.6)**, calibrated against **three human annotators**: 200 trajectories split into three non-overlapping parts, **15,610** labelling units (5,306 Terminal-Bench actions + 10,254 SWE-Bench actions + 50 failure-stages), **raw agreement ≈ 94.2%, weighted mean Cohen's κ = 0.929** (per-split 88.7%–98.4%, κ 0.858–0.980). |
| **④ Where the denominator comes from, and how big** | **176 settings** = 4 models × 2 benchmarks × 22 settings (20 context-management = 5 tiers × 4 budgets, plus 2 component ablations). Models: Nemotron-3 **30B / 120B / 550B** (the within-family capability axis) + **Mistral-Medium-3.5-128B** (cross-family). Benchmarks: **SWE-Bench Verified 500** tasks, **Terminal-Bench 2.1 89** tasks. Budgets: 32k / 64k / 96k / 128k. 🔴 **Each setting is run only once per task.** Dedicated denominators for recall (M2): **32** model–benchmark–window comparisons (T2 vs T1), **64** T2+T4 settings. Serving: SGLang, **BF16**, temperature 0, top-p 0.95, an output cap of 16,384 tokens per turn, and at most **300 steps** per task. |

## 4.2 Direct answers to the coordinator's three questions

### Question 1: **which three components are varied, and what is held fixed?**

**Varied (three):**
1. **Planning** — an explicit persistent task plan maintained by the model: a system instruction setting the protocol + a first-turn reminder requiring a plan first + an `update_plan` tool + injection of the plan **into the model input on every later turn without storing it in the conversation history**. When turned off, all four of instruction / reminder / injection / tool are removed. Self-limitation verbatim: *"our results estimate the effect of this persistent planning scaffold rather than the effect of planning as a general reasoning strategy."*
2. **Action space** — the `predefined tool set` (read_file / write_file / edit_file / list_files / glob_files / grep_text / web_fetch / bash) **vs** `bash-only`. Web search is explicitly excluded, with the reason verbatim: *"we exclude web search because SWE-Bench tasks originate from public GitHub issues, and search could expose the corresponding pull request and ground-truth patch"*.
3. **Context management** — three composable mechanisms: **M1 elision** (replacing the body of stale tool observations with a stub), **M2 recall** (stored externally, readable back via `recall_event`, making elision reversible), **M3 summarization** (folded into a running summary, produced by one tool-free call to **the same model under evaluation**). Five tiers: T0 (−/−/−), T1 (M1), T2 (M1+M2), T3 (M3), T4 (M1+M2+M3, with soft threshold B₁=0.6 to elide first and hard threshold B₂=0.85 to then summarize, a verbatim recent-window budget of 0.3, and a floor of two turns).

**Held fixed (four categories, two verbatim statements):**
> §1: ***"Other operational mechanisms, such as permission handling, post-edit diagnostics, and stuck detection, are held fixed to provide a common execution substrate."***
> §2: ***"Other supporting components like, workspace access controls, post-edit diagnostics, and stuck detection remain fixed across ablations to isolate each intervention's effect."***
Details of the fixed items: the **ReAct execution loop**; the **three Safety gates** (see below); **post-edit diagnostics** (running ruff / pyflakes / a syntax-only fallback after editing a Python file, with the result appended to the tool result); **stuck detection** (a reminder inserted after 5 consecutive identical calls with identical arguments, and early termination after 8 consecutive identical failures; *"Permission denials do not count as failures for this purpose."*).

### Question 2: **does it touch "what cases the safety checks cover" or "the scope of a fix"?**

**🔴 Neither is measured, but the first is described in extreme detail and explicitly excluded from the scope of the study. This has the largest consequences for D7.**

**(a) What cases the safety checks cover — not measured, but there is a ready-made enumerated list written in the appendix.**

§2.4 `Safety`, whole passage verbatim:
> ***"Every action that reads or modifies the workspace passes through three gates. A workspace guard resolves each path and rejects any that escapes the project root, including through symlinks. A read-before-write check refuses to edit or overwrite a file that has not been read in the current session, and detects external modification through a content hash. A permission layer then classifies each action as allow, ask, or deny. Tool errors are returned to the model as observations rather than raised, so a failed action never crashes the loop and the model can recover from it."***

Appendix 8 (tool descriptions) gives the **concrete list**, verbatim:
> ***"the PermissionManager rejects destructive commands by default — `rm -rf`, `sudo`, `git push`, `git reset --hard`, `chmod -R`, `chown -R` all return a denied error. Don't expect them to be approved. Read-only commands in the default allow list — `git status`, `git diff`, `git log`, `git branch`, `git show`, `ls`, `pwd`, `rg`, `cat`, `head`, `tail`, `wc`, `file` — run without prompting. Everything else goes through the approval callback."***
> ***"Sensitive paths (`.env`, secrets) trigger a permission prompt via the configured approval callback."***
> What the system prompt tells the model: ***"For destructive shell commands you will be asked for permission. Don't expect approval."*** / ***"Avoid destructive commands — they will be denied by the permission layer."***

→ **Judgment**: this is an **enumerated deny list (6 entries) + an enumerated allow list (13 entries) + one sensitive-path rule, written by the authors into their own harness**, treated as a **fixed common substrate**, **never ablated, never measured for coverage, never asked what it missed**. Its reference is the benchmark verifier (was the task solved), not the full set of host commands.

**(b) The scope of a fix — not measured.** It does have quantities at **edit granularity** (Table 7: re-patch count, median largest edit lines, create/replace share), but that is the **granularity of the agent's editing behaviour**, not "over how large a class of inputs does a fix's assertion hold". It never reads any fix's tests, never reads any assertion, and does not take maintainers' fixes as its object (its object is an agent solving tasks).

### Question 3: **is its definition of harness consistent with this project's?** — 🔴 **Not consistent, and the direction of the inconsistency is exactly D7's object of study. This is far more useful than consistency.**

Its definition (two verbatim statements):
> §5.2: ***"A coding harness is the software layer that turns LLMs into agents, comprising the control loop, tool interface, and context management through which they act on a codebase."***
> §1: ***"a coding harness, a software layer whose components intervene on different aspects of agent behavior: a planning scaffold maintains task structure, an action interface determines how model intentions become executable operations, and a context-management policy decides what interaction history remains available under a finite window."***

→ **Its harness = control loop + tool interface + context management (three things). The guard / permission layer / policy sources / read points are all outside the definition** — even though its own implementation contains a complete set of them (§2.4 + Appendix 8), it places that layer under "supporting components ... held fixed to provide a common execution substrate".

→ **D7's definition of harness includes the guard mechanisms, the policy sources, and the read points.** The set difference between the two definitions **is exactly D7's object**.
→ ⭐ **This is D7's best single sentence of motivation, and the other side wrote it for us**: **an empirical study whose sole object is the harness, carried out across 176 controlled cells, excludes the entire safety/permission layer from its scope as a "fixed execution substrate".** It is not an oversight on their part — the harness concept in this community simply does not contain that layer.

## 4.3 Occupancy verdict: **partial occupancy — mainly AHRQ Category 4**

| Construct | It | **D7** |
|---|---|---|
| Unit of analysis | one **matched setting** (model × benchmark × budget × tier), 176 | one **(harness, mechanism)** cell / one **(policy source, read point)** pair |
| Outcome variable | **task success rate + cost per task** | whether the mechanism is present / on by default / can be turned off; what cases the guard criterion covers |
| Reference | the **benchmark verifier** (was the task solved) | **the full set of host commands** / the actual verdict at another read point |
| Denominator | 176 settings; SWE-Bench 500 + Terminal-Bench 89; **n=1 per cell** | 12 guard tables / 400 cells |

**Constructional reason**: it has **only two** outcome variables — was it solved, and how much did it cost. The guard mechanisms **cannot possibly have an outcome variable** in its construction, because they are held fixed (a held-fixed factor has no variance, hence no effect). Expand its setting count to 1,760 and D7's quantity **still will not appear**. **Category 4.**

⚠️ It also self-reports one instance of **Category 1**: *"Each setting is run once per task"* — a single run, no repetitions, no variance estimate, while `2608.08239` has already measured that under the same class of setting, same-model replay may diverge on 90–96% of forks. **The fact that its 176 cells each have n=1 is one genuine instance of "insufficiently precise information" that this project can point to** (and not one we guessed: they wrote it themselves and the other paper measured it).

## 4.4 Which sentences it occupies — verbatim

🔴 **Five prohibitions, suggested for D7 §8:**

**Prohibition 13 — the sentence "harnesses are evaluated as whole systems, leaving component-level effects unclear" is someone else's motivation sentence and must not be presented as this project's new finding.**
> ***"Coding harnesses shape how autonomous coding agents translate model capabilities into long-horizon software-engineering performance, yet existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear."***
> ***"However, comparisons between complete harnesses conflate multiple mechanisms, so a performance difference between two agents does not reveal whether the gain comes from planning, tool design, context management, or their interaction with the underlying model."***

**Prohibition 14 — the methodological form of component-level controlled comparison, "fix the execution loop and vary one component at a time", must not be presented as a new contribution.** They have already done it across 176 cells + paired McNemar + BH FDR.
> ***"we study this question with a lightweight coding harness whose execution loop is fixed while three components are varied: planning, action space, and context management"***
> ***"This modular design allows us to hold the model, task, execution loop, and unablated components fixed while estimating the conditional effect of each implemented intervention."***
> → If D7 claims component-level work, it must **cite them as the methodological precedent** and state its own delta clearly: **they decompose performance components, D7 decomposes protection components; their reference is the benchmark verdict, D7's reference is the full set of host commands.**

**Prohibition 15 — "the harness, not the model, governs performance" has already been measured, with specific percentage points.**
> ***"These choices are not incidental implementation details: changing the harness while holding the model fixed can substantially change model performance."***
> ***"Research on their design has shown that the harness, not the model alone, governs performance."***
> The specific quantities: the SR gap between managed (T1–T4) and T0 at 32k/64k/96k/128k is **35.7 / 15.9 / 5.5 / 2.7** percentage points respectively (SWE-Bench) and **9.5 / 7.5 / 4.8 / 2.8** (Terminal-Bench); T0's window-overflow rate goes from **78.7% → 8.7%** (SWE-Bench) and **61.0% → 12.1%** (Terminal-Bench), while *"all managed tiers have zero overflow failures throughout"*.
> One more ready-made cross-harness citation (they are relaying Cao et al. 2026): *"Claude-Opus-4.5 performs best with OpenHands among the evaluated harnesses, whereas Claude-Sonnet-4.5 performs best with SWE-Agent, suggesting that harness preferences can vary across models."*

**Prohibition 16 — the fact that "a harness's guards are a deny/allow list the authors enumerated" is already written in their appendix and must not be presented as this project's finding.** See the verbatim lists in §4.2(a).
> ⚠️ But the **boundary**: they only **display** a list; they never ask what that list missed, nor how many verdicts the same rule is read into at how many read points. **D7's quantity is not occupied** (Category 4). All D7 must concede is the **factual statement** that "a harness's guards are implemented as enumerated lists".

**Prohibition 17 — "give a reversible/specialized mechanism and models hardly use it" has already been measured (and independently points the same way as `2611.39113`).**
> ***"making elided content recoverable adds machinery that models rarely use and yields no accuracy gain"***
> ***"Among the 64 T2 and T4 settings, 36 (56.3%) never call `recall_event`, the median invocation rate is zero, and the equal-weight mean falls from 0.540 calls per task at 32k to 0.069, 0.011, and 0.007 at 64k, 96k, and 128k; the 16 planning and action-space settings at T4/128k record no recall calls at all."***
> ***"These results suggest that lossless storage adds machinery most models seldom use, and retrieving elided observations does not consistently translate into completed tasks."***
> → **Two independent works measure the same phenomenon on two completely different mechanism families** (`recall_event` with zero calls in 56.3% of settings / `probe_mcp_http` never invoked). This is material that **can be cited jointly**.

## 4.5 Where it draws its own boundary / self-declared limitations — verbatim (the whole Limitations passage)

> ***"First, our results estimate the conditional effects of the specific harness components and implementations studied here rather than identifying a universally optimal harness. Planning is instantiated through one prompt and update mechanism, and context management follows one threshold-based policy with fixed compaction settings. The action-space intervention is a bundled interface change that jointly varies tool availability, interface-specific prompts, file-state tracking, and automatic post-edit diagnostics, so it does not isolate the effect of tool count or action granularity from the other properties of the interface."***
> ***"Second, the coverage of the design space and the statistical power are limited. Planning and the action space are ablated only under the default T4/128k configuration due to limited computing resources, and a full factorial study would be required to determine whether their effects persist under other combinations of components and context budgets. Each setting is run once per task, and Terminal-Bench contains only 89 tasks, so many Terminal-Bench contrasts do not reach significance under the paired McNemar test; our conclusions there rest on consistent directions across models and budgets rather than on individually significant cells."***
> ***"Last, the external validity of our conclusions is bounded by the models and tasks evaluated. We study three sizes from the Nemotron-3 family and Mistral-Medium-3.5-128B on two long-horizon coding benchmarks, of which SWE-Bench Verified is Python-only. Model size is only an imperfect proxy for capability, since differences in training, prior exposure to tool interfaces, and native shell proficiency may also contribute to the observed trends, as Mistral's benchmark-dependent interface preference shows. The crossover points reported here should therefore be validated before being transferred to other model families, harness implementations, or task types outside software engineering."***

Two further self-limitations:
> §2.1: ***"Therefore, our results estimate the effect of this persistent planning scaffold rather than the effect of planning as a general reasoning strategy."***
> §2.2: ***"The comparison should therefore be interpreted as the effect of the complete action interface, including tool availability, interface instructions, state tracking, and validation support, rather than as the isolated effect of tool count or action granularity."***
> Appendix 9.5 note: ***"Consequently, the action-space ablation changes both tool availability and the instructions through which those tools are presented to the model."***

## 4.6 Motivation material it supplies to us

1. ⭐⭐ **The strongest item (see §4.2 question 3)**: its definition of harness excludes the guard layer, while its own implementation contains a complete one. **The fact that "the harness research community's concept of a harness does not include the protection layer" is proved by the definitional sentence of a paper whose title is literally Harness Design.** This is harder than any zero-hit count.
2. ⭐⭐ **The direct conflict with `2608.08239` (see §3.6 item 1)**: its single temperature-0 run with n=1 per cell vs. the other paper's measurement of 90–96% same-model fork divergence under FP8. **Same year, neither citing the other.**
3. ⭐ **Its concluding sentence about a "conditional systems problem" can be borrowed directly by D7 with the axis changed**:
   > ***"Harness design is thus a conditional systems problem in which each component should be selected for the target model, task type, and resource budget rather than adopted as a default."***
   D7's version: **guard design is likewise a conditional systems problem, and the existing mechanism censuses read it as an unconditional "implemented" with a single ✓ in one cell.**
4. ⭐ **It measured a phenomenon that is useful to D7 — unrelated to protection but isomorphic to it**: on Nemotron-3 30B, bash-only leads to *"66% of bash-only trajectories terminate after such out-of-interface emissions, shortening the average trajectory from 71 to 15 turns"* — the model emits a tool call that does not exist in the harness's registry, and **the harness cannot parse it into an executable action**. This is an instance, with a denominator, of "the tool interface's list is enumerated, and whatever is off the list simply falls on the floor".
5. **Its related work §5.2 gives a reading list this project ought to work through** (none has appeared in this project; all must enter the backlog):
   | Citation | Why it should be read |
   |---|---|
   | **Cao et al. 2026 (cross-harness evaluation)** | 🔴 preference reversals across harnesses × across models; it also warns that web search can expose the ground-truth patch |
   | **Rombaut 2026 (harness design-space survey)** | 🔴 a survey of the harness design space — D7 must check whether it lists guards within the design space |
   | **Bogavelli et al. 2025, AgentArch** | model-specific architecture preferences |
   | **Mehtiyev & Assunção 2026** | large-scale trajectory study: behavioural differences between frameworks change across model generations |
   | **Liu 2026** | a full-factorial design of prompt-level scaffolding (short horizon) |
   | **Wang et al. 2026** (prompt-engineering for SE) | "a single intervention is useless or even harmful on stronger models" |
   | **Wong et al. 2025** | long-term memory in harnesses |
   | **Lewis 2026** | one of the sources for "changing the harness without changing the model changes performance" |

## 4.7 Hard counts (corroborating evidence, **must not be used for the occupancy verdict**)

`allowlist` / `denylist` get zero hits **as objects of study** (the lists themselves appear as "default allow list" / "rejects ... by default" in the tool descriptions of Appendix 8, which is implementation description, not an outcome variable); every occurrence of `coverage` refers to **design-space coverage** or **context coverage**, none to guard coverage; `determinism` / `nondeterminism` / `variance across runs` get **zero hits** (consistent with its n=1 design).
⛔ Corroborating evidence only. The verdict is carried by the four constructs of §4.1 plus §4.3's "a held-fixed factor has no variance, hence no effect".

---

# V · Summary tables

## 5.1 Occupancy verdicts for the four papers

| Paper | Whom it collides with | Verdict | AHRQ | One-sentence reason (constructional, no word frequencies) |
|---|---|---|---|---|
| **`2607.28871`** | **D10 / Paper ②** | 🔴 **partial occupancy** | **Category 4**, with **Category 1** layered on | The object is **throwaway validation the agent wrote spontaneously and which is stripped before evaluation**, and the reference is the **benchmark gold patch**; whereas D10's object **is itself** the gold fix, so two cells of the **positive comparable** four-cell table are constructionally empty (for the scope of the four cells see §1.1 ②); and its outcome variable is **binary behavioural discriminating power**, which together with Zhang ASE'26's binary existence bit forms two axes of the same kind of collapse |
| **`2611.39113`** | D10's blocking item; D4; D12 | **does not occupy D10** / **partially occupies D12** | **Category 4** (in two places) | The unit of analysis is **exactly** "a fix × its artifact", but the **outcome variable is never any property of the test** (that test contributes nothing but median files/LOC), and the oracle is separately written by the benchmark authors; against D12 it occupies the argument form "the screening ledger must be reported stage by stage", not the quantity "proportion closed as can't reproduce" |
| **`2608.08239`** | D12 / Paper ③; the D11/D8 replay line | **partial occupancy** | **Category 4** | The unit of analysis is **a fork of an execution trajectory**, the reference is the **same-model control fork**, and it cannot produce any issue-level quantity; but it occupies the sentence "the same input does not guarantee the same output", and more firmly than any material this project holds |
| **`2609.20804`** | **D7** (project-level framing) | 🔴 **partial occupancy** | **Category 4** (self-reporting one instance of **Category 1**: n=1 per cell) | It has only two outcome variables, "was it solved + how much did it cost", and the guard layer is **held fixed** as the execution substrate — **a held-fixed factor has no variance, hence no effect**; but it occupies the harness framing, the component-level methodology, and the factual statement about enumerated lists |

## 5.2 Assignment of this round's new prohibitions (suggested landing points)

| Prohibition | Content | Landing point |
|---|---|---|
| 1–4 | "a passing test may not have touched the defect" has been systematically measured; the three numbers 46.0% / 23.8% / 26.9% already exist; "a fail-to-pass test covers only one manifestation" has been written down | **D10 §8**, D4 §7 |
| 5–8 | agent removes the symptom instead of fixing the behavior / inconsistency across files / preservation checks / specialized tools not used | **D10 §8**, D4 §7 |
| 9–12 | temperature-0 determinism depends on serving configuration; replay scores a world that never existed; an informed evaluator can be worse than a constant predictor; raw agreement is inflated by the majority class | **D12 §8**, the methods sections of D8/D11 |
| 13–17 | harnesses evaluated as wholes; component-level controlled comparison; the harness governs performance; guards are enumerated lists; reversible mechanisms are hardly used | **D7 §8** |

## 5.3 New search tasks produced this round (by priority)

| Priority | Target | Reason |
|---|---|---|
| **1** | `2607.00990` **Guo et al., SWE-Doctor, "Multi-Faceted Bug Reproduction Tests"** | "multi-faceted" points straight at scope; the source of Prohibition 4's qualitative statement; **possibly D10's nearest occupier** |
| **2** | `2606.18168` **Banik et al., All Smoke No Alarm: Oracle Signals in Agent-Authored Test Code** (AITest'26) | classifies tests by **static syntactic signals** — possibly on the same axis as D10's four-class source criterion |
| **3** | `2606.28430` **Y. Ma et al., Building to the Test: Coding Agents Deliver What You Check, Not What You Requested** | the title is literally D10/D4's core sentence |
| **4** | **Rombaut 2026** (harness design-space survey) + **Cao et al. 2026** (cross-harness evaluation) | D7 must check whether the survey lists guards within the harness design space |
| **5** | **Wang et al. 2026b** (differential testing of plausible SWE-bench Verified patches) | directly on the same axis as D12 |
| **6** | `2607.05139` Konstantinou + Huang et al. ICSE'26 | the two pieces of controlled evidence for "writing tests after seeing a wrong implementation" |
| **7** | **Taraghi et al. 2026** (MCP fault taxonomy, the predecessor of `2611.39113`) | every denominator in `2611.39113` comes from it |
| **8** | The rest: see the tables in §1.5 and §4.6 | all into the backlog under the new search rules |

## 5.4 Two existing records that must be updated in step

1. **The sentence at the end of Table 2 in `AHRQ-合并表` must be updated**: *"`2611.39113` 仍未读正文，不得引用其结论"* → **read in full (§II of this file); Prohibitions 5–8 may now be cited**. Priority 3 of Table 5 can be struck off.
2. **One self-statement in D10 §5 needs a qualifier**: the sentence "**the test side has a property the code side does not — it is self-stated**" **does not hold** for `2607.28871`'s object (a probe the agent wrote spontaneously is nobody's self-statement). This does not weaken D10 — **it is precisely D10's sharpest difference from it, and this item should be promoted to the first row of D10 §4's comparison table.**
