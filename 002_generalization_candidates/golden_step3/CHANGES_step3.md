# Step 3 golden set: changes after the convention review (Sang, 2026-12-22)

Decisions: see `convention_conflicts.md`. K1 (a): the 13 `unknown` events are settled from the repository where it can settle them; S2 now means "cannot be settled even with the repository". K2: oversized values and malformed syntax are degenerate input under S1. K3: strict S5 (unchanged trigger = preserved). K4: the repair action is the branch A's own lines added (no label change). K5: deferred. The rules were settled after comparing the golden labels with DeepSeek V4.1 Flash; Sang checked the affected cases by hand. Backup of the earlier file: `golden_step3_final_v1_backup.csv`.

| Event | Scope before | Scope after | Rule |
|---|---|---|---|
| OpenHands/OpenHands#B17264 | expanded | preserved | K3: strict S5, install-once trigger unchanged; the action only installs more |
| QwenLM/qwen-code#B4979 | expanded | preserved | K3: strict S5, deferred-approval trigger unchanged; the action only restores one more frame |
| cline/cline#B13227 | bidirectional | expanded | K2: oversized timeout values are degenerate input under S1 |
| openai/codex#B42640 | bidirectional | expanded | K2: duplicate or non-identifier directive keys are malformed input under S1 |

## K1: the 13 `unknown` events settled from the repository (accepted by Sang, 2026-12-22)

Labelled by a Claude Opus subagent (high effort) reading the missing code with read-only git at B's parent and merge commits (`k1_lookup/<NAME>.json`). codex #5473 is `bidirectional` only if debug and alpha builds count as real use; otherwise `expanded`.

| Event | Scope before | Scope after | What the repository settled |
|---|---|---|---|
| Kilo-Org/kilocode#B15047 | unknown | expanded | The end-to-end test with the real SDK StreamableHTTP transport still collapses the probe to one GET at G+, so A's real use case stays. What left are explicit GETs that are not the stream probe (OAuth discovery, non-SSE A |
| OpenHands/OpenHands#B1588 | unknown | bidirectional | At G+ the removal sits only in BrowserOutputObservation.to_memory, but MicroAgent serializes history through to_dict, which B makes re-add the screenshot, so the micro-agent prompt (the case A fixed) leaves the scope. SW |
| OpenHands/OpenHands#B9097 | unknown | bidirectional | At G- the truncation ran on any context-window error with enable_history_truncation, whatever the condenser. At G+ it runs only when ConversationWindowCondenser is in the pipeline, which the repository adds only in the s |
| OpenHands/OpenHands#B9589 | unknown | preserved | The sync still runs before every step whenever a budget flag exists, because convo_stats is always supplied at every entry point found in the repository. The removed observation-time merge is subsumed: the draft-editor L |
| aaif-goose/goose#B2125 | unknown | expanded | At G- the only entry for deep links was Electron's 'open-url', which fires only on macOS, as the repository's own later comment states; so restricting it to non-'win32' removes no scenario that actually ran. B adds Windo |
| anomalyco/opencode#B1862 | unknown | bidirectional | At G- a global permission deny disabled the tools for every session. At G+ the decision reads agent.permission, and agent.ts merges the global cfg.permission only into agents listed under cfg.agent, so a user with only a |
| anomalyco/opencode#B24034 | unknown | expanded | The repository shows find.files only ever returns paths relative to the instance directory (ripgrep --files with cwd), so the new absolute-path bypass removes no case that A's repair handled. B adds editor mentions as a  |
| anomalyco/opencode#B64976 | unknown | expanded | The flushFocus and field-focus code at G- show that without an explicit visible the composer took native focus and showed the ring whenever the press was not on the field itself, and only one caller passed a ring state.  |
| anomalyco/opencode#B67023 | unknown | expanded | RequestSite.rejected and the workerd and SDK host code show that at G- the 403 check ran on the Node listener and ServerWorkerd.create, while the SDK's embedded workerd host served with no RequestSite middleware and expo |
| google-gemini/gemini-cli#B25079 | unknown | bidirectional | The repository shows ExecutionLifecycleService.kill is called directly, not only through ShellExecutionService.kill, when a running background shell is dismissed; at G- that path destroyed the PTY in the handle's kill ca |
| google-gemini/gemini-cli#B26339 | unknown | expanded | The call sites settle what the input left open: Ctrl+C calls cancelOngoingRequest() with the default clearBuffer=true, so Ctrl+C during a confirmation now clears the buffer, while Escape passes false and now keeps the bu |
| openai/codex#B5473 | unknown | bidirectional | At G+ the repair covers more inputs and paths (LocalShellCall, compaction), but error_or_panic panics before the synthetic output is added in debug builds and any 'alpha' version, and the repository's own tests assert th |
| openai/codex#B59987 | unknown | preserved | The fallback decision lives in StaticModelsManager::get_default_model, which B does not change and which fetches the catalog itself, so the changed pre-refresh guard (configured_runtime vs Feature::RuntimeAgentInstances) |

## Hard-to-code events set to `unknown` (Sang, 2026-12-22)

Sang reviewed the events that DeepSeek V4.1 Flash labelled `unknown` in both of its full runs (v2 and v8) and judged all 7 hard to code from the code shown; under the new rule for `unknown` (see `reviewer_decisions.md`) they are `unknown` in the golden set. Backup before this change: `golden_step3_final_v2_backup.csv`.

| Event | Scope before | Scope after |
|---|---|---|
| OpenHands/OpenHands#B4057 | preserved | unknown |
| OpenHands/OpenHands#B9097 | bidirectional | unknown |
| anomalyco/opencode#B63211 | expanded | unknown |
| anomalyco/opencode#B68640 | preserved | unknown |
| google-gemini/gemini-cli#B24941 | expanded | unknown |
| openai/codex#B39520 | expanded | unknown |
| openai/codex#B5473 | bidirectional | unknown |
