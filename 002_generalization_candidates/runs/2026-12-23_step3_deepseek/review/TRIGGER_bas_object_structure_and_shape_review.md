# Object structure and shape (64 items)

Question: does **Object structure and shape** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B12846: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/Kilo-Org/kilocode/pull/12846
- Repair action: when an untrusted Markdown source file is read, the program confines the read to a matching allowed scope (project scope or, new in B, a globally allowlisted external directory) and rejects it if no scope matches.
- Decision path: KilocodeMarkdown.read returns early when options.trusted, otherwise picks the scope from options.sourceScope (a list now computed upstream in config.ts via ExternalMarkdown.scopes from global permission.markdown_source rules) by path containment and throws if none matches.
- Why: Array.isArray on the option only picks the form of the option; the deciding information is option values and path containment.
- Evidence: `const scope = Array.isArray(options.sourceScope)`
- Rule: R8
- Your answer: 

## 2. Kilo-Org/kilocode#B13683: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/Kilo-Org/kilocode/pull/13683
- Repair action: when an image URL is not a base64 image data URL the host can decode, the program rejects it for host preview (parseImage returns null; the webview now keeps its modal fallback instead of posting previewImage)
- Decision path: parseImage calls B's new shared predicate imageMime (regex PATTERN) and tests `if (!mime) return null`, then rejects on parseBase64 failure; B's new webview onImageClick callback also tests `if (!imageMime(dataUrl)) return false` before posting previewImage, and UserMessageDisplay falls back to the modal when the callback returns false.
- Why: The mime-field check on the file part is an unchanged precondition for any image preview; the rule that decides rejection is the lexical data-URL pattern (Input text syntactic patterns).
- Evidence: `if (file.mime.startsWith("image/") && file.url) {`
- Rule: R6
- Your answer: 

## 3. Kilo-Org/kilocode#B9746: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: No message role/part/field-presence check selects the situations; the checks are permission rule evaluation and config-path protection.
- Evidence: `if (id === exclude) continue`
- Rule: R14
- Your answer: 

## 4. OpenHands/OpenHands#B16863: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/16863
- Repair action: when the profile is linked to a provider connection, or (added by B) the backend is cloud with an OpenHands provider model and no subscription auth, the program hides the inline API key/base URL inputs (and drops api_key/base_url from the saved payload)
- Decision path: Inline in buildHeader: `isLinkedToConnection || hideInlineCredentials`, where hideInlineCredentials = isCloud && isOpenHandsProviderModel(modelValue) && !isSubscriptionAuth; buildPayload has its own inline isCloud && isOpenHandsProviderModel(...) before deleting api_key/base_url.
- Why: The checks read the form's configured model, provider-connection id, auth type and backend kind; the typeof checks are defensive and no message/part shape selects the situations.
- Evidence: `const isLinkedToConnection = Boolean(connectionValue);`
- Rule: R6, prompt defensive-check exclusion
- Your answer: 

## 5. OpenHands/OpenHands#B16955: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/16955
- Repair action: when an issue is a bug report or an enhancement, the program evaluates the matching type-specific readiness criteria (B infers the type from body sections instead of labels)
- Decision path: evaluate_readiness: `any(label in sections for label in BUG_SECTION_LABELS)` then check_bug, else `any(... ENHANCEMENT_SECTION_LABELS)` then check_enhancement, else not ready; the sections come from extract_sections(body), which parses ##/### headings.
- Why: The decision tests which named sections are present in the parsed issue body (presence of parts of a document), not a regex on raw text.
- Evidence: `if any(label in sections for label in BUG_SECTION_LABELS):`
- Rule: prompt basis (field/part presence); boundary pattern on part presence
- Your answer: 

## 6. OpenHands/OpenHands#B18051: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/18051
- Repair action: when a failed request has no API response body and is not an SDK HttpError (network failure or timeout), the program returns the shared user-facing connection message or the caller's fallback instead of raw client text
- Decision path: getApiOrConnectionErrorMessage tests hasApiErrorResponse(error) (body or HttpError); in the else branch B now calls getUserFacingConnectionErrorMessage directly instead of retrieveAxiosErrorMessage, falling back to the caller's message.
- Why: The deciding test is whether the failure carries an HTTP response body or is an HttpError, which the more specific Errors, HTTP, network properties category describes.
- Evidence: `if (hasApiErrorResponse(error)) {`
- Rule: prompt basis guidance (Object structure only when no more specific category)
- Your answer: 

## 7. OpenHands/OpenHands#B18408: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/18408
- Repair action: when a user message is a client-tool result payload (child-conversation launch, now also request_secret), the program hides it from the chat
- Decision path: shouldRenderEvent: for isMessageEvent(event) it returns `!isGoalLoopReprompt(event) && !isClientToolResult(event)`; isClientToolResult takes userMessageText(event) and tests startsWith against the new CLIENT_TOOL_RESULT_PREFIXES list.
- Why: The path selects message events and reads the text of user-role messages (userMessageText), a message kind/role check, before the prefix test.
- Evidence: `if (isMessageEvent(event)) { ... const text = userMessageText(event);`
- Rule: R14
- Your answer: 

## 8. OpenHands/OpenHands#B19144: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/19144
- Repair action: When a cloud sandbox auto-resume request fails, the program retries the resume request (at G+ only for transient errors, a bounded number of times, while the resume is still active).
- Decision path: The retry predicate passed to useMutation (activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)) decides each retry; retryTransientRequest is an imported predicate helper (body not shown). The useEffect guards (backendKind, sandbox_status, suppression) decide whether a resume is started at all and are unchanged by B.
- Why: The sandbox_status check sits in the unchanged useEffect that starts the resume, not on the retry decision B changed; the retry reads error, attempt count and the active-resume ref.
- Evidence: `conversation.sandbox_status !== "PAUSED"`
- Rule: R6; S3
- Your answer: 

## 9. OpenHands/OpenHands#B19186: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: The checks read sandbox status and pending message status (entity state), backend kind and attempt state, not message roles, part types or field presence.
- Evidence: `conversation.sandbox_status === "PAUSED" &&`
- Rule: R14
- Your answer: 

## 10. OpenHands/OpenHands#B19256: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/OpenHands/OpenHands/pull/19256
- Repair action: when a launched service can no longer keep running (automation backend exits during startup, or now the ingress/static server keeps exiting), the launcher stops every service and reports through the stack-failure callback (onStackFailure, formerly onAutomationStartupFailure)
- Decision path: spawnService's exit handler tests `code !== 0 && !shuttingDown` and calls the caller-passed `options.onUnexpectedExit`; superviseService's callback tests `restarts < maxRestarts` before stopping the stack; the automation path keeps `ready || isProcessRunning(proc) || shuttingDown` in watchAutomationStartup.
- Why: No message/event field or part type is tested; the exit code and liveness are process state, not data-object shape.
- Evidence: `if (ready || isProcessRunning(proc) || shuttingDown) return;`
- Rule: R14, basis boundary
- Your answer: 

## 11. OpenHands/OpenHands#B19300: suggest **yes** (lean; DeepSeek p=0.48)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: The rule reads the template entry's declared requirements and integration ids (required vs optional integrations) to decide what counts as missing.
- Evidence: `const missing = getRequiredBuiltInIntegrations(automation).filter(`
- Rule: taxonomy basis 7
- Your answer: 

## 12. OpenHands/OpenHands#B20021: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/OpenHands/OpenHands/pull/20021
- Repair action: when a Local conversation's origin serves an editor and the runtime is ready or (after B) the conversation is paused, the program runs the /vscode/status capability probe and gates the VS Code URL query on it
- Decision path: Inline in useUnifiedVSCodeUrl: statusQuery enabled when `!isCloud && originServesEditor && canQueryLocalEditor && !!conversationId`, with canQueryLocalEditor = runtimeIsReady || isExecutionPaused(execution_status); localQuery additionally needs editorIsAvailable.
- Why: The deciding values are runtime/execution status and the editor's enabled/running state (entity state and deployment setting), not message roles, part types or field presence.
- Evidence: `statusQuery.data?.enabled === true && statusQuery.data?.running === true`
- Rule: R14
- Your answer: 

## 13. OpenHands/OpenHands#B863: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/863
- Repair action: When the frontend has no locally set value for a setting, the program uses the backend's configured value instead (at G+: on init, keep the FE's non-empty value, otherwise take the BE value).
- Decision path: saveSettings compares each key of newSettings (BE configurations) with oldSettings (store/localStorage) and, with isInit true, keeps oldSettings[key] when it is non-empty; App passes isInit=true once after fetchConfigurations.
- Why: The checks read setting values by variable key (lookup) and whether the stored setting is empty, which are settings/lookup information, not message structure.
- Evidence: `Object.hasOwnProperty.call(oldSettings, key) && oldSettings[key] !== String(newSettings[key])`
- Rule: R9
- Your answer: 

## 14. QwenLM/qwen-code#B11596: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/11596
- Repair action: when the Responses endpoint rejects a replayed reasoning item id (and, after B, rejects encrypted reasoning content), the program retries the request once with those reasoning items downgraded
- Decision path: connect() classifies a non-2xx response onto the error (`err.reasoningIdRejection = parseReasoningIdRejection(...)`, `err.encryptedReasoningRejected = isEncryptedReasoningRejection(status, body)` - status 400 and error code invalid_encrypted_content); connectWithReasoningReplayRecovery catches, calls buildReasoningReplayRetry (reads those error fields, returns undefined when nothing would change) and `if (!retryRequest) throw error;` before reconnecting once.
- Why: The fields read (reasoningIdRejection, encryptedReasoningRejected, the body's error code) are error classification data, which the errors category describes more specifically.
- Evidence: `if (direct) return direct['code'] === 'invalid_encrypted_content';`
- Rule: prompt (object structure only when no more specific category), boundary pattern (error code)
- Your answer: 

## 15. QwenLM/qwen-code#B12773: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/12773
- Repair action: When a picked model row carries a base URL, the program persists the auxiliary model selector with the \0baseUrl endpoint suffix so the exact provider endpoint is pinned (at G+ also for fast and compaction models).
- Decision path: encodeAuxModelSelector tests selected.includes('::'), parses the key and appends the suffix when parsed.baseUrl is present; handleSelect calls it under if (isFastModelMode) / isVisionModelMode / compaction / image branches (fast and compaction call sites added by B).
- Why: The baseUrl presence comes from parsing the selection key (a parse outcome) and the mode is a prop, not the structure of a message or payload.
- Evidence: `const parsed = parseModelSelectionKey(selected);`
- Rule: R9; prompt basis guidance
- Your answer: 

## 16. QwenLM/qwen-code#B13437: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/13437
- Repair action: when plain model text contains recoverable XML-style tool-call blocks (<invoke> or, after B, <function=...>) and no structured tool calls arrived, the program extracts them into functionCall parts and strips them from the text
- Decision path: Caller processStreamResponse (not shown, per A's PR text) guards with hasToolCall === false and containsXmlToolCalls before calling tryRecoverXmlToolCalls; inside, recoverableToolCallBlocks applies TOOL_CALL_PATTERN plus fence/example/nesting filters, and tryRecoverXmlToolCalls checks empty result and the 0.8 prose ratio.
- Why: The caller guard hasToolCall === false tests whether the response carried structured functionCall parts, a part-type check on the response (R14).
- Evidence: `only activates when NO structured tool_calls were received`
- Rule: R14, R6
- Your answer: 

## 17. QwenLM/qwen-code#B13788: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/13788
- Repair action: when a compression side-query's estimated prompt plus requested output would exceed the effective window, the program clamps the requested output budget to the remaining window (now capped at the server-reported ceiling on the main route)
- Decision path: compress() computes reactiveContextCeiling from opts.observedServerCeiling, opts.observedServerCeilingKind, sideQueryOnMainRoute and opts.requestRouteKey, sets budgetWindow (or the compaction model window found in the registry), and passes it to computeCompactionOutputBudget; the ceiling values are threaded in from the reactive overflow handler.
- Why: The tested fields are caller-supplied option fields (R8), not message or payload structure.
- Evidence: `opts.observedServerCeilingKind !== 'input'`
- Rule: R8
- Your answer: 

## 18. QwenLM/qwen-code#B14265: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: No role, part type or field presence of a message selects the case; the name is tested as a tool identifier and the profile as a session option.
- Evidence: `(request.call.name === 'skill' && this.skills !== undefined) ||`
- Rule: R14
- Your answer: 

## 19. QwenLM/qwen-code#B14377: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/14377
- Repair action: when a Turn whose submission was attempted is about to be terminally failed, the program cancels the admitted Turn through the Session's bound Harness first (B adds recovery-based cancellation after restarts and retries while it is not ready)
- Decision path: fail() re-reads the Turn, checks submissionAttempted, computes recoveryBlocked from the failure code and passes it to cancelAdmittedTurnBeforeTerminalFail, which checks harnessEventEpoch, workspace-files availability, `recoveryBlocked && workspace && RUNNING`, harnessBootId/bindHarness, and a caught 409 hosted_turn_recovery_required.
- Why: The record fields tested (harnessEventEpoch, status RUNNING, harnessBootId, submissionAttempted) are runtime status of the Turn and Session, which is Runtime entity state.
- Evidence: `if (current.harnessEventEpoch() == null) { ... "RUNNING".equals(current.status())`
- Rule: R14, R16
- Your answer: 

## 20. QwenLM/qwen-code#B16445: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/16445
- Repair action: when a Session's saved hosted-workspace profile is one of the search profiles (after B also hosted-workspace-files/1), the turn advertises the glob tool
- Decision path: HostedWorkspaceToolTurn's declaration method returns early for residentWorkspace and the read profile, then calls the predicate isHostedWorkspaceSearchProfile (which B widened) and includes HOSTED_GLOB_TOOL via `search ? [...] : []`. Repair action choice uncertain: A's changed line is a schema `additionalProperties: false`.
- Why: No field, role or type of a message or payload is tested; the decision reads the profile identifier and session flags.
- Evidence: `if (isHostedWorkspaceReadProfile(this.profile)) {`
- Rule: R14
- Your answer: 

## 21. QwenLM/qwen-code#B17513: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/17513
- Repair action: when cache retention is configured to '1h', the program stamps ttl:'1h' on cache_control anchors to request the extended cache tier instead of omitting ttl (B extends this from Anthropic anchors to qwen4 DashScope cache breakpoints)
- Decision path: Converter code is not in the input; per gh pr diff (K1), B adds DashScope resolveCacheControl(model), which returns the ttl:'1h' marker when the wire model starts with 'qwen4' and this.contentGeneratorConfig.cacheRetention === '1h'; addCacheControlToContentArray passes that marker unchanged to addCacheControlToContent.
- Why: The rule reads a configuration field and the model name prefix, not roles, part types or field presence of a message.
- Evidence: `this.resolveWireModel(model).startsWith('qwen4') && this.contentGeneratorConfig.cacheRetention === '1h'`
- Rule: R9, R14
- Your answer: 

## 22. QwenLM/qwen-code#B18440: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/18440
- Repair action: when the latest turn is absent or was cancelled before Harness admission, the program asks the Harness for recovery evidence with a null prompt target, so the Harness checks its last accepted input (B reuses this for unattached replicas)
- Decision path: recoveryPrompt(turn) returns null when turn == null or cancelledBeforeAdmission(turn) (status CANCELLED, no submission, no event epoch); evidence() and B's unattachedEvidence() pass that target to harness.inspectRecovery / inspectUnattachedRecovery; unattachedEvidence runs only when `evidence == null && publicView && no cached attachment`.
- Why: The checks read the Turn record's runtime status, submission mark and event epoch, which is Runtime entity state, not message shape.
- Evidence: `return turn != null && "CANCELLED".equals(turn.status()) && !turn.submissionAttempted() && turn.harnessEventEpoch() == null;`
- Rule: R14, R16
- Your answer: 

## 23. QwenLM/qwen-code#B18641: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/18641
- Repair action: when no live Harness evidence is available, the recovery view answers ready from durable state (exact native terminal on a live journal head, no cached attachment, no unsettled work); B drops the `!active` guard because active Turns now return earlier from durable state
- Decision path: inspect() tests evidence == null (evidence() returns null when the Harness read throws or names another prompt), turn != null, head != null, "ACTIVE".equals(head.journalState()), cachedRecoveryAttachment(...) == null, hasNativeTerminal(...) and !hasUnsettledWork(...); B added an earlier `if (active)` branch that returns durable views for every active Turn.
- Why: The tested fields are the status of runtime entities (journal head state, turn status, cached attachment, unsettled work), which R14/R16 place under runtime entity state, not data-object shape.
- Evidence: `&& "ACTIVE".equals(head.journalState()) && harness.cachedRecoveryAttachment(session.tenantId(), session.sessionId()) == null`
- Rule: R14, R16
- Your answer: 

## 24. QwenLM/qwen-code#B3451: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/3451
- Repair action: On Windows, the program merges PATH-like environment keys (Path, PATH, ...) into one canonical PATH before spawning a process; B extracts the helper and also applies it to MCP stdio servers.
- Decision path: normalizePathEnvForWindows checks process.platform === 'win32' and filters env keys by key.toLowerCase() === 'path'; the new call site in createTransport runs on the stdio branch (mcpServerConfig.command set, no SDK/auth-provider/httpUrl/url branch taken).
- Why: The deciding values are environment variable keys and MCP server config fields, which map to Environment variables and Configured settings rather than message structure.
- Evidence: `(key) => key.toLowerCase() === 'path',`
- Rule: R9 (config field takes source category)
- Your answer: 

## 25. QwenLM/qwen-code#B3735: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: Message role and functionCall/functionResponse checks decide whether a split point exists.
- Evidence: `if (lastContent?.role === 'model') {
    if (!hasFunctionCall(lastContent)) return contents.length;`
- Rule: R14
- Your answer: 

## 26. QwenLM/qwen-code#B4117: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/4117
- Repair action: When /model --fast names a model that is not configured (before B for the current auth type; after B for the selector's auth type or any auth type), the program rejects it with an error instead of persisting it.
- Decision path: Inline in the modelCommand action: --fast branch with a model name, resolveModelId parse (failure rejects), then membership of selector.modelId in the auth-type or all-configured model list.
- Why: The decision tests model identity and configured-model membership (and the parse result), not roles, part types or field presence of a message object.
- Evidence: `if (!availableModels.some((model) => model.id === selector.modelId)) {`
- Rule: prompt: Object structure only when no more specific category
- Your answer: 

## 27. QwenLM/qwen-code#B4909: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: The checks read directory entries and manifest file existence (Filesystem), not fields of a message or payload.
- Evidence: `const lonelyDir = entries.find((entry) => entry.isDirectory());`
- Rule: 
- Your answer: 

## 28. QwenLM/qwen-code#B5183: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/5183
- Repair action: When queued mid-turn user messages are drained after tool execution, the program injects them into the next tool-result request and records them (B resolves @-commands and keeps image parts).
- Decision path: Inline in the tool-completion handler: not quota-switched, turn not cancelled/aborted, drained queue non-empty; per message B adds abort checks and skips messages whose @-command resolution fails, times out (10 s) or is refused with tool displays.
- Why: The skip uses status fields of the @-command resolution result (shouldProceed, processedQuery), which is a resolution outcome rather than message structure.
- Evidence: `const shouldSkipMidTurnMessage = !atCommandResult.shouldProceed && (atCommandResult.toolDisplays?.length ?? 0) > 0;`
- Rule: R9; prompt Parse or lookup outcome
- Your answer: 

## 29. QwenLM/qwen-code#B6370: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: The errorKind field belongs to the error, so the error category applies rather than object structure.
- Evidence: `if (data && typeof data['errorKind'] === 'string') {`
- Rule: prompt (errors more specific than object structure)
- Your answer: 

## 30. QwenLM/qwen-code#B7741: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/7741
- Repair action: when a $...$ span is a valid inline-math span (unescaped delimiters by backslash parity, not currency, not inside code), the program renders it as LaTeX instead of literal text
- Decision path: The recognition rule lives in inline-math.ts helpers (readInlineMathSpan via findNextInlineMath / mergeInlineMathMatches, changed by B), gated by the enableInlineMath flag passed from the renderer props; RenderInline, getPlainTextLength and renderMarkdownToAnsi only test the yielded token.kind === 'math' and render.
- Why: token.kind is only the helper's own result tag; the information actually tested is the lexical form of the text (dollar signs, backslash parity).
- Evidence: `token.kind === 'math' ? token.span.index : (token.match.index ?? 0);`
- Rule: Step 1 (action site testing a helper result), basis boundary
- Your answer: 

## 31. QwenLM/qwen-code#B9272: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/9272
- Repair action: when an auditor's return fails a certification bar (lead contradicts, clause restates the all-clear, clause contradicts, names no walk, too thin, findings unread), the program classifies it unknown instead of dry so the chunk stays under audit
- Decision path: classifyReturn checks rec.returned, a filed finding, tool-call counts, territory read, receipt match and standalone form, then B's split polarity bars (NEGATION_MARKER_RE, CLAUSE_CORE_RE) inline, namesTheWalk/substantiveClause helpers, and the findingsRead argument.
- Why: The record fields tested are agent status and tool-call tallies (Runtime state/counts) and the bars are lexical tests on the return text, not message roles or part types.
- Evidence: `if (rec.successfulToolCalls === 0) return unknown('no successful tool calls');`
- Rule: R14
- Your answer: 

## 32. QwenLM/qwen-code#B9801: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/9801
- Repair action: When an existing review comment overlaps a new finding's location, the program classifies it as overlap so the duplicate finding is dropped.
- Decision path: Inline in classifyExistingComments: comment not stale or replied-to, then overlapsNewFinding (same file path and intersecting line ranges, start_line falling back to line).
- Why: The start_line field is read with a fallback (defensive), and the decision uses field values (path, line positions), not field presence, roles or types.
- Evidence: `const commentStartLine = c.start_line ?? commentLine;`
- Rule: Step 1 defensive exclusion
- Your answer: 

## 33. aaif-goose/goose#B13487: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/aaif-goose/goose/pull/13487
- Repair action: when a provider has a catalog_provider_id, the program looks up the model's vision support in the catalog under that id (now shared by the provider registry and the SDK), instead of losing image support for renamed providers
- Decision path: normalize_model_config: `if let Some(catalog_provider_id) = self.catalog_provider_id.as_deref()` then with_provider_vision_support(name, Some(id)); the SDK's to_goose_model_config calls with_provider_vision_support(provider_name, declared.catalog_provider_id) directly, so the presence check moves into that function (model.rs, not shown).
- Why: catalog_provider_id is a provider config field set once at registration (configuration/creation option), not the shape of a message or event.
- Evidence: `if let Some(catalog_provider_id) = self.catalog_provider_id.as_deref() {`
- Rule: R16, R9
- Your answer: 

## 34. aaif-goose/goose#B5518: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/aaif-goose/goose/pull/5518
- Repair action: when an OpenAI provider request fails with a retryable error, the program retries it through ProviderRetry::with_retry (B adds it to complete, stream, model listing and embeddings)
- Decision path: Each call site wraps the request in self.with_retry(...) unconditionally; inside the closure, non-success status is mapped with map_http_error_to_provider_error and a JSON `error` field becomes ProviderError::Authentication; with_retry (retry.rs, not shown) decides retry by error kind.
- Why: Inside the retried closure, the presence of an `error` field in the models response turns it into an Authentication error, which decides how the retry path treats it.
- Evidence: `if let Some(err_obj) = json.get("error") {`
- Rule: R9 (fixed field on response), R13
- Your answer: 

## 35. aaif-goose/goose#B6210: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: The checks read window existence, pending-link state and the URL hostname, not fields or part types of a message or event object.
- Evidence: `if (existingWindows.length > 0) { ... if (parsedUrl.hostname === 'extension') {`
- Rule: R14
- Your answer: 

## 36. aaif-goose/goose#B8219: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/aaif-goose/goose/pull/8219
- Repair action: when keyring use is disabled, the program stores secrets in a file instead of the keyring (B also honours GOOSE_DISABLE_KEYRING set in config.yaml)
- Decision path: Config::default chooses SecretStorage::File when `env::var("GOOSE_DISABLE_KEYRING").is_ok() || keyring_disabled_in_config(&config_path)`; the helper reads the YAML and accepts a boolean true or the string "true".
- Why: The bool/string type test is on a configuration value, so the configuration source wins over object shape.
- Evidence: `.map(|v| v.as_bool().unwrap_or(false) || v.as_str().is_some_and(|s| s == "true"))`
- Rule: R15, R9
- Your answer: 

## 37. anomalyco/opencode#B29991: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/anomalyco/opencode/pull/29991
- Repair action: when the model is Anthropic Opus 4.7 or later (now also SAP AI Core's inverted claude-4.7-opus ids), the program offers adaptive reasoning variants instead of budget thinking
- Decision path: anthropicOpus47OrLater (B changed its regex) feeds anthropicAdaptiveEfforts; variants() gates on model.capabilities.reasoning, the provider package switch case, `model.api.id.includes("anthropic")`, `if (adaptiveEfforts)` and B's new `adaptiveOpus ?` ternary.
- Why: The checks read model ids, provider package and catalog capability metadata, which are Model/provider identity, not message or payload structure.
- Evidence: `if (!model.capabilities.reasoning) return {}`
- Rule: taxonomy basis 2 (catalog metadata)
- Your answer: 

## 38. anomalyco/opencode#B30482: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/30482
- Repair action: when the provider package is SAP AI Core, the program exposes reasoning variants for the model (thinking budgets for anthropic, reasoning_effort for gpt/o-series), now wrapped in modelParams
- Decision path: variants(): `if (!model.capabilities.reasoning) return {}`, the excluded-id list, `switch (model.api.npm)` case sap, then inline `id.includes("anthropic")`, gemini 2.5, gpt/o-regex branches; each branch calls wrapInSapModelParams (and googleThinkingVariants / openaiReasoningEfforts) to build the result.
- Why: The checks read model catalog metadata (capabilities.reasoning), provider package and model-id substrings, which are Model/provider identity rather than message or payload shape.
- Evidence: `case "@jerome-benoit/sap-ai-provider-v2": {
      if (id.includes("anthropic")) {`
- Rule: taxonomy basis 2 (catalog metadata)
- Your answer: 

## 39. anomalyco/opencode#B63022: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/63022
- Repair action: when refreshing a stored OAuth credential, the program re-reads the row under the shared lock and, if the refresh token it holds is no longer current, returns the stored tokens instead of spending it (and discards a save if the row changed meanwhile)
- Decision path: Credential.refresh (moved here by B): `if (current?.value.type !== "oauth") return undefined`, `if (!input.stale(current.value, now))` skip and return stored, then `latest.value.access !== current.value.access || latest.value.refresh !== current.value.refresh` discard. The `stale` predicate is supplied by connectProvider: `stale: (current) => current.refresh === token`.
- Why: The deciding information is whether the stored row's tokens still match the held token (runtime credential state); the `type !== "oauth"` test only handles a credential that is gone or not OAuth.
- Evidence: `if (current?.value.type !== "oauth") return undefined`
- Rule: prompt defensive-check exclusion, R6, R14
- Your answer: 

## 40. anomalyco/opencode#B67748: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/67748
- Repair action: when a title regeneration is already in flight for a session, the program does not start a second one (repeat triggers join it, and menus disable the action)
- Decision path: The shared regenerator's reducer transitionSessionTitleRegenerate skips with `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }` on regenerate.requested; menus and commands disable the trigger via the regenerating() predicate; the controller routes a bare (empty) title to regenerate (gh pr diff, K1).
- Why: The reducer's event.type dispatch only routes events; the deciding information is the in-flight map of running regenerations.
- Evidence: `if (event.type === "regenerate.requested") {`
- Rule: R14 (runtime status, not message shape)
- Your answer: 

## 41. anomalyco/opencode#B68824: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/anomalyco/opencode/pull/68824
- Repair action: When a compaction request on the unshrunk conversation is rejected as payload-too-large (now also media-limit), the program resends the conversation as text.
- Decision path: In the compaction loop: cause instanceof AIError, cause.details.kind payload-too-large or media-limit (set by classifyProviderFailure from status, codes and message regexes), and the current request is prepared.request or shrink.history.
- Why: The kind field and instanceof check are on an error object, so the Errors category describes them, not generic object structure.
- Evidence: `(tooLarge || cause.details.kind === "media-limit") &&`
- Rule: prompt: Object structure only when no more specific category
- Your answer: 

## 42. anomalyco/opencode#B7962: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/anomalyco/opencode/pull/7962
- Repair action: when a custom server URL is configured (desktop setting or, new in B, server.port in the CLI config), the desktop app connects to it with a health check and retry/start-local dialog instead of spawning the local sidecar
- Decision path: The setup task computes custom_url from get_default_server_url or get_server_url_from_config (config.server.port) and passes it to setup_server_connection, which tests `if let Some(url) = custom_url` and check_server_health before falling back to the local server.
- Why: The fields tested (config.server, server.port) belong to a configuration object, so they count as configured settings, not message/event structure.
- Evidence: `let server = config.server.as_ref()?; let port = server.port?;`
- Rule: R9
- Your answer: 

## 43. cline/cline#B14395: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/cline/cline/pull/14395
- Repair action: when the turn is in an API-error phase where Retry is offered, the program submits the preserved composer draft as a messageResponse and consumes it only after it is sent (instead of losing it).
- Decision path: recoverySeq is computed inline in useMessageHandlers from turnState.phase === 'error' and buttonsForPhase(...).primaryAction === 'retry'; handleSendMessage takes the recoveryDraft path, and sendErrorRecoveryResponse also requires claimErrorRecovery() (dedupe of a second recovery action).
- Why: The anchor message kind (e.g. mistake_limit_reached shows Proceed) fed to buttonsForPhase decides whether Retry is the primary action.
- Evidence: `the anchor only refines the button set (mistake_limit_reached shows Proceed)`
- Rule: R14
- Your answer: 

## 44. google-gemini/gemini-cli#B11815: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/11815
- Repair action: when a file or folder matches .gitignore or .geminiignore (and the respective respect option is on), the program skips or marks it ignored in the folder structure
- Decision path: readFullStructure now calls `options.fileService?.shouldIgnoreFile(filePath, filterFileOptions)` in a one-line if; the respect flags and ignore matching moved into shouldIgnoreFile/filterFiles.
- Why: The checks read ignore-file matches and filtering options; entry.isFile/isDirectory only picks the loop and is filesystem information.
- Evidence: `if (entry.isFile()) {`
- Rule: prompt basis rules
- Your answer: 

## 45. google-gemini/gemini-cli#B13010: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/13010
- Repair action: when an MCP server's authProviderType is google_credentials (or service account impersonation), the program attaches the matching credential auth provider to the URL transport
- Decision path: createTransport checks `mcpServerConfig.httpUrl || mcpServerConfig.url` (and the noUrl error checks) and calls createAuthProvider, which tests authProviderType and constructs the provider; createUrlTransport picks HTTP vs SSE.
- Why: The deciding fields (authProviderType, url, httpUrl) belong to the server's settings object, so they are configured settings.
- Evidence: `mcpServerConfig.authProviderType === AuthProviderType.GOOGLE_CREDENTIALS`
- Rule: R9; prompt boundary (settings object argument)
- Your answer: 

## 46. google-gemini/gemini-cli#B15006: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/15006
- Repair action: when a shell command is chained, the program requires every sub-command to be allowed before auto-approving it (now also in the policy engine's ALLOW rules)
- Decision path: PolicyEngine.check now tests `SHELL_TOOL_NAMES.includes(toolCall.name) && rule.decision === PolicyDecision.ALLOW` and `if (command)`, then splits the command and checks each sub-command; isShellInvocationAllowlisted (moved) parses segments and matches each against allowlist patterns.
- Why: The tool-call name check selects which kind of call (shell) gets the per-segment check.
- Evidence: `SHELL_TOOL_NAMES.includes(toolCall.name)`
- Rule: prompt boundary (kind field selects situations)
- Your answer: 

## 47. google-gemini/gemini-cli#B15218: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/15218
- Repair action: when the clipboard contains an image on macOS or (after B) Windows, the program saves it to a temporary .gemini-clipboard file and returns its path
- Decision path: saveClipboardImage's inline platform gate (darwin or win32); the paste handler (not shown) is reached via the PASTE_CLIPBOARD key binding and checks clipboardHasImage, a predicate B also widened to Windows (PowerShell ContainsImage / macOS osascript regex).
- Why: No message or payload field/type check is on the path; key events are key codes and the rest is platform and clipboard text.
- Evidence: `if (process.platform !== 'darwin' && process.platform !== 'win32') {`
- Rule: 
- Your answer: 

## 48. google-gemini/gemini-cli#B16270: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/16270
- Repair action: when the terminal does not support the Kitty protocol but supports modifyOtherKeys (new in B: or did not answer the query but answered device attributes), the program enables modifyOtherKeys
- Decision path: enableSupportedModes tests kittySupported, then `modifyOtherKeysSupported === true || (modifyOtherKeysSupported === undefined && deviceAttributesSupported)`; those fields are set by the detection handler from regex matches on the terminal's responses.
- Why: The checks read capability flags derived from regex matches on terminal responses (runtime state / parse outcome), not roles or fields of a message or event object.
- Evidence: `this.modifyOtherKeysSupported === true ||`
- Rule: R16, basis boundary
- Your answer: 

## 49. google-gemini/gemini-cli#B17311: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/17311
- Repair action: when an MCP server is spawned over stdio, the program sanitizes/redacts the environment passed to the child process (now forcing redaction on and including extension env)
- Decision path: createTransport takes the stdio branch on `mcpServerConfig.command` and calls sanitizeEnvironment with enableEnvironmentVariableRedaction: true; inside sanitizeEnvironment the per-variable redaction checks run against the NEVER_ALLOWED lists B extended.
- Why: The deciding values are an MCP server config field (settings) and a caller-passed redaction flag, not message/event shape.
- Evidence: `if (mcpServerConfig.command) {`
- Rule: R8, R9
- Your answer: 

## 50. google-gemini/gemini-cli#B18470: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: No message/event field or part type selects the situations.
- Evidence: `categorizeAtCommands(commandParts, config)`
- Rule: R14
- Your answer: 

## 51. google-gemini/gemini-cli#B21206: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/21206
- Repair action: In small terminals, the settings dialog hides the scope selector when doing so shows more than one extra item.
- Decision path: Inside BaseSettingsDialog's layout memo after B: availableHeight present, initialShowScope (prop from caller, hasWorkspace), availableHeight < 25, and maxItemsWithoutScope > maxItemsWithScope + 1.
- Why: The deciding values are terminal height counts and a caller-supplied showScopeSelector prop (from settings.workspace.path), not message or payload structure.
- Evidence: `if (initialShowScope && availableHeight < 25) {`
- Rule: R8; R9
- Your answer: 

## 52. google-gemini/gemini-cli#B22890: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/22890
- Repair action: when automatic cleanup deletes a session, the program also purges the session directory (plans, tasks), logs and tool outputs, now for all files sharing the session's shortId except the current session.
- Decision path: identifySessionsToDelete selects expired/corrupt/over-limit sessions; cleanupExpiredSessions derives a shortId, filters matching filenames, parses each file's sessionId, skips the current session and calls deleteSessionArtifactsAsync only with a sessionId; that helper has path-containment guards.
- Why: Artifacts are purged only if the parsed file object has a string sessionId field, a gate B added.
- Evidence: `'sessionId' in content
                ) {`
- Rule: R6, R9
- Your answer: 

## 53. google-gemini/gemini-cli#B29506: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/29506
- Repair action: when an allowed shell command contains redirection and the matching rule does not allow redirection (new in B: always for command-prefix rules, even in AUTO_EDIT/YOLO, and using the sub-command's own rule), the program downgrades ALLOW to ASK_USER
- Decision path: The shell-check method calls the predicate helper shouldDowngradeForRedirection(command, allowRedirection, rule) and, if true, tests `aggregateDecision === ALLOW` before downgrading; the helper tests allowRedirection, hasRedirection(command), rule.argsPattern and the approval mode; allowRedirection comes from the matched rule (set when the user saves an 'always allow').
- Why: rule.argsPattern is a field of a configured policy rule, so it reads policy/configuration, not the structure of a message or event.
- Evidence: `if (rule?.argsPattern && !allowRedirection) { return true; }`
- Rule: R9 (settings/config object field)
- Your answer: 

## 54. google-gemini/gemini-cli#B29968: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/29968
- Repair action: When an edited numeric setting value does not parse to a finite number (now also Infinity/overflow), the program rejects it (returns null) so the stored value is kept.
- Decision path: Inline in parseEditedValue: type === 'number', non-empty trimmed text, then !Number.isFinite(Number(text)).
- Why: type === 'number' is the setting's declared schema type passed in as an argument, better described as caller-supplied/settings information than message or payload structure.
- Evidence: `if (type === 'number') {`
- Rule: R8; R9
- Your answer: 

## 55. google-gemini/gemini-cli#B3727: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/3727
- Repair action: when respectGitIgnore (new in B: or respectGeminiIgnore) is enabled and a file or folder is ignored, the program leaves it out of the folder structure (folders shown as ignored)
- Decision path: readFullStructure tests `options.fileFilteringOptions.respectGitIgnore && fileService.shouldGitIgnoreFile(...)` or the geminiignore equivalent inline; fileFilteringOptions is passed in by getFolderStructure's caller (defaulting to DEFAULT_FILE_FILTERING_OPTIONS), and loadCliConfig builds it from settings for memory loading.
- Why: The fields tested are options passed by the caller, not roles or parts of a message/event object.
- Evidence: `(options.fileFilteringOptions.respectGitIgnore && options.fileService.shouldGitIgnoreFile(filePath))`
- Rule: R8
- Your answer: 

## 56. google-gemini/gemini-cli#B5624: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/google-gemini/gemini-cli/pull/5624
- Repair action: when console messages are emitted in the patched console (new in B: non-interactive mode routes them to stderr), the program redirects them away from normal output and drops debug messages unless debug mode is on
- Decision path: runNonInteractive constructs ConsolePatcher with stderr: true and debugMode from config and calls patch() to install it; the patched method tests params.stderr and `type !== 'debug' || params.debugMode`.
- Why: The kind of console message (debug vs log/warn/error) selects which messages are dropped.
- Evidence: `if (type !== 'debug' || this.params.debugMode) {`
- Rule: Basis guidance (kind check that selects situations)
- Your answer: 

## 57. openai/codex#B15239: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/openai/codex/pull/15239
- Repair action: when a turn is interrupted (now also when a thread is forked with the Interrupted snapshot mode while the source ends mid-turn), the program appends a model-visible <turn_aborted> marker to history
- Decision path: Live path: `if reason == TurnAbortReason::Interrupted` in the abort routine records interrupted_turn_history_marker(). New fork path (thread_manager.rs, from gh pr diff): `match snapshot { ForkSnapshot::Interrupted => if snapshot_state.ends_mid_turn { append_interrupted_boundary(...) } }`, where ends_mid_turn scans rollout items after the last user message for TurnComplete/TurnAborted events.
- Why: ends_mid_turn is decided by scanning the rollout for TurnComplete/TurnAborted event kinds, which is a kind test on history items.
- Evidence: `matches!(item, RolloutItem::EventMsg(EventMsg::TurnComplete(_) | EventMsg::TurnAborted(_)))`
- Rule: R14; K1 (gh pr diff)
- Your answer: 

## 58. openai/codex#B19016: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/openai/codex/pull/19016
- Repair action: when the fs sandbox helper runs outside legacy Landlock and a helper executable's parent directory is not already readable, the program adds that directory as a read entry to the sandbox policy (B adds the codex-linux-sandbox alias parent).
- Decision path: run picks the root list (empty under use_legacy_landlock, else helper_read_roots) and always calls add_helper_runtime_permissions; that function skips each root for which file_system_policy.can_read_path_with_cwd returns true.
- Why: use_legacy_landlock is a context flag field (caller/setting), and the Option checks only guard missing paths.
- Evidence: `if sandbox.use_legacy_landlock {`
- Rule: R8, R6
- Your answer: 

## 59. openai/codex#B24351: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/openai/codex/pull/24351
- Repair action: when the previous list item rendered more than one line (previously: contained a code block), the program inserts a blank separator line before the next list marker
- Decision path: In end_tag(TagEnd::Item): `self.text.lines.len().saturating_sub(start_line_count) > 1` sets the per-list needs_blank flag; start_item takes that flag and calls push_blank_line() when it is set.
- Why: The deciding information is the number of rendered lines and the writer's stored flag; the TagEnd::Item arm only dispatches the list-item event and does not separate repair situations.
- Evidence: `if self.text.lines.len().saturating_sub(start_line_count) > 1`
- Rule: prompt basis (counts vs object structure)
- Your answer: 

## 60. openai/codex#B45811: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/openai/codex/pull/45811
- Repair action: when keyboard enhancement is disabled by the env override or by WSL with a VS Code (new in B: or inconclusive) terminal detection, the program skips enabling keyboard enhancement
- Decision path: enable_keyboard_enhancement returns early on keyboard_enhancement_disabled(), which reads the env var, running_in_wsl and detect_vscode_terminal; keyboard_enhancement_disabled_for checks parse_bool_env and `is_wsl && matches!(VsCode | Unknown)`; read_windows_vscode_detection_with_timeout maps spawn failure, timeout and non-1 exit codes to Unknown.
- Why: The VscodeDetection value is a computed detection status from environment and probe results, not fields or types of a message or payload.
- Evidence: `matches!(
            vscode_detection,
            VscodeDetection::VsCode | VscodeDetection::Unknown`
- Rule: prompt basis (Object structure only when no more specific category)
- Your answer: 

## 61. OpenHands/OpenHands#B6243: suggest **no** (sure; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/6243
- Repair action: When no git patch is available, the program fills the success-check prompt with the default text 'No changes made yet'.
- Decision path: The inline `git_patch or self.default_git_patch` in each template.render call decides the substitution; callers only pass git_patch along (their issues_context/last_message checks guard missing values).
- Why: The condition is a truthiness test on the git_patch argument (missing or empty value), not a field, role or type of a data object.
- Evidence: `git_patch=git_patch or self.default_git_patch,`
- Rule: prompt basis boundary (emptiness check); R6
- Your answer: 

## 62. QwenLM/qwen-code#B5892: suggest **no** (sure; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/5892
- Repair action: on Windows, when a PTY shell is torn down (exit cleanup, cancel, and now normal completion or post-promote settle while the shell is still alive), the program kills the shell process (tree) with taskkill
- Decision path: getCleanupStrategy picks windowsStrategy by `os.platform() === 'win32'`; the finalizer and firePostSettle check `os.platform() === 'win32' && ShellExecutionService.isPtyActive(pid)` (process.kill(pid,0) liveness) and call windowsKillPid(pid, tree) where tree = cancelKillDispatched; performCancelKill checks `!ptyProcess.pid || exited` and win32.
- Why: No message or event field, role or type is tested; the checks use platform, process liveness and in-memory flags.
- Evidence: `if (!ptyProcess.pid || exited) return;`
- Rule: prompt basis rules, R14
- Your answer: 

## 63. QwenLM/qwen-code#B6683: suggest **yes** (sure; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/6683
- Repair action: when output is truncated at MAX_TOKENS, the program re-sends an escalated or continuation-recovery stream; B makes those follow-up streams retry (rollback + delay + RETRY) when they throw InvalidStreamError such as a leaked protocol tag
- Decision path: Outer guard in the send generator `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride`, then `shouldEscalateMaxOutputTokens` / the recovery while-loop (finish reason MAX_TOKENS, count < limit, hasFunctionCall skip) call the local streamWithInvalidStreamRetries, whose catch tests `instanceof InvalidStreamError` and `retryCount >= maxRetries`; processStreamResponse throws InvalidStreamError when `protocolTagDetector.leaked` (B dropped the !hasToolCall exemption).
- Why: The path tests the response finish-reason field and whether the last history entry is a model turn with a functionCall part.
- Evidence: `lastEntry?.role === 'model' && lastEntry.parts?.some((p) => p.functionCall) === true`
- Rule: R14
- Your answer: 

## 64. google-gemini/gemini-cli#B14456: suggest **no** (sure; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/14456
- Repair action: after memory is refreshed, the program updates the chat's system instruction if the chat is initialized (B: shared refreshMemory, now also used by the a2a server's /memory refresh and add)
- Decision path: refreshMemory calls `config.updateSystemInstructionIfInitialized()` unconditionally after reloading; the check is inferred inside that method from its name. CLI refresh calls refreshMemory under `if (config)`; a2a RefreshMemoryCommand calls it unconditionally; AddMemoryCommand calls it after `if (tool)`.
- Why: The decision rests on whether the chat is initialized (runtime state); no message or payload shape is tested.
- Evidence: `await config.updateSystemInstructionIfInitialized();`
- Rule: R5, R14
- Your answer: 
