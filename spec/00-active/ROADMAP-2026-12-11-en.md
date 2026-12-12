# Research Roadmap: Current State + Historical Record

English version of `ROADMAP-2026-12-11.md`. Quotation convention in this English version: *italic inside double quotes* marks a byte-exact quotation from an English-language source; a phrase in plain double quotes is our own wording, or a translation of the Chinese original, and is not a quotation from any paper.

**The original** was v4 of 2026-12-11 (twelve directions, an 1,814-line process log). **Rewritten into this file on 2026-12-12**: the current state written accurately, the superseded process record compressed and kept.
The full pre-compression text is frozen word for word in the same directory as `ROADMAP-2026-12-11-压缩前全文.txt` (1,814 lines, md5 `8e73a6df1ef25de780e758487665757f`). **That copy does not go into the repository; we recommend you move it into `_archive/00-active/`.**

**This file has three parts:**

| Part | What is in it | How to use it |
|---|---|---|
| **One · Current state** | The five proposals, the five directions still live, who owns each of the twelve directions, the seven things changed since 2026-12-11, and the statements that may no longer be cited | **The only citable account of the present** |
| **Two · Rules and facts still in force** | The criteria and typology for the research object, the three rules written before the acceptance conditions, the acceptance conditions, first-hand fixed facts, the prohibition list, open items, risks | Still in use |
| **Three · Historical record** | The process reports from stage one and stage two, compressed and kept | **A record only, not to be cited as the present state**; we recommend moving the whole part into `_archive/` (see §15) |

> **Baseline file**: the current state is governed by `../README.md` (six sections, the overview of method and state). **Where this file conflicts with it, that file governs.**
> Two other files in current use: `gap标准对照-2026-12-12.md` (the judgement standards, the three hard rules, and the evidence threshold for verdicts of the "somebody already did it" kind) and `AHRQ-合并表-2026-12-12.md` (what state each of the twelve directions is in now).

---

# Part One · Current State (2026-12-12)

## 1. The Five Proposals

The twelve directions have been merged into five papers on the basis of evidence, **not on the basis of whose titles look alike**. One Chinese and one English version each, in `../05-proposal/`.

| Paper | What it asks (one sentence) | Which directions it came from | Status |
|---|---|---|---|
| **①** One Path, Three Answers | The check before execution, what the snapshot stored, and what is protected when restoring from the snapshot: these three answers do not line up inside one harness, and the question is whether that is systematic or a matter of individual implementation quality | D7 + D8 + D11 | Chinese and English versions, quotation index, and pilot report all in place |
| **②** It Only Speaks for What They Have Already Hit | For the test merged alongside a fix, where does the value set of the X in its "holds for all X" come from | D4 + D10 | Chinese and English versions, quotation index, and pilot report all in place |
| **③** Who Is Left After the Filter | Benchmarks for AI bug fixing inherited one admission rule ("it ends in a patch"), so how much did that rule filter out and what does the filtered-out side look like | D12 | Chinese and English versions and pilot report in place |
| **④** When a Repair Is Generalized, Where Does Its Condition Go? | When maintainers themselves move or consolidate a fix, does the sentence saying "when this should take effect" travel with it | Two external drafts merged | Chinese and English versions, quotation index, and pilot report in place; **RQ2 rewritten this round** |
| **⑤** How Many Configurations a Fix Covers | What a fix's criteria use to decide for whom the fix takes effect, and what share of the configurations existing at the time it covers, and how that share changes over time | D1 | Chinese and English versions, quotation index, and pilot report **completed around 11:00 on 2026-12-12 by another session** (this row records what is on disk; when this task started it had only a Chinese version) |

**The English titles of ②③④** (final): *It Only Speaks for What They Have Already Hit* / *Who Is Left After the Filter* / *When a Repair Is Generalized, Where Does Its Condition Go?*; **①** is *One Path, Three Answers*. **⑤'s English version now exists** (`PAPER5-coverage-denominator-en.md`), ⚠️ **but its English title uses one of the words on this project's banned list, so the author of that paper has to change it**.

## 2. The Five Directions Still Live and Covered by No Paper

In `../05-proposal/06-next-wave/`, each with a draft redone in the form of a paper. **The next wave starts here.**

| Code | Direction | Current status | What has to come first |
|---|---|---|---|
| **D2** | The lag between a security fix and its public disclosure | Live, with the thickest evidence (56 projects / 1,091 advisories / one generational reversal) | "What share has no advisory at all" does not hold up, so only an interval may be reported (upper bound 387 / lower bound 38) |
| **D3** | The same policy read out as different verdicts by several code paths | Live (n = 197, the three strata reported separately) | The full text of that zero-trust design, and the body of the original Apiiro blog post |
| **D5** | The version distribution on the install side | Live (13 channel classes / 46 tool-channel observations) | Only half of the cause-elimination for the cross-vendor "pinned cluster" has been done |
| **D6** | Behavior carriers that fork by dimension, and review attention | Live: **the earlier verdict that it was taken is void** (see §4 item 2) | Not one full text read on the machine-account identification line; only search snippets on the agent-context-file line |
| **D9** | How many generalization events there are, what the artifact is indexed by, and how long it survives | Live (9,975 relevant commits; 2 true consolidations after deduplication, and that is only a lower bound) | The upper bound on the true consolidation count has not been firmed up; the automatic labels misclassify about half of 40 random samples |

**One more file**: `06-next-wave/D9-special-cases-accrete.md` (the special-case accretion draft, kept).
**D1's draft is in this directory too**, but D1 is already the source of Paper ⑤ and does not belong to the "not yet started" group: it is there because **it has been assigned to the student**.

## 3. Who Owns Each of the Twelve Directions Now (twelve rows, none deleted)

| Code | Direction | Owner | Key point of this round's verdict |
|---|---|---|---|
| **D1** | The correctness of configuration indexing | **→ Paper ⑤** | Run against this project's own standard it is AHRQ **category one** (we measure it more accurately), not category four. Scale is an asset, but the load is carried differently, and you have to know which one you are betting on |
| **D2** | The asymmetry of security disclosure | **→ Not yet started (§2)** | Measured one generational reversal (9 of 15 advisories in 2023 were disclosed before the fix; 578 of 592 in 2026 had the fix first) |
| **D3** | The policy parse chain | **→ Not yet started (§2)** | The third research question's outcome variable is itself a count of searches that found nothing, now changed to manual review of each case, with the automatic search demoted to a candidate generator |
| **D4** | What the test shipped with a security fix asserts | **→ Paper ②** | Vul4Py's admission criterion is not neutral, the only AHRQ category two in the whole set that holds up |
| **D5** | The version distribution on the install side | **→ Not yet started (§2)** | "The latest release's share of cumulative downloads" is used as a proxy for adoption, and measurement shows it is an inverse proxy for release frequency |
| **D6** | Review attention against behavioral risk | **→ Not yet started (§2)** | **The first research question cannot answer "what would a different answer change"**; the third can, but it comes with its own blocking items |
| **D7** | The scope of security guards | **→ Paper ①, first leg** | The main sentence has already been measured by Weng et al. over 40 systems and 496 call sites → the original phrasing does not hold; what is left is a **different kind** of claim (the criterion's boundary is fixed by upstream documentation and is enumerable) |
| **D8** | Actions that were authorized but not asked for, and their remediation | **→ Paper ①, third leg** | The correct shape = one settled finding + one structural explanation not yet measured + one interval still to be tightened; as a standalone paper only "one and a half" questions remain |
| **D9** | Per-provider special cases only accumulate | **→ Not yet started (§2)** | "Only accumulates" is false; the real shape is a distribution: 1,809 addition events vs 639 removal events, with 2 true consolidations after deduplication under the strict definition |
| **D10** | What the test shipped with a functional fix asserts | **→ Paper ②** | **2604.08906 (ASE'26) has already connected "did the fix come with a test"**, connected on existence → Paper ② can only speak to scope |
| **D11** | A rollback does not undo the damage | **→ Paper ①, second leg** | Not a paper of its own; two conditions are both required (question three enters the body in descriptive form only; the third leg must carry that mechanism explanation itself) |
| **D12** | Bug reports are reproducible | **→ Paper ③** | The only direction in the whole set that names a specific published number; what changes is not that number's value but the range of inferences it can support |

## 4. The Seven Things Changed Since 2026-12-11

**1. The twelve directions were merged into five papers and the remaining five moved into next-wave.** See §1 and §2. The basis for merging was the evidence.

**2. Six catch-up full-text readings changed all six "somebody already did it" verdicts; not one stayed as it was.**

| | Before the reading | After the reading |
|---|---|---|
| **D6** | Taken by one paper, killed | **Killed in error.** That paper measures "where this file sorts in the interface", not semantic role; and when it ran its robustness check it filtered by extension, **removing D6's whole object from the corpus**. Its 8.7%-per-file result and the name "attention-effectiveness gap" still belong to it, and if D6 becomes a paper it has to cite and differentiate them |
| **D7** | They only have two prohibitions, little impact | **Badly underestimated.** Their central result is D7's main sentence (*"A metric that counts guards would call these systems safe; a contract-level analysis shows that almost none of their call sites are."*) |
| **D8** | Claim one taken by one paper | **Taken through and through by four**, but the main result is not taken |
| One more | — | **One paper (2611.40089) was not on the list at all** |

> **Errors in both directions actually happened, in the same batch of verdicts on the same day.** That shows reading full texts is not a conservative rule: it both saves directions and kills them.

**3. The three blocking full texts were read, and Paper ④'s RQ2 was rewritten.** 2610.04921 §6–§7 (HarnessTester), 2606.06324 (HarnessFix), 2610.04658 (RETRACE). Conclusion: **none of the three answers Paper ④'s question**, but Paper ④'s original universal main sentence ("the containers that carry a fix have no place to put the condition") **was overturned first-hand by RETRACE's required field** → changed to "whether the container has that place is a variable that takes different values across real carriers; what has not been measured is whether what sits in that place is the original fix's condition". Recorded in `../10-literature/fulltext-three-blocking-papers-2026-12-12.md`.

**4. Four newly set criteria** (full version in `../README.md` §3):
- **Avoid being incremental.** The discriminator: would that paper's author, reading this question, say "that is what I did, plus one number"? If yes, it has to change, and it has to change to something that takes no value in their design.
- **The research questions together have to be one story.** The discriminator: delete any one of them, do the rest still stand? If they do, it is a list, not a story. All five papers were checked and **three had problems**.
- **A research question may carry a direction, and it is not an immovable commitment.** What is frozen is the yardstick fixed before the work began, not the answer.
- **Not one number we counted ourselves enters the body.** Any proportion, count, ratio, or interval moves into the pilot report; numbers from other people's papers are cited as usual.

**5. The three hard rules moved into the tail of `gap标准对照-2026-12-12.md`**: no passing review by narrowing the scope / no killing a direction with fixable engineering debt / **running is allowed** (this project never had a "cannot run" constraint, and that was my misreading).

**6. The directories have been cleaned up.** `20-/30-/40-/90-` all moved into `_archive/` (kept locally, not in the repository); `00-active/` keeps only six files; `15-measurements/` keeps only the four pilot reports, with the AHRQ five-question rewrite records and the instrument records moved into `_archive/15-measurements/`.

**7. Three instrument-level matters:**
- **The weekly npm snapshot has landed**: the script `001_data_crawling/scripts/npm_version_snapshot.py` plus its documentation plus the first snapshot (2026-12-11, 9/9 successful). The "do this immediately" item in §8 is done.
- **The convention for the difference between the two download endpoints has changed**: an actual run of nine packages on 2026-12-12 gave **a per-package diff of 0 and +0.00% across the board**, directly contradicting the old record (9 packages 0%~+29.8%, a 31-package census 0%~+65.22%). → No longer written as "there is a known offset of 0–30%" but **as "this difference is an unstable and unpredictable quantity"**. The two hard conventions are unchanged and better justified: shares are computed only within a single response from a single endpoint; the difference is recorded weekly as an instrument self-check item. ⚠️ **Any number that crosses endpoints must be re-censused before it goes into a paper.**
- **Issue bodies have been obtained**: `001_data_crawling/scripts/d12_issue_reproducibility/` plus the data directory of the same name (fetched and classified). D12's data blocker is cleared.

## 5. Statements in This File (and in the Map) That May No Longer Be Cited

**This is the section of this round most worth reading.** Each item is annotated in place at the corresponding position below.

| # | What it used to say | What it is now | Where |
|---|---|---|---|
| 1 | D6: "the framing is taken four times over, and the most damaging is Rahman 2609.22610, whose design is our design" | **That verdict is void.** The genre is still instantiated four times, but that paper's exposure variable is interface position rather than semantic role, it carries only two covariates, its robustness check filtered D6's object out by extension, and it lists the semantic properties of files as a threat to its own results | §17·D6, §18·D6, map Table 2 row 5 |
| 2 | D7: "live, but moved back half a step, and with two more prohibitions" | **The main sentence is taken.** D7 as phrased then does not hold as a paper; what is left is a different kind of claim, now Paper ①'s first leg | §17·D7 |
| 3 | D7: "security guards retreat to literals for usability" | Already refuted by D7 itself once the counting base was supplied: of the 12 tables, 2 net shrank and 6 net grew, and only one of the two shrinking cases was for usability → **strictly it is 1/12, one project's one choice** | §17·D7 (struck through in place, kept as a record) |
| 4 | D8: "demoted to one RQ of the main line, not a paper of its own" | Landed as Paper ①'s third leg, with two conditions that both have to hold | §17·D8 |
| 5 | D9: "only accumulates is false, there are at least 7 consolidation commits" | Recomputed in round two with three gates: **only 2 true consolidations after deduplication under the strict definition, and that is only a lower bound**; 1,809 additions / 639 removals | §17·D9 |
| 6 | D10: "before this can be assigned, that verdict has to be withdrawn (Chen has only one qualitative statement)" | That prerequisite is done; but **another paper (2604.08906, ASE'26) has already connected a fix to the test shipped with it**, so Paper ② must no longer say "nobody has connected these two things" | §3·D10 |
| 7 | D12: "low priority, blocked on data" | The data has been obtained and classified, the blocker is cleared, and it is now Paper ③ | §3·D12, §4 item 7 |
| 8 | `@anthropic-ai/claude-code` **30 advisories / 29 parseable / median 45 days / max 145 days** | **36 (32 affecting the npm package) / 31 parseable / median 40.8 days / max 152.8 days.** The old numbers are void. Root cause: both the repository-level and the ecosystem-level endpoint have to be queried, and querying one side systematically understates | §11 fixed facts, §17·D2 |
| 9 | "The two download endpoints differ by 0%–29.8% (later widened to 0.00%–65.22%)" treated as a calibratable offset | **Convention changed**: this is an unstable and unpredictable quantity. See §4 item 7 | §16, §17·D5, §17 attribution |
| 10 | The outcome distribution of the recovery-mechanism census, "19 / 54 / 45" | Verbatim it is *"19 ... 54 partial recovery, 45 failure and **10 are unclear**"*: the fourth cell was missed; and that paper states *"This outcome distribution should not be read as a failure rate."* | §17·D8 (corrected in place) |
| 11 | "Tracking post-merge is itself the novelty" | Does not hold: existing work has run a right-censored survival analysis over 215 repositories / 2,794 PRs / 648,959 lines. What we say has to be about **what the outcome variable is** | Map, note to Table 1 |
| 12 | Stage two: "there is a genuine contradiction: the mechanism recurring across three layers requires one paper, while the three layers do not share a counting base" | **Resolved**, by raising the unit of analysis to that code path (Paper ①'s three legs share the unit (bug, the write path that caused the damage)), with each leg carrying its own counting base | §19 |
| 13 | §3: "every proposal must use the same comparison-table dimensions" | Superseded: the five papers each design their own columns around "the capability that actually matters for this question", 7 to 9 columns. **What has to stay consistent is the description and the reading level of the same paper across proposals, not the column names** | §15·H4 |
| 14 | Open item: "do we assign D7 now" | Assigned, finished, and folded into Paper ① | §13 |
| 15 | To do: "ONE-PAGE has to address that sentence from Sghaier's abstract head-on" | ONE-PAGE is archived; that sentence is now addressed head-on by Paper ⑤ in §4 and §5 (verified) | §17·D5 |
| 16 | To do: "read Hilton 2018", "read CSA 2026-11-08", "read 2611.39113" | **All three are read.** For the CSA one, what was read is the survey itself, and **the body of the original Apiiro blog post it paraphrases is still not obtained**, so it is recorded as second-hand | §20 |
| 17 | Several references to `ONE-PAGE-读这个就够.md`, `GOAL-AND-STATE`, `wire-contract-field-hunt`, `15-measurements/pilot-*`, `15-measurements/AHRQ-gap-rewrite-*` | **All moved into `_archive/`**, so the paths have to change. The references inside this file have been fixed | Throughout |

**And one more that is not "out of date" but "inconsistent", with the same consequence** (details in §21): the reading level recorded for the same paper does not match across files. `2610.37332` is recorded in the historical notes as "read in full" while Paper ⑤ records it as "read to a judgeable level, not recorded as full text"; `2611.39113` is "full text" in Papers ① and ③ and "read to a judgeable level" in Papers ② and ④. **By this project's own rule, labels of this kind must have a single source.**

---

# Part Two · Rules and Facts Still in Force

## 6. The Research Object: LLM Agent Systems

**The formal name is LLM Agent Systems**: every document uses this term, and in Chinese it may be written 「LLM agent 系统」, **not 「agent 系统」** (too broad, which would pull in conventional agents with no model in the loop).

> **A system is an LLM agent system if and only if it has an agent loop: a large language model's output drives a tool call, the result feeds back into the context, and the loop repeats.**
> Neither keyword can be dropped: **the LLM is in the loop** (which excludes conventional rule-based agents) **and there is a loop** (which excludes wrappers around a single call).

Three boundaries are drawn by this criterion:

| Which side of the boundary | Representatives | Verdict |
|---|---|---|
| **The model-serving side** | Ollama, vLLM, the endpoints of each provider | **Not an LLM agent system, and on the other side of the boundary**: these are the things being adapted to. Removed from the typology entirely |
| **The adapter layer** | litellm, Portkey gateway, langchain's provider integrations | **Not an LLM agent system** (no agent loop); it is middleware the agent delegates to. Listed separately as a non-agent control class, and must be labelled clearly |
| **The tool-providing side** | MCP servers, tool servers of all kinds | **Not an LLM agent system**; it is the tool side. Removed (an MCP *client* is usually the agent itself, already in T1/T3) |

### The Typology (verify every repository name and package name yourself; if you cannot find it write "not found" rather than guessing)

| # | Type | Representative projects | Does it have an agent loop | What it tells the main line |
|---|---|---|---|---|
| **T1** | **Coding agent** | The 12 crawled locally: codex, opencode, qwen-code, OpenHands, kilocode, gemini-cli, goose, cline, Roo-Code, continue, crush, aider | ✓ | **The depth case**, with metadata for over eighty thousand merged PRs already available locally |
| **T2** | **General agent framework** | langchain (the agent part), autogen, crewAI, llama_index (the agent part), haystack, semantic-kernel, smolagents, letta, camel, MetaGPT, ChatDev, AutoGPT, PraisonAI, langroid, agno | ✓ | **Almost all the security advisories are in this class**; the prompts of multi-role frameworks fork by role, which is the control for T1 forking by provider |
| **T3** | **Browser / computer-use agent** | browser-use, Skyvern, Stagehand, open-interpreter, self-operating-computer | ✓ | The dangerous families are entirely different (clicking, typing, submitting forms); and a click simply has no undo |
| **T4** | **Applications with an agent loop** | dify (agent nodes), Flowise, Langflow, AnythingLLM (agent mode), open-webui / LibreChat **only where a tool-calling loop genuinely exists** | ✓ (each needs verifying) | The provider and tool choice are exposed to the end user; the prompts may not be in the repository at all |
| **T5** | **Vertical agent** | gpt-researcher, STORM, open-deep-research, vanna, wren-ai | ✓ | A narrower provider surface → if even these are hard-coded by identity, that is the strongest evidence of generality |
| **T6** | **Voice / realtime agent** | LiveKit agents, pipecat | ✓ | Compatibility handling under latency constraints may be entirely different |

> ⚠️ **Every T4 entry has to be verified for an agent loop.** A pure chat interface (forwarding messages only, with no tool-calling loop) **does not count**, and must not be slipped in because its install count is large.

**The control classes that are not LLM agent systems (which must be listed separately and labelled clearly, and never mixed into the table above)**: the **adapter layer** (litellm, Portkey gateway) answers "if cross-provider adaptation is handed to dedicated middleware rather than written inside the agent, does the shape differ"; normalization is the only reason it exists, so it is the hardest test of the main-line mechanism, but it is not an LLM agent system, so its conclusions can only say how far this carries and they enter no LLM agent system's counting base. The **model-serving side** is relevant in one place only: it supplies the "OpenAI compatible" label, so it can be cited as background and not studied as an object.

### Comparing Across Types Is Itself a Finding

The main line's mechanism claim is that "scope is hard-coded by who the other side is, so it fails as the configuration space grows". Placed on the typology there are two possible outcomes, **and both are worth publishing**: the mechanism appears in every type ⇒ it is a structural property of **any software that gives tools to a large language model**; the mechanism concentrates in the types that have to integrate many providers (T1/T2/T4) and is weak or absent in T3/T5 ⇒ **a boundary condition has been found**, which is more valuable than "it is everywhere" because it yields a criterion that can be acted on.

**This round has already read out one such boundary condition** (material for Paper ①): the shape "the vendor hard-codes a short list in the source" concentrates in the layer that **has to decide on the spot with zero user configuration**, that is, coding-agent harnesses running on default settings; the list-driven part of the guards in litellm, browser-use, and skyvern **ships empty and is filled in by the user**. → Two objections each lose one leg: it is neither "any software that hands tools to a large model does this" nor "a peculiarity of the shell dangerous family".

### 🔴 The Corpus Is Not Homogeneous, and These Facts Have to Travel With It

| Repository | Actual state | Effect |
|---|---|---|
| `OpenHands/OpenHands` | Refactored into a TS front end / Electron app, only 18 `.py` files; the Python policy layer moved to `OpenHands/software-agent-sdk` | To inspect the Python layer you have to go to `software-agent-sdk` |
| `RooCodeInc/Roo-Code` | Archived on GitHub, last pushed 2026-05-15 | Still usable as historical corpus, not to be treated as an active project |
| `Aider-AI/aider` | Trunk stalled 2026-05-22 | As above (it is still the historical corpus with the longest span) |
| `continuedev/continue` | `main` stalled 2026-07-21 (the repository's newer `pushed_at` comes from a dependabot branch) | As above. **`pushed_at` lies**, so read the commit time of the default branch instead |
| `letta-ai/letta` | No source at this HEAD in the public repository (only docs and policy markdown) | **Excluded** |
| `OpenInterpreter/open-interpreter` | Now `openinterpreter/openinterpreter`, with the main language changed from Python to Rust **because the whole thing is a fork of `openai/codex`** (the repository contains an entire `codex-rs/` tree and a `FORK_DELTA.md`) | **Counting it as a new T3 sample would double-count codex, so it is excluded.** Derivation has to be checked case by case |
| The three that were renamed | `block/goose` → `aaif-goose/goose`; `sst/opencode` → `anomalyco/opencode`; `danny-avila/LibreChat` → `LibreChat-AI/LibreChat` | 🔴 **The GitHub search API returns 422 for an old name rather than redirecting, so searching with an old name finds nothing and raises no error.** The repository API, by contrast, follows the redirect silently. → **Numeric IDs have to be recorded**; any search-based measurement previously done with an old name has to be rechecked |
| `FlowiseAI/Flowise` | Archived (last commit 2026-08-13) | Historical corpus |
| Second-pass verification | `zed-industries/zed` and `plandex-ai/plandex` have public source → added; `sourcegraph/amp` returns GitHub API 404; `Factory-AI/factory` has only configuration and documentation; `github/copilot-cli` has only a README and an install script | The last three are recorded as "source not found", **not as "does not exist"** |
| The three repositories `aider` / `Roo-Code` / `continue` | Their default-branch HEADs are more than half a year behind the other nine, and this round did not check whether main development has moved to another branch | **Their blanks especially must not be treated as confirmed absences.** This applies to every direction that uses the same list |

### The Stratification Principle (to stop the corpus becoming one pot)

1. **T1 is the depth corpus**, and every direction's main result is still produced here.
2. **T2–T6 are the breadth corpus**, answering "is this specific to T1 or shared by LLM agent systems".
3. **The non-LLM-agent-system control classes form a third stratum**, whose conclusions are used only to say how far this carries.
4. **The three strata's counting bases are always reported separately and never mixed into one table.**
5. **The student draft's foundation does not move**: it studies T1, and this study places T1 inside a typology, so the draft is promoted from "one case" to "the depth case" rather than superseded.

## 7. The Three Rules Written Before the Acceptance Conditions

### Rule one: negating a phenomenon requires first stating how many you counted out of

| Situation | **May only** be written as | **Must not** be written as |
|---|---|---|
| Searched and found nothing | "This practice was not found, and the recall is unknown" | "Measured and refuted" / "does not exist" |
| Found a counterexample | "N counterexamples / M in the set", and report the counterexamples' properties | "The claim is false" |
| Wanting to negate a phenomenon | **State the set first**, then report the proportion | Flipping the conclusion on a handful of counterexamples |

> **Unless you can show that it does not exist 100% of the time, neither finding nothing nor finding counterexamples constitutes a negation.**

**The four times we did it** (kept as evidence, not as self-reproach): map rows 6 and 7 were written up as "measured and refuted" and "demoted" after the wrong instrument was used; D9 counted 7 consolidation commits and wrote "only accumulates is false", while the other side had 63 addition commits; D1 counted 3 consolidations and withdrew "generalization never happens", while after those 3 consolidations the identity literals went 20→25.
**The shape they share**: taking "found a counterexample" for "the claim is false" and then switching to a narrower claim, which is trading scale for defensibility in a coat that looks rigorous.

**And this rule also works in reverse, which happened once this round**: D7 reported in the previous round that "guards retreat to literals for usability", and in round two it supplied its own counting base and the conclusion reversed (1/12). → **"I raised a single observation into a trend" and "I took a counterexample for a negation" are two directions, and both have to be guarded against.**

### Rule two: a proposal is a paper, not a measurement log

| Required | Forbidden |
|---|---|
| Continuous prose, one thing per paragraph | Bullet lists as body text |
| The first page states the research object, the scale, and the strongest finding | Burying the conclusion in section 5 |
| The motivation runs through **one concrete story** (who hit what, how it was fixed, what happened afterwards) | Enumerating evidence items |
| Related work as prose plus **one** comparison table | Three tables in rotation |
| The research gap written as "this field holds the following assumption" | Written as "this cell is empty" |
| Research questions written as **questions**, methods described in prose | A specification table per question |
| **All pilot evidence moved to one section at the end or an appendix**, with the body citing conclusions only | SHAs, line numbers, and hit counts crammed into the body |
| Findings synthesized into implications | A string of unrelated observations |

**The criterion**: **someone unfamiliar with this project can read the first two pages and say what this paper studies, why it matters, and on what grounds it holds.** If they cannot, it is not written well.

### Rule three: empirical research has no fixed answer, and both positive and negative results are findings

> **A direction has only a direction, not a conclusion it must reach. Its findings, positive or negative, go into the paper as long as they mean something.**

But a line has to be drawn or this rule gets abused:

| | Verdict |
|---|---|
| **We measured it, the set is N, and the result is the opposite of what we expected** | ✅ **A finding**, reported as it is, and often more valuable than a result that matched expectations |
| **We searched and found nothing** | ❌ **Not a finding, but an absence of measurement**: rule one applies |

**A negative finding is not an absence of evidence. The former has a counting base and the latter does not.**
**What makes a negative finding "mean something"**: it changes what the reader will do next or will believe, by killing a tempting but wrong narrative, by turning the explanation in a different direction, or by showing a practice that works (a negative result meaning somebody got it right). "We did not find it this time" does not count, because it is not a result.

## 8. Acceptance Conditions

**Six original conditions** (every direction's proposal has to meet them; failing them **is not a death sentence**, it only says "this approach is not enough yet, try the next one"):

| # | Condition |
|---|---|
| **0** | **Size**: whose assumption does this direction overturn? Is what it affects one gap or a whole line? If you cannot answer, it has not grown to top-venue size |
| 1 | The most directly relevant work has been **read in full**, not as an abstract, with the reading level stated |
| 2 | There is a **computable outcome variable**, and you can say **what it would look like if it were false** |
| 3 | Where the data comes from and whether it suffices, with specific sources and scale |
| 4 | The hardest objection is written out, with a statement of whether it is **resolved** or **only weakened** |
| 5 | What this direction does **not** establish is written out explicitly |

**Four added 2026-12-12** (source in §4 item 4):

| # | Condition | Discriminator |
|---|---|---|
| 6 | **It is not incremental** | Would that paper's author, reading this question, say "that is what I did, plus one number" |
| 7 | **The questions together are one story** | Delete any one of them, do the rest still stand |
| 8 | **A question may carry a direction, but it is not an immovable commitment** | What is frozen is the yardstick (the decision rules, the coding manual, the conditions for reporting a negative), not the answer |
| 9 | **Numbers we counted ourselves do not enter the body** | Any proportion, count, ratio, or interval → the pilot report; numbers from other people's papers are not restricted |

**What to do when "there is no signal"** (in place of kill criteria):
1. First write two lines checking the instrument: **what is this row's outcome variable → can the instrument I used produce that variable**. If you cannot answer, it can only be recorded as "not measured", never as "refuted".
2. "I searched and found nothing" is **never a conclusion**; it is "this approach produced no signal".
3. The verdict is not made by the proposer alone: hand the evidence to another agent, to Codex, or to the student, **giving them the evidence and not my conclusion**.
4. **One qualitative statement does not take a measurement direction.**
5. **Only two things may legitimately kill a direction**: somebody really did it (to be verified against the full text), or the data is structurally unobtainable. "We have not run the runtime validation", "we only did a shallow clone", and "the manual coding is not done" are to-do items, not boundaries.

## 9. People, Cost, Products

| | Current state |
|---|---|
| **People** | You + the student + me. **Agreement statistics need two annotators, and the second is still undecided**: a κ/α threshold of 0.67 is written down with nobody to do it. **D1 has been assigned to the student** |
| **Cost** | **Not estimated**: how many PRs need manual inspection, how many person-hours, whether a paid API is needed. This has to be estimated once before writing begins |
| **Products** | The paper plus a **dataset** plus a **coding manual** plus a **replication package**. Artifact evaluation requirements go in from the design stage, not at the end |

## 10. The Prohibition List

**Five prohibitions** (unchanged):
1. Do not answer a review by narrowing the scope: add evidence, do not cut scope
2. Do not pick a direction by "which cell the evidence in hand is closest to": pick by importance
3. Do not build a claim on the "absence of evidence" in a paper whose full text has not been read
4. Do not coin words or internal jargon: an outsider has to be able to read it
5. Do not pass a second-hand description off as first-hand reading: label the reading level

**Three hard rules** (set by the user on 2026-12-12, full text in the tail of `gap标准对照-2026-12-12.md`):
1. **No narrowing**: the single exception is that the narrowing has in fact found a better claim and all three parties agree its quality matches work already published at a top venue.
2. **No killing a direction with fixable engineering debt**: "work we have not done" is not evidence that "the phenomenon does not exist". It is the other side of the same coin as item 1: one treats "how much we are willing to claim" as the boundary of the phenomenon, the other treats "how much we have already done" as that boundary.
3. **Running is allowed**: run it in a sandbox, point the four `XDG_*` variables at `/tmp` before running, put the independent temporary checkout in `/tmp`; do not contact maintainers, do not publish vulnerabilities, do not build working PoCs, do not change the main project's implementation or global settings; **do not present as done what was not done**.

**Two prohibitions on the form of an argument**:
- **Do not use "term X occurs 0 times in some paper's full text" as the load-bearing argument.** It says only that the paper does not mention that word. Something like that belongs in an appendix as supporting evidence, and it has to state "this search did not find it, and the recall is unknown".
- **Any quantity whose numerator is "we searched and did not find" may be reported only as a lower bound or an interval, and must carry a channel and instrument qualifier.** The dangerous thing is not a missing word in the literature but a search returning nothing in our own data, because the latter gets used as a proportion with unknown recall.

## 11. First-Hand Facts Already Fixed (no direction may conflict with them)

| Fact | Source |
|---|---|
| Pluggable combinations 2025-07 **187** → 2026-12 **11,186** (59.8×, 338 providers) | `_archive/15-measurements/instrument-check-modelsdev-Kt-2026-12-11.md` |
| The `compatibility` namespace was only introduced **2026-10-07** and covers **20.3%** | As above |
| opencode's four `detect*` functions: **22 provider-name comparisons + 20 URL substrings + 0 payload-shape criteria** | `_archive/15-measurements/pilot-source-level-identity-vs-shape-2026-12-11.md` |
| The same field in opposite directions: DeepSeek *"must always send"* vs Mistral *"rejects"*, 10 days apart | `_archive/15-measurements/pilot-diff-level-validated-2026-12-11.md` |
| qwen-code's HEAD is **10 vendor-specific implementations + `default.ts` + `dashscope-detection.ts` + a `grok` that has tests and no implementation** (the earlier record of "11 + 1 default" was inaccurate); **a diff-level recount gives only 7 files born in its own single PR** | D1 / D9 first-hand recount |
| 134 reasoning PRs, 20 months, providers **1 → 19 monotonically increasing** | `_archive/15-measurements/pilot-accretion-measured-2026-12-11.md` |
| goose's extension security policy is a URL in an environment variable, fetched over HTTPS at run time, absent if unconfigured, with a warn/block switch | First-hand inspection (`main.ts:3094/3098/941`, `extension_install.rs:18`) |
| **The same rule gives three verdicts on three code paths in qwen-code** (`Bash(git *)` vs `git push`: match / no match / match) | D3 first-hand (`rule-parser.ts` / `shell-utils.ts` / `shellPermissions.ts`) |
| **The same remote YAML is read out with two different semantics by two readers in goose** (`startsWith` vs `words.iter().eq`) | D3 first-hand |
| **Absence and unreachability point in opposite directions**: not setting `GOOSE_ALLOWLIST` → installs directly; the URL unreachable → blocked | D3 first-hand |
| 🔴 **Corrected**: `@anthropic-ai/claude-code` has **36** advisories (32 affecting the npm package), and `t0−tp` gives **31 / median 40.8 days / max 152.8 days**. **The old record of "30 / 29 / median 45 / max 145" is void.** Root cause: both the repository-level and the ecosystem-level endpoint have to be queried | D2 round two, first-hand |
| **109 days after opencode's fix, 27.08% of weekly installs still land on a known RCE version** (independently recomputed, with the version count of 82 matching exactly); **aggregated by tool it is 20.11%**: report both, since the former is comparable with external reports while the latter is what "how many opencode users are exposed" means | D2 first-hand |
| **merge→npm publish is a median of 11.6 hours and p90 25.4 hours** (qwen-code, 176 merged PRs) → the repository line and the distribution line nearly coincide on the release side | D5 first-hand |
| **A (provider, model) configuration survives a median of 54 days, 43.3% disappear within 30 days, and monthly deletions grew 6.4× over 18 months (258→1,640)** | D5 first-hand (replaying the models.dev git history) |
| **One channel stopped tracking the repository**: the old package `opencode-ai` is stuck at 1.19.6, a full major behind, yet its weekly downloads are 2.9× those of the current package `@opencode/cli`, **and both packages have the same maintainer** | D5 first-hand |
| **goose's security guard is a list of exactly two items** (`safe.bareRepository` + `core.fsmonitor`), and **67 days later** `diff.external` was patched in at each of three call sites separately and **never consolidated into `git_command()`** (that function, traced to HEAD, stays at 2 items); that two-item list is **copied into 3 files** at HEAD; and the flag added by the second fix **can no longer be found in non-test code at HEAD** | D4 / D7 first-hand |
| **langroid gives both a "list" and a "rule" in the same commit**, with a test comment reading verbatim *"the rule is on the node type, not on a name list"* | D4 first-hand |
| **12 harnesses wrote 273 migrations for their own persisted state, 14 of them pure data repairs with zero DDL; the number touching user workspace content is 0**: that 0 does not come from a search but from exhaustive checking (all 4 migrations that genuinely reach into the file system point at the harness's own data directory) | D8 first-hand |
| **Per-version npm downloads exist only for `last-week`**; `last-day` / `last-month` / arbitrary date ranges all return 404; `downloads/range` reaches back to 2015 but **silently truncates** beyond roughly 18 months, so the return value has to be checked | D2 and D5 measured independently with the same result |
| **claude-code `2.0.55` (released 2025-11-26) alone takes 10.1% of weekly downloads**, and it is not an isolated case: gemini-cli 0.18.4 (20.94%), qwen-code 0.2.2 (18.53%), cline 1.0.7 (6.45%), **four unrelated vendors whose anomalous versions were all released within the 9 days from 2025-11-19 to 11-27**. **No percentage may be used without an attribution** | D2 and D5 independently found the same phenomenon |
| **The spike is "one version", not "one week"**: gemini-cli 0.18.4 is **2,345 times** the previous version released the same day and **9,118 times** the next → **four whole classes of candidate explanation involving distributed crowds are ruled out by that shape**; what remains compatible is "a very small number of high-traffic automated clients", **with no instrument confirming it, so it must not be presented as a conclusion** | Attribution investigation, first-hand |
| **The keys of `versions/last-week` are not guaranteed to be valid semver** (keys polluted by a mirror site's tracking parameters were caught); and **the npm name `cline` was created on 2013-09-04** and belongs to an old project unrelated to AI agents, whose `0.8.2` (2015) still takes 10.21% of that package's weekly downloads → **filtering has to be by `published_at`, not by version number ordering** | D2 / D5 first-hand |
| 🔴 **The difference between the two download endpoints is an unstable and unpredictable quantity** (the old records of "0%–29.8%" and "0.00%–65.22%" have had their convention changed). **Shares are computed only within a single response from a single endpoint**; the difference is recorded weekly as an instrument self-check item | 2026-12-12 first-hand re-check from an actual run |

### Leads (**not verified first-hand, not to be used as constraints**)

- Real denylists fail 69–98% of the time: from §6.2 of one survey, **and the original paper it cites has not been read**
- CVE-2026-21852 / CVE-2025-55284 / CVE-2025-54795, Manifold's 8 flaws, Pwn2Own Berlin 2026: **search snippets**, and the advisories themselves have to be read before using them
- ⚠️ Two items that used to hang here have been upgraded to first-hand and **are no longer leads**: the 0.0%→17.1% for out-of-scope actions (full text read, **citations must use 2.6 pp or mark 17.1 pp explicitly as an upper bound on a sensitive sub-population**); and MCPTox (full text read, **four of the second-hand numbers are wrong**: 16 models × reasoning on/off = 20 configurations, 1,348 cases, the counting base for the peak 72.8% is "valid outputs" rather than 1,348, and there are 11 risk classes rather than 10)

> v1 mixed second-hand leads and first-hand measurements into the same "must not conflict" table, which was wrong. They are separated now, and this is the third instance of the same error shape in this project (treating second-hand material as a constraint).

## 12. Risks and Fallbacks

| Risk | Plan |
|---|---|
| None of the five papers is big enough | Go back to the map's two yardsticks and keep listing common sense: that yardstick can grow, and fill in the mapping to Table 1 |
| Neither side wants a cross cell (the software engineering reviewer treats it as security, the security reviewer treats it as software engineering) | **One side has to be chosen as home ground.** Paper ① chooses security, Paper ② chooses software engineering |
| No second annotator can be found | Fall back to single-coder work plus a public coding manual and all the verdicts, **saying plainly that there is no agreement statistic**, without faking one |
| Only a subset can be made to run | **The size of that subset is itself a result**: report how many were attempted, how many ran, and why each of the rest did not |
| More directions than can be finished | **Twelve directions are not twelve papers.** It is five plus five not yet started, not finishing is normal, and the work must not be spread thin for the sake of finishing |

## 13. Open Items Still for You to Decide

| # | Open item | Status |
|---|---|---|
| 1 | **What to do with the student's draft**: rewritten, absorbed, or submitted separately? It involves authorship and graduation timing | **Partly decided**: D1 has been assigned to the student, and D1 is the source of Paper ⑤ → **the relationship between Paper ⑤ and the student draft is still undecided**, and this remains the blank with the heaviest consequences |
| 2 | **Which deadline to anchor on** | **Still blank.** Without an anchor the later stages have no feasibility judgement. **The deadline has to be verified against the CFP itself, never from memory** |
| 3 | **Whether the first three papers reconnect to that corpus of 8,260** | **Newly opened**: Papers ④ and ⑤ reconnected it (Paper ④ writes it into the sampling frame and uses the nearly order-of-magnitude drop from 1,986 to 116 per repository as the reason for stratifying by repository), while the first three each built their own corpus |
| 4 | The scheduled job for the weekly snapshot | **Not installed for you, as requested.** The documentation gives a launchd plist and a one-line cron entry. **Every week missed is a data point lost forever.** The full raw archive is about 8.9 MB/week ≈ 460 MB/year |
| ~~5~~ | ~~Whether to assign D7 now~~ | ✅ Assigned, finished, and folded into Paper ① |

---

# Part Three · Historical Record (superseded, kept as a record)

## 14. How to Use This Part

**Below are the process reports from stage one and stage two of 2026-12-11.** The five proposals, the full-text reading records in `10-literature/`, and the four pilot reports in `15-measurements/` now carry its conclusions, **so its only remaining use is "which routes have been tried"**.

> ⛔ **No verdict in this part may be cited as the present state.** The known-invalid ones are listed item by item in §5.
> The authoritative versions of the verbatim quotations are in `../05-proposal/*-quotes.md` and `../10-literature/`, **not here**.

## 15. Recommended Disposition (if it is to be moved, you move it; I did not)

**We recommend saving the whole third part (§14–§21) separately as `_archive/00-active/ROADMAP-阶段一过程记录-2026-12-11.md`** and keeping only parts one and two in this file. The reason: its three uses each have a home now (conclusions → the five papers; first-hand numbers → the pilot reports; verbatim quotations → the quotation indexes), and leaving it in the active directory serves only to make someone cite an expired verdict.
**But the table of "approaches tried that produced no signal" (§16) should stay in the active directory**: it prevents retries and has no substitute.

### H4: The Original §3, "Unified Comparison-Table Dimensions for All Proposals", Is Superseded

The original requirement was that every proposal share one seven-column comparison table (is the object a harness / does it track after the fix / does it cross models / the outcome variable / is there a computable counting base / the reading level). **The five papers now each design their own columns around "the capability that actually matters for this question", 7 to 9 columns**, which is right, because what is compared across a row is a capability rather than a column name.
**What still has to be consistent is** the description and the **reading-level label** of the same paper across proposals. That has not been achieved (§21).
**Two ways of writing that remain in force**: if a column is all crosses, that is where this paper lands; **leave the row blank for work whose full text has not been read, do not fill in a cross**, because a cross disguises "I did not read it" as "they did not do it".

## 16. Approaches Tried That Produced No Signal (**keep this table**)

| Direction | What was tried | Why there was no signal | What was done afterwards |
|---|---|---|---|
| D11 (a rollback does not undo the damage) | grepping **the messages of revert commits** for "migration / cleanup / corruption"; of 150 hits, a sample was entirely false positives | **Wrong instrument**: what has to be measured is **whether the fix patch's diff contains migration code** | It ran once the instrument was right: the fix PR for that goose "files corrupted" report is 28 files / +1117−46 with **0 lines of user state repair**; the control is that opencode itself has 77 migrations, 6 of them pure data cleanups |
| D12 (reports are reproducible) | The same grep; of 14 hits, most were flaky tests and lexical false positives (`revert "Update flake.lock"` matched a Nix lock file) | Wrong instrument: what has to be measured is "the share of issues closed as can't reproduce" | Fetched the issue bodies; done |
| D1's predicate shapes | Counting regex matches in diff addition lines; 13/40 fell into "no match" | The addition lines mix implementation with tests, and the regexes for shape criteria were too narrow | Manual coding, **splitting the diff into implementation and tests and coding each separately first** |
| D9's consolidation count | The first version counted by **variable name** | One rename (`modelID.includes` → `model.api.id.includes`) was read as a "consolidation" from 24 to 14 | Switched to a version that does not depend on variable names, with two gates added (re-checking the whole tree at the same commit + reading diffs by hand) |
| Attribution of the cross-vendor cluster | GitHub code search (210 queries / 12 shapes × 18 versions, with a contemporaneous control) | **One package's 12 shapes and the control all returning zero = the instrument has zero sensitivity**; and code search does not index forks (55 of 71 forks contain that string while search returns about 8 repositories → **the real set is understated by more than 10×**) | The next step is fixed: mine the version numbers echoed in public CI run logs, because the real pinning is written in repository-level variables, **which code search structurally cannot see** |
| D6's "prompts bypass the gate" | Checked goose's CI path filters and CODEOWNERS | **The best-looking version was measured false**: prompts fall inside the `code` filter, and CODEOWNERS covers the whole repository | Switched to "the blast-radius gradient within a carrier class" |

**Three reusable warnings about search instruments** (all measured): GitHub code search does not index forks; `filename:Dockerfile` gives 11 while `path:*/Dockerfile` gives 0 (the old API does not support wildcard paths, so queries like this have to be recorded as "unavailable" **and not as 0**); and a scoped query is not a strict subset of the short form (30 vs 32, and both have to be reported).

### Cells Reasonably Excluded (not oversights, there are reasons not to do them)

| Cell | Reason |
|---|---|
| Table 2 row 1 | It is the **root**, not a direction |
| Table 2 row 8 (bisect finds the culprit) | Folded into D1 as an instance type, "the culprit is a dependency rather than a commit in this repository"; the only clean example is ink (a TUI library, not a model), which is not enough evidence for a paper of its own |
| Table 3 S2 (trust boundaries) | **Extremely crowded**: the whole prompt injection line plus CaMeL plus the six design patterns |
| Table 3 S3 (a denylist can block it) | Already quantified to exhaustion (real denylists fail 69–98% of the time) |
| Table 3 S6 (TOCTOU) | Already done by others, just balkanized |
| Table 3 S1 | Its existence is already covered by one paper (PraisonAI's CVE → "patch bypass"); the distribution half is covered by D4 |
| Table 4 X4 | Folded into D1 (identity decay vs sibling paths are two causes of the same claim) |

## 17. The Six Stage-One Reports (compressed)

**How to read**: each direction keeps only its **first-hand numbers** and **its current disposition**. 🔴 marks a verdict that is no longer valid.

### D1: signal present (four measurements)
42:0 identity criteria; 11 provider files (corrected to 10 + default + detection + a grok with tests only); pluggable combinations 187 → 11,186. **→ Paper ⑤.**

### D2: signal present (strong)
🔴 **The headline numbers are void**, see §11. What still holds: the exposed share has a range rather than being a degenerate constant; and the whole pipeline needs no manual coding. **→ Not yet started.**

### D3: signal present (the strongest at the time)
Six repositories checked, with two first-hand counterexamples (the same rule giving three verdicts; the same remote YAML giving two semantics). Five more: absence and unreachability point in opposite directions; within one harness one network policy source is fail-closed while two others are fail-open; **policy fields declared but read by nobody** (three cases); the verdict itself travels over the network and decays when fail-closed; folder trust is off by default (🔒 **internal only, must not be written into any external document**).
**The two most useful verbatim quotations**: ShellSieve §7.3 draws the out-of-repository half out of scope itself (*"are either set globally in the user's home directory rather than the project directory (and thus not uploaded to remote repositories)"*); OAP's Table 1 prescribes fail-closed (*"If the authorization service is unavailable, the tool call is denied."*) → the fail-open we measured **cannot be defended as an architectural necessity**.
**The ceiling (only weakened, not resolved)**: there is no way to show fail-open-on-absent is *wrong*, since it may be deliberate backward compatibility and maintainer intent is unreadable (and we are not allowed to ask). What holds up are two pure consistency defects independent of the deployment model. **→ Not yet started.**

### D4: signal present, with the make-or-break point in the second question
Five first-hand instances spanning the whole range (goose's two-item list → a third sibling switch going through separately 67 days later; langroid giving both list and rule in the same commit; crewAI asserting 15 literal attack strings in a validator helper rather than at the sink; opencode asserting only the HTTP status code).
**The most important comparison object, Vul4Py**: its construction pipeline steps right over the thing we want to measure (verbatim *"keep those that add or modify test files"*, and it requires that *"The test must exercise the code paths the fix changes"*) → **by construction it prefers PoC shapes, discards fixes without tests, and never reports a proportion**. Hard data that can be cited: the exploit test alone passes for 119 patches, only 104 of which do not break the functional suite (12.6%), and 6 of the 104 accepted still overfit. **→ Paper ②.**

### D5: live but cut thin
Each of the three legs has already been done by somebody else; what is left is "the version distribution on the install side" plus "taking the alignment condition as the unit of analysis". 🔴 **The name "three timelines" does not hold up** (merge→publish is a median of 11.6 hours, so the repository line and the distribution line nearly coincide).
**The hardest evidence**: one channel stopped tracking the repository. **The hard boundary**: of the third line only the discrete-event half is measurable, and behavioral drift is not (a model version that no longer exists cannot be replayed).
🔴 **That to-do, "ONE-PAGE has to address that sentence from Sghaier's abstract head-on"**: ONE-PAGE is archived, and Paper ⑤ now handles it in §4 and §5 (verified). **→ Not yet started.**

### D6: 🔴 this section's conclusion is void
What was written at the time was "the framing is taken four times over → fold into D1 as one RQ", and **only the abstract and introduction of the most damaging paper had been read**. With the full text in hand that verdict does not hold (§4 item 2).
**The two "false" results measured at the time still hold** (prompts bypassing the gate is false; and the directional probe points the other way: PRs touching a carrier have a median change size of 65 vs 87, which is smaller, while the median review count is 4 vs 2, which is larger; n=13 so nothing can be inferred, but it does not support the naive hypothesis a priori).
**Three pieces of legacy that still hold**: opencode's six per-provider prompt files (same class, same line count, blast radius an order of magnitude apart); the GraphQL cost (74,807 merged PRs ≈ 0.45 hours of quota, where the REST route would take 45 hours); and two pitfalls already measured (bots account for 25.5% of reviews; `statusCheckRollup` is null for PRs merged in 2024–2025, so the CI-gate dimension is only available in a window of about one year).
**Two more added later**: `history(path:)` does not count against the main quota and has a much tighter allowance of its own → **a full study should clone the repositories and walk the history locally, at zero quota**, and 3 workers in parallel trigger secondary rate limiting so it has to be serial; and **the real share of carrier PRs is 1.44%** (1,199/83,499), far below the 6.5% from the old draft's path-name heuristic, **with the whole difference being false positives**. **→ Not yet started.**

## 18. Stage One Supplement and Round Two (compressed)

### D7 (two rounds)
🔴 Round one's "guards retreat to literals for usability" was refuted in round two once the counting base was supplied (1/12, see §7 rule one).
**What round two established**: the dangerous families were extended to 4, and the first two reached strict set level: **two major vendors are not subsets of each other (set differences 5 and 4)**; the twelve sets range in size from 0 to 37, with no two equal; and inside one repository there are five mutually different scopes (the same family written as 3 items / 2 items / 37 regexes / 24 allows + 31 denies in CI, **two opposite polarities in the same file**).
**Shape as a choice is already quantified**: two families × 12 repositories = 21 scope definitions, enumeration 11 / structural 4 / mixed 3 / delegated 3; **each of the two families has at least one harness guarding it with a structural rule → "enumeration is the only option" is false**. crush (Go) has the opposite polarity (an inert-key allowlist, 14 sections / 41 named keys) → **"this is a limit of the language's expressiveness" is ruled out**.
**Three-way cross evidence**: that `diff.external` cannot be emptied through config is recorded independently by three repositories (crush's comment *"diff.external can't be emptied without breaking git diff."*; qwen-code's comment *"cannot be emptied this way, so each diff call site passes `--no-ext-diff --no-textconv` itself"*; gemini-cli simply deleted the entry) → **the shape is partly determined by the expressiveness of the upstream interface, not by lazy maintainers**.
**The methodological core is addressed head-on**: "an empty literal set is not the absence of a guard": gemini-cli's product code contains not one cloud metadata address, **because its criterion covers the whole of 169.254/16 structurally**. The full text writes "this search did not find it, and the recall is unknown" in 8 places and writes a confirmed absence in none.
**Two maintainer self-statements usable directly as paper quotations**: the file header of cline's `command-guard.ts`, *"This is a simple blacklist, not a shell interpreter. ... it exists to stop the common ways models edit files from the shell, and entries are easy to add"*, with the motivation written as *"models (especially weaker ones) use it to edit files anyway"* → **the reason the guard exists is written by the maintainers themselves as a difference between models**; and qwen-code's 37-entry table, *"Mirrors the unsafe config-key blocklist matchers in @simple-git/argv-parser ... Re-sync this table on a dependency bump"* → **the guard's scope is a manual mirror of another version number**.
🔴 **The invalidated verdict**: "D7 is live, moved back half a step". See §5 item 2. **→ Paper ①, first leg.**

### D8 (two rounds)
**The main result is 273 / 0** (see §11). By repository: codex 83/1, opencode 77/7, kilocode 44/4, goose 18/1, crush 17/0, cline 13(+8)/0, continue 6/1, roo-code 5/0, qwen-code 4/0, gemini-cli ~4/0, openhands 2/0, **aider 0 migrations**; 8/12 have a versioned runner or an idempotency ledger.
**The second line of evidence**: of 75 issues with a confirmed symptom, 20 could be traced to a merged fix PR whose diff was read → user-side remediation 1 / own-state migration 0 / cause-only fixes 19 / no fix found 55. **That one counterexample repairs a configuration file in the harness's own format** → the claim is narrowed to "remediation written for user workspace content is zero", with the body stating the counterexample itself first.
**A stronger item**: remediation PRs were written and then rejected (opencode's db doctor, 8 files +2068, unmerged; cline's save for squeezed-out commits, unmerged, with the version that did merge changed into a "refuse" for recovery; both of roo-code's unmerged; codex's three "it deleted my whole hard drive" all not_planned).
**One thing that has to be stated plainly**: remediation code does exist, it just does not hang off data-loss reports → **the correct statement: remediation is written prospectively, or for bugs in the write-failure class, not when a user reports that state was destroyed.**
**The explanatory layer**: the undo census gives 7 with file-level undo / 1 with session-level only / 4 not found; **and of those 7, all 7 shipped capture triggers are tool-name enumerations and 0/7 are structural criteria**. Shadow git's **range** is structural while its **timing** is not (one repository's `switch` has 23 cases, exactly 9 of which store a snapshot, while `execute_command` is in the list and does not).
**The strongest single piece of evidence**: opencode and kilocode did build a structural funnel (`FileMutation.Service`, with edit/write/patch all going through it), and each left a verbatim maintainer to-do at the end of the file, **`// TODO: Add snapshots / undo after snapshot design exists.`** → **the funnel is not impossible, and undo was explicitly deferred**; and that funnel is not total either, because **the shell does not go through this door**.
**How far it carries (browser agents, listed separately = 3)**: in browser-use, undo-related words cannot be found once in non-test code, the only prior gatekeeper is a domain list (by who the other side is, not by what the action does), and the docstring reads verbatim *"A guard for an aligned model, not a sandbox"*; **and yet it wrote `set_aside_corrupt_store()` for itself**, with a comment reading verbatim *"an earlier corrupt store may hold the only copy of a key"* → **a preservation loop for its own state, and zero mechanism for every click it makes outward**. stagehand's `destructiveHint` is declared in exactly one place in the whole repository, **with no place found that reads it**.
**Three limits that have to be known**: the interval reported from 1/20 is roughly 0.1%–25% and must not be used as a point estimate; the word list is missing the bare words `/undo`, `checkpoint`, `snapshot`, and `restore`, which are the most productive symptoms (adding them would very likely increase that 75 substantially); and **the instrument fails for aider**, which closes issues by committing directly and leaves no PR cross-reference, so every row falls into "no fix found" by construction, **and that is not "aider never remediates"**.
🔴 **Corrected**: the outcome distribution of the recovery-mechanism census missed its fourth cell (see §5 item 10). **→ Paper ①, third leg.**

### D9 (two rounds)
🔴 Round one's "at least 7 consolidation commits" was recomputed in round two (see §5 item 5).
**Round two's shape**: twelve harnesses' complete version histories × ten mutually exclusive field families, with **9,975 relevant commits** matched in total; identity literals net added **1,809** / net removed **639** (additions nearly three times removals). Those 639 passed **three gates**: count only vendor identities inside string literals and not variable names → re-check the whole tree at the same commit (**seven tenths judged to be moves or renames**) → read the diffs by hand (the 65 that passed the first two gates read one by one) → **only 2 true consolidations after deduplication**.
> **The three gates are themselves a result**: a naive deletion count gives about 900 deletion events across the twelve repositories, **three quarters** of which the whole-tree re-check judges to be moves or renames.
**The opening story**: one textbook consolidation (14 files, net −455 lines, two provider-naming implementations deleted along with their tests, the behavior absorbed by a generic field that names no provider; **one of the two deleted files had arrived only two days earlier**), while that deliberately provider-neutral field **still has a doc comment that can only explain itself by provider identity**; and **sixty-four days later** one of them was added back in place, because "turning thinking off" is a request-body field that varies with the payload for that gateway rather than a header. → **The consolidation was achieved, and it held for sixty-four days.**
**The net curves**: one opencode file, 262 commits over 13 months, identity literals 1 → 55, with 63 addition commits vs 17 removal commits and a median removal size of 1; goose's declaration table 2 → 57, with exactly one deletion in its whole history, and that one deleted 13 lines while adding 881 (**an upgrade into a dedicated module, not a consolidation**); qwen-code's presets 0 → 15, with **zero deletions in the whole history**, and `requesty.ts` living for 2 days. The deduplicated identity-literal count of all twelve repositories **ends higher than it started**; five repositories are monotonically non-decreasing throughout; and the curve for the repository with the longest history **never falls once in thirty-eight months**.
**Three hard results for use elsewhere**: the magnitude of false deletions is measured (a naive `--diff-filter=D` gives ≥45 false deletions for goose and ≥79 for cline, all cross-crate moves); **real deletions exist too and must not be dismissed as artifacts** (opencode's five real deletions are all in media generation, where a whole capability was cut; **real deletions on the chat and wire side are 0**; and the only genuine retirement mechanism reads verbatim *"rm interleaved thinking filter for certain kimi k2 thinking model providers that were bugged"* → **the provider fixed it themselves**); and **anti-consolidation refactors do exist** (verbatim *"give named providers dedicated modules"*, deleting 2 shared modules and adding 5 provider-naming ones, net +3).
**Two weaknesses it reports honestly about itself**: the automatic labels misclassify about half of 40 random samples (taking documentation links and JSON-Schema version URLs for identity literals), with one annotator and no agreement coefficient; and **the true consolidation count is only a lower bound, with no upper bound established**.
**The paywalled paper was obtained, and it is a methodological source rather than a threat**: the full text of *Is Removal Really Removal?*: twenty to fifty per cent of SATD comments vanish incidentally when a whole class or method is deleted, only about 8% of removals are acknowledged in the commit message, and only 4.6% can be linked to a defect fix. **→ Not yet started.**

### D10 / D11 / D12
**D10**'s prerequisite action (withdrawing the verdict that "one qualitative statement from Chen counts as taking it") is done; 🔴 **but another paper (2604.08906, ASE'26) was later found to have connected a fix to the test shipped with it**, connected on **existence**, so Paper ② can only speak to **scope**. **→ Paper ②.**
**D11** ran once the instrument was right (see the first row of §16). **→ Paper ①, second leg.**
**D12**'s data blocker is cleared. **→ Paper ③.**

## 19. Stage Two: How That "Genuine Contradiction" Was Resolved

**The contradiction at the time**: D4 shares the same mechanism with D1 and D7, **but they do not share a counting base** → under the merging criteria of the time they should not be merged and could only serve as the security-side reference; **while the largest finding of that same round was precisely "the mechanism recurs across three layers", which is exactly what requires putting the three layers in one paper**. The conclusion then was "this roadmap will not settle this".

**The resolution**: raise the unit of analysis to that code path. Paper ①'s three legs share the unit **(bug, the write path that caused the damage)**, with **each leg carrying its own counting base**, so "recurrence across layers" becomes three research questions in one paper rather than three papers each reporting one layer.
**What was given up at the same time**: D4 no longer squeezes in as "the fourth layer", because its counting base is security fixes, which is not Paper ①'s, so it went to Paper ② (merged with D10, because those two have the same outcome variable: where the value set of that test comes from).
**→ This record is worth keeping, because it is the only instance of the sentence "the basis for merging is the evidence, not whether the titles look alike".**

**Four things that emerged from comparing across directions at the time, three of which still hold**:
1. **Three directions independently hit the same mechanism** (wire fields: one file per provider, one identity per line; security policy: the same policy giving different verdicts on several paths; security guards: a list of exactly two items): three agents knew nothing of each other, each gathered its own evidence, and the results collided. D8 later added a fourth layer (undo's captured set is also enumerated by tool: 4 declared tools + one `sed -i`, with no structural criterion for "a write happened").
2. **Two directions independently found the same data contamination** (claude-code's 2.0.55) → independent reproduction makes it more credible rather than less.
3. **One shared operational constraint**: per-version downloads exist only for last-week, so the curve cannot be reconstructed retrospectively → now handled (§4 item 7).
4. 🔴 **The fourth is already partly invalid**: at the time "the hardest objection to all five directions was only weakened, never resolved", **and after this round at least two have changed**: D9's ("you counted consolidation commits yourself, doesn't the premise collapse") is **resolved** (the claim changed, and the new claim is stronger); and Paper ②'s ("isn't this patch coverage repainted") **now has a criterion and a counterexample**: coverage asks about control flow while this study asks where the set inside the assertion expression comes from, and **when the quantifier's value set is given by the data structures of the code under test, coverage is always full and the assertion's range is identical to the guard's range**; the counterexample is that fix with 100% patch coverage whose list was missing an entry two months later.

## 20. The Reading Backlog: Current State

| Original item | Status |
|---|---|
| Paixão 2610.37332 | Read (**the reading-level label is inconsistent, see §21**). **The whole instrument is already published** → D1/D5 have to write it as "reusing a published instrument"; **it also presses on a corner of D9** (verbatim *"Execution policy text … did not shrink between any agent's earliest and latest captured releases"*) → D9 has to state the difference: that is the text layer captured at run time, while D9 is the code layer in version history. **What it does not cover**: per-version install share is untouched (each release is run once, and the counting base is the number of releases rather than installs); and configuration space size is actively ruled out in its threats section (verbatim *"does not capture variation from user customization, alternative model choices, or later interactions"*) |
| Bailey & Cadar ICST'25 | Read in full. **The title is *Code, Test, and Coverage Evolution in Mature Software Systems*** (not a redo of Covrig as recorded); **LBC = "Lost Baseline Coverage"**; the author is **Thomas** Bailey. It never lines up the assertion's range with the fix's range of change → Paper ②'s outcome variable cannot be produced by its instrument. Citable: *"even when overall coverage is high, code changes are often poorly tested."* ⚠️ But "test adequacy repainted" is **only weakened**: it supplies a ready-made computable reference |
| Hilton et al. 2018 | ✅ Read in full. **It draws its own boundary** (verbatim *"without attempting to understand the nature of the change as a bug fix or new feature."*). Usable comparison numbers: changes touching source only 32% / touching both 30% / touching tests only 9% / touching neither 29% (at file level, with no bearing on assertion content) |
| CSA 2026-11-26 note | Read. Confirmed to be *"When 'Yes' Rewrites the Rules: Coding-Agent Authorization Drift"*, CSA Labs. What it classifies is **who may write the rules**, not which layers a rule is read out of; "default behavior on absence" has zero coverage. ⚠️ **But "rules have no provenance" is already named by it verbatim as *"the most consequential long-term finding"*** → **it must not be presented as our own finding**. It is a second-hand survey and carries its own "AI-assisted, not reviewed by CSA" declaration |
| CSA 2026-11-08 *"Approved Once, Leaked Forever"* | ✅ The survey has been read (a documentation comparison of 16 agents, verbatim *"reviewed the documentation of 16 coding agents"*; Claude Code *"was the only one confirmed to save the full approved command in a project file by default"*). **It reads documentation rather than source, and it measures where rules are written rather than who reads them, the opposite direction from D3.** 🔴 **The body of the original Apiiro blog post it paraphrases is still not obtained**, so it is recorded as second-hand |
| 2611.39113 (MCP repository fixes) | ✅ Read (**the reading-level label is inconsistent, see §21**). It **changed one of Paper ③'s claims** (we may no longer say "the first to report the screening process behind an admission rule"); it gives Paper ① *"Removing the symptom instead of repairing the behavior."*; and it gives Paper ② that passage on the retention check |
| Zampetti MSR'18 / Bazrafshan ICSM'13 | The first ✅ has been obtained in full and became a methodological source for D9; the second is still only an abstract |
| Fei et al. 2611.32195 and three others | 🔴 **Still unread** (the CSA numbers are all second-hand) |
| The full text of that zero-trust design | 🔴 **Still unread** (currently an abstract plus section headings), blocking D3 |
| D5's five classics (Chinthanet / Decan / Yasmin / Kula / da Costa) | 🔴 **Read by a sub-investigation, not re-checked by me**, labelled "not read by me"; D5 has to read them itself before writing |
| D3's line numbers for cline / kilocode / qwen-code | 🔴 **Paraphrased by a sub-agent, not re-checked by me** |
| UndoBench 2610.05622 / 2611.14654 / StateWise 2610.05241 | ✅ All three read in full (Paper ①, appendix C) |
| MCPTox | ✅ Read in full (four second-hand numbers are wrong, see the leads section of §11) |
| 🔒 That qwen-code folder-trust item | **Internal only**, must not be written into any external document; using it requires responsible disclosure first and is your decision |

## 21. A Lesson About Collaboration, and How It Is Still Happening Today

What was recorded at the time: one agent warned four times in a row that "the number for D3 in the README is 93 and it is out of date", while the README had long since been updated to 173, **and what it was reading was a cached copy from its first read**.
→ **In collaboration over shared files between agents, "what I read" and "what the file is now" can differ. Numerical consistency across agents cannot rest on reminding each other; it can only rest on a single source plus rereading every time.**

**Today's instance of the same shape (found in this round's verification, not yet resolved)**:

| This paper | Where it is written as what | And elsewhere as what |
|---|---|---|
| `2610.37332` (Paixão) | Historical record: "read in full" | Paper ⑤: "read to a judgeable level (the sections on the carrying unit, the outcome variable, the reference standard, and the counting base read verbatim in full, plus an exhaustive keyword search of the whole text), **and this paper therefore records it as ◐, not as full text**" |
| `2607.03691` (Sghaier) | Map: "read in full on 2026-12-11 (46 pages)" | Paper ⑤: as above, recorded as ◐ |
| `2611.39113` | Paper ①, appendix C: "full text"; Paper ③: "full text" | Paper ②: "◐ judgeable level"; Paper ④: "read to a judgeable level" |

> **This is not a matter of style.** The reading level is the direct object of this project's acceptance condition 1 and prohibition 5, and it decides whether a row in a comparison table may be marked with a cross. **The papers need a single source**: the records in `10-literature/` should govern, and each paper should cite rather than re-record.
