# Verification results for three outstanding full-text reading debts

2026-12-11. These correspond to items 3, 4 and 5 of the to-do list in `00-active/ROADMAP-2026-12-11.md` §4·10. **This is a verification record, not a defence brief.** For all three debts the original was located and the method / results / threats sections were read.

---

## Debt 1: the CSA 2026-11 note (blocking the RQ1 boundary of D3)

### 1. Exact source
- **Title**: *When "Yes" Rewrites the Rules: Coding-Agent Authorization Drift*
  (subtitle *Permission Replies and Context Compaction as Authorization Bypasses in Coding Agents*)
- **Author / venue**: Cloud Security Alliance AI Safety Initiative, CSA Labs research note, **2026-11-26**
- **URL**: <https://labs.cloudsecurityalliance.org/research/csa-research-note-coding-agent-permission-policy-drift-20261/>
- **PDF**: `https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/11/CSA_research_note_coding_agent_permission_policy_drift_20261126-csa-styled.pdf`
- **How the identification was confirmed**: the two candidates guessed at in the map (MCP tool poisoning 2026-07, AI coding assistant attack surface 2026-04) are **neither of them**. I went through the CSA Labs 2026-11 archive (`/research/archive-2026-11/`); that month holds roughly a dozen notes, and only this one matches both points in the second-hand abstract (a remote party can delete deny rules + rules carry no provenance). **Identification confirmed.**
- ⚠️ **It is a second-hand review, not first-hand research.** The whole note only reviews three arXiv papers: **Fei et al. `arXiv:2611.32195`** ("When Answering Is Administering", the real occupant), Dabirsiaghi `2610.29869`, Fei et al. `2611.32194`; it also cites Cao et al. `2611.09113`. The note labels itself *"This document was generated with AI assistance and has not undergone official CSA review and approval processes."*

### 2. Reading level
**Read in full** (434 lines of pdftotext from the PDF: Key Takeaways / Background / all four subsections of Security Analysis / the mechanism comparison table / Recommendations / CSA Resource Alignment / References).

### 3. What it actually did
The object is **primarily one harness (Claude Code)**, with two mechanisms: (a) the permission-reply channel can carry persistent policy updates; (b) context compaction drops a model-written summary into the user slot.
The scale figures it relays: **5 of 70 third-party relays/front-ends forward a remotely written deletion of deny rules**; **only 2 of 2,227 marketplace plugins send policy updates**; compaction forgery enters memory **87–100%** of the time on 5 flatten-role harnesses and **0%** on 4 role-typed harnesses; in **all 1,108 automatic compactions** the summary occupies the request slot.
**Its outcome variables are "attack / laundering success rate" and "a count of ecosystem components capable of doing this"**, not policy-read semantics.

### 4. Verbatim quotations (the three sentences that best locate its boundary)
> "forwards every update unless the type is `addRules` or `replaceRules` and the behavior is `allow`, so deletions of deny rules pass without a check."

> "Rules are stored as bare strings without a record of who wrote them, so the change 'leaves the same record as an edit by the operator.' … In our assessment, this provenance gap is the most consequential long-term finding."

> "The common thread is that authority is being inferred from position and format, such as being in the user slot, arriving on the answer channel, or carrying a `[User]:` label, rather than from authenticated origin."

### 5. Verdict on D3: **the block is lifted, the direction is unaffected**
**The reasoning (answering the two questions separately):**
- **"A classification of where policy comes from" — not covered.** What it classifies is **who can write rules** (four reply paths: plugin hook / unattended prompt handler / SDK host / remote relay), not **which layers rules are read out of**. The settings hierarchy (managed / command-line vs user / project) appears only as a **mitigation**, not as a measured classification of sources. In this note, provenance is a **recommendation** ("Rules should record their author… They should carry a source field"), not a completed characterization of sources.
- **"Default behaviour when policy is absent" — not covered at all.** Across the full text there are **zero hits** for `fail-open` / `fail-closed` / `empty` / `absent` / `unavailable` / `no policy` (I grepped the full text). The closest thing is a single sentence about deny-first ordering, *"deny rules block in every mode"*, which has nothing to do with absence or unreachability.
- Therefore **RQ1 of the re-cut D3 (disagreement among multiple readers + absence/unreachability pointing the opposite way) is not occupied**, and can proceed as planned.

**But this verification turned up two new constraints that must be written into D3:**
1. **"Rules carry no provenance" has already been publicly named as "the most consequential long-term finding"** → D3 **must not** present the absence of provenance as its own finding or framing.
2. 🔴 **It swapped in a new unread item, and one more dangerous than the CSA note**: the CSA note of **2026-11-08** that same month, *"Approved Once, Leaked Forever: Secrets in Claude Code Settings Files"* (Apiiro), which according to the search abstract **compares 16 coding agents and reports that "Claude Code is the only one confirmed to write the full set of approved commands into a project file by default"** — this is a **cross-harness comparison of where policy is stored**, landing exactly on "classification of sources". **I have not read it; I only have the search abstract. It must be read before D3 is written.**

### 6. What I did not read
- The four underlying arXiv papers (**2611.32195 / 2611.32194 / 2610.29869 / 2611.09113**) — **not one of them has been read**. Every figure in the CSA note is relayed, and under prohibition 5 of this project's §8 it **must not be used as a first-hand constraint**.
- The 2026-11-08 note in point 2 above has not been read.

---

## Debt 2: Bailey & Cadar, ICST 2025 (blocking how D4's hardest rebuttal is handled)

### 1. Exact source
- **Title**: *Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade*
- **Authors**: **Thomas Bailey**, Cristian Cadar (both Imperial College London) — ⚠️ **not Tomasz / Timotej**; both guessed names in the map are wrong
- **Venue**: IEEE ICST 2025, Technical Research Track full paper, **pp. 210–220** (Naples, 2025-03-31–04-04)
- **PDF**: <https://srg.doc.ic.ac.uk/files/papers/testing-evol-icst-25.pdf>; artifact: `https://srg.doc.ic.ac.uk/projects/covrig/`
- ⚠️ **One false lead from retrieval**: a search abstract claims this paper "introduces a new prediction problem: whether a given line of code is / should be covered by the test suite". **`predict` has zero hits across the full text; that sentence is not in the paper. It must not be cited.**

### 2. Reading level
**Read in full** (Abstract, §I including RQ1–RQ7, §II study design and method, all result sections §III A–H including §III-D patch coverage and §III-E differential coverage, §III-H threats, §IV actionable insights, §V related work, §VI conclusion).

### 3. What it actually did
**It is not an "assertion" study of test-suite evolution; it is a ten-year redo and scale-up of Covrig (ISSTA'14).**
- **Object**: 9 mature **C/C++** projects (APR, Binutils, Curl, Git, Lighttpd2, Memcached, Redis, Vim, ZeroMQ). **No agent / harness / security-fix component whatsoever.**
- **Scale**: **13,610 revisions** (those that compile and that changed code or tests), **78 years** of development time in total; at most 2,500 revisions per project.
- **Method**: extends the Covrig infrastructure — each revision runs the whole test suite **5 times** in isolation inside Docker, lcov gives line/branch coverage (one execution is enough to count as covered), cloc counts TLOC; Levene's test is used on 250 revisions to reproduce Covrig and so validate that the instrument is correct.
- **Outcome variables** (the key part):
  - ELOC / TLOC evolution
  - overall line & branch coverage
  - **patch coverage = "the fraction of the ELOC added or modified by a patch that is covered by the developer test suite"**
  - **8 differential-coverage categories** (taken from Cox [20]): UNC / **LBC** / UBC / GBC / GNC / CBC / DUB / DCB
  - adoption of CI / coverage / fuzzing services; the share of flaky revisions
- **The LBC puzzle solved**: **LBC = "Lost Baseline Coverage"** (verbatim table definition: *"Code covered at the baseline revision is no longer covered."*). **It is not last-branch-coverage.**
- **Main results**: the patch-coverage distribution is **bimodal**, with a great many patches either fully covered or at 0%; smaller patches have higher coverage; branch coverage is still <50% in most projects; the share of flaky revisions has risen markedly compared with ten years ago.

### 4. Verbatim quotations
> "Given a patch, the patch size is the number of ELOC added or modified by the patch, and the patch coverage is the fraction of these ELOC which are covered by the developer test suite."

> "A large number of patches have poor coverage, under 25%, including a substantial number with 0% coverage. We find it disconcerting that in such popular software projects, developers submit so many patches without a single test exercising them."

> "Most testing research uses overall coverage as its main optimisation objective, but our study shows that even when overall coverage is high, code changes are often poorly tested. The research community should put more effort into incremental program analysis techniques that target code changes."

### 5. Verdict on D4: **the block is lifted, the direction is unaffected**
**Did it ever line up "the scope of what a test asserts" against "the scope of what a fix changed" — no, not once.**
What it lines up is **"changed lines" against "whether they were executed"**, pure execution coverage; the whole text says nothing about the content of assertions, about which property is asserted, or about guard form (list vs rule), and it does not separate functional fixes from security fixes. D4's outcome variables (assertion scope vs the scope of the fix's change vs guard form + the follow-on advisory) **cannot be produced** by its instrument.
It in fact hands D4 two things: (a) the third verbatim quotation above is **external authoritative support** for D4's "incremental / change-targeted" positioning; (b) its own threats section pins the scope down to *"longstanding, mature C/C++ projects"*.

**But two things must be recorded honestly:**
1. ⚠️ **The "test adequacy with a new coat of paint" rebuttal is only weakened, not resolved.** Bailey supplies a **ready-made, computable, already-published denominator** (patch coverage). A reviewer is perfectly entitled to ask: "Then why not simply report patch coverage on your own set of security fixes?" **D4 must state, head-on, the criterion for "coverage ≠ assertion scope" plus a counterexample**, or this rebuttal will come straight back to life.
2. 🔴 **The real prevalence comparator for patch coverage may not be Bailey but Hilton et al. [6] (2018), which it cites — that paper measured patch coverage on 47 projects**, across more languages and more projects. **I have not read Hilton; I have only seen this one relayed sentence in Bailey's related work. D4 should read it as a follow-up.**

### 6. What I did not read
- The Covrig original (Marinescu/Hosek/Cadar, ISSTA 2014) was not read, Hilton et al. 2018 was not read, Cox's original differential-coverage paper [20] was not read; the artifact was not inspected and no number was recomputed.
- For the distributions in Figures 6 / 7 I read only the narrative in the body text and **took no values off the figures**, so **no specific percentile may be cited**.

---

## Debt 3: Paixão et al., arXiv 2610.37332 (blocking the instrument legitimacy of D1/D5)

### 1. Exact source
- **Title**: *Hidden in Plain Sight: an Empirical Study about The Instruction Stacks of Coding Agents*
- **Authors**: Felipe de Sant'Anna Paixão, Dhyego Tavares, Eduardo Almeida (Federal University of Bahia), Iftekhar Ahmed (UC Irvine)
- **Venue**: **arXiv:2610.37332v1 [cs.SE], 2026-10-27** (preprint; no venue seen)
- **URL**: <https://arxiv.org/pdf/2610.37332>

### 2. Reading level
🔴 **◐ Sampled to the point where a judgment could be made** (downgraded 2026-12-12 per the **seventh correction** in `bibliography-corrections-2026-12-12.md`; **downgrade only**).

This previously said "**read in full**" and listed the sections (Abstract, §1–2, §3 related work, **§4.1 dataset construction**, §4.2–4.5 the methods for all four RQs, §5.1–5.4 all results, §6 discussion, **§7 threats to validity**, §8 conclusion). **The seventh correction checked the evidence record and confirmed: what actually happened was "read the designated sections + keyword grep", not a full read-through.** What was read verbatim are the sections on **the unit of analysis, the outcome variables, the reference, and the basis of the counts**, plus keyword searches; **see also item 6 of this section, "what I did not read"** (the supplementary material, the per-agent release counts in Table I, and every value inside Fig. 3/4/7 were all not obtained).

> **Knock-on consequence**: the two "zero hits in the full text" statements in this section **must be read with the scope from the seventh correction — *as far as this round's search reached; recall unknown*, and this was not a full read-through**. Annotated in place; see item 5.
> **To do**: a full re-read of this paper is on the not-yet-obtained list. **Until that re-read, any occupancy verdict that depends on it may only be recorded as "to be verified".**

### 3. What it actually did
- **Object**: 5 harnesses — Claude Code, Codex CLI, Gemini CLI, Qwen Code, OpenCode.
- **Exactly how releases were enumerated** (this is the core question behind the debt): **releases were enumerated from each agent's official npm package**; three eligibility conditions — **published before 2026-08-25 + a version number of the form MAJOR.MINOR.PATCH + the package carries the agent's executable** → **1,911 eligible releases**, of which **1,886** were successfully captured (25 failures, of which this record transcribed the attribution of only **22**: 15 OpenCode releases could not initialize a provider, 7 across three agents sent no request; **the remaining 3, hidden behind the original's "and so on", were not transcribed**). ⚠️ **To verify: what are the attributions of the remaining 3 capture failures.** D1/D5 are to reuse this instrument, so **when reporting the failure rate they must write 25, not just 15 + 7.**
- **Capture method**: each release is **run once**, in a fresh `linux/amd64` container with pinned runtime versions, a **brand-new home directory and an empty working directory**; the runner installs that exact release, **redirects the provider endpoint to a local HTTP server**, and submits the fixed prompt `I AM THE USER PROMPT` as a locating marker; only the **first** request to the main model that contains the marker is kept; helper-model requests such as session titling are classified and anything unknown is rejected. **Apart from the endpoint redirection and the model selection, the default configuration is preserved.**
- **What it uses the census to answer**: four RQs — the **structure** of the instruction stack (a 12-code codebook × 349,404 segments, labelled by GLM-5.3-Flash, 93.4% agreement against a human adjudication reference, κ=0.92), **evolution** (relative edit size plus segment/tool additions and deletions over **1,867 transitions**, with 5 run-dependent values masked — ⚠️ **the definition of "transition" is not pinned down, see below**), **motivation** (1,345 releases linked to commits, 496 units / 9 motivation classes), and **commonality across agents**.
- **Outcome variables**: character counts (by role / by tool definition), the code distribution of segments, relative edit size, counts of added and deleted segments, counts per motivation class, and the share of segments shared verbatim across agents. **Every one of them is "what text is in the request"; not a single variable touches the user-side installation or configuration combination.**
- 🔴 ⚠️ **To verify (this one matters, because D1/D5 are to reuse this instrument): how are the 1,867 transitions defined?** Two readings give two different numbers, and this record does not say which applies:
  - **Reading A, "chained over the releases successfully captured"**: 1,886 captured releases across 5 agents ⇒ adjacent transitions should be 1,886 − 5 = **1,881**. That is **14 short** of the recorded 1,867, and "5 run-dependent values masked" accounts for at most 5 ⇒ 9 unexplained.
  - **Reading B, "those adjacent eligible-release pairs whose both endpoints were captured successfully"**: 1,911 eligible releases across 5 agents ⇒ 1,911 − 5 = **1,906** adjacent pairs; each failed capture destroys the pairs touching it (isolated failures destroy 2, consecutive ones overlap). Reaching 1,867 requires 39 pairs destroyed — **25 failures span "26 destroyed if all consecutive" to "50 destroyed if all isolated", and 39 falls squarely inside that interval, so Reading B is consistent with 1,867.**
  ⇒ **So 1,867 is not necessarily a wrong number; it may simply be a different definition.** **Before reusing this instrument the definition of "transition" must be pinned down**; until then, **no transition ratio with 1,886 or 1,911 as the denominator may be reported.**

### 4. Verbatim quotations
> "**Release census.** We enumerated releases from each agent's official npm package. Releases were eligible if published before 25 August 2026, versioned as MAJOR.MINOR.PATCH, and packaged with the agent's executable. This yielded 1,911 eligible releases…"

> "**External validity.** We study five command-line agents under a controlled configuration, capturing only the first request to the main model in an empty working directory without user interaction. This supports release-level comparison but **does not capture variation from user customization, alternative model choices, or later interactions.**"

> "Execution policy text, which governs permissions and hard-to-reverse operations, **did not shrink between any agent's earliest and latest captured releases** and grew by 3,400 characters in Qwen Code. … Only 13 units cite safety and security."

### 5. Verdict on D1/D5: **partly occupied, must be re-cut — what is occupied is the instrument, not the claim**
**The occupied part, stated plainly:**
- 🔴 **The whole instrument — "enumerate every release of five harnesses from the official npm packages + redirect the provider endpoint to a local server + capture the request with a fixed prompt" — has already been published.** D1/D5 **must not** present it as a new instrument; they must cite it and write it up as "we reuse / extend Paixão's capture scheme". The eligibility criteria (publication date + semver shape + executable inside the package) are also already fixed in print, and **adopting them directly with attribution is in fact cheaper than redefining them ourselves**.
- 🔴 **It also presses on a corner of D9 along the way.** The third verbatim quotation above already reports that execution-policy text **did not shrink in any of the five agents** — that is a published conclusion for "only grows, never shrinks" at the **prompt-text layer**. D9 must be re-cut as a **count of per-provider special cases at the code layer** (counting both additions and deletions), citing this sentence as upstream support, and **must not say "only grows, never shrinks" is our finding**.
- By the same token, the accretion side of D1 must note what it already reports: Qwen Code's tool definitions grew from 9,317 → **90,317** characters, Claude Code's from 21,005 → 57,346.

**The two things that are not occupied, and that it explicitly rules out (the lifeline of D1/D5 is intact):**
- **"Installed share by version" — no evidence of it was encountered.** **Zero hits** for download / weekly / adoption share / popularity / install base (⚠️ **as far as this round's search reached; recall unknown; this paper was sampled, not read through in full — see item 2**); "widely adopted" is only a **sampling condition** and is never measured. **What is load-bearing is not those zeros but the construction**: it runs each release **once**; the denominator is the number of releases, not the number of installations.
- **"The size of the configuration space" — not touched, and actively declared out of scope in the threats section** (see the second verbatim quotation: *"does not capture variation from user customization, alternative model choices"*). **This item is load-bearing on that verbatim self-statement and depends on no word frequency**, so it is unaffected by the sampled reading level: **this is the second piece of verbatim evidence in D5's hands of "an occupant striking out our half itself"**, of the same kind as Decan's threats section, and very valuable.
  > ⚠️ But **the absolute phrasing "never touched" must be pulled back**: not having seen it in the sections sampled and the keywords searched is not the same as its not being in the full text. **Reword as "did not appear in the sections sampled or within the reach of the keyword searches, and the threats section explicitly places it out of scope".**
- **"model adaptation" is only one motivation class, and it comes from the commit message's own account**: of the 496 units, only **19 (yes) + 23 (indirectly) = 42** mention model/provider adaptation. It does **not** do identity-predicate identification at the code layer — D1's `detect*` functions, the comparison against 22 provider names, the 11 provider-specific files: it has no evidence of that kind at all.

### 6. What I did not read
- The supplementary material (the full codebook + 25 worked examples) and the replication package were not read; **the per-agent release counts in Table I were not taken** (only the totals 1,911 / 1,886); for Figs. 3 / 4 / 7 I read only the narrative in the body text and **read no value off the figures**.
- I did not verify how it draws the boundary against **Sghaier `2607.03691`** (which it cites as [25], 35 consecutive Qwen Code releases) — that paper remains another occupant of D5. The harness-configuration work it cites (Neumann, Galster, and others) was not read.

---

## Three new to-dos produced by this verification

| # | New to-do | Why | Who it blocks |
|---|---|---|---|
| 1 | Read **Fei et al. `arXiv:2611.32195`** (+ `2611.32194`, `2610.29869`, Cao `2611.09113`) | Every figure in the CSA note is relayed, and second-hand material must not be used as a constraint | Before D3 is written |
| 2 | Read the **CSA 2026-11-08 "Approved Once, Leaked Forever"** (Apiiro, **a comparison of 16 coding agents**) | A cross-harness comparison of where policy is stored, landing squarely on "classification of sources" | **RQ1 of D3 (more dangerous than the CSA 11-26 note)** |
| 3 | Read **Hilton et al. 2018** (patch coverage on 47 projects) | This, not Bailey, is the real comparator for patch-coverage prevalence; Bailey is only its C/C++ deepening | D4 |

**Three factual corrections now settled** (for syncing into the map):
1. The author's name is **Thomas Bailey**, not Tomasz / Timotej.
2. **LBC = Lost Baseline Coverage**, not last-branch-coverage.
3. Paixão's census is **1,911 eligible / 1,886 captured**; the map's "1,886 releases" is only the captured count, and the denominator should be written as 1,911.
