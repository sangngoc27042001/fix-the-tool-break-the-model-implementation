# Read in full: Rahman et al. 2609.22610 — it does not occupy D6; the earlier kill is void

**What was read**: `arXiv:2609.22610v1 [cs.SE] 18 Sep 2026`
**Title**: *Does Order Matter? An Empirical Investigation into the Impact of File Ordering on Code Review Effectiveness*
**Authors**: Md Shamimur Rahman, Zadia Codabux, Chanchal K. Roy (University of Saskatchewan)
**Level** (rewritten 2026-12-12, **downgrade only**): **◐ the full extracted text was in hand (HTML v1 → 15,583 words), but what was read verbatim is the sections listed** — **§4 method, §5.3 RQ3, §6.1, §7.2 and §8 threats read verbatim**; **§1–§3, §5.1–§5.2 and §6.2 onward are not on that list and this record does not claim they were read.**
**Local copy**: `/private/tmp/.../scratchpad/rahman/full.txt` (session directory, not persistent)

> 🔴 **The same defect as in `fulltext-weng-2610.24545-*.md` (checked 2026-12-12)**: this used to say "**read in full**" while the parenthesis listed only a few sections — **so the "0 times" counts in §3③ cannot be told apart as "grep was run over all 15,583 words" versus "they were not seen in the few sections read verbatim".**
> **No re-check was possible this round** (the local copy was in a session directory and no longer exists). ⚠️ **To verify: were the keyword searches in §3③ run over the whole extracted text, or only over the sections read verbatim?**
> **Why this matters**: this file's conclusion is **the withdrawal of a kill**, and of the four reasons for withdrawing it, **③ rests entirely on 0-count word frequency** (see the in-place note at §3③). Under this project's rule that "the bar for saying someone occupies and for saying they do not must be equal" (§6 of this file), **the reasons for withdrawing a kill may not be load-bearing on word frequency either.** The good news is that ①②④ are all load-bearing on verbatim self-statements and on construction, and **depend on no zero count**, so the conclusion that the kill is withdrawn is unaffected.

> **Why it was read**: D6 had been judged "the genre is occupied four times over, and **its design is our design**", and therefore not worth a paper.
> Three of those four (Nejati ICSE'23, Thongtanunam MSR'15, Kansab EMSE) were read in full; **the one carrying the most lethal of the four had only been read as abstract plus introduction**.

---

## Conclusion

> ## **It does not occupy D6. The exposure variable is simply not the same thing, and its robustness check filters out, by file extension, exactly the files D6 studies.**

**That earlier kill is void.**

---

## 1. What it actually does

| | |
|---|---|
| **Corpus** | 330,343 multi-file PRs / 756,814 file instances / **182 GitHub projects** (133 Apache: ≥500 stars, ≥5,000 commits; 49 SEART: ≥10,000 commits, ≥100 contributors, ≥10,000 stars); Java/Python/C/C++/JavaScript, **Java-heavy** |
| **Exposure variable** | **A file's default presentation position within the PR** (alphabetical by path). Verbatim: *"file position in this study should be interpreted as the default presentation position and a meaningful **interface-level exposure**"* |
| **Outcome variable (RQ1/2)** | **latent bug** — the file is changed again in the immediately following bug-fixing PR |
| **Outcome variable (RQ3)** | **whether the file received any inline comment** (the logistic first stage of a hurdle model) + **how many it received** (the Poisson second stage) |
| **Model covariates** | Verbatim: *"We fit two specifications: a baseline model that includes only **buggy status**, and an extended model that adds **PR size**"* — **just those two** |
| **Main results** | Position: the latent-bug rate goes from **56.7%** at position 1 to **61.5%** at position 30; PR size: non-linear, **risk is lowest at about ten files**, rising at both ends |
| **That 8.7%** | It is the odds of **PR size → receiving a comment**, not position and not file category: *"Each additional file in a PR decreased the likelihood of receiving a comment by 8.7% (coefficient = −0.092, odds ratio = 0.91)"* |
| **"attention-effectiveness gap"** | His own name for it: files that received more comments were **no less** likely to be caught up in a subsequent bug fix (>57% still were) → **visible review activity ≠ defects prevented** |

## 2. What really is occupied

**These have to be conceded, and if D6 becomes a paper it must cite them and differentiate from them:**

1. **The name "attention-effectiveness gap" and that finding are his** — comment volume does not equal defect protection, and it has been measured over 330,000 PRs.
2. **PR size diluting attention (8.7% per file) is his.**
3. **The unit of analysis "per file within a PR" + a hurdle model to handle zero inflation** has already been instantiated by him as a **technical device**.
4. **He did not start the positional-bias line** (Baum ASE'17, Fregnan, Bagirov came earlier), but he is **the first large-scale study connecting position to latent defects**.

## 3. What is not occupied — and these are the four items that overturn the kill

### ① The exposure variable is different, and not approximately different

What he measures is the **interface position** (where an alphabetically sorted path ranks).
D6 measures the **file's semantic role** (carrier category).

**These two variables are not even covariates in his paper** — his models contain only `buggy` and `PR_size`.
**He himself lists the semantic nature of a file as an uncontrolled confound**, verbatim:

> *"The observed association between file position and latent bug likelihood **may partially reflect file-intrinsic properties** that correlate with alphabetical naming conventions rather than a positional mechanism per se. For instance, files that appear early under alphabetical ordering **may more often be core abstractions or shared utilities**..."*

→ **He treats "what the file is" as a threat to his own result, and that is precisely D6's independent variable.**

### ② His robustness check filters out D6's object of study

> *"we repeat the analyses on a **restricted subset of programming and logic implementation files (filtered by extension)** and observe consistent patterns, suggesting the results are not driven solely by heterogeneous file types."*

→ His way of handling "heterogeneous file types" is **to keep only implementation code, selected by file extension**.
**And the non-code configuration / schema / data carrier files are exactly the group he filters out, and exactly the group D6 studies.**
**He did not measure them and then draw a conclusion; he removed them from the corpus.**

### ③ There is no LLM agent system in the corpus, not one

`harness` appears **0 times**; `LLM` / `coding agent` / `AI agent` **0 times** — ⚠️ **as far as this round's search reached; recall unknown; this paper was sampled to the point where a judgment could be made, not read through in full** (scope at the head of this file).
**What is load-bearing is not those zeros but the sampling thresholds he states himself**: the corpus is the Apache Foundation plus mature repositories with ≥10,000 commits / ≥100 contributors / ≥10,000 stars — **this set of thresholds structurally excludes almost every agent harness** (the great majority of those repositories are less than two years old). **Even if every one of those zeros were voided, this threshold argument would still stand.**

### ④ His §7.2 writes D6's direction out explicitly as future work

> *"Future work should **distinguish whether observed comments primarily address surface-level concerns such as style and formatting, or reflect deeper semantic evaluation**."*
> *"Subsequent studies can compare dependency-aware, risk-prioritized, module-based, or **semantically grouped** orderings against alphabetical ordering..."*

And his construct threat closes the door himself:

> *"our RQ3 findings should be interpreted as evidence about **visible review interaction** rather than a direct measurement of reviewer cognition or **semantic scrutiny**."*

## 4. After reading it, its role for D6 has reversed

**It was thought to be D6's cause of death. In fact it supplies D6 with a load-bearing premise.**

What D6 measured is: **carrier files receive 2.04 times as much human inline discussion as ordinary code** (95% CI [1.65, 2.53]), a direction **opposite** to the genre's expectation that "important artifacts get handled lightly".

Until now this reversal was treated as "D6's claim refuted by its own data".
**But by Rahman's main result, "receiving more comments" is precisely not "defects prevented"** — over 330,000 PRs he measured that files receiving more comments **were still caught up in a subsequent bug fix >57% of the time**.

→ **So the 2.04× is not reassuring evidence that "carrier files are fine."**
→ **What Rahman supplies is exactly the external basis that keeps that 2.04× from being reassuring.** This is a **continuation**, not a collision.

## 5. D6's real state now (no embellishment)

**Withdrawing the kill ≠ D6 getting stronger.** Once withdrawn it returns to being judged on its own terms, and its own open items are:

| | State |
|---|---|
| **Criterion 1, the problem matters** | Needs rewriting — we can no longer say "carrier files get handled lightly" (our own data said no to that); we have to say "attention is allocated by semantic role, and per Rahman more attention does not mean prevented" |
| **Criterion 2, the gap** | **Verified this round: not occupied.** Not occupied on any of four counts: exposure variable, covariates, corpus, and the author's own scoping |
| **Criterion 3, measurability** | ⚠️ **A genuine open item**: the differentiating axis (a gradient by blast radius within the carrier category) **currently has both arms in only 3 repositories → not measured**. Repositories can be added (the user has already approved enlarging the repository count) |
| **Criterion 4, motivation** | Present — **the 2.04× itself is it**, and it now has an external basis that makes it sting |

## 6. What we fell into this time is the same pit

This project's `MEMORY.md` already carries an item, "read the full text before saying nobody has done it", whose origin was the APSEC paper where, once the full text was in hand, **the absent piece turned out to be exactly the piece that refuted the claim**.

**This time is the mirror image**: once the full text was in hand, **the piece that was supposedly "occupied" turned out to be exactly the piece that is not occupied**.

> **The upgraded lesson**: both directions of an occupancy verdict require the full text — **saying someone else has taken it** and **saying nobody has taken it** must face the same threshold.
> And **the "someone else has taken it" direction is the more dangerous one, because the direction it kills will never be checked by anyone again.**
