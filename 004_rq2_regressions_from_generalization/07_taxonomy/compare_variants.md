# What × why taxonomy: variant 1 (batches) vs variant 2 (one prompt)

Both built by Claude Opus (Claude Code subagents, each seeing only its prompt file) from the same 212 summaries (`runs/2a_final/summaries.csv`).
Final tables: `runs/tax_v1/{what,why}_table.md`, `runs/tax_v2/{what,why}_table.md`; provisional codes: `runs/tax_v*/assignment.csv`.

| | Variant 1 (batches: generate, 5 updates, review) | Variant 2 (one prompt, then review) |
|---|---|---|
| Calls | 7 | 2 |
| What categories | 11 (one with 0 regressions after the review) | 17 |
| Why categories | 11 (two with 0 after the review) | 14 (two with 0 after the review) |
| Regressions flagged for review (what / why) | 27 / 72 | 0 / 36 |
| Self-rating in the review step (what / why) | 76 / 70 | 82 / 72 |

Flags come from the review step splitting a category: variant 1 split one *what* and one large *why* category ("Shared logic reimplemented") into
"rerouted to shared helper" and "rewritten in place"; variant 2 split "Path replaced by new code" (36) the same way. Those regressions keep no
provisional code until they are reassigned.

## Agreement of provisional codes (regressions unflagged in both)

| Field | Regressions compared | Adjusted Rand index | NMI |
|---|---|---|---|
| what | 185 | 0.35 | 0.59 |
| why | 139 | 0.46 | 0.64 |

Most disagreement is granularity, not contradiction. Variant 2 splits several variant 1 categories:
- *what* "Outgoing request content altered" (30) → "Model context content changed" 14 + "Model request settings changed" 12 (+ 4 "Configuration not honored");
- *what* "Display or key handling changed" (21) → "UI rendering changed" 9 + "Key or paste input mishandled" 6;
- *what* "Persisted or session state wrong" (29) spreads over "Output or stored data altered", "Expected step skipped", "Configuration not honored";
- *why* "Match condition rescoped" (39) → "Matcher widened too far" 20 + "Branch condition broadened" 7 + "Matcher narrowed too far" 4.

Categories that match almost one to one: message wording, crashes, safety or permission, valid input rejected, error handling, order changed, literal changed.
