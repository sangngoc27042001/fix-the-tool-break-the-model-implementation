# Pilot experiment report for Paper 2

2026-12-12. **This file is the pilot evidence record for Paper 2 (`spec/05-proposal/PAPER2-test-scope-{zh,en}.md`); it is not part of the proposal.**

Pilot evidence carries two things and no more: it shows that the phenomenon really happened, through concrete instances, and it shows that the quantity can be obtained and roughly what that costs (feasibility). **It is not a result, not a finding, and not the answer to any research question in the proposal.** By Gate 0 of `general-negative-results-placement`, the aggregate numbers below do not measure this study's contribution; they measure the yield of the instrument and the shape of the corpus. No reviewer will ask for them at the proposal stage, and each one serves exactly one design decision. They are therefore moved out of the proposal body and its appendices as a block, and kept here.

**The corresponding sentence in the proposal body, which appears exactly once**: a pilot reading confirmed that this quantity can be read off public repositories, and it exposed the need to widen the sampling frame to take in those two repositories; the method and the results are in this report.

**How to put it back**: if a reviewer asks for evidence of feasibility, add the yields of the three linking paths from §2 below, together with the stratification facts from §3, back as a single appendix table, and add one pointer sentence in Study Design. At that point it moves from T1b to T1a, an appendix data table with no narrative in the body.

---

## 1. Measurement definitions for this round of evidence

- **Evidence window**: 2026-12-11 (the advisory census) and 2026-12-12 (static reading of two repositories).
- **Instrument**: the read-only GitHub REST API (both the repository-level and the global advisory endpoint, taking the union), plus static reading of the full history of local blobless clones of seven repositories, plus static reading of two main repositories at one HEAD.
- **Not done**: no test was run, no vulnerability was reproduced, no PoC was constructed, no maintainer was contacted, and no agent was run.
- **Sampling frame, stated plainly**: on the functional side it is a convenience sample of **two main repositories at a single HEAD**; on the security side it is **the part of one advisory census that can be linked to a fixing commit**. Neither is a random sample, and **no proportion here is an estimate for a population**.

## 2. Feasibility: the cost structure of obtaining this quantity

55 repositories / 1,387 advisories. After stratifying into six types, the LLM agent systems come to 53 repositories / 1,327 advisories / 927 carrying a CVE; the adapter layer, 2 repositories / 60 advisories, is listed separately as a non-agent control and enters no agent count.

The three paths from an advisory to a fixing commit, and their yields:

| Path | Count | Share of 1,327 |
|---|---|---|
| P0, the advisory itself links a commit directly | 301 | 22.7% |
| P1, a commit message cites the project's own advisory id | 44 | 3.3% |
| P2, the patched version matched against a tag | 949 | 71.5% |

**The three paths are not exhaustive.** 301 + 44 + 949 = **1,294**, and the shares add to **97.5%**: of the 1,327 advisories, **33 (2.5%) match none of the three paths**, having no directly linked commit, no parsable patch reference and no tag that lines up. Those 33 **have not been excluded; the three paths simply cannot reach them**, and in the full study they are a class whose counting base has to be reported on its own.

**The three yields differ by an order of magnitude.** Of the 301 P0 advisories, **160 (53.2%)** carry a change to a test file. The fixing commits referenced by those 301 P0 advisories come to **274** after deduplication.

> **⚠️ The 274 and the 162 in §4 rest on different counting bases and are not comparable.** The base for 274 is every fixing commit referenced along **the single P0 path**; the base for 162 is **the five source classes taken together**, with the further filter "carries a change to a test file" applied (70+71+18+2+1=162). That 162, spanning more paths, is smaller than 274 on one path is exactly what shows the two are not filtering for the same thing. **The exact filter behind 274 (whether it covers the commits referenced by all 301 advisories, or only those referenced by the 160 among them) has not been checked item by item in this report, and it must be re-derived from the data before any use.**

P2 has the widest coverage but what it produces is the haystack rather than the needle: over a sampled range the median is a dozen or so commits and a few dozen files.

**For 15 repositories this search found no advisory at all.** Under this project's rule that is recorded as "this search found none, and the recall is unknown", not as "there are no security problems".

→ **This cost structure fixes the proposal's sampling frame**: on the security side the union of both endpoints has to be taken, and the full counting base has to be reported rather than only the part that can be linked up.

## 3. The measured reason for not pooling

"A security fix comes with a test" simply does not hold across projects:

| Project type | Linkable fixes | Of those, with a test |
|---|---|---|
| one workflow application | 44 | 43 |
| one chat application | 75 | 0 |

In the latter, the commit messages for security fixes are mostly `refac` and say nothing about security. **The variation within a type is larger than the variation between types.** This is the measured source of the proposal's design decision never to pool the layers, and the proposal body keeps only that decision, without these two numbers.

## 4. Which classes these tests fall into: instances, not a distribution

**162** deduplicated fixing commits carry a change to a test file (by type: general framework 70 / applications with an agent loop 71 / adapter layer 18 / coding agent 2 / real-time voice 1). Each source class can supply three to five first-hand instances. In **11** of them the "test change" adds zero assertions, under a mechanical criterion: zero added assert statements and zero added test functions.

**It is a convenience sample, and no proportion is reported.** That is exactly why RQ1 of the proposal is a question rather than a result.

First-hand instances of the five source classes in the pilot corpus (commit-level evidence is in the appendices of the two predecessor files, D4 and D10):

| Source | Pilot instances | Note |
|---|---|---|
| ① one reproduction (a PoC, or a single hard-coded literal) | 5 | |
| ② a handful of literal variants | 5 | |
| ③ a subset copied out of the list the code under test holds | 5 | occurs independently across three types: coding agent, general framework, and applications with a loop |
| ④ recorded values taken from real external responses | present, not counted | in one repository about half the provider tests were switched to record-and-replay, but which models get recorded is still picked by hand |
| ⑤ assertions on the shape of the output itself | 4 | |
| the value set is enumerated at run time from a source outside the repository | **1** | two IANA registries are snapshotted into the test resources, and the test checks the guard's table line by line |

The last row is the only first-hand instance in the pilot corpus of the cell "what it would look like if RQ1 were false". A targeted search on the functional side found nothing of the same kind. **Under the rule, that is recorded as "this search found none, and the recall is unknown", and it must not be treated as the outcome variable of that question.**

## 5. Availability of the downstream signal

In the first batch of corpus material (556 advisories), **64** summaries contain wording about a bypass, an incomplete fix or a regression. By project: PraisonAI 36, AutoGPT 10, zed 4, pydantic-ai 4, langflow 3, crewAI 2, langroid 2, Roo-Code 1, codex 1, langchain 1. Only **2** of them write the bypassed advisory id out verbatim in the summary.

→ **Linking an advisory to its predecessor is almost always manual work** and cannot be done by string matching. The cleanest case: one editor published three bypass advisories against the same terminal-command allow list on a single day.

⚠️ The wording filter in this section **has not been rerun** since the typology was extended to 1,387 advisories.

## 6. Two instrument errors (which we have to write down ourselves)

| Item | How the predecessor put it | What we measured first-hand | Nature |
|---|---|---|---|
| whether an advisory carries a commit reference | "**0** across eight repositories" | the repository-level endpoint never populates that field at all and always returns empty; roughly four in ten of the global endpoint's advisories carry a commit reference | **instrument error; the "0" is withdrawn** |
| a commit message citing an advisory id | a proportion measured on one repository, taken as the general rule | reproduced exactly on that repository's full local history; the other six repositories together yield one such commit → about 3% across all types | **over-generalization; now reported by stratum** |

> **The rule the two of them produce** (already written into the proposal's Study Design as a decision rule fixed in advance): whenever there is no signal, first check whether the instrument can produce the target variable at all; and any quantity whose numerator is "we searched and did not find it" is reported only as a lower bound or an interval, always with the channel and the instrument stated as qualifications.

## 7. Where mechanical coding failed (the empirical reason for coding by hand)

This round did mechanical feature extraction only: counting parametrize, counting assert, counting status codes, counting test functions. It **cannot separate** a loop that walks the list held by the code under test from a loop that walks a string of literals, and that is precisely the boundary between source ③ and source ②. Parametrized style also makes ③ look like ⑤.

→ This is the empirical reason the proposal commits to manual coding, to two independent coders, and to reporting agreement field by field. It is not a methodological habit.

## 8. Still not done

- For the class of applications with an agent loop, the loop itself has not been verified in code one application at a time, and that verification is the precondition for the class's count to hold.
- Manual coding has not been carried out.
- **Nothing was run**: the proposal's statement that the test suite raised no alarm over one hundred and nineteen days rests on the fact that no commit touched that test file during the period, plus one test that writes the default behaviour in as the expected value. It rests on **no historical CI result of any kind**.
- Three advisory-to-commit links have not been verified.
- Whether one place holds a second independent list has not been checked in the code.

## 9. Process debt: a search-recall shortfall

The eight papers read this round (`2610.04921`, `2607.28871`, `2607.00990`, `2606.28430`, `2606.18168`, `2609.20804`, `2608.08239`, `2611.39113`) had **0 occurrences across every draft in this project** beforehand, and at least five of them land directly on Paper 2.

**The failure type is a search-recall shortfall, not building a claim on absent evidence.** The two errors call for different remedies and have to be recorded separately.

**The concrete lesson**: a search for prior occupancy has to run on near-synonyms of the outcome variable, not on the object alone. Four phrases, `multi-faceted`, `building to the test`, `validation evidence` and `test adequacy`, each turned up one paper, and not one of them contains any of this project's object words (harness / agent system / provider).
