# Step 3 golden set: convention conflicts to decide (2026-12-22)

Found by scanning all 267 golden labels (`golden_step3_final.csv`, labeller notes in `opus/*.json`), not only the events where a model disagreed. For each conflict: what differs, the events, a suggested rule, and what the rule would change. Nothing has been changed yet.

## K1. Code outside the input: look it up, or label from the input only?

- 61 golden events were labelled after the Opus labeller read missing code from git (callers, helpers, constants, configuration). Their scope: expanded 40, preserved 11, bidirectional 7, unknown 3.
- Decision S2 says: when whether a situation enters or leaves depends on code that is not shown, the scope is `unknown`. 12 of the 13 `unknown` labels come from S2 applied to events where the missing code was not looked up.
- So the same situation (the deciding code is missing from the input) gets a settled label in some events and `unknown` in others. The models see only the input, never git.
- **Options.** (a) The golden label describes what the change really does, using any code needed. Then the 13 `unknown` events are looked up and settled where git can settle them, S2 is narrowed to "the answer cannot be settled even with the repository", and the model inputs are enriched with the deciding code (callers and helpers B uses). (b) The golden label describes only what the input shows. Then the 61 git-informed events are re-labelled from the input alone (many would become `unknown`).
- **Suggested: (a).** The study is about what the generalizations really do.

## K2. Edge forms that leave: degenerate input or a real use case? (decision S1)

S1: a new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count as a situation leaving. 20 golden events mention such a form leaving:
- Labelled `expanded` (edge form ignored, as S1 says), 16 events, e.g. kilocode #11249 (whitespace-only message no longer returned), OpenHands #12097 (whitespace-only base URL), OpenHands #3776 (whitespace-only text), opencode #1704 (`@path with spaces`).
- Labelled `bidirectional`, 4 events: cline #13227 (env timeout values above the timer maximum no longer used), codex #42640 (duplicate or non-identifier directive keys now rejected), gemini-cli #21059 (user-blocked `GEMINI_CLI_` names no longer redacted), gemini-cli #26452 (triggers arriving while a run is queued are dropped).
- **Suggested rule:** oversized values and malformed syntax are degenerate under S1, so cline #13227 and codex #42640 become `expanded`; gemini-cli #21059 and #26452 drop real behaviours (a user's blocklist, repeated triggers) and stay `bidirectional`. **Changes: 2 events.**

## K3. Same trigger, the action does more: preserved or expanded? (decision S5)

S5: scope is about when the action runs; if the trigger is the same and the action only does more, the scope is `preserved`.
- goose #5308: trigger unchanged (model name starts with "gemini"), the action now strips many more schema keys: `preserved`.
- OpenHands #17264: trigger unchanged (install-once marker missing), the action now installs one more global (XMLHttpRequestUpload), so late callbacks needing it are now handled: `expanded`.
- qwen-code #4979: same deferred-approval trigger, the action now also restores the teammate identity: `expanded`.
- **Options.** (a) Strict S5: if the trigger is unchanged, `preserved`, whatever the action now covers (OpenHands #17264 and qwen-code #4979 become `preserved`). (b) If the action now handles a new kind of case that used to fail (a missing global, a missing identity), that case is a new situation: `expanded` (goose #5308 becomes `expanded` if schemas with the newly stripped keys used to fail).
- **Suggested: (b)**, with the test "is there a kind of case that failed before B and is repaired after B?". **Changes: goose #5308 → expanded**, if schemas with the newly stripped keys failed before B (the labeller's note calls this a judgement call; to be checked).

## K4. Which branch is the repair action? (decision S3)

- codex #5821 (`contracted`): action = drop verbosity for unsupported models (the guard A added); B's support flag makes models leave it.
- OpenHands #18604 (`contracted`): action = show the API-key screen when no key is available; B's MARS exemption makes sessions leave it.
- kilocode #14677, kilocode #14631, qwen-code #411 (`expanded`): action = admit, open or include (the allowance A added); B widens it.
- These follow one rule: **the repair action is the branch A's own lines added.** No change needed; confirm the rule so model prompts and future reviews use it.

## K5. `if (helper())` at the action site: which location categories?

103 golden events have "Separate predicate helper". 54 also have "Same function as action", 49 do not.
- Mostly consistent: "Same function" is added when the action's own function holds an `if` on the decision path (often combining the helper with other conditions); it is left out when the helper is the whole decision and the action site only uses its result.
- Exceptions exist, e.g. codex #6793 (`if !is_probably_wsl() || !matches!(...)` at the action site, but "Same function" is `no`).
- **Suggested rule:** "Same function as action" applies when the function that performs the action contains an `if` (or guard) on the decision path, even if that `if` only tests a helper; "Separate predicate helper" alone when the helper's result is used without a check of its own. **Changes:** re-check the 103 events against this rule (by an Opus subagent pass, then your review of the changes).
