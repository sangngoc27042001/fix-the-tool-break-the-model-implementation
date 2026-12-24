# Environment variables and platform (20 items)

Question: does **Environment variables and platform** apply to the trigger condition of this event?

## 1. OpenHands/OpenHands#B17617: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/OpenHands/OpenHands/pull/17617
- Repair action: when building a Canvas link or URL that leaves the SPA, the program prefixes the Canvas base path (and resolves against the origin), leaving URLs that already carry an origin unchanged
- Decision path: buildAgentCanvasPath/buildAgentCanvasUrl (src/utils/base-path.ts, read via gh pr diff and gh api) test hasOwnOrigin(path) (scheme regex or '//'), then whether getAgentCanvasBasePath() is non-empty (from import.meta.env.VITE_BASE_PATH or a window-injected value) before prefixing; call sites invoke these helpers unconditionally.
- Why: Whether a prefix is applied depends on the base path read from the VITE_BASE_PATH environment variable (or a window-injected value); with none set, the path is only normalized.
- Evidence: `const basePath = getAgentCanvasBasePath();
  if (!basePath) return normalizedPath;`
- Rule: K1 (gh pr diff / gh api)
- Your answer: 

## 2. OpenHands/OpenHands#B18491: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/18491
- Repair action: when streamed text extends what is already revealed, the program reveals it progressively on an animation-frame clock (now at a steady reading pace, and also for a finished agent message still being revealed) instead of snapping to the full text
- Decision path: useStreamedText snaps if `!target.startsWith(revealedRef.current)` or requestAnimationFrame is missing, returns if fully revealed, else animates with PACE/MAX_LAG_MS; EventMessageComponent always calls the hook, choosing the delta content or (new in B) the finished agent reply as target, and keeps the streaming bubble while `streamedContent.length < finishedReply.length`.
- Why: The requestAnimationFrame availability test is a defensive guard for non-browser runs (tests/SSR), not a check that separates real use cases of the reveal.
- Evidence: `typeof requestAnimationFrame !== "function"`
- Rule: R6, prompt defensive-check exclusion
- Your answer: 

## 3. OpenHands/OpenHands#B6187: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/6187
- Repair action: When multi-line CLI input is enabled, the program reads lines until '/exit' and joins them instead of reading a single line.
- Decision path: read_input tests its cli_multiline_input argument and performs the read itself; callers pass config.cli_multiline_input. B's new read_task calls read_input only when no file/task arg is given and stdin is not a TTY.
- Why: B's new caller check uses terminal identification (stdin is a TTY or not) to decide whether to read input there.
- Evidence: `elif not sys.stdin.isatty():`
- Rule: taxonomy basis 4; R6
- Your answer: 

## 4. QwenLM/qwen-code#B14245: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/14245
- Repair action: When the base URL's host is a DashScope-compatible endpoint (at G+ any *.maas.aliyuncs.com host, not only token-plan.), the program selects the DashScope provider so requests get cache control and DashScope headers.
- Decision path: The static predicate isDashScopeProvider checks authType, missing baseUrl, the parsed hostname against regional hosts, maas, internal, alicloudapi suffixes and a proxy URL match; the provider factory (not shown) uses it to choose the DashScope provider implementation.
- Why: The proxy match compares the base URL with getDashscopeProxyBaseUrl(), which the debug text names as the DASHSCOPE_PROXY_BASE_URL variable.
- Evidence: ``DASHSCOPE_PROXY_BASE_URL is configured but the request baseUrl does not match.``
- Rule: R5 (inferred from name/text); taxonomy basis 4
- Your answer: 

## 5. QwenLM/qwen-code#B18282: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/18282
- Repair action: when the bot PAT secrets are absent, the workflow falls back to github.token and the github-actions[bot] login instead of resolving the bot identity with gh api user
- Decision path: Each affected step computes HAS_BOT_PAT in its env from the secrets, and its shell tests `if [ "$HAS_BOT_PAT" = 'true' ]`; the GH_TOKEN expression falls back with `|| github.token`; the publish step exports BOT_LOGIN for triage-publish.mjs.
- Why: The env variable only carries whether the repository secrets are set; the deciding information is configured secrets (Configured settings).
- Evidence: `HAS_BOT_PAT: "${{ (secrets.QWEN_CODE_BOT_TOKEN || secrets.CI_BOT_PAT) != '' }}"`
- Rule: taxonomy basis 3 (secrets), source-wins reasoning (R15)
- Your answer: 

## 6. QwenLM/qwen-code#B2423: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/2423
- Repair action: when writing a new file and no default file encoding is configured, the program auto-detects whether to write a UTF-8 BOM via needsUtf8Bom (BOM for some extensions on non-UTF-8 Windows) instead of always writing UTF-8 without BOM
- Decision path: EditToolInvocation/WriteFile inline test the configured userEncoding (UTF8_BOM -> true; undefined -> needsUtf8Bom(file_path)); needsUtf8Bom checks the extension and os.platform() === 'win32' with a non-UTF-8 system encoding; the result is passed as bom to writeTextFile, which writes the BOM.
- Why: Per the repository (K1), needsUtf8Bom decides by the OS platform and system encoding.
- Evidence: `if (os.platform() !== 'win32') { cachedIsNonUtf8Windows = false; } else { const sysEnc = getSystemEncoding();`
- Rule: K1 (gh api at merge commit), R5
- Your answer: 

## 7. QwenLM/qwen-code#B4124: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: process.cwd() and os.homedir() are fallback values used in the result, not environment or platform tests that decide the repair.
- Evidence: `const baseCwd = cwd || process.cwd();`
- Rule: prompt Step 1 (helpers that only compute values excluded)
- Your answer: 

## 8. QwenLM/qwen-code#B4824: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/4824
- Repair action: when a UserQuery, Cron or Hook turn starts after the idle gap exceeds the configured threshold (or, new in B, when memory pressure reaches hard/critical), the program clears old compactable tool results in the API history
- Decision path: sendMessageStream tests `shouldCompact` (message type UserQuery/Cron/Hook, changed by B) before calling microcompactHistory, whose helper evaluateTimeBasedTrigger compares the idle gap with settings.toolResultsThresholdMinutes; B's new compact_history step in MemoryPressureMonitor calls microcompactHistory with a timestamp and a threshold forced to 0 so the trigger always fires.
- Why: The only env var (QWEN_MC_KEEP_RECENT) sets how many results to keep, a value the action uses, not whether compaction runs; B did not touch it.
- Evidence: `const envKeep = process.env['QWEN_MC_KEEP_RECENT'];`
- Rule: Step 1 (value-computing helper excluded), R6
- Your answer: 

## 9. QwenLM/qwen-code#B4893: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/4893
- Repair action: when the idle-time trigger fires (or the caller forces it, as /compress-fast now does), the program clears old compactable tool results and media parts from history while keeping the most recent N
- Decision path: In microcompactHistory: `opts?.force ? {gapMs:0} : evaluateTimeBasedTrigger(lastApiCompletionTimestamp, settings)` then `if (!trigger) return`; compressFast passes `{force:true}`. evaluateTimeBasedTrigger (separate helper, body not shown) decides the idle-gap case.
- Why: QWEN_MC_KEEP_RECENT only sets how many recent results are kept (a quantity used by the action), not whether microcompaction runs.
- Evidence: `const envKeep = process.env['QWEN_MC_KEEP_RECENT'];`
- Rule: prompt Step 1 (value-computing helpers excluded), R6
- Your answer: 

## 10. QwenLM/qwen-code#B7039: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/7039
- Repair action: when a model stream ends invalid (no finish reason, no content, or now no visible progress after a tool result), the program throws InvalidStreamError so the invalid-stream retry re-requests
- Decision path: processStreamResponse tests streamError === null, !hasToolCall and (!hasFinishReason || !hasAnyContent || lacksVisibleToolResultProgress); in the retry loop B added a branch that sends NO_TOOL_RESULT_PROGRESS_MAX_TOKENS to output-token escalation when !hasUserMaxTokensOverride (config max_tokens or env QWEN_CODE_MAX_OUTPUT_TOKENS) and shouldEscalateMaxOutputTokens (token limit comparison); otherwise retry runs while invalidStreamRetryCount < maxInvalidStreamRetries.
- Why: The same override test reads QWEN_CODE_MAX_OUTPUT_TOKENS from the process environment, which decides whether the case is retried or escalated.
- Evidence: `const parsedEnvMaxTokens = parsePositiveIntegerEnvValue(process.env['QWEN_CODE_MAX_OUTPUT_TOKENS']);`
- Rule: R6 (B-added check)
- Your answer: 

## 11. aaif-goose/goose#B12919: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/aaif-goose/goose/pull/12919
- Repair action: when a recipe/bot deep link arrives, the program delivers it to an existing regular chat window (getRegularWindows, now with a start-recipe IPC) instead of a standalone app window or always a new window, creating a window only when none exists
- Decision path: handleRecipeDeepLink: regularWindows = getRegularWindows(); target = focused regular window or regularWindows[0]; `if (targetWindow)` reuse and deliver (queued until react-ready), else createChat. Both the second-instance (non-darwin) and open-url handlers route bot/recipe hostnames to it.
- Why: The platform tests only choose which OS event wires in the link; both paths reach handleRecipeDeepLink, so the platform does not exclude any situation of the repair.
- Evidence: `if (parsedUrl.hostname === 'bot' || parsedUrl.hostname === 'recipe') {
      await handleRecipeDeepLink(url, parsedUrl);`
- Rule: R6, S6
- Your answer: 

## 12. aaif-goose/goose#B6210: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: The open-url path, where B changed the deferral, runs only on non-Windows platforms, so the platform check limits where it applies.
- Evidence: `app.on('open-url', async (_event, url) => {
  if (process.platform !== 'win32') {`
- Rule: R6, basis guidance (platform)
- Your answer: 

## 13. aaif-goose/goose#B9737: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/aaif-goose/goose/pull/9737
- Repair action: when goose runs as the desktop app (or the flag is set explicitly), the program resolves PATH from a login shell for extensions and hooks (B makes spawned subagents inherit the parent's setting)
- Decision path: resolve_use_login_shell_path(explicit, platform) returns `explicit.unwrap_or(matches!(platform, GoosePlatform::GooseDesktop))`; Agent::with_config passes the result to ExtensionManager and HookManager; summon now calls `.with_use_login_shell_path(self.context.use_login_shell_path)` on the subagent config.
- Why: GoosePlatform is the host product (desktop vs CLI) given as a creation option to AgentConfig, not the OS, environment variable or terminal; it is a caller-supplied option.
- Evidence: `explicit.unwrap_or(matches!(platform, GoosePlatform::GooseDesktop))`
- Rule: R16, R8
- Your answer: 

## 14. anomalyco/opencode#B20772: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/20772
- Repair action: when launching the opencode binary, the program uses cross-spawn (which handles Windows shims) instead of node spawn
- Decision path: The SDK's createOpencodeServer/createOpencodeTui now call cross-spawn `launch` on every path; no runtime condition in shown code decides it (the platform handling is inside cross-spawn).
- Why: The repair runs on every call path; the platform tests in stop() belong to the teardown behaviour, not to the cross-spawn launch that A's changed line concerns.
- Evidence: `import launch from "cross-spawn"`
- Rule: S6, S3
- Your answer: 

## 15. anomalyco/opencode#B42648: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/anomalyco/opencode/pull/42648
- Repair action: when choosing the Vertex AI endpoint, the program maps the location to the right host: global, the REP host for the eu/us multi-regions (B now also for native Vertex), or the regional host
- Decision path: googleVertexEndpoint(location) tests location === "global" and location === "eu" || "us"; location is resolved upstream from provider.options.location or the env vars GOOGLE_VERTEX_LOCATION / GOOGLE_CLOUD_LOCATION / VERTEX_LOCATION (default us-central1).
- Why: The location value tested by the endpoint helper usually comes from process environment variables (with config options taking precedence), so the decision reads env-derived data.
- Evidence: `provider.options?.location ?? env["GOOGLE_VERTEX_LOCATION"] ?? env["GOOGLE_CLOUD_LOCATION"] ?? env["VERTEX_LOCATION"] ?? "us-central1"`
- Rule: prompt boundary (argument carrying data: score its source)
- Your answer: 

## 16. anomalyco/opencode#B6420: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/6420
- Repair action: when a SKILL.md matches the Claude skills glob under a .claude directory, the program loads it as a skill (B: .claude dirs walked up from the directory to the worktree, plus ~/.claude if it exists)
- Decision path: In Skill.state: Filesystem.up finds `.claude` dirs between Instance.directory and worktree; `if (await exists(globalClaude)) claudeDirs.push(globalClaude)`; CLAUDE_SKILL_GLOB ("skills/**/SKILL.md", changed by B) scanned in each dir; addSkill skips unparsable files.
- Why: Global.Path.home reads OPENCODE_TEST_HOME only to compute the home path (a test override); the decision is whether the .claude directory exists on disk.
- Evidence: `if (await exists(globalClaude)) {`
- Rule: prompt (helpers that compute a value are left out)
- Your answer: 

## 17. cline/cline#B6320: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/cline/cline/pull/6320
- Repair action: when the checkpoint workspace path is inaccessible or is a protected directory (home, Desktop, Documents, Downloads), the program refuses to create checkpoints; B moves this into validateWorkspacePath and applies it to every passed workspace root
- Decision path: validateWorkspacePath tests access(workspacePath, R_OK) and a switch comparing the path with os.homedir(), getDesktopDir() and the home Documents/Downloads paths; CheckpointTracker.create calls it for each path after the enableCheckpointsSetting and git-installed checks.
- Why: The check compares the workspace path with well-known user directories and tests read access; that is filesystem path information, the OS home dir is only the reference value, not an environment/platform test.
- Evidence: `switch (workspacePath) { case homedir: throw new Error("Cannot use checkpoints in home directory")`
- Rule: basis taxonomy (filesystem paths)
- Your answer: 

## 18. google-gemini/gemini-cli#B15006: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/15006
- Repair action: when a shell command is chained, the program requires every sub-command to be allowed before auto-approving it (now also in the policy engine's ALLOW rules)
- Decision path: PolicyEngine.check now tests `SHELL_TOOL_NAMES.includes(toolCall.name) && rule.decision === PolicyDecision.ALLOW` and `if (command)`, then splits the command and checks each sub-command; isShellInvocationAllowlisted (moved) parses segments and matches each against allowlist patterns.
- Why: Platform only chooses which parser splits the command (getShellConfiguration); it does not decide whether the per-segment check runs.
- Evidence: `if (configuration.shell === 'powershell') {`
- Rule: prompt: value-resolving helpers are off the decision path
- Your answer: 

## 19. QwenLM/qwen-code#B4943: suggest **yes** (sure; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/4943
- Repair action: when bare mode (or, new in B, safe mode) is active, the program drops settings-driven customizations (core tools, permissions, hooks, MCP servers, slash-command denylist, sandbox settings) from the startup config
- Decision path: loadCliConfig tests `bareMode || safeMode` inline at each settings field; safeMode is computed from argv.safeMode or isSafeModeEnv() (QWEN_CODE_SAFE_MODE), and derived flags (bareMode, disableAllHooks, enableManagedAutoMemory false) are passed into Config, whose getters (getBareMode/isSafeMode) are tested by downstream code.
- Why: Safe mode is switched on by the QWEN_CODE_SAFE_MODE env var when the flag is absent (bare mode by QWEN_CODE_SIMPLE); confirmed with gh pr diff since safe-mode.ts is cut.
- Evidence: `const safeMode = argv.safeMode !== undefined ? argv.safeMode : isSafeModeEnv();`
- Rule: K1
- Your answer: 

## 20. QwenLM/qwen-code#B6234: suggest **yes** (sure; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/6234
- Repair action: when a response is truncated at MAX_TOKENS, the program runs multi-turn continuation recovery (now also directly when escalation would be a no-op)
- Decision path: sendMessageStream branches inline on `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride` (override from samplingParams or the QWEN_CODE_MAX_OUTPUT_TOKENS env, gh), then loops while recoveryFinishReason is MAX_TOKENS and recoveryCount < limit, skipping turns with a functionCall.
- Why: The user override that disables the handling includes the QWEN_CODE_MAX_OUTPUT_TOKENS environment variable (gh at merge commit).
- Evidence: `parsedEnvMaxTokens !== undefined;`
- Rule: K1 (gh api)
- Your answer: 
