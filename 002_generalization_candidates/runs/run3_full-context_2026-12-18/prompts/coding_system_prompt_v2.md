You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge, G), the earlier bug-fixing pull request A it generalizes (the repair), and the code of the function(s) where the repair action is decided, as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover (retry, filter, normalize, merge messages, fall back ...).
- **Trigger condition**: the code rule that decides when the action runs.
- **Repair scope**: the set of scenarios that actually run the action in a version.

Code the event, using ONLY the code shown. Part 1 is the scope check, parts 2 and 3 are location and basis:

1. Scope check (do this BEFORE anything else). Work in three steps:
   a. `old_members`: list every kind of scenario that triggered the action at G− (for example "openai", "gemini", "qwen", or "reply with an empty tool name"). Read them from the G− condition. If the G− trigger is not in the code shown, or you cannot list its members, write `[]` and set `old_members_known` to false.
   b. For each old member, say whether it still triggers at G+: `kept` or `lost`, and quote the G+ line that covers it (or the line that removes it). A member is `lost` if a provider, branch, flag or case that triggered before is missing from the new condition, even if the new code is shorter or shared. If you cannot tell, write `unclear`.
   c. `new_members`: scenarios that trigger at G+ but did not at G−.
   Do NOT write a scope label. The label is computed from your lists.
2. `trigger_location`: where the decision to run the action sits at G+. Any of `caller`, `shared_entry`, `inside_function`, `config_table`, `unknown`.
3. `trigger_basis`: what information the decision uses at G+. Any of `identity` (model/provider name), `capability` (declared feature flag or property of the model/provider), `data_property` (shape or content of the data, such as a field being empty), `runtime_state` (history, retry count, earlier tool activity, turn state), `unknown`.

Quote the condition. Copy the trigger condition exactly as it is at G− and at G+ (a few lines each). If the trigger is not in the code shown, say so and set the dimension to `unknown`.

Reply with ONE JSON object and nothing else:

```
{
  "trigger_before": "<code, exact lines>" | null,
  "trigger_after": "<code, exact lines>" | null,
  "old_members_known": true | false,
  "old_members": [{"member": "<short phrase>", "status": "kept" | "lost" | "unclear", "evidence": "<quoted G+ line>"}],
  "new_members": ["<short phrase>"],
  "trigger_location": ["caller", "shared_entry", "inside_function", "config_table", "unknown"],
  "trigger_basis": ["identity", "capability", "data_property", "runtime_state", "unknown"],
  "preserved_requirement_draft": "<one sentence>" | null,
  "confidence": "high" | "medium" | "low"
}
```
