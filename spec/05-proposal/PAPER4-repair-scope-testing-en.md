# What Should We Test After a Fix Is Generalized?

**Repair scope, behavioural consequences, and regression testing in coding-agent harnesses**

*修复被复用之后，哪些场景最值得先测？*

Research proposal · English version · 16 December 2026

Chinese version `PAPER4-repair-scope-testing-zh.md`; the two versions are parallel section by section. Verbatim quotes, reading levels and the citation ledger for external work are in `PAPER4-repair-scope-testing-quotes.md` (shared by both versions). Aggregate figures from the pilot evidence are in `../15-measurements/PAPER4-pilot-report.md`; this text only points to them.

## Abstract

A coding assistant receives a turn with no text in it. Should it retry? If the model produced nothing, a retry may let the task continue. If it already emitted a tool call, the assistant should handle the call. When a maintainer moves one retry rule from a single adapter into the shared entry point, the code need only be written once. But how each entry point recognises "output has already arrived" still decides which turns get requested again.

This study takes one merge in which a maintainer reuses an existing repair as its unit, and examines the change in **repair scope**. We will identify generalization events, stratified by repository, among the 8,260 merged, issue-closing pull requests across nine repositories collected by the parent project; trace subsequent repairs; and then, against independently established behavioural contracts, run the same set of legal inputs on the two adjacent revisions on either side of the generalization. Each event records separately the change in scope, the pre-existing problems, the behavioural improvements, and the newly introduced regressions.

On that basis we will test a strategy that a code reviewer can use directly. Suppose a model proposes 32 candidate scenarios and the reviewer can verify only 8 of them first. Does comparing the scenarios the repair newly begins or ceases to fire on, each paired with an adjacent scenario whose behaviour should stay unchanged, find more real regressions than ordinary change-directed test selection? GPUs are used for local model inference, several independent samples, and cross-model replication where resources permit. Correctness is decided by versioned contracts and reproducible execution evidence.

## 1. Starting from one real regression

### Why does deleting a piece of history make the next request fail?

A coding agent assembles the previous turns of conversation and tool calls into the next model request. The program wrapped around the model, which organises the conversation and runs the tools, is called the **harness**; this study considers only the part of it that interacts with the model. A model may split one reply into different numbers of chunks, and the harness has to reassemble them into a complete message. That property lets us hold the task and the model fixed and vary only the way messages arrive in order to test a repair. Even when the conversation the user sees is unchanged, a harness that drops a still-useful field while tidying the history can make the session unable to continue.

Take Gemini CLI. One model reply may carry text for the user, a tool call, and separately marked reasoning content all at once; below we call that reasoning content a "thought part". Some turns also carry a signature returned by the server, which the server validates when it receives subsequent messages.

1. **The original repair.** On 7 July 2026, [#27971](https://github.com/google-gemini/gemini-cli/pull/27971) filtered the model's thought parts while cleaning up the history, so that these parts would not be sent back to the model as ordinary conversation.
2. **Widening the scope.** On 24 July, [#28509](https://github.com/google-gemini/gemini-cli/pull/28509) made some models with context management disabled perform the same filtering. The added test checked whether the thought parts disappeared.
3. **A failure report.** On 31 July, a user reported in [#28604](https://github.com/google-gemini/gemini-cli/issues/28604) that requests following a tool call were rejected for a missing signature. [#28607](https://github.com/google-gemini/gemini-cli/pull/28607), merged on 5 August, explained one failing scenario: a turn's only signature was attached to the part that had been filtered out. The original path processed tool-call signatures turn by turn after filtering, while the handling already present on the new path covered only the currently active turn, so an earlier call replayed with the history could arrive without a signature. That pull request also reported a regression test going from failing to passing.

This chain shows that two questions can get different answers: have the parts that should be deleted been deleted, and is the message still usable after the deletion. A reviewer has to check both which paths trigger the filtering and how those paths handle the calls left behind after it. The repository record is enough to propose that explanation; deciding which message layout was actually legal at the time additionally requires checking the relevant model and protocol versions.

### The same reuse, and a problem that can also precede it

Cline initially wired empty-reply retries only into Ollama. The author of [#12927](https://github.com/cline/cline/pull/12927) reported that other adapters also meet empty replies, which aborts the task. Maintainers later moved the retry logic introduced by [#12845](https://github.com/cline/cline/pull/12845) into the shared entry point and unified the judgement of which streaming events count as output. The test submitted with the pull request requires that a reply producing only a tool call continue to be handled by the tool loop.

Here a task abort met by users drove the reuse, whereas Gemini CLI saw a new failure report after the handling was widened. Recording both as "generalization-related defects" makes it impossible to tell what the generalization solved from what it left behind. The study therefore takes **the revision at which the generalization happened** as its temporal divide.

### And a class of failure that widening the scope cannot fix

Outside the nine studied projects, Vercel AI SDK's [#11863](https://github.com/vercel/ai/pull/11863) converted tool-call IDs into nine alphanumeric characters. A user reported in [#16182](https://github.com/vercel/ai/issues/16182) that among eight parallel calls in one turn, two distinct IDs were truncated to the same value: each ID was well-formed on its own, yet the whole request was rejected for duplication. [#17573](https://github.com/vercel/ai/pull/17573) changed how new IDs are generated. This contrast explains why the study examines the action separately. Even when the trigger judgement behaves exactly as intended, the action may be unable to satisfy format and uniqueness at the same time.

### The scope was written correctly, so why was it still lost?

On 29 April 2026 Qwen Code merged a repair: one provider's thinking mode was rejecting follow-up requests, because if the previous assistant message carrying a tool call lacked a certain field, the endpoint answered HTTP 400. The repair made that provider's class add the field on the way out, with the test comment reading, verbatim, *"The provider must always send the field."*. Ten days later another provider's compatible endpoint did the reverse, rejecting any request in which that field appeared, verbatim *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."*; this time a new provider class strips it at the outbound boundary, and what decides *whom to strip for* is the hostname, or whether the model name contains one of a handful of family names.

One hundred and nineteen days later, on 5 September, a third provider rejected the same field. The maintainer wrote the mechanism down more clearly than we could, verbatim:

> *"`determineProvider()` has no Cerebras branch, so `api.cerebras.ai` falls through to the default provider, which ships the field verbatim — every multi-turn request that replays a thinking turn fails with `400 status code (no body)`."*

The same commit message contains two more sentences, and those two are where this study starts:

> *"The strip helper moves from `mistral.ts` to the shared `provider/utils.ts` **unchanged**."*
>
> *"Detection is hostname-only: Cerebras serves third-party model names (qwen-3.8-27b, gpt-oss-120b, llama-\*), so a model-name fallback would misroute other providers' models."*

Read the three together: **the action was carried away, lifted into a shared file with not a character changed, while "whom this holds for" did not travel; it stayed in each provider's own branch, and this time it recognises only the hostname.** The maintainer had not failed to think it through: the reason is in the commit message verbatim, and it is correct, since this provider resells other vendors' model names and a model-name fallback really would misfire. What dropped it was not the author but the carrier used on this occasion: a shared utility function holds the action and cannot hold "whom this holds for".

All four chains point at the same shape. **A repair is two sentences: what to do** (strip this field before sending) **and whom it applies to** (only when the other end is this provider). The second sentence is the dangerous one: for another provider the field must always be sent. And that second sentence is not one `if` in the code; it is a **set**, with a size and a boundary, able to admit one scenario and exclude another. This paper calls that set the **repair scope**, because what can be measured is how the set changes, not whether the line of code is present.

## 2. Object of study and concepts

### 2.1 What the program saw, what it did, why it did it, and what the result ought to be

A **repair**, in this paper, is a merged code change made to correct a specifiable behavioural problem. A patch can serve as a starting point even if it resolves only some scenarios; defining it this way keeps the instances that later needed supplementary changes.

Suppose the network drops before a reply completes during a generation turn. Cline's [#14125](https://github.com/cline/cline/pull/14125) added turn-level retries for some transient errors. If the turn already had content, the original judgement did not retry. Users later reported that a disconnection occurring when only reasoning parts had appeared and the answer had not would also end the task. [#14795](https://github.com/cline/cline/pull/14795) relaxed that one judgement while keeping the other restrictions.

| Concept | One-sentence definition | In this example |
|---|---|---|
| Context | The inputs, configuration and existing state the program can see when it makes the decision | A disconnection on the same endpoint, where there may be no output, only reasoning parts, or an existing tool call |
| Repair action | The operation the program actually performs to handle a class of problem | Abandon this incomplete attempt and request the turn again |
| Trigger condition | All the relevant judgements that bring the program to that action, including the outer call path and local judgements | The error is retryable, retries remain, no tool activity that would be re-executed has occurred, and the content of this turn qualifies |
| Repair scope | For a given revision, input domain and action, the set of all scenarios in which that action actually fires | With the other premises satisfied, the set before the change holds only failing turns with no output; after the change it also admits turns that received only reasoning parts |
| Behavioural contract | The observable requirement a system must satisfy, or must not violate, in a given scenario | If the contract requires that a delivered result not reappear, check the final record and the delivery count; whether a retry is mandatory needs independent grounds |

**Why define the trigger condition and the repair scope separately?** The trigger condition is the rule the implementation uses to decide; the scope is the set of scenarios that rule selects. One rule can be lifted from several files into one shared file with the scope entirely unchanged; conversely, a small change in one judgement can admit a whole class of turns. The two also differ grammatically: "this turn has only reasoning parts" describes one input, whereas "refuse to retry once any content has appeared in this turn" describes the program's decision over a class of inputs.

Take this change and look only at "what content has already been received": before, any content at all stopped further attempts; after, only content other than reasoning parts stops them. Holding the other judgements fixed, **a turn with only reasoning parts** moves from excluded to admitted, a wholly empty turn is inside the scope both before and after, and a turn with ordinary text is outside it both before and after. The direction in which the scope widened can be stated here directly, even without knowing how many users eventually complete their task because of it.

**Why separate the action from the contract?** Qwen Code's [#11045](https://github.com/QwenLM/qwen-code/issues/11045) reports that an endpoint rejects a field named `reasoning_content` and also reports that another field name is accepted. The endpoint's error supports "this outbound message must not carry this field name", while whether deleting the field, renaming it, or building a separate outbound copy are all acceptable depends on further requirements such as content preservation. A test that only checks whether the program called the deletion helper would miss these distinctions. **The reason the maintainer wrote down** explains why the choice was made (for instance, that a retry may repeat text already shown); we record it separately with its source, since it helps explain the code and may also apply to only one situation at the time. Where implementation, prose and contemporaneous documentation disagree, we keep the disagreement and report it separately.

**Actual scope versus what ought to hold.** This paper uses repair scope for the set of scenarios the implementation actually covers, and a contract to judge what ought to happen in those scenarios. The rule admits both empty turns and reasoning-only turns into the scope, and judging whether that scope is appropriate still requires knowing, for each class of scenario, whether the retry is mandatory, optional, forbidden, or underdetermined: being inside the scope does not mean a retry is required. Under-triggering or over-triggering is therefore asserted only when the evidence can separate these cases; where the contract constrains only the final result, the judgement is made on the result.

### 2.2 Which action must be fixed before its scope can be determined?

Reading a repair starts by fixing the action under study and then following it from the call entry to the place where it actually changes the result. Take tool-call identifier (ID) normalisation in opencode [#48843](https://github.com/anomalyco/opencode/pull/48843/files): the model issues a call, the tool returns a result, and the two are matched by the same ID.

| Observation point | The question the code answers | The judgement in this case |
|---|---|---|
| Outer dispatch | Should this request use that handling at all? | The Bedrock path first checks whether the model ID contains `mistral.` |
| Inner judgement | Having entered the handling, does the current value need changing? | An ID already matching the nine-alphanumeric format is kept as is |
| Final result | After the change, do calls and results still correspond correctly? | Format, distinctness across calls, and pairing within one call all have to be checked |

If the chosen action is "enter the normaliser", the first layer alone sets the boundary of the scope; if it is "rewrite this ID", the first two layers both matter; the third layer is used to evaluate behaviour. **One repair can dispatch by model identity and rewrite by data format at the same time**, so a format check inside a shared function does not prove that the identity judgement in the outer layer has gone. This case also gives the pole at which the scope is **dissolved**: the same repository previously used a list of family names to decide whether to normalise, and later asserted a shape rule over every identifier produced instead — `export const valid = /^[A-Za-z0-9]{9}$/`. Once the obligation is restated over the shape of the output, "whom it applies to" no longer needs answering.

### 2.3 What counts as one generalization?

This paper defines a **repair generalization event** as one merged change in which a maintainer applies a traceable existing repair to a new call path or scenario, or consolidates previously scattered repairs of the same kind into a shared implementation or a unified rule. Admission requires being able to point to the original repair, the subsequent change, and the inheritance evidence between them; whether the generalization succeeded is left to the behavioural evidence. The definition has three boundaries.

- **One action can be controlled by different trigger conditions.** Qwen Code's two adapters share the field-deletion helper and each judges the target endpoint itself: recorded as a shared action, with the scope maintained separately by each path.
- **One trigger condition can also constrain different actions.** Two pieces of code both check the model name, one rewriting tool IDs and the other setting an output cap; the same model name alone cannot join the two changes into one repair history.
- **The same symptom does not guarantee inheritance.** Two commits may both mention HTTP 400, and one still has to see function reuse, call replacement, successive changes to the same judgement, or an explicit reference by the maintainer with matching code. Pure renames, plain file moves, and the first provision of a feature are excluded and counted separately.

"Consolidated into a shared implementation with the scope unchanged" is admitted because it supplies a valuable comparison case: selecting only events known to have widened the scope would make it impossible to answer how often the scope stays the same when code is shared.

### 2.4 How are "the same requirement" and "a legal variation" decided?

**The same requirement** is written as one sentence with its premise: "for a tool call that must be returned in the same turn, a subsequent request should preserve its correspondence with the result." As long as the premise, the constrained object and the acceptance criterion are unchanged, it can be tracked across renamed functions and moved files. If a new endpoint version adds a requirement, that is recorded as a contract change, which keeps a new requirement from being counted as a past failure.

**A legal variation** is another input that the interface of the time permitted and that should still meet the same criterion on the requirement under study. For example, if the protocol allows the same content to arrive in one piece or several, both inputs should reconstruct the same complete content; if a field must be preserved under the protocol, deleting it by hand cannot test correctness under legal input. Only with this restriction can inconsistent handling by the program be separated from an illegal input the test manufactured itself.

### 2.5 What they call it, and what we measure

Neighbouring work has this slot in its carriers, and each names it its own way; we quote their names as they wrote them. The pipeline that distils reusable patterns from entangled CI repair histories lists *"applicability conditions"* as a required output field of every pattern, adds a *"supporting historical evidence"* field recording which historical evidence it came from, and puts a dedicated gate at retrieval that keeps only historical experience whose *"failure mechanism, repair conditions, and assumptions match the target"* [5]; the pipeline that aligns failed trajectories with harness implementations stores, in its reusable record, *"a natural language description of the task conditions under which the repair applies or does not apply"* [4].

**What they call it and what we measure are two different things.** Their field states when a piece of experience may be used, and its unit is one reusable description; our repair scope states which scenarios the program actually performs this action on after this merge, and its unit is a set of scenarios for one revision over one input domain. So we write applicability conditions and task conditions when quoting them, and repair scope when measuring our own quantity. The distinction is itself a piece of evidence: the slot **does** exist in a neighbour's carrier, so "can a reusable description hold it" already has an answer, and the answer is "it depends which description".

## 3. Related work and research questions

### 3.1 What does it take to place a piece of related work?

Placing a work means laying out four things: **what the one thing it counts is**, **what value it records for that thing**, **what it takes as ground truth**, and **where the counting base of its ratios comes from**. Only with those four laid out can one see whether a quantity is estimated imprecisely or cannot be computed in that design at all.

Coverage is what this search reached, not the complete literature, and the recall is unknown. The table below is filled by reading level: a cell carries a symbol only where the full text, or enough of it to judge these four things, has been read; a work this project has not read to that level has **its whole row left blank**. A blank means we have not read it, not that they did not do it.

**Boundaries the adjacent works drew themselves.** One scopes itself as *"The generality of our findings can be scoped to our studied agents."* [6]; one states *"taxonomy construction rather than prevalence estimation"* [19]; one holds the entire guard and permission layer, verbatim, *"held fixed to provide a common execution substrate"* [17]. This route does not run everywhere: the flaw-diagnosis work has no self-scoping section at all in its full text, and the only self-limit quotable from it is *"As an early effort to study agent harness reliability"* [4], so for that work only the constructs are laid out, with no appeal to self-statement.

### 3.2 The comparison table: which column has no ✓ at all?

The columns are the capabilities that actually matter for this question. The last row states what this study will measure.

| Related work | Is the object this kind of system? | Does it look at real historical repairs? | Does it split a repair into action and scope? | Does it check whether the repair still holds under other legal model behaviour? | Was the reuse it looks at made by a maintainer? | Does it prioritise candidate inputs? | Does it actually run and verify? | How many cases the counts are out of |
|---|---|---|---|---|---|---|---|---|
| Harness test adequacy + contract-aware test generation [6] | ✓ | ✓ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ |
| Harness flaw diagnosis and automated repair [4] | ✓ | ✓ | ◐ | ✗ | ✗ | ✗ | ✓ | ✓ |
| Recovering reusable experience from entangled histories [5] | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ | ✓ |
| Issue study of agent-reactive bugs [12] | ✓ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Fix patterns and benchmark for integration-boundary software [13] | ◐ | ✓ | ◐ | ✗ | ✗ | ✗ | ✓ | ✓ |
| Three-state replay of repair agents' validation evidence [14] | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ |
| Multi-faceted reproduction tests per issue [15] | ✗ | ✓ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ |
| Replay validity after swapping the model [16] | ◐ | ✗ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ |
| Controlled empirical study of harness design [17] | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ |
| Call-site contract adequacy [18] | ✓ | ✗ | ◐ | ✗ | ✗ | ✗ | ◐ | ✓ |
| Agentic framework bug census [19] | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ◐ |
| Benchmark built on issues of this kind of system [20] | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ |
| How fixes become bugs [21] | ✗ | ✓ | ✗ | ✗ | ◐ | ✗ | ✗ | ✓ |
| Pass-fail signals in agent-authored test code [22] | ✗ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Migration at model retirement [23] | ✗ | ✓ | ◐ | ✗ | ◐ | ✗ | ✗ | ✓ |
| Automated harness bug reproduction + skill distillation [24] | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ◐ |
| Fix patterns in agents [25] | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Record-and-replay and cut-point regression [7] | | | | | | | | |
| Change-directed differential test generation [8] | | | | | | | | |
| Using developer intent to judge behavioural differences [9] | | | | | | | | |
| Test-subset prioritisation after prompt or model change [10] | | | | | | | | |
| Risks of LLM-generated regression tests [11] | | | | | | | | |
| Automated patch assessment and overfitting [26] | | | | | | | | |
| Scope and contract conflicts among near-neighbour skills [27] | | | | | | | | |
| Rationale recovery and semantic loss in NL representations [28] | | | | | | | | |
| Code clone genealogies [1] | | | | | | | | |
| Learning systematic edits from examples [2] | | | | | | | | |
| Supplementary bug fixes [3] | | | | | | | | |
| **This study — what we will measure** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

**Two columns have no ✓ at all among the rows that carry symbols: "does it check whether the repair still holds under other legal model behaviour" and "was the reuse it looks at made by a maintainer", and the latter is where this paper lands.** All three nearest neighbours evaluate something a machine produced: carriers generated by a model [5], repair operators defined by the authors [4], tests generated by the authors [6]; their outcome variables are accordingly the share repaired correctly on the first downstream attempt, the task completion rate, and coverage and mutation score. The two ◐ differ in one place each: one looks at human repairs that later became bugs, where the event is not a reuse [21]; the other looks at a human replacement, and never asks where the replaced scope went [23]. **This study looks at what people did**, and the reference standard is the scope the same person wrote down in the original repair.

**The action-and-scope column has one ✓, and it is the only one in the table**: the entangled-history work lists applicability conditions as a required output field at both abstraction levels [5] (quoted verbatim in §2.5). The prioritisation column is ✗ in every row that carries symbols, while the works that actually prioritise have not been obtained in full and their rows are left blank, **so that column cannot be used to claim a gap**; it is used only to mark how our ordering key differs from theirs (§3.4). Earlier software-engineering literature supplies a ready form for each of this study's three basic moves: tracking how similar code diverges and merges across revisions [1], learning from several examples which contexts an edit suits [2], and asking why an already-repaired defect still needed further changes [3]; these three have not been obtained in full and their rows are left blank.

**The action-and-scope column.** The flaw-diagnosis work's repair-operator vocabulary is pure action, and the free-text applicability condition is written at the level of benchmark tasks, inferred back from validation-set outcomes rather than derived from upstream documentation [4]; the integration-boundary work's two levels are "groups locate the boundary, actions describe the change", and neither is "whom it applies to" [13]; the call-site contract work separates expected from implemented contracts, which is a separation of obligation from action, but its unit is one call site, it analyses one commit per system, and its expected contract is a normative reconstruction inferred and manually verified, not what one specific repair wrote down [18]; in the model-retirement work the hardcoded model identifier is precisely that scope, while the outcome variables are whether it is hardcoded, whether migration came before or after the shutdown date, and how many lines changed [23].

**Why an action vocabulary cannot hold the scope.** A study of bug reports summarises accepted harness repairs into five mitigation patterns, verbatim *"validation, tolerant parsing, prompt steering, registry checks, and runtime guards"* [12]: all five names are actions. The integration-boundary work states the division in its own two-level taxonomy more plainly, verbatim *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*, where the two levels are "where" and "what changed", and the same work reports of its sixty action patterns that *"Nineteen patterns occur once and 30 occur at most twice."* [13]. The largest to date starts from *"13,238 harness-related issues linked to concrete fixing commits or pull requests"*, where two authors read every issue description **and the corresponding code change** and then merged them by card sorting along two verbatim axes, *"similar targets and behavioral effects"* [4] — location and action, with no third. All three read the code changes of real repairs, so what is missing is not patch analysis but a third axis for the analysis to stand on.

**The remaining columns.** Object: the integration-boundary work studies the server-side programs on the tool-providing side, explicitly excluding repositories that use the protocol only as a client, proxy, framework or in tests [13]; the model-swap replay work does drive real agent loops, but the artifact under study is an evaluation method and its harness is instrumentation it built itself [16]. Historical repairs: the agent-reactive bug work codes up to "a merged harness pull request exists" and asks nothing beyond that [12]; the oracle-signal work treats `fix` as one pull-request task-type label, and the production-code side of the diff is discarded in its pipeline [22]. Runs and verifies: the call-site contract work triggers dozens of mechanisms at run time with code-level cross-checking, and what it measures is whether a mechanism can be triggered, not the survival of one repair under variation [18]. Counting base: the agentic framework census has over four hundred manually verified repairs and states of itself *"taxonomy construction rather than prevalence estimation"* [19].

### 3.3 What each work counts, and why it cannot produce the quantity we want

| Work | What the one thing it counts is | What value it records | What it takes as ground truth | Where the counting base comes from | Why it cannot produce the quantity we want |
|---|---|---|---|---|---|
| Harness test adequacy [6] | One harness function, one historical bug | Coverage, mutation score, whether a test fails on the buggy revision and passes on the fixed one | The repository's own implemented contracts plus the developer's patch | A bug set mined from historical fixing commits | Its bugs are relative to the buggy revision; the residue left on the repaired revision after a generalization has no place |
| Flaw diagnosis and automated repair [4] | One failed trajectory | Diagnosis accuracy, task completion rate | The task-completion verdict plus manual diagnosis labels | Sampled tasks from four benchmarks | The outcome variable folds "how the scope changed" into the task completion rate |
| Recovering reusable experience [5] | One model-generated piece of reusable experience | Share repaired correctly on the first downstream attempt | A full rerun of the CI workflow | A set of pull-request-level CI repairs | The ground truth is genuinely external, but there is only one outcome variable and it does not decompose |
| Agent-reactive bug issue study [12] | One bug report | Symptom × triggering-behaviour classification, which side the repair lands on | Two coders' pattern manual | The manually labelled report set | The endpoint stops at "a merged pull request exists" and asks nothing beyond |
| Integration-boundary fix patterns and benchmark [13] | One verified issue–repair record | Boundary group × action pattern | Behaviour checks written by the benchmark's authors | Issues with a localisable repair | Neither level is "whom it applies to", and it states of itself that it does not estimate prevalence |
| Three-state replay of validation evidence [14] | One run of a repair agent | The four evidence-role cells | The developer's gold patch | The benchmark task set | All four cells are defined by the buggy and gold states, and our object is the gold state |
| Multi-faceted reproduction tests [15] | One requirement stated in an issue report | How many facets the reproduction test covers | The behaviour stated in the issue report | A set of reported issues | Facets come from the report, and a scenario nobody has hit appears in no report |
| Replay validity after swapping the model [16] | One replayed action or branch | Reconstruction match rate, share of valid states | A control fork at the same model and fork point | The number of replayed actions and branches | The artifact under study is an evaluation method, not some repository's repair |
| Controlled study of harness design [17] | One controlled configuration cell | Task outcome | The benchmark's own containers and validators | The number of controlled cells | The guard and permission layer is held fixed as a common execution substrate |
| Call-site contract adequacy [18] | One LLM call site | Whether a check exists, whether it is adequate | A normative reconstruction, inferred and manually verified | Total call sites | A snapshot of one commit per system, with no estimator for "was it still enough later" |
| Agentic framework bug census [19] | One fixed bug | Conceptual component × presence of tests | The coders' classification manual | The manually verified bug set | It states of itself that it does taxonomy construction rather than prevalence estimation |
| Issue benchmark for these systems [20] | One reproducible issue | Whether it reproduces, whether an agent resolves it | The developer's committed patch | The number of admitted tasks | Admission requires a developer patch, so the residue is not in the value space |
| How fixes become bugs [21] | One repair | Whether it was repaired again later | Manual adjudication | The manually judged repair set | The event is "a repair", not "a repair carried somewhere to be reused" |
| Oracle signals in test code [22] | One test file patch | The syntactic type of the oracle signal | A regex classification manual | Cumulative test file patches | The production-code side of the diff is discarded by the pipeline |
| Migration at model retirement [23] | One hardcoded model identifier | Whether it is hardcoded, whether the change came before or after shutdown, how many lines changed | The provider's official retirement announcement and date | Occurrences of the identifier | It never asks whether the scope travelled with the action |
| Harness bug reproduction and skill distillation [24] | One real issue–patch pair | Reproduction success rate, skill reuse effectiveness | The repository's own patch and execution result | The number of executable cases | What is evaluated is the distilled skill, not the maintainer's reuse |
| Fix patterns in agents [25] | One fix pattern | Pattern distribution | The coders' pattern manual | The labelled repair set | The pattern table merges by action, and the scope dimension is not recorded |

Three doors are shut the tightest and are worth stating separately.

**The first is a benchmark inclusion rule.** The benchmark in the test-adequacy work is built on two verbatim rules: *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*, and *"we retain only bugs that cannot be exposed by any test in the buggy revision"* [6]. The second defines a bug as one that no test in the buggy revision can expose, so the existence of every admitted case is certified by that historical repair, and the class "the repair is merged and the same obligation still fails under another legal behaviour" has no place in its value space: that is not a bug in the buggy revision but a residue in the repaired revision. Expand the corpus tenfold and the quantity still does not appear. The same work also writes the event this study measures up as a false positive: its manual-review rule is, verbatim, *"fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and must not demand behavior beyond existing contracts"*, and a test that *"assumed unsupported behavior"* is judged a false positive. That sentence must be read with its construction attached: both of its instances are **undocumented** assertions (quoted verbatim in the quote index), whereas this study's obligations always come from upstream documentation, protocol specifications, or the provider's own error text. The two overlap without coinciding, and the overlapping part is exactly this: the event this study measures would be recorded as a false positive in that accounting.

**The second is the only one with a genuinely external ground truth.** The entangled-history work applies the generated patch and reruns the entire CI workflow, verbatim *"an instance is resolved only if the workflow passes"* [5]. That is not checking a patch with a patch, so this study **must not** use that rebuttal against it. What closes it is something else: the table in which it weighs abstraction levels has exactly one outcome variable, the share repaired correctly on the first attempt, and that share is equally consistent with "the scope travelled, hence more usable" and with "the scope was dropped, and being dropped made it more general, hence more usable". It also writes itself that information from historical repairs *"is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."* — whether a historical repair's premise of applicability holds on a new object is unknown, that sentence is theirs, and what this study does is measure it. **The problem is not how external the ground truth is, it is whether the outcome variable can be decomposed.**

**The third is the reference standard itself.** Three-state replay requires a buggy state, a candidate state and a developer-fixed state, and this study's object is itself the developer-fixed state, so its four-cell discrimination table degenerates to two cells; the sentence it wrote in its own construct-validity section is exactly where this study stands: *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is **incomplete** or where **multiple valid fixes** exist."* [14]. As described, automated patch assessment detects overfitting using a reference implementation that is not the candidate patch itself [26], and here the repair under assessment is the only reference implementation; the call-site contract work reconstructs a normative contract per system and states of itself that each was *"analyzed at one commit each"* [18]. **While the ground truth is "did this repair fix the reported failure", a repair that carried both halves and a repair that carried only the action take the same value.** The third thing this study needs is therefore an obligation **not derived from this patch**, which is the load-bearing wall of §4.4.

### 3.4 Prioritisation has been done before; how does our ordering key differ?

As soon as RQ4 asks which few to test first under a limited budget, it steps into the mature literature on regression test selection and prioritisation. As each describes itself: one generates tests directed by program changes so as to expose behavioural differences between versions [8]; one uses developer intent expressed in natural language to judge whether a difference is expected [9]; one orders the execution of a test subset after a prompt or model change [10]; and further work reports that model-generated assertions may treat a defect as expected behaviour [11]. These four have not been obtained in full by this project, their rows in the table above are left blank, and they are paraphrased here only as they describe themselves; **the prioritisation column of the comparison table therefore cannot be used to claim a gap** — every row carrying symbols is ✗ there, while the works that actually prioritise are exactly those blank rows, so that column serves only to mark how the ordering keys differ.

The difference lies in the **ordering key**: ordering by code diff asks "which lines changed this time, and which tests pass through them"; ordering by prompt or model change asks "whose execution is affected by this replacement"; **ordering by repair scope asks "after this merge, which scenarios went from unhandled to handled, or the other way round".** The keys of the first two sit on the change side; the key of the third sits on **the boundary of the scenario set**. The two come apart because one changed line can admit one class of scenario and exclude another at the same time, and on the diff those are a single edit; conversely, a rewrite inside a shared function that changes no scope is conspicuous on the diff yet moves no scenario in or out.

For that reason RQ4's main comparison is not random but **change-and-contract-directed**: the same model, the same candidate pool, the same code and documentation, with only the ordering key swapped. If the real risk lies inside the shared implementation, inputs whose scope did not change will also expose errors and reading the diff directly is the better strategy — that result is reported just the same, and it means whoever selects tests can skip the scope prediction step.

### 3.5 Four research questions

**RQ1 and RQ4 are load-bearing side by side. RQ1 produces a quantity for which no existing design has an estimator**: how the repair scope changes in one reuse a maintainer made. **RQ4 turns that quantity into an ordering usable at review time**: which few scenarios to test first when the budget is limited. RQ2 and RQ3 answer whether the quantity has consequences, one asking in the repository's own record and one asking in execution, and the latter is precisely the part the former cannot see by construction. All four carry a direction, and the direction can be overturned by the data.

| Research question | Main comparison | Reportable results |
|---|---|---|
| **RQ1　When a repair action is reused, how does its scope change?** | Before and after generalization: which paths share the action, what the trigger conditions rest on, and which scenarios are admitted or excluded | How many events have their scope preserved, widened, narrowed, changed in both directions, or unknown; the form in which the scope survives; and how these relate to the way code is shared |
| **RQ2　After which changes is a repair of the same requirement still observed?** | Starting at the generalization merge, tracking subsequent records by the change type from RQ1 | The time to the first visible corrective merge on the same requirement, the paths involved, and the observable follow-up span |
| **RQ3　Which prior behaviours are preserved, improved, or regressed?** | With model and endpoint fixed, running the same set of independently grounded variations on the two adjacent revisions | The behavioural transitions observed per event, and their relation to the trigger judgement, the action implementation, or the accompanying steps |
| **RQ4　Given the same candidate inputs, does selecting by repair scope detect regressions earlier?** | Same event, same model, same candidate pool, comparing the first 8 inputs under different orderings | The share of events with a regression detected within budget, the position of the first detection, and the end-to-end cost |

> **If RQ1 is false, the data looks like this**: in the great majority of reuses the scope is preserved unchanged and the distribution over the five values collapses onto "preserved"; or most of the reused original repairs do not point to a comparable scope at all, in which case this study's own scope shrinks to the part that does, and how large that part is becomes the first number this question reports. If the scope is always preserved unchanged, RQ2 and RQ3 have no object, and the proposition a whole line of work takes as a premise, that one generalization generalizes both halves, gets one confirmation with a stated sampling frame: a negative result with a counting base. **And this ruling was fixed before any work began.**

> **If RQ2 is false, the data looks like this**: the intervals to the next repair after the several kinds of scope change show no distinguishable difference, or the great majority of reuses have no next repair at all. This question has a region invisible by construction, and it looks the same on either side: a repair whose scope is too narrow but whose gap nobody has hit yet looks exactly like a repair whose scope is entirely adequate, and neither has a next repair. **So this question can rule out the alternative explanation that the loss has no consequences, and it cannot establish that no next repair means no problem. And this ruling was fixed before any work began.**

> **If RQ3 is false, the data looks like this**: the great majority of post-generalization revisions pass on all retained legal variations, with regressions concentrated in a few events of visibly poorer implementation quality; or the values on the regression side and the scope-change side are independent and the interval for the association crosses the line of no association. The first says the invisible region was empty to begin with, which at the same time establishes "was this repair repaired again later" as an adequate proxy on these systems: a negative result with a counting base. The second says a scope that does not travel is a property of the reuse mechanism rather than of the repair, which changes exactly where to intervene — not in how repairs are written, but in what a reuse is required to bring along. **And this ruling was fixed before any work began.**

> **If RQ4 is false, the data looks like this**: the four orderings show no distinguishable difference in detection within the first 8 inputs, or the change-and-contract-directed comparison is higher. The first establishes a boundary: in this candidate pool and at this budget, analysing the scope explicitly adds nothing over reading the diff, and whoever selects tests can skip the prediction step. The second says the risk lies mainly inside the shared implementation, in which case the effort should go to variation generation rather than ordering. And if the whole pool rarely covers a real regression, ordering has no room to improve and the problem moves to the generation side. **And this ruling was fixed before any work began.**

**Expectations to be tested.** A shared action may still be controlled by several local trigger conditions; where different paths restate the same requirement, a later repair may reach only one of them. An equally reasonable explanation is that the paths genuinely carry different requirements and judging them separately is more accurate. To separate the two, RQ1 records whether the paths carry the same obligation, RQ2 distinguishes corrections inside the existing scope from newly supported cases, and RQ3 retains inputs on both sides, those that should fire and those that should stay unchanged.

## 4. Study design

### 4.1 Which 8,260 pull requests, and how is sampling stratified?

The parent project's data inventory records that, as of 23:59:59 UTC on 9 December 2026, nine repositories — Qwen Code, Gemini CLI, OpenHands, opencode, Goose, Kilo Code, Codex CLI, Cline, Crush — contain **8,260 merged pull requests that close an issue**. The list and its per-repository counts are in the version-controlled repository (`../../001_data_crawling/data/population_prs.csv` and `summary_by_repo.csv`) and can be checked case by case; the diff, issue body and timeline of every pull request are already in a local copy, and this study issues no new retrieval. The per-repository counts differ by nearly an order of magnitude, from **1,986** at the largest (Qwen Code) to **116** at the smallest (Crush), so sampling is **stratified by repository and the nine are not pooled**, nor are slots allocated evenly by total size; combined estimates are weighted by the sampling design.

Pure refactorings may close no issue, so the conclusions are confined to this class of pull request. Public records outside the list can explain mechanisms and history; they do not enlarge the counting base of the main sample.

The unit of analysis is **one change made by one generalization merge to one behavioural requirement in one repository**: a pull request that consolidates five judgements addressing the same requirement is one event with five paths retained; if it also changes a requirement that can be accepted independently, a separate record is created and the shared pull request noted. Each event retains four revision positions.

| Position | Definition | Use |
|---|---|---|
| F−, F+ | The state before and after the original repair entered the target branch | Confirms the original problem and the provenance of the repair; where reconstruction is possible, re-checks the original reproduction case |
| G−, G+ | The last state before the generalization entered the target branch, and the state after the merge | Compares behaviour from the same initial state. Even where F+ and G− are months apart, G− is the baseline |

How the four positions are pinned (parent nodes, squashed merges, multi-commit boundaries, mixed changes) is in Appendix A.5.

### 4.2 How are events found, and how is RQ1 answered?

1. **Screening candidates.** Stratified by repository, search the existing diffs for added callers, merged similar logic, rewritten trigger conditions, changed dispatch tables, and extracted shared functions. Titles and keywords assist retrieval, but the identification criteria rest on the shape of the diff, not on the word "refactor" in a commit message. In each repository, randomly audit a share of the pull requests not selected and report the audit volume and the events missed; if a screening rule is added, re-apply it to the whole set.
2. **Confirming inheritance.** Two coders independently read the original repair, the code before and after generalization, and the prose of the time: first writing down what the change claims to solve, then checking the operated object and the link between revisions, without looking at subsequent repairs or this study's execution results. Admission requires neither that a re-repair occurred nor that a runnable failing case already exists.
3. **Coding the halves apart.** Fill in the table below per path. Where judgements are spread across callers, configuration tables and function bodies, their combination is kept. Where no explicit judgement is found, confirmable unconditional execution, an implicit judgement, and insufficient information are distinguished.

| Field | Coding basis | Why it is recorded separately |
|---|---|---|
| Action and operated object | State the verb and the object, then record copy, extract to shared, modify implementation, or leave as is | Rewriting the session history and rewriting only the outbound copy have different consequences |
| Location of the trigger condition | Caller, shared entry point, function body, configuration table; multiple allowed | A judgement left in the caller may still take full effect |
| What the judgement rests on | Identity, capability declaration, data property, runtime state; combinations allowed | A centrally maintained list still judges by identity |
| Change in repair scope | Preserved, widened, narrowed, changed in both directions, or unknown over comparable scenarios | One rewrite can admit new scenarios and exclude old ones at the same time |
| Form in which the scope survives | Preserved as is, rewritten as a more general rule, scattered into a string of literal values, dissolved into an assertion on the shape of the output, or not retained | A ten-entry list and a shape assertion both read as "the scope is here" in the code |
| Accompanying steps and stated reason | Which further steps are depended on before and after, what grounds the maintainer gave, and where the evidence comes from | A filtering action can execute correctly and still deprive a later call of information it needs |

Scope is compared only over **scenarios that both revisions support and that carry the same requirement**, where "support" is judged from the interface, configuration and documentation of the time, and a revision that actually failed may still be inside the supported range. "Preserved" is recorded only where historical rules confirm that the old and new sets contain each other; where only local examples exist, the observed difference and its scope are stated. Seeing one newly admitted scenario still does not rule out that others were excluded. Newly declared support is listed separately, and the two boundaries between "rewritten as a more general rule" and "scattered into a string of literal values" are fixed in the manual beforehand.

"Rewritten as a more general rule" requires the new rule to still hold in the scenarios the original scope covered, checked case by case rather than judged from wording; "scattered into a string of literal values" is recorded separately from "rewritten as a rule", because a list and a shape assertion both read as "the scope is here" in the code, and they give opposite answers for an eleventh case that has not yet appeared.

Two coders first calibrate the rules on pilot cases, then freeze the manual and code the main sample independently: raw agreement and the applicable agreement coefficient are reported per field (multi-select fields per item present), and a third person adjudicates disputes with the original labels retained. Cross-tabulations are reported by repository and requirement type, with numerator, denominator and the number of undecidable events given for every ratio. **This step cannot be automated**: mechanical rules can count parameterisations and assertions but cannot tell "a loop over the list in the code under test" from "a loop over a string of literals", which is exactly the boundary between the two halves — that is an empirical reason for manual coding, not a methodological convention.

### 4.3 How is a subsequent repair identified? (RQ2)

Starting from the moment G+ merged, search forward in the existing data for the first corrective merge addressing the same requirement over the same existing supported range, with two coders checking the input premise, the expected result and the affected paths. For instance, a tool result that was already supported but mispaired under parallelism counts if the pairing is corrected; a newly added model, a changed endpoint requirement, and the same error code arriving from a different field are each recorded separately. Problems fixed in the same generalization belong to the starting point.

The main analysis takes the first qualifying generalization event per evolution chain and treats later ones as evolution records, so that one repair is not counted into several starting points. We report the number of trackable events, the time to first correction, and the number still under observation at each time point; events with no correction found by the data cut-off are treated as right-censored, meaning only that none was observed within that span rather than that the interval is infinite, and a withdrawn feature or a changed contract is recorded separately as a termination reason. Before any grouped outcome is inspected, a common comparison window is set from the follow-up span available per repository; only events fully covering that window are compared, and the censored time distribution is shown separately over all events.

**This record has a region invisible by construction, which has to be reported with the results.** On 17 January 2026 a Cline user filed a well-formed report: version number, three numbered reproduction steps. Three minutes later a bot posted the root cause and was right — the harness substring-matches on the model identifier and, on seeing a certain fragment, substitutes one role name in the message, while that third-party provider's endpoint accepts only the original role name. Two days later the reporter posted an update, verbatim:

> *"I also raised this issue with Venice.ai, and they've added support for the `developer` role ... As a result, **you'll no longer be able to reproduce this specific issue**"*

Three weeks later a maintainer closed it as completed, and the whole timeline carries no linked repair pull request. A repair may be not only insufficient but also no longer needed, and neither case produces any event in the repository — and nor does a repair whose scope is too narrow but whose gap nobody has hit yet. "Was it repaired again later" is therefore a record that sees one half.

Maintainers may handle heavily used paths first; repository activity, change size, the age of the event and the feature category may also jointly affect the record, so group differences are checked against these factors and pull requests that merely refactor are distinguished from those that also extend functionality. Where events are few, only case counts and the time distribution are given, and the interval is not interpreted as the time at which a real failure occurred or as a causal effect of the generalization.

### 4.4 How is repair scope tested in execution? (RQ3)

RQ3 draws only from events already coded for RQ1, so every event that runs already carries a value for its scope change and the two sides can be paired on the same event. Sampling is stratified by repository and boundary type, covering outbound messages, streaming assembly, tool-result correlation, session state and ID normalisation; admission requires that G− and G+ can be pinned, that the expected result can be judged independently, and that the relevant path can be driven offline. Elimination reasons are recorded at every stage and the type differences between admitted and non-admitted events reported; whether the original repair can be reproduced is accounted for separately and does not drive selection via the pass or fail of G−'s or G+'s own tests. The two sides lose cases for different reasons — on RQ1's side because the original repair points to no comparable scope, on RQ3's side because it cannot be made to run — so the paired subset is smaller than either side, and that shrinkage is reported with the results.

**First establish what is allowed to happen.** A researcher who has seen neither the implementation patch nor the subsequent repairs writes down the legal inputs, the acceptable results, the forbidden results and the parts still unknown, from the protocol applicable at the time, versioned documentation, checkable endpoint feedback, or independent behavioural requirements that already existed; a second verifies it independently. This blinding is the reuse of a published protocol, verbatim *"we provide each technique with the buggy location ... but without exposing the patch, bug description, or fixed-side implementation"* [6]. A single error message supports only the corresponding scenario. **If that historical repair is the only source for "what the behaviour ought to be", the case is judged insufficiently independent, counted separately and moved out of the main analysis** — for some cases this does happen, and leaving them in the main analysis would be checking a patch with a patch. Internal retry policy and external protocol obligations are reported separately. Obligations are always deterministic observable properties: whether message content is preserved, whether tool results are correctly correlated, whether lifecycle transitions are legal, whether termination is normal, whether local state is consistent; "byte-identical output" is distinguished from "semantically equivalent". Ambiguous cases are adjudicated by humans, not decided by a model's verdict.

**Then establish which judgement a variation can reach.** Once the existing code annotations and the independent criteria are frozen separately, the two are aligned: every admitted event must at least be able to state which input or state is changed, which layer of judgement it bears on, and what result would separate the explanations. The main analysis fixes endpoint, model and protocol version — the provider-identity axis is held fixed, because that is the axis of another direction in the same project. If the trigger condition looks only at the model name, changing the chunking cannot test that judgement; such events stay in RQ1 and RQ2, and where the internal handling can still be verified, the result of its action is reported separately.

**Finally run both revisions.** Partition the input types independently from the protocol, fix in advance the case budget, seeds and decision method per type, and record the overlap with the original tests. Three groups of cases run in parallel: the original reproduction, the independent variations, and behaviour that was already correct (to detect damage in the reverse direction). Both revisions are driven by preset local inputs and mock services; the engineering and disclosure conditions are in Appendix A.9. Dependency versions, the branches reached, intermediate values before and after the change, and the final result are recorded. Every minimal case we rewrite, simplify or mutate ourselves is labelled at its evidence level and not written up as the reproduction of a real bug. Cases that cannot be built, whose variation legality is unclear, whose execution is unstable, or that cannot be adjudicated are reported separately; and any claim that something is not directly covered by existing tests is confined to the test snapshot inspected.

The environment layer needs no further self-validation: it has been calibrated by others, verbatim *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly"* [16], so the risk is on the model side rather than in container reconstruction. What this study runs here are deterministic local fixtures pinned to a commit rather than model-driven trajectories, so the noise floor measured in that same work (verbatim *"so even same-model replay is unsound on some serving stacks"*, which states of itself that this is a comparison between deployment configurations) does not land on the main results. The corresponding boundary is that this study claims nothing about real closed-loop reliability.

**How large the part that can be made to run is, is itself a result to report.** For some historical events, reconstructing the runtime environment of the time is structurally impossible, and this is a fact about the world: the only benchmark built on issues of this kind of system writes down, as one of its failure reasons, verbatim *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) may have changed since the issue was reported, making it impossible to reproduce the same failure."* [20]. This study therefore reports how many were attempted, how many ran, and why each of the rest did not, stratified, because the side that does run is biased toward events that are newer, have fewer dependencies, and depend less on any one hosting service. The direction of that bias can be stated in advance, which makes it a reportable stratified fact rather than a loss.

Goose's [#9704](https://github.com/aaif-goose/goose/pull/9704) can already look back to an earlier reasoning-only message when the chunk holding the tool call carries no reasoning content. After [#10083](https://github.com/aaif-goose/goose/pull/10083) corrected duplicated content, [#10366](https://github.com/aaif-goose/goose/pull/10366) extended the look-back to several messages and mixed messages. Taking #10366 as G, the study asks whether the content a call requires is preserved as required after reassembly.

The model, the turn, the tool call and one piece of synthetic content are held fixed. The table below is an input design awaiting approval, where A and B are two traceable synthetic parts. Each layout must first be shown to be permitted by the protocol or the corresponding interface.

| Control | What alone is varied | Which judgement or step it checks |
|---|---|---|
| A and B arrive with the call | Baseline layout | Whether the direct handling path works |
| A and B form one earlier chunk, the call arrives after | Whether the parts and the call share a chunk | Whether earlier messages can be looked up |
| A and B form two earlier chunks, the call arrives after | The number of earlier chunks | Whether taking only the last one misses A |
| A arrives first, B arrives with the call | Whether the last chunk already holds partial content | Whether the program still looks for A once B is present |

Compare first whether the input reaches the target path on both revisions, then check the message finally emitted against the confirmed obligation. If the contract requires full return, check content, order and attribution; if it only requires a field to be present, report the completeness observation additionally rather than upgrading it to a protocol failure. If a layout can only be obtained by constructing internal messages directly, the result is confined to that layer. No experimental result is pre-filled in the table.

### 4.5 How are results interpreted?

| G− | G+ | What can be said under the same input and the same requirement |
|---|---|---|
| Pass | Pass | The tested behaviour is preserved. A different implementation may still have been adopted |
| Fail | Pass | An improvement is observed. Check next whether the change in trigger condition or action explains it |
| Pass | Fail | A regression is observed. Concurrent changes and environment differences must be ruled out |
| Fail | Fail | Both revisions are limited. Check whether the failure mechanism is the same |

Pairs uncertain on either side are listed separately. Judgement is per input first, then aggregated per event: the main results are "the number of events with at least one regression" and "the number with at least one improvement", each divided by the number of events with a comparable verdict, reported together with the events showing both and the number of adjudicable variations per event. Under a common budget, the regression rate and improvement rate per event are then computed over the comparable inputs that previously passed and previously failed respectively; where the counting base is zero the ratio is marked not applicable rather than recorded as zero. Within the runnable subset every event is weighted equally, so that one repair with many cases cannot dominate; missing and non-runnable events are not treated as passes.

**How is a failure judged to involve the trigger condition?** First check whether the target action executed, then what it changed; where something expected to be handled was not, or something that should have stayed unchanged was rewritten, change only that one judgement in an isolated copy and compare results with the other steps and inputs identical. Only if the verdict then recovers and the relevant controls still hold is that judgement listed as a local cause supported by intervention evidence; the remaining criteria (the action executed but the result unsatisfactory, several factors acting together, "mechanism unclear" where isolation is impossible) are in Appendix A.10.

Event-level improvements and regressions are cross-tabulated against RQ1's trigger-condition location, judgement basis and scope change, with event counts, ratios and between-group differences per cell; events carrying the same requirement with the same operation, but with the trigger condition maintained per caller versus in one place, are compared first, and events whose trigger condition is unchanged while the action changed are used to check other explanations. RQ3's verdicts are then crossed with the RQ2 record for the same event, where the most informative cell is "no correction seen during follow-up, yet failing on a legal variation after generalization" — which is exactly what the region in §4.3 looks like once it is driven — with evidence and observation span listed case by case. Outside the runnable subset, none of this estimates how many real failures a repository under-reports.

### 4.6 After a generalization, which tests run first? (RQ4)

#### Hypothesis

When execution or human-review slots are limited, testing the scenarios whose repair scope changed first, paired with adjacent scenarios that should stay unchanged, raises the chance of detecting a real regression within the first 8 inputs. The main comparison is test ordering taken directly from the code diff and the contracts; how the two ordering keys differ is in §3.4.

#### An operational selection rule

Take the Gemini CLI case from §1: existing tests already check that thought parts disappear, and the next test can either check more parts awaiting deletion or check the tool call left behind after the deletion. The scope-directed strategy first looks for paths newly admitted into the filtering logic, then asks what further step the old path performed, and picks a control that changes only the relevant state.

These examples have been used in designing the strategy and are all excluded from the held-out evaluation.

| Change | Preferred control | What each needs to be observed for |
|---|---|---|
| Gemini CLI applies the filtering to another path | With model and configuration unchanged, contrast the currently active turn with a completed turn | Whether both legal histories, after handling, retain the call information the subsequent request needs |
| Cline relaxes the turn-level retry | The same transient disconnection, occurring with only reasoning parts and just after the first ordinary text | Which turn retries, and whether content already delivered is delivered twice |
| Goose widens the look-back | Content, tool call and order all identical, varying only whether the last chunk holds partial content | Whether content from earlier chunks is lost, duplicated or mispaired |

For each candidate input, first predict whether G− and G+ will perform the selected repair action. The two predictions give four classes: newly firing, ceasing to fire, still firing, still not firing. Inputs that cannot be judged are listed separately. **This is a pre-run prediction, and a different kind of label from the pass-or-fail verdict of §4.5.** Newly admitted into the scope may mean an improvement, and still firing may come with a regression.

The scope-directed strategy allocates slots in this order.

1. Group by "call path, class of scope change" and alternate between the newly-firing and ceasing-to-fire classes, taking paths not yet covered; skip a class that is absent.
2. For each change scenario selected, add a legal control that differs in one relevant factor and whose firing state stays stable (factors related to the change — history state, optional fields, chunking, parallelism — come first). Each pair takes two slots.
3. With several groups of candidates, prefer combinations involving accompanying handling on the old path that this round has not yet touched, and fill remaining slots by input diversity. Where there is no scope change or the predictions are all uncertain, fall back to the diversity strategy and record the fallback share; ties are broken by a frozen random seed.

#### How the comparison is made fair

Each event gets one shared candidate pool per random seed. The input material includes the relevant code of G− and G+, the generalization diff, the documentation and interfaces visible at the time, and the existing tests; the model outputs structured message sequences, configuration, variation factors and provenance. Candidate generation uses a uniform neutral prompt that asks only for legal inputs and diversity, avoiding any up-front requirement that candidates be paired around the scope. Variation generation reuses the published contract-aware harness test generation [6], reconstructing from its published protocol and labelling the reconstruction where the artifact is unavailable, after which a fixed transformation program writes each scenario into a local test input. Input legality is verified independently and semantically duplicate items merged, with eliminated candidates and generation cost recorded; a case is not removed merely because it did not fire the change or found no problem.

| Method | How execution slots are allocated | What it separates |
|---|---|---|
| Random draw | Sampling without replacement from the same candidate pool | What candidate count alone can achieve |
| Input diversity | Covering unseen input factors and combinations in rotation | Whether ordinary diversity already suffices |
| Change-and-contract-directed (main comparison) | The same model selects, directly from the code diff, the call paths and the contracts, the inputs most likely to expose a regression | Whether analysing the scope explicitly still adds anything once the same code and documentation have been read |
| Repair-scope-directed | First predict the repair scope of both revisions, then select in pairs by the rule above | Whether scope changes plus adjacent controls detect regressions earlier |

The two model-based orderings use the same model weights, candidate pool, source material and reasoning-token cap, with the reasoning spent predicting the scope counted against that cap. The researchers' independent scope labels are used only for diagnosis after scoring and are given to no automated method. One ablation keeps the scope prediction and removes the paired selection, separating the contribution of the prediction from that of the control pairing. The repository's own tests are run separately as a common starting point, and the additional detections obtained where those tests already pass are reported separately.

#### Which information must be hidden?

Split by evolution chain: the development and held-out sets are divided before any prompt is adjusted, and different pull requests of the same repair, derived paths and duplicate submissions may not cross groups; where the sample permits, a whole repository is held out for review, and evolution chains already used in design serve only as development material. Stop the clock at G+: the model and the ordering method see no subsequent issue, re-repair patch, newly added regression test, RQ2 outcome, RQ3 execution result or human failure label; online retrieval is disabled, the model version and known training cut-off are recorded, and where memorisation of public code cannot be excluded this is stated as a limitation. Order before executing: every strategy first freezes its ordering and the input hashes, after which candidates are run and adjudicated blind against the independent contract; offline, the same input may be run once on each revision and the results reused while different execution prefixes are simulated, with the review cost of failures needing a re-run recorded separately, and if an actual-coverage-feedback baseline is added, every feedback-yielding trial run also consumes a slot. Separate intent from result: behaviour the original author explicitly set out to change is not a regression if it meets the independent contract, and newly declared support where the old revision carried no such requirement is reported separately as a new-scope attainment rate.

The model's predicted answer, G−'s original output, and the implementation after the merge may none of them serve as ground truth on its own.

#### Where do the GPUs go, and how large is the first run?

A code model that runs stably within the available memory is used on the development sample first, generating candidates offline in batches. Each event uses 3 independent seeds and generates at most 32 candidate inputs per seed. The four strategies order the same candidate pool, and the first 4, 8 and 16 inputs are compared; the pilot's main budget is provisionally 8, to be fixed before the main experiment according to the project's verification cost, with the curve over several budgets retained. One input runs once on G− and once on G+, counting as one paired test slot. Each seed produces a different candidate pool, and within one seed all methods share the inputs.

Estimating from 12 development events, one model proposes at most 12 × 3 × 32 = 1,152 candidates, requiring 2,304 single-revision executions if all are legal and distinct; execution results are shared, so the same inputs need not be run again for each of the four orderings. This is a projected workload with no results yet; the accounting is itemised in Appendix A.7. Where resources permit, a second model is used to check whether the ordering differences hold across models; the pilot stage does not fine-tune any model.

**Confirm first that ordering is worth doing.** If running every candidate costs less than one extra model ordering pass, full execution is the preferred comparison; the study budget can then be redirected to human-review slots, or the question turned toward candidate generation quality, with the change stated before the main evaluation. If the full candidate pool rarely covers a real regression, ordering has no room to improve. Only then does it make sense to compare ordinary variation generation with scope-directed paired generation at equal tokens and equal candidate counts; the two experiments are reported separately, to separate "was that input generated at all" from "was it ordered first".

#### How is the strategy judged effective?

**The main metric is the share of events with at least one confirmed regression detected within the first 8 inputs.** For each held-out event and each seed, score 1 if any legal input among the first 8 passes on G− and fails on G+ under the same independent contract and is confirmed by a re-run, and 0 otherwise; average over seeds within an event first, then equally over all pre-admitted evaluable events. Insufficient candidates, generation failure and finding no error all stay in the denominator with their reasons recorded — no detection does not mean no regression. If the shared execution environment fails, all strategies are handled identically under a pre-stated rule and this is disclosed.

We report the event-level paired difference between the scope-directed strategy and the main comparison, its interval, and the detections unique to each side, resampling in groups by evolution chain; also the slots consumed before the first detection, the detection share attainable once all candidates are run, the invalid-candidate rate, the duplication rate, GPU time, execution time and human-review time, with recall computed separately over the subset with independently confirmed regressions. Persistent problems failing the same contract on both revisions are counted separately. If confirmed regressions or events on which the methods disagree are too few, only feasibility and individual cases are reported, with no ranking of the strategies; manually constructed mutations are used only for supplementary diagnosis.

## 5. Pilot, feasibility and contributions

### 5.1 What gets done first

Ten to fifteen events are selected first from the candidates, across different repositories and different handling stages, covering trigger conditions left in the caller, centralised dispatch, and rewritten input judgements, with at least one refactoring whose behaviour is expected to be unchanged. The pilot sample is used to debug the labelling and execution workflow, and the main distribution is drawn separately from the sampling frame; public records in the accompanying case book may be used for calibration and are not a random sample. The pilot evidence has established only three things: that the state of the two halves can be read out of a static reading of repair diffs and commit messages, that this variable takes more than one value in real repositories, and where mechanical coding fails; the aggregate figures and instrument details are in `../15-measurements/PAPER4-pilot-report.md`, to which this text only points. All the evidence on the running side belongs to the work this study has yet to do.

The five questions the pilot stage must answer, what each records, and how each falls back when the evidence is insufficient, are listed row by row in Appendix A.6.

The sample size for the main pass is planned from the admission rate obtained by stratified random screening and the between-event variation observed in the pilot: the interval width wanted for the core ratios is fixed first, then the stratified sample size, the follow-up window and the variation budget per type; RQ4 additionally plans the number of independent evolution chains from the smallest detection difference worth identifying and the share of pilot events on which the strategies disagreed. Seed count and total input count cannot substitute for the number of independent events. The nine repositories contribute unevenly, so per-repository results, the per-event aggregate, and the effect of removing each repository in turn are all shown; several obligations inside one pull request stay in the same resampling unit, and intervals are clustered by repository and obligation family. Where the sample does not support a stable estimate, the raw counts are stated. How common a protocol-permitted layout is in real traffic, and whether a user's task ultimately completes, are both outside this study's inferential range. This is an empirical study and the design will be adjusted as coding proceeds; what is frozen is the decision rules and coding manuals fixed before any work (itemised in Appendix A), not the conclusions.

### 5.2 Expected contributions

1. **A new unit of analysis, and a reference standard that needs no reconstruction.** The unit is one reuse a maintainer made, and the reference standard is the scope that same person wrote down in the original repair — needing neither an external registry nor a description we build for it.
2. **An outcome variable that can be decomposed, and a checkable evolution record.** Whether the scope was preserved, widened, narrowed or changed in both directions, the form in which it survives, and how long after this merge the same requirement was repaired again: coverage, task completion rate and the share repaired on the first attempt all fold these into one number, and here they are reported separately. For every event, the original repair, the revisions before and after generalization, the path that decides the action, and the contract evidence are all traceable.
3. **A check that is executed, rather than an inference about a mechanism.** On the post-generalization revision, drive the family of legal inputs the protocol permits and the repository never tested, and localise each failure to the trigger judgement, the action implementation, or the accompanying steps — today this can only be read off the shape of the code. Even where no regression is found, the result states how many events, scenarios and observable spans it covers.
4. **The pairing of the historical record with the execution result.** Whether the events that lost their scope in a reuse are the same ones that regress under legal variations can only be asked by putting the historical coding and the execution on the same set of events, and it fills the blind region of RQ2: among the events with "no next repair" in the record, which had an adequate scope and which merely have not been hit yet.
5. **A checkable comparison of test strategies, and a set of case-supported review questions.** A fixed candidate pool, the ordering produced by each method, and an independent record of the verdicts, reporting which regressions can be detected earlier and at what added inference and review cost; review questions such as: after the code was extracted, who decides that it runs? Once the input is split into two chunks, does the judgement deciding whether to look back still hold? Does the step that preserved the correspondence on the old path also take effect on the new one?
6. **The applicability boundary of one proxy and one algorithm.** "Was this repair ever repaired again" sees only the part someone has already hit, so it underestimates when the set of obligations grows unilaterally through third parties, and by how much is exactly what the pairing step can report; and generating held-out tests from a reference implementation to detect overfitting is undefined when the object being assessed is itself the only reference implementation.

Where events are shared with other directions in the same project, the same repository, pull request and obligation identifiers are marked. Another direction varies provider and model identity and measures statically how many identity combinations a repair admits; this study holds the identity axis fixed and measures how the scope changes in one reuse. A further direction reads where the X in a shipped test's "holds for all X" comes from, measuring a self-report by the maintainer, whereas this study measures the artifact itself: a test can copy its values from an internal list while the implementation remains general enough, and conversely a test asserting an output shape can sit on an implementation that fails some legal interleaving, so the two quantities do not determine one another. This paper focuses on the evolution around one merge and does not estimate overall provider coverage, the total population a test claims to support, or a benchmark's miss rate.

## Appendix A　Reviewing an event with one record sheet

Each event starts with one sentence that evidence could overturn, for example: "when a transient disconnection occurs and retry budget remains, the old rule excluded every turn with existing content from the scope, and the new rule admits turns with only reasoning parts." Then the following fields are filled in.

| Field | The minimum that must be stated |
|---|---|
| Provenance | Repository, target branch, pull request, F−/F+, G−/G+, inheritance evidence, whether it is inside the sampling frame |
| Object of study | The one-sentence requirement, the affected object, the action and its observation point, the applicable scenarios and those explicitly excluded |
| Repair scope | The comparable input domain, the scenarios expected to be newly admitted or excluded, the form in which the scope survives, boundary controls and uncertainties, plus the firing actually observed at run time |
| Trigger condition | Written before and after as "when … and …, perform …", marking the outer dispatch, the inner judgement and the accompanying action |
| Behavioural criterion | Source and date of the evidence, permitted inputs, results required or forbidden, other permitted implementations, the uncertain parts, and whether it is independent of this patch |
| Controls | What is held fixed, what is varied, the target judgement, the original case, the held-out variations, and the normal behaviour that should be preserved |
| Results | The verdict before and after per input, the execution path, the isolation check, the reason where undecidable, the first subsequent correction or the follow-up end point |
| Selection experiment | Development or held-out set, candidate pool version, model and seed, the ordering per method, the position of the first detection and its cost |
| Review | Two independent labellings, disagreements and adjudication, mixed changes, reused project material |

**Decision rules frozen before any work.** The sampling frame and the inclusion and exclusion criteria; the criteria for identifying a generalization event; the five values of the scope change, the five values for the form in which it survives, and their boundaries; the criteria for identifying a subsequent repair and the right-censoring convention; the obligation reconstruction procedure and its independence criterion; the variation-generation rules and their protocol premises; the failure-localisation code; the pairing rule; and RQ4's development/held-out split, budget and main metric.

**A.2　Isolation protocols for the held-out evaluation (RQ4).** See §4.6.

**A.3　A pairing design that can actually be executed.** See §4.4.

**A.4　From a change to its inputs: three examples.** See §4.6.

**A.5　How the four revision positions are pinned.** Record the target branch, commit hashes and ancestry: for a merge commit check the target-branch parent, for a squashed merge the immediate predecessor, and for a multi-commit change the boundaries of the whole group; changes between F+ and G− are listed separately; a similar implementation without common history serves only as corroboration; where G+ also contains other functional changes, report the behavioural change of the whole merge first and then check whether a specific cause can be localised.

**A.6　Questions the pilot stage must answer.**

| Question | What is recorded | If the evidence is insufficient |
|---|---|---|
| Can the reuse of an existing repair be confirmed? | Candidate count, confirmed count, disputed fields, location of the evidence | Keep similarity-only cases as candidates and tighten the inheritance criteria |
| Can right and wrong be judged independently? | Contemporaneous grounds, versions and covered scenarios per obligation family | Cases with only maintainer intent are used to explain the implementation, and the share adjudicable by independent contract is reported separately |
| Can a behavioural experiment reach the target judgement? | Number of reconstructable revision pairs, reachable trigger conditions, effective controls and cost | Events judged only by identity stay in the historical analysis; with few comparable events, RQ3 becomes a multi-case analysis |
| Is there testable room for scope-directed selection? | Whole-pool detections, the difference over the first 8, model and execution cost, stability across seeds | Where the pool contains no such scenario, study generation first; where running everything is cheaper, report that strategy's cost boundary |
| Can the types be compared? | Event count per type, follow-up time, variation budget and adjudicable share | Where common support is missing or intervals too wide, report the distribution and the cases without ranking |

**A.7　RQ4 workload accounting.** Beyond the 1,152 candidates and 2,304 single-revision executions, preparation, environment validation and repeated verification are counted additionally; each strategy's deployment cost is estimated from the generation, ordering and execution work it would need on its own, not from the marginal cost once the candidate pool is shared. Memory, throughput and single-case execution time are measured before launch, and batch size decided from them.

**A.8　Two coding boundaries for the form of the scope.** See §4.2.

**A.9　Engineering and disclosure conditions for the runs (RQ3).** Independent checkouts in a temporary directory; before any run, the configuration, data, cache and state directories all pointed at temporary directories; inside a sandbox; local fixtures and mock services only, with no provider request and no credential; no change to the main project's implementation or to any global setting; no contact with maintainers, no comments on issues, no disclosure of any triggering detail. Coverage of synthetic variations and the frequency of real model behaviour are reported separately, and the latter this study does not measure.

**A.10　The remaining criteria for failure localisation (RQ3).** Where the action executed but the result does not satisfy the requirement, check the action itself and the accompanying steps, allowing several factors to act together; where isolation is impossible, "mechanism unclear" is retained. For a contract that requires only a result and permits several legal implementations, a function not having run is not on its own grounds for a wrong verdict.

The accompanying case book, *Where does it go wrong after a repair is reused?*, lists 11 real historical leads with their controls, each with its pull requests, commits and issue records. We suggest using Gemini CLI to check accompanying actions, Goose to calibrate chunking variations, Cline to calibrate the boundary of the scope, and opencode to separate outer dispatch from internal conversion.

## Appendix B　Evidence index (first-hand material)

This appendix keeps commit hashes, line numbers and issue numbers. Verbatim quotes and reading levels for external work are in `PAPER4-repair-scope-testing-quotes.md`; aggregate figures from the pilot are in `../15-measurements/PAPER4-pilot-report.md`.

### B.1 The fourth chain in §1 (Qwen Code; the action lifted into a shared location, the scope left behind)

| Event | Raw material | Level |
|---|---|---|
| First verdict (add the field) | `762f603e9` (#3729, 2026-04-29), test comment verbatim *"The provider must always send the field."* | first-hand diff |
| Second verdict (strip the field), ten days later | `7910a5bd4` (#3882, 2026-05-09), comment verbatim *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."*; the scope is bounded by the hostname **or** one of seven literal family names | first-hand diff |
| Third verdict, 119 days later | `87270610a7` (#11049, 2026-09-05T05:42:20Z) *"fix(core): strip reasoning_content from Cerebras requests"*; the three verbatim sentences are in the quote index; date difference 2026-05-09 → 2026-09-05 = 119 days | first-hand diff |
| The shared action helper is called from three provider files | `stripReasoningContent` is called from `mistral.ts` / `cerebras.ts` / `fireworks.ts`, while each of the three still holds its own identity judgement (`isMistralProvider` = seven brand substrings + hostname; `isCerebrasProvider` = hostname only) | first-hand source |
| What the "119 days" rests on | The relevant test file was unchanged between the two verdicts, verified independently both from the commit history and by reading the revision immediately before the third verdict. **Not from any historical CI result** — this study claims no access to historical CI records | first-hand |

The same repository did later converge once: on 15 September 2026, `26fba7cd45` (#11856) lifted the scattered per-provider dispatch into one declarative table (new `reasoning-overrides.ts`, 386 lines, plus a 213-line design document; 36 files, **+3,190/−290**), and that table's values form a closed union of 10 entries, **10/10 vendor names or vendor × protocol names, 0 about payload shape**; **34** days after the convergence a vendor-specific module `deepseek-reasoning.ts` was added. This is a first-hand instance of "the scope travelled as a string of literal values". The same event also appears in `D1-v2-paper-shaped.md` §3 and `D9-v2-paper-shaped.md` §3, carrying different arguments in each of the three places; all three must note the cross-reference.

### B.2 The pole in §2.2 (opencode; the scope dissolved into an assertion on the output shape)

| Event | Raw material | Level |
|---|---|---|
| First repair: two substring checks widened to a five-entry list | `3033afba51` (#37982, 2026-07-20T13:58:49-05:00) *"fix(provider): normalize Mistral family tool call IDs"*; `transform.ts` changed to `["mistral","devstral","codestral","pixtral","mixtral"]` | first-hand diff |
| Second repair, 55 days later: the scope dissolved | `195158c34c` (#48843, 2026-09-13T12:27:04-05:00) *"fix(ai): normalize Bedrock Mistral tool IDs"*; new `protocols/utils/mistral-tool-id.ts` (34 lines) exporting `export const valid = /^[A-Za-z0-9]{9}$/`; new test assertions `calls.forEach((id) => expect(id).toMatch(/^[A-Za-z0-9]{9}$/))`, `expect(new Set(calls).size).toBe(ids.length)`, `expect(results).toEqual(calls.toReversed())` | first-hand diff |
| The five-entry list is unchanged to this day | HEAD `packages/ai/src/protocols/openai-chat.ts:613` | first-hand HEAD source |
| Self-stated limit | `44b6938b2a` (2026-07-20T21:54:22-04:00) *"removed packages/opencode"* — the package was removed on the day the first repair merged, so it **must not** be claimed that the test was green for those 55 days | first-hand |

### B.3 The invisible region in §4.3 (Cline #8714)

| Event | Raw material | Level |
|---|---|---|
| Report body and three reproduction steps | `cline/cline` issue #8714, titled *"Cline injects incorrect role for specific OpenAI Compatible endpoint + model combination"*, Cline Version 3.51.0, `Provider/Model: openai-compatible:openai-gpt-52`, created 2026-01-17T23:47:57Z | first-hand issue API |
| The root cause the bot gave three minutes later | Comment 2 (`github-actions[bot]`, 2026-01-17T23:50:35Z), quoting the code `["o1","o3","o4","gpt-5"].some((prefix) => modelId.includes(prefix))` | first-hand comment API |
| The reporter's update two days later | Comment 3 (`aiuax`, 2026-01-19T20:00:04Z), verbatim in the quote index | first-hand comment API |
| Closed with no patch | 12 timeline events in all: `closed` 2026-02-10T19:09:56Z, `state_reason = completed`; zero `cross-referenced`, zero linked pull requests, zero `referenced` commits | first-hand timeline API |
| The link that cannot be verified | The file and judgement the bot named no longer exist at today's HEAD after a repository refactoring, so "that code survives unchanged" cannot be written; what can be verified is that an isomorphic substring match is still present (HEAD `apps/vscode/src/utils/model-utils.ts`) and that the role is now a declarative field in the model information table (`systemRole`). No event in the record links that generalization to this report — an observation, not a cause | first-hand source |

The same event also appears in `PAPER3-benchmark-base-rate-zh.md` §2 and `D5-v2-paper-shaped.md` §7, where it carries the benchmark inclusion-rule question.

### B.4 The remaining public records used in the text

| Use | Record |
|---|---|
| First chain in §1 (filtering and signatures) | gemini-cli #27971 (2026-07-07), #28509 (07-24), issue #28604 (07-31), #28607 (merged 08-05) |
| Second chain in §1 (empty-reply retry moved into the shared entry point) | cline #12845, #12927 |
| Third chain in §1 (identifier uniqueness) | vercel/ai #11863, issue #16182, #17573; used only as an action-side contrast, not inside the sampling frame |
| §2.1 (turn-level retry relaxed) | cline #14125, #14795 |
| §2.1 (field name rejected by an endpoint) | qwen-code issue #11045 |
| §4.4 pairing design | goose #9704, #10083, #10366 |

### B.5 Sampling frame

The list of nine repositories and their per-repository counts are in `../../001_data_crawling/data/population_prs.csv` and `summary_by_repo.csv`: **8,260** pull requests merged and closing an issue, as of 2026-12-09 23:59:59 UTC, ranging from **1,986** (Qwen Code) to **116** (Crush). The diff, issue body and timeline of every pull request are in the local retrieved copy; both sides of this study work on that data and issue no new retrieval.

### B.6 What each work counts, and why it cannot produce the quantity we want

See the table in §3.3.

### B.7 Where every ◐ in the comparison table comes from, and the boundaries the adjacent works drew themselves

See §3.2 and §3.1.

## Appendix C　References

Reading levels and verbatim quotes are in `PAPER4-repair-scope-testing-quotes.md`; the ledger ids (L*) are that file's entry numbers. Works not obtained in full have their whole row left blank in the comparison table.

[1] Kim et al., [An Empirical Study of Code Clone Genealogies](https://dada.cs.washington.edu/research/tr/2005/04/UW-CSE-05-04-01.pdf), 2005. How related code evolves across revisions. 【not obtained in full｜L28】

[2] Meng, Kim and McKinley, [LASE: Locating and Applying Systematic Edits by Learning from Examples](https://www.microsoft.com/en-us/research/publication/lase-locating-and-applying-systematic-edits-by-learning-from-examples/), ICSE 2013. The edit operation versus the context that selects where to apply it. 【not obtained in full｜L29】

[3] Park et al., [An Empirical Study of Supplementary Bug Fixes](https://web.cs.ucla.edu/~miryung/Publications/msr2012-supplementarypatch.pdf), MSR 2012. The relation between an initial repair and its supplementary repairs. 【not obtained in full｜L30】

[4] Chen et al., [From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws](https://arxiv.org/abs/2606.06324), arXiv:2606.06324. Trajectory-based harness diagnosis and repair. 【full text first-hand + public artifact｜L2】

[5] Muna et al., [RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair](https://arxiv.org/abs/2610.04658), arXiv:2610.04658. Attribution, abstraction and applicability conditions over repair history. 【full text first-hand, incl. appendices and prompt templates｜L3】

[6] Xiong et al., [Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild](https://arxiv.org/abs/2610.04921), arXiv:2610.04921. Contract-supported fixtures and test generation; its suitable constructions are to be reused where possible, with reconstructions labelled. 【full text first-hand｜L1】

[7] Chawla and Koul, [Chronicle: Cut-Point Replay for Regression Testing of LLM Agents](https://arxiv.org/abs/2609.20625), arXiv:2609.20625. Regression verification by recording and replaying execution boundaries; the nearest neighbour to this study's running procedure, to be aligned with or written as reuse. 【not obtained in full｜L4】

[8] Hu, Cadar and Pradel, [DiffTestGen: Change-Directed LLM-Based Testing for Exposing Behavioral Differences](https://arxiv.org/abs/2607.16024), arXiv:2607.16024. Change-directed differential test generation. 【not obtained in full｜L24】

[9] [Testora: Using Natural Language Intent to Detect Behavioral Regressions](https://doi.org/10.1145/3744916.3764527), ICSE 2026. Explaining behavioural differences by developer intent. 【not obtained in full｜L25】

[10] Muse et al., [CASPER: Change-Aware Slice Prioritization for Efficient Regression Testing of LLM-based Systems](https://arxiv.org/abs/2608.00378), arXiv:2608.00378. Test-subset prioritisation for model or prompt changes. 【not obtained in full｜L26】

[11] Charoosaei, Richter and Papadakis, [On the Risks of using LLM-Generated Tests for Regression Testing](https://arxiv.org/abs/2610.11835), arXiv:2610.11835. The risk that generated tests fix wrong behaviour in place. 【not obtained in full｜L27】

[12] *Understanding Agent-Reactive Bugs at the Model-Harness Boundary*, arXiv:2607.15684. The five names of the mitigation patterns. 【full text first-hand｜L5】

[13] *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*, arXiv:2611.39113. The two-level taxonomy and the fragmentation counts. 【full text first-hand｜L6】

[14] *Validation Evidence in LLM Repair Agents*, arXiv:2607.28871. Three-state replay with the gold patch as reference standard. 【read to a judgeable level｜L7】

[15] *SWE-Doctor*, arXiv:2607.00990. Reproduction tests generated per facet stated in the issue report. 【full text first-hand｜L8】

[16] *The Replay Gap*, arXiv:2608.08239. Environment reconstruction fidelity and the noise floor of model-swap replay. 【full text first-hand｜L9】

[17] *An Empirical Study of Harness Design for Coding Agents*, arXiv:2609.20804. Controlled cells and the fixed common execution substrate. 【full text first-hand｜L10】

[18] *When Code Becomes an LLM Call*, arXiv:2610.24545. Call-site contract adequacy and normative reconstruction. 【full text first-hand｜L11】

[19] Agentic framework bug census, arXiv:2604.08906 (ASE'26, DOI 10.1145/3832783.3834378). Taxonomy construction rather than prevalence estimation. 【full text first-hand｜L12】

[20] *AgentIssue-Bench*, arXiv:2505.20749. A benchmark built on issues of this kind of system, and its reproduction limits. 【read to a judgeable level｜L13】

[21] Yin et al., *How Do Fixes Become Bugs?*, FSE 2011. The origin of the outcome variable "a repair was repaired again". 【full text first-hand｜L15】

[22] *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*, arXiv:2606.18168. Syntactic classification of oracle signals. 【full text first-hand｜L18】

[23] Migration at model retirement, arXiv:2609.31288. Hardcoded model identifiers and official retirement announcements. 【full text first-hand｜L19】

[24] *AgentBug-Smith*, arXiv:2609.37864. Automated harness bug reproduction and skill distillation. 【full text first-hand｜L17】

[25] *SelfHeal: Empirical Fix Pattern Analysis and Bug Repair in LLM Agents*, arXiv:2604.17699. The fix pattern table. 【full text in an earlier round, not re-read this round｜L16】

[26] He Ye, Matias Martinez and Martin Monperrus, *Automated Patch Assessment for Program Repair at Scale*, EMSE (DOI 10.1007/s10664-020-09920-w). Detecting overfitting with held-out tests generated from a reference implementation. 【not obtained in full｜L14】

[27] *Right Family, Wrong Skill: Evaluating Risk Exposure in Agent Skill Retrieval*, arXiv:2606.10388. Scope and contract conflicts among near-neighbour skills. 【not obtained in full｜L20】

[28] Argus (arXiv:2604.10345), NaturalEdit (arXiv:2510.04494), Getafix (2019). Rationale recovery, semantic loss in natural-language representations, and fix-pattern learning. 【not obtained in full｜L21】

The above is the selected reading directly relevant to the study design. Tests, error messages and execution results in the cases are attributed to their sources.
