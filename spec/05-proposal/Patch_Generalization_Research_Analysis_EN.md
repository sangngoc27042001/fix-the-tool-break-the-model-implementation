# After a Patch Is Generalized, Why Does the Same Input Stop Working?

*Comparing trigger scope and the agent’s next step across real harness merges*

**Contents and corresponding slides**

1. [Research questions and levels of analysis](#sec-1) · Slides 3–5
2. [Why developers generalize patches](#sec-2) · Slides 6–7
3. [Risks illustrated by four project cases](#sec-3) · Slides 8–14
4. [Core concepts and distinctions](#sec-4) · Slides 15–19
5. [Study design and research questions](#sec-5) · Slides 20–32
6. [RQ4. How can repair scope guide regression test selection?](#sec-6) · Slides 33–38
7. [Two pilot experiments and their computational budget](#sec-7) · Slides 39–40
8. [Related work and the proposed contribution](#sec-8) · Slides 41–42
9. [Strength of evidence for seven historical cases](#sec-9) · Slides 43–44
10. [Independent assessment of the study design](#sec-10) · Slides 45–48
11. [Experimental priorities and decision criteria](#sec-11) · Slide 49
12. [Conclusion](#sec-12) · Slide 50

---

<a id="sec-1"></a>

## 1. Research questions and levels of analysis

A coding agent can issue a valid edit and still fail to reach the editor. In one case, an empty slot next to the edit caused the program to discard the entire reply. The developers had intended to intercept incomplete calls that lacked a tool name. Their revised rule also caught a valid call.

**When developers extend an existing fix to more situations, which previously working inputs stop working? How does the change affect the agent’s next autonomous decision? Can tests expose the risk before anyone reports a defect?**

A coding agent consists of a large language model (LLM), a set of tools and the program that manages their interaction. This program, called the *harness*, assembles model replies, dispatches tool calls, maintains the conversation history and returns results to the model. Even with the model weights held constant, a change to the harness can alter what the model sees or determine whether it gets another chance to act.

**Figure 1. From the original defect to regression test selection**

```mermaid
flowchart TD
    A["Original defect"] --> B["Original patch"]
    B --> C["Patch generalization"]
    C --> D["RQ1. How does repair scope change?"]
    D --> E["Newly triggered scenarios"]
    D --> F["Previously triggered scenarios"]
    E --> G["RQ2. Which working behaviors regress?"]
    F --> G
    G --> H["Local behavior changes"]
    H --> I["Feedback or the opportunity to act changes"]
    I --> J["RQ3. Agent decisions and task outcomes"]
    J --> K["RQ4. Which tests should run first?"]
    D --> K

    style C fill:#8B2431,color:#fff
    style G fill:#FCE8E6,stroke:#B74A45
    style J fill:#E2EFFB,stroke:#477EAD
    style K fill:#DFEFE7,stroke:#438365
```

Two paths lead to RQ4. The direct path uses changes in repair scope to predict which inputs deserve testing first. The longer path traces local program behavior, model decisions and task outcomes to ask whether that additional information improves test selection.

| Level of analysis | Focus | Research questions |
|---|---|---|
| Software evolution | How developers generalize patches | RQ1 |
| Software reliability | Why generalization introduces regressions and how they affect the agent | RQ2, RQ3 |
| Software testing | How the findings can guide test selection | RQ4 |

The unit of analysis is a generalization event that can be traced to an original fix. Project records inform the hypotheses and the design of controlled comparisons. **The decision probabilities, task outcomes and test rankings in the worked examples are hypothetical.** Independent reproduction across versions, live-model experiments and evaluation on held-out events remain to be conducted.

<a id="sec-2"></a>

## 2. Why developers generalize patches

### 2.1 The original patch

Suppose a model service occasionally returns an empty reply, causing the agent to abandon its task. A developer adds a retry to handle that specific failure.

```python
if response.is_empty():
    retry()
```

The fix relies on a premise. The current reply contains nothing useful to deliver, and another request may allow the task to continue.

### 2.2 Patch generalization

Over time, developers may encounter replies with missing tool names, incomplete arguments, internal reasoning alone or no end marker. Reusing the retry mechanism can reduce duplication and make error handling more consistent. The following pseudocode extends the rule to replies classified as malformed.

```python
if response.is_empty() or response.is_malformed():
    retry()
```

**Patch generalization occurs when maintainers reuse an existing repair action or decision rule across additional inputs, execution paths or stages of an interaction.** In this example, the critical decision occurs inside `is_malformed()`. A slot without a name could represent an incomplete call, a fragment whose remaining data is still in transit, or an empty slot with no evidence of a call. The distinction determines whether discarding the whole reply is justified.

Three conditions matter when the fix moves to a new setting. The trigger must identify the right object, the steps on which the original fix depended must remain in place, and the program’s behavior after the repair must fit the current state of the task.

<a id="sec-3"></a>

## 3. Risks illustrated by four project cases

### 3.1 Qwen Code #6754. Overgeneralization discards a valid edit

**The original fix and its extension.** Qwen Code [#2126](https://github.com/QwenLM/qwen-code/pull/2126) introduced a separate retry mechanism for anomalous replies. Later, [#6754](https://github.com/QwenLM/qwen-code/pull/6754) extended it to calls that still lacked a tool name when transmission ended.

A valid request to edit `main.py` includes the tool name and its arguments.

```json
{
  "name": "edit",
  "arguments": {
    "file": "main.py"
  }
}
```

The following request identifies the file. If transmission ends here, however, the program has no way to tell which tool to invoke.

```json
{
  "arguments": {
    "file": "main.py"
  }
}
```

**How the failure arises.** One model reply can contain several slots for tool calls. The example below simplifies an input covered by the subsequent corrective patch. It omits the actual edit arguments.

```json
[
  {
    "index": 0,
    "id": "call_edit",
    "function": {
      "name": "edit",
      "arguments": "{}"
    }
  },
  {
    "index": 1,
    "function": {}
  }
]
```

The `index` field identifies a fragment’s position, while `id` identifies a call. The second entry contains only a position and an empty object. It has no call ID, name or arguments, so there is no evidence of a second call. The generalized rule checked only whether a name was missing. It treated the empty slot as an error and discarded the valid edit along with it.

| Input | Before generalization | After generalization | Required behavior |
|---|---|---|---|
| One valid edit call | Delivers the edit | Delivers the edit | Deliver the edit |
| The same valid edit beside an empty slot | Delivers the edit | Discards the reply in error | Deliver the edit |
| A genuine call with no tool name | The existing rule misses this case | Enters error handling | Retry |

The second row identifies the regression. Adding a slot with no call information changes whether the editor receives the valid call. The third row tests the defect the developers intended to fix. Both rows belong in the test suite.

**Project evidence and correction.** The author of [#6754](https://github.com/QwenLM/qwen-code/pull/6754) reported 476 passing targeted tests. The rollback record [#6783](https://github.com/QwenLM/qwen-code/pull/6783) reported 31 failing end-to-end tests after the merge. These counts come from different suites. They cannot establish a regression rate or show that the empty slot caused all 31 failures. The revised implementation in [#6794](https://github.com/QwenLM/qwen-code/pull/6794) distinguished empty slots from incomplete calls and allowed arguments to arrive before the tool name.

This form of overgeneralization suggests a test-selection strategy. For each malformed input that the new rule should intercept, look for a valid input that differs in one critical property. Check whether the valid input still works.

### 3.2 Gemini CLI #28509. Filtering loses a required companion step

Gemini CLI resends user messages, model replies, tool calls and tool results as conversation history. Some thought segments need to be filtered out, but the server still requires signatures to validate tool calls. In [#27971](https://github.com/google-gemini/gemini-cli/pull/27971), the original path processed signatures turn by turn after filtering.

[#28509](https://github.com/google-gemini/gemini-cli/pull/28509) extended filtering to some models with context management disabled. The new path handled signatures fully only for the active turn. An earlier turn could therefore lose its only signature.

| Processing step | Original path | Generalized path |
|---|---|---|
| Remove thought segments | Yes | Yes |
| Check signatures in the active turn | Yes | Yes |
| Process signatures from earlier turns | Yes | Some omitted |
| Resend the affected history | Request accepted | HTTP 400 |

When an earlier call’s only signature was attached to a discarded thought segment, the server rejected the resubmitted history. Issue [#28604](https://github.com/google-gemini/gemini-cli/issues/28604) documents the failure. The corrective patch [#28607](https://github.com/google-gemini/gemini-cli/pull/28607) identifies the cause and adds a regression test.

A test that checks only whether filtering ran would miss this failure. Tests should vary the turn in which the signature appears and the segment to which it is attached, then verify that every call requiring a signature still passes validation.

### 3.3 Qwen Code #7039. The value of a retry depends on task state

After a tool succeeds, the model may produce only internal reasoning, with no visible answer or further tool call. [#7039](https://github.com/QwenLM/qwen-code/pull/7039) extended retries to replies that show this lack of visible progress. The two illustrative tasks below produce the same local signal but have different completion criteria.

| Observation | Scenario A | Scenario B |
|---|---|---|
| User request | Create a Python file | Create the file and run its tests |
| Action taken | Create the file | Create the file |
| File created successfully? | Yes | Yes |
| Further visible model output? | No | No |
| User task complete? | Yes | No |
| Potential value of a retry | May be redundant | May help complete the task |

Issue [#9026](https://github.com/QwenLM/qwen-code/issues/9026) reported that a legitimate silent stop could exhaust the retry budget and cause the program to exit with an error. [#9196](https://github.com/QwenLM/qwen-code/pull/9196) retained retries and changed what happened when the budget ran out.

Evaluation must separate three questions. Did the program retry according to its rule? What action did the model choose when it had another opportunity? Did the final state satisfy the user’s request? The file’s existence is sufficient for scenario A. In scenario B, the evaluator also needs evidence that the tests ran.

### 3.4 Gemini CLI #28407. Message boundaries and model interpretation

Gemini CLI records tool results under the user role. To keep roles alternating, [#28407](https://github.com/google-gemini/gemini-cli/pull/28407) broadened the rule for merging adjacent messages with the same role. If the model’s reply is interrupted after a tool returns, the harness may combine the next user question with the tool result.

**Figure 2. A completed edit, an interrupted reply and a follow-up question**

```mermaid
sequenceDiagram
    participant U as User
    participant M as LLM
    participant H as Harness
    participant T as Tool
    U->>M: Please edit the file
    M->>H: Call the editing tool
    H->>T: Apply the edit
    T-->>H: Edit successful
    H-->>M: Return the tool result
    M--xH: Reply interrupted
    U->>H: Are you done?
    H->>M: Send the reorganized history
    M-->>U: Respond based on the history received
```

| Separate messages | Merged message |
|---|---|
| The tool result occupies its own record. | The tool result and the user’s question share one message. |
| The user’s question has a clear boundary. | The boundary between the result and the question is less distinct. |

The session documented in [#28700](https://github.com/google-gemini/gemini-cli/pull/28700) includes the following exchange.

> **User**  
> are you done?
>
> **Model**  
> Or is there anything else? Please remember to run the tests to verify your changes!

The model appeared to continue the user’s question instead of reporting progress. This single observation establishes that the behavior occurred. It cannot establish that #28407 caused the response or how often it happens. A separate corrective patch, [#28565](https://github.com/google-gemini/gemini-cli/pull/28565), attributed a request failure involving a missing signature to the merge. The two observations require separate assessments.

Program replay can establish whether messages merged, whether all fields survived, whether the format is valid and whether the server accepts the request. If both layouts are valid, testing whether the model recognizes the follow-up question requires letting the same model read each history and choose its next action. This is the rationale for a closed-loop experiment.

<a id="sec-4"></a>

## 4. Core concepts and distinctions

### 4.1 Trigger condition and repair scope

For Qwen Code #6754, the observation point is the end of transmission, after the harness has assembled the call fragments. Observing both versions at this point distinguishes a name that has yet to arrive from one that is missing when the stream ends.

| Concept | Definition | Qwen Code example |
|---|---|---|
| Execution context | The situation the program faces at the observation point | The reply contains a valid call and an empty slot. |
| Repair action | The operation the program performs to recover | Discard the anomalous reply and retry. |
| Trigger condition | The rule that determines when the action runs | The rule checks for a missing tool name. The faulty implementation also matches empty slots. |
| Repair scope | All scenarios in which the program actually performs the action | Every scenario that enters the retry mechanism. |
| Behavioral contract | The behavior the program must guarantee | Deliver valid calls and prevent direct execution of incomplete calls. |

The **trigger condition** specifies the decision rule. The pseudocode below shows only the branch for a missing tool name.

```python
if response.has_nameless_tool_call():
    retry()
```

The **repair scope** includes every scenario that actually triggers the action in a particular version. Combining the existing empty-reply branch with the new missing-name branch gives the following examples.

| Input | Does it trigger a retry? |
|---|---|
| Empty reply | Yes |
| Genuine call without a tool name | Yes |
| Valid edit call | No |
| Valid call beside an empty slot | Yes, in error |
| Ordinary text reply | No |

The fourth row violates the preservation requirement and still belongs to the observed trigger set. Excluding unintended triggers from the definition would hide exactly the errors the study seeks to identify.

$$
S_v=\{x\in D\mid T_v(x)=1\}
$$

Let $D$ be the common domain of scenarios that the two versions can process under comparable conditions, $x$ a scenario in that domain and $v$ a software version. The indicator $T_v(x)$ records whether version $v$ actually performs the specified repair action in scenario $x$. The set $S_v$ contains all scenarios for which this indicator equals 1. This definition allows comparisons over a shared domain while keeping the observation of a trigger separate from the judgment of correctness.

### 4.2 Patch generalization and changes in observed scope

Patch generalization describes a modification made by maintainers. Repair scope describes the inputs the running program actually selects. Project history helps identify the modification. Establishing its effect requires examining the trigger rules and the inputs to which they apply.

| Scope change | Meaning |
|---|---|
| Preserved | Both versions have the same trigger set. |
| Expanded | Some scenarios enter the set and all previous members remain. |
| Contracted | Some scenarios leave the set and no new members enter. |
| Bidirectional | Some scenarios enter the set while others leave. |
| Unknown | The available evidence cannot establish the relationship between the two sets. |

Suppose several providers each have a compatibility fix. Developers consolidate the logic into a shared function, but the common rule omits one provider that previously received the fix. The code now has greater reuse, while some inputs have lost protection.

Observing one newly triggered scenario establishes that the set gained a member. A claim of expansion also requires evidence that no previous member left. Similarly, observing no differences in a finite sample may be insufficient to establish equality of the two sets.

### 4.3 Repair goals and preservation requirements

| Comparison | Repair goal | Preservation requirement |
|---|---|---|
| Obligation | Correct faulty behavior | Preserve working behavior |
| Evaluation question | Does a previously failing case improve? | Does a previously successful case still work? |
| Qwen Code example | An incomplete call triggers a retry. | A valid call still reaches the editor. |

Qwen Code #6754 can achieve the repair goal while violating the preservation requirement. Both checks should be specified independently before running either version. Testing only whether the new anomalous input receives the intended treatment would miss damage to previously working behavior.

<a id="sec-5"></a>

## 5. Study design and research questions

The four research questions address how patches spread, which behaviors regress, what happens to the agent and how to select tests. This section describes the first three investigations. Section 6 explains how to translate the findings into a test-selection strategy.

### 5.1 RQ1. How do developers generalize existing patches?

**Figure 3. The original repair, its generalization and a possible later correction**

```mermaid
flowchart TD
    A["Original defect"] --> B["F · Original fix"]
    B --> C["Intervening changes"]
    C --> D["G · Patch generalization"]
    D --> E["Later versions"]
    E --> F["C · Possible correction"]

    style D fill:#8B2431,color:#fff
    style F fill:#E2EFFB,stroke:#477EAD
```

| Version pair | Position in the history | Purpose |
|---|---|---|
| F− and F+ | Immediately before and after the original fix | Identify the problem the original patch addressed. |
| G− and G+ | Immediately before and after the generalizing merge | Determine what changed across the merge. |
| C− and C+ | Immediately before and after a later correction | Check whether the correction worked. |

The primary comparison is **G− versus G+**. Comparing F+ directly with G+ would include intervening changes. F establishes the original intent of the repair. C provides a way to check whether a later change restored the affected behavior. An event remains eligible even if the project records no subsequent correction.

| Dimension | What the study records |
|---|---|
| Scope evolution | Whether the trigger set expanded, contracted, stayed the same, changed in both directions or remains uncertain |
| Trigger location | Whether the decision occurs in the caller, a shared function or a configuration table |
| Trigger basis | Whether the decision depends on a model name, a declared capability, an input property or runtime state |

Consider a compatibility fix that originally checks provider identity.

```python
if provider == "A":
    repair()
```

After generalization, the rule checks a declared capability.

```python
if provider.supports_feature:
    repair()
```

The basis of the decision changes from identity to capability. Some new providers may enter the trigger set at the same time that certain configurations of the original provider leave it. The study therefore codes trigger location, trigger basis and scope evolution separately.

RQ1 aims to produce an empirical classification of generalizations and a distribution of scope changes. The study sets no advance quota for repositories or pull requests. Eligibility does not depend on the presence of a regression or a later correction. Starting exclusively from reported failures would exclude successful generalizations.

### 5.2 RQ2. What regressions are introduced by patch generalization, and why?

#### 5.2.1 Assessing both versions against the same requirement

Run the same input on G− and G+ under comparable conditions. Apply a behavioral requirement defined independently of either implementation. The following classifications apply when both outcomes can be judged.

| G− before the merge | G+ after the merge | Interpretation |
|---|---|---|
| Pass | Pass | The behavior continues to meet the requirement. |
| Fail | Pass | Improvement |
| Pass | Fail | Regression |
| Fail | Fail | The requirement remains unmet. Further investigation is needed. |

A pass-to-fail transition locates a regression across the merge. If the same pull request changed five modules, the version comparison alone cannot identify which edit caused the failure. When both versions fail, the reasons may differ, so the study retains both failure records.

#### 5.2.2 From timing to causal attribution

| Evidence | Required check |
|---|---|
| Historical report | Find a specific account of the failure from a developer or user. |
| Merge-level regression | Reproduce a pass on G− and a failure on G+ for the same input. |
| Mechanism attribution | Restore the original behavior by reverting only the generalized logic, or reproduce the failure by applying that logic alone. |
| Verification of a later correction | Check whether the correction restores the previous behavior while retaining the original repair goal. |

The critical test holds every other change constant while removing or introducing the generalized rule. When that rule cannot be isolated, the evidence supports only a weaker attribution. A subsequent correction can corroborate the explanation, but independent testing of the original generalization remains necessary.

#### 5.2.3 Candidate failure mechanisms

| Mechanism | Description | Example |
|---|---|---|
| Incorrect trigger | The program classifies a valid input as anomalous. | Qwen Code #6754 |
| Missing companion step | The new path omits another operation on which the original fix relied. | Gemini CLI #28509 |
| Inappropriate handling after the repair | The action runs, but the program handles its outcome incorrectly. | Qwen Code #7039 |
| Invalid environmental assumption | A premise that held in one environment fails in another. | OpenCode #26819 |

These categories guide initial coding and the design of controlled comparisons. One event may involve several mechanisms. New evidence may justify adding, combining or revising categories.

### 5.3 RQ3. How does patch generalization affect the agent’s subsequent decisions and task outcomes?

#### 5.3.1 Why the model must continue running

**Figure 4. The feedback loop connecting model decisions, tool calls and harness behavior**

```mermaid
flowchart LR
    A["User task"] --> B["LLM decision"]
    B --> C["Tool call"]
    C --> D["Harness processing"]
    D --> E["Feedback visible to the model"]
    E --> B
    B --> F["End task"]

    G["Patch generalization"] --> D

    style G fill:#8B2431,color:#fff
    style B fill:#E2EFFB,stroke:#477EAD
    style E fill:#DFEFE7,stroke:#438365
```

Program replay can establish what information reaches the model. Observing whether the model continues, switches tools, repeats a call or ends the task requires giving it a genuine choice. A program fault may interrupt the loop altogether or change only the feedback. These two effects need separate measures.

#### 5.3.2 Paired continuations from a shared interaction history

**Figure 5. Two continuations from the same history on G− and G+**

```mermaid
flowchart TD
    A["Same task, model and tool environment"] --> B["Shared interaction history"]
    B --> C["G− before generalization"]
    B --> D["G+ after generalization"]
    C --> E["Feedback A"]
    D --> F["Feedback B"]
    E --> G["Same model chooses its next action"]
    F --> H["Same model chooses its next action"]
    G --> I["Trajectory and task outcome A"]
    H --> J["Trajectory and task outcome B"]
    I --> K["Compare decisions, success rates and recovery costs"]
    J --> K

    style B fill:#F4EFE9,stroke:#896D53
    style C fill:#E2EFFB,stroke:#477EAD
    style D fill:#FCE8E6,stroke:#B74A45
    style K fill:#DFEFE7,stroke:#438365
```

Suppose the agent has read part of a file. The experiment saves the state immediately before the modified logic runs, then lets each version process that state. It holds constant the model weights, user task, tool environment, initial files, prior interaction history, inference settings and execution budget.

**The input is identical at the point where it enters the modified code.** Each version may subsequently deliver a different message to the model. Replaying a fixed sequence of later actions would eliminate the decision differences under investigation. Separate runs from the start of the task estimate how often the agent reaches this state naturally.

#### 5.3.3 RQ3a. Does the distribution of decisions change?

The comparison of autonomous decisions requires both versions to pass the local contract checks and give the model an opportunity to act.

Suppose the task is to identify the module responsible for a test failure. Both versions return feedback that meets the local requirements. The model may open the target report directly or check the summary again. The probabilities below are hypothetical.

| Next action | Before generalization | After generalization |
|---|---:|---:|
| Open the target report directly | 80% | 50% |
| Check the summary again | 20% | 50% |

Because sampling is stochastic, even two independent runs of the same version may choose different actions. For a given history $x$, the decision-difference measure subtracts the average within-version disagreement from the cross-version disagreement.

$$
S(x)=D_{-+}(x)-\frac{D_{--}(x)+D_{++}(x)}{2}
$$

$D_{-+}$ is the probability that independent draws from the two versions yield different actions. $D_{--}$ and $D_{++}$ are the corresponding probabilities for two independent draws from the old and new versions, respectively. The comparison groups actions by their meaning and uses pairs of runs with different random seeds.

In the example, the old version’s within-version disagreement is $2\times0.8\times0.2=0.32$. The new version’s is $2\times0.5\times0.5=0.50$. Cross-version disagreement is $0.8\times0.5+0.2\times0.5=0.50$.

$$
S(x)=50\%-\frac{32\%+50\%}{2}=9\%
$$

The adjusted decision difference is **9 percentage points**. This figure measures a shift in choices. It establishes neither an increase in failure rate nor which path is preferable. Assessing harm requires examining task outcomes.

#### 5.3.4 RQ3b. Do the changes affect the task?

Consider 100 equally weighted pairs of runs. Each final state is independently assessed against the same completion criteria. If the harness aborts a run, the study retains it and judges the task against those criteria. Otherwise, the most serious failures could disappear from the analysis.

| Before generalization | After generalization | Pairs of runs |
|---|---|---:|
| Success | Success | 70 |
| Success | Failure | 10 |
| Failure | Success | 10 |
| Failure | Failure | 10 |

Each version succeeds 80 times. Ten pairs change from failure to success and ten from success to failure. These changes cancel out in the average completion rate.

Let $I$ denote the improvement rate and $R$ the regression rate, each calculated over all pairs with assessable outcomes. The net change in completion rate and the fraction of pairs whose outcome changes are given by the following expressions.

$$
\Delta_{\mathrm{task}}=I-R
$$

$$
F_{\mathrm{task}}=I+R
$$

| Measure | Interpretation | Illustrative value |
|---|---|---:|
| $I$ | Improvement rate | 10% |
| $R$ | Regression rate | 10% |
| $\Delta_{\mathrm{task}}$ | Net change in completion rate | 0 percentage points |
| $F_{\mathrm{task}}$ | Fraction of pairs whose outcome changes | 20% |

**The net change is zero, yet outcomes differ in 20% of the pairs.** Sampling variability and the way runs are paired can affect this fraction. The task analysis pairs runs by matching seed identifiers, reports variation across repeated runs within each version and checks whether alternative pairings change the conclusions.

#### 5.3.5 Comparing local behavior with task outcomes

| Local behavior | Task outcome | Interpretation |
|---|---|---|
| Meets the requirement | Success | The task completes as expected. |
| Meets the requirement | Deterioration | Local tests may miss a change in model behavior. |
| Regresses | Success | The model may have recovered through additional actions. |
| Regresses | Failure | Trace whether the local fault caused the task to fail. |

The second and third rows show why autonomous decisions matter. Even when both versions pass local checks, the model may more often choose actions that hurt task performance. Conversely, the model may complete the task through extra work after the harness discards a valid call. Evaluation should record completion, premature stops, repeated calls, extra steps and recovery cost.

<a id="sec-6"></a>

## 6. RQ4. How can repair scope guide regression test selection?

### 6.1 Trigger changes and regression risk

**The hypothesis is that inputs whose trigger status changes are more likely to expose regressions.** For a fixed repair action, 1 means that the action runs and 0 means that it does not. This gives four groups of inputs.

| G− | G+ | Group | Interpretation |
|---:|---:|---|---|
| 0 | 1 | Newly triggered | Only the new version performs the repair. |
| 1 | 0 | No longer triggered | Only the old version performs the repair. |
| 1 | 1 | Triggered in both | Both versions perform the repair. |
| 0 | 0 | Triggered in neither | Neither version performs the repair. |

Trigger status and test outcome are separate variables. Many regressions could arise in the group that triggers the repair in both versions, particularly when developers change the action itself or omit a companion step. For each group, calculate the regression rate over inputs that passed on G− and have an assessable outcome on G+. Report the group size alongside the rate.

### 6.2 Pairing similar inputs

| Test | Input | Purpose |
|---|---|---|
| T1 | One complete call | Establish a valid control case. |
| T2 | The same call plus an empty slot | Check whether the new rule rejects a valid call. |
| T3 | A call with arguments but no name | Check whether the rule handles a genuinely incomplete call. |
| T4 | Arguments arrive first and the name arrives later | Check when the harness makes its decision. |

T1 and T2 differ only in the presence of an empty slot. If both pass on the old version and only T2 fails on the new one, the comparison points to the handling of that slot. T3 tests the intended repair. T4 checks whether the program rejects the call prematurely, before its name arrives.

Pairing can expose boundary cases and help explain failures. Each pair also consumes two test slots, so any benefit must be evaluated under the same execution budget as competing strategies.

### 6.3 Four ranking strategies and the primary baseline

| Strategy | Selection rule |
|---|---|
| Random | Select inputs at random. |
| Diversity-based | Prioritize distinct inputs, paths and states. |
| Change & Contract | Assess risk directly from the code change and the behavioral requirements. |
| Repair Scope | Predict how the trigger changes across versions, then select similar inputs for comparison. |

All strategies share a candidate pool and use only information available at merge time. Later bug reports, corrective patches and regression tests may support evaluation and verification. They must remain hidden when ranking candidates for held-out events.

**Change & Contract** is the primary baseline. It already has access to the code change and the behavioral requirements. Comparing against it tests how much value explicit scope analysis adds. An advantage over random ordering alone would leave that question open.

### 6.4 First detection, Hit@8 and Recall@8

Suppose a single generalization yields 32 candidate tests, of which the first round can execute only eight. The following rankings are illustrative.

| Ranking strategy | Rank of first confirmed regression | Hit@8 |
|---|---:|---:|
| Random | 17 | 0 |
| Diversity | 11 | 0 |
| Change & Contract | 9 | 0 |
| Repair Scope | 4 | 1 |

A confirmed local regression requires the same input to pass on G− and fail on G+ under one requirement, with a repeat run confirming the result. Hit@8 records whether at least one of the first eight tests exposes a confirmed regression. Aggregating this indicator across events and candidate pools allows comparison of early detection rates.

If four tests in the full pool expose regressions and the first eight contain one of those four tests, the two measures are

$$
\mathrm{Hit@8}=1
$$

$$
\mathrm{Recall@8}=\frac{1}{4}=25\%
$$

Hit@8 asks whether the ranking finds any regression early. Recall@8 measures the share of known regression-exposing inputs found within the budget. When the pool contains no confirmed regression, Hit@8 is 0 and Recall@8 is undefined.

### 6.5 Testing assumptions within a trigger group

Gemini CLI [#20801](https://github.com/google-gemini/gemini-cli/pull/20801) extended the use of prefixes in tool names. Consider a tool whose original short name was valid and unique. Hold the tool name and call position fixed while varying the service name.

| Input | Trigger change | Expected check |
|---|---|---|
| `my-server` + `edit` | 0 → 1 | The resulting name is valid. |
| `My Server` + `edit` | 0 → 1 | The space may make the resulting name invalid. |

Both inputs move from 0 to 1. Scope change alone cannot distinguish their risks. The full name must still satisfy the interface’s character and length constraints after the prefix is added. Tests should check whether this premise of the original repair holds in the new setting and rule out failures that already occurred in the old version because of name collisions.

<a id="sec-7"></a>

## 7. Two pilot experiments and their computational budget

### 7.1 What each pilot tests

| Comparison | Qwen Code #6754 | Gemini CLI #28407 |
|---|---|---|
| Change | Extends retries to more anomalous replies | Extends merging to more adjacent messages |
| Main risk | The harness discards a valid tool call. | The layout of the information reaching the model changes. |
| First check | Can the local behavior be reproduced? | Can the model’s autonomous decisions be compared? |
| Primary questions | RQ1 and RQ2 | RQ3 |
| GPU demand | Low for initial local verification | Higher for repeated comparisons of autonomous decisions |

The two pilots should run in parallel. Qwen Code #6754 tests whether the project history supports a reproducible local regression. Gemini CLI #28407 tests whether both versions can deliver valid messages and leave the model a meaningful choice.

**Discarding the current reply can still leave the model another opportunity to act.** The faulty input in #6754 is ineligible for RQ3a because discarding a valid call already violates the local contract. The mechanism may initiate a retry. RQ3b can still examine whether the model recovers and how many extra steps recovery takes.

For #28407, the first step is to establish that both message layouts reach the model. If one request is rejected because of a formatting or signature error, the comparison can establish whether the task can continue. The missing reply provides no evidence of what the model would have chosen.

### 7.2 GPU and local execution budgets

| Experiment | Illustrative workload |
|---|---:|
| Controlled closed-loop continuations | 96 trajectories |
| Free runs from the start of the task | 48 trajectories |
| Total for the basic model experiments | 144 trajectories |
| Local executions of a single version | 2,304 executions |
| Additional closed-loop comparison of ranking strategies | Up to 288 or 864 trajectories |

The estimates use the following assumptions.

- **Controlled continuations.** Three events × four tasks × two valid layouts × two versions × two independent repetitions yield 96 trajectories.
- **Free runs.** Starting from the beginning of each task removes the separate branches for the two layouts. The resulting 48 trajectories bring the total for the two basic experiments to 144.
- **Local executions.** Twelve development events × three generation seeds × up to 32 inputs per pool × two versions yield at most 2,304 executions. All ranking strategies share the results.
- **Additional closed-loop comparison.** Take the union of the first eight inputs from three rankings. The first uses the code change and contract, the second uses repair scope, and the third adds predicted feedback to repair scope. After deduplication, each pool contains at most 24 selected inputs. Three events × one pool per event × 24 inputs × two versions × two repetitions yield at most 288 trajectories. Using three pools per event raises the ceiling to 864. These are alternative budgets.

A local execution of one version and a model trajectory are different units of work. A trajectory may involve several model calls. These estimates serve only to assess feasibility. The full study should use the variability observed in the pilot to determine sample sizes and repetition counts. Two repetitions per version can check the procedure but provide little precision for estimating small changes in decision probabilities.

<a id="sec-8"></a>

## 8. Related work and the proposed contribution

### 8.1 Comparison with seven lines of work

| Prior work | Existing focus | Question pursued in this study |
|---|---|---|
| Code Clone Evolution | How similar code fragments evolve | In which scenarios does the same repair actually run? |
| LASE | Learning generalized edits from examples | What happens to behavior after maintainers extend a fix? |
| Supplementary Patches | Why existing fixes need further changes | Which follow-up changes can be linked to a specific generalization? |
| HarnessTester | Behavioral contracts and test generation for agent harnesses | Which valid scenarios violate an existing requirement across the generalization? |
| Chronicle | Checking program behavior by replaying trajectories | How does the same model act after receiving different harness feedback? |
| Testora | Using change intent to identify behavioral regressions | Does explicit scope analysis improve test selection? |
| CASPER | Prioritizing tests under a limited budget | Can changes in repair scope guide the ranking of candidate inputs? |

### 8.2 Evidence needed to support a claim of novelty

Prior work has examined the costs of generalization, incomplete repairs caused by incorrect conditions and the use of language models in regression testing. Each of these findings has precedent. A claim of novelty would require more than showing that generalization can introduce errors, that trigger conditions can be wrong or that language models can assist testing.

The stronger contribution would be to establish a verifiable connection across **a single real generalization event**. Identify which repair the maintainers reused, measure the change in its trigger set, isolate the cause of any local regression, observe how the model acts under different feedback and test whether these observations improve selection under a fixed budget. Each step needs independent evidence. The design must also allow for the possibility that one or more steps have no measurable effect.

<a id="sec-9"></a>

## 9. Strength of evidence for seven historical cases

### 9.1 Provisional assessments based on project records

The table retains the provisional assessments in Appendix B.6 of the research proposal. The grades describe how strongly public project records support a causal explanation. Independent reproduction remains pending.

| Case | Provisional grade assigned to the project evidence |
|---|---|
| Qwen Code #6754 | Mechanism attribution |
| Qwen Code #7039 | Mechanism attribution |
| Gemini CLI #28509 | Mechanism attribution |
| Gemini CLI #28407 | Mechanism attribution |
| Codex #9393 | Mechanism attribution |
| OpenCode #26819 | Merge-level difference |
| Gemini CLI #20801 | Merge-level difference |

Three cases supplement the four in Section 3. In Codex [#9393](https://github.com/openai/codex/pull/9393), filename autocompletion cleared the position records needed to restore pasted content. The submitted message could contain only the placeholder. OpenCode [#26819](https://github.com/anomalyco/opencode/pull/26819) involved sending a parameter supported by one proxy to other interfaces. For Gemini CLI [#20801](https://github.com/google-gemini/gemini-cli/pull/20801), the comparison must exclude name collisions that already caused failures in the old version.

The mechanism grade for Gemini CLI #28407 applies specifically to the missing signature and the rejected request. The off-topic reply in Section 3.4 is a separate observation and requires its own evidence.

### 9.2 Project attribution and independent verification

| Evidence | Meaning |
|---|---|
| Project-reported attribution | Project developers explicitly identify the cause. |
| Experimentally verified attribution | Researchers independently verify the explanation by comparing versions and isolating the mechanism. |

**Under the study’s own criteria, the available evidence is insufficient to count the five reported mechanisms as independently verified.** These cases rely primarily on developer accounts, rollback records and corrective tests. They are strong candidates. Independent verification requires all four of the following checks for each case.

1. Compare the versions immediately before and after the generalizing merge.
2. Reproduce the behavioral difference with the same input in comparable environments.
3. Judge correctness against an independent behavioral contract.
4. Isolate the generalized logic to rule out other changes in the same merge.

The five candidates support the motivation for the study. The ratio of five to seven provides neither an independent reproduction rate nor an estimate of how often patch generalization causes regressions in the wider population.

<a id="sec-10"></a>

## 10. Independent assessment of the study design

### 10.1 Four strengths

1. **A well-defined unit of analysis.** A maintainer’s decision to apply an existing fix in a new setting provides a traceable starting point and a pair of versions to compare.
2. **A distinction between intent and observed behavior.** Recording the generalizing edit and the actual trigger set separately can reveal discrepancies between the coverage maintainers intended and what the program does.
3. **Observable consequences of autonomous decisions.** A model may amplify a program fault or compensate for it through extra calls. Local checks and final task evaluation each capture only part of this behavior.
4. **A method that can be evaluated directly.** A shared candidate pool, equal budgets and independent acceptance criteria support a fair comparison. A finding of little or no benefit would still be informative.

### 10.2 Three main risks

#### Risk 1. Patch generalization and autonomous decisions could become separate studies

| Research direction A | Research direction B |
|---|---|
| Patch generalization | Autonomous decision-making by the LLM |
| Changes in repair scope | Changes in the information visible to the model |
| Local program regressions | Subsequent actions and task outcomes |
| Regression test prioritization | Closed-loop experiments |

This risk deserves the earliest attention. If RQ4 improves only local detection and the observations from RQ3 never change the rankings or the conclusions, the empirical connection between the two directions will be weak. A direct comparison would rank tests using repair scope alone and then add predicted feedback. Do the first eight selections change? If so, do the new selections expose task failures, extra recovery work or repeated calls earlier?

#### Risk 2. Too few events may support comparisons of autonomous decisions

Many failures involve rejected requests, discarded calls, missing fields or lost input. Deterministic checks can identify such faults. A comparison of the model’s choices under two valid forms of feedback requires further conditions.

- Both versions pass the local checks.
- Both versions can continue, and both requests reach the model.
- The information visible to the model differs in a meaningful way.
- The model has several plausible actions available.
- An independent check can determine whether the final task is complete.

The pilot should record how many events enter each screening stage and why some are excluded. If few qualify, the study should limit how far it generalizes claims about autonomous decisions while continuing to report interruptions and recoveries in other events.

#### Risk 3. Explicit scope analysis may add little value

Code differences, behavioral contracts, coverage and input diversity already provide information about risk. If a scope-based strategy performs much like a direct analysis of changes and contracts, the claim for the proposed testing method should be narrower. The empirical findings for RQ1 through RQ3 can still be assessed on their own evidence.

<a id="sec-11"></a>

## 11. Experimental priorities and decision criteria

| Priority | Experiment | Primary purpose |
|---|---|---|
| P0 | Reproduce Qwen Code #6754 | Establish whether the change in behavior across the generalization can be reconstructed accurately. |
| P0 | Reproduce Gemini CLI #28407 | Establish whether both versions can pass local checks and support a controlled comparison of autonomous decisions. |
| P1 | Conduct an initial comparison of test rankings | Assess whether repair scope adds value to test selection. |

The two P0 experiments address independent reproduction of a historical failure and the model’s opportunity to act under different but valid forms of feedback. The P1 experiment tests whether scope information improves on a strong baseline and whether any gain justifies the additional cost of analysis and execution.

<a id="sec-12"></a>

## 12. Conclusion

This study examines how generalizing existing patches in LLM coding agents changes the effective scope of a repair, introduces regressions and influences autonomous decisions. It asks whether these changes can guide more effective regression testing.

Project cases support the motivation. The central empirical question is **whether patch generalization, autonomous decision-making and regression testing can be connected through observable evidence**. If information about the feedback a model receives changes test priorities and helps uncover harm to task performance earlier, the evidence would support an independent role for agent behavior in test selection. If the additional benefit is small, the conclusions should focus on the scope changes and regression mechanisms that researchers can independently reproduce.
