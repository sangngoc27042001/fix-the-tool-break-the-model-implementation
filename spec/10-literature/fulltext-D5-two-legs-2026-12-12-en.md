# Read in full: D5's two legs (Abraham & Bucknall / Kim) — neither occupies the installed-version side, but Kim collides with D1

2026-12-12. **Item 4 of the follow-up full-text reading list.**

> **The "Original level" column has been split (fixed 2026-12-12)**: the A&B cell previously held **two different records at once** — what the audit mistakenly wrote, and what the audited file (D5) correctly recorded — one cell with two meanings, leaving the reader unable to tell which was the level and which was the correction to it. It is now two columns.

| arXiv | Title | Original level (**as the audited file D5 records it**) | What the audit wrote at the time (**mistaken, now corrected**) | Current level |
|---|---|---|---|---|
| **2608.11803** | *Silent Updates: Measuring and Closing the Post-Deployment Disclosure Gap* (Abraham & Bucknall) | **read in full (by me)** — plainly stated at line 77 of D5's related-work table | "not explicitly recorded" ❌ **wrong**, the audit filled it in from memory | ✅ read in full (verified this round) |
| **2609.31288** | *When the Model Retires: An Empirical Study of LLM Migration in Open-Source Applications* (Kim) | **abstract plus methods (as D5 itself records)** | — (no error) | ✅ read in full |

> **An error in the audit itself**: I listed A&B as "level not recorded", whereas line 77 of D5's related-work table plainly says "read in full (by me)".
> **Lesson**: when auditing reading levels, you must first read the audited file's own record of its level; you cannot go by memory.

---

## 1. Hard count: neither paper touches the installed-version side even once

| Search term | A&B 2608.11803 | Kim 2609.31288 |
|---|---|---|
| `install` / `installed version` | **0 / 0** | **0 / 0** |
| `end user` / `end-user` | **0** | **0** |
| `distribution channel` / `release channel` | **0** | **0** |
| `npm` | **0** | 3 (**all in related work, citing other people's npm studies**) |
| `pypi` | **0** | **0** |
| `docker` / `container image` | **0** | **0** |
| `version share` | **0** | **0** |
| `technical lag` | **0** | **0** |
| `coding agent` | **0** | **0** |
| `harness` | 1 | 1 |

> **D5's characterization of the two papers is accurate on full-text verification**: *"Kim and Abraham & Bucknall have no distribution dimension at all"*. **Criterion 2 holds on these two legs.**

## 2. D5's core defensive quotation: verbatim check passed ✅

D5's defence against the hardest objection ("isn't this just dependency-upgrade lag?") rests on one sentence from A&B. **The verbatim check found no error**:

> *"All nine providers expose dated or otherwise versioned identifiers through their APIs (V1=9/9). Five of nine document a snapshot-pinnable identifier in product documentation (V2=5/9). **Only two of nine publish a centralized mapping from alias identifiers such as `gpt-5` or `claude-sonnet-4-6` to the dated snapshots those aliases currently resolve to (V3=2/9).**"*

And the "another passage in the same paper contradicts itself, do not cite" annotation D5 attached is also confirmed, **and is more specific than D5 recorded it** — the contradiction is **inside a single sentence**:

> *"Only **four** of nine publish version-level behavior change documentation (**C2=3/9**)"* — the prose says four, the code says 3/9.

**→ D5's "do not cite" annotation is correct, and it should be changed to "the C2 sentence contradicts itself internally", not "V3 and C2 contradict each other".**

A&B also provide first-hand documentation from **three vendors** that is directly citable (newly extracted this round. **Counting scope fixed 2026-12-12**: this previously said "two supports", while the second bullet held two vendors, Anthropic and Google Vertex AI, which did not match the conclusion sentence immediately after it ("three vendors"); it is now split **by vendor** into three, consistent with the conclusion sentence):
- **DeepSeek** changelog: `deepseek-chat`/`deepseek-coder` were kept for backward compatibility **and at the same time** upgraded to V2.5;
- **Anthropic** documentation: aliases point at the recommended version and *"update over time"*;
- **Google Vertex AI**: *"the auto-updated alias of a Gemini model always points to the latest stable model"*.
→ **"the endpoint has no pinnable version number" is supported by first-hand documentation from three vendors, not by a single score.**

## 3. ⚠️ But Kim is far stronger than the one line D5 gave it, and what it really collides with is **D1**

**Kim's actual scale**: 22,555 commits / 17,703 non-fork repositories (2024–2026), 5,139 matched to official retirement events; two independent coders on a stratified sample of 300 reached **κ = 0.89–0.95**; all estimates reweighted by label.

**Its main results**:
- **82% (95% CI 79–84) of migration commits occur after the shutdown date** — *"after the application had started failing"* — and this is unrelated to repository popularity, to prior experience of retirements, and to **whether there is a provider abstraction layer**
- Dose-response: **89%** (Anthropic's 60–114 day notice) vs **13%** (OpenAI's one-year Assistants API notice); each e-fold increase in notice length reduces the odds of post-shutdown migration by about three quarters
- Migration effort: prompt-only median **6 lines** → fine-tuned nearly **700 lines**
- Only **8%** of migrations switched provider

### 🔴 The one item that must go into D1's related work

> **"Model identifiers are hard-coded in 94% of migrating applications"**

**D1's claim is that "the scope of a compatibility fix is enumerated by provider identity". Kim measured "model identifiers are hard-coded" at ecosystem scale.**
This is **not** occupancy — the units differ: **Kim's unit is the model-identifier string in application code; D1's unit is what the criterion of a harness fix/guard is indexed by.** But **a reviewer will certainly ask**, so D1 must cite it and differentiate.

### Kim's own threats support D5 in return

> **Recall**: *"We observe only migrations whose commit messages name the retired identifier; projects that **migrate silently, or never migrate (abandoned projects), are under-represented**."*
> **Construct**: *"an application that stopped using the model before shutdown and only cleaned up its code afterwards is misclassified as reactive."*

→ **Kim measures commits, so silent migrations and abandoned projects are invisible to his instrument.** That is exactly the hole D5's installed-version-side measurement sits in.
→ And Kim states himself: *"Our results supply that **missing denominator**"* — what he claims is the denominator of **migration lag**, not the denominator of **installed version**. The two denominators do not conflict, but D5 must handle this sentence head-on and not let reviewers believe the denominator has already been claimed.

### Two further items in Kim that bear on other directions

- *"whether abstraction layers such as LiteLLM or provider gateways ... also reduce migration effort"* — he measured abstraction layers as a covariate, and **the conclusion is that they do not reduce the share of post-shutdown migrations**. This is relevant to this project's treatment of the adapter layer (litellm, Portkey) as a non-agent control category.
- *"a non-trivial share of retirement-induced failures were themselves **silent**—caught by exception handlers and surfaced as if they were model output"* — **this is a finding of the fail-open shape**, at a different level from D7 (server-side retirement vs guard criterion), but in the same family.

## 4. The verdict on D5

> 🔴 **Scope correction (2026-12-12)**: this section was headed "**only half can be settled this round**", and criterion 1 was recorded as `⏳ Not resolved this round … must wait for item 5, the first-hand re-check of Decan`. **That ⏳ is void** — the "item 5" it was waiting for **is this file's own appendix** ("Appendix: item 5, the first-hand re-check of Decan (**completed the same day**)"). **The appendix comes later and was completed the same day, so the main table's ⏳ is out of date**; criterion 1 in the table below has been updated per appendix §4.
> **Why this note is left here**: the original ⏳ was not "unknown at the time" but "two places in the same file gave opposite verdicts on the same criterion". Under this project's rules, voiding a verdict requires stating what it originally was and why it is void; it may not simply be overwritten.

| Criterion | Conclusion this round |
|---|---|
| **1 the problem matters** | ✅ **Resolved (updated 2026-12-12, see appendix §4 of this file).** agy's attack ("the technical-lag literature already measures post-release lag") lands on **Decan / Chinthanet**, not on these two papers; **and item 5, the first-hand re-check of Decan, was completed the same day and sits in this file's appendix** — conclusion: **agy's attack on criterion 1 does not hold** (the three premises technical lag requires — a dependent package, a version-constraint range, and a set of allowed versions — none of them exists for D5's object; and Decan's own threats section places a user's explicit version choice out of scope and states that what it reports is a lower bound). **But the narrative-level objection D5 admits to itself** ("the installed-version distribution is just a harder-to-measure lower bound of technical lag") **is still unresolved**, see appendix §3. |
| **2 the gap** | ✅ **Holds on these two legs.** The hard count confirms that neither paper touches the installed-version side; D5's characterization is accurate; the core defensive quotation passed verbatim |
| **3 measurability** | ⏳ **Not addressed this round.** agy's three points — 65.3%, last-week-only, endpoint drift — are feasibility objections and have nothing to do with these two papers |
| **4 motivation** | Unaffected |

## 5. New to-dos from this round

1. **D1 must cite Kim 2609.31288 and differentiate from it** (94% hard-coded model identifiers). D1's related work previously did not include it.
2. **D5's "do not cite" annotation on A&B must be changed**: the contradiction is **inside** the C2 sentence (four vs 3/9), not between V3 and C2.
3. **D5 must handle Kim's "Our results supply that missing denominator" head-on**, explaining that the two denominators are not the same one.
4. **The audit table itself must be fixed**: D5 had long since recorded A&B's level as "read in full (by me)"; my audit got it wrong.

---

# Appendix: item 5, the first-hand re-check of Decan (completed the same day)

**How it was obtained**: the first author's self-archived PDF on his personal homepage (`decan.lexpage.net/files/ICSME-2018.pdf`, 458 KB; Unpaywall judges it non-OA, hence the author's self-archived copy).
**Paper**: Decan, Mens, Constantinou, *On the evolution of technical lag in the npm package dependency network*, **ICSME 2018**.
**Original level**: read on our behalf by a parallel sub-investigation; D5 states itself "**not read by me; must be read first-hand before writing**". **Current level: ✅ read in full by me (pdftotext -layout, 9,595 words).**

## 1. That self-scoping sentence: verbatim check passed, and confirmed to be in the threats section ✅

> *"In practice, a user can install or depend explicitly on a release that is not the latest available one. In that case, the technical lag could be higher than the one we computed for that release. **Since this potentially higher technical lag is a consequence of an explicit choice made by the user (and not by the maintainer of the package), we consider that it should not be taken into account in our analyses.** The values we reported are therefore more representative of the inherent technical lag of a package, and **can be considered as a lower bound of the technical lag that can be observed in practice.**"*

**D5's citation is faithful** (what the ellipsis omits is *"more representative of the inherent technical lag of a package, and"*, and the omission is marked).
**D5's only positive foothold is now first-hand.**

## 2. But what is really decisive is its **construct unit**, and that had not been recorded before

> **Definition of technical lag**: `Δt(r, t) = max{ Δt(d, t) | d ∈ rdeps }` — **a release's technical lag = the maximum of the lags induced by all of its dependencies.**
> And the premise of the whole construct, in the paper's own words: *"Based on such **constraints** and a set of allowed installable versions, the latest allowed version of the required package is installed and used by **a dependent package**."*

**So technical lag needs three things before it can be computed**: ① a **dependent package** with declared dependencies; ② a **version-constraint range**; ③ the set of versions that constraint allows.

**Hard count**: `download` **0 occurrences**, `end user` **0 occurrences**, `end-user` **0 occurrences**.
**Corpus**: 120,084 packages / 1,447,709 releases / **8,044,034 runtime dependencies between packages** — a pure dependency network.

### What this means for agy's attack

agy: **"the technical-lag literature already measures post-release lag, so D5's criterion 1 does not overturn common sense."**

| | Verdict |
|---|---|
| "it measures post-release lag" | ✅ **Literally holds** |
| "therefore D5's criterion 1 does not hold" | ❌ **Does not hold.** Technical lag measures **a dependent package falling behind upstream because of the constraint it declared itself**; the causal subject is the **dependent package's maintainer**, and the unit of analysis is `d ∈ rdeps`. D5's object is **an end user installing an application through one of thirteen channels** — there is no dependent package, no declared constraint, no set of allowed versions. **This is not the same quantity moved to a new setting; it is a quantity none of whose three premises exists here.** And the paper's own threats section judges a user explicitly choosing a version to be out of scope and states that what it reports is a lower bound |

**→ agy's attack on D5's criterion 1 does not hold on full-text verification.**

## 3. The one that is still unresolved (D5 says so itself)

D5 §8, verbatim: *"But a reviewer can still say that the installed-version distribution is just a harder-to-measure lower bound of technical lag. **We have not resolved this one.**"*

**This still holds.** It is a **narrative-level** objection ("the same phenomenon, a different population"), not an objection about construct identity. D5's counter is 65.3% unobservable + endpoints without version numbers (already supported by A&B's V3=2/9 and first-hand documentation from three vendors). **How strong that is, is left to the three parties.**

## 4. Summary for this item

| Criterion | Conclusion this round |
|---|---|
| **1 the problem matters** | ✅ **agy's attack does not hold** (none of technical lag's three premises exists for D5's object). But the narrative-level objection D5 admits to itself is still unresolved |
| **2 the gap** | ✅ Both legs (A&B / Kim) plus Decan — four checks in all — none occupies the installed-version side |
| **3 measurability** | ⏳ **Still unresolved** — agy's three points (65.3%, last-week-only, endpoint drift) have nothing to do with the literature; they are instrument problems |

## 5. Status of the follow-up full-text reading list

| | Item | Status |
|---|---|---|
| 1 | Rahman 2609.22610 | ✅ occupancy does not hold; D6's kill is void |
| 2 | Weng 2610.24545 | ✅ occupancy holds and goes far beyond the original record; D7's criterion 2 does not hold |
| 3 | the five recovery papers | ✅ D8's claim one is fully occupied by four papers; the main result is not occupied; recovered the missed collider 2611.40089 |
| 4 | A&B 2608.11803 / Kim 2609.31288 | ✅ neither occupies the installed-version side; **Kim's 94% hard-coded model identifiers must go into D1** |
| 5 | Decan ICSME'18, read first-hand | ✅ the quotation passed verbatim; **agy's attack on D5's criterion 1 does not hold** |
| **6** | **HarnessSecurity-Bench 2610.07639** | ⏳ **the only one left** — the two verdicts that are **in our favour** should also be confirmed on the full text |
