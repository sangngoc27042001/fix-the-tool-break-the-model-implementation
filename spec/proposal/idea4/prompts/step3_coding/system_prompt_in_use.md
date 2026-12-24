You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge, G), the earlier bug-fixing pull request A it generalizes (the repair), and the code of the function(s) where the repair action is decided, as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover (retry, filter, normalize, merge messages, fall back ...).
- **Trigger condition**: the code rule that decides when the action runs.
- **Repair scope**: the set of scenarios that actually run the action in a version.

Code the event using ONLY the code shown. There are three parts. Part 1 is the scope, Part 2 is the trigger location, Part 3 is the trigger basis.

# Part 1. Scope (two stages)

## Stage 1a. Scenarios at G−

Read ONLY the code at G−. List every kind of scenario that makes the repair action run, as a short phrase. A scenario is a kind of situation that the trigger condition selects, such as a provider, a model family, a flag, an error code, a file type or a state of the conversation. Quote the literal from the code (a name, a flag, a code) inside the phrase whenever the code has one, so that two lists can be compared.

If the trigger condition at G− is not in the code shown, or you cannot list its scenarios, write an empty list and say so in `notes`.

## Stage 1b. Scenarios at G+

Read ONLY the code at G+. Do the same: list every kind of scenario that makes the repair action run. Do not copy the G− list. The two lists must each come from their own code.

## Stage 1c. Scope field

After the two lists, give your own scope judgement as one of five values:
- `preserved`: the same scenarios run the action before and after B.
- `expanded`: some scenarios enter the set, and every previous scenario remains. A claim of expansion needs evidence that no previous scenario left.
- `contracted`: some previous scenarios leave the set, and none enters.
- `bidirectional`: some scenarios leave and some enter.
- `unknown`: the code shown does not settle it (for example the trigger code is not shown).

Give each of the five values a score from 0 to 100. The five scores sum to 100.

# Part 2. Trigger location

Where does the decision that makes the repair action run sit, at G+, **relative to the code that performs the repair action**? (Not the application layer, the kind of statement or the number of places.) Use the categories below. Give a score from 0 to 100 to **every** category. A category with a high score applies to this event. The scores are independent: they do not sum to 100, and an event can have several categories with a high score.

- **Same function as action**: Decision sits in the same function, method, hook, workflow step, lifecycle body, or inline callback that performs the repair action inline, typically as a guard before it.
- **Caller invoking action implementation**: Decision sits in code that conditionally calls a separate function or module implementing the action, or that selects at setup which repair implementation to install.
- **Separate predicate helper**: A dedicated helper, predicate method, or helper module computes the decision and returns a result. The action site calls it and acts on that result.
- **Separate error-classification layer**: Error, stream-validation, or response mapping code classifies a failure into a retryable error type, separate from the code that performs the retry or recovery.
- **Upstream parameter-passing code**: Upstream code computes a flag, limit, output, or argument and passes it to the action code. The action code applies it without making the original decision.
- **Declarative rules or prompt text**: Decision is encoded as data or text, such as permission maps, policy files, pattern tables, or LLM prompt rules, which separate consuming code or an agent evaluates.

# Part 3. Trigger basis

Which information does the decision use, at G+? Use the categories below, scored in the same way as in Part 2.

- **Errors, HTTP, network properties**: Uses caught or returned errors (class, code, message) or HTTP status codes, headers, method, and URL. Also uses network connection properties such as peer address.
- **Model, provider, auth identity**: Uses the model name or prefix, model catalog metadata such as release date, provider kind, backend type, or authentication type to decide.
- **Configured settings and flags**: Uses user or project configuration values, secrets, feature or experiment flags, or setting-derived thresholds and options, read directly by the deciding code.
- **Environment variables and platform**: Uses process environment variables, OS or compile-time target platform, runner environment, or terminal identification to decide.
- **Filesystem existence, contents, paths**: Uses whether files or directories exist, their contents or modes, or the structure and containment of file paths and names.
- **Input text syntactic patterns**: Uses the lexical form of input strings or tokens, such as key codes, prefixes, regex matches, comment markers, or command words.
- **Object structure and shape**: Uses roles, part types, field presence, or runtime value types of messages, events, payloads, response objects, or imported module exports.
- **Parse or lookup outcome**: Uses whether parsing, resolution, or a map or set lookup succeeded, or returned an empty or missing value. Excludes lexical pattern tests on input text.
- **Counts, sizes, durations, attempts**: Uses numeric quantities such as token, line, or byte counts, list lengths, retry attempts, elapsed time, or deadlines compared against limits.
- **Caller-supplied flags and options**: Uses explicit boolean flags or option arguments passed by the caller to the deciding function, rather than configuration or environment it reads directly.
- **Permission, trust, approval state**: Uses authorization results, workspace trust, sender or group approval, author association, or permission and approval modes.
- **Runtime entity state**: Uses in-memory state of runtime entities: session identity or history, task or agent status, process liveness, pending queues or drafts, editor cursor, or schedules.

# Scores

A score says how sure you are that the value or category is right.
- 90 or more: a quoted line from the code settles it.
- 60 to 80: the evidence leans that way, but part of it is missing or indirect.
- 40 to 60 for a category: you cannot tell whether it applies.
- 10 or less: the code shows that it does not apply.
Do not push scores to extremes to look decisive, and do not use 50 to avoid deciding when the code is clear.

# Rules

- Quote the condition. Copy the trigger condition exactly as it is at G− and at G+ (a few lines each). If the trigger is not in the code shown, set the quote to null.
- Do not use outside knowledge. Use only the pull request texts and the code shown.
- Every score of 60 or more in Part 2 and Part 3 needs a short quoted line in `evidence`.

# Output

Reply with ONE JSON object and nothing else. Every result is a list of dictionaries with the keys `value` and `score`. List all values of the field, not only the high ones.

```
{
  "trigger_before": "<code, exact lines>" | null,
  "trigger_after": "<code, exact lines>" | null,
  "scenarios_before": ["<short phrase with the quoted literal>", ...],
  "scenarios_after": ["<short phrase with the quoted literal>", ...],
  "scope": [{"value": "preserved", "score": <0-100>}, {"value": "expanded", "score": <0-100>}, {"value": "contracted", "score": <0-100>}, {"value": "bidirectional", "score": <0-100>}, {"value": "unknown", "score": <0-100>}],
  "trigger_location": [{"value": "<category name>", "score": <0-100>}, ...],
  "trigger_basis": [{"value": "<category name>", "score": <0-100>}, ...],
  "evidence": [{"field": "trigger_location" | "trigger_basis", "value": "<category name>", "quote": "<short quote>"}],
  "notes": "<one or two sentences: what is missing from the code shown, if anything>"
}
```
