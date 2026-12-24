# Same function as action (138 items)

Question: does **Same function as action** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10261: suggest **no** (lean; DeepSeek p=0.7)

- B: https://github.com/Kilo-Org/kilocode/pull/10261
- Repair action: when Enter is pressed during IME composition (isComposing or, after B, keyCode 229), the program ignores it instead of sending the message or committing an edit
- Decision path: Each keydown handler tests the shared isEnterKeyCommitNotIme(e) helper (body not shown; PR text says it adds keyCode 229) in its own if, most with an extra !e.shiftKey check.
- Why: The handler only tests isEnterKeyCommitNotIme in its if; its !e.shiftKey term does not remove any IME-composition case from the ignore (Shift+Enter during composition is not sent either way), so the rule B changed sits wholly in the helper. [re-checked under R20]
- Evidence: `if (isEnterKeyCommitNotIme(e) && !e.shiftKey) {
      e.preventDefault()
      handleSend()`
- Rule: R20
- Your answer: 

## 2. Kilo-Org/kilocode#B13340: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: shouldCompact, which applies the reported baseline, tests the passed value itself before using it (B added this test).
- Evidence: `typeof input.reported === "number" && input.reported > 0
        ? input.reported + stats.tail`
- Rule: R7, S3
- Your answer: 

## 3. OpenHands/OpenHands#B10414: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/OpenHands/OpenHands/pull/10414
- Repair action: when the model is a listed Claude 3.7 Sonnet (or other supported) model, the program enables prompt caching and native function calling for it
- Decision path: B moved the model lists into pattern tables in model_features.py (get_features/model_matches, fetched with gh pr diff); init_model_info sets `_function_calling_active = features.supports_function_calling` unless config.native_tool_calling is set, and is_caching_prompt_active returns False unless config.caching_prompt, then get_features(...).supports_prompt_cache.
- Why: init_model_info tests the native_tool_calling setting inline and activates function calling from the feature result in the same body.
- Evidence: `if self.config.native_tool_calling is None:
            self._function_calling_active = features.supports_function_calling`
- Rule: R4
- Your answer: 

## 4. OpenHands/OpenHands#B14677: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/14677
- Repair action: when an agent-settings diff switches agent_kind to a different variant, the program replaces the settings with a fresh base for the new kind instead of deep-merging across variants (B delegated this to the SDK's apply_agent_settings_diff)
- Decision path: At G+ the kind-change check lives inside the SDK function apply_agent_settings_diff (body not shown; docstring: replace on agent_kind change, deep-merge within a variant); _merge_and_validate_settings calls it for agent settings and Settings.update calls it when the diff is a dict.
- Why: Per its name and docstring, apply_agent_settings_diff both checks the kind change and performs the replace/merge, so check and action share a function.
- Evidence: `Agent settings delegate to the SDK's :func:`apply_agent_settings_diff`, which owns the discriminated-union merge (replace on ``agent_kind```
- Rule: R5, R4
- Your answer: 

## 5. OpenHands/OpenHands#B16409: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/OpenHands/OpenHands/pull/16409
- Repair action: when the launcher builds a URL for a locally launched agent-server, the program addresses it as 127.0.0.1 instead of localhost (B routed every such URL through getAgentServerBaseUrl)
- Decision path: No runtime condition decides the IPv4 choice (S6); B added getAgentServerBaseUrl(config) and calls it from getLocalServiceRoutes (inside `if (config.launchAgentServer)`), startAutomationBackend, seedAutomationSecret, main's readiness wait, buildAutomationBackendEnv and buildLocalServiceRouteArgs.
- Why: The IPv4 URL is built in getAgentServerBaseUrl, which has no check; the launchAgentServer guard only decides whether routes exist at all, not the repair.
- Evidence: `function getAgentServerBaseUrl(config) {
  return `http://127.0.0.1:${config.agentServerPort}`;`
- Rule: S6, R6
- Your answer: 

## 6. OpenHands/OpenHands#B16458: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/16458
- Repair action: when a catalog entry's template version does not match TEMPLATE_VERSION_PATTERN, the program fails admission for that entry (B widened the pattern to full semver)
- Decision path: The validation functions test `!TEMPLATE_VERSION_PATTERN.test(candidate.version)` / `bundle.version` and call check.fail inline (usage sites fetched with gh api at B's merge commit; not in the input).
- Why: The admission functions test the pattern and reject the entry in the same if (seen via gh api, not in the input).
- Evidence: `!TEMPLATE_VERSION_PATTERN.test(candidate.version))
  ) {
    check.fail("version", "must be a semantic version");`
- Rule: R4, K1
- Your answer: 

## 7. OpenHands/OpenHands#B18030: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/OpenHands/OpenHands/pull/18030
- Repair action: when an API request fails with a server response (a response body, now also an SDK HttpError), the program shows the server's readable message or a localized fallback instead of the connection wording or raw transport text
- Decision path: displayInstallError (A's site) now calls B's new getApiOrConnectionErrorMessage unconditionally; that function tests `getApiErrorBody(error) || isSdkHttpError(error)` and then calls getApiErrorMessage (which extracts message/detail/validation/error fields and returns the fallback for a bodiless HttpError), otherwise retrieveAxiosErrorMessage || fallback.
- Why: The function that shows the toast (displayInstallError) has no check of its own; the routing check sits in getApiOrConnectionErrorMessage, which returns a message chosen by delegating to getApiErrorMessage rather than performing the repair inline.
- Evidence: `function displayInstallError(error: unknown, fallback: string) {
  displayErrorToast(getApiOrConnectionErrorMessage(error, fallback));`
- Rule: R4, prompt location guidance
- Your answer: 

## 8. OpenHands/OpenHands#B18408: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/OpenHands/OpenHands/pull/18408
- Repair action: when a user message is a client-tool result payload (child-conversation launch, now also request_secret), the program hides it from the chat
- Decision path: shouldRenderEvent: for isMessageEvent(event) it returns `!isGoalLoopReprompt(event) && !isClientToolResult(event)`; isClientToolResult takes userMessageText(event) and tests startsWith against the new CLIENT_TOOL_RESULT_PREFIXES list.
- Why: The rule B changed lives in the isClientToolResult helper; shouldRenderEvent returns the helper's result directly and has no check of its own that B changed.
- Evidence: `return !isGoalLoopReprompt(event) && !isClientToolResult(event);`
- Rule: prompt (result used directly => only predicate helper); R4
- Your answer: 

## 9. OpenHands/OpenHands#B19023: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/OpenHands/OpenHands/pull/19023
- Repair action: when a connected provider's name also covers self-managed or non-hosted instances and the server reports no host, the program does not offer an address for its repositories (returns null, so they stay disabled); B added bitbucket_data_center to that list
- Decision path: HOST_REQUIRED_PROVIDERS (data, B added an entry) is read by providerHostKnown (body not shown), whose result automationRepositoryAddress tests in a one-line `if (!providerHostKnown(provider, host)) return null`.
- Why: The rule B changed lives in the HOST_REQUIRED_PROVIDERS list read by providerHostKnown; automationRepositoryAddress only tests that helper in a one-line if with no check of its own that B changed.
- Evidence: `if (!providerHostKnown(provider, host)) return null;`
- Rule: prompt 'do not add Same function when the rule lives in a helper', R12
- Your answer: 

## 10. OpenHands/OpenHands#B19101: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/19101
- Repair action: when the backend reports a self-hosted (Enterprise) deployment, the program hides catalog templates that overlap built-in integrations (B folded this into getAutomationAvailability, which also hides entries needing built-in integrations elsewhere and ranks unsupported ones last)
- Decision path: getAutomationAvailability tests `deploymentMode === "self_hosted"` and builds the hidden set; the launcher passes `hidden` down as hiddenAutomationIds; getRecommendedRailGroups (and the section) filter entries with `!hiddenAutomationIds?.has(entry.id)`.
- Why: The filtering code that drops the entries tests membership in the hidden set in its own filter predicate.
- Evidence: `!hiddenAutomationIds?.has(entry.id) &&
      !isCatalogAutomationAdded(entry, installed),`
- Rule: R7
- Your answer: 

## 11. OpenHands/OpenHands#B19300: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: getAutomationAvailability performs the marking (unlikely.set) and has its own checks, the self-hosted gate and the missing.length test, around the helper's result.
- Evidence: `const missing = knownSelfHosted ? getMissingIntegrations(automation, knownSelfHosted, connected) : []; if (missing.length > 0) {`
- Rule: R4, prompt 'if at the action site tests a helper's result'
- Your answer: 

## 12. QwenLM/qwen-code#B10245: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/10245
- Repair action: When the agent's final text is taken from its message history, the program scans most-recent-first and uses the first non-empty, non-thought assistant message.
- Decision path: lastVisibleAnswer (moved by B into agent-types) checks role === 'assistant', !thought and non-empty text inside its loop and returns that text; ArenaManager's getFinalTextFromTranscript and B's new TeamManager setupEventBridge call it (TeamManager unconditionally, then seeds a pending report if a text was found).
- Why: The role/thought/empty checks sit in the loop of lastVisibleAnswer, which itself selects and returns the answer text (checks and acts).
- Evidence: `if (message.role !== 'assistant' || message.thought) continue;
    const text = message.content.trim();
    if (text) return text;`
- Rule: R4
- Your answer: 

## 13. QwenLM/qwen-code#B10301: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/10301
- Repair action: when the resolved critical posting floor is in effect and drafted inline comments fall past it, the program moves them out of the posting set into the deferral list (B extends this to axes-classified Criticals and to the ledger's deferral split)
- Decision path: floorEnforcedReroute (body not shown) decides which drafts move; composeReview only tests `reroute.indices.length > 0` before dropping them, and B computes floorInEffect via criticalFloorInEffect once and passes it to buildPostedLedger and composeReviewBody.
- Why: composeReview only tests whether the helper returned any entries; the floor rule itself lives in floorEnforcedReroute/criticalFloorInEffect, so the action site adds no check of its own.
- Evidence: `if (reroute.indices.length > 0) { const drop = new Set(reroute.indices);`
- Rule: prompt 'do not add Same function when the rule lives in a helper', R4
- Your answer: 

## 14. QwenLM/qwen-code#B10427: suggest **no** (lean; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/10427
- Repair action: when an environment variable is a Qwen-internal secret, the program deletes it from the env handed to child processes (B made the match case-insensitive via isInternalSecretEnvVar and added a guard token to the list)
- Decision path: sanitizeChildEnv loops over every env key and tests `if (isInternalSecretEnvVar(key))` before deleting; isInternalSecretEnvVar checks membership of the upper-cased name in the set built from INTERNAL_SECRET_ENV_VARS.
- Why: sanitizeChildEnv's new if only tests isInternalSecretEnvVar; the case-insensitive match B changed lives in that helper, and the function has no check of its own. [re-checked under R20]
- Evidence: `for (const key of Object.keys(sanitized)) {
    if (isInternalSecretEnvVar(key)) {
      delete sanitized[key];`
- Rule: R20
- Your answer: 

## 15. QwenLM/qwen-code#B1060: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/1060
- Repair action: when the bundled ripgrep binary is not available (or the built-in is disabled), the program falls back to the system rg command
- Decision path: performRipgrepSearch passes config.getUseBuiltinRipgrep() to getRipgrepCommand, which tests `if (useBuiltin)` and `if (rgPath && (await fileExists(rgPath)))` (getBuiltinRipgrep returns null on unsupported platform/arch) and otherwise calls getSystemRipgrep(); the caller then throws if the result is null.
- Why: getRipgrepCommand holds the useBuiltin and file-existence checks and performs the fallback right after them.
- Evidence: `if (rgPath && (await fileExists(rgPath))) {
        return rgPath;
      }`
- Rule: R4
- Your answer: 

## 16. QwenLM/qwen-code#B11084: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/11084
- Repair action: when an ask_user_question answer key is not a canonical in-range decimal index, the program ignores that answer (B moved the parser to trusted-user-answers.ts and reused it to normalize host-confirmed answers for auto classification)
- Decision path: parseAnswerQuestionIndex returns undefined for non-safe-integer, negative, out-of-range or non-canonical keys; normalizeTrustedUserAnswers (new) tests `if (questionIndex === undefined) continue;` and skips; it is reached via TrustedUserAnswers.record from the scheduler when an approved ask_user_question is confirmed.
- Why: The new normalizeTrustedUserAnswers tests the parser result in its own if and skips the answer right there.
- Evidence: `const questionIndex = parseAnswerQuestionIndex(key, questions.length);
    if (questionIndex === undefined) continue;`
- Rule: R4, S4
- Your answer: 

## 17. QwenLM/qwen-code#B11167: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/11167
- Repair action: when the built document renderer bundle exceeds the byte cap, the build fails instead of emitting the oversized renderer
- Decision path: A's lines B changed are the byte-budget constants; the size comparison and throw live at top level of the same build.mjs script (comparison line not shown). The forbidden-input list is a separate guard not in A's changed lines.
- Why: The cap comparison and the build failure sit in the same top-level build script code; the compare line itself is cut from the input.
- Evidence: `const MAX_DOCUMENT_RUNTIME_BYTES = 4_200_000;`
- Rule: S3, R4
- Your answer: 

## 18. QwenLM/qwen-code#B12184: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/12184
- Repair action: when a stable Desktop release is already published (GitHub release stable, GitHub feed and OSS feed both at the version) and no bypass input applies, the program sets already_published=true so the build, publish and sync-oss jobs are skipped
- Decision path: All checks sit in the 'published' workflow step (event/input bypass guard, gh release view, feed downloads and version comparisons) before it writes already_published=true; downstream job guards (not shown) read that output to skip.
- Why: The step that holds every check, including the bypass guard B changed, is the step that performs the short-circuit by writing already_published=true and the notice.
- Evidence: `[ "$RELEASE_CLOBBER" = 'true' ]; }; then exit 0 ... echo 'already_published=true' >> "$GITHUB_OUTPUT"`
- Rule: taxonomy def 1 (workflow step), R4
- Your answer: 

## 19. QwenLM/qwen-code#B12500: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/12500
- Repair action: when the optional Streamable HTTP GET SSE probe is rejected with a listed status, the program rewrites the response to the SDK's 405 'unsupported' sentinel so the client continues POST-only (B added 422 and 501 to the status set)
- Decision path: In the createStreamableHttpCompatibilityFetch wrapper: `if (!isStreamableHttpGetSseRequest(effectiveInit) || !STREAMABLE_HTTP_GET_SSE_FALLBACK_STATUSES.has(response.status)) return response;` and then the rewrite (usage lines fetched with gh api at B's merge commit; cut from the input).
- Why: The fetch wrapper tests the request kind and the status-set membership in its own if and performs the rewrite right after (seen via gh api).
- Evidence: `!STREAMABLE_HTTP_GET_SSE_FALLBACK_STATUSES.has(response.status)
    ) {
      return response;`
- Rule: R4, K1
- Your answer: 

## 20. QwenLM/qwen-code#B12531: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/12531
- Repair action: when a saved permission or disabled-tool rule names an MCP tool by its pre-normalization (raw or legacy) spelling, the program still matches it to the normalized registered tool (B narrowed this: legacy aliases only with a preserved server boundary, grants guarded against colliding servers, and a restrictive-only fallback for deny/ask lists)
- Decision path: matchesRule's MCP branch picks `restrictive && canonicalCtxToolName.startsWith('mcp__') ? matchesToolPattern(...) : matchesMcpName(...)` and returns false on no match; matchesMcpName/matchesMcpPattern compare the rule against registered, raw and published legacy spellings (resolveLegacyMcpSpelling requires the alias in toolAliases); matchesRestrictiveMcpName is the deny-only fallback; permissionAliases filters aliases with legacyReductionVouchesForServer; hasAmbiguousMcpGrant guards grants (its caller is not shown).
- Why: The shown functions are matchers that return whether a rule applies; honoring the rule (allow/deny) happens in permission code not shown, so the checks sit in predicate helpers rather than in the function that acts.
- Evidence: `if (!matchedMcpName) {
      return false;
    }`
- Rule: R4
- Your answer: 

## 21. QwenLM/qwen-code#B12978: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/12978
- Repair action: when tool parameters fail schema validation, the program coerces stringified JSON arrays/objects back to their types (fixStringifiedJsonValues) and validates again (B moved the passes into validateWithCoercion, shared with the new compileIsolated validator used for workflow structured-output schemas)
- Decision path: validateWithCoercion: `if (!valid && validate.errors)` then calls fixStringifiedJsonValues (whose own checks - JSON-looking string, schema accepts array/object but not string - are not shown at G+); validate() reaches it after compileOnce succeeds, compileIsolated's validate after its object-data check.
- Why: The failed-validation guard sits in validateWithCoercion right before the coercion call, and fixStringifiedJsonValues by its name and A's description checks each value before coercing it.
- Evidence: `let valid = validate(data);
  if (!valid && validate.errors) {`
- Rule: R4, R5
- Your answer: 

## 22. QwenLM/qwen-code#B12985: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/12985
- Repair action: when a list-valued mcp add option (--oauth-scopes, and after B --include-tools/--exclude-tools) is given, the program normalizes it by splitting on commas, trimming and dropping empties, treating a negated-only flag as unset
- Decision path: splitCommaList returns undefined for an omitted flag and unset/empty for a value list with no strings, otherwise splits every string; the handler and addMcpServer call it unconditionally for the three options.
- Why: The only checks (undefined, no string values) sit inside splitCommaList, which also performs the split/trim normalization.
- Evidence: `if (values === undefined) return undefined;
  const strings = values.filter(`
- Rule: R4
- Your answer: 

## 23. QwenLM/qwen-code#B13227: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/13227
- Repair action: when the fast model setting carries an endpoint pin (`authType:id\0<baseUrl>`), the program keeps and honours that pin (web picker highlights the pinned row, writes no longer erase it); B moved the web side to resolving and persisting the pinned selector instead of A's read-side decode and skip guard
- Decision path: At G+ A's skip guard in handleFastModelSelect is gone; currentFastModel calls resolveFastModelForPicker(value, models) after a degenerate empty-value guard; the CLI /model --fast path builds the pinned selector with resolveAcpFastModelSelector (`model.authType === AuthType.QWEN_OAUTH ? selector : selector\0baseUrl`) and preservedAuxModelSetting before persisting.
- Why: The pin decisions now sit inside the functions that build or resolve the pinned value (resolveAcpFastModelSelector, resolveFastModelForPicker), so check and action share a function.
- Evidence: `return model.authType === AuthType.QWEN_OAUTH
    ? selector
    : `${selector}\0${model.registryBaseUrl ?? ''}`;`
- Rule: R4, R5
- Your answer: 

## 24. QwenLM/qwen-code#B13299: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/13299
- Repair action: when a model has a curated output limit in OUTPUT_PATTERNS (after B also via the other dotted/dashed spelling of its version), the program treats it as a known model whose explicit max_tokens is capped at that limit
- Decision path: hasExplicitOutputLimit returns `curatedOutputLimit(normalize(model)) !== undefined`; curatedOutputLimit tests OUTPUT_PATTERNS against the id and its versionSpellingAlias twin; the providers that cap max_tokens on this result are not shown.
- Why: hasExplicitOutputLimit and curatedOutputLimit only return whether a curated limit exists; the capping happens in provider code not shown.
- Evidence: `return curatedOutputLimit(normalize(model)) !== undefined;`
- Rule: R4
- Your answer: 

## 25. QwenLM/qwen-code#B13651: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/13651
- Repair action: when a catalog key carries a minor version at a version boundary, the program respells it into the other spelling (dotted <-> dashed) as an alias; B extended the match to minor versions followed by a vision `v` (e.g. glm-4.5v <-> glm-4-5v)
- Decision path: versionSpellingAlias returns undefined for dated keys, tests the dotted/dashed regexes (now `(?=v?(?:-|$))`) and isMinorVersionRun, and builds the respelled alias in the same return expression.
- Why: versionSpellingAlias both holds the regex/minor-run checks that B changed and performs the respelling right in its return.
- Evidence: `const dotted = /^(.*\d)-(\d+)(?=v?(?:-|$))/.exec(key);
  if (dotted) {`
- Rule: R4
- Your answer: 

## 26. QwenLM/qwen-code#B13678: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/13678
- Repair action: when any call in a hosted tool batch has invalid arguments, the program refuses the whole batch with persisted, model-correctable function errors (B extracted refuseBatch and added a malformed-Unicode shell-input refusal before admission)
- Decision path: In the batch method: `if (unicodeErrors.some((error) => error !== undefined)) return this.refuseBatch(...)` (hostedShellInputError per call) and `if (requests.some((request) => request.validationError)) return this.refuseBatch(...)`, where validationError is assigned per call in prepareRequests; refuseBatch itself only has an inline-size guard that throws.
- Why: The deciding ifs sit in the batch method that invokes refuseBatch; per the taxonomy a check in the calling function also counts as Same function, and the action was inline there at G-.
- Evidence: `if (requests.some((request) => request.validationError)) {
      return this.refuseBatch(`
- Rule: prompt (Caller invoking + check in calling function), R4
- Your answer: 

## 27. QwenLM/qwen-code#B14397: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/14397
- Repair action: when a workflow trigger is trusted (this repo, ECS runner not disabled, non-PR/review event or same-repo/maintainer PR), the program routes the job to the self-hosted ecs-qwen pool instead of the hosted queue
- Decision path: The whole decision is the inline runs-on expression of each job (scope, gate, flyway-migrations, mysql-integration); B added the pull_request_review exclusion to it.
- Why: The trust check is written inline in the job's own runs-on expression, which is where the routing (the action) happens.
- Evidence: `runs-on: '${{ (github.repository == ''QwenLM/qwen-code'' && vars.MAINTAINER_ECS_RUNNER_DISABLED != ''true'' && (github.event_name != ''pull_request'' && ...`
- Rule: taxonomy 1 (workflow step), S3
- Your answer: 

## 28. QwenLM/qwen-code#B14702: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/14702
- Repair action: when recovering conversation history, the program slices history from the recovery boundary (now also bounded by an optional count) so completed tool-call turns are excluded and only later unanswered input is retried
- Decision path: getHistoryForRecovery takes the boundary from recoveryHistoryBoundary (helper, body not shown) and, inline, picks the start as Math.max(boundary, anchor - count) when the caller passes count.
- Why: The start of the slice is chosen inline in getHistoryForRecovery, which performs the slice, with its own count === undefined branch.
- Evidence: `const start = count === undefined ? boundary : Math.max(boundary, countAnchor - Math.max(0, count));`
- Rule: R4, S3
- Your answer: 

## 29. QwenLM/qwen-code#B15635: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/15635
- Repair action: when a delivery failure is permanent (RETRY_EXHAUSTED, ACTIVE_MSG_DISABLED, FALLBACK_FAILED), the program drops the buffered cron entry or cancelled-stash text instead of retrying
- Decision path: In each catch block the code calls isPermanentDeliveryError(err) (B's new helper that holds the code list) in a one-line if and drops the entry; B also reuses it in pushProactive.
- Why: B moved the code list into isPermanentDeliveryError; the action sites only test that helper in a one-line if with no check of their own that B changed.
- Evidence: `if (isPermanentDeliveryError(err)) { this.dropCronEntryOrRearm(sessionId, entry); return; }`
- Rule: prompt (rule in helper: Same function <=10), R4
- Your answer: 

## 30. QwenLM/qwen-code#B15687: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/15687
- Repair action: when a context file's canonical identity was already loaded, the program does not load it again: A dedupes discovered files; B also skips @imports that resolve to a file already loaded at top level
- Decision path: dedupeByCanonicalIdentity checks seenIdentities and drops duplicates itself; B makes it also build topLevelFiles, passed via readMemoryFiles and importState into processImports, which skips with `if (await isTopLevelFile(fullPath, importState.topLevelFiles)) continue;`.
- Why: dedupeByCanonicalIdentity, the function whose call B changed, both tests seenIdentities and drops the duplicate path itself.
- Evidence: `if (!seenIdentities.has(identity)) { seenIdentities.add(identity); dedupedPaths.push(filePath);`
- Rule: R4
- Your answer: 

## 31. QwenLM/qwen-code#B16060: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/16060
- Repair action: when the Linux installer smoke test runs for a required installer kind (AppImage/deb by default, rpm when requested), the program extracts that installer and verifies its bundled runtime (and the rpm dependency/glibc contract)
- Decision path: The workflow step adds `--require rpm --expect-glibc` when `matrix.rpm == 'true'`; parseInstallerArgs builds the required list (default appImage,deb); findLinuxInstallers resolves exactly one file per required kind; main calls smokeInstaller only `if (installer)`, and smokeInstaller branches on type (rpm adds verifyRpmDependencies).
- Why: smokeInstaller, which extracts and verifies, branches on the installer type itself (rpm extraction and dependency check), and main guards each call with its own if.
- Evidence: `if (type === 'rpm') verifyRpmDependencies(installer, expectGlibc);`
- Rule: prompt Same-function definition
- Your answer: 

## 32. QwenLM/qwen-code#B16445: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/16445
- Repair action: when a Session's saved hosted-workspace profile is one of the search profiles (after B also hosted-workspace-files/1), the turn advertises the glob tool
- Decision path: HostedWorkspaceToolTurn's declaration method returns early for residentWorkspace and the read profile, then calls the predicate isHostedWorkspaceSearchProfile (which B widened) and includes HOSTED_GLOB_TOOL via `search ? [...] : []`. Repair action choice uncertain: A's changed line is a schema `additionalProperties: false`.
- Why: The advertising function tests the helper result in its own ternary and has its own residentWorkspace early return that excludes real sessions.
- Evidence: `...(search ? [HOSTED_GLOB_TOOL] : []),`
- Rule: R4, R6
- Your answer: 

## 33. QwenLM/qwen-code#B16532: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/16532
- Repair action: when a session still has event subscribers, the program keeps it out of automatic close (retains it) instead of reclaiming it
- Decision path: The subscriber rule lives in the predicate helper entryIsAutoCloseCandidate, which now exempts channel-sourced entries when the caller passes allowChannelSubscribers; the reaper only tests the helper's result (`if (!entryIsAutoCloseCandidate(...)) continue`) and passes allowChannelSubscribers: true.
- Why: B changed the reaper's if (it now passes allowChannelSubscribers: true), and the reaper also has its own idle-time check that excludes real sessions. [re-checked under R20]
- Evidence: `if (
          !entryIsAutoCloseCandidate(entry, {
            allowChannelSubscribers: true,`
- Rule: R20
- Your answer: 

## 34. QwenLM/qwen-code#B17042: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/17042
- Repair action: when a segment's trailing CR is the whole redirection target (now also after the `>|`/`N>|` clobber spellings), the program keeps the CR as the filename instead of trimming it as a CRLF line ending
- Decision path: The split loop that builds segments tests the named regex CR_IS_WHOLE_REDIRECT_TARGET inline (operator === '\n' && !CR_IS_WHOLE_REDIRECT_TARGET.test(raw)) and only then strips the CR; B changed the regex's operator list.
- Why: Per the repository (K1, gh api), the regex is tested inline in the splitting function that decides whether to strip the CR.
- Evidence: `const dropsLineEndingCR = operator === '\n' && !CR_IS_WHOLE_REDIRECT_TARGET.test(raw);`
- Rule: K1 (checked with gh api at merge commit), R4
- Your answer: 

## 35. QwenLM/qwen-code#B17122: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/QwenLM/qwen-code/pull/17122
- Repair action: when a todo_list result display is marked unchanged (after B also when it arrives as a JSON string), the program ignores it by returning null from todo snapshot extraction
- Decision path: extractTodosFromResultDisplay parses string input, requires type === 'todo_list' with a todos array, and returns null when `record['unchanged'] === true`.
- Why: The unchanged check and the ignore (returning null instead of the todos) are both in extractTodosFromResultDisplay.
- Evidence: `if (record['unchanged'] === true) return null;`
- Rule: R4
- Your answer: 

## 36. QwenLM/qwen-code#B17513: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/17513
- Repair action: when cache retention is configured to '1h', the program stamps ttl:'1h' on cache_control anchors to request the extended cache tier instead of omitting ttl (B extends this from Anthropic anchors to qwen4 DashScope cache breakpoints)
- Decision path: Converter code is not in the input; per gh pr diff (K1), B adds DashScope resolveCacheControl(model), which returns the ttl:'1h' marker when the wire model starts with 'qwen4' and this.contentGeneratorConfig.cacheRetention === '1h'; addCacheControlToContentArray passes that marker unchanged to addCacheControlToContent.
- Why: Per the PR B diff (gh pr diff, K1), the check sits in resolveCacheControl, which returns the marker; the stamping code uses it directly with no check of its own.
- Evidence: `const cacheMarker = this.resolveCacheControl(request.model); ... cacheMarker,`
- Rule: prompt 'helper result used directly → only predicate helper', R4, K1
- Your answer: 

## 37. QwenLM/qwen-code#B17863: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/17863
- Repair action: when AUTO mode would auto-approve an allowed tool call that is a protected self-modification write, a classify-all shell call, or (new) an invocation that requires auto review on allow, the program forces auto-mode classifier review instead of approving
- Decision path: coreToolScheduler and Session compute `approvalMode === AUTO && shouldRequireAutoModeReviewForAllow(invocation, pmCtx, name, config)` inline and branch on `finalPermission === 'allow' && forceAutoReviewForAllow` before calling evaluateAutoMode; the helper (body via gh) ORs requiresAutoReviewOnAllow, shouldForceAutoModeReviewForAllow (protected write paths) and shouldClassifyAllShellForAutoMode.
- Why: The scheduler function holds its own AUTO-mode and allow checks and performs the forced review flow inline.
- Evidence: `if (finalPermission === 'allow' && forceAutoReviewForAllow) {`
- Rule: R4, prompt Same function
- Your answer: 

## 38. QwenLM/qwen-code#B18209: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/18209
- Repair action: when the model request payload was too large, the program slims the compaction side-query input by capping text parts to PAYLOAD_OVERFLOW_SIDE_QUERY_TEXT_CAP (and, after B, stripping unsigned thoughts) so the compression request fits
- Decision path: getColdInput in the compression function tests opts.requestPayloadTooLarge and passes the matching options object to slimCompactionInput, which applies maxTextChars/stripUnsignedThoughts; the flag itself is set upstream by the 413 handling, which is not shown.
- Why: The ternary on opts.requestPayloadTooLarge sits in the compression code that calls the slimming for this request.
- Evidence: `opts.requestPayloadTooLarge ? { maxTextChars: PAYLOAD_OVERFLOW_SIDE_QUERY_TEXT_CAP, stripUnsignedThoughts: true } : { stripUnsignedThoughts: true }`
- Rule: prompt (check in calling function), R7
- Your answer: 

## 39. QwenLM/qwen-code#B18317: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/18317
- Repair action: when an API error message is already in final user-facing form ([API Error: ...] or followed by a known guidance suffix), the program returns it unchanged instead of re-wrapping it
- Decision path: parseAndFormatApiError calls isAlreadyFormatted (predicate helper) in a one-line if; the helper checks prefixes and the KNOWN_GUIDANCE_SUFFIXES list, to which B added REPETITIVE_TOOL_CALLS_HINT.
- Why: The rule B changed lives in isAlreadyFormatted and its suffix list; the action site only tests that helper in a one-line if.
- Evidence: `if (isAlreadyFormatted(error.message)) { return error.message; }`
- Rule: prompt (rule in helper: Same function <=10), R4
- Your answer: 

## 40. QwenLM/qwen-code#B18654: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/18654
- Repair action: when an environment variable, settings key or header name looks like a credential (or references one), the program treats its value as a secret and redacts or omits it from diagnostics and from what Mods read
- Decision path: The credential regex moved into isCredentialName (helper); sensitiveEnvValues filters with it, and B's new modHostReads omits values inline when hidden(name) || holdsSecret(value) or a settings field matches isCredentialField.
- Why: B's new Mod read sites hold their own checks (hidden name, value holding a secret) inline where they omit the value, beyond calling the name helper.
- Evidence: `return hidden(name) || holdsSecret(value) ? undefined : value;`
- Rule: S4 (new call sites), prompt (split decision), R4
- Your answer: 

## 41. QwenLM/qwen-code#B19529: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/19529
- Repair action: when a conditional GET .../sessions request's If-None-Match matches a cached fast ETag and the live, org-store, catalog, watcher-age and worktree state still match, the program answers 304 immediately without scanning the session list
- Decision path: checkFastSessionListNotModified (helper, B reordered its checks and now also returns the org stamp) computes whether the fast ETag still holds; sendSessionListWithEtag only tests fastCheck.etag !== undefined and sends 304.
- Why: Every check B changed lives in checkFastSessionListNotModified, which returns the decision; the 304 site only tests that result in a one-line if.
- Evidence: `if (fastCheck.etag !== undefined) { res.setHeader('ETag', fastCheck.etag); res.status(304).end(); return; }`
- Rule: prompt (rule in helper: Same function <=10), R4
- Your answer: 

## 42. QwenLM/qwen-code#B2368: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/2368
- Repair action: when /memory show --project or --global is run, the program reads the configured context memory filenames (after B all of them) instead of a hard-coded QWEN.md, showing those that exist and are non-empty
- Decision path: No real runtime condition: each subcommand calls findAllExistingMemoryFiles, which loops over getAllGeminiMdFilenames(), skips files whose read throws, and keeps non-empty contents.
- Why: The reading of configured files and its skip checks (catch on read, non-empty) sit together in findAllExistingMemoryFiles.
- Evidence: `try {
      const content = await fs.readFile(filePath, 'utf-8');
      if (content.trim().length > 0) {`
- Rule: R4
- Your answer: 

## 43. QwenLM/qwen-code#B3723: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/3723
- Repair action: when plan mode is active and the tool's confirmation details are of type 'info' (or the tool is exit_plan_mode/ask_user_question), the program does not block the tool and lets it continue through the normal approval flow
- Decision path: B moved the plan-mode condition into the helper isPlanModeBlocked(isPlanMode, isExitPlanModeTool, isAskUserQuestionTool, confirmationDetails); CoreToolScheduler and Session call it in a one-line if after needsConfirmation(...) and compute the boolean arguments (approval mode, tool-name equality) before the call.
- Why: The rule now lives in isPlanModeBlocked; the scheduler and Session only test its result in a one-line if and have no check of their own that B changed.
- Evidence: `if ( isPlanModeBlocked( isPlanMode, isExitPlanModeTool, isAskUserQuestionTool, confirmationDetails, ) ) {`
- Rule: prompt (rule in helper: Same function <=10), R4
- Your answer: 

## 44. QwenLM/qwen-code#B3792: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/3792
- Repair action: when a tool call carries structured agent execution output, the program routes it to the dedicated AgentToolCall renderer instead of the generic tool card
- Decision path: B moved the routing into a shared getToolCallComponent (webui routing.ts), which tests isAgentExecutionToolCall(toolCall) first and returns AgentToolCall; ToolCallRouter and ChatViewer call it (after the shouldShowToolCall guard) and render the returned component.
- Why: getToolCallComponent performs the routing itself, and its own if tests the agent-execution predicate before returning the dedicated renderer.
- Evidence: `if (isAgentExecutionToolCall(toolCall)) { return AgentToolCall; }`
- Rule: R4, prompt (if at action site testing helper)
- Your answer: 

## 45. QwenLM/qwen-code#B4124: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: The checks (cwd given, custom dir present, '~' prefix, absolute or not) and the path resolution are inline in resolveOpenAILogDir.
- Evidence: `const baseCwd = cwd || process.cwd();
  if (!customLogDir) {
    return path.join(baseCwd, 'logs', 'openai');`
- Rule: R4
- Your answer: 

## 46. QwenLM/qwen-code#B4308: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/4308
- Repair action: when the input has a Tab consumer (autocomplete, now also followup suggestion, ghost text or search), the program blocks the Windows Tab fallback from cycling the approval mode
- Decision path: useAutoAcceptIndicator's key handler checks shouldBlockTab() before cycling (body not shown; A added it); AppContainer passes shouldBlockTab: () => hasTabConsumer, which InputPrompt reports via onTabConsumerChange.
- Why: The shouldBlockTab check sits in the hook's handler that performs the approval-mode cycling (inferred from A's design).
- Evidence: `shouldBlockTab: () => hasTabConsumer,`
- Rule: R5 (body not shown), prompt Same function
- Your answer: 

## 47. QwenLM/qwen-code#B5505: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/5505
- Repair action: when a model ID matches a modality pattern (e.g. /^kimi-k2\./), the program assigns that family's default input modalities (image and video) instead of text-only
- Decision path: The situations are the entries of the MODALITY_PATTERNS table, which B widened (kimi-k2.5 -> kimi-k2.); a lookup function (body not shown) returns the first matching entry's modalities, which the model registry assigns.
- Why: The deciding entries are table data read by a lookup helper; no function shown both checks and assigns the modalities.
- Evidence: `[/^kimi-k2\./, { image: true, video: true }],`
- Rule: R12, R4
- Your answer: 

## 48. QwenLM/qwen-code#B6435: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/6435
- Repair action: when the first history entry is a user message whose every part is a <system-reminder> block, the program counts it as structural startup context (returns 1, or 1 plus the compressed prefix) so it is skipped
- Decision path: getStartupContextLength now tests isSystemReminderContent(firstEntry) (helper with the every-part rule) in a one-line if after the role check; B's new callers (recap/title filterToDialog) slice by its result.
- Why: B replaced the inline parts[0] test with the helper isSystemReminderContent; the function only tests that helper and has no check of its own that B changed.
- Evidence: `if (isSystemReminderContent(firstEntry)) {`
- Rule: prompt (rule in helper: Same function <=10), R4
- Your answer: 

## 49. QwenLM/qwen-code#B7425: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/7425
- Repair action: when a session transcript is about to be deleted, the program salvages its usage summary into usage history first (now also for a co-existing archived copy, best-effort), so deletion still proceeds
- Decision path: removeSessionFiles checks the session-id pattern, whether readProjectSessionHead finds the active or archived transcript, and (B) fs.existsSync(archivedPath) before calling salvageUsageBestEffort and deleting.
- Why: removeSessionFiles holds its own location checks (including B's new existsSync branch) right where it calls the salvage before each delete.
- Evidence: `if (fs.existsSync(archivedPath)) { ... await this.salvageUsageBestEffort(archivedPath); this.removeFileIfExists(archivedPath);`
- Rule: prompt (check in calling function), R6
- Your answer: 

## 50. QwenLM/qwen-code#B7651: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/7651
- Repair action: when the estimated always-loaded context (context files plus, after B, the auto-memory section) exceeds 15% of the active model's context window, the program adds an oversized-context warning to Config.getWarnings()
- Decision path: buildMemoryContextWarning reads contextWindowSize from the content-generator/models config (or tokenLimit of the model), compares the estimated tokens with contextWindowSize * MEMORY_CONTEXT_WARNING_RATIO and returns the warning or undefined; getWarnings appends whatever it returns (B widened its input).
- Why: getWarnings only appends the helper's result through a ternary; the threshold check lives in buildMemoryContextWarning.
- Evidence: `return memoryContextWarning ? [...this.warnings, memoryContextWarning] : this.warnings;`
- Rule: prompt (rule in helper), R4
- Your answer: 

## 51. QwenLM/qwen-code#B7741: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/QwenLM/qwen-code/pull/7741
- Repair action: when a $...$ span is a valid inline-math span (unescaped delimiters by backslash parity, not currency, not inside code), the program renders it as LaTeX instead of literal text
- Decision path: The recognition rule lives in inline-math.ts helpers (readInlineMathSpan via findNextInlineMath / mergeInlineMathMatches, changed by B), gated by the enableInlineMath flag passed from the renderer props; RenderInline, getPlainTextLength and renderMarkdownToAnsi only test the yielded token.kind === 'math' and render.
- Why: The rule B changed lives in the helper; the renderers only branch on the helper's token kind and have no check of their own that excludes math cases.
- Evidence: `if (token.kind === 'math') { nodes.push(... renderInlineLatex(`
- Rule: Prompt 'do not add Same function when the rule lives in a helper', R4
- Your answer: 

## 52. QwenLM/qwen-code#B8087: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/8087
- Repair action: when a final GitHub comment write fails with a definite no-write error (403 or 429 with x-ratelimit-remaining 0), the program retries the write and (new in B) persists it as a pending delivery retried on the next connect
- Decision path: isDefiniteNoWriteGithubError (predicate, B changed it) is passed by publishFinalResponse/retryPendingFinalDeliveries as the shouldRetry argument through createIssueComment to githubApi, whose loop tests `attempt === retries || !shouldRetry(err)`; publishFinalResponse's catch also tests `threadId && isDefiniteNoWriteGithubError(err)` before enqueueing.
- Why: githubApi performs the retry loop and holds its own check of the attempt limit and the shouldRetry result.
- Evidence: `if (attempt === retries || !shouldRetry(err)) throw err;`
- Rule: prompt Same-function definition; R7
- Your answer: 

## 53. QwenLM/qwen-code#B8418: suggest **yes** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/8418
- Repair action: when compression runs with a prompt-cache-capable provider (Anthropic, or after B any USE_OPENAI/QWEN_OAUTH auth), cache control is not disabled and the compaction model is the main model, the program sends the cache-sharing compression request that reuses the main prompt prefix
- Decision path: supportsCompressionCacheSharing/supportsOpenAIPrefixCaching (helpers B changed) decide by enableCacheControl and authType; compress itself (per repo, K1) also requires usesMainModel, a provider token count and that the shared request fits before sending it.
- Why: Per the repository, compress holds its own checks (main model, token anchor, fit) that exclude real cases next to the helper call before sending the shared request.
- Evidence: `const canShareCache = usesMainModel && providerSupportsCacheSharing && hasProviderTokenCount && sharedRequestFits;`
- Rule: K1 (gh api at merge commit), prompt (split decision)
- Your answer: 

## 54. QwenLM/qwen-code#B8425: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/8425
- Repair action: when the prompt token count used for the output clamp is estimate-derived (zero or flagged as estimated), the program adds a 20K overhead pad before clamping max_tokens to the window
- Decision path: sendMessageStream tests `if (this.promptCountIsEstimateDerived())` and adds the pad; the rule B changed (count === 0 || estimated flag) lives in the private predicate promptCountIsEstimateDerived.
- Why: The action site only calls the predicate in a one-line if; the rule B changed lives in promptCountIsEstimateDerived, so the prompt's 'do not add Same function' rule applies.
- Evidence: `if (this.promptCountIsEstimateDerived()) {
  promptTokensForClamp += ESTIMATE_CLAMP_OVERHEAD_PAD;`
- Rule: prompt location rule (helper holds the changed rule); R4
- Your answer: 

## 55. QwenLM/qwen-code#B8749: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/8749
- Repair action: when the status line already shows context usage, the footer hides its built-in context usage indicator
- Decision path: Footer skips the indicator with `!hideContextIndicator`; the flag is computed in useStatusLine by the new helper resolveHideContextIndicator (explicit setting, over-limit / keepAutomatic args, preset items in CONTEXT_PRESET_ITEM_IDS); Footer passes isNarrow and measured width into useStatusLine.
- Why: Footer, which performs the hide, tests the decision flag in its own if; R7 adds Same function where the flag test sits.
- Evidence: `if (promptTokenCount > 0 && contextWindowSize && !hideContextIndicator) {`
- Rule: R7
- Your answer: 

## 56. aaif-goose/goose#B12689: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/aaif-goose/goose/pull/12689
- Repair action: when the model is GPT-6 Astra or GPT-6.1 Sol and thinking is Off, the program sends reasoning effort low instead of none
- Decision path: openai_reasoning_efforts_for_model returns the supported effort list (B extended the gpt-6.1-sol match to the hyphenated alias); openai_reasoning_effort_for_thinking picks the first preferred level contained in that list, with no check of its own.
- Why: The rule lives in the helper that returns the supported list; the action function just uses the returned list in a generic find with no check B changed.
- Evidence: `preferred
        .iter()
        .find(|level| supported.contains(level))`
- Rule: prompt location rule (result used directly)
- Your answer: 

## 57. aaif-goose/goose#B13226: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/13226
- Repair action: when the models endpoint returns an error object, the program classifies it by its type into a specific ProviderError (auth, rate limit, credits, server, now context length)
- Decision path: fetch_models_from_api checks `json.get("error")` and calls the extracted error_for_type, which matches the error type and returns the ProviderError.
- Why: error_for_type both matches the error type and builds the classified error, so the check sits in the function that performs the classification.
- Evidence: `pub fn error_for_type(error_type: Option<&str>, details: String) -> ProviderError {
    match error_type {`
- Rule: R4
- Your answer: 

## 58. aaif-goose/goose#B13487: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/aaif-goose/goose/pull/13487
- Repair action: when a provider has a catalog_provider_id, the program looks up the model's vision support in the catalog under that id (now shared by the provider registry and the SDK), instead of losing image support for renamed providers
- Decision path: normalize_model_config: `if let Some(catalog_provider_id) = self.catalog_provider_id.as_deref()` then with_provider_vision_support(name, Some(id)); the SDK's to_goose_model_config calls with_provider_vision_support(provider_name, declared.catalog_provider_id) directly, so the presence check moves into that function (model.rs, not shown).
- Why: The catalog-id presence check sits in normalize_model_config, which calls the lookup, and in the SDK path the Option is handled inside with_provider_vision_support, which performs the lookup itself.
- Evidence: `if let Some(catalog_provider_id) = self.catalog_provider_id.as_deref() {
            model =
                model.with_provider_vision_support(`
- Rule: prompt caller-invoking note (check in calling function), R4, R5
- Your answer: 

## 59. aaif-goose/goose#B13805: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/aaif-goose/goose/pull/13805
- Repair action: when a reasoning model's configured thinking effort is not a level the model supports, the program maps it to the closest supported level (falling back to the configured value)
- Decision path: current_thinking_effort_value and always_on_reasoning_effort return early for non-reasoning models, then call closest_thinking_effort(provider, configured) (body not shown), which reads the model's catalog levels (canonical_models.json reasoning_efforts / new reasoning_toggle) instead of A's GLM/Kimi name checks.
- Why: The function producing the effort value keeps its own is_reasoning_model guard and applies the mapped value, and closest_thinking_effort itself checks and maps in one function (R5).
- Evidence: `if !model_config.is_reasoning_model() {
        return "off".to_string();`
- Rule: R4, R5
- Your answer: 

## 60. aaif-goose/goose#B5518: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/aaif-goose/goose/pull/5518
- Repair action: when an OpenAI provider request fails with a retryable error, the program retries it through ProviderRetry::with_retry (B adds it to complete, stream, model listing and embeddings)
- Decision path: Each call site wraps the request in self.with_retry(...) unconditionally; inside the closure, non-success status is mapped with map_http_error_to_provider_error and a JSON `error` field becomes ProviderError::Authentication; with_retry (retry.rs, not shown) decides retry by error kind.
- Why: The retry decision is made inside with_retry, the function that performs the retry; the call sites invoke it unconditionally.
- Evidence: `.with_retry(|| async {
                let payload_clone = payload.clone();`
- Rule: R4, R5, S6
- Your answer: 

## 61. aaif-goose/goose#B8715: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/8715
- Repair action: when a streaming chunk carries reasoning text, the program accumulates it (and emits it as thinking content)
- Decision path: response_to_streaming_message tests `if let Some(rc) = ...delta.reasoning_text()` at the accumulation site; reasoning_text picks reasoning_content or reasoning and drops empty values.
- Why: The presence check that B rewrote (A's line) sits at the accumulation site; reasoning_text only resolves which field's value to use.
- Evidence: `if let Some(rc) = chunk.choices[0].delta.reasoning_text() {
                    accumulated_reasoning_content.push_str(rc);`
- Rule: R4; prompt: value-resolving helper is not a predicate
- Your answer: 

## 62. aaif-goose/goose#B9946: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/9946
- Repair action: when tool-call arguments are malformed but not truncated, the program repairs them with safely_parse_json (control-character escaping) instead of failing
- Decision path: Callers call parse_tool_arguments; per the PR text it tries strict JSON, then (unless looks_truncated) falls back to safely_parse_json, returning None for truncation; the callers' match on Some/None only builds the request or the error.
- Why: parse_tool_arguments holds the truncation check and calls the repair, so the check sits in the calling function of the repair (body cut; PR text describes it).
- Evidence: `falls back to `safely_parse_json` for non-truncated malformation ... (`looks_truncated` check in `parse_tool_arguments`)`
- Rule: R4; prompt Caller rule; K1 (PR text)
- Your answer: 

## 63. anomalyco/opencode#B17763: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/17763
- Repair action: when an API error message matches a context-overflow pattern (now also vLLM wordings), the program classifies it as context_overflow so the overflow recovery handles it
- Decision path: parseAPICallError tests `isOverflow(m) || statusCode === 413 || body?.error?.code === ...`; isOverflow tests OVERFLOW_PATTERNS, to which B added entries; the recovery that acts on the context_overflow type is elsewhere (not shown).
- Why: parseAPICallError holds the overflow check and returns the context_overflow result itself; R13 also adds Same function for the recover site that acts on the type.
- Evidence: `if (isOverflow(m) || input.error.statusCode === 413 || body?.error?.code === "context_length_exceeded") {`
- Rule: R13, R4
- Your answer: 

## 64. anomalyco/opencode#B20772: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/20772
- Repair action: when launching the opencode binary, the program uses cross-spawn (which handles Windows shims) instead of node spawn
- Decision path: The SDK's createOpencodeServer/createOpencodeTui now call cross-spawn `launch` on every path; no runtime condition in shown code decides it (the platform handling is inside cross-spawn).
- Why: No check decides the repair; the action is wired in by calling the separate cross-spawn module, so the location is a call site, not a guard in the acting function.
- Evidence: `const proc = launch(`opencode`, args, {`
- Rule: S6, S3
- Your answer: 

## 65. anomalyco/opencode#B25573: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/anomalyco/opencode/pull/25573
- Repair action: when an OpenAI codex model is configured, the program offers only the supported reasoning-effort variants (no 'none'); B moves this into openaiReasoningEfforts and also applies it to Cloudflare AI Gateway models routed to openai/
- Decision path: openaiReasoningEfforts tests `id.includes("codex")` (and 5.2/5.3) and returns the restricted list; variants() calls it under `case "@ai-sdk/openai"` and, new in B, under `case "ai-gateway-provider"` when `model.api.id.startsWith("openai/")`, after the reasoning-capability and model-family exclusions.
- Why: openaiReasoningEfforts both tests for codex and builds the restricted effort list that is the repair.
- Evidence: `if (id.includes("codex")) {
    if (id.includes("5.2") || id.includes("5.3")) return [...WIDELY_SUPPORTED_EFFORTS, "xhigh"]`
- Rule: R4
- Your answer: 

## 66. anomalyco/opencode#B29991: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/anomalyco/opencode/pull/29991
- Repair action: when the model is Anthropic Opus 4.7 or later (now also SAP AI Core's inverted claude-4.7-opus ids), the program offers adaptive reasoning variants instead of budget thinking
- Decision path: anthropicOpus47OrLater (B changed its regex) feeds anthropicAdaptiveEfforts; variants() gates on model.capabilities.reasoning, the provider package switch case, `model.api.id.includes("anthropic")`, `if (adaptiveEfforts)` and B's new `adaptiveOpus ?` ternary.
- Why: variants() has its own provider-case and adaptiveEfforts checks around the action, and B added an adaptiveOpus test there.
- Evidence: `...(adaptiveOpus ? { display: "summarized" } : {}),`
- Rule: prompt: split decision adds a second location
- Your answer: 

## 67. anomalyco/opencode#B33686: suggest **no** (lean; DeepSeek p=0.67)

- B: https://github.com/anomalyco/opencode/pull/33686
- Repair action: when the permission ruleset denies a tool's permission everywhere, the program disables (hides) that tool; MCP resource tools map to the 'read' permission, and B adds list_mcp_resource_templates to that list
- Decision path: disabled(tools, ruleset) maps each tool to a permission via the edits/reads lists, finds the last matching rule, and returns the set of tools whose rule is `pattern === '*' && action === 'deny'`; callers hide the returned tools.
- Why: disabled() only computes and returns the set of denied tools; hiding them happens in the code that consumes the set.
- Evidence: `return rule?.pattern === "*" && rule.action === "deny"`
- Rule: R4, taxonomy def 1 vs 3
- Your answer: 

## 68. anomalyco/opencode#B33716: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/anomalyco/opencode/pull/33716
- Repair action: when the MCP OAuth flow has an authorization URL, the program prints it so the user can open it manually (now always, not only after a browser-open failure)
- Decision path: authenticate returns early when there is no authorization URL, then calls `onAuthorization?.(result.authorizationUrl)`; the handler's inline callback prints the URL with no check of its own.
- Why: The printing callback has no check; the only deciding check (no authorization URL) sits in authenticate, which invokes the callback.
- Evidence: `onAuthorization?.(result.authorizationUrl)`
- Rule: prompt location definitions; R6
- Your answer: 

## 69. anomalyco/opencode#B56669: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/anomalyco/opencode/pull/56669
- Repair action: when a Responses stream field arrives as null, the program treats it as absent (decodes it to undefined) instead of failing or passing null downstream; B extends this from namespace to most stream fields
- Decision path: The schema helper optionalNullish decodes with `Option.filter(Predicate.isNotNullish)`, turning null into absent; the StreamItem/TypedEvent schemas apply it to each field (A's inline `item.namespace ?? undefined` in resolveItem was removed).
- Why: The null test and the normalization to absent happen together inside optionalNullish's decode transformation.
- Evidence: `decode: Option.filter(Predicate.isNotNullish),`
- Rule: R4
- Your answer: 

## 70. anomalyco/opencode#B65091: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/anomalyco/opencode/pull/65091
- Repair action: when a page asks for a new tab or window with no user gesture behind it, the program blocks it as a pop-up (deny and show a notice); B lets the person's own middle/modified click on a link count as that gesture
- Decision path: setWindowOpenHandler calls windowOpening (window-open.ts, via gh pr diff) which returns ask/refuse/block/open using popupActivated(report) or linkPressed (owner, press freshness against ACTIVATION_LIFESPAN_MS, link-report URL, disposition, hovered URL); the handler acts on `if (opening.type === "block")`. The `press` it uses is recorded by B in createBrowserPage's input handlers (left/middle button, Enter, not during agent runs).
- Why: The window-open handler tests the helper's result in its own if before denying, and B added press-recording checks in the same createBrowserPage that exclude agent and other-button input; the main rule though sits in windowOpening.
- Evidence: `if (opening.type === "block") {`
- Rule: prompt (action site tests helper result), R4
- Your answer: 

## 71. anomalyco/opencode#B65208: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/65208
- Repair action: under full_codemode, the program keeps built-in tools out of Code Mode (as direct tools) for models that are not GPT/Claude; B removes this model condition so built-ins go into Code Mode for every model
- Decision path: At G+ modelTools always returns an empty direct set; Tool.snapshot places a tool in Code Mode when `codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)`, where keepDirect comes from options.tools passed by SessionContext and defaultCodeMode reads the registration option codemode set from the full_codemode flag (snapshot code read via gh pr diff of A, K1).
- Why: With B's model check removed, the remaining check sits in Tool.snapshot, which both tests the condition and performs the placement.
- Evidence: `if (codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)) { codemodeEntries.push([name, tool])`
- Rule: R4, K1, R10
- Your answer: 

## 72. anomalyco/opencode#B67748: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/anomalyco/opencode/pull/67748
- Repair action: when a title regeneration is already in flight for a session, the program does not start a second one (repeat triggers join it, and menus disable the action)
- Decision path: The shared regenerator's reducer transitionSessionTitleRegenerate skips with `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }` on regenerate.requested; menus and commands disable the trigger via the regenerating() predicate; the controller routes a bare (empty) title to regenerate (gh pr diff, K1).
- Why: The reducer both tests the in-flight map and returns the skip (no run effect) or the run effect (gh pr diff, K1).
- Evidence: `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }`
- Rule: R4, K1
- Your answer: 

## 73. charmbracelet/crush#B2542: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/charmbracelet/crush/pull/2542
- Repair action: when XDG_CONFIG_HOME is unset, the program falls back to ~/.config for the user config directory (git global ignore, crush ignore, commands, skills, global config)
- Decision path: The new home.Config() does `cmp.Or(os.Getenv("XDG_CONFIG_HOME"), filepath.Join(Dir(), ".config"))`; callers use its result unconditionally.
- Why: home.Config both tests whether XDG_CONFIG_HOME is set and produces the fallback path, which is the repair itself.
- Evidence: `return cmp.Or(
		os.Getenv("XDG_CONFIG_HOME"),
		filepath.Join(Dir(), ".config"),`
- Rule: R4
- Your answer: 

## 74. cline/cline#B6627: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/cline/cline/pull/6627
- Repair action: when a mention is a file path (including quoted paths with spaces, now also workspace-prefixed ones), the program recognizes it as a file mention and inlines the file content
- Decision path: mentionRegex (B added workspace-prefixed alternatives) decides what is matched; parseMentions then branches on `isFileMention(mention)` (helper, B extended via parseWorkspaceMention) and B's inline multi-root checks before fetching content.
- Why: parseMentions holds the file-mention branch and B's new inline isMultiRoot/workspaceHint checks around the content fetch it performs.
- Evidence: `if (isMultiRoot && !workspaceHint) {`
- Rule: prompt: split decision adds a location
- Your answer: 

## 75. google-gemini/gemini-cli#B11815: suggest **no** (lean; DeepSeek p=0.67)

- B: https://github.com/google-gemini/gemini-cli/pull/11815
- Repair action: when a file or folder matches .gitignore or .geminiignore (and the respective respect option is on), the program skips or marks it ignored in the folder structure
- Decision path: readFullStructure now calls `options.fileService?.shouldIgnoreFile(filePath, filterFileOptions)` in a one-line if; the respect flags and ignore matching moved into shouldIgnoreFile/filterFiles.
- Why: After B the rule lives in shouldIgnoreFile/filterFiles; readFullStructure only calls the helper in a one-line if.
- Evidence: `if (
          options.fileService?.shouldIgnoreFile(filePath, filterFileOptions)
        ) {
          continue;`
- Rule: prompt location rule (helper holds the changed rule)
- Your answer: 

## 76. google-gemini/gemini-cli#B13010: suggest **yes** (lean; DeepSeek p=0.68)

- B: https://github.com/google-gemini/gemini-cli/pull/13010
- Repair action: when an MCP server's authProviderType is google_credentials (or service account impersonation), the program attaches the matching credential auth provider to the URL transport
- Decision path: createTransport checks `mcpServerConfig.httpUrl || mcpServerConfig.url` (and the noUrl error checks) and calls createAuthProvider, which tests authProviderType and constructs the provider; createUrlTransport picks HTTP vs SSE.
- Why: createAuthProvider both tests authProviderType and creates the credential provider.
- Evidence: `if (
    mcpServerConfig.authProviderType === AuthProviderType.GOOGLE_CREDENTIALS
  ) {
    return new GoogleCredentialProvider(mcpServerConfig);`
- Rule: R4
- Your answer: 

## 77. google-gemini/gemini-cli#B14456: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/14456
- Repair action: after memory is refreshed, the program updates the chat's system instruction if the chat is initialized (B: shared refreshMemory, now also used by the a2a server's /memory refresh and add)
- Decision path: refreshMemory calls `config.updateSystemInstructionIfInitialized()` unconditionally after reloading; the check is inferred inside that method from its name. CLI refresh calls refreshMemory under `if (config)`; a2a RefreshMemoryCommand calls it unconditionally; AddMemoryCommand calls it after `if (tool)`.
- Why: The 'if initialized' check is inferred from the method name and sits in the method that performs the update.
- Evidence: `await config.updateSystemInstructionIfInitialized();`
- Rule: R5, R4
- Your answer: 

## 78. google-gemini/gemini-cli#B16051: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/google-gemini/gemini-cli/pull/16051
- Repair action: when /terminal-setup runs in a detected VS Code-style terminal without kitty protocol, the program writes Shift+Enter/Ctrl+Enter keybindings to that terminal's keybindings.json
- Decision path: Detection helpers getTerminalProgram/detectTerminal classify the terminal from env vars and parent process name; terminalSetup checks isKittyProtocolEnabled, !terminal and a switch that calls configureX (configureVSCodeStyle).
- Why: terminalSetup holds its own checks (kitty guard, switch on terminal, new antigravity case) and calls the configure implementation; per prompt the calling function's check adds Same function.
- Evidence: `case 'antigravity':
      return configureAntigravity();`
- Rule: prompt Caller-invoking note; R6
- Your answer: 

## 79. google-gemini/gemini-cli#B17311: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/17311
- Repair action: when an MCP server is spawned over stdio, the program sanitizes/redacts the environment passed to the child process (now forcing redaction on and including extension env)
- Decision path: createTransport takes the stdio branch on `mcpServerConfig.command` and calls sanitizeEnvironment with enableEnvironmentVariableRedaction: true; inside sanitizeEnvironment the per-variable redaction checks run against the NEVER_ALLOWED lists B extended.
- Why: sanitizeEnvironment both checks each variable and drops it (function that checks and acts), and createTransport's stdio branch calls it.
- Evidence: `env: sanitizeEnvironment(`
- Rule: R4, R5
- Your answer: 

## 80. google-gemini/gemini-cli#B17570: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/17570
- Repair action: when a model stream ends without a tool call and with finish reason MALFORMED_FUNCTION_CALL or UNEXPECTED_TOOL_CALL, the program throws InvalidStreamError of that type so the stream is retried
- Decision path: Inline checks in the stream-processing method of GeminiChat: !hasToolCall, then finishReason === MALFORMED/UNEXPECTED_TOOL_CALL; the thrown type is consumed by retry code elsewhere.
- Why: The B-changed condition sits inline in the method that throws the retry-triggering error; under R13 the catch/recover site is also Same function.
- Evidence: `if (finishReason === FinishReason.UNEXPECTED_TOOL_CALL) {`
- Rule: R13, S3
- Your answer: 

## 81. google-gemini/gemini-cli#B18470: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: checkPermissions and the tool functions test the validation result in their own if and act inline (push to permission list / return error).
- Evidence: `if (config.validatePathAccess(resolvedPathName, 'read')) {
      if (await fileExists(resolvedPathName)) {`
- Rule: prompt Same-function note; R4
- Your answer: 

## 82. google-gemini/gemini-cli#B20178: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: The rules B changed live in getExcludedTools, which returns a set; the registry function that drops tools only tests membership in that returned set.
- Evidence: `return !possibleNames.some((name) => excludeTools.has(name));`
- Rule: R4; prompt 'do not add Same function when rule lives in helper'
- Your answer: 

## 83. google-gemini/gemini-cli#B20583: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/google-gemini/gemini-cli/pull/20583
- Repair action: when the first dequeued tool is parallelizable (read-only, now also Kind.Agent), the program batches all contiguous parallelizable tools into the active set
- Decision path: _processNextItem: only when !state.isActive, after skipping errored items, tests _isParallelizable(next.tool) and _isParallelizable(peeked.tool) while dequeuing; the rule lives in the new helper _isParallelizable.
- Why: Besides the helper call, _processNextItem holds its own guard (!this.state.isActive) that on its own excludes situations, and the batching is inline there.
- Evidence: `if (!this.state.isActive) {`
- Rule: prompt choosing rules; R4
- Your answer: 

## 84. google-gemini/gemini-cli#B21016: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/21016
- Repair action: when a restart is requested (Google login with browser suppressed, settings restart, 'r' key), the program relaunches via relaunchApp, now waiting for auto-update and ignoring duplicate calls
- Decision path: Callers keep their own ifs (authType === LOGIN_WITH_GOOGLE && isBrowserLaunchSuppressed(), restart handlers) and call relaunchApp; the new update/duplicate guards sit inside relaunchApp (body not shown).
- Why: Callers check inline and call the relaunch implementation, and relaunchApp holds its own guards before relaunching (by name/PR text).
- Evidence: `config.isBrowserLaunchSuppressed()
        ) {
          setExiting(true);
          setTimeout(relaunchApp, 100);`
- Rule: prompt Caller-invoking note; R5
- Your answer: 

## 85. google-gemini/gemini-cli#B21881: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/21881
- Repair action: when a quota error is classified as retryable (RetryableQuotaError with server delay), the retry logic waits and retries; B now classifies delays over 5 minutes as TerminalQuotaError instead.
- Decision path: classifyGoogleError compares the parsed retry delay with MAX_RETRYABLE_DELAY_SECONDS at three sites and returns the error type; retryWithBackoff (not shown, per A's PR text) catches RetryableQuotaError and retries.
- Why: Per R13 the catch-and-retry site that tests the classified error type counts as Same function, though its code is not shown (A's PR text describes it).
- Evidence: `Catch `RetryableQuotaError` and use the `retryDelayMs` from the error`
- Rule: R13, K1
- Your answer: 

## 86. google-gemini/gemini-cli#B22231: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/22231
- Repair action: when an environment variable value matches a secret pattern in NEVER_ALLOWED_VALUE_PATTERNS, the program removes it from the environment passed to a spawned process
- Decision path: sanitizeEnvironment (via sandboxManager.prepareCommand) returns early when redaction is disabled and not strict, else calls shouldRedactEnvironmentVariable per variable, which tests the value patterns B bounded (code read via gh api at merge commit).
- Why: sanitizeEnvironment has its own check (enableEnvironmentVariableRedaction / strict mode) that excludes situations and drops variables inline.
- Evidence: `if (!config.enableEnvironmentVariableRedaction && !isStrictSanitization) {`
- Rule: R4; K1 (gh api)
- Your answer: 

## 87. google-gemini/gemini-cli#B23903: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/23903
- Repair action: when a session is deleted (manually or by expiry cleanup), the program removes its logs, tool outputs, session directory and now subagent session artifacts
- Decision path: No real condition on the cleanup itself: deleteSessionAndArtifacts calls deleteSessionArtifactsAsync and deleteSubagentSessionDirAndArtifactsAsync whenever a sessionId is read; remaining checks are degenerate/safety guards (empty/'.'/'..' ids, path escape, ENOENT).
- Why: The removal is wired into the deleting functions themselves, whose only guards are inline safety checks.
- Evidence: `await fs
      .rm(sessionDir, { recursive: true, force: true })`
- Rule: S6; R4
- Your answer: 

## 88. google-gemini/gemini-cli#B25057: suggest **yes** (lean; DeepSeek p=0.68)

- B: https://github.com/google-gemini/gemini-cli/pull/25057
- Repair action: when a Google API error is 429/499/503 (503 now routed through detailed analysis), the program classifies it as RetryableQuotaError carrying the server retryDelay so the backoff retries with it
- Decision path: classifyGoogleError checks status codes, details, RetryInfo/QuotaFailure/ErrorInfo and message patterns and returns an error type; retry code elsewhere acts on the type.
- Why: Under R13 the error-classification layer is paired with Same function for the catch-and-retry site, whose instanceof check separates retryable from terminal errors.
- Evidence: `return new RetryableQuotaError(errorMessage, googleApiError);`
- Rule: R13
- Your answer: 

## 89. google-gemini/gemini-cli#B27377: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/27377
- Repair action: when an allowlist is defined (now including an empty one) and the MCP server is not in it, the program blocks the server (status Blocked / not loaded)
- Decision path: canLoadServer computes allowed:false with blockType 'allowlist' when config.allowedList !== undefined and not found; callers such as getServerStatus test loadResult.allowed and act; B also passes consolidated lists into it.
- Why: The B-changed rule lives in canLoadServer; callers only test its result (if !loadResult.allowed) with no check of their own that excludes situations.
- Evidence: `if (!loadResult.allowed) {`
- Rule: prompt choosing rules; R4
- Your answer: 

## 90. google-gemini/gemini-cli#B27767: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/google-gemini/gemini-cli/pull/27767
- Repair action: when a resolved skill source or destination path escapes its allowed root, the program rejects the install/link (throws) or uninstall (returns null)
- Decision path: installSkill/linkSkill/uninstallSkill compute path.relative and test isPathTraversal/isInvalidSubpath in their own ifs; installSkill's source check additionally runs only when tempDirToClean is set.
- Why: The ifs at the action sites throw inline, and installSkill has its own guard (tempDirToClean) that excludes local-path installs from the source check.
- Evidence: `if (tempDirToClean) {
      const resolvedTemp = path.resolve(tempDirToClean);`
- Rule: R4; prompt choosing rules
- Your answer: 

## 91. google-gemini/gemini-cli#B29506: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/google-gemini/gemini-cli/pull/29506
- Repair action: when an allowed shell command contains redirection and the matching rule does not allow redirection (new in B: always for command-prefix rules, even in AUTO_EDIT/YOLO, and using the sub-command's own rule), the program downgrades ALLOW to ASK_USER
- Decision path: The shell-check method calls the predicate helper shouldDowngradeForRedirection(command, allowRedirection, rule) and, if true, tests `aggregateDecision === ALLOW` before downgrading; the helper tests allowRedirection, hasRedirection(command), rule.argsPattern and the approval mode; allowRedirection comes from the matched rule (set when the user saves an 'always allow').
- Why: The shell-check method tests the helper's result together with its own ALLOW check and performs the downgrade, and B changed these call sites.
- Evidence: `if (this.shouldDowngradeForRedirection(command, allowRedirection, rule)) { if (aggregateDecision === PolicyDecision.ALLOW) {`
- Rule: Prompt (action site testing helper result), R4
- Your answer: 

## 92. google-gemini/gemini-cli#B29905: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/29905
- Repair action: when the CLI exits or gets SIGTERM/SIGINT, the program synchronously writes a terminal-mode reset sequence (now also re-enabling auto-wrap)
- Decision path: detectCapabilities registers cleanupTerminalOnExit on exit/SIGTERM/SIGINT only for TTY stdin/stdout; cleanupTerminalOnExit itself has only a defensive fd check choosing sync write vs fallback.
- Why: cleanupTerminalOnExit has no real condition (only a defensive fd check); the trigger is wired where it is installed.
- Evidence: `if (process.stdout?.fd !== undefined) {`
- Rule: S6; prompt defensive-check exclusion
- Your answer: 

## 93. google-gemini/gemini-cli#B30183: suggest **no** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/30183
- Repair action: when a positive finite request timeout is configured (env var, model.requestTimeoutMs, or experiment flag), the program applies it as the global fetch headers/body timeout
- Decision path: getRequestTimeoutMs (helper) checks env, setting and flag (> 0) and returns ms or undefined; the Config constructor (and refreshAuth) tests !== undefined and calls updateGlobalFetchTimeouts.
- Why: The rule B changed lives in getRequestTimeoutMs; the caller only tests its result for undefined before calling the action function.
- Evidence: `if (initialRequestTimeoutMs !== undefined) {
      updateGlobalFetchTimeouts(initialRequestTimeoutMs);`
- Rule: prompt choosing rules; R4
- Your answer: 

## 94. google-gemini/gemini-cli#B4622: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/4622
- Repair action: when browser launch is suppressed (NO_BROWSER or no usable browser environment), the program uses the manual user-code auth flow instead of opening a browser
- Decision path: B moves `getNoBrowser() || !shouldAttemptBrowserLaunch()` into Config.isBrowserLaunchSuppressed(); getOauthClient tests it in its own if and runs the user-code loop inline; callers in main/useAuthCommand add their own authType === LOGIN_WITH_GOOGLE checks.
- Why: getOauthClient only tests config.isBrowserLaunchSuppressed() in a one-line if; B moved the condition into that helper, and the auth-type checks sit in the callers, not in this function. [re-checked under R20]
- Evidence: `if (config.isBrowserLaunchSuppressed()) {
    let success = false;`
- Rule: R20
- Your answer: 

## 95. google-gemini/gemini-cli#B5792: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/5792
- Repair action: when the CLI quits via the quit command, the program runs all registered cleanup functions (now awaiting async ones such as IDE disconnect) before exiting
- Decision path: The 'quit' case in useSlashCommandProcessor calls runExitCleanup (separate function) before process.exit; runExitCleanup itself loops over all cleanups unconditionally.
- Why: The deciding check (case 'quit') sits in the calling function that invokes the cleanup implementation, which per prompt adds Same function.
- Evidence: `case 'quit':
  setQuittingMessages(result.messages);
  setTimeout(async () => {
    await runExitCleanup();`
- Rule: prompt Caller-invoking note; S6
- Your answer: 

## 96. google-gemini/gemini-cli#B6177: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/6177
- Repair action: when the CLI's cwd is not inside any IDE workspace folder (or the workspace path env is missing/empty), the program marks IDE integration disconnected and aborts connecting
- Decision path: Static IdeClient.validateWorkspacePath (helper) returns {isValid, error} from the env value split on ':' and isSubpath; connect tests !isValid and calls setState(Disconnected) and returns.
- Why: After B, validateWorkspacePath returns the decision and connect only tests !isValid in a one-line if with no check of its own; the path rules B changed live in the helper. [re-checked under R20]
- Evidence: `if (!isValid) {
      this.setState(IDEConnectionStatus.Disconnected, error, true);
      return;`
- Rule: R20
- Your answer: 

## 97. google-gemini/gemini-cli#B7634: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/7634
- Repair action: when a request hits persistent 429/quota errors, the program falls back to the Flash model (retry or stop according to the handler's intent) instead of auto-running Flash on the current prompt
- Decision path: retryWithBackoff calls onPersistent429Callback (guard `if (!currentAttemptModel) return null`), which calls the new centralized handleFallback (body not shown); it invokes the UI fallbackHandler (checks isInFallbackMode, OAuth authType, isProQuotaExceededError/isGenericQuotaExceededError) and applies the returned intent ('retry' / 'stop' / 'auth').
- Why: handleFallback both tests the returned intent and performs the fallback (setFallbackMode, retry/stop), per the PR text, and the UI handler checks and performs its own dialog/flag part inline.
- Evidence: `if (config.isInFallbackMode()) {
        return null;`
- Rule: R4; R5/K1 (handler.ts body not shown; PR text describes it)
- Your answer: 

## 98. google-gemini/gemini-cli#B8366: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/8366
- Repair action: when the model is thinking-supported (gemini-2.5 or now 'auto'), the program sets thinkingConfig with includeThoughts and an explicit thinkingBudget
- Decision path: startChat tests isThinkingSupported(model) in a one-line if and sets config.thinkingConfig; the rule B changed (adding 'auto') lives in the helper.
- Why: startChat only calls the helper in a one-line if and has no check of its own; the changed rule lives in isThinkingSupported.
- Evidence: `if (isThinkingSupported(model)) {`
- Rule: prompt choosing rules
- Your answer: 

## 99. google-gemini/gemini-cli#B8570: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/8570
- Repair action: when a citation event arrives and showCitations is not explicitly configured, the program now shows the citation by default (adds an INFO history item)
- Decision path: handleCitationEvent returns early on !showCitations(settings); the changed rule (default true instead of tier check) lives in the helper showCitations.
- Why: handleCitationEvent only tests the helper in a one-line guard; the rule B changed is inside showCitations.
- Evidence: `if (!showCitations(settings)) {
        return;`
- Rule: prompt choosing rules
- Your answer: 

## 100. openai/codex#B22482: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/openai/codex/pull/22482
- Repair action: when the submission loop exits because the channel closed without an explicit Op::Shutdown, the program runs session runtime teardown (abort tasks, terminate processes, shut down MCP) and emits thread-stop lifecycle
- Decision path: submission_loop sets shutdown_received when Op::Shutdown exits the loop; after the loop `if !shutdown_received` calls shutdown_session_runtime and emit_thread_stop_lifecycle.
- Why: The B-added check sits in submission_loop, which calls the teardown implementation; per prompt the calling function's check adds Same function.
- Evidence: `if !shutdown_received {
        shutdown_session_runtime(&sess).await;`
- Rule: prompt Caller-invoking note; R6
- Your answer: 

## 101. openai/codex#B22489: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/openai/codex/pull/22489
- Repair action: when a dynamic tool has defer_loading set, the program keeps it out of the model-visible tool specs (now via ToolExposure::Deferred)
- Decision path: DynamicToolHandler::new sets exposure Deferred from tool.defer_loading at creation; the registry builder/spec plan push specs only for handlers whose exposure() == Direct (seen via gh pr diff).
- Why: The spec-omission sites test handler.exposure() == Direct inline where they push or skip the spec (gh pr diff).
- Evidence: `&& handler.exposure() == ToolExposure::Direct
            && let Some(spec) = handler.spec()`
- Rule: R16; K1 (gh pr diff)
- Your answer: 

## 102. openai/codex#B34385: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/openai/codex/pull/34385
- Repair action: when a response item carries an inline base64 data URL of the matching media type (image/ and now audio/), the program subtracts the base64 payload bytes from the token estimate and adds a per-item estimate
- Decision path: parse_base64_data_url (helper returning Option payload) checks data: scheme, the media-type prefix and the base64 marker; the new audio_data_url_estimate_adjustment matches InputAudio content items and tests the helper result with `if let Some(..)` before accumulating; estimate_response_item_model_visible_bytes calls the adjustment unconditionally.
- Why: The new audio adjustment function performs the subtraction/replacement accumulation and has its own checks (InputAudio content-item match and the if-let on the parse helper's result).
- Evidence: `if let Some(payload_len) = parse_base64_audio_data_url(audio_url).map(str::len) {`
- Rule: prompt Same-function definition; R4
- Your answer: 

## 103. openai/codex#B39285: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/openai/codex/pull/39285
- Repair action: when building a file-change approval request, the program recovers the FileChange item's changes from buffered ItemStarted/ItemCompleted notifications or historical turns of the matching turn
- Decision path: The free function file_change_changes (extracted by B and reused for active-thread and replay paths) filters notifications by event kind and turn_id_matches, then find_map(file_change_item_changes(item, item_id)) looks up the item; all checks are inline in the function that performs the recovery.
- Why: file_change_changes both checks (event kind, turn match, item lookup) and returns the recovered changes, so the decision sits in the function that performs the recovery.
- Evidence: `turn_id_matches(turn_id, candidate_turn_id).then_some(item)`
- Rule: R4; prompt Step 2 (rule inline in action function)
- Your answer: 

## 104. openai/codex#B42609: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/openai/codex/pull/42609
- Repair action: when the configured interrupt key is pressed while a task is running (no modal/popup, not an agent-command Esc, not vim insert escape), the program interrupts the running turn
- Decision path: should_interrupt_running_task (predicate helper; B removed its `status_widget().is_some()` term) is tested in handle_key_event's own `if`, which B rewrote from `should_interrupt... && let Some(status)` to an if whose body interrupts via the status row or app_event_tx.
- Why: handle_key_event performs the interrupt and tests the predicate's result in its own if, which B changed by dropping the status-row requirement from that guard.
- Evidence: `if self.should_interrupt_running_task(key_event) {
                if let Some(status) = &self.status {`
- Rule: prompt Separate-predicate note (action site tests result in its own if); R4
- Your answer: 

## 105. openai/codex#B46072: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/openai/codex/pull/46072
- Repair action: when a message or tool output contains an image content item, the program replaces its raw size with an image token estimate (now also for file-backed images instead of 0)
- Decision path: The estimate functions match ContentItem::InputImage and call estimate_image_reference_bytes, which matches Inline vs File and the detail level and returns the corresponding estimate.
- Why: estimate_image_reference_bytes both decides by reference kind/detail and produces the estimate itself, so the check sits with the action.
- Evidence: `ImageReference::File { .. } if detail == Some(ImageDetail::Original) => {`
- Rule: R4
- Your answer: 

## 106. openai/codex#B61581: suggest **no** (lean; DeepSeek p=0.72)

- B: https://github.com/openai/codex/pull/61581
- Repair action: when a turn is interrupted (and, after B, when a turn ends because of an automatic rollout stop such as SessionBudgetExceeded), the program records a model-visible interrupted-turn marker in history and flushes it
- Decision path: handle_task_abort guards with `if reason == TurnAbortReason::Interrupted` before calling record_interrupted_turn_history; on_task_finished computes stop_cause with `.filter(is_automatic_rollout_stop)` and calls it only `if let Some(cause)`; inside, interrupted_turn_history_marker returns None when the config-derived marker is Disabled.
- Why: The shown guards sit in callers that invoke record_interrupted_turn_history (Caller invoking), and inside it the recording only tests the marker helper's result, so no shown function both checks with its own condition and performs the recording. [re-checked under R20]
- Evidence: `if let Some(cause) = &stop_cause {
    self.record_interrupted_turn_history(&turn_context, Some(cause))`
- Rule: R20
- Your answer: 

## 107. openai/codex#B63710: suggest **no** (lean; DeepSeek p=0.67)

- B: https://github.com/openai/codex/pull/63710
- Repair action: when the terminal is Windows Terminal (now also Ghostty via TERM=xterm-ghostty) and FORCE_COLOR is not set, the program promotes the detected ANSI-16 color level to truecolor for rendering.
- Decision path: ansi_color_level and color_level_for_terminal in terminal-detection test TERM/WT_SESSION/terminal name/FORCE_COLOR and return the chosen level; current_diff_render_style_context maps the returned level with no check of its own.
- Why: The checking functions only return the chosen color level; the renderer that uses the level has no check of its own.
- Evidence: `let color_level = match codex_terminal_detection::terminal_color_level() {`
- Rule: prompt 'function that only returns the chosen value', R4
- Your answer: 

## 108. Kilo-Org/kilocode#B11133: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/Kilo-Org/kilocode/pull/11133
- Repair action: when a permission.asked SSE event carries a directory, the program records that request's directory (now in the shared KiloConnectionService) so later permission replies are routed to the owning backend instance
- Decision path: In KiloConnectionService the sse.onEvent callback (stale-client guard) calls handlePermissionEvent unconditionally, which tests `event.type === "permission.asked" && directory` and then calls the one-line recordPermissionDirectory setter.
- Why: The event-kind check sits in handlePermissionEvent, which performs the recording right under its own if (via a trivial map setter).
- Evidence: `if (event.type === "permission.asked" && directory) {
      this.recordPermissionDirectory(event.properties.id, directory)`
- Rule: R4, R6
- Your answer: 

## 109. Kilo-Org/kilocode#B13647: suggest **yes** (sure; DeepSeek p=0.52)

- B: https://github.com/Kilo-Org/kilocode/pull/13647
- Repair action: when a question reply or reject fails with a not-found error, the program recovers the question's current directory and retries the reply/reject there
- Decision path: In the catch block of handleQuestionReply/handleQuestionReject: `isNotFoundError(error, true) ? await recover(...)` (the helper moved to not-found.ts), then `route?.kind === "retry" && route.dir !== dir` before retrying.
- Why: The handler's catch block tests the helper's result and the route itself and performs the retry inline.
- Evidence: `const route = isNotFoundError(error, true) ? await recover(ctx, requestID) : undefined`
- Rule: R4
- Your answer: 

## 110. Kilo-Org/kilocode#B14706: suggest **yes** (sure; DeepSeek p=0.38)

- B: https://github.com/Kilo-Org/kilocode/pull/14706
- Repair action: when an ignore pattern is a bare directory name (no slash, no glob magic), the program expands it into anchored prune globs (x/**, **/x, **/x/**) so glob/watcher engines skip the directory (B moved this into FileIgnore.globs() and reused it in the scanner and watcher)
- Decision path: Inside FileIgnore.globs(): `if (pattern.includes("/") || MAGIC.test(pattern)) continue` before adding the expanded globs; discovery(), watcherIgnoreGlobs() and scanDirectory call globs() unconditionally.
- Why: globs() both holds the bare-name check and performs the expansion right after it.
- Evidence: `if (pattern.includes("/") || MAGIC.test(pattern)) {
        continue
      }
      result.add(`${pattern}/**`)`
- Rule: R4
- Your answer: 

## 111. Kilo-Org/kilocode#B9746: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: drainCovered both contains the covered-by-rules check and resolves the pending entries, so the decision sits in the function performing the action (body read via gh api).
- Evidence: `const allowed = !denied && actions.every((r: Permission.Rule) => r.action === "allow")
      if (!denied && !allowed) continue`
- Rule: R4, R5, K1
- Your answer: 

## 112. QwenLM/qwen-code#B11596: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/11596
- Repair action: when the Responses endpoint rejects a replayed reasoning item id (and, after B, rejects encrypted reasoning content), the program retries the request once with those reasoning items downgraded
- Decision path: connect() classifies a non-2xx response onto the error (`err.reasoningIdRejection = parseReasoningIdRejection(...)`, `err.encryptedReasoningRejected = isEncryptedReasoningRejection(status, body)` - status 400 and error code invalid_encrypted_content); connectWithReasoningReplayRecovery catches, calls buildReasoningReplayRetry (reads those error fields, returns undefined when nothing would change) and `if (!retryRequest) throw error;` before reconnecting once.
- Why: The catch-and-recover site connectWithReasoningReplayRecovery tests the retry decision in its own if and performs the single retry.
- Evidence: `retryRequest = this.buildReasoningReplayRetry(apiRequest, error);
      if (!retryRequest) throw error;`
- Rule: R13, R4
- Your answer: 

## 113. QwenLM/qwen-code#B12972: suggest **yes** (sure; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/12972
- Repair action: when a protocol integer (attestation protocolVersion/epoch, and after B the worker ready record, provision seed and request protocolVersion) is not an exact integer of the required value, the program rejects the response or record with a protocol error
- Decision path: requiredPositiveLong: `Long value = BrokerValues.exactLong(response.get(field)); if (value == null || value <= 0) throw protocol(...)`; requireProtocol: `if (!Long.valueOf(2L).equals(BrokerValues.exactLong(...))) throw`; exactLong returns null unless exactInteger accepts the parsed type (Integer/Long/BigInteger/integral BigDecimal) and the value fits in a long.
- Why: requiredPositiveLong and requireProtocol test the helper result and throw the protocol error in the same if.
- Evidence: `if (value == null || value <= 0) {
            throw protocol("Managed Runtime attestation response is invalid.");`
- Rule: R4
- Your answer: 

## 114. QwenLM/qwen-code#B14603: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/14603
- Repair action: when a channel wake turn was interrupted (has a prior attempt and is still pending), the program settles its parked runtime work and the channel wake instead of leaving the Session wedged
- Decision path: settleInterruptedChannelWake itself checks turn.source === CHANNEL_INPUT_SOURCE and session.channels before settling; B's new caller wakeAftermath finds a pending channel input for the turn and checks wakeHasPriorAttempt before calling it.
- Why: settleInterruptedChannelWake both checks the channel source and performs the settlement; wakeAftermath also holds its own guards around the call.
- Evidence: `if (turn.source !== CHANNEL_INPUT_SOURCE || !session.channels) return false;`
- Rule: R4
- Your answer: 

## 115. QwenLM/qwen-code#B14777: suggest **yes** (sure; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/14777
- Repair action: when a pull_request_review event is not an approval or its PR is not open, the workflow skips the scope and gate jobs so no runner is taken
- Decision path: The job-level if of scope and of gate (each written in the job itself) tests the event name, review state and pull_request.state; B added the state == 'open' clause.
- Why: The skip condition is the job's own if, inline at the job it skips.
- Evidence: `if: "${{ github.event_name != 'pull_request_review' || (github.event.review.state == 'approved' && github.event.pull_request.state == 'open') }}"`
- Rule: taxonomy 1 (workflow step)
- Your answer: 

## 116. QwenLM/qwen-code#B2423: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/2423
- Repair action: when writing a new file and no default file encoding is configured, the program auto-detects whether to write a UTF-8 BOM via needsUtf8Bom (BOM for some extensions on non-UTF-8 Windows) instead of always writing UTF-8 without BOM
- Decision path: EditToolInvocation/WriteFile inline test the configured userEncoding (UTF8_BOM -> true; undefined -> needsUtf8Bom(file_path)); needsUtf8Bom checks the extension and os.platform() === 'win32' with a non-UTF-8 system encoding; the result is passed as bom to writeTextFile, which writes the BOM.
- Why: The tool's write code holds its own if/else on the configured encoding that B changed, right where useBOM is set for the write.
- Evidence: `if (userEncoding === FileEncoding.UTF8_BOM) { useBOM = true; } else if (userEncoding === undefined) { useBOM = needsUtf8Bom(this.params.file_path);`
- Rule: R4
- Your answer: 

## 117. QwenLM/qwen-code#B3692: suggest **yes** (sure; DeepSeek p=0.65)

- B: https://github.com/QwenLM/qwen-code/pull/3692
- Repair action: when a physical JSONL line fails to parse as one JSON value (e.g. `}{`-glued records), the program recovers the concatenated top-level objects with a brace-depth scanner instead of dropping the line
- Decision path: parseLineTolerant tries JSON.parse and, in its catch block, calls _recoverObjectsFromLine; B exported it and routed countSessionMessages and readLastRecordUuid through it.
- Why: The parse-failure check (try/catch) sits in parseLineTolerant, which runs the recovery in its catch block.
- Evidence: `} catch { const fragments = _recoverObjectsFromLine<T>(line);`
- Rule: R4
- Your answer: 

## 118. QwenLM/qwen-code#B3735: suggest **yes** (sure; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: compress holds the threshold and failed-attempt gates and performs the summarization.
- Evidence: `if (originalTokenCount < threshold * contextLimit) {`
- Rule: R4
- Your answer: 

## 119. QwenLM/qwen-code#B5914: suggest **yes** (sure; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/5914
- Repair action: when a source slug fails the slug regex, the program reports the placeholder file label sources/<invalid>/... instead of interpolating the raw slug into the reported path
- Decision path: B's getSourceValidationFile / getSourcePermissionsValidationFile call assertValidSourceSlug in a try and return the placeholder in the catch; validateSource and validateSourcePermissions use the returned label.
- Why: The same small function runs the slug check (try/catch) and returns the placeholder label.
- Evidence: `try { assertValidSourceSlug(sourceSlug); return `sources/${sourceSlug}/permissions.json`; } catch { return 'sources/<invalid>/permissions.json';`
- Rule: R4
- Your answer: 

## 120. QwenLM/qwen-code#B6033: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/6033
- Repair action: when tagged-thinking parsing is enabled for the response (now for DashScope glm-* effective models), the program converts <think> content into thought parts and keeps provider reasoning only if no tagged thought was produced
- Decision path: convertOpenAITextToParts tests requestContext.responseParsingOptions?.taggedThinkingTags and then calls taggedThinkingParser.parse or parseTaggedThinkingText; the options come from provider.getResponseParsingOptions(effectiveModel) (isGlmModel) set in createRequestContext.
- Why: convertOpenAITextToParts holds the taggedThinkingTags check and performs the conversion.
- Evidence: `if (!requestContext.responseParsingOptions?.taggedThinkingTags) {
    return text ? [{ text }] : [];`
- Rule: R4
- Your answer: 

## 121. QwenLM/qwen-code#B6044: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/6044
- Repair action: when a deletion key is pressed in a search box (now also the Settings dialog's search box), the program removes the last whole grapheme cluster from the query
- Decision path: In the new SettingsDialog key handler, focusZone === 'search' and then the else-if chain test isDeletionKey(key) before calling setSearchQuery(q => removeLastGrapheme(q)); B exported both helpers for this call site.
- Why: The key handler holds its own guards (search zone focused, deletion key) right where it applies removeLastGrapheme.
- Evidence: `} else if (isDeletionKey(key)) { ... setSearchQuery((q) => removeLastGrapheme(q));`
- Rule: S4 (new call site), R4
- Your answer: 

## 122. QwenLM/qwen-code#B6216: suggest **yes** (sure; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/6216
- Repair action: when a shell command runs on Windows with PowerShell (and, after B, cmd.exe), the program prefixes the command with a statement that forces UTF-8 output
- Decision path: applyUtf8Prefix itself checks os.platform() !== 'win32' and switches on the shell type before returning the prefixed command; execute paths call it unconditionally.
- Why: applyUtf8Prefix both checks platform and shell and performs the prefixing.
- Evidence: `if (os.platform() !== 'win32') return command; switch (shell) { case 'powershell': ... case 'cmd': return `${CHCP} 65001 >nul 2>nul & ${command}`;`
- Rule: R4
- Your answer: 

## 123. QwenLM/qwen-code#B6370: suggest **yes** (sure; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: readTextFile holds the fallback check and performs the fallback read (gh).
- Evidence: `if (shouldTryLocalReadFallback && fallbackPath) {`
- Rule: K1 (gh api), R4
- Your answer: 

## 124. QwenLM/qwen-code#B8763: suggest **yes** (sure; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/8763
- Repair action: when an environment key is on the loader/project-env denylist, the program scrubs it from inherited env or rejects it from project .env (B extends the denylist with numbered GIT_CONFIG_KEY/VALUE patterns and makes the process.env scrub reference-counted)
- Decision path: scrubInheritedLoaderEnv loops over keys and deletes those for which isLoaderEnvKey is true; runQwenServeImpl calls it on baseEnv under `if (process.env['DEV'] !== 'true')` and calls acquireInheritedLoaderEnvScrub for process.env; isHardcodedProjectEnvExclusion tests the hardcoded set and B's new regex pattern list.
- Why: scrubInheritedLoaderEnv itself tests each key and deletes it.
- Evidence: `if (isLoaderEnvKey(key)) {
      const value = env[key];
      ...
      delete env[key];`
- Rule: R4
- Your answer: 

## 125. aaif-goose/goose#B11339: suggest **yes** (sure; DeepSeek p=0.38)

- B: https://github.com/aaif-goose/goose/pull/11339
- Repair action: when a default builtin extension is explicitly disabled in config, the program skips loading it at session start
- Decision path: selected_builtin_extensions checks `configured_enabled_state(config, builtin) != Some(false)` for builtins in the `defaults` list and pushes the rest; whether a builtin is in `defaults` (checked) or `explicit` (never checked) is decided upstream by AcpBuiltinSelection::from_requested, which `goose acp` run() now uses.
- Why: selected_builtin_extensions both holds the enabled-state check and pushes or skips the builtin.
- Evidence: `if configured_enabled_state(config, builtin) != Some(false) {
            push_or_replace_extension(`
- Rule: R4
- Your answer: 

## 126. aaif-goose/goose#B4656: suggest **yes** (sure; DeepSeek p=0.32)

- B: https://github.com/aaif-goose/goose/pull/4656
- Repair action: when the provider reports a context-length error (now also a RequestFailed whose message looks like one), the program compacts the conversation and continues
- Decision path: In reply_internal the match arms `Err(ProviderError::ContextLengthExceeded(..))` and `Err(ProviderError::RequestFailed(..))` with `if Self::is_context_limit_error(&error_msg)` decide, then call handle_context_limit_error which runs the compaction.
- Why: The error arms and the is_context_limit_error test sit in reply_internal, which calls the compaction implementation and applies its result (replaces messages, yields events, continues).
- Evidence: `if Self::is_context_limit_error(&error_msg) {`
- Rule: prompt: check in the calling function adds Same function
- Your answer: 

## 127. aaif-goose/goose#B7766: suggest **no** (sure; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/7766
- Repair action: when a keyring error looks like a keyring availability problem, the program falls back to file storage for secrets
- Decision path: handle_keyring_fallback_error has a one-line `if self.is_keyring_availability_error(...)`; the rule B changed (lowercased substring list) lives in the predicate is_keyring_availability_error.
- Why: The action function only calls the predicate in an unchanged one-line if; B changed only the helper body.
- Evidence: `if self.is_keyring_availability_error(&keyring_err.to_string()) {`
- Rule: prompt location rule (helper holds the changed rule)
- Your answer: 

## 128. anomalyco/opencode#B2075: suggest **yes** (sure; DeepSeek p=0.38)

- B: https://github.com/anomalyco/opencode/pull/2075
- Repair action: when a log attribute value is an error (now also a non-nil interface value), the program converts it to a string before sending
- Decision path: Handle calls sanitizeValue for every attribute unconditionally; sanitizeValue checks the value type (error, interface kind) and returns the converted value.
- Why: sanitizeValue both checks the value type and performs the conversion.
- Evidence: `if err, ok := val.(error); ok {
		return err.Error()`
- Rule: R4
- Your answer: 

## 129. anomalyco/opencode#B25721: suggest **yes** (sure; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/25721
- Repair action: when an Azure SDK object offers the responses API and completion URLs are not requested, the program builds the model with sdk.responses(modelID) (B adds fallbacks to messages/chat/languageModel for SDKs such as Anthropic-on-Azure)
- Decision path: selectAzureLanguageModel tests `useChat && sdk.chat`, then `if (sdk.responses)` and calls sdk.responses itself; getModel calls it unconditionally with `Boolean(options?.["useCompletionUrls"])`.
- Why: selectAzureLanguageModel both tests the SDK shape and the useChat flag and itself calls sdk.responses, so the check and action share a function.
- Evidence: `if (sdk.responses) return sdk.responses(modelID)`
- Rule: R4
- Your answer: 

## 130. anomalyco/opencode#B65969: suggest **yes** (sure; DeepSeek p=0.33)

- B: https://github.com/anomalyco/opencode/pull/65969
- Repair action: when a session's browser was taken by another window and the person comes back (or the other window lets go), the program re-registers (reattaches) the session's browser here
- Decision path: wake() now skips blocked sessions unless `phase.reason === "replaced" ? takes : created`; callers dispatch session.wake with a takes flag, and the session.released case (dispatched when the new predicate sessionReplaced holds) calls wake with takes=true.
- Why: wake both tests the takes flag and phase and performs the re-registration (gh pr diff, K1).
- Evidence: `if (phase.status === "blocked" && !(phase.reason === "replaced" ? takes : created)) return { state, effects: [] }`
- Rule: R4, R7, K1
- Your answer: 

## 131. anomalyco/opencode#B7251: suggest **yes** (sure; DeepSeek p=0.73)

- B: https://github.com/anomalyco/opencode/pull/7251
- Repair action: when the theme background is transparent and no selectedListItemText is set, the program picks black or white text by the luminance of the background behind the selected item (B: the actual bg passed in, applied to permission prompt options)
- Decision path: selectedForeground: `if (theme._hasSelectedListItemText) return ...`, `if (theme.background.a === 0)` compute contrast from `bg ?? theme.primary`. The permission Prompt (new call site in B) calls it only for the selected option: `option === store.selected ? selectedForeground(theme, theme.warning) : theme.textMuted`.
- Why: selectedForeground both tests the theme fields and computes the contrasting colour it returns.
- Evidence: `if (theme.background.a === 0) {
    const targetColor = bg ?? theme.primary`
- Rule: R4
- Your answer: 

## 132. charmbracelet/crush#B3535: suggest **yes** (sure; DeepSeek p=0.57)

- B: https://github.com/charmbracelet/crush/pull/3535
- Repair action: when the chat's follow flag is set and new (or child-session) messages arrive, the program scrolls the chat to the bottom, selects the last item and restarts paused animations (B moves this into ScrollToBottomAndSelectLast).
- Decision path: The inline `if m.chat.Follow()` in updateSessionMessage and handleChildSessionMessage decides whether ScrollToBottomAndSelectLast is called; Follow() is a plain getter of the follow flag. B also adds a ctrl+end key case and a follow re-anchor in Draw.
- Why: The follow check sits inline in updateSessionMessage/handleChildSessionMessage right before the scroll action call.
- Evidence: `if m.chat.Follow() {
		if cmd := m.chat.ScrollToBottomAndSelectLast(); cmd != nil {`
- Rule: S3, R4
- Your answer: 

## 133. google-gemini/gemini-cli#B11642: suggest **yes** (sure; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/11642
- Repair action: when a directory path starts with %userprofile% or is ~ / ~/..., the program replaces the prefix with the home directory and normalizes the path.
- Decision path: The prefix checks are inside expandHomeDir, which also performs the expansion; B moves it to directoryUtils and reuses it from permissionsCommand, whose only guard is an empty-input check.
- Why: expandHomeDir both tests the prefixes and performs the expansion.
- Evidence: `if (p.toLowerCase().startsWith('%userprofile%')) {
    expandedPath = os.homedir() + ...`
- Rule: R4
- Your answer: 

## 134. google-gemini/gemini-cli#B15006: suggest **yes** (sure; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/15006
- Repair action: when a shell command is chained, the program requires every sub-command to be allowed before auto-approving it (now also in the policy engine's ALLOW rules)
- Decision path: PolicyEngine.check now tests `SHELL_TOOL_NAMES.includes(toolCall.name) && rule.decision === PolicyDecision.ALLOW` and `if (command)`, then splits the command and checks each sub-command; isShellInvocationAllowlisted (moved) parses segments and matches each against allowlist patterns.
- Why: B's new check sits inline in PolicyEngine.check, which also runs the per-sub-command verification.
- Evidence: `if (
          toolCall.name &&
          SHELL_TOOL_NAMES.includes(toolCall.name) &&
          rule.decision === PolicyDecision.ALLOW`
- Rule: prompt location definition 1
- Your answer: 

## 135. google-gemini/gemini-cli#B15679: suggest **yes** (sure; DeepSeek p=0.67)

- B: https://github.com/google-gemini/gemini-cli/pull/15679
- Repair action: in non-interactive mode, when the auth type is missing, mismatches the enforced type or fails validation, the program reports the error (as JSON when output is JSON) and exits
- Decision path: validateNonInteractiveAuth checks enforcedType mismatch, `!effectiveAuthType`, and validateAuthMethod's error, then its catch outputs JSON or text; B's new sandbox path calls it only when `!partialConfig.isInteractive()`.
- Why: validateNonInteractiveAuth both holds the auth checks and performs the error reporting in its catch.
- Evidence: `if (nonInteractiveConfig.getOutputFormat() === OutputFormat.JSON) {
      handleError(`
- Rule: R4
- Your answer: 

## 136. google-gemini/gemini-cli#B24282: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/24282
- Repair action: when a deprecated experimental setting is present, the program records it as deprecated and migrates it to its new settings path (in memory only for read-only system scopes)
- Decision path: The inner migrateExperimental closure tests `old !== undefined` (B changed it from truthiness) and then pushes to foundDeprecated and calls migrateFn; B added a new migrateExperimental('plan', ...) call, whose callback only migrates if general.plan.enabled is undefined.
- Why: migrateExperimental itself holds the changed check and records the deprecated key and sets modified, i.e. it performs part of the repair.
- Evidence: `if (old !== undefined) {
        foundDeprecated?.push(`experimental.${oldKey}`);`
- Rule: R4
- Your answer: 

## 137. google-gemini/gemini-cli#B24638: suggest **yes** (sure; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/24638
- Repair action: when a sandboxed file operation targets a path outside the workspace and outside the sandbox include directories (now incl. global temp), the program rejects it with an access-denied error
- Decision path: sanitizeAndValidatePath checks workspace containment, then loops over sandboxManager.getOptions().includeDirectories, and throws otherwise; readTextFile/writeTextFile call it unconditionally.
- Why: sanitizeAndValidatePath both evaluates the containment checks and throws the rejection itself.
- Evidence: `throw new Error(
      `Access denied: Path '${filePath}' is outside the workspace and not in allowed paths.`,`
- Rule: R4
- Your answer: 

## 138. openai/codex#B16041: suggest **yes** (sure; DeepSeek p=0.4)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: The Failed check and ignore-mode guards sit in update_mcp_startup_status, which emits the warning.
- Evidence: `if let McpStartupStatus::Failed { error } = &status {
                self.on_warning(error);`
- Rule: R4
- Your answer: 
