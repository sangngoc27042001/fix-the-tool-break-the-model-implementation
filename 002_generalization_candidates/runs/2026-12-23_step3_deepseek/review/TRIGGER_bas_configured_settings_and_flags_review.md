# Configured settings and flags (40 items)

Question: does **Configured settings and flags** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B12871: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/Kilo-Org/kilocode/pull/12871
- Repair action: when the CLI source inputs (workspace package dependency closure, lockfile, patches, scripts, selected env) no longer match the stored version metadata, the program treats the bundled CLI binary as stale and rebuilds it
- Decision path: main computes ready (file exists with resources), forceRebuild and --compiled flags from process.argv, and stale via the predicate isStale (hash vs stored input/target/kind; missing version file or failed hash handled in catch/if); `if (ready && !rebuild) return`, then main removes the binary and calls ensureBuiltBinary.
- Why: The deciding code reads command-line flags directly (--force, and B's new --compiled, which enters the staleness test); these are run-time option flags read by the deciding code, not function arguments.
- Evidence: `const compiledOnly = process.argv.includes("--compiled")`
- Rule: prompt basis source rule
- Your answer: 

## 2. Kilo-Org/kilocode#B13340: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: threshold_percent decides compaction itself, not whether the provider-reported baseline is used, which is A's repair that B changed.
- Evidence: `const percent = input.cfg.compaction?.threshold_percent`
- Rule: S3
- Your answer: 

## 3. Kilo-Org/kilocode#B9746: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: The decision reads approved/denied permission rules and approval state, which is Permission/approval state rather than a configuration value read directly.
- Evidence: `Permission.evaluate(entry.info.permission, pattern, entry.ruleset, approved)`
- Rule: prompt basis rule
- Your answer: 

## 4. OpenHands/OpenHands#B17617: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/17617
- Repair action: when building a Canvas link or URL that leaves the SPA, the program prefixes the Canvas base path (and resolves against the origin), leaving URLs that already carry an origin unchanged
- Decision path: buildAgentCanvasPath/buildAgentCanvasUrl (src/utils/base-path.ts, read via gh pr diff and gh api) test hasOwnOrigin(path) (scheme regex or '//'), then whether getAgentCanvasBasePath() is non-empty (from import.meta.env.VITE_BASE_PATH or a window-injected value) before prefixing; call sites invoke these helpers unconditionally.
- Why: The base path comes from a build-time environment variable (import.meta.env.VITE_BASE_PATH) or a window-injected global, not from a settings object or feature flag read by the code.
- Evidence: `const envPath = normalizeBasePath(import.meta.env.VITE_BASE_PATH);`
- Rule: K1 (gh api), prompt basis source rule
- Your answer: 

## 5. OpenHands/OpenHands#B19256: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/OpenHands/OpenHands/pull/19256
- Repair action: when a launched service can no longer keep running (automation backend exits during startup, or now the ingress/static server keeps exiting), the launcher stops every service and reports through the stack-failure callback (onStackFailure, formerly onAutomationStartupFailure)
- Decision path: spawnService's exit handler tests `code !== 0 && !shuttingDown` and calls the caller-passed `options.onUnexpectedExit`; superviseService's callback tests `restarts < maxRestarts` before stopping the stack; the automation path keeps `ready || isProcessRunning(proc) || shuttingDown` in watchAutomationStartup.
- Why: The checks read process exit state, a restart count and whether the caller passed onUnexpectedExit; useStaticMode/launchFrontend only decide which services are started at all, not whether the stack-failure repair runs.
- Evidence: `if (code !== 0 && !shuttingDown) { options.onUnexpectedExit?.(code ?? `signal ${signal}`);`
- Rule: R6, prompt Step 1 (decision path)
- Your answer: 

## 6. OpenHands/OpenHands#B20021: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/20021
- Repair action: when a Local conversation's origin serves an editor and the runtime is ready or (after B) the conversation is paused, the program runs the /vscode/status capability probe and gates the VS Code URL query on it
- Decision path: Inline in useUnifiedVSCodeUrl: statusQuery enabled when `!isCloud && originServesEditor && canQueryLocalEditor && !!conversationId`, with canQueryLocalEditor = runtimeIsReady || isExecutionPaused(execution_status); localQuery additionally needs editorIsAvailable.
- Why: originServesEditor comes from getOriginVSCodeBasePath(), the deployment-configured editor base path, and excludes origins with no editor.
- Evidence: `const originBasePath = getOriginVSCodeBasePath();
  const originServesEditor = originBasePath !== null;`
- Rule: prompt basis rule
- Your answer: 

## 7. OpenHands/OpenHands#B7739: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/7739
- Repair action: When the dataset is not SWE-Gym, the program uses the official SWE-Bench instance image instead of the OpenHands image.
- Decision path: get_config computes use_swebench_official_image from metadata.dataset and passes it to get_instance_docker_image, which tests the swebench_official_image argument and builds the official image name.
- Why: The flag is computed from the eval run's configured dataset name (metadata.dataset), a lexical test on a configured value.
- Evidence: `use_swebench_official_image = 'swe-gym' not in metadata.dataset.lower()`
- Rule: R15
- Your answer: 

## 8. QwenLM/qwen-code#B1060: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/1060
- Repair action: when the bundled ripgrep binary is not available (or the built-in is disabled), the program falls back to the system rg command
- Decision path: performRipgrepSearch passes config.getUseBuiltinRipgrep() to getRipgrepCommand, which tests `if (useBuiltin)` and `if (rgPath && (await fileExists(rgPath)))` (getBuiltinRipgrep returns null on unsupported platform/arch) and otherwise calls getSystemRipgrep(); the caller then throws if the result is null.
- Why: At the point of decision useBuiltin is a function argument; the setting is read by the caller and only passed along.
- Evidence: `export async function getRipgrepCommand(
  useBuiltin: boolean = true,`
- Rule: prompt (decide by where the value comes from at the decision), R7
- Your answer: 

## 9. QwenLM/qwen-code#B12531: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/12531
- Repair action: when a saved permission or disabled-tool rule names an MCP tool by its pre-normalization (raw or legacy) spelling, the program still matches it to the normalized registered tool (B narrowed this: legacy aliases only with a preserved server boundary, grants guarded against colliding servers, and a restrictive-only fallback for deny/ask lists)
- Decision path: matchesRule's MCP branch picks `restrictive && canonicalCtxToolName.startsWith('mcp__') ? matchesToolPattern(...) : matchesMcpName(...)` and returns false on no match; matchesMcpName/matchesMcpPattern compare the rule against registered, raw and published legacy spellings (resolveLegacyMcpSpelling requires the alias in toolAliases); matchesRestrictiveMcpName is the deny-only fallback; permissionAliases filters aliases with legacyReductionVouchesForServer; hasAmbiguousMcpGrant guards grants (its caller is not shown).
- Why: The value tested lexically is the saved permission or disabled-tool rule from settings (rule.toolName), so the source category applies.
- Evidence: `matchesMcpName(
            rule.toolName,`
- Rule: R15, boundary pattern (argument carrying data)
- Your answer: 

## 10. QwenLM/qwen-code#B14509: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/14509
- Repair action: When a configured credential key (active or, at G+ in recovery, previous) is missing, not base64 or not 32 bytes, the program rejects it with an error naming the (JSON-escaped) key ID instead of continuing.
- Decision path: decodeKey checks blank and catches the Base64 IllegalArgumentException; the private constructor checks byte length; fromBase64 runs decodeKey for the active key and each previous key, and B's WorkspaceRecoveryCommand now passes the previous-key map.
- Why: The values tested are the configured credential keys (credential-key and previous-credential-keys settings), passed through as the data being examined.
- Evidence: `if (encodedKey == null || encodedKey.isBlank()) {`
- Rule: prompt boundary (argument carrying settings data = settings)
- Your answer: 

## 11. QwenLM/qwen-code#B16445: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/16445
- Repair action: when a Session's saved hosted-workspace profile is one of the search profiles (after B also hosted-workspace-files/1), the turn advertises the glob tool
- Decision path: HostedWorkspaceToolTurn's declaration method returns early for residentWorkspace and the read profile, then calls the predicate isHostedWorkspaceSearchProfile (which B widened) and includes HOSTED_GLOB_TOOL via `search ? [...] : []`. Repair action choice uncertain: A's changed line is a schema `additionalProperties: false`.
- Why: The profile is the Session's own saved creation-time profile, not a configuration or settings value read by the code (R16).
- Evidence: `const search = isHostedWorkspaceSearchProfile(this.profile);`
- Rule: R16
- Your answer: 

## 12. QwenLM/qwen-code#B17218: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/17218
- Repair action: when a tool-result send records a repeated identical tool call that the loop detector flags, the program hard-stops the turn (LoopDetected, end interaction, return), now also for host-guarded sessions
- Decision path: For SendMessageType.ToolResult, each functionResponse part is fed to loopDetector.recordToolResultByCallId(...); if it returns true the client yields LoopDetected and returns. B removed the `!options?.toolLoopGuardsByHost` gate here and in the stream-loop checkAlwaysOnSafeties guard.
- Why: No configuration value is read on the shown stop path; model.loopProtection is mentioned only in a comment about the detector internals.
- Evidence: `// before the skipLoopDetection gate; model.loopProtection decides
          // whether they remind or stop.`
- Rule: prompt basis rule
- Your answer: 

## 13. QwenLM/qwen-code#B18726: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/18726
- Repair action: when a job runs on the self-hosted ECS pool, the workflow runs the pool-safe steps (restore ownership, sweep stale .qwen/.qwen.root-orig/trusted-ci-classifier entries, set up Maven); B reuses them via anchors in the Hosted Java E2E lanes it routes to ECS
- Decision path: Each step is guarded by `if: runner.environment == 'self-hosted'`; inside the sweep, each stale entry is removed only if it exists (`[ ! -e ] && [ ! -L ]` → continue). The runner environment is set by the job's runs-on routing (repository, kill-switch variable, trusted trigger).
- Why: The step guard reads the runner environment; the MAINTAINER_ECS_RUNNER_DISABLED variable only affects runs-on routing, which picks the machine rather than deciding the repair itself.
- Evidence: `runs-on: '${{ (github.repository == ''QwenLM/qwen-code'' && vars.MAINTAINER_ECS_RUNNER_DISABLED != ''true'' && ...`
- Rule: R6, prompt (job-level conditions)
- Your answer: 

## 14. QwenLM/qwen-code#B4124: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: The custom log directory being tested comes from the openAILoggingDir setting, and lexical tests on a configured value count as configured settings.
- Evidence: `const openAILogDir = resolveOpenAILogDir(
    contentGeneratorConfig?.openAILoggingDir,`
- Rule: R15; prompt data-argument boundary
- Your answer: 

## 15. QwenLM/qwen-code#B4172: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/4172
- Repair action: when the auto-memory recall has not settled, the program proceeds without it so the main request is not blocked, and aborts the pending recall on early-return and cleanup paths
- Decision path: Recall prefetch starts only when getManagedAutoMemoryEnabled() on UserQuery/Cron; tryConsumeMemoryPrefetch returns null unless the handle has settled and is unconsumed; early-return paths (max turns, token limit, arena signal, resetChat) call cancelPendingMemoryPrefetch.
- Why: The managed auto-memory setting decides whether the recall prefetch (and its non-blocking handling) exists at all.
- Evidence: `if (this.config.getManagedAutoMemoryEnabled()) {`
- Rule: prompt Configured settings
- Your answer: 

## 16. QwenLM/qwen-code#B4394: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/4394
- Repair action: when counting loaded memory files, the program counts only files whose name is a memory filename (excluding system context files such as output-language.md), now including QWEN.local.md
- Decision path: loadServerHierarchicalMemory filters with `memoryFilenames.has(path.basename(item.filePath))`, where the set is getAllGeminiMdFilenames() (the configured context filenames) plus LOCAL_CONTEXT_FILENAME.
- Why: The allowed names come from getAllGeminiMdFilenames(), which const.ts says holds the currently configured context filename(s), so the configured setting decides which files count.
- Evidence: `const memoryFilenames = new Set([...getAllGeminiMdFilenames(), LOCAL_CONTEXT_FILENAME]); // "currently configured filename for context files"`
- Rule: R9, R15
- Your answer: 

## 17. QwenLM/qwen-code#B6370: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: The roots are storage paths, a platform default and an environment variable, not configuration settings.
- Evidence: `raw = process.env[QWEN_ACP_LOCAL_READ_ROOTS_ENV],`
- Rule: taxonomy basis 3 vs 4/5
- Your answer: 

## 18. QwenLM/qwen-code#B6683: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/6683
- Repair action: when output is truncated at MAX_TOKENS, the program re-sends an escalated or continuation-recovery stream; B makes those follow-up streams retry (rollback + delay + RETRY) when they throw InvalidStreamError such as a leaked protocol tag
- Decision path: Outer guard in the send generator `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride`, then `shouldEscalateMaxOutputTokens` / the recovery while-loop (finish reason MAX_TOKENS, count < limit, hasFunctionCall skip) call the local streamWithInvalidStreamRetries, whose catch tests `instanceof InvalidStreamError` and `retryCount >= maxRetries`; processStreamResponse throws InvalidStreamError when `protocolTagDetector.leaked` (B dropped the !hasToolCall exemption).
- Why: The outer guard excludes turns where the user configured a max-tokens override, a setting-derived flag (definition not shown, inferred from its name).
- Evidence: `!maxTokensEscalated &&
          !hasUserMaxTokensOverride`
- Rule: R5, R6
- Your answer: 

## 19. QwenLM/qwen-code#B7028: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/7028
- Repair action: when ACP setModel persists a model selection, the program writes model.baseUrl as the disambiguator: the resolved route's baseUrl for a route selector, otherwise an empty-string tombstone that clears a stale one
- Decision path: In Session.setModel, `if (options.persistDefault ?? true)` gates persistence; inside, `resolvedRoute && !resolvedRoute.isRuntime ? (resolvedRoute.baseUrl ?? '') : ''` decides tombstone vs baseUrl; resolvedRoute comes from resolveAcpModelOption over config.getAllConfiguredModels().
- Why: The route that decides baseUrl versus tombstone is resolved against the configured model providers list.
- Evidence: `const resolvedRoute = resolveAcpModelOption(
      rawModelId,
      this.config.getAllConfiguredModels(),
    );`
- Rule: R9 (source category), basis boundary
- Your answer: 

## 20. QwenLM/qwen-code#B7039: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/7039
- Repair action: when a model stream ends invalid (no finish reason, no content, or now no visible progress after a tool result), the program throws InvalidStreamError so the invalid-stream retry re-requests
- Decision path: processStreamResponse tests streamError === null, !hasToolCall and (!hasFinishReason || !hasAnyContent || lacksVisibleToolResultProgress); in the retry loop B added a branch that sends NO_TOOL_RESULT_PROGRESS_MAX_TOKENS to output-token escalation when !hasUserMaxTokensOverride (config max_tokens or env QWEN_CODE_MAX_OUTPUT_TOKENS) and shouldEscalateMaxOutputTokens (token limit comparison); otherwise retry runs while invalidStreamRetryCount < maxInvalidStreamRetries.
- Why: B's new branch keeps a tool-result MAX_TOKENS case out of the invalid-stream retry only when no user max_tokens override is configured, read from the content-generator config.
- Evidence: `(cgConfig?.samplingParams?.max_tokens !== undefined && ... ) || parsedEnvMaxTokens !== undefined; ... !hasUserMaxTokensOverride &&`
- Rule: R6 (B-added check), R9
- Your answer: 

## 21. QwenLM/qwen-code#B7651: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/7651
- Repair action: when the estimated always-loaded context (context files plus, after B, the auto-memory section) exceeds 15% of the active model's context window, the program adds an oversized-context warning to Config.getWarnings()
- Decision path: buildMemoryContextWarning reads contextWindowSize from the content-generator/models config (or tokenLimit of the model), compares the estimated tokens with contextWindowSize * MEMORY_CONTEXT_WARNING_RATIO and returns the warning or undefined; getWarnings appends whatever it returns (B widened its input).
- Why: The threshold is derived from the context window size read from the content-generator / models configuration.
- Evidence: `this.getContentGeneratorConfig()?.contextWindowSize ?? this.modelsConfig.getGenerationConfig().contextWindowSize ??`
- Rule: taxonomy basis 3 (setting-derived thresholds)
- Your answer: 

## 22. aaif-goose/goose#B11916: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/11916
- Repair action: when the provider reports no cost, the program estimates the usage cost from pricing sources (custom provider config, canonical registry, bundled definitions), now through canonical provider aliases
- Decision path: resolve_usage_cost returns provider-reported cost when usage.cost is Some; otherwise it estimates only if provider_name is present and estimate_model_cost finds pricing (lookup across config-declared prices and the canonical catalog; body of resolve_pricing not shown at G+).
- Why: Whether an estimate exists depends on a pricing lookup whose first source is prices declared in the user's custom provider config file (per A's text and the custom_file_prices_drive_estimation test); the main test is the lookup outcome.
- Evidence: `estimate_model_cost("priced_gateway", "claude-sonnet-4-5", &used) // prices from custom provider config file`
- Rule: R9, K1 (PR text for body not shown)
- Your answer: 

## 23. aaif-goose/goose#B5741: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/5741
- Repair action: when stored OAuth credentials for an MCP server exist and still refresh, the program reuses them instead of redoing the browser OAuth flow, clearing them otherwise (B moves persistence into a CredentialStore installed on the AuthorizationManager so refreshed tokens are saved too)
- Decision path: oauth_flow installs GooseCredentialStore via set_credential_store, then `if auth_manager.initialize_from_store().await?` (store load returns None when the secret is missing) and `if auth_manager.refresh_token().await.is_ok()` decide reuse; otherwise credential_store.clear() and the full flow, ending with credential_store.save(...).
- Why: Whether reuse is attempted depends on a secret stored in goose's Config secret storage, and the taxonomy places stored secrets under configuration.
- Evidence: `match config.get_secret::<StoredCredentials>(&key) {
            Ok(credentials) => Ok(Some(credentials)),
            Err(_) => Ok(None),`
- Rule: R9 (source category), taxonomy def 3
- Your answer: 

## 24. anomalyco/opencode#B14060: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/anomalyco/opencode/pull/14060
- Repair action: when an external-directory access falls under a whitelisted directory (truncation glob, skill dirs), the agent's permission ruleset allows it instead of asking; B extends this default ruleset to the explore subagent, whose external_directory now asks instead of auto-denying
- Decision path: The decision is data: the external_directory rule map ("*": "ask" plus whitelistedDirs -> "allow") is matched against the accessed path by the permission evaluator; user config rules are merged after it but B did not change that merge.
- Why: The allow/ask choice comes from built-in default rules matched against the path (skill dirs, truncation glob); the user-config merge is a generic precedence step that B did not touch and that does not specifically decide this repair.
- Evidence: `external_directory: { "*": "ask", ...Object.fromEntries(whitelistedDirs.map((dir) => [dir, "allow"])) },`
- Rule: R6, R12
- Your answer: 

## 25. anomalyco/opencode#B20602: suggest **yes** (lean; DeepSeek p=0.48)

- B: https://github.com/anomalyco/opencode/pull/20602
- Repair action: when the preferred shell is unsuitable (denied like fish/nu for acceptable use, or not resolvable), the program falls back to another shell (Windows: pwsh/powershell/git-bash/COMSPEC; else zsh/bash/sh); B adds a configured shell, a META table and an existence check
- Decision path: preferred/acceptable(configShell): `if (configShell) return select(configShell[, {acceptable:true}])` else select(process.env.SHELL); select tests `file && (!opts?.acceptable || ok(file))` (ok reads META deny), then resolve(file) (stat/which), then `process.platform === "win32"` -> win()[0] else fallback(); Pty.create uses `input.command || Shell.preferred(cfg.shell)`.
- Why: The shell that is checked and possibly replaced now comes from the user's config (cfg.shell) when set.
- Evidence: `const cfg = yield* config.get()
      ...
      const command = input.command || Shell.preferred(cfg.shell)`
- Rule: basis boundary (argument carrying examined data), R15
- Your answer: 

## 26. anomalyco/opencode#B25596: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/25596
- Repair action: when a server password is set (from the caller's credentials or OPENCODE_SERVER_PASSWORD), the program builds a Basic Authorization header and attaches it to the client's requests (worker fetch: only if no Authorization header is present)
- Decision path: ServerAuth.header tests `password = credentials?.password ?? Flag.OPENCODE_SERVER_PASSWORD; if (!password) return undefined`; worker fetch tests `if (auth && !headers[...])` before attaching. acp/run/attach/plugin call ServerAuth.headers(...) unconditionally, passing CLI credentials.
- Why: The password comes from the caller's credentials or Flag.OPENCODE_SERVER_PASSWORD, an environment-backed flag, so it counts as Environment variables, not Configured settings. [re-checked under R25]
- Evidence: `const password = credentials?.password ?? Flag.OPENCODE_SERVER_PASSWORD`
- Rule: R25
- Your answer: 

## 27. anomalyco/opencode#B68329: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/anomalyco/opencode/pull/68329
- Repair action: when a step or shell job is interrupted (not by the user) while a handoff is prepared (daemon ticket, or now a planned Code Mode handoff), the program leaves the tool calls unsettled / keeps the command running for the next server instead of settling or stopping them
- Decision path: step.ts: `(streamInterrupted || tools.interrupted) && tools.declines.length === 0 && input.interruption?.() !== 'user' && handingOff()` then Effect.interrupt; handingOff = `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`; the same is passed to tools as `handoff:`. shell plugin: onInterrupt `shell.handoffPrepared(info.id) ? void : stop`, where handoffPrepared(id) = `daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`.
- Why: At the point of decision the code tests caller-supplied callbacks; the full_codemode setting is read only inside the callback's source (not shown).
- Evidence: `readonly codeModeHandoffPrepared?: () => boolean`
- Rule: prompt basis (decide by source at point of decision), R8
- Your answer: 

## 28. google-gemini/gemini-cli#B11624: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/11624
- Repair action: when a request fails with a quota error for a Google-login user, the program calls the fallback handler and either retries on the fallback model or stops instead of auto-executing
- Decision path: retryWithBackoff catch: `classifiedError = classifyGoogleError(error)` (error-classification layer, body not shown), `instanceof TerminalQuotaError` / `instanceof RetryableQuotaError` with `attempt >= maxAttempts`, then `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE)` calling onPersistent429 and `if (fallbackModel)` continue. The UI fallback handler: `config.isInFallbackMode()`, `contentGeneratorConfig.authType !== LOGIN_WITH_GOOGLE`, `error instanceof TerminalQuotaError` (dialog vs stop).
- Why: No check reads a user setting or feature flag; authType is auth identity and maxAttempts comes from retry options.
- Evidence: `contentGeneratorConfig.authType !== AuthType.LOGIN_WITH_GOOGLE`
- Rule: taxonomy basis 2 vs 3
- Your answer: 

## 29. google-gemini/gemini-cli#B17245: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/google-gemini/gemini-cli/pull/17245
- Repair action: when a string holds a ${...} placeholder, the program replaces it with the value from the variable context and leaves it unchanged when the key is missing.
- Decision path: The ternary on context[key] inside hydrateString decides each substitution; recursivelyHydrateStrings only routes string values to it, and B adds new call sites (hooks, skills, agents) with extension settings merged into the context.
- Why: The deciding code only looks up a variable key in the context; settings values are data flowing into the context, not a setting read by the check.
- Evidence: `context[key] == null ? match : context[key],`
- Rule: R9, prompt boundary 'argument that carries data'
- Your answer: 

## 30. google-gemini/gemini-cli#B17422: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/17422
- Repair action: when a tool name refers to a subagent, the program skips registering it in the subagent's tool registry to prevent recursion (B: also when the tool list is omitted and all parent tools are inherited)
- Decision path: registerToolByName (B's helper that checks and acts): `if (allAgentNames.has(toolName)) return`. create() calls it for string refs under `if (definition.toolConfig)` and, new in B, for every parent tool name in the else branch.
- Why: `definition.toolConfig` is a field of the agent definition passed in, not a value read from user settings or flags; the main check is a registry lookup.
- Evidence: `if (definition.toolConfig) {`
- Rule: prompt (argument carrying data: score what it is)
- Your answer: 

## 31. google-gemini/gemini-cli#B18470: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: The decision reads path containment against workspace dirs and a caller-passed mode, not a settings value read directly by the deciding code.
- Evidence: `checkType: 'read' | 'write' = 'write',`
- Rule: R8; gh pr diff (K1)
- Your answer: 

## 32. google-gemini/gemini-cli#B19010: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/19010
- Repair action: when height is constrained and content overflows, the program truncates history/tool/confirmation content to the available height and shows the Ctrl+O 'show more lines' hint (new in B: also in standard-buffer mode for the last response, with the hint shown only in alternate-buffer mode)
- Decision path: MainContent computes isExpandable (index after the last user prompt) and availableTerminalHeight (`constrainHeight || !isExpandable`) and passes them as props; ToolConfirmationQueue computes availableContentHeight from constrainHeight; ToolGroupMessage computes hasOverflow and renders ShowMoreLines with constrainHeight && isExpandable; ShowMoreLines tests isAlternateBuffer, isOverflowing, constrainHeight and streamingState.
- Why: Alternate-buffer mode, which B now tests directly in ShowMoreLines, comes from the useAlternateBuffer hook reading the UI setting (hook body not shown).
- Evidence: `if ( !isAlternateBuffer || !isOverflowing || !constrainHeight ||`
- Rule: R5 (inferred from hook name), K1
- Your answer: 

## 33. google-gemini/gemini-cli#B22231: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/22231
- Repair action: when an environment variable value matches a secret pattern in NEVER_ALLOWED_VALUE_PATTERNS, the program removes it from the environment passed to a spawned process
- Decision path: sanitizeEnvironment (via sandboxManager.prepareCommand) returns early when redaction is disabled and not strict, else calls shouldRedactEnvironmentVariable per variable, which tests the value patterns B bounded (code read via gh api at merge commit).
- Why: At the deciding code the redaction flag and lists arrive in a caller-passed config object, and the changed rule tests env values; settings are not read directly.
- Evidence: `config: EnvironmentSanitizationConfig,`
- Rule: R8, R15 source-at-decision
- Your answer: 

## 34. google-gemini/gemini-cli#B5624: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/google-gemini/gemini-cli/pull/5624
- Repair action: when console messages are emitted in the patched console (new in B: non-interactive mode routes them to stderr), the program redirects them away from normal output and drops debug messages unless debug mode is on
- Decision path: runNonInteractive constructs ConsolePatcher with stderr: true and debugMode from config and calls patch() to install it; the patched method tests params.stderr and `type !== 'debug' || params.debugMode`.
- Why: At the decision point debugMode and stderr are creation-time params of the patcher (caller-supplied), not settings read by the deciding code.
- Evidence: `if (type !== 'debug' || this.params.debugMode) {`
- Rule: R16
- Your answer: 

## 35. google-gemini/gemini-cli#B6178: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/6178
- Repair action: when a path (after fully resolving symlinks, including non-existent targets) is not within any workspace root, the program rejects it by returning false
- Decision path: isPathWithinWorkspace calls fullyResolvedPath (B's new ENOENT/symlink rule; other resolution failures throw and are caught as false), then loops over this.directories calling the predicate isPathWithinRoot.
- Why: The deciding code does not read configuration; it compares resolved paths against the stored workspace-root paths, which is filesystem path containment.
- Evidence: `for (const dir of this.directories) {
        if (this.isPathWithinRoot(fullyResolvedPath, dir)) {`
- Rule: prompt basis source rule
- Your answer: 

## 36. google-gemini/gemini-cli#B7118: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/7118
- Repair action: when Kitty protocol is enabled and input starts with a CSI sequence, the program buffers it, parses complete sequences into proper key events (now peeling off several per chunk and covering more key forms) and broadcasts them instead of leaking raw fragments
- Decision path: In handleKeypress: `kittyProtocolEnabled` and `kittySequenceBuffer || key.sequence.startsWith(ESC[) && not paste/focus prefixes`; then parseKittyPrefix (regexes on the sequence) returns a key or null, and the loop broadcasts each parsed prefix; overflow check against MAX_KITTY_SEQUENCE_LENGTH (raised to 32).
- Why: kittyProtocolEnabled is a provider prop that comes from terminal detection (detectAndEnableKittyProtocol, checked with gh), not from settings; config.getDebugMode only gates logging.
- Evidence: `if (kittyProtocolEnabled) {`
- Rule: prompt basis (settings vs caller-supplied); K1 (gh api checked gemini.tsx)
- Your answer: 

## 37. QwenLM/qwen-code#B19512: suggest **yes** (sure; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: Both triggers read thresholds from the clearContextOnIdle settings.
- Evidence: `const thresholdMin = settings.toolResultsThresholdMinutes ?? 60;`
- Rule: prompt basis rule
- Your answer: 

## 38. QwenLM/qwen-code#B5038: suggest **yes** (sure; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/5038
- Repair action: when a tool call repeats a call id already handled (same batch, or now a provider id already answered in an earlier round), the program skips executing it and answers with a synthetic duplicate result
- Decision path: processToolCallBatch filters by seenBatchCallIds (exempting structured_output when --json-schema is active) and then by handledProviderToolCallIds.has(providerCallId) inline before execution.
- Why: B added an exemption that keeps duplicate structured_output calls when the json-schema setting is active.
- Evidence: `if (
                structuredOutputActive &&
                request.name === ToolNames.STRUCTURED_OUTPUT`
- Rule: R6 (B-added exclusion), R3
- Your answer: 

## 39. anomalyco/opencode#B6663: suggest **yes** (sure; DeepSeek p=0.43)

- B: https://github.com/anomalyco/opencode/pull/6663
- Repair action: when two loaded config layers both define a plugin array (now also an instructions array), the program concatenates and dedupes them instead of letting the later one replace the earlier
- Decision path: mergeConfigConcatArrays tests `target.plugin && source.plugin` and now `target.instructions && source.instructions`; the callers merge each config source unconditionally (the Flag checks only choose which sources exist).
- Why: The condition tests whether fields are present on the configuration objects being merged; a settings-object field takes the configured-settings category.
- Evidence: `if (target.instructions && source.instructions) { merged.instructions = Array.from(new Set([...`
- Rule: R9
- Your answer: 

## 40. google-gemini/gemini-cli#B18277: suggest **yes** (sure; DeepSeek p=0.58)

- B: https://github.com/google-gemini/gemini-cli/pull/18277
- Repair action: when a settings scope holds deprecated keys, the program migrates them and saves the change (B: read-only system scopes are migrated in memory only and the user is warned)
- Decision path: migrateBoolean tests `typeof oldValue === 'boolean'` / `typeof newValue === 'boolean'`; processScope calls `loadedSettings.setValue(...)` under `if (modified)`; setValue persists only `if (this.isPersistable(settingsFile))` (`!settingsFile.readOnly`); a warning is emitted `if (settingsFile.readOnly && foundDeprecated.length > 0)`.
- Why: The migration decides by reading keys of the loaded settings files (whether the old and new keys hold booleans).
- Evidence: `const oldValue = settings[oldKey];
    const newValue = settings[newKey];

    if (typeof oldValue === 'boolean') {`
- Rule: R9 (settings field takes the source's category)
- Your answer: 
