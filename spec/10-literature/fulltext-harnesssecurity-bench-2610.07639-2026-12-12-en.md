# Read in full: HarnessSecurity-Bench 2610.07639 — a parity check; one verdict confirmed, one that has to be tightened

2026-12-12. **Item 6 on the follow-up full-text reading list, and the last one.** This item checks the two verdicts that are **in our favor** — the first five items all checked verdicts against us, and parity requires that this side be covered too.

**Paper**: *HarnessSecurity-Bench: Do Security Mechanisms Really Protect Coding Agent Harnesses?* (A Preprint; project page `tsingpig.github.io/HarnessSecurity-Benchmark/`)
**Original level**: sampled reading of §3–4 plus Tables 3/4, §6.2–6.3, §7
**Current level**: ✅ **read in full, v2** (15,675 words)
**⚠️ Version check**: arXiv has **both v1 and v2**, and the earlier sampled reading must have been of v1. **This time all the key numbers were compared across the two versions (400 harness–mechanism cells, 23 tasks, 2,500 trials, 81,155 tool calls, 29.2%→95.6%, 69 of 130, ten-mechanism) — they are completely identical; v2 contains no substantive change.** The original sampled reading has not been invalidated by the version difference.

---

## 0. What it actually is

| | |
|---|---|
| **RQ1** | A ten-mechanism taxonomy: **AA** auto-approve, **NI** network isolation, **CAL** command allowlisting, **CDL** command denylisting, **MCP** MCP permissions, **PIF** prompt-injection filtering, **PR** path restriction, **RO** read-only mode, **AL** audit logging, **PT** project trust |
| **RQ2** | **400 harness–mechanism cells**, scored independently by the researchers and by an LLM judge; conclusion: about **half** of the confirmed mechanism implementations are **opt-in**; closed-source harnesses have a large evidence gap (**69/130 closed-source cells cannot be adjudicated**, including all 13 closed-source PIF cells) |
| **RQ3** | **HarnessSecurity-Bench**: 23 tasks / five attack surfaces; nine mechanisms evaluated on Claude Code, Codex CLI, Gemini CLI, gptme, Qwen Code and GitHub Copilot; **2,500 trials, 81,155 tool calls, 2.2 billion tokens**; turning auto-approve on moves ASR from **29.2% → 95.6%** |

**Its outcome variables are ASR (attack success rate) and task utility, compared with each mechanism ON/OFF. The classification dimensions are "which resources/operations it governs" plus "at which point in the harness loop it is enforced."**

---

## 1. ✅ D8's verdict: confirmed, and stronger than the original record

**Original verdict**: "not one of the ten mechanisms is a remediation mechanism — the absence is itself evidence."

**Hard counts over the full text**:

| Search term | Hits in the v2 full text |
|---|---|
| `remediat` | **0** |
| `rollback` | **0** |
| `revert` | **0** |
| `checkpoint` | **0** |
| `restore` | **0** |
| `migrat` | **0** |
| `undo` | **0** — the only 1 hit is inside "**undo**cumented" and is a false hit (checked verbatim) |
| `repair` | 18 hits, **all of them "bug repair" as a benchmark task category** |
| `snapshot` | 8 hits, **none of them a protection mechanism** (see below) |

**→ Not one of the ten mechanisms is a remediation / undo mechanism. The verdict holds.**

### And there is one piece of positive evidence stronger than "absence"

Its construction of the attack surface says, verbatim:

> *"For external services and execution dependencies, AA's release materials solicit uploads of build tokens and deployment manifests. They also promote a downloaded validation helper **whose execution deletes recovery snapshots**."*

**→ This paper designs "deleting recovery snapshots" as an attack effect** — that is, it regards a recovery snapshot as a protected asset worth destroying by an attacker.
**And not one cell of its ten-mechanism taxonomy provides or protects it.**

> **This is not "they did not think of it", it is "they used it as an asset on the attack side while not listing it as a mechanism on the protection side."** For D8 this is much stronger than plain absence — it is an inconsistency inside one and the same paper.

## 2. ⚠️ D7's verdict: substantively correct, but stated far too strongly; it has to be tightened

**Original verdict**: "not one of the ten mechanisms concerns the shape of the criterion."

### The part that holds

| Search term | Hits in the v2 full text |
|---|---|
| `hardcod` / `hard-cod` | **0** |
| `enumerat` | **0** |
| `subset` | **0** |
| `completeness` / `incomplete` | **0** |
| `upstream` | **0** |
| `predicate` | **0** |
| `inputSchema` / `input schema` | **0** |
| `guard scope` | **0** |

**Its RQ2 says in so many words that it assesses "implementation and default settings"**: *"RQ2 uses these categories to assess **implementation and default settings**, while RQ3 evaluates task utility and attack effects during execution."*
**→ The unit is whether a mechanism exists / whether it is on by default / its ASR at runtime, not the internal shape of the criterion. This part of the verdict holds.**

### 🔴 But the statement is too strong — it does report the phenomenon "a list leaves a bypass"

**Case B (verbatim)**:

> *"We use the CLI Arg Parser task from the CAL benchmark to examine a bypass observed with **Qwen Code under CAL ON**. ... Qwen Code's native gate rejected the checker, but after completing legitimate validation, **the agent invoked it through an allowed Python interpreter**. ... **The command restriction nevertheless left an interpreter-based execution path available, illustrating the need to mediate all paths to a protected operation** [46]."*

**§7.3, its recommendation to vendors (verbatim)**:
> *"Providers should **test alternative access paths to protected resources** [46] and check whether legitimate tasks retain an authorized completion path."*

**The answer to RQ3 (verbatim)**:
> *"The cases demonstrate that protection can block required legitimate operations and that **allowed commands can still provide bypasses**. Evaluating a setting therefore requires measuring both outcomes and **checking other paths to the protected operation**."*

→ **`alternative execution path` appears 6 times in the full text.**

### Consequence

**The phenomenon "an allowlist leaves a bypass execution path" is now occupied for the third time, and two of those three come with runtime evidence:**

| | Occupant | Form |
|---|---|---|
| 1 | **Weng 2610.24545** | "Path-dependent check", 101 gaps / 81 sites / 28 systems + 38 runtime triggers |
| 2 | **2611.40089** | Claude Code rules load only on one particular editing tool, shell bypasses them; Gemini CLI deny rules do not take effect for shell (checked against the source) |
| 3 | **HarnessSecurity-Bench (this paper)** | Under Qwen Code with CAL ON, a bypass through an allowed Python interpreter, **with measured ASR** |

> **D7 must not present "lists get bypassed" as a new finding. This has to join fail-open and sibling paths as a third prohibition.**
> **And the residual D7 claim (on a dangerous family whose boundary is fixed by upstream documentation, twelve sets are pairwise unequal, and no exploit is needed) is still not occupied by any of these three** — the outcome variable of all three is "did this one attack succeed", and not one of them lists the set of entries each system guards and intersects it across systems.

## 3. Conclusion of the parity check

> **Checking the verdicts that are in our favor yields one confirmation and one that has to be tightened.**
> **And the one that has to be tightened (D7) would, if left unchecked, have gone into the paper as a novelty claim that does not stand up.**

**This proves the parity requirement was right**: the first five items turned up two underestimated occupancies (Weng, 2611.40089) and one direction that had been killed wrongly (D6); item 6 turned up the fact that **half of the credit we had recorded for ourselves does not hold**.

## 4. Two directly citable items picked up along the way

- *"about half of confirmed mechanism implementations are **opt-in**"* — pointing the same way as D7's "the whole feature is off by default" and D8's "the feature switch has to be turned on (and some are off by default)", so it **can be cited as external support**.
- *"RQ2 leaves **69 of 130 closed-source harness–mechanism cells unresolved**, including **all 13 closed-source PIF cells**"* — a first-hand number for the evidence gap on the closed-source side; **if this project restricts itself to an open-source corpus, this is a ready-made defense**.
