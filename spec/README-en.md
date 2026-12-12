# How these proposals were made

2026-12-12

This directory holds five research proposals and the reading records behind them. This file covers three things: **the method I used, how the five grew out of that method, and how they relate to the study this repository originally set out to do.**

Two things up front, so nothing gets misread:

- **All five are proposals. There is no research result here.** The numbers we measured ourselves do two jobs only: give a concrete example showing the problem is real, or show that some quantity can in fact be read out. Those numbers all sit on their own in `15-measurements/`, and **none of them goes into the body of a proposal**.
- The repository's original research plan **has not been rejected, but its centre of gravity moved**. Where it moved, and why, is in the last section.

---

## 1. I don't start by reading the literature

The usual approach is to search out a batch of related papers, read them, and look for a corner nobody has covered. I don't do that, because a corner found that way usually shows only that **I failed to find something**, not that the corner is worth working on.

My first step is to **lay out the whole life of the thing I am studying**.

In this project that thing is **one fix inside the harness: the layer of code that wraps a coding agent and runs it.** So what stages does a fix pass through, from the moment it is born to the moment it is forgotten?

```
reported → attributed to someone → fixed some way → the test written alongside it
      → how long that code lives after it is merged → how long before anyone reacts once the outside world changes
```

Lay those stages along one axis, cross them with a second axis (functional problems against security problems, say), and you get a grid. **Then I ask every cell the same question: has anyone measured this one?**

The point of working this way is that **I don't have to know the right search words in advance.** The cells come from the object itself rather than being read backwards off a set of search results. The empty cells are also plain to see: the ones nobody has measured are simply sitting there, and I never have to argue "I couldn't find it, so nobody did it".

The grid is in `00-active/gap-landscape-two-maps-2026-12-11.md`. I numbered the candidate directions D1 through D12, purely so that I can point at them later.

---

## 2. How I decide whether somebody has already done it

This is the step where the whole method most easily goes wrong, and the errors are **not symmetric**.

### Rule one: I only get to say "somebody already did this" after reading the whole paper

An abstract, a search snippet, somebody else's summary of a paper: all of these get recorded as "**not yet verified**", and none of them can be used to kill a direction.

This rule is not fussiness. I paid for it. I went back and read the full text behind every earlier judgement of the form "somebody already has this direction", and **not one of the six survived unchanged**. The worst case: I killed a direction on the strength of an abstract, and when I read the full paper it turned out not to be measuring the same thing at all, **and that in checking whether its conclusion was stable the authors filtered a second time by file extension, which happened to strip the exact kind of file I care about out of their material**. I had killed that direction by mistake.

One case went the other way. I had assumed a paper mentioned the thing only in passing; reading it in full, **its central conclusion was my main argument**. That time I had underestimated it.

So I now set the bar equally high in both directions, and I keep one thing in mind:

> **The judgement "somebody already did this" is the more dangerous one, because nobody ever goes back to check a direction it killed.**

### Rule two: "they never mention the word" is not evidence

"My keyword appears 0 times in the whole paper" tells me only that they did not use that word. **It does not tell me their study cannot answer my question.** The reverse holds too: a word appearing again and again does not mean they measured the thing.

I use word-count evidence only as a side note in an appendix, and it always carries one sentence with it: **this search did not find it, and I do not know how much I missed**.

### Rule three: the argument that carries the weight is laying out their design

For every paper that might already have done the thing, I lay out four items:

| | What I ask |
|---|---|
| **What is the one thing they count** | A bug report? A line of code? A released version? One function call? |
| **What value do they record for it** | Which class it falls into? How many days it survived? What fraction passed? |
| **What do they treat as the truth** | What makes a judgement right in their setup: a decision manual they wrote themselves? Whether a test passes? A vendor's official announcement? |
| **Where does the "out of how many" come from** | For any fraction they report, who supplied the number on the bottom |

With all four laid out, I answer one question: **can their design produce the quantity I want at all?**

There is a distinction here you cannot see without laying the design out:

> **"They measured it imprecisely" and "that quantity cannot be produced by their design at all" are two completely different situations. Only the second is a real empty cell.**

Here is a case from this project. One study tracks how long code written by an agent survives after it is merged. Its method is to ask of each line of code "on what day was it changed" (the statistics used in medicine to work out how long patients live, moved over to code), with the repository's later commit history as the evidence. In method it is the closest work to mine. **But the events that erode a harness fix do not happen in the repository at all.** Nobody edits those lines, no test fails, nobody opens an issue. All that happens is that the outside world has acquired one more situation the fix never considered.

The result: **on their ruler, a fix that has largely stopped working reads out as the healthiest value there is, "never touched".** They did not measure it wrong. The quantity simply does not exist in their design.

---

## 3. How I decide whether "nobody did it" means "worth doing"

There are far too many things nobody has done, and most of them are not worth doing. For this step I do not rely on my own taste. I use published criteria.

I work from a guide to judging research gaps (`00-active/Research_Gap研究缺口判断指南.md`; the original `.docx` is there too). I did not write it. It states its own sources as four published methodology works: the gap classification framework Robinson and colleagues wrote in 2013 for the US Agency for Healthcare Research and Quality (AHRQ), Cornell's literature review guide, the 2011 Alvesson and Sandberg article on how to question a field's default assumptions, and UNR's review matrix. My point-by-point comparison against it is in `00-active/gap标准对照-2026-12-12.md`.

What I actually use is the following.

### First, tell the kinds of gap apart

"Existing work cannot answer this" can have very different causes:

1. **There is not enough information, or it is not precise enough.** Somebody did the work, but the sample was too small or the precision too low.
2. **The information is skewed.** Their design pushes the conclusion systematically to one side.
3. **Several studies disagree**, or nobody knows whether they agree.
4. **The information does not match the question I am asking.** What they measured is not this thing.

**The fourth is the strongest, and it is where these papers mostly land.** The first three can all be closed by doing it bigger, more precisely, or more often. The fourth cannot: closing it would mean the other side changing its design.

### How to confirm I really am in the fourth kind

A one-sentence test:

> **Multiply that paper's data by ten. Does the quantity I want show up?**
>
> **No** ⇒ it really is the fourth kind, and no amount of extra coverage closes this gap.
> **Yes** ⇒ then what I am doing is a re-measurement at larger scale. That may still be worth doing, but I have to know I am betting on "I measure it more precisely" rather than on "this cannot be computed in their setup".

The test is cheap, and it has stopped a fair number of directions I felt good about.

### Then ask "so what", and be able to name something

> **If the answer comes out the opposite of what I expect, what would I, or anyone else, do differently?**

**A direction where I cannot name anything specific is a direction I have not thought through.** There are three kinds of thing I can name: a published number that would now have to be read differently; an engineering practice that should change; a design decision in some tool or process whose justification no longer holds.

This question killed one direction outright. Whichever way its main conclusion came out, no tool, threshold, ranking algorithm or review process would change because of it. All it would overturn was my own earlier naive guess.

### Finally, state the gap in one complete sentence

> Existing work knows ______, but because of ______ it still cannot determine ______; settling that would help us ______.

**If I cannot fill all four blanks, the gap is not ripe.** The blank I cannot fill is the weakest part of that paper.

### Three hard rules I set for myself

1. **No buying "defensible" with a narrower scope.** When a direction is challenged, the cheapest response is to shave the question down until it is unassailable, and what is left at the end is a question nobody cares about. If I change the scope, the question that comes out has to be better, and good enough to stand beside published work of the same kind.
2. **No killing a direction because the work is annoying.** Re-cloning repositories, re-running scripts, labelling another batch of data: that is effort, not evidence that the gap is absent. "Hard to do" and "nothing there" are two different things.
3. **Experiments that should be run get run.** In a sandbox, and never claiming I did something I did not do.

### One thing I know I still have not done well

There is a step in the guide I have never actually carried out: **for each direction, name the single paper most likely to have already done this, then go and check that one paper specifically.**

What I did instead was follow citations forward from the papers I already knew, and read full texts. Both of those are passive, and that is exactly where today's miss came from: four relevant papers had never once appeared anywhere in my drafts, and I only saw them in a manuscript somebody else sent in. **Had I asked back then "who is most likely to have measured this already", that paper would have been the first to come up.**

The step is now a hard requirement: the related-work section of every paper has to state which paper is most likely to have answered this question already, and what checking it showed.

---

## 4. How a pile of gaps became five proposals

The surviving directions are not one paper each. **What they get merged on is the evidence base, not how similar the titles sound.**

If two directions count the same kind of thing, over the same body of material, under the same decision rules (the manual that says which situation counts as which class), then together they make one complete paper. However alike two titles sound, if the evidence base differs they should not be merged.

What came out was five (`05-proposal/`, one Chinese and one English version each):

| Short name | What it asks, in one sentence |
|---|---|
| **One path, three answers** | The check before execution, what the snapshot stored, and what is protected when the snapshot is restored: inside a single product those three answers do not line up, and the question is whether that is systematic or just individual implementation quality |
| **It only covers the cases somebody ran into** | When the test merged alongside a fix claims to hold for all X, where do the values of X come from |
| **Who is left after the filter** | The question sets used to score AI bug fixing inherit an inclusion rule, taking only problems that end in a patch; how much does that rule filter out, and what does the filtered-out side look like |
| **When it gets generalized, where does the condition go** | When a maintainer moves a fix into a shared place, or folds it into one table, does the sentence saying when it should apply travel with it |
| **The bottom of the fraction is not in the repository** | What a fix uses to decide who it applies to, what share of the situations that actually existed at the time it covers, and how that share changes over time |

**Five further directions are alive and not covered by these five.** They sit in `05-proposal/06-next-wave/`, and the next round starts there.

---

## 5. What I hold to while writing

### Structure

Background → research question → motivation → comparison with related work → the gap → research questions → study design → expected contributions.

**At this stage I do not write the Threats to Validity and Limitations sections.** That is not laziness. At the proposal stage **there are no results yet for anything to threaten**, and a proposal that has not been carried out is itself a record of the method filed in advance, which cannot be changed after the fact, and that is precisely what a Threats section is trying to buy. What those two sections should hold goes where it belongs instead: structural limits of the instrument go into the study design; decision rules fixed in advance are stated positively in the study design; what counts as a given question failing hangs under that question; and the current state of the evidence gets one sentence at the end of the motivation. **At the finished-paper stage both sections have to come back as sections with headings.**

### Related work needs a table of ticks and crosses

Each column is one capability that genuinely matters for this question, and each row is one piece of work. **The column that is crosses all the way down is where this paper lands.**

One discipline: **for papers whose full text I have not read, the whole row stays blank, with no crosses.** A cross would disguise "I did not read it" as "they did not do it".

### Numbers I measured myself stay out of the body

The test is simple: **a concrete story with a date stays in the body; any proportion, count, ratio, interval, or anything counted out of a total moves into a separate pilot report.** Numbers from other people's papers are cited as usual and are not covered by this rule.

The reason: pilot evidence means looking at whatever was within reach, not at a sample drawn by any rule. It can show that a phenomenon is real, **but it cannot support any proportion**, because I do not know what the cases I never looked at look like. Mixing those two up is one of the most common reasons a paper is rejected.

### The research questions together have to be one story

The test: **delete any one question. Do the rest still stand?**

If they do ⇒ this is a list of independent questions, not a story. In a real story the answer to one question makes the next one **unavoidable**: once the answer is in, not asking the next question makes no sense.

I ran this check on all five papers and **three failed it**. One was clearest. Its second question opens with three ratios, and those three ratios do not depend on the answer to the first question at all: whatever the first question answers, the three numbers can still be computed. What actually depends on the first question is the back half of the second question, and it was sitting at the end.

That turned up a useful diagnostic on the side: **look at which half the sentence "what counts as this question failing" points to, because the half it points to is the one carrying the weight.** If the half carrying the weight is not first, the question is structured wrong.

### A research question may carry a direction, and the direction is not an unbreakable promise

"I expect X to be more common than Y, because ..." is a good way to write it. **A direction reads better and is easier to disprove, and being easy to disprove is a virtue: it tells the reader which side I am betting on.**

What is frozen is the ruler fixed before any work starts: the decision rules, the decision manual, and the conditions under which I concede and write the conclusion up as "no difference found". The answer itself is not frozen. Empirical work gets adjusted as it goes, and that is normal.

### Avoid "their paper plus one more metric"

The test: **if that paper's authors read my question, would they say "that is what I did, with one extra number"?**

If yes ⇒ it has to change. And it has to change to something **that takes no value in their design**, not to a different way of saying the same thing.

This rule cost me an entire design. The plan had been to rebuild something from somebody else's published recipe to serve as a control group, then measure one extra metric, which is the textbook form of "their paper plus one more metric". After the change, the thing that question counts became "the one relocation the maintainer carried out themselves", which is lying there in the repository history and needs no rig rebuilt at all.

**A related standard: if a question can only be asked after building a rig, the question is wrong, not the rig insufficient.**

---

## 6. How these five relate to the study this repository originally planned

### The original plan

From the note at the repository root and the labelling plan:

- **Material**: nine coding agents, 8,260 merged PRs that closed an issue, up to 9 December 2026.
- **Two dimensions**: the **root cause** of the problem (borrowing an existing classification; the plan itself states that building a new problem classification is not a goal of this study), and the **fix strategy** of the PR (a new classification, dug out of the PRs from the bottom up).
- **Two goals**: **understanding** how developers fix problems of this kind, and **giving advice** shaped like design patterns, of the form "for this class of problem, these fixes work".
- **Method**: generate the classification from a sample with a language-model pipeline, then have three models label independently, accept a label automatically only when all three agree, and send disagreements to two human labellers with a third person deciding.

### Which piece each of the five picks up

| Part of the original plan | Where it is now |
|---|---|
| labelling the root causes of problems | the plan itself declared this was not a contribution |
| **the classification of PR fix strategies** | the first question of "The bottom of the fraction is not in the repository" **keeps the thing it counts but changes the value recorded**, from "which class of fix this is" to "what this fix uses to decide who it applies to", and gives it an outside reference that grows on its own |
| **goal two: giving advice** | "When it gets generalized, where does the condition go" **tests it head-on** |
| the testing-strategy piece | "It only covers the cases somebody ran into" |
| the 8,260-PR material plus the voting labelling pipeline | the last two papers use it as the pool they draw their sample from, and that pipeline is the coding instrument |

### Three things I have to be straight about

**First, the PR half of the original plan, run through my own ten-times test above, lands in the first kind of gap and not the fourth.** Multiply the material of the existing fix-pattern study by ten and "which class this fix belongs to" shows up more often and more precisely. So it is "I do it bigger and more precisely", not "this quantity cannot be computed in their design".

**That is not a rejection.** 8,260 is far larger than the existing work's material, and it takes only systems of this one kind, so the scale is itself an asset. But the two kinds of gap carry their weight differently: the first rests on "I measure it more precisely", the fourth on "this quantity cannot be produced on their side". **Either can be published, but I have to know which one I am betting on.**

**Second, goal two changed its stance, and that has to be said plainly.** It went from "produce a set of fix recommendations" to "measure whether recommendations of that kind can hold the half that actually matters".

> A fix is really two sentences: **what to do** (strip this field out before sending), and **when to do it** (only when the other side is this one company).
> The second sentence is the one that matters, because for another company the field has to be sent every time.
>
> And the containers that distil fixes into reusable knowledge, whether a shared function, a fix-pattern label or an extracted experience entry, **have a slot for the first sentence and not necessarily for the second.**

This does not overturn the original plan; it turns the original plan's deliverable into the object of study. **I think that is more worth doing, but it is genuinely a change of stance rather than an adjustment of scope.**

**Third, that crawl of 8,260 PRs is used by none of the first three papers.** Each of them built material of its own. The last two papers connect it back up, and one of them derived its sampling method from how uneven the per-repository counts are: the largest repository has 1,986 and the smallest only 116, almost an order of magnitude apart, so the sample has to be drawn from each repository separately rather than pouring them all into one pile and grabbing at random. **Whether the first three papers should connect back to it is not yet decided.**

The labelling plan itself has been moved into a local archive and is out of the repository. **The labelling pipeline it describes still works**, and wherever a paper needs it, it is written out in that paper's own study design instead of pointing at the file.

---

## 7. The directories, and the limits I work within

| Directory | What is in it |
|---|---|
| `00-active/` | the grid, a status comparison for the twelve candidate directions, the gap-judging guide, and my point-by-point comparison against it (**the three hard rules are at the end of that one**) |
| `05-proposal/` | the five proposals, one Chinese and one English version each, plus an index that copies out word for word every sentence we quote |
| `05-proposal/06-next-wave/` | directions still alive and not covered by these five. The next round starts here |
| `10-literature/` | full-text reading records, seventeen of them. Each one states how deeply it was read. **A second-hand description may not be used as first-hand evidence** |
| `15-measurements/` | the pilot reports. **Every number that is not allowed in the body is in here**, and each report opens by saying why it stays out of the body and how to put it back if a reviewer asks for it |
| `_archive/` | working records kept locally and out of the repository. Not a word was deleted; they were only moved out of the active directories |

**To get up to speed, two files are enough**: `00-active/gap标准对照-2026-12-12.md` (the criteria and the hard rules) and `00-active/AHRQ-合并表-2026-12-12.md` (where each of the twelve directions stands now).

### Limits

All security-related work is for research and is done in a sandbox. **No maintainer is contacted, no vulnerability is published, no working attack code is written, and no implementation or configuration of any studied project is changed.** The material is nothing but public repository history and already-published advisories. We do not claim to have called any live service, and we do not claim to have run any historical continuous-integration job.

What can be reproduced and what cannot go into two separate lists, published together with the papers.
