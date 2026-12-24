# Step 3 codebook decisions (Sang, 2026-12-22)

Settled on the 46 priority-1 cases of the Step 3 golden set. They apply to human review and to model labellers; add them to the Step 3 prompt before the full run.

- **S1. Edge cases that leave.** A scenario that leaves the set makes the scope `bidirectional` only if it is a real use case of A's repair. A new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count; such a change stays `expanded`.
- **S2. When the scope is `unknown`** (revised 2026-12-22, replaces the first S2 and K1's narrowing). The scope is `unknown` when the event is hard to code: the code shown cannot settle whether situations enter or leave, in the reviewer's judgement, even if the repository might. Otherwise the scope is decided, using the repository where needed.
- **S3. Which repair action.** When A's lines hold several behaviours, or B changes the form of the action, the repair action is the behaviour in A's lines that B actually changed.
- **S4. New or moved call sites.** If B makes the repair run in a situation where it did not run before (a new call site with the same condition), the scope is `expanded`. If the code only moved and runs in the same situations, it is `preserved`.
- **S5. The action does more, the trigger is the same.** Scope is about when the action runs: same trigger means `preserved`, even if the action now affects more inputs.
- **S6. No runtime condition.** If the repair runs on every call path, location is where the action is wired in, and every basis category is `no`.

## Convention decisions after the golden review (Sang, 2026-12-22; see `002_generalization_candidates/golden_step3/convention_conflicts.md`)

- **K1.** Golden labels describe what the change really does, using any code from the repository where it settles the scope; events that stay hard to code from the code shown are `unknown` (S2 as revised).
- **K2.** Under S1, oversized values and malformed syntax count as degenerate input, like empty, whitespace-only and null values.
- **K3.** Strict S5: if the trigger is unchanged, the scope is `preserved`, even if the action now covers more each time it runs.
- **K4 (withdrawn 2026-12-22).** The repair action follows S3 as originally decided: the behaviour in A's lines that B changed.

## Rules for the uncertain items of the full run (Sang, 2026-12-23)

Settled on the recurring patterns where DeepSeek's three runs disagreed on the 596 non-golden events (762 of the 994 uncertain category decisions were run-to-run yes/no flips).

Scope
- **R1. New situation stated in the PR text.** When the PR text states that the repair now also runs in a new situation and the code shown is consistent with it (the helper is exported, imported or called there) but the new call site is cut from the input, the situation counts as entered (`expanded` or `bidirectional`), not `unknown`. Follows K1; `unknown` (S2) stays for cases that cannot be settled.
- **R2. What "leaving" means.** A situation leaves only if the repair action ran for it at G− and no longer runs at G+. Behaviour that changes in another branch (a different error path, a different return) does not count. Follows S5 and S1.
- **R3. Deliberate exceptions.** When B excludes real (non-degenerate) values from the repair on purpose (an allowlist, an exemption, a narrower match), those values leave: `contracted` or `bidirectional`. Only degenerate input is exempt (S1, K2).

Trigger location
- **R4. Function that checks and acts.** When a named function both contains the check and performs the repair action, the location is "Same function as action". "Separate predicate helper" applies only when a helper returns a decision (or which way to go) and other code performs the action. Follows taxonomy definitions 1 and 3; replaces the prompt line "if the rule is written inside a separately named helper, the location is Separate predicate helper".
- **R5. Check hidden inside a function whose body is not shown.** When the function's name states the condition (e.g. `updateSystemInstructionIfInitialized`), infer the check from the name and code its location by what that function does (performs the action: "Same function as action"; returns a decision: "Separate predicate helper"). Follows K1.
- **R6. Which caller guards count.** A caller's check is on the decision path only if B changed or added it, or if it excludes a real use case of the repair. Guards that only skip empty, null or missing values do not count (same line as S1, K2 and the prompt's defensive-check exclusion). Applies to basis as well.
- **R7. Caller passes a flag that the action code tests.** "Upstream parameter-passing code" (plus "Same function as action" where the test sits). "Caller invoking action implementation" only when the caller has its own `if` deciding whether to call the action, or chooses which implementation to install. Follows taxonomy definitions 2 and 5.

Trigger basis
- **R8. Field of an options or params object passed by the caller.** "Caller-supplied flags and options", even when the value is packed in an object; not "Object structure and shape".
- **R9. `obj[key] !== undefined` and similar.** A variable key in a collection or map (`map[id]`, `find`, `get`) is "Parse or lookup outcome"; a fixed field name on a message or event is "Object structure and shape"; a field of a settings or configuration object takes the source's category ("Configured settings and flags").

Second list (Sang, 2026-12-23)

Scope
- **R10. B deletes A's repair with no replacement.** `contracted`: every situation leaves and none enters (follows R2). The event stays in the data (Step 1 accepted it).
- **R11. Condition delegated to an imported helper whose body is not shown, and whose name does not say which cases it covers.** Use the PR text: a move, extraction or sharing is `preserved` (S4); added patterns or cases are `expanded` (R1); with no such statement, `unknown` (S2). Counterpart of R1 and R5.

Trigger location
- **R12. Data-driven decisions.** "Declarative rules or prompt text" applies when the situations are listed in data (a catalog, table, pattern list, rule or prompt file) that B added, changed, or newly made the decision source. An unchanged constant that is only read is not declarative.
- **R13. Error-classification layer.** When shown code assigns the error type (or status) that decides which real failures the retry or recovery handles, "Separate error-classification layer" applies, plus "Same function as action" for the catch-and-recover site (follows taxonomy definition 4 and R6).

Trigger basis
- **R14. Checks on conversation messages.** A test of a message's role, part type or content kind, including scanning history for a kind (`hasToolCalls(messages)`), is "Object structure and shape". "Runtime entity state" is for the status of entities: pending, in-flight, liveness, queue contents, session identity, schedules.
- **R15. Lexical test on a configured value.** The source wins: "Configured settings and flags", not "Input text syntactic patterns" (same reasoning as the model-name and error-message boundary rules).
- **R16. Object fields used as flags.** A field set once from constructor or creation options is "Caller-supplied flags and options" (as R8); a field that changes while the program runs (status, mode switches, buffering flags) is "Runtime entity state".

During the review batches (Sang, 2026-12-23)
- **R17. New kind of input handled, same trigger.** When the trigger is unchanged but the action now repairs a kind of input that went wrong before B (a content type it dropped, a name form it did not sanitize, a list value it did not map, nested schemas it did not type), that kind has entered: `expanded` (boundary pattern 1). If the action only does more work on inputs it already repaired, the scope stays `preserved` (S5/K3).
- **R18. Changed default or numeric limit.** When B changes a default value or a numeric limit so that some real, realistic values no longer trigger the action (a raised cap, a new default switch), those values have left: `contracted` or `bidirectional` (as the prompt's configuration-switch rule and R3).

Location and basis conventions (Sang, 2026-12-24); R19 is recorded below.
- **R20. `if (helper())` at the action site** (settles K5). When the rule B changed lives in a helper and the action's function only tests the helper's result in a one-line `if`, "Same function as action" does not apply, unless that function has a check of its own that excludes real situations or B changed that `if`. (R4 still applies to a function that checks and acts.)
- **R21. Single regex constant.** A named regex or pattern string that B added or changed and that lists the situations of the repair is "Declarative rules or prompt text" (prompt's "pattern string", R12).
- **R22. Tests on file paths.** A regex, suffix, extension or basename test on a file path is "Filesystem existence, contents, paths", not "Input text syntactic patterns" (the source decides, as R15).
- **R23. Boolean error predicates.** A function that only returns true/false about an error (`isNotFound`, `isTerminalSessionHttpError`) is "Separate predicate helper". "Separate error-classification layer" is for code that assigns an error type or status that other code acts on (R13).
- **R24. `catch` around a failed read or parse.** The information is the failure itself: "Parse or lookup outcome" (or "Filesystem existence, contents, paths" for a missing file). "Errors, HTTP, network properties" only when the error's class, code or message is tested.
- **R25. Flags backed by environment variables.** A flag whose value comes from an environment variable is "Environment variables and platform", not "Configured settings and flags" (the source decides).
- **R26. Regex or list that B only moved.** A named regex or list that B moved with unchanged entries is "Declarative rules or prompt text" only if, after B, it decides a situation it did not decide before (a new caller or bundle reads it); a pure move is not declarative (R12 line). (Accepted 2026-12-24 with the Declarative batch, whose moved-pattern items followed this reading.)
- **R19. Which side is the repair action** (Sang, 2026-12-24). When A added an exception, a skip, an omission or a pass-through to fix the bug, the repair action is that behaviour A added (its purpose), so more inputs being skipped, excluded or passed through is `expanded` (boundary pattern 6). This is the reading K4 proposed; it matches the golden labels of the five K4 events, which were never changed.
