# Read in full: Yin et al., *How Do Fixes Become Bugs?* (FSE 2011)

Reading level: **first-hand reading in full**. PDF source `https://www.eecg.toronto.edu/~yuan/papers/fse11.pdf`, 418,119 bytes, extracted with `pdftotext -layout` into 794 lines / 98,412 characters, stored in `/tmp/yin/`. Authors: Zuoning Yin, Ding Yuan, Yuanyuan Zhou, Shankar Pasupathy, Lakshmi Bairavasundaram.

---

## 1. How it defines an "incorrect fix" (verbatim)

> **"A bug fix fx is defined as an incorrect fix if there is another following bug fix fy that fixes either a new problem introduced by fx, or the original problem that was not completely fixed by fx."**

The mechanism for finding candidates, verbatim:

> **"if a latter change fy overwrites or deletes the code written in the previous change fx or fy just adds code in the proximity (+/-25 lines) of fx, we regard fx as an incorrect fix candidate for manual examination."**

The second, auxiliary mechanism is a keyword search in bug reports / change logs (for example: *"this patch fixed a regression introduced by the fix in Bug 12476"*). The paper itself says the first mechanism is the more comprehensive one. After candidate generation, **everything is judged manually**, and only fixes that **can be linked to a bug report** are kept (non-essential changes, features and renamings are all excluded, citing [16]).

**So its outcome variable is: is there a later fix landing in the same place?** This is the same shape as "re-fixed" and "extended" in this project's four-dimensional outcome vector — it is **code archaeology**, not a correctness judgment. What is called "incorrect" is defined by **subsequent human behavior**, not by any executable criterion.

## 2. Scale and numbers (answering "is the data easy to find?")

| Item | Count |
|---|---|
| Four OSes (1 commercial + FreeBSD / OpenSolaris / Linux 2.6) | 4 |
| Randomly sampled bug fixes | 2,000 (500 per OS) |
| Of those, post-release and entering manual inspection | **970** |
| Judged incorrect | share **14.8%±2.9% ∼ 24.4%±3.7%** |
| A second set sampled for the pattern analysis (race/deadlock/overflow/leak, 20 each × 4 codebases) | **320** |
| Consequence distribution of incorrect fixes | crash 14.0% / hang 8.4% / data corruption or loss 15.4% / security 5.6% / performance 7.0% / functional error 45.1% — ⚠️ **the six items sum to 95.5%, and this record does not account for the missing 4.5%** (checked 2026-12-12). All six figures carry one decimal place, so **rounding cannot explain 4.5pp**; and this record has **no "other / unknown" item**. ⚠️ **To verify: does the original distribution table have a seventh item (other / unspecified), or are these six classes simply not exhaustive?** **Until that is re-checked, these six items must not be treated as a partition of "incorrect fixes", and no item may be renormalized by dividing by 95.5%.** |
| By defect type | concurrency **39%** (race 49%, deadlock 35%) > semantic 17% > memory 14% |
| Human factors | the fixer's knowledge of the files involved is 10.9% for incorrect fixes and 16.6% for correct ones, while **the most knowledgeable person who could have been chosen is at 63.1%**; 27% of incorrect fixes were made by someone who had never touched that file |

**Threshold reference**: to support claims of this kind, it manually judged **1,290** fixes, across 12 years and 4 codebases.

## 3. Does it touch the "testing" layer at all — **no; the whole paper has only two inferential sentences**

The **entire** empirical content about testing in the whole paper is this:

> End of §3: **"Since regression testing had already been applied before releasing the fixes, it also indicates general testing techniques may need to be tailored to be more effective in capturing the errors in patches."**

This is **inferred from the release process**: "these are post-release fixes, the process mandates that regression tests are run before release, therefore testing did not catch them." **It ran no tests, looked at no test results, measured no coverage, and did not separate "a test ran and passed" from "there was no relevant test at all."**

> §1 (the deadlock example in Figure 2): **"This deadlock was obviously not discovered during regression testing."**

A single case, asserted, with no evidence.

The end of §4 and §4.2, "how we can leverage those patterns to detect incorrect fixes in the testing process", are **normative recommendations** (run checkers incrementally, use program slicing with the patch as the slicing criterion, use [30,28] to find other sites with the same pattern), not measurements.

**Conclusion: in this paper, "it appeared to pass the tests" is an unexamined premise, not a measured quantity.** Its implications column says "testing techniques may need to be tailored to patches" — that is the question it leaves behind, not the question it answers.

## 4. Its own account of its related work (§6), the verbatim essentials

It distinguishes itself from [6, 36, 33, 13] on three points: (1) it works on large OS code rather than on applications of a specific type; (2) it covers both commercial and open-source code; (3) **"Previous studies more focused on measuring incorrect fix ratios, while we went much beyond"** — that is, beyond the ratio it adds error types, patterns, and human factors.

Predecessors it names: Śliwerski et al. (automatically locating fix-inducing changes; Fridays are more error-prone), Purushothaman et al. (a Lucent switching system, focused on one-line changes), Gu et al. (three Apache projects, centered on a new patch-validation tool).

The three items of future work it states in §7: a more comprehensive study of fixes for semantic defects, extension to non-OS applications, and **building checkers from these patterns**.

---

## 5. What this means for the direction "studying the correctness of fixes — appearing to pass the tests while actually introducing a problem"

**It does not occupy this cell.** What it occupies is "the share of fixes that are later re-fixed, the distribution by defect type, and the fixer's knowledge of the code." Its outcome variable is archaeological, and on the testing layer it has only one sentence inferred from the process.

**But that does not make this cell empty — the real occupants are elsewhere, and they must be read first:**

1. **The APR overfitting literature.** *"passed the tests but is wrong"* is precisely its defining problem: Qi et al. (ISSTA 2015) on patch plausibility/correctness analysis for generate-and-validate systems; Smith et al. (FSE 2015) *Is the cure worse than the disease? Overfitting in automated program repair*; and the whole subsequent line of automated patch correctness assessment. **The difference is in the object**: that line studies **machine-generated patches** on **a benchmark test set plus held-out tests**; the user's question is about **human (and agent) fixes in real repositories**. Whether that difference is enough to carry a paper depends on whether, after reading, we can state clearly that "in real repositories, the magnitude and the mechanism of this thing differ from what they are on benchmarks."
2. **The supplementary / incomplete fix literature.** Park, Kim et al. (ICSE 2012) *An empirical study of supplementary bug fixes* — incomplete fixes in human code, with the same outcome-variable shape as Yin's.
3. **JIT defect prediction / fix-inducing change** (the Śliwerski, Kim, Kamei line) — they predict "will this change introduce a defect", and likewise do not measure "what the tests said at the time."

**So the only defensible opening is the testing layer itself**: for every fix judged to need a re-fix, **actually run the tests as they stood at the time**, and separate these three cases —
(a) a relevant test existed, ran, and passed (genuinely "appeared to pass");
(b) a test existed but did not cover the path that was changed at all;
(c) there was no relevant test whatsoever.
Yin mixes all three into that one sentence, "regression testing had already been applied". **Fifteen years later these three are separable** — the CI logs exist, the test suites are runnable, and the agent harnesses are JS/TS/Go with suites that run in minutes.

**That sentence is the direction itself, not the title "the correctness of fixes."** At the level of the title it was taken long ago; at the level of what can be executed it is not taken.
