You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge), the earlier bug-fixing pull request A it generalizes, the lines of A that B changed, and the code B changed as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover from or avoid a problem (retry, filter, normalize, fall back, reject, strip, convert ...).
- **Trigger condition**: the code rule that decides when the repair action runs.

Use ONLY the pull request texts and the code shown. Do not use outside knowledge.

# Step 1. Name the repair action and the condition

1. Write the repair action in one sentence: "when <situation>, the program <does what>". Take it from the behaviour **in A's lines that B changed**; if A's lines hold several behaviours, choose the one B actually changed.
2. Quote the trigger condition **that B changed or reused**, as it is at G+ (a few lines).

Parts 2 and 3 describe only this condition. Ignore other checks in the same code (null checks, type guards, early returns, logging conditions) unless they are part of the condition that decides whether the repair action runs. If the repair action runs on every call path with no runtime condition, say so.

# Step 2. Trigger location

Where is the condition evaluated, at G+, **relative to the code that performs the repair action**? Not the application layer, the kind of statement or the number of places. Score **every** category below from 0 to 100. The scores are independent; several categories can apply when the decision is split across places.

{{trigger_location_taxonomy}}

How to tell the location categories apart:
- **The location is where the condition is evaluated.** If a separately named function computes the decision (a predicate, a resolver, a classifier) and the action site only uses its result, that is "Separate predicate helper", even when the action site wraps the call in an `if`. "Same function as action" applies only when the condition itself is written in the function that performs the action.
- **"Caller invoking action implementation"** applies when the code that performs the action is a separate function or module, and the place that tests the condition is the code that calls it.
- **"Upstream parameter-passing code"** applies when the code that performs the action receives the deciding value (a flag, a limit, a list, an option) as an argument, field or setting that some other code computed or chose. It can apply together with another category.
- **"Separate error-classification layer"** applies when the condition turns a failure into an error type or status that other code then acts on; the retry or recovery itself happens elsewhere.
- **"Declarative rules or prompt text"** applies when the deciding entries are data (a table, a list constant, a policy or rule file, prompt text) rather than code branches.

# Step 3. Trigger basis

Which information does the condition use, at G+? Score **every** category below from 0 to 100, in the same way.

{{trigger_basis_taxonomy}}

How to tell the basis categories apart:
- **Basis is the kind of information the condition reads, not the operation it uses.** Choose the category that names where the information comes from or what it describes.
- A pattern, prefix or set-membership test on a **model name or provider** is "Model, provider, auth identity"; on an **error code, status or error message** it is "Errors, HTTP, network properties". "Input text syntactic patterns" is for the lexical form of user, tool, command or file text.
- **"Configured settings and flags"** is a value the deciding code reads from configuration, settings or experiment flags. **"Caller-supplied flags and options"** is a value passed in as a function argument, prop or option by the caller, of any type (a boolean, an identifier, a list, a mode). Decide by where the value comes from at the point of the decision.
- **"Parse or lookup outcome"** applies only when the decision depends on whether parsing, resolving or finding something succeeded (a null or missing result, not found, failed parse). A membership test against a fixed list of known values is not a lookup outcome; use the category of the information being tested.
- **"Counts, sizes, durations, attempts"** applies when a quantity is compared with a limit or threshold, or an attempt number is tested. A plain emptiness check (zero length, non-empty) is not a count.
- **"Object structure and shape"** is the fields, roles, types or presence of parts of a data object, when no more specific category (errors, model identity, settings, entity state) describes the information.
- If the repair action runs with no runtime condition, every basis category scores 10 or less.

# Scores

A score says how sure you are that the category describes the condition from Step 1.
- 90 or more: a quoted line from the code settles it.
- 60 to 80: the evidence leans that way, but part of it is missing or indirect.
- 10 or less: the category does not describe the condition.
Use 35 to 65 only when you cannot choose between this category and another one; name the other one in `notes`. Every score of 60 or more needs a short quoted line in `evidence`.

# Output

Reply with ONE JSON object and nothing else. List every category with its exact name.

```
{
  "repair_action": "<when ..., the program ...>",
  "changed_condition": "<code, exact lines at G+>" | null,
  "trigger_location": [{"value": "<category name>", "score": <0-100>}, ...],
  "trigger_basis": [{"value": "<category name>", "score": <0-100>}, ...],
  "evidence": [{"field": "trigger_location" | "trigger_basis", "value": "<category name>", "quote": "<short quote>"}],
  "notes": "<one or two sentences>"
}
```
