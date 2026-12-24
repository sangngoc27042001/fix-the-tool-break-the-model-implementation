# Read in full: Weng et al. 2610.24545 — the two prohibitions hold, and it occupies far more than those two

**What was read**: `arXiv:2610.24545v1` · *When Code Becomes an LLM Call: An Empirical Study of Call-Site Contracts in Agentic Systems*
**Authors**: Shihao Weng, Longtian Wang (co-first authors), Yang Feng, Mingfei Cheng, Jia Liu, Chao Shen, **He Ye (UCL), Federica Sarro (UCL)**, Xiaofei Xie (SMU)
**Reading level** (rewritten 2026-12-12, **downgrade only**): **◐ the full extracted text was in hand (14,686 words), but what was read verbatim is the sections listed** — **§3 design, §4.2–4.4, §5 implications, §6 threats read verbatim**; **§1, §2 and §4.1 are not on that list and this record does not claim they were read.**
**Local copy**: `/private/tmp/.../scratchpad/weng/full.txt` (session directory, not persistent)

> 🔴 **Scope of the "zero hits in the full text" counts (added 2026-12-12, applies to every 0-count in this file)**: this used to say "read in full" while the parenthesis listed only a few sections — **so a reader cannot tell whether those zeros mean "grep was run over the entire extracted text" or "they were not seen in the few sections read verbatim". The evidential strength of the two differs by an order of magnitude.**
> **No re-check was possible this round** (the local copy was in a session directory and no longer exists). ⚠️ **To verify: were the keyword searches in the §3 table and §5 run over all 14,686 words of extracted text, or only over the sections read verbatim?**
> **Until that is re-checked, every "0 occurrences" in this file is to be read with the qualifier from the seventh correction: *as far as this round's search reached; recall unknown*.** Under this project's table-3 rule 2, counts of this kind **may serve only as side evidence and may not enter the body text**; this file's occupancy verdict is load-bearing on §1's scale/method and §2's verbatim quotations, and rests on no zero count.

> **The conclusion is the opposite of the D6 case.** The result of this full-text verification is that **the occupancy is far larger than what I had recorded** —
> **I had recorded only "two prohibitions" (fail-open, sibling paths). In fact what it occupies is D7's main claim sentence itself.**

---

## 1. Its scale and method (this has to be seen clearly)

| | |
|---|---|
| **Corpus** | **496 LLM call sites / 40 open-source agentic systems / 13.4 MLOC / four languages / six task domains**, with **one commit** taken per system |
| **System list** | OpenCode, Codex, Gemini CLI, OpenHands, Cline, Open Interpreter, Aider, CodeWhale, Continue, Qwen Code, Grok Build, Prime Agent, SWE-agent, Devika, Plandex, UI-TARS Desktop, Skyvern, Agent S, Magentic-UI, UFO, DeerFlow, GPT Researcher, RD-Agent, OpenManus, Goose, AgenticSeek, XAgent, OpenClaw, Nanobot, Khoj, OpenAgent, Strix, PentAGI, JARVIS, STORM… — **a near-superset of D7's 12 harnesses** |
| **Method** | Double-blind double contract: the `expected contract` is reverse-engineered from the functional description by an agent that **never looks at the code**; the `implemented contract` is extracted from the code by another agent that **never looks at the expected one**; the two are then compared |
| **Manual effort** | **17,428 manual judgments**, verified step by step by three reviewers, **Gwet's AC1 0.91–0.99** |
| **Runtime validation** | **Present.** Stage III: **114 gaps** fall on threat chains → **60 mechanisms** → of which **38 genuinely trigger at runtime** (the denominator is 60, not 114), while **one small code-level fix blocks all 38**.<br>⚠️ **One step of the chain is missing (checked 2026-12-12)**: **this record did not transcribe the aggregation rule for the step from 114 gaps to 60 mechanisms**, so **the denominator of 38 cannot be traced back to 114**. The most likely reading is "several gaps compose one threat mechanism", **but that is an inference.** ⚠️ **To verify: how does 114 → 60 aggregate (deduplication? merging by threat chain? or another subsetting criterion)?** **Until that is re-checked, cite only "38 of 60 mechanisms trigger"; do not write "38 of 114 gaps trigger" or any ratio with 114 as the denominator.** |
| **Dataset** | 496 call sites / 917 typed outputs / 5,017 implemented + 2,699 expected constraints, with source-code evidence and reviewer records |

## 2. 🔴 What it occupies (verbatim)

### ① D7's main claim sentence — this is its own central result

> **"The distance between 82% and 5.3% is the central result of this study."**
> **"A metric that counts guards would call these systems safe; a contract-level analysis shows that almost none of their call sites are."**
> **Finding 6**: *"82% of call sites check in code before and after the call, yet only 5.3% satisfy their whole expected contract, and the median call site satisfies one third."*
> **Implications for researchers (1)**: *"**Measure adequacy, not presence. Guard counts are a poor proxy for protection.**"*

**D7's main claim sentence is "refuting the idea that a guard is either implemented or not". That is exactly the sentence above, measured over 496 call sites, with runtime validation.**

### ② fail-open — the prohibition holds, and he does it thoroughly

Pattern 7 **"Fail-open handling"**: *invalid reply rejected → default taken*, **146 gaps / 128 sites / 30 systems**.
**Finding 7**: *"fail-open handling alone accounts for 44% of the conflicting verdicts."*
With a full **Figure 9** devoted to a Gemini CLI case: **five of the policy enforcer's six return paths let the call through**, verbatim *"the model is asked the right question, and the program does not enforce the answer"*.

### ③ Missed sibling paths — the prohibition holds, and he even writes up the specific phenomenon of "the fix missed a sibling"

Pattern 10 **"Path-dependent check"**: *checked on all paths → main path only*, **101 gaps / 81 sites / 28 systems** (**the 101/81/28 I had recorded is accurate**).
And §5 implication (5), verbatim:

> *"(5) **Fail closed on every path and honor every verdict.** Gemini CLI turns every failure of its policy check into an approval, skyvern computes a denial that its dispatch code never reads, and **an earlier fix in gpt-researcher sanitized two renderers and missed the third**. **Enforcing the contract closes such sibling paths together** (Saltzer and Schroeder, 1975)."*

→ **For the phenomenon "one fix patched two places and missed a third sibling path", he has the case, the figure, and a citation to Saltzer & Schroeder.**

### ④ The conceptual layer of "the guard covers only some of the values"

*"Partial coverage is the most common gap (39%)... **In most gaps, the program does check the property, but only for some values, conditions, or paths.**"*
→ **For the concept "the guard's scope is narrower than the range it needs to cover", he already has it as the largest class of gap.**

### ⑤ Runtime validation: he has it, D7 does not

In the earlier records, "D3/D7/D8 have zero runtime validation" was listed by two reviewers as the largest open risk. **Weng did it**, and in the closed-loop form of "the fix blocks all 38". **This turns D7's absence from "nobody has done it" into "there is a reference point and we do not have it".**

## 3. ✅ What it does **not** do (this is the honest remainder, not a way out for D7)

| D7's element | Hits in Weng (**as far as this round's search reached; recall unknown** — scope at the head of this file) | Note |
|---|---|---|
| **An externally fixed denominator** | — | His reference is a **reverse-engineered expected contract**, and his own construct threat concedes verbatim: *"The expected contract is a **normative reconstruction**, so other analysts might admit slightly different constraints."* D7's reference is **the boundary of a dangerous family as fixed by upstream vendor documentation** — the two oracles are not of the same kind |
| **Cross-system set comparison** | `cross-system` 0 occurrences, `subset` 0 occurrences | He reports a per-system gap rate (33%–85%, median 64%), and **never intersects the set A covers with the set B covers**. "Neither vendor's set is a subset of the other" is **structurally impossible to produce** in his design — his expected contract is per call site, not per dangerous family |
| **The time dimension** | `longitudinal` 0, `over time` 0, `commit history` 0; his own statement, *"analyzed at **one commit each**"* | **He is a snapshot.** D7's cumulative narrative (the third item added two months later, that function still at two items today, the list copied three times over, the flag disappearing from production code and surviving only in the tests) is **entirely outside his design** |
| **The parameter structure a tool declares about itself** | `inputSchema` **0 occurrences**, `input schema` **0 occurrences** | D7's item "goose `security/`, seven files, 3,290 lines, not once referencing `inputSchema`" is **not something he measured** |
| **The form of the hard-coded list itself** | `hardcoded` 0, `hard-coded` 0, `denylist` 0, `git config` 0, `upstream` 0 | The **form** "the guard writes its criterion as a list", and its **upstream boundary**, are not his instrument |
| **Unit of analysis** | — | His unit is strictly confined to the LLM call site: *"a location in the code where the program builds a request, calls a model, and acts on the reply"*. D7's guards (mandatory hardening added to every git invocation, the egress review in `security/`) are **not at LLM call sites**, they are on the tool execution path |
| **Undo / snapshot** | `snapshot` **0**, `undo` **0**, `rollback` **0**, `revert` **0** | ⭐ **He does not touch D8's territory at all → the paired D7+D8 measurement is not occupied by him** (see below) |

## 4. The verdict on D7

**The two prohibitions: they hold, and are upgraded to "verified against the full text".** We must not call fail-open a new finding, and must not call missed sibling paths a new finding — **and these two were previously only "prohibitions"; they now have to become objects of direct comparison in related work.**

**And the real problem is bigger than the two prohibitions:**

> **Weng occupies D7's main claim sentence.** The sentence "having a guard ≠ being guarded" is something he measured across 40 systems and 496 call sites, with 17,428 manual judgments, AC1 0.91–0.99, 38 runtime triggers plus a fix closing the loop, and with He Ye and Federica Sarro of UCL among the authors. **This is a paper that will land at a top venue.**

**With D7 written as it currently is, Criterion 2 does not hold.**

### What is left — and why I cannot judge it alone

With the occupied part removed, D7's remainder is a claim of a **different kind**, not a shrunken version of the original claim:

> **On a dangerous family whose boundary is fixed by upstream documentation, the sets of entries that twelve harnesses guard are pairwise unequal (sizes 1 to 37), and the sets of two major vendors are not subsets of each other (difference sets of 5 and 4) — and this argument requires constructing no exploit, requires no model, and requires no reverse-engineered oracle.**

This remainder is **stronger** than Weng on three counts, not merely different:
1. **The denominator is external and enumerable** (vendor documentation), whereas Weng's construct threat concedes that his reference is a normative reconstruction;
2. **No exploit and no model are needed** — whereas Weng's trigger test states of itself *"use one substitute model and at most ten framings, so they show that a mechanism **can** trigger, not how often"*;
3. **The conclusion can be refuted by the vendor documentation**; falsifiability lands on the documentation, not on an LLM-reconstructed contract.

**But it is at the same time substantially smaller than D7's current writing**, and the whole framing of D7 §1–§3 (the guard is a list → each fix can only fill in one cell) is now Weng's territory.

> ⛔ **Under this round's hard rules, whether "D7 minus Weng" is "a better claim" or "a forbidden narrowing" must be decided jointly by the three parties and cannot be decided by me alone — and I have an incentive to decide it is the former, which is all the more reason it should not be me who decides.**

## 5. Effect on merging D7+D8 (this one is positive)

**`snapshot` / `undo` / `rollback` / `revert` each occur 0 times in Weng (as far as this round's search reached; recall unknown — scope at the head of this file).**
⚠️ This item is side evidence. **What is load-bearing is the constructional reason**: his unit of analysis is the LLM call site (*"a location in the code where the program builds a request, calls a model, and acts on the reply"*, see the last row of the §3 table), and **"can this be undone after execution" does not live on that unit** — this does not depend on any zero count.

→ agy says D7+D8 is "the only merge with any increment" (aligning guard coverage with undo capture along the same operation path, and measuring the paths that neither covers).
→ **This paired measurement is not occupied by Weng.** What he measures is the contract before and after an LLM call; **"can it be undone after execution" is entirely outside his unit.**

## 6. The lesson from the two follow-up readings taken together

| | D6 (Rahman) | D7 (Weng) |
|---|---|---|
| Basis of the original verdict | abstract plus introduction | sampled reading of Tables 6/7, Fig.9, Findings 7–9 |
| Result of full-text verification | **occupancy does not hold, the kill is void** | **occupancy holds, and is far larger than recorded** |

> **Errors in both directions actually happened, within the same batch of verdicts on the same day.**
> **This shows that "always read the full text" is not a conservative rule — it is the only thing that makes an occupancy verdict credible, and it will both save a direction and kill one.**
