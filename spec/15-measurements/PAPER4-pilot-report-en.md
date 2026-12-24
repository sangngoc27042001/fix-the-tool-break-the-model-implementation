# Pilot evidence report for Paper 4

2026-12-12. **This file holds every aggregate number from the pilot evidence for Paper 4 (`../05-proposal/PAPER4-repair-generalization-zh.md` / `-en.md`).**

> **Why it is kept separate.** The ruling was that pilot evidence can serve as a motivating example and nothing else, and that **no aggregate number enters the body.** The test for which is which:
> **Stays in the body**: a concrete story, with a date, about one thing that actually happened.
> **Moves here**: any aggregate number, meaning a proportion, a count, a share, a ratio, an interval, or anything counted out of a total.
>
> These numbers carry two things: **motivation** (this really happened) and **feasibility** (this quantity can be obtained, at roughly this cost). They are not results, not findings, and not the answer to any of Paper 4's three research questions.

---

## 0. The change of unit on 2026-12-12 and what it does to this report

RQ1 of Paper 4 changed its unit of analysis, from "one repair paired with one act of relocation" to **"one relocation event carried out by the maintainer"**, and the formal sampling frame changed to the **8,260 merged PRs that close an issue** which the project has already assembled (nine agents, cut-off 2026-12-09; the list and the per-repository counts are in `../../001_data_crawling/data/`). The numbers in this report **are not promoted to results along with it**; they still carry motivation and feasibility and nothing more. Their relation to the formal measurement is this: this report is an exhaustive reading by a single reader, with no coding manual, at one HEAD of three repositories, whereas the formal measurement is two-coder coding, stratified by repository, sampling from a frame of 8,260 PRs.

**The newly added fifth chain, the convergence in qwen-code on 2026-09-15, is not in this report.** All of its numbers (36 files, +3,190/−290; 10 entries in `REASONING_PROFILES`; 10/10 of them a vendor name or a vendor × protocol name; the new module on day 34 after the convergence; and the 20 → 25 / 8 → 9 pair that differs by measurement definition) are carried by the evidence indexes of D1 and D9. The body of Paper 4 uses one fact out of them and no more, that all ten values are identities and not one of them concerns the shape of the data, and it notes that the same event is cited by two other papers. **This report does not duplicate those numbers, so that one event does not leave three mutually drifting copies across three directions.**

---

## 1. The sampling frame and what kind of frame it is

**A convenience sample.** The frame is: three main coding-agent repositories that are public, active, and that drive a multi-turn tool loop under default settings, read statically at one HEAD, plus the commit-by-commit history of a handful of specific files. The three repositories were chosen by us for prominence and availability, and **they constitute no population at all**.

- **A single reader**, no coding manual, no second annotator, no agreement coefficient.
- **Static reading only**: no harness was run, nothing was built, no code in any repository was executed, no minimal reproduction was constructed, and no maintainer was contacted.
- Evidence dates 2026-12-11 / 2026-12-12; for the HEADs see appendix A of `../05-proposal/PAPER1-guards-and-remediation-zh.md`.
- **No number in this file may be read as a distribution, and none of them may enter the body of Paper 4.**

## 2. Instance counts for the state of the two halves (four chains; the three repositories read statically, plus one case that falls outside the frame)

| Chain | The action half | The condition half | Outcome of the relocation |
|---|---|---|---|
| qwen-code `reasoning_content` | a small function lifted from `mistral.ts` into the shared `provider/utils.ts`, **unchanged** | left inside each provider's own branch; three provider files each hold an identity condition of their own | the action moved, the condition did not |
| opencode Mistral tool identifier | the normalization logic lifted into a new `protocols/utils/mistral-tool-id.ts` (34 lines) | the second fix **no longer needs** a condition: it asserts a shape rule, `/^[A-Za-z0-9]{9}$/`, over every identifier produced | the condition was dissolved |
| goose git configuration hardening | the flag `--no-ext-diff` added once at each of three call sites (**not** into `git_command()`, created 67 days earlier) | the two-entry list, `safe.bareRepository` plus one more, is **copied three times** at HEAD, identical in all three places and with no common source | the action was duplicated three times, and nothing of the condition is shared |
| cline #8714 | no patch | the truth value of the condition was rewritten by a third party, when the provider added support for that role itself | the fix happened outside the repository |

**Across the four chains, the values read for the state of the two halves are: condition did not move 1 / condition dissolved 1 / action duplicated with nothing of the condition shared 1 / fix happened outside the repository 1.**

> **One correction to the measurement definition (2026-12-12)**: the sampling frame in §1 is a static reading of **three** repositories (qwen-code / opencode / goose), whereas this section carries **four** chains. The fourth, cline #8714, **falls outside that sampling frame**. It is listed precisely because it is the only case where the fix never happened inside the repository at all, and that is exactly the class the in-repository record can never show. **It does not count toward the exhaustive reading of the three repositories; it serves only as an existence proof for the fourth value.**
→ **One instance of each of four values. That shows the variable can take at least four values; it shows nothing about how common any one of them is.**

## 3. Aggregate numbers, chain by chain

### 3.1 qwen-code

| Item | Value |
|---|---|
| gaps between the three verdicts | first → second **10 days** (2026-04-29 → 2026-05-09); second → third **119 days** (2026-05-09 → 2026-09-05) |
| number of condition values in the second fix | 1 hostname **or** **7** literal family names |
| tests shipped with the second fix | 4; **1** of them actually takes one of those 7 values, and no test has reached the other 6 since the day they were written into the code |
| callers of the shared action function | **3** provider files (`mistral.ts` / `cerebras.ts` / `fireworks.ts`) |
| the identity condition each caller holds for itself | `isMistralProvider` = 7 brand substrings + a hostname; `isCerebrasProvider` = hostname only |
| what "119 days with no alarm" rests on | the test file **was not modified** between the two verdicts, verified independently in two ways, through the commit history and by reading the version immediately before the third verdict. **It is not a historical CI result**: this project holds no historical CI records and claims none |

### 3.2 opencode

| Item | Value |
|---|---|
| first fix: length of the list | 2 substring checks → **5** family names (`mistral` / `devstral` / `codestral` / `pixtral` / `mixtral`) |
| values the first fix's tests take | the parametrized test takes **3 of 5**; all of them go down the model-name branch, and the branch keyed on the provider identifier has **0** coverage |
| gap between the two fixes | **55 days** (2026-07-20 → 2026-09-13) |
| size of the second fix | 4 files, +134/−38; a new 34-line utility module plus 86 lines of tests |
| assertions of the second fix | 1 shape rule (nine alphanumeric characters), plus mutual distinctness, plus matching order; **it ranges over no list at all** |
| changes to the five-item list since | **0** (HEAD still carries the same 5 entries) |
| ⚠️ self-stated limit | on the day the first fix was merged, `44b6938b2a` removed `packages/opencode`, **so we must not claim that this test stayed green across the 55 days** |

### 3.3 goose

| Item | Value |
|---|---|
| configuration entries the new function enforces | **exactly 2** (two `-c` flags inside the function) |
| size of the commit that created it | 7 files, +147/−20, including **+85** lines in `tests/git_command_security.rs` |
| gap between the two fixes | **67 days** (2026-07-23 → 2026-09-28) |
| size of the second fix | **2 files only**: one flag added at each of three call sites in `review/handler.rs`, plus +57 lines of tests; `subprocess.rs` **was not touched** |
| that function's entry count to date | tracking `-c` commit by commit: `33a976cfe`=2 → `bc6804922`=2 → still **=2** after the migration in `6e2a515e6` (2026-11-19) |
| copies of the two-entry list at HEAD | **3** (`crates/oi-kit-agent/src/subprocess.rs:40`, `ui/desktop/src/main.ts:271`, `ui/desktop/src/utils/gitBranchIpc.ts:6`), **2 of which arrived in the single commit `33a976cfe3`** |
| occurrences of the second fix's flag in production code at HEAD | **0**; across the whole repository there is **1** occurrence, at `crates/goose/tests/git_command_security.rs:135`, and that is an argument the test constructs for itself |
| ⚠️ unverified | `GHSA-6mg9-3cvh-9939` returns **404 from both** the repository-level and the global advisory API, and of this repository's 12,142 commits only this one mentions a GHSA. **The second leg of this timeline rests on the commit message as its only first-hand evidence** |
| 🔒 | the above states facts about the source code only. **No judgement about triggerability was made, and none of it is to be developed for an outside audience** |

### 3.4 cline #8714

| Item | Value |
|---|---|
| from report to close | created 2026-01-17T23:47:57Z → closed 2026-02-10T19:09:56Z, **24 days** |
| delay before the root cause was posted | **3 minutes** (a bot, 2026-01-17T23:50:35Z) |
| delay before the reporter's update | **2 days** (2026-01-19T20:00:04Z) |
| total timeline events and their composition | **12**: 1 commented + 4 labeled + 2 mentioned + 2 subscribed + 2 commented + 1 closed |
| linked fixing PRs | **0**; `cross-referenced` **0**, `referenced` commits **0**; `state_reason = completed` |
| ⚠️ unverifiable item | the file and the condition name the bot pointed to no longer exist at HEAD after the repository was restructured, so **"that code survived unchanged" cannot be verified** |

## 4. Measuring where mechanical coding fails (the empirical reason manual coding is required)

We tried replacing manual coding with regular expressions on 40 fixing diffs:

| Verdict | Count |
|---|---|
| judged an identity condition | 17 |
| judged a data-shape condition | 5 |
| **no match** | **13** |
| tie | 1 |
| could not be parsed | 4 |

**How it fails, which is the useful part**: of the 13 "no match" cases, **at least 4** do belong to the class we are looking for; the 23 identity hits in one PR **come mostly from model names inside test files** rather than from the implementation; and while mechanical feature extraction can count parametrizations and assertions, it **cannot separate a loop that walks the list held by the code under test from a loop that walks a string of literals**, which is exactly the boundary Paper 4 uses to locate the two halves. Details are in `pilot-40-diff-automated-INSUFFICIENT-2026-12-11.md`.

## 5. What this pilot evidence establishes, and what it does not

**Established (feasibility)**: the state of the two halves can be read off a static reading of the fixing diff and the commit message, at a cost measured in person-days; the variable can take at least four values; mechanical coding fails, and both the way it fails and what it costs are known.

**Not established**: any proportion; how common any one value is; whether any fix actually survives across legitimate behavioural variants, since **nothing was ever run**. In all four chains, "the condition did not travel" is **an inference read off the shape of the code and the commit message, not an observation**, and turning it into an observation is exactly what RQ1 of Paper 4 is for.

## 6. Material cited more than once across this project's other directions

| Chain | Who else in the project cites it | What it carries there |
|---|---|---|
| qwen-code | `PAPER2-test-scope-zh.md` §2; `D1-v2-paper-shaped.md` §2 | Paper 2: where the X in the test's "holds for all X" comes from. D1: what the condition is indexed on, and how coverage decays as the outside population grows |
| goose | `PAPER1-guards-and-remediation-zh.md` appendix B; `D7-v2-paper-shaped.md` §2 | Paper 1: sibling-path material, written there as explicitly not a new finding. D7: the guard coverage set |
| opencode | `PAPER2-test-scope-zh.md` §2 and appendix A | Paper 2: the extreme where the quantifier moves off an internal list and onto the shape of the output |
| cline #8714 | `PAPER3-benchmark-base-rate-zh.md` §2; `D5-v2-paper-shaped.md` §7 | Paper 3: "completed" is not the same as "has a patch", plus the benchmark's inclusion rule |

**Every one of these has to be marked "same event, also cited in another paper", and each has to state which argument it carries where**, or a reviewer will read it as double counting.
