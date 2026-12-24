# Separate error-classification layer (35 items)

Question: does **Separate error-classification layer** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B11169: suggest **no** (lean; DeepSeek p=0.2)

- B: https://github.com/Kilo-Org/kilocode/pull/11169
- Repair action: when rejecting or replying to a stale prompt fails with a NotFound error, the program treats it as already handled (ignores the error / clears the stale prompt) instead of throwing
- Decision path: isNotFound (and isNotFoundError in question.ts) inspect the error's name/_tag/status and return a boolean; the drain loop tests `error && !isNotFound(error)` before throwing, and question handlers test isNotFoundError in their catch before stale/recover.
- Why: isNotFound is a boolean predicate consumed directly at the action site; no code maps the failure into an error type or status that separate recovery code acts on.
- Evidence: `if (error && !isNotFound(error)) throw new Error(`Failed to reject question ${q.id}: ${String(error)}`)`
- Rule: R13; taxonomy def 3 vs 4
- Your answer: 

## 2. Kilo-Org/kilocode#B12511: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/Kilo-Org/kilocode/pull/12511
- Repair action: when replying to or rejecting a question fails with NotFound, the program re-scans pending questions and either dismisses it as stale or (new in B) retries the reply in the rediscovered directory
- Decision path: In the catch block, isNotFoundError(error) decides whether recover() is called; recover() rescans and returns a route (retry/stale/failed, stale also performs dismissal), and the handler acts on route.kind and route.dir !== dir.
- Why: recover() decides the route from rescan results (seen/complete), not by mapping the failure into an error type; the error test itself is a boolean predicate.
- Evidence: `if (!result.complete) return { kind: "failed" }`
- Rule: R13; taxonomy def 3 vs 4
- Your answer: 

## 3. Kilo-Org/kilocode#B13647: suggest **no** (lean; DeepSeek p=0.28)

- B: https://github.com/Kilo-Org/kilocode/pull/13647
- Repair action: when a question reply or reject fails with a not-found error, the program recovers the question's current directory and retries the reply/reject there
- Decision path: In the catch block of handleQuestionReply/handleQuestionReject: `isNotFoundError(error, true) ? await recover(...)` (the helper moved to not-found.ts), then `route?.kind === "retry" && route.dir !== dir` before retrying.
- Why: isNotFoundError is a boolean predicate called at the catch site; no code assigns an error type or status for later handling.
- Evidence: `export function isNotFoundError(error: unknown, tagged = false): boolean {`
- Rule: R13
- Your answer: 

## 4. OpenHands/OpenHands#B18030: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/OpenHands/OpenHands/pull/18030
- Repair action: when an API request fails with a server response (a response body, now also an SDK HttpError), the program shows the server's readable message or a localized fallback instead of the connection wording or raw transport text
- Decision path: displayInstallError (A's site) now calls B's new getApiOrConnectionErrorMessage unconditionally; that function tests `getApiErrorBody(error) || isSdkHttpError(error)` and then calls getApiErrorMessage (which extracts message/detail/validation/error fields and returns the fallback for a bodiless HttpError), otherwise retrieveAxiosErrorMessage || fallback.
- Why: isSdkHttpError only recognizes the error's shape inline on the decision path; no code assigns an error type or status that a separate recovery step later acts on.
- Evidence: `error.name === "HttpError" &&
    "status" in error &&
    typeof error.status === "number"`
- Rule: R13
- Your answer: 

## 5. OpenHands/OpenHands#B19186: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: retryTransientRequest is used directly as a retry predicate; no shown code maps failures into an error type that other code then acts on.
- Evidence: `retry: (failureCount, error) =>
      activeResumeKeyRef.current !== null &&
      retryTransientRequest(failureCount, error),`
- Rule: R13
- Your answer: 

## 6. QwenLM/qwen-code#B10007: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/10007
- Repair action: when an untracked file (or workspace artifact) is opened, the program refuses to follow a symlink, using O_NOFOLLOW or, where it is missing, an lstat/open/fstat identity check, and for diff reads falls back to a plain open only when identity is unverifiable (inode 0)
- Decision path: openNoFollow tests `typeof noFollowFlag === 'number'`, else refuses symlinks and runs assertSameIdentity (hasVerifiableInode, dev/ino), which throws ELOOP or EUNVERIFIABLE; openUntrackedForDiffRead catches and falls back to open(absPath) only if isUnverifiableIdentityError(error); callers gate on lstat(...).isFile() first.
- Why: assertSameIdentity/noFollowRejection assign the ELOOP vs EUNVERIFIABLE code, and callers decide the fallback (plain open, or missing without escape) from that code.
- Evidence: `if (!hasVerifiableInode(before.ino)) {
    throw noFollowRejection(`
- Rule: R13
- Your answer: 

## 7. QwenLM/qwen-code#B11684: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/11684
- Repair action: when the Responses endpoint rejects a replayed reasoning item id as over its maximum length, the program downgrades/removes the rejected reasoning items and (new in B) removes their following function-call group and the group's outputs before the single retry
- Decision path: The rejection (ReasoningIdRejection, produced by parsing the 400 error elsewhere) reaches downgradeRejectedReasoningItems, which checks the named item is reasoning, the id length vs maxLength, exceedsMax per item, followingCallGroup for the unit, and droppedCallIds/unitDroppedOriginals set lookups to drop outputs and bare episodes.
- Why: The recovery only runs on a 400 that separate parsing code has classified into a ReasoningIdRejection (named index, maxLength), and the downgrade acts on that classified object; the classifier body is not in B's shown diff.
- Evidence: `A 400 in which the endpoint named one replayed `input[N].id` as being over its own maximum id length.`
- Rule: taxonomy def 4; R13 (classifier not shown, hence lean)
- Your answer: 

## 8. QwenLM/qwen-code#B13678: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/13678
- Repair action: when any call in a hosted tool batch has invalid arguments, the program refuses the whole batch with persisted, model-correctable function errors (B extracted refuseBatch and added a malformed-Unicode shell-input refusal before admission)
- Decision path: In the batch method: `if (unicodeErrors.some((error) => error !== undefined)) return this.refuseBatch(...)` (hostedShellInputError per call) and `if (requests.some((request) => request.validationError)) return this.refuseBatch(...)`, where validationError is assigned per call in prepareRequests; refuseBatch itself only has an inline-size guard that throws.
- Why: validationError is argument validation for the refusal itself, not a layer that classifies failures into retryable error types for other recovery code.
- Evidence: `validationError = 'Hosted Shell requires a nonempty command.';`
- Rule: R13, taxonomy def 4
- Your answer: 

## 9. QwenLM/qwen-code#B13788: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/13788
- Repair action: when a compression side-query's estimated prompt plus requested output would exceed the effective window, the program clamps the requested output budget to the remaining window (now capped at the server-reported ceiling on the main route)
- Decision path: compress() computes reactiveContextCeiling from opts.observedServerCeiling, opts.observedServerCeilingKind, sideQueryOnMainRoute and opts.requestRouteKey, sets budgetWindow (or the compaction model window found in the registry), and passes it to computeCompactionOutputBudget; the ceiling values are threaded in from the reactive overflow handler.
- Why: The overflow error is parsed upstream into a numeric ceiling and kind that are passed as options; no shown code maps a failure into an error type that the clamp code acts on.
- Evidence: `opts.observedServerCeiling &&
      opts.observedServerCeilingKind !== 'input' &&`
- Rule: R13; taxonomy def 4 vs 5
- Your answer: 

## 10. QwenLM/qwen-code#B14377: suggest **yes** (lean; DeepSeek p=0.2)

- B: https://github.com/QwenLM/qwen-code/pull/14377
- Repair action: when a Turn whose submission was attempted is about to be terminally failed, the program cancels the admitted Turn through the Session's bound Harness first (B adds recovery-based cancellation after restarts and retries while it is not ready)
- Decision path: fail() re-reads the Turn, checks submissionAttempted, computes recoveryBlocked from the failure code and passes it to cancelAdmittedTurnBeforeTerminalFail, which checks harnessEventEpoch, workspace-files availability, `recoveryBlocked && workspace && RUNNING`, harnessBootId/bindHarness, and a caught 409 hosted_turn_recovery_required.
- Why: runClaimed maps an unknown-outcome recovery (B widened this) to the failure code managed_runtime_recovery_blocked, and fail() reads that code to choose the recovery cancellation and retry path.
- Evidence: `return fail(claimed, runtimeRecovery.hasUnknownOutcome() ? "managed_runtime_recovery_blocked" : ... boolean recoveryBlocked = "managed_runtime_recovery_blocked".equals(code);`
- Rule: R13
- Your answer: 

## 11. QwenLM/qwen-code#B14681: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/14681
- Repair action: When a Turn's recovery is blocked (workflow generation lost or, at G+, its parked Runtime execution still unknown), the program parks it and keeps the dispatch sweep from re-driving it.
- Decision path: HarnessCoordinator.fail() decides (recoveryBlocked code, submissionAttempted, unreconciled cancel, workspace, parkUnreconciled, not CANCELLING) and calls parkRuntimeRecovery, which writes RUNTIME_RECOVERY_BLOCKED via the store; findDispatchable's SQL excludes Turns whose error_code is one of the blocked codes.
- Why: The coordinator turns an unresolved failure into a stored error_code (RUNTIME_RECOVERY_BLOCKED), and the separate sweep query acts on that code by excluding the Turn from re-dispatch.
- Evidence: `error_code NOT IN ('" + AgentStateStore.WORKFLOW_RECOVERY_BLOCKED + "', '" + AgentStateStore.RUNTIME_RECOVERY_BLOCKED + "')`
- Rule: R13; taxonomy location 4
- Your answer: 

## 12. QwenLM/qwen-code#B15318: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/15318
- Repair action: when the effective compaction selector resolves to the main model's route (B: by route equivalence, not raw string equality) and the other gates hold, the program sends the compression through the shared cache-sharing request instead of the cold summarizer path
- Decision path: Inline in compress: canShareCache = sideQueryOnMainRoute (from the local onMainRoute helper B extracted) && providerSupportsCacheSharing && hasProviderTokenCount && sharedRequestFits (against reactiveContextCeiling from opts.observedServerCeiling) && !opts.requestPayloadTooLarge.
- Why: The server ceiling and payload-too-large flag arrive already parsed in opts; no code shown assigns an error type, and the gate itself sits inline.
- Evidence: `opts.observedServerCeiling && opts.observedServerCeilingKind !== 'input' &&`
- Rule: R13 (requires shown classifying code)
- Your answer: 

## 13. QwenLM/qwen-code#B17748: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/17748
- Repair action: when a Card OpenAPI 200 response body cannot be read, the program (in strict mode, new in B) throws a retryable DingtalkCardRequestError so the outcome is ambiguous instead of silently accepted
- Decision path: In request(): response.ok guard, then `this.options.strictResponses && parsed == null` decides the throw; the thrown error carries retryable=true, which createCardSender's catch maps via isRetryableDingtalkCardError to a definitive/ambiguous failure for the adapter's retry arm.
- Why: The shown code assigns the retryable status on the error, and separate code (createCardSender catch, the adapter's unknown arm) decides recovery from that classification.
- Evidence: `answered without a readable body; the outcome is unknown.`,
          true,`
- Rule: R13
- Your answer: 

## 14. QwenLM/qwen-code#B18209: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/18209
- Repair action: when the model request payload was too large, the program slims the compaction side-query input by capping text parts to PAYLOAD_OVERFLOW_SIDE_QUERY_TEXT_CAP (and, after B, stripping unsigned thoughts) so the compression request fits
- Decision path: getColdInput in the compression function tests opts.requestPayloadTooLarge and passes the matching options object to slimCompactionInput, which applies maxTextChars/stripUnsignedThoughts; the flag itself is set upstream by the 413 handling, which is not shown.
- Why: No shown code turns the 413 failure into the requestPayloadTooLarge flag; only the flag is read here.
- Evidence: `opts.requestPayloadTooLarge`
- Rule: R13 (needs shown classifying code)
- Your answer: 

## 15. QwenLM/qwen-code#B19407: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/19407
- Repair action: when a session load/resume/attach fails with a terminal error (409 session_archived or, new in B, workspace_changed, or terminal statuses), the program treats it as terminal and parks the session with a visible error instead of retrying
- Decision path: isTerminalSessionHttpError calls the predicate helpers isSessionArchivedHttpError / isWorkspaceChangedHttpError (via conflictCode) and the terminal-status set, returning a boolean consumed by the load/reconnect code (not shown).
- Why: The helpers are boolean predicates on the error; they do not assign an error type or status that other code acts on, so they fit Separate predicate helper rather than an error-classification layer.
- Evidence: `export function isWorkspaceChangedHttpError(error: unknown): boolean {
  return conflictCode(error) === 'workspace_changed';`
- Rule: R13; taxonomy def 3 vs 4
- Your answer: 

## 16. QwenLM/qwen-code#B3178: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/3178
- Repair action: when a PTY read error is an expected exit-race error (EIO, now also EAGAIN), the program ignores it instead of surfacing it as a crash
- Decision path: isExpectedPtyReadExitError (and isExpectedPtyRaceError in cli/index.ts) test the errno code and message and return a boolean that the PTY error handler uses to ignore the error.
- Why: The predicate returns a boolean consumed by the handler that ignores the error; it does not convert the failure into an error type for separate retry code.
- Evidence: `if (code === 'EIO' || code === 'EAGAIN') {
    return true;`
- Rule: R13; taxonomy def 3 vs 4
- Your answer: 

## 17. QwenLM/qwen-code#B6370: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: The shown code only reads the error kind supplied by the server; it does not assign it, and B did not change it.
- Evidence: `const errorKind = getErrorKind(error);`
- Rule: R13
- Your answer: 

## 18. QwenLM/qwen-code#B8087: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/QwenLM/qwen-code/pull/8087
- Repair action: when a final GitHub comment write fails with a definite no-write error (403 or 429 with x-ratelimit-remaining 0), the program retries the write and (new in B) persists it as a pending delivery retried on the next connect
- Decision path: isDefiniteNoWriteGithubError (predicate, B changed it) is passed by publishFinalResponse/retryPendingFinalDeliveries as the shouldRetry argument through createIssueComment to githubApi, whose loop tests `attempt === retries || !shouldRetry(err)`; publishFinalResponse's catch also tests `threadId && isDefiniteNoWriteGithubError(err)` before enqueueing.
- Why: isDefiniteNoWriteGithubError is a boolean predicate passed as shouldRetry; no code converts the failure into an error type or status for separate recovery code.
- Evidence: `function isDefiniteNoWriteGithubError(err: unknown): boolean {`
- Rule: R13; taxonomy def 3 vs 4
- Your answer: 

## 19. aaif-goose/goose#B13043: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/aaif-goose/goose/pull/13043
- Repair action: when a non-cancelled ACP turn ends on an error message (authentication in A, now any error), the program returns a JSON-RPC error from session/prompt instead of EndTurn
- Decision path: forward_agent_stream tracks last_message_was_error and, after the stream when !was_cancelled, loads the saved session and applies turn_failure and find_map(prompt_error_from_message_content); the latter maps MessageContent::Error kinds (Authentication, CreditsExhausted, other) to typed JSON-RPC errors that the client's isAcpTurnError then handles.
- Why: prompt_error_from_message_content maps error message kinds into typed protocol errors (auth_required, credits_exhausted, turn_failed) that separate code returns and the client acts on.
- Evidence: `MessageContent::Error(error) => Some(
            agent_client_protocol::Error::new(-32603, error.message.clone())`
- Rule: taxonomy def 4; R13
- Your answer: 

## 20. aaif-goose/goose#B4506: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/aaif-goose/goose/pull/4506
- Repair action: when the Databricks streaming POST returns a non-success HTTP status, the program (new in B) maps status and body into a typed ProviderError instead of a generic RequestFailed, so retry and context-length handling can act on it
- Decision path: Inside the with_retry closure, `!resp.status().is_success()` decides; map_http_error_to_provider_error converts status/payload into ProviderError variants consumed by with_retry and by the CLI's ContextLengthExceeded check.
- Why: map_http_error_to_provider_error turns the HTTP failure into a ProviderError type that the separate retry layer and the CLI handler act on (body not shown in this diff, inferred from name and use).
- Evidence: `return Err(map_http_error_to_provider_error(status, json_payload));`
- Rule: taxonomy def 4; R13; R5
- Your answer: 

## 21. aaif-goose/goose#B5609: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/5609
- Repair action: when an anyhow error wraps a reqwest::Error, the program converts it into ProviderError::RequestFailed (now with status/timeout/connect details) instead of a generic ExecutionError
- Decision path: The From<anyhow::Error> impl tests `error.downcast_ref::<reqwest::Error>()` and returns RequestFailed; the inner status/timeout/connect checks only enrich the message. Retry code elsewhere acts on the ProviderError variant.
- Why: The conversion impl assigns the ProviderError variant for wrapped reqwest failures, and separate retry code decides recovery from that variant.
- Evidence: `if let Some(reqwest_err) = error.downcast_ref::<reqwest::Error>() {`
- Rule: taxonomy def 4; R13
- Your answer: 

## 22. aaif-goose/goose#B5791: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/aaif-goose/goose/pull/5791
- Repair action: when an HTTP response is non-success (now including 404 handled explicitly), the program maps the status and body into a typed ProviderError (auth, not-found, context length, rate limit, server error)
- Decision path: handle_status_openai_compat tests `!status.is_success()` and calls map_http_error_to_provider_error, which matches the status (and context-length phrases for 400) to ProviderError variants consumed by the retry and compaction code.
- Why: map_http_error_to_provider_error assigns ProviderError types from status and body that separate retry/recovery code acts on.
- Evidence: `StatusCode::NOT_FOUND => {
            ProviderError::RequestFailed(format!("Resource not found (404): {}", extract_message()))`
- Rule: taxonomy def 4; R13
- Your answer: 

## 23. aaif-goose/goose#B6347: suggest **no** (lean; DeepSeek p=0.22)

- B: https://github.com/aaif-goose/goose/pull/6347
- Repair action: when a provider call fails with a retryable error, the program retries with backoff (B adds RequestFailed to the retryable set via a should_retry predicate and retries model fetching through a new retry_operation at the configure call site)
- Decision path: with_retry / retry_operation loop: `if should_retry(&error) && attempts < config.max_retries` then delay and continue; should_retry matches RateLimitExceeded, ServerError and RequestFailed; the configure dialog wraps the model fetch in retry_operation (call site cut; imports and PR title show it).
- Why: No changed code shown assigns error types; should_retry only tests existing ProviderError variants as a predicate.
- Evidence: `pub fn should_retry(error: &ProviderError) -> bool {
    matches!(
        error,`
- Rule: R13
- Your answer: 

## 24. aaif-goose/goose#B7812: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/aaif-goose/goose/pull/7812
- Repair action: when an operation fails with a retryable ProviderError (new in B: an Authentication error, once, after refreshing credentials), the program retries it
- Decision path: with_retry_config (moved into the blanket impl) tests `matches!(error, ProviderError::Authentication(_)) && !auth_retried`, then `should_retry(&error) && attempts < config.max_retries`; the Authentication variant is assigned by map_http_error_to_provider_error in the request closure.
- Why: The shown request closure maps HTTP failures into ProviderError variants (including Authentication), and the retry loop decides from that variant.
- Evidence: `return Err(map_http_error_to_provider_error(status, json_payload));`
- Rule: R13
- Your answer: 

## 25. anomalyco/opencode#B17763: suggest **yes** (lean; DeepSeek p=0.35)

- B: https://github.com/anomalyco/opencode/pull/17763
- Repair action: when an API error message matches a context-overflow pattern (now also vLLM wordings), the program classifies it as context_overflow so the overflow recovery handles it
- Decision path: parseAPICallError tests `isOverflow(m) || statusCode === 413 || body?.error?.code === ...`; isOverflow tests OVERFLOW_PATTERNS, to which B added entries; the recovery that acts on the context_overflow type is elsewhere (not shown).
- Why: This code turns a failure into the context_overflow error type that other code then recovers from.
- Evidence: `type: "context_overflow",`
- Rule: R13; taxonomy definition 4
- Your answer: 

## 26. anomalyco/opencode#B67895: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/anomalyco/opencode/pull/67895
- Repair action: when an MCP connection attempt fails with an authentication/authorization error (now also an SDK client HTTP authentication error after unwrapping negotiation failures), the program reports it as NeedsAuthError so the server is treated as needing a new login
- Decision path: At the end of connect, the squashed error is unwrapped by negotiated() and tested with instanceof/code checks; the result is returned as NeedsAuthError or ConnectError (with `answered: !repeats(cause)`) that callers act on.
- Why: The connect tail converts the raw failure into a typed NeedsAuthError/ConnectError that other code acts on (login prompt vs reconnect).
- Evidence: `return yield* new NeedsAuthError({ server, message: cause.message })`
- Rule: taxonomy def 4; R13
- Your answer: 

## 27. google-gemini/gemini-cli#B17813: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/google-gemini/gemini-cli/pull/17813
- Repair action: when a tool execution is denied by policy, the program returns an error response with the rule's custom deny message (and, new in B, the Plan Mode message in Plan Mode) in both schedulers
- Decision path: Each scheduler tests `decision === PolicyDecision.DENY` and calls the shared getPolicyDenialError, which checks the approval mode and rule?.denyMessage to build the message and error type.
- Why: The repair is the deny-message text; getPolicyDenialError does not turn a failure into a retryable error type for separate recovery code.
- Evidence: `const denyMessage = rule?.denyMessage ? ` ${rule.denyMessage}` : '';`
- Rule: R13; S3
- Your answer: 

## 28. google-gemini/gemini-cli#B28790: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/google-gemini/gemini-cli/pull/28790
- Repair action: when a request fails with a terminal quota error, the program invokes the fallback handler to switch models; new in B, capacity-exhaustion errors are first converted into retryable errors and silently retried (up to 3 times interactively)
- Decision path: retryWithBackoff calls classifyGoogleError (typed TerminalQuotaError/RetryableQuotaError), then tests isCapacityExceeded (reason/message), onPersistent429 presence and capacityAttempts < MAX_SILENT_CAPACITY_ATTEMPTS, reassigning classifiedError to RetryableQuotaError or calling onPersistent429.
- Why: The decision acts on the error type assigned by classifyGoogleError, a separate classification module, and B's code re-types capacity errors as RetryableQuotaError for the retry branch.
- Evidence: `let classifiedError = classifyGoogleError(error);`
- Rule: taxonomy def 4; R13
- Your answer: 

## 29. google-gemini/gemini-cli#B29451: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: CompressionStatus is an outcome status of compression, not a failure classified into a retryable error type.
- Evidence: `CompressionStatus.COMPRESSION_FAILED_INFLATED_TOKEN_COUNT`
- Rule: R13
- Your answer: 

## 30. google-gemini/gemini-cli#B7634: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/7634
- Repair action: when a request hits persistent 429/quota errors, the program falls back to the Flash model (retry or stop according to the handler's intent) instead of auto-running Flash on the current prompt
- Decision path: retryWithBackoff calls onPersistent429Callback (guard `if (!currentAttemptModel) return null`), which calls the new centralized handleFallback (body not shown); it invokes the UI fallbackHandler (checks isInFallbackMode, OAuth authType, isProQuotaExceededError/isGenericQuotaExceededError) and applies the returned intent ('retry' / 'stop' / 'auth').
- Why: The shown code only tests error predicates inline (isProQuotaExceededError, '429' in the message); no shown layer assigns an error type that the recovery then acts on.
- Evidence: `if (error && isProQuotaExceededError(error)) {`
- Rule: R13; taxonomy def 4
- Your answer: 

## 31. openai/codex#B16041: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: on_mcp_server_status_updated is a one-to-one protocol state translation, not classification of a failure into a retryable type.
- Evidence: `McpServerStartupState::Failed => McpStartupStatus::Failed {`
- Rule: taxonomy def 4; R13
- Your answer: 

## 32. openai/codex#B45811: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/openai/codex/pull/45811
- Repair action: when keyboard enhancement is disabled by the env override or by WSL with a VS Code (new in B: or inconclusive) terminal detection, the program skips enabling keyboard enhancement
- Decision path: enable_keyboard_enhancement returns early on keyboard_enhancement_disabled(), which reads the env var, running_in_wsl and detect_vscode_terminal; keyboard_enhancement_disabled_for checks parse_bool_env and `is_wsl && matches!(VsCode | Unknown)`; read_windows_vscode_detection_with_timeout maps spawn failure, timeout and non-1 exit codes to Unknown.
- Why: The probe function turns probe failures (failed launch, timeout, unexpected exit code) into the Unknown status, and separate code disables the enhancement on that status.
- Evidence: `return if output.status.code() == Some(1) {
            VscodeDetection::Other
        } else {
            VscodeDetection::Unknown`
- Rule: R13; taxonomy def 4
- Your answer: 

## 33. openai/codex#B61581: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/openai/codex/pull/61581
- Repair action: when a turn is interrupted (and, after B, when a turn ends because of an automatic rollout stop such as SessionBudgetExceeded), the program records a model-visible interrupted-turn marker in history and flushes it
- Decision path: handle_task_abort guards with `if reason == TurnAbortReason::Interrupted` before calling record_interrupted_turn_history; on_task_finished computes stop_cause with `.filter(is_automatic_rollout_stop)` and calls it only `if let Some(cause)`; inside, interrupted_turn_history_marker returns None when the config-derived marker is Disabled.
- Why: is_automatic_rollout_stop is a small predicate on an existing error variant; the code that assigns SessionBudgetExceeded (rollout_budget.rs) is not shown, so no shown classification layer decides the recovery.
- Evidence: `fn is_automatic_rollout_stop(cause: &CodexErrorInfo) -> bool {
    matches!(cause, CodexErrorInfo::SessionBudgetExceeded)`
- Rule: R13
- Your answer: 

## 34. google-gemini/gemini-cli#B14899: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/14899
- Repair action: when a Google API error carries a 'Please retry in X' hint (now also when it has code and message but no structured details), the program classifies it as a RetryableQuotaError with that delay
- Decision path: classifyGoogleError calls parseGoogleApiError (B relaxed it to accept missing details) and, when the error is not a 429 with details, matches the message for a retry delay and returns RetryableQuotaError, which retryWithBackoff then acts on.
- Why: classifyGoogleError converts the failure into a RetryableQuotaError type that retryWithBackoff, a separate function, uses to retry.
- Evidence: `return new RetryableQuotaError(
          errorMessage,`
- Rule: taxonomy def 4; R13
- Your answer: 

## 35. google-gemini/gemini-cli#B28689: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/28689
- Repair action: when a caught error is a quota/rate-limit error (now also a nested gaxios streaming error whose cause holds the API error), the program classifies it as TerminalQuotaError or RetryableQuotaError so retry/fallback logic can act.
- Decision path: classifyGoogleError (with parseGoogleApiError and B's new fromCauseError feeding the parsed status/details) assigns the error type; the retry/fallback code elsewhere acts on it. B also adds an early return for already-classified errors.
- Why: classifyGoogleError turns failures into TerminalQuotaError/RetryableQuotaError that the retry code acts on.
- Evidence: `return new RetryableQuotaError(errorMessage, cause, retryDelaySeconds);`
- Rule: R13
- Your answer: 
