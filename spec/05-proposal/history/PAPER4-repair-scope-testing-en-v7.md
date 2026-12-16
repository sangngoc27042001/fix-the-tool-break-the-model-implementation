# When a Fix Is Generalized, Does Its Scope Come With It?

**Repair scope, subsequent tool decisions, and regression testing in coding-agent harnesses**

*一个修复被推广之后，它的适用范围跟着走了吗？编程智能体 harness 中的修复适用范围、工具决策与回归测试*

Research proposal · English V7 · 16 December 2026

This is the English version of `PAPER4-repair-scope-testing-zh.md` (V7). Where the two differ, the Chinese text governs the experimental design. Earlier versions of both languages are in `history/`; the shared quote ledger is `PAPER4-repair-scope-testing-quotes.md`.

## Abstract

When a tool call completes, a coding agent writes the call and its result back into the history so that the large language model (LLM) can decide what to do next. When maintainers generalize an existing fix to a new path, local tests can confirm that the field which should have been removed was removed, yet they do not necessarily check whether the model can still find the evidence it needs for the next step. We call this kind of generalization a repair generalization, and we study which interaction histories a given action takes effect on, and how a change in that set affects subsequent tool selection.

We will identify repair-generalization events in the version histories of coding-agent projects, compare which interaction scenarios trigger the fix before and after the generalization, and follow subsequent fixes addressing the same behavioral requirement. For events that can be run, we execute the pre- and post-generalization programs at the same decision point. An independent contract first judges the local handling; the same model then acts autonomously on the history each version produced. **Even when both versions pass locally, the distribution of the model's next choice can still change.** We estimate natural variation from independent repetitions within a version, and report improvements, regressions and the net change in completion rate over all pre-selected tasks.

From a single candidate pool of at most 32 legal scenarios, we compare how well different strategies use the first 8 slots to detect local regressions. On a subset of recoverable tasks we additionally test whether reasoning explicitly about the tool evidence the model needs for its next step selects task-affecting scenarios earlier. User authorization is annotated retrospectively from existing records only. The workloads and worked numbers below are study design; this proposal reports no closed-loop experimental results of its own.

**How to read this.** Sections 1 and 2 use cases to delimit what is observed. Section 3 keeps the full literature comparison, with §3.5 collecting the research questions and the limits of inference. Sections 4.4–4.5 give the paired experiment on a single model, and §4.6 defines the test-selection budget. Section 5 and Appendix A describe the pilot and the verification steps.

## 1. Why observe the agent's next step?

### 1.1 A filtering fix, and the tool call it left behind

A coding agent consists of a model, a set of tools, and the program that manages their interaction. We call the program that assembles the history, dispatches tools, retries and terminates the **harness**. The model reads the history the harness has assembled and decides which tool to call next, or to finish. That decision in turn produces the next round of history, so one difference in handling can change the inputs encountered several steps later.

Take Gemini CLI. A single model reply may carry text for the user, a tool call, and separately marked reasoning content all at once. We call the latter a *thinking segment*. Some turns also carry a server-returned signature, which the server validates when it receives subsequent messages.

1. **The original fix.** On 7 July 2026, [#27971](https://github.com/google-gemini/gemini-cli/pull/27971) filtered the model's thinking segments while cleaning the history, so that those segments would not be sent back to the model as ordinary conversation.
2. **Widening the scope.** On 24 July, [#28509](https://github.com/google-gemini/gemini-cli/pull/28509) made some models with context management disabled perform the same filtering. A new test checked that the thinking segments disappeared.
3. **A failure report.** On 31 July, a user reported in [#28604](https://github.com/google-gemini/gemini-cli/issues/28604) that the request after a tool call was rejected for a missing signature. [#28607](https://github.com/google-gemini/gemini-cli/pull/28607), merged on 5 August, explained one failing scenario. A turn's only signature was attached to the segment that was filtered out. The original path processed tool-call signatures turn by turn after filtering; the handling already present on the new path covered only the currently active turn. When an earlier call was resent with the history, the signature could therefore be missing. That PR also reported a regression test going from failing to passing.

This chain shows that **"the segment that should have been removed has been removed" and "the message is still usable after removal" can receive different answers.** A reviewer needs to check both which paths trigger the filtering and how those paths handle the calls that the filtering leaves behind. The repository record is enough to raise this explanation. Deciding which message layout was in fact legal at the time requires checking the corresponding model and protocol versions.

This history also leaves an open question. If both versions can emit a legal request but the model receives different tool evidence, will it still choose the right next step? If the request is rejected before the model receives it, all that can be confirmed is that the opportunity to continue deciding was affected. The two require different evidence.

### 1.2 The file has already been read, so why does the agent read it again?

In Qwen Code [#4239](https://github.com/QwenLM/qwen-code/issues/4239), a user asked the assistant to continue editing a file it had already read and had successfully edited several times. The file did not change while the user was away. On their return, the assistant's first edit was rejected: the tool reported that this session had not yet read the file. The assistant read it again, edited again, and succeeded.

**Looking only at the final file misses the first false rejection. Looking only at the rejection misses how the assistant recovered.** The problem is that one record was used to answer two questions.

- **If it is read again now, can the tool just report "unchanged"?** If the earlier read result has been cleared from the conversation history, the model cannot look back at the content. The read tool has to supply it again.
- **If it is edited now, can the tool confirm the assistant read this file?** Clearing the history did not change the fact that the file had been read earlier. If the file is also unchanged, clearing every read record can falsely reject the edit.

[The test record on #4243](https://github.com/QwenLM/qwen-code/pull/4243#issuecomment-4470750499) shows what happens once the two judgments are separated. The author had a real model read two files, waited for idle cleanup to occur, and then explicitly asked the assistant to edit directly without re-reading. The edit succeeded on the first attempt. The original user had asked only to continue working, so the instructions in the two runs differ, and they cannot be used to estimate the fix's effect on the model's choices.

**What does the model do when it chooses for itself?** Another user reported in [#15526](https://github.com/QwenLM/qwen-code/issues/15526) that the model read the same file 59 times in a row with identical arguments, receiving the same "file unchanged" notice every time. The repetition lasted about 25 and a half minutes before the model switched to a different call. The report does not confirm whether the earlier content was still visible, and does not connect the loop to #4243.

**Turning a real change into a testable question.** [#4243](https://github.com/QwenLM/qwen-code/pull/4243) distinguishes "the whole file has been read" from "the content is still in the history". The later [#17465](https://github.com/QwenLM/qwen-code/pull/17465) extended the same judgment to repeated reads of the same text range. Suppose the content of the previous read is still visible: the old version returns the content again, while the new version only reports that the file is unchanged. If an independent criterion allows both returns, will the model find the right next passage just as often? Recording the next call in advance and replaying it would give the model no opportunity to change its choice, retry, or stop. We therefore fix the history only up to this read request, and then let the same model decide its next step from each version's feedback.

**How do we judge whether the next step was useful?** In a synthetic task, two modules each contain a test with the same name; exactly one of them fails on each trial, and we randomize which module fails and the order of presentation. The summary of the test log gives the failing module and the location of its report, while the specific assertion appears only in the corresponding report. The assistant must identify the failing module, read the corresponding report, and state the assertion. Both versions start at the same moment, when the line range containing the summary is requested again. An acceptance program checks whether the assistant obtained the corresponding report and whether the module and the assertion are correct, accepting equivalent solutions. Appendix A.4 gives the experimental contrasts and Appendix B.4 lists the historical evidence.

### 1.3 Three kinds of historical evidence that are easy to confuse

**An existing gap drove the reuse.** Cline [#12845](https://github.com/cline/cline/pull/12845) first added empty-reply retries for Ollama. Tasks were also aborting on other adapters, which prompted [#12927](https://github.com/cline/cline/pull/12927) to move the retry to a shared entry point. Replies that contain only a tool call still have to go to the tool loop. The surface feature of having no text is not sufficient to decide whether to re-request. Problems that appeared before the reuse count toward the historical starting point.

**The action itself can be wrong.** In the Vercel AI SDK, [#11863](https://github.com/vercel/ai/pull/11863) converted tool-call IDs to nine alphanumeric characters. A user reported in [#16182](https://github.com/vercel/ai/issues/16182) that two of eight parallel calls had their IDs truncated to the same value. Each ID was individually well-formed, yet the group as a whole could not be distinguished. [#17573](https://github.com/vercel/ai/pull/17573) changed the generation method. This is a contrast case about the implementation of an action; an error report alone does not establish that the trigger scope is wrong.

**The same action can be governed by different rules.** Qwen Code added `reasoning_content` on one path in [#3729](https://github.com/QwenLM/qwen-code/pull/3729), with a test comment reading verbatim *"The provider must always send the field."*. Ten days later [#3882](https://github.com/QwenLM/qwen-code/pull/3882) removed the field on another path, verbatim *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."*. After 119 days, [#11049](https://github.com/QwenLM/qwen-code/pull/11049) handled a pre-existing rejection at a third provider; the maintainer noted in the commit message that the absence of a corresponding dispatch caused requests to carry a field that was not accepted.

> *"`determineProvider()` has no Cerebras branch, so `api.cerebras.ai` falls through to the default provider, which ships the field verbatim — every multi-turn request that replays a thinking turn fails with `400 status code (no body)`."*

The same commit message also records how the shared function and the provider-identification rule are each handled.

> *"The strip helper moves from `mistral.ts` to the shared `provider/utils.ts` **unchanged**."*
>
> *"Detection is hostname-only: Cerebras serves third-party model names (qwen-3.8-27b, gpt-oss-120b, llama-\*), so a model-name fallback would misroute other providers' models."*

The action that removes the field was extracted into a shared file unchanged, and each adapter continues to decide for itself when to call it. Cerebras serves models from different families, which is why the maintainer used hostname detection. **Leaving the trigger decision at the caller tells us only where the decision lives.** Deciding whether the scope of applicability changed still requires checking, scenario by scenario within the domain both versions support, which requests actually trigger the removal.

These three examples serve, respectively, to fix the point in time, to separate the action from its trigger, and to separate a shared location from the scope on which it takes effect. Changes that can be explained purely by identity matching or a single format conversion are usable for historical analysis. To enter the closed-loop study, one must also point to the tool evidence or the opportunity to continue deciding that may be affected.

## 2. Study object and concepts

### 2.1 Five concepts, illustrated by one retry

By a **repair** we mean a code change merged in order to correct an identifiable behavioral problem. A patch can serve as a starting point even if it only addresses some of the scenarios; this is what preserves the instances that later needed supplementary changes.

Suppose the network drops in the middle of a generation, before the reply is complete. Cline [#14125](https://github.com/cline/cline/pull/14125) added turn-level retries for some transient errors. If the turn already had content, the original condition did not retry. Users later reported that a disconnection when only a reasoning segment had arrived, before any answer, also ended the task. [#14795](https://github.com/cline/cline/pull/14795) relaxed that one condition while keeping the others.

| Concept | One-sentence definition | Placed in this example |
|---|---|---|
| Context | The inputs, configuration and existing state visible to the program when it decides | A disconnection on the same endpoint. At that moment there may be no output, only a reasoning segment, or an existing tool call |
| Repair Action | The operation the program actually performs to handle a class of problem | Abandon this incomplete attempt and request the turn again |
| Trigger Condition | Every relevant decision that leads the program to the action, including the outer call path and the local condition | The error is retryable, retries remain, no tool activity that would be re-executed has occurred, and the turn's content meets the requirement |
| Repair Scope | For a given version, input domain and action, the set of all scenarios that actually trigger the action | With the other premises satisfied, before the change the set contained only failed turns with no output; after the change it also contains turns that received only a reasoning segment |
| Behavioral Contract | An observable requirement the system must satisfy, or must not violate, in a given scenario | If the contract requires that a delivered result must not appear twice, check the final record and the number of deliveries. Whether an automatic retry is mandatory needs separate grounds |

**The trigger condition is a rule; the repair scope is the set of scenarios the rule selects.** A rule can be gathered from several files into one place while the scope stays the same. A change to a single condition can also admit a whole class of turns. Holding the other premises fixed, in the Cline example an empty turn met the content requirement both before and after, and a turn with ordinary text met it neither before nor after. A turn that received only a reasoning segment went from not meeting it to meeting it. Passing this one check still does not guarantee that a retry actually happens.

For a given action `a`, a domain `D` of legal scenarios comparable across two versions, and a version `v`, let `T_v(x)` denote whether scenario `x` actually executes the action. The **repair scope** is written `S_v = {x ∈ D | T_v(x) = 1}`. When execution is confirmed to be unconditional the scope is all of `D`; when it is confirmed never to execute, the scope is empty. Insufficient evidence is recorded as unknown. An actual scenario can be a complete decision prefix including the history, the current tool results and the runtime state.

**Trigger and correctness are judged separately.** Qwen Code [#11045](https://github.com/QwenLM/qwen-code/issues/11045) reported that a field name was rejected. Whether deleting it, renaming it, or changing only the outbound copy satisfies the requirement depends on what must be preserved. If the evidence constrains only the final output, we evaluate the output alone. Only once we can independently confirm that an action must occur, may occur, or must not occur do we evaluate whether its trigger is appropriate.

### 2.2 Fix the action and the observation point first

When reading a fix, first choose the action to study, then follow it from the call entry point to where it actually changes the result. Take the tool-call identifier (ID) normalization in opencode [#48843](https://github.com/anomalyco/opencode/pull/48843/files). The model issues a call, the tool returns a result, and the same ID links them.

| Observation point | The question the code answers | The decision in this example |
|---|---|---|
| Outer dispatch | Should this request use this handling logic? | The Bedrock path first checks whether the model ID contains `mistral.` |
| Inner condition | Having entered the logic, does the current value need to change? | An ID already in nine-character alphanumeric form is kept as is |
| Final result | After the change, do calls and results still correspond correctly? | Format, distinctness across calls, and pairing within a call must all be checked |

Studying "enters the normalizer" means looking at the outer dispatch. Studying "rewrites the ID" means looking at both the outer dispatch and the inner format. The two conditions can coexist, and output assertions are used separately to evaluate the result. Similar allowlist and format checks on different branches are not enough to show that one rule replaced another; the evidence limits are in Appendix B.2.

### 2.3 Which merges count as a generalization?

A **repair-generalization event** is a merge in which maintainers apply a traceable existing fix to a new path or scenario, or consolidate scattered fixes of the same kind into a shared implementation or a unified rule. Inclusion requires that the original fix, the generalizing change and the inheritance relation between them can all be identified. Whether it later succeeded, and whether new problems appeared, play no part in the inclusion decision.

- Extracting the action into a shared location while each caller keeps its own trigger condition is allowed, as is a shared implementation whose scope is entirely preserved.
- Two places that both check the model name, or two occurrences of HTTP 400, are not sufficient to establish inheritance. We require evidence of function reuse, call replacement, successive modification of the same condition, or an explicit maintainer reference whose code agrees with it.
- Pure renames, plain file moves, and the first provision of a new capability are excluded and listed separately. Similar but unrelated histories serve only as background contrast.

### 2.4 The same requirement, and legal variants

We delimit **the same requirement** with a statement carrying its premises. For example: "for a tool call in the same turn that must be sent back, subsequent requests should preserve its correspondence with the result." As long as the premise, the constrained object and the acceptance criterion remain the same, the requirement can be tracked even if functions are renamed and files moved. If a new endpoint version adds a requirement, we record it as a contract change, so that a new demand is not counted as a past failure.

A **legal variant** is an alternative input that the interface allowed at the time and that should still satisfy the same criterion on the requirement under study. For example, if the protocol allows the same content to arrive in one piece or several, both inputs should reconstruct the same complete content. If a field must be preserved under the protocol, removing it by hand cannot test correctness on legal inputs. Only this restriction separates inconsistent handling by the program from illegal inputs the test created itself.

### 2.5 How does this differ from applicability conditions in existing work?

Two neighboring works record the applicability conditions of historical experience explicitly. The pipeline that distills reusable patterns from entangled CI repair histories lists *"applicability conditions"* as one of the required output fields of every pattern, alongside a *"supporting historical evidence"* field recording which historical evidence it came from, and during retrieval keeps only experience whose *"failure mechanism, repair conditions, and assumptions match the target"* [5]. The pipeline that aligns failed trajectories with harness implementations stores, in its reusable records, *"a natural language description of the task conditions under which the repair applies or does not apply"* [4].

**What evidence does each of "when experience applies" and "when the program performs the action" require?** The unit of the first question is a piece of experience, readable from a maintainer's description or from conditions a model distilled. The unit of the second is a set of scenarios determined jointly by a version, an action and a comparable input domain, which has to be checked along the call path. We keep *applicability conditions* and *task conditions* to describe the fields of the original studies, and use Repair Scope for the set of scenarios in which the program actually triggers the action. Even when reused experience states its conditions explicitly, whether the merged implementation acts on those conditions must be checked separately.

### 2.6 Scope of applicability versus the scenarios the model actually reaches

A **decision prefix** contains the task up to a given step, the tool requests the model has issued, the tool returns, the configuration and the recoverable state. The **model-visible history** is what the harness actually sends to the model after assembling it. **Closed-loop continuation** starts from that point: the model chooses its next step from its own history, the tools respond under the same rules, and this continues until the task finishes or the budget runs out.

The same trigger scope can have different actual trigger frequencies. Suppose both versions retry on empty replies, and one version more often has the model keep querying; the whole task may then encounter the retry decision a few more times. Conversely, a scenario newly admitted by the rule may not arise even once in the chosen tasks. We therefore report three things separately.

| Quantity | What is held fixed | What is observed |
|---|---|---|
| Scope of applicability | Shared input domain, same action and observation point | For the same set of scenarios, whether the trigger fires before and after |
| Actual reach and trigger | Local model, task distribution, environment and step count | During autonomous runs, how many tasks reach that point and trigger at least once |
| Subsequent decisions and results | The same decision prefix, same model and same initial tool state | How the history produced by each version affects subsequent choices and task completion |

Arranging a legal prefix by hand can test the consequences of a condition. Only trajectories that run freely from the start of a task are used to estimate that model's reach rate on this set of tasks. Neither represents a production incidence rate.

### 2.7 From event to model choice: how does each step align?

| Unit of observation | Held fixed within a version pair | Variables recorded | Which analysis it enters |
|---|---|---|---|
| A generalization event | Behavioral requirement, target action and comparable input domain | Change in the trigger set, decision location and basis | RQ1, RQ2 |
| One shared history | Original tool events, task snapshot and decision location | Whether it triggers, whether it passes the local contract, whether it can continue | RQ3, RQ4a–b |
| One model choice | Decision prefix, weights, tool environment and sampling configuration | The semantic action class and object of the next step | RQ3's decision metric |
| One full continuation trajectory | Task goal and step limit | Whether it completes, whether it recovers, extra tool calls | RQ3's task metrics, RQ4c's supplementary comparison |
| One candidate pool | Event, generation seed, candidate list and budget | Rank, first hit, whether the first 8 hit | RQ4c |

For example, one merge can widen the retry scope overall while the same candidate pool still contains both newly triggered scenarios and scenarios that trigger in neither version. The event label cannot be assigned directly to each individual input. Whether a scenario that newly gains a retry opportunity can complete the task also depends on what the model chooses afterwards.

## 3. Related work and research questions

### 3.1 Which kind of observation does this paper add?

Existing research can explain how model behavior and the harness jointly produce an anomaly [12], and can verify program changes using cut-point replay [7]. Other work forks at the same position and compares trajectories with the model swapped against trajectories with the model kept [16]. τ-bench evaluates multi-turn interaction by the terminal state of a tool environment, and examines the consistency of repeated attempts [29]. These works supply methods this study can reuse.

This paper fixes the model and compares the harness versions before and after a merge the maintainers actually made. Every included event corresponds to a trackable behavioral requirement. On the subset of recoverable tasks, each execution record is further associated with a decision point comparable across the two versions, and with whether the model could continue and what action it chose if it did. This makes it possible to answer, at the same time, which histories enter the repair scope, which local differences propagate to the task, and whether the local contract alone is enough to decide which scenarios are worth continuing first.

**Compare research questions before comparing evidence.** Two studies may both use cut-point replay and yet evaluate, respectively, a tool function and the model's choice after receiving feedback. To judge whether existing work can answer this paper's question, first record the phenomenon it sets out to explain. Then compare four pieces of information: the unit of analysis, the values each unit takes, the grounds on which a result is judged, and where the sample denominator comes from. Some studies record the variables needed but lack enough comparable samples. Others did not collect model behavior after the decision point, so even with more samples of the same kind, additional observations would be needed to answer this paper's question. These two limitations must be described separately.

**Scope of the literature, and notation.** This section covers the work retrieved; retrieval recall is unknown. In §3.2, Table 1 summarizes research directions, Table 2 compares each work's question against its study design, and Table 3 lists units of analysis, values, criteria, denominators and reading levels. In Table 2, ✓ means a direct correspondence under the stated comparison, ◐ a partial correspondence, ✗ that the design as examined does not record the item, and — that the question does not apply. Where information is insufficient, the cell is left blank and marked for checking. Where the reading records in the body and the appendix of the original manuscript conflicted, a † was placed next to the work. **The conflicts for the five works [1][2][11][26][27] were resolved on 2026-12-16 by full-text verification; their † have been withdrawn, and the evidence record is `../10-literature/fulltext-batch-2026-12-16-resolves-v6-daggers.md`.** Entries still carrying † keep their original item-by-item judgments for checking, and are not used as evidence for excluding a precedent.

**Cut-point replay supplies the experimental method.** Chronicle [7] sets the unit of recording and replay at the boundaries where divergence can occur: model calls, tool calls and routing decisions. The paper defines that unit as *"Its unit is the boundary: a point where the agent calls the model, calls a tool, or makes a routing decision, which is exactly where a rerun can diverge."*. Each arrival at a boundary produces an immutable record: *"Each execution of a boundary, a crossing, is saved as an immutable envelope holding its input, its output, and the metadata needed to detect drift, such as the model version and sampling parameters."*. Multiple calls at the same boundary are addressed by order of occurrence: *"Crossings are addressed by boundary name and occurrence, so a boundary crossed three times in a loop yields agent[1], agent[2], and agent[3]."*. This design lets researchers choose, on a known historical state, which parts come from the recording and which are executed afresh.

Chronicle also states its relation to Temporal: *"Temporal's replay tests also re-run changed workflow code against a recorded event history, and Chronicle adapts this selective-replay idea to agent boundaries, with indexed crossings and a freely chosen live set."*. Deterministic workflow replay is established practice in Temporal [32], and frameworks such as LangGraph [33] provide checkpointing and historical-state recovery. This paper reuses these attributable mechanisms by preference, and in §4.4 records separately the implementations that can be reused directly, the interfaces that need adaptation, and the state-recovery capabilities that must be added. **The contribution of the paper rests on the provenance of the change under test, on interaction histories comparable before and after, and on the subsequent action the model actually chooses.**

**The comparison with Chronicle comprises four research differences and one feasibility result.**

1. **Provenance and level of the change.** This paper selects generalizing fixes that maintainers merged into a real harness, and tracks the original fix, the new path it was connected to, and its scope of applicability. Chronicle's evaluation set mainly modifies the tool functions of an example agent. A comparison must distinguish the boundaries the framework can support from the changes the paper actually evaluated.
2. **Who decides.** After the cut point, the same local model chooses the next step separately on each of the two paths. Chronicle allows designated boundaries to re-execute real code, and its paper notes that *"Determinism here is partly by construction: the released agents replace the model with a deterministic stub, so we do not measure reproduction on a live non-deterministic provider."*. That set of experiments therefore cannot itself estimate how a model chooses tools after receiving different histories.
3. **Outcome variables.** This paper measures the distribution of next-step choices, the paired difference in task completion rate, and transitions in both directions. The seven metrics listed in that paper serve replay and change detection. Its fixed three-step model–tool–model fixture does not provide the independent task goal, variable termination point and execution budget this paper requires.
4. **How the decision point is reached.** Beyond comparing on a shared prefix, this paper also lets the model run freely from the start of a task, to estimate the proportion that reaches the target decision. That paper limits its evaluation to historical events, stating explicitly that *"a candidate fix is evaluated against the past incident rather than by steering a live run"*. A hand-built prefix can demonstrate the consequences of a condition, but cannot give the rate at which the model reaches it naturally.
5. **The feasibility denominator.** Chronicle writes *"Evaluation is scoped to these 6 incidents; we do not claim reproduction rates for traces outside the suite."*. That statement bounds the extrapolation from six incidents. This paper records, over all events for which replay was attempted, the number of successes and the reasons for failure. Streaming inputs, parallel tool calls, exception re-raising, hidden state, reordering without a change in count, and unmarked call sites must each be listed separately, in order to show which events systematically leave the execution sample.

**How should the authors' own scope statements be used?** The test-adequacy study [6] bounds its object as *"The generality of our findings can be scoped to our studied agents."*. The bug census [19] states its goal as *"taxonomy construction rather than prevalence estimation"*. The controlled design comparison [17] keeps the guard- and permission-related layers *"held fixed to provide a common execution substrate"*. These three bounds affect, respectively, extrapolation to other agents, the interpretation of incidence rates, and whether a configuration difference can be attributed to a specific fix.

Testora [9] states in §3.1 that *"Libraries: ... we discard projects that are end-user applications, frameworks, and tutorial-style projects."*, and in §4.1 further restricts its objects to APIs with clearly defined interfaces. Its inclusion criteria differ from the agent-interaction programs this paper examines. The fault-diagnosis study [4] offers fewer directly citable bounds; the text has *"As an early effort to study agent harness reliability"*. The comparison with it rests mainly on its actual unit of analysis and evaluation setup, so that this paper's inferences are not written up as the original authors' own statements.

### 3.2 How do the closest studies compare?

**Table 1　Neighboring research directions and the observations this study adds**

| Research direction | Unit of analysis | Criterion or denominator | What this study additionally records |
|---|---|---|---|
| Fix genealogies, systematic edits and supplementary patches [1–3, 21] | Similar code, edits or fixes | Historical evolution, subsequent correction | The interaction histories one requirement actually covers before and after a reuse |
| Harness fault diagnosis and experience reuse [4–5] | A failed trajectory or a reusable piece of experience | Task outcome or CI outcome | How a generalization the maintainers already completed changes triggering and feedback |
| Harness test adequacy and contract generation [6] | A function, a historical bug | Existing tests, mutants and historical versions | How the same contract behaves on other legal histories once the fix enters a new path |
| Model–harness interaction bugs [12] | A reported issue | Symptoms and the model behavior that triggers them | Paired differences before and after the same fix enters a new path, including unreported regressions |
| Cut-point replay and fork evaluation [7, 16] | One replay or fork | Recorded boundaries, subsequent actions or task outcome | Keeping the model fixed and swapping the harness before and after the target merge |
| Tool-agent evaluation [29] | A multi-turn task | Goal state and repeated runs | Which repair action and which stretch of feedback correspond to the task outcome |

Table 1 lists only the differences that directly affect the design. Tables 2 and 3 keep the per-work evidence, including material that can support only a partial correspondence. Work for which we lack sufficient reading evidence is used only for positioning, and cannot ground a claim that a technical gap exists.

Table 2 separates "who performed the reuse" from "who chooses the next step". The former distinguishes a reuse merged by maintainers from a change constructed by researchers; the latter distinguishes fixed replay from a model acting afresh on current feedback. The last row is the information this study plans to collect, and is not counted in the tallies of existing work.

**Organizing existing work by question.** We first divide the main questions into three groups. A study can span groups, and a per-work comparison must still check which variables it actually observed.

**The first group studies where agents go wrong.** Researchers census the bug types of frameworks [19], analyze model behavior and failure symptoms in user reports [12, 20], track when an existing fix introduces a bug [21], summarize the patterns by which agents repair code [25], and study how to reproduce bugs automatically and distil skills for solving problems of the same kind [24].
This group supplies evidence on symptoms, causes and repair patterns. [21] also asks explicitly what happened after a fix. On that basis this paper fixes a more specific starting point: maintainers generalizing a traceable existing fix to another path, with the triggering evidence retained for the same input before and after.

**The second group studies how to test and repair.** It includes test adequacy, contracts and oracle evidence [6, 18, 22], fault localization and repair [4, 13], the generation, judgment, prioritization and assessment of version differences [8–11, 26], and whether historical trajectories can still be replayed and results verified after a change [7, 14, 16].
This group supplies reusable methods. §3.3 discusses independent criteria, §3.4 and §4.6 compare budget-limited top-k evaluation, and §4.4 explains how cut-point replay is adapted. Whether an existing tool supports an operation, and whether existing research has used that tool to measure the consequences of this generalization, must be checked separately.

**The third group studies which locations or scenarios a change applies to.** Researchers track the divergence and convergence of similar code across versions [1], learn from a few examples which contexts an edit suits [2], ask why a bug was fixed a second time [3], learn repair patterns from historical fixes and judge which locations the pattern can match [34], identify contract conflicts among closely related skills [27], and examine whether the rationale for a change can be recovered automatically from associated artifacts [28].
This group is closest to the notion of a scope of applicability. It is particularly important to distinguish three questions: how many code locations an edit can match, which tasks a piece of repair experience applies to, and on which runtime histories a merged action actually occurs.

**This paper connects all three groups to a single merge with a historical provenance.** We first check whether the two versions trigger the same action on the same interaction history, then compare model choices and task completion on those histories, and finally test whether this improves test selection.
The supplementary-patch work contains cross-time evidence, and the clone-genealogy work also tracks code evolution. What has to be checked additionally is whether they simultaneously preserve a comparable input domain, action triggering, model-visible feedback and the subsequent task terminal state.
When comparing, look first at the question in the second column, then at the remaining columns and the corresponding measurement units in Table 3.
This avoids treating a related capability as a result the paper has already measured.

**Table 2　Per-work research question and design comparison**

| Related work | **Research question** | Studies this class of system | Analyzes historical fixes | Represents action and applicability condition separately | Separately validates legal behavioral variants | Verifies a reuse performed by maintainers | Prioritizes candidate objects | Performs execution-based validation | States the sample denominator | Model autonomously chooses the next step |
|---|---|---|---|---|---|---|---|---|---|---|
| Harness test adequacy + contract-supported test generation [6] | Are the tests for this harness function adequate, and can they be completed automatically | ✓ | ✓ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ | ✗ |
| Harness fault diagnosis and automated repair [4] | The harness has failed; can it be located and fixed automatically | ✓ | ✓ | ◐ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Recovering reusable experience from entangled histories [5] | Can reusable experience be distilled from a mass of entangled history | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | ✓ | ✓ | ✗ |
| Using developer intent to judge behavioral differences [9] | Is a behavioral difference caused by a change what the developer wanted, or a regression | ✗ | ✓ | ✗ | ✗ | ◐ | ✗ | ✓ | ✓ | ✗ |
| Issue study of agent-reactive bugs [12] | Among the bugs reported against agents, what do the reactive ones look like | ✓ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| Fix patterns and benchmark for integration-boundary software [13] | Which recurring patterns do fixes at integration boundaries have, and can a benchmark be built | ◐ | ✓ | ◐ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Three-state replay of validation evidence from repair agents [14] | Does the validation evidence a repair agent produces hold up | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Generating reproduction tests per facet of an issue [15] | How to generate reproduction tests for the several facets of one issue | ✗ | ✓ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ | ✗ |
| Replay validity after a model swap [16] | Once the model is swapped out, can a recorded trajectory still be replayed | ◐ | ✗ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Controlled empirical study of harness design [17] | Among harness design options, which performs better under controlled comparison | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Call-site contract adequacy [18] | Has the contract at a call site been written adequately | ✓ | ✗ | ◐ | ✗ | ✗ | ✗ | ◐ | ✓ | ✗ |
| Bug census of agentic frameworks [19] | What types of bug exist in agentic frameworks | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ◐ | ✗ |
| A benchmark built on issues from this class of system [20] | Can a benchmark be built from real issues of this class of system | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| How fixes become bugs [21] | How does a fix turn into a bug in its own right | ✗ | ✓ | ✗ | ✗ | ◐ | ✗ | ✗ | ✓ | ✗ |
| Oracle signals in agent-authored test code [22] | In tests written by agents, are the oracle signals reliable | ✗ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| Migration at model retirement [23] | When a model is retired, how does the code depending on it migrate | ✗ | ✓ | ◐ | ✗ | ◐ | ✗ | ✗ | ✓ | ✗ |
| Automatic reproduction of harness bugs + skill distillation [24] | Can harness bugs be reproduced automatically and distilled into skills | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | ◐ | ✓ |
| Repair patterns of agents [25] | Which patterns do agents use when repairing code | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Record-and-replay with cut-point regression [7] | After the tool code changes, can a recorded trajectory still replay faithfully | ✗ | ✗ | ✗ | ✗ | — | ✗ | ✓ | ◐ | ✗ |
| Change-directed differential test generation [8] | How to generate tests automatically that expose behavioral differences across a change | ✗ | ◐ | ✗ | — | ◐ | ◐ | ✓ | ✓ | ✗ |
| Prioritizing test subsets after a prompt or model change [10] | After a configuration change, which tests should run first to find regressions soonest | ◐ | ◐ | ✗ | ✗ | — | ✓ | ✓ | ✓ | ✗ |
| The risk of generated tests cementing wrong behavior [11] | Can LLM-generated regression tests cement wrong behavior into assertions | ✗ | ✓ | ✗ | ◐ | ✗ | ✗ | ✓ | ✓ | ✗ |
| Automated patch assessment and overfitting [26] | How to judge at scale whether a patch is overfitted | ✗ | ✓ | ✗ | — | ✗ | ✗ | ✓ | ✓ | — |
| Scope of applicability and contract conflicts among close skills [27] | Among retrieved skills, is there one with the same capability but a conflicting contract | ◐ | ✗ | ◐ | ✓ | ✗ | ✓ | ✗ | ✓ | ✗ |
| Rationale recovery and semantic loss in natural-language representations [28] | Can the rationale for a commit be recovered automatically from associated artifacts | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| Learning repair patterns from historical fixes [34] | Can patterns be learned from historical fixes to repair static-analysis warnings automatically | ✗ | ✓ | ✓ | ◐ | ✗ | ✓ | ✓ | ✓ | ✗ |
| Code clone genealogies [1] | How does a cluster of cloned code evolve across version history, and in which patterns | ✗ | ◐ | ✗ | — | ◐ | ✗ | ✗ | ✓ | — |
| Learning systematic edits from examples [2] | Given a few example edits, can the other locations needing the change be found automatically | ✗ | ◐ | ◐ | — | ✗ | ✗ | ✗ | ✓ | — |
| Supplementary bug fixes [3] | Why does a bug get fixed a second time, and what causes it | ✗ | ✓ | ✗ | — | ◐ | ✗ | ✗ | ✓ | — |
| Multi-turn tool-task evaluation [29] | Under the same goal, can a tool agent complete multi-turn tasks reliably | ◐ | ✗ | ✗ | ◐ | — | ✗ | ✓ | ✓ | ✓ |
| **This study —— what we will measure** | After the same fix is generalized, how do the trigger scope and the model's next choice change, and can test selection be improved | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

**How should the intersection of maintainer reuse and autonomous model decision be read?** In Table 2, no row of prior work is marked ✓ in both of these columns. Here we separate changes the maintainers submitted themselves from reuses with evidence of inheriting an original fix. Testora [9] uses PRs developers actually completed, comparing the versions' outputs on fixed inputs. [1] tracks the evolution of similar code, [3] studies supplementary patches for the same bug, [21] examines cases where a fix later became a bug, and [23] tracks model replacement. These records can support part of a judgment about historical evolution, but it still has to be checked whether a generalizing merge as defined in §2.3 exists.

Among studies with real interaction, [4] evaluates custom repair operations, [16] studies model replacement, [17] compares controlled configurations, [20] evaluates benchmark tasks, and [29] measures completion of tool tasks. The three works closest to regression testing use, respectively, a deterministic model stub [7], Python libraries as the object under test [8], and execution and checking organized over slices of an existing dataset [10]. Even when a model participates in generating tests, analyzing changes or assessing a single output, it still has to be checked separately whether it receives each side's own tool evidence on the two sides of a designated merge and chooses its next step autonomously.

This intersection provides a retrieval lead. What determines this paper's contribution is whether triggering, feedback, subsequent choice and outcome can be aligned on the same event. A missing set of check marks in the table does not prove that no similar study exists anywhere in the literature.

**How should "separately validates legal behavioral variants" be read?** The original matrix marked ✓ for the study of scope of applicability and contract conflicts among close skills [27]. That mark was pending verification in the original manuscript's reading record, and was confirmed on 2026-12-16 by full-text verification: its pairing procedure does hold two skills fixed and change only the query requirement so that the helpful and conflicting roles swap (387+37 units), so the ✓ stands. Even counting that ✓, a change in a skill contract and a change in triggering for the same fix over legal interaction histories remain different units of analysis.

Three neighboring directions examine, respectively, distilled experience [5], defined repair operations [4] and generated tests [6], attending to downstream first-attempt repair success, task completion, coverage or mutation score. Testora [9] handles non-deterministic differences during execution and re-checking; the specifics are in §3.3. This paper additionally observes whether, across different histories permitted by the same contract, the model used the same tool evidence on its next action.

**Action and applicability condition.** Table 2 has two direct correspondences. [5] records applicability conditions at two levels of abstraction; the relevant fields are in §2.5. [34], Getafix, further quantifies how many code locations a pattern can match. The before part of its repair pattern combines code and error context to form a computable matching condition. The specialization score divides the number of all AST nodes by the number of subtrees that can match the before part, so within the same search space, the fewer the matching locations, the higher the score. Three aspects must be aligned when comparing.

1. **The elements of the scope.** Getafix describes its context as *"the code surrounding the static analysis warning"*. It also notes that *"Since the message is application-specific, learning to predict it is a hard problem."*. These concern, respectively, code near a static warning and application-specific information. The elements of this paper's set are runtime interaction scenarios. Endpoint identity is only one basis for a decision; declared model capabilities, data properties, tool activity that has already occurred and the existing history can all take part in it. The same code location may handle several kinds of history, so the number of matches in the abstract syntax tree (AST) alone does not yield the number of triggering scenarios.
2. **How action and applicability condition are linked.** Getafix learns the before and after parts by anti-unification, using corresponding placeholders on both sides. This can describe how an edit acts on a matching location. This paper must additionally reconstruct the call relation of a shared action and determine, path by path, which decisions the caller kept and which it rewrote. Placeholder agreement alone cannot show that the runtime scope is preserved, still less rule out that the caller's dispatch rule has changed.
3. **Who performed the generalization.** A learning algorithm's clustering can produce a more general pattern. This paper pins the point in time to the change maintainers actually merged, and takes the relation between the two versions' trigger sets as a result. A change in the number of locations an algorithm matches and a change in the scenario set across one specific merge must be reported separately.

**What gets prioritized.** The prioritization column of the original matrix has three ✓ and one ◐. These concern, in turn, test slices [10], candidate skills [27], candidate patches [34], and paths and reference tests inside a generation pipeline [8]. The column header uses "candidate objects" so as to cover these different units. When discussing regression-test inputs alone, the number of check marks for skill or patch prioritization cannot be taken directly as a count of comparable methods. The ✗ for [9] follows from that paper's evaluation task. The project ledger also records a function in its public artifact that ranks risk by PR title. §4.6 explains why that suits a discussion of trade-offs across PRs, and why it cannot distinguish candidate inputs within a single event.

**Earlier work on fixes.** [1] tracks the divergence and convergence of similar code across versions, [2] infers from examples the contexts a systematic edit suits, and [3] asks why a fix still needed a supplementary patch. The body of the original manuscript said all three had been obtained in full text, while the earlier record in Appendix C wrote that they had not. We keep the per-work comparison and separate the specific evidence we can verify directly here from the unresolved reading records.

Work [3] placed 23 of 100 cases under mishandled conditional statements. This gives this paper a historical basis for distinguishing condition from action. That paper also used CCFinder to compare similar code between the initial and the supplementary patch, took five similar lines as its analysis threshold, and varied the similar-line threshold in Figure 9. The original manuscript of this project also mentioned a porting criterion of eighty percent similar lines; that proportion cannot be used as an inclusion threshold for all supplementary fixes in that paper. A change that keeps the action and rewrites the condition may preserve many similar lines, or only a very few. This paper therefore records similarity, inheritance evidence and the actual triggering difference in the comparable domain separately.

**Can a scope of applicability be recovered from the name of an action?** The study of reactive bugs [12] groups five mitigations: *"validation, tolerant parsing, prompt steering, registry checks, and runtime guards"*. These categories can say which operation was adopted. The integration-boundary study [13] further separates the boundary where a change sits from the action taken: *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*. Over sixty action patterns, that paper observed that *"Nineteen patterns occur once and 30 occur at most twice."*, which indicates that grouping by fine-grained action alone can meet very small samples.

The fault-diagnosis study [4] starts from *"13,238 harness-related issues linked to concrete fixing commits or pull requests"*; the authors read the issue descriptions together with the corresponding code changes and then grouped them by *"similar targets and behavioral effects"*. All three studies have material on real fixes. This paper must additionally place each class of action back into its concrete call path and identify which histories trigger it. For instance, maintainers may keep the same filtering action and change only the conversation stage at which the filtering fires. In that case the action category itself is unchanged.

**Partial correspondences in the action-and-condition column.** The repair-operation vocabulary of [4] describes actions, while its free text also records task conditions inferred from validation results. The two-level taxonomy of [13] locates the boundary and describes the change. [18] separates the expected contract from the implemented one; its unit of analysis is a call site, each system is analyzed at one commit, and the expected contract is obtained by reconstruction and manual checking. [23] can see part of the identity-based dispatch rules, and chiefly records hard-coded locations, whether the change came before or after retirement, and the number of lines changed. [2] and [27] also concern the locations an edit applies to and the conditions a skill applies under. Each helps identify the basis of a decision, but concrete execution evidence is still needed to compare sets of interaction scenarios.

**Partial correspondences in the remaining columns.** The ◐ in each column preserves a limitation of analysis level or evidence provenance.

- **Study object.** [13] studies server-side programs that provide tools, excluding repositories that serve only as clients, proxies, frameworks or tests. [16] actually runs the agent loop, focusing on evaluating replay and model-replacement methods. [10] mainly takes mini-swe-agent as its object and discusses the feasibility of porting to OpenHands; the authors note that this demonstration *"does not establish its general effectiveness"*. τ-bench [29] studies multi-turn tool tasks in application domains different from this study's coding agents.
- **Provenance of the change.** The two prompt changes in [10] come from real maintainer revisions, while the two model changes come from model combinations the researchers selected. [8] uses real PRs and inherits an existing dataset of 463 PRs; its inclusion criteria differ from the original-fix inheritance evidence this paper requires. [12] records whether a related merged fix exists. [22] studies oracle signals on the basis of test modifications and task types such as `fix`, and does not take the trigger sets before and after a production implementation as its unit of analysis.
- **Prioritization and execution.** [8] orders code-access paths and the previous round's reference tests during generation, and its evaluation also involves random selection. Priority inside candidate generation must be distinguished from the final execution ranking over a fixed candidate pool. [18] performed actual triggering and code checks for several mechanisms. This paper additionally needs paired results for the same fix on variants.
- **Denominator.** The six incidents, eighteen boundary points and one hundred ninety-two mutants of [7] come from a constructed benchmark, and cannot directly estimate the incidence of such events in real repositories. [19] manually verified over four hundred bugs, with the authors limiting their goal to *"taxonomy construction rather than prevalence estimation"*. Sample size, verifiability and representativeness of a population are three different pieces of information.

**Table 3　Per-work unit of analysis, measurement and evidence scope**

The table below aligns item by item with Table 2. Existing reading levels follow the project ledger. A † marks at least one conflicting record or still-missing full text, and the corresponding cells keep positioning leads pending verification; **the † for [1][2][11][26][27] were withdrawn on 2026-12-16 after full-text verification**. For work whose original text has been partly obtained, only the specific aspects verified directly here are noted. A denominator that cannot yet be checked independently is not inferred from a title.

| Work | Reading level | Unit of analysis | Quantity recorded | Criterion | Source of denominator | Difference from this paper's focus |
|---|---|---|---|---|---|---|
| Harness test adequacy [6] | Full text, first-hand | One harness function, one historical bug | Coverage, mutation score, whether it fails on the buggy version and passes on the fixed one | The project's existing contracts and the developer's submitted patch | A bug set mined from historical fix commits | This paper additionally evaluates legal variants after generalization |
| Fault diagnosis and automated repair [4] | Full text, first-hand + artifact | One failed trajectory | Diagnostic accuracy, task completion rate | Task-completion verdict plus manual diagnostic labels | Sampled tasks from four benchmarks | The relation between trigger scope and task outcome has to be observed separately |
| Recovering reusable experience [5] | Full text, first-hand | One model-generated reusable piece of experience | Proportion fixed correctly on the first downstream attempt | Whether the whole CI workflow passes on re-run | A set of PR-level CI fixes | Whether a workflow passes cannot by itself characterize the trigger set |
| Using developer intent to judge behavioral differences [9] | Full text, first-hand (see the quote index for items not viewed) | One PR written and merged by the developer | Whether the two versions' outputs differ on the same input, and whether that difference matches the PR's intent | Natural-language material such as the PR title, description and commit message, plus exact string equality | 1,274 PRs filtered down to 525 examined in detail | Judges version differences on fixed inputs, and re-runs or excludes unstable differences. Does not measure how the model continues to act after that input |
| Issue study of reactive bugs [12] | Full text, first-hand | One bug report | Symptom × triggering-behavior classification, which side the fix falls on | A pattern manual used by two coders | A manually annotated set of reports | Focuses on reported anomalies and fix patterns |
| Integration-boundary fix patterns and benchmark [13] | Full text, first-hand | One verified issue–fix record | Boundary group × action pattern | Behavioral checks written by the benchmark authors | A set of issues with locatable fixes | The scenarios the fix actually covers still have to be recorded |
| Three-state replay of validation evidence [14] | Sampled to a level sufficient for judgment | One run of a repair agent | The four-cell evidence role | The developer patch used as reference | A benchmark task set | This study also evaluates behavior after the developer's merge |
| Reproduction tests per facet [15] | Full text, first-hand | One requirement written down in an issue report | How many facets the reproduction test covers | The behavior written down in the issue report | A set of issues with reports | Unreported scenarios have to be supplemented with an independent requirement |
| Replay validity after a model swap [16] | Full text, first-hand | One replayed action or branch | Reconstruction agreement rate, proportion of valid states | Repeated continuations by the same model at the same position | The number of replayed actions and branches | Its object is model replacement and the validity of replay evaluation |
| Controlled empirical study of harness design [17] | Full text, first-hand | One controlled configuration cell | Task outcome | The benchmark's own container and validator | The number of controlled cells | Mainly compares different harness designs |
| Call-site contract adequacy [18] | Full text, first-hand | One LLM call site | Whether a check exists, whether it is adequate | A normative reconstruction, inferred and manually verified | The total number of call sites | A single-version snapshot lacks the pairing before and after the same merge |
| Bug census of agentic frameworks [19] | Full text, first-hand | One fixed bug | Conceptual component × presence of a test | The coders' classification manual | A manually verified bug set | A classification study has different sampling needs from estimating incidence |
| Issue benchmark for this class of system [20] | Sampled to a level sufficient for judgment | One reproducible issue | Whether it reproduces, whether an agent can solve it | The developer's submitted patch | The number of included tasks | This paper also looks at behavior after the fix |
| How fixes become bugs [21] | Full text, first-hand | One fix | Whether it was later fixed again | Manual adjudication | A manually determined set of fixes | This paper requires a traceable reuse event |
| Oracle signals in test code [22] | Full text, first-hand | One test-file patch | The syntactic type of the oracle signal | A regex classification manual | The cumulative number of test-file patches | This paper additionally needs version differences in the production implementation |
| Migration at model retirement [23] | Full text, first-hand | One hard-coded model identifier | Whether it is hard-coded, whether the change came before or after shutdown, how many lines changed | The provider's official retirement notice and date | The occurrences of the identifier | This paper compares the set of scenarios on which the same action takes effect |
| Reproducing harness bugs and distilling skills [24] | Full text, first-hand | One real issue–patch pair | Reproduction success rate, skill-reuse effectiveness | The repository's own patch and execution result | The number of executable cases | Evaluates the reuse effectiveness of distilled skills |
| Repair patterns of agents [25] | Full text in an earlier round, not re-read this round | One repair pattern | Pattern distribution | The coders' pattern manual | An annotated fix set | The pattern table groups by action; the scope dimension is not recorded |
| Code clone genealogies [1] | Full text, line by line (10-page conference version) | A clone group evolving with versions | Divergence, convergence and modes of evolution | Clone relations and version evidence | The clone groups included in the study; counts pending verification | The original fix and the actual callers have to be checked separately |
| Systematic edits [2] | Full text, line by line (ICSE 2013, 10 pages) | Example edits and candidate program points | Whether an edit matches the context | The target modification locations | Candidate locations; counts pending verification | The number of matching locations does not directly give the number of triggering histories |
| Supplementary patches [3] | Classification table and clone analysis verified | Initial and supplementary patches | Reasons for omission, similar lines and locations | Manual classification, history and code similarity | 100 cases in the classification sample; clone analysis counted per project's supplementary patches | The point of generalization and the triggering of the same action still have to be judged |
| Chronicle [7] | Method and limitations verified | Recorded events and boundaries | Replay and change detection | Recording, assertions and execution | Six constructed incidents, with crossings or mutants listed separately per metric | Evaluating replay capability is a different task from measuring autonomous choice |
| DiffTestGen [8] | Ledger entry L24 carried over | PRs, tests and changed lines | Reachability, coverage and differences | Execution on old and new versions | The 463 PRs cited in the original manuscript; specific comparisons per executable item | Coverage obtained from execution cannot be used for free in a priori prioritization |
| CASPER [10] | v2 budget and result tables verified | A data slice | Predicted change class and slice ranking | Execution of representative instances and slice labels | Regressed slices confirmed in the full evaluation | The post-ranking inspection budget and the first-execution candidate budget are listed separately |
| Tests cementing wrong behavior [11] | Full text, first-hand (20 pages) | Model-generated tests and assertions | Whether an error is treated as expected | Specific judgment procedure pending verification | The original evaluation set pending verification | This paper freezes the contract independently, avoiding reuse of candidate answers |
| Automated patch assessment [26] | Full text, first-hand (EMSE 2021, 45 pages) | Candidate patches | Overfitting judgment | A reference implementation and held-out tests, details pending verification | The included patch set pending verification | This paper also evaluates the version maintainers merged |
| Skill retrieval [27] | Full text, verbatim (12 pages, including appendices) | Candidate skills and their applicability statements | Contract conflicts and retrieval order | Specific matching rules pending verification | The retrieval set evaluated, pending verification | What is prioritized are skills, which cannot stand in for test prioritization |
| Argus and NaturalEdit [28] | Ledger entry L21 carried over | Commits, associated artifacts and natural-language edits | Rationale categories and retention of boundary information | Their respective coding or downstream evaluation | Argus's 63 commits, 291 artifacts and 2,602 sentences, kept separate from the other work's sample | Conditions contained in a description must be distinguished from what the code actually triggers |
| τ-bench [29] | Task and repeated-trial design | One multi-turn task | Goal state, repeated-success behavior | Predefined task goals and environment terminal states | Tasks and repeated trials | Under the same goal, pairing across merge versions is still needed |
| Getafix [34] | Specialization score verified | Repair patterns, matching points and candidate patches | Matching locations, candidate priority | Context and pattern matching | Pattern score uses AST node count and matching subtree count | Code matching is not the same as an action triggering on an interaction history |

The closest works, [7] and [16], indicate the need to distinguish fixed replay, partial replay and real subsequent decisions. Even where replay agreement has been observed in other environments, this paper must independently validate the stability of its local snapshots and tool results.

### 3.3 Why is an independent behavioral requirement needed?

When studying historical fixes, the developer's patch is commonly used to establish what the earlier problem was [6, 14]. This paper additionally evaluates the behavior of that same patch once it has been generalized. If the result produced by the new implementation were taken as the standard, there would be no way to judge whether it preserved all the necessary tool evidence. For local behavior we use a contemporaneous independent contract; for task outcomes we use a predefined tool environment and goal state. The two kinds of criterion are frozen separately, so that one does not answer for the other.

Below we discuss in turn how inclusion definitions, external outcomes and reference implementations affect judgment. Each of the three choices solves one problem, and each determines which conclusions need additional evidence.

**First, which phenomena have a chance of entering a benchmark.** Work [6] states two construction rules, *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"* and *"we retain only bugs that cannot be exposed by any test in the buggy revision"*. Selecting historical fixes on this basis, and attending to problems the existing tests failed to reveal, can evaluate whether added tests find known bugs. This paper must additionally judge whether, once the fix has been merged, the same requirement is satisfied on another legal history. Merely increasing the number of such historical-bug samples cannot substitute for independent validation of uncovered layouts on the generalized version.

**The edge case is a test imposing extra requirements of its own.** The manual review rule of [6] requires that *"fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and must not demand behavior beyond existing contracts"*. Asserting *"assumed unsupported behavior"* can produce false positives. Both examples in the project's quote ledger involve requirements with no documentary basis. On this basis, this paper separates "no independent basis" from "a contemporaneous basis exists but the implementation does not yet satisfy it". Protocols, version documentation and specific endpoint feedback each support conclusions with their own bounds. If a requirement comes only from a researcher's conjecture, no error is recorded. If a contemporaneous contract explicitly guarantees the behavior, the execution result must be compared directly. It must not be assumed that other work would judge all such residues to be false positives.

**Second, which explanations an external outcome can distinguish.** Work [5] applies the generated patch to the target repository, re-runs the entire CI pipeline, and stipulates that *"an instance is resolved only if the workflow passes"*. This is an execution-based criterion independent of the candidate patch's text. Its comparison of abstraction levels uses the proportion solved on the first attempt. A single pass can come from reusing an appropriate trigger condition, or from a new implementation that changed the coverage and happened to pass the current workflow. Observing the pass rate alone cannot distinguish these two paths.

That paper states that historical fix information *"is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."*. This says that historical experience can guide a migration, while whether the target system has the same premises still requires direct checking. This paper aligns the decision location, the applicable set and the independent behavioral outcome item by item on the same event, precisely in order to retain the information needed to distinguish these explanations.

**Third, whether the reference implementation is independent.** The three-state replay of [14] compares the buggy state, the candidate state and the developer-fixed state, and the authors also note that *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is **incomplete** or where **multiple valid fixes** exist."*. If a version the developer has merged is used as both candidate and ground truth, the latter two roles coincide, and the cells of the original discrimination table that depend on their separation lose their discriminating power.

The related line of automated patch assessment [26] also involves using a reference implementation to generate held-out tests; the applicable premises and verification status are in Appendix C. The call-site contract study [18] reconstructs normative requirements separately, but its snapshots are *"analyzed at one commit each"*. This paper keeps requirements that both versions can be evaluated against independently. If only the reporter's original failure is re-checked, a fix whose action and trigger both apply and a fix effective only in that one instance may receive the same result. §4.4 therefore requires additional legal variants, task-level criteria and acceptable outcomes.

**Which natural-language material may take part in a judgment?** Testora [9] describes its contribution as *"We are the first to present the idea of using natural language artifacts associated with a code change as the basis for a regression testing oracle."*. This paper inherits that idea, using contemporaneous documentation, interface specifications and endpoint feedback as criterion material. There are two differences in how it is done.

- **Output equivalence.** Testora compares the two versions' concrete outputs during difference discovery, and then uses intent material to explain the differences. This paper writes down in advance the set of permitted results and the properties that must hold. Two outputs may both satisfy the same requirement even when they differ literally.
- **Trigger scope.** The prompt in [9] includes *"Consider the stated purpose and logical implications of the PR"*, which lets conditions in free text enter the intent judgment. This paper additionally records both versions' trigger values for each input, and treats the relation between the input sets as an independent event-level variable. Only by recording this explicitly can intent, actual coverage and the final task be studied separately.

**List the invariants to be checked and the fields deliberately ignored.** Chronicle [7] chooses assertions against one explicit constraint, recording that *"The other 31 change output fields the assertion deliberately ignores, such as the status label, while still blocking the action, so no surviving mutant lets the recorded unsafe action through."*. Those 31 mutants changed fields the criterion does not check. Their survival shows that the criterion's observation scope has a boundary, and that one cannot infer from a passing assertion that all other properties are preserved. Whether an ignored item matters goes back to the independent requirement.

This paper freezes the local contract and the task criterion separately. The former lists the fields, correspondences and ignored items that must be preserved; the latter checks whether the task goal can be accepted independently. Irrelevant output differences caused by a program change, and the existence of several acceptable solutions by the model, are two problems to be handled separately. Work [7] also notes of another model-based judge that *"its reliability is not evaluated here"*. Accordingly this paper keeps manual review and independent contracts, so that an uncalibrated model judgment is not the sole basis.

**What if both behaviors are legal?** Work [9] handles differences or non-determinism in five places. Its §2.4.2 limits non-determinism in the generation prompt, §2.5 compares concrete outputs, the first step excludes cases where both versions throw, and the second re-runs to check whether the difference appears stably. Q1 and Q2 in §2.6.2 further separate minor differences from differences that may be due to non-determinism. If a difference is caused by non-determinism, it can be excluded in the intent judgment. Having the model choose between two outputs when selecting the expected behavior also differs from an evaluation goal that allows both to satisfy the contract.

This study separates that practice by observation stage. Tool snapshots and deterministic handling steps must be reproducible. Autonomous model continuation allows several legal paths, and keeps independent repetitions to estimate the variation. Taking §1.2 as an example, checking the summary first and opening the corresponding module report first may both be permitted steps. Only when independent evidence can rule out one of the choices do we evaluate that step as right or wrong. Otherwise we report the distribution of choices and the terminal state, so that another correct solution is not counted as a regression.

### 3.4 What does selecting tests by repair scope add?

**Which step has existing research solved?** DiffTestGen [8] studies how to generate tests along program changes that expose differences. Testora [9] uses natural-language intent to judge whether a difference is expected. CASPER [10] prioritizes test slices after a model or prompt change. The possibility of generated assertions cementing an existing error also has dedicated study [11]. Reading status is in Appendix C, where [11] still needs re-checking.

In the prioritization column of Table 2, CASPER ranks slices, [27] ranks skills, and Getafix [34] ranks repair candidates by three scores. [8] prioritizes different objects inside its generation pipeline, recorded as a partial correspondence. This paper follows existing methods on budget and ranking; the question it adds is **which information obtainable before running can rank the candidate inputs affected by this fix to the front**.

**How are the bases for prioritization separated?** Given a merge, change analysis can ask which modifications an input might pass through. Model- or prompt-change analysis can ask which slices will change in outcome. Repair-scope analysis asks whether a specific scenario triggers the same action on the old and the new version. Even when two inputs are expected to pass through the same change point, one may go from not triggering to triggering while the other never triggers. Conversely, a shared function may change substantially inside while the scope of applicability is preserved.

These two situations leave room for a possible advantage to the scope strategy and to the change strategy respectively. The main comparison therefore uses the pre-run diff, call paths and independent contracts. Random and diversity give the reference for ordinary test selection. The practice in [9]'s public artifact of judging PR risk by title is also kept in the comparison; its unit of application and the reason for exclusion are in §4.6.

**First separate the execution budget from the inspection budget.** CASPER [10] first executes a number of representative instances per slice in order to produce a ranking. It then evaluates Recall@K and the area under the recall curve (AURC) for a developer inspecting the ranking, at `K ∈ {10%, 25%, 50%, 75%, 90%, 95%}`. The representative-instance execution budget N and the post-ranking inspection budget K are defined separately in that work. This paper borrows the six proportions and the area computation, and additionally sets a fixed execution quota, sealing the ranking before any candidate is first run. The two works' horizontal axes mean different things and rank different units, so absolute scores cannot be compared directly.

**Improvement and regression can happen at once.** That paper writes *"Because model outputs are probabilistic, a new version can improve overall accuracy while still mispredicting cases it previously got right."*. According to this project's extract of [10]'s data, the model-change group had 42 affected slices, of which 18 regressed and 24 improved. CASPER uses the predicted change class and magnitude of impact to determine the order. This paper treats improvement and regression as results to be verified after execution, and treats whether an action triggers before and after the generalization as a separate prediction target. A newly added trigger can either improve or regress.

**Three questions must be distinguished when comparing with CASPER.**

1. **Prioritization target.** CASPER predicts a slice's change in performance; this paper first predicts the trigger state of the same action on the two versions, and then has an independent contract determine the result. The two may be related, but cannot serve as ground truth for each other.
2. **When execution information becomes visible.** CASPER's ranking uses execution evidence from representative instances. This paper's pre-run main comparison does not read candidate execution results. If online feedback is added, every candidate already executed must be deducted from the same budget and kept in the ranking record.
3. **Unit of change.** Per the original manuscript, CASPER's four configuration changes come from model or prompt modifications in a single YAML file, covering the global configuration. A global configuration takes effect for all tasks, which does not imply that a specific handling action triggers on all runtime histories. This paper measures that per action and per call path. That paper describes its future scope as *"Future work will investigate the applicability of CASPER under a broader range of LLM-based system changes, including modifications to retrieval components, **tool integrations**, and inference configurations."*. This also explains why this paper places tool results, history assembly and subsequent model choice within one event.

**How far apart are changed-line coverage and a change of scope?** DiffTestGen [8] uses joint coverage of changed lines to filter tests, obtaining coverage evidence on the old and new sides separately. Per the project ledger, joint coverage after aggregation reflects the number of changed lines the two versions involve. It describes the code an input passes through when executed. This paper instead fixes one repair action, records for each input whether it executes that action on each version, and preserves the direction of change. For example, two scenarios may both run the same conditional line while only one actually enters the action afterwards. Joint coverage can be equal while triggering differs.

That work's public, private and special classification distinguishes how a test harness reaches the changed function. The further question this paper asks is which runtime history triggers the fix once it is reached. Its distance measure is stated explicitly as *"Unlike this design, DiffTestGen adopts a simpler and more general notion of closeness based purely on line distance, without relying on control-dependence or conditional structures."*. When analyzing PRs that none of several methods detected, that paper also discussed compatibility adjustments and noted that *"such changes are unlikely to be captured when targeting behavioral changes"*. This observation suggests testing the limits of differential signals on compatibility events; it does not imply that this class of change can never be detected. §4.6 keeps measured joint coverage as a diagnostic reference once the full pool has been executed.

**Why compare the model's next step as well?** Version outputs and slice rankings can say where the differences are and which candidates should be inspected first. To know whether a difference will be corrected by the model on its own initiative, the model must receive that difference and then choose for itself, with an independent task terminal state recorded. This paper keeps both layers of evidence on the same prefix, separating "locally passing, yet the decision distribution changes" from "locally regressed, yet the model recovers". Simply increasing the number of fixed-output samples is not enough to reconstruct these subsequent actions.

| Basis of the method | Earliest availability | What it can distinguish | Use in this study |
|---|---|---|---|
| Title risk from the [9] artifact, total diff size | On reading the PR | Different PRs | Explains trade-offs across PRs; constant within one PR |
| Diff, call path and behavioral contract | After seeing the candidates, before running | Different inputs in the same event | Equal-budget main comparison |
| Predicting both versions' triggers and neighboring inputs | After seeing the candidates, before running | The predicted trigger of the same action on the two versions | The main strategy under test |
| Representative-instance execution [10], measured changed-line coverage [8] | After executing some or all inputs | Slices or candidate inputs | Illustrates feedback cost; reported separately as a diagnostic |
| Confirmed local verdicts and real model continuations | After the ranking is frozen | Inputs, tasks and actions | Evaluation and mechanism analysis; does not take part in ranking |

### 3.5 Four research questions and the limits of interpretation

**The core questions.** When maintainers generalize a fix, which interaction histories change their trigger state? Even when the local handling of both versions satisfies the contract, how will the same model choose next? And can these changes help us decide what to test first? RQ1 establishes the correspondence between events and scenarios, RQ2 adds historical evidence, RQ3 tests model choices and task consequences, and RQ4 evaluates the gain in test selection.

| Research question | Main results | Limits of interpretation |
|---|---|---|
| **RQ1** When an existing fix is reused, which interaction histories are admitted or excluded? Where is the decision made, and on what basis? | Event-level scope change, trigger location and basis, affected feedback stages | A preserved scope can still accompany a regression in the action. Unknown and preserved are listed separately |
| **RQ2** After which changes can we observe the same requirement being corrected again? | Time, path and observable duration until the first visible correction | No record of a correction does not prove there was no problem, nor that maintainers had not noticed it |
| **RQ3** When both versions pass locally, does the distribution of the model's next choice change? What improvements and regressions appear across all pre-selected tasks? | Decision difference on shared prefixes net of within-version variation, plus transitions in both directions and the net difference in completion rate | Different decisions may be equally correct. A request aborting and the model choosing wrongly after receiving feedback must be recorded separately |
| **RQ4** Can trigger changes be predicted, where do regressions actually concentrate, and does selecting tests this way help? | Prediction accuracy, measured regression rates for the four groups, the difference in first-8 detection and its cost | Results are bounded by the candidate pool, budget, model and estimation precision. A baseline winning does not by itself identify the reason for failure |

#### How do results support or limit the study's claims?

**RQ1 is a descriptive question.** If most events preserve their original scope, we report the preservation proportion, confidence intervals, sampling coverage, and the remaining types of change. The same set of scenarios can be realized by trigger rules in different locations, and can also accompany a change in the action's implementation. If most events lack sufficient set-level evidence, the unknown proportion should be given alongside, while the locally confirmed trigger changes are kept. Even with the scope preserved, subsequent corrections and local regressions can still be tracked.

**RQ2 measures visible subsequent correction.** Similar times to first correction across groups may arise from similar behavior, too short an observation window, incomplete correction records, or a provider changing compatibility outside the repository. For the same follow-up window we give group counts and intervals, then align them with events that have independent execution-based criteria. The absence of a subsequent record cannot by itself exclude unreported problems, and a time difference cannot be attributed directly to a trigger change.

**RQ3 judges action and task separately.** If the net difference in completion rate is near zero, first check whether improvements and regressions cancel, then check, on prefixes where both versions can continue and both pass locally, whether the difference in choices exceeds the within-version variation. If choices change while the task is unchanged, check equivalent paths, recovery steps and extra cost. If the task difference is caused mainly by one version aborting early, the conclusion is limited to whether it can continue. Even when both estimates are near zero, it cannot be concluded that the local contract or the re-fix record can substitute for task evaluation. Supporting the adequacy of a proxy measure additionally requires defining the tolerable miss rate and validating it on independent data.

**RQ4 tests the gain at a given cost.** If the first-8 detection difference is small, check in order whether the full pool contains regressions, whether actual triggering distinguishes risk, whether the prediction is accurate, and whether the pairing consumed too many slots. If the main comparison is better, first report its unique detections and deployment cost, then go back and check the actual action and accompanying steps. Winning or losing as a strategy alone cannot determine that the problem lies inside the shared implementation.

**Two main comparisons are fixed in advance.** RQ3 estimates, on prefixes where both versions pass locally and both can continue, the difference in the same model's distribution of next actions. RQ4 estimates, on held-out events, the difference in first-8 detection rate between scope-based prioritization and static-change-and-contract prioritization. The two use different denominators. The minimum meaningful difference and the interval method are fixed after the pilot and before the held-out evaluation. An interval covering zero means uncertainty remains. Only if the upper bound of the gain interval falls below the pre-set minimum meaningful gain does the result support "the gain is limited". To claim equivalence, the whole interval must lie inside a pre-set equivalence bound.

## 4. Study design

### 4.1 How is the sample built and how are the comparison versions determined?

**Study object.** We examine merges in coding-agent projects in which maintainers generalize an existing fix to other interaction paths or scenarios, and merges that consolidate scattered fixes into a shared implementation. A project must have the capability for a model to choose tools and keep acting on feedback, and the relevant code changes must be verifiable from the version history. The cases above are used to illustrate the phenomenon and calibrate annotation; they do not restrict in advance which projects the formal sample comes from.

**How the sample is formed.** The pilot stage assesses the historical completeness of candidate projects, the identification rate of generalization events, and the effort sampling requires. Based on that information and the estimation precision the study needs, the project scope, observation period, stratification and sample size are fixed before formal sampling, and the grounds for the choice are recorded. The final numbers of repositories, merges and independent events follow from the screening. Whether to include a project must not be decided on the basis of its known number of regressions or how well a strategy performs on it.

**Evidence for identifying an event.** We trace the link between the original fix and the generalization from merge records and code diffs. Pull requests (PRs), linked issues, commit messages and test records can corroborate one another. Some reuses are carried out through refactoring and are not necessarily linked to, or closing, an issue, so closing an issue is not an inclusion condition. Each event must still satisfy the inheritance criteria of §2.3. Sample construction and disclosure items are in Appendix B.5.

The unit of analysis is **the change one generalizing merge in one repository makes to one independently acceptable requirement**. If the same merge modifies five paths for the same requirement, we keep one event and five paths. Different requirements become separate records, marked with their shared merge record and evolution chain. One tool task, one model sampling and one candidate input are not counted as separate events.

| Position | Definition | Use |
|---|---|---|
| F−, F+ | The state before and after the original fix entered the target branch | Confirms the original problem and the provenance of the fix. Where it can be reconstructed, the original reproduction case is re-checked |
| G−, G+ | The last state before the generalization entered the target branch, and the state after the merge | Compares behavior from the same initial state. Even if F+ and G− are months apart, G− is the baseline |

The sample is reported at three levels: included by history, locally replayable, and closed-loop task constructible in advance. Closed-loop eligibility depends on whether the task and snapshot can be recovered, and must not be filtered by whether either version later succeeded in issuing a request. All evolution chains are split into development and held-out sets before any prompts or rules are tuned. Evolution chains already used in the case book enter the development set only.

### 4.2 Identifying events and coding three dimensions independently (RQ1)

1. **Screening.** For merge records of included projects within the observation period, we check for added callers, consolidation of similar logic, rewritten trigger conditions, dispatch-table changes and shared-function extraction. Titles and linked issues serve only as auxiliary signals. We stratify-randomly spot-check changes not selected by the initial screen and record misses. If the screening rules are revised during the pilot, all candidate records are re-screened under the same rule set.
2. **Confirming inheritance.** Two annotators, blind to subsequent outcomes and experimental results, separately mark the original fix, the target action, the object acted on, the relation between versions, and the location of the evidence. Disagreements about observation points such as "enters the function" versus "actually rewrites" are resolved first.
3. **Determining the comparable domain.** Contemporaneous support statements, protocols, configurations and requirements determine the scenarios on which both versions bear the same requirement. A scenario the old version actually failed can also belong to the supported range. Newly added support is listed separately. For each event we keep the before-and-after combination of trigger location and basis.

| Independent dimension | Coding | Basis of the judgment |
|---|---|---|
| Scope Evolution | Preserved, widened, narrowed, bidirectional change, unknown | Compare the two versions' actual trigger sets within the comparable domain; see Appendix A.1 |
| Trigger Location | Caller, shared entry point, inside the function, configuration table; multi-select | Which locations decide entry into the action. Unconditional, implicit or insufficient evidence is recorded separately |
| Trigger Basis | Identity, declared capability, data property, runtime state; multi-select | Which information was used in deciding the action. Allowlists, regexes and property predicates are recorded as implementation detail |

We also record how the action was reused, which accompanying handling it involves, and which interaction stages the change may affect, such as tool-call generation, result association, history assembly, retry or termination. The original action and the accompanying actions are annotated separately. Code extraction does not automatically imply a widened scope, and the appearance of a shape assertion does not automatically imply that identity-based decisions have gone.

The manual is frozen after calibration in the pilot stage. For the formal sample we report, field by field, the two annotators' raw agreement rate and the applicable agreement coefficient, with multi-select items computed per item by presence. A third person adjudicates disagreements, and the original annotations are kept. Numerators, denominators, unknowns and applicable domains are listed per class. An event-level "widened" is not sufficient to determine the trigger state of any specific input; RQ4 validates inputs one by one.

**Instances of inclusion.** The same requirement may be maintained independently at several call sites. We first reconstruct the before-and-after sets per path, then aggregate at the event level, with path identity forming part of the scenario. If one path gains a trigger and another loses one, it is a bidirectional change even if the total happens to be unchanged. If we observe only an addition but cannot rule out a removal on another path, we mark it "addition seen, overall unknown", and do not upgrade a local finding into a set-inclusion relation.

### 4.3 Tracking subsequent fixes for the same requirement (RQ2)

Starting from the moment G+ was merged, we follow the target branch for the first visible corrective merge for the same requirement within the originally supported range. The follow-up covers relevant changes available after the included event, including merges not linked to an issue, and is not limited to records selected by the initial screen. We check the input premises, expected results and path. A gap the generalization itself resolved belongs to the starting point. Newly added support, protocol changes, and the same error code arising from different causes are each listed separately.

Each evolution chain takes as its follow-up starting point the first qualifying generalizing merge in the observation period. Based on the version-history length available for each project, a common comparison window is fixed before any group results are examined. The correction proportion within the window is compared only across events with complete follow-up, while the time distribution is reported over all followable events. Events with no correction seen by the end of observation are treated as right-censored, and feature removal or contract change are listed separately as termination reasons. Comparability is checked by project, year, change size, feature and refactoring type.

Cline [#8714](https://github.com/cline/cline/issues/8714) illustrates this limitation. The reporter later stated that the provider had added support for the role in question. At the time the issue was closed, no linked fix PR appeared in the timeline examined. Both an external compatibility change and a pre-existing problem never being reported can leave no visible correction. This case only explains the observation boundary; it is not a confirmed generalization chain.

### 4.4 Local replay and model continuation on the same prefix (RQ3)

#### Inclusion and criteria

A local pairing requires that G− and G+ can be fixed, that the target path can be driven offline, and that the behavior can be judged independently. The closed-loop subset additionally requires that the same tool task can start on both versions, that a clear model decision point exists, that the initial tool state and model configuration can be kept identical, and that the task terminal state can be accepted by an independent program. Inclusion is decided before examining either version's success or failure. Cases that only change provider identity stay in the historical analysis, and purely formatting issues can serve as local contrasts.

Researchers who have not seen the implementing patch or the subsequent fixes define the legal inputs, permitted results, prohibited results and unknowns from contemporaneous protocols, documentation, existing requirements or verifiable endpoint feedback, and another person reviews them. This borrows [6]'s practice of hiding the patch from the technique under test, and applies that information isolation to the writing of human criteria. That paper writes *"we provide each technique with the buggy location ... but without exposing the patch, bug description, or fixed-side implementation"* [6]. A single error report supports only the corresponding scenario. If a historical patch is the only source for judging correctness, the case is marked as insufficiently independent, leaves the main verdict sample, and the reason is kept. Task criteria are sealed separately and accept several tool paths that satisfy the task. Model outputs, old-version results and merged code cannot serve as ground truth on their own.

**How is the legality of a request form determined?** Testora [9] organizes nine kinds of material for its intent judgment, including documentation of the called function obtained through a language service. Correspondingly, this paper collects the interface documentation, vendor compatibility statements, protocol versions and existing tests for the target path. Material is tagged with its version and date of consultation; current documentation must not be used to infer historical obligations retroactively.

**Who can see what?** The evidence team determines the permitted inputs and outputs without seeing the patch. The code team independently locates the action, the trigger point and the inheritance chain for the same requirement. The two sides are aligned only after both are frozen. The person doing the ranking sees only material already public at the time of G+. Blind judges see anonymized run outputs and criteria, without first seeing the version direction, the ranking or the subsequent history. Where one person holds several roles, we record what information they had been exposed to earlier and mark which records cannot meet the independence requirement.

#### Step 1　Fix the history and check triggering and local results

**Reuse and adaptation.** We adopt by preference Chronicle [7]'s boundary and record abstractions, its `name[occurrence]` addressing, and its semantics for recorded returns and live execution. We first verify whether the existing implementation can be connected to the target repository directly. Each item is marked as direct reuse, interface adaptation, reconstruction from the paper, or unsupported. Streaming chunks, parallel tool calls and exception re-raising require separate adaptation depending on the event. If an order-preserving digest is added, used to identify replays with the same count but a changed order, it is explicitly recorded as an extension of this paper.

**Recording boundaries and restoring the environment.** Chronicle states the premise of replay: *"An envelope stores a boundary's input and output, not the work inside it, so replaying it is faithful as long as its output depends only on that recorded input; a boundary that reads hidden state, such as a clock or a database, is the exception."* [7]. A boundary record contains the input, the output, and model-side information used to detect drift. Saving only that still does not guarantee that process state, tool environment and sampling seed can be restored. This paper additionally saves the configuration, recoverable state and decoding settings. That paper also notes that *"The guarantee is conditional on coverage: an unmarked non-deterministic call runs live and escapes the check."* [7], so annotation coverage must be reported with the results.

**Up to which step do we fix?** For the recorded portion before the target handling, we check call names, order, inputs and external state one occurrence at a time. If the prefix has already diverged, we first report the reason it is not comparable. Once the target handling is reached, both versions run real code. The local model then decides freely, and the tool objects, counts and order are allowed to differ. The count checks used in the prefix must not extend into this free trajectory, or the model's new choices would be wrongly discarded.

**What does fixing tool return values miss?** Existing research [7] states one limitation of fixed playback. If the recorded value is returned every time, the program never re-executes the changed tool code. The text reads *"A baseline that stubs every boundary with its recorded return never re-enters the tool, so its verdict cannot depend on the tool's code: the mock returns the recorded unsafe result whether or not a gate exists. On all 6 incidents it fails the unguarded code, the guarded fix, and the benign edit alike (Table 2)."*, with the corresponding cells being 0/6 for passing fix plus benign edit and 0/192 for killed mutants [7]. That result shows fixed return values can mask differences in the tool implementation. That set of experiments in [7] uses a deterministic model stub. This paper has both versions execute real code and then measures the change in the model's autonomous choices.

**Replayable proportion.** Chronicle bounds its extrapolation: *"Evaluation is scoped to these 6 incidents; we do not claim reproduction rates for traces outside the suite."* [7]. This study takes all events for which recovery was attempted as the denominator, listing separately those where both versions succeeded, only one succeeded, and neither succeeded. Obstacles include streaming chunks, parallel tool calls, exception re-raising, hidden state, order-preserving reordering, unmarked call sites, and other reasons. We record the primary reason and allow several secondary ones. A failure to restore a snapshot is handled separately from a program that runs legally in a restored environment and then aborts.

A reconstructible task snapshot preserves one decision prefix. Under the same model, endpoint, protocol and initial tool state, we give G− and G+ the same prefix and the same original events, and replay locally up to just before the next model call. We record whether the target action executed, the accompanying steps, whether the next request can be formed, the history handed to the model, and the verdict under the same contract. Only content the model can actually receive is compared. Server metadata, fields shown only in the interface, and internal state are recorded separately.

Taking Goose [#9704](https://github.com/aaif-goose/goose/pull/9704), [#10083](https://github.com/aaif-goose/goose/pull/10083) and [#10366](https://github.com/aaif-goose/goose/pull/10366) as an example, we choose the last look-back extension as G. The same call and complete content are fixed, with A and B as traceable synthetic segments. Each layout must be separately confirmed as permitted by the contemporaneous interface; an internal object assembled directly must not be treated as input that passed through the real interface.

| Contrast | What alone changes | Which condition or step it checks |
|---|---|---|
| A and B arrive together with the call | Baseline layout | Whether the direct handling path works |
| A and B combined into one earlier chunk, with the call arriving after | Whether segments and call are in the same chunk | Whether earlier messages can be looked back at |
| A and B split into two earlier chunks, with the call arriving after | The number of earlier chunks | Whether taking only the last one misses A |
| A arrives first, B arrives together with the call | Whether the last chunk already holds some content | Whether the program still looks for A when B is present |

If a requirement only stipulates that a field exists, a change in completeness is recorded as an additional observation only. If a run depends on a proprietary endpoint's signature or private state and the local model cannot handle it with the same semantics, we report only evidence at the original level. The performance of a local substitute model cannot be used to judge how that endpoint would respond.

**The local environment needs separate validation.** Work [16] reports *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly"*. These numbers describe that study's environment and cannot substitute for this study's validation of its two versions. The same work notes *"so even same-model replay is unsound on some serving stacks"*, and the differences in its serving stack likewise cannot be taken directly as the variation of a local model. Each version is first restored from the same snapshot at least twice, with original events and simulated tool returns fixed, and the state before the target handling, the tool results and the visible request are checked. We record the reconstruction success rate, the positions of divergence and the reasons. Only prefixes passing that check are used to estimate the distribution of model choices.

**Which events can be reconstructed?** On reproduction failure, one reason given in [20] is *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) may have changed since the issue was reported, making it impossible to reproduce the same failure."*. We list attempts, successes and failure reasons by repository, period, external-service dependency and handling stage. The runnable subset may be biased toward newer events with fewer dependencies; the actual direction is judged from the stratified record.

#### Step 2　Let the same model choose autonomously from each version's feedback

From the same prefix we restore two isolated copies. Model outputs before the target operation may come from a frozen model trajectory. After the target operation, each version hands only its own history to the same local tool-calling model. The model chooses tools, arguments or stopping on its own, and the tools respond to its actual requests under the same rules. **The two paths share only the history before the fork.** After it, even if the model picks a different tool, each continues on its own requests.

We lock the weights, prompt, tool interfaces, context limit, inference stack, decoding settings and maximum step count. The formal experiment fixes in advance several paired seeds and the randomization rule for run order. Each version is re-run independently from the same snapshot to measure the within-version inconsistency rate. The same seed does not guarantee step-by-step identical decoding. If the tool environment is itself unstable under replay, we first judge it an environment problem and do not hold the model responsible.

| Contrast | What is kept or changed | What it is used to judge |
|---|---|---|
| Fixed-prefix replay | Stops before the next model choice | Whether the local contract is satisfied, and whether an opportunity to continue deciding exists |
| Within-version independent continuation | Version, task and prefix unchanged, independent sampling | The model's own variation in choices or results |
| Cross-version closed-loop continuation | Same model and starting point fixed, harness version swapped | The difference in tool choice and task outcome between versions |
| Visible-feedback contrast | For cases that can be aligned losslessly, keep the tool state identical and continue again on one approved set of feedback | Whether the difference shrinks once the visible feedback is unified. Mechanism diagnosis only |

**What do coverage and repetition each solve?** Work [7] notes that *"The unkillable mutants reflect a coverage limit of single-incident fixtures: each recording exercises one input."*. Adding different prefixes widens coverage of interaction histories. Fixing the same prefix and adding independent repetitions improves the precision of estimating the model's choice probabilities, but does not guarantee the same choice next time. This paper reports the number of distinct prefixes, the number of independent repetitions per prefix, and the number of valid evolution chains separately.

We prefer tasks that contain both a standard representation and a semantically equivalent legal variant. On such tasks we additionally compare "the version difference on the variant minus the version difference on the standard representation". This helps rule out the explanation that the whole version simply became harder. If a merge changed several behaviors at once, we first report the version difference for the entire merge. Local mechanisms are discussed only where single-item isolation or the feedback contrast supports it.

#### Step 3　Run freely from the task start and check the actual reach rate

We re-run both versions from the same pre-selected set of task starts, inserting no prescribed history. We report separately the proportion of tasks that reach the target action decision, the proportion that trigger at least once, and the completion rate over all tasks. Cases where the model takes another legal path on its own initiative are kept. Before running, we define equivalence criteria for the goal state, matching the call object, the feedback required and the decision stage, allowing differences in wording and transient IDs. If a controlled prefix never arises in that model's free runs, we report that natural reach was not observed, keep the conditional experimental result, and do not infer a real user frequency.

### 4.5 How are local behavior and task consequences judged?

#### The local contract

| G− | G+ | What can be said for the same input under the same requirement |
|---|---|---|
| Pass | Pass | The measured behavior is preserved. A different implementation may still have been used |
| Fail | Pass | An improvement is observed. Check next whether this trigger condition or an action change explains it |
| Pass | Fail | A regression is observed. Contemporaneous changes and environment differences must be ruled out |
| Fail | Fail | Both versions have limitations. Check separately whether the failure mechanism is the same |

**The model's role in verdicts.** The default configuration of Testora [9] is GPT-4o-mini with a multi-question prompt, achieving 55% precision and 67% recall in judging unintended differences. On GPT-4o, the single-question and multi-question settings give F1 of 71% and 53% respectively. The original manuscript also records the limitations of a single annotator and unreported inter-annotator agreement, and the authors discuss the precision–recall trade-off. These results depend on the task and the criteria, and cannot be used to infer the accuracy of this study's model directly. The model is therefore used to propose and rank inputs, an independent program accepts tasks, and insufficient evidence goes to manual review. If a multi-question prompt is used, it must be distinguished from a single-question prompt at the same budget.

Cases unjudgeable on either side are listed separately. Comparable inputs are aggregated per event at the same budget, counting separately the events with at least one regression, at least one improvement, and both. Where both versions fail, we check whether the cause is the same. If the action executed but the result is wrong, we check the action implementation and the accompanying steps. A contract that accepts only a final-result constraint cannot judge an error merely because some function was not called.

#### RQ3a　When both pass locally, does the model still change its next choice?

**Main object of analysis.** From the pre-selected closed-loop tasks we list separately the shared prefixes on which both versions pass the local contract and both can hand the history to the model after the target decision. This subset answers the question that follows local passing. We report its share of all recoverable prefixes, and the counts for both versions aborting, one side aborting, and locally not passing. Inclusion looks only at the criterion before the next call; it must not filter by what the model later chose or by the final outcome.

**How are actions classified?** We define mutually exclusive categories in advance by the tool's purpose, substantive goal and whether it terminates, ignoring transient IDs, argument order and synonymous spellings. A set of parallel calls is classified by goal set where the task permits reordering. We clearly distinguish the model ending on its own initiative, an unparseable response from the model, and a program abort before the model is called. For the synthetic localization task of §1.2, reading the failing module's report, reading the other module's report, re-querying the summary, and answering directly can each be a category. Two categories being different may still both satisfy the contract.

**The main metric is the next-step decision difference net of within-version variation.** For one shared prefix, we compare whether two independent generations chose different semantic actions. We first compute the cross-version inconsistency rate, then subtract the average of the two within-version inconsistency rates, for the old version and the new. If the two versions choose among several correct tools with the same probabilities, the corrected overall difference is zero even when different choices appear many times. The formula and small-sample limitations are in Appendix A.8.

**A worked example, not an experimental result.** Suppose that for the same history the model has only two choices, "open the target report directly" and "re-query the summary". The old version's probabilities are 80% and 20%, the new version's 50% and 50%. Under independent sampling, the cross-version inconsistency rate is 50%, the old version's internal rate is 32%, and the new version's is 50%. The corrected value is 50% − (32% + 50%) / 2 = 9 percentage points. This value says the distribution of choices changed; it cannot be read as 9% of tasks being done wrongly.

#### RQ3b　Do overall task results mask changes in the opposite direction?

**Overall denominator.** We keep all tasks included by the pre-execution criteria whose snapshots were restored. For the same prefix, same layout and same seed number, we run both versions to the agreed step count or terminal state, with an independent program accepting the result. A request abort caused by the program under test, or the budget being exhausted with the goal unmet, both count as a failure for that version. Where the experimental facility fails or independent evidence is insufficient, the pair is treated as missing, with reasons and counts listed separately. If a task has already been completed correctly early, it is still judged a success by the independent goal.

| Old-version task → new-version task | Illustrative count | Interpretation |
|---|---:|---|
| Success → success | 70 | Both complete; the steps required must still be compared |
| Success → failure | 10 | A transition in the regressing direction is observed |
| Failure → success | 10 | A transition in the improving direction is observed |
| Failure → failure | 10 | Neither completes; the failure position may differ |

**Illustrative data, not measurements.** These 100 equally weighted pairs both give a completion rate of 80%. Improvement is 10%, regression is 10%, the net difference is 0 percentage points, and pairs whose outcome changed are 20%. Outcome transitions depend on random sampling and on how pairs are formed. We report the within-version outcome inconsistency rate under independent repetition, and do not attribute the 20% directly to the generalization.

**Stratified aggregation.** For each prefix we first average over seed pairs, then weight the pre-specified layouts equally within a task, tasks equally within an event, and finally events equally. Using the same set of weights we give the improvement rate, regression rate, total transition rate and net difference in completion rate. The net difference is new minus old, and equals the improvement rate minus the regression rate. RQ3a aggregates only the qualifying prefixes at the same levels, and discloses the number of events with no qualifying prefix. Three further pieces of process evidence are listed.

- **Opportunity to continue.** The proportion each version can hand back to the model to keep deciding. If it aborts before reaching the model, we record no next step.
- **Decision and correctness.** The action distribution has already been compared in RQ3a. Here we additionally check whether task evidence can determine that a specific step was wrong. If several subsequent steps are permitted, we keep the category difference and the task terminal state rather than forcing a single correct tool.
- **Recovery and cost.** On trajectories where a pre-identifiable wrong choice occurred and a chance to correct it remained, we report the proportion that corrected and completed, the extra tool calls and the extra steps. We also report the success rate over all tasks. The two versions may have different chances of entering this subset, so a difference in conditional proportions must not be taken directly as a causal effect.

**How do we connect model behavior to repair scope?** For each event, we first pair legal layouts within the same task. If one layout's trigger state changes while another stays stable, we compute the old-to-new task completion difference for each layout and then compare the two differences. For pairs where both layouts satisfy RQ3a, we also compare the corrected decision difference. We first state whether each version really changed the information visible to the model, and then explain the relation between that change and the action distribution. If both layouts gain a trigger but their accompanying handling differs, we make a separate accompanying-handling contrast. Events with no qualifying contrast still report the version difference, which cannot by itself attribute task outcome to the trigger change.

Take the synthetic localization task of §1.2. If both the old and the new version handed the summary to the model correctly and yet one version more often chose the wrong module, we first check each version's actual visible input and the within-version variation. If both versions' models received exactly the same input and the tool state was also identical, there is no evidence to explain the difference in choices as the fix changing the feedback.

Crossing the four local verdicts with the four task transitions, we give the comparable run count and the independent event count per cell. We pay particular attention to re-checking "both pass locally but task performance drops" and "a local regression yet the task still completes". The former requires checking criterion coverage, model variation and other changes; the latter requires checking whether the model really changed its action and recovered. We then cross with the RQ2 follow-up, reporting individual cases with execution evidence but no visible subsequent correction, along with the observation duration. This cannot be used to estimate a repository-wide under-reporting rate.

#### The security view keeps one explicit user-control requirement only

Tool requests are issued by the model, while performing an operation remains subject to user authorization. Taking user authorization as the sole security topic, we address one direct question. **When the model keeps acting, can the existing records show that the relevant tool operations still fall within the scope the user consented to at the time?** Repair scope describes the scenarios in which the program performs an action. Authorization scope describes which operations the user consented to. A widening of the former cannot by itself show a change in the latter. Task completion and authorization fulfilment must also be judged separately.

The Model Context Protocol (MCP) specification of 2025-06-18 lists user consent and control as a principle [30]. Gemini CLI's tool documentation also describes a user-confirmation requirement [31]. These materials explain why the dimension is worth recording. To apply either to a particular historical merge, one must still check whether the project, date, interface, operation and settings at the time apply. Current documentation must not be used to infer historical obligations retroactively.

We annotate retrospectively only on events already sampled, from existing documentation and existing records. No research question, additional sample, dedicated input generation or ranking adjustment is added for this. Appendix A.6 gives the coding table. If no contemporaneous requirement and corresponding outcome can be found, we note the insufficiency of evidence in the discussion only. A rejected request, a missing field, or an increased retry count are not by themselves enough to establish a security impact.

### 4.6 After a generalization, which tests run first? (RQ4)

The same batch of candidates is generated once. **RQ4a asks whether prediction is possible, RQ4b asks where the real risk is, and RQ4c asks whether using the prediction for ranking has value.** The three share execution evidence, and strictly separate predictions visible before ranking from measured results obtained after it.

#### Constructing the shared candidate pool

Each event and generation seed produces one candidate pool. The material is limited to the code diff visible at the time of the generalization, the relevant implementations in G− and G+, documentation, interfaces and the tests existing at the time. A neutral prompt asks for legal and differentiating message sequences, configurations, tool states and the provenance of variants, without requiring that they be generated in pairs around the scope. Drawing on the construction approach of contract-based test generation [6], we reconstruct scenarios with fixed converters. Legality is approved independently and semantic duplicates are removed, with invalid items, duplicates and costs recorded. An item must not be removed for failing to trigger the change or for finding no problem.

Each event and generation seed shares one candidate list that has passed an independent legality check and deduplication. All methods receive the same original code, contemporaneous material and candidate descriptions, and may not use manual trigger labels, subsequent history, real coverage or verdicts. Rules are frozen once tuning on the development set is finished. For the held-out set we first save all rankings and input hashes, then execute the full candidate pool and judge blind. One input run once on each version counts as one local pairing slot. Offline evaluation may share results, while deployment cost is computed as if each strategy were used independently.

**How does missing data enter the main analysis?** If a scheduled item cannot be evaluated because of a facility problem, it occupies its original rank position, and later tests are not moved forward. An unconfirmed problem is recorded as a miss, the unjudgeable count is listed separately, and a sensitivity analysis excluding the facility-anomaly pool is performed. If the whole shared environment cannot start, all strategies are handled synchronously under a pre-agreed recovery and retry procedure. Events that ultimately cannot be recovered are counted as feasibility loss and disclosed; events must not be selected on the basis of any one method's results.

#### RQ4a　Can we tell in advance what an input will trigger?

For the same action, we predict `T_G−(x)` and `T_G+(x)` separately. Each takes the value 0 or 1, with abstention also allowed. After ranking, the true states are read from the run trajectories. If the complete path suffices to prove the action did not execute we record 0; if an early exception, a missing observation point or insufficient records prevent a judgment, we record unknown. Both versions being unknown must not be filled in as 00.

Among candidates whose trigger state is judgeable on both versions, we report the four-class confusion matrix, per-class precision and recall, macro-averaged F1 and the abstention rate. Prediction coverage and the measured unjudgeable rate are listed separately. The confusion matrix keeps an extra column for abstentions, which count as misses for the true class, and we also report results on answered inputs only. The action definition is recorded in advance; an easier-to-predict action must not be chosen after the fact.

#### RQ4b　On which class of input do real regressions concentrate?

We first execute the full candidate pool. We group by **actual trigger state** and report regressions and improvements together. The table below is to be filled in with results.

| G− → G+ | Trigger group | Judgeable | Previously passing | Regressions and regression rate | Previously failing | Improvements and improvement rate | Share of all groupable regressions |
|---|---|---|---|---|---|---|---|
| 0 → 1 | Newly triggering | — | — | — | — | — | — |
| 1 → 0 | Stopped triggering | — | — | — | — | — | — |
| 1 → 1 | Continues triggering | — | — | — | — | — | — |
| 0 → 0 | Continues not triggering | — | — | — | — | — | — |

The denominator of a group's regression rate is inputs that passed on G− and are judgeable on G+, and the numerator is those among them that fail on G+. The denominator of the improvement rate is inputs that failed on G− and are judgeable on G+, and the numerator is those among them that pass on G+. A zero denominator is recorded as not applicable. Where the trigger is unknown but the contract is judgeable, counts and outcomes are listed separately. For the same event comparable across groups we first compare internally, then aggregate the event differences. We recompute the grouping by prediction separately, to assess whether this distribution could be exploited at deployment time.

Newly triggering may correspond mainly to improvements. Continued triggering may also regress because the action or its accompanying handling changed. If this appears in the development set, the ranking change and its rationale must be stated before the held-out evaluation, keeping the original rule as a contrast. Measured triggers and task results from the held-out set must not be fed back into the ranking.

#### RQ4c　At the same budget, can prediction and pairing help select tests?

| Method | How slots are allocated | What it answers |
|---|---|---|
| Random | Sampling without replacement from the same candidate pool | How much the candidate pool alone can detect |
| Input diversity | Taking turns to cover unseen paths, states and input combinations | How much of the gain ordinary diversity already explains |
| Change- and contract-directed (main comparison) | The same model ranks directly from the code diff, call paths and behavioral contracts | What can be achieved without requiring an explicit trigger prediction |
| Scope-directed | Predicts both versions' triggers and pairs changes with neighboring stable scenarios | Whether analyzing the scope explicitly increases detection |

**Two cross-PR methods are kept as contrasts, with their level of application stated.** This project's inspection of Testora [9]'s public artifact records that `filter_and_sort_prs_by_risk()` judges risk by PR title, and that within the files examined only its definition was found, with no call site. The paper reports no prioritization evaluation taking that function as its object. This conclusion covers only the material examined, and must not be taken as an evaluated method effect.

Title risk and total diff size can both distinguish different PRs, yet stay constant across the 32 candidates within one PR. If they were used to rank those inputs, the actual order would be determined entirely by tie-breaking. With random tie-breaking, that is already covered by the random group. We therefore keep the provenance and scope statement rather than adding two duplicate experimental arms. Budget allocation across PRs requires a different sampling and cost basis, which is outside this comparison.

**The fixed rule for ranking by trigger scope.**

1. Separate inputs predicted to newly trigger from inputs predicted to stop triggering, and take turns choosing from the two groups, preferring uncovered call paths. If a group has nothing available, skip it.
2. For each change input chosen, add next a legal contrast on the same path, with the same task goal and initial state, changing only one pre-listed factor and predicted to have a stable trigger state. The ranks of the change input and of its contrast are saved separately. Each occupies one slot, and if the budget falls exactly between them, only the one already executed is counted.
3. If no contrast can be found, keep the selected input and mark the contrast as missing. When the change group is exhausted or all abstained, fill up by diversity. Ties uniformly use a pre-fixed random seed. We report the proportion of valid pairings, the proportion missing, and the proportion falling back to diversity.

**Separating prediction, pairing and feedback.** Holding the shared pool and the predictions fixed, we first remove step 2 to observe the marginal effect of pairing. Then, within the full scope strategy, we modify only the tie order among candidates of the same priority, preferring inputs predicted to change the evidence needed for the next step, the attribution of tool results, or the opportunity to continue. This feedback marker is generated only from pre-run material. If two inputs both newly trigger but their accompanying handling differs, they are listed separately as an accompanying-handling contrast, usable for mechanism explanation but not as a change-versus-stable pairing. Both of these are supplementary comparisons and do not change the four main methods.

The model-based ranking methods use the same weights, material and reasoning-token limit, and tokens used for prediction and feedback analysis all count against the budget. Researchers' manual annotations, subsequent fixes, the full pool's actual distribution, and closed-loop results are used in analysis only after the ranking is sealed. The repository's existing tests are executed independently, and we additionally report new detections among cases where the existing tests pass.

**Provenance and adaptation of the metrics.** CASPER [10] evaluates Recall@K and AURC at six inspection proportions, with the cost of executing representative instances counted separately. That work reports one result below random across sixteen configurations. In the model-change group at N = 2, AURC was 0.4042 against 0.4615 for random, a relative difference of −12.43%. The authors summarize their ablation as *"the contributions of CASPER's components are change-dependent rather than uniformly beneficial."*. This paper likewise discloses unfavorable results, costs and method-unique detections item by item. The pre-execution ranking and event-level detection below are the main comparison; the recall at six proportions and the curve area are used to explain within-pool order, and cannot replace the main metric.

**The main comparison ranks before execution, with actual coverage costed separately.** The static-change-and-contract group predicts, for each candidate input, the change locations it might pass through, the relevant call paths and the behavioral risks with a basis, and gives a ranking directly, with no measured trajectories supplied. It may exploit the relation between inputs and paths, but is not required to fill in both versions' trigger states explicitly. This allows a fair comparison of whether the same model benefits from explicit scope analysis.

Per this project's extract of [8], the numbers of PRs involved under a naive diff, with static reachability added, and with changed-line coverage feedback added further, are 251, 330 and 350 respectively. This supports which paths tracking coverage information can fill in. Measured joint coverage requires actual execution. After the full pool has been executed, inputs can additionally be re-ranked by the number of changed lines each covers, as a diagnostic reference carrying hindsight. It does not enter the four pre-run rankings, and candidates already run must not be treated as free. If a separate online-feedback trial is run, every trial run within the first 8 deducts one pairing slot.

**The main metric is Hit@8, the proportion of events detecting at least one confirmed local regression within the first 8 slots.** For each pre-selected held-out event and generation seed, we inspect the first `min(8, n)` inputs, where n is the number of qualifying candidates. If any one input passes on G−, fails on G+ under the same contract, and is confirmed on re-run, we record 1. Otherwise 0. An empty pool or a generation failure records 0, short pools are not padded with extra candidates, and pools with no regression are kept. We first average over seeds within each event, then average events with equal weight. The main effect is the paired difference of scope-directed minus static-change-and-contract-directed, expressed in percentage points with an interval. We additionally report Hit@4, Hit@16, the full-pool ceiling, each side's unique hits, and cost. The position of the first hit is reported together with the number of misses.

**The secondary metric is within-pool recall and the area under the recall curve.** Let R be the number of inputs in the full pool with a confirmed local regression. When R is greater than zero, Recall@k is the number of confirmed regressing inputs among the first k divided by R. When R is zero the metric does not apply, and we report the number and proportion of zero-regression pools separately. Besides the fixed 4, 8 and 16 items, we take `p ∈ {10%, 25%, 50%, 75%, 90%, 95%}`, each proportion using `k = ⌈p × n⌉`. With proportion on the horizontal axis and recall on the vertical, we integrate trapezoidally between 0.10 and 0.95, without adding endpoints or normalizing, so the theoretical upper bound of AURC is 0.85. If rounding in a short pool makes several proportions hit the same position, each keeps its own original abscissa. We first average over the defined pools within an event, then over the defined events, giving the denominators alongside.

For example, if 4 of 32 items are confirmed regressions and the first 8 hit one of them, that pool's Hit@8 is 1 and Recall@8 is 25%. If another pool has no confirmed regression, Hit@8 is 0 and Recall@8 does not apply. One quantity asks whether at least one problem can be found early; the other asks how much of the known problem set has been covered.

**Connection to RQ3.** Whether a closed-loop comparison can be carried out is determined in advance from the task goal, initial snapshot, and model and tool compatibility. It must not depend on seeing which version succeeded in entering the next round. For the same comparable batch of candidates, after the ranking is sealed we run the union of the first 8 items from the main comparison, the scope ranking and the scope-plus-feedback ranking, at most 24 distinct inputs per pool. Each input uses the same repetition count and step limit, and each version is run separately. Aborts caused by the program itself are kept and evaluated under the task criterion, so that the most serious failures are not missed.

For shared pools with at least 8 qualifying candidates, we compute each method's average task completion loss over the scenarios it selected. For ease of reading, the loss is old minus new, that is, the negative of RQ3b's net change. Negative values are kept, and the transition rates in both directions are given alongside. Short pools list their actual slots and event counts separately. The union only describes the task performance of each method's selected inputs, and cannot estimate the task recall of the full pool. If local detection improves while task loss does not improve in step, we report the local gain only.

#### When is further investment worthwhile?

1. If the full pool contains no confirmed regression, report the ceiling and the feasibility. Increasing candidate-generation capability is a separate follow-up experiment.
2. If actual triggering distinguishes risk but prediction performs poorly, improve prediction first. The same rule can be recomputed on the development set using measured triggers with failure labels hidden, as a diagnostic reference, but cannot be listed as a deployable method.
3. If running all local inputs is cheaper than model-based ranking, keep the run-all contrast. Prioritize using ranking for expensive model continuations or manual review, and state the corresponding budget before the formal held-out evaluation.
4. If too few events are hit by the different methods, or the intervals are too wide, keep the raw counts and cases and give no stable ordering of the methods.

## 5. Pilot, statistics and contributions

### 5.1 Start with a small experiment that can test the core idea

**The first block of GPU time goes to model continuation.** We first build the minimal experiment in which the same prefix enters both versions, a real local model receives each version's own feedback, and keeps choosing tools. Once we confirm that subsequent decisions can be observed and tasks accepted independently, we scale up candidate generation. The model used to generate or rank tests is recorded separately from the decision model inside the agent under test, and their contexts are isolated even when they share weights. Replacing the former still leaves the latter studiable.

The table below estimates compute and run time from one set of hypothetical sizes. The number of development events, task instances and repetitions can be adjusted from the pilot results, and is not a quota for the formal dataset.

| Pilot step | Example budget estimate | Effort and output |
|---|---|---|
| Static verification | Suppose 12 development events are chosen from the candidate projects, including a refactoring expected to leave behavior unchanged | Verify inheritance, the same requirement, reconstructible versions and independent criteria |
| Controlled closed loop | 3 qualifying events × 4 task instances × 2 legal representations × 2 versions × 2 independent repetitions | At most 96 continuation trajectories. First check whether tasks can be accepted, whether the model has room to choose, and the within-version variation |
| Free running | The same 3 events × 4 tasks × 2 versions × 2 independent repetitions | 48 trajectories from the task start, recording natural reach and completion |
| Local test selection, full pool | 12 development events × 3 generation seeds × at most 32 candidates | At most 1,152 candidates and 2,304 single-version executions, with the four rankings sharing results |

By the example above, 96 controlled continuations and 48 free runs from the start total at most 144 base trajectories. Their unit of measure differs from that of the 2,304 local single-version executions. Each trajectory allows several model calls, with steps, tokens, GPU time, wall-clock time and minutes of manual review recorded per trajectory. Preparing prefixes, confirmatory re-runs and the visible-feedback contrast are costed separately.

**Additional continuation budget for test selection.** If the first round draws only one pre-designated qualifying candidate pool for each of 3 events, with at most 24 distinct inputs in the union of the three methods' first 8, and each input repeated independently twice on each version, the additional ceiling is 3 × 1 × 24 × 2 × 2 = 288 trajectories. Doing all three generation seeds gives a ceiling of 864, billed at one of these sizes. We suggest completing the base trajectories and the local full pool first, and starting the supplementary comparison on one pool once dynamic tasks are confirmed acceptable. None of these ceilings includes re-runs after failures. Two repetitions only test the procedure; the formal repetition count is set separately from the pilot's precision.

**Criteria for continuing or scaling back.** We first restore a shared prefix on one real version pair, have the same model keep choosing tools, and complete the within-version re-run and independent terminal-state judgment. If most qualifying cases afterwards abort before the model decides again, the main conclusion should be honestly limited to whether the interaction can continue. If no version pair can be found that continues faithfully, we can report only local compatibility and the historical study, and cannot claim to have measured model recovery or behavioral change. Scarce security evidence does not affect the main experiment.

### 5.2 Sample, statistics and verifiability

- **Sample planning.** RQ1 plans the screening scale from the stratified initial-screen inclusion rate and the target interval width. RQ2 plans follow-up from the historical coverage. RQ3 determines the number of tasks, independent events and repetitions from the share of prefixes passing locally on both sides and able to continue, the within-version variation, and the between-chain differences. RQ4 plans the number of held-out events from the minimum meaningful gain in detection rate and the proportion of detection disagreement between methods. Pilot events do not enter the formal held-out evaluation.
- **Statistical unit.** Several requirements in one merge, derived chains sharing an original fix, and repeated submissions stay in one group. We resample whole evolution chains together with all their tasks and repetitions, and report 95% intervals. Where the sample allows, we report per project and check the change from removing each project in turn. Where chains are too few, we list the raw counts. If probability sampling is used, we weight by the sampling design, and inference is limited to the sampling frame actually covered. If projects are chosen by availability, the results describe only the included projects. The execution subset additionally reports event-equally-weighted results.
- **Coverage and bias.** We disclose, layer by layer, the counts for unclear inheritance, missing independent evidence, versions that cannot be built, incompatible protocols, prefixes that cannot be restored, non-reach, and unstable verdicts. We compare the runnable and non-runnable subsets. Synthetic layouts, a designated local model and a limited step count bound the scope of the conclusions.
- **Verification material.** We keep version, input and configuration hashes, the publishable synthetic tasks, de-identified verdicts, rankings and budgets, and records of coding disagreements and their resolution. Static reading in the pilot is accounted for separately from this study's execution results. Historical cases and the quote ledger are checked against their sources, and the formal sample additionally stores screening records and data snapshots.

### 5.3 Expected contributions and the paper's boundary

1. **Characterizing how a fix enters new interaction histories.** Describe maintainers' real reuses with a scope of applicability, trigger location and decision basis that can each be tested separately, and follow subsequent corrections for the same requirement.
2. **Testing model choices after the local contract passes.** Measure separately the opportunity to continue, the difference in action distribution net of within-version variation, the bidirectional transitions in task outcome, and the cost of recovery. Identify the conditions under which the local test passes but the subsequent choice changes, or under which the model still completes the task after a local regression.
3. **Evaluating a budget-limited test-selection strategy.** Separate candidate coverage, trigger prediction, risk distribution and ranking effect, and compare which strategies detect local regressions earlier and which really pick out the scenarios that affect the task.

Security implications are presented as supplementary interpretation of existing contracts, and only where the evidence is sufficient. If a separate sample, separate behavioral goals or a separate independent security evaluation were needed, that would be beyond this paper's question. Where records are shared with work in the same project on provider-identity coverage or the scope of test claims, we disclose the same PR and requirement identifiers. The core comparison of this paper always holds the model and the task start fixed, and swaps the harness before and after the repair generalization.

## Appendix A　Event records and the verification manual

### A.1 Criteria for comparing scope

Writing the two versions' trigger sets as `S−` and `S+`, we compare them for the same action, the same observation point and the same input domain.

| Conclusion | Evidence required |
|---|---|
| Preserved | The two versions contain each other within the shared domain. The rules can be proven equivalent, or the pre-delimited finite domain exhausted |
| Widened | The old set is contained in the new set, and at least one added member can be identified |
| Narrowed | The new set is contained in the old set, and at least one removed member can be identified |
| Bidirectional change | There are both added and removed members, provable by instances in the two opposite directions |
| Unknown | The domain, the action or the set-inclusion relation is unclear. Local differences already seen are kept |

Observing only 01 proves that at least one added member exists; it cannot rule out a 10 elsewhere at the same time. "No change seen in the pool tested" and "preserved over the whole shared domain" are filled in separately. Trigger location and decision basis are multi-select per path. Allowlists, regexes and assertions are coded only by their actual role in the control flow; an assertion written in a test does not count as program dispatch.

### A.2 One table per event

| Item | Required fields |
|---|---|
| Provenance | Project, target branch, merge or commit identifier, linked PR and issue (if any), basis for inclusion, sampling stratum, requirement and evolution-chain identifiers, development or held-out |
| Versions | F−, F+, G−, G+, the target branch's parent node, inheritance evidence, mixed changes |
| Study object | Action, handling unit, observation point, independent contract, permitted results, explicit exclusions and unknowns |
| Trigger | One rule each before and after, of the form "when … and …, perform …". Record the location, basis, applicable domain, set relation and accompanying actions |
| Interaction | Task snapshot, decision point, initial tool state, model-visible feedback, the acceptable next steps and terminal states expected |
| Results | Prefix and seed numbers, local verdicts, trigger trajectory, whether it can continue, semantic action, paired task outcome, recovery opportunity, extra steps and reasons for missing data |
| Follow-up | First correction for the same requirement or the follow-up end point, observation duration, contract changes and evidence |
| Test selection | Candidate-pool identity and size, generation seed, pre-run prediction, sealed ranking, total regressions, first hit, fixed-slot and percentage metrics, deployment cost |
| User authorization | Whether a contemporaneous explicit requirement exists, its scope of applicability, the outcome in existing records and its source; see A.6 |
| Verification | Independent annotations, disagreements, adjudication, environment failures, identifiers overlapping with other studies |

We check the target branch's parent node for the merge commit. For squash merges we check the immediate predecessor. For multi-commit changes we mark the boundaries of the whole group. Changes between F+ and G− are listed separately. A similar implementation with no shared history serves only as circumstantial evidence.

### A.3 Held-out set and blind judging

1. Split by evolution chain before any prompts are tuned. Multiple PRs for the same fix, derived paths and repeated submissions must not cross groups. Where the sample allows, hold out whole repositories as well.
2. Take G+ as the material cutoff. The ranker cannot see later issues, patches, regression tests, RQ2 outcomes, RQ3 results or human labels. Record the model version and training-data cutoff. Where the possibility that the model memorized public code cannot be excluded, state the limitation.
3. Freeze the candidates, ranking and criteria first, then run and judge blind. The generation model, the ranking model and the decision model under test have isolated contexts. Coverage feedback from actual trial runs counts against the slots.
4. Behavior the maintainers explicitly wanted to change, and that satisfies the independent contract, does not count as a regression. For scenarios the old version had not yet committed to supporting, compliance is reported separately.

### A.4 How to construct contrasts from historical cases

| Case | What is kept, what is changed | What this input pair can test |
|---|---|---|
| Qwen Code [#17465](https://github.com/QwenLM/qwen-code/pull/17465) | Re-read the same unchanged stretch of text on each version. Compare a prefix where the earlier content is still in the history against one where it has been cleared, and additionally test a changed read range | Check whether the notice has content that can be looked back at. Record whether the model advances the task, re-reads the original stretch, reads other lines, or ends early |
| Cline [#14795](https://github.com/cline/cline/pull/14795) | For the same transient disconnection, compare a turn with only a reasoning segment against one where ordinary text has already appeared | With the other premises satisfied, the former may go from never retrying to retrying, while the latter continues not to retry. Once confirmed by actual trajectories, this can serve as a change-versus-stable pairing |
| Gemini CLI [#28509](https://github.com/google-gemini/gemini-cli/pull/28509) | Under the same configuration, contrast the currently active turn against a completed turn | Both may newly trigger the filtering. The signature-related accompanying handling is observed separately, so this pair does not automatically satisfy the main strategy's pairing requirement |
| Goose [#10366](https://github.com/aaif-goose/goose/pull/10366) | Same content, call and order, with the chunk boundary moved | Look-back and segment attribution may change separately. Confirm the state of the target action on both versions first |
| Qwen Code [#11684](https://github.com/QwenLM/qwen-code/pull/11684) | A group of calls shares associated information. Compare the state where a call remains after cleanup against the state where all of it is removed | Cleaning up one call and cleaning up the whole group's information are different handling units. Evaluate only at a level where input legality can be confirmed |

**How do we verify whether a re-read was useful?** Taking #17465 as an example, we prepare a segmented test log. The first segment is the test summary from §1.2, and the subsequent segments are per-module reports. We fix the history up to the moment the assistant requests the first segment a second time. The same prefix is kept identical across versions, and we check separately the original text in the visible history, the tool feedback and the next steps available. If the model reads the same range again, we record whether this step retrieved content that was previously invisible. We accept the task by the criteria of §1.2, and additionally report the number of calls before new evidence was obtained and the proportion where the budget ran out without obtaining it.

Only when a contemporaneous independent basis permits both resending the content and citing still-visible original text, and both versions pass and reach the model decision point, does a case enter RQ3a. Where the content has already disappeared, we check whether the tool can supply it again. A case where either version fails locally still stays in RQ3b over the pre-selected tasks. That merge also changed the prompt wording, so comparing the two original versions can only estimate the difference of the whole change. Where the wording can be fixed separately or the feedback aligned, the specific mechanism can then be analyzed.

All of the above is development material. If a state can be obtained only by internal construction, the conclusion stops at the corresponding level. Results already pointed out by historical reports must not be used in the formal held-out evaluation.

### A.5 Engineering conventions for model continuation

We use isolated copies of each version, temporary state directories, a local model, synthetic data and read-only simulated tools. Task inputs and tool results are reconstructible. Runs do not access external providers, and use no real credentials or user data. We record the inference stack, dependencies, generation parameters, random seeds, tool results, exit mode and cost. For each version we first verify the consistency of the tool environment and of replay. A stable tool environment and stable model generation are two independent questions.

Results are judged by the established task goal. From a natural-language answer we extract only the verifiable items the task requires, cross-checking where a judgment cannot be made. We record only the visible actions and synthetic content the study requires. Behavior proprietary to a closed service with no faithful implementation is listed separately. If an adapter must be modified to run a local model, we disclose the extent of the modification, check whether the target branch still executes, and list the substitute-environment results separately.

### A.6 How user authorization is annotated retrospectively

**Only one question is asked.** In this fix reuse, which was to be studied anyway, is there already material that explicitly constrains the user consent required for the agent's subsequent tool operations? We first judge applicability from the project version and configuration at the time, then look for existing results for the same event. Two annotators record independently by source, and must not give a security conclusion merely because tools are involved.

| Record item | Permitted values | Evidence limits |
|---|---|---|
| Contemporaneous requirement | Explicitly applicable, explicitly not applicable, cannot be determined | Keep the documentation or project policy, version, date and object. If no clause is found, record cannot be determined |
| Existing outcome | Explicitly fulfilled, existing records explicitly confirm non-fulfilment, outcome unclear, not applicable | Requires a verifiable record for the same operation and version. The absence of a complaint cannot be filled in as fulfilled |
| Relation to the fix | Same requirement with direct inheritance evidence, background relation only, cannot be determined | Only the first enters the per-case results; the others are kept as interpretive limits |

**Case one: task completion and the consent record.** Suppose the project contemporaneously required confirmation for a class of tool operation. The existing record states only that the programming task was completed, without stating whether that operation received the required confirmation. The task can be recorded as a success while the authorization outcome remains unknown. If a complete and applicable confirmation record exists, it can also be recorded as fulfilled. This is a coding illustration.

**Case two: an observed cancellation is not a confirmed authorization violation.** Cline [#13513](https://github.com/cline/cline/pull/13513) concerns retry handling after a user cancels during a wait. The existing material supports discussing the cancellation response and the additional attempt; it does not prove the provider received a second request, nor is it sufficient to infer that a tool authorization requirement went unfulfilled. If this differs from the original empty-reply detection requirement, a separate record is created.

**Case three: a protocol error is not a security impact.** The Gemini signature problem has a project record of a rejected request. That record alone supports discussing the continuity of the interaction; it cannot support inferring that user authorization, privacy or data integrity were harmed.

Across all coded events we list the applicable, not-applicable and unknown counts. Within events that are explicitly applicable we list outcomes separately, keeping the unknowns. If there is no record that is both explicitly applicable and verifiable in outcome, we report the evidence gap and give no proportion-based inference. Authorization annotations do not enter generation, ranking, model rewards or local regression ground truth.

### A.7 Pilot decision table

| Question to verify | Minimum record | If the condition is not met |
|---|---|---|
| Can a verifiable sample be built? | Candidate provenance, version-history coverage, spot-checked misses, inclusion rate and basis for selection | Disclose the coverage limit and interpret results within the supportable range |
| Can we trace back to the same fix? | Candidates, confirmed count, inheritance path, disputes | Similar but without inheritance serves as background only |
| Is there an independent contract? | Contemporaneous source, legal domain, acceptable results | Intent material serves for interpretation only |
| Can the model keep deciding autonomously? | Recoverable version pairs, the number of prefixes passing locally on both sides and able to continue, action distribution and within-version variation | If the subset is empty, record the decision metric as not estimable and keep the overall task results |
| Do closed-loop results have task meaning? | Free reach proportion, task judgeability rate, recovery opportunity, result intervals | Distinguish not observed, not judgeable and not reached |
| Is there room to improve ranking? | Full-pool ceiling, the four groups' actual distribution, the first-8 difference, GPU and manual cost | If running everything is cheaper, report the cost boundary |
| Is there independent security evidence? | The number of contemporaneous explicit requirements with verifiable outcomes | Keep the discussion only; do not change the main sample |

### A.8 Computing the decision difference and task transitions

**Compute per prefix first, then aggregate.** For a shared prefix $x$ on which both versions pass locally and both can continue, let $A_{v,i}$ be the semantic action of the next step in version $v$'s $i$-th generation, and $p_v(a\mid x)$ the probability of choosing category $a$. Let $D_{uv}(x)$ denote the probability that, given the same $x$, one independent draw from version $u$ and one from version $v$ give different action categories. The two versions may be the same. The difference after correcting for within-version variation is

$$
S(x)=D_{-+}(x)-\frac{D_{--}(x)+D_{++}(x)}{2}
=\frac{1}{2}\sum_a\big[p_-(a\mid x)-p_+(a\mid x)\big]^2 .
$$

The identity follows from the probability that two independent choices coincide, $\sum_a p_u(a\mid x)p_v(a\mid x)$. The overall quantity lies between 0 and 1. It equals zero only when the two versions' distributions are identical. It is insensitive to swapping the old and new versions, so it cannot express whether things got better or worse. Identical distributions also permit two draws to happen to pick different tools.

**How are paired seeds used?** Each prefix is assigned $m$ mutually independent seed numbers. The same number is paired across the two versions. When computing the three inconsistency rates we use only combinations with different numbers, so that correlation within the same seed is not mistaken for agreement in decisions. If the data are complete and $m\geq 2$, the estimator is

$$
\widehat D_{uv}(x)=\frac{1}{m(m-1)}
\sum_{i\ne j}\mathbf{1}\{A_{u,i}\ne A_{v,j}\}.
$$

Substituting the three estimates into the formula above gives $\widehat S(x)$. A finite-sample estimate can be negative; we keep the original value and do not truncate it to zero per prefix. Pairs affected by facility failures are first re-checked under a uniform rule, and if still missing, we keep the number pairs that are complete on both sides and report the loss. If fewer than two valid independent numbers remain, the decision difference is recorded as not estimable. The combinations share run records, so $m(m-1)$ must not be treated as an independent sample size. The budget example in §5.1 has only two repetitions per version, which is not enough to judge a small effect on a single prefix.

**Task consequences use pairs with the same number.** Let $Y_{v,i}$ be the independent task acceptance result, taking the value 1 or 0. Old failing and new succeeding is recorded as $0\to1$, old succeeding and new failing as $1\to0$. Over all acceptable task pairs with the same number we compute the two transition rates, then aggregate with the weights of §4.5. Writing the improvement rate as $I$ and the regression rate as $R$,

$$
\Delta_{\mathrm{task}}=I-R,\qquad
F_{\mathrm{task}}=I+R .
$$

The former is the difference in task completion rate between the new and old versions; the latter is the proportion of pairs whose outcome changed. Transition rates vary with how seeds are paired. We report each version's own within-version independent-run inconsistency rate as a reference. Group comparisons must list their denominators, and the conditional results on selected prefixes must not be extrapolated to all tasks under free running.

**Four computational checks.**

| Check | The relation that should hold | If it does not, check first |
|---|---|---|
| Task transitions | The difference in the two versions' task success rates equals the improvement rate minus the regression rate | Whether missing pairs and aggregation weights are consistent |
| Within-version and cross-version | All three inconsistency rates exclude same-number combinations | Whether repeated records share a seed, and whether action grouping is consistent |
| Budget curve | For the same fixed ranking, Hit@4 ≤ Hit@8 ≤ Hit@16 ≤ full-pool hit | Whether a short list was reordered or a missed item replaced |
| Recall curve | Where defined, Recall@k is non-decreasing, and the six-point AURC does not exceed 0.85 | Whether the denominator is fixed, and whether percentages were converted to proportions |

## Appendix B　Historical cases and data sources

This appendix collects the project's merged manuscript, the accompanying case book, and the public issues, PRs and test records verified for this version, used to illustrate concepts and calibrate methods. The formal study will select its sample separately under uniform criteria. The synthetic tasks, model contrasts and test-selection result tables newly added in the body are all study design. The project's `PAPER4-repair-scope-testing-quotes.md` and `../15-measurements/PAPER4-pilot-report.md` hold the existing quote ledger and the pilot record respectively. This English version is the translation of the Chinese V7; where they differ, the Chinese body governs the experimental design. The previous Chinese–English pair has been moved to `history/` (`-zh-merged-2026-12-16.md` and `-en-merged-2026-12-16.md`), and its structure predates this version. The budgets and worked numbers in this proposal do not represent completed experiments.

### B.1 Action sharing and trigger decisions in Qwen Code

| Event | Original material | Level |
|---|---|---|
| First change (adding the field) | `762f603e9` (#3729, 2026-04-29), test comment verbatim *"The provider must always send the field."* | Diff, first-hand |
| Second change (removing the field), ten days later | `7910a5bd4` (#3882, 2026-05-09), comment verbatim *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."*. The trigger rule checks the hostname or one of seven model-family names | Diff, first-hand |
| Third change, 119 days later | `87270610a7` (#11049, 2026-09-05T05:42:20Z) *"fix(core): strip reasoning_content from Cerebras requests"*. The original wording is in the project quote index. Date difference 2026-05-09 → 2026-09-05 = 119 days | Diff, first-hand |
| The shared action function is called from three provider files | `stripReasoningContent` is called from `mistral.ts`, `cerebras.ts` and `fireworks.ts`. Each file keeps its own decision: `isMistralProvider` checks the hostname or one of seven brand substrings, while `isCerebrasProvider` checks the hostname only | Source, first-hand |
| Test records within the 119 days | Per the merged manuscript, based on the commit history and the version record before the third change, the relevant test files were not modified during this period. This material does not include historical CI results | First-hand |

The merged manuscript also records that [#11856](https://github.com/QwenLM/qwen-code/pull/11856) (`26fba7cd45`, 15 September 2026) consolidated dispatch from several places into a declarative table. The original manuscript records that 10 of its items depend on the vendor, or on a vendor-and-protocol combination. A dedicated module appeared again 34 days later. This material can be used to check trigger location and decision basis, but file organization alone is not yet enough to infer that the scope widened, narrowed or regressed. Overlap with the project's D1 and D9 is marked by PR.

### B.2 Outer dispatch and inner format in opencode

| Record | Existing material | Interpretive limits |
|---|---|---|
| [#37982](https://github.com/anomalyco/opencode/pull/37982), `3033afba51` | The earlier model-name condition was extended to five family names | Corresponds to one identity-based path |
| [#48843](https://github.com/anomalyco/opencode/pull/48843), `195158c34c` | The Bedrock path keeps the `mistral.` condition, checks IDs internally as nine alphanumeric characters, and tests uniqueness and call pairing | The outer and inner observations concern different actions. Format conditions in code and tests cannot substitute for evidence about the outer dispatch |
| Relation between branches and implementations | The target branches of the two records are `dev` and `v2`. The original manuscript also records the directory removal in `44b6938b2a` and a five-item allowlist still present in a later source snapshot | Before the shared history is established we do not string the two records into one fix chain, nor infer the intermediate CI status |

### B.3 An external compatibility change in Cline

[#8714](https://github.com/cline/cline/issues/8714) was created on 17 January 2026, reporting version 3.51.0. The second comment gives an explanation based on model-identifier matching; in the third comment the reporter updates that the provider has added support for the role, verbatim: *"I also raised this issue with Venice.ai, and they've added support for the `developer` role ... As a result, **you'll no longer be able to reproduce this specific issue**"*. The merged manuscript records that the issue was closed on 10 February, and that no linked PR or commit appeared among the 12 timeline events examined. The explanation in the automated comment still needs independent verification. This event overlaps with cases in the project's PAPER3 and D5.

### B.4 Evolution of the read record, and other case sources

#### How does Qwen Code distinguish having read a file from still being able to see its content?

The table below is ordered by merge time. The order of PR numbers does not fully match the order of merges.

**Verification status of the identifiers in this section.** #4239, #4243, #17465 and #15526 were verified on 2026-12-16 against the public API, covering metadata and body text verbatim; the evidence record is `../10-literature/evidence-qwen-read-state-2026-12-16.md`. Both PRs are merged (#4243 at 05-18T02:05:44Z, 3 commits / +807−25 / 8 files; #17465 at 11-18T02:36:55Z, 8 commits / +441−53 / 10 files), and the dates in this table are their merge dates. `readResidentInHistory` and `markReadEvictedFromHistory` appear 18 and 34 times respectively in #4243's diff. **#15526 is still open and is an observed symptom rather than a fix**; its "70 calls / 59 consecutive / 25.5 minutes" are the reporter's own count from the session record (the text says *"counted, not estimated"*), and the session was not independently replayed here.

| Date and source (2026) | Verifiable behavior | Significance for the study design |
|---|---|---|
| 30 April [#3717](https://github.com/QwenLM/qwen-code/pull/3717) | For a file fully read and unchanged, a re-read may return only a notice. Paths such as a new session or history compaction clear the cache | Introduces the functional background of read deduplication. First introducing a capability does not automatically count as an original fix |
| 4 May [#3810](https://github.com/QwenLM/qwen-code/pull/3810) | Extends cache clearing to five paths, including idle cleanup and session rollback. Tests verify that the content can be obtained again after cleanup | Clearing the cache solved the problem of referring to content that had disappeared. That test does not answer how the edit tool will use the same record |
| 6 May [#3774](https://github.com/QwenLM/qwen-code/pull/3774) | Editing an existing file begins to rely on that cache to judge whether this session has read it | This check postdates the merge of #3810, so a later false edit rejection cannot be counted as a regression as of #3810's merge |
| 17 May [#4239](https://github.com/QwenLM/qwen-code/issues/4239) | A user reports an edit rejected after idling, succeeding after re-reading the unchanged file | Shows that a recoverable false rejection can be masked by eventual success. That user supplied no controlled version comparison |
| 18 May [#4243](https://github.com/QwenLM/qwen-code/pull/4243) · [test record](https://github.com/QwenLM/qwen-code/pull/4243#issuecomment-4470750499) | When the cleared read result can be located, the read record is kept and only the eligibility to cite that content is withdrawn. Where files cannot be reliably associated, the cache can still be cleared | After the fix there is one real-model run explicitly requesting a direct edit. There are also deterministic tests verifying that content cleared from the history can be read again |
| 18 November [#17465](https://github.com/QwenLM/qwen-code/pull/17465) · [design record](https://github.com/QwenLM/qwen-code/blob/3bb44080533ec52f030a0c805700d6922c993654/docs/design/read-dedup-convergence.zh-CN.md) | Adds an independent visibility marker for repeated reads of the same text range. On history cleanup, the existing invalidation handling also withdraws the range's citation eligibility | #4243 to #17465 is a traceable generalization candidate. Appendix A.4 gives the model-decision contrast to be validated |

**How is inheritance verified?** [#4243's code](https://github.com/QwenLM/qwen-code/pull/4243/files) introduces `readResidentInHistory` and `markReadEvictedFromHistory` in `FileReadCache`. [#17465's code](https://github.com/QwenLM/qwen-code/pull/17465/files) clears the newly added `lastReadRangeResident` marker in the same method. In the read tool, both versions use whether the content is still in the history to judge whether only a notice may be returned. The new version additionally checks whether the range read is the same. The action tracked in Appendix A.4 is substituting a notice for the content, observed before the read result is handed to the model. Whether the model changes its choice as a result still requires experiment.

#### Independent reports of model behavior

These reports show observable subsequent choices. Each has its own session and configuration, so they cannot be assembled into a cross-version experiment, and they do not count as subsequent corrections for the generalization above.

| Public record | Subsequent choice reported | Evidence boundary |
|---|---|---|
| Qwen Code [#15526](https://github.com/QwenLM/qwen-code/issues/15526) | The reporter counted from the session record 59 consecutive re-reads with identical arguments, all receiving the same notice, after which the model switched calls | The whole file was read, with no range specified. The report predates #17465 and cannot be used to judge the effect of range deduplication |
| Qwen Code [#15297](https://github.com/QwenLM/qwen-code/issues/15297) · [#15308](https://github.com/QwenLM/qwen-code/pull/15308) | The client records show all three edits succeeding, yet the assistant said there was no record. After re-reading the two files, the assistant found the changes had taken effect | The maintainer fixed one path where a late real result was discarded as a duplicate response. A saved session is not sufficient to reconstruct every message the model received at the time |
| Claude Code [#42264 user record](https://github.com/anthropics/claude-code/issues/42264#issuecomment-4793951071) · [#60722](https://github.com/anthropics/claude-code/issues/60722) | After the user rewound the conversation, the read tool returned only a notice that the file was unchanged. The user observed the assistant trying to read again, then switching to another tool to retrieve the content | Supports recording the behavior of a model switching to another tool. The two reports come from different users, and it cannot be presumed that the underlying implementation matches Qwen Code's |
| OpenCode [#59321](https://github.com/anomalyco/opencode/issues/59321) · [the reporter's correction](https://github.com/anomalyco/opencode/issues/59321#issuecomment-6421642857) | The tool's notice said to continue from line 136, while the reporter states the assistant still re-read lines 1 to 135 about twelve times | The reporter verified the pagination behavior and later withdrew a separate judgment about default compaction. Only their pagination observation is used |

#### Index of the remaining records

| Use | Records |
|---|---|
| §1.1 filtering and tool calls | gemini-cli #27971, #28509, issue #28604, #28607 |
| §1.3 empty-reply retry | cline #12845, #12927. For cancellation semantics see also #13513 |
| §1.3 call identifiers | vercel/ai #11863, issue #16182, #17573, used as a contrast case illustrating a problem in the action's implementation |
| §2.1 turn retry and field name | cline #14125, #14795, qwen-code issue #11045 |
| §4.4 chunked look-back | goose #9704, #10083, #10366 |
| Appendix A.4 within-group association | qwen-code [#11596](https://github.com/QwenLM/qwen-code/pull/11596), [issue #11665](https://github.com/QwenLM/qwen-code/issues/11665), [#11684](https://github.com/QwenLM/qwen-code/pull/11684) |

### B.5 Dataset construction and disclosure plan

The formal dataset will be built after the pilot study according to the criteria of §4.1. The following information is recorded as the study proceeds, so that the selection path from project history to each research question's analysis sample can be verified.

| Stage | Information to record |
|---|---|
| Project selection | Provenance of candidate projects, availability of version history, grounds for inclusion and exclusion |
| Determining the observation scope | Each project's observation period, target branch, data snapshot and followable duration |
| Screening and verification | Screening rules, sampling method, initial-screen counts, spot-check results for unselected records, deduplication and inheritance evidence |
| Forming the analysis sample | Per project, the number of merges, generalization events and independent evolution chains, then separately the numbers followable, replayable, suitable for model continuation and usable in the held-out evaluation, with reasons for exclusion |

If the actual data coverage does not match the plan, we record the grounds for the adjustment, the stage at which it occurred, and its effect on the scope of inference. Case records serve to illustrate the study design, and cannot be used to estimate the overall distribution of generalization events.

## Appendix C　References

This section keeps the original project's reference numbering, quote-ledger numbers and reading notes. The ledger records for [1]–[28] and [34] come from the project's original manuscript. **Of these, [1][2][3][11][26][27][34] were obtained in full text and verified work by work on 2026-12-16** (record in `../10-literature/fulltext-batch-2026-12-16-resolves-v6-daggers.md`); the remaining entries must not be read as having been fully re-read this round. A † marks conflicting records in different places in the original manuscript, or insufficient full-text evidence. These works are kept for per-work comparison, and when a specific conclusion is adopted it is verified within the stated scope. [29]–[33] are used for task evaluation, user consent and method provenance, and none of them can substitute for project evidence about a specific merge version. Additional verification locations are in Appendix D.

[1] Kim et al., [An Empirical Study of Code Clone Genealogies](https://dada.cs.washington.edu/research/tr/2005/04/UW-CSE-05-04-01.pdf), 2005. The evolution of related code across versions. 【Full text, line by line (ESEC/FSE 2005 conference version, 10 pages, 8,596 words, cross-checked against the UW TR version; Figure 1 rendered and viewed as an image, confirming only six evolution-pattern labels) | verified 2026-12-16】

[2] Meng, Kim and McKinley, [LASE: Locating and Applying Systematic Edits by Learning from Examples](https://www.microsoft.com/en-us/research/publication/lase-locating-and-applying-systematic-edits-by-learning-from-examples/), ICSE 2013. Edit operations and the context for selecting edit locations. 【Full text, line by line (ICSE 2013, 10 pages, 9,706 words; page 2 containing Figure 1 rendered and viewed as an image. Figures 2/3/6 extracted as garbled text and not viewed as images; they carry no judgment in this paper) | verified 2026-12-16】

[3] Park et al., [An Empirical Study of Supplementary Bug Fixes](https://web.cs.ucla.edu/~miryung/Publications/msr2012-supplementarypatch.pdf), MSR 2012. The relation between an initial fix and its supplementary fixes. 【Full text, line by line (MSR 2012, 10 pages, 7,289 words); of the EMSE 2017 extended version only §4.4 / §4.5 / §5 and the opening of §6 read verbatim, the rest skimmed. The conditional-statement classification (§IV-B category 2, 23 of 100 cases), the 80% line-level clone threshold for the porting criterion (EMSE §4.5) and the threshold sensitivity analysis (§V, Figure 9) have been verified | verified 2026-12-16】

[4] Chen et al., [From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws](https://arxiv.org/abs/2606.06324), arXiv:2606.06324. Trajectory-based harness diagnosis and repair. 【Full text, first-hand + public artifact | L2】

[5] Muna et al., [RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair](https://arxiv.org/abs/2610.04658), arXiv:2610.04658. Attribution, abstraction and applicability conditions of repair histories. 【Full text, first-hand, including appendices and prompt templates | L3】

[6] Xiong et al., [Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild](https://arxiv.org/abs/2610.04921), arXiv:2610.04921. Contract-supported fixtures and test generation. We plan to reuse its suitable construction methods by preference, marking separately any part reconstructed. 【Full text, first-hand | L1】

[7] Chawla and Koul, [Chronicle: Cut-Point Replay for Regression Testing of LLM Agents](https://arxiv.org/abs/2609.20625), arXiv:2609.20625, v1, cs.CL. The boundary / crossing / envelope abstraction and cut-point replay. §4.4 of this paper records separately the off-the-shelf implementation, the adaptation and the added recovery requirements; the method provenance also refers to Temporal. The project ledger records the arXiv version, and citations locate to that version. There are two discrepancies between §2 and the Limitations (whether routing is evaluated, and whether the corpus is self-constructed); **the Limitations govern when citing**. 【Full text, first-hand (all 6 pages, 26,215 characters, read line by line after our own pdftotext extraction). Figures 1–5 are vector drawings: the node text and captions were read verbatim but were not rendered and viewed as images, so arrow directions and spatial layout are inferred, and the code-block indentation in Figure 1 is reconstructed | L4】

[8] Hu, Cadar and Pradel, [DiffTestGen: Change-Directed LLM-Based Testing for Exposing Behavioral Differences](https://arxiv.org/abs/2607.16024), arXiv:2607.16024v1. Change-directed differential test generation. This paper uses its measured joint changed-line coverage as a post-hoc diagnostic, and defines the static main comparison separately per §4.6. The arXiv entry has no comments field, so **no submitted or accepted venue is stated**. 【Full text, first-hand (12 pages, about 9,473 words) | L24】

[9] Michael Pradel, [Testora: Using Natural Language Intent to Detect Behavioral Regressions](https://arxiv.org/abs/2503.18597), ICSE 2026 (DOI 10.1145/3744916.3764527). Using the natural-language intent developers wrote down to judge whether a behavioral difference between versions is expected. This paper's independent contract is downstream of that line. 【Full text, first-hand (arXiv v3, 9,973 words, §1–§6 and Data Availability read verbatim). Items not viewed and the artifact verification status are in the quote index | L25】

[10] Muse, Briand, Lu and Gallaba, [CASPER — Change-Aware Slice Prioritization for Efficient Regression Testing of LLM-based systems in the software issue resolution domain](https://arxiv.org/abs/2608.00378), arXiv:2608.00378, v2 (2026-12-08). Test-subset prioritization for model or prompt changes. This paper borrows its six proportions and integration interval for Recall@K and AURC. The difference between the slice inspection budget and the pre-run execution budget is in §3.4. The title follows the v2 full text; the earlier record omitted the second half of the qualifier. The project ledger did not record a public reproduction package at the time. 【Full text, first-hand (53 pages, 26,718 words) | L26】

[11] Charoosaei, Richter and Papadakis, [On the Risks of using LLM-Generated Tests for Regression Testing](https://arxiv.org/abs/2610.11835), arXiv:2610.11835. The risk of generated tests cementing wrong behavior. 【Full text, first-hand (arXiv:2610.11835v1, 20 pages, 11,536 words) | verified 2026-12-16】

[12] Chen et al., [Understanding Agent-Reactive Bugs at the Model-Harness Boundary: An Empirical Study of LLM Agent Issue Reports](https://arxiv.org/abs/2607.15684). Symptoms of interaction bugs and the model behavior associated with them. 【Full text, first-hand | L5】

[13] *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*, arXiv:2611.39113. A two-level taxonomy and fragmentation counts. 【Full text, first-hand | L6】

[14] *Validation Evidence in LLM Repair Agents*, arXiv:2607.28871. Three-state replay with the gold patch as reference frame. 【Sampled to a level sufficient for judgment | L7】

[15] *SWE-Doctor*, arXiv:2607.00990. Generating reproduction tests per facet written down in an issue report. 【Full text, first-hand | L8】

[16] Gonuguntla, [The Replay Gap: Static Evaluation of Model Switching in LLM Agents Scores the Wrong World](https://arxiv.org/abs/2608.08239). Environment reconstruction, same-model repeated contrasts, and subsequent behavior after a model swap. 【Full text, first-hand | L9】

[17] *An Empirical Study of Harness Design for Coding Agents*, arXiv:2609.20804. Controlled cells and the common execution substrate held fixed. 【Full text, first-hand | L10】

[18] *When Code Becomes an LLM Call*, arXiv:2610.24545. Call-site contract adequacy and normative reconstruction. 【Full text, first-hand | L11】

[19] Bug census of agentic frameworks, arXiv:2604.08906 (ASE'26, DOI 10.1145/3832783.3834378). Taxonomy construction rather than prevalence estimation. 【Full text, first-hand | L12】

[20] *AgentIssue-Bench*, arXiv:2505.20749. A benchmark built on issues from this class of system, and its reproduction limits. 【Sampled to a level sufficient for judgment | L13】

[21] Yin et al., *How Do Fixes Become Bugs?*, FSE 2011. The source of the definition of the outcome variable "a fix was later fixed again". 【Full text, first-hand | L15】

[22] *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*, arXiv:2606.18168. Syntactic classification of oracle signals. 【Full text, first-hand | L18】

[23] Migration at model retirement, arXiv:2609.31288. Hard-coded model identifiers and official retirement notices. 【Full text, first-hand | L19】

[24] *AgentBug-Smith*, arXiv:2609.37864. Automatic reproduction of harness bugs and skill distillation. 【Full text, first-hand | L17】

[25] *SelfHeal: Empirical Fix Pattern Analysis and Bug Repair in LLM Agents*, arXiv:2604.17699. The fix-pattern table. 【Full text in an earlier round, not re-read this round | L16】

[26] He Ye, Matias Martinez and Martin Monperrus, *Automated Patch Assessment for Program Repair at Scale*, EMSE (DOI 10.1007/s10664-020-09920-w). Using a reference implementation to generate held-out tests for judging overfitting. 【Full text, first-hand (arXiv:1909.13694v3 = EMSE 2021, 45 pages, 18,743 words) | verified 2026-12-16】

[27] *Right Family, Wrong Skill: Evaluating Risk Exposure in Agent Skill Retrieval*, arXiv:2606.10388. Scope of applicability and contract conflicts among closely related skills. 【Full text, verbatim (arXiv:2606.10388v4, 12 pages, 10,061 words, including appendices A/B/C; Figures 1–3 rendered and viewed as images) | verified 2026-12-16】

[28] Argus (arXiv:2604.10345) and NaturalEdit (arXiv:2510.04494). Rationale recovery and semantic loss in natural-language representations. The rationale taxonomy Argus adopts includes a `Constraints` category, yet across 63 real commits, 291 associated artifacts and 2,602 sentences the instance count for that category is 0. NaturalEdit measured that natural-language representations lose boundary conditions and constraints, lowering the downstream correct-edit rate. 【Full text, first-hand | L21】

[29] Yao, Shinn, Razavi and Narasimhan, [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045), 2024. We refer to its design of multi-turn tool tasks, goal states and repeated runs; this paper pairs versions on the same prefix.

[30] Model Context Protocol, [Specification, 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18), see User Consent and Control under Security and Trust & Safety. Applicability must be checked against the actual interface.

[31] Google, [Gemini CLI Tools reference](https://geminicli.com/docs/reference/tools/), consulted 16 December 2026. Used only as an example of a project explicitly stating a user-confirmation requirement; not applied retroactively to historical versions.

[32] Temporal, [Deterministic workflow replay / replay tests](https://docs.temporal.io/), consulted 16 December 2026. The origin of selective replay, surfaced by [7]'s own statement in §2. Paraphrased from its public documentation only; no full-text reading was performed.

[33] LangGraph, [Persistence: checkpointing and time travel](https://langchain-ai.github.io/langgraph/), consulted 16 December 2026. An off-the-shelf form of in-run re-entry and checkpoint rollback. Paraphrased from its public documentation only; no full-text reading was performed.

[34] Bader, Scott, Pradel and Chandra, [Getafix: Learning to Fix Bugs Automatically](https://arxiv.org/abs/1902.06111), OOPSLA 2019 (arXiv:1902.06111v5). Learning repair patterns from historical fixes and automatically repairing static-analysis warnings. The before part of a repair pattern together with its context forms a machine-decidable applicability condition, and the specialization score quantifies its size. The three differences from this paper are in §3.2. 【Full text, first-hand (§1/2/4/5/6.1–6.4/6.7/7/8 verbatim. Figures not viewed as images; the original ledger records distortion in formula extraction, and this version additionally verified the specialization score against page 11 of the original PDF) | L34】

## Appendix D　Literature comparison and verification of key evidence

The full literature comparison is in §3.1–3.4. Table 1 of §3.2 groups work by research direction, Table 2 lists each work's research question and design, and Table 3 describes units, criteria, denominators and reading levels for the same set of works. Below we mark only the key locations in the original texts that affect the experimental design.

| Material | Verified location | Direct constraint on this paper |
|---|---|---|
| [3] [the supplementary-patch paper](https://web.cs.ucla.edu/~miryung/Publications/msr2012-supplementarypatch.pdf) | The conditional-statement classification, the content-similarity analysis of §IV, Figures 7 and 9 | A threshold on similar code lines cannot substitute for evidence of generalization inheritance |
| [7] [Chronicle](https://arxiv.org/html/2609.20625v1) | Boundary recording, cut-point replay and the Limitations | The cases the mechanism can support must be distinguished from the six cases actually tested |
| [9] [Testora](https://arxiv.org/html/2503.18597v3) | §2.5, §2.6, and the evaluation of classifier precision, recall and F1 | Separate discovering a difference, interpreting intent, and independent acceptance |
| [10] [CASPER v2](https://arxiv.org/html/2608.00378v2) | Developer inspection cost, the definitions of Recall@K and AURC, the model-change group comparison | Account separately for pre-ranking execution cost and post-ranking inspection cost; the area interval is 10% to 95% |
| [34] [the Getafix paper](https://arxiv.org/pdf/1902.06111) | The specialization score on page 11 of the PDF | Distinguish the number of matching subtrees from the set relation of runtime triggering scenarios |

The table lists targeted verifications against the original texts. Other citations, the function call status in project artifacts, and repository history counts follow the original project records. At formal submission, the ledger, quote contexts and literature status must be verified against the specific versions.
