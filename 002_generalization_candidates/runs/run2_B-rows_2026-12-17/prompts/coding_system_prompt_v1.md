You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge, G), the earlier bug-fixing pull request A it generalizes (the repair), and the code of the function(s) where the repair action is decided, as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover (retry, filter, normalize, merge messages, fall back ...).
- **Trigger condition**: the code rule that decides when the action runs.
- **Repair scope**: the set of scenarios that actually run the action in a version.

Code the event on three dimensions, using ONLY the code shown:

1. `scope_change`: how the trigger set changed from G− to G+.
   - `preserved`: same set (for example a refactor or consolidation that selects the same scenarios)
   - `expanded`: some scenarios enter the set AND every earlier member still triggers
   - `contracted`: some leave and none enter
   - `bidirectional`: some enter and some leave
   - `unknown`: the code shown does not let you decide
   Seeing one new triggering case only shows that the set gained a member. Answer `expanded` only if you can show from the code that nothing that triggered before stops triggering. Answer `unknown` rather than guessing.
2. `trigger_location`: where the decision to run the action sits at G+. Any of `caller`, `shared_entry`, `inside_function`, `config_table`, `unknown`.
3. `trigger_basis`: what information the decision uses at G+. Any of `identity` (model/provider name), `capability` (declared feature flag or property of the model/provider), `data_property` (shape or content of the data, such as a field being empty), `runtime_state` (history, retry count, earlier tool activity, turn state), `unknown`.

Quote the condition. Copy the trigger condition exactly as it is at G− and at G+ (a few lines each). If the trigger is not in the code shown, say so and set the dimension to `unknown`.

Then say which scenarios enter and which leave the set, as short example phrases ("a reply with a call index but no name").

Reply with ONE JSON object and nothing else:

```
{
  "trigger_before": "<code, exact lines>" | null,
  "trigger_after": "<code, exact lines>" | null,
  "scenarios_entering": ["<short phrase>"],
  "scenarios_leaving": ["<short phrase>"],
  "scope_change": "preserved" | "expanded" | "contracted" | "bidirectional" | "unknown",
  "scope_evidence": "<1-2 sentences: why no earlier member leaves, or why unknown>",
  "trigger_location": ["caller", "shared_entry", "inside_function", "config_table", "unknown"],
  "trigger_basis": ["identity", "capability", "data_property", "runtime_state", "unknown"],
  "preserved_requirement_draft": "<one sentence>" | null,
  "confidence": "high" | "medium" | "low"
}
```
