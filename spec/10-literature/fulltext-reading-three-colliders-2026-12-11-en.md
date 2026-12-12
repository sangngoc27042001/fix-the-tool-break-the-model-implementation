# Full-text reading of the three papers in the way: Chen / Sghaier / Rahman

2026-12-11. **Retrieval**: PDF download + `pdftotext -layout`, stored in `/tmp/rw/<arxiv-id>/`.
Before this, every positioning statement about these three papers in the draft and in the two maps came from **a second-hand one-sentence description**. Line 146 of the map had written that warning itself.

> ⚠️ **Reading level now annotated per paper (fixed 2026-12-12)**. This header previously declared **"first-hand reading in full"** uniformly for all three, which contradicts this file's own §5 "what was not done this round" and also contradicts the **seventh correction** in `bibliography-corrections-2026-12-12.md`. **Levels may only go down**, so each paper is rewritten below to its actual level.

| Paper | arXiv | Date | Lines | **Reading level (per paper)** |
|---|---|---|---|---|
| Chen et al., *Understanding Agent-Reactive Bugs at the Model-Harness Boundary* | 2607.15684v1 | 2026-07-17 | 763 | **◐ first-hand in full, with one exception** — **RQ1/RQ2 were read only down to the summary rows of Table III; the per-class definitions of the 5 symptoms and 8 triggering behaviors were not read closely** (see §5). **Any claim that its taxonomy does not overlap requires going back and checking class by class.** |
| Sghaier et al., *Don't Blame the LLM: How Agent Harness Evolution Shapes Coding Agent Quality* (submitted to TOSEM, 46 pages) | 2607.03691v2 | 2026-07-20 | 2679 | 🔴 **◐ sampled to the point where a judgment could be made** — what was read is the Finding lines, the Findings in the abstract, and the threats section; **the statistical details of RQ1/RQ2 (the curves across 35 releases, the development-pattern correlations) were not checked section by section** (see §5). **Consistent with the seventh correction in `bibliography-corrections-2026-12-12.md`: this is not a full read-through.** |
| Rahman et al., *Will It Survive? Deciphering the Fate of AI Agent-Authored Code in Open Source* | 2601.16809v3 | 2026-11-14 | 835 | ✅ **first-hand reading in full** |
| (added section) Tangent, `2608.08413v1` | — | 2026-08-09 | — | ⚠️ **No level recorded in this file.** The content of the "added" section below, and the two 2026-12-12 corrections, come from **the first-hand re-check in the D10 sub-investigation**, not from a read-through by me this round. **To verify: what level does the Tangent reading actually sit at.** |

---

## 1. Chen et al. — the one that collides hardest, but it stops at "there is a merged PR"

### What it occupies

- **The framing itself.** It gives the boundary a name: **agent-reactive (AR) bugs**, defined as 「bugs that appear only when a particular LLM behavior meets harness code that handles it badly」. They are **8.4%** of all actively discussed issues.
  ⚠️ **To verify: what are the numerator and the denominator of that 8.4%?** This record never states **whether the 255 manually labelled bug reports are the numerator of that 8.4%** (if they are, the denominator would be ≈ 3,036, a figure this record does not have). **When citing 8.4%, it must not be used to corroborate 255 or vice versa; the relation between the two is not pinned down.**
- **Data**: 255 manually labelled bug reports, from Codex / Gemini-CLI / LangChain / CrewAI.
- **A two-axis taxonomy**: 5 symptom classes × 8 triggering-behavior classes.
- **Fix analysis (RQ3)**: codes each issue's fix target as harness / backend LLM / ambiguous, with one code on the user side and one on the developer side. Results: on the user side, **114/255 (45%)** opened a harness PR themselves, 49 (19%) complained about the harness; on the developer side, **62 (24%)** ended in a merged harness PR, 39 (15%) were explicitly attributed to the model, **116 (46%) ambiguous**, 38 (15%) went unattended. Of the 114 PRs users opened, **only 43 (38%) were merged**.
  🔴 **The two sides are not of the same kind and must not be read side by side (checked 2026-12-12)**: **the developer side, 62 + 39 + 116 + 38 = 255, is exactly exhaustive** — a partition of 255; **the user side, 114 + 49 = 163, covers only 63.9% of 255, and the remaining 92 (36.1%) fall into neither class**. This record did not transcribe what those 92 are. ⚠️ **To verify: what is the complete class list of the user-side coding (is the user-side code for those 92 issues "no claim", or is there another class)?** **Until that is re-checked, 45% and 24% must not be compared as two numbers under the same classification scheme.**
- **The mismatch phenomenon**: 19/255 (7%) of issues flow from "the user argues for a harness-side fix" to "the developer says this has to be solved by the model", concentrated in Task Instruction Non-compliance (15%) and Statement Fabrication (10%).
- **Mitigation patterns (the part that overlaps with fix patterns)**: *"Accepted harness PRs mitigate AR bugs through **validation, tolerant parsing, prompt steering, registry checks, and runtime guards**."*
- **⚠️ It also occupies the row "the test asserts exactly the property you care about" in map table two**, verbatim: *"many AR bugs manifest as silent errors without well-defined test oracles, which makes detection difficult."* And in §V.B it lists "designing a trace-based oracle" as a research opportunity.
  → **That row can no longer be marked "empty".** It is a qualitative claim with no measurement, but the framing is occupied.

### What it does not do (quotable verbatim)

1. **It never tracks what becomes of a fix after it is merged.** Its endpoint variable is just "a merged harness PR exists" (D-HarnessPR). What happens to the fix after that, the full text never asks.
2. **No cross-model dimension at all.** The unit of analysis is the issue, and the fix target is binary harness / LLM, not "which configurations it holds for".
3. **No time axis**; it does not touch provider endpoints, SDK versions, or capability tables.
4. **Self-reported scope limitation**: *"We cannot validate how users and developers detect, locate, and fix bugs without such information."* — it can only see what was written down in issues and PRs.
5. **Scale**: merged harness PRs total **62**. The local corpus is 8,260 candidate linked PRs.

---

## 2. Sghaier et al. — **not in the way; it is a gift**

### Design (confirmed first-hand; line 35 of the map describes it correctly)

Fix the model, vary only the harness: a self-hosted Qwen3-Next-80B-A3B-Instruct behind a local **OpenAI-compatible** vLLM endpoint, evaluating Qwen Code CLI over **35 consecutive releases** × **50 stratified-sample SWE-bench Verified tasks** × 2 runs = 3,500 inferences. RQ0 additionally lays out the release evolution of 5 harnesses (>2 releases/day).

Main conclusion: with the model fixed, **resolve rate shows no statistically significant improvement across releases**, while token and tool-call consumption in later versions nearly doubles.

### Why it is a gift

**Finding 18, verbatim**:

> **"LLM Provider transitions associate with high regression risk; ... Releases with significant Provider changes show effectiveness degradation (DE2: ρ = −0.336, partial ρ = −0.221)."**

**Findings (at the §1 abstract), verbatim**:

> **"The LLM Provider layer and Context Management [carry the most quality regression risk]."**

And its threats section, verbatim:

> **"Our evaluation uses a single LLM (Qwen3-Next-80B-A3B-Instruct). We selected this model because ... it can be self-hosted via vLLM on dedicated hardware, eliminating external API variability as a confound. Different models may interact with agent harness changes differently. ... Our findings should be interpreted as evidence that agent harness matters, not as universal quantitative predictions for all model-harness combinations."**

→ **A controlled experiment at TOSEM scale identifies the provider-adapter layer as the architectural component with the highest regression risk; and the way it reaches that conclusion is by eliminating provider change as a confound.** It names "different model-harness combinations" itself as the thing it cannot speak to.

**This is the strongest motivation sentence currently available**: it is not us saying this layer matters, it is a study that controlled its variables measuring this layer as the most dangerous one, and then saying it cannot handle the dimension along which that layer is really dangerous.

It also supplies structural vocabulary in passing: the three sub-components Provider Adapter / Streaming Handler / token ledger; and the number of providers each harness supports (OpenCode 22, Qwen Code 7, Gemini CLI 1).

---

## 3. Rahman et al. — the object does not collide, **the method does**

The AIDev dataset, **215 repositories**, **2,794 merged agent PRs**, **648,959 lines** (excluding vendored/generated paths), running **survival analysis** on "when a line gets modified", compared against human code in the same repositories.

Main result: agent code is **not** modified earlier; with PRs weighted equally it is in fact modified later (HR = 0.83, 95% CI [0.75, 0.93]), driven by supervised assistants such as Copilot/Codex (HR = 0.76), with Devin showing no overall difference (HR = 0.95). The distribution of modification intent is similar to human code (Cramér's V = 0.080). File size and recent change volume predict whether a line gets modified better than token features do (AUC-ROC 0.78 vs 0.70).

**The object differs**: it studies **agent-written code in ordinary repositories**, not **the fixes inside a harness that fix the harness**.
**But the method collides**: "what happened after the merge" + survival analysis is already a known practice in this space.

→ **"Tracking what becomes of a fix after it is merged" cannot be treated as novelty in itself.** Right-censored survival analysis will be brought up for direct comparison; what has to be argued is **what the outcome variable is**, not "we tracked post-merge".

---

## 4. Updates to the two maps

| What the map said before | After reading |
|---|---|
| Table one, cell 5, "proving it is right" | Add Chen: the absence of oracles has already been claimed qualitatively and written up as a research opportunity |
| Table two, "the test asserts exactly the property you care about" = **empty** | **No longer empty** (Chen occupies it qualitatively; still nobody has measured it) |
| Table two, "a merged, tested fix stays right forever" = **empty** | **Still empty**. Chen stops at the merge, Rahman's object is agent-written code rather than harness fixes, Sghaier fixed the model |
| Table one, cell 8, "Sghaier runs in the opposite direction" | **Confirmed, and more favourable than the original description** — not only does he run in the opposite direction, he measures the provider layer as the highest-risk one, and says explicitly in the threats that he cannot handle model-harness combinations |
| "Tracking post-merge" usable as a selling point | **Retracted**. Rahman has already done post-merge fate with survival analysis |
| Chen "examines the fixes proposed by users and implemented by developers" (a one-liner in the draft) | Made precise: what it codes is **which layer the fix happens at** (harness/LLM) and **whether users and developers are mismatched**, not the content shape of the fix, and not what happens after the fix |

## 5. What was not done this round

- SelfHeal (2604.17699) had already been read in full earlier; it was not re-read this round.
- Chen's RQ1/RQ2 (the specific values and counts for the 5 symptoms and 8 triggering behaviors) were only read down to the summary rows of Table 3; **the per-category definitions were not read closely** — if we want to claim the taxonomies do not overlap, we must go back and check category by category.
- Sghaier's RQ1/RQ2 statistical details (the curves over 35 releases, the development-pattern correlations) were read only at the Finding lines and the threats; **not checked section by section**.

---

# Addendum: the two papers that really collide (the user pointed out I missed them this round)

The two links the user gave: `2604.17699` (SelfHeal) and `2608.08413` (**Tangent**).
**These two are the "two colliding papers" the user meant** — corresponding to the two halves of his original plan, "fix pattern" and "test strategy". Above, I treated Chen as the second collider; that was a guess, and it was wrong.

**`2608.08413` does not exist in the draft's `refs.bib` at all** (grep returns nothing). SelfHeal is there (`islam_selfheal_2026`), but only written up as a single clause, "derive fix patterns for bugs in LLM agents".

## Tangent (ASE 2026, Munich; IBM Research + Georgia Tech + UGA)

Rangeet Pan, Tyler Stennett, Divya Sankar, Bridget McGinn, Alessandro Orso, Raju Pavuluri, Saurabh Sinha, Maja Vukovic. arXiv 2608.08413v1, 2026-08-09. DOI 10.1145/3832783.3837414.

### What it occupies

- **Data**: 1,190 candidate repositories → 1,723 agents, 4,111 tools, **324 repositories** (⚠️ **To verify: which Phase is 324 the output of?**); manual labelling of **240 test modules / 2,572 test methods**. Plus **structured interviews with 10 senior industry practitioners**.
  🔴 **The funnel stage is not pinned down (checked 2026-12-12)**: the correction below establishes that **164 is the output of Phase 3** and that **after Phase 4 there are 12 projects**, but **324 carries no stage label in this record**, so **1,190 → 324 → 164 → 12 versus 1,190 → 164 → 324 → 12 cannot be decided from this record** (324 > 164, so on a monotonically decreasing reading 324 would precede 164 — **but that is a reading, not a checked fact**). ⚠️ **To verify: which Phase of the Table 1 screening pipeline does 324 correspond to?** — **this is another instance of the very rule laid down by correction 4 of this file** ("a number lost which step it was the output of"), so it may not be filled in by inference.
  🔴 **Be careful with 240 (checked 2026-12-12)**: **240 test modules ÷ 12 projects = exactly 20.0 per project**, and the Phase 4 exclusion rule reads verbatim ***"at least 20 test modules"***. Either this is a coincidence, or **240 is a per-project sampling cap of 20 that has been mistaken for the size of the corpus**. ⚠️ **To verify: go back to Table 1 and check whether 240 is the full set of manually labelled modules or a quota of 20 per project.** Until that is re-checked, **240 / 2,572 must not be treated as "the size of Tangent's test corpus" and compared in size against any other corpus.**
  🔴 **2026-12-12 correction (first-hand re-check by the D10 sub-investigation)**: the earlier wording, "filtered out of 164 repositories", **is inaccurate** — **164 is the output of Phase 3**; **after the Phase 4 filtering, the final labelled corpus is only 12 projects** (Table 1 lists them item by item: Agentic Fleet / AgentPool / AI Investment Agent / AIAgents4Pharma / Any Agent / Docmind-AI-LLM / Intelli / Maverick-MCP / OpenChatBI / RF-MCP / Solace Agent Mesh / Upsonic — **not one T1 coding agent among them**).
  🔴 **And a gate we had failed to record**: Phase 4's exclusion rules also contain **"at least 20 test modules"**, which by itself screens out many harnesses. The exclusion rule, verbatim: *"we restricted the dataset to applications containing **at least 20 test modules**. We also **excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality**, such as agent sandbox creation and other supporting infrastructure."* → **harnesses are excluded twice (language + this rule), and this ≥20 gate makes three.**
  ⚠️ **One thing that must not be overstepped**: Tangent's future work names this axis verbatim — *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*. **So no direction may claim "first to notice the invariant axis".**
- **RQ1, test level**: **61.8% are unit level** (testing a single tool or agent in isolation), about one third test interaction behavior, **only 7.5% touch non-functional** aspects (security, performance).
  ⚠️ **The middle figure in this record is an approximation, so these three neither add up nor can be checked (checked 2026-12-12)**: taken literally, 61.8 + 33.3 + 7.5 = **102.6%**, but "about one third" is itself this record's approximation of the original — if the three classes are mutually exclusive and exhaustive, the exact value of the middle cell would be **30.7%**, and 30.7% falls within a reasonable rounding of "about one third". **So "over 100%" is not evidence of a defect, and is not enough to infer "the three classes are not mutually exclusive".** ⚠️ **To verify: the exact percentage for the interaction level; and whether these three levels are mutually exclusive and exhaustive in the original.** **When citing, cite only the two exact figures 61.8% and 7.5%, and write the middle cell as "about one third", marked as an approximation.**
- **RQ2, test patterns**: **23 patterns**, across the four classes test fixtures / data / objectives / assertions. Verbatim: *"mocking is widespread, 39.9% of tests rely on simple example-like inputs, and few tests exercise complex scenarios, execution environments, or system boundaries."*
- **RQ3**: structural complexity is low.
- **The overall conclusion in the abstract, verbatim**: *"Tests often rely on **simplistic inputs, heavy mocking, and shallow validation**, and exhibit low structural complexity."*

→ **The finding "agent tests are shallow and heavily mocked" is already occupied, and by a full ASE paper with 2,572 manual labels and 10 interviews.**
→ The three cases in the pilot (goose testing a flag name, qwen-code testing history rewriting, opencode testing nothing at all) **are not new findings; they are three instances of Tangent's finding.** This has to be conceded.

### Its boundary (verbatim, and this is the key)

**Phase 1**: *"mining GitHub repositories whose **primary programming language is Python**. This scope reflects the composition of the agentic ecosystem"*; ≥50 stars; depending on 11 agent/tool-building frameworks.

**Phase 4 exclusion rule**: *"We also **excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality**, such as agent sandbox creation and other supporting infrastructure."*

**External Validity, their own statement**: *"Our analysis focuses on Python GitHub repositories using popular agent-development frameworks ... which may limit generalizability to **other languages**, proprietary systems, or frameworks."*

→ **coding-agent harnesses are excluded twice**: once by language (opencode / cline / kilocode / qwen-code are TypeScript, goose is Rust), once by that exclusion rule — a harness is precisely the "framework / supporting infrastructure" class it throws away.
→ What it studies is **Python agent applications built with frameworks**; our object is **the framework itself**.

### What it does not do

**It never connects tests to bugs or to fixes.** The full text characterizes tests as **artifacts**: level, pattern, complexity. No bugs, no fixes, no outcome variable. It says "the tests are shallow and heavily mocked", but **it never once shows what some shallow test let through, or what it created**.

(One methodological note: relevance screening used Gemini 2.5 Flash as the labelling agent + Gemini 2.5 Pro as the adjudicator, followed by manual re-check.)

## So what is left of the testing half

**Not "what the tests look like" (occupied), but "at the moment the fix was merged, what did the test say, and was it later wrong".**

Treat the test as an **accomplice** rather than an artifact. The hardest instances are already in hand: **opencode PR #45056 shipped 67 lines of new tests, and it was exactly those tests that created the Mistral tool-call ID collision** — the tests only covered Mistral's native IDs, encoding the same unvalidated belief the code did. cline #15167's assertions land on the SDK's arguments rather than the wire body, and the SDK silently drops the key. goose PR #12675 says in its own test *"Not tested against a real Databricks workspace."*

Tangent is structurally unable to say anything of this kind: it has no fixes, no follow-up, and no harnesses.

This also reconnects the testing half to the "fix × configuration" framework: **a test that mocks out one provider has asserted only one cell of the configuration space.** The test is not an independent half; it is part of the same quantity.
