# Caller-supplied flags and options (50 items)

Question: does **Caller-supplied flags and options** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B13229: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/Kilo-Org/kilocode/pull/13229
- Repair action: when a webview reports a focus change (now also Agent Manager prompt/terminal focus), the program updates the VS Code context keys so focus-aware shortcuts dispatch only in the focused area.
- Decision path: handleWebviewFocusMessage tests message.type, message.focused and message.target together with the presence of the provider options focusContext/focusTargetContext; setFocusTarget returns early when focusTargetContext is absent.
- Why: focusContext/focusTargetContext are creation-time provider options tested by the deciding code.
- Evidence: `const contexts = this.opts.focusTargetContext
    if (!contexts) return`
- Rule: R8, R16
- Your answer: 

## 2. Kilo-Org/kilocode#B13340: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: shouldCompact and capOutputTokens decide on the `reported` field passed in by the caller.
- Evidence: `reported?: number`
- Rule: R8
- Your answer: 

## 3. Kilo-Org/kilocode#B13531: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/Kilo-Org/kilocode/pull/13531
- Repair action: when a question dock (and the agent-manager chat focus) would auto-focus, the program skips focusing if the webview lacks document focus or, after B, a text control is the active element, so typing focus is not stolen
- Decision path: Inline guard in the QuestionDock requestAnimationFrame callback `if (!document.hasFocus() || isTextControl(document.activeElement)) return` before btn.focus(); B adds the same test to createChatFocus's focus(force) as `(!force && isTextControl(document.activeElement))`.
- Why: On B's changed chat-focus path, the new text-control skip is gated by the caller-supplied `force` argument; the QuestionDock path itself has no caller flag.
- Evidence: `if (preservesTextFocus(document.activeElement) || (!force && isTextControl(document.activeElement))) return`
- Rule: prompt basis rule; R6 (B added the check)
- Your answer: 

## 4. Kilo-Org/kilocode#B7159: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/Kilo-Org/kilocode/pull/7159
- Repair action: when the user approves or denies permission patterns as 'always', the program builds allow/deny rules from the pending request's valid patterns and persists them to global config
- Decision path: Inline in saveAlwaysRules: the pending request is looked up in s.pending; B changed validRules to metadata.rules plus always; each pattern is kept if it is in the caller's approvedAlways / deniedAlways sets; Config.updateGlobal runs when newRules is non-empty.
- Why: approvedAlways and deniedAlways are fields of the input params object passed by the caller, and membership in them decides which rules are saved (R8).
- Evidence: `const approvedSet = new Set(input.approvedAlways ?? [])`
- Rule: R8
- Your answer: 

## 5. Kilo-Org/kilocode#B7690: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/Kilo-Org/kilocode/pull/7690
- Repair action: when a configLoaded or configUpdated message arrives while the user has unsaved draft changes, the program re-applies the draft on top of the server config (stripping nulls) so pending settings do not snap back
- Decision path: The message handler in ConfigProvider selects configLoaded/configUpdated and skips while saving; it passes isDirty() into resolveConfig, whose own `if (dirty)` decides whether the draft is merged.
- Why: At the point of decision the deciding value is the dirty argument passed by the caller (its source is the isDirty signal, so runtime state also applies).
- Evidence: `export function resolveConfig(server: Config, draft: Partial<Config>, dirty: boolean): Config {`
- Rule: R7, R8, prompt 'decide by where the value comes from at the point of the decision'
- Your answer: 

## 6. OpenHands/OpenHands#B13329: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/OpenHands/OpenHands/pull/13329
- Repair action: when a repository is selected, the program uses {working_dir}/{repo_name} as the project root (otherwise working_dir) for project skills, and now also for setup.sh, git hooks and workspace.working_dir
- Decision path: The new helper get_project_dir tests `if selected_repository:` and returns the chosen directory; callers in the service base and the skills router pass the result on without their own condition (the router's isinstance check only gates whether the skills loader exists).
- Why: The deciding value is the selected_repository argument passed by the caller (a conversation-request option), tested for presence in the helper.
- Evidence: `def get_project_dir(
    working_dir: str,
    selected_repository: str | None = None,`
- Rule: R8
- Your answer: 

## 7. OpenHands/OpenHands#B14677: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/14677
- Repair action: when an agent-settings diff switches agent_kind to a different variant, the program replaces the settings with a fresh base for the new kind instead of deep-merging across variants (B delegated this to the SDK's apply_agent_settings_diff)
- Decision path: At G+ the kind-change check lives inside the SDK function apply_agent_settings_diff (body not shown; docstring: replace on agent_kind change, deep-merge within a variant); _merge_and_validate_settings calls it for agent settings and Settings.update calls it when the diff is a dict.
- Why: The deciding value is the agent_kind field of the settings diff being merged (data examined, a discriminator field), not a flag or option passed to switch the repair.
- Evidence: `new_settings = apply_agent_settings_diff(self.agent_settings, coerced)`
- Rule: R8, boundary pattern (argument carrying data)
- Your answer: 

## 8. OpenHands/OpenHands#B18686: suggest **yes** (lean; DeepSeek p=0.48)

- B: https://github.com/OpenHands/OpenHands/pull/18686
- Repair action: when a skill is deny-listed, or is a public (catalog) skill not in the enabled allow-list, the program filters it out so it is not loaded; non-public skills bypass the allow-list
- Decision path: The predicate returned by buildSkillEnablementFilter checks disabled.has(name), then !isPublic(name) || enabled.has(name); B made isPublic an argument that callers build with publicSkillTest(catalog), which falls back to the bundled catalog when no server listing exists.
- Why: The isPublic predicate is an option argument supplied by the caller and decides which skills fall under the allow-list.
- Evidence: `export function buildSkillEnablementFilter(enablement: SkillEnablement, isPublic: (name: string) => boolean = isCatalogSkill,`
- Rule: R8
- Your answer: 

## 9. OpenHands/OpenHands#B19144: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/19144
- Repair action: When a cloud sandbox auto-resume request fails, the program retries the resume request (at G+ only for transient errors, a bounded number of times, while the resume is still active).
- Decision path: The retry predicate passed to useMutation (activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)) decides each retry; retryTransientRequest is an imported predicate helper (body not shown). The useEffect guards (backendKind, sandbox_status, suppression) decide whether a resume is started at all and are unchanged by B.
- Why: backendChanged/backendKind/isFetched hook options gate the resume start in the unchanged useEffect, not the retry predicate that B changed.
- Evidence: `backendChanged || !isFetched || !conversation || backendKind !== "cloud"`
- Rule: R6; R8
- Your answer: 

## 10. OpenHands/OpenHands#B19256: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/19256
- Repair action: when a launched service can no longer keep running (automation backend exits during startup, or now the ingress/static server keeps exiting), the launcher stops every service and reports through the stack-failure callback (onStackFailure, formerly onAutomationStartupFailure)
- Decision path: spawnService's exit handler tests `code !== 0 && !shuttingDown` and calls the caller-passed `options.onUnexpectedExit`; superviseService's callback tests `restarts < maxRestarts` before stopping the stack; the automation path keeps `ready || isProcessRunning(proc) || shuttingDown` in watchAutomationStartup.
- Why: spawnService acts only when its caller passed the onUnexpectedExit option, and superviseService compares against the maxRestarts option it receives.
- Evidence: `options.onUnexpectedExit?.(code ?? ...) ... { onFailure, maxRestarts = 3, restartDelayMs = 1000 }`
- Rule: R8, R16
- Your answer: 

## 11. OpenHands/OpenHands#B19999: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/OpenHands/OpenHands/pull/19999
- Repair action: when keyboard focus escapes a modal dialog (Tab/Shift+Tab or focusin landing behind it), the program pulls focus back into the topmost dialog (now also when Tab moves focus out from a middle element, and for the mobile sidebar drawer)
- Decision path: onKeyDown in useModalFocus tests event.key === 'Tab', modifier keys, defaultPrevented, that this root is the topmost modal and contains the target; pullEscapedFocusBack then re-checks root.isConnected, topmostModalRoot() === root and !root.contains(document.activeElement).
- Why: The trap is decided by the key event and live DOM focus/modal-stack state; the caller's `elevated` option only ranks dialogs in the stack and the drawer passes the constant false, so no caller flag switches the repair.
- Evidence: `if (!root.isConnected || topmostModalRoot() !== root) return; if (root.contains(document.activeElement)) return;`
- Rule: R6, R8
- Your answer: 

## 12. QwenLM/qwen-code#B11881: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/11881
- Repair action: when building a standalone archive, the program stages the native packages (clipboard, now also node-pty) and copies the target's packages into the archive, failing or warning when they are missing
- Decision path: main calls copyNodePtyAddon only when `args.runtime === 'node'`; inside, hasRequiredFiles (package.json exists and a native prebuild exists) decides copy vs missing, and the env var QWEN_STANDALONE_REQUIRE_NODE_PTY_PREBUILD decides fail vs warn; copyClipboardAddon keeps `if (nativeModulesDir)` for fail vs warn; staging in the release script runs unconditionally.
- Why: Whether node-pty bundling runs is decided by the --runtime option the invoker passes, and clipboard's fail-closed branch tests the nativeModulesDir argument passed in by the caller.
- Evidence: `if (args.runtime === 'node') { copyNodePtyAddon(packageRoot, target, args.nativeModulesDir); } ... if (nativeModulesDir) { fail(`
- Rule: R7, R8
- Your answer: 

## 13. QwenLM/qwen-code#B12985: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/12985
- Repair action: when a list-valued mcp add option (--oauth-scopes, and after B --include-tools/--exclude-tools) is given, the program normalizes it by splitting on commas, trimming and dropping empties, treating a negated-only flag as unset
- Decision path: splitCommaList returns undefined for an omitted flag and unset/empty for a value list with no strings, otherwise splits every string; the handler and addMcpServer call it unconditionally for the three options.
- Why: The only checks skip an omitted or value-less flag (degenerate input); the option value is the data being normalized, not a flag deciding whether the repair runs.
- Evidence: `if (strings.length === 0) return values.length ? undefined : [];`
- Rule: S6; R6; prompt data-argument boundary
- Your answer: 

## 14. QwenLM/qwen-code#B13299: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/13299
- Repair action: when a model has a curated output limit in OUTPUT_PATTERNS (after B also via the other dotted/dashed spelling of its version), the program treats it as a known model whose explicit max_tokens is capped at that limit
- Decision path: hasExplicitOutputLimit returns `curatedOutputLimit(normalize(model)) !== undefined`; curatedOutputLimit tests OUTPUT_PATTERNS against the id and its versionSpellingAlias twin; the providers that cap max_tokens on this result are not shown.
- Why: The argument is the model name being examined (model identity), not a flag or option switching the repair.
- Evidence: `for (const spelling of twin === undefined ? [norm] : [norm, twin]) {`
- Rule: boundary pattern (argument carrying data), R8
- Your answer: 

## 15. QwenLM/qwen-code#B13626: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/13626
- Repair action: when a main-branch CI run fails on attempt 1 and every failed job's annotations match INFRA_FAILURE_SIGNATURES (now including 'failed to be acquired'), the workflow reruns the failed jobs once instead of filing an autofix issue
- Decision path: The 'Detect infrastructure-only failures' step checks RUN_ATTEMPT == '1', greps each failed job's annotations against INFRA_FAILURE_SIGNATURES, and sets infra_only=true only if all match; the rerun_infra job runs on `if: needs.analyze.outputs.infra_only == 'true'`.
- Why: infra_only only carries the upstream decision between jobs; the information decided on is the failure annotations and the run attempt number.
- Evidence: `echo "infra_only=${infra_only}" >> "${GITHUB_OUTPUT}"`
- Rule: prompt basis rule
- Your answer: 

## 16. QwenLM/qwen-code#B14117: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/14117
- Repair action: when a server's declared extensions provably do not cover the queried file's attributable extension, the program treats the server as irrelevant and excludes it from vetoing a clean diagnostics result
- Decision path: Predicate helper serverDeclaredIrrelevant (with isAttributableDiagnosticExtension and declaredOwnerExtensions) decides; requireReadyHandles, newlyReadyDiagnosticHandles and unreachableDiagnosticServers filter on its result. It reads the URI extension, the alias tables B extended, and server config (languages, extensionToLanguage), optionally restricted by serverName.
- Why: B threads the caller's optional serverName argument into isAttributableDiagnosticExtension, restricting which servers' explicit mappings make an extension attributable.
- Evidence: `if (serverName && name !== serverName) return false;`
- Rule: R8
- Your answer: 

## 17. QwenLM/qwen-code#B14265: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: The Session profile comes in once through the constructor's extras options, and the derived globProfile boolean is passed as an argument to hostedApprovalAsks.
- Evidence: `this.profile = extras?.profile; ... return isHostedWorkspaceGlobProfile(this.profile);`
- Rule: R8, R16
- Your answer: 

## 18. QwenLM/qwen-code#B14702: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/14702
- Repair action: when recovering conversation history, the program slices history from the recovery boundary (now also bounded by an optional count) so completed tool-call turns are excluded and only later unanswered input is retried
- Decision path: getHistoryForRecovery takes the boundary from recoveryHistoryBoundary (helper, body not shown) and, inline, picks the start as Math.max(boundary, anchor - count) when the caller passes count.
- Why: The count limit is an optional argument passed by the caller and tested at the slice.
- Evidence: `count === undefined ? this.history.length : effectiveHistoryEnd(this.history)`
- Rule: R8
- Your answer: 

## 19. QwenLM/qwen-code#B17513: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/QwenLM/qwen-code/pull/17513
- Repair action: when cache retention is configured to '1h', the program stamps ttl:'1h' on cache_control anchors to request the extended cache tier instead of omitting ttl (B extends this from Anthropic anchors to qwen4 DashScope cache breakpoints)
- Decision path: Converter code is not in the input; per gh pr diff (K1), B adds DashScope resolveCacheControl(model), which returns the ttl:'1h' marker when the wire model starts with 'qwen4' and this.contentGeneratorConfig.cacheRetention === '1h'; addCacheControlToContentArray passes that marker unchanged to addCacheControlToContent.
- Why: The deciding value is the user's generationConfig.cacheRetention setting, read from the content generator config, so it counts as Configured settings, not a caller-supplied option.
- Evidence: `cacheRetention?: 'ephemeral' | '1h'; ... this.contentGeneratorConfig.cacheRetention === '1h'`
- Rule: R9 (settings field takes its source's category), R15
- Your answer: 

## 20. QwenLM/qwen-code#B18616: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/18616
- Repair action: when a tool payload is canonical JSON (now also when it carries an explicit language, e.g. exec source) and fits the Markdown budget, the program renders it as a highlighted fenced code block instead of plain text
- Decision path: ToolPayloadBlock tests `(payload.json || payload.language !== undefined) && shown.length <= MAX_MARKDOWN_READ_CHARS`; GenericToolDetails builds the payload with language 'javascript' when getExecSource(tool) returns source (toolName === 'exec' and non-empty source).
- Why: The deciding json/language fields arrive in the payload prop from the caller.
- Evidence: `(payload.json || payload.language !== undefined) &&`
- Rule: R8, R16
- Your answer: 

## 21. QwenLM/qwen-code#B3723: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/3723
- Repair action: when plan mode is active and the tool's confirmation details are of type 'info' (or the tool is exit_plan_mode/ask_user_question), the program does not block the tool and lets it continue through the normal approval flow
- Decision path: B moved the plan-mode condition into the helper isPlanModeBlocked(isPlanMode, isExitPlanModeTool, isAskUserQuestionTool, confirmationDetails); CoreToolScheduler and Session call it in a one-line if after needsConfirmation(...) and compute the boolean arguments (approval mode, tool-name equality) before the call.
- Why: At the point of decision, isPlanModeBlocked reads boolean flags passed in by its callers.
- Evidence: `export function isPlanModeBlocked( isPlanMode: boolean, isExitPlanModeTool: boolean, isAskUserQuestionTool: boolean,`
- Rule: prompt (decide by source at the decision point), R8
- Your answer: 

## 22. QwenLM/qwen-code#B4124: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: Whether the provided working directory replaces process.cwd() depends on the caller passing the cwd argument.
- Evidence: `const baseCwd = cwd || process.cwd();`
- Rule: prompt basis rule (caller-supplied option)
- Your answer: 

## 23. QwenLM/qwen-code#B4333: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/4333
- Repair action: when an atomic write's rename fails with EPERM/EACCES, the program retries with backoff (and cleans up the temp file / falls back on EXDEV), now reused by many more write sites
- Decision path: renameWithRetry tests isNodeError(error) && code EPERM/EACCES and `attempt === retries`; retries comes from options?.retries (default 3) passed by the caller; the EXDEV fallback form branches on options?.noFollow.
- Why: The retry limit and the fallback form come from the options object the caller passes (retries, noFollow), which the deciding code tests.
- Evidence: `const retries = options?.retries ?? 3; ... if (!isRetryable || attempt === retries) { throw error; } ... if (options?.noFollow) {`
- Rule: R8
- Your answer: 

## 24. QwenLM/qwen-code#B4917: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/4917
- Repair action: when a tool response holds non-text media and splitToolMedia is on, the converter moves the media out of the tool message into one follow-up user message (B makes the flag default to true)
- Decision path: processContent tests `requestContext.splitToolMedia && Array.isArray(toolMessage.content)` and then whether any part has a media type; the flag is computed upstream in createRequestContext from provider overrides, generator config, default true.
- Why: At the decision point the flag is a field of the requestContext argument that the pipeline computed and passed in; R8 counts such option fields as caller-supplied (the config source is a separate category).
- Evidence: `if (requestContext.splitToolMedia && Array.isArray(toolMessage.content)) {`
- Rule: R8, R7
- Your answer: 

## 25. QwenLM/qwen-code#B6033: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/6033
- Repair action: when tagged-thinking parsing is enabled for the response (now for DashScope glm-* effective models), the program converts <think> content into thought parts and keeps provider reasoning only if no tagged thought was produced
- Decision path: convertOpenAITextToParts tests requestContext.responseParsingOptions?.taggedThinkingTags and then calls taggedThinkingParser.parse or parseTaggedThinkingText; the options come from provider.getResponseParsingOptions(effectiveModel) (isGlmModel) set in createRequestContext.
- Why: The deciding flag arrives in the responseParsingOptions field of the request context passed by the caller.
- Evidence: `requestContext.responseParsingOptions?.taggedThinkingTags`
- Rule: R8, R16
- Your answer: 

## 26. QwenLM/qwen-code#B6234: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/6234
- Repair action: when a response is truncated at MAX_TOKENS, the program runs multi-turn continuation recovery (now also directly when escalation would be a no-op)
- Decision path: sendMessageStream branches inline on `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride` (override from samplingParams or the QWEN_CODE_MAX_OUTPUT_TOKENS env, gh), then loops while recoveryFinishReason is MAX_TOKENS and recoveryCount < limit, skipping turns with a functionCall.
- Why: params.config.maxOutputTokens now only chooses whether escalation precedes recovery, not whether recovery runs.
- Evidence: `if (shouldEscalateMaxOutputTokens) {`
- Rule: S3
- Your answer: 

## 27. QwenLM/qwen-code#B6421: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/6421
- Repair action: when the streaming pending buffer's estimated rendered height exceeds the commit budget, the program commits finished chunks (up to a blank-line boundary) into scrollback
- Decision path: useGeminiStream's loop calls fitPendingSlice (returns keptLines/clipped; B changed the table height estimate), breaks when not clipped, searches back from keptLines for a blank line and breaks when none is found or the split point is invalid, then calls commitItem.
- Why: fitPendingSlice's arguments are width and row budgets (quantities), not flags or options.
- Evidence: `const { keptLines, clipped } = fitPendingSlice(
          bufferLines,
          commitWidth,`
- Rule: prompt boundary (argument carrying data)
- Your answer: 

## 28. QwenLM/qwen-code#B8087: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/8087
- Repair action: when a final GitHub comment write fails with a definite no-write error (403 or 429 with x-ratelimit-remaining 0), the program retries the write and (new in B) persists it as a pending delivery retried on the next connect
- Decision path: isDefiniteNoWriteGithubError (predicate, B changed it) is passed by publishFinalResponse/retryPendingFinalDeliveries as the shouldRetry argument through createIssueComment to githubApi, whose loop tests `attempt === retries || !shouldRetry(err)`; publishFinalResponse's catch also tests `threadId && isDefiniteNoWriteGithubError(err)` before enqueueing.
- Why: githubApi decides with values its caller passes in as arguments (the shouldRetry function and the retries limit).
- Evidence: `shouldRetry: (err: unknown) => boolean = () => true,`
- Rule: prompt basis (caller-supplied argument of any type); R8
- Your answer: 

## 29. QwenLM/qwen-code#B8418: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/8418
- Repair action: when compression runs with a prompt-cache-capable provider (Anthropic, or after B any USE_OPENAI/QWEN_OAUTH auth), cache control is not disabled and the compaction model is the main model, the program sends the cache-sharing compression request that reuses the main prompt prefix
- Decision path: supportsCompressionCacheSharing/supportsOpenAIPrefixCaching (helpers B changed) decide by enableCacheControl and authType; compress itself (per repo, K1) also requires usesMainModel, a provider token count and that the shared request fits before sending it.
- Why: The decision for A's action reads provider config (authType, enableCacheControl) and the model, not an option passed by a caller.
- Evidence: `if (provider.enableCacheControl === false) return false; if (provider.authType === AuthType.USE_ANTHROPIC) return true; return supportsOpenAIPrefixCaching(provider);`
- Rule: S3, R8
- Your answer: 

## 30. QwenLM/qwen-code#B8661: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/8661
- Repair action: when an extension directory has no Qwen manifest, the program converts a compatible format (Gemini, Claude, now Qoder) into a Qwen extension before installing or update-checking it
- Decision path: convertCompatibleExtension tests fs.existsSync of the Qwen manifest, isGeminiExtensionConfig, the caller-passed `pluginName`, then fs.existsSync of the Qoder and Claude manifests; checkForExtensionUpdate calls it only when `tempDir !== undefined || installMetadata.originSource === 'Qoder'`.
- Why: The pluginName argument passed by the caller decides whether the Claude marketplace conversion runs ahead of manifest detection.
- Evidence: `} else if (pluginName) { // An explicit marketplace selection must win`
- Rule: R8, prompt basis (caller-supplied of any type)
- Your answer: 

## 31. QwenLM/qwen-code#B9272: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/9272
- Repair action: when an auditor's return fails a certification bar (lead contradicts, clause restates the all-clear, clause contradicts, names no walk, too thin, findings unread), the program classifies it unknown instead of dry so the chunk stays under audit
- Decision path: classifyReturn checks rec.returned, a filed finding, tool-call counts, territory read, receipt match and standalone form, then B's split polarity bars (NEGATION_MARKER_RE, CLAUSE_CORE_RE) inline, namesTheWalk/substantiveClause helpers, and the findingsRead argument.
- Why: The findingsRead boolean is passed in by the caller and its check excludes returns from the dry verdict.
- Evidence: `if (!findingsRead) return unknown('findings list unread');`
- Rule: R8
- Your answer: 

## 32. aaif-goose/goose#B11109: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/aaif-goose/goose/pull/11109
- Repair action: when a provider response body is read after the total request deadline was lifted, the program bounds the read (error bodies by the response deadline; B adds a 16 MiB byte limit and applies the bounded read to non-streaming JSON success bodies too)
- Decision path: read_response_body_with_limit matches the ResponseDeadline extension (Some -> timeout_at, None -> plain read) and rejects when a chunk exceeds the remaining limit; handle_status calls it only when `!status.is_success()`, and provider non-streaming branches (`if self.supports_streaming { ... } else { read_json_response(...) }`) call read_json_response.
- Why: Whether the new non-streaming bounded JSON read runs depends on the provider's supports_streaming field, set once at construction.
- Evidence: `if self.supports_streaming {`
- Rule: R16, R8
- Your answer: 

## 33. aaif-goose/goose#B11339: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/11339
- Repair action: when a default builtin extension is explicitly disabled in config, the program skips loading it at session start
- Decision path: selected_builtin_extensions checks `configured_enabled_state(config, builtin) != Some(false)` for builtins in the `defaults` list and pushes the rest; whether a builtin is in `defaults` (checked) or `explicit` (never checked) is decided upstream by AcpBuiltinSelection::from_requested, which `goose acp` run() now uses.
- Why: The builtin_selection passed in as an argument (set at creation from the requested builtins) decides whether the check applies to a builtin.
- Evidence: `builtin_selection: &AcpBuiltinSelection,`
- Rule: R8, R16
- Your answer: 

## 34. anomalyco/opencode#B63022: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/63022
- Repair action: when refreshing a stored OAuth credential, the program re-reads the row under the shared lock and, if the refresh token it holds is no longer current, returns the stored tokens instead of spending it (and discards a save if the row changed meanwhile)
- Decision path: Credential.refresh (moved here by B): `if (current?.value.type !== "oauth") return undefined`, `if (!input.stale(current.value, now))` skip and return stored, then `latest.value.access !== current.value.access || latest.value.refresh !== current.value.refresh` discard. The `stale` predicate is supplied by connectProvider: `stale: (current) => current.refresh === token`.
- Why: Whether to skip is decided by the `stale` callback passed in the caller's options object to Credential.refresh.
- Evidence: `readonly stale: (current: OAuth, now: number) => boolean`
- Rule: R8
- Your answer: 

## 35. anomalyco/opencode#B65067: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/65067
- Repair action: when the browser model failed to load (and now also when the tab's page was saved from the last run), the program shows the stored tab in the strip instead of keeping it hidden
- Decision path: selectBrowserTabHidden tests `saved || state.status === "failed"`, else hides until the model is loaded and knows the tab; `saved` is a boolean the caller (the tab's hidden getter) computes from the saved-tabs store and passes in.
- Why: B's new condition tests the boolean `saved` parameter that the caller computes and passes into the deciding helper.
- Evidence: `export function selectBrowserTabHidden<M>(state, known, saved: boolean) { if (saved || state.status === "failed") return false`
- Rule: R7, R8
- Your answer: 

## 36. anomalyco/opencode#B65208: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/65208
- Repair action: under full_codemode, the program keeps built-in tools out of Code Mode (as direct tools) for models that are not GPT/Claude; B removes this model condition so built-ins go into Code Mode for every model
- Decision path: At G+ modelTools always returns an empty direct set; Tool.snapshot places a tool in Code Mode when `codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)`, where keepDirect comes from options.tools passed by SessionContext and defaultCodeMode reads the registration option codemode set from the full_codemode flag (snapshot code read via gh pr diff of A, K1).
- Why: Placement reads options passed by the caller (options.tools.direct) and creation-time tool options (codemode), both caller-supplied per R8/R16.
- Evidence: `defaultCodeMode(tool) && !keepDirect?.has(name)`
- Rule: R8, R16, K1
- Your answer: 

## 37. anomalyco/opencode#B68329: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/anomalyco/opencode/pull/68329
- Repair action: when a step or shell job is interrupted (not by the user) while a handoff is prepared (daemon ticket, or now a planned Code Mode handoff), the program leaves the tool calls unsettled / keeps the command running for the next server instead of settling or stopping them
- Decision path: step.ts: `(streamInterrupted || tools.interrupted) && tools.declines.length === 0 && input.interruption?.() !== 'user' && handingOff()` then Effect.interrupt; handingOff = `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`; the same is passed to tools as `handoff:`. shell plugin: onInterrupt `shell.handoffPrepared(info.id) ? void : stop`, where handoffPrepared(id) = `daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`.
- Why: handoffPrepared and codeModeHandoffPrepared are option fields of the step's Input, supplied by the caller and tested directly.
- Evidence: `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`
- Rule: R8, R16
- Your answer: 

## 38. anomalyco/opencode#B7962: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/anomalyco/opencode/pull/7962
- Repair action: when a custom server URL is configured (desktop setting or, new in B, server.port in the CLI config), the desktop app connects to it with a health check and retry/start-local dialog instead of spawning the local sidecar
- Decision path: The setup task computes custom_url from get_default_server_url or get_server_url_from_config (config.server.port) and passes it to setup_server_connection, which tests `if let Some(url) = custom_url` and check_server_health before falling back to the local server.
- Why: custom_url is passed as an argument but carries a configured value (desktop store or CLI config); the boundary rule scores what the data is.
- Evidence: `if let Some(url) = get_default_server_url(app.clone()).ok().flatten() {`
- Rule: Basis boundary (argument carrying data), R9
- Your answer: 

## 39. google-gemini/gemini-cli#B11624: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/11624
- Repair action: when a request fails with a quota error for a Google-login user, the program calls the fallback handler and either retries on the fallback model or stops instead of auto-executing
- Decision path: retryWithBackoff catch: `classifiedError = classifyGoogleError(error)` (error-classification layer, body not shown), `instanceof TerminalQuotaError` / `instanceof RetryableQuotaError` with `attempt >= maxAttempts`, then `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE)` calling onPersistent429 and `if (fallbackModel)` continue. The UI fallback handler: `config.isInFallbackMode()`, `contentGeneratorConfig.authType !== LOGIN_WITH_GOOGLE`, `error instanceof TerminalQuotaError` (dialog vs stop).
- Why: The retry loop decides using fields of the options object the caller passes (onPersistent429 present, authType, maxAttempts).
- Evidence: `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE) {`
- Rule: R8
- Your answer: 

## 40. google-gemini/gemini-cli#B18277: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/18277
- Repair action: when a settings scope holds deprecated keys, the program migrates them and saves the change (B: read-only system scopes are migrated in memory only and the user is warned)
- Decision path: migrateBoolean tests `typeof oldValue === 'boolean'` / `typeof newValue === 'boolean'`; processScope calls `loadedSettings.setValue(...)` under `if (modified)`; setValue persists only `if (this.isPersistable(settingsFile))` (`!settingsFile.readOnly`); a warning is emitted `if (settingsFile.readOnly && foundDeprecated.length > 0)`.
- Why: Whether the result is saved depends on the readOnly field set once when loadSettings creates each SettingsFile (plus the removeDeprecated parameter).
- Evidence: `private isPersistable(settingsFile: SettingsFile): boolean {
    return !settingsFile.readOnly;`
- Rule: R16, R8
- Your answer: 

## 41. google-gemini/gemini-cli#B18470: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: B makes callers pass 'read' to validatePathAccess, which switches on readable-path checks (gh pr diff).
- Evidence: `this.config.validatePathAccess(
          searchDirAbsolute,
          'read',`
- Rule: R8; K1
- Your answer: 

## 42. google-gemini/gemini-cli#B1972: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/1972
- Repair action: when Return is pressed with Ctrl/Meta held, after a backslash, or as part of a paste, the program inserts a newline (removing the backslash) instead of submitting the prompt
- Decision path: Inline in InputPrompt.handleInput: key.name === 'return' then `key.ctrl || key.meta || charBefore === '\\' || key.paste`; it then calls buffer.backspace()/buffer.newline(). Earlier `if (!focus) return` and the completion.showSuggestions branch gate all key handling.
- Why: ctrl/meta/paste are fields of the key event being examined (key input / object shape), and the focus prop is a general gate that excludes no real use case of the repair.
- Evidence: `if (key.ctrl || key.meta || charBefore === '\\' || key.paste) {`
- Rule: prompt boundary (argument carrying examined data); R6
- Your answer: 

## 43. google-gemini/gemini-cli#B20178: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: The parameters carry the data being examined (tool names, annotations), not flags or options chosen by the caller.
- Evidence: `getExcludedTools(
    toolMetadata?: Map<string, Record<string, unknown>>,
    allToolNames?: Set<string>,`
- Rule: prompt boundary (argument carrying examined data)
- Your answer: 

## 44. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: compress decides its truncation-only/NOOP status from the force and hasFailedCompressionAttempt arguments passed by the caller.
- Evidence: `if (hasFailedCompressionAttempt && !force) {`
- Rule: R8, R16
- Your answer: 

## 45. google-gemini/gemini-cli#B29833: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/29833
- Repair action: when a shell command uses flags or high-risk arguments that appear in untrusted context, the program flags them and asks for confirmation (new in B: unknown flags only match external content, workspace-local paths are exempt, approved flags are remembered)
- Decision path: findUntrustedFlags tests each token against untrustedTokens/externalTokens (built by extractUntrustedContext from tool-output provenance), SAFE/HIGH_RISK flag sets, isHighRiskPatternToken and isWorkspaceLocalPath(token, options) with cwd and isPathWithinWorkspace passed by the caller; remote provenance comes from isRemoteContentCommand using the new REMOTE_CONTENT_COMMAND_ROOTS and COMMAND_WRAPPER_ROOTS sets.
- Why: The options argument carries data (cwd and a workspace-containment callback), so the information is path containment (filesystem), not a caller flag.
- Evidence: `return options.isPathWithinWorkspace(path.resolve(options.cwd, token));`
- Rule: Basis boundary (argument carrying data)
- Your answer: 

## 46. google-gemini/gemini-cli#B3727: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/3727
- Repair action: when respectGitIgnore (new in B: or respectGeminiIgnore) is enabled and a file or folder is ignored, the program leaves it out of the folder structure (folders shown as ignored)
- Decision path: readFullStructure tests `options.fileFilteringOptions.respectGitIgnore && fileService.shouldGitIgnoreFile(...)` or the geminiignore equivalent inline; fileFilteringOptions is passed in by getFolderStructure's caller (defaulting to DEFAULT_FILE_FILTERING_OPTIONS), and loadCliConfig builds it from settings for memory loading.
- Why: The deciding booleans are fields of the options object passed by the caller.
- Evidence: `options.fileFilteringOptions.respectGeminiIgnore && options.fileService.shouldGeminiIgnoreFile(filePath)`
- Rule: R8
- Your answer: 

## 47. openai/codex#B15239: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/openai/codex/pull/15239
- Repair action: when a turn is interrupted (now also when a thread is forked with the Interrupted snapshot mode while the source ends mid-turn), the program appends a model-visible <turn_aborted> marker to history
- Decision path: Live path: `if reason == TurnAbortReason::Interrupted` in the abort routine records interrupted_turn_history_marker(). New fork path (thread_manager.rs, from gh pr diff): `match snapshot { ForkSnapshot::Interrupted => if snapshot_state.ends_mid_turn { append_interrupted_boundary(...) } }`, where ends_mid_turn scans rollout items after the last user message for TurnComplete/TurnAborted events.
- Why: The caller passes the ForkSnapshot mode (and the abort reason) as arguments, and the code branches on them to decide whether to add the marker.
- Evidence: `pub async fn fork_thread<S>(&self, snapshot: S, ... ForkSnapshot::Interrupted => {`
- Rule: prompt basis (caller-supplied mode); R8
- Your answer: 

## 48. openai/codex#B16041: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: complete_when_settled is a boolean argument from the caller that gates the completion warnings.
- Evidence: `complete_when_settled: bool,`
- Rule: R8
- Your answer: 

## 49. OpenHands/OpenHands#B7739: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/OpenHands/OpenHands/pull/7739
- Repair action: When the dataset is not SWE-Gym, the program uses the official SWE-Bench instance image instead of the OpenHands image.
- Decision path: get_config computes use_swebench_official_image from metadata.dataset and passes it to get_instance_docker_image, which tests the swebench_official_image argument and builds the official image name.
- Why: The action code tests a boolean argument passed by its caller.
- Evidence: `def get_instance_docker_image(instance_id: str, swebench_official_image: bool = False,`
- Rule: R7; R8
- Your answer: 

## 50. aaif-goose/goose#B6464: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/6464
- Repair action: when a CLI session is resumed, the program reloads the extension configs saved in the session (falling back to enabled extensions) so recipe extensions return (B unifies this with new-session resolution and CLI-flag extensions in one load path)
- Decision path: build_session: `if session_config.resume` -> get_session(...).ok().and_then(EnabledExtensionsState::from_extension_data) -> saved extensions, else `unwrap_or_else(get_enabled_extensions)`; new sessions use resolve_extensions_for_new_session(recipe extensions); load_extensions is then called unconditionally.
- Why: The restore runs only when the caller's SessionBuilderConfig sets resume.
- Evidence: `let configured_extensions: Vec<ExtensionConfig> = if session_config.resume {`
- Rule: R8
- Your answer: 
