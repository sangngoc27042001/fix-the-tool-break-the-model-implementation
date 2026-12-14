# What I understand: where does the condition go when a repair is moved?

My notes on Wei's Paper 4 proposal (`PAPER4-repair-generalization-en.md`, branch `wei`), written in my own words so I can plan the coding on our data: the 8,260 issue-closing PRs.

Tags used below:
- **[proposal]** = stated in Wei's proposal.
- **[mine]** = my own suggestion or my reading. Not in the proposal. To check with the supervisor.
- **[invented]** = an example I made up to show the shape. Do not cite it as a finding.

The real example used everywhere is qwen-code: #3882 (2026-05-09, Mistral) and #11049 (2026-09-05, Cerebras).

---

## 1. Terminology

### 1.1 The parts of a repair

| Term | Meaning | Example (Mistral / Cerebras) |
|---|---|---|
| **Harness** | The code layer around a language model. It builds prompts, exposes tools, parses replies, and sends requests to a provider. Claude Code, Codex CLI, qwen-code are harnesses. | qwen-code |
| **Repair** | One fix. It has two parts: an action and a condition. | The whole "strip the field for Mistral" fix |
| **Action** | What the repair does. | `delete message.reasoning_content` |
| **Condition** | When the repair applies, or "whom this holds for". It is the "only if" part. It can be written in a guard in the code, in a comment, or in the commit message. | `baseURL.hostname === "api.mistral.ai"` |
| **Contract** | A rule set by the other party (a provider). Your repository does not control it, and it is often not written in a specification. | "Mistral rejects `messages[].reasoning_content`, HTTP 400" |
| **Obligation** | What the repair promises to keep true, written as a sentence and checkable on the output. It is *our side's* promise. The contract is *their* rule. | "No message sent to Mistral contains `reasoning_content`." |
| **Merged repair** | A repair PR that was accepted into the main branch. | #3882 after merge |
| **Shipped test** | The test that came in the same PR as the repair. It covers the one input the maintainer saw. | #3729's test comment: "The provider must always send the field." |

### 1.2 Moving a repair

| Term | Meaning | Example |
|---|---|---|
| **Move or generalize** | A maintainer takes an existing repair and makes it reusable. Three ways: lift it into a shared location, merge its scattered branches into one table, rewrite it as one more general rule. | #11049 lifted the strip helper from `mistral.ts` to `provider/utils.ts`, "unchanged" |
| **Move event** | One commit or PR that does such a move. This is the unit of analysis on the move side. | #11049 |
| **Strip helper** | The small function that removes the field. | `stripReasoningContent(message)` |
| **Did the condition travel?** | After the move, is the condition still there, and in what form? | In #11049 the hostname check stayed in each provider's own file |

The four **forms** of the condition after a move **[proposal]**:

| Form | What it looks like | Example |
|---|---|---|
| Still the original condition | The same check moves with the action, word for word | `stripIfMistral()` keeps `hostname === "api.mistral.ai"` |
| Rewritten as a more general rule | The check now states the reason, not a name. Someone had to work out whom it holds for | `if (!provider.acceptsNonStandardFields) strip()` |
| Replaced by a string of literal values | A list of the cases seen so far. One more row for a new case | `STRIP_HOSTS = ["api.mistral.ai", "api.cerebras.ai"]` |
| Left behind | The action moves. The condition stays in each caller | #11049: the helper is shared, the hostname checks stay per provider |

Examples of the first three are [invented]. The fourth is the real #11049 case.

### 1.3 Repeat failures

| Term | Meaning |
|---|---|
| **The same contract broke again** | Later, the same kind of rule from another party causes a new failure and needs a new repair. Example: Mistral in May, Cerebras in September. |
| **Interval** | The time from the move to the next repair on the same contract. |
| **Right-censored** | No next repair was seen before the data cut-off (9 December 2026). It is not recorded as an infinite interval. It means "not seen yet". |

### 1.4 Testing a merged repair (RQ3)

| Term | Meaning |
|---|---|
| **Boundary** | The place in the harness where it meets the model or provider, for example the code that builds the outgoing request, or the parser of a streamed reply. |
| **Protocol and documentation** | The published specification of what a model or provider may legally do. They define which inputs are fair to test with. They are *not* the condition. |
| **Legal input** | An input that the protocol allows, even if nobody has tried it. Like a legal move in chess. |
| **Variation** | One legal behaviour of a model's reply. Six kinds **[proposal]**: chunk boundaries; field order; optional fields present or absent; interleaved versus serialised tool calls; completion signals; encodings and whitespace forms. |
| **Family of variations** | All the legal variations that apply to one repair. |
| **Drivable** | The boundary can be run on made-up inputs, with no provider request and no credential. |
| **Fixture / mock** | The made-up input or simulated provider used to drive it. |
| **Cross** | One repair paired with one variation. One run gives one result per cross. |
| **Failure localisation** | When a cross fails, force the action to fire and re-check the obligation. Holds → the **condition** failed. Does not hold → the **action** failed. Neither → **both**. |

### 1.5 Types of condition (seed list, [mine])

These are my first guess from a few cases. RQ0 should replace them with what the data shows.

| Type | Looks at | Example |
|---|---|---|
| Provider or host | Who is on the other end | `hostname === "api.cerebras.ai"` (real) |
| Model name | Which model | `model.startsWith("o3")` for `temperature` (from a practitioner report; code [invented]) |
| API version | Which edition of the interface | `apiVersion < "2025-03-01"` [invented] |
| Request shape | What this request contains | `req.stream && req.tools?.length > 0` [invented] |
| Platform: runtime environment | The machine | `process.platform === "win32"` [invented] |
| Platform: product surface | The front end: web, CLI, app, IDE extension | `client === "cli"` [invented] |

---

## 2. Research questions

All three carry a direction that the data can overturn **[proposal]**.

### RQ0 — What are the types of conditions and the types of moves? [mine]

Build the types **bottom-up** from the PRs, not from a ready-made list.
- What does a condition look at (provider, model, version, request shape, platform, something else)?
- What kinds of move do maintainers make (lift, merge, rewrite, something else)?

**Why it comes first:** RQ1 needs value lists for "the type of condition" and "the type of move". The proposal fixes its four forms before coding. If RQ0 changes the lists, it must do so before the main coding pass. I found no existing paper that gives a typology of these conditions (a search of HarnessFix, RETRACE and general "if-condition fix" studies gave only parts).

### RQ1 — Did the condition travel? [proposal]

When a maintainer moves or generalizes an existing repair, did the condition the original repair wrote down travel with it? If it travelled, in what form: still the original, rewritten as a more general rule, replaced by literal values, or left behind?

*Expected:* all four forms appear, and "replaced by literal values" is more common than "rewritten as a more general rule", because one more row is cheaper than working out whom the repair holds for.

### RQ2 — What does the repository's own record say afterwards? [proposal]

After a move, how long until the same contract broke again, or did it never break again? Do the four forms differ in that interval?

*Expected:* the literal-values form sees the next repair sooner, because a list covers only the values already seen.

*Limit:* a repair whose condition is too narrow but not yet hit looks like a good one. So RQ2 can rule out "the loss has no consequence", but it cannot show that "no next repair" means "no problem".

### RQ3 — Does a merged repair still hold in situations the tests never tried? [proposal]

Take a merged repair that passes its own shipped test. Try it on other legal behaviours the protocol allows and the repository never tested.
1. Does the obligation still hold?
2. When it fails, is the failure in the action or in the condition?
3. Are the repairs that fail the same ones whose condition did not travel in RQ1?

*Expected:* failures land more on the condition, and repairs whose condition did not travel fail more.

---

## 3. Coding plan

Two sides share one frame: the 8,260 merged, issue-closing PRs of nine coding agents **[proposal]**. The move side (RQ0, RQ1, RQ2) uses all of them. The behaviour side (RQ3) uses a subset.

```
8,260 PRs
   │  A0: is it an eligible move event?
   ▼
A0 = no  → counted by reason, then dropped
A0 = yes → code A1–A5 (RQ0, RQ1, RQ2)
   │  B0: can it be run under variation?
   ▼
B0 = no  → counted by reason, then dropped
B0 = yes → code B1–B6 (RQ3), paired with the A3 form
```

Rules that apply to every step **[proposal]**:
- One written manual per side, written *before* coding.
- Two coders work independently on every unit.
- Agreement is reported per field. A third person adjudicates. The manual is frozen after agreement is measured.
- Coding is manual. Mechanical rules failed in a pilot: they cannot tell a loop over code from a loop over literals.

### Step 1: A0 on every PR

A0 is **yes / no**, with a reason on every "no". The reason is only for reporting the counts.

| Check | Passes when | Reason if it fails |
|---|---|---|
| 1. It is a move | The diff lifts existing code into a shared place, merges branches or files into one, or rewrites several special cases as one rule. A diff that only adds a fix or edits a line fails. | not a move |
| 2. The original can be found | You can name the earlier PR or commit that first wrote the repair (`git log -S`, `git blame`). | original not found |
| 3. The original wrote a condition | The original PR's diff or commit message states when the repair applies: a guard in the code (hostname, model list, payload-field check) or a comment saying for whom. | original wrote no condition |

Source: checks 1 and 2 follow §7.1 of the proposal. The exact wording of the three checks and the decision to merge the reasons into one yes/no are **[mine]**.

Decisions the manual must make:

**1. The condition is only in a file name** **[mine]**

The repair sits in `mistral.ts` and has no check at all:

```ts
// mistral.ts
delete message.reasoning_content;
```

The file name suggests "this is only for Mistral", but nobody wrote that as a rule. **Ruling: this is not a condition.** We only count what the author wrote down. The risk is that we undercount a little.

**2. The condition is in the code that picks the repair** **[mine]**

In qwen-code, a function `determineProvider()` looks at the hostname and picks which provider class to use. The repair is inside the Mistral class and has no check of its own:

```ts
// determineProvider(): chooses the class from the hostname
if (hostname.includes("mistral")) return new MistralProvider();

// MistralProvider: the repair, no check inside
delete message.reasoning_content;
```

The "only for Mistral" decision is made in `determineProvider()`, not in the repair. **Ruling: this counts as a condition**, if that dispatch code is in the original PR's diff or existed at that commit. It was what decided when the repair ran.

(The code in these two examples is a sketch **[invented]**. Only the name `determineProvider()` and the hostname-based choice come from qwen-code.)

**3. How to recognise a move** **[proposal]**

Don't search the commit message for the word "refactor". Look at what the diff does:
- code is cut from one place and pasted into a shared place,
- several branches become one table,
- several special cases become one rule.

**Filter:** keep only A0 = yes. Report the size of each "no" reason. "Original wrote no condition" is the number that sets the scope of RQ1. If it is the great majority, the study's claim shrinks to the part that did write one **[proposal]**.

*Open point:* checking 8,260 PRs by hand with two coders is heavy. The proposal says two coders judge the same candidate set, but I did not see how the candidate set is made from the 8,260. A cheap screen on the shape of the diff (check 1) before the manual step is my idea, not the proposal's.

### Step 2: Codebook A (on A0 = yes only)

Unit: **one move event**. The reference standard is the condition the original repair wrote down. It needs no reconstruction.

| Field | Values | Rule | Sample (real, from the quotes file) |
|---|---|---|---|
| **A1** Original condition | Quoted text, plus where it was written: code / comment / commit message | Copy the original's own words. Do not reconstruct. | #3882: hostname **or** one of seven family names; comment "Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields." |
| **A2** Type of condition (RQ0) | Open list, seeded by §1.5, built bottom-up | What does the condition look at? | Provider/host + model name |
| **A3** Type of move (RQ0) | Open list, seeded by: lift to shared place / merge into one table / rewrite as one rule | What did the maintainer do? | #11049: lift to shared place |
| **A4** Present at the new location? | yes / no | Look at the new code. | #11049: the helper has no condition; the callers do |
| **A5** Form | original / rewritten as a more general rule / literal values / left behind | See the three traps below. | #11049: left behind. #11856: literal values (10 entries, all vendor names, none a payload shape) |
| **A6** What it is derived from, and is it preserved? | hostname / model name / payload field / documentation clause; preserved yes/no | Why does the condition exist? Is that reason still in the new place? | #11049 message: "Detection is hostname-only: Cerebras serves third-party model names" |
| **A7** Next repair (RQ2) | Date and site of the next repair on the same contract, or "none by 9 Dec 2026" | "None" is right-censored. Report it by repository. | #3882 → #11049: 119 days. #11856 → new vendor module: 34 days |

Fields A2 and A3 are **[mine]** (they carry RQ0). A1 and A4–A7 are the proposal's four fields from §7.2 plus the next-repair record, renumbered.

Three traps written into the manual beforehand **[proposal]**:
1. "Rewritten as a more general rule" must be told apart from "the condition was deleted". The new rule must still hold in the cases the old condition covered. Check case by case, not from the wording.
2. "Literal values" must be told apart from "a rule". A ten-entry list and a shape check both look like "the condition is here", but they give opposite answers for an eleventh case.
3. Do not identify moves from the word "refactor".

Gaps the manual must settle **[mine]**:
- **What is "the repair": the helper alone, or the helper plus its call sites?** In #11049, if only the helper counts, the condition was left behind. If the call sites count, the original condition is still there. The answer changes how often "left behind" appears.
- **A "dissolved into a shape rule" case** (opencode #37982 then #48843): is it a "more general rule" or a fifth value?
- **What if one move event has several conditions?**

### Step 3: B0 on A0 = yes only

B0 is **yes / no**, with a reason on every "no". Cheapest checks first, so the expensive build only runs on survivors **[mine]**.

| # | Check | Passes when | Reason if it fails | Source |
|---|---|---|---|---|
| 1 | An obligation exists | It can be written from upstream documentation, the protocol spec, or the provider's error text, **without relying on this patch**. | no independent obligation | [proposal] |
| 2 | Action and condition are separable | You can point at the action and the condition in the code, so localisation is possible. | cannot localise | [mine] |
| 3 | At least one applicable variation | Some legal variation of the six kinds could affect this repair. | no applicable variation | [mine] |
| 4 | It reproduces | The pre-repair revision builds and shows the failure. Builds and "fails" are recorded as two reasons. | cannot build / does not reproduce | [proposal] + [mine] |
| 5 | It is drivable | The boundary can be run on fixtures, with no provider request and no credential. | cannot be driven | [proposal] |

The proposal's "pin both revisions" check is dropped because A0 check 2 already requires the original PR **[mine]**.

Report the count after every check. The proposal says the run side is biased toward newer repairs with fewer dependencies. State that bias with the results.

### Step 4: Codebook B (on B0 = yes only)

Unit: **one repair, crossed with its family of variations.** There are two tables: one row per repair, and one row per cross. Provider identity is **held fixed**, because that axis belongs to another direction in the project **[proposal]**.

| Field | Values | Rule | Comes from | Table |
|---|---|---|---|---|
| **B1** Boundary type | outbound message shape / stream chunk assembly / tool-result correlation / context lifecycle / identifier normalisation | Which layer the repair touches | The PR | Repair |
| **B2** Obligation | Text, source, ambiguities, independent yes/no | First coder writes it **without seeing the patch**. Second coder verifies. It is a deterministic, observable property. Do not ask for more than the documented contract. | Upstream documentation, protocol spec, error text (not the PR) | Repair |
| **B3** Variation | One of the six kinds, with the concrete input | Chosen from the kinds that fit B1. Generated from the protocol, not from the repair | The variations | Cross |
| **B4** Verdict | pass / fail / cannot adjudicate | Run the same input on the pre-repair and the post-repair revision. Three groups: the original reproduction, the retained variations, and behaviour that was already correct (to catch damage) | The run (PR × variation, judged against the obligation) | Cross |
| **B5** Localisation | condition / action / both | Force the action to fire, then check the obligation | The run, then the PR's action/condition split | Cross (failures only) |
| **B6** Pair value | The A5 form of the same repair | Copied from codebook A | Codebook A | Repair |

The test itself is **written by us**, not taken from the repo's own tests **[proposal]**:
- the input comes from the variation,
- the check comes from the obligation (for example, "no outgoing message contains the key `reasoning_content`"),
- a structural check is safer than a regex on the serialised request, because a user's text could mention the key name **[mine]**.

**Repair-level verdict.** As RQ3 asks for a verdict on the repair, not on a single cross, we define a repair's verdict to be **pass** if all of its cross verdicts (B4) are pass, and **fail** if any of them is fail.

Open points about codebook B (boundary types and variations, and what RQ3 can test) are in section 5, Q3 and Q4.

---

## 4. Things I should check

- Whether the pilot report (`15-measurements/PAPER4-pilot-report-en.md`, branch `wei`) shows how many move events the data holds. I have not read it.
- Whether the Paper 4 proposal is assigned to someone else. Wei's check log mentions two external drafts.
- Whether HarnessFix (arXiv 2606.06324) and RETRACE (arXiv 2610.04658) already cover RQ0. I read only search snippets of both.
- The proposal cites results and quotes that I did not verify myself. Check each against `PAPER4-repair-generalization-quotes-en.md` before quoting in our own text.

---

## 5. Questions

Open questions that came out of the coding plan. Two of them were listed under codebook B ("Gaps the manual must settle") and are moved here.

**Q1. Which revision is tested: the original repair or the moved version?** **[mine]**
- *Original repair:* the code as it was when the first PR merged, before the move.
- *Moved version:* the code after the move event.
- Why it matters: B6 pairs the run result with the A5 form of the move. The two versions can differ, especially when the condition was left behind. If we test the original, the A5 form describes something that happened *after* the tested code. If we test the moved version, the A5 form describes how that code was made.

**Q2. Should we define the types of conditions in advance?** **[mine]**
- The case that raised it: `if (m.role === "assistant")` inside the helper's loop. It is a condition (remove it and the repair also strips tool and user messages), but it looks like part of the action. A failure on a tool-role message is a condition failure under the localisation rule, yet two coders may not see it that way.
- For: a fixed list of condition types (provider or host, model name, API version, request shape, platform, plus message role or field presence) lets coders recognise the condition and apply the localisation rule the same way.
- Against: RQ0 says the types should come from the data. If we fix the list first, we may miss types that only show up in the PRs.
- My suggestion: do it bottom-up. Begin with the list in 1.5 and see whether we find more types of condition.

**Q3. Why do we have these 5 boundary types, where do we derive them from, and should there be a mapping to variations?** **[mine]**
- The five types are outbound message shape, streaming chunk assembly, tool-result correlation, context lifecycle, and identifier normalisation. The proposal lists them in §7.1 as the types the behaviour sample is drawn from. I found no derivation or source for them in the proposal, its quotes file, its pilot report or the Paper 2 proposal.- What they are used for: stratifying the RQ3 sample, and choosing suitable variations for a repair. The proposal gives both the types and the six variation kinds, but no mapping between them.
- Question: if the boundary type helps us pick the variations, should the manual have a mapping from each boundary type to the variation kinds that apply to it? And should the five types be derived from the data (as in RQ0) instead of taken as given?
- My suggestion: yes to a mapping, written as a table, drafted from the feasibility cases and frozen before the main pass. My first draft, to be checked:

| Boundary type | Variation kinds that seem to fit |
|---|---|
| Outbound message shape | Field order, optional fields, encodings |
| Stream chunk assembly | Chunk boundaries, interleaved vs serialised tool calls, completion signals |
| Tool-result correlation | Interleaved vs serialised tool calls, optional fields, field order |
| Context lifecycle | Completion signals, optional fields |
| Identifier normalisation | Optional fields, encodings, interleaved vs serialised tool calls |

**Q4. Can RQ3 only find faults in conditions that look at the message, not at the provider?** **[mine]**
- **What I think the design says.** In RQ3 we change the model's reply (for example, we split it into chunks differently, or leave out an optional field). We do not change the provider or the model name. They stay the same in every test ("held fixed"), because another direction in the project (D1) studies that axis.
- **What follows from that.** Some repairs have a condition that only looks at the provider, like `hostname === "api.cerebras.ai"`. With the provider always the same, that condition gives the same answer every time, so RQ3 can never show it is wrong. For those repairs RQ3 can only test the action. RQ3 can find a condition fault only when the condition looks at the reply itself, for example "does the message have a `tool_calls` field?".
- **Why it matters.** Our main example (qwen-code #11049) has provider-based conditions, and RQ3 expects repairs whose condition did not travel to fail more. For provider-based conditions RQ3 cannot see that kind of failure. The only evidence for them is RQ2 (the same contract breaking again later), and RQ2 cannot see a repair that nobody has hit yet.
- **Question for Wei.** Is this reading right? If so, does RQ3 only apply to repairs whose condition looks at the reply, and not to repairs whose condition looks at the provider? I did not find where the proposal addresses this.
