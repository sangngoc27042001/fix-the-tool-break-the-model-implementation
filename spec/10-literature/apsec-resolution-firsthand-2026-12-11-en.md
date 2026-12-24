> # ⚠️ THE CORE CONCLUSION OF THIS FILE HAS BEEN REFUTED
>
> **The full text was obtained afterwards. The fourth pattern IS the guard condition, and it is the largest of the four (15/60).**
> **This file's conclusion that "those four are code shapes" is VOID; see `apsec-fulltext-REFUTES-claim-2026-12-11.md`.**
> The **method and the first-hand coding in this file remain valid** (the joint distribution over those 25 cases); only its **positioning** changes, from "first measurement" to "a finer decomposition reported alongside an already-published 25%".
>
> ## 🔴 Scope of the voiding (widened 2026-12-12)
>
> **This banner previously voided only §1, "those four are code shapes". That is not enough — §8 in its entirety is refuted by the same full text, and a reader who jumps straight into §8 from a table of contents or a search result sees no warning at all.**
>
> **Also void: the whole of §8** ("The fourth pattern: another round of exhaustion, still NOT OBTAINED"). The conclusion §8 reaches repeatedly is "**the three known ones belong to the action axis, the fourth is unknown**", "no narrowing and no inference", "nothing may be narrowed or confirmed on this basis" — **whereas the fourth is now known: it is the guard condition (`Conditionally using the original method`, 15/60, the largest of the four).** The unobtainable-route work in §8 (the two email routes in §8.4, the exclusion list in §8.5) **is void with it and need not be retried.**
> **Only one thing in §8 remains valid**: the "three categories ≠ four patterns" confusion warning in §8.2 — it is consistent with the full text, which confirms the four patterns' counts as 10/15/9/3.
>
> **The parts that remain valid**: §2 (the record of exhausting retrieval routes), §4 (the 40-pair first-hand coding and that joint distribution), §5.1/§5.2 (the two wording prohibitions, **strengthened rather than weakened once the full text arrived**), §6 (stated conditions vs conditions written into the code, **now of higher value**), §7 (the validity threat and the yield prior).

# The last gap is closed: those four patterns are **code shapes**, not guard conditions

2026-12-11. **Answered with first-hand evidence, not by reading their answer.**

---

## 1. Conclusion

> **The four patterns in that APSEC 2017 paper are code shapes, not guard conditions. The proposal's claim survives — but two pieces of wording must change.**

---

## 2. Obtaining the paper: a definitive failure, no point trying again

| Route | Result |
|---|---|
| Semantic Scholar | The paper exists, `openAccessPdf.url` is an empty string, `status: "CLOSED"`, and **the abstract itself has been elided by the publisher** |
| OpenAlex | `is_oa: false`, `oa_status: "closed"`, `oa_url: null`, `any_repository_has_fulltext: false`; the only location is the paywalled DOI page |
| Unpaywall | `is_oa: False`, **0 open-access locations** |
| **The first author's own homepage** | HTTP 200, **the page lists this paper verbatim, but there is not one PDF link on the whole page** |
| The third author's NJU page | **HTTP 410 Gone** |
| The other two authors' pages | **zero hits** for "downstream workaround", no PDF link |
| CORE API | empty response |
| **The 11 papers that cite it** (enumerated via OpenAlex) | Only 2 are open: one downloads as a 5KB bot-challenge page, the other is off-topic |
| **The best citing lead** (He & Zhong 2025, a study of workarounds for compiler bugs, full text already obtained) | It cites the paper, but **summarizes it in a single sentence and does not restate the four patterns** |
| A full grep of the local `/tmp/papers_ft` | **0 hits**; there is no copy on this machine |

Not attempted (per the prohibition): any shadow library; no account was logged into.

> **Three independent open-access indexes agree that it is closed, the first author's own homepage has no PDF, and the one open citing paper does not restate it — so it can be judged that no legitimate open copy exists.**
> This item moves from "to-do" to "**exhausted; recorded honestly as a bounded limitation**".

---

## 3. The paper cannot be obtained, but three documents already pin the question down

**(a) That author group's own ICSE 2017 conference slides** (**paraphrase** — labelling scope fixed 2026-12-12: this was labelled "verbatim", but what is recorded below is a Chinese-sourced rendering while the slide labels are in English. **A paraphrase is not verbatim and must not be used as a quotation.** ⚠️ **To verify: go back to the slides and obtain the English original of these three labels**):

> "work around locally **(60)**" · "restrict the upstream version depended on **(8)**" · "do nothing and wait for the upstream fix **(49)**"
> (The counts in the three parentheses were read directly off the slides; **the numbers themselves are unaffected by the paraphrasing** — what is affected is the wording of the labels.)

**The decisive reading**: **"restrict the upstream version" is a sibling category of "work around locally", not a substructure inside it** — the authors treat "pinning the version" as an **alternative to working around**, not as **a condition inside** a workaround.
The only structural characterization of workarounds in those same slides is that "version-dependent codes" is listed as a **problem** (it adds maintenance burden). **That is a complaint, not a measured distribution.**

**(b) Figure 6 in their replication package** (verbatim, i.e. that `if NUMPY_LT_1_7 ... else` astropy diff):
The one workaround example that group did draw **is indeed a composite guard** (version AND payload shape). **They saw the phenomenon and made it their showcase example, but they gave only n = 1. No distribution.**

**(c) Two taxonomies of workarounds of the same kind, both read in full, both on an "action / location" axis, neither on a "condition" axis:**

- **Yan et al., EMSE, 200 workarounds** (verbatim): R1 fixes at the interface 82/200 (41%) → change the API call 9%, change library settings 8.5%, switch library 5.5%, **switch to an older version 5%**, switch to a newer version 3%, deep copy 3%, bypass the buggy API 3%, implement a wrapper 2%, change the input format 1.5%, change the input value 1%, override the API 1%; R2 fix inside one's own project 40.5%; R3 fix in the programming environment 13.5%; R4 do not fix 8%.
  **Every single category is an action or a location. The two version-switching categories are dependency pinning, not runtime guards. Not one cell in the whole table is "what condition the fix hangs on".**

  > 🔴 ⚠️ **This table is not a partition of 200, and this record presented it as one (checked 2026-12-12). Both sums overshoot:**
  > · **The four top-level classes**: 41% + 40.5% + 13.5% + 8% = **103%**; in exact counts that is 82 + 81 + 27 + 16 = **206/200**, i.e. **6 items too many**. All four are exact fractions of 200, so **rounding cannot account for 6 items**.
  > · **Inside R1**: the eleven subclasses sum to 9 + 8.5 + 5.5 + 5 + 3 + 3 + 3 + 2 + 1.5 + 1 + 1 = **42.5pp (85/200)**, whereas R1 itself is 41% (82/200), i.e. **3 items too many**.
  > **The most likely legitimate explanation is that the categories are not mutually exclusive** (a workaround receiving more than one code; the fact that both sums overshoot at once also supports that reading) — **but this is an inference; this record never checked it.** ⚠️ **To verify: are Yan et al.'s R1–R4, and R1's eleven subclasses, mutually exclusive in the original? If not, how does the original say so?**
  > **Handling (two items, effective immediately)**:
  > 1. **Withdraw the "partition" presentation** — R1–R4 must not be written as "the 200 workarounds were divided into four classes", nor may the subclass percentages be summed or used to make up R1's total.
  > 2. 🔴 **Annotation beside the load-bearing argument**: the argument "**every single cell is an action or a location**" **rests on an unresolved sum**. The good news is that this argument **does not logically require the table to be a partition** — it is about **the nature of each listed category**, not about the categories being exhaustive; non-exclusive categories **cannot** conjure an extra "condition" cell out of nowhere. **But the sentence "not one cell in the whole table is a condition" does require the enumeration to be complete**, and the anomalous sums mean this record's transcription of the table may be incomplete. **Until it is re-checked, this argument may be used only as "every category listed is an action or a location", not as proof that "its taxonomy contains no condition axis".**
- **He & Zhong 2025, 219 commits** (verbatim): T1 fix the program 60.73%, T2 fix the build file 33.33%, T3 restrict the compiler version 5.94%. **The action axis again.**
  **And their figures are stuffed with guards** — `#if defined(__GNUC__) && !defined(__clang__) && !defined(__ICC)`, `#ifdef __GNUC__ / #if (__GNUC__ >= 6)`, `#ifdef __clang__`, `#if !defined __GNUC__ || __GNUC__ < 7 || (__GNUC__ == 7 && __GNUC_MINOR__ < 1)` — **and not one of them is counted.**

→ The second-hand description of those four APSEC patterns (convert the inputs into a processable form, correct the outputs after the call, replace with a similar method) **falls exactly on the action axis that these three papers share**, while that group itself uses conditions only anecdotally. **There is no reasonable reading under which those four patterns become guard conditions with a distribution.**

---

## 4. The second route: code it myself, 40 pairs

### 4.1 Identifier resolution and method validation

The CSV already stores fully qualified `owner/repo#number`, and `gh` follows repository renames automatically.
For each issue I pulled the body, up to 25 comments and the complete timeline, then collected every candidate patch (the PR itself, merged PRs cross-referenced in the same repository, and commits closing or referencing that issue) — **86 diffs, 2.6 MB**.

**Validating that I reproduced the original authors' resolution**: the CSV's `d_nfiles/d_nadd/d_ndel` record the downstream patch the ICSE authors measured. After comparing diffstats one by one, **24 of the 35 obtained issues match the authors' recorded patch size exactly (difference 0)**, and most of the rest are within a few lines.
→ **Strong evidence: the "downstream patch" I retrieved is the one they had, not some other artifact.**

### 4.2 Sampling

Of the 271 pairs, 129 have a recorded downstream patch; 113 fall in the non-trivial band 4 ≤ total change ≤ 1500 (excluding one 467,558-line outlier and two line-level edits). From those 113 I sampled **40 pairs** (seed 20261211, at most 7 per downstream repository), covering **36 distinct downstream issues** and 20 downstream repositories.
Representativeness: the sample's median downstream patch is 31.5 lines vs 33 lines for the whole set; the upstream composition is close to the population's.
**Known skew**: ipython is entirely absent (20 pairs in the population, none eligible — its pairs have no recorded patch size); and the patch-size eligibility condition itself biases toward issues that **did** produce a downstream code change.

### 4.3 Where the 36 issues land

- **25 are genuine downstream workarounds** (production code was changed in order to coexist with an upstream bug)
- **10 are not**: 4 changed tests only, 2 changed documentation only, 2 changed CI only, 1 had the upstream bug already fixed with the downstream patch unrelated, 1 was a feature PR that commented the tests out
- **1 cannot be judged**: one repository **has been deleted from GitHub (HTTP 404)** and is unrecoverable

### 4.4 Joint distribution (the 25 workarounds)

```
code shape \ guard condition          unconditional  version check  capability probe  payload shape  configuration flag  try/except  total
-----------------------------------------------------------------------------------------------------------------------------------------
A Convert the inputs                        3              1               .                3                 1               .         8
B Correct the outputs                       1              .               .                .                 .               .         1
C Replace the upstream call                 4              1               1                1                 .               1         8
D Reimplement locally / inline              4              1               .                1                 .               .         6
E Change the downstream's own logic         1              .               .                1                 .               .         2
-----------------------------------------------------------------------------------------------------------------------------------------
Total                                      13              3               1                6                 1               1        25
```

**Guard margins: unconditional 13/25 (52%), guarded 12/25 (48%)** — payload shape 6, upstream version 3, capability probe 1, configuration flag 1, try/except fallback 1. No platform/environment guard appears in this sample, and no "retry after an error" guard appears either.
Robustness: if the two borderline judgments were reclassified as "unconditional", the guarded share drops to 44–46% and **the conclusion does not change**.

### 4.5 **The load-bearing result: the two axes are nearly independent**

The three shapes in the second-hand APSEC description correspond to rows A, B and C, which account for 17 of the 25. But read along a single row:

> **The "convert the inputs" row splits into 3 unconditional / 1 version / 3 payload shape / 1 configuration flag.**

**Knowing a patch's code shape tells you almost nothing about its guard condition.**
→ **So a four-class shape taxonomy with counts is, in principle, incapable of encoding the distribution of guard conditions.** This is a proof that "APSEC does not pre-empt us", not a conjecture.

---

## 5. The two pieces of wording that must change

### 5.1 **Must not imply that this phenomenon is rare, novel, or hard to notice**

It is none of the three:
- **48% of the downstream workarounds I coded myself carry a non-trivial guard**
- **The vocabulary of guards has already been compiled into shared compatibility modules** — for example one project's `from ..utils.compat import NUMPY_LT_1_10` followed by `if not ignore_nan and NUMPY_LT_1_10 and np.any(np.isnan(data)):`, a named version predicate and a payload check forming a composite guard; the `NUMPY_LT_1_7` in ICSE Figure 6 is the same idiom. **Guards here are not incidental; they are a maintained vocabulary.**
- That APSEC/ICSE group **chose a version guard as their one and only illustration**
- He & Zhong **printed four different `#if` guards as figures**

→ **Any reviewer who has read any one of them will reject "nobody has noticed this".**
**There is only one honest framing: "everyone shows these conditions; nobody counts them."**

### 5.2 **Must not use an unqualified "first measurement"**

"First" is **unverifiable** as long as that APSEC paper cannot be obtained, and it **invites a reviewer with IEEE access to kill the paper in one sentence**.
→ **Claim the delta only; claim no primacy.**

### 5.3 Suggested wording (directly usable)

> Existing work on workarounds and on fixing cross-project bugs classifies the **action** a fix takes — convert the inputs, correct the outputs, replace or bypass the call, inline the code, change a setting, restrict the dependency version — and reports the distribution along that axis. **The condition under which a fix takes effect** is visible everywhere in their examples, **but in none of these papers is it a coded dimension**: there exists no published distribution over "unconditional / version check / capability probe / payload-shape check / retry after an error". We measure that axis directly, and show that it is nearly independent of the action axis, so the existing taxonomies do not determine it.

---

## 6. A finding sharper than the current claim (should be adopted)

> **5 of the 13 unconditional workarounds name a version, a platform or a trigger condition in a comment or in the issue discussion, while the code contains no check at all.**

Instances (verbatim):
- One project repeats, at **8 call sites**: `# Use _aligned_zeros to work around a f2py bug in Numpy 1.9.1` — while the substitute implementation **takes effect on all versions**
- `# The following explicit call is for bugged versions of Astropy's ImageNormalize` — **executed unconditionally**
- `# We select maximum twice, since the implementation using numpy.choose hits its bug when kh * kw >= 32.` — **with no size check whatsoever**
- `c Don't actually return the time --- in case of old Fortran compiler` — a problem that only appears on a particular platform, changed to return 0 **for everyone**
- "sklearn bug fixed in #2664" — unconditional

> **The gap between the condition a developer says out loud and the condition written into the code is itself measurable, nobody has measured it, and it is sharper than a bare frequency table.**

**This connects directly to a design already in §6 of this protocol** — I had already split "is the scope stated" into three items (the key itself / why the other keys were not chosen / what happens on encountering an unseen destination). **What this finding supplies is the "outcome" version of the same idea: the difference between the stated condition and the implemented condition.**

---

## 7. A validity threat established first-hand (must be written into threats)

**At this scale the guard axis is indeed recoverable, but it is laborious and lossy:**
- Of the 36 sampled downstream issues, **10 have no production code change to code at all** (tests only / documentation only / CI only)
- **1 is unrecoverable** (the repository has been deleted)
- Resolving from an issue to the real patch requires reconciling timeline events against the recorded patch statistics (24 of 35 match exactly)

> **Budget for roughly 70% usable yield per sampled pair.**

This is directly usable for stages C / D of this protocol — it is the yield prior from my own trial coding of those 40 diffs.

---

## 8. ⛔ 【THIS SECTION IS VOID】The fourth pattern: another round of exhaustion, still **NOT OBTAINED** (added 2026-12-11)

> # ⛔ This whole section has been refuted (annotated in place 2026-12-12)
>
> **This section's premise is "the full text cannot be obtained, so the fourth pattern is unknown". That premise no longer holds — the full text was obtained afterwards.**
> **The fourth pattern IS the guard condition**: `Conditionally using the original method` (restricting the buggy upstream method to the range it can process), **15/60, the largest of the four**. See `apsec-fulltext-REFUTES-claim-2026-12-11.md`.
>
> **So every "the fourth is unknown", "must not narrow", "nothing may be confirmed on this basis" below is no longer to be read as the current position.** The two retrieval routes in §8.4 and the exclusion list in §8.5 **need not be retried.**
> **The only part of this section that remains valid is §8.2**, the "three categories ≠ four patterns" confusion warning (consistent with the full text).
> **If you jumped straight into this section from a table of contents, a search result or a cross-reference: read the voiding banner at the top of the file first.**

**(What follows is the 2026-12-11 text, kept for traceability; it does not represent the current position.)**

~~**Wording conclusion: the current phrasing "the three known ones belong to the action axis, the fourth is unknown" stands unchanged — no narrowing and no inference.**~~ Nothing found in this round **constrains** whether the fourth is an action or a guard condition.

### 8.1 Two new full texts obtained; neither enumerates the four

| Paper | Result |
|---|---|
| **The same author group's ICSE 2020 (ecosystem-level impact analysis of cross-project bugs)** | **The 12-page full text was obtained and read.** It cites that paper as [14] and **mentions it in only two places, both bare citations** (the two sentences below are likewise **paraphrase**, not verbatim; the originals are in English — ⚠️ **To verify: go back to the evidence record and supply the English originals**): in the introduction, "developers can choose to work around a bug instead of waiting for the upstream fix, and can also learn a workable workaround from sibling projects affected by the same bug"; and in related work, "Ding et al. studied the characteristics of the workarounds downstream developers typically propose when facing cross-project bugs". **The full text contains no table, figure, taxonomy or pattern enumeration** — it is an impact-analysis paper based on symbolic constraint solving, structurally unrelated to that taxonomy. **This route is completely closed and must not be retried.** |
| **Internetware 2023, same lab** | **The full text was obtained and read.** Related work, **paraphrased** (labelling scope fixed 2026-12-12: this was labelled "in their own words", while what is recorded is a Chinese-sourced rendering of an English original. ⚠️ **To verify: go back to the evidence record and supply the English original of this sentence**): "Ding et al. analysed the characteristics of workarounds that fix cross-project compatibility problems. They found that the workarounds address **three categories** of problem, and that these workarounds have **four** standard patterns." → **An independent confirmation of the "three categories + four patterns" counts, but not one pattern name is given.** |

### 8.2 A confusion warning that must be recorded (it affects our wording)

The abstract readable on IEEE without logging in lists **three main findings** (what follows is **paraphrase**, not the abstract's own text — labelling scope fixed 2026-12-12: this was labelled "the abstract's own text", while what is recorded is a Chinese-sourced rendering and the abstract is in English. ⚠️ **To verify: go back to the IEEE abstract page and obtain the English originals of these three sentences**; compare §3(c) of this file, where He & Zhong's `#if` guards were kept in the English original — the two should use the same scope):

> "First, in general, the workarounds differ significantly from the corresponding upstream fixes in **code size and code structure**. Second, there are **three categories** of cross-project bugs that downstream developers typically work around. Third, **four categories** of common patterns are identified from the investigated workarounds."

> **So that paper has a "three categories" result and a "four categories" result at the same time, and the two are not about the same thing** — the three are kinds of **bug** (finding two), the four are **workaround patterns** (finding three).
> **Any second-hand source saying "three" may be reporting finding two, not three of the four patterns.**

**What this means for us**: the three we hold (convert the inputs into a processable form / correct the outputs after the call / replace with a similar method) **are plainly actions on code in content, not kinds of bug**, so the sentence "the three known ones belong to the action axis" still stands.
**But one sentence must be added**: **the very fact that second-hand sources say "three" cannot be taken as evidence that "the fourth is obscure".**

### 8.3 Four independent second-hand sources all say only "there are four", and none enumerates them

He & Zhong 2025, ICSE 2020, Internetware 2023, and the IEEE abstract itself — **all four cite the paper because "it has four patterns", and not one of them lists the content.**

> This fact **does carry a little information**: no citing party considered the **specific content** of that taxonomy important enough to restate.
> **But it is compatible with both hypotheses** (the fourth is an action, or the fourth is a guard), **so nothing may be narrowed or confirmed on this basis.**

### 8.4 The two remaining routes both require sending email — **waiting for the user to decide; I will not make contact on my own**

**Route one (cheapest)**: that 404'd public copy **is not a shadow library** but **included study no. 019** in a systematic literature review that a real researcher (Matt Gaughan of the Community Data Science Collective) ran on a self-hosted Gitea. The repository used to be public (a 2026-01 Wayback snapshot shows 66 commits, 172 MiB, 99.8% TeX); **it has now vanished from public view along with his other repositories** — it went private or was migrated, rather than a single file being deleted. Wayback has **no** snapshot of that PDF at all (zero PDF captures in a CDX scan of the whole domain).
→ **Asking him for included study no. 019 from that review's corpus** is the cheapest route available.

**Route two**: **ICSME 2026, "Characterizing the Resolution of Cross-Project Related Bugs in the Python Ecosystem"** (Quiroga-Sánchez, Fan, Rodríguez-Pérez). Closed, no preprint yet.
→ **This is the most promising unexplored citing party**: a 2026 study of the same ecosystem and the same phenomenon, which establishes "six resolution strategies and fourteen structural configurations" — a paper of that shape is **very likely to lay those four patterns out in a table** in related work or in a taxonomy comparison. One could ask the authors, or check again for a preprint in a few months.

**Both are emails, not retrieval. I have not sent one, and will not send one without permission.**

### 8.5 Ruled out this round; no need to retry

- The authors' self-hosted copies of ICSE 2020: on the Purdue author's page the link for that entry is an empty `href=""`; two others are plain text with no link; the fourth links only to the same paywalled IEEE page
- Both DOIs have only the single ACM location on Semantic Scholar and OpenAlex, **no repository copy and no preprint**; the scholar.archive.org interface is unreachable
- A seemingly perfect fit, "a systematic literature review of breaking changes in software ecosystems" (97 included studies, cataloguing adaptation techniques): **full text obtained, zero mentions of that paper's authors, zero mentions of workarounds** — it does not cite it at all
- **A Chinese-language version**: I searched for a journal version of the *Journal of Software* / *Chinese Journal of Computers* kind and for the author's master's thesis — **there is none**; the only same-name hit is an unrelated 2013 fault-localization paper. If it is to be pursued, the query is 「丁晖 + 跨项目」, but **there is no evidence that a Chinese version exists**
- The user's browser **has no IEEE subscription access** (the page says one must log in to read further); **no login was attempted**
- The same five authors' self-citing COMPSAC 2018 paper was not checked (IEEE gives only the abstract plus the first paragraph, and it is unlikely to reach a restatement inside related work); recorded as low priority
