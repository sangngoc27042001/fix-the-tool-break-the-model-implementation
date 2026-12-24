# Main taxonomy (Step 2 result, accepted by Sang on 2026-12-22)

| File | Field | Categories |
|---|---|---|
| `taxonomy_location.md` | `trigger_location`: where the decision that makes the repair action run sits, relative to the code that performs the repair action (G+) | 6 |
| `taxonomy_basis.md` | `trigger_basis`: which information that decision uses (G+) | 12 |

- **Source run:** `002_generalization_candidates/runs/2026-12-22_step2bcd_taxonomy_opus-5.5_loc-v2/` (TnT-LLM Phase 1: summaries by `deepseek/deepseek-v4.1-flash-1214`, generation, 18 updates and review by `anthropic/claude-opus-5.5`, location definition v2). Copied unchanged.
- **Both fields are multi-label**: an event can fit several categories of a field. In Step 3 each category is one yes/no question; each field has one confidence threshold, chosen on the average Cohen's κ over its categories.
- **`count`** is the number of events Opus estimated to fit each category during the update rounds (batch estimates added up, not per-event labels). It shows the rough size of a category only.
- The earlier run with location definition v1 (`runs/2026-12-22_step2bcd_taxonomy_opus-5.5/`) is not used.
