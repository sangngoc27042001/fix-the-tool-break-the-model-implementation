# 15 cases of repair generalization in the historical patch data

Scope: PRs of the nine coding-agent repositories in `001_data_crawling/data/raw/repos/` (full clones).
Every commit below was looked up in those clones (`git log -S`, `git log --grep "(#N)"`, `git show`). Every diff excerpt is copied from the clone or from `data/diffs/`.

How the cases were chosen: they come from the 59-card pilot (`examples.csv`), which was screened with heuristics. They are **not a random sample**, so nothing here gives a rate. I kept every case where I could name the earlier commit and read both diffs. I did not keep a case only because it supports a pattern; the cases that do not look like a generalization are labelled as such (cases 8 and 14 are boundary cases, 11 and 15 are counter-examples).

Terms: **action** = what the repair does. **Condition** = when it applies. **Lift** = code moved to a shared place. **Rewrite** = several branches replaced by one rule.

What I did not read: test files, docs, and the parts of diffs I mark "not read". Outcomes (revert, later breakage) were not checked.

## Overview

| # | Case | Earlier commit → later commit | Move | Condition type | What the diff shows happened to the condition |
|---|---|---|---|---|---|
| 1 | qwen-code, decimal scale | #12798 → #12870 (1.3 days) | Boundary widened | value range | predicate widened to both signs, action same |
| 2 | gemini-cli, `--allowed-tools` | #9114 → #20639 (5 months) | Rewrite, action replaced | mode, tool list | filter deleted, decision handed to another component |
| 3 | gemini-cli, `GEMINI_SYSTEM_MD` | #4538 → #6910 (6 weeks) | Lift | env-value format | kept, now shared by two env vars |
| 4 | goose, Flatpak shell | #8109 → #8659 (18 days) | Rewrite | platform | the Flatpak branch removed from shell choice, kept for wrapping |
| 5 | opencode, legacy `variant` | `f1eed8bf11` → #65118 (2.4 months) | Lift | data shape | text kept verbatim, second call site added |
| 6 | goose, tool images | #12233 → #13294 (6 weeks) | Same action, new format | message sequence | a different, longer "when to flush" condition |
| 7 | cline, o1 models | `9052528d2b` → #7920 (14 months) | Rewrite | model name | literal list → prefix rule |
| 8 | qwen-code, Agent View queue | #10102 → #10315 (9 days) | Completion | UI state | an implicit condition (tab focused) removed |
| 9 | kilocode, Ask/Plan permissions | #9975 → #13124 (3.4 months) | Lift + narrowing | permission names | a new exclusion list added in front of an old rule |
| 10 | qwen-code, setting minimums | #5906 → #5945 (1 day) | Reuse | value range, as data | same mechanism, new bound |
| 11 | qwen-code, Cerebras → Fireworks | #11049 → #11701 (1 week) | Parallel copy | provider | copied, not shared |
| 12 | qwen-code, snapshot gate | #13729 → #13981 (2 days) | Lift | record shape | text kept, 4 copies → 1 helper |
| 13 | codex, deferred tools | #18413 → #19771 (6 days) | Lift | config flag | predicate unchanged, applied earlier |
| 14 | qwen-code, key rotation | #14317 → #14509 (1 day) | Extension to a second entry point | none | no condition; the action added to a missed path |
| 15 | qwen-code, theme background | #5746 → #5772 (6 hours) | Withdrawal | terminal/theme match | condition and action both removed |

---

## Case 1. Decimal scale: one-sided check becomes two-sided (qwen-code)

- **Earlier:** [#12798](https://github.com/QwenLM/qwen-code/pull/12798) `e471cfe6cd`, 2026-09-26, "fix(sdk-java): reject unreadable decimal scales".
- **Later:** [#12870](https://github.com/QwenLM/qwen-code/pull/12870) `42d7a2b833`, 2026-09-28, "reject BigDecimal scales beyond ±2048", closes qwen-code#12859.
- **Key diff (#12870):**
```java
 if (value instanceof BigDecimal decimal
-        && decimal.scale() > MAXIMUM_DECIMAL_SCALE) {
+        && (decimal.scale() > MAXIMUM_DECIMAL_SCALE
+                || decimal.scale() < -MAXIMUM_DECIMAL_SCALE)) {
     throw new IllegalArgumentException(
-            "JSON number scale must be at most "
+            "JSON number scale must be within ±"
```
- **Action:** reject the value (`IllegalArgumentException`). Unchanged.
- **Condition:** `scale > 2048` → `|scale| > 2048`. Same constant, now symmetric.
- **Evidence for generalization:** the earlier fix covered one side of a range; the later one covers the other side, with the same constant and the same exception.
- **Caveat:** here the check is the repair, so action and condition are hard to separate (see the three tests in the notes). The later PR is the *same* defect on the other side, not a new situation.

## Case 2. `--allowed-tools`: a filter becomes a delegation (gemini-cli)

- **Earlier:** [#9114](https://github.com/google-gemini/gemini-cli/pull/9114) `e8a065cb9`, 2025-09-26, "Make --allowed-tools work in non-interactive mode".
- **Later:** [#20639](https://github.com/google-gemini/gemini-cli/pull/20639) `c72cfad92`, 2026-03-05, "defer tool exclusions to policy engine in non-interactive mode", closes gemini-cli#20469.
- **Key diff (#9114, added):**
```ts
function createToolExclusionFilter(allowedTools, allowedToolsSet) {
  return (tool: string): boolean => {
    if (tool === ShellTool.Name) {
      // If any of the allowed tools is ShellTool (even with subcommands), don't exclude it.
      return !allowedTools.some((allowed) => SHELL_TOOL_NAMES.some((s) => allowed.startsWith(s)));
    }
    return !allowedToolsSet.has(tool);
```
- **Key diff (#20639, removed):** the whole function, plus the per-mode lists:
```ts
-    const defaultExcludes = [ ... ];  const autoEditExcludes = [SHELL_TOOL_NAME];
-      case ApprovalMode.PLAN:    extraExcludes.push(...defaultExcludes.filter(toolExclusionFilter));
-      case ApprovalMode.DEFAULT: extraExcludes.push(...defaultExcludes.filter(toolExclusionFilter));
-      case ApprovalMode.AUTO_EDIT: extraExcludes.push(...autoEditExcludes.filter(toolExclusionFilter));
-      case ApprovalMode.YOLO: // No extra excludes for YOLO mode.
+    // The Policy Engine natively handles headless safety by translating ASK_USER decisions to DENY.
+    // However, we explicitly block ask_user here ...
```
- **Action:** "exclude tools that need a human" → left to the Policy Engine.
- **Condition:** `non-interactive && tool not in allow-list (shell: any allowed subcommand)` across 4 approval modes → only an explicit `ask_user` block stays in this file.
- **Evidence:** the earlier condition was a per-mode, per-tool exclusion filter in `config.ts`. The later PR deletes it. Where the allow-list is enforced afterwards is **not read** (policy engine files are not in the part of the diff I read; only 3 lines were added in `config.ts`).
- **Reading:** a rewrite where the action itself is replaced; whether the condition survived must be answered from the policy code, which I did not read.

## Case 3. `GEMINI_SYSTEM_MD`: duplicated parsing becomes one helper (gemini-cli)

- **Earlier:** [#4538](https://github.com/google-gemini/gemini-cli/pull/4538) `5dce1df5d`, 2025-07-22, "Resolve GEMINI_SYSTEM_MD case-insensitively". It rewrote the inline parsing of `GEMINI_SYSTEM_MD` in `prompts.ts` (`['0','false']` / `['1','true']` checks, new `~` expansion) and also touched the `GEMINI_WRITE_SYSTEM_MD` parsing next to it (the diff shows its `.toLowerCase()` line replaced; I did not read the rest).
- **Later:** [#6910](https://github.com/google-gemini/gemini-cli/pull/6910) `77f795192`, 2025-09-05, "Extract path resolution logic into helper function", closes gemini-cli#4923.
- **Key diff (#6910, added):**
```ts
export function resolvePathFromEnv(envVar?: string) {
  const trimmedEnvVar = envVar?.trim();
  if (!trimmedEnvVar) return { isSwitch: false, value: null, isDisabled: false };
  const lowerEnvVar = trimmedEnvVar.toLowerCase();
  if (['0', 'false', '1', 'true'].includes(lowerEnvVar)) {
    const isDisabled = ['0', 'false'].includes(lowerEnvVar);
    return { isSwitch: true, value: lowerEnvVar, isDisabled };
  }
  ... // tilde expansion, now inside try/catch around os.homedir()
```
- **Action:** resolve the env value to a path or an on/off switch. Same.
- **Condition:** the recognised switch values `0|false|1|true` are the same literals; empty/whitespace handling and `os.homedir()` failure handling are new.
- **Reading:** a lift; the condition is kept as written, and the other env var now goes through it.

## Case 4. Goose Flatpak: a special case folded into a general rule

- **Earlier:** [#8109](https://github.com/aaif-goose/goose/pull/8109) `c7b5fb958`, 2026-04-02, "Fix Flatpak sandbox preventing access to host system commands". Added `is_flatpak()`, `flatpak_spawn_command()`, and a shell choice that depends on it:
```rust
let shell = if is_flatpak() { "bash".to_string() } else if PathBuf::from("/bin/bash").is_file() { "/bin/bash".to_string() } ...
```
- **Later:** [#8659](https://github.com/aaif-goose/goose/pull/8659) `e81465c31`, 2026-04-20, "run shell tool under bash/sh regardless of login shell", closes goose#7348.
- **Key diff (#8659):** removed `flatpak_shell_arg()` and the `is_flatpak()` branch in shell selection; added
```rust
if let Ok(shell) = std::env::var("GOOSE_SHELL") { ... }
if which::which("bash").is_ok() { "bash".to_string() } ...
```
  and `shell_display_name()` in the tool description.
- **Condition after:** shell *selection* no longer asks "are we in Flatpak?". In the file after #8659, `is_flatpak()` still exists and is still used (lines 171, 582 of `shell.rs`), so the wrapping with `flatpak-spawn` stays.
- **Reading:** a rewrite for one part of the logic (which shell to pick) and no change for another (how to launch it). The earlier fix's platform condition became unnecessary for the first part because the general rule works in the sandbox as well.

## Case 5. Legacy `variant` in markdown config: inline guard becomes a function (opencode)

- **Earlier:** `f1eed8bf11`, 2026-09-09, "fix(core): preserve legacy markdown agent variants" (no PR number in the subject, so not in the population). Inline in `agent.ts`:
```ts
const data =
  typeof markdown.data.model === "string" && !markdown.data.model.includes("#") &&
  typeof markdown.data.variant === "string" && /^[^#]+$/.test(markdown.data.variant)
    ? { ...markdown.data, model: `${markdown.data.model}#${markdown.data.variant}` }
    : markdown.data
```
- **Later:** [#65118](https://github.com/anomalyco/opencode/pull/65118) `f00f28ded2`, 2026-11-20, "preserve legacy variant in markdown commands", closes opencode#65089.
- **Key diff (#65118):**
```ts
+export function joinLegacyVariant(data: Record<string, unknown>) {
+  if (typeof data.model !== "string" || data.model.includes("#")) return data
+  if (typeof data.variant !== "string" || !/^[^#]+$/.test(data.variant)) return data
+  return { ...data, model: `${data.model}#${data.variant}` }
```
  Called in `agent.ts` (replacing the inline block) and in `command.ts` (new).
- **Action:** join `model` and `variant` into `model#variant`. Same.
- **Condition:** same two predicates (a model string with no `#`, a variant matching `^[^#]+$`), written as early returns instead of a ternary. Now two callers.
- **Reading:** the cleanest case in the set. The condition is copied exactly, and the generalization is the second call site (commands had the same bug as agents).

## Case 6. Tool images: same deferral, different message format (goose)

- **Earlier:** [#12233](https://github.com/aaif-goose/goose/pull/12233) `6d5eba9b1`, 2026-09-29, "keep tool results consecutive when OpenAI-compatible tool images are emitted" (`openai.rs`):
```rust
+ // Deferred to the end of the message so every tool result in a batch stays consecutive; a strict
+ // OpenAI-compatible API rejects a request where a synthetic user image message splits one assistant tool_calls batch.
+ let mut pending_image_messages = Vec::new();
...
+ output.append(&mut pending_image_messages);   // at end of message
```
- **Later:** [#13294](https://github.com/aaif-goose/goose/pull/13294) `72da1bc1d`, 2026-11-10, "preserve tool-image batch ordering in persisted transcripts", closes goose#12812. In `databricks.rs` (`openai.rs` also changed; **not read**), the deferral already existed with a flush at the end of each message; the PR adds:
```rust
+ let mut pending_tool_calls = HashSet::new();
  ... pending_tool_calls.insert(request.id.clone());   // on ToolRequest
  ... pending_tool_calls.remove(&response.id);         // on ToolResponse
- result.extend(pending_image_messages);               // was: always, per message
+ if pending_tool_calls.is_empty() { result.append(&mut pending_image_messages); }
```
  and flush also on a message that is not a user message or has non-tool-response content.
- **Action:** hold image messages back until tool results are consecutive. Same idea.
- **Condition:** "end of the current message" (#12233) → "no tool call still waiting for its result, or a real next message" (#13294).
- **Reading:** the action was reused for a second provider format, and the *when to flush* condition became state-dependent. I read only the Databricks half of the later diff.

## Case 7. o1 models: literal list becomes a prefix rule (cline)

- **Earlier:** `9052528d2b`, 2024-10-18, "Fix o1 in openai native":
```ts
switch (this.getModel().id) {
  case "o1-preview": case "o1-mini":
    systemPromptMessage = { role: "user", content: systemPrompt }; temperature = 1; break
```
  `case "o1":` was added later in `a025b5cfd3` (2025-01-14, "Add the o1 model", #1246).
- **Later:** [#7920](https://github.com/cline/cline/pull/7920) `81d4ff947f`, 2025-12-05, "Refactor openai-native.ts switch statement to use model metadata", closes cline#7224:
```ts
+ // Handle o1 models separately as they don't support streaming
+ if (model.id.startsWith("o1")) { ... messages: [{ role: "user", content: systemPrompt }, ...] }
+ let systemRole: "developer" | "system" = "system"
+ ...  temperature from model.info.temperature
```
  Three days later `4b5218b3b8` (#7947) continues the refactor ("use metadata for model capabilities").
- **Condition:** 2 literal ids → 3 literal ids (Jan 2025) → a prefix test `startsWith("o1")` (Dec 2025). Prefix matching also matches any future id that begins with `o1`; I did not check whether such ids exist.
- **Action:** same (send the system prompt as a user message, no streaming), with temperature and role moved to model metadata.
- **Reading:** literal list → rule, over 14 months, with intermediate edits. The first and last states are 14 months apart, so intervening commits matter.

## Case 8. Agent View queue: the repair was incomplete (qwen-code)

- **Earlier:** [#10102](https://github.com/QwenLM/qwen-code/pull/10102) `b90c2f049e`, 2026-08-27, "keep Agent View queued messages across teammate tab switches". Moved the queue from component state to `AgentViewContext` but left the flush effect in the component:
```tsx
// The queue lives in AgentViewContext (keyed by agentId), not in local state:
// the layout keys this component by the active view, so switching teammate tabs unmounts it ...
useEffect(() => { if (streamingState === Idle && messageQueue.length > 0 && ...) { ... interactiveAgent?.enqueueMessage(combined) } })
```
- **Later:** [#10315](https://github.com/QwenLM/qwen-code/pull/10315) `e09a45c52f`, 2026-09-05, "deliver Agent View queued follow-ups from the provider", closes qwen-code#10148. That effect is deleted from `AgentComposer.tsx`, and the comment now reads:
```
+ // delivered by the provider's always-mounted per-agent flusher, not here: ... a flush effect in this component
+ // would only run while the agent's tab is focused (#10069, #10148).
```
- **Condition:** the delivery ran only while the component was mounted, which means "this agent's tab is focused". That was not written as an `if`; it was a side effect of where the code lived. The later PR removes it.
- **Reading:** this is the *same defect completed*, not a generalization across cases. It shows a condition that existed without being written down. I include it as a boundary case.

## Case 9. Ask/Plan permissions: honouring user rules, then limiting them (kilocode)

- **Earlier:** [#9975](https://github.com/Kilo-Org/kilocode/pull/9975) `c1ea8100e1`, 2026-05-07, "ensure user permission overrides apply correctly". In `patchAgents`, the order `defaults, user, planGuard, denies` became:
```ts
 permission: Permission.merge(defaults, planGuard(kilo.mcpRules), user, planEditGuard(), denies(user)),
```
  Changeset: "Honor configured permission overrides in Ask and Plan modes, including persisted always-allow rules."
- **Later:** [#13124](https://github.com/Kilo-Org/kilocode/pull/13124) `d4f3a3a9e6`, 2026-08-18, "keep ask and plan modes read-only under broad permission rules", issue kilocode#12053. Adds `guarded = ["bash","task","notebook_edit",...]`, a `baseline()` that re-applies the guard after `user`, and
```ts
+ .filter((permission) => permission !== "*" && !Object.hasOwn(mcp, permission) && !sealed.includes(permission)),
+ baseline(guard, user, kilo.mcpRules), ... denies(user),
```
- **Condition:** from "any user rule applies in Ask/Plan" to "user rules apply except to the eight guarded permissions".
- **Reading:** the later PR *narrows* the earlier repair, by adding a condition. The earlier fix's reach created a hole. This runs against the usual direction of "generalization" and is a case where the lift (`baseline()`) came together with a restriction.

## Case 10. Setting minimums: condition written as data (qwen-code)

- **Earlier:** [#5906](https://github.com/QwenLM/qwen-code/pull/5906) `d93bec9050`, 2026-06-26, "reject negative cleanupPeriodDays values". It added a `minimum?: number` field to `SettingDefinition`, set `minimum: 0` on `cleanupPeriodDays`, and moved `validateSettingValue` from `workspace-settings.ts` to `settingsUtils.ts`.
- **Later:** [#5945](https://github.com/QwenLM/qwen-code/pull/5945) `a6ea33f203`, 2026-06-28, "reject non-positive sessionRecapAwayThresholdMinutes values", closes qwen-code#5680. The whole source change is:
```ts
         default: 5,
+        minimum: 1,
```
- **Condition:** `value >= 0` for one setting → `value >= 1` for another, both written as data on the setting.
- **Reading:** the generalization happened in #5906 (a shared validator plus a data field), and #5945 is the reuse. The condition is a bound stored as data, not an `if`.

## Case 11 (counter-example). Cerebras → Fireworks: a parallel copy (qwen-code)

- **Earlier:** [#11049](https://github.com/QwenLM/qwen-code/pull/11049) `87270610a7`, 2026-09-05, "strip reasoning_content from Cerebras requests". New `CerebrasOpenAICompatibleProvider`, `isCerebrasProvider(config)`, `messages.map(stripReasoningContent)`.
- **Later:** [#11701](https://github.com/QwenLM/qwen-code/pull/11701) `3ba01990e1`, 2026-09-12, "keep the mirrored reasoning field off Fireworks requests", closes qwen-code#11657. A new `FireworksOpenAICompatibleProvider` and an `isFireworksProvider(config)`, wired in `determineProvider` with the same shape as the Cerebras branch.
- **What the diff shows:** a new class and a new `if (isXProvider(config))` branch per provider. `fireworks.ts` does not import `stripReasoningContent` (the Cerebras file does), so the action is not the same function. Whether the two actions are the same at the request level was not checked.
- **Reading:** the earlier condition (provider identity) was copied for a new provider, not shared. This is the pattern a provider-identity condition would produce; I do not claim it generalizes.

## Case 12. File-history snapshot gate: four copies become one (qwen-code)

- **Earlier:** [#13729](https://github.com/QwenLM/qwen-code/pull/13729) `543f03e5b1`, 2026-10-11, "reserve retained snapshot prompt identities on resume". It added another reader that checks `record.type === 'system' && record.subtype === 'file_history_snapshot'` in `session-turn-state.ts`. It did not *write* the gate first; it added to the copies.
- **Later:** [#13981](https://github.com/QwenLM/qwen-code/pull/13981) `682d0c0729`, 2026-10-13, "one record/array gate for file-history snapshot payloads", closes qwen-code#13794:
```ts
+export function readFileHistorySnapshotPayload(record): FileHistorySnapshotRecordPayload | undefined {
+  if (record.type !== 'system' || record.subtype !== 'file_history_snapshot' || !record.systemPayload) return undefined;
+  const payload = record.systemPayload as FileHistorySnapshotRecordPayload;
+  return Array.isArray(payload.snapshots) ? payload : undefined;
```
  The diff removes 4 lines naming the subtype and adds 10 calls to the helper, across `session-file-history-state.ts`, `session-turn-state.ts` and `sessionService.ts`.
- **Condition:** textually the same; per-consumer error handling stays outside the helper, as the docstring says.
- **Reading:** a refactor, not a repair of a failing behaviour. The "original" is one of several copies, so the origin attribution is loose.

## Case 13. Deferred dynamic tools: same predicate, earlier place (codex)

- **Earlier:** [#18413](https://github.com/openai/codex/pull/18413) `dc1a8f2190`, 2026-04-21, "[tool search] support namespaced deferred dynamic tools". `git log -S` finds `filter_deferred_dynamic_tool_spec` first in this commit.
- **Later:** [#19771](https://github.com/openai/codex/pull/19771) `85c1500569`, 2026-04-27, "filter dynamic deferred tools from model_visible_specs", closes codex#19486. The filter, with the predicate `.filter(|tool| tool.defer_loading)`, is removed from `build_prompt` in `core/src/session/turn.rs` and added, line for line, in `router.rs` (`ToolRouter` construction).
- **Condition:** `defer_loading` is the same. What changed is where it applies: from one caller (`build_prompt`) to every caller of `model_visible_specs`, which the PR text says includes the compaction request (from the Haiku card; the PR body was not read).
- **Reading:** the repair moved to the shared place; the condition is unchanged.

## Case 14. Credential key rotation: the same action added to a missed entry point (qwen-code)

- **Earlier:** [#14317](https://github.com/QwenLM/qwen-code/pull/14317) `8f8cab9d4c`, 2026-10-17, "support credential key rotation". `AesGcmSecretProtector.fromBase64(id, key, previousKeys)`, wired in `RuntimeBrokerConfiguration`.
- **Later:** [#14509](https://github.com/QwenLM/qwen-code/pull/14509) `1151c56ce0`, 2026-10-18, "preserve rotated credential keys during operator recovery", closes qwen-code#14408. `WorkspaceRecoveryCommand` was still calling the two-argument form:
```java
-                            options.getCredentialKey()));
+                            options.getCredentialKey(), options.getPreviousCredentialKeys()));
```
- **Condition:** none is written. The action was missing on a second construction path.
- **Reading:** a coverage extension of the action with no condition involved. It shows that "generalization" can be about *where* the repair applies (code path) rather than *when* (condition).

## Case 15 (counter-example). Theme background: a conditional repair withdrawn (qwen-code)

- **Earlier:** [#5746](https://github.com/QwenLM/qwen-code/pull/5746) `4bf070b567`, 2026-06-23 15:32 (+08:00), "only paint theme background when it matches the terminal":
```tsx
+    // ... only do so when it matches the terminal, else (e.g. a light theme forced onto a dark terminal)
+    themeBackgroundMatchesTerminal() &&
+          backgroundColor={getInputBackgroundFill()}
```
- **Later:** [#5772](https://github.com/QwenLM/qwen-code/pull/5772) `7a1b244d34`, the same day, 21:15 (+08:00), "remove theme background fills from input box and user messages", closes qwen-code#5771:
```tsx
+        {/* No background fill: the input area blends into the terminal's own background ... */}
+        <Box flexGrow={1} flexDirection="column">
```
- **Condition after:** `themeBackgroundMatchesTerminal()` and its helper's call sites are gone, together with the action (painting).
- **Reading:** the repair *kept* its condition for a few hours and was then replaced by "never paint". The condition was not generalized; it was removed along with the action.

---

## What the 15 cases show, and do not show

Observations that are directly in the diffs:

1. **The condition text was kept unchanged in 6 cases** (3, 5, 12, 13, and in a looser sense 1 and 10). In cases 5 and 12 it was copied character for character.
2. **The condition was rewritten into a different form in 3 cases** (2: filter → another component, 4: platform branch → general rule, 7: list → prefix).
3. **The condition was made narrower in 1 case** (9), after the earlier fix proved too wide.
4. **The condition was copied, not shared, in 1 case** (11), and **was removed with the action in 1** (15).
5. **In 2 cases no written condition exists** (8: implicit in where the code ran; 14: none). The change was in coverage.
6. **Gaps between the earlier and later commit range from 6 hours to 14 months**, so a study of "what happens next" needs a time window.

What this set cannot support:

- **No rate.** The cases were screened on features of the diffs (moved lines, citations of an earlier PR), so they say nothing about how common these moves are.
- **No claim of success.** Reverts and later fixes were not checked for any of the 15.
- **Earlier commits are partly inferred.** Cases 5, 7 and 12 name an earlier commit found by `git log -S`; the author may not have thought of it as the "original". Cases with a PR cross-reference (1, 2, 8, 10, 11, 14, 15) are stronger.
- **Haiku-coded fields in the CSV were not used as evidence here.** Everything above is from the diffs, except where I wrote "from the Haiku card".
- Several diffs were read in part only (cases 2, 6 and 9 name what was not read).
