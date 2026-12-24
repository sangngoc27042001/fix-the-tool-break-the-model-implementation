# Counts, sizes, durations, attempts (23 items)

Question: does **Counts, sizes, durations, attempts** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B13340: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: The baseline decision only tests for zero prompt-side usage or a non-positive report, a degenerate-case check, not a comparison with a limit.
- Evidence: `if (t.input + t.cache.read + t.cache.write === 0) return undefined`
- Rule: S3, R6
- Your answer: 

## 2. OpenHands/OpenHands#B19186: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: The retry decision passes the failure count to retryTransientRequest, which by its use bounds the number of retry attempts (body not shown).
- Evidence: `retry: (failureCount, error) =>`
- Rule: R5
- Your answer: 

## 3. QwenLM/qwen-code#B11596: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/11596
- Repair action: when the Responses endpoint rejects a replayed reasoning item id (and, after B, rejects encrypted reasoning content), the program retries the request once with those reasoning items downgraded
- Decision path: connect() classifies a non-2xx response onto the error (`err.reasoningIdRejection = parseReasoningIdRejection(...)`, `err.encryptedReasoningRejected = isEncryptedReasoningRejection(status, body)` - status 400 and error code invalid_encrypted_content); connectWithReasoningReplayRecovery catches, calls buildReasoningReplayRetry (reads those error fields, returns undefined when nothing would change) and `if (!retryRequest) throw error;` before reconnecting once.
- Why: The body-length cap only skips oversized (degenerate) bodies and the single retry is structural, not an attempt counter compared with a limit.
- Evidence: `if (status !== 400 || responseBody.length > MAX_BODY_CHARS) return false;`
- Rule: R6, K2
- Your answer: 

## 4. QwenLM/qwen-code#B11684: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/11684
- Repair action: when the Responses endpoint rejects a replayed reasoning item id as over its maximum length, the program downgrades/removes the rejected reasoning items and (new in B) removes their following function-call group and the group's outputs before the single retry
- Decision path: The rejection (ReasoningIdRejection, produced by parsing the 400 error elsewhere) reaches downgradeRejectedReasoningItems, which checks the named item is reasoning, the id length vs maxLength, exceedsMax per item, followingCallGroup for the unit, and droppedCallIds/unitDroppedOriginals set lookups to drop outputs and bare episodes.
- Why: The rejection applies only when the reasoning id length exceeds the reported maximum length, a size compared with a limit.
- Evidence: `if (maxLength !== null && named.id.length <= maxLength) return items;`
- Rule: prompt basis (quantity vs limit); lean because repair choice (downgrade vs orphan cleanup) is a judgement
- Your answer: 

## 5. QwenLM/qwen-code#B12972: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/12972
- Repair action: when a protocol integer (attestation protocolVersion/epoch, and after B the worker ready record, provision seed and request protocolVersion) is not an exact integer of the required value, the program rejects the response or record with a protocol error
- Decision path: requiredPositiveLong: `Long value = BrokerValues.exactLong(response.get(field)); if (value == null || value <= 0) throw protocol(...)`; requireProtocol: `if (!Long.valueOf(2L).equals(BrokerValues.exactLong(...))) throw`; exactLong returns null unless exactInteger accepts the parsed type (Integer/Long/BigInteger/integral BigDecimal) and the value fits in a long.
- Why: The values are protocol versions and epochs checked for exactness, positivity and equality to 2, not counts, sizes or durations compared with a limit.
- Evidence: `if (!Long.valueOf(2L).equals(
                BrokerValues.exactLong(response.get("protocolVersion")))) {`
- Rule: taxonomy basis 9
- Your answer: 

## 6. QwenLM/qwen-code#B13678: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/13678
- Repair action: when any call in a hosted tool batch has invalid arguments, the program refuses the whole batch with persisted, model-correctable function errors (B extracted refuseBatch and added a malformed-Unicode shell-input refusal before admission)
- Decision path: In the batch method: `if (unicodeErrors.some((error) => error !== undefined)) return this.refuseBatch(...)` (hostedShellInputError per call) and `if (requests.some((request) => request.validationError)) return this.refuseBatch(...)`, where validationError is assigned per call in prepareRequests; refuseBatch itself only has an inline-size guard that throws.
- Why: The size checks (messageFitsInline) throw instead of refusing and only guard oversized records; the refusal is chosen by argument shape and type checks.
- Evidence: `if (parts && !this.messageFitsInline('assistant', parts, model))
      throw new Error(`
- Rule: R6, K2
- Your answer: 

## 7. QwenLM/qwen-code#B14702: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/14702
- Repair action: when recovering conversation history, the program slices history from the recovery boundary (now also bounded by an optional count) so completed tool-call turns are excluded and only later unanswered input is retried
- Decision path: getHistoryForRecovery takes the boundary from recoveryHistoryBoundary (helper, body not shown) and, inline, picks the start as Math.max(boundary, anchor - count) when the caller passes count.
- Why: B's changed slice compares the history end minus a count limit with the boundary.
- Evidence: `Math.max(boundary, countAnchor - Math.max(0, count))`
- Rule: S3
- Your answer: 

## 8. QwenLM/qwen-code#B17012: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/17012
- Repair action: when splitting Feishu card markdown into segments with at most one table, the program keeps lines inside code fences out of table detection (B tracks real fence open/close, list-prefixed fences and tildes)
- Decision path: splitByTables tests per line a fence regex (backtick or tilde run of 3+), on close that the marker char matches, the run is at least as long as the opener and has no info text; outside fences it tests the table-line pattern.
- Why: The fence-length comparison is part of the lexical CommonMark fence rule (closing run at least as long as the opening run), not a quantity checked against a limit or threshold.
- Evidence: `fence[1]![0] === codeFence.marker && fence[1]!.length >= codeFence.length && !fence[2]!.trim()`
- Rule: prompt basis (counts vs lexical form)
- Your answer: 

## 9. QwenLM/qwen-code#B17218: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/17218
- Repair action: when a tool-result send records a repeated identical tool call that the loop detector flags, the program hard-stops the turn (LoopDetected, end interaction, return), now also for host-guarded sessions
- Decision path: For SendMessageType.ToolResult, each functionResponse part is fed to loopDetector.recordToolResultByCallId(...); if it returns true the client yields LoopDetected and returns. B removed the `!options?.toolLoopGuardsByHost` gate here and in the stream-loop checkAlwaysOnSafeties guard.
- Why: The detection is a duplicate count of identical tool calls compared against the detector's limit, as the code comment states (detector body not shown).
- Evidence: `// loop (issue #9450). A detection here (the result-aware global
        // duplicate count) halts the turn`
- Rule: R5
- Your answer: 

## 10. QwenLM/qwen-code#B17748: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/17748
- Repair action: when a Card OpenAPI 200 response body cannot be read, the program (in strict mode, new in B) throws a retryable DingtalkCardRequestError so the outcome is ambiguous instead of silently accepted
- Decision path: In request(): response.ok guard, then `this.options.strictResponses && parsed == null` decides the throw; the thrown error carries retryable=true, which createCardSender's catch maps via isRetryableDingtalkCardError to a definitive/ambiguous failure for the adapter's retry arm.
- Why: No count or attempt test is on the parse-failure path; `attempt === 0` belongs to the separate 401 token-refresh branch.
- Evidence: `if (this.options.strictResponses && parsed == null) {`
- Rule: prompt Step 1 (decision path only)
- Your answer: 

## 11. QwenLM/qwen-code#B5183: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/5183
- Repair action: When queued mid-turn user messages are drained after tool execution, the program injects them into the next tool-result request and records them (B resolves @-commands and keeps image parts).
- Decision path: Inline in the tool-completion handler: not quota-switched, turn not cancelled/aborted, drained queue non-empty; per message B adds abort checks and skips messages whose @-command resolution fails, times out (10 s) or is refused with tool displays.
- Why: B added a 10-second deadline on @-command resolution; when it elapses the message is skipped instead of injected.
- Evidence: `setTimeout(() => { atCommandTimeout.abort(new Error(MID_TURN_AT_COMMAND_RESOLVE_TIMEOUT_MESSAGE)); }, MID_TURN_AT_COMMAND_RESOLVE_TIMEOUT_MS);`
- Rule: taxonomy basis 9 (deadlines); R6 (B added)
- Your answer: 

## 12. QwenLM/qwen-code#B6250: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/6250
- Repair action: when a streamed chunk replays an already completed tool call id, the parser ignores it instead of appending to the finished call (B extends this to completed no-argument calls with empty buffers)
- Decision path: addChunk tests isKnownId (id lookup in idToIndexMap) and currentDepth === 0; for a non-empty buffer JSON.parse success decides the drop; B's new branch drops when the buffer is empty, the slot already has a name, the incoming chunk carries a name and !chunk.trim().
- Why: `currentDepth === 0` only says the JSON braces are balanced (completion), and the trims are emptiness checks; no quantity is compared with a limit.
- Evidence: `if (isKnownId && currentDepth === 0) { if (currentBuffer.trim()) {`
- Rule: prompt boundary (emptiness not counts)
- Your answer: 

## 13. QwenLM/qwen-code#B6288: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/6288
- Repair action: when QWEN_CODE_API_TIMEOUT_MS is set and well-formed (and no model provider timeout is set), the program applies it as the request timeout, ignoring malformed values; B now also accepts 0
- Decision path: applyTimeoutEnvOverride tests modelProvider?.generationConfig?.timeout === undefined, raw !== undefined, `/^\d+$/` on the trimmed value and Number.isSafeInteger(parsed); B removed the former `parsed > 0` test.
- Why: At G+ no threshold remains on the timeout value (B dropped `parsed > 0`); isSafeInteger only rejects malformed/oversized input, which K2 treats as degenerate.
- Evidence: `if (!/^\d+$/.test(trimmed)) return; const parsed = Number(trimmed); if (!Number.isSafeInteger(parsed)) return;`
- Rule: K2, R6, prompt boundary
- Your answer: 

## 14. QwenLM/qwen-code#B9801: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/9801
- Repair action: When an existing review comment overlaps a new finding's location, the program classifies it as overlap so the duplicate finding is dropped.
- Decision path: Inline in classifyExistingComments: comment not stale or replied-to, then overlapsNewFinding (same file path and intersecting line ranges, start_line falling back to line).
- Why: Line numbers are compared as positions for range intersection, not as a quantity against a limit or threshold.
- Evidence: `findingRangeStart <= commentRangeEnd && commentRangeStart <= findingRangeEnd`
- Rule: prompt Counts definition
- Your answer: 

## 15. aaif-goose/goose#B6190: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/aaif-goose/goose/pull/6190
- Repair action: when building a tool signature for the code-mode LLM, the program derives a readable type from the JSON schema (enum, oneOf const, anyOf unions, type) instead of `any`; B now expands array item types and object properties
- Decision path: extract_type_from_schema tests the presence of schema fields (enum, oneOf with const, anyOf, type) and, in B's new arms, type == "array" (items) and type == "object" (properties, required); anyOf and type arrays branch on the number of non-null variants (1 vs more).
- Why: The only length tests (non_null.len() == 1 / > 1) choose between a single type and a union, a structural shape decision, not a quantity compared with a limit; B's change keys on schema field values.
- Evidence: `Some(Value::String(s)) if s == "array" => { ... if non_null.len() == 1 {`
- Rule: prompt basis (counts vs shape), R14
- Your answer: 

## 16. google-gemini/gemini-cli#B23903: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/23903
- Repair action: when a session is deleted (manually or by expiry cleanup), the program removes its logs, tool outputs, session directory and now subagent session artifacts
- Decision path: No real condition on the cleanup itself: deleteSessionAndArtifacts calls deleteSessionArtifactsAsync and deleteSubagentSessionDirAndArtifactsAsync whenever a sessionId is read; remaining checks are degenerate/safety guards (empty/'.'/'..' ids, path escape, ENOENT).
- Why: Retention age/count decides which sessions are deleted, upstream of the artifact cleanup; nothing on the cleanup path compares a quantity.
- Evidence: `const sessionsToDelete = await identifySessionsToDelete(`
- Rule: S6; R6
- Your answer: 

## 17. google-gemini/gemini-cli#B26534: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/google-gemini/gemini-cli/pull/26534
- Repair action: when building the context graph from history, the program skips the legacy environment-header turn; B skips it wherever it appears (not only as the first turn) and loosens the text match
- Decision path: processHistory tests msg.role === 'user' && msg.parts.length === 1, then text?.startsWith('<session_context>') && text?.includes('This is the Gemini CLI'); B removed `turnIdx === 0`.
- Why: `msg.parts.length === 1` checks that the message has a single part (message shape), not a quantity against a limit; B removed the only positional test (turnIdx === 0).
- Evidence: `if (msg.role === 'user' && msg.parts.length === 1) { const text = msg.parts[0].text;`
- Rule: R14, prompt basis (counts vs shape)
- Your answer: 

## 18. google-gemini/gemini-cli#B29833: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/29833
- Repair action: when a shell command uses flags or high-risk arguments that appear in untrusted context, the program flags them and asks for confirmation (new in B: unknown flags only match external content, workspace-local paths are exempt, approved flags are remembered)
- Decision path: findUntrustedFlags tests each token against untrustedTokens/externalTokens (built by extractUntrustedContext from tool-output provenance), SAFE/HIGH_RISK flag sets, isHighRiskPatternToken and isWorkspaceLocalPath(token, options) with cwd and isPathWithinWorkspace passed by the caller; remote provenance comes from isRemoteContentCommand using the new REMOTE_CONTENT_COMMAND_ROOTS and COMMAND_WRAPPER_ROOTS sets.
- Why: The only length tests skip empty or one-character tokens (degenerate input); no quantity is compared against a real limit.
- Evidence: `if (token.length <= 1 || BARE_SHELL_VARIABLE_REGEX.test(token)) { continue;`
- Rule: Basis boundary (emptiness check), R6
- Your answer: 

## 19. google-gemini/gemini-cli#B29883: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/29883
- Repair action: when measuring a string's display width, the program replaces Thai/Lao SARA AM characters with an ASCII space before calling stringWidth
- Decision path: getCachedStringWidth applies SARA_AM_REGEX unconditionally on the measured path; only the single-ASCII-char fast path and a cache hit return earlier.
- Why: The length===1 ASCII fast path only skips single printable ASCII chars that cannot hold SARA AM, so it separates no real repair case.
- Evidence: `if (str.length === 1) {
    const code = str.charCodeAt(0);`
- Rule: R6, S6
- Your answer: 

## 20. google-gemini/gemini-cli#B29989: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/29989
- Repair action: when text holds escaped newline sequences (\n, \r\n), the program converts them to real newlines, now sparing double-escaped backslashes, code spans, quoted escape tokens and Windows drive paths.
- Decision path: normalizeEscapedNewlines checks for \n and backticks, finds matching backtick runs (map lookup of the last run per length) to skip code spans, and normalizeNonCodeSegment's replace callback skips preserved tokens and matches for which the predicate isWindowsDrivePathSegment returns true; callers invoke it unconditionally.
- Why: Backslash parity, run lengths and offsets are positional/lexical tests on the text, not quantities compared with a limit.
- Evidence: `const escaped = backslashes % 2 === 1;`
- Rule: basis boundary
- Your answer: 

## 21. QwenLM/qwen-code#B19512: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: The triggers compare elapsed time and total tool-result characters against thresholds.
- Evidence: `if (!Number.isFinite(gapMs) || gapMs < thresholdMs) {
    return null;`
- Rule: prompt basis rule
- Your answer: 

## 22. QwenLM/qwen-code#B7039: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/7039
- Repair action: when a model stream ends invalid (no finish reason, no content, or now no visible progress after a tool result), the program throws InvalidStreamError so the invalid-stream retry re-requests
- Decision path: processStreamResponse tests streamError === null, !hasToolCall and (!hasFinishReason || !hasAnyContent || lacksVisibleToolResultProgress); in the retry loop B added a branch that sends NO_TOOL_RESULT_PROGRESS_MAX_TOKENS to output-token escalation when !hasUserMaxTokensOverride (config max_tokens or env QWEN_CODE_MAX_OUTPUT_TOKENS) and shouldEscalateMaxOutputTokens (token limit comparison); otherwise retry runs while invalidStreamRetryCount < maxInvalidStreamRetries.
- Why: The retry runs only while the invalid-stream retry count is below its limit, and B's escalation branch compares the current output-token limit with the escalated limit.
- Evidence: `invalidStreamRetryCount < maxInvalidStreamRetries ... effectiveInitialMaxOutputTokens < escalatedLimit`
- Rule: prompt basis (counts vs limit)
- Your answer: 

## 23. aaif-goose/goose#B7812: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/7812
- Repair action: when an operation fails with a retryable ProviderError (new in B: an Authentication error, once, after refreshing credentials), the program retries it
- Decision path: with_retry_config (moved into the blanket impl) tests `matches!(error, ProviderError::Authentication(_)) && !auth_retried`, then `should_retry(&error) && attempts < config.max_retries`; the Authentication variant is assigned by map_http_error_to_provider_error in the request closure.
- Why: The retry runs only while the attempt count is below max_retries, and the auth retry is limited to one attempt.
- Evidence: `if should_retry(&error) && attempts < config.max_retries {`
- Rule: prompt basis (attempt number tested)
- Your answer: 
