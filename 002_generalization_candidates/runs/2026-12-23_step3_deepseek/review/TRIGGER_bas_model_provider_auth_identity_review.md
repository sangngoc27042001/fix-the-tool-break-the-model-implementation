# Model, provider, auth identity (8 items)

Question: does **Model, provider, auth identity** apply to the trigger condition of this event?

## 1. OpenHands/OpenHands#B14316: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/14316
- Repair action: When a started conversation becomes ready and has pending queued messages, the program delivers them to the agent server's events endpoint (B picks the route prefix by agent kind).
- Decision path: After the task is set READY in the start flow: session_api_key present (defensive), then pending messages non-empty in _process_pending_messages; agent_kind only selects the URL path.
- Why: agent_kind only chooses which endpoint path the delivery uses; it does not decide whether pending messages are delivered.
- Evidence: `router_path = _agent_kind_to_router_path(agent_kind)`
- Rule: S3/S5 (form of action, not trigger); Step 1
- Your answer: 

## 2. OpenHands/OpenHands#B18228: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/OpenHands/OpenHands/pull/18228
- Repair action: when the tab boots with a URL that names a registered backend, or (new in B) only an org with the locked cloud backend registered, the program adopts and persists that selection instead of the stored backend
- Decision path: readInitialSelection calls readBackendSelectionFromUrl and B's new readLockedCloudOrgFromUrl (each parses the query string, checks param presence and registered-backend membership, and returns a selection or null); readInitialSelection tests each result in its own if and calls writeStoredActiveBackend.
- Why: The LOCKED_CLOUD_BACKEND_ID test checks whether a specific backend is in the registered-backends list (a lookup in registry state), not a model, provider kind or auth type.
- Evidence: `if (!backends.some((backend) => backend.id === LOCKED_CLOUD_BACKEND_ID)) {`
- Rule: R9
- Your answer: 

## 3. OpenHands/OpenHands#B19300: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: The ids tested are git/Jira integration ids and a deployment mode, not an LLM model, provider or auth type.
- Evidence: `if (reportsGitProvider && GIT_PROVIDER_INTEGRATION_IDS.has(id) && !builtIns.has(id)) {`
- Rule: taxonomy basis 2
- Your answer: 

## 4. QwenLM/qwen-code#B3451: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/3451
- Repair action: On Windows, the program merges PATH-like environment keys (Path, PATH, ...) into one canonical PATH before spawning a process; B extracts the helper and also applies it to MCP stdio servers.
- Decision path: normalizePathEnvForWindows checks process.platform === 'win32' and filters env keys by key.toLowerCase() === 'path'; the new call site in createTransport runs on the stdio branch (mcpServerConfig.command set, no SDK/auth-provider/httpUrl/url branch taken).
- Why: The authProviderType branches only select HTTP-style transports earlier in createTransport; they are not changed by B and do not separate stdio use cases of the PATH repair.
- Evidence: `mcpServerConfig.authProviderType === AuthProviderType.GOOGLE_CREDENTIALS`
- Rule: R6
- Your answer: 

## 5. QwenLM/qwen-code#B3707: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/3707
- Repair action: when a subagent's model selector is not 'inherit' (or an in-process spawn supplies authOverrides.authType), the program builds a dedicated per-agent ContentGenerator view so the subagent uses the selected model/provider without changing the parent Config
- Decision path: buildRuntimeContentGeneratorView calls parseSubagentModelSelection(config.model) and returns undefined `if (selection.inherits)`, otherwise creates the view; createPerAgentConfig builds it only `if (authOverrides?.authType)`.
- Why: The decision depends on the subagent's model selector and the auth type override.
- Evidence: `if (authOverrides?.authType) {`
- Rule: prompt basis boundary (model/provider)
- Your answer: 

## 6. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: The pressure threshold uses the model's catalog token limit.
- Evidence: `originalTokenCount >= threshold * tokenLimit(model)`
- Rule: taxonomy basis 2
- Your answer: 

## 7. QwenLM/qwen-code#B4153: suggest **yes** (sure; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/4153
- Repair action: when a subagent's model selector resolves to a concrete model (bare id, authType:model, or fast, now with cross-auth resolution), the program builds a dedicated per-agent content generator instead of inheriting the parent
- Decision path: buildRuntimeContentGeneratorView calls resolveModelOverride -> resolveModelId (inherit -> undefined, fast -> fastModel, bare id -> auth type via configured models) and returns early when it is undefined, else calls createRuntimeContentGeneratorView.
- Why: The decision uses the model selector, fast model and the auth types that contain the model.
- Evidence: `if (currentModels.some((model) => model.id === modelId)) {
      return context.currentAuthType;`
- Rule: prompt boundary (model/provider)
- Your answer: 

## 8. google-gemini/gemini-cli#B28472: suggest **yes** (sure; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/28472
- Repair action: When cached credentials are ADC-type credentials (formerly external_account_authorized_user or service_account, now any type other than authorized_user), the program builds a GoogleAuth client from them instead of the OAuth2 flow.
- Decision path: In initOauthClient, the loop over loaded credentials calls the isAdcCredentials predicate (type field != 'authorized_user'); the ADC client is returned only if getAccessToken yields a token, failures fall through.
- Why: The predicate tests the credential type, which is an authentication type.
- Evidence: `return typeof type === 'string' && type !== 'authorized_user';`
- Rule: taxonomy basis 2
- Your answer: 
