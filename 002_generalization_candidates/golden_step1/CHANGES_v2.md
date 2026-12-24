# Golden set v2 (2026-12-21)

The golden-set labels now follow Step 1 prompt v2 (`spec/proposal/idea4/prompts/step1_screening/system_prompt_v2.md`). The v1 files are kept in `v1_backup/`.

Decisions by Sang: (1) a rule inside a feature PR counts as a repair action; (2) a qualifying change counts even as a side part of B, including an existing entry point routed through A's rule. All 13 v2 flips were accepted, including new_site/new_input at places or input types that B itself creates.

Each replaced `opus/<case>.json` keeps the v1 label in `replaced_v1`.

| Case | v1 label (yes score) | v2 label (yes score) | Source |
|---|---|---|---|
| 240__cline__cline__B14395 | no (22) | yes (55) | review 2 (high effort); accepted under v2 rule 2 (existing navbar New Task routed through A) |
| 298__google-gemini__gemini-cli__B20583 | no (40) | yes (85) | review 3 (prompt v2, medium effort) |
| 359__openai__codex__B33509 | no (45) | yes (62) | review 3 (prompt v2, medium effort) |
| 278__google-gemini__gemini-cli__B17245 | no (10) | yes (75) | review 3 (prompt v2, medium effort) |
| 288__google-gemini__gemini-cli__B18295 | no (4) | yes (60) | review 3 (prompt v2, medium effort) |
| 019__Kilo-Org__kilocode__B13498 | no (15) | no (42) | review 3 (prompt v2, medium effort) |
| 072__OpenHands__OpenHands__B16757 | no (4) | yes (60) | review 3 (prompt v2, medium effort) |
| 129__QwenLM__qwen-code__B10244 | no (15) | no (25) | review 3 (prompt v2, medium effort) |
| 269__google-gemini__gemini-cli__B15679 | no (42) | yes (72) | review 3 (prompt v2, medium effort) |
| 104__QwenLM__qwen-code__B4124 | no (35) | yes (55) | review 3 (prompt v2, medium effort) |
| 150__QwenLM__qwen-code__B16060 | no (40) | yes (65) | review 3 (prompt v2, medium effort) |
| 188__anomalyco__opencode__B3889 | no (30) | yes (52) | review 3 (prompt v2, medium effort) |
| 210__anomalyco__opencode__B24034 | no (30) | yes (55) | review 3 (prompt v2, medium effort) |
| 293__google-gemini__gemini-cli__B19670 | no (35) | no (25) | review 3 (prompt v2, medium effort) |
| 009__Kilo-Org__kilocode__B9989 | no (28) | yes (80) | review 3 (prompt v2, medium effort) |
| 329__google-gemini__gemini-cli__B29443 | no (22) | no (25) | review 3 (prompt v2, medium effort) |
| 178__aaif-goose__goose__B10989 | no (45) | yes (82) | review 3 (prompt v2, medium effort) |
| 120__QwenLM__qwen-code__B7331 | no (35) | no (25) | review 3 (prompt v2, medium effort) |
| 314__google-gemini__gemini-cli__B23614 | no (35) | yes (55) | review 3 (prompt v2, medium effort) |
| 255__google-gemini__gemini-cli__B11162 | no (28) | no (38) | review 3 (prompt v2, medium effort) |
| 029__OpenHands__OpenHands__B1708 | no (25) | no (20) | review 3 (prompt v2, medium effort) |

## v2.1 (2026-12-21): review 4

Review 4 re-labelled the 13 cases where Gemini Decision 2 said yes and the golden set said no (chosen by that disagreement, so this round favours Gemini). 9 came out yes; Sang accepted the 3 clear ones below. The other 6 (067, 125, 132, 155, 140, 293) stay no and go to manual review. Files replaced here are backed up in `v2.1_backup/`.

| Case | Before | After | Source |
|---|---|---|---|
| 268__google-gemini__gemini-cli__B15601 | no (22) | yes (70) | review 4 (prompt v2, medium effort); accepted by Sang 2026-12-21 |
| 023__Kilo-Org__kilocode__B14200 | no (6) | yes (65) | review 4 (prompt v2, medium effort); accepted by Sang 2026-12-21 |
| 344__openai__codex__B9338 | no (12) | yes (62) | review 4 (prompt v2, medium effort); accepted by Sang 2026-12-21 |

## v3 UI rule (2026-12-21)

Sang decided that a UI rule counts as a repair action when it handles a failure, an error or an unsafe state; cosmetic UI/text changes and capability or normal-state displays do not (prompt v3). This settles the review-4 cases whose only doubt was this question: 155 and 140 become yes; 132 (reasoning controls, a capability display) stays no.

| Case | Before | After | Source |
|---|---|---|---|
| 155__aaif-goose__goose__B1777 | no (2) | yes (62) | review 4; settled by the v3 UI rule (error-handling UI counts) |
| 140__QwenLM__qwen-code__B13466 | no (15) | yes (78) | review 4; settled by the v3 UI rule (error-handling UI counts) |
