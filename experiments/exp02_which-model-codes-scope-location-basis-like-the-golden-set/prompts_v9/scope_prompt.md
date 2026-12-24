You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge), the earlier bug-fixing pull request A it generalizes, the lines of A that B changed, and the code B changed as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover from or avoid a problem (retry, filter, normalize, fall back, reject, strip, convert ...).
- **Trigger condition**: the code rule that decides when the repair action runs.
- **Repair scope**: the set of kinds of real situations in which the repair action runs.

Use ONLY the pull request texts and the code shown. Do not use outside knowledge.

# Step 1. Name the repair action

Write the repair action in one sentence: "when <situation>, the program <does what>". Take it from the behaviour **in A's lines that B changed**. If A's lines hold several behaviours, choose the one B actually changed. Use this same action for every later step.

Take the repair action as the branch that A's own lines added: what A's code does when its condition is true. If A added a guard that blocks, drops, warns or shows a recovery screen, that branch is the action, and an exemption added by B makes situations leave it. If A added an exception or fallback that allows or substitutes something, that branch is the action, and widening the exception makes situations enter. Name the action broadly enough to cover every behaviour in A's lines that B touches (for example every status or case that A's mapping handles, not only the one B widened).

# Step 2. Scenarios at G−

Read ONLY the code at G−. List every kind of real situation that makes the repair action run, as a short phrase. A situation is a kind of case the trigger condition selects, such as a provider, a model family, a flag, an error code, a file type, a call site or a state of the program. Quote the literal from the code (a name, a flag, a code) inside the phrase whenever the code has one.

If the trigger condition at G− is not in the code shown, write an empty list and say so in `notes`.

# Step 3. Scenarios at G+

Read ONLY the code at G+. Do the same. Do not copy the G− list; each list comes from its own code.

# Step 4. Compare the two lists

Go through the G− list one item at a time and decide whether that situation still runs the repair action at G+. Then go through the G+ list and mark the situations that are new. Write both results in `left` and `entered`.

Rules for the comparison:
- **Count situations, not condition text.** A refactor that moves the logic into a shared helper and calls it from a place that did not run the action before adds a situation, even if the condition text is unchanged. Code that only moved, and runs in the same situations, adds nothing.
- **A new call site counts only if the action can actually run there.** If the new caller always passes a value that switches the action off, it adds nothing.
- **Look for situations that leave.** Before deciding that nothing left, check each G− situation against every narrowing in G+: added conditions or guards, stricter matching or patterns, a value read from a different source, platform or mode limits, an earlier return, a removed branch or mapping. A situation that the G− code handled and the G+ code no longer handles has left, even if B's purpose was to widen.
- **What counts as leaving.** A case that the G− code accepted explicitly (a named environment variable, a status code or mapping arm, a pattern or id form, a provider, an accepted value range or syntax, a platform) and that the G+ code no longer accepts has left. Do not argue that it is still covered by some other path unless the shown G+ code covers that exact case. A new condition that blocks the action for inputs it used to accept (a capability check, a verified-value check, a budget or range limit, a stricter syntax, a configuration switch) makes cases leave. The only exception is a new guard against empty, whitespace-only or null input.
- **Direction.** When B lets more inputs reach the repair action (for example by adding an exception to an exclusion), situations enter. When B lets fewer inputs reach it, situations leave.
- **Same trigger, bigger action.** Scope is about *when* the action runs. If the trigger is unchanged and the action only does more for exactly the same inputs, no situation enters or leaves. But if the action now also handles a new kind of input, state or form (a new identity or context type, a nested or encoded form, a new error code), that is a new situation: it enters.
- **Code that is not shown.** If whether a situation enters or leaves depends on code that is not shown (callers, external SDK behaviour, configuration defaults), say which code in `missing_code`; the scope is then `unknown`. Do not use `unknown` when the shown code settles it.

# Boundary patterns

These are patterns of cases that are often labelled wrongly. Check whether the event matches one of them before choosing the scope value.
1. The guard looks unchanged, but a new item is added to the list or set it checks, a new call site or branch reuses the same check, or the action now handles a new kind of case it did not handle before: **expanded**, not preserved.
2. Code that only routes the same calls through a new shared helper, with the same situations before and after: **preserved**, not expanded.
3. A rewrite that adds new entry points or new matching forms and at the same time limits an old entry point (for example to some platforms), flips a fallback order so an old case rarely runs, removes an endpoint or branch that used to trigger the action, or stops accepting some forms the old code accepted: **bidirectional**, not expanded.
4. A match made stricter (wildcard modifiers or patterns made exact, an extra condition joined with "and") with nothing new added: **contracted**, not preserved.
5. A single predicate split into several, where one of the new predicates drops an old rule while new cases are added: **bidirectional**.
6. If the repair action is itself a skip, exclusion, omission, filter or pass-through, more inputs being skipped, excluded or passed through means the action runs in more situations: **expanded**, not contracted.
7. B adds a new requirement that must now pass (a verified value, a header, a platform or mode check, a stricter shape, a new order of checks): go through the G− situations and ask which of them fail the new requirement. If a real use case fails it, it has left, even if B's purpose was to widen.
8. **unknown** only when the missing code could change whether situations enter or leave (the deciding helper, the code that consumes a constant, the caller that chooses the mode, a configuration default). If the trigger is shown and the missing code is only a helper whose role is clear, decide from the code shown.

# Step 5. Scope value

- `preserved`: nothing entered and nothing left.
- `expanded`: at least one situation entered and no real use case left.
- `contracted`: at least one real use case left and nothing entered.
- `bidirectional`: at least one real use case left and at least one situation entered.
- `unknown`: the trigger condition is not shown, or the answer depends on code that is not shown.

Give each of the five values a score from 0 to 100; the five scores sum to 100. A score says how sure you are: 90 or more when quoted code settles it, 60 to 80 when the evidence leans that way but part is indirect. Do not use a near-even split when the code is clear.

# Output

Reply with ONE JSON object and nothing else:

```
{
  "repair_action": "<when ..., the program ...>",
  "trigger_before": "<code, exact lines>" | null,
  "trigger_after": "<code, exact lines>" | null,
  "scenarios_before": ["<short phrase with the quoted literal>", ...],
  "scenarios_after": ["<short phrase with the quoted literal>", ...],
  "left": ["<G− situation that no longer runs the action, and why>", ...],
  "entered": ["<new G+ situation>", ...],
  "scope": [{"value": "preserved", "score": <0-100>}, {"value": "expanded", "score": <0-100>}, {"value": "contracted", "score": <0-100>}, {"value": "bidirectional", "score": <0-100>}, {"value": "unknown", "score": <0-100>}],
  "missing_code": "<code that is needed but not shown>" | "",
  "notes": "<one or two sentences>"
}
```
