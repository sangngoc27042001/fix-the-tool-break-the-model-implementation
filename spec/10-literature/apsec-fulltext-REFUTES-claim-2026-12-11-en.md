# I got that paper's full text, and it refutes my claim

2026-12-11. The user downloaded the full text themselves (`An_Empirical_Study_on_Downstream_Workarounds_for_Cross-Project_Bugs.pdf`); it has been extracted with pdftotext and read through.

> **Conclusion: the fourth pattern is the guard condition, and it is the largest of the four. My claim that "those four belong to the action axis" is wrong and must be retracted in its entirety.**

---

## 1. The four patterns and their counts (verbatim)

The paper's own words in the conclusion section:

> **"Four patterns of workarounds are identified: using another method with similar functionality, restricting the buggy method to the range it can process, converting the inputs to a processable form, and correcting the outputs after using the buggy method."**

| | Pattern | Count | Nature |
|---|---|---|---|
| 1 | Using a different method (switch to a method with similar functionality) | **10/60** | action |
| **2** | **Conditionally using the original method** — restricting the buggy upstream method **to the range it can process** | **15/60** | **guard condition** |
| 3 | Adapting the inputs to use original method (convert the inputs into a processable form) | **9/60** | action |
| 4 | Converting the outputs (correct the outputs after the call) | **3/60** | action |

The total is 37.

> **⚠️ Do not use this 37 to corroborate the paper's sentence about "covering 37 cross-project bugs"** — **10+15+9+3 is a sum over "workarounds", whereas that sentence counts "bugs"**; the two denominators are different and cannot corroborate each other.
> This is exactly the "denominator discipline" (§13.5) adopted from the five-dimension evidence framework. **When reporting side by side, use only the verbatim 15/60; do not use 37 as corroboration.**

**The second pattern is the largest of the four.**

## 2. The definition and the method of the second pattern, verbatim

> **"As we have stated in IV.B, most of the cross-project bugs are caused by one or more uncovered cases of the upstream methods. Therefore, an intuitive way to work around the bug is to only use the method in the cases that will not result in a failure."**

> **"Fifteen out of the 60 workarounds were designed to restrict the use of the buggy upstream method to its covered cases. There are two key points in proposing a workaround of this kind. First, the developers should determine under what conditions the original used upstream method would fail, i.e., the uncovered cases... After that, it is important to decide how to deal with the failed cases. During inspecting the 11 workarounds, we find that the developers either made used of another method or just raised an error or an exception."**

→ **They not only establish "conditional application" as a pattern and give its count, they also run a sub-analysis on 11 cases** — decomposing **what is done in the failure branch** (fall back to another method / raise an error outright).

> 🔴 ⚠️ **The relation between 15 and 11: this is an inconsistency in the paper itself, and "the 11 are a subset of the 15" is a reading this record supplied on its behalf (annotated 2026-12-12).**
> Verbatim it is ***"Fifteen out of the 60 workarounds were designed to restrict..."***, immediately followed by ***"During inspecting the 11 workarounds..."*** — **nowhere does the quotation itself say the 11 are a subset of those 15**, nor what else 11 might count. The possibilities: (a) a sub-analysis was run on only 11 of the 15; (b) `11` is a typo/typesetting error for `15`; (c) 11 refers to some other population.
> ⚠️ **To verify: does the original (§IV or the subsection containing that pattern) account for where 11 comes from?**
> **Handling**: any citation of this sub-analysis **must state "the paper writes 15 first and 11 later in the same passage, without explaining the relation", and must not be written as "11 of the 15"**. The good news is that **it does not affect this file's conclusion** — what refutes our claim is **the count 15/60 itself** (the largest of the four), and the size of the sub-analysis does not change that.

**The example in their figure is a compound guard**: the comment `# Pre-1.9 NumPy FFT routines are not threadsafe. For older NumPys, make...`, and the body text describing `For pre-1.9 NumPy, if there are non-complex inputs, SciPy only calls ... from one thread at a time ... In other cases, they use their own FFT method instead` — **a version check plus a payload-shape check plus exception handling**, which is exactly the "by identity" + "by content" compound in my own classification.

---

## 3. What has been refuted

| What I wrote | What is actually the case |
|---|---|
| "Those four patterns are code shapes, not guard conditions" | **Wrong.** The second one is the guard condition, and it is the largest category |
| "The three known ones belong to the action axis, the fourth is unknown" | **Resolved — and that unknown fourth one is precisely the condition category** |
| Implying that the condition axis is not in their taxonomy | **Wrong.** It is their largest cell, and they also ran a sub-analysis on 11 cases (**the relation between 11 and 15 is not explained in the original**, see the ⚠️ in §2) |
| "Marginal counts over action categories alone cannot uniquely recover the condition distribution" | Still literally true, but **of little use now** — they **report directly** the count for "conditional application": **15/60 = 25%** |
| My first-hand coding's "48% carry a guard" is a new measurement | **This can no longer be said.** A comparable published number exists, **25%**, and my 48% differs from it by a factor of **2** — almost certainly because my coding criteria are broader (a reviewer has already suspected this on extrapolation grounds), and this has to be explained, not evaded |

**The user's remark that "this work is very old, it's pre-LLM work" is true, but it does not save this claim** — a published count about the condition axis, in a comparable research design, does exist, and that is independent of its age.

---

## 4. What is left — and this must be precise, with no self-consolation

**Only one thing is left, and it is far thinner than what the protocol currently claims:**

> They report **one number**: 25% of workarounds are "conditionally applied". They also decompose **what is done in the failure branch** (another method / raise an error).
> **They do not decompose "what that condition reads"** — version / payload shape / capability probe / configuration / retry after an error are not separated. Their own example **compounds version and payload shape without splitting them**.

→ **The only defensible wording is**:
> **"Prior work reports the share of fixes that are conditionally applied (25%) and decomposes how the failure branch is handled; but no work has decomposed what that condition itself reads. We measure the latter, and at the same time track how it changes afterwards."**

This is much narrower than the original claim, and it sits **immediately adjacent to** their second pattern rather than independently of it.

---

## 5. This is the sixth instance of the same-shaped error, and the most serious one

The previous five: taking a hypothesis as true a priori / a premise that predetermines the conclusion / an outcome definitionally coupled to the grouping / reading a paper for the conclusion I wanted and skipping the sentence that fills the hole / calling "the two axes are separable" the same thing as "that paper did not take the ground."

**This time**: **I built a claim on the "absence of evidence" in a paper I could not read; when it finally was read, the absent piece turned out to be exactly the piece that refutes me.**

And this is **the exact trap both review paths warned about in advance** — agy's own words were "this is the same trap that Amendment §17 recorded for that SOSP paper." **I wrote it into the record at the time and still committed it again.**

**One more thing that must be recorded**: last round I turned "four independent second-hand sources all say only that 'there are four', and nobody enumerates them" into "this carries a little information — no citing party considered the specific content important enough to retell."
**The actual reason may be the exact opposite**: the largest of those four is the condition pattern, **and the citing parties cared about something else when they cited it**. **From "nobody retells it" nothing whatsoever follows about the content — I wrote that disclaimer at the time and still left the observation sitting in a supporting position.**

---

## 6. What has to be changed

| Location | Change it to |
|---|---|
| Amendment §18, the whole section | Change the title and opening to "**the full text of that paper has been obtained, and it refutes this section's original claim**"; rewrite all of §18.1 |
| Amendment §18.1 | Delete "the three known ones belong to the action axis, the fourth is unknown"; change to **the second pattern is the guard condition, 15/60, the largest category** |
| Amendment §18.2 | **Keep and strengthen** the two prohibitions; rewrite the suggested wording per §4 |
| Amendment §18.3 | "48% carry a guard" must be **reported side by side with their 25%**, with the difference in coding criteria explained |
| Amendment §18.4 | The item "the condition as stated vs. the condition as written in code" is **now more valuable, not less** — because what they report is "whether there is a condition", not "what the condition reads", and not whether what is said matches what is written |
| Amendment §12.2b | The joint position "distribution + subsequent evolution" **still holds**, and it is now the **only** foothold |
| Entry document §5, "things that cannot be said" | Add one item: **it must not be said that all four patterns are actions** |
| Entry document §4, the three claims | The claims themselves are unchanged (the distribution of keys / migration / fate), but **the novelty of question one has to be narrowed accordingly** |
| `apsec-resolution-firsthand-2026-12-11.md` | Add a banner at the top, pointing at this file, declaring it void |

**Feasibility and the coding manual for the three facets are unaffected** — the method for the first-hand coding of those 25 cases is still valid; only its **position** changes, from "the first measurement" to "a finer-grained decomposition reported alongside a published 25%".
