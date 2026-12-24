# Errors, HTTP, network properties (34 items)

Question: does **Errors, HTTP, network properties** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B12871: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/Kilo-Org/kilocode/pull/12871
- Repair action: when the CLI source inputs (workspace package dependency closure, lockfile, patches, scripts, selected env) no longer match the stored version metadata, the program treats the bundled CLI binary as stale and rebuilds it
- Decision path: main computes ready (file exists with resources), forceRebuild and --compiled flags from process.argv, and stale via the predicate isStale (hash vs stored input/target/kind; missing version file or failed hash handled in catch/if); `if (ready && !rebuild) return`, then main removes the binary and calls ensureBuiltBinary.
- Why: The catch blocks only turn a missing or unreadable version file into 'stale' and a failed git hash into null; no error class, code or message is inspected, so this is a file/lookup outcome rather than error properties.
- Evidence: `} catch {
    return true // no version file — treat as stale
  }`
- Rule: prompt basis boundary (lookup outcome), R6
- Your answer: 

## 2. OpenHands/OpenHands#B18817: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/18817
- Repair action: when building a repository, branch or pull-request link (now for every provider, and for SSH-remote browse links), the program encodes each repository path segment once via encodePathSegment (decode then encode, raw-encode fallback on a malformed escape)
- Decision path: construct* functions call encodeRepositoryPath/encodePathSegment unconditionally on every provider branch; browseUrlFor (changed by B) reuses http(s) remotes as-is and only re-encodes the parsed repository for other schemes; inside encodePathSegment a try/catch on decodeURIComponent selects the fallback.
- Why: The catch only reacts to decodeURIComponent failing on a malformed escape, which is a parse outcome; no error class, code, message or HTTP property is inspected.
- Evidence: `} catch {
    return encodeURIComponent(segment);
  }`
- Rule: prompt Parse or lookup outcome definition
- Your answer: 

## 3. OpenHands/OpenHands#B19186: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: Whether a failed resume is retried depends on the error being transient (retryTransientRequest on the caught error), and onError fires on failure.
- Evidence: `retryTransientRequest(failureCount, error)`
- Rule: prompt basis rule (error callback)
- Your answer: 

## 4. QwenLM/qwen-code#B1060: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/1060
- Repair action: when the bundled ripgrep binary is not available (or the built-in is disabled), the program falls back to the system rg command
- Decision path: performRipgrepSearch passes config.getUseBuiltinRipgrep() to getRipgrepCommand, which tests `if (useBuiltin)` and `if (rgPath && (await fileExists(rgPath)))` (getBuiltinRipgrep returns null on unsupported platform/arch) and otherwise calls getSystemRipgrep(); the caller then throws if the result is null.
- Why: The fallback is chosen by the flag and whether the bundled file exists; the spawn-error and catch handling only decide the result after the fallback, not whether it runs.
- Evidence: `if (useBuiltin) {
      // Try bundled ripgrep first`
- Rule: Step 1 (only checks that decide the action)
- Your answer: 

## 5. QwenLM/qwen-code#B12972: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/12972
- Repair action: when a protocol integer (attestation protocolVersion/epoch, and after B the worker ready record, provision seed and request protocolVersion) is not an exact integer of the required value, the program rejects the response or record with a protocol error
- Decision path: requiredPositiveLong: `Long value = BrokerValues.exactLong(response.get(field)); if (value == null || value <= 0) throw protocol(...)`; requireProtocol: `if (!Long.valueOf(2L).equals(BrokerValues.exactLong(...))) throw`; exactLong returns null unless exactInteger accepts the parsed type (Integer/Long/BigInteger/integral BigDecimal) and the value fits in a long.
- Why: The ArithmeticException catch in exactLong only converts an out-of-range value to null; what decides is the parsed value's type and magnitude, not a caught or returned error.
- Evidence: `} catch (ArithmeticException exception) {
            // A value beyond a long is not an exact long.
            return null;`
- Rule: Step 1 (helpers that compute a value)
- Your answer: 

## 6. QwenLM/qwen-code#B13678: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/13678
- Repair action: when any call in a hosted tool batch has invalid arguments, the program refuses the whole batch with persisted, model-correctable function errors (B extracted refuseBatch and added a malformed-Unicode shell-input refusal before admission)
- Decision path: In the batch method: `if (unicodeErrors.some((error) => error !== undefined)) return this.refuseBatch(...)` (hostedShellInputError per call) and `if (requests.some((request) => request.validationError)) return this.refuseBatch(...)`, where validationError is assigned per call in prepareRequests; refuseBatch itself only has an inline-size guard that throws.
- Why: The refusal is driven by argument validation results on the tool call input, not by caught errors, HTTP status or network properties.
- Evidence: `const unicodeErrors = calls.map((call) =>
      hostedShellInputError(call.name, call.args),`
- Rule: taxonomy basis 1
- Your answer: 

## 7. QwenLM/qwen-code#B14043: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/14043
- Repair action: When an outgoing Markdown reply exceeds the channel's chunk budget, the program splits it into chunks that keep Markdown structure (code fences closed and reopened), retrying with larger or literal budgets when a split overflows.
- Decision path: splitMarkdown (shared module, B) returns [text] when it fits and has no fences, otherwise splits; attempt() catches candidateOverflow/RangeError and falls back to expanded and literal plans. WeCom's splitMarkdownChunks computes the byte limits and calls it for every non-empty text.
- Why: Which split plan is used is decided in a catch block: an overflow or RangeError from a split attempt makes the program fall back to the next budget.
- Evidence: `} catch (error) {
      if (error !== candidateOverflow && !(depth === 0 && error instanceof RangeError)) throw error;
      return undefined;`
- Rule: prompt basis (catch block = Errors)
- Your answer: 

## 8. QwenLM/qwen-code#B14245: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/14245
- Repair action: When the base URL's host is a DashScope-compatible endpoint (at G+ any *.maas.aliyuncs.com host, not only token-plan.), the program selects the DashScope provider so requests get cache control and DashScope headers.
- Decision path: The static predicate isDashScopeProvider checks authType, missing baseUrl, the parsed hostname against regional hosts, maas, internal, alicloudapi suffixes and a proxy URL match; the provider factory (not shown) uses it to choose the DashScope provider implementation.
- Why: The hostname comes from the configured provider baseUrl, so the source (configuration / provider endpoint) wins over the URL form.
- Evidence: `const { authType, baseUrl } = contentGeneratorConfig;`
- Rule: R15; boundary patterns
- Your answer: 

## 9. QwenLM/qwen-code#B14509: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/14509
- Repair action: When a configured credential key (active or, at G+ in recovery, previous) is missing, not base64 or not 32 bytes, the program rejects it with an error naming the (JSON-escaped) key ID instead of continuing.
- Decision path: decodeKey checks blank and catches the Base64 IllegalArgumentException; the private constructor checks byte length; fromBase64 runs decodeKey for the active key and each previous key, and B's WorkspaceRecoveryCommand now passes the previous-key map.
- Why: The catch around the Base64 decoder only reacts to the decode (parse) failing, so the information is a parse outcome; no error class, code or message is otherwise tested. [re-checked under R24]
- Evidence: `} catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException("encodedKey for key "`
- Rule: R24
- Your answer: 

## 10. QwenLM/qwen-code#B15008: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/15008
- Repair action: when a spawned vendored binary entry (ripgrep, after B also qwen-landlock-run) in the packed CLI tarball is missing or lacks all three exec bits, the release gate throws and exits 1 instead of letting the publish proceed
- Decision path: checkReleaseTarballExecBits tests each expected entry inline (`mode === undefined` or `(mode & 0o111) !== 0o111`); the expected set comes from expectedSpawnedEntries, which walks SPAWNED_VENDORED_BINARIES platform directories and applies each spec's skip predicate; main catches the throw and sets exit 1.
- Why: The deciding information is tar entry modes and presence; the catch in main only reports the gate's own thrown failure after the decision.
- Evidence: `} else if ((mode & 0o111) !== 0o111) {`
- Rule: prompt Step 1 (code after the decision excluded)
- Your answer: 

## 11. QwenLM/qwen-code#B15089: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/15089
- Repair action: When a hosted glob call fails (and, after B, when a todo_write call succeeds or fails), the program rewrites absolute runtime paths in the model-facing text to workspace-relative form.
- Decision path: Inline in the executor: the catch block (error path) with entry.toolName === GlobTool.Name / TodoWriteTool.Name picks the rewrite; inside relativizeRootedText the root-is-filesystem-root guard and token-boundary regexes decide which path tokens are stripped.
- Why: A's rewrite of glob text sits in the catch block, so it runs because the tool call failed; B adds the same for thrown todo_write errors (B also rewrites successful todo_write results).
- Evidence: `entry.toolName === GlobTool.Name && tools.directory !== undefined ? relativizeGlobText(message, tools.directory)`
- Rule: prompt basis rule (catch block = Errors); S3
- Your answer: 

## 12. QwenLM/qwen-code#B17031: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/17031
- Repair action: when an assistant turn in history contains thinking blocks with a missing or empty signature (after B also on native Anthropic), the program drops those blocks from completed turns and throws locally for an active tool-use loop
- Decision path: The generator computes dropUnsignedAssistantThinking = (!isDeepSeek && isNativeAnthropic) || demoteForeignThoughtToText and passes it as an option; the converter runs dropUnsignedThinkingFromAssistantMessages only if the option is set; inside, role, isUnsignedThinking and the activeToolUseTurns scan decide drop vs throw.
- Why: The base-URL test identifies native vs proxy provider (provider identity), and the thrown error is the action, not a trigger.
- Evidence: `const isNativeAnthropic = isAnthropicNativeBaseUrl(
      this.contentGeneratorConfig,
    );`
- Rule: prompt basis boundary (provider identity)
- Your answer: 

## 13. QwenLM/qwen-code#B17803: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/17803
- Repair action: when an MCP tool result contains inline media, the program bounds images and clamps inline media (now also for tool-reported error results)
- Decision path: At G+ buildMcpToolResult always calls boundImages and clampInlineMedia for both error and success results; isError only selects which parts are fed in (merged error content), so the action has no runtime condition shown at this site.
- Why: isError no longer decides whether media is bounded; it only chooses which parts are passed, and both paths run the clamp.
- Evidence: `const parts =
      isError && functionResponse
        ? [`
- Rule: S6, prompt Step 1 (exclude value-selection)
- Your answer: 

## 14. QwenLM/qwen-code#B18641: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/18641
- Repair action: when no live Harness evidence is available, the recovery view answers ready from durable state (exact native terminal on a live journal head, no cached attachment, no unsettled work); B drops the `!active` guard because active Turns now return earlier from durable state
- Decision path: inspect() tests evidence == null (evidence() returns null when the Harness read throws or names another prompt), turn != null, head != null, "ACTIVE".equals(head.journalState()), cachedRecoveryAttachment(...) == null, hasNativeTerminal(...) and !hasUnsettledWork(...); B added an earlier `if (active)` branch that returns durable views for every active Turn.
- Why: The fallback runs because the Harness read failed and evidence() returns null from a catch-all RuntimeException; no error class, code or message is distinguished, so this is a lookup outcome, not error properties. [re-checked under R24]
- Evidence: `} catch (RuntimeException unavailable) { return null; } ... if (evidence == null && turn != null && head != null`
- Rule: R24
- Your answer: 

## 15. QwenLM/qwen-code#B19512: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: Tool results that are error responses are excluded from clearing, a check on the returned error status of the result.
- Evidence: `COMPACTABLE_TOOLS.has(toolName) &&
          !isErrorResponse(part)`
- Rule: prompt basis rule (returned errors)
- Your answer: 

## 16. QwenLM/qwen-code#B2073: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/2073
- Repair action: when an existing file is overwritten, the program preserves its original BOM (and now its non-UTF-8 encoding) on write-back
- Decision path: writeTextFile tests options.bom and `encoding && !isUtf8CompatibleEncoding(encoding) && iconvEncodingExists(encoding)`; the write/edit tools compute bom/encoding from the existing file (readTextFileWithInfo) only when the file is not new, and pass them as options.
- Why: The ENOENT catch only detects whether the file exists; the deciding information is file existence and contents.
- Evidence: `if (!isNodeError(err) || err.code !== 'ENOENT') {`
- Rule: prompt basis = information read
- Your answer: 

## 17. QwenLM/qwen-code#B2368: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/2368
- Repair action: when /memory show --project or --global is run, the program reads the configured context memory filenames (after B all of them) instead of a hard-coded QWEN.md, showing those that exist and are non-empty
- Decision path: No real runtime condition: each subcommand calls findAllExistingMemoryFiles, which loops over getAllGeminiMdFilenames(), skips files whose read throws, and keeps non-empty contents.
- Why: The repair has no real runtime condition (S6); the catch only skips configured files that do not exist, which is a degenerate missing-file case rather than an error-based trigger.
- Evidence: `} catch {
      // File doesn't exist, try next
    }`
- Rule: S6; R6
- Your answer: 

## 18. QwenLM/qwen-code#B4909: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: Errors only surface when extraction fails or a collision is found; no error or HTTP property decides whether flattening runs.
- Evidence: `if (fs.existsSync(destinationPath)) {
      throw new Error(`
- Rule: R6
- Your answer: 

## 19. QwenLM/qwen-code#B5914: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/5914
- Repair action: when a source slug fails the slug regex, the program reports the placeholder file label sources/<invalid>/... instead of interpolating the raw slug into the reported path
- Decision path: B's getSourceValidationFile / getSourcePermissionsValidationFile call assertValidSourceSlug in a try and return the placeholder in the catch; validateSource and validateSourcePermissions use the returned label.
- Why: The catch around assertValidSourceSlug does not test the error's class, code or message; the information is the failed validation itself, not an error property. [re-checked under R24]
- Evidence: `} catch { return 'sources/<invalid>/config.json'; }`
- Rule: R24
- Your answer: 

## 20. QwenLM/qwen-code#B8488: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/8488
- Repair action: when a DashScope request forces tool_choice=required while thinking is enabled, the program drops tool_choice (DashScope rejects that pair); B gates the reasoning_effort clause to qwen-family wire models
- Decision path: In the pipeline: isDashScope (isDashScopeProvider from the configured base URL) && typed['tool_choice'] === 'required' && (thinkingMandatory || typed['enable_thinking'] === true || (isQwenFamilyWireModel(model) && reasoningEffort is a string other than 'none')).
- Why: Nothing reads a caught error, status code or response; the DashScope test identifies the provider from the configured base URL (provider identity), and the rest are request fields and the model name.
- Evidence: `isDashScope && typed['tool_choice'] === 'required' && (thinkingMandatory || typed['enable_thinking'] === true ||`
- Rule: prompt boundary (provider -> model/provider identity)
- Your answer: 

## 21. aaif-goose/goose#B11109: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/11109
- Repair action: when a provider response body is read after the total request deadline was lifted, the program bounds the read (error bodies by the response deadline; B adds a 16 MiB byte limit and applies the bounded read to non-streaming JSON success bodies too)
- Decision path: read_response_body_with_limit matches the ResponseDeadline extension (Some -> timeout_at, None -> plain read) and rejects when a chunk exceeds the remaining limit; handle_status calls it only when `!status.is_success()`, and provider non-streaming branches (`if self.supports_streaming { ... } else { read_json_response(...) }`) call read_json_response.
- Why: The error-body bounded read (A's path) is chosen by the HTTP status not being success.
- Evidence: `let status = response.status();
    if !status.is_success() {`
- Rule: basis guidance (HTTP status)
- Your answer: 

## 22. aaif-goose/goose#B2011: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/aaif-goose/goose/pull/2011
- Repair action: When a successful tool response has several or non-text content parts, the program combines their text (now including resource text) into one functionResponse part, with a default text if empty.
- Decision path: Inline in format_messages: the ToolResponse arm with Ok(contents), then the Content variant match (Text, now Resource) and the non-empty tool_content check.
- Why: The Ok/Err match only routes failed tool results to a separate error-text path; the repair is decided by content part kinds, not by error properties.
- Evidence: `Content::Resource(r) => Some(r.get_text()),`
- Rule: Step 1 decision path; R14; R6
- Your answer: 

## 23. aaif-goose/goose#B6210: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: The only error check is a catch around URL parsing that just clears the pending link; no error or HTTP property selects when deferral happens.
- Evidence: `} catch (error) {
      log.error('Error processing pending deep link:', error);
      pendingDeepLink = null;`
- Rule: R6
- Your answer: 

## 24. aaif-goose/goose#B6464: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/aaif-goose/goose/pull/6464
- Repair action: when a CLI session is resumed, the program reloads the extension configs saved in the session (falling back to enabled extensions) so recipe extensions return (B unifies this with new-session resolution and CLI-flag extensions in one load path)
- Decision path: build_session: `if session_config.resume` -> get_session(...).ok().and_then(EnabledExtensionsState::from_extension_data) -> saved extensions, else `unwrap_or_else(get_enabled_extensions)`; new sessions use resolve_extensions_for_new_session(recipe extensions); load_extensions is then called unconditionally.
- Why: A failed get_session is turned into None with .ok() and handled the same as missing data; no error class or message is examined.
- Evidence: `.get_session(&session_id, false)
            .await
            .ok()`
- Rule: basis boundary (lookup outcome)
- Your answer: 

## 25. anomalyco/opencode#B12838: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/anomalyco/opencode/pull/12838
- Repair action: When the agent has a configured variant, the program applies it to the user message only if the selected model offers that variant, otherwise omits it.
- Decision path: Inline in createUserMessage: caller-supplied input.variant absent, agent.variant configured, then a lookup of agent.variant in the resolved model's variants map (model lookup failures become undefined).
- Why: The .catch(() => undefined) only turns a failed model lookup into a missing result; the deciding information is the lookup outcome in the variants map, not an error property.
- Evidence: `agent.variant && full?.variants?.[agent.variant] ? agent.variant : undefined`
- Rule: R9; Step 1 defensive exclusion
- Your answer: 

## 26. anomalyco/opencode#B26276: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/26276
- Repair action: when a completed tool result has a media attachment that the provider cannot accept in tool results (Bedrock now per MIME type), the program moves it into a synthetic user message
- Decision path: In toModelMessagesEffect the local predicate supportsMediaInToolResult (SDK package, model id, MIME prefix) decides per attachment; path guards are assistant role, tool part with status completed, not compacted / stripMedia, and an unchanged skip of errored assistant messages.
- Why: The errored-message skip is unchanged general message handling and does not decide which attachments get extracted.
- Evidence: `if (msg.info.error && !(AbortedError.isInstance(msg.info.error) && ...)) { continue }`
- Rule: R6
- Your answer: 

## 27. anomalyco/opencode#B65091: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/anomalyco/opencode/pull/65091
- Repair action: when a page asks for a new tab or window with no user gesture behind it, the program blocks it as a pop-up (deny and show a notice); B lets the person's own middle/modified click on a link count as that gesture
- Decision path: setWindowOpenHandler calls windowOpening (window-open.ts, via gh pr diff) which returns ask/refuse/block/open using popupActivated(report) or linkPressed (owner, press freshness against ACTIVATION_LIFESPAN_MS, link-report URL, disposition, hovered URL); the handler acts on `if (opening.type === "block")`. The `press` it uses is recorded by B in createBrowserPage's input handlers (left/middle button, Enter, not during agent runs).
- Why: The block decision rests on gesture reports, press state, timing and disposition; URL equality checks only match the request to the reported link, not a network or HTTP property.
- Evidence: `if (request.link?.url !== request.url) return false`
- Rule: taxonomy basis 1 vs 7/12
- Your answer: 

## 28. cline/cline#B14395: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/cline/cline/pull/14395
- Repair action: when the turn is in an API-error phase where Retry is offered, the program submits the preserved composer draft as a messageResponse and consumes it only after it is sent (instead of losing it).
- Decision path: recoverySeq is computed inline in useMessageHandlers from turnState.phase === 'error' and buttonsForPhase(...).primaryAction === 'retry'; handleSendMessage takes the recoveryDraft path, and sendErrorRecoveryResponse also requires claimErrorRecovery() (dedupe of a second recovery action).
- Why: The condition reads the turn-state phase field (runtime status) and the button set, not a caught error, code or HTTP status.
- Evidence: `turnState?.phase === "error" &&`
- Rule: R14, R16
- Your answer: 

## 29. google-gemini/gemini-cli#B28472: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/google-gemini/gemini-cli/pull/28472
- Repair action: When cached credentials are ADC-type credentials (formerly external_account_authorized_user or service_account, now any type other than authorized_user), the program builds a GoogleAuth client from them instead of the OAuth2 flow.
- Decision path: In initOauthClient, the loop over loaded credentials calls the isAdcCredentials predicate (type field != 'authorized_user'); the ADC client is returned only if getAccessToken yields a token, failures fall through.
- Why: The try/catch around getAccessToken only decides whether the already-built ADC client is returned (an outcome of the action), not which credentials get the ADC handling.
- Evidence: `} catch (error) { debugLogger.debug('ADC credentials verification failed:',`
- Rule: Step 1 (code after the decision excluded)
- Your answer: 

## 30. OpenHands/OpenHands#B17985: suggest **yes** (sure; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/17985
- Repair action: when an API call fails, the program extracts the server's human-readable reason from the error body (message, detail, structured detail.message, exception, error) instead of raw transport text; B adds structured detail.message and uses it in the home launcher
- Decision path: getApiErrorMessage reads the failed call's body and tests, in order, a string message, detail as string / validation array / object with string message, exception when detail is missing or the generic "Internal Server Error", then bodyError; then isSdkHttpError(error) and error instanceof Error.
- Why: Every check reads the returned error: fields of the HTTP error response body, the generic 5xx detail text, and the error class (HttpError / Error).
- Evidence: `(!detailMessage || detailMessage === AGENT_SERVER_GENERIC_DETAIL) ... if (isSdkHttpError(error)) return fallback;`
- Rule: prompt basis (check runs on an error result), taxonomy 1
- Your answer: 

## 31. OpenHands/OpenHands#B18537: suggest **no** (sure; DeepSeek p=0.45)

- B: https://github.com/OpenHands/OpenHands/pull/18537
- Repair action: when a conversation tab is requested (now also via the in-app navigateToTab), the program broadcasts a panel-reveal request that, at phone width and off the panel page, opens /conversations/:id/panel
- Decision path: navigateToTab (both the canvas-ui and the hook version) calls requestPanelReveal unconditionally, which notifies listeners; useConversationPanelRoute (not shown, described in both PR texts) subscribes only at phone width and navigates only when off the panel page.
- Why: The checks use viewport width and the current browser route; no error, HTTP status, header or request URL is examined.
- Evidence: ``useConversationPanelRoute` answers it only at phone width and only off the panel page`
- Rule: prompt basis definitions
- Your answer: 

## 32. QwenLM/qwen-code#B10007: suggest **yes** (sure; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/10007
- Repair action: when an untracked file (or workspace artifact) is opened, the program refuses to follow a symlink, using O_NOFOLLOW or, where it is missing, an lstat/open/fstat identity check, and for diff reads falls back to a plain open only when identity is unverifiable (inode 0)
- Decision path: openNoFollow tests `typeof noFollowFlag === 'number'`, else refuses symlinks and runs assertSameIdentity (hasVerifiableInode, dev/ino), which throws ELOOP or EUNVERIFIABLE; openUntrackedForDiffRead catches and falls back to open(absPath) only if isUnverifiableIdentityError(error); callers gate on lstat(...).isFile() first.
- Why: The fallback decision runs in a catch block and tests the caught error's code.
- Evidence: `(error as NodeJS.ErrnoException).code === UNVERIFIABLE_IDENTITY_CODE`
- Rule: prompt basis rule (catch block, error code)
- Your answer: 

## 33. QwenLM/qwen-code#B4893: suggest **no** (sure; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/4893
- Repair action: when the idle-time trigger fires (or the caller forces it, as /compress-fast now does), the program clears old compactable tool results and media parts from history while keeping the most recent N
- Decision path: In microcompactHistory: `opts?.force ? {gapMs:0} : evaluateTimeBasedTrigger(lastApiCompletionTimestamp, settings)` then `if (!trigger) return`; compressFast passes `{force:true}`. evaluateTimeBasedTrigger (separate helper, body not shown) decides the idle-gap case.
- Why: No error, HTTP or network information is read on the decision path; it uses a force option and an idle-gap timestamp/threshold.
- Evidence: `const trigger = opts?.force
    ? { gapMs: 0 }`
- Rule: prompt basis rules
- Your answer: 

## 34. anomalyco/opencode#B21964: suggest **no** (sure; DeepSeek p=0.38)

- B: https://github.com/anomalyco/opencode/pull/21964
- Repair action: when LSP reports error diagnostics after a write/edit/patch, the program limits them to 20 per file (and 5 other files in write) with an '... and N more' suffix
- Decision path: LSP.Diagnostic.report filters `severity === 1`, returns '' when none, slices to MAX_PER_FILE and adds the suffix when `more > 0`; write's loop skips other files once `projectDiagnosticsCount >= MAX_PROJECT_DIAGNOSTICS_FILES`; callers append only `if (block)`.
- Why: The checks read LSP diagnostic severity and counts, not caught errors, HTTP or network properties.
- Evidence: `const errors = issues.filter((item) => item.severity === 1)`
- Rule: prompt basis rules
- Your answer: 
