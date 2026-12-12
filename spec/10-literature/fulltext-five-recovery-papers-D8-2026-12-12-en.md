# Read in full: the five papers bearing on D8's occupancy — claim one is fully occupied, the main result is untouched

2026-12-12. **Item 3 of the follow-up full-text reading list** (original record: three read as abstract only, two with the level not recorded). **All five have now been brought up to read in full or to sampled reading at full-text level.**

> 🔴 ⚠️ **The lead-in and the table below disagree, and this round could not decide between them (checked 2026-12-12).** The lead-in hedges with "read in full **or sampled reading at full-text level**", while all five rows of the "Current level" column say **✅ read in full**; only one of the two can be right.
> **Result of the re-check: it could not be determined which row.** This file has no "what I did not read" section, and all five papers are reported with deep figures (in the §2 table: 150 executable cases / 83.54% vs 46.72% / 51%→66% vs 50%→44% / 536 tools × 20 servers / 1,161→106→30), **so there is no way to tell which one reached only sampled reading**; the full-text copies used for evidence no longer exist, so no re-check is possible.
> **Handled under the rule "levels may only go down, never up"**: **the weaker statement in the lead-in governs**, and the ✅ marks in the table below may not be cited as "all five were read through". Neither is the lead-in's hedge deleted (that would raise the overall level by one notch), nor is any row downgraded on a guess.
> ⚠️ **To verify: is one (or more) of the five only at "sampled reading at full-text level"? Which one?** Until that is re-checked, **every 0-count in §0 is to be read as "as far as this round's search reached; recall unknown"**, and serves only as side evidence.

| arXiv | Title | Original level | Current level (⚠️ see the scope note above) |
|---|---|---|---|
| **2610.05622** | *UndoBench: Separating Task Competence from Recovery Capability in Tool-Using AI Agents* | abstract only | ✅ read in full |
| **2610.05241** | *StateWise: Diagnosing and Repairing Persistent Operational State Before Agent Actions* (Zhejiang Univ. + XJTU, Shouling Ji) | abstract only | ✅ read in full |
| **2611.14654** | *Cleaning an Agent's History Hurts When the World Still Holds the Error* | abstract only | ✅ read in full |
| **2611.22075** | *Can You Undo It? Reversibility Classes for AI Agent Actions* (Two Much Labs, Singapore, **research preprint**) | level not recorded | ✅ read in full |
| **2611.40089** | *Losing and Reclaiming Control: How People Describe Control Breakdowns in Public AI Coding-Agent Incidents* | level not recorded | ✅ read in full |

---

## 0. One hard count across the five papers (verified first-hand)

Each element of D8 was searched for across the five papers (**as far as this round's search reached; recall unknown** — level scope in the ⚠️ at the head of this file):

| Element of D8 | 05241 | 05622 | 14654 | 22075 | 40089 |
|---|---|---|---|---|---|
| **`asymmetr` (asymmetry)** | **0** | **0** | **0** | **0** | **0** |
| **`migrat` (migration)** | **0** | 6 ⚠️ | **0** | **0** | **0** |
| `ignored by git` / `gitignore` | **0** | **0** | **0** | **0** | **0** |
| `snapshot` | 0 | 1 | 4 | 4 | 5 |
| `undo` | 0 | 62 | 2 | 12 | 6 |

⚠️ **UndoBench's 6 hits on `migration` are all "DB schema migration" as one of its benchmark tasks** (RB-DB-004 and the like), **not a migration the harness writes for its own on-disk state.** Verified first-hand.

> **The word "asymmetry", and this measurement, do not occur even once across the five papers.**

---

## 1. 🔴 D8's claim one is fully occupied — by four papers, not one

The original record attributed it only to 2611.27090. **In fact four papers each say the same thing independently:**

| Source | Verbatim |
|---|---|
| **2611.27090** (already read in full earlier) | *"No harness or runtime exposes semantic inverse actions"*; M4 finds 36 of 38 real systems at L0 and **0 at L4**.<br>🔴 **2026-12-12 numerical correction**: its four-way outcome breakdown is, verbatim, *"19 describe the mechanism recovering the run, 54 partial recovery, 45 failure and **10 are unclear**"* — **this project recorded it as "19/54/45" in three places and dropped those 10 unclear; citations must be completed.**<br>⚠️ **The denominator is not pinned down (checked 2026-12-12)**: 19 + 54 + 45 + 10 = **128**, and **this record never gives the denominator of 128** (128 of what? reports? events? recovery attempts?). The M4 result in the same paper uses a different denominator — **38 real systems** (36 at L0, 0 at L4). **The two denominators appear side by side and this record does not distinguish them.** ⚠️ **To verify: what is the unit of analysis and the population behind 128, and how does it relate to the 38 real systems?** **When citing 19/54/45/10, its own denominator must be stated; 38 must not be borrowed, and the four classes must not be turned into percentages.** Note also the paper's own statement: *"This outcome distribution should not be read as a failure rate."*<br>⭐ **And one point where it is stronger than our original record (newly extracted this round)**: the introduction says, verbatim, *"An Aider user ran /undo on a bad edit and **lost their own uncommitted work with it**"* and *"A Kilo Code user found that revert undid the main agent's edits but not its sub-agents'"*, and sums up: *"**In each case a recovery mechanism did exactly what it was built for, on real work, and the user still lost something.**"* — **"the recovery action itself causes the damage" is something it has already named, using real reports, in two of the repositories in our own corpus.** |
| **2611.22075** | Opening sentence: *"**permission to call a tool does not establish whether a mistake can be undone**"*; explicitly refuses to *"treat a restored local artifact as proof that disclosure has been undone"* |
| **2611.14654** | *"A recorded error can mislead the agent, but it is also evidence that the world has changed, and **deleting it does not undo the change**"* |
| **2611.40089** | *"seeing an action does not reveal how far it reached, **stopping the next step does not undo the last one**, and getting the system working again does not mean the person trusts its state"* |

> **Conclusion: "code can be rolled back ≠ the damage can be undone" is background, not a finding. D8 must not present it as a claim.**
> **agy is right on this point, and the situation is stronger than agy said — agy said one paper; it is actually four.**

## 2. But what each of the five papers does is not D8's main result

| Paper | Its object | Its claim | Does it occupy D8? |
|---|---|---|---|
| **StateWise** | **the agent's own memory records** (environment facts, repository policy, developer intent, task progress). Its 11 occurrences of `workspace` refer to workspace **configuration**; `persistent state` means the **records** | Proposes a framework: diagnose and repair stale records **before** an action executes; 150 executable cases, 93.3% vs 38.7% baseline | ❌ **A technique/framework paper**; what it repairs are the **records**, not files that were broken. `migrat`/`undo`/`checkpoint`/`snapshot` **0 each** |
| **UndoBench** | **enterprise API workflows** (payments, CRM, cloud provisioning, DB schema migration, cross-border remittance), 8 domains, synthetic environments | A benchmark: **task competence ≠ recovery capability** (83.54% vs CRSR 46.72%); naive retry produces duplicate external effects in 53.33% of trials; recovery is **staged** | ❌ It measures **the recovery behaviour of models/agents**; it does not read harness source code |
| **Cleaning an Agent's History** | **the receiving model** (receiver) continuing a run on AgentCE-Bench / AppWorld | A controlled experiment: the effect of editing history **depends on the world that history describes**; cleaning the record while the world still holds the error is **worse than not editing** (51%→66% vs 50%→44%; a 27-point interaction) | ❌ Its object is **the record and the model**, not the harness's remediation facilities |
| **Can You Undo It?** | **536 MCP tools / 20 MCP servers** | Proposes Reversibility Classes (R0–R4 declarative vocabulary + classifier + gatekeeper + registry) | ❌ **A mechanism paper**; its object is MCP tools, not coding-agent harnesses; it states itself that the registry entries are a **draft**, drafted with AI assistance, *"**this is not independent agreement**"*, that the experiments all use **synthetic local fixtures**, and that the work *"does not establish registry-wide accuracy, reduced production harm or general recovery reliability"* |
| **Losing and Reclaiming Control** | **1,161 public issues across Claude Code / Codex / Gemini CLI** → filtered to 106 → **30 episodes** reconstructed | An HCI framework, the "perceived control contract"; in 3 episodes hard control failed, and in **17 the control existed but the person could not see what it covered or which part enforced it** | ⚠️ **The closest of the five; see §3** |

## 3. ⚠️ 2611.40089 is a collider we had missed, and it hits both D7 and D8

**This paper's level was originally not recorded; having read it, it is the one in this batch that most deserves to be taken seriously.**

**Its impact on D7** (previously not registered at all):

- **Its opening case is Gemini CLI's deny rules**: 14 deny rules loaded, policy listing confirmed active, and the agent still deleted a branch twice — *"the rules were loaded but **not enforced for shell commands**"*.
- **A Claude Code case**: security rules placed in a project subdirectory (a documented feature), *"The rules loaded **only when the agent opened a file through one particular tool**. When the agent **edited files through shell commands instead, the rules never loaded**, and a corrupted file reached version control and backups before anyone noticed."*
- **And they checked the source**: *"For the two open-source products, we checked several mechanisms against source code and merged fixes."*

→ **"the guard takes effect only on the editing tools it was declared on, and the shell bypasses it" — this paper has instances, coding, and source-code verification for that phenomenon.** This is a **second occupant** of D7, beside Weng.

**But it closes one door on itself, and that door is exactly where D7's residue sits:**
> *"This is an **exploratory analysis of a purposive sample**; the counts describe these episodes, **not how often such failures occur**."*
> *"We **do not claim** the first taxonomy of agent failure or the first evidence that agents violate constraints."*

→ **It has no denominator, and it says so explicitly.** D7's residue — "a dangerous family whose boundary is fixed by upstream documentation + twelve sets that are pairwise unequal" — is precisely a denominator argument.

**Its impact on D8**:
- *"the person's question was not 'how do I undo this?' but **'which version of the state is real?'**"*
  🔴 **2026-12-12 correction (verified first-hand by the D11 sub-investigation)**: this passage is about the divergence **between two views of the conversation** — the situation in the original is *"After two restarts, the newer conversation was gone and an old checkpoint reappeared with a Continue button"*, contrasted with *"the later, completed work remained in the **saved transcript on disk**"*. **It is not "conversation vs workspace."** Anywhere this was cited to support "the conversation layer and the file layer diverge" must be restated — what supports that dividing line is **a different sentence** (§6.3 *"separate restoring the conversation from restoring the workspace"*), **and that sentence does hold**.
- *"even a merged fix left already-stuck histories **without a supported repair**"* — close to D8's "19 of 20 fixes repair only the cause", but **a single case family, qualitative**.
- Recovery-burden coding: moderate 11 / high 5 / extreme 2 / low 1 / not recorded 11.

**⭐ And it has one point that helps D8 instead**: one of its design recommendations, verbatim —
> *"A recovery interface should ... **separate restoring the conversation from restoring the workspace** or any outside system."*

→ **The dividing line between "the harness's own state" and "the user's workspace" is not one D8 drew to make its numbers look good** — an independent HCI study put the same dividing line forward as a design recommendation. **This answers head-on half of agy's objection that we "narrowed to the workspace by excluding settings.json"**: the dividing line has external support.

## 4. The verdict on D8

| Criterion | After re-judgment |
|---|---|
| **1 the problem matters** | ⚠️ **The claim must be replaced.** "Code can be rolled back ≠ the damage can be undone" is **background** (four papers already occupy it). D8's claim can only be **the asymmetry itself**: harnesses have built complete migration and repair facilities for their own on-disk state and have built nothing for what they broke inside the user's workspace — **and the difference between the two sides is not in capability, nor in willingness, but in the record** |
| **2 the gap** | ✅ **The main result is not occupied (verified this round on all five full texts).** `asymmetr` is 0 in all five; nobody has done a census of harnesses migrating their own state (the 6 hits on `migrat` are UndoBench's benchmark tasks); `gitignore`/`ignored by git` is 0 in all five → nobody has touched the excluded-files layer; nobody has done the independent evidence line of whether remediation code appears in fix PRs; nobody has done the rejected-remediation-PR line |
| **3 measurability** | Already done (273/0 is an exhaustive check) |
| **4 motivation** | Strong, and **one external support has been added**: 2611.40089 independently writes "restoring the conversation" and "restoring the workspace" into its design recommendations as two things that must be separated |

### Response to agy's two objections (based on the full texts, not on my memory)

| agy's objection | After full-text verification |
|---|---|
| "'can roll back ≠ can undo the damage' is already occupied by 2611.27090" | ✅ **Holds, and is stronger — four papers, not one.** D8's original wording of criterion 1 is void |
| "the residual 273/0 does not refute the hypothesis" | ⚠️ **This is a quality judgment, left to the three-party debate.** But one thing is settled: **273/0 is not a shrunken version of claim one, it is a different measurement**, whose denominator is the migration inventory of twelve repositories, and none of the five papers touches it |
| "it only passes by excluding `settings.json` to narrow down to the 'workspace'" | ⚠️ **Partly does not hold.** D8's text did not exclude it — it **assigned** that item to the category "anything whose format is defined by the harness itself" and said so explicitly. And this dividing line has external support: 2611.40089 independently proposes *"separate restoring the conversation from restoring the workspace"*. **That said, the rhetorical difference between "0 and 1" remains; 273-to-1 and 273-to-0 do not have the same narrative force, and on this point I agree with agy** |

## 5. Two new to-dos from this round of follow-up reading

1. **2611.40089 must go into the related work of both D7 and D8, and be compared head-on.** Its level was previously not registered at all, and it is D7's second occupant.
2. **D8's claim one must be rewritten as background**, citing all four papers (2611.27090 / 2611.22075 / 2611.14654 / 2611.40089).

## 6. Direction statistics across the three rounds of follow-up reading

| | Result |
|---|---|
| **D6 (Rahman)** | occupancy **does not hold** → the kill is void |
| **D7 (Weng)** | occupancy **holds and goes far beyond the original record** → criterion 2 does not hold |
| **D8 (five papers)** | claim one's occupancy **holds and is four papers, not one**; **the main result is not occupied** |

> **Three rounds, three different outcomes.** Not one of them matched the record made before the follow-up reading — **and in all three cases, it took reading the full text to find out.**
