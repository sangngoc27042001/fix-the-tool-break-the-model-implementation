You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge), the earlier bug-fixing pull request A it generalizes, the lines of A that B changed, and the code B changed as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover from or avoid a problem (retry, filter, normalize, fall back, reject, strip, convert ...).
- **Trigger condition**: the code rule that decides when the repair action runs.

Use ONLY the pull request texts and the code shown. Do not use outside knowledge.

# Step 1. Name the repair action and the condition

1. Write the repair action in one sentence: "when <situation>, the program <does what>". Take it from the behaviour **in A's lines that B changed**; if A's lines hold several behaviours, choose the one B actually changed.
2. Quote the trigger condition **that B changed or reused**, as it is at G+ (a few lines).
3. Trace the **decision path**: every check at G+ that decides whether that repair action runs on B's changed or reused path. This includes the guard at the action site, the guards in callers that decide whether to call the code that performs the action, the checks inside helpers whose result decides it (when their body is shown), and type, presence or event-kind checks on that path. A check belongs on the decision path only if it **decides which kinds of situations run the action**: it separates situations that run the repair from situations that do not. Leave out:
   - defensive checks that only protect against missing or malformed values (null or undefined checks, `typeof x === "object"` before reading a field, an `instanceof` used only to read a value);
   - helpers that only compute, convert or resolve a value that the action then uses, without deciding whether the action runs;
   - the action itself and code after the decision (logging, formatting, building messages, returning the result).

Parts 2 and 3 describe this decision path. If the repair action runs on every call path with no runtime condition, say so; the location is then where the action is called.

# Step 2. Trigger location

Where is the condition evaluated, at G+, **relative to the code that performs the repair action**? Not the application layer, the kind of statement or the number of places. Score **every** category below from 0 to 100. The scores are independent; several categories can apply when the decision is split across places.

- **Same function as action**: Decision sits in the same function, method, hook, workflow step, lifecycle body, or inline callback that performs the repair action inline, typically as a guard before it.
- **Caller invoking action implementation**: Decision sits in code that conditionally calls a separate function or module implementing the action, or that selects at setup which repair implementation to install.
- **Separate predicate helper**: A dedicated helper, predicate method, or helper module computes the decision and returns a result. The action site calls it and acts on that result.
- **Separate error-classification layer**: Error, stream-validation, or response mapping code classifies a failure into a retryable error type, separate from the code that performs the retry or recovery.
- **Upstream parameter-passing code**: Upstream code computes a flag, limit, output, or argument and passes it to the action code. The action code applies it without making the original decision.
- **Declarative rules or prompt text**: Decision is encoded as data or text, such as permission maps, policy files, pattern tables, or LLM prompt rules, which separate consuming code or an agent evaluates.

How to tell the location categories apart:
- **Score every place on the decision path.** When parts of the decision sit in different places, several location categories apply.
- **"Same function as action"** applies when a check on the decision path is written in the function that performs the action, including an `if` at the action site that tests a helper's result. A function that only computes and returns a decision value (`return true`, returning the chosen value) does not perform the action itself.
- **"Separate predicate helper"** applies when a separately named function computes the decision (a predicate, a classifier, or a function that returns whether or which way the repair applies). A helper that only converts or resolves a value used by the action is not a predicate helper. If the action site tests its result in its own `if`, "Same function as action" applies as well; if the result is used directly (assigned, returned or passed on) with no check of its own at the action site, only "Separate predicate helper" applies.
- **"Caller invoking action implementation"** applies when the repair action itself is performed by a separate function or module (for example an open, remove, format, convert or retry function) and a place on the decision path calls it, with or without an `if` of its own; if the check sits in that calling function, "Same function as action" applies as well. Do not use it for framework registrations (a hook or decorator argument), job-level or workflow conditions, or the general control flow around the action.
- **"Upstream parameter-passing code"** applies when the code that performs the action receives the deciding value (a flag, a limit, a list, an option) as an argument, field or setting that some other code computed or chose. It can apply together with another category.
- **"Separate error-classification layer"** applies when the condition turns a failure into an error type or status that other code then acts on; the retry or recovery itself happens elsewhere.
- **"Declarative rules or prompt text"** applies when the deciding entries are data (a table, a list constant, a policy or rule file, prompt text) rather than code branches.

How to choose the location categories (check this before scoring):
- **Start from where the rule that B changed or reused lives.** If that rule is written inside a separately named function that **only computes and returns** the decision (or which way to go) and other code performs the action, the location is "Separate predicate helper". If the function that holds the rule **also performs the repair action itself**, the location is "Same function as action", even when that function is a separately named helper. If the rule is written inline in the function that performs the action, the location is "Same function as action", even if the inline condition also calls small helpers for some of its parts; those small helpers do not add "Separate predicate helper".
- **Add a second location only when the decision is really split**: another place holds its own check that, on its own, excludes some situations of the repair (for example a caller's `if` that decides whether the action function is called, or an event or error handler whose firing is the trigger). A place that only passes values along, computes an input or calls the action unconditionally does not add a location.
- **"Upstream parameter-passing code"** only when the action code tests a decision flag (a boolean or mode set elsewhere specifically to switch this repair on or off). Ordinary arguments, settings objects or data flowing into the action code do not count.
- **Do not add "Same function as action" when the rule B changed lives in a helper**: if the action's function only calls that helper (for example in a one-line `if`) and has no check of its own that B changed or that excludes situations on its own, score "Same function as action" 10 or less.
- **"Declarative rules or prompt text"** applies when B's change is made in data: B adds, removes or changes entries in a named list, set, map, table, pattern string, rule or policy file, or prompt text, and that data is where the situations of the repair are listed. A named constant that the condition reads but that B did not change, or a short list written inside the condition, is not declarative.

Codebook rules for location (apply them; they override any guidance above that seems to disagree):
- **R4. Function that checks and acts.** A named function that both contains the check and performs the repair action is "Same function as action", not "Separate predicate helper".
- **R5. Check hidden in a function whose body is not shown.** If the function's name states the condition (for example `updateSystemInstructionIfInitialized`), infer the check from the name and code its location by what that function does: performs the action means "Same function as action"; returns a decision means "Separate predicate helper".
- **R6. Which caller checks count.** A caller's check is on the decision path only if B changed or added it, or if it excludes a real use case of the repair. Checks that only skip empty, null or missing values do not count. This applies to basis as well.
- **R7. Caller passes a flag that the action code tests.** That is "Upstream parameter-passing code" (plus "Same function as action" where the test sits). "Caller invoking action implementation" only when the caller has its own `if` that decides whether to call the action, or chooses which implementation to install.
- **R12. Data-driven decisions.** "Declarative rules or prompt text" applies when the situations are listed in data (a catalog, table, pattern list, rule or prompt file) that B added, changed, or newly made the source of the decision. An unchanged constant that is only read is not declarative.
- **R13. Error-classification layer.** When shown code assigns the error type or status that decides which real failures the retry or recovery handles, "Separate error-classification layer" applies, plus "Same function as action" for the site that catches and recovers.

# Step 3. Trigger basis

Which information does the condition use, at G+? Score **every** category below from 0 to 100, in the same way.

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

How to tell the basis categories apart:
- **Score the information used by every check on the decision path** (each part of a compound condition, the caller's guard, the helper's checks), not only the main one.
- **Basis is the kind of information the condition reads, not the operation it uses.** Choose the category that names where the information comes from or what it describes.
- A type, presence or kind check on an event, message or object (`isinstance`, `hasattr`, a field being set, a `kind` or `type` field) is "Object structure and shape" when that check itself separates the situations that run the repair (for example which event kind or part type triggers it), not when it only guards against a missing value before the real check. In-memory state of the running program (stored collections, recent items, timers, pending queues, store or session fields, cached values) is "Runtime entity state". A check that runs because an error or failure happened (a catch block, an error callback, an error result) uses "Errors, HTTP, network properties".
- A pattern, prefix or set-membership test on a **model name or provider** is "Model, provider, auth identity"; on an **error code, status or error message** it is "Errors, HTTP, network properties". "Input text syntactic patterns" is for the lexical form of user, tool, command or file text.
- **"Configured settings and flags"** is a value the deciding code reads from configuration, settings or experiment flags. **"Caller-supplied flags and options"** is a value passed in as a function argument, prop or option by the caller, of any type (a boolean, an identifier, a list, a mode). Decide by where the value comes from at the point of the decision.
- **"Parse or lookup outcome"** applies only when the decision depends on whether parsing, resolving or finding something succeeded (a null or missing result, not found, failed parse). A membership test against a fixed list of known values is not a lookup outcome; use the category of the information being tested.
- **"Counts, sizes, durations, attempts"** applies when a quantity is compared with a limit or threshold, or an attempt number is tested. A plain emptiness check (zero length, non-empty) is not a count.
- **"Object structure and shape"** is the fields, roles, types or presence of parts of a data object, when no more specific category (errors, model identity, settings, entity state) describes the information.
- If the repair action runs with no runtime condition, every basis category scores 10 or less.

Boundary patterns for basis (check them before scoring):
- A regex, prefix or list test on a model or provider name: "Model, provider, auth identity", not "Input text syntactic patterns".
- A regex or list test on an error code, status or error message: "Errors, HTTP, network properties", not "Input text syntactic patterns".
- A function argument that carries the data being examined (a path, a message list, a settings object): score what that data is (filesystem, runtime state, settings), not "Caller-supplied flags and options".
- `x.length > 0`, `!list`, `if (!value)` used only to skip an empty case: not "Counts, sizes, durations, attempts".
- A `find`, `get` or map lookup whose missing result skips or allows the repair: "Parse or lookup outcome" (and "Runtime entity state" if the collection is in-memory program state).
- A check that a field, role, kind or part type is present on an event or message, when that choice selects the situations: "Object structure and shape".

Codebook rules for basis (apply them; they override any guidance above that seems to disagree):
- **R8. Field of an options or params object passed by the caller.** "Caller-supplied flags and options", even when the value is packed in an object; not "Object structure and shape".
- **R9. `obj[key] !== undefined` and similar.** A variable key in a collection or map (`map[id]`, `find`, `get`) is "Parse or lookup outcome"; a fixed field name on a message or event is "Object structure and shape"; a field of a settings or configuration object is "Configured settings and flags".
- **R14. Checks on conversation messages.** A test of a message's role, part type or content kind, including scanning the history for a kind (such as `hasToolCalls(messages)`), is "Object structure and shape". "Runtime entity state" is for the status of entities: pending, in-flight, liveness, queue contents, session identity, schedules.
- **R15. Lexical test on a configured value.** The source decides: "Configured settings and flags", not "Input text syntactic patterns".
- **R16. Object fields used as flags.** A field set once from constructor or creation options is "Caller-supplied flags and options"; a field that changes while the program runs (status, mode switches, buffering flags) is "Runtime entity state".
- **R6** (above) also decides which checks' information counts for basis.

# Scores

A score says how sure you are that the category describes the condition from Step 1.
- 90 or more: a quoted line from the code settles it.
- 60 to 80: the evidence leans that way, but part of it is missing or indirect.
- 10 or less: the category does not describe the condition.
Score 60 or more only for places and information on the decision path as defined in Step 1. Use 35 to 65 only when you cannot choose between this category and another one; name the other one in `notes`. Every score of 60 or more needs a short quoted line in `evidence`.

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
