# Full-text reading record: downstream workarounds + the patch-correctness evidence framework — 2026-12-11

**The reading level has to be stated first** (the user asked for full texts; where that was not achieved, it is labelled honestly):

| Paper | Was the full text obtained? |
|---|---|
| Ma et al., ICSE 2017, how cross-project correlated bugs get fixed | **The main text was not obtained** (double paywall at IEEE/ACM; Semantic Scholar and OpenAlex both confirm closed, no repository holds the full text). **But the authors' own replication package was obtained**, and it contains far more than the slides |
| Ding et al., APSEC 2017, an empirical study of downstream workarounds | **Not obtained, and beyond abstract-level information almost nothing was found**. The copy the previous review round found is **now 404**, and Wayback has no snapshot |
| The five-dimension evidence framework for patch correctness (arXiv 2611.10837) | **Obtained in full and read** — ⚠️ **but every quotation in that section is a Chinese-sourced paraphrase; the whole section contains exactly one English fragment** (`require prospective empirical testing`). **Before adopting its instrument, the English originals must be fetched from the PDF**; see the hard gate in §3.1 |
| **Yan et al., EMSE 2023, how programmers fix bugs as workarounds** (an unexpected find) | **Obtained in full**, open access |

---

## 1. Ma et al., ICSE 2017

### 1.1 What was obtained

The main text was not obtained. But **the authors' official replication package** was found: `https://github.com/njuap/ICSE2017`, which contains the complete manual-inspection procedure, the complete questionnaire together with **every single response and 350 free-text answers**, **the raw data table for the 271 pairs**, and **image files of Figures 1–7 as formally published**.
→ The conclusions below come from **the authors' own slides and replication data**, not from the main text. No verbatim sentence from the main text can be given.

### 1.2 Scale verification (the previous review round's numbers are right, but with one addition)

- **271 pairs** of cross-project correlated bugs ✓ (confirmed independently three ways: the slides, the data table having exactly 271 rows, the manual-inspection document)
- **204 projects** ✓, **7 seed projects** ✓ (numpy, scipy, astropy, ipython, scikit-learn, matplotlib, pandas)
- **116 responses, 17.2% response rate** ✓ (676 invitations, 116 responses within 15 days: 32 upstream questionnaires + 84 downstream questionnaires)
- **Addition (missed in the previous round)**: the 271 were manually filtered out of **542 candidate pairs**, with **each of the three authors confirming independently** (2016-04-03 to 04-22); there is also a control set of **at least 350 within-project bugs**

### 1.3 The classification numbers are right, but **they were attributed to the wrong source**

- Under the slides' "manual inspection" item it is indeed: **local workaround 60 / restrict the upstream version 8 / do nothing and wait for upstream to fix 49**
- **But these are counts from the manual inspection of the 271 pairs (117 of which were coded), not questionnaire results**
- The questionnaire asked the same thing (what downstream usually does, multiple choice, n=84) and gives a **very different** shape: local workaround **75 (89.29%)**, restrict the upstream version **42 (50.00%)**, do nothing **28 (33.33%)**, switch to a different upstream **7 (8.33%)**, other **14 (16.67%)**

→ **Any citation must state which one it is**: either "the manual inspection of the 271 pairs" or "self-report in the questionnaire".

### 1.4 Decisive question one: **does it track what becomes of a workaround after it is merged? It does not.**

**This is a clean negative, and our claim therefore survives.**

- **The published data table simply has no such field.** The columns are: the upstream and downstream issue numbers, reporter, fixer, status, number of files changed and lines added/deleted, plus a citing author. **No survival time for the workaround, no removal event, no follow-up, no decay, nothing about what it broke.**
- **The slides put it in "future work", not in the results**: the conclusions page says **"Future work: Workarounds. Tool support."**; the Implications on the workaround page say 「**tooling to support the synthesis and maintenance of workarounds**」 — a recommendation for future tools, not a measurement.
- **The only forward-looking material is Discussion-level opinion data**: the questionnaire asked whether it is necessary to notify affected downstream projects when upstream fixes the bug → yes 58 (69.05%) / no 26 (30.95%). In the free text, developers **say** they would remove workarounds (for example "Remove the workaround", "Downstream developers could clean the workarounds for their code", "so know how long we have to maintain our own backport of the fix").
  → **These are statements of intent in a questionnaire, never a measured trajectory for a workaround that was actually merged.**
- **Figure 7 is a false lead**: the replication package's description calls it "reporters and **restorers**", which looks like "who removed the workaround". It is not. It is two bar charts that break down, by relationship to the downstream project (owner/watcher/fork/stargazer/other), **who reported the upstream bug and who fixed the upstream bug**. Reporters total 271, fixers total 210. **It is the authorship of the upstream fix, not the removal of a downstream workaround.**

**A limit that has to be declared**: without the main text we cannot rule out that some sentence in sections four or five reports a survival number. But **the published dataset is structurally incapable of supporting such a number**, and the authors' own slides put workarounds in future work. → Judged a **high-confidence negative**.

### 1.5 Decisive question two: **does it characterize what condition a workaround hangs on? Qualitatively yes, and with exactly one example; no distribution.**

**This is the single most load-bearing item in the whole report, and it cuts both ways.**

**The paper's Figure 6 is precisely our hypothetical example.** In the replication package, `Fig.6 (A version-dependent workaround).png` is a real astropy diff:

```
-    format_ufunc = np.vectorize(do_format, otypes=['U'])
-    result = format_ufunc(values)
+    if NUMPY_LT_1_7 and not np.isscalar(values):
+        format_ufunc = np.vectorize(do_format, otypes=[np.object])
+        ...
+        result = format_ufunc(values).astype('U60')
+    else:
+        #for newer numpy's, this just works as you would expect
+        format_ufunc = np.vectorize(do_format, otypes=['U'])
+        result = format_ufunc(values)
```

The slides abstract it into `if numpy_version < 1.7: / else:`, and label the "problem" as "**version-dependent codes**" and "**adding maintenance burden**".
Developer free text repeatedly points at this mechanism of conditioning on version, for example "you usually have to code a work-around for buggy and non-buggy versions of the upstream code", "**adding version-dependent code to the project, increasing maintenance burden**", "preferably the workarounds are only used in the situation when the bug still exists in the upstream project".

> **So the category "workaround conditioned on version" is not ours to discover; Figure 6 must be cited and this stated outright.**
> **But neither the slides, nor the figures, nor the questionnaire, nor the 271-pair data table contains any distribution over "version check / capability probe / try-except / unconditional".** And the distribution is exactly what we want to measure.

---

## 2. Ding et al., APSEC 2017 — **not obtained; this is the real gap in this report**

The copy the previous review round found **now returns 404** (the whole repository 404s), **Wayback has no snapshot**, and scanning that domain and related paths turns up nothing either. Search engines still index that link, so it will keep resurfacing as a lead, but **the file cannot be retrieved**.

Correct identifiers: **DOI 10.1109/APSEC.2017.38**, IEEE document number **8305954**, APSEC 2017 pages **318–327**. Semantic Scholar and OpenAlex both have it as closed with no repository full text.
(Note: some indexes write it as `.39`; Crossref gives `.38`.)

**Only abstract- and index-level information, all of it marked unverified:** it takes **the 60 bugs that have a downstream workaround from that same 271-pair dataset**; it reports that workarounds and the corresponding upstream fixes **differ significantly in code size and structure**; that **three kinds of cross-project bug are usually worked around**; that there are **four common workaround patterns, covering 37 bugs**; and that **39 of the 60 relate to Python 3 incompatibility**. Second-hand descriptions render those four patterns as **transformations of code shape** (converting the inputs into a processable form, correcting the outputs after the call, replacing the buggy upstream method with a similar one), with the selection criterion being to change as little as possible.

> **This paper cannot answer either decisive question.** The abstract shows no sign of any forward tracking, and "the four patterns" reads like **the shape of the change** rather than **the guard condition on the change** — **but that is an inference from an abstract, which is exactly the practice the user has forbidden.**
>
> **This is currently the only place our claim is still exposed**, because of the three papers only this one is about downstream workarounds from beginning to end.
> The remaining realistic routes: an institutional subscription, interlibrary loan, or writing to the authors directly.

---

## 3. The five-dimension evidence framework for patch correctness (arXiv 2611.10837) — read in full

### 3.1 Two things that must be said first

1. **It self-labels as 「TECHNICAL REPORT」, not a peer-reviewed paper**;
2. It is a **literature audit**, not an original empirical study.

→ **Adopting its dimensions means citing an unreviewed technical report.** That has to be written into the paper.

> # 🔴 A third thing (added 2026-12-12, **to be resolved before adopting its instrument**)
>
> **This section's quotation-labelling scope is the opposite of the other papers in this file — and this is precisely the paper whose five-dimension instrument this project intends to adopt.**
>
> **The facts**: every load-bearing quotation in this section (the wording of the five dimensions in §3.2, the three sentences in §3.4, the constraints on our four fields in §3.5, the three constraints in §3.5 that must be adopted, the six rows of Table 6) **is a Chinese-sourced paraphrase**. The **only** English fragment in the whole section is `require prospective empirical testing` at the end of §3.3.
> **By contrast**: in the same file, §1 keeps the English diff of Figure 6 verbatim, §4 keeps the whole English sentence of Yan et al.'s future work, and §2 keeps the English title and page range — **"full text obtained ⇒ verbatim English available" is the pattern for the other three papers in this file; the third one is exactly the reverse.**
>
> **Handling (labelling layer only; no content changes)**: every sentence in this section labelled "**its own words**", "§X.Y its own words", or set in 「」 **is to be read as a paraphrase, not a verbatim quotation**. A paraphrase can support judgements of the form "what it did / what it requires"; it **cannot be used as a quotation in a paper, nor to argue about its wording**.
>
> ⛔ **Hard gate**: **before adopting those five dimensions (or its Table 6, or its three constraints), the English originals must be fetched from the PDF.** When an unreviewed technical report is cited, the accuracy of the quotation is the only line of defence; back-translating a paraphrase into English for submission is a practice this project expressly forbids.
> ⚠️ **To verify (checklist)**: the English names and definition sentences of the five dimensions; the three sentences in §3.4 (the Appendix A sentence + the §3.2 sentence + the three-factor decomposition in §3.1); the §7.1 sentence about the four kinds of execution result; the §3.4 sentence "no composite score"; the three English labels of the three-valued missingness; the English row names of Table 6's six rows; and its definition sentence for the unit of analysis.

### 3.2 The five dimensions (**paraphrase**, not its own wording — scope in §3.1, third thing)

1. **Test provenance and exposure**: record, at every stage of repair and evaluation, which component can see the tests, the reference patch, the assertions, or the execution results. 「test source hidden while its pass/fail verdict guided candidate selection」 is classed as search-visible evidence.
2. **Behavioral scope**: record which property was checked (issue reproduction, regression preservation, agreement with the reference on generated inputs, crash and memory safety, discrimination among the candidate pool). **Paraphrase: 「code coverage records whether execution reached the changed statements, while the rule for 「what the expected result is」 is recorded under the oracle-basis dimension.」**
   > 🔴 ⚠️ **The same sentence is attributed to two different locations in this file; one must be wrong (checked 2026-12-12)**: here it is hung **under dimension 2, "behavioral scope"**; while the first item of §3.4 labels **the same sentence** as "**the sharpest sentence (Appendix A)**". **They cannot both be right.** ⚠️ **To verify: the exact location of this sentence in the original — the body of dimension 2 in §3.2, or Appendix A?**
   > **Handling**: until it is re-checked, **this sentence must not be cited with a location attribution**; the argument it carries ("coverage ≠ a valid expectation, and the two are recorded under different dimensions") **holds under either location**, so the argument is unaffected — only the provenance is.
3. **Oracle basis and dependencies**: **record two sources** — the runtime oracle that issues the verdict during validation, **and** the evaluation reference that labels each verdict correct or incorrect.
4. **Execution integrity**: record the execution environment, the test-selection and log-parsing rules, the resource budget, the handling of timeouts and errors, the number of repeated runs and the acceptance rule across multiple runs.
5. **Annotation adjudication**: record the adjudicator, the artifacts inspected, the verdict categories, the sampled population; **uncertain verdicts keep a category of their own**.

### 3.3 Corpus

**39 sources = 32 original empirical studies + 1 institutional technical audit + 6 prior classification baselines**; of these, **33 items** were coded along the five dimensions.
46 searches were executed on 2026-10-25, followed by 24 targeted full-text and section retrievals; the candidate ledger records 57 evaluation records (32 duplicates, 15 documented exclusions, 2 preprints pending, 8 newly added).

**The limitation it admits itself (adopting its instrument means admitting this too)**: 「coded entries and numeric denominators were cross-checked by the authors against section and table locations, **with no separate multi-rater blind labelling procedure, so no inter-annotator agreement statistic is reported**」; and it says that its consistency and practical effect "require prospective empirical testing".

### 3.4 It **explicitly** separates "the test ran" from "whether the expectation holds up" — and splits it **three** ways, not two

- The sharpest sentence (⚠️ **provenance to be verified**: §3.2 dimension 2 of this file hangs the same sentence under "behavioral scope", while here it is labelled "Appendix A" — one of the two must be wrong, see the note at §3.2 dimension 2): **「code coverage records whether execution reached the changed statements, while the rule for 『what the expected result is』 is recorded under the oracle-basis dimension.」** (**paraphrase**, not verbatim)
- §3.2: **「the relevant assertion determines whether a wrong output will be detected: a test can execute the changed statements without checking the affected behavior.」**
- §3.1 gives the three-factor decomposition outright: 「inferring from a passing test that the requirement is satisfied depends on three things: which behaviors the test suite covers, whether its expected result is valid, and the execution environment.」

**Its terms are 「execution integrity」 versus 「oracle basis and dependencies」.**
**And it has a third dimension our two axes do not have: annotation adjudication** — human judgment at the requirement level, with explicit 「correct / incorrect / uncertain」 categories.

### 3.5 What it specifically constrains in our four-field record

| Our field | Its counterpart, and the gap |
|---|---|
| Oracle provenance | Falls under 「oracle basis and dependencies」, **but it requires two values**: the runtime oracle that issues the verdict **+** the evaluation reference that labels the verdict correct or incorrect. → **By its standard our single field under-records; it must be split in two** |
| The environment in which the oracle applies | Falls under 「execution integrity」 |
| Whether it was actually executed | Falls under 「execution integrity」, **but it wants something finer than a boolean**. §7.1, **paraphrase** (not verbatim, see §3.1 third thing): **「a timeout, an infrastructure error, a skipped assertion, and a behavioral failure do not mean the same thing. Excluding unsuccessful executions changes the population being evaluated.」** → **Our yes/no flag flattens the four categories it insists on separating** |
| Where in the stack the observation sits | **It does not have this dimension.** The closest, 「behavioral scope」, is classified **by property**, not **by location**. → **This is our addition; good for novelty, but it also means we cannot claim the whole record is inherited** |

**Three constraints that must be adopted rather than fought:**
1. **No composite score.** §3.4: 「these dimensions are descriptive, not a numeric quality score. Strong evidence on one dimension does not automatically compensate for weakness on another.」 → **If we combine several axes into one index, we contradict the very framework we cite.**
2. **Missing values are three-valued**: 「not established in the material inspected」 is distinct from 「a documented absence」, and both are distinct from 「outside that study's endpoint」. → **We only have one code, 「uncertain」, which is not enough.**
3. **Denominator discipline**: numeric results from different candidate populations are kept apart; a study covering several targets should **report each denominator with its own result**.

**Its Table 6, 「the minimum record needed to interpret a repair result」**, is the artifact most comparable to our record, in six rows: task and exposure / candidate generation / test manifest (「oracle provenance」 lives here) / execution record (environment and per-component versions, commands, per-test status, retries, skipped and unresolved executions) / adjudication / aggregate results.

**A unit mismatch that must be resolved**: its unit of analysis is 「one evaluation verdict issued on one candidate patch or one test suite under given execution conditions」. Our unit is one fix inside a harness. **Adoption requires an explicit translation; it cannot be carried over directly.**

**It tracks nothing after the merge.** The §7.2 sentence 「the sequence also reveals when additional validation overturns a previously accepted patch」 is about stages **inside the same validation pipeline**, not a reversal after merge. §8.4 is about longitudinal re-runs of **benchmarks**, not patch lifetime. The full text has no analysis of reversal, withdrawal, or decay.

---

## 4. The unexpected find: **the best gap citation in the whole project**

**Yan, Zhong, Song, Jia, *How programmers fix bugs as workarounds: an empirical study on Apache projects*, EMSE 2023**, open-access full text obtained (DOI 10.1007/s10664-023-10318-7).

- **200 workarounds, 81 Apache projects**
- **A top empirical software engineering journal, peer-reviewed**
- **Its future-work section, verbatim**:
  > "In future work, we plan to extend our work from the following perspectives: (1) proposing techniques to detect workarounds; (2) **analyzing the evolution of workarounds (e.g., whether workarounds are finally removed after bugs are fully fixed)**; and (3) analyzing the relations between technical debt and workarounds."

> **A 2023 EMSE paper entirely about workarounds explicitly lists "whether workarounds are finally removed" as future work.**
> **This supports our claim about "tracking what becomes of a fix after merge" far more cleanly than anything in the two 2017 papers.**

And this one **is already in `refs.bib`** (`yan_how_2023`); I had only taken it for a paper on the "fixes as expedients" line and had not seen that its future work is exactly our gap.
(It does not cite Ding et al. at all, so it is no help in characterizing the second paper.)

---

## 5. Decisive conclusion

> **None of the three tracks what becomes of a downstream workaround after it is merged, and none gives a distribution over "what condition a workaround hangs on".**

- **Forward tracking**: for the first and third papers this is **a genuine negative** — the first paper's published 271-pair dataset simply has no survival, removal, or follow-up field, the only forward-looking material is questionnaire intent data, and the authors' own slides put workarounds in "future work"; the third stops at the moment of evaluation and never looks later. **And EMSE 2023 writes this out explicitly as future work.**
- **Conditioning**: the first paper is closer than the previous review round assumed — **its Figure 6 is a real `if NUMPY_LT_1_7 ... else` version guard**, and it names "version-dependent codes" as a problem. **So this category is not ours to discover**; but it has no distribution whatsoever over "version check / capability probe / try-except / unconditional", and the distribution is what we want to measure.
- **The only risk still exposed is the second paper** (Ding et al.): the full text cannot be obtained, and it is about downstream workarounds and their "four common patterns" from beginning to end. Abstract-level evidence suggests those four are **transformations of code shape** rather than guard conditions, **but this cannot be verified, and we do not pretend it has been.**
  → **Before any novelty claim goes in front of reviewers, this PDF must be obtained through an institutional subscription or by contacting the authors directly.**
