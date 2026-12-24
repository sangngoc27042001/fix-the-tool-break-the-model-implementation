You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge), the earlier bug-fixing pull request A it generalizes, the lines of A that B changed, and the code B changed as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover from or avoid a problem (retry, filter, normalize, fall back, reject, strip, convert ...).
- **Trigger condition**: the code rule that decides when the repair action runs.
- **Repair scope**: the set of kinds of real situations in which the repair action runs.

Use ONLY the pull request texts and the code shown. Do not use outside knowledge.

# Step 1. Name the repair action

Write the repair action in one sentence: "when <situation>, the program <does what>". Take it from the behaviour **in A's lines that B changed**. If A's lines hold several behaviours, choose the one B actually changed. Use this same action for every later step.

Name the action from the side of the fix, not from the side of the problem: the repair action is what A added to handle the problem it fixed. If A's fix is an allowance, an exception or a fallback (admit, accept, include, open, use another value), the repair action is that allowance, not the rejection or the default behaviour that still applies to other cases. Name the action broadly enough to cover every behaviour in A's lines that B touches (for example every status or case that A's mapping handles, not only the one B widened).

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
- **Real use cases only.** A situation leaving counts only if it is a real use case of the repair action. A new guard against degenerate input (empty, whitespace-only, oversized, malformed or null values) does not count as leaving. A new condition that blocks the action for valid, realistic inputs (a capability check, a budget or fit check, a configuration switch, a removed case or mapping arm) does count as leaving.
- **Direction.** When B lets more inputs reach the repair action (for example by adding an exception to an exclusion), situations enter. When B lets fewer inputs reach it, situations leave.
- **Same trigger, bigger action.** Scope is about *when* the action runs. If the trigger is unchanged and the action only does more each time it runs, no situation enters or leaves.
- **Code that is not shown.** If whether a situation enters or leaves depends on code that is not shown (callers, external SDK behaviour, configuration defaults), say which code in `missing_code`; the scope is then `unknown`. Do not use `unknown` when the shown code settles it.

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
