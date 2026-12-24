# Paper 4: verbatim quote index and reading levels

**This one index is shared by both language versions of Paper 4.** Both versions cite conclusions and short phrases only; the precise quotes all live here. Quotes are English in both; reading levels are stated per source.

**How to read.** Each entry gives the **identifier**, the **load-bearing verbatim quote**, the **reading level**, and **the qualification that must travel with any citation**.
`✓ full text, first-hand` means full text, first-hand in this project. `◐ read to a judgeable level` means the sections carrying the unit of analysis, outcome variable, referent and counting base were read verbatim. `✗ not obtained` means not obtained in this project; the bibliographic record comes from one of the two source drafts and is **not independently verified here**.

> ⚠️ **This index holds only verbatim material from other people's published work.** This project's own pilot evidence stays in `../15-measurements/PAPER4-pilot-report.md`, and the first-hand raw material (commit hashes, line numbers, issue numbers) stays in appendix A of each proposal.

---

## 1 · What the studied objects wrote themselves (first-hand diffs / issues / comments)

**qwen-code `87270610a7` (#11049, 2026-09-05), commit message, three sentences, the starting point of Paper 4:**

> *"`determineProvider()` has no Cerebras branch, so `api.cerebras.ai` falls through to the default provider, which ships the field verbatim — every multi-turn request that replays a thinking turn fails with `400 status code (no body)`."*
>
> *"The strip helper moves from `mistral.ts` to the shared `provider/utils.ts` **unchanged**."*
>
> *"Detection is hostname-only: Cerebras serves third-party model names (qwen-3.8-27b, gpt-oss-120b, llama-\*), so a model-name fallback would misroute other providers' models."*

【✓ first-hand diff】All three sentences sit in one commit message. The second evidences the generalized action; the third evidences a correct, explicitly-reasoned condition that nonetheless stayed per-provider.

**qwen-code `762f603e9` (#3729, 2026-04-29), test comment:** *"The provider must always send the field."* 【✓ first-hand diff】

**qwen-code `7910a5bd4` (#3882, 2026-05-09), comment:** *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."* 【✓ first-hand diff】

**opencode `195158c34c` (#48843, 2026-09-13), the assertions of the second fix:** `export const valid = /^[A-Za-z0-9]{9}$/`; test assertions `calls.forEach((id) => expect(id).toMatch(/^[A-Za-z0-9]{9}$/))`, `expect(new Set(calls).size).toBe(ids.length)`, `expect(results).toEqual(calls.toReversed())`. 【✓ first-hand diff】

**goose `3fbea00fd4` (2026-09-28), commit title:** *"fix(security): remediate GHSA-6mg9-3cvh-9939 (#12537)"*.
⚠️ **Mandatory qualification**: the advisory id returns 404 from both the repository and the global advisory API, so **the advisory is unverified**; the second leg of this timeline rests on the commit message alone. 【✓ first-hand diff; advisory unverified】

**cline issue #8714, third comment (`aiuax`, 2026-01-19T20:00:04Z):**

> *"An update: I also raised this issue with Venice.ai, and they've added support for the `developer` role for those models. As a result, **you'll no longer be able to reproduce this specific issue** with these models on their completion endpoint."*

【✓ first-hand, comment API】The second comment on the same issue (`github-actions[bot]`, 2026-01-17T23:50:35Z) quotes this code: `["o1","o3","o4","gpt-5"].some((prefix) => modelId.includes(prefix))`. At close, `state_reason = completed`, and none of the 12 timeline events is a linked PR.

---

## 2 · Load-bearing verbatim text from outside literature

### L1 · arXiv **2610.04921**, *Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild*

Self-stated scope:
> *"the first empirical study to systematically investigate the test adequacy of harness in real-world agentic systems"*
> *"The generality of our findings can be scoped to our studied agents."*

Definition: LLM-dependent harness = harness code with a data or control dependency on model output.

🔴 **The two load-bearing sentences in §4.2 of Paper 4 (the benchmark's inclusion criteria):**
> *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*
> *"we retain only bugs that cannot be exposed by any test in the buggy revision"*

🔴 **The rule newly obtained this round for §4.2 of Paper 4, which classes the event Paper 4 sets out to measure as a false positive (§8.1):**
> *"Manual review identified typical false positives arising from fixtures that violated production-side agent-harness contracts or **assertions that assumed unsupported behavior**. ... fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and **must not demand behavior beyond existing contracts**."*

Its two false-positive instances, verbatim, which must be quoted alongside the sentence above:
> *"one test omitted a required command field from a tool-call payload but expected an undocumented fallback; another passed a bracketed IP literal to a helper whose caller supplies normalized hostnames."*

⚠️ **The difference must be stated**: its false-positive instances are both assertions with no documentary basis, whereas Paper 4's obligations come from upstream documentation and protocol specifications. The two overlap without being the same, and the overlap is this: under that accounting, the event Paper 4 sets out to measure would be recorded as a false positive.

🔴 **The blinding protocol Paper 4 reuses in §4.3 rather than invents (§7):**
> *"we provide each technique with the buggy location (e.g., the functions or classes where the developer-submitted patch occurs) as the target code for test generation, **but without exposing the patch, bug description, or fixed-side implementation**."*

Its contracts come from the implementation rather than from upstream documentation (§6):
> *"...requires relevant code context to show how these harness contracts are implemented in agent codebase."*

Its bug-detection criterion (§8.1):
> *"A bug is considered plausibly detected only if the generated test fails on the buggy version but passes on the fixed version."*

Construction facts: H-Bench = 250 historical defects (Python 140 / TypeScript 110, 10 systems); the 100 functions per codebase in §8.2 were chosen to control cost; cost comparison $1.80 vs $10.84 per bug.
【✓ **full text, first-hand**: §3–§5, §6–§7, §8, §9, 2026-12-12】

### L5 · arXiv **2607.15684**, *Understanding Agent-Reactive Bugs at the Model-Harness Boundary*

> *"Accepted harness PRs mitigate AR bugs through **validation, tolerant parsing, prompt steering, registry checks, and runtime guards**."*
> *"many AR bugs manifest as silent errors without well-defined test oracles, which makes detection difficult."*
> Self-stated scope: *"We cannot validate how users and developers detect, locate, and fix bugs without such information."*

Construction facts: unit = one bug report; 255 manually labelled reports; outcome variable = a classification of symptom × triggering behaviour plus whether the fix lands on the harness side or the model side (binary); the terminal variable stops at "a merged harness PR exists" (62 of them).
【✓ full text, first-hand】
**Paper 4 cites it for**: the end of §3, where all five mitigation pattern names are actions; and the ◐ in the "looks at historical fixes" column of §4.1.

### L6 · arXiv **2611.39113**, *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*

🔴 **The two sentences carrying the end of §3 and §5 of Paper 4:**
> *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*
> *"Nineteen patterns occur once and 30 occur at most twice."* (and in the same place: *"half of the patterns have at most two observations"*)

Object boundary: excludes *"repositories that use MCP solely as a client, proxy, framework, or in tests"*.
Two further claims Paper 4 cedes: *"Removing the symptom instead of repairing the behavior."*; *"A patch can satisfy incomplete tests while failing to restore the behavior required by the original issue, a longstanding concern in automated program repair."*
Construction facts: the Phase I unit = one verified issue–repair record; 221 fix-bearing issues → 197 localizable repairs; 10 groups × 60 action patterns; prevalence disclaimed twice.
【✓ full text, first-hand in this project (30,808 words; see `../10-literature/fulltext-four-missed-papers-2026-12-12.md` §2)】

### L7 · arXiv **2607.28871**, *Validation Evidence in LLM Repair Agents*

🔴 **The sentence Paper 4 stands on in §4.2:**
> *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is **incomplete** or where **multiple valid fixes** exist."*

Two more:
> *"The gap between 'the agent ran a test' and 'the test targeted the defect' remains unmeasured."*
> *"A valid fail-to-pass test is still not a complete oracle: it can cover a single manifestation of the issue and steer repair toward a partial patch (Guo et al., 2026)."*

Construction facts: G = *"the buggy code with the benchmark's gold patch applied"*; all four comparable evidence roles are defined by pass/fail on (B, G), so **Paper 4's object is itself G, and the four cells collapse to two**.
【◐ read to a judgeable level, first-hand in this project】

### L8 · arXiv **2607.00990**, *SWE-Doctor* (multi-faceted bug reproduction tests)

> *"We define each requirement as an observable behavior **stated in the issue report** that a correct patch should satisfy, such as an expected output, an exception condition, or a compatibility requirement."*

【✓ full text, first-hand】
**Paper 4 cites it for**: the ◐ in the fourth column of §4.1, and the point in §4.2 that facets come from the issue report, while a provider nobody has yet run into appears in no issue at all.

### L9 · arXiv **2608.08239**, *The Replay Gap*

🔴 **The sentence that saves Paper 4 one self-validation, in §7.3:**
> *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly — so environment reconstruction error is not a plausible source of the divergence we report"*

Noise floor (both forms are verbatim; the two proposals cite the first, shorter form):
> *"so even same-model replay is unsound on some serving stacks"* (§1, contribution 4)
> *"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."* (§4.4)
> *"Replay evaluation is structurally unable to observe any of these events, because none of them exist on the logged trajectory."*

⚠️ **Mandatory qualification, written by the authors themselves:**
> *"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."*

One more sentence that **must not be misquoted**: the abstract's *"leaving only 3% of replayed states valid"* covers one arm only, up-direction swap@early, n=88; the contributions section says 3–8%; the valid fraction across all swap arms is **3.2%–39.4%**. **Correct form: about 3% on the early-swap arm, 3–39% across all swap arms.**
【✓ full text, first-hand】

### L10 · arXiv **2609.20804**, *An Empirical Study of Harness Design for Coding Agents*

Its definition of harness, which excludes the guard layer:
> *"A coding harness is the software layer that turns LLMs into agents, comprising the control loop, tool interface, and context management"*

🔴 **The self-stated scope limit that §4.2 of Paper 4 uses:**
> *"Other operational mechanisms, such as permission handling, post-edit diagnostics, and stuck detection, are **held fixed to provide a common execution substrate**."*

One more sentence Paper 4 cedes: *"existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear"*.
One precision limit it reports on itself: *"Each setting is run once per task"* (176 controlled cells, n=1 per cell, no variance estimate).
【✓ full text, first-hand】

### L11 · arXiv **2610.24545**, *When Code Becomes an LLM Call* (contract adequacy at call sites)

> *"The distance between **82% and 5.3%** is the central result of this study"*
> *"**Measure adequacy, not presence. Guard counts are a poor proxy for protection.**"*
> *"without the sanitizer that an earlier XSS fix added to two sibling renderers"*
> Self-stated snapshot: *"analyzed at **one commit each**"*; on its reference standard: *"a **normative reconstruction**"*

Construction facts: 496 call sites / 40 agentic systems / 13.4 MLOC; 17,428 manual judgements.
【✓ full text, first-hand】
**Paper 4 cites it for**: the claims ceded in §3 (a check present is not a check holding; one fix misses sibling paths); the ◐ in the third column of §4.1; and the point in §4.2 that it is a snapshot, so "was the condition later still sufficient" has no estimator in its design.

### L12 · arXiv **2604.08906** (ASE'26, DOI 10.1145/3832783.3834378)

> *"our goal is **taxonomy construction rather than prevalence estimation**"*
> *"we determined the affected conceptual components based on the functionality of the modified code and **checked if each bug fix had corresponding test cases**."*
> *"Developers include tests more often for Orchestration than Intelligence (66% vs. 47%), **leaving the most bug-prone layer undervalidated**."*

Construction facts: 820 → 501 manually verified → **409** fixed defects; κ > 0.89; six person-months of manual work.
【✓ full text, first-hand】

### L13 · arXiv **2505.20749**, *AgentIssue-Bench*

🔴 **The world-level limit used in §7.3 of Paper 4:**
> *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) **may have changed since the issue was reported, making it impossible to reproduce the same failure**"*

One more: *"(i) The nondeterminism of LLMs leads to unstable model outputs"*. First inclusion criterion: *"The issue has been closed with a developer-committed patch to address the issue"*. Scale: 18 systems, 201 issues → 50 tasks, roughly 500 person-hours.
【◐ read to a judgeable level, first-hand in this project】
⚠️ **Correct phrasing**: this is a fact about the world, not a fact about our effort budget. The study is runnable, the runnable part is a subset, and the size of that subset is itself a result.

### L15 · Yin et al., *How Do Fixes Become Bugs?*, FSE'11

The source of the definition for the outcome variable "a fix was later fixed again"; 970 + 320 manual adjudications. 【✓ full text, first-hand】
**Paper 4 cites it for**: §5, on the conditions under which this proxy fails, and §8.

### L18 · arXiv **2606.18168**, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*

> *"test file counts substantially overestimate verification strength"*
> Self-stated threat: *"Our regex-based taxonomy classifies syntactic oracle signals in patch diffs, not complete source files"*

Construction facts: 86,156 cumulative test-file patches / 33,596 agent PRs / 2,807 repositories / five agents; **the diff on the production-code side is discarded in the pipeline**.
【✓ full text, first-hand】

### L2 · arXiv **2606.06324**, *From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws*

🔴 **The sentence carrying the end of §3 and §5 of Paper 4 (currently the largest instance of the same phenomenon, taken from the public supplementary material `docs/motivation_study.md`):**
> *"To identify repair strategies, the study selects **13,238 harness-related issues linked to concrete fixing commits or pull requests**. Two authors inspect issue descriptions **and associated code changes**, then use card sorting to group modifications with **similar targets and behavioral effects**."*

🔴 **The only place a condition appears is the memory record in §III-D, and it is free text (the proposals quote this sentence only):**
> *"Each memory record contains the flaw record, implicated harness layers, repair specification, diff summary, results from pre-validation check and validation set assessment, the validation tasks that regressed, and **a natural language description of the task conditions under which the repair applies or does not apply**."*

The three field groups of its repair specification, none of which is an applicability precondition:
> *"(a) **Target and scope** binds the specification to a concrete flaw record, its implicated harness layers, selected repair operators, and representative diagnosis records."*
> *"(b) **Edit constraints** bind the operators' editable resource template to concrete harness artifacts in the target implementation, while listing forbidden artifacts."*
> *"(c) **Required behavior** ... describes the harness behavior that **must hold after** applying the candidate change."*

Ceded to it as established, and directly citable by Paper 4 (§VI):
> *"For example, a lifecycle repair that preserves partial work can also change the evidence available to verification and **the conditions under which finalization should be accepted**."*

How Paper 4's whole object is treated there (§RQ4):
> *"Apart from **minimal model-provider compatibility handling required to execute the target APIs**, no target-model-specific harness repair is performed."*

⚠️ **Three usage limits:**
1. **The full text has no Threats to Validity, Limitations or Future Work section of any kind.** The only citable self-limitation is *"**As an early effort to study agent harness reliability**, this work highlights the value of aligning runtime trajectories with harness implementations..."* (§VIII). **The rule that an author's own statement beats word counts cannot be applied to L2; its components have to be laid out instead.**
2. **The full text contains no *specification consolidation* step.** What *Harness Flaw Consolidation* (§III-B 2) merges is **diagnoses**; its index key is the implicated harness layer and its criterion is root cause plus supporting evidence. That is a different thing from the repair specification, and the two must not be named together.
3. **Artifact-level facts serve only as supporting evidence in an appendix, and carry two qualifications.** In the published `main` branch, the fields of `OperatorDefinition` are `family / summary / target_defect_classes / target_metrics / regression_risks / static_checks / rollback_conditions / *_allowed_paths / validation_thresholds`, with no entry for when the action should take effect; among the keys of `build_memory_entry()` the closest are `improved_ids` / `regressed_ids` (a list of task ids). First qualification: **we cannot verify that this is the version that produced the paper's results.** Second qualification: this mismatch between the prose and the artefact **must not be written as an accusation against the authors**.

Construction facts: TCR on a held-out split, averaged over three independent runs, +6.3% to +18.4%; RQ2 diagnosis accuracy on five dimensions, Fleiss' κ 0.73–0.80, 80 trajectories; 710 sampled tasks across four benchmarks; motivational study = 30 systems / about 57,780 development records / 26,174 harness-related (45.3%) / 13,238 linked to a concrete fixing commit or PR; classifier audit on 300 records, precision 97% / recall 94%.
【✓ **full text, first-hand, plus the public artefact, first-hand**, 2026-12-12】

### L3 · arXiv **2610.04658**, *RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair*

🔴 **The only ✓ in the whole "split into two halves" column of §4.1 of Paper 4, and it rests on these three places:**
> The L2 representation: *"Details such as dependency versions, configuration requirements, API assumptions, and workflow structure are kept **only when they determine whether the strategy applies**."*
> The L3 representation: *"The pattern removes repository-specific identifiers and implementation details while preserving the general failure mechanism, diagnostic signals, artifact roles, repair principles, **applicability conditions**, and historically observed follow-on problems."*
> The retrieval gate (§3.3 / Appendix B.1.3): *"Because semantic similarity does not guarantee applicability, an LLM further compares each candidate with the target evidence and retains only experience whose failure mechanism, **repair conditions, and assumptions** match the target."*

Its L3 prompt template lists the condition as the third of nine required outputs, and adds a separate field for the source of evidence:
> *"Each pattern should contain: - failure type and generalized failure pattern; - underlying failure mechanism; - **applicability conditions**; - observable diagnostic signals; - generalized repair approach; - ordered repair steps; - verification guidance; - **supporting historical evidence**; and - relevant dependent or follow-on changes."*

🔴 **The ground truth for the fourth kind of collapse in §4.2 of Paper 4, which is genuinely external, so "using a patch to check a patch" is not an available objection:**
> *"Each generated patch is applied to the failing revision and evaluated by rerunning the complete GitHub Actions workflow; **an instance is resolved only if the workflow passes**."*

🔴 **The sentence whose authorship Paper 4 cedes, in §5:**
> *"**Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository.**"* (Appendix B.1.4)

Another ceded claim:
> *"A concrete repair record preserves implementation details, but these details may not transfer when repositories use different files, symbols, dependencies, or code structures."*

Abstraction fidelity is written as a design constraint and never measured:
> *"The higher-level representations must remain supported by the lower-level repair evidence and do not introduce new repair information."* (§3.2)

Construction facts: the only measurement touching the abstraction levels is Pass@1 (L1 26.0% → L1+L2 28.0% → L1+L2+L3 30.5%, Δ +4.5 pp, on a fixed 200-instance subset); CI-Repair-Bench = 565 PR-level CI repairs / 101 repositories / 12 failure categories → 157 historical records + 408 evaluation targets; the full text contains no manual labelling, no inter-annotator agreement and no fidelity metric. Self-stated priority: *"To our knowledge, it is the first approach to reconstruct and reuse problem-level repair experience from multi-commit CI histories."*
⚠️ **Paper 4 can close this one only on the ground that its outcome variable is structurally indecomposable, never on the ground that its ground truth is weaker.**
【✓ **full text, first-hand, including all appendices and the three prompt templates**, 2026-12-12】

### Other works Paper 4 cites as established fact (full text, first-hand)

- **arXiv 2606.28430**, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested*: "the agent delivers what you check" has already been named and demonstrated; self-limitation *"Prevalence remains an open question across other agents, signals, and model families."*
- **arXiv 2608.08413** (Tangent, ASE'26): future work, verbatim, *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*. **Paper 4 is one instance of that suggestion, not its author.**
- **IEEE Software**, *All Green, Still Broken*: *"touching a test is not the same as adding the right one"*; *"It does not show whether that test sits where the defect can return."*
- **arXiv 2609.31288** (model-retirement migration): hard-coded model identifiers account for 94%; the reference standard is three providers' official retirement announcements and dates, a genuinely external calendar.
- **arXiv 2609.37864**, *AgentBug-Smith*: real issue–patch pairs, executable harness cases, skill distillation, and evaluation on unseen repositories.
- **arXiv 2604.17699**, *SelfHeal*: repair patterns together with rules that carry applicability conditions. 【◐ full text in an earlier round; not re-read this round】

---

## 3 · 🔴 Works whose full text this project has not obtained: every verdict stays conditional

> **This project's hard rule: whether a neighbouring work has already answered one of our questions can be established only on the full text.** For the entries below, the bibliographic record comes from the two source drafts, and **this project has not independently verified the authors, venues or years**. The proposals therefore describe them with hedges ("reports", "proposes", "as described") and **never write "it does not cover X"**.

| Ledger no. | Identifier (as given in the source draft) | Why it matters | Level in this project |
|---|---|---|---|
| **L4** | arXiv **2609.20625**, *Chronicle: Cut-Point Replay for Regression Testing of LLM Agents* | **The nearest neighbour to Paper 4's runtime-side approach** (replaying recorded events at a chosen uncertainty boundary, generating regression tests, evaluating with mutation). Paper 4 must either align with it or write its own step as reuse | **✗ full text not obtained** |
| **L14** | He Ye, Matias Martinez, Martin Monperrus, *Automated Patch Assessment for Program Repair at Scale*, EMSE, DOI 10.1007/s10664-020-09920-w | §2 / §4.2 / §5 of Paper 4 use it as the standard approach for generating preserving tests from a reference implementation to judge overfitting; it is the third named object in §5 | **✗ full text not obtained** |
| **L20** | arXiv **2606.10388**, *Right Family, Wrong Skill: Evaluating Risk Exposure in Agent Skill Retrieval* | One of the two ✓ in the column "move it into a reusable description, then see what was lost": conflicts between conditions and contracts across similar skills | **✗ full text not obtained** |
| **L21** | arXiv **2604.10345** (Argus, rationale recovery); arXiv **2510.04494** (NaturalEdit, semantic loss in natural-language representations); Getafix (2019) | As above, the other ✓: rationale coverage, unsupported additions, and the semantic loss and context constraints of natural-language representations | **✗ full text not obtained** |
| **L22** | arXiv **2506.10484**, *ExpeRepair* | Using concrete cases and abstract experience together has already been done, so Paper 4 must not present it as a new method | **✗ full text not obtained** |
| **L23** | Hongwei Li, Yongjun Wang, *Big Data and Cognitive Computing* 10(2):60, DOI 10.3390/bdcc10020060 | Cause-indexed repair patterns, plus static issue context, natural-language suggestions and human evaluation | **✗ full text not obtained** |

> **Note on the numbering**: the L numbers in this file **have gaps; there is no L16, L17 or L19**. The gaps come from three candidates deleted during the evidence work. They are **not renumbered**, because the proposals and the other quote indexes already cross-reference the current numbers, and a missing number does not stand for missing content.

**Combined consequence**: L2 and L3 were read in full this round (see the previous section), and the clearing of the third, **L6 (arXiv 2611.39113)**, is recorded in the quote index of Paper 1, so **all three blocking items are now cleared**; the full text is still missing for L4, L14, L20, L21, L22 and L23. Of these, **L20 and L21 have the highest priority**: in the comparison-table column "was the relocation you looked at carried out by the maintainer", they are the only two ◐, and that column is where Paper 4 lands. Under this project's rule, nothing is written about what any of these works fails to do.

---

## 4 · Bibliographic corrections (those relevant to this paper; they must be reconciled when the master bibliography is assembled)

Per `../10-literature/bibliography-corrections-2026-12-12.md`:

1. The final manually labelled corpus of Tangent (2608.08413) is **12 projects**; 164 is the output of an intermediate step. Phase 4 adds a further gate, *"at least 20 test modules"*.
2. The real title of Bailey & Cadar ICST'25 is ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade***.
3. *Works For Me!* is **MSR 2014**, not ICSM 2014, and it and the Rahman et al. **EMSE 2022** paper are two different papers that must not be merged into one citation.

**One discipline carried over** (a lesson this project already paid for): when quoting a number, record which pipeline step produced it, whether its categories are exhaustive, and what load its original sentence carries in the argument.
