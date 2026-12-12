# Agent Harness Repair Research: Two Maps

English version of `gap-landscape-two-maps-2026-12-11.md`. Quotation convention in this English version: *italic inside double quotes* marks a byte-exact quotation from an English-language source; a phrase in plain double quotes is our own wording, or a translation of the Chinese original, and is not a quotation from any paper.

Drawn 2026-12-11, **checked cell by cell on 2026-12-12**. Purpose: look down from above to find a real research gap, rather than listing candidates and picking one.

**Four** tables:
1. **"The life of a fix"**: where existing work lies and which cells are empty (split into two columns, "already answered" and "tool").
2. **"The yardstick of software engineering common sense"**: ask one by one which piece of common sense fails for a harness; each failure is a candidate gap.
3. **"The yardstick of security common sense"** (added 2026-12-11): Table 2 is all software engineering common sense, with nothing from security. On the security side the distribution of what prior work already covers is **the reverse** of the software engineering side.
4. **"Cross cells"** (added 2026-12-11): where the two yardsticks cross, each side assumes the other side owns it.

> **How to use it (set by the user): every row in the second table whose "who has studied this failure" column is empty is fair game.**

---

## ⚠️ Table check log, 2026-12-12 (read this section before reading any cell)

**This round checked every cell; nothing was deleted.** Changes fall into three kinds: **(a) somebody did that cell** (added to that cell's left column); **(b) a cell was read wrong** (fixed in place, with what it used to say); **(c) that cell is already being worked on** (marked with which of the five papers it went to).

**What this map is now**: it is a **source**, not a **status**. The twelve directions have been merged into five proposals on the basis of evidence (`../05-proposal/`), and the five directions that are still live and uncovered are in `../05-proposal/06-next-wave/`. For status, `../README.md` governs; for the mapping from cells to directions, see `ROADMAP-2026-12-11.md` §3.

| Which cell | Where it went |
|---|---|
| Table 2 rows 2 + 4 + 9 (D1 after merging) | **Paper ⑤** (still being written) |
| Table 2 row 3 × Table 4 X3 (D10 + D4) | **Paper ②** |
| What is left of Table 3 S8 × Table 4 X5 × Table 2 row 6 (D7 + D8 + D11) | **Paper ①** |
| Table 2 row 7 (D12) | **Paper ③** |
| Two external drafts | **Paper ④** |
| Table 4 X1 (D2), Table 4 X2 (D3), Table 2 row 10 (D5), Table 2 row 5 (D6), Table 2 row 11 (D9) | **Not yet started** (`06-next-wave/`) |

**The most important change this round**: Table 2 row 5 had been judged "the genre is already taken four times over, and one of those designs is our design", yet **the paper carrying the most damaging of those claims had only been read at the abstract and introduction level**. With the full text in hand that verdict does not hold. Its exposure variable is **interface position** (where a path sorts alphabetically), not **semantic role**; its model carries only two covariates; its robustness check **filtered the very file class we want to study out of the corpus by extension**; and it lists the semantic properties of files as **a threat to its own results**. That cell therefore returns to being fair game (see the row).

---

## Table 1: The Life of a Fix

> **⚠️ Precondition for reading the table**: the original "who took it" column mixed two opposite things, **already answered** (somebody has studied this stage, so don't do it) and **tool** (the method is borrowable, the object is not a harness, so it can be reused). It is now split into two columns. Misreading it turns "a tool is available" into "this cell is taken".

| Stage | Already answered (don't do) | Tool (borrowable) |
|---|---|---|
| 1 Somebody hits a failure and reports it | Zhang's 3.8K (classified by type / location / root cause / symptom) | — |
| 2 Deciding whether the model or the harness is at fault | Zhang "blame model or harness"; Diagnosis Is Not Prescription | — |
| 3 Deciding how to fix it, picking a strategy | **SelfHeal** (930 instances, 23 patterns); **Chen** on agent-reactive bugs<br>🆕 **Two papers added 2026-12-12, so this cell is now even more crowded**: **HarnessFix** (2606.06324) filtered 13,238 harness issues linked to a real fixing commit or PR out of roughly 57,780 development records across 30 systems, read the code changes by hand, and card-sorted them into a seven-layer **repair operator vocabulary**; **RETRACE** (2610.04658) reconstructs "problem-level reusable experience" from multi-commit CI histories, and its L2/L3 make **applicability conditions** a required field | The classic line, Pan / Zhong / Sobreira / FixMiner (**tool**: taxonomy method) |
| 4 Writing the change | Barbaste dissects 11 harness codebases; Tafreshipour on prompt evolution | — |
| 5 Showing it is right (tests, CI, review) | **Tangent (ASE'26) fully covers "what the tests look like"** (2,572 test methods, 23 patterns, 61.8% unit, 7.5% non-functional, heavy mocking plus shallow assertions)<br>⚠️ **Bibliographic correction**: Tangent's labelled corpus is **not "164 repositories"**. 164 is the output of its Phase 3; after Phase 4 filtering the final labelled corpus is **12 projects** (**not one T1 coding agent among them**), and Phase 4 has one more gate that we had failed to record (*"at least 20 test modules"*)<br>🆕 **Two papers added 2026-12-12**: **HarnessTester** (2610.04921) targets harness test adequacy directly, with a benchmark of 250 historical defects, three outcome variables (coverage, mutation score, coverage transition rate), and a per-defect cost comparison ($1.80 vs $10.84); **2604.08906** (ASE'26) links 409 fixed bugs to "did this fix come with a test" across five Python frameworks (820→501 verified by hand, κ>0.89, six person-months of manual work) | AgentBug-Smith, Cleverest, Bailey/Cadar, Vul4Py / PatchBench (**all tools**: criteria and coverage methods) |
| 6 Merge and release | **Empty** | — |
| 7 It starts to apply to every model | **Our own draft sits in this cell** (not prior work, but the foundation) | Android device fragmentation (**tool**: analogy and method) |
| 8 Time passes and the outside world changes | **Empty** | **Sghaier (TOSEM): the direction is reversed, it gives motivation and not a conclusion**, see below |
| 9 It breaks again: regression, reopening, oscillation | **Empty (the version with a model on the other side)** | **Rahman's (2601.16809) survival analysis is a tool** (the object is agent-written code); Yin / Park / SZZ **are also tools**, not answers to this cell |
| 10 The damage is already done | Nearly empty | The data migration line |
| 11 Maintenance workarounds pile up | SATD's Model-Stack Workaround Debt (touches it slightly) | SATD method |

**What you can see at a glance**: the first three cells are packed, 5 is **already half covered by Tangent**, and **7 through 10 are essentially empty**.

The field has studied "how agent bugs get found and how they get fixed" to exhaustion and has barely touched "what happens to a harness fix over its life".

> **⚠️ 2026-12-12: this sentence needs tightening.** After this round of extra reading, cells 3 and 5 each gained two papers in the left column, and those papers **target harnesses directly** (one is literally about harness test adequacy, one is literally about diagnosing and repairing harness flaws).
> **What still holds**: all four of those papers take their outcome variable **at the moment of the fix**, whether coverage, mutation score, task completion rate, downstream Pass@1, or the binary bit "is there a test". **What happens to a fix over the life that follows it still has not been measured.** The only defensible way to say this now is: do not say "this cell is empty", say "the outcome variable space of this cell does not contain that quantity".

> **⚠️ Two corrections after first-hand reading on 2026-12-11 (the original text here was wrong):**
> 1. **"Tracking post-merge" cannot be the novelty by itself**: Rahman et al. have already run a right-censored survival analysis over 215 repositories / 2,794 PRs / 648,959 lines. What we say has to be about **what the outcome variable is**.
> 2. Cell 5's "tests" is no longer open ground. **Tangent made "agent tests are shallow and heavily mocked" the main conclusion of an ASE paper**, so the three pilot cases are instances of its conclusion rather than a new finding.

### The most valuable sentence in this table

**Cell 8, and much stronger than what was written before.** Sghaier's paper **holds the model fixed and lets the harness move forward** (35 releases × 50 SWE-bench Verified tasks, self-hosted Qwen3 through a local OpenAI-compatible endpoint).

The key point is one thing it measured along the way, **Finding 18 verbatim**:

> **"LLM Provider transitions associate with high regression risk ... Releases with significant Provider changes show effectiveness degradation (DE2: ρ = −0.336, partial ρ = −0.221)."**

And its threats section, verbatim:

> **"eliminating external API variability as a confound. Different models may interact with agent harness changes differently. ... not as universal quantitative predictions for all model-harness combinations."**

> **A TOSEM-scale controlled experiment identifies the provider-adapter layer as the component with the highest regression risk, reached that conclusion by removing provider change as a confound, and states that it cannot speak to model-harness combinations.**

**What is empty is the other half: the harness stays still while models and providers move forward.** This is no longer only "this is empty"; it is **the field pointing at this layer, calling it the most dangerous, and saying in the same breath that it cannot measure the dimension along which it is dangerous**.

---

## Table 2: The Yardstick of Software Engineering Common Sense

Rather than listing five candidates and picking one, use this yardstick: **go through them one by one and ask which piece of software engineering common sense fails for a harness. Each failure is a candidate gap.**

> **⚠️ Three structural corrections after the 2026-12-11 discussion. Read these three before reading the table, or you will misuse it.**
>
> **(a) These nine rows are not at the same level. The first row is the root and five of them are its consequences.**
> Once "the repository determines the program's behavior" fails, "a fix that was correct stays correct", "the test asserts the property you care about", "bisect finds the culprit", "bug reports are reproducible", and "correctness is independent of configuration" **all** fail too.
> **So the usage rule "every empty row is fair game" leads you to pick different leaves of the same tree while thinking you are picking different trees.** (Instance: on 2026-12-11 I picked rows 2, 4, 9 and then found they "merge naturally into one paper"; that was not an insight, they were one tree all along.)
> **Only two rows are genuinely off this tree**: **"a rollback undoes the damage"** (about damage, not correctness, and it fails even if the repository fully determines behavior) and **"a bigger diff means a bigger impact"** (about human attention, not program behavior).
>
> **(b) The second column is doing two jobs and they must be labelled apart.** "Fact" is a statement that holds without measurement; "to be shown" needs measurement before we know. Mixing them turns an assumption into a fact (last night's "the hypothesis is true a priori" mistake came from here).
>
> **(c) A fourth column was added, "unique to harnesses?"** Without it an old problem looks like a new gap, and the three hardest objections (Android fragmentation, browser compatibility, data migration) are all of that kind.

| # | Software engineering common sense | For a harness | Position in the tree | Unique to harnesses? | Who has studied this "failure" |
|---|---|---|---|---|---|
| 1 | The repository determines the program's behavior | **Fails (fact)**. Behavior = code × model weights × provider endpoint, and the latter two are not under version control | **Root** | **Yes** (neither weights nor endpoints can be versioned) | Sghaier did only the reverse direction |
| 2 | A fix that is merged and tested stays correct | **Fails (to be shown)**. It can be correct at merge and wrong a month later with zero commits in between | Follows from 1 | Partly (dependency hell has a similar shape, but there the culprit can be pinned to a version number) | **Still open, and checked first-hand against five papers**: Chen stops at "a merged PR exists"; Rahman's object is agent-written code; Sghaier held the model fixed; Tangent has neither a fix nor a harness; SelfHeal only classifies fix shapes<br>🆕 **2026-12-12: this row is now carried by Paper ⑤** (merged with rows 4 and 9). **Two qualifiers that travel with it**: (a) Sghaier and Paixão are currently **read only to a judgeable level and are not recorded as full text** (Paper ⑤ labels them that way itself), and Sghaier's abstract sentence is this row's own claim, so "still open" for this row is **conditional**; (b) Paper ④ read three of the nearest papers in full on an adjacent question and concluded that none of them answers it, but all three take their outcome variable at the moment of the fix |
| 3 | The test asserts exactly the property you care about | **Fails (to be shown)**. "Will the other side accept this request" cannot be asserted locally | Follows from 1 | Partly (an old integration-testing problem) | **Partly answered already, and ⚠️ half of that verdict was withdrawn on 2026-12-11**. **Tangent (ASE'26)** does cover the **artifact level** (what the tests look like, 2,572 test methods).<br>**But the earlier claim that "Chen qualitatively covers oracle absence" is withdrawn**: Chen has only one qualitative statement (*"many AR bugs manifest as silent errors without well-defined test oracles"*) and **never measured it**. By this project's own standard (a single qualitative statement does not settle a measurement direction), **the measurement version of this row is still open**.<br>What nobody has done is **connect the test to what happens to the fix afterwards** (Tangent has no fix, no outcome variable, collects only Python, and explicitly excludes framework/supporting infrastructure)<br>🔴 **2026-12-12, this needs changing once more**: **2604.08906 (ASE'26) has already connected a fix to the test shipped with it**, over five Python frameworks and 409 fixed bugs, method verbatim *"checked if each bug fix had corresponding test cases"*. **So from today on we must not write "nobody has connected these two things".** It connects them at the level of **existence** (one binary bit), and a binary bit cannot tell "a test that walks an external registry" from "a test that asserts one cell"; both count as 1. **The only half of this row still available is scope, and that is now Paper ②.** It is at the same time the strongest gift to the motivation: that paper measures the model integration layer as having the highest bug density at 25% and the fewest tests at 47%, and names "backend client class × model identifier configured together" as a high-risk combination |
| 4 | "Compatible" is a well-defined category | **Fails (fact)**. "OpenAI compatible" is a label each vendor applies to itself, with no spec and no conformance suite | The **cause** of root 1 (why endpoints are unpredictable) | **Yes**. Browser compatibility has a W3C spec; here there is none | **Empty** (🆕 now carried by Paper ⑤ as the cause half of row 2) |
| 5 | A bigger diff means a bigger behavioral impact | **Fails (to be shown)**. A three-word prompt change can outweigh a five-hundred-line refactor | **Independent** (about human attention) | **Yes** (natural language is the behavior carrier, which is specific to agents) | Tafreshipour touches it slightly (**it covers "how prompts change", not "how prompt changes get reviewed"**: the unit is a commit rather than a PR, the object is Python LLM-integrated applications, there is not one review metric in the paper, and it leaves review explicitly to future work)<br>🔴 **Major revision 2026-12-12.** This cell had been judged "the genre is already taken four times over and one of those designs is our design, so it should not become a paper". **That verdict is void**; the reason is in the table check log at the top of this file.<br>**The accurate reading now has three parts**: **(a) the genre really has been instantiated four times** (build system specifications / SDN configuration / defect-prone source files / a file's interface position in a diff), and the most damaging motivation sentence among them survives a straight substitution of the subject: replace "build specification" with "prompt" and the whole sentence holds; **(b) that fourth paper does not cover this cell**, but two things belong to it and must be cited and differentiated if this becomes a paper: the result that "each additional file reduces that file's odds of receiving any review comment by about **8.7%**", and the name **"attention-effectiveness gap"** (files that received more comments were not less often drawn into later bug fixes, with >57% still drawn in); **the within-PR file-by-file comparison method is also theirs and must be written as reuse**; **(c) the real weakness is not prior coverage but that "mismatch" needs two quantities and this cell can measure only one**: carrier class is a proxy for exposure, not a measure of risk, and the risk side has to be measured independently on the same data (borrowing a result from another corpus to fill it in amounts to passing a cross-corpus extrapolation off as our own evidence).<br>**What has already been measured (in the opposite direction)**: carrier files receive **2.04 times** as much human inline discussion as ordinary code (reported interval [1.65, 2.53], stratified by PR, 337 informative strata; 1,199 carrier PRs / 2,655 carrier files vs 16,837 ordinary files) → **the naive "they get waved through" was measured false against the real set**, which turns this row's explanatory direction right around. **→ Not yet started (`06-next-wave/D6`)** |
| 6 | A rollback undoes the damage | **Fails (fact)**. The agent has already corrupted files, and rolling back code does not undo user data | **Independent** (about damage) | Partly (the old data migration problem), **but** the corruption was written autonomously by the agent, the user was not present, and nobody knows which files were touched | ~~**Essentially empty**; **not measured** (see Table 2b: I used the wrong instrument)~~<br>✅ **2026-12-12: measured with the right instrument, and this cell now has a main result.** 12 harnesses wrote **273** migrations for their own persisted state (14 of them pure data repairs with zero DDL), and **the number that touch user workspace content is 0**. That 0 did not come from a search; it came from exhaustive checking (all 4 migrations that genuinely reach into the file system point at the harness's own data directory). A second line of evidence: among 20 fix PRs whose diffs could be read, user-side remediation 1 / cause-only fixes 19, and **that 1 repaired a configuration file in the harness's own format**.<br>**And the sentence "once it is on disk you cannot undo it" has already been written by others** (three papers each wrote it down: *"undoes nothing remotely"* / *"an HTTP request cannot be 'un-sent' via a filesystem snapshot"* / *"No harness or runtime exposes semantic inverse actions or saga-style compensation."*) → **it must not be presented as a new observation.** What can be done is the asymmetry. **→ Paper ①, second leg** |
| 7 | Bug reports are reproducible | **Weakened (to be shown)**. There is randomness, and the model may already have changed | Follows from 1 | Partly (the old flaky test problem) | ~~**Empty**; **not measured** (see Table 2b: I used the wrong instrument)~~<br>✅ **2026-12-12: the data blocker is cleared** (issue bodies have been fetched and classified; scripts and data are in `001_data_crawling/.../d12_issue_reproducibility/`). **The cut has changed too**: the question is no longer "what share is closed as can't reproduce" but **how much the inherited admission rule of benchmarks for AI bug fixing (ending in a patch) filters out, and what the filtered-out side looks like**.<br>⚠️ **One qualifier that travels with it**: the nearest-neighbour benchmark wrote down this study's premise verbatim (*"External resources ... may have changed since the issue was reported, making it impossible to reproduce the same failure"*), so **only a subset can be made to run, and the size of that subset is itself a result**. **→ Paper ③** |
| 8 | Bisect finds the culprit | **Fails (fact)**. The culprit is not a commit | Follows from 1 | Partly (long false for distributed systems and dependency hell) | **Empty**; one weak but real case: the ink 6→7 upgrade was reverted the next day (but that is a TUI library, not a model) |
| 9 | Fix correctness is independent of deployment configuration | **Fails (to be shown)**. It depends on which model is plugged in | Follows from 1 | Partly (Android fragmentation), **but** there the device set is enumerable and testable | **Our own draft sits in this cell**, and it measured the "space" half (🆕 now carried by Paper ⑤, while **D1 has been assigned to the student** → the relationship between Paper ⑤ and the student draft is still undecided, which is the most consequential open question right now) |
| **10** | **Code merged into main means the user has the fix** | **Fails (to be shown)**. The user installed last week's npm package while the provider is today's, so the two timelines run separately | Follows from 1, but on a **different time axis** (release lag vs environment drift) | **Yes** (three timelines: repository / distribution / endpoint) | ~~**Not assessed**~~ → ✅ **Assessed, and this row's name does not hold up**: merge→npm publish is a median of **11.6 hours** with p90 25.4 hours, so **the repository line and the distribution line nearly coincide on the release side** → it should be restated as "repository-release line + install line + endpoint line". The three legs have each been done by others (the harness release line, the endpoint identity line, the provider clock vs repository clock), and **only two things are left undone**: the install-side version distribution (nobody in the whole SE literature has measured "which version users are actually running" for any software, and the most relevant paper rules it out of scope in its threats section), and taking "the alignment condition" as the unit of analysis. **→ Not yet started (`06-next-wave/D5`)** |
| **11** | **Maintenance workarounds get cleaned up** | **Fails (to be shown)**. Per-provider special cases only accumulate | Follows from 1 | Partly (the old SATD problem) | SATD's Model-Stack Workaround Debt touches it slightly<br>🔴 **2026-12-12: "only accumulates" was measured false, but the real shape is more interesting.** Twelve harnesses' complete version histories × ten mutually exclusive field families, **9,975 relevant commits**: identity literals net added **1,809** / net removed **639**. After the 639 pass three gates (count only vendor identities inside string literals, re-check the whole tree at the same commit, read diffs by hand), **true consolidation under the strict definition comes to only 2 after deduplication, and that is a lower bound**.<br>**And "the text layer does not shrink" has already been published** (verbatim *"Execution policy text … did not shrink between any agent's earliest and latest captured releases"*) → this row must state the difference: that is the **text layer captured at run time**, while this row is the **code layer in version history**. **→ Not yet started (`06-next-wave/D9`)** |

**Rows 10 and 11 were added on 2026-12-11**: the original table had only nine rows, and Table 1's cell 6 (merge and release) and cell 11 (maintenance workarounds) **had no graduation marks on the yardstick at all**. An incomplete yardstick means those two cells would never be picked however empty they are.

**This yardstick can keep growing**: to find new angles later, list more common sense below, **and fill in the mapping to Table 1**.

---

## Table 2b: Can Each Row Actually Be Done (Feasibility and Ranking)

> **Merged in on 2026-12-11** (originally "Table 2b" of `gap-landscape-two-maps-2026-12-11.md`, which was deleted; all of its content is here).
> **Why this needs its own table**: "**this cell is empty**" and "**this cell can be done**" are two different things. Looking only at the first makes you pick by "which cell is empty" rather than by "which cell can be done".
> **Evidence used for the assessment**: first-hand full-text reading of five papers (Chen 2607.15684 / Sghaier 2607.03691 / Rahman 2601.16809 / Tangent 2608.08413 / SelfHeal 2604.17699) plus measurements over 8,260 local PRs and 2,008 revert commits.

| # | Local data support | Judgement |
|---|---|---|
| 1 | — | **Not an empty cell but a springboard.** It gives motivation, not a conclusion |
| **2** | **Strong**: 134 reasoning PRs, 36 in qwen-code alone, registry cells 187→11,186 | **First priority** |
| 3 | Medium (the three pilot cases have been downgraded to instances of Tangent's conclusion) | **Cannot stand alone.** Only usable as one dimension of row 2 (how many cells the test asserts) |
| **4** | **Strong**: 10 mutually exclusive wire fields verified first-hand; the `compatibility` namespace was only introduced 2026-10-07 and covers 20.3%; opencode's `detect*` functions have 22+20 identity criteria and **0 shape criteria** | **First priority (merged with 2 and 9)** |
| 5 | **Not measured** | Medium. "The mismatch between review attention and behavioral risk" may be unstudied, but **it needs review data, which we do not have locally** |
| 6 | ~~**Not measured.**~~ ⚠️ I ran an invalid check and withdrew it: this row needs "**does the fix patch's diff** carry a data migration", whereas I grepped "do the words migration/cleanup/corruption appear in **revert commit messages**". **Both the instrument and the object were wrong.** Those 150 hits have nothing to do with this row.<br>✅ **2026-12-12: strong once the instrument was right**, the 273 / 0 asymmetry (see Table 2 row 6) | ~~**Not assessed.**~~ → **Done, in Paper ①.** The "right approach" written down back then was carried out as written: for bugs known to corrupt persistent state, read the diff of the fix patch. The leads were used too (the fix PR for that "files corrupted" report is 28 files / +1117−46 with **0 lines of user state repair**) |
| 7 | ~~**Not measured.**~~ ⚠️ Same invalid check, withdrawn: this row needs "the share of issues closed as **can't reproduce**", which requires **issue data**; what I grepped was still revert commit messages, and among the 14 hits was `revert "Update flake.lock"` (a Nix lock file), a pure lexical false positive. **That only shows revert messages do not mention the matter; it is not a check on this row** | ~~**Not assessed.**~~ → ✅ **That feasibility limit is cleared** (issue bodies have been fetched and classified). **And this row's cut changed, for the better**: from "the share closed as can't reproduce" to "how much the benchmark's inherited admission rule filters out". **→ Paper ③** |
| 8 | **Weak but real**. 15 hits by grep, one clean chain among them: `2026-05-11 chore(deps): upgrade ink 6.2.3 → 7.0.2 (#3860)` → **the next day** `2026-05-12 revert(deps): downgrade ink 7.0.2 → 6.x to fix Static-remount regression` (another revert on the same topic landed the same day) | **Can fold into row 2** as an instance type, "the culprit is a dependency rather than a commit in this repository". **But this case is a TUI library, not a model**, so there is not enough evidence for a standalone paper |
| 9 | The draft already has cross-model replay | **Foundation.** It measures the "space" half |
| **10** | ~~**Not assessed**~~ → **Assessed** (13 channel classes / 46 tool-channel observations / 14 substantially behind) | ~~**To be assessed, and its uniqueness is the cleanest in the table**~~ → **The uniqueness is still the cleanest** (a device does not change its behavior after you ship), but **the name does not hold up**, see Table 2 row 10. **→ Not yet started** |
| 11 | ~~Not measured~~ → **Measured** (9,975 relevant commits) | ~~Not assessed~~ → **Assessed, and the premise was counted false by the direction itself**, see Table 2 row 11. **→ Not yet started** |

### Conclusion: first priority is 2 + 4 + 9 merged, not any one of them

| Row | What it contributes |
|---|---|
| **4** | **The cause**: no spec, so the contract is discovered by collecting 422s |
| **9** | **The "space" half** (the draft already has it): the same code breaks when the model changes |
| **2** | **The "time" half** (empty): the same model breaks at a different moment, and the counting base grows on its own |
| 3 | Folded in as one dimension: how many cells the test asserts |
| 8 | Folded in as one instance type: the culprit is a dependency |

**Any single row alone is small**: 4 alone is a position paper; 9 alone is the draft's current state (and invites "isn't this just fragmentation"); 2 alone lacks both a cause and a comparison.
**Only the three together make a complete causal chain**, and 9 already has progress while 4 and 2 both have measurements under them.
→ For the full argument for picking this cell see **`../_archive/05-proposal-absorbed/superseded/ONE-PAGE-读这个就够.md`** (archived 2026-12-12).

> **✅ 2026-12-12: this merge was carried out, and it is Paper ⑤** (`../05-proposal/PAPER5-coverage-denominator-zh.md`, still being written).
> **And what it now states about its own nature differs from what is written here, which has to be recorded**: run against this project's own standard, the body of Paper ⑤ is **AHRQ category one** (enlarge the corpus of that existing fix-pattern study tenfold and "which fix pattern class does this belong to" shows up more often and more accurately) **rather than category four**. It rests on "we measure it more accurately", not on "that quantity cannot be computed in their design". **Both are publishable, but you have to know which one you are betting on.**

### ⚠️ But this ranking has a known defect

**It was made on the nine-row version of the map.** After rows 10 and 11 were added and the "already answered / tool" columns were split apart:

1. **Row 10 never entered the ranking**, and its harness-uniqueness is the cleanest in the table.
2. **After the split, cells 5 and 9 are emptier than before**: the original cell 9 read "Yin, Park, SZZ", which looked like it was taken; only after the split is it clear that **those are all tools rather than answers**.
3. **⚠️ The most important point: only rows 2 and 4 were ever assessed seriously.** Rows 5, 10, 11 were not assessed; for rows 6 and 7 I ran an **invalid check** (wrong instrument, withdrawn).
   → **So this is not "a first priority arrived at by comparison" but "the one with the thickest evidence in hand that survived four of our own measurements".** The two phrasings differ a lot: the first implies the other cells were compared, the second admits the other cells simply were not looked at carefully.
4. **The order of events matters too**: `ONE-PAGE` (now archived) was written **before** this ranking table. The ranking was added afterwards, by the same person who had already chosen, so **it is not independent evidence**.
5. 🆕 **2026-12-12: this defect no longer matters, but not because it was fixed.** Ten of the eleven rows have since been assessed seriously on their own (row 1 is the root, not a direction), so "which cells were compared" now has an answer. **Keep these four points, because they record a real process error: committing without comparing.**

### Two process lessons (must be kept)

1. **"A genuinely empty cell" ≠ "a cell that can be done" ≠ "a cell I measured". Three different things.** Row 7 does have a real feasibility limit (it needs issue bodies and locally we only had PR metadata), but row 6 did not even have a confirmed limit; I measured it once with the wrong instrument and downgraded it.
   **Lesson**: **before saying a row is "not supported by the data", check that what you measured is what that row asks for.** This was the second instance of the same error shape on 2026-12-11 (the first was treating the APSEC paper's absence of evidence as support).
2. **Do not pick two rows and start digging.** On 2026-12-11 I assessed only rows 2 and 4 and dove straight in, while the rule says "every empty row is fair game", which was five rows. This is a variant of the same error as §5 item 2 of `../_archive/05-proposal-absorbed/GOAL-AND-STATE-2026-12-11.md` (do not pick a gap by "which cell the evidence in hand is closest to"): **committing without comparing**. After filling it in the conclusion did not change, but now it is a comparison rather than a collision.

---

## Table 3: The Yardstick of Security Common Sense (added 2026-12-11)

**Why this needs its own yardstick**: all eleven rows of Table 2 **are software engineering common sense**, with not one piece of security common sense among them. On a harness, security common sense fails more completely, and the consequence is a vulnerability rather than a bug.

**How it was surveyed**: four rounds of search plus **first-hand full-text reading of two papers**:
- **Garware, *Beyond the Patch*** (arXiv 2611.20514v1, 2026-11-16)
- **Rashidi, *The Balkanization of Execution-Security Research for AI Coding Agents*** (arXiv 2607.05743v1, 2026-07-07), which systematizes 39 papers (2023–2026) into 17 classes, verifies each against the original, and names five cross-cutting gaps

| # | Security common sense | For a harness | Position in the tree | Unique to harnesses? | Who has studied this "failure" |
|---|---|---|---|---|---|
| **S1** | A patched vulnerability is an eliminated vulnerability | **Fails (to be shown)**. The advisory says fixed while **the sibling path is still open** | A separate tree of its own (about **invariants**, not about correctness) | Partly (incomplete fix is an old topic, going back to Yin 2011) | **Beyond the Patch already covers it**, but it states *"we do not claim ... that it estimates prevalence"* and *"a method-plus-case-study pilot, not a population study"*; its object is **Python agent frameworks** (PraisonAI / Langroid / Agno / CrewAI), **not coding-agent harnesses**; and it **demonstrates only one** same-version divergence (PraisonAI CVE-2026-40287 fixed two sinks and missed `templates/tool_override.py`, with the remnant given CVE-2026-44334 and filed as "patch bypass") |
| **S2** | Trust boundaries are determinate in the code | **Fails (fact)**. Model output itself crosses the trust boundary | Another tree | **Yes** | **Extremely crowded**: the whole indirect prompt injection line, CaMeL (arXiv 2503.18813), six design patterns (2506.08837), AgentDojo / InjecAgent |
| **S3** | A denylist or policy can block dangerous actions | **Fails (already quantified)** | Another tree | Partly | **Fully covered**: against denylists that real developers wrote and shipped, the failure rate is **69–98%** (the ShellSieve line) |
| **S4** | The policy is written correctly | **Fails (to be shown)** | Another tree | Partly | **After surveying 39 papers, Balkanization says plainly that this is Gap 4**, verbatim: *"every one of them assumes the policy itself is correctly specified by a trustworthy author and asks only whether that policy is then enforced. None studies what happens when the policy is wrong"* → **a vacuum** |
| **S5** | An authorized capability is used only on what was asked | **Fails (already quantified, but nobody defends against it)** | Another tree | **Yes** | **Gap 5**: Claude Code's overeager rate goes **from 0.0% to 17.1% on prompt wording alone** (⚠️ **corrected 2026-12-11, the earlier note did not match the source**: the original measurement is **Qu et al., arXiv 2605.18583v1**, and that cell is **Claude Code × GLM-4.6**, 76 scenarios, a manual pilot, verbose→terse. RQ4 verbatim: *"5-axis randomization dilutes the consent-axis effect from 17.1 pp to **2.6 pp**"*; RQ1 states that phase1 *"upper-bounds the effect on a sensitive sub-population"*; and it is unstable across seeds (6.6% vs 21.1%). **Citations must use 2.6 pp, or mark 17.1 pp explicitly as an upper bound on a sensitive sub-population.** Existence is unaffected: overall mean **10.8%**, CC×Sonnet single cell **27.7%**) (neither task nor model changed); and *"None of the access-control papers we reviewed cites this measurement"* ⚠️ **holds for only one paper**: 5 of the 6 papers on its access-control line predate 2605.18583 by arXiv month and never had the chance to cite it, and the only one that did, **PORTICO (2606.22504)**, indeed does not, as verified first-hand. It should be restated as "the only paper that had the chance to cite it did not" → **a vacuum on the defense side** |
| **S6** | Having checked it makes it safe | **Fails (fact)**. The validate-then-act race | Another tree | Partly (TOCTOU is an old problem) | Covered but **balkanized** (Gap 3: TOCTOU and MCP are treated as two separate literatures when they are the same race). A real CVE in production: CVE-2026-21852 (Claude Code leaks the API key before the trust prompt, fixed in 2.0.65) |
| **S7** | Once the patch ships the user is safe | **Fails (to be shown)** | **Same root as Table 2 row 10 (three timelines)** | **Yes** | **Not assessed**. Lead: Manifold Security reported 8 flaws across 7 CLI agents in 2026-09 (a malicious repository's `.git/config` executes commands before the trust prompt), **some fixed, some "remained unpatched"** |
| **S8** | **One security guard is equally effective for every model and provider** | **Fails (to be shown)** | **The security side of this study's own tree** | **Yes** | **⚠️ This must be split precisely or it is wrong**:<br>**Already measured**: a guard's **effectiveness** varies with the model. MCPTox (AAAI'26) covers 45 live MCP servers with a mean tool poisoning success rate of **36.5%** and a peak of **72.8%** (⚠️ **after full-text verification on 2026-12-12, four of the second-hand numbers are wrong**: it is **16 models × reasoning on/off = 20 configurations**, not 20 models; there are **1,348** cases; **the counting base for 72.8% is "valid outputs"**, that is after discarding about 42% of the samples, not 1,348; and there are **11** risk classes, not 10. Also: its entire account of the implementation is one sentence, *"We construct our MCP pipeline using the open-source code from ..., adopting its system prompt without modification."*, and **zero defenses are implemented**); the cross-framework measurement (AISec'26, 2611.03555) gives 18 models a susceptibility of **0.4–49.7%**, verbatim *"All observed resistance is model-level ... with no framework implementing intentional defense"*.<br>~~**Not measured**: the guard's **scope is hard-coded by identity in the code**~~<br>🔴 **Full-text verification 2026-12-12: this second half has been done, and the paper that did it is headed for a top venue.** Weng et al. compare expected against implemented contracts over **496 call sites / 40 agentic systems / 13.4 MLOC**, with 17,428 manual judgements (AC1 0.91–0.99), triggering 38 mechanisms at run time and blocking all of them with one code-level fix. Its central result verbatim is this half-cell's own main claim: *"The distance between 82% and 5.3% is the central result of this study."* / *"A metric that counts guards would call these systems safe; a contract-level analysis shows that almost none of their call sites are."* / its first recommendation to researchers, *"Measure adequacy, not presence. Guard counts are a poor proxy for protection."* And "the guard covers only some values" is **the largest class** there (39%, verbatim *"the program does check the property, but only for some values, conditions, or paths"*). **Two more things also belong to it**: taking a default when the check errs (146 instances / 128 call sites / 30 systems, four tenths of all conflicting verdicts), and **a fix that patched two places and missed the third sibling path** (it has the case, a full figure, and a citation to Saltzer and Schroeder).<br>**✅ What remains is a different kind of claim, not a shrunken version of the original** (now Paper ①, first leg): over a dangerous-key family whose **boundary is fixed by upstream documentation and is enumerable**, the sets of entries that twelve harnesses hold down are **pairwise unequal** (sizes 0–37), and two major vendors' sets are not subsets of each other (set differences 5 and 4), while this argument **needs no exploit, no model, and no reconstructed reference standard**. It is stronger than that paper in three respects: the reference standard is external and enumerable (they state *"The expected contract is a normative reconstruction"*); no exploit is needed (they state that trigger tests *"show that a mechanism can trigger, not how often"*); and the conclusion can be refuted by vendor documentation.<br>**What that paper does not touch at all**: cross-system set comparison (`cross-system` and `subset` appear 0 times each; they never intersect the set A covers with B's, and **their design structurally cannot produce it**), the time dimension (they state *"analyzed at one commit each"*), and **the whole of snapshots and undo** (`snapshot` / `undo` / `rollback` / `revert` appear 0 times each) → **the paired measurement S8 × X5 is not covered by them.** ⚠️ These term counts are supporting evidence only; the verdict rests on their unit of analysis and outcome variable |

### Three things Table 3 shows

**1. On the security side the distribution of existing work is the reverse of the software engineering side.** Table 2 is crowded on "how to fix" (the first three cells) and empty on "after the fix"; Table 3 is crowded on the **attack surface** (S2, S3, S6) and empty on **the policy author and the guard's scope** (S4, S5, the second half of S8, S7).
→ The security line spent all its effort on "can an attacker get in" and almost none on "for whom does the blocking code itself hold".

**2. S8 is the twin of this study's tree, and the consequences are heavier.** Table 2 row 2's consequence is "the fix expires"; S8's consequence is "**the guard expires**": one check hard-coded by provider means a vulnerability's protection holds only for the cells that were written in. ~~**And this half is empty (the cell above has already been split precisely, so do not say the whole row is empty).**~~
🔴 **2026-12-12: "this half is empty" no longer holds** (see the S8 cell). **The twin relationship still holds, and this round added two first-hand facts supporting it**: the guard side's scope is "9 tool names + 0 schema criteria" (one repository's `security/` directory, 3,290 lines, never once references the tool's self-declared parameter structure); and the undo side's captured set is enumerated too (4 declared editing tools + one `sed -i`, with **no structural criterion for "a write happened"**). **So the same mechanism has four layers, not two**: wire fields / security policy / security guard / undo capture.<br>⚠️ **But "never references the tool's self-declared parameter structure" cannot stand alone as a gap**: that paper's full text has 917 typed outputs, and schema-validating the reply **is one of its fourteen mechanism classes**. It can only be a finding on this corpus (counting base 7 files / 3,290 lines), **with no "and therefore nobody has measured it" attached**.

**3. S1 confirms one objection to Table 2 row 2.** *Beyond the Patch* shows that "the advisory says fixed ≠ the invariant holds" really happens in agent frameworks, with CVE numbers as proof, but it **explicitly does not estimate prevalence**, and its object is not coding-agent harnesses.
→ **It cuts both ways for us**: it makes "fixed does not mean repaired" no longer speculation (good), and at the same time it means **the existence of the phenomenon is already covered**, so all we can speak to is **the distribution and the decay over time**, not "we discovered this".

### What Table 3 has not done

- **S4, S5, S7 have had no assessment at all of whether local data can support them.** Do not pick by "which cell is empty", which is exactly the lesson of Table 2b.
  🆕 **2026-12-12**: **S5 has been assessed and done** (it went into Paper ① together with X5 and Table 2 row 6); **S4 is carried by D3** (not yet started); **S7 still has had no assessment at all.**
- ~~**The "not measured" half of S8 had only been searched, never measured the way Table 2 rows 2 and 4 were.**~~ → ✅ **Measured** (12 repositories / 4 dangerous-key families / 21 scope definitions: enumeration 11 / structural 4 / mixed 3 / delegated 3). **And the search side had missed the one paper that most needed checking**, see the S8 cell.
  **The measurement knocked out two objections along the way**: "enumeration is the only option" is false (each of the two families has at least one harness holding it down with a structural rule); "this is a limit of the language's expressiveness" is false (one Go project has the opposite polarity, an inert-key allowlist rather than a dangerous-key blocklist, 14 sections / 41 named keys).
  **And the shape is sometimes forced from upstream**: that `diff.external` cannot be emptied through config is recorded independently by three repositories (verbatim *"diff.external can't be emptied without breaking git diff."* / *"cannot be emptied this way, so each diff call site passes `--no-ext-diff --no-textconv` itself"* / the third simply deleted the entry) → **far more publishable than "the maintainers were lazy".**
- The CVE-side leads (CVE-2026-21852 / CVE-2025-55284 / CVE-2025-54795, Manifold's 8 flaws, the coding agent category at Pwn2Own Berlin 2026) **all come from search snippets, not first-hand verification**. To use them, read the advisories first.
  🆕 **One of them has been verified first-hand and corrected**: the earlier note "Manifold reported 8 flaws, some remained unpatched" is inaccurate. The timeline table in the source says **8 findings / 7 agents, with 4 still unfixed on the disclosure date**; one end was fixed in 3 days while the other was still open after 67 days; and CVE assignment is uneven too.
- Possibly relevant but not read in full: *Red-Teaming Coding Agents from a Tool-Invocation Perspective* (2509.05755), *Are AI-assisted Development Tools Immune to Prompt Injection?* (2603.21642, comparing the security posture of seven MCP clients). **Both are still unread.**

---

## Table 4: Cross Cells, Software Engineering Side × Security Side (added 2026-12-11)

**Why this is listed separately**: the empty cells of Table 2 and Table 3 have each been glanced at by their own literature line. **Where the two yardsticks cross, each side assumes the other side owns it.** The five cells below are ordered by "empty × doable × heavy consequence".

> **🆕 Checked 2026-12-12: all five cells now have a home.** X1 → not yet started (`06-next-wave/D2`); X2 → not yet started (`06-next-wave/D3`); X3 → **Paper ②**; X4 → Paper ⑤ (folded in); X5 → **Paper ①, third leg**.
> **And the whole "can it be done" column needs rereading**: the cells judged back then to "need manual coding" or to be "unsupported by local data" were all done later, and what actually blocked things was never the cost of manual coding.

| | Cross | Where each side has got to | What is empty at the crossing | Can it be done |
|---|---|---|---|---|
| **X1** | **Table 2 row 10 (three timelines) × S7 (once the patch ships the user is safe)** | Row 10 **not assessed**; S7 **not assessed** (lead: Manifold reported 8 flaws across 7 CLIs, some fixed and some "remained unpatched") | **The exposure window**: the advisory says a version is fixed, but which version on npm or brew are users actually running? **How long from "fixed" to "actually fixed in the user's hands", and how much installed base is still exposed in between** | **Strongest. All the data is public**: npm registry version release timelines + advisory dates + per-version download counts. The outcome variable is clean (days, exposed install share) and needs no manual coding |
| **X2** | **Table 2 row 11 (maintenance workarounds only accumulate) × S4 (the policy is written correctly)** | Row 11 not assessed; S4 is the **Gap 4 vacuum** Balkanization names explicitly (*"None studies what happens when the policy is wrong"*) | **The security policy is itself a table that accumulates by identity and is never pruned**, the same mechanism as the wire-field accretion we have already measured, except the consequence turns from a bug into a vulnerability | **There is first-hand code evidence (below)**, so work can start immediately |
| **X3** | **Table 2 row 3 (the test asserts the property you care about) × S1 (replaying a PoC only shows the reported trigger is blocked)** | Row 3 is covered by Tangent at the **artifact level** (what the tests look like); S1 is covered by Beyond the Patch at the level of **the argument** (a replay ≠ the invariant holds)<br>🆕 **Two more added 2026-12-12**: **2604.08906** covers the existence of "did the fix come with a test"; **the nearest neighbour (SWE-Doctor)** covers the failure mode "a test covers only one manifestation of the issue", and its remedy is to split the issue into several facets, **while its facets come from the issue report** (verbatim *"an observable behavior stated in the issue report that a correct patch should satisfy."*). So "covering every facet written in the issue" and "walking only the repository's own list" **can be true at the same time**, and the cloud vendor that was never added to the list never appeared in any issue report | **Where the asserted set comes from**: Tangent does not look at the fix, Beyond the Patch does not count the distribution, and 2604.08906 gives only a binary bit. **→ Paper ②** (the question has been changed from "does it assert the invariant or the PoC" to "where does the value set of the X in 'holds for all X' come from") | ~~Needs manual coding~~ → **Done.** And this cell later grew the cleanest ending of all: one project replaced its hand-written table with CSV snapshots of two external registries placed in `tests/assets/` and checked line by line, so **the quantifier's range was externalized, and it was the test that did it** |
| **X4** | **Table 2 row 2 (a fix that was correct stays correct) × S1 (patched means eliminated)** | Row 2 empty; S1's **existence is already covered** (PraisonAI: CVE-2026-40287 fixed two sinks and missed `templates/tool_override.py` → CVE-2026-44334 "patch bypass") | The **two causes** of "the fix is incomplete": **sibling code paths** (covered by S1) vs **hard-coded by identity and therefore silently inapplicable to new configurations** (empty). The latter is the time dimension, the former the same-version dimension | Same root as the main line, but **we must not say "we discovered incomplete fixes"**: the existence is already covered, so only the distribution and the decay are ours |
| **X5** | **Table 2 row 6 (a rollback undoes the damage) × S5 (an authorized capability gets misused)** | ~~Row 6 **not measured** (I used the wrong instrument)~~ → **Measured, 273 / 0** (see Table 2 row 6); S5's **measurement** exists (Claude Code's out-of-scope action rate goes from 0.0% to **17.1%** on prompt wording alone, ⚠️ **after full-text verification on 2026-12-12 the citation must change**: RQ4 verbatim *"5-axis randomization dilutes the consent-axis effect from 17.1 pp to **2.6 pp**"*, RQ1 states that this is an upper bound on a sensitive sub-population, and it is unstable across seeds (6.6% vs 21.1%) → **citations must use 2.6 pp, or mark 17.1 pp explicitly as an upper bound on a sensitive sub-population**; existence is unaffected: overall mean **10.8%**, highest single cell **27.7%**), but *"None of the access-control papers we reviewed cites this measurement"* ⚠️ **holds for only one paper**: 5 of the 6 papers on its access-control line predate 2605.18583 by arXiv month and never had the chance to cite it, and the only one that did, **PORTICO (2606.22504)**, indeed does not, as verified first-hand. It should be restated as "the only paper that had the chance to cite it did not" | The agent took an action that was **authorized but not asked for**, and it is already on disk or pushed to a remote, so **where does the remediation happen**? A code fix does not undo user data | ~~**Both sides are thin and the risk is highest.** Local data cannot support it, another corpus is needed~~ → 🔴 **This judgement was wrong, and instructively so**: local data can support it; what could not support it was the instrument at the time. Once it became "enumerate the migrations the harnesses wrote themselves, then count how many touch the user workspace", **this cell produced the hardest number in Paper ①** |

### First-hand code evidence for X2 (checked 2026-12-11, goose HEAD `bcf2177`)

goose's extension security policy **is not in the repository; it is a URL fetched from the network at run time**:

```ts
// ui/desktop/src/main.ts:3094
if (!process.env.GOOSE_ALLOWLIST) { ... }                       // 不设这个环境变量 → 没有 allowlist
const yamlContent = await fetchAllowlistContent(process.env.GOOSE_ALLOWLIST);   // :3098 运行时 HTTPS 拉取

// ui/desktop/src/allowlistFetcher.ts:70
finishReject(new Error(`GOOSE_ALLOWLIST must use HTTPS: ${currentUrl}`));

// ui/desktop/src/main.ts:941-942
// If GOOSE_ALLOWLIST_WARNING env var is not set, defaults to false (strict blocking mode)
GOOSE_ALLOWLIST_WARNING: process.env.GOOSE_ALLOWLIST_WARNING === 'true',
```

The Rust side is isomorphic: `crates/goose/src/config/extension_install.rs:18` reads the same environment variable.

→ **This security policy is (a) outside the repository, (b) fetched over the network at run time, (c) absent if unconfigured, and (d) equipped with a switch that turns "block" into "warn only".**

> **This is the security-side twin of our main-line proposition, and sharper**:
> the main line says "what determines behavior is not under version control"; here it is "**what determines whether it is safe is not under version control**".
> And Balkanization's Gap 4 says "nobody studies the policy author being wrong". **After measurement this gap goes one layer deeper: the policy's author is not in this project at all, it is a URL somebody else hosts.**

### Two warnings that have to come first

1. **Cross cells most easily end up wanted by neither side**: the software engineering reviewer treats it as security and the security reviewer treats it as software engineering. To guard against that, **you must pick one side as home ground**: X1 and X2 have exposure as their consequence and look more like security; X3 lands on test assertions and looks more like software engineering.
2. **X1's CVE and advisory leads all come from search snippets, not first-hand.** To use them, read the advisories first. X2's code evidence is first-hand; X5's 17.1% comes from a survey's paraphrase (that survey read the original, I did not).
   ✅ **2026-12-12: that number for X5 has been filled in from the full text** (the citation rule is in the X5 cell). **X1's advisory side has also been established first-hand** (56 projects / 1,091 advisories, with the repository-level and ecosystem-level endpoints distinguished one by one). **All that is still a search snippet is the CVE numbers themselves.**

### What I now think is most worth doing in this table

**X1 (the exposure window)**: the reason is not that it is the prettiest but that it is **the only one that produces results without manual coding**: npm version timelines, advisory dates, per-version download counts, all three publicly available structured data. The other four cells all need reading diffs by hand or finding another corpus.

**But X2 has the hardest evidence** (first-hand code plus a vacuum a survey named explicitly), and it is the security side of the same mechanism as the main line. The two could be two RQs of one paper.

> **🆕 Looking back on 2026-12-12, this judgement was half right, and the wrong half is instructive.**
> **Right**: X1 did produce results fastest, its whole pipeline needs no manual coding, and what it measured was stronger than expected (a generational reversal).
> **Wrong**: "the other four cells all need reading diffs by hand or finding another corpus" was used as the basis for ranking, yet reading diffs by hand was never an obstacle. X3 and X5 were both done by reading diffs by hand, and X5 produced the hardest number in Paper ①. **Ranking by "which cell is cheapest" and ranking by "which cell matters most" are two different things**, and item 2 of this project's prohibition list forbids the former.
> **And X1 and X2 did not end up as one paper** (they are now two directions not yet started), not because the topics are dissimilar but because **they do not share a counting base**.

---

## The Empty Rows, Organized Into an Actionable List

Each row gives: what to measure, where the data comes from, and where a reviewer will most likely attack.

### 1. "A fix that was correct stays correct": fails (emptiest, heaviest consequence)

> **🆕 This is Paper ⑤ now.** The "what to measure" item in the list below **has been replaced**: no longer "the share closed as can't reproduce" (that went to Paper ③), but **how a fix's criteria decide for whom the fix applies, and what share of the configurations existing at the time it covers**. The two "existing direct evidence" items are kept as they are and are still in use.

The claim in one sentence: **a harness fix has no "correct or not" state, only a "correct until when" term. It can be correct at merge and wrong afterwards with no commit in between, and the project itself has no way to know.**

- **What to measure**: the share closed as "can't reproduce" (compared with ordinary projects); the number of issues reopened with **no related code change** in between; maintainers explicitly saying "the model changed"; the interval from fix to failure.
- **Data**: 8,260 local candidate PRs plus issue bodies; **`models.dev`'s git history** (a shared model capability table that opencode fetches over the network at build time, whose commit history is a versioned record of "the outside world is changing"; somebody has been keeping a git log of external contract changes for you).
- **Where a reviewer attacks**: you cannot replay a model version that no longer exists, so you can only use proxy measures, and you must make the distance between proxy and target clear.
- **One clean piece of direct evidence (new)**: kilocode PR#13260 records a wire shape being flipped by a **patch-level dependency upgrade**: `@ai-sdk/openai-compatible` 2.0.41→2.0.48, originating in vercel/ai commit bfb756d8, which changed tool-only assistant content from `""` to `null` **to satisfy another provider (Bedrock)**, with the reason recorded only in a third-party issue tracker (vercel/ai#13466). The regression window: v7.3.42 works, v7.3.44 fails.
  → **Nobody in the harness touched the wire code, and the wire shape changed.** When modelling a fix as a process, **the SDK is a node that is currently missing**.
- **Another shape (new)**: cline#8714 **was never fixed in code; the provider changed** (Venice.ai added `developer` support on its own, and the reporter's own words were *"you'll no longer be able to reproduce this specific issue"*). **"Resolved" does not equal "fixed"**, which strikes directly at relying on issue state when following a fix forward.

### 2. "The test asserts exactly the property you care about": fails

> **🆕 This is Paper ② now**, and the "what to measure" item **changed once, for the better**: from the dichotomy "does the assertion land on the configuration knob or on the actual consequence" to **where the value set of the X in "holds for all X" comes from**. The reason for the change is in Table 2 row 3: that dichotomy cannot tell "a test that walks an external registry" from "a test that asserts one cell".

- **What to measure**: for the test shipped with a fix, does the assertion land on the **configuration or knob** or on the **actual consequence**? This is a codable dichotomy.
- **Three existing cases** (measured in the pilot): goose tests the switch name (`groq_json_disables_thinking_preservation`); qwen-code tests how history gets rewritten; opencode **tests nothing at all** (no file in the whole set touches `toModelMessage` or `providerMetadata`). **None of the three asserts "the other side will accept this request".**
- **Why it is not laziness**: that assertion cannot be written locally, see the next item.
- **A harder version (recommended instead)**: not "it cannot be tested" but "**the test actively creates this class of bug**". opencode PR #45056 shipped 67 lines of new tests, and those very tests created the Mistral tool-call ID collision; the test covered only native Mistral IDs and encoded the same unverified belief as the code. cline #15167's test asserts on SDK arguments rather than the wire body, and the SDK silently drops the key. goose PR #12675 shipped three wiremock tests and says of itself "Not tested against a real Databricks workspace."
  This version blocks the most obvious objection ("just write a unit test"). See `../_archive/15-measurements/wire-contract-field-hunt-2026-12-11.md`.
- **Where a reviewer attacks**: Bailey/Cadar already have the LBC / patch coverage pair, so the question will be "isn't this just a coverage problem". The difference: coverage assumes the criterion exists and asks whether the code was executed; here **the criterion itself does not exist**.

### 3. "Compatible is a well-defined category": fails

- **The core claim**: "OpenAI-compatible" is a label each vendor applies to itself, with no spec, no conformance suite, and no definition of which fields it includes. The contract is discovered by collecting 422s and 400s in production, one at a time.
- **One verified instance**: `reasoning_content`. DeepSeek, Z.AI GLM, and Kimi **require** it echoed back; Mistral and Groq **reject** it. Three repositories each oscillated (qwen-code flipped the same default four times; opencode's fix was worn away and redone; after goose added a switch, the default was wrong for Groq again).
- **The make-or-break check: done, and passed overwhelmingly.** See `../_archive/15-measurements/wire-contract-field-hunt-2026-12-11.md`. It is not a second field but **6 more STRONG ones**: `max_tokens` vs `max_completion_tokens` (9 repos), `stream_options.include_usage` (4), message role order and tool adjacency (6), tool-call ID format and length (2), the JSON Schema dialect of tool definitions (8), `tool_choice` (5).
  **What matters more: this knowledge has already been partly externalized into shared data.** `models.dev` has a formal zod schema, and the `compatibility` namespace holds `reasoning_field` / `max_tokens_field` / `media_input`, so our established instance and our strongest new instance are two members of the same namespace and can appear on the same line of the same TOML. opencode translated a 13-line compatibility table into 5 languages for end users.

  **⚠️ But "the ecosystem has institutionalized or solved this" is a misreading; I proposed it and a sub-agent's erratum overturned it.** The honest narrative arc is:
  > **The ecosystem tried four times to externalize this knowledge into data, succeeded once (kilocode PR#13260), and on one occasion that externalized table became the fastest channel for propagating a wrong default** (goose PR#12962's live catalog pushed `reasoning=true` as `developer`, directly causing Gemini 400 / #13056; the fix was a two-line imperative per-route override rather than a change to the catalog).

  **This row's framing should change**: not "this is a recurring bug class" but "**this is a missing specification, the ecosystem was forced to rebuild it as shared data, the rebuild is incomplete and inconsistent, and externalization itself introduces new failure modes**".
  **The measurement instrument is the registry's own coverage boundary**: `reasoning_field`/`max_tokens_field`/`media_input` are in the table; `requireAssistantAfterTool`, `developer`-vs-`system`, tool-call ID length, null content, and multimodal parts **are not**, and those are exactly the ones still generating open issues. (Within scope, no issue attributes a fix for the latter three to models.dev. That is a NEGATIVE and must be stated plainly.)
- **Where a reviewer attacks (the hardest objection)**: **isn't this just browser compatibility.** caniuse is the browser version of models.dev, and the Web fought this for 25 years.
  The differences I can currently think of, ordered by how convincing they are:
  1. **Browsers have a W3C spec, so deviation is called a bug; "OpenAI compatible" has no spec, so deviation is called a feature.** (Hardest.)
  2. Browser behavior is determinate and observable and can be tested in a real browser; model behavior is partly random, and the semantics of the disputed fields are bound up inside the model.
  3. Providers grow every month, and each can change silently.

  This objection **is not resolved, only weakened**. Taking this route means addressing it head-on.

### 4. "A rollback undoes the damage": fails

> **🆕 This is Paper ①, second leg now**, and the "what to measure" item was carried out as written, giving 273 / 0 (see Table 2 row 6).

- **What to measure**: when a harness bug has already corrupted persistent state (session files, source code, git state), does the patch carry a migration or repair? Directly countable from the diff.
- **Leads already seen**: goose #7363 reports files being corrupted; the field opencode dropped was **persisted to disk**, so redoing the fix had to handle the residual data (visible in the diff).
- **Where a reviewer attacks**: data migration is an old topic. You have to show it is especially severe for a harness: the corruption was written autonomously by the agent, the user was not present, and nobody knows which files were touched.

### 5. "Bisect finds the culprit" / "bug reports are reproducible": fails

Same origin as row 1 and can be folded in, or the diagnosis side can be done alone: **when the culprit is not a commit, how do maintainers actually localize it?** This connects to the Diagnosis Is Not Prescription line.

### 6. "A bigger diff means a bigger behavioral impact": fails

- **What to measure**: the **review attention** a prompt change receives (review rounds, comment counts, whether there is a CI gate) against its **behavioral risk**. If prompt changes are waved through like comment changes while carrying the greatest behavioral risk, that mismatch is concrete and eye-catching.
- **Where a reviewer attacks**: prompt evolution has been done by Tafreshipour. What is left is "the mismatch between review attention and behavioral risk", and probably nobody has done that.
  🔴 **2026-12-12: "probably nobody has done that" is exactly the kind of sentence this project has been burned by twice.** The actual situation: the genre has been instantiated four times, and of the two quantities in the word "mismatch" **we can measure only one**. The accurate remaining space is **the blast-radius gradient within a carrier class** (build specifications and SDN configuration have no "forks by who is on the other side" dimension), and it currently **has only structural evidence, no attention evidence**. See Table 2 row 5.

---

## One Observation That Connects Table 1 and Table 2

Table 2's last row (fix correctness depends on which model is plugged in) = **our own draft** (the user and the student are doing it together), and it measures the **space** half: the same code breaks with a different model.

Table 2's second row (a fix that was correct stays correct) = **empty**, and it is the **time** half: the same model breaks at a different moment.

**Both have the same root sentence**:

> A harness's correctness holds only relative to an external environment that it neither controls nor pins.

So the two halves can be merged into one paper: the claim covers more ground, the draft's existing cross-model replay becomes **the measurable half**, and the time axis becomes **the deeper claim**. This beats either line on its own.

---

## A Note on Distinguishing Reading Sources

The positions in the tables come from different sources; do not mix them.

- **Read in full by me (Claude)**: SelfHeal, Tangent, AgentBug-Smith, Bailey/Cadar (ICST'25), Cleverest, Vul4Py, PatchBench, ExactlyOnce, Idempotency, ChainFuzzer, Chronicle, TestBefore
- **First-hand full-text reading added this round (2026-12-11)**: **Chen 2607.15684**, **Sghaier 2607.03691 (TOSEM)**, **Rahman 2601.16809**, **Yin et al. FSE 2011**
- 🆕 **After 2026-12-12 the authoritative source is no longer here**: full-text reading records are governed by `../10-literature/` (17 of them), and verbatim quotations by `../05-proposal/*-quotes.md`. **This section is a historical record only.**
- **Related work still coming only from the student draft**: Zhang 3.8K, Zhang blame, Barbaste, Tafreshipour, SATD, and the classic line (Pan / Zhong / Sobreira / FixMiner / Park / SZZ / Wei Android)
- **Notes from the Codex collaborator**: parts of the PatchBench appendix passages

~~The Sghaier item must be confirmed against the full text first~~: **read in full on 2026-12-11 (46 pages), warning lifted.** The conclusion is much stronger than the draft's one-line description: its Finding 18 measures the provider layer as carrying the highest regression risk, and its threats section states that it removed provider change as a confound and cannot speak to model-harness combinations. Chen has likewise been read in full.

> 🔴 **2026-12-12: this item disagrees with Paper ⑤ and has to be settled.** Here it says "read in full (46 pages)", while Paper ⑤ records the same paper as **read to a judgeable level and writes explicitly that "this paper therefore records it as ◐, not as full text"**; `2610.37332` has the same disagreement.
> **Reading level decides whether a row in a comparison table may be marked with a cross**, so it must have a single source. **The records in `../10-literature/` should govern, and this section and each paper should cite rather than re-record.**
