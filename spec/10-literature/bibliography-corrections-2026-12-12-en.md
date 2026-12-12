# Bibliography correction list (must be unified before the master bibliography is assembled)

2026-12-12. Source: first-hand full-text verification by the three sub-investigations D10 / D11 / D12. **Every item was checked against the original text or the official PDF; none of them is a search result.**

| # | What we had recorded | After first-hand verification | Where it matters |
|---|---|---|---|
| 1 | *"Works For Me! Characterizing Non-reproducible Bug Reports"* = **ICSM 2014** | **MSR 2014** | D12 related work; anywhere the share of non-reproducible reports is cited |
| 2 | Treating *"Works For Me! Characterizing Non-reproducible Bug Reports"* and *"Works for Me! Cannot Reproduce"* as the same paper | **They are two papers**: the former is Erfani Joorabchi, Mirzaaghaei, Mesbah (**MSR 2014**, denominator 188,319); the latter is **Rahman et al. EMSE 2022** (576 reports, 11 factors) | Same as above |
| 3 | Bailey & Cadar ICST'25 described with a title taken from the Covrig redo | The real title is ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade*** | D4 §4 and the appendix; D10 related work |
| 4 | Tangent's (2608.08413) annotated corpus "comes from **164** repositories" | **164 is the output of Phase 3**; after the Phase 4 filter the final annotated corpus is **12 projects** (Table 1 lists them one by one, and **not one of them is a T1 coding agent**). Also: Phase 4 has one more gate that we had failed to record — ***"at least 20 test modules"*** | D4 / D10; anywhere Tangent's corpus size is cited |
| 5 | Hapuarachchi 2611.27090's outcome distribution "**19 / 54 / 45**" | Verbatim it is ***"19 describe the mechanism recovering the run, 54 partial recovery, 45 failure and 10 are unclear"*** — **the 10 unclear cases were dropped**; and the paper itself states *"This outcome distribution should not be read as a failure rate."* | ROADMAP §4·16, D8 §6 and the appendix, the five recovery-paper records (**all three places have been fixed**) |
| 6 | Citing 2611.40089's *"which version of the state is real?"* to support "the conversation layer vs. the file layer diverge" | That passage is about **two views of the conversation** (after a restart the newer session was gone and an old checkpoint came back with a Continue button, while *"the later, completed work remained in the **saved transcript on disk**"*). **The sentence that does support that dividing line is a different one** (§6.3 *"separate restoring the conversation from restoring the workspace"*), **and that sentence holds** | The five recovery-paper records (**fixed**); D8 §6; D11 |

## One methodological lesson

**Items 4 and 5 are both "we passed a number along, and the retelling lost a qualifier"**: 164 lost "this is an intermediate product", and 19/54/45 lost the fourth cell.
**Item 6 is "we used a quotation to support a claim it does not support."**

> **The rule the three kinds of error add up to: when you cite a number, you must record at the same time which step's output it is, whether its categories are exhaustive, and what its original sentence is carrying in the argument.**

---

## Correction 7 (appended 2026-12-12): the reading level of two papers was recorded wrongly

| Paper | Original record | After correction |
|---|---|---|
| `2610.37332` (Paixão) | "read in full" | **◐ sampled to the point where a judgment could be made** — the sections on the carrier unit, the outcome variable, the reference standard and the counting basis were read verbatim, plus an exhaustive keyword search over the full text. **This is not a cover-to-cover reading.** |
| `2607.03691` (Sghaier, TOSEM) | "read in full on 2026-12-11 (46 pages)" | **◐ sampled to the point where a judgment could be made**, same as above |

**How it was found**: while writing Paper ⑤ we went back to check the evidence record, and found that the record says "sampled reading of designated sections + keyword grep", whereas D1's comparison table had filled it in as "read in full".

**Knock-on effects, already fixed**:
- the two rows in the comparison table of `06-next-wave/D1-v2-paper-shaped.md`, plus the reading-level annotations in `D9-v2-paper-shaped.md` and `D9-special-cases-accrete.md`;
- **two pieces of word-frequency corroborating evidence have to be downgraded** — since this was not a cover-to-cover reading, we cannot say "zero hits in the full text". D1's "Paixão: zero hits for `models.dev` in the full text" and D5's "Paixão's full text does not contain models.dev" have each been given the qualifier "within the reach of the sampled sections plus keyword search, not a cover-to-cover reading".

**This item is itself an instance of that very rule**: saying "someone has already done it" counts only on the full text, and **our own ledger will also record a sampled reading as a reading in full**. So a reading-level annotation must be checked back against the evidence record; it must not be copied from the previous document.

**To do**: a full-text re-reading of these two papers has been added to the not-yet-obtained list. Until that re-reading happens, every occupancy verdict that depends on them can only be recorded as "pending verification".

---

## Correction eight (added 2026-12-12): the defect behind correction seven has five more instances in `10-literature/`, each now downgraded

The rule laid down by correction seven (**a reading-level annotation must be checked back against the evidence record, and "zero hits in the full text" may only be said of a cover-to-cover reading**) turned up five more instances of the same kind in this directory. **All were handled under "downgrade only"; not one was raised.**

| File | As recorded | After the fix | Why |
|---|---|---|---|
| `fulltext-reading-three-colliders-2026-12-11.md`, header | **One** blanket "first-hand reading in full" for all three papers | **Annotated per paper**: Chen ◐ (RQ1/RQ2 per-class definitions not read closely), **Sghaier `2607.03691` ◐ sampled to the point where a judgment could be made** (consistent with correction seven), Rahman ✅ read in full | The header contradicted the file's own §5, "what was not done this round" |
| same file, added Tangent section `2608.08413` | No level recorded | ⚠️ **To verify** — that section's content comes from the first-hand re-check in the D10 sub-investigation, not from a read-through this round | Missing level record |
| `fulltext-backlog-2026-12-11.md`, debt 3 (Paixão `2610.37332`) | "**Read in full**" + section list | **◐ sampled to the point where a judgment could be made**; both "zero hits in the full text" statements given the qualifier | **This is one of the two papers correction seven names**, and the record in this directory had not followed it down |
| `fulltext-weng-2610.24545-*.md`, header | "**Read in full** (14,686 words; §3, §4.2–4.4, §5, §6 all read verbatim)" | **◐ full extracted text in hand; what was read verbatim is the sections listed** (§1/§2/§4.1 not listed); every 0-count given "as far as this round's search reached; recall unknown" | The parenthesis itself narrows the scope to a few sections while the label says "in full"; **and its §3 table and §5 conclusion are load-bearing on thirteen words' worth of 0-counts** |
| `fulltext-rahman-2609.22610-*.md`, header | "**Read in full** (15,583 words; §4, §5.3, §6.1, §7.2, §8 all read verbatim)" | Same as above (§1–§3, §5.1–5.2, §6.2+ not listed); the 0-counts in §3③ given the same qualifier | **The third instance, newly found this round**; the same template as weng |
| `fulltext-five-recovery-papers-D8-2026-12-12.md` | Lead-in "read in full **or sampled reading at full-text level**" vs. all five table rows at **✅ read in full** | **The weaker statement in the lead-in governs**; ⚠️ to verify which row; §0's 0-counts given the qualifier | Two scopes in the same file; undecidable this round; **under downgrade-only, the lead-in's hedge is not deleted** |

**Two methodological consequences**:
1. **"Read in full + a parenthesis listing only a few sections" is a template that recurs, and it systematically records a sampled reading as a reading in full.** Three instances this round (Paixão / Weng / Rahman) share the shape. **From now on, whenever a level label carries a parenthesised list of sections, the label must read "what was read verbatim is the sections listed", never "in full".**
2. **The qualifier for zero hits is standardised as**: *as far as this round's search reached; recall unknown*. **Plus one more**: if the paper's level is a sampled reading, it must also state that **this was not a cover-to-cover reading**. In this directory, §1.5 and §3.6 of `fulltext-three-blocking-papers-2026-12-12.md` are already the correct model ("the recall of this round's search is unknown" + "the word-frequency zero hits are recorded on this one line only, and the verdict does not rest on them"); the other files are aligned to it.
