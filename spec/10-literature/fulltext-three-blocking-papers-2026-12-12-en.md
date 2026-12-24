# Full-text verification and occupancy verdicts for the three blocking items

**2026-12-12.** Blocking items 1–3 (Appendix D, items 1/2/3) that stand before Paper ④ (`../05-proposal/PAPER4-repair-generalization-zh.md`) can be written.
Everything this round was read out of the **arXiv HTML full text**, plus the **supplementary material and source code (read-only, not executed)** in HarnessFix's public artifact repository.

**Evidence protocol.** The arXiv API metadata of all three papers has been verified first-hand (identifier, title, authors, date, class), so **the bibliographic record is no longer "the draft's bibliography"**: the "provenance" column of ledger entries L1/L2/L3 can be changed to "this project, first-hand".

| Ledger id | Identifier | Title (API, first-hand) | Authors (API, first-hand) | Date | Class | Reading level this round |
|---|---|---|---|---|---|---|
| L1 | arXiv 2610.04921v1 | *Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild* | Yifan Xiong, Jingyi Ge, Zhenpeng Chen, Yiling Lou | 2026-10-04 | cs.SE (primary), cs.AI | **§6–§7 read in full, first-hand** (§8.1/§8.2/§9 re-checked along with them) |
| L2 | arXiv 2606.06324v2 | *From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws* | Mengzhuo Chen, Junjie Wang, Zhe Liu, Yawen Wang, Haiming Zheng, Qing Wang | v1 2026-06-04 / v2 2026-07-02 | cs.SE (primary), cs.MA | **read in full, first-hand + artifact first-hand** |
| L3 | arXiv 2610.04658v1 | *RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair* | Rabeya Khatun Muna, Muhammad Ahasanuzzaman, Nakhla Rafi, Yisen Xu, Jinqiu Yang, Tse-Hsun Chen | 2026-10-03 | cs.SE (primary), cs.AI | **read in full, first-hand (including every appendix and the prompt templates)** |

> **Safety protocol.** Only public arXiv HTML and public GitHub pages were read; **no code shipped with any of the papers was executed and no dependency was installed**; the downloads went to `/tmp/p4-fulltext-a|b|c` and `/tmp/p4-hfix-site` respectively, the conversion scripts were kept separately in `/tmp/p4-tools` and run with `python3 -I`; no author or maintainer was contacted; no live API or historical CI record was obtained, and none is claimed.

> **Numbering note (added 2026-12-12)**: the "Question N" numbering in §2 (L2) and §3 (L3) **both skip a number — neither section has a "Question two"** (§2 runs one→three→four→five→six; §3 runs one→three→four). **They are not renumbered**, because the body text and the citation index already cross-reference the current numbers.
> **⚠️ To verify: what was "Question two" on the original question list, and why is it not answered in this file (was it answered elsewhere, or simply missed)?** This round's re-check found no trace of the second question anywhere in this file, **so no reason is supplied on its behalf here, and no "Question two" is invented.** Until it is re-checked, **the gap may only be read as "this file does not answer a question numbered two"; it may not be read as "that question does not exist" or "that question is already resolved".**
> (The handling of skipped numbers follows the same scope as `../05-proposal/PAPER4-repair-generalization-quotes.md` uses for its skipped L numbers (no L16/L17/L19): mark the gap, do not renumber, and state that the gap does not mean missing content.)

---

## I · L1 = 2610.04921 (HarnessTester) §6–§7

### 1.1 The one question to be answered

> **Do the tests HarnessTester generates ever verify, on the "fixed version", the legitimate behaviors that the fix was supposed to preserve?**

**Answer: no.** The method half of that gate fired, **but only the "variant generator" half of it fired; the "decision basis" half did not.**

### 1.2 The four constructs (§6–§7, first-hand)

| Construct | §6 HarnessTester (technical design) | §7 RQ3 (comparative evaluation) |
|---|---|---|
| **Unit of analysis** | One LDH target not covered by the existing tests (one round of the iterative coverage-driven loop) | One (agentic system, technique, setting) cell; 10 agents × 2 generation settings |
| **Outcome variable** | §6 has **no outcome variable** — the whole section is a method description and contains no verdict | **LDH line/branch coverage increment**; **project-level line/branch coverage increment**; **mutation-score increment**; the "uncovered→fully covered / partial→fully covered" transition rate by semantic category |
| **Reference (what they treat as ground truth)** | The repository's own code. Verbatim: the contract context is taken from *"relevant code context to show how these harness contracts are implemented in agent codebase"* and *"repository-specific context needed to construct contract-faithful test setups"* | Four general-purpose test-generation baselines plus one contract-agnostic variant; the verdicts of the coverage/mutation tools themselves |
| **Where the denominator comes from** | The LDH code of 10 agents | 10 projects, a 120-minute budget per project; mutation pools such as OpenClaw's 46,967 mutants; semantic-category transition rates 12.12–25.49% / 2.86–10.87% |

**The constructs of §8.1 (already read; re-confirmed this round):** unit = one historical harness defect; denominator = **250** (Python 140 / TypeScript 110, 10 systems); outcome variable = TP/FP and detection rate (HarnessTester 43/7 = 17.20%, Agnostic 15/5 = 6.00%, baseline 2/0 = 0.80%) plus the dollar cost per defect ($1.80 vs $10.84); **reference = the developers' patch**.

### 1.3 Occupancy verdict

**Falls in AHRQ class four (the available information does not match the question asked).** The outcome-variable space of §6–§7 contains only coverage, mutation score and coverage-transition rate: **the quantity Paper ④ wants is not in there — it is not that they compute it inaccurately**.

**The ten-fold-corpus test:** expand H-Bench's 250 to 2,500 — the quantity Paper ④ wants **still does not appear**. Two constructional reasons stack:
1. the inclusion criterion defines a defect as "no test on the buggy version can expose it", so the existence of every entry is established by that one historical fix;
2. the verdict protocol is a **two-state differential**, so a fix that carried away one of the buggy state and the fixed state and a fix that carried away only the action **take the same value**.
⇒ Class four confirmed; broader coverage cannot close it. (The class-one add-on already in Paper ④ §4.2 — the inclusion criterion by construction prefers defects the existing tests cannot cover — is unchanged.)

### 1.4 Which sentences it occupies (verbatim)

**That one sentence about the verdict protocol, confirmed to be the only defect-verdict protocol anywhere in §6–§8:**

> *"A bug is considered plausibly detected only if the generated test fails on the buggy version but passes on the fixed version."* (§8.1)

The manual review that immediately follows likewise takes the developers' patch as the standard:

> *"We then manually review all plausible detections to verify whether the test exposes the same bug fixed by developers or instead constitutes a false positive."* (§8.1)

The two sentences of the inclusion criterion (load-bearing for §4.2; the original record was correct):

> *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*
> *"To reduce leakage from existing regression tests, we retain only bugs that cannot be exposed by any test in the buggy revision, preventing the LLMs from simply reusing existing bug-revealing tests for test generation."* (§8.1; this round obtained fuller context than the original record)

**🔴 Newly obtained this round, and the single most consequential sentence for Paper ④ — it classifies the very kind of event Paper ④ wants to measure as a false positive:**

> *"Manual review identified typical false positives arising from fixtures that violated production-side agent-harness contracts or **assertions that assumed unsupported behavior**. ... These cases reinforce the need for agent-harness contract fidelity: fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and **must not demand behavior beyond existing contracts**."* (§8.1)

The two FP instances, verbatim: *"one test omitted a required command field from a tool-call payload but expected an undocumented fallback; another passed a bracketed IP literal to a helper whose caller supplies normalized hostnames."*

**The provenance of the contracts, confirmed to be the implementation and not upstream documentation (§6, two sentences):**

> *"agent harness contracts refer to the requirements that must hold across interactions among harness components for valid execution, such as expected data structures, execution preconditions, and interaction protocols."*
> *"...requires relevant code context to show how these harness contracts are implemented in agent codebase."*

**Where the word "contract" in §4 comes from (re-checked in passing this round):**

> *"These requirements resemble the classic notion of software contracts (Meyer, 1992; Beugnard et al., 1999), which specify the obligations and guarantees governing interactions between software components."*

**§8.2 is the closest thing to "running it on the fixed version", but it is not the measurement at issue here.** Constructional facts: the targets are **100 LDH-containing functions per codebase, chosen to control cost** (verbatim *"To control costs, we select 100 functions containing LDH code per agent codebase as test-generation targets."*), and the unit is one defect (88 new / 34 known / 69 confirmed / 64 fixed or assigned for fixing). Not one of them is tied to a specific fix, there is no independently reconstructed obligation, and no failure is localized to an action or a condition.

### 1.5 Where it draws its own boundary (verbatim)

> *"The generality of our findings can be scoped to our studied agents."* (§9 External Validity)
> *"As there are no existing test generation techniques designed for agent harness code, we compare HarnessTester with four state-of-the-art test generation techniques that are designed for general software systems."* (§7 Baselines)
> *"The semantic pattern analysis in RQ2 relies on manual labeling and may be subject to human judgment."* (§9 Internal Validity; two annotators, κ=0.96, a third person adjudicating)

**Appendix-grade side evidence (not part of the load-bearing argument):** this round's search of the full text of 2610.04921 returned zero hits for the four words `oracle`, `legitimate`, `equivalent`, `fixed revision`; `regression` appears only twice (once in *"existing regression tests"* inside the H-Bench inclusion criterion, once in a reference title). The zero word-frequency hits are recorded on this one line only; the verdict does not rest on them. How much this search missed is unknown.

### 1.6 Motivation material it supplies to Paper ④

1. **🔴 The argument in Paper ④ §4.2 can be rebuilt on a harder load-bearing wall.** Today the most load-bearing element of §4.2 is the H-Bench inclusion criterion; the full text shows there is a **more upstream** reason as well: **nowhere along the whole §6–§8 chain does HarnessTester have any decision basis concerning "this fix's obligation".** §7 judges coverage and mutation score; §8.1 judges agreement with the developers' patch. One side collapses into coverage, the other collapses into "matches the patch" — and both collapses crush out "did each of this fix's two halves survive".
2. **🔴 The sharpest motivation sentence: "the event Paper ④ wants to measure is handled as a false positive by its nearest neighbor".** *"must not demand behavior beyond existing contracts"* — a test that asserts "the legitimate obligation this repository never implemented" counts as an FP in HarnessTester's accounting. This is **a second instance of the same mechanism** as the one already in Paper ④ §4.2 (benchmark construction discarding a "fixed version" that does not satisfy the behavior it ought to have), **and this time it is written into a methodological rule rather than into the handling of one individual case**. ⚠️ The qualification that must travel with it: both of its FP instances are *undocumented fallback* and *normalized hostnames*, i.e. **assertions with no documentary basis**, whereas Paper ④'s obligations come from upstream documentation and protocol specifications. This difference must be stated whenever the sentence is quoted, or the quotation is a misquotation.
3. **One directly reusable methodological discipline (the blindfolding protocol).** Verbatim: *"we provide each technique with the buggy location (e.g., the functions or classes where the developer-submitted patch occurs) as the target code for test generation, **but without exposing the patch, bug description, or fixed-side implementation**."* — this is exactly the published precedent for Paper ④ §7.2's "the first coder reconstructs the obligation without seeing the implementation patch". **Write it up as reuse, not as our own invention.**
4. **The wording of the §4.3 gate verdict must be tightened.** "The method half has been supplied" holds, but what was supplied is the **variant generator** (contract-faithful setup + behavioral-partition diversity), **not the decision basis**. At the same time §7 has already done the baseline comparison **and the cost-effectiveness comparison** ($1.80/bug vs $10.84/bug), so Paper ④'s concession of "we do not compare the cost-effectiveness of validation protocols" is **mandatory**, not a courtesy.
5. **The conditional qualification can be withdrawn.** The bilingual sentence under the L1 entry of the citation index — "this verdict is conditional until §6–§7 have been read in full / Until those sections are read in full, that verdict is conditional" — **§6–§7 have now been read in full, so that qualification is withdrawn.**
   > 🔴 **Level-scope correction (2026-12-12, downgrade only)**: this item previously said the level "becomes **§3–§5**, §6–§7, §8, §9 read in full, first-hand", which is **broader than what this file's own opening table records** — the opening table records "**§6–§7 read in full, first-hand (§8.1/§8.2/§9 verified alongside)**", and **§3 and §5 have no supporting evidence anywhere in this file** (§1.4 quotes verbatim only from §4, §4.2, §6 and §8.1; §1.5 quotes §7 and §9). **It is now returned to the opening table's scope.**
   > **L1's level is as the opening table states: §6–§7 read in full, first-hand; §8.1/§8.2/§9 verified alongside; individual sentences from §4/§4.2 verified along the way (listed in §1.4). §3 and §5 are not claimed to have been read.**

---

## II · L2 = 2606.06324 (HarnessFix), full text

### 2.1 The four constructs

| Construct | Content (first-hand) |
|---|---|
| **Unit of analysis** | Three levels coexist and must be recorded separately: ① diagnosis unit = one **TraceStep**; ② repair unit = one **merged flaw record** (one recurring harness flaw pattern); ③ outcome unit = one (benchmark, harness version) cell |
| **Outcome variable** | **Task Completion Rate (TCR)** on the held-out test split, arithmetic mean of three independent runs; **token consumption (M)**; RQ2 = **diagnostic accuracy** along five dimensions (Step / Cause / Anchor / Layer / **fifth dimension: two cells of this very table give it two different names — here it is written `Operator`, while the Fleiss κ list in the "Reference" cell below writes `Edit scope`**); RQ4 = the TCR difference after swapping the task model<br>🔴 ⚠️ **To verify (checked 2026-12-12): what is RQ2's fifth dimension called in the original?** The same dimension appears under two names in the same table, so **one must be wrong**; this round could not determine which (both names are plausible in that paper's vocabulary — §III-C's repair specification contains both *selected repair operators* and *Edit constraints*). **Until it is re-checked, any citation of RQ2's five dimensions must write "the fifth dimension (`Operator` / `Edit scope`, name to be verified)" and must not pick one.** |
| **Reference (ground truth)** | ① each of the four benchmarks' own task-completion verdict (GAIA public ground truth / SWE-Bench Verified / AppWorld / Terminal-Bench 2.0 Verified); ② RQ2 = **human labels after adjudication by three annotators** (overall Fleiss' κ: Step 0.76 / Cause 0.74 / Anchor 0.73 / Layer 0.80 / **`Edit scope`** 0.75, 80 trajectories — ⚠️ **the fifth dimension's name is inconsistent with the `Operator` written in the "Outcome variable" cell; see the to-verify note in that cell**); ③ patch acceptance = "target improvement met + regression within limits" on a held-out validation set |
| **Where the denominator comes from** | Four benchmarks: GAIA 150 sampled (60/30/60), SWE-Bench Verified 250 (100/50/100), AppWorld 225 (90/45/90), TB2 85 (34/17/34); RQ2 = 80 trajectories (20 per benchmark); **motivational study = 30 agent systems / about 57,780 development records / 26,174 harness-related records (45.3%) / 13,238 harness issues linked to a concrete fixing commit or PR** |

The main result, verbatim: *"it improves the performance over the initial harnesses by 6.3% to 18.4%"*; RQ4 = the GAIA harness, once repaired with GPT-5 mini, is carried over directly to four other task models — +18.4 on the source model, +5.5 / +7.8 / +9.5 / +8.9 on the four target models.

### 2.2 🔴 Question one: does its definition of "repair operation" have an "applicability condition" dimension?

**Answer: not on the operator; yes on the memory record, and there it is free text. So Paper ④'s RQ2 needs its wording rewritten, not its question.**

**(a) At the paper level — Table II's repair operators are a pure action vocabulary.** Seven layers × about six operations per layer (**≈42 operations**), all of them gerundive action phrases. Three layers transcribed as evidence:

> ⚠️ **"Operation" and "operator family" are two granularities, and this record never pinned down the relation between them (checked 2026-12-12)**: here the count taken from the paper's Table II is **≈42 operations**, whereas the artifact-level fact in 2.2(d) counts **18 operator families** (`OperatorDefinition.family`). **18 and 42 differ by more than a factor of two, and neither the paper nor the artifact gives the conversion**, so **18 cannot be checked out of this record**. ⚠️ **To verify: what is the correspondence between Table II's "operations" and the registry's `family` (several operations mapped to one family? or does the released version implement only 18 of the 42?)** **When citing, each number must carry its own unit** ("Table II, about 42 **operations**" / "the released registry has 18 **operator families**"), **they must not be used interchangeably, and neither may be inferred from the other.** The seven layers themselves are pinned down — the seven layer shares in 2.6 sum to 25.4+21.5+18.1+13.2+9.3+7.0+5.5 = **100.0%**.

> Tool Interface → *"Tool-schema narrowing; argument validation; tool-candidate ranking and retrieval; tool documentation and error-message repair; read/write tool separation; transactional tool wrapping."*
> Lifecycle and Orchestration → *"Loop guarding; explicit task-state modeling; retry and timeout bounding; verification-gated finalization; workflow-state checkpointing; delegated-output validation."*
> Governance and Security → *"Least-privilege credentialing; high-impact action approval gating; policy-check enforcement; audit-decision logging; out-of-scope action blocking; escalation-rule definition."*

The *Typical flaws* column of the same table is **symptom/trigger**, not "whom this holds for".

**(b) The three field groups of the repair specification = action boundary + after-the-fact obligation, with no applicability antecedent.** Verbatim:

> *"(a) **Target and scope** binds the specification to a concrete flaw record, its implicated harness layers, selected repair operators, and representative diagnosis records."*
> *"(b) **Edit constraints** bind the operators' editable resource template to concrete harness artifacts in the target implementation, while listing forbidden artifacts."*
> *"(c) **Required behavior** translates the expected effect of the operators into concrete behavioral requirements. It describes the harness behavior that **must hold after** applying the candidate change."*

(a) is "which flaw, which artifacts" = location; (b) is which files may and may not be edited = location; (c) is the behavior that must hold **afterwards** = consequent. None of the three groups is "when does this action take effect".

**(c) 🔴 The only condition slot is in the harness repair memory of §III-D, verbatim:**

> *"Each memory record contains the flaw record, implicated harness layers, repair specification, diff summary, results from pre-validation check and validation set assessment, the validation tasks that regressed, and **a natural language description of the task conditions under which the repair applies or does not apply**."*

⇒ **HarnessFix's "reusable container" does have a condition slot** — but it (i) sits not on the operator but on the per-repair memory record; (ii) is **free text**; (iii) holds conditions at the **benchmark-task level** (which validation tasks regressed), not at the provider/model/host level; (iv) is inferred backwards from validation-set results, not derived from upstream documentation.

**(d) Artifact-level re-check (the released repository `github.com/HarnessFix/HarnessFix`, branch `main`, read-only).**
**Every field** of the `OperatorDefinition` dataclass in `failure_analysis/operator_registry.py`:

```
family / summary / target_defect_classes / target_metrics / regression_risks
static_checks / rollback_conditions
swe_allowed_paths / gaia_allowed_paths / appworld_allowed_paths
validation_thresholds
```

Mapped onto Paper ④'s two halves: `family` + `summary` = **action**; `*_allowed_paths` = **location** (one file allowlist per benchmark); `target_defect_classes` = **selection condition** (use this operator only when the diagnosed defect class is X); `rollback_conditions` / `regression_risks` / `validation_thresholds` = **after-the-fact undo and acceptance**. **Not one field says "under what circumstances this action should take effect".**

**Four** source-code facts isomorphic to Paper ④ §3, spread over **two files** (the source code is stated only; no triggerability verdict is drawn).
> **Scope correction (2026-12-12)**: this lead-in used to say "**two** source-code facts in the **same file**", which does not match what is listed below — there are in fact **four**, and only the first two are in `operator_registry.py`; **the latter two are in `harness_memory.py`**. Both the count and the scope are now corrected.

**The two in `failure_analysis/operator_registry.py`:**
- `operator_allowed_paths(mode, family)`: the three modes `swe` / `gaia` / `appworld` take their allowlist from the operator's own fields; **the allowlist for the fourth benchmark, `terminal_bench`, is hard-coded in this dispatch branch and is identical for all 18 operator families**; an unknown mode falls through to the `else:` branch and **silently takes appworld's allowlist**.
- `format_operator_registry_for_prompt(mode)`: only three operator items actually reach the repair prompt — `family` / `target_defect_classes` / `allowed_paths`. `regression_risks`, `rollback_conditions` and `static_checks` **do not enter the prompt**.
**The two in `harness_memory.py`:**
- The keys produced by `build_memory_entry()`: `timestamp, mode, version, outcome, plan_path, summary, defect_classes, operator_families, affected_components, changed_files, audit_passed, gate_passed, regression_causes, improved_ids, regressed_ids`. **There is no "applicability condition" field**; the closest things are `improved_ids` / `regressed_ids` (**a list of task ids**) and `regression_causes`. What `format_memories_for_prompt()` carries into the next round is: outcome, version, operator_families, defect_classes, summary, regression_causes, changed_files.
- The retrieval score in `_score_memory()` matches on (mode, affected_components, defect_classes, operator_families), **with the operator match weighted highest (+3)** — that is, indexed by **action** and **location**.

⚠️ **This artifact-level evidence may only be used with two qualifications attached.** ① It is the public release on the `main` branch, and **this project cannot verify that it is the version that produced the paper's results**; ② the prose of §III-D **claims** an NL applicability-condition field, and the released schema has none — this is an **inconsistency between prose and artifact**, and writing it up as an accusation against the authors would overstep. **Recommended use**: cite only the §III-D prose in the body (the container **does** have a slot, and it is free text), put the artifact's schema facts in an appendix as side evidence that "when this slot is implemented it holds a list of task ids rather than a rule", and carry the two qualifications verbatim.

### 2.3 Question three: what does specification consolidation do?

**It does not exist.** There is no step called *specification consolidation* anywhere in the full text. The original write-up had merged two things into one:

- **Harness Flaw Consolidation (§III-B 2)** merges **diagnoses**, not specifications. The index key is the **implicated harness layer** and the merge criterion is **root cause + supporting evidence**. The fields, verbatim: *"(a) Flaw summary ... includes a flaw identifier, one or more implicated harness layers, and a common root cause summary. (b) Supporting diagnosis records ... includes the representative diagnosis records and the shared diagnostic basis used to merge them, such as common failure signals, responsible TraceSteps, and root cause rationales."* ⇒ **"where" + "why", with no "whom it holds for".**
- **Repair specification (§III-C 2)** is the three field groups instantiated per flaw record (see 2.2(b)). ⇒ **What it fills in is the action's boundary and its after-the-fact obligation, not the applicability antecedent.**

🔴 **Direct consequence: in Paper ④ §4.1's comparison table, the ◐ on the HarnessFix row for "splits the fix into an action half and a condition half" stays, but the provenance of that ◐ must change from "repair operators + specification consolidation" to "the free-text applicability condition in the §III-D memory record".** The present wording of the provenance does not survive the full text.

### 2.4 Question four: does it ever carry a fix over to another issue / another repository and look at what was lost?

**No.** What RQ4 carries over is the **repaired harness**, carried over to **four other task models**, run on the **same held-out GAIA split**. What it varies is the model, not the issue and not the repository. And it states outright that it treats Paper ④'s entire object of study as plumbing work to get the experiment running:

> *"Apart from **minimal model-provider compatibility handling required to execute the target APIs**, no target-model-specific harness repair is performed for these transfer runs."*

### 2.5 Question five: where it draws its own boundary, its self-reported limitations, and its future work (verbatim)

🔴 **The full text has no Threats to Validity / Limitations / Future Work section of any kind.** This is a checkable **structural absence** (not a word-frequency argument): zero hits for `threat` and `future work`; `limitation` occurs only twice, inside the phrase *"due to space limitations"*. The only self-limiting sentences findable in the whole text are three:

> *"**As an early effort to study agent harness reliability**, this work highlights the value of aligning runtime trajectories with harness implementations for diagnosis-aware repair, offering a new perspective on improving the reliability of LLM agents."* (§VIII Conclusion)
> *"...due to space limitations, detailed collection and classification procedures are provided on our website."* (§II-B 1)
> *"We further use a similar LLM-assisted and human-validated process to characterize the distribution of harness flaws and summarize common repair strategies, with detailed procedures provided on our website due to space limitations."* (§II-B 3)

⇒ **Against L2, Paper ④ cannot cite any self-statement of the form "they drew this half out of scope themselves"** (AHRQ rule 3 is unusable here); it can only cite **constructs**. This has to be written into §4.2, or the argument form of that passage comes out empty on the L2 row.

### 2.6 🔴 Question six: the verification result for that supplementary-material record

**The original record holds, and an exact denominator was obtained.** HarnessFix's "website" = `https://github.com/HarnessFix/HarnessFix` (paper, verbatim: *"We release the source code on the anonymous website..."*). Within it, the *Repair-Strategy Extraction* section of `docs/motivation_study.md`, verbatim:

> *"To identify repair strategies, the study selects **13,238 harness-related issues linked to concrete fixing commits or pull requests**. Two authors inspect issue descriptions **and associated code changes**, then use card sorting to group modifications with **similar targets and behavioral effects**. Semantically equivalent cards are merged through open coding, disputed cases are adjudicated by a third author, and the resulting repair strategies are summarized as repair operators in the paper."*

Several other constructional facts from the same page (first-hand): the classifier audit = two authors independently reading 300 random samples with a third person adjudicating, **precision 97% / recall 94%**; layer classification **96% accuracy** on inspected sample; layer distribution = Lifecycle 25.4% / Tool Interface 21.5% / Observability 18.1% / Context-Memory 13.2% / Execution 9.3% / Verification 7.0% / Governance 5.5%.

⇒ **Paper ④ must not write, in any form, that "existing work does not analyze real patches".** This was withdrawn earlier; it is now confirmed on first-hand material, with a denominator of **13,238**.

🔴 **But the same sentence yields this round's strongest motivation: the two axes of that card sorting are *targets and behavioral effects* — location plus action, with no third axis.** This is **the same two-level division of labor** as L6's (2611.39113) sentence *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*, and this time the denominator is **13,238 issues linked to real fixing commits/PRs, with the authors having read the code changes one by one**. It is the **largest-denominator instance of the same phenomenon** Paper ④ can currently obtain (compare: L5's 5 mitigation-pattern names, L6's 60 action patterns).

### 2.7 Occupancy verdict

**Main verdict: AHRQ class four (the available information does not match the question asked).** The two outcome variables TCR and diagnostic accuracy **cannot be decomposed** into "action survived" and "condition survived". That +5.5 to +9.5 transfer gain in RQ4 is equally compatible with "the condition travelled along" and with "the condition never participated in these four benchmarks' failures in the first place"; its design contains no estimator that separates the two.

**One AHRQ class one (the information is insufficient or not precise enough) stacks on top, and it applies to exactly one place:** the operator vocabulary was card-sorted out of 13,238 "issue ↔ real code change" pairs, **and the axes of that card sorting are (target, behavioral effect)**. So whatever condition information may exist in those 13,238 patches has **no representable position** in the resulting operator set — that is an instrument that is not precise enough, not a biased population.

**The ten-fold-corpus test:** 13,238 → 132,380. The card sorting still has two axes, Table II is still an action vocabulary, TCR is still one number. **The quantity Paper ④ wants still does not appear ⇒ class four confirmed.**

**Changes to the HarnessFix row of Paper ④ §4.1's comparison table:** "splits the fix into two halves" = ◐ (provenance changed to the §III-D memory record); "carries the fix over to another issue and looks at what was lost" = **✗** (the current table says ◐ and must be downgraded to ✗: what it carries over is the harness to another model, not the fix to another issue); everything else unchanged.

### 2.8 Motivation material it supplies to Paper ④

1. **🔴 The largest-denominator instance of the same phenomenon**: 13,238 issues linked to real fixing commits/PRs, with the code changes read manually, card-sorted along the axes *targets and behavioral effects*, producing Table II — a pure action vocabulary.
2. **🔴 A first-hand instance of "the container has the slot, but what the slot holds is an extension"** (qualifications in 2.2(d)): the paper's prose says the memory record contains a *"natural language description of the task conditions under which the repair applies or does not apply"*; in the released `build_memory_entry()` the closest thing is `improved_ids` / `regressed_ids` — **a list of task ids**. This is another form of the second chain in Paper ④ §3 (five literal list entries vs one shape rule): **the condition exists in enumerated form rather than in rule form**.
3. **Paper ④'s object of study is, in L2, plumbing work to get the experiment running**: *"minimal model-provider compatibility handling required to execute the target APIs"*. This sentence can go straight into §1 or §3 to show how this layer is treated in adjacent work.
4. **A concession stating that "a fix's condition spills over into other layers"**: *"For example, a lifecycle repair that preserves partial work can also change the evidence available to verification and **the conditions under which finalization should be accepted**."* (§VI) — this is someone else writing down that "conditions change along with a fix"; Paper ④ should cite it as an established fact, not present it as its own finding.
5. **A constructional fact about the retrieval index**: `_score_memory()` matches on (mode, affected_components, defect_classes, operator_families) with the operator weighted highest — **indexed by action and location**. This is a first-hand instance of the premise behind Paper ④ §5's "repair knowledge indexed by action".

---

## III · L3 = 2610.04658 (RETRACE), full text

### 3.1 The four constructs

| Construct | Content (first-hand) |
|---|---|
| **Unit of analysis** | One **PR-level CI repair instance**; internally decomposed further into **atomic problems**; the experience record z_ij of each historical repair carries three representations (L1, L2, L3) |
| **Outcome variable** | **Pass@1** — verbatim *"the percentage of instances repaired on the first attempt"*; it also reports the mean input tokens per instance (M) and the inference cost ($) |
| **Reference (ground truth)** | **A rerun of the repository's own complete GitHub Actions workflow.** Verbatim: *"Each generated patch is applied to the failing revision and evaluated by rerunning the complete GitHub Actions workflow; an instance is resolved only if the workflow passes."*; and *"The repair is successful only if every CI job and validation passes."* **This is a genuinely patch-independent external verdict — the "checking a patch with the patch" rebuttal cannot be used against it.** |
| **Where the denominator comes from** | CI-Repair-Bench: **565 PR-level CI repairs / 101 repositories / 12 failure categories**; the earliest ⌊30%⌋ in each repository's own time order form the historical set ⇒ **157 historical repairs + 408 evaluation targets**; Codex is run on a random 200-instance subset; the abstraction-level ablation is on a **fixed 200-instance subset**; 83.7% (473) of instances contain several concurrent failure types |

### 3.2 🔴 Question one: does the "reusable experience" it recovers contain applicability conditions?

**Answer: it does, as a mandatory field at two of the three levels, with the rationale written out. This single fact knocks down the universally quantified form of Paper ④'s central sentence.**

**L2, verbatim:**
> *"An LLM abstracts the concrete record into a repair strategy for similar repository contexts by replacing specific file paths, symbol names, and literal edits with the roles they play and the repair operations performed on them. The resulting strategy describes the failure mechanism, diagnostic signals, relationships among affected artifacts, repair steps, validation procedure, and any known pitfalls. Details such as dependency versions, configuration requirements, API assumptions, and workflow structure are kept **only when they determine whether the strategy applies**."*

**L3, verbatim:**
> *"The pattern removes repository-specific identifiers and implementation details while preserving the general failure mechanism, diagnostic signals, artifact roles, repair principles, **applicability conditions**, and historically observed follow-on problems."*

**L2's prompt template (Listing 11) lists the condition as a required output:**
> INSTRUCTIONS 3: *"- conditions under which the strategy applies;"*
> OUTPUT: *"- contextual repair strategies with **applicability conditions**, diagnostic signals, ordered actions, verification guidance, and pitfalls."*

**L3's prompt template (Listing 12) lists the condition as the third of nine required outputs:**
> OUTPUT: *"Each pattern should contain: - failure type and generalized failure pattern; - underlying failure mechanism; - **applicability conditions**; - observable diagnostic signals; - generalized repair approach; - ordered repair steps; - verification guidance; - **supporting historical evidence**; and - relevant dependent or follow-on changes."*

**There is also a dedicated applicability gate at the retrieval stage (Appendix B.1.3 *Applicability Selection*):**
> *"Because semantic similarity does not guarantee applicability, an LLM further compares each candidate with the target evidence and retains only experience whose failure mechanism, **repair conditions, and assumptions** match the target."* (§3.3)
> *"Semantic similarity alone does not determine whether a retrieved candidate is applicable to the target problem. ... Repository-specific paths, commands, and assumptions from a historical repair are treated as guidance and must be adapted to the target repository. If no candidate is considered applicable, the current problem is retained without historical guidance."* (Appendix B.1.3)

**Even the dimension of "what the condition was derived from" has a slot**: the L3 prompt requires *"Preserve concrete L1 examples as supporting evidence for the generalized pattern"*, and the output fields include *"supporting historical evidence"*.

⇒ **The third sub-item of Paper ④'s RQ2 (whether the condition's provenance was preserved) likewise has a position in RETRACE's container.** This must be conceded in the body.

### 3.3 🔴🔴 Question three (decisive): has it ever measured whether the applicability condition travels along once the experience has been abstracted?

**Answer: no. It writes this down as a design requirement and then measures only downstream Pass@1.**

**(a) The only measurement related to abstraction is Table 4, and its outcome variable is Pass@1:**

| Abstraction Level | Resolved | Pass@1 (%) | Δ (pp) |
|---|---|---|---|
| L1 | 52/200 | 26.0 | – |
| L1+L2 | 56/200 | 28.0 | +2.0 |
| L1+L2+L3 | 61/200 | 30.5 | +4.5 |

Verbatim: *"Table 4 shows a similar progression across abstraction levels: Pass@1 increases from 26.0% with L1 to 28.0% with L1+L2 and 30.5% with L1+L2+L3, for a total gain of 4.5 points over L1."*

**This table cannot tell two things apart**: the condition travelled along and that is why it is more usable; or the condition was dropped and, having been dropped, it became more general and that is why it is more usable. **Pass@1 collapses both halves into one bit.**

**(b) Faithfulness is written only as a design constraint and never measured. Two places, verbatim:**
> *"The higher-level representations must remain supported by the lower-level repair evidence and do not introduce new repair information."* (§3.2)
> *"Do not introduce a generalized pattern, repair action, or dependency that is unsupported by the supplied L1 and L2 experience."* (Listing 12 prompt)

**(c) 🔴 It explicitly refuses to assert condition transfer, hands the judgment to the downstream LLM, and does not audit that judgment (Appendix B.1.4, verbatim):**
> *"Depending on the retrieved level, this information may include prior root causes, affected artifacts, concrete repair actions, repair strategies, **applicability conditions**, validation guidance, and relevant problem relationships. **Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository.**"*

**(d) The full text contains no human verification of the reconstructed records themselves.** The structural facts: zero human annotation anywhere in the text, zero inter-annotator agreement, zero faithfulness/fidelity metric; the entire reconstruction pipeline (three-stage endpoint + three-stage development + three-stage reconciliation) is **executed entirely by LLMs**, and the only external check is downstream Pass@1 (a real CI rerun) plus the **overlap of resolved instances** in Appendix E.1 (MiniMax-M2.5: 146/408 resolved by at least one strategy, 90 resolved by all three configurations, 12 resolved by full alone; DeepSeek-V4-Flash: 144/408, 99 resolved by all, 17 resolved by full alone) — **still a Pass@1-derived quantity.**
Appendix-grade side evidence (not load-bearing): this round's search of the full text of 2610.04658 returned zero hits for `faithful`, `fidelity`, `annotat`, `agreement`, `kappa`; `manual` appears exactly once, inside a prompt template (*"applicable repair tools or manual actions"*). How much this search missed is unknown.

**(e) The Repair Recurrence of Appendix A.2 is not that quantity either.** Its two similarities are: structural = mean Jaccard over *"failure types, validation commands, dependencies, and modified files"*; lexical = TF–IDF unigram/bigram cosine. **The structural attributes likewise have no "applicability condition" dimension** — again failure type + location + action.

⇒ **The trigger condition for RQ2 not being an independent question ("it has measured whether the condition travels along") has not been met. RQ2 as a question is still unoccupied. But RQ2's premise (the container has no position for the condition) has been knocked down.**

### 3.4 Question four: can the "difference of object" (CI repair vs harness compatibility repair) carry the weight on its own?

**No, and this project's own AHRQ rule 1 has already banned that reason:** "If a gap collapses once the zero hits are removed, it is almost always because what it claims is that 'the facet we care about has not been discussed' rather than 'their construct cannot answer this question'. The former is not a gap, it is our interest." **The difference of object is exactly that "our interest" category.**

Only four constructional differences can carry weight; here they are one by one:

| # | Constructional difference | Why it carries weight |
|---|---|---|
| **1** | **Outcome variable**: RETRACE = Pass@1 (one bit); Paper ④ = the triple (action survival, condition survival, condition-provenance survival) | Pass@1 is by construction indecomposable. Table 4's +4.5 pp is simultaneously compatible with "the condition travelled along" and with "the condition was dropped and thereby became more general" ⇒ **AHRQ class four** |
| **2** | **Unit of analysis**: RETRACE = (PR instance, atomic problem); Paper ④ = (one fix, one carry-over) | Paper ④'s RQ3 requires both sides to yield a value on the **same batch of fixes**. RETRACE's unit has no "one carry-over" dimension, so the pairing is undefinable within its design |
| **3** | **Ownership of the carrier**: RETRACE's L2/L3 are containers **it generates itself**; Paper ④'s RQ2 measures **three carriers that already exist** (the shared artifact the fix itself created or moved things into, the corresponding label in a published repair-pattern table, and the maintainer's own prose) | The two are not measuring the same kind of thing. L2/L3 are not members of Paper ④'s set of three carriers |
| **4** | **Reference**: RETRACE = a rerun of the complete CI workflow; Paper ④ = the independently reconstructed obligation + the next fix under the same contract | ⚠️ **This one may only be used to say "the two have different ground truths", never to say RETRACE's ground truth is weaker.** RETRACE's CI rerun is a genuinely external verdict; Paper ④ **must not** aim the "checking a patch with the patch" rebuttal at it (that one applies only to L7's three-state replay and L14's patch assessment) |

**The ten-fold-corpus test:** 565 → 5,650 PRs. Pass@1 is still one bit and still does not decompose into action survival and condition survival ⇒ **AHRQ class four; broader coverage cannot close it.**

### 3.5 Occupancy verdict

**Main verdict: AHRQ class four (the available information does not match the question asked).** The quantity Paper ④'s RQ2 wants is not in RETRACE's outcome-variable space.

**But a construct error of Paper ④'s own must be recorded at the same time (it is none of the four AHRQ classes; it is Paper ④'s mistake):** the universally quantified form of Paper ④'s central sentence — "the ready-made containers that carry fixes around ... **have no position for the condition**" — **is false on RETRACE's L2/L3**, and false by **deliberate design, with the rationale written out in the body**. This is not "RETRACE occupies RQ2"; this is "Paper ④'s premise has been refuted by a first-hand counterexample". By this project's existing lesson (this project's auto-memory `fulltext-before-claiming-absence.md`: a claim was once built on the absence of evidence and was overturned once the full text was in hand), **this is the second accident of the same kind, and the retraction has to be made at the level of the body text; it cannot be smoothed over with vague wording.**

**The row "recovering reusable experience from entangled histories" in Paper ④ §4.1's comparison table changes from all em-dashes to:**

| Related work | Is the object this class of system? | Does it look at real historical fixes? | Does it split the fix into an action half and a condition half? | Does it check whether the fix still holds under other legitimate model behaviors? | Does it carry the fix over to another issue and look at what was lost? | Does it actually run it to verify? | The denominator it counts against |
|---|---|---|---|---|---|---|---|
| Recovering reusable experience from entangled histories (RETRACE) | ✗ | ✓ | **✓** | ✗ | **◐** | ✓ | ✓ |

- "Splits it into two halves" = **✓** (L2/L3 list action and applicability condition as separate mandatory fields; the only ✓ in the whole table).
- "Carries it over to another issue and looks at what was lost" = **◐**: it does **carry over** (L3's cross-repository retrieval) but **does not look at what was lost** (the outcome variable is Pass@1).
- "Object" = ✗ (CI repair; and this cell **does not carry weight** — the weight is carried by the first three columns).

### 3.6 Where it draws its own boundary (verbatim)

> *"RETRACE has three main limitations. First, intermediate development history may be incomplete or unavailable, restricting reconstruction to the evidence preserved in the endpoint repair. Second, some repair histories span multiple problems and substantial execution and change context, making LLM-based attribution and filtering more challenging. Third, validating each repair through the complete CI workflow would provide stronger feedback before proceeding to subsequent problems, but repeatedly executing these workflows is computationally and time intensive."* (§5)
> *"CI workflows often depend on custom actions, services, configurations, and environments that are difficult to reproduce locally. RETRACE therefore relies on lightweight local validation when feasible rather than full CI execution after each repair step."* (§5)
> *"RETRACE never re-executes the complete CI workflow between repair steps."* (§3.3)
> Priority self-claim: *"To our knowledge, it is the first approach to reconstruct and reuse problem-level repair experience from multi-commit CI histories."* (§2)
> Retrieval-construct self-statements: *"No minimum cosine-similarity threshold is used. The retrieved records are candidate experiences and are subsequently checked for applicability."*; *"L1 is restricted to the same repository and workflow, L2 to the same repository, and L3 permits cross-repository retrieval."*; *"RETRACE retains the top K=5 records independently from each enabled level."* (Appendix B.1.3; encoder = `all-MiniLM-L6-v2`)

**Not one of the three self-reported limitations is about abstraction faithfulness.** This is the most useful **constructional observation** for Paper ④ in this whole verification round: RETRACE writes abstraction faithfulness in as a hard constraint (*"must remain supported by"* / *"Do not introduce"*), while what it lists under limitations is data availability, attribution difficulty and the cost of CI reruns — **faithfulness is neither measured nor listed as a limitation.**

### 3.7 Motivation material it supplies to Paper ④

1. **🔴 §4.2 must add a fourth collapse, and it is the hardest one: downstream repair success rate.** §4.2 currently has three (collapsing into "is there a test", into "can the buggy state be distinguished from the fixed state", and into "was the reported defect resolved"). RETRACE's Pass@1 is the fourth, and its ground truth is **genuinely external** (a rerun of the complete CI workflow), so **it cannot be attacked with "checking a patch with the patch"** — the only thing that closes it is "this outcome variable is by construction indecomposable". This actually makes §4.2 stronger: it shows that even with a genuinely external ground truth substituted in, the quantity still does not appear.
2. **🔴 A sentence written by someone else that Paper ④ can cite as an established fact**: *"Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."* — **the fact that "whether a historical fix's condition holds on a new object is unknown" has already been written down by the nearest neighbor itself.** Paper ④ is not the one proposing it; it is **the first to measure it**. That is a far stronger position than "nobody has done this".
3. **One concession**: *"A concrete repair record preserves implementation details, but these details may not transfer when repositories use different files, symbols, dependencies, or code structures."* — that "a concrete fix does not travel" has already been written down, and Paper ④ must not claim it as its own finding.
4. **RQ2's fourth carrier (the most useful design consequence of this verification round; see **§4.3**).**
   > **Cross-reference correction (2026-12-12)**: this used to say "see §4 conclusions, item 5", which pointed to the wrong place. The material for the fourth carrier is in **§4.3, "One design change (the most useful consequence of this verification round)"**; whereas §4.4 item 5 is about something else ("the rule 'self-statement beats word frequency' cannot be used on L2"), and §4.2 item 5 is about **the fourth kind of collapse** (Pass@1) — neither is the fourth carrier.
5. **The structural-attribute list of Repair Recurrence** (*"failure types, validation commands, dependencies, and modified files"*) is yet another first-hand instance of "indexed by failure type + location + action, with no condition dimension"; it can go in an appendix.

---

## IV · Conclusion: what to do with Paper ④'s RQ2

### 4.1 One of four

> # **Rewrite (rewrite RQ2).**

Not "confirm it stands": the universally quantified form of the central sentence **has been refuted by a first-hand counterexample** (RETRACE's mandatory *applicability conditions* field at L2/L3).
Not "the whole paper should be abandoned": the **empirical half of that stop-gate did not fire on any of the three full texts** — not one of them uses the reference "the independently reconstructed obligation + the next fix under the same contract" to measure whether an already-merged fix survives across a family of legitimate behaviors, so RQ1 and RQ3 are unaffected.
Not "fold it into RQ1": RQ3 (whether the two kinds of carry-over fail together on the same batch of fixes) **requires both sides to yield a value on the same batch of fixes**. Folding RQ2 into RQ1 would destroy RQ3 outright, and RQ3 is the only new quantity in this paper for which none of the three papers has a definable estimator. **Folding into RQ1 costs more than rewriting.**

### 4.2 The eight things that must change, one by one

| # | Location | How it reads now | What it must become | Why |
|---|---|---|---|---|
| **1** | **The central sentence** (§1 introduction, end of §2, end of §3, §8) | "The ready-made containers that carry fixes around (shared functions / repair-pattern labels / distilled skills / repair-operator libraries) have a position for the action but **no position for the condition** — and it is not the authors who drop the condition, it is the container." | "A fix consists of two halves: the action, and the condition that decides when that action takes effect. **Whether a container has a position for the condition is a variable that takes different values across real carriers** — shared utility functions and repair-pattern labels have no such position, while pipelines that distil fixes into reusable patterns list it as a mandatory field. **What has never been measured is a different thing: in a real carry-over, whether what sits in that position is in fact the original fix's condition.**" | RETRACE's mandatory *applicability conditions* field at L2/L3 makes the universally quantified form false; the new form is constructional and depends on no absence |
| **2** | **§4.1 comparison table** | the RETRACE row is **left entirely blank** | Fill it per 3.5: object ✗ / historical fixes ✓ / **split into two halves ✓** / legitimate-behavior variants ✗ / **carried elsewhere and looked at what was lost ◐** / actually run ✓ / denominator ✓ | The full text is now in hand; leaving it blank keeps "we have not read it" on display, and filling in the ✓ is the price of honesty |
| **3** | **§4.1 comparison table** | "In the split-into-two-halves column **not a single paper is a ✓**" | "This column has one ✓, and it falls on RETRACE: its L2 and L3 list the applicability condition as a mandatory field. **And no paper in the whole table has measured whether what sits in that field is the original fix's condition.**" | Same as above |
| **4** | **§4.1 / §4.3** | HarnessFix's ◐ provenance = "repair operators plus the post-repair specification consolidation" | Change the ◐ provenance to "**the free-text applicability condition in the harness repair memory of §III-D**", and **downgrade** "carried over to another issue and looked at what was lost" from ◐ **to ✗** | There is no *specification consolidation* step anywhere in the full text; neither the repair operators nor the three field groups of the repair specification contain an applicability antecedent; what RQ4 carries over is the harness to other **models**, not the fix to another issue |
| **5** | **§4.2** | three collapses | **Add a fourth: downstream repair success rate (Pass@1)**, and state that its ground truth is a rerun of the complete CI workflow, so the "checking a patch with the patch" rebuttal **does not apply to it**; what closes it is "this outcome variable is by construction indecomposable" | This is the only occupant this round with a genuinely external ground truth; leaving it out invites a one-blow reviewer kill |
| **6** | **§4.3, first paragraph (the method half)** | "The gate fired ... this verdict rests on that paper's technical-design and comparative-evaluation sections, and this project has so far read only the summary tables of those two sections" | **Drop the conditional qualification** and tighten to: what HarnessTester supplies is the **variant generator** (contract-faithful setup + behavioral-partition diversity), **not the decision basis** (§7's outcome variables are coverage and mutation score; §8.1's verdict is a two-state differential plus a manual comparison against the developers' patch). The two concessions "we do not propose a test-generation method, and we do not compare the cost-effectiveness of validation protocols" **must be kept** — §7/§8.1 have already done the baseline comparison and the per-defect cost comparison ($1.80 vs $10.84) | §6–§7 have now been read in full |
| **7** | **§4.3, third paragraph (the carry-over side)** | "Held in suspense on three works whose full texts have not been obtained ... if their operational definition carries an applicability-condition dimension, RQ2's novelty must be rewritten" | Change to a three-part verdict: **L2's operator does not have that dimension, its memory record does (free text); L3's L2/L3 do, and as mandatory fields; none of the three has measured condition survival. ⇒ RQ2's position as a question stands; RQ2's premise and the landing point of its novelty are rewritten in full.** What remains in suspense is only L4 (2609.20625) and L20/L21/L22/L23 | Blocking items 1–3 are cleared |
| **8** | **§5 Research Gap, second half** | "Repair knowledge **indexed by action** can be reused — repair-pattern tables, repair-operator libraries and distilled skills all rest on this, and it is a premise, not a variable anyone has tested" | "**That the condition slot in a reusable description was filled in correctly** is the premise of this whole line of work: RETRACE writes it in as a mandatory field, HarnessFix writes it as one free-text record, and repair-pattern tables and mitigation-pattern tables have no slot at all — **and none of the three approaches has measured whether what sits in that slot is the original fix's condition.**" | "Indexed by action" does not hold for RETRACE (L3 is indexed by failure mechanism + applicability condition) |

### 4.3 One design change (the most useful consequence of this verification round)

🔴 **RQ2's carriers go from three to four.** Among the three carriers currently in §7.1 (the shared artifact / the label in a published repair-pattern table / the maintainer's prose), **the first two have no condition slot by construction**, so RQ2's condition-retention rate would be a **near-certain 0** — and a certain 0 is not a finding, it is a tautology. This verification round supplies the fix: **add a fourth carrier = a reusable description that has a condition slot** (reconstructed following RETRACE's published L2/L3 prompt protocol and labelled as a reconstruction; or in the HarnessFix memory-record form). It is the only carrier with a condition slot, and therefore:

- it provides a **control group**: when the slot exists, what is the condition-retention rate? what is the condition-provenance-retention rate?
- it turns RQ2 from "does the container have a slot" (already answered by RETRACE) **into "is what sits in the slot the original fix's condition"** (which none of the three answers).
- it gives the controlled check in §7.4 (delete a confirmed condition from the carrier and put it back) **a carrier it can actually be put back into**.

### 4.4 The price, stated plainly

1. **RQ2 can no longer put its novelty on the phenomenon "containers cannot hold the condition".** The novelty lands on the **outcome variable**: condition-survival rate + condition-provenance-survival rate, and the difference between those and the action-survival rate. That is a narrower but checkable landing point.
2. **The argumentative standing of §3's four first-hand chains is unchanged, but their scope must be drawn explicitly.** Those four chains are about **carriers that already exist in real repositories** (shared utility functions, literal lists, three transcribed copies, the world outside the repository); RETRACE's L2/L3 are containers **generated by a pipeline** and are not members of that set. **This scope distinction has to be written in §3, not only in §4.** Otherwise one reviewer sentence — "RETRACE's L3 has applicability conditions" — knocks out the whole motivation of §3.
3. **A whole sentence must be ceded to HarnessFix.** Paper ④ **must not, in any form,** write "existing work does not analyze real patches" or "existing work does not read the commit messages" — 13,238 issues linked to real fixing commits/PRs, with the authors having read the code changes one by one. This was withdrawn earlier; it is now confirmed on first-hand material and carries a denominator.
4. **The right to propose the sentence "condition transfer is unknown" must be ceded to RETRACE.** Verbatim: *"retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."* Paper ④ is **the first to measure it**, not the one proposing it. By this project's existing rules, "first" was never permitted as a wording anyway.
5. **The rule "a self-statement beats word frequency" cannot be used against L2.** HarnessFix's full text has no Threats to Validity / Limitations / Future Work section of any kind, and the only citable self-limitation is *"As an early effort to study agent harness reliability"*. In that passage of §4.2, L2 can only be handled along the constructs route.
6. **RQ1's and RQ3's novelty comes out of this round harder, not softer.** The ground truths the three papers use are, respectively: the repository's own implementation contracts + the developers' patch (L1); the benchmark's task-completion verdict + human diagnostic labels (L2); a rerun of the complete CI workflow (L3). **None of the three is "an obligation independently reconstructed from upstream documentation and protocol specifications", and none of the three has the reference "the next fix under the same contract".** And on the last point, L3's CI rerun is a genuinely external ground truth, so its existence actually proves the opposite: **the problem is not whether the ground truth is external enough, it is whether the outcome variable can be decomposed.**

### 4.5 Update to the Appendix D blocking-item list

| Original item | Status |
|---|---|
| 1. 2610.04921 §6–§7 read in full | ✅ **cleared** (§I of this file) |
| 2. 2606.06324 full text | ✅ **cleared** (§II of this file; the artifact's supplementary material and operator/memory schema were obtained in addition) |
| 3. 2610.04658 full text | ✅ **cleared** (§III of this file; including every appendix and all three prompt templates) |
| 4. 2609.20625 (Chronicle) full text | 🔴 **still blocking** — the nearest neighbor on the runtime-side approach; must be aligned with or written up as reuse |
| 5. 2606.10388 / 2604.10345 / 2510.04494 / Getafix / 2506.10484 / Ye et al. / BDCC 10(2):60 | 🔴 **still blocking** (seven papers). 🔴 **Priority raised**: this round proved that "does the container have a condition slot" is a variable that takes two values, so **the specific content of those two ✓ marks — L20 (condition and contract conflicts between neighboring skills) and L21 (rationale recovery / NaturalEdit / Getafix) — now directly determines how RQ2's control group is built**, rather than being just one cell in a comparison table |
| 6–9 | unchanged |

**Update to the bibliographic ledger:** the "provenance" column of L1 / L2 / L3 changes from "the draft's bibliography" to "**this project, first-hand (arXiv API metadata + full text)**"; the authors, titles, dates and classes of all three are in the table at the top of this file. **From here on, statements about these three papers no longer need qualifying registers such as "reportedly" or "per their description"**, but artifact-level facts about L2 must still carry the two qualifications from 2.2(d).
