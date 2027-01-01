# Review of the merged taxonomy (provisional codes)

For each regression: change **What** or **Why** to another id if you disagree. Category definitions are in `what_table.md` and `why_table.md`.

## W1 Error or warning text changed (20)

_The user sees a different message: it is reworded, reformatted, duplicated or new, or it has lost details such as the provider's error body, error code or source. What the program does is the same._

### r052 · QwenLM/qwen-code#B2368 · group R1

- **What (effect):** When an existing configured project or global context file is empty or whitespace-only, `/memory show --project/--global` previously reported `Project memory is currently empty.` or `Global memory is currently empty.`; after B it instead reports the generic `file not found or is currently empty.` message.
- **Why (cause):** B replaced direct file reads with `findAllExistingMemoryFiles`, which only returns files where `content.trim().length > 0`. Existing empty or whitespace-only files are therefore omitted from its results, so the command’s new no-results branch is reached even though the file exists, although B aimed only to display all configured files.

Provisional: **What W1** Error or warning text changed · **Why Y2** Condition now matches too little

Your decision: What = W1, Why = Y2

### r087 · aaif-goose/goose#B1291 · group R1

- **What (effect):** When an OpenAI-compatible provider returns a 400/404 error body with a numeric error code and type, users lose the provider's explanatory message and type; instead of the prior `Message: Bad thing`, they get only `Unknown error (status 400 Bad Request)`.
- **Why (cause):** B merged `NOT_FOUND` into the `BAD_REQUEST` branch and replaced manual message extraction with `from_value::<OpenAIErrorResponse>(payload)`, whose `code: Option<String>` rejects numeric codes. Deserialization fails, so the fallback generic error is returned even for 400/404 responses B did not intend to change.

Provisional: **What W1** Error or warning text changed · **Why Y2** Condition now matches too little

Your decision: What = W1, Why = Y2

### r209 · openai/codex#B5821 · group R1

- **What (effect):** For Responses API requests to models without verbosity support, such as `gpt-4o`, when no verbosity is configured (`verbosity None`), the program previously omitted the text field and logged no warning; after B it emits a spurious WARN claiming `model_verbosity is set but ignored`.
- **Why (cause):** B replaced the `family == "gpt-5"` check with a `support_verbosity` flag defaulting to false, but its false branch warns unconditionally, dropping the prior `model_verbosity.is_some()` guard. Thus requests with unset verbosity reach the warning although B did not intend to change them.

Provisional: **What W1** Error or warning text changed · **Why Y3** Code runs without a needed check

Your decision: What = W1, Why = Y3

### r005 · Kilo-Org/kilocode#B11249 · group R1

- **What (effect):** When a provider error includes both an error type and a non-rate-limit error code but no message, the chat error card now displays the provider code (`some_provider_error`) instead of the error type (`tokens`) shown before B.
- **Why (cause):** B replaced unwrapError's inline parsing with `detail()`, which checks `if (code) return code` before `return type` when no message is present. This code-first fallback also reaches non-rate-limit errors, so their provider code wins over the type, although B targeted rate-limit formatting.

Provisional: **What W1** Error or warning text changed · **Why Y4** Steps run in a different order

Your decision: What = W1, Why = Y4

### r061 · QwenLM/qwen-code#B4909 · group R1

- **What (effect):** When a GitHub release download fails while fetching release metadata, the error message no longer includes the repository name. It previously began `Failed to download release from owner/repo:` but now surfaces the raw HTTP failure, such as `Request failed with status code 500`, losing the source context.
- **Why (cause):** B narrowed `downloadFromGitHubRelease`'s error wrapping: it moved `fetchReleaseFromGithub` outside the try/catch and now wraps only `downloadFile`. Thus metadata API failures escape the repository-prefixed catch, although B only intended to add archive handling.

Provisional: **What W1** Error or warning text changed · **Why Y5** Error handling changed

Your decision: What = W1, Why = Y5

### r098 · aaif-goose/goose#B5609 · group R1

- **What (effect):** When an Ollama streaming request receives an HTTP 400/404 response containing an OpenAI-style JSON error, G− returned the server's parsed message with code, type and status, e.g. `bad request (code: invalid_request...)`; G+ returns only a generic `Request failed with status: 400 Bad Request`, losing those details.
- **Why (cause):** B's stream change added an early `if !status.is_success()` check calling `map_http_error_to_provider_error(status, None)` inside the retry wrapper, before `handle_status_openai_compat`. This maps every non-success streaming response without its body, so the existing OpenAI error parsing is bypassed for all such responses, not only intended retry cases.

Provisional: **What W1** Error or warning text changed · **Why Y5** Error handling changed

Your decision: What = W1, Why = Y5

### r099 · aaif-goose/goose#B5791 · group R1

- **What (effect):** When HTTP requests fail, error messages returned to users are rewritten: 401/403 authentication errors lose API-key permission guidance and response formatting, while 400/413/429/5xx and other statuses lose default explanations or context payload text, producing altered or empty messages such as `Bad request (400): Custom error`.
- **Why (cause):** B replaced status-specific OpenAI-compatible handling and message formatting with a generic `extract_message` helper and unified `map_http_error_to_provider_error` arms, then routed every non-success response through it. This reaches authentication and bad-request/context-error cases B did not intend to change, not just 404s.

Provisional: **What W1** Error or warning text changed · **Why Y5** Error handling changed

Your decision: What = W1, Why = Y5

### r106 · aaif-goose/goose#B6409 · group R1

- **What (effect):** When a Vertex AI request is rejected for authentication or authorization (401/403), the provider previously included the response body explaining the rejection, e.g. `"invalid_token"`; after B it reports only the HTTP status and omits that explanation.
- **Why (cause):** B extracted request/retry handling into `send_request_with_retry` and rewrote the 401/403 branch to return `Authentication failed with status: {status}` without parsing or including the response body; this shared path now handles all non-streaming auth failures too.

Provisional: **What W1** Error or warning text changed · **Why Y5** Error handling changed

Your decision: What = W1, Why = Y5

### r048 · QwenLM/qwen-code#B16423 · group R1

- **What (effect):** When a workspace-scoped SDK caller installs a config skill from a legacy folder source and the daemon returns an HTTP error, the error no longer includes the workspace route identifier (`POST /workspaces/:workspace/config/skills/install`); it reports only the generic `Skill:` label. Status and body are unchanged.
- **Why (cause):** B replaced `installWorkspaceConfigSkill`'s direct request with delegation to the new `installConfigSkillToPath` helper. Its non-zip legacy-source branch uses generic `Skill` error labeling rather than preserving the workspace-qualified route, so existing folder-source installs also reach the changed path despite B targeting archives.

Provisional: **What W1** Error or warning text changed · **Why Y6** Existing code path rewritten

Your decision: What = W1, Why = Y6

### r155 · google-gemini/gemini-cli#B17813 · group R1

- **What (effect):** In the legacy CoreToolScheduler outside Plan Mode, when a policy deny rule supplies a custom deny_message, the error payload now includes that custom text after the baseline message; previously it contained only `Tool execution denied by policy.`
- **Why (cause):** B moved denial formatting into shared `getPolicyDenialError` and made the legacy scheduler call it with the matched `rule`; its non-Plan branch appends `rule?.denyMessage`, so legacy denials now enter custom-message handling they previously bypassed.

Provisional: **What W1** Error or warning text changed · **Why Y6** Existing code path rewritten

Your decision: What = W1, Why = Y6

### r043 · QwenLM/qwen-code#B1060 · group R1

- **What (effect):** When the grep tool cannot spawn ripgrep, the returned error payload now says `failed to start ripgrep` instead of `Failed to start ripgrep`, so callers, snapshots, or users matching the original wording no longer receive the same message.
- **Why (cause):** B rewrote `performRipgrepSearch` to use `getRipgrepCommand` and changed the spawn-error rejection text from `Failed to start ripgrep` to `failed to start ripgrep`; that handler is reached whenever spawning the selected ripgrep command fails, unrelated to the binary-detection generalization.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r071 · QwenLM/qwen-code#B684 · group R1

- **What (effect):** When creating the credentials directory or writing credentials stalls past the 5-second timeout, callers and logs receive reworded timeout errors: G− reports `'Operation timed out after 5000ms'`, while G+ reports `'File operation timed out after 5000ms'`. Cleanup is still attempted for write timeouts.
- **Why (cause):** B replaced the local `withTimeout` helpers with a shared method taking an `operationType` parameter, and its callers now pass `'File operation'`. Timeouts from `fs.mkdir` and `fs.writeFile` therefore use the new label in `${operationType} timed out after ${timeoutMs}ms`, although B only meant to generalize timeout handling.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r075 · QwenLM/qwen-code#B7528 · group R1

- **What (effect):** When an update check times out, the diagnostic error message changes from `update-notifier fetchInfo timed out after 5000ms` to `update check timed out after 5000ms`, including the dist-tag suffix. Anything matching or reading the old timeout text breaks, though user-facing update status is unchanged.
- **Why (cause):** B rewrote the `UpdateCheckTimeoutError` constructor while removing update-notifier, changing its message to `update check timed out after`. This constructor is reached by every update-check timeout, including existing timeout paths B did not intend to alter.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r086 · aaif-goose/goose#B12710 · group R1

- **What (effect):** When BEDROCK_DISABLE_STREAMING=true and Bedrock rejects a request with a non-context ValidationException, users previously saw a clean message containing only the AWS message; now they see a raw Rust Debug dump of the SDK exception (`ValidationException { message: ... }`).
- **Why (cause):** B changed the existing `converse()` ValidationException arm from formatting `err.message()` to `{:?}` while adding `map_converse_stream_error`; the disabled-streaming path calls `converse()` via `stream_via_converse`, so it reaches this unintended formatting change.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r090 · aaif-goose/goose#B166 · group R2

- **What (effect):** When a dangerous shell command such as `echo rm` is run, the confirmation prompt now uses different wording and punctuation: `command - [bold red]...[/] -` instead of `command: ...`, and is supplied as a Rich markup string rather than a Rich Text object.
- **Why (cause):** B moved shell handling into `goose/utils/shell.py` and rewrote `keep_unsafe_command_prompt` to build an f-string with Rich markup (`[bold red]{command}[/]`) instead of concatenating `Text` objects. `Developer.shell` now delegates to this shared helper, so every dangerous command reaches the altered prompt construction.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r117 · anomalyco/opencode#B1862 · group R3

- **What (effect):** When a permission request is denied or rejected (for example, a subscriber responds `reject`), the rejection error keeps its type and rejection behavior but its message changes from `The user rejected permission to use this functionality` to `The user rejected permission to use this specific tool call. You may try again with different parameters.`
- **Why (cause):** B rewrites the `super(...)` message inside the shared `RejectedError` constructor in `permission/index.ts`, replacing the generic wording with tool-call-specific wording. Because every permission rejection uses this constructor, the unconditional text change affects all rejected requests, not only the new per-agent tool-call permissions B intended to generalize.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r118 · anomalyco/opencode#B1862 · group R4

- **What (effect):** When a bash command is denied by permission configuration, BashTool still blocks it, but the error no longer stays the established exact message; it appends serialized permissions such as `{"*":"deny"}` after `you are not allowed to execute it`. Clients matching the old text lose compatibility.
- **Why (cause):** B switched BashTool to agent-level permissions and changed its deny branch to append `Here is the configuration` plus serialized permissions. This branch also runs for global bash deny, so it alters that established error although B targeted agent-level permissions.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r145 · google-gemini/gemini-cli#B13762 · group R1

- **What (effect):** When an MCP server fails during discovery for a non-authentication reason (e.g. a connect error 'boom'), the user-facing error message now reads "Error during discovery for MCP server 'err-server'" instead of the previous "Error during discovery for server 'err-server'"; the wording is inserted with 'MCP ' and exact message text changes.
- **Why (cause):** B's edit to the catch block in McpClientManager's discovery loop added an isAuthenticationError check and rewrote the emitFeedback message string from "server '" to "MCP server '", so all non-auth discovery errors in that catch now emit the reworded text.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r159 · google-gemini/gemini-cli#B18295 · group R1

- **What (effect):** When a user runs the skills install consent flow (not linking), the prompt now says `will be installing:` where it previously said `will be installed:`. The install consent text is therefore grammatically wrong, while the install destination and other wording remain unchanged.
- **Why (cause):** B added an `isLink` parameter to `skillsConsentString` and replaced fixed install wording with `const action = isLink ? 'Linking' : 'Installing';`, then inserted `action.toLowerCase()` into the sentence. Install callers use the default, so they also receive the dynamically lowercased action word in the past-participle position.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

### r186 · google-gemini/gemini-cli#B28862 · group R1

- **What (effect):** When PTY creation fails with `posix_spawnp failed` and execution falls back to child_process, the emitted warning now says `terminal exhaustion or sandbox restrictions` instead of only `sandbox restrictions`. Users relying on the original exact warning text lose that stable message, although fallback execution still succeeds.
- **Why (cause):** B rewrote the warning string in the PTY-creation-failure catch branch and broadened its condition to include `ENXIO` and `Device not configured`. The existing `posix_spawnp failed` case still enters that branch, so its message changes even though B aimed to cover additional terminal failures.

Provisional: **What W1** Error or warning text changed · **Why Y7** Fixed value or table changed

Your decision: What = W1, Why = Y7

## W2 Failure reported wrongly or hidden (21)

_A failure gets the wrong error type, status, exit code or retry treatment, or it is swallowed and the operation returns an empty or normal result with no error._

### r073 · QwenLM/qwen-code#B7428 · group R1

- **What (effect):** During update checks, network failures carrying `ETIMEDOUT` in the error code or message are now treated as timeouts: warnings and messages say `registry did not respond within 5s` instead of classifying the registry as offline and saying `registry unreachable`.
- **Why (cause):** B added `matchesCode('ETIMEDOUT')` to the timeout branch and removed ETIMEDOUT from `NETWORK_ERROR_CODES`. Because timeout is checked before offline, every ETIMEDOUT error—including ordinary top-level or message-embedded failures—reaches that new branch, not only the child-process timeout case B targeted.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y1** Condition now matches too much

Your decision: What = W2, Why = Y1

### r074 · QwenLM/qwen-code#B7428 · group R2

- **What (effect):** When a global-npm update-check child process is killed by execFile's SIGTERM timeout, the failure is now classified as a registry timeout instead of the previous generic registry error (`killed:true, signal:'SIGTERM'`; G− `'registry'`, G+ `'timeout'`).
- **Why (cause):** B added a broad timeout branch in `classifyUpdateCheckError` that treats any error with `killed === true` and `signal === 'SIGTERM'` as timeout. This catches child-process timeout errors that previously fell through to registry, although B intended to inspect nested fetch causes.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y1** Condition now matches too much

Your decision: What = W2, Why = Y1

### r105 · aaif-goose/goose#B6347 · group R1

- **What (effect):** When a chat completion request returns a non-retryable client error such as HTTP `400`, before B it makes one request and returns `Err(ProviderError::RequestFailed(_))`; after B it retries up to max_retries with backoff, adding duplicate requests and latency and potentially masking the original error.
- **Why (cause):** B extracted retry logic into shared `should_retry`, adding `ProviderError::RequestFailed(_)` to its retryable matches, and changed `with_retry` to use it. This shared helper now also reaches chat completions, so client errors are retried although B targeted model fetching.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y1** Condition now matches too much

Your decision: What = W2, Why = Y1

### r133 · anomalyco/opencode#B68077 · group R1

- **What (effect):** When one of several parallel tool calls dies with an unexpected defect while a sibling is still running, the sibling used to finish and the defect was reported as a tool error; now the sibling is interrupted and the whole step fails as interrupted, with the defect message lost (`tool exploded`, `status completed`).
- **Why (cause):** B replaced waiting with `Fiber.awaitAll(fibers)` by racing it against `firstFailure`, which watches every tool exit and runs `stopTools` on any `Exit.isFailure(exit)`. That broad failure trigger also matches unexpected defects, not only declined permissions, so it interrupts siblings and aborts the step in an unintended situation.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y1** Condition now matches too much

Your decision: What = W2, Why = Y1

### r177 · google-gemini/gemini-cli#B25057 · group R1

- **What (effect):** For 503 capacity errors whose server `RetryInfo` suggests waiting over five minutes, the CLI previously retried the current model as a `RetryableQuotaError` with no delay; now it treats the error as a terminal quota limit and enters the hard-quota/fallback flow.
- **Why (cause):** B removed the early 503 return and added 503 to the detailed classification condition, so 503s with details reach the `RetryInfo` check; its `delaySeconds > MAX_RETRYABLE_DELAY_SECONDS` branch returns `TerminalQuotaError`, although B intended only to honor server delays.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y1** Condition now matches too much

Your decision: What = W2, Why = Y1

### r095 · aaif-goose/goose#B4160 · group R1

- **What (effect):** Google-compatible endpoints returning rate-limit responses, whether direct HTTP 429 or HTTP 200 with error.code 429, now yield RequestFailed instead of RateLimitExceeded (`Request failed with status: 429 Too Many Requests`), so rate-limit handling and retries are lost.
- **Why (cause):** B's Google response handler dropped the `StatusCode::TOO_MANY_REQUESTS` match arm while adding `_ if final_status.is_server_error()`; 429 is not a server error, so it falls through to the default `_` arm and becomes RequestFailed.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y3** Code runs without a needed check

Your decision: What = W2, Why = Y3

### r185 · google-gemini/gemini-cli#B28689 · group R1

- **What (effect):** When a terminal or retryable quota error (e.g. exhausted daily quota or insufficient credits) is formatted for display, the program now appends a 429 rate-limit/fallback-model suffix, misreporting a hard quota as transient and falsely claiming a model switch; before B it showed only `[API Error: terminal msg]`.
- **Why (cause):** B added a `status` field to TerminalQuotaError and RetryableQuotaError and set `this.status = cause?.code`; this exposes the underlying 429 to the formatter, which then applies its rate-limit/fallback suffix to already-classified quota errors, although B only intended to parse nested gaxios causes.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y3** Code runs without a needed check

Your decision: What = W2, Why = Y3

### r201 · google-gemini/gemini-cli#B9150 · group R2

- **What (effect):** When a model stream yields no chunks, the program previously rejected with the specific EmptyStreamError `Model stream completed without any chunks.`; after B it instead reports the misleading `Model stream ended with an invalid chunk or missing finish reason.`
- **Why (cause):** B removed the `hasReceivedAnyChunk` tracking and its dedicated empty-stream throw, then generalized validation to `!hasToolCall && (!hasFinishReason || !responseText)`. A no-chunk stream, not B's intended empty-text case, now falls through to this condition and raises the generic error.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y3** Code runs without a needed check

Your decision: What = W2, Why = Y3

### r148 · google-gemini/gemini-cli#B15679 · group R1

- **What (effect):** In non-interactive runs, when authentication refresh fails (e.g. OAuth/network error), the program previously handled it as an auth failure: logging the message and exiting 41 (or JSON error). After B, the rejection escapes as an unexpected critical-error stack trace and exit 1. Evidence: `refresh failed`, `process.exit(41)` not called.
- **Why (cause):** B changed `validateNonInteractiveAuth` to `return authType` instead of refreshing, and moved `await config.refreshAuth(authType)` into callers after its try/catch. Thus refresh failures in non-interactive main bypass the auth-error handler, although B only intended to generalize validation/refresh.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y4** Steps run in a different order

Your decision: What = W2, Why = Y4

### r022 · OpenHands/OpenHands#B2621 · group R1

- **What (effect):** When file listing encounters a missing or unreadable workspace directory, the API previously returned a 500 JSON error starting `Error refreshing files:`; after B it silently returns an empty list `[]`, hiding the failure from clients and UI.
- **Why (cause):** B rewrote `list_files` error handling with `except Exception as e:` and `return []`, replacing the previous 500 JSONResponse. This catch-all now also swallows exceptions such as `FileNotFoundError` from the file store in missing/unreadable-directory cases B did not intend to change.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r023 · OpenHands/OpenHands#B2621 · group R2

- **What (effect):** When listing workspace files fails because of a network, server, or malformed-response error, the program previously rejected with that error; now it resolves to an empty list (`[]`), so callers cannot detect failure and users see a misleading empty workspace instead of the refresh-error UI.
- **Why (cause):** B wrapped the frontend `listFiles` request in a broad `try/catch` that returns `[]` on any error. This added error-swallowing path also catches workspace listing failures unrelated to B's intended file-explorer improvements, preventing the error from reaching callers.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r060 · QwenLM/qwen-code#B4716 · group R1

- **What (effect):** When automatic browser launch fails in interactive `/bug` or `/extensions explore`, the UI previously showed an ERROR item with the report or gallery URL (`Could not open URL in browser: boom`); after B it shows only the normal INFO message and no ERROR item.
- **Why (cause):** B replaced direct `open(...)` calls with `openBrowserSecurely(...)` (`await openBrowserSecurely(bugReportUrl)`); that helper catches browser-launch errors internally and resolves, so the commands' existing catch blocks no longer add their ERROR item, although B aimed only to harden headless launches.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r064 · QwenLM/qwen-code#B5435 · group R1

- **What (effect):** When a marketplace source is a malformed HTTP(S) URL such as `https://`, loading it previously rejected with an Invalid URL error; after B it silently resolves to null, so users lose the real URL/fetch error and see a misleading no-marketplace or single-extension message.
- **Why (cause):** B moved URL-client selection into shared `clientForUrl` and wrapped its call in `fetchUrl` with `catch { resolve(null); return; }`. A malformed `https://` source reaches this helper, whose URL parse throws, but the new catch swallows it instead of letting the rejection propagate.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r091 · aaif-goose/goose#B2049 · group R1

- **What (effect):** For OpenRouter non-Google model requests that return HTTP error responses (400 context-length/generic, 401, 429, 500), G− classified them as ContextLengthExceeded, Authentication, RateLimitExceeded, or ServerError with specific messages; G+ returns generic RequestFailed with a `"Failed to parse response"` prefix, losing classification, messages, and automatic truncation.
- **Why (cause):** B wrapped the existing `handle_response_openai_compat(response)` call in `map_err(|e| ProviderError::RequestFailed(format!("Failed to parse response: {e}")))` before its new 200-OK `error` check. This wrapper runs for every non-Google response, including HTTP error statuses the helper already classified, replacing those helper errors.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r097 · aaif-goose/goose#B5518 · group R1

- **What (effect):** For streaming OpenAI requests that return HTTP errors, the program no longer classifies 400 context-length responses as `ContextLengthExceeded` and no longer includes provider payload text such as `Incorrect API key provided` in authentication errors; it now returns generic `RequestFailed` or payload-less authentication errors.
- **Why (cause):** B wrapped streaming `response_post` in `with_retry` and added an early `!status.is_success()` check calling `map_http_error_to_provider_error(status, None, ...)`. This intercepts error responses before `handle_status_openai_compat`, passing `None` instead of the response body, so body-based classification and details are discarded.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r100 · aaif-goose/goose#B5791 · group R2

- **What (effect):** For HTTP 400 responses from OpenAI-compatible endpoints carrying structured OpenAI error JSON, B no longer preserves code/type/status details and can misclassify ordinary parameter errors as context-length errors: `unsupported_parameter` becomes ContextLengthExceeded, while `messages: field required` loses its code/type.
- **Why (cause):** B deleted the `OpenAIErrorResponse` special-case in `handle_status_openai_compat` and sent every non-success status through `map_http_error_to_provider_error`; its BAD_REQUEST branch now runs `check_context_length_exceeded` on extracted message text and emits generic `Bad request (400)`. This shared path also catches ordinary 400s, beyond the intended 404 handling.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r125 · anomalyco/opencode#B3889 · group R1

- **What (effect):** When `opencode run --share` is used while sharing is disabled, before B it printed the danger warning `Sharing is disabled in configuration` and continued; after B it prints no warning and silently skips sharing.
- **Why (cause):** B replaced direct `Session.share` handling with `sdk.session.share(...).catch` and checks `shareResult.error`; the SDK returns disabled-sharing failures as `{ error }`, so the error branch is ignored. This SDK path, added for attach/local-server execution, also handles ordinary `--share`.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r157 · google-gemini/gemini-cli#B18025 · group R1

- **What (effect):** When an ACP client authenticates and `refreshAuth` fails for a non-authentication reason, the CLI previously propagated the original error unchanged; now it replaces it with an ACP `RequestError(401)`, so clients misclassify the failure as an authentication error, e.g. `new Error('Auth failed')` becomes `acp.RequestError(401)`.
- **Why (cause):** B added a catch around `refreshAuth` in `GeminiAgent.authenticate` that converts every rejection into `acp.RequestError(getErrorStatus(e) || 401, ...)`. Because this catch is unconditional, it also intercepts ordinary non-auth refresh failures that B did not intend to reclassify.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r158 · google-gemini/gemini-cli#B18025 · group R2

- **What (effect):** On ACP prompt failures other than rate limits, clients no longer receive the original error type/code; instead the failure is reported as `acp.RequestError` with status 500 (or an extracted status) and message. Before B, such errors were rethrown unchanged, e.g. plain `Error('Boom')`.
- **Why (cause):** B's new catch/wrapping in `Session.prompt` converts every non-rate-limit error into `acp.RequestError(getErrorStatus(error) || 500, getErrorMessage(error))`. This branch also catches ordinary model/stream errors, not only intended cases, so their original type/code is lost.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r173 · google-gemini/gemini-cli#B24313 · group R1

- **What (effect):** When browser navigation receives a malformed or non-string URL, the agent previously returned a recoverable tool error such as `Invalid URL: Malformed URL string.` or `URL must be a string.`, letting the LLM correct it; now it throws a fatal error and terminates the browser agent.
- **Why (cause):** B changed `BrowserManager.callTool` to `throw new DomainNotAllowedError(errorMessage)` for every `checkNavigationRestrictions` failure, and `mcpToolWrapper` rethrows any `DomainNotAllowedError` as fatal. Because that check also returns malformed/non-string URL validation messages, those failures are swept into the domain-violation path.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y5** Error handling changed

Your decision: What = W2, Why = Y5

### r066 · QwenLM/qwen-code#B5807 · group R1

- **What (effect):** When a current-workspace IDE lock's server is unreachable while another workspace's lock is present, Qwen Code used to report a generic failed connection and advise ensuring the extension is running; it now reports `Found IDE companion extension, but its workspace does not match` instead.
- **Why (cause):** B's new config scan adds mismatched lock ports to `workspaceRejectedPorts` (`workspaceRejectedPorts.add(config.port)`) before returning a matching lock, and connectToIde now uses `workspaceRejectedPorts.size > 0` to choose a mismatch-specific error. Thus another workspace's lock makes the failure appear to be a workspace mismatch even when the matching lock simply failed to connect.

Provisional: **What W2** Failure reported wrongly or hidden · **Why Y8** Bug in the new code

Your decision: What = W2, Why = Y8

## W3 Operation now crashes (13)

_An operation that worked now stops with an unintended exception, a crash or a failed external step. A deliberate rejection of input is W4, not W3._

### r013 · OpenHands/OpenHands#B11332 · group R1

- **What (effect):** When an explicit condensation request arrives on a history shorter than max_size, rolling condensers previously returned the unchanged view; after B they enter condensation and raise `ValueError: min() iterable argument is empty` instead of leaving it unchanged. Evidence: `unhandled_condensation_request=True`.
- **Why (cause):** B extended every `should_condense` condition with `or view.unhandled_condensation_request`, so short views now enter `get_condensation`. There, no events are eligible for forgetting, and `min()` is called on an empty collection. B meant to honor requests but did not guard views too short to condense.

Provisional: **What W3** Operation now crashes · **Why Y1** Condition now matches too much

Your decision: What = W3, Why = Y1

### r196 · google-gemini/gemini-cli#B6501 · group R1

- **What (effect):** When clearing cached Google credentials while the account cache file and its parent directory are absent, the operation was previously a no-op; after B it throws `ENOENT` or creates an empty `google_accounts.json`.
- **Why (cause):** B removed the `existsSync` early return in `clearCachedGoogleAccount`; its `readAccounts` now catches `ENOENT` and returns defaults, so the function still reaches `fsp.writeFile` when no cache exists, a situation B did not intend to alter.

Provisional: **What W3** Operation now crashes · **Why Y3** Code runs without a needed check

Your decision: What = W3, Why = Y3

### r121 · anomalyco/opencode#B2485 · group R1

- **What (effect):** When a new prompt is sent after a revert, cleanup now runs concurrently with message creation and context building instead of completing first. Users see `ENOENT` failures, reverted messages or parts leaking into model requests, or leftover messages and `session.revert` after the prompt finishes.
- **Why (cause):** B extracted prompt's inline revert cleanup into `cleanupRevert(session)` but called it without `await` in `prompt` (and `shell`). The helper's asynchronous deletions and revert reset therefore race the prompt's subsequent message scan and creation, even though B only intended to generalize cleanup to shell invocations.

Provisional: **What W3** Operation now crashes · **Why Y4** Steps run in a different order

Your decision: What = W3, Why = Y4

### r170 · google-gemini/gemini-cli#B21487 · group R1

- **What (effect):** When path resolution or validation encounters an unreadable path where `realpathSync` fails with a non-ENOENT error such as `EACCES`, the program previously returned a graceful fallback or false; it now throws a `permission denied` error instead.
- **Why (cause):** B replaced `resolveToRealPath`'s catch-all fallback with `robustRealpath`, which handles ENOENT but rethrows other errors via `throw e`; Config and WorkspaceContext now use it, so unreadable paths reach this unintended error path.

Provisional: **What W3** Operation now crashes · **Why Y5** Error handling changed

Your decision: What = W3, Why = Y5

### r191 · google-gemini/gemini-cli#B29849 · group R1

- **What (effect):** During a non-interactive run, when writing to stdout fails with a non-EPIPE error such as `ECONNRESET`, the CLI previously ignored the error and finished normally; after B it crashes with an unexpected-error dump and exit code 1.
- **Why (cause):** B replaced the inline stdout `error` handler with `handleStdoutError`, which rethrows non-EPIPE errors via `throw err`; because this handler is registered for every stdout error, unrelated write failures now propagate instead of being ignored.

Provisional: **What W3** Operation now crashes · **Why Y5** Error handling changed

Your decision: What = W3, Why = Y5

### r030 · OpenHands/OpenHands#B6187 · group R1

- **What (effect):** When a task is piped via non-tty stdin to the headless/CLI entry point, the full input used to be submitted verbatim (`line1\nline2\n`); now single-line mode submits only the first stripped line (`line1`) and multiline mode fails with `EOFError` while looking for `/exit`.
- **Why (cause):** B's new `read_task` routes the non-tty stdin branch through `read_input(cli_multiline_input)` instead of reading all of stdin (`sys.stdin.read`). `read_input` uses `input()` and `/exit`, so piped multi-line tasks reach interactive line-reading logic and are truncated or hit EOF.

Provisional: **What W3** Operation now crashes · **Why Y6** Existing code path rewritten

Your decision: What = W3, Why = Y6

### r205 · openai/codex#B15917 · group R2

- **What (effect):** With a positional prompt and piped stdin, `codex exec "PROMPT"` previously ignored stdin and ran the prompt; after B it reads stdin, and non-UTF-8 bytes such as `C3 28` make the run abort with `exit code 1` instead of proceeding.
- **Why (cause):** B routed positional-prompt runs through `resolve_root_prompt`, whose `OptionalAppend` branch reads and decodes piped stdin via `decode_prompt_bytes`; previously such prompts bypassed stdin. This append-context path also catches non-UTF-8 input B did not intend to handle.

Provisional: **What W3** Operation now crashes · **Why Y6** Existing code path rewritten

Your decision: What = W3, Why = Y6

### r028 · OpenHands/OpenHands#B4667 · group R1

- **What (effect):** MiniWob evaluation using the default BrowsingAgent no longer runs the agent or returns EvalOutput; instead it aborts early with `KeyError: 'BrowsingAgent'`, whereas before B it invoked `run_controller` without a fake response function and produced a reward.
- **Why (cause):** B added a CodeAct-only `AGENT_CLS_TO_FAKE_USER_RESPONSE_FN` mapping and changed `process_instance` to pass `AGENT_CLS_TO_FAKE_USER_RESPONSE_FN[metadata.agent_class]` unconditionally to `run_controller`. This new lookup also applies to existing BrowsingAgent runs, but B added no entry for that class.

Provisional: **What W3** Operation now crashes · **Why Y7** Fixed value or table changed

Your decision: What = W3, Why = Y7

### r032 · OpenHands/OpenHands#B7578 · group R1

- **What (effect):** On a context-window error where the history is short or no events need dropping, the agent previously kept its history, added a condensation notice, and continued; now it raises a `ValueError: min() iterable argument is empty`, aborting the session instead of truncating gracefully.
- **Why (cause):** B rewrote `_handle_long_context_error` to build a `CondensationAction` using `min(forgotten_event_ids)` and `max(forgotten_event_ids)` from the set of dropped events; when nothing is forgotten, that set is empty, so `min` fails. B generalized truncation without guarding this no-drop case.

Provisional: **What W3** Operation now crashes · **Why Y8** Bug in the new code

Your decision: What = W3, Why = Y8

### r033 · OpenHands/OpenHands#B7691 · group R1

- **What (effect):** Users configuring a custom container entrypoint through `sandbox.docker_runtime_kwargs` can no longer start a Docker runtime. Before B, the custom `entrypoint ['/bin/bash','-l']` and user were passed through; after B, startup raises `TypeError` because the supplied entrypoint collides with another one.
- **Why (cause):** B added an explicit `entrypoint=[]` to the `containers.run` call while still expanding user settings through `**docker_runtime_kwargs`. When custom kwargs include `entrypoint`, Python receives it twice and raises; this reaches every Docker runtime start, not only Ubuntu images.

Provisional: **What W3** Operation now crashes · **Why Y8** Bug in the new code

Your decision: What = W3, Why = Y8

### r036 · OpenHands/OpenHands#B7739 · group R1

- **What (effect):** During SWE-bench evaluation runtime setup for a plain instance, initialization previously completed all setup commands and the `which python` testbed check; after B it aborts with `NameError: name 'metadata' is not defined`, so no evaluation instance can start.
- **Why (cause):** B wrapped the existing testbed Python check in `if 'multimodal' not in metadata.dataset.lower():` inside `initialize_runtime` to skip it for multimodal datasets, but `metadata` is neither passed nor global, so the new condition is evaluated for every SWE-bench instance and references an undefined name.

Provisional: **What W3** Operation now crashes · **Why Y8** Bug in the new code

Your decision: What = W3, Why = Y8

### r038 · OpenHands/OpenHands#B8402 · group R1

- **What (effect):** When a user with GitHub or GitLab tokens loads org/user microagents via `get_microagents_from_selected_repo`, authenticated clone URLs now omit the provider host and collapse the path to `https://gh_token_value@owner/.openhands.git`; previously clone URLs retained github.com/gitlab.com and the full owner/repo path, so cloning fails.
- **Why (cause):** B added the `_get_authenticated_git_url` helper and used `repo_path.replace("github.com/", "")` / `repo_path.replace("gitlab.com/", "")` to build tokenized URLs, stripping the provider domain. The new `get_microagents_from_org_or_user` calls it for `.openhands` clones, so org-level microagent loading receives hostless URLs although B intended only to add org/user support.

Provisional: **What W3** Operation now crashes · **Why Y8** Bug in the new code

Your decision: What = W3, Why = Y8

### r039 · OpenHands/OpenHands#B9589 · group R1

- **What (effect):** When generating a remember-update prompt from conversation events, the endpoint now crashes with `TypeError` instead of returning the extracted `'Update the special file.'` prompt. Previously it called the model and returned the `<update_prompt>` content; now the completion request itself fails.
- **Why (cause):** B replaced the local `LLM(...).completion(messages=...)` call in `generate_prompt` with `ConversationManagerImpl.request_llm_completion(...)`, invoking the new async instance method unbound and without await. Its parameters bind incorrectly, so `messages` is missing, breaking the remember-prompt path even though B aimed to centralize LLM metrics.

Provisional: **What W3** Operation now crashes · **Why Y8** Bug in the new code

Your decision: What = W3, Why = Y8

## W4 Valid input rejected or misread (29)

_Valid input (a file, a model response, an argument, a keystroke or a paste) is now rejected, not parsed, or treated as something else._

### r011 · OpenHands/OpenHands#B10528 · group R1

- **What (effect):** When an existing frontmatter microagent inside the microagents directory is named `AGENTS.md` or `agent.md`, it previously loaded as a knowledge agent with parsed metadata and triggers; now it becomes a raw always-active repo agent named `agents`, losing metadata, triggers, and knowledge-agent behavior (`knowledge_agents={}`).
- **Why (cause):** B added the case-insensitive `PATH_TO_THIRD_PARTY_MICROAGENT_NAME` mapping and `_handle_third_party`, called before frontmatter parsing. It matches `agents.md`/`agent.md` by filename regardless of location, so files inside the microagents directory are intercepted, although B intended root-level AGENTS.md support.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r044 · QwenLM/qwen-code#B1284 · group R1

- **What (effect):** When schema validation fails on a tool call containing string-typed fields whose values are `"true"`/`"false"`/`"True"`/`"False"`, B converts those fields to booleans, so valid string fields fail and the reported error becomes `params/textA must be string` instead of the original sibling error such as `params/count must be number`; before B they stayed strings (capitalized ones only lowercased).
- **Why (cause):** B replaced `fixBooleanCasing` with `fixBooleanValues`, which recursively converts every string matching true/false case-insensitively via `typeof value === 'string'` into a boolean. Because this helper runs over all params after any validation failure, it also reaches string-typed fields that B did not intend to change.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r047 · QwenLM/qwen-code#B15701 · group R1

- **What (effect):** For sed substitutions whose pattern contains a literal backslash followed by p, u, or 0 (e.g. `s/\\p/X/g`), the simulated in-process edit path no longer parses or applies the edit: before B it replaced the sequence (`aXb`); after B it rejects the pattern and falls back.
- **Why (cause):** B widened `hasSedJavascriptDivergentEscape` from `/\\[<>dDwWsS]/u` to `/\\[0<>dDwWsSpPu]/u`, adding p, P, u and 0. Because it scans the raw pattern without tracking an escaped backslash, a doubled backslash before those letters matches, so `canCompileSedPattern` declines and parsing returns null.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r055 · QwenLM/qwen-code#B3270 · group R1

- **What (effect):** In passthrough mode (Windows/Node <20), a raw ESC+tab chunk such as `\x1b\t` is now emitted as a paste event (`paste:true`) instead of a non-paste meta+tab key, so meta-tab input is no longer recognized and is inserted literally.
- **Why (cause):** B added `shouldFlushRawDataAsPaste`, which treats any multi-byte chunk containing a tab (`hasEmbeddedTab`) as paste. This replaces the old return-only condition and also catches ESC+tab chunks, although B only intended to ignore literal Tab keypresses.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r138 · google-gemini/gemini-cli#B10121 · group R1

- **What (effect):** With kitty protocol enabled, ESC-prefixed key input such as Alt+Enter (`\x1b\r`) is no longer recognized as a meta-modified key; it is emitted as a raw empty-name key (`name: ''`, `meta: false`). Consequently Alt+Enter newline, Escape dismissal, and Alt+letter shortcuts stop matching bindings and may insert escape bytes.
- **Why (cause):** B broadened kitty buffering from `ESC[` to any `startsWithEsc` input and added `couldBeKittySequence` plus timeout flushing. Non-kitty ESC sequences such as `\x1b\r` now enter the buffer and are broadcast raw (`sequence: remainingBuffer`) instead of reaching normal meta-key handling, although B only targeted false-positive kitty responses.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r140 · google-gemini/gemini-cli#B11977 · group R1

- **What (effect):** On the passthrough paste path (`PASTE_WORKAROUND=true` or Node <20), a lone Escape followed quickly by another key no longer produces two key events: Escape is delayed and then merged with the next character into one Alt/Meta keypress (`{name:'a', meta:true}`), instead of `escape` then plain `'a'`.
- **Why (cause):** B replaced raw marker scanning with `pasteMarkerParser` and a 50ms `PASTE_CODE_TIMEOUT_MS` timer. Its partial-marker check treats a trailing ESC as a possible paste-marker prefix, so `parser.next(data)` holds it; the next write is concatenated and passed through, even on the passthrough path B did not intend to alter.

Provisional: **What W4** Valid input rejected or misread · **Why Y1** Condition now matches too much

Your decision: What = W4, Why = Y1

### r008 · Kilo-Org/kilocode#B13531 · group R1

- **What (effect):** When a question prompt arrives while a native select/dropdown outside the dock has focus, the dock previously auto-focused its first option so keyboard navigation and shortcuts worked; now it leaves the select focused (`optionFocused=false`), so users must click the dock before those controls work.
- **Why (cause):** B added an `isTextControl(document.activeElement)` guard to the QuestionDock autofocus effect (and chat-focus helper), skipping focus whenever the active element is classified as a text control. Because native selects are included, the guard also blocks autofocus for dropdowns, although B only intended to preserve typing focus.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r031 · OpenHands/OpenHands#B6187 · group R2

- **What (effect):** When REPLAY_TRAJECTORY_PATH is configured and the CLI starts replay without a task, it previously proceeded with a `NullAction` initial action. Now it exits immediately with `ValueError('No task provided...')`, so replay cannot start without supplying a task.
- **Why (cause):** B replaced the replay-aware task setup with an unconditional check: after `read_task`, it raises when `not task_str`. Because this guard runs even for trajectory replay, an empty task that was previously allowed is rejected.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r045 · QwenLM/qwen-code#B13437 · group R1

- **What (effect):** When a recovered XML tool call's parameter value literally contains an `<invoke>` opener (e.g. documentation text), the program now rejects the call: it no longer executes write/edit-style calls and leaves raw XML in the response, breaking the agent loop; before B it recovered and ran them (`content:'Use <invoke name="x">...'`, `recovered:false`).
- **Why (cause):** B added a guard in `recoverableToolCallBlocks` that tests the whole `paramsBlock` with `/<(?:function|invoke)(?:[\s=>]|$)/` and rejects the block. This also matches an `<invoke>` opener inside a quoted parameter value, although B intended to reject nested or unclosed call markup.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r046 · QwenLM/qwen-code#B15008 · group X1

- **What (effect):** A prepared CLI package or fixture that ships vendored ripgrep but has no `vendor/landlock-run` directory is no longer accepted: the check succeeds and returns its ripgrep entries before B, but after B throws `cannot read .../vendor/landlock-run: ENOENT`. It now rejects packages that previously passed.
- **Why (cause):** B replaces the ripgrep-only expected-entry scan with `expectedSpawnedEntries`, which loops over `SPAWNED_VENDORED_BINARIES` including `vendor/landlock-run` and calls `readdirSync(root)` for each; the missing landlock directory now throws `cannot read ${root}`, even though B only meant to cover additional spawned binaries.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r072 · QwenLM/qwen-code#B7039 · group R1

- **What (effect):** After a tool result, a valid continuation containing thought plus inlineData media with STOP is now discarded and retried instead of accepted and persisted; it ultimately fails with `NO_TOOL_RESULT_PROGRESS` (or MAX_TOKENS escalation), losing the media response and conversational progress.
- **Why (cause):** B added the tool-result check `lacksVisibleToolResultProgress = isToolResultContinuation && (!contentText || contentText === GEMINI_EMPTY_CONTENT_PLACEHOLDER)` and rejects when it holds; media parts are absent from `contentText`, so valid thought-plus-inlineData responses are misclassified as no visible progress, though B targeted only empty/placeholder continuations.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r076 · QwenLM/qwen-code#B7701 · group X1

- **What (effect):** When `/copy inline-latex` scans history containing an inline-math expression whose closing `$` follows a doubled backslash, it now omits that expression and renumbers later ones, so request 1 copies `b+c` instead of `a\\`.
- **Why (cause):** B moved inline-math recognition into shared `INLINE_MATH_PATTERN_SOURCE`, adding `(?<!\\)` before the closing `$`. This rejects any preceding backslash, including the doubled backslash in `$a\\$`, so `findInlineMathExpressions` drops the expression although B only meant to preserve escaped dollars.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r146 · google-gemini/gemini-cli#B14832 · group R1

- **What (effect):** When a user pastes a valid relative file path, quoted or unquoted, the buffer no longer converts it into an @-file reference; it leaves the original text unchanged, so the file is not attached as context. Before, `'notes.txt'` became `@notes.txt ` and `src/file.txt` became `@src/file.txt `.
- **Why (cause):** B replaced the direct `isValidPath(unescapePath(...))` check with `parsePastedPaths`, whose new `PATH_PREFIX_PATTERN` only accepts paths starting with `/`, `~`, `.`, a drive letter, or UNC prefix. This prefix gate rejects valid relative paths before validation, even though B only aimed to support multiple pasted paths.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r154 · google-gemini/gemini-cli#B17570 · group R1

- **What (effect):** When a model response has non-empty text, no tool call, and finish reason `UNEXPECTED_TOOL_CALL`, the program previously accepted and saved the response to chat history. After B it treats the stream as invalid, throwing/retrying and losing the model turn and existing finish-reason notice; the test's `'valid response'` is no longer recorded.
- **Why (cause):** B added a stream-validation branch in `GeminiChat` checking `finishReason === FinishReason.UNEXPECTED_TOOL_CALL` and throwing `InvalidStreamError` with type `UNEXPECTED_TOOL_CALL`. This branch runs whenever there is no tool call, so it also rejects responses with non-empty text that B did not intend to change.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r184 · google-gemini/gemini-cli#B27767 · group R1

- **What (effect):** When a skill's SKILL.md sits directly at the root of the skills directory, an uninstall request now fails: before B it removed the directory and returned its location, but after B `uninstallSkill('root-skill','user')` returns `null` and leaves the skill installed.
- **Why (cause):** B added `isInvalidSubpath`, which treats an empty relative path as invalid, and applied it in uninstallSkill to the discovered skill directory via `path.relative(resolvedTarget, skillDir)`. For a root-level skill this relative path is empty, so the new guard rejects it even though B targeted traversal.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r188 · google-gemini/gemini-cli#B29169 · group R1

- **What (effect):** Extensions whose contextFileName is a legal filename containing consecutive dots, such as `notes..v2.md` and an existing file, previously loaded and validated normally; after B they are rejected as parent references, warning `Relative parent directory references ("..") are not allowed.`, dropping the context file and failing validation with exit.
- **Why (cause):** B replaced the inline context-path boundary check with `validateContextFilePath`/`resolveContextFilePaths` and added a blanket rejection when the name contains `'..'`; this overbroad substring/decode condition runs for every `contextFileName`, so names that are not parent references are also rejected.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r193 · google-gemini/gemini-cli#B5567 · group R1

- **What (effect):** In vim NORMAL mode, pressing Escape after entering a numeric count no longer cancels that count; the next motion or edit uses the stale count. Before B, Escape cleared the count and `'l'` moved by 1; after B, `'3' then escape then 'l'` moves by 3.
- **Why (cause):** B narrowed NORMAL-mode Escape handling to clear pending states only when `state.pendingOperator` is set, otherwise `return false`. A pending numeric count is not a pending operator, so Escape bypasses the clearing branch and passes through instead of cancelling the count.

Provisional: **What W4** Valid input rejected or misread · **Why Y2** Condition now matches too little

Your decision: What = W4, Why = Y2

### r189 · google-gemini/gemini-cli#B29581 · group R1

- **What (effect):** When a user @-attaches an existing literal file whose name ends in a colon-number or #L suffix and whose stripped base matches an ignore pattern, the CLI previously attached the literal file and kept `@app:10`; now it skips it as `Git-ignored: app:10`.
- **Why (cause):** B added `stripLineNumberSuffix` and, in `resolveFilePaths`, derived `basePathName` and checked ignore status for both the original and stripped name via `shouldIgnoreFile(basePathName...)`. This makes a literal suffixed filename inherit its base name's ignore status, although B only intended line-reference handling.

Provisional: **What W4** Valid input rejected or misread · **Why Y3** Code runs without a needed check

Your decision: What = W4, Why = Y3

### r207 · openai/codex#B1880 · group R1

- **What (effect):** When idle with a visible Ctrl+C quit hint, a `Ctrl+Z Press` previously fell through normal key handling, clearing the hint while preserving the draft; after B it is consumed as a no-op, leaving the hint visible so the next Ctrl+C quits instead of merely re-showing the prompt.
- **Why (cause):** B added an unconditional Ctrl+Z key branch calling `on_ctrl_z`, which delegates to `interrupt_running_task`; that helper is guarded by `is_task_running()` and does nothing when idle. This intercepts idle Ctrl+Z before normal key dispatch, although B only intended to interrupt running tasks.

Provisional: **What W4** Valid input rejected or misread · **Why Y3** Code runs without a needed check

Your decision: What = W4, Why = Y3

### r135 · charmbracelet/crush#B3535 · group R1

- **What (effect):** With an active session, pressing ctrl+end while editing a multi-line prompt no longer moves the textarea cursor to the end; instead the chat scrolls to the bottom and selects the last item. The cursor remains at `line 0 column 0` rather than reaching `second line`.
- **Why (cause):** B added a global `Chat.EndFollow` binding and handled it before the textarea, matching ctrl+end whenever `state == uiChat` and a session exists. Because the branch ignores editor focus, it intercepts the key and calls `ScrollToBottomAndSelectLast`, reaching the editing situation B did not intend to change.

Provisional: **What W4** Valid input rejected or misread · **Why Y4** Steps run in a different order

Your decision: What = W4, Why = Y4

### r016 · OpenHands/OpenHands#B16955 · group R1

- **What (effect):** For a complete enhancement issue whose body also contains an Actual Behavior section, before B the `enhancement` label selected enhancement criteria and it was `ready=True`; after B it is evaluated as a bug, returns `ready=False`, and demands `Steps to Reproduce`, so the ready-for-dev label is lost.
- **Why (cause):** B replaced label-based selection in `evaluate_readiness` with body-section inference and checks `BUG_SECTION_LABELS` first, including `actual behavior`, before enhancement sections. A mixed body therefore enters the bug check even though B intended to ignore labels and only generalize type detection.

Provisional: **What W4** Valid input rejected or misread · **Why Y6** Existing code path rewritten

Your decision: What = W4, Why = Y6

### r042 · OpenHands/OpenHands#B9589 · group R4

- **What (effect):** When building multiple LLM-based condensers with different LLM settings in one pipeline or shared registry, construction previously succeeded using independent LLMs; now the second condenser raises a service-ID collision `ValueError`, so such configurations can no longer be created.
- **Why (cause):** B routed condenser LLM creation through the new `LLMRegistry` with a fixed `service_id 'condenser'`; when another condenser with a different config uses the same registry, the registry rejects the duplicate ID, even though differing configs were never meant to be restricted.

Provisional: **What W4** Valid input rejected or misread · **Why Y6** Existing code path rewritten

Your decision: What = W4, Why = Y6

### r111 · anomalyco/opencode#B14047 · group R1

- **What (effect):** When inline configuration is supplied through OPENCODE_CONFIG_CONTENT and contains an unknown, deprecated, or extra field, the program now rejects it with `ConfigInvalidError` instead of accepting it and returning the field as before, as shown by `invalid_field`.
- **Why (cause):** B replaced direct `JSON.parse(Flag.OPENCODE_CONFIG_CONTENT)` merging with `await load(process.env.OPENCODE_CONFIG_CONTENT, ...)`. That generalized token substitution but also routed inline config through `load()` and `Info.safeParse`, whose schema validation rejects unrecognized keys, although B did not intend to change inline-config acceptance.

Provisional: **What W4** Valid input rejected or misread · **Why Y6** Existing code path rewritten

Your decision: What = W4, Why = Y6

### r160 · google-gemini/gemini-cli#B18752 · group R1

- **What (effect):** While a response is streaming, submitting a highlighted slash or shell command from command or reverse search is now rejected with a queue error instead of executing. Before B, `onSubmit('/help')` or `onSubmit('ls')` ran with no error; after B, `setQueueErrorMessage` fires and submission is skipped.
- **Why (cause):** B changed reverse-search submission to call `handleSubmit(textToSubmit)` instead of `handleSubmitAndClear`; that function contains the streaming slash/shell queue guard. Highlighted commands therefore hit the guard before `inputHistory.handleSubmit`, although B only intended history-index reset.

Provisional: **What W4** Valid input rejected or misread · **Why Y6** Existing code path rewritten

Your decision: What = W4, Why = Y6

### r168 · google-gemini/gemini-cli#B21206 · group R1

- **What (effect):** When a search temporarily filters out the selected setting and the list is restored, focus no longer resets to the top; it returns to the previously hidden setting, so Enter acts on that setting instead of the top item (`mockOnItemToggle had 0 calls`).
- **Why (cause):** B removed the `useEffect` that reset `activeIndex` when the active item disappeared and replaced focus handling with `useSettingsNavigation({`, which preserves selection by item key. The hidden item's key is retained and reselected when the list returns, though B only intended to simplify search-focus handling.

Provisional: **What W4** Valid input rejected or misread · **Why Y6** Existing code path rewritten

Your decision: What = W4, Why = Y6

### r203 · openai/codex#B12417 · group R1

- **What (effect):** In old sessions containing a persisted legacy `<user_instructions>` wrapper, the program now treats that contextual message as ordinary user intent: `parse_turn_item` returns `Some(TurnItem::UserMessage)` instead of `None`, so previews and user-turn counting for rollback, truncation, and compaction are corrupted.
- **Why (cause):** B replaced session-prefix detection with `is_contextual_user_fragment` and a fixed `CONTEXTUAL_USER_FRAGMENTS` list; the legacy `<user_instructions>` marker was omitted. The same classifier now reaches old persisted messages, so they fail the contextual-fragment check although B only generalized current fragments.

Provisional: **What W4** Valid input rejected or misread · **Why Y7** Fixed value or table changed

Your decision: What = W4, Why = Y7

### r017 · OpenHands/OpenHands#B1740 · group R1

- **What (effect):** When a valid JSON action response contains a string with an unbalanced `{`, such as message content `use the set {1, 2`, agents previously parsed it and performed the action; after B they reject it with `LLMOutputError: No valid JSON object found in response.`
- **Why (cause):** B replaced the shared `json.loads` extraction with a character-by-character brace-depth scanner (`depth += 1`) that counts braces inside quoted strings; all agent parsers use this helper, so an unbalanced `{` in a string prevents depth from returning to zero.

Provisional: **What W4** Valid input rejected or misread · **Why Y8** Bug in the new code

Your decision: What = W4, Why = Y8

### r018 · OpenHands/OpenHands#B1740 · group R2

- **What (effect):** When a model response contains surrounding prose with a stray `}` before a valid action JSON object, the program now extracts only the inner args object instead of the full action, returning `{'content': 'hello'}` or raising `AgentMalformedActionError` rather than the intended MessageAction.
- **Why (cause):** B replaced `loads`'s first-`{`/last-`}` slicing with brace-depth scanning. A stray `}` makes `depth -= 1` go negative, so the next `{` is treated as the start and the inner args object is returned; shared `json.loads` also reaches monologue parsing.

Provisional: **What W4** Valid input rejected or misread · **Why Y8** Bug in the new code

Your decision: What = W4, Why = Y8

### r080 · QwenLM/qwen-code#B9801 · group R1

- **What (effect):** When an existing own-account comment at a path has no line and a new finding is anchored at line 0, the review previously left the comment in `noConflict` and did not block; after B it normalizes the comment to line 0, classifies it as `overlap`, sets `blockOnExistingComments=true`, and drops the finding.
- **Why (cause):** B replaced exact path:line membership with an `overlapsNewFinding` range check and defaulted missing comment lines via `c.line ?? 0`; a file-scoped comment therefore becomes a zero-length range at line 0 and intersects a line-0 finding, although B targeted overlapping ranges.

Provisional: **What W4** Valid input rejected or misread · **Why Y8** Bug in the new code

Your decision: What = W4, Why = Y8

## W5 Permission or safety decision changed (20)

_A permission, approval, sandbox, redaction or command-safety check decides differently: something that was blocked is now allowed, or something that was allowed is now blocked._

### r007 · Kilo-Org/kilocode#B11890 · group R1

- **What (effect):** In Ask and Plan modes, read-only `sort`, `rg`, and `ag` commands whose filenames or quoted search patterns contain flag-like substrings are now denied instead of allowed, e.g. `ag -- "--pager" src/` and `sort report--output.txt`.
- **Why (cause):** B replaced narrower deny patterns with broad wildcard substring rules such as `sort *--output*`, `rg *--pre *`, and `ag *--pager*` layered on the allowlist. These match flag-like text anywhere in the command, including filenames and search arguments, not only actual flags.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r051 · QwenLM/qwen-code#B2202 · group R1

- **What (effect):** LSTool and ReadFileTool now accept workspace-external paths under the new user skills directory ~/.agent/skills, such as `lsTool.build({path:'/userhome/.agent/skills/my-skill'})`; previously they threw `Path must be within one of the workspace directories`. The model can list/read files outside the workspace without registering it.
- **Why (cause):** B expanded user skill locations to provider directories: `getUserSkillsDirs()` returns `.qwen` and `.agent` skill paths, and the tools’ single-dir `isSubpath` checks were changed to `isSubpaths` over that array. Thus `~/.agent/skills` became exempt from workspace-boundary validation even though B targeted skill discovery, not tool access.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r077 · QwenLM/qwen-code#B7864 · group R1

- **What (effect):** Shell commands containing a literal `&` inside `${...}` parameter expansion, `$[...]` arithmetic, or a `#` comment are now split into phantom sub-commands; previously kept intact (`echo ${x:-a&b}`), they can trigger approval/denial or execute commented text as commands.
- **Why (cause):** B added bare `&` to `SHELL_OPERATORS` and introduced `splitCompoundCommandSegments`, whose `isAsyncOperator`/arithmetic checks exclude only `$((...))` and redirections. Thus `&` in `${...}`, `$[...]`, and comments is treated as an async boundary, splitting contexts B did not intend to change.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r108 · aaif-goose/goose#B7766 · group R1

- **What (effect):** Users with a platform keyring that fails generically (e.g. permission denied) now get silent file fallback instead of a keyring error: before B `KeyringError` was returned and `GOOSE_DISABLE_KEYRING` stayed unset; after B `FallbackToFileStorage` occurs, writing secrets to plaintext secrets.yaml and disabling keyring.
- **Why (cause):** B lowercased the error string and broadened `is_keyring_availability_error` matching to `lower.contains("platform secure storage")`, replacing the narrower phrase. A generic platform failure's message now matches this substring, so B's fallback path is reached even though B intended only keyring-availability errors.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r151 · google-gemini/gemini-cli#B17185 · group R1

- **What (effect):** In interactive sessions, when tools or '@' references use an absolute path outside the workspace or temp directory, they were previously rejected or skipped (`Path ... is not in the workspace`); now they are accepted, allowing read, edit, write, search, and shell access outside the project.
- **Why (cause):** B replaced per-tool workspace checks with centralized `validatePathAccess`/`isPathAllowed`; that helper immediately returns true for interactive absolute paths, so the new validation path reaches and accepts outside absolute paths in every tool and '@' handler, though B only intended temp-dir access.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r190 · google-gemini/gemini-cli#B29833 · group R1

- **What (effect):** When a shell command references a workspace-local file path that appeared in external untrusted content such as web fetch or MCP output, the program previously flagged it and showed a security warning/confirmation; after B it suppresses the warning and proceeds without confirmation, as shown by `./src/index.ts` and `hasTaintedOrBuildFileRisk returns false`.
- **Why (cause):** B added `isWorkspaceLocalPath` and applied it in the non-flag path check (`!isWorkspaceLocalPath(token, options)`) and attached-value risk check, treating any path resolving inside the workspace as trusted. This also matches paths sourced from external untrusted content, although B only meant to scope checks to external output, so those paths are no longer reported.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r212 · openai/codex#B9565 · group R1

- **What (effect):** Commands containing empty double-quoted arguments, whether standalone or concatenated, are no longer rejected as plain word-only commands; they now parse successfully (`echo ""` yields `Some([["echo",""]])`, `echo foo""` yields `Some([["echo","foo"]])`), changing execpolicy matching and command-safety classification.
- **Why (cause):** B replaced the exact three-child quote check with `parse_double_quoted_string`, which only requires named children to be `string_content` and strips outer quotes. An empty string has no named children, so the check passes and returns an empty value; the concatenation path reuses this helper, accepting empty quoted parts unintentionally.

Provisional: **What W5** Permission or safety decision changed · **Why Y1** Condition now matches too much

Your decision: What = W5, Why = Y1

### r084 · aaif-goose/goose#B10989 · group R1

- **What (effect):** In command substitutions and parenthesized subshells, the security scanner no longer flags or blocks critical curl/wget pipelines into a shell: inputs like `$(curl ... | sh)` previously reported `curl_bash_execution`, but now return no match.
- **Why (cause):** B rewrote the `curl_bash_execution` regex to accept path-qualified shells and added a trailing boundary `(?:['"]|\s|[;&|<>]|$)`. That boundary omits `)`, so pipelines ending before `)` in `$(...)` or parentheses no longer match, although B's tests target path-qualified shells, not subshell endings.

Provisional: **What W5** Permission or safety decision changed · **Why Y2** Condition now matches too little

Your decision: What = W5, Why = Y2

### r147 · google-gemini/gemini-cli#B15006 · group R1

- **What (effect):** When a TOML commandPrefix policy or safety_checker prefix ends immediately before an attached argument beginning with '=', such as `git log --format=%H`, the prefix no longer matches. ALLOW rules fall back to `ask_user`, and safety checkers silently stop running on those commands.
- **Why (cause):** B's commandPrefix boundary change tightened the generated argsPattern to require whitespace, a double quote, or end after the prefix. This boundary excludes an attached `=` character, so the regex used by both allow rules and safety checkers no longer accepts that continuation.

Provisional: **What W5** Permission or safety decision changed · **Why Y2** Condition now matches too little

Your decision: What = W5, Why = Y2

### r167 · google-gemini/gemini-cli#B21059 · group R1

- **What (effect):** When users explicitly block `GEMINI_CLI_*` environment variables, sanitization now passes them into hooks, shell commands, and MCP subprocesses instead of redacting them. Before B, blocked variables were removed; after B, all are kept, including `GEMINI_CLI_BLOCKED_TOKEN`.
- **Why (cause):** B moved the `key.startsWith('GEMINI_CLI_')` early return to the top of `shouldRedactEnvironmentVariable`, before the `blockedSet?.has(key)` check. This bypasses explicit user blocks for GEMINI_CLI_* variables, although B only intended to scan values before name allowlists.

Provisional: **What W5** Permission or safety decision changed · **Why Y4** Steps run in a different order

Your decision: What = W5, Why = Y4

### r057 · QwenLM/qwen-code#B4096 · group R1

- **What (effect):** When a write request targets an existing read-only file, the write now succeeds and replaces its contents instead of failing with `EACCES` and preserving `'original'`; read-only protection is bypassed.
- **Why (cause):** B replaced direct writes in `writeTextFile` with `atomicWriteFile`, which writes a temp file and renames it over the target; this rename replaces a read-only target using directory permissions, so the new path reaches read-only files and avoids the original `EACCES`.

Provisional: **What W5** Permission or safety decision changed · **Why Y6** Existing code path rewritten

Your decision: What = W5, Why = Y6

### r112 · anomalyco/opencode#B16069 · group R1

- **What (effect):** When a Bash command accesses an outside-project file through a project-local symlink (e.g. `cat link.txt`), opencode no longer requests `external_directory` permission for the symlink target; before B it asked for `<outside dir>/*`, after B it makes no request.
- **Why (cause):** B’s new path-collection helpers (`argPath`, `resolvePath`) replace the old `fs.realpath` argument resolution with lexical `path.resolve`/`Filesystem.normalizePath`, so symlinked arguments appear inside the project. This generalized path handling also reaches ordinary Bash `cat` commands, not only the PowerShell cases B targeted.

Provisional: **What W5** Permission or safety decision changed · **Why Y6** Existing code path rewritten

Your decision: What = W5, Why = Y6

### r115 · anomalyco/opencode#B1862 · group R1

- **What (effect):** With global permissions in opencode.json and no agent config entry, tools are no longer hidden, edit/write no longer request approval, and bash deny no longer blocks execution; before B these were enforced, after B they are ignored (`permission.bash=deny`, `{patch:false}`).
- **Why (cause):** B replaced global config permission checks with `agent.permission` checks (e.g. `agent.permission.edit === "deny"`) and only merges global permissions into configured agents; with no agent config entry, the default agent lacks them, so the checks see no restriction.

Provisional: **What W5** Permission or safety decision changed · **Why Y6** Existing code path rewritten

Your decision: What = W5, Why = Y6

### r139 · google-gemini/gemini-cli#B10944 · group R1

- **What (effect):** In non-interactive mode with a prefix allowlist, chained shell commands whose later command is not allowlisted are no longer rejected. Before B, the command fails with `not in the list of allowed tools for non-interactive mode`; after B, it is allowed (`Resolves to false`) because the chain starts with the allowed prefix, so unlisted later commands run without confirmation.
- **Why (cause):** B removed the per-root-command `parseAllowedSubcommands` check and instead calls `doesToolInvocationMatch(SHELL_TOOL_NAME, command, allowedTools)` on the whole command string. That helper matches with `command.startsWith(argPattern + ' ')`, so an allowed leading command masks later commands in the chain even though B intended only prefix-parity matching.

Provisional: **What W5** Permission or safety decision changed · **Why Y6** Existing code path rewritten

Your decision: What = W5, Why = Y6

### r153 · google-gemini/gemini-cli#B17311 · group R1

- **What (effect):** When a user explicitly configures environment variables for a stdio MCP server, values such as `FOO_TOKEN` or `BLOCKED_TEST_VAR` are now sanitized and silently omitted from the child process; before B they were passed through unchanged, even when their names looked sensitive or blocked.
- **Why (cause):** B moved `mcpServerConfig.env` inside the `sanitizeEnvironment(...)` call and forced `enableEnvironmentVariableRedaction: true`, so explicitly configured server variables now pass through redaction and blocked-variable filtering instead of being merged afterward; this also affects ordinary user-supplied env vars, not just extension settings.

Provisional: **What W5** Permission or safety decision changed · **Why Y6** Existing code path rewritten

Your decision: What = W5, Why = Y6

### r124 · anomalyco/opencode#B33686 · group R1

- **What (effect):** Permission rules keyed to the resource-template tool name are ignored: an explicit deny leaves the tool enabled, and an explicit allow fails to override a wildcard deny, whereas both were honored before. Evidence: `list_mcp_resource_templates deny *` now yields `Set []` instead of disabling the tool.
- **Why (cause):** B added `"list_mcp_resource_templates"` to the `reads` list in `disabled`, so the tool now maps to permission `"read"` instead of its own name. Rules keyed on the tool name no longer match, and it inherits wildcard read rules, although B did not intend to change this.

Provisional: **What W5** Permission or safety decision changed · **Why Y7** Fixed value or table changed

Your decision: What = W5, Why = Y7

### r174 · google-gemini/gemini-cli#B24577 · group R1

- **What (effect):** When saved sandbox approvals use legacy command keys such as uppercase, .exe, or path-qualified names, post-upgrade lookups return no permissions (`received []`), so those approvals are silently ignored and users must re-approve or remain blocked.
- **Why (cause):** B changed SandboxPolicyManager to normalize command names before accessing `this.config.commands[normalized]` via `normalizeCommand(commandName)`. Existing persisted keys are neither normalized nor migrated, so lookups for legacy keys miss them, although B intended only to unify new approval matching.

Provisional: **What W5** Permission or safety decision changed · **Why Y7** Fixed value or table changed

Your decision: What = W5, Why = Y7

### r049 · QwenLM/qwen-code#B16540 · group R1

- **What (effect):** When normalizing a backgrounded shell wrapper whose -c script is an unresolved expansion, the safety and confirmation command now retains the trailing `&` (`safetyCommand` becomes `$CMD &`) even though the spawned command drops it (`bash -c $CMD`). Permission rules and prompts therefore no longer match what actually spawns.
- **Why (cause):** B added `unresolvedWrapperAlternatePayload`, which `normalizeMonitorCommand` calls for any expanded -c payload. It treats the following token as a possible alternate script, so a trailing background `&` is resolved by `resolveShellWord(next.token)` and appended to `safetyCommand` as `alternatePayload`, although `&` is an operator, not a script word.

Provisional: **What W5** Permission or safety decision changed · **Why Y8** Bug in the new code

Your decision: What = W5, Why = Y8

### r116 · anomalyco/opencode#B1862 · group R2

- **What (effect):** When permissions are configured for a single agent entry, other built-in agents such as general now inherit those restrictions. Before B, general returned only `{patch:false}`; after B it also disables edit, write, bash and webfetch (`edit:false, write:false, bash:false, webfetch:false`).
- **Why (cause):** B changed `ToolRegistry.enabled` to read `agent.permission` instead of global config (`agent.permission.edit === "deny"`). Agent permission defaults are a single shared mutable object mutated in place, so configuring one agent's permissions also changes the object used by every other built-in agent.

Provisional: **What W5** Permission or safety decision changed · **Why Y8** Bug in the new code

Your decision: What = W5, Why = Y8

### r179 · google-gemini/gemini-cli#B25720 · group R1

- **What (effect):** For chained or shell-wrapped commands, approval decisions now change: known-safe commands such as `'ls && pwd'` or `"bash -c 'ls'"` return `ask_user` instead of `allow`, while dangerous subcommands like `'echo hi && rm -rf /'` return `allow` instead of `ask_user`.
- **Why (cause):** B's recursive `this.check()` calls for subcommands and stripped shell wrappers pass `skipHeuristics=true`, and heuristic application is guarded by `!skipHeuristics`; thus recursive evaluation skips `applyShellHeuristics` for chain parts and wrappers, although B only intended broader validation.

Provisional: **What W5** Permission or safety decision changed · **Why Y8** Bug in the new code

Your decision: What = W5, Why = Y8

## W6 User setting ignored (13)

_A user setting, command-line option, saved choice or default is ignored, overridden, or applied with a different priority._

### r019 · OpenHands/OpenHands#B18228 · group R1

- **What (effect):** On an unlocked deployment with a stale persisted locked-cloud backend, opening an in-app URL that carries only `?org=` now switches the active backend to locked-cloud and removes `?org=`, whereas before it kept the stored local backend and left the URL unchanged.
- **Why (cause):** B added `readLockedCloudOrgFromUrl` as a fallback in `readInitialSelection` and `removeOrgFromCurrentUrl`; it accepts any org-only URL whenever locked-cloud is registered, without checking deployment lock, so it also intercepts in-app org-only URLs on unlocked deployments.

Provisional: **What W6** User setting ignored · **Why Y1** Condition now matches too much

Your decision: What = W6, Why = Y1

### r062 · QwenLM/qwen-code#B4943 · group R1

- **What (effect):** In bare mode with settings-defined restrictions, the program previously honored settings-sourced disabled slash commands, disabled tools, disabled skills and auto-mode; now it ignores them, keeping only CLI slash commands (`['argv-only']` vs `['settings-only','argv-only']`), so blocked tools like `ShellTool` may reappear and skill/auto-mode settings vanish.
- **Why (cause):** B added `safeMode` to existing bare-mode guards and broadened them to `bareMode || safeMode`, causing settings-derived slash-command bans, `disabledTools`, `disabledSkillNamesProvider` and `permissions.autoMode` to be skipped whenever bare mode is active, although this change targeted safe mode and bare mode had preserved those settings.

Provisional: **What W6** User setting ignored · **Why Y1** Condition now matches too much

Your decision: What = W6, Why = Y1

### r171 · google-gemini/gemini-cli#B21618 · group R1

- **What (effect):** On macOS, users who enabled notifications through the legacy `general.enableMacOsNotifications` setting but not `enableNotifications` silently stop receiving run-event notifications. Previously the setting was recognized (`returns true`); after B it is ignored (`expected false to be true`).
- **Why (cause):** B removed the legacy `enableMacOsNotifications` alternative from `isNotificationsEnabled`, leaving only `general?.enableNotifications === true`. This drops support for the old setting even on macOS, although B's cross-platform generalization was not intended to change existing macOS configurations.

Provisional: **What W6** User setting ignored · **Why Y3** Code runs without a needed check

Your decision: What = W6, Why = Y3

### r199 · google-gemini/gemini-cli#B8366 · group R1

- **What (effect):** When a caller constructs `Config` with an empty or omitted model, `getModel()` returns an empty string or undefined instead of the prior `gemini-2.5-pro` default; callers supplying an explicit model are unaffected. This breaks core library consumers and extension telemetry paths that relied on the fallback.
- **Why (cause):** B removed the constructor fallback `this.model = params.model || DEFAULT_GEMINI_MODEL`, replacing it with `this.model = params.model`, and moved default selection into the CLI's `loadCliConfig`. Because the fallback now exists only in CLI setup, direct Config construction outside the CLI reaches the unguarded assignment and loses its default.

Provisional: **What W6** User setting ignored · **Why Y3** Code runs without a needed check

Your decision: What = W6, Why = Y3

### r113 · anomalyco/opencode#B17128 · group R1

- **What (effect):** When a provider's templated base URL uses a variable also supplied by both config and environment (Azure resource name or Vertex project), opencode now substitutes the config value rather than the environment value, reversing the prior env-first precedence: `res-env` becomes `res-cfg` and `proj-env` becomes `proj-cfg`.
- **Why (cause):** B's generalized baseURL resolver invokes each provider's `vars` loader with config options and replaces placeholders via `replaceAll` before the `Env.get` fallback; config-derived `AZURE_RESOURCE_NAME` and `GOOGLE_VERTEX_PROJECT` therefore override env for all such URLs, though B targeted completions endpoints only.

Provisional: **What W6** User setting ignored · **Why Y4** Steps run in a different order

Your decision: What = W6, Why = Y4

### r035 · OpenHands/OpenHands#B7691 · group R3

- **What (effect):** In CI, when the app-image hash job runs, `BASE_IMAGE_FOR_HASH_EQUIVALENCE_TEST` is now undefined: before B it resolved to `nikolaik/python-nodejs:python3.12-nodejs22`; after B only `RELEVANT_SHA` remains, so the existing hash job can no longer obtain the base image value.
- **Why (cause):** B removed the workflow-level `BASE_IMAGE_FOR_HASH_EQUIVALENCE_TEST` env entry and placed it only in the `verify_hash_equivalence_in_runtime_and_app` job env. The `ghcr_build_app` job still references `${{ env.BASE_IMAGE_FOR_HASH_EQUIVALENCE_TEST }}`, so it loses the value despite not being the job B changed for alternate images.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r059 · QwenLM/qwen-code#B411 · group R1

- **What (effect):** When configured systemPromptMappings exist, including the built-in qwen3-coder-plus DashScope template, generateContent and generateJson now send the generic Qwen Code prompt instead of the mapped template. Previously they passed `CUSTOM MAPPED PROMPT test-sandbox` as `systemInstruction`; after B the mapping is silently ignored.
- **Why (cause):** B's client prompt-construction change omitted the `systemPromptMappings` argument from both `getCoreSystemPrompt` calls, so the mapping lookup is skipped and the default prompt is selected. This affects every configured mapping, although B's metadata/cache-control generalization was not meant to alter prompt mapping.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r126 · anomalyco/opencode#B3889 · group R2

- **What (effect):** When `opencode run --command ... --agent <agent>` is used without `--model`, the command now runs with the provider default model instead of the selected agent's configured model. Before B it used `claude-plan`; after B it uses `claude-default`.
- **Why (cause):** B's new `execute` path sends `model: args.model` and `agent: args.agent || "build"` to `sdk.session.command`. When `--model` is absent, this request omits the selected agent's configured model from model resolution, so the server uses its fallback. The same path handles ordinary local runs, not only `--attach`.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r141 · google-gemini/gemini-cli#B12651 · group R1

- **What (effect):** After `/memory refresh`, users with custom memory settings lose them: a configured `context.importFormat='flat'` is replaced by tree formatting, and `context.discoveryMaxDirs=1` no longer caps discovery, so extra GEMINI.md files load. Before B, refresh preserved both settings; after B it reverts to defaults.
- **Why (cause):** B replaced the CLI refresh call with `refreshServerHierarchicalMemory(config)`, which reads `config.getImportFormat()` and `config.getDiscoveryMaxDirs()`. Because `loadCliConfig` never populates those Config fields, refresh reaches defaults (`tree`, 200) instead of the user's settings, even though B only meant to generalize memory reloading.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r150 · google-gemini/gemini-cli#B17086 · group R1

- **What (effect):** When a user has configured custom loading phrases and the CLI is actively responding, it now ignores them and shows default tips or witty phrases instead of the configured phrase, as seen when `ui.customWittyPhrases` should yield `'Custom phrase alpha'` but an informative tip appears.
- **Why (cause):** B refactored AppContainer's call to `useLoadingIndicator({ streamingState, shouldShowFocusHint, retryStatus })` into an object argument but omitted the previously passed `settings.merged.ui.customWittyPhrases`; the hook receives undefined and falls back to default phrases, affecting all loading states, not only shell inactivity.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r165 · google-gemini/gemini-cli#B20360 · group R2

- **What (effect):** When CLI list options receive empty values or empty comma-separated segments (e.g. `--policy ''` or `'a,,b'`), G− preserved empty entries and a lone empty --policy yielded `[]`, leaving default user policies active; G+ returns `['']` for that policy and filters empty segments from other flags, so the empty policy suppresses default user policies.
- **Why (cause):** B replaced per-flag coercers with shared `coerceCommaSeparated`, which special-cases a lone empty value to return `['']` and applies `.filter(Boolean)` to all list flags; its policy-directory refactor also treats any non-null `policyPaths` as replacing the default user directory, so empty entries reach existing flags unintentionally.

Provisional: **What W6** User setting ignored · **Why Y6** Existing code path rewritten

Your decision: What = W6, Why = Y6

### r183 · google-gemini/gemini-cli#B27071 · group R1

- **What (effect):** When a user still supplies the legacy preview model ID `gemini-3.1-flash-lite-preview`, chat compression previously mapped to `chat-compression-3.1-flash-lite`; now it silently falls back to the default Pro compression model, raising cost and latency.
- **Why (cause):** B renamed the Flash-Lite alias and model target from `gemini-3.1-flash-lite-preview` to `gemini-3.1-flash-lite` and updated `chat-compression-3.1-flash-lite` to that new model, so the legacy preview ID no longer matches the alias lookup.

Provisional: **What W6** User setting ignored · **Why Y7** Fixed value or table changed

Your decision: What = W6, Why = Y7

### r164 · google-gemini/gemini-cli#B20360 · group R1

- **What (effect):** When the policy-paths setting is an empty array (the schema default), the CLI no longer loads user-level policy rules from the default user policies directory; previously those rules were loaded, now they are omitted (`settings {policyPaths: []}`, `no user_policy_tool rule`).
- **Why (cause):** B replaced the length check in `getPolicyDirectories` with `...(policyPaths ?? [Storage.getUserPoliciesDir()])`, so an empty array is treated as an explicit override, and `loadCliConfig` passes the schema-default empty array via `argv.policy ?? settings.policyPaths`.

Provisional: **What W6** User setting ignored · **Why Y8** Bug in the new code

Your decision: What = W6, Why = Y8

## W7 Different request sent to the model (29)

_What the agent sends to the model provider changes: the prompt, history, tool list or tool results, or request parameters such as headers, roles, budgets and flags._

### r012 · OpenHands/OpenHands#B11098 · group R1

- **What (effect):** When max_output_tokens is unset for a model whose name contains `claude-sonnet-4` but is not one of the prior special cases, such as `claude-sonnet-4-5-20250929`, the program previously used the model-info value (`32768`) but now sends a hardcoded `64000`, which may exceed the provider limit.
- **Why (cause):** B expanded the Claude special-case list with the substring `'claude-sonnet-4'` in `sonnet_models`. Because matching uses `model in self.config.model`, this new entry also catches Sonnet 4.5 names before the model-info fallback, applying the special-case default to a model B did not intend to change.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r025 · OpenHands/OpenHands#B3775 · group R1

- **What (effect):** When prompt caching is enabled for model IDs that merely contain a supported Claude model name plus a suffix, caching was inactive before B and no Anthropic beta headers or cache_control blocks were sent; after B, caching is wrongly activated and Anthropic-only headers/blocks are sent, as with `claude-3-5-sonnet-20240620-custom` and `extra_headers`.
- **Why (cause):** B changed `is_caching_prompt_active` from exact membership (`self.config.model in cache_prompting_supported_models`) to substring matching (`any(model in self.config.model for model in ...)`). This makes any model ID containing a supported name match, including suffixed IDs B did not intend to support.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r065 · QwenLM/qwen-code#B5505 · group R1

- **What (effect):** When a Kimi K2.6 model is selected, bare or provider-prefixed, the program previously treated it as text-only (`{}`); after B it auto-detects image and video support (`{"image": true, "video": true}`), so users can attach media to a text-only model and hit unsupported-media API errors.
- **Why (cause):** B broadened the Moonshot/Kimi modality regex from `^kimi-k2\.5` to `^kimi-k2\.`, so every K2.x model, including kimi-k2.6, matches the image+video rule before the generic `^kimi-` text-only fallback. This overgeneralization was intended for kimi-k2.7-code but also reaches kimi-k2.6.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r070 · QwenLM/qwen-code#B6435 · group R1

- **What (effect):** For resumed pre-reminder sessions, title and recap side-query prompts now omit the stored legacy startup env-context user message and model ack (`Got it. Thanks for the context!`); before B they included all four dialog entries, now only later real turns remain.
- **Why (cause):** B made both `filterToDialog` functions start from `history.slice(getStartupContextLength(history))`. That helper also recognizes the legacy ack pair and returns 2, so B's startup-context skipping drops those stored entries in resumed sessions, beyond its intended system-reminder stripping.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r078 · QwenLM/qwen-code#B8472 · group R1

- **What (effect):** On DashScope non-Qwen models with a user-set reasoning_effort but no thinking flag, structured side queries using forced tool selection no longer send `tool_choice='required'`; the request omits it, so the model may return free text instead of a tool call.
- **Why (cause):** B broadened the DashScope forced-tool removal condition in the pipeline to also fire when `reasoningEffort !== 'none'`. This reaches non-Qwen models with user-set effort but no thinking flag, deleting tool_choice although B targeted Qwen 3.8 effort handling.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r094 · aaif-goose/goose#B2247 · group R1

- **What (effect):** Users configuring non-reasoning models whose names begin with 'o', such as `openai/gpt-4o`, now receive o-series request payloads: `developer` role, no temperature, `reasoning_effort`, and `max_completion_tokens`, instead of a normal system-role request with temperature and `max_tokens`.
- **Why (cause):** B replaced `is_o1 || is_o3` with `is_ox_model = model_config.model_name.starts_with("o")`, so any model name beginning with o enters the o-series branch. This over-broad prefix check also matches non-reasoning names such as `openai/gpt-4o`, which B did not intend to change.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r120 · anomalyco/opencode#B22824 · group R1

- **What (effect):** When the small/title model is a gpt-5-mini model on OpenAI or a custom provider using the OpenAI/GitHub Copilot SDK, auxiliary requests now use `reasoningEffort: "low"` instead of `"minimal"`, increasing reasoning effort and cost.
- **Why (cause):** B extended the `gpt-5` branch condition with `model.api.id.includes("5-mini")`, so gpt-5-mini now enters the low-effort return path. This condition is shared by all OpenAI-compatible providers, so custom and native OpenAI gpt-5-mini calls are affected unintentionally.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r122 · anomalyco/opencode#B26276 · group R1

- **What (effect):** When replaying Anthropic or Bedrock assistant history containing whitespace-only unsigned reasoning alongside text, the program previously kept that reasoning part; after B it drops it, so the model no longer receives that reasoning content (e.g. `reasoning '   '` becomes only `text 'Answer'`).
- **Why (cause):** B replaced the Anthropic/Bedrock empty-part check `part.text !== ""` with `part.text.trim().length > 0` (plus signature exceptions), so whitespace-only unsigned reasoning is now classified as empty and filtered out, although B only intended to preserve signed or redacted reasoning.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r127 · anomalyco/opencode#B5222 · group R1

- **What (effect):** When the read tool opens an SVG file with an image-capable model, it previously returned the SVG source as numbered `<file>` text with no attachments; now it returns `Image read successfully` plus an `image/svg+xml` base64 attachment, so the source is no longer readable as text and providers may reject it.
- **Why (cause):** B replaced the extension-based `isImageFile` check with `file.type.startsWith("image/")` while adding PDF support. Because SVG's MIME type is `image/svg+xml`, SVG files now enter the image-attachment branch, although B only intended to add PDF handling and previously treated SVG as text.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r204 · openai/codex#B14605 · group R1

- **What (effect):** When one MCP server exposes tools whose qualified names differ only by hyphen versus underscore, the program now maps both to the same underscore form; before B it kept them as distinct keys. After B the duplicate is skipped, so the second tool silently disappears from the model's tool list (e.g. `"foo-bar"` and `"foo_bar"`).
- **Why (cause):** B removed the hyphen allowance from `sanitize_responses_api_tool_name` (`c == '-'`), so it now replaces `-` with `_` for every qualified MCP tool name. That normalization also reaches ordinary server tools, not only the code-mode names B targeted, making hyphen/underscore variants collide.

Provisional: **What W7** Different request sent to the model · **Why Y1** Condition now matches too much

Your decision: What = W7, Why = Y1

### r006 · Kilo-Org/kilocode#B11597 · group R1

- **What (effect):** When the same file is visible in multiple split editor groups, the Visible files context sent to the model now omits duplicate entries. Before B it preserved one path per visible editor view, e.g. `['src/a.ts','src/b.ts','src/a.ts']`; after B `visibleFiles` is deduplicated to `['src/a.ts','src/b.ts']`.
- **Why (cause):** B rebuilt `visibleFiles` in `gatherEditorContext` by wrapping the combined visible text-editor and notebook-editor paths in `new Set(...)`. This deduplicates all paths, so ordinary text editors visible in multiple splits are affected even though B only intended to add notebook support.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r015 · OpenHands/OpenHands#B1588 · group R1

- **What (effect):** When micro-agent history containing a browser observation is serialized for a prompt, it now includes a top-level `"screenshot": "SECRET_RAW_SCREENSHOT_FOR_MICRO"`; before B the raw screenshot was stripped. This exposes screenshot data to the LLM and consumes prompt tokens, while B intended screenshots only for frontend display.
- **Why (cause):** B removed screenshot stripping from micro-agent `to_json` and added `BrowserOutputObservation.to_dict()` containing `dictionary['screenshot'] = self.screenshot`; the shared encoder now invokes this method when serializing micro-agent history, even though the added screenshot was meant for frontend display only.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r029 · OpenHands/OpenHands#B5576 · group R1

- **What (effect):** When the finish tool schema is sent to an LLM, it now includes an extra empty parameters object (`'parameters': {}`); previously it had no parameters key, and non-function-calling conversion described that no parameters were required rather than showing a bare Parameters line.
- **Why (cause):** B added `parameters={}` to the FinishTool definition. Since FinishTool is part of the default tool list and passes through the non-function-calling conversion, this new field is included whenever that tool is serialized, although B's config change was not meant to alter the finish tool schema.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r081 · QwenLM/qwen-code#B981 · group R1

- **What (effect):** When a streamed model response contains multiple mutating tool calls, GeminiChat now yields and records every chunk, including the second mutator and trailing text. Before B it stopped before the second mutating call, yielding `3 CHUNK events` and clipping `exec_tool` and later text from history.
- **Why (cause):** B deletes the `stopBeforeSecondMutator` stream wrapper and `isMutatorFunctionCall` helper, changing `for await (const chunk of this.stopBeforeSecondMutator(streamResponse))` to iterate `streamResponse` directly. Every streamed response now bypasses the mutator-count guard, so a second mutating call is no longer truncated.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r088 · aaif-goose/goose#B13239 · group R1

- **What (effect):** When a LiteLLM proxy's `/model/info` request transiently fails during a prompt-cache-disabled stream with vision unset, B caches that failure for 60s. After the endpoint recovers, later requests still fall back to 128k context instead of the recovered limit and omit `cache_control` breakpoints.
- **Why (cause):** B added an unconditional `model_info` lookup in `stream` whenever `supports_vision` is unset, before request creation. This lookup calls `get_or_fetch_models`, caching a transient `/model/info` failure even for prompt-cache-disabled requests that previously never fetched metadata, blocking later recovery.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r093 · aaif-goose/goose#B2169 · group R1

- **What (effect):** For Gemini/Vertex tool responses containing only image content, the payload previously kept just the `inline_data` image part; it now also adds a synthetic `"Tool call is done."` functionResponse, including when combined with other tool responses.
- **Why (cause):** B removed the `if !tool_content.is_empty()` guard around emitting a functionResponse and made the default `if text.is_empty()` unconditional. Image-only results have empty tool_content, so they now reach the default and emit a functionResponse despite B targeting empty tool results.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r096 · aaif-goose/goose#B5257 · group R1

- **What (effect):** In default auto mode with router disabled and gpt-4o, the system prompt no longer tells the model it is not chat-only and has tool access. Before, it included `Right now you are *NOT* in the chat only mode`; after, this is omitted while subagent tools remain.
- **Why (cause):** B removed the `else` branch in `PromptManager::build_system_prompt` that appended the non-chat-mode instruction whenever `goose_mode != "chat"`. Auto mode is not chat, so it now receives no extra instruction; B's prompt cleanup unintentionally dropped this default-mode guidance.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r103 · aaif-goose/goose#B6190 · group R1

- **What (effect):** In code-mode, plain-text MCP tool outputs that are valid JSON scalars (`42`, `true`, `null`, quoted strings) without structured content were kept as JS strings and forwarded as JSON strings; after B they are parsed into native number/boolean/null/string values, changing the forwarded payload's type.
- **Why (cause):** B added `parse_result_to_js` and changed tool-result conversion from `js_string!(result.as_str())` to `parse_result_to_js(&result, ctx)`. This helper unconditionally tries `serde_json::from_str` and `JsValue::from_json` on every result, so plain-text outputs that happen to be valid JSON scalars also enter this parsing path, although B targeted structuredContent/object access.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r182 · google-gemini/gemini-cli#B27045 · group R1

- **What (effect):** After MCP protocol negotiation, clients using HTTP or Streamable-HTTP MCP servers (including OAuth) no longer send the negotiated `mcp-protocol-version` header on subsequent requests; it was `2025-06-18` before B and is now undefined, so compliant servers may reject requests.
- **Why (cause):** B unconditionally wraps all URL transports in `new McpComplianceTransport(...)`, a renamed Xcode wrapper that forwards only start/close/send and has no `setProtocolVersion`; the client's negotiated version therefore never reaches the underlying HTTP transport, even though B targeted non-compliant tool results.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r192 · google-gemini/gemini-cli#B30180 · group R1

- **What (effect):** When older history is collapsed, plain user-attached images outside tool-response turns are now replaced by a text placeholder, whereas before they remained intact. The test's `USER_IMAGE_DATA` inlineData is preserved on G− but becomes `[Binary content omitted from previous turn to conserve memory]` on G+.
- **Why (cause):** B added an unconditional `if (part.inlineData)` branch inside `collapseOlderFunctionResponses`'s map over all older user turns, before checking `functionResponse`. It strips any inlineData, so it also reaches plain user image turns, although B intended to strip older multimodal tool payloads.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r208 · openai/codex#B2576 · group R1

- **What (effect):** When resuming an interrupted session with an unanswered function_call, the program previously sent a matching `function_call_output` with `"aborted"`; after B it sends `custom_tool_call_output` instead, leaving the call unanswered so the Responses API may reject the request with a 400.
- **Why (cause):** B generalized orphan-call synthesis by including `CustomToolCall` in missing calls and changing the mapped output to `ResponseItem::CustomToolCallOutput` for every missing call ID, so existing unanswered `FunctionCall` items also receive a custom-tool output.

Provisional: **What W7** Different request sent to the model · **Why Y3** Code runs without a needed check

Your decision: What = W7, Why = Y3

### r027 · OpenHands/OpenHands#B4057 · group R1

- **What (effect):** Gemini completion requests no longer include the four BLOCK_NONE `safety_settings` sent before B, so Gemini may block or filter content that previously passed. With `LLM(model='gemini-1.5-pro').completion`, the provider payload now lacks `safety_settings` instead of carrying the safety list.
- **Why (cause):** B's `llm.py` refactor removed the `gemini_safety_settings` construction and the conditional `'safety_settings': gemini_safety_settings` argument from the `litellm_completion` partial and async call, so all Gemini requests, not only retry paths, omit it.

Provisional: **What W7** Different request sent to the model · **Why Y6** Existing code path rewritten

Your decision: What = W7, Why = Y6

### r101 · aaif-goose/goose#B6035 · group R1

- **What (effect):** When a failed tool result is sent to Gemini, the program previously emitted a top-level text part such as `{"text":"Error: -32603: tool exploded"}`; after B it instead emits a `functionResponse` part containing that error text. Thus all error tool responses are now represented as function responses rather than plain text.
- **Why (cause):** B replaced the `Err(e)` branch in `format_messages` that pushed a plain text part with code constructing a `functionResponse` part while adding thought-signature metadata to tool responses. Because this branch handles every failed tool result, unrelated error responses are also routed through the new function-response construction.

Provisional: **What W7** Different request sent to the model · **Why Y6** Existing code path rewritten

Your decision: What = W7, Why = Y6

### r123 · anomalyco/opencode#B30482 · group R1

- **What (effect):** For Vercel AI Gateway users selecting the max reasoning variant of Gemini 2.5 Pro, the request now uses a thinking budget of 32768 instead of 24576; the high variant remains 16000. This is a changed value for `@ai-sdk/gateway` `gemini-2.5-pro`.
- **Why (cause):** B replaced the gateway branch's hardcoded max budget with `googleThinkingBudgetMax(id)`, a shared helper that returns 32768 for 2.5 Pro. Although B targeted SAP modelParams wrapping, this refactor also changed the gateway path.

Provisional: **What W7** Different request sent to the model · **Why Y6** Existing code path rewritten

Your decision: What = W7, Why = Y6

### r130 · anomalyco/opencode#B65494 · group R1

- **What (effect):** When a model calls the aliased `bash` tool with non-object arguments, the model-visible result changes: before B it was the original `raw` content followed by the plain bash→shell note; after B a `<tool-repair>` note is prepended before `raw` and reworded to `Call "shell" next time.` The original appended note is lost.
- **Why (cause):** B replaced A's `aliased` map and appended note with a `notes` WeakMap and unified `<tool-repair>` block; `execute.after` now prepends `content: [{ type: "text", text: note }, ...]` and uses `Call ... next time.` wording for every recorded call, including aliased bash calls, so the non-object-input case gets the new format instead of A's appended note.

Provisional: **What W7** Different request sent to the model · **Why Y6** Existing code path rewritten

Your decision: What = W7, Why = Y6

### r037 · OpenHands/OpenHands#B8310 · group R1

- **What (effect):** On Windows, creating the command-run tool now names it 'execute_bash' instead of the platform-adapted 'execute_powershell', even though its description and parameters still use powershell wording, leaving the tool name inconsistent with its schema.
- **Why (cause):** B replaced 'name=refine_prompt(\'execute_bash\')' in create_cmd_run_tool with the flat constant 'name=EXECUTE_BASH_TOOL_NAME', bypassing refine_prompt's win32 replacement; description still calls refine_prompt, so Windows reaches the mismatch unintentionally.

Provisional: **What W7** Different request sent to the model · **Why Y7** Fixed value or table changed

Your decision: What = W7, Why = Y7

### r104 · aaif-goose/goose#B6191 · group R1

- **What (effect):** All Gemini/Vertex Gemini requests now send the top-level system prompt under `systemInstruction` instead of `system_instruction`, so Gemini-compatible endpoints, proxies, request-log consumers, and fixtures expecting the old wire field name no longer match or work.
- **Why (cause):** B replaced manual payload construction in `create_request` with a serialized `GoogleRequest` struct marked `#[serde(rename_all = "camelCase")]`; this camel-cases the `system_instruction` field for every request, including situations B did not intend to alter.

Provisional: **What W7** Different request sent to the model · **Why Y7** Fixed value or table changed

Your decision: What = W7, Why = Y7

### r137 · cline/cline#B7947 · group R1

- **What (effect):** When streaming requests are made to the OpenAI-native `gpt-5-chat-latest` model with tools and a reasoning effort, the request now uses a `developer` system role and includes `reasoning_effort`; before B it used `system` and omitted reasoning effort, risking rejected or altered requests.
- **Why (cause):** B replaced model-ID switch checks with metadata flags and added `systemRole: "developer"` and `supportsReasoningEffort: true` to `gpt-5-chat-latest`; the handler now reads `model.info.systemRole` and `supportsReasoningEffort`, so this non-reasoning chat model receives those settings.

Provisional: **What W7** Different request sent to the model · **Why Y7** Fixed value or table changed

Your decision: What = W7, Why = Y7

### r083 · aaif-goose/goose#B10366 · group R1

- **What (effect):** When a provider streams reasoning in an earlier chunk and replays the same reasoning on a later tool-call chunk, G− kept one standalone copy plus one copy on the tool call; G+ removes the standalone but stores and sends the reasoning twice on the tool call (`Thinking(...)+Thinking(...)`).
- **Why (cause):** B replaced the single prior-thinking lookup with a loop that accumulates all prior thinking and merges it with `direct_thinking` (`merged.extend(direct_thinking)`) without deduplication. Because accumulation now runs even when direct thinking exists, replayed identical reasoning is counted twice.

Provisional: **What W7** Different request sent to the model · **Why Y8** Bug in the new code

Your decision: What = W7, Why = Y8

## W8 Wrong output or saved data (28)

_Text, files, paths, saved records, telemetry or cost and token estimates are changed, corrupted, or carry wrong or extra fields. What is sent to the model is W7; what is shown on screen is W10._

### r067 · QwenLM/qwen-code#B6029 · group R1

- **What (effect):** When core `resolvePath` receives the bare home-relative form `~/` (for example `/cd ~/` or tool path arguments), it previously returned the plain home directory; after B it returns the home directory with a trailing separator, changing the path string and breaking exact-path expectations and cache keys.
- **Why (cause):** B replaced `resolvePath`'s inline tilde handling with `expandTilde`, adding a special case `p === '~/'` that returns `os.homedir() + path.sep`. This new branch also catches the existing POSIX bare-home input, although B only intended to add Windows `~\` support.

Provisional: **What W8** Wrong output or saved data · **Why Y1** Condition now matches too much

Your decision: What = W8, Why = Y1

### r110 · anomalyco/opencode#B12601 · group R1

- **What (effect):** Relative Unix paths whose first segment contains a colon, such as `a:b.txt`, now gain an extra leading slash when encoded and in tab URLs, so a relative path is treated as absolute. Before B they stayed `a%3Ab.txt` and `file://a%3Ab.txt`; after B they become `/a%3Ab.txt` and `file:///a%3Ab.txt`.
- **Why (cause):** B added Windows drive-letter handling to `encodeFilePath`: `if (/^[A-Za-z]:/.test(normalized))` prepends `/`. This check also matches relative Unix filenames whose first segment starts with a letter and colon, so B's Windows normalization reaches and alters those unrelated paths.

Provisional: **What W8** Wrong output or saved data · **Why Y1** Condition now matches too much

Your decision: What = W8, Why = Y1

### r162 · google-gemini/gemini-cli#B18965 · group R1

- **What (effect):** For POSIX @ paths or search patterns containing a literal backslash before an ordinary character, the program previously preserved that backslash; after B it removes it, so the path no longer matches the intended file. For example, `file\name.txt` becomes `filename.txt`.
- **Why (cause):** B replaced `unescapePath`'s selective removal of backslashes before shell-special characters with a POSIX `filePath.replace(/\\(.)/g, '$1')`, which strips any backslash. This also reaches ordinary backslashes in @ paths and search patterns, although B only intended to generalize drag-and-drop path handling.

Provisional: **What W8** Wrong output or saved data · **Why Y1** Condition now matches too much

Your decision: What = W8, Why = Y1

### r211 · openai/codex#B930 · group R1

- **What (effect):** When a patch adds or updates file content that legitimately contains heredoc syntax such as `cat <<'EOF'`, the program previously preserved the text exactly; after B it silently deletes the `<<'EOF'` marker, corrupting the written file.
- **Why (cause):** B added preprocessing in `execApplyPatch` with an unanchored regex `.replace(/('|")?<<('|")EOF('|")/, "")` intended to strip model-added wrapper syntax. Because it scans the whole patch, it also matches legitimate heredoc markers inside file content, not only the wrapper.

Provisional: **What W8** Wrong output or saved data · **Why Y1** Condition now matches too much

Your decision: What = W8, Why = Y1

### r026 · OpenHands/OpenHands#B3776 · group R1

- **What (effect):** For synchronous LLM completions whose provider response content is empty or None (`''`), cost/usage accounting and response logging are now silently skipped instead of still being performed; the response is returned unchanged, but task cost can undercount and budget checks can become wrong.
- **Why (cause):** B's synchronous wrapper refactor placed response logging and `_post_completion(resp)` behind `if message_back:`. Empty response content makes this condition false, so cost accounting is skipped even though B's generalization of logging/empty-message handling was not meant to change accounting.

Provisional: **What W8** Wrong output or saved data · **Why Y2** Condition now matches too little

Your decision: What = W8, Why = Y2

### r143 · google-gemini/gemini-cli#B13188 · group R1

- **What (effect):** At scrollbar animation endpoints, when color inputs are shorthand, uppercase, or named, interpolateColor now returns original strings verbatim instead of normalized six-digit lowercase hex, changing terminal color rendering and the utility's stable return contract; e.g. `'#fff'` yields `'#fff'` rather than `'#ffffff'`.
- **Why (cause):** B added early returns in interpolateColor for factor <=0 or >=1, returning color1/color2 directly before tinygradient normalization. This reaches endpoint calls with shorthand, uppercase, or named colors, bypassing normalization although B aimed to handle empty inputs for NO_COLOR. Evidence: `if (factor <= 0 && color1) { return color1; }`.

Provisional: **What W8** Wrong output or saved data · **Why Y2** Condition now matches too little

Your decision: What = W8, Why = Y2

### r034 · OpenHands/OpenHands#B7691 · group R2

- **What (effect):** When building a runtime image from a non-Ubuntu base such as `debian:11`, the generated Dockerfile no longer includes `apt-get upgrade -y`, CVE package-removal commands, or the previous package setup; it now uses Ubuntu-oriented package setup instead.
- **Why (cause):** B edited the shared `Dockerfile.j2` template unconditionally, removing the `apt-get upgrade -y` and `apt-get remove` CVE lines and replacing the package list, so non-Ubuntu base images also get these changes although B targeted Ubuntu images.

Provisional: **What W8** Wrong output or saved data · **Why Y3** Code runs without a needed check

Your decision: What = W8, Why = Y3

### r082 · QwenLM/qwen-code#B981 · group R2

- **What (effect):** When reading text files through @-mentions or read_file, including directory reads, trailing spaces at line ends are now silently removed: content such as `'hello  \nworld\n'` was preserved before B but becomes `'hello\nworld\n'` after B.
- **Why (cause):** B's rework of `processSingleFileContent` calls `trimEnd` on text content unconditionally, so ordinary short file reads that B did not intend to alter reach the new cleanup path, not only truncated outputs.

Provisional: **What W8** Wrong output or saved data · **Why Y3** Code runs without a needed check

Your decision: What = W8, Why = Y3

### r131 · anomalyco/opencode#B67645 · group R1

- **What (effect):** During plugin activation, plugin-internal setup spans are now recorded by the configured tracer and exported as extra root spans; before B they were not recorded because activation dropped tracer visibility. The test sees `plugin.inner` change from absent to recorded (`Expected false, Received true`).
- **Why (cause):** B's plugin activation context rebuild now copies `Tracer.Tracer` from the parent context (adding `Tracer` handling in plugin.ts), so plugin-internal code runs with the parent tracer. This reaches plugin setup although B only aimed to clear parent spans on long-lived fibers.

Provisional: **What W8** Wrong output or saved data · **Why Y3** Code runs without a needed check

Your decision: What = W8, Why = Y3

### r181 · google-gemini/gemini-cli#B25816 · group R2

- **What (effect):** When generating a summary for a legacy `.json` session, the rewritten session file now gains derived top-level `userMessageCount` and `hasUserOrAssistantMessage` fields that were absent before; previously the original legacy record shape was preserved.
- **Why (cause):** B made `loadConversationRecord`/`parseLegacyRecordFallback` return enriched legacy records with `userMessageCount` and `hasUserOrAssistantMessage`, and summary generation now writes the loaded record back. This compatibility path therefore persists derived fields into legacy JSON although B only intended JSONL support.

Provisional: **What W8** Wrong output or saved data · **Why Y3** Code runs without a needed check

Your decision: What = W8, Why = Y3

### r200 · google-gemini/gemini-cli#B9150 · group R1

- **What (effect):** For valid model streams that include leading or trailing whitespace in response text, the program previously recorded and stored the text untrimmed; after B it trims the text before recording and history, so session transcripts silently lose that whitespace (`'  Hello world  '` becomes `'Hello world'`).
- **Why (cause):** B builds `responseText` from consolidated parts and applies `.trim()` before recording and validation. This new trimming reaches every valid response, including ordinary text with surrounding whitespace, although B only intended to reject empty or thought-only streams.

Provisional: **What W8** Wrong output or saved data · **Why Y3** Code runs without a needed check

Your decision: What = W8, Why = Y3

### r014 · OpenHands/OpenHands#B13909 · group R1

- **What (effect):** When a new Jira job is created, the program now saves a JiraConversation mapping with an empty `conversation_id` instead of the ID of the conversation it returns. Before, the persisted mapping matched the returned 32-character ID.
- **Why (cause):** B moved the `JiraConversation(conversation_id=self.conversation_id, ...)` save before `_create_v1_metadata`, which generates `self.conversation_id = uuid4().hex`. All new Jira jobs now persist before any ID exists, though B only meant to add V1 support.

Provisional: **What W8** Wrong output or saved data · **Why Y4** Steps run in a different order

Your decision: What = W8, Why = Y4

### r040 · OpenHands/OpenHands#B9589 · group R2

- **What (effect):** When creating a conversation, metadata is now saved before validating settings or applying the experiment variant: missing-settings requests error yet leave a stored record (`save_metadata` awaited), and saved metadata lacks the selected model (`llm_model=None`).
- **Why (cause):** B split `create_new_conversation` into `initialize_conversation` and `start_conversation`; `initialize_conversation` calls `save_metadata` with `ConversationMetadata` before the settings check and `run_conversation_variant_test`, omitting `llm_model=conversation_init_data.llm_model`.

Provisional: **What W8** Wrong output or saved data · **Why Y4** Steps run in a different order

Your decision: What = W8, Why = Y4

### r202 · google-gemini/gemini-cli#B9150 · group R3

- **What (effect):** When a model stream is rejected for lacking a finish reason or tool call, G− records no model message, while G+ persists the partial text (`'partial answer'`) to the session transcript before throwing, even though it never enters conversation history.
- **Why (cause):** B moved the response-recording block ahead of final stream validation and changed the check to `!responseText`; consequently, streams rejected for a missing finish reason still execute the recording block before the throw, although B only intended to reject empty or thought-only responses.

Provisional: **What W8** Wrong output or saved data · **Why Y4** Steps run in a different order

Your decision: What = W8, Why = Y4

### r004 · Kilo-Org/kilocode#B10952 · group R2

- **What (effect):** In non-git workspaces, calling plan_exit with no path now reports an absolute ~/.local/share plan path in the tool output and metadata, instead of the previous worktree-relative path such as `tmp/.../share/kilo/plans/<file>.md`.
- **Why (cause):** B replaced plan_exit's `path.relative(instance.worktree, ...)` with `PlanFile.display(file, instance)`. For a `/` worktree, display sets `root` to `ctx.directory`, and if the default ~/.local/share plan lies outside that root it returns `file` unchanged, yielding an absolute path; the custom-path helper was not intended to alter default-path display.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r024 · OpenHands/OpenHands#B2998 · group R1

- **What (effect):** When evaluation metadata is written, the JSON now uses spaced separators, serializes float config defaults as integers (`2`/`0`), and escapes non-ASCII text (`caf\u00e9 \u4e2d\u6587`); previously it was compact Pydantic JSON with `2.0`/`0.0` and literal `café 中文`.
- **Why (cause):** B added `LLMConfig.to_safe_dict` and routed metadata serialization through plain `json.dumps` to mask secrets; that path handles all evaluation metadata, so ordinary fields also bypass Pydantic’s compact, float-preserving, UTF-8-preserving serializer.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r041 · OpenHands/OpenHands#B9589 · group R3

- **What (effect):** When the draft editor is enabled, its LLM token and cost entries are no longer labelled separately: before B its metrics model name was `draft_editor:gpt-4o`, after B it is `gpt-4o`, so draft-editor costs become indistinguishable from main-model costs in aggregated metrics.
- **Why (cause):** B replaces locally constructed LLMs carrying explicit metrics with shared `llm_registry` lookups. The registry returns an LLM whose default `Metrics(model_name='gpt-4o')` lacks the draft-editor-specific prefix, so the draft-editor path inherits a generic model label even though B targeted broader LLM sharing.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r054 · QwenLM/qwen-code#B2446 · group R1

- **What (effect):** When shell command output exceeds truncation thresholds, the full output is saved to a temp file whose reported path changes: before B it used `shell_<hex>.output`; after B it uses `run_shell_command_<hex>.output`. Users relying on the former filename or path lose that naming.
- **Why (cause):** B replaced the shell tool's inline truncation setup, including its `shell_${...}` filename, with the generic `truncateToolOutput` helper. That helper builds names from `toolName`, and shell now passes `ShellTool.Name` (`run_shell_command`), so shell truncation flows through the shared naming logic and selects a different prefix unintentionally.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r119 · anomalyco/opencode#B22295 · group R1

- **What (effect):** When grep searches return matches—whether using absolute or relative paths, include globs, or partial inaccessible-path errors—the tool now preserves trailing newlines from match text, adding blank lines between grouped matches and before the inaccessible-paths note; previously output was cleanly formatted without these extra newlines, e.g. `const needle = 1\n`.
- **Why (cause):** B replaced grep's direct text parsing with shared `Ripgrep.Service.search`, which runs ripgrep with `--json` and maps `item.lines.text` directly into match text. That JSON text retains its trailing newline, so every grep search reaches the new path and formatting appends it.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r128 · anomalyco/opencode#B63444 · group R1

- **What (effect):** Scheduled Code Mode checks now give tool handlers and plugins a nondeterministic call ID: where G− supplied stable `call_msg_preservation_0`, G+ supplies `call_msg_preservation_<random-runId>:0`. This breaks deterministic correlation, deduplication, and telemetry across runs.
- **Why (cause):** B's runtime refactor builds each call context from `key: options.key`, the per-execution `<runId>:<callId>` key, and Tool.check now derives IDs from that key instead of the call index. Scheduled checks share this path, so they inherit a fresh UUID despite not being the intended target.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r132 · anomalyco/opencode#B67645 · group R2

- **What (effect):** When the warming plugin starts its background warming loop under a configured tracer, exported telemetry no longer contains the `WarmingPlugin.warm` span: G− emitted it, while G+ reports it absent (`Expected true, Received false`). Users lose visibility into warming-loop activity.
- **Why (cause):** B changed the warming loop's `warm` from `Effect.fn` to `Effect.fnUntraced` while generalizing parent-span clearing for long-lived background fibers. The untraced wrapper suppresses span creation in the warming loop too, although B only intended to detach its parent span.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r156 · google-gemini/gemini-cli#B17835 · group R1

- **What (effect):** When estimating tokens for text containing emoji or other astral Unicode, the program previously counted each Unicode code point once (`'😀'` returned 1); after B it counts UTF-16 code units separately (`'😀'` returns 2), roughly doubling the estimate and potentially causing premature context-window-overflow errors and chat compression.
- **Why (cause):** B replaced the code-point loop `for (const char of part.text)` with `estimateTextTokens`, which iterates UTF-16 indices using `text.charCodeAt(i)`. Astral characters are therefore counted as two surrogate code units, affecting all text estimation rather than only the intended tool-response optimization.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r161 · google-gemini/gemini-cli#B18752 · group R2

- **What (effect):** When submitting a highlighted reverse-search history entry containing surrounding whitespace or a trailing newline, the CLI now trims it before submission; previously it submitted the entry verbatim, as shown by `'  echo hi  '` reaching `onSubmit` untrimmed.
- **Why (cause):** B changed the reverse-search submit path from `handleSubmitAndClear(textToSubmit)` to `handleSubmit(textToSubmit)`. That handler computes `submittedValue.trim()` before forwarding to inputHistory, so reverse-search submissions now pass through trimming meant for ordinary submissions, although B targeted history-index reset.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r187 · google-gemini/gemini-cli#B29116 · group R1

- **What (effect):** When a workspace root's real directory name contains percent-encoded text such as `percent%20dir`, the program now reports and uses a decoded, nonexistent path (`percent dir`) instead of the literal canonical path (`percent%20dir`). This breaks workspace path consumers and sandbox setup for such projects.
- **Why (cause):** B changed `resolveAndValidateDir` to return `resolveToRealPath(absolutePath)` instead of `fs.realpathSync(absolutePath)`. That routes every workspace root through the generalized resolver, whose percent-decoding behavior now also applies to ordinary directory names, not only the Windows SFN cases B targeted.

Provisional: **What W8** Wrong output or saved data · **Why Y6** Existing code path rewritten

Your decision: What = W8, Why = Y6

### r053 · QwenLM/qwen-code#B2423 · group R1

- **What (effect):** When a PTY shell command emits an output line longer than the configured terminal width, final output previously preserved the line intact (a `100-character 'x' line`); now it wraps at `80 columns`, inserting newlines that corrupt JSON, URLs, paths and test output.
- **Why (cause):** B removed `REPLAY_TERMINAL_COLS = 1024` and made `replayTerminalOutput` accept configured `cols` and `rows`, passing `cols` from `shellExecutionConfig`. The replay terminal for all PTY final output now re-renders at the user's narrower width, wrapping long lines although B targeted encoding.

Provisional: **What W8** Wrong output or saved data · **Why Y7** Fixed value or table changed

Your decision: What = W8, Why = Y7

### r089 · aaif-goose/goose#B166 · group R1

- **What (effect):** When files with recognized extensions are read or shown, emitted code fences and synopsis file context now use lowercased language identifiers ('python', 'json', 'markdown') instead of Pygments' original display names ('Python', 'JSON', 'Markdown'); unknown extensions still yield ''.
- **Why (cause):** B changed the shared `get_language` helper in src/goose/toolkit/utils.py to return `lexer.name.lower()` instead of `lexer.name`, also changing its parameter annotation. This incidental modification applies to every caller, including existing code-fence and synopsis paths that B did not intend to alter.

Provisional: **What W8** Wrong output or saved data · **Why Y7** Fixed value or table changed

Your decision: What = W8, Why = Y7

### r058 · QwenLM/qwen-code#B4101 · group R1

- **What (effect):** After an idle gap, microcompaction metadata and debug logs report an inflated kept tool-result count: old error and already-cleared results outside the recent keep window are counted as kept (`toolsKept` 3 instead of 1), although only the old success is cleared and those results remain untouched.
- **Why (cause):** B replaced the single reference list with per-kind collections and computes `toolsKept` as `tool.length - toolsCleared`. Since the tool collection still includes error and already-cleared results and processing skips clearing them, they are counted as kept despite falling outside the keep window.

Provisional: **What W8** Wrong output or saved data · **Why Y8** Bug in the new code

Your decision: What = W8, Why = Y8

### r172 · google-gemini/gemini-cli#B24282 · group R1

- **What (effect):** When a user's settings contain the deprecated `experimental.plan` setting but no agent configuration, migration previously left `settings.agents` undefined; after B it also writes a spurious empty `agents: { overrides: {} }` section into the settings file.
- **Why (cause):** B added a `plan` migration inside `migrateExperimentalSettings` that sets the shared `modified` flag; the existing `if (modified)` block then persists `agentsSettings` with `agentsOverrides`, even though the plan migration never changed agents.

Provisional: **What W8** Wrong output or saved data · **Why Y8** Bug in the new code

Your decision: What = W8, Why = Y8

## W9 Search or listing returns different items (8)

_A file search, directory listing, glob, crawl, or discovery of skills, commands or sessions returns a different set of items or counts._

### r063 · QwenLM/qwen-code#B5038 · group R1

- **What (effect):** When crawling files in a non-git workspace via ripgrep, results now include empty directories as trailing-slash entries such as `empty/` and `empty/nested/`, whereas before only files and directories implied by those files (e.g. `src/`) were returned.
- **Why (cause):** B adds `collectDirectoryRows`, which recursively uses `fs.readdirSync` to gather every filesystem directory, and passes those as `extraDirectories` to `buildResultsFromFileSet` in the ripgrep path, seeding `dirSet` with directories no crawled file implies; this applies unconditionally to non-git crawls.

Provisional: **What W9** Search or listing returns different items · **Why Y3** Code runs without a needed check

Your decision: What = W9, Why = Y3

### r134 · charmbracelet/crush#B2542 · group R1

- **What (effect):** When HOME is unset, command discovery now also scans cwd-relative `.crush/commands` and `.config/crush/commands` as user command directories, loading repository files as user commands and duplicating project commands; previously it searched only XDG (if set) and project commands, or just project commands (`user:relhome`).
- **Why (cause):** B replaced guarded command-source setup with unconditional `home.Config()` and `home.Dir()` paths. With HOME unset, `Dir()` is empty, so `filepath.Join` produces relative `.config`/`.crush` paths; B removed the nonempty-home checks that previously skipped these sources (`filepath.Join(home.Config(), "crush", "commands")`).

Provisional: **What W9** Search or listing returns different items · **Why Y3** Code runs without a needed check

Your decision: What = W9, Why = Y3

### r129 · anomalyco/opencode#B6420 · group R1

- **What (effect):** When the same skill name exists in both `.opencode/skill` and `.claude/skills`, the program previously loaded the `.claude/skills` definition but now loads the `.opencode` one, silently changing the skill's description and instructions from "From claude directory." to "From opencode directory."
- **Why (cause):** B reordered skill discovery: it scans `.claude` directories first via `for (const dir of claudeDirs)` and `.opencode` directories afterward, whereas before `.opencode` came first and `.claude` last. Because `addSkill` overwrites duplicate names, the later `.opencode` scan now replaces the `.claude` skill, though B only intended to add global Claude skills.

Provisional: **What W9** Search or listing returns different items · **Why Y4** Steps run in a different order

Your decision: What = W9, Why = Y4

### r198 · google-gemini/gemini-cli#B8086 · group R1

- **What (effect):** When LS lists a directory and the caller explicitly excludes files via the `ignore` parameter, those files are now also counted and reported as gemini-ignored (and git-ignored), adding a wrong suffix such as `(1 gemini-ignored)`; before B they were silently excluded with no ignored-count suffix.
- **Why (cause):** B changed LS to run `filterFilesWithReport(relativePaths, ...)` over all directory entries before applying `this.shouldIgnore`; files the caller excluded via `ignore` therefore reach the ignore service and increment `geminiIgnoredCount`/`gitIgnoredCount`, even though B only meant to centralize ignore filtering.

Provisional: **What W9** Search or listing returns different items · **Why Y4** Steps run in a different order

Your decision: What = W9, Why = Y4

### r079 · QwenLM/qwen-code#B969 · group R1

- **What (effect):** Glob searches in workspaces containing common nuisance directories now return files inside them, e.g. `node_modules/pkg.txt`; before B such entries were filtered out and only `visible.txt` remained, after B they are included alongside normal results.
- **Why (cause):** B deleted the `ignore: this.config.getFileExclusions().getGlobExcludes()` option from the `glob(...)` call in GlobToolInvocation.execute. Centralized filtering now runs only afterward via `filterFilesWithReport`, which handles git/qwen ignores but not common directory excludes, so node_modules etc. are no longer excluded at discovery.

Provisional: **What W9** Search or listing returns different items · **Why Y6** Existing code path rewritten

Your decision: What = W9, Why = Y6

### r114 · anomalyco/opencode#B1762 · group R1

- **What (effect):** Users configuring absolute instruction glob patterns whose directory components contain wildcards or `**` no longer have matching files loaded: before B, nested files were returned (`['NESTED_A','NESTED_B']`); after B, the result is empty.
- **Why (cause):** B added an absolute-path branch that scans using `path.dirname(instruction)` as cwd and `path.basename(instruction)` as the glob. Wildcard or `**` directory components become a literal nonexistent cwd, so this branch also mishandles absolute globs, not just simple absolute paths.

Provisional: **What W9** Search or listing returns different items · **Why Y8** Bug in the new code

Your decision: What = W9, Why = Y8

### r149 · google-gemini/gemini-cli#B16487 · group R1

- **What (effect):** In a non-git workspace containing a .gitignore, file search and @ file-completion suggestions no longer exclude files matched by .gitignore: before B they returned only unignored files such as `keep.ts`, while after B they also include `ignored-git.ts`/`ignored.txt`; .geminiignore exclusions still apply.
- **Why (cause):** B's new `getAllIgnoreFilePaths` gates `.gitignore` on `this.gitIgnoreFilter`, which exists only for git repositories, and its non-git combined parser omits gitignore patterns; so non-git workspaces, not targeted by B, no longer supply .gitignore rules to search/completion.

Provisional: **What W9** Search or listing returns different items · **Why Y8** Bug in the new code

Your decision: What = W9, Why = Y8

### r180 · google-gemini/gemini-cli#B25816 · group R1

- **What (effect):** In metadata-only session loading/browser, when a session is rewound to its first user message but startup info/warning records remain, the session is now reported as having no user/assistant messages (`hasUserOrAssistantMessage` false) and omitted; before B it stayed true (`metadataOnly: true`).
- **Why (cause):** B replaced the single flag with per-message `messageKinds`, deletes entries on metadata-only rewind (`messageKinds.delete(removedId)`), and recomputes via `some((m) => m.isUserOrAssistant)`. Surviving non-chat records have no user/gemini kind, so the conservative true flag is lost—an unintended change for rewind metadata.

Provisional: **What W9** Search or listing returns different items · **Why Y8** Bug in the new code

Your decision: What = W9, Why = Y8

## W10 Screen shows something different (12)

_What the terminal or web interface displays changes: layout, visibility, colours, escape codes, duplicated lines or display timing._

### r206 · openai/codex#B15946 · group R1

- **What (effect):** In `/mcp`, when two configured MCP servers have names that sanitize to the same tool-name prefix, a tool is now duplicated and misattributed: it appears under both server entries, whereas before only its actual server listed it and the other showed none (`mcp__a_b__foo`, `Tools: foo`).
- **Why (cause):** B replaced the literal prefix construction in `new_mcp_tools_output` with `qualified_mcp_tool_name_prefix(server)`, which sanitizes server names by replacing hyphens with underscores. Distinct server names therefore share one prefix, so the `starts_with` filter matches the same tool for both servers, although B only intended hyphenated-name grouping.

Provisional: **What W10** Screen shows something different · **Why Y1** Condition now matches too much

Your decision: What = W10, Why = Y1

### r152 · google-gemini/gemini-cli#B17269 · group R1

- **What (effect):** When highlighting input containing an image path and a large-paste placeholder such as `[Pasted Text: 6 lines]`, the placeholder is now emitted as a `file` token instead of a `paste` token, losing distinct paste-token metadata and any type-based rendering or segment merging.
- **Why (cause):** B added paste-placeholder detection to `calculateTransformationsForLine`, pushing entries with `type: 'paste'` into the shared transformations list. Highlighting consumes that list and classifies transformations as file tokens, so paste placeholders now reach file-token handling although B did not intend to change their classification.

Provisional: **What W10** Screen shows something different · **Why Y3** Code runs without a needed check

Your decision: What = W10, Why = Y3

### r163 · google-gemini/gemini-cli#B20348 · group R1

- **What (effect):** When opening an external editor fails (e.g. the editor exits non-zero), users previously received one error message; now they receive two duplicate error messages in chat history (`2 UserFeedback events`).
- **Why (cause):** B moved editor spawning into `openFileInEditor`, which emits `[editorUtils] external editor error` on non-zero exit and rethrows; the unchanged caller catch still emits `[useTextBuffer] external editor error`. The failure path now passes through both layers, though B only meant to share editor opening.

Provisional: **What W10** Screen shows something different · **Why Y5** Error handling changed

Your decision: What = W10, Why = Y5

### r010 · OpenHands/OpenHands#B10193 · group R1

- **What (effect):** When consecutive CmdRunAction or generic Action events repeat the same thought string, the CLI previously displayed that thought for each event; after B, later occurrences are suppressed, so users no longer see the repeated thought (`call_count was 1 instead of 2`).
- **Why (cause):** B changed display_event to route CmdRunAction and generic Action thoughts through `display_thought_if_new(event.thought)` instead of direct display. That helper checks `recent_thoughts` and skips duplicates, so repeated thought strings in these events are suppressed even though B only intended markdown/styling changes.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r050 · QwenLM/qwen-code#B18616 · group R1

- **What (effect):** When expanding non-exec tool rows in Turn Calls or Trajectory Inspector, argument/result text with control characters now shows visible `\u001b` escapes, and capped payloads can drop characters, instead of rendering recorded `bad \x1b[31mred` text; shell details and JSON stay unchanged.
- **Why (cause):** B's new `capEscapedText` helper, which applies `sanitizeControlChars`, replaced raw truncation in shared `ToolCallDetail` and is also used by `ToolPayloadBlock`; this escaping now reaches all non-exec text payloads, though B only meant to add JavaScript highlighting for exec source.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r144 · google-gemini/gemini-cli#B13188 · group R2

- **What (effect):** With a custom theme whose gradient is empty but text.accent is configured, StatsDisplay custom titles now render in the default terminal color instead of the configured accent; before B they used `#CBA6F7`, after B the title has `{ bold: true }` and no color.
- **Why (cause):** B replaced StatsDisplay's gradient-or-accent fallback with shared `ThemedGradient` (`<ThemedGradient bold>{title}</ThemedGradient>`). That helper handles gradients of length >=2 or 1, but for an empty gradient returns plain `<Text {...props}>`, dropping the accent fallback; this path now also receives custom themes with `ui.gradient=[]`.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r166 · google-gemini/gemini-cli#B20414 · group R1

- **What (effect):** When the same queued-command error is triggered repeatedly while already displayed, before B it cleared 3 seconds after first appearing; after B each duplicate resets the timer, keeping the toast visible up to 3 seconds after the last repeat (`null at 3100ms`).
- **Why (cause):** B replaced the queue-error state/effect with `useTimedMessage` and changed `showMessage(msg: T | null)` so every non-null call clears and restarts the timeout (`if (msg !== null)`). Repeated identical error calls now reach this helper and restart its timer, although B did not intend to change duplicate-message expiry.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r176 · google-gemini/gemini-cli#B24945 · group R1

- **What (effect):** When an AskUser tool call is cancelled, the CLI now hides it from the tool history/tool group instead of showing its cancelled result (`ASK_CANCELLED_RESULT`), and pending history omits the trailing `borderBottom=true` slice. Users lose visible confirmation that the AskUser call was cancelled.
- **Why (cause):** B replaced `shouldHideToolCall` with new `isRenderedInHistory`/`isVisibleInToolGroup` predicates. Their AskUser branches only render Success or Error-with-result (`return ctx.status === CoreToolCallStatus.Success;`; `default: return false;`), so Cancelled now returns false. This centralization, aimed at `update_topic`, unintentionally changes cancelled AskUser visibility.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r210 · openai/codex#B60559 · group R1

- **What (effect):** When an ephemeral fork of a paginated thread is cut before a later turn and the opening user message contains only an image, the fork preview was empty before B but now becomes the synthesized `[Image]`.
- **Why (cause):** B replaced `preview_from_rollout_items`'s `UserMessageItem::message()` extraction with `user_message_preview(&user.as_legacy_user_message_event())`, which recognizes image-only input and synthesizes `[Image]`; the paginated/ephemeral fork fallback reaches this helper even for boundary forks.

Provisional: **What W10** Screen shows something different · **Why Y6** Existing code path rewritten

Your decision: What = W10, Why = Y6

### r169 · google-gemini/gemini-cli#B21206 · group R2

- **What (effect):** In a short terminal with workspace settings, after toggling a restart-required setting, the restart prompt appears but the `'Apply To'` scope selector is hidden; before B it stayed visible, letting users see and change the settings scope. The test uses `availableTerminalHeight=24` and expects the selector.
- **Why (cause):** B moved responsive layout into BaseSettingsDialog and changed the no-search height from 0 to 1 (`SEARCH_SECTION_HEIGHT = searchEnabled ? 5 : 1`). With the restart footer, that extra row reduces items fitting with scope, so the existing `<25` hide-scope condition triggers at height 24, though B intended only refactoring.

Provisional: **What W10** Screen shows something different · **Why Y7** Fixed value or table changed

Your decision: What = W10, Why = Y7

### r069 · QwenLM/qwen-code#B6421 · group R1

- **What (effect):** During streaming under a tight pending-height budget, a markdown table with only its header and separator is now clipped out of the live preview instead of showing its header box. Results change from `{keptLines:3, clipped:false}` to `{keptLines:1, clipped:true}`.
- **Why (cause):** B rewrote `fitPendingSlice`'s table cost, replacing flat `2 * dataRows + TABLE_CHROME_ROWS` with `contentRows + ... + TABLE_CHROME_ROWS`. `contentRows` always includes the header's wrapped height, so a header-only table is charged an extra row; this accounting also runs when `dataRows` is zero, though B targeted wrapped data rows.

Provisional: **What W10** Screen shows something different · **Why Y8** Bug in the new code

Your decision: What = W10, Why = Y8

### r136 · charmbracelet/crush#B3535 · group R2

- **What (effect):** When full help is opened in an active chat session, it now includes two blank key-binding entries and an extra help row, shrinking the chat area; before B it listed only the original entries (`Key="", Desc=""`).
- **Why (cause):** B added the `Chat.EndFollow` binding and inserted `k.Chat.EndFollow` into FullHelp's main and focus-main lists; because that binding has empty help metadata, FullHelp includes it even though B only intended to add a follow shortcut.

Provisional: **What W10** Screen shows something different · **Why Y8** Bug in the new code

Your decision: What = W10, Why = Y8

## W11 Action added or skipped (19)

_The program now does something extra (starts a service, opens a window, creates a repository or snapshot, makes an extra request), or no longer does something it used to (cleanup, events, notifications, hooks)._

### r068 · QwenLM/qwen-code#B6085 · group R1

- **What (effect):** In daemon turns with four or more parallel Agent calls, cancelling a permission request now starts only the first Agent and marks the rest skipped, instead of requesting permission for and starting all four concurrently (`requestPermission called 4 times`; `was canceled by the user`).
- **Why (cause):** B's `runBounded` special-cases `calls.length > DAEMON_INVALID_TOOL_PARAMS_THRESHOLD`, running early calls sequentially and, on permission cancellation, calling `fillPermissionSkippedFrom(i + 1)`; this loop-detection guard now intercepts ordinary concurrent Agent cancellation too.

Provisional: **What W11** Action added or skipped · **Why Y1** Condition now matches too much

Your decision: What = W11, Why = Y1

### r003 · Kilo-Org/kilocode#B10952 · group R1

- **What (effect):** In a fresh git worktree, starting plan mode and injecting the plan reminder no longer pre-creates the default `.kilo/plans` directory before the plan file is written. The directory remains missing, so later checks fail with `ENOENT` instead of finding it already present.
- **Why (cause):** B rewrote `insertPlanReminders` and added a plan-agent branch, `if (mode(input.agent.name) === "plan")`, that emits the prompt and `return`s before the old `ensurePlanDir` call. Ordinary plan agents now take this branch, so B's custom-plan-path change also bypasses directory creation.

Provisional: **What W11** Action added or skipped · **Why Y2** Condition now matches too little

Your decision: What = W11, Why = Y2

### r109 · aaif-goose/goose#B9970 · group R1

- **What (effect):** When a CLI headless turn runs against an existing conversation (e.g. resuming a session), SessionStart hooks no longer fire. Before B, the hook ran before SessionEnd; after B, only SessionEnd runs, so hook-driven session initialization is silently skipped (`SessionStart` then `SessionEnd`).
- **Why (cause):** B moved SessionStart emission into `Agent::reply`, gated by `is_first_turn` derived from `conversation.messages().is_empty()`, and removed the direct CLI emission. Resumed sessions already have messages, so the gate is false and the hook is skipped even though B only intended broader parity.

Provisional: **What W11** Action added or skipped · **Why Y2** Condition now matches too little

Your decision: What = W11, Why = Y2

### r195 · google-gemini/gemini-cli#B5792 · group R2

- **What (effect):** When IDE integration is disabled or the CLI exits after the IDE connection has already failed or been lost, the program no longer closes the live MCP client or clears IDE context. Before B, disconnect still called `client.close() once`; after B it makes `0` calls, leaking the client/transport.
- **Why (cause):** B added an early return in `IdeClient.disconnect()` when the status is already `Disconnected`, before cleanup. Intended to make disconnect idempotent, this guard also skips cleanup in the connection-lost situation, so the live client is never closed.

Provisional: **What W11** Action added or skipped · **Why Y2** Condition now matches too little

Your decision: What = W11, Why = Y2

### r002 · Kilo-Org/kilocode#B10850 · group R2

- **What (effect):** When an MCP or agent removal succeeds while the CLI client is disconnected, the extension now discards cached agents/config messages. A later webview reload or retry while still disconnected receives no `agentsLoaded`/`configLoaded`; before B it replayed the retained cache.
- **Why (cause):** B extracted removal into `remove-config-item` and supplied a `refresh` callback that clears cached agents/config before fetching, without the old `if (!this.client) return` guard. Thus successful removal while disconnected invokes cache clearing even though no CLI client exists.

Provisional: **What W11** Action added or skipped · **Why Y3** Code runs without a needed check

Your decision: What = W11, Why = Y3

### r085 · aaif-goose/goose#B11339 · group R1

- **What (effect):** When loading a stored session that lacks enabled_extensions state and the client supplies no MCP servers, the program previously rebuilt extensions from config, storing `developer`; after B it leaves them empty (`got []`), so the session starts with no tools.
- **Why (cause):** B changed `prepare_session_for_activation` so it rebuilds extensions only when `!mcp_servers.is_empty()`, removing the `EnabledExtensionsState::from_extension_data(...).is_none()` fallback. Sessions with missing extension state and no client MCP servers therefore skip rebuilding, although B targeted MCP merging.

Provisional: **What W11** Action added or skipped · **Why Y3** Code runs without a needed check

Your decision: What = W11, Why = Y3

### r102 · aaif-goose/goose#B6035 · group R2

- **What (effect):** When a Gemini response contains a functionCall part with no args field, the program previously ignored it; after B it creates a tool request with `arguments: None` and sends it into the agent's tool flow.
- **Why (cause):** B removed the `if let Some(params)` guard around tool-request creation, computing `let arguments = parameters.map(...)` and unconditionally calling `tool_request_with_metadata`; this generalized signature handling now also processes function calls whose args are absent.

Provisional: **What W11** Action added or skipped · **Why Y3** Code runs without a needed check

Your decision: What = W11, Why = Y3

### r107 · aaif-goose/goose#B7057 · group R1

- **What (effect):** On app launch, when bundled extensions are already loaded and a later extensions refresh fails, G− keeps the loaded extensions and warnings, while G+ clears them to `extensionsList=[]` and `warnings=[]`; every launch also performs a redundant second extensions fetch.
- **Why (cause):** B removed the `if (!hasBundledExtensions)` guard, so the sync path now always runs and unconditionally reloads via `const refreshedResponse = await apiGetExtensions();`. That second fetch also runs when bundled extensions already exist, and its rejection reaches the outer catch before state is set.

Provisional: **What W11** Action added or skipped · **Why Y3** Code runs without a needed check

Your decision: What = W11, Why = Y3

### r142 · google-gemini/gemini-cli#B13015 · group R1

- **What (effect):** When checkpointing is disabled, a2a replace/write_file calls now still create shadow Git snapshots and checkpoint files, and may fail if Git is unavailable; before B they only resolved replacement content and wrote no checkpoints. Evidence: `checkpointing disabled`, `createFileSnapshot`.
- **Why (cause):** B added an unconditional checkpoint block in `Task.scheduleToolCalls` that filters `EDIT_TOOL_NAMES` and calls `processRestorableToolCalls` without checking `config.getCheckpointingEnabled()`, so it also runs when checkpointing is disabled.

Provisional: **What W11** Action added or skipped · **Why Y3** Code runs without a needed check

Your decision: What = W11, Why = Y3

### r056 · QwenLM/qwen-code#B3735 · group R1

- **What (effect):** When a session has a configured sessionTokenLimit and its history exceeds that limit, sending another message now emits `session_token_limit_exceeded` and skips auto-compaction; before B it emitted `ChatCompressed` and continued the turn after compressing.
- **Why (cause):** B moved auto-compression into GeminiChat via `this.getChat().tryCompress(...)`/the chat stream to generalize it, but GeminiClient's sessionTokenLimit gate still runs before that call, so an over-limit send is rejected before the relocated compression can reduce tokens.

Provisional: **What W11** Action added or skipped · **Why Y4** Steps run in a different order

Your decision: What = W11, Why = Y4

### r194 · google-gemini/gemini-cli#B5792 · group R1

- **What (effect):** When exit cleanup is invoked without awaiting, as in the headless Google-login exit path, only the first registered synchronous callback runs before return/exit; later cleanups such as UI unmount, console patcher cleanup, and IDE disconnect are skipped (`['first','second']` becomes `['first']`).
- **Why (cause):** B made `runExitCleanup` async and changed its loop to `await fn()`, to support async cleanup such as IDE disconnect. Awaiting even a synchronous callback yields control, so callers that invoke cleanup without awaiting—like the headless login quit path—reach `process.exit(0)` before later callbacks run.

Provisional: **What W11** Action added or skipped · **Why Y4** Steps run in a different order

Your decision: What = W11, Why = Y4

### r197 · google-gemini/gemini-cli#B7605 · group R1

- **What (effect):** When `.gemini/settings.json` is malformed, the CLI now exits with the configuration error before cleaning stale checkpoint temp files, leaving files from earlier sessions behind; previously it cleaned them before reporting the error. The test shows `cleanupCheckpoints` called 0 times instead of 1.
- **Why (cause):** B moved error throwing into `loadSettings`, adding `if (settingsErrors.length > 0)` and `throw new FatalConfigError` before returning. Because `main()` calls `loadSettings()` before `await cleanupCheckpoints()`, malformed settings now throw earlier, skipping cleanup even though B only intended centralizing settings errors.

Provisional: **What W11** Action added or skipped · **Why Y4** Steps run in a different order

Your decision: What = W11, Why = Y4

### r178 · google-gemini/gemini-cli#B25079 · group X1

- **What (effect):** On Unix, when terminating a process with escalation requested and the process-group kill fails, the program no longer immediately sends SIGKILL to the individual PID; instead it sends SIGTERM, waits `SIGKILL_TIMEOUT_MS`, then sends SIGKILL, delaying forced termination.
- **Why (cause):** B rewrote `killProcessGroup`'s Unix branch, wrapping `process.kill(-pid, initialSignal)` in an inner try/catch and applying the `escalate` SIGTERM-then-wait path afterward. Previously a failed group kill entered the outer catch and immediately SIGKILLed the PID; now failure is ignored and escalation continues.

Provisional: **What W11** Action added or skipped · **Why Y5** Error handling changed

Your decision: What = W11, Why = Y5

### r001 · Kilo-Org/kilocode#B10850 · group R1

- **What (effect):** When a user successfully removes an MCP server from Agent Behaviour settings, including servers configured in both project and global scopes, the extension no longer displays the "Successfully removed …" information notification; before B it showed one per successful scope removal (`showInformationMessage` twice), after B it shows none.
- **Why (cause):** B replaced KiloProvider's inline MCP removal with the extracted `removeMcp(this.removeConfigItemCtx, name)` helper. That helper removes through MarketplaceInstaller directly, bypassing `MarketplaceService.remove`, where successful-removal notifications were emitted, so the same removal path now skips them.

Provisional: **What W11** Action added or skipped · **Why Y6** Existing code path rewritten

Your decision: What = W11, Why = Y6

### r092 · aaif-goose/goose#B2125 · group R1

- **What (effect):** On macOS, when a goose://bot deep link is pending and the renderer later emits `react-ready`, the app now opens an additional chat window and starts a second backend; before B it created no extra chat or backend for that event (`startGoosedCalls 1`, `createdWindows 1`).
- **Why (cause):** B replaced react-ready's extension/sessions-only dispatch with `handleProtocolUrl(pendingDeepLink)`, whose shared `processProtocolUrl` includes a bot branch calling `createChat`. Thus a pending bot link, previously skipped by react-ready, now reaches that branch and triggers another chat creation.

Provisional: **What W11** Action added or skipped · **Why Y6** Existing code path rewritten

Your decision: What = W11, Why = Y6

### r175 · google-gemini/gemini-cli#B24941 · group R1

- **What (effect):** AppRig eval cases that supply files in a plain, non-git workspace now get a git repository initialized and committed, so the agent under test sees a git-aware environment instead of a plain directory. Before B, `src/app.txt` was written with no `.git`; after B, `.git exists`.
- **Why (cause):** B exported the file-setup helper as `prepareWorkspace` and reused it for AppRig cases; that helper runs `git init --initial-branch=main` and commits. Thus file-only AppRig setups that previously just wrote files now also create a repository.

Provisional: **What W11** Action added or skipped · **Why Y6** Existing code path rewritten

Your decision: What = W11, Why = Y6

### r009 · Kilo-Org/kilocode#B9746 · group R1

- **What (effect):** After replying 'always' to one permission, other pending same-session permissions covered by that approval are auto-resolved, but no `permission.replied` event is emitted for them; previously each drained request emitted a Replied event with reply 'always'. Clients can leave stale prompts open.
- **Why (cause):** B replaced reply's inline same-session drain loop with `yield* drainCovered(pending, approved, DeniedError)`. That shared helper calls `Bus.publish` with `void` instead of yielding it, so auto-resolved sibling requests skip event publication even though B only meant to generalize draining.

Provisional: **What W11** Action added or skipped · **Why Y8** Bug in the new code

Your decision: What = W11, Why = Y8

### r020 · OpenHands/OpenHands#B19256 · group R1

- **What (effect):** When the automation backend exits during startup and the launcher tears down the stack, it now wrongly respawns the static frontend during shutdown, logging `Restarting (1/3)` and force-killing it later, instead of stopping it once as before.
- **Why (cause):** B wrapped the static frontend in `superviseService` and made `spawnService` call `onUnexpectedExit` for nonzero/signal exits; teardown SIGTERM during an automation startup failure is not marked `shuttingDown`, so it schedules a restart.

Provisional: **What W11** Action added or skipped · **Why Y8** Bug in the new code

Your decision: What = W11, Why = Y8

### r021 · OpenHands/OpenHands#B19256 · group R2

- **What (effect):** If the launcher is shut down shortly after an ingress crash, it now spawns a new ingress while shutting down instead of cleanly stopping everything. Previously SIGTERM logged `Shutting down...`, exited 0, and left only the failed ingress (`event: exit`); now a second ingress (`event: stay`) starts.
- **Why (cause):** B wrapped ingress/static in new `superviseService`, whose `onUnexpectedExit` schedules `setTimeout(launch, restartDelayMs)` without cancellation or a `shuttingDown` guard. If shutdown starts during that delay, the queued restart still launches a replacement during stopServices, though B intended only crash recovery.

Provisional: **What W11** Action added or skipped · **Why Y8** Bug in the new code

Your decision: What = W11, Why = Y8

