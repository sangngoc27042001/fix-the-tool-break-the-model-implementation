# Scope batch S-a: expanded vs preserved (42 events)

Question: does B add a new kind of situation where the repair action runs (expanded), or is the trigger the same and only the action does more / the code only moved (preserved)?

Answer column: leave empty to accept the suggestion, or write the label.

## 1. Kilo-Org/kilocode#B9989 (lean): suggest **expanded**

- B: https://github.com/Kilo-Org/kilocode/pull/9989  A: https://github.com/Kilo-Org/kilocode/pull/7312
- Repair action: when the user edits a setting in the Settings panel, the program keeps the change in a draft (dirty flag, save bar) and writes it only when the user clicks Save, doing nothing if nothing is pending
- Why: Autocomplete settings (`autocomplete.enableAutoTrigger`, `enableSmartInlineTaskKeybinding`, `enableChatAutocomplete`, `model`) were saved immediately at G- through `updateAutocompleteSetting`. At G+ they go into `settingsDraft`, mark the panel dirty and are written only by `saveConfig`, so a new kind of setting enters. If the action is read narrowly as only the empty-draft early return, it is preserved.
- Evidence: `const isDirty = createMemo(() => has(draft()) || has(settingsDraft())) ... if (!configDirty && !settingsDirty) return ... updateSetting(`autocomplete.${key}`, value)`
- Rule: S3, S4; DeepSeek runs: expanded,preserved,preserved
- Your answer: 

## 2. OpenHands/OpenHands#B18051 (lean): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/18051  A: https://github.com/OpenHands/OpenHands/pull/18030
- Repair action: when a failed API call has no readable response body, the program shows the user-facing "Disconnected (...)" connection message or the caller's fallback instead of the client's raw transport text
- Why: The `!hasApiErrorResponse` branch now passes the whole error to `getUserFacingConnectionErrorMessage`, which according to PR B also checks an axios error's `cause` chain. Network or timeout failures that are reported only in the cause chain now get the connection wording. Separately, A's server-message extraction for SDK `HttpError` reaches `retrieveAxiosErrorMessage` and its 25 callers, including the global QueryCache/MutationCache toast. Nothing left. Strict K3 would read the cause-chain change as the same trigger.
- Evidence: `PR B: "For those the result is the same, except that an axios error's `cause` chain is now also checked"; G+: return getUserFacingConnectionErrorMessage(error) || fallback;`
- Rule: R1, S4 (K3 considered); DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 3. OpenHands/OpenHands#B18776 (lean): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/18776  A: https://github.com/OpenHands/OpenHands/pull/18041
- Repair action: when an automation record keeps its repositories in `preset_metadata.repos`, the program lifts the entries with a non-empty `url` onto `Automation.repositories` (falling back to the legacy top-level `repository`)
- Why: The URL check is the same, and adding `provider` alone would be a bigger action (K3). But B imports `withPresetSources` into `automation-setup-panel.tsx`, and PR B says that after Save the page and list show the saved automation. So the PATCH result of an edit is now lifted too, a call site that did not run the lift before (A applied it only in getAutomation/listAutomations). The call itself is cut from the input.
- Evidence: `G+ automation-setup-panel.tsx: import { withPresetSources } from "#/utils/automation-preset-sources"; PR B: "After Save, the automation's page and the list show the saved automation."`
- Rule: R1, S4 (K3 for provider); DeepSeek runs: expanded,preserved,preserved
- Your answer: 

## 4. QwenLM/qwen-code#B11881 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/11881  A: https://github.com/QwenLM/qwen-code/pull/6708
- Repair action: when building standalone release archives, the program stages the lockfile-pinned native packages and bundles the target's variant into each archive (fail closed when required, otherwise warn) so the runtime import resolves
- Why: A new kind of case enters: the `@lydell/node-pty` wrapper and prebuilds for the web terminal, with their own `copyNodePtyAddon` step (node runtime only), a warn-or-fail gate (`QWEN_STANDALONE_REQUIRE_NODE_PTY_PREBUILD`) and lockfile pins. The clipboard handling is unchanged. A strict K3 reading of only the unconditional staging call (more specs per run) would give preserved.
- Evidence: `...readClipboardPackageSpecs(), ...readNodePtyPackageSpecs(), ... if (args.runtime === 'node') { copyNodePtyAddon(packageRoot, target, args.nativeModulesDir); }`
- Rule: S4 (boundary 1); K3 considered; DeepSeek runs: preserved,expanded,preserved
- Your answer: 

## 5. QwenLM/qwen-code#B15635 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/15635  A: https://github.com/QwenLM/qwen-code/pull/13882
- Repair action: when a QQ delivery fails with a permanent code (`RETRY_EXHAUSTED`, `ACTIVE_MSG_DISABLED`, `FALLBACK_FAILED`), the program stops retrying it and drops or rejects the delivery as permanent
- Why: The cron-flush and cancelled-stash sites only move from inline code lists to `isPermanentDeliveryError` (same cases). The new `pushProactive` override uses the same predicate to reject permanent failures as `ChannelProactiveDeliveryError('permanent')` instead of letting the base wrapper label them retryable. So unattended deliveries enter: loop prompts, webhook-task prompts, background/named-task responses and the daemon's deliverProactive. Lean because the action there is reclassify-and-rethrow, not drop.
- Evidence: `if (isPermanentDeliveryError(err)) { throw new ChannelProactiveDeliveryError('permanent', err.message, { cause: err }); }  // base ... labels them retryable`
- Rule: S4, S3; DeepSeek runs: expanded,preserved,preserved
- Your answer: 

## 6. QwenLM/qwen-code#B2368 (lean): suggest **preserved**

- B: https://github.com/QwenLM/qwen-code/pull/2368  A: https://github.com/QwenLM/qwen-code/pull/1428
- Repair action: when `/memory show --project` or `--global` runs, the program reads the memory file under the configured context filename instead of hard-coded `QWEN.md`
- Why: The trigger (the two subcommands) is the same, and both still resolve configured names under the same directories. B only makes the action read every configured filename (`getAllGeminiMdFilenames`) instead of the current one, which is a bigger action under K3. Skipping empty files is a degenerate-input guard. If a file under a non-primary configured name counts as a new situation, it would be expanded.
- Evidence: `for (const filename of getAllGeminiMdFilenames()) { ... if (content.trim().length > 0) results.push(...) }  // G-: path.join(workingDir, getCurrentGeminiMdFilename())`
- Rule: S5/K3, S1; DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 7. QwenLM/qwen-code#B7028 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/7028  A: https://github.com/QwenLM/qwen-code/pull/5179
- Repair action: when ACP `setModel` persists a selection, the program overwrites the persisted `model.baseUrl` disambiguator (empty-string tombstone, or now the exact route baseUrl) so a stale baseUrl from an earlier pick cannot redirect the next launch
- Why: The write still runs under `persistDefault ?? true` in every G- case (id-only and runtime selectors still write ''). A new situation enters: an ACP client choosing one of several same-id routes by an opaque `ACP_ROUTE_ID_PREFIX` selector now persists that route's exact baseUrl, which is A's remember-the-provider behavior. Rejecting unknown or stale opaque selectors is invalid input. Lean because `resolveAcpModelOption` is not shown. If it also resolves plain `modelId(authType)` selectors, those write a baseUrl instead of clearing it, but the stale value is still overwritten.
- Evidence: `this.settings.setValue(persistScope, 'model.baseUrl', resolvedRoute && !resolvedRoute.isRuntime ? (resolvedRoute.baseUrl ?? '') : '');`
- Rule: S3, R2, S1; DeepSeek runs: expanded,preserved,unknown
- Your answer: 

## 8. QwenLM/qwen-code#B8525 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/8525  A: https://github.com/QwenLM/qwen-code/pull/8472
- Repair action: when a DashScope Qwen request carries thinking knobs that conflict (request-level, config-tier and extra_body `reasoning_effort`, `thinking_budget`, `enable_thinking`), the program resolves them so one compatible knob ships and the higher-priority layer wins
- Why: New conflict cases now trigger resolution on tiered Qwen models. An `enable_thinking: false` with no string `reasoning_effort` is canonicalized to `'none'`. `reasoning_effort: 'none'` with a `thinking_budget` drops the budget (G- returned early on 'none'). A request-level or extra_body `thinking_budget` selected by `selectDashScopeThinkingKnob` now beats a config-tier effort. Stripping nullish knobs is a degenerate guard, and the old effort-vs-budget/enable_thinking conflicts still resolve. Lean because A's only changed line is the `requestParams` cast: read narrowly (the request-level override copy), it would be preserved.
- Evidence: `if (isTieredEffortModel && effort === 'none') { ... delete merged['thinking_budget']; }  // G-: if (typeof effort !== 'string' || effort === 'none') return;`
- Rule: S3, S1/K2; DeepSeek runs: expanded,expanded,preserved
- Your answer: 

## 9. aaif-goose/goose#B11109 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/11109  A: https://github.com/aaif-goose/goose/pull/10620
- Repair action: when the program reads a provider HTTP response body, it bounds the read by the response deadline (and now a byte limit) and, for error bodies, falls back to an empty body if the read fails
- Why: The deadline-bounded body read moves into read_response_body_with_limit, which B also calls for successful JSON bodies (handle_response and the non-streaming OpenAI chat/responses paths via read_json_response), so success-body reads are a new situation for it. The byte limit only makes the action do more (S5), and oversized bodies count as degenerate input (K2). If the reviewer limits the action to error-body reads, the trigger !status.is_success() is unchanged and the label is preserved.
- Evidence: `G+: `let json: serde_json::Value = read_json_response(response).await?;` (was `response.json().await`); handle_response -> read_json_response_with_limit`
- Rule: S4, S5/K3, K2; DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 10. aaif-goose/goose#B13226 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/13226  A: https://github.com/aaif-goose/goose/pull/10189
- Repair action: when an Anthropic response carries a typed error object, the program maps the error type to a specific ProviderError (auth, rate limit, credits, server) so the error propagates instead of being a generic failure
- Why: B extracts the mapping into the exported error_for_type, adds the type request_too_large (now ContextLengthExceeded), and the title says stream errors are surfaced, which points to a second call site in the Anthropic SSE stream. That call site is cut from the input (R1). The /models error path keeps the same mapping, so nothing leaves.
- Evidence: `G+: `pub fn error_for_type(...)` with `Some("request_too_large") => ProviderError::ContextLengthExceeded(details)`; title "surface stream errors"`
- Rule: R1, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 11. aaif-goose/goose#B13805 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/13805  A: https://github.com/aaif-goose/goose/pull/12079
- Repair action: when the model only supports certain reasoning-effort levels, the program clamps the configured thinking effort to the closest supported level (low/high/max) before advertising or sending it
- Why: The hard-coded GLM-5.3/Kimi-K3 check becomes catalog-driven closest_thinking_effort(provider_name, ...). The PR text says this now also covers Z.AI glm-5.3 and glm-5.2 (thinking levels instead of token budgets). The helper body is not shown, so it cannot be confirmed that the Databricks GLM-5.3/Kimi-K3 aliases still resolve; the PR does not say they leave.
- Evidence: `G+: `model_config.closest_thinking_effort(provider_name, configured).or(configured)`; PR: "glm-5.2 | no thinking | high | high | max"`
- Rule: R1, R11; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 12. aaif-goose/goose#B2011 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/2011  A: https://github.com/aaif-goose/goose/pull/1425
- Repair action: when a tool response is sent to Gemini, the program combines the tool-result contents into one functionResponse text (defaulting to "Tool call is done." when empty)
- Why: A new match arm makes embedded-resource contents (Content::Resource, e.g. the developer view tool's file output) part of the combined text; before B they were dropped. This is a new kind of content the action handles (boundary pattern 1), not just more text from the same case. If the reviewer reads S5/K3 strictly (same trigger, the action extracts more), the label is preserved.
- Evidence: `G+ adds `Content::Resource(r) => Some(r.get_text()),` to the filter_map building the functionResponse text`
- Rule: Boundary 1, S5/K3; DeepSeek runs: contracted,expanded,preserved
- Your answer: 

## 13. aaif-goose/goose#B5791 (lean): suggest **preserved**

- B: https://github.com/aaif-goose/goose/pull/5791  A: https://github.com/aaif-goose/goose/pull/3558
- Repair action: when an OpenAI-compatible provider returns an error status whose body reports a context-length problem, the program raises ContextLengthExceeded instead of a generic request failure
- Why: B routes handle_status_openai_compat through the shared map_http_error_to_provider_error. Context-length errors are still detected for 400 (phrase check) and 413, and the 404 branch B adds is a different action. The possible narrowings (404 bodies with context-length errors, and errors flagged only by the code field, since the check now reads only the message text) are rare forms. They depend on OpenAIError::is_context_length_exceeded, whose body is not shown. If the reviewer counts them as real use cases, the label is contracted.
- Evidence: `G+: `if !status.is_success() { ... return Err(map_http_error_to_provider_error(status, payload)); }`; 400 arm: `check_context_length_exceeded(&payload_str)` with `extract_message()``
- Rule: S4, S1/K2, Boundary 8; DeepSeek runs: preserved,expanded,preserved
- Your answer: 

## 14. aaif-goose/goose#B6190 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/6190  A: https://github.com/aaif-goose/goose/pull/6177
- Repair action: when an MCP tool schema has a recognizable type form (enum, oneOf const, anyOf, type), the program renders a precise type in the code-mode tool signature instead of a vague one
- Why: extract_type_from_schema now recurses into array items and object properties, so nested schemas (for example output_schema properties or enums inside items) are a new place where the type extraction runs. Before B it stopped at plain "array"/"object". If the reviewer treats this as the same trigger with a richer output, the label is preserved (S5/K3).
- Evidence: `G+: `Some(Value::String(s)) if s == "object" => { ... extract_type_from_schema(schema) ... format!("{name}{opt}: {ty}") }``
- Rule: Boundary 1, S5/K3; DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 15. aaif-goose/goose#B6464 (lean): suggest **preserved**

- B: https://github.com/aaif-goose/goose/pull/6464  A: https://github.com/aaif-goose/goose/pull/4331
- Repair action: when a CLI session is resumed, the program reloads the extensions saved in the session's extension state (falling back to the enabled extensions) and saves the state after setup
- Why: The resume trigger (`session_config.resume` -> EnabledExtensionsState else get_enabled_extensions) is unchanged. B only reorganizes how new sessions resolve recipe and CLI-flag extensions and renames the save to persist_extension_state. Dropping the extensions_override branch affects only the corner case of `goose run --recipe` combined with resume (PR diff: override came from recipe.extensions).
- Evidence: `G+: `if session_config.resume { ...EnabledExtensionsState::from_extension_data(&s.extension_data)... .unwrap_or_else(get_enabled_extensions) } else { resolve_extensions_for_new_session(...) }``
- Rule: S4, S5/K3, Boundary 8; DeepSeek runs: expanded,preserved,expanded
- Your answer: 

## 16. anomalyco/opencode#B12601 (lean): suggest **preserved**

- B: https://github.com/anomalyco/opencode/pull/12601  A: https://github.com/anomalyco/opencode/pull/12424
- Repair action: when the frontend builds a file:// URL from a path, the program percent-encodes each path segment
- Why: The encoder runs on every path with no condition, both before and after B. B only normalizes backslashes and the drive letter first, so Windows paths that already passed through the encoder now come out correct. That is the action doing more, not a new trigger. If the reviewer counts Windows paths as a new platform situation, the label is expanded.
- Evidence: `G+ encodeFilePath: `let normalized = filepath.replace(/\\/g, "/")`; `if (/^[A-Za-z]:/.test(normalized)) normalized = "/" + normalized``
- Rule: S5/K3, S6; DeepSeek runs: preserved,preserved,expanded
- Your answer: 

## 17. anomalyco/opencode#B14316 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/14316  A: https://github.com/anomalyco/opencode/pull/13541
- Repair action: when a non-2.5 Gemini model is used through @ai-sdk/google or google-vertex, the program maps the selected reasoning effort to a thinkingLevel variant
- Why: For Gemini 3.1 models a new effort value, "medium", is added to the list the mapping covers, so selecting medium on a 3.1 model now runs the mapping (boundary pattern 1, new item in the list). If the reviewer sees this as the same model trigger with one more variant, the label is preserved (S5/K3).
- Evidence: `G+: `let levels = ["low", "high"]; if (id.includes("3.1")) { levels = ["low", "medium", "high"] }``
- Rule: Boundary 1, S5/K3; DeepSeek runs: expanded,expanded,preserved
- Your answer: 

## 18. anomalyco/opencode#B1769 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/1769  A: https://github.com/anomalyco/opencode/pull/831
- Repair action: when MCP tools are registered, the program sanitizes names (replacing whitespace and, after B, hyphens with underscores) in the tool key
- Why: Sanitization now also applies to MCP tool names with hyphens or spaces (for example get-file -> get_file). Before B only the server name was sanitized, so this is a new kind of input the regex matches. If the reviewer sees this as the same per-tool trigger doing more, the label is preserved (S5/K3).
- Evidence: `G+: `const sanitizedToolName = toolName.replace(/[-\s]+/g, "_")`; `result[sanitizedClientName + "_" + sanitizedToolName] = tool``
- Rule: Boundary 1, S5/K3; DeepSeek runs: preserved,preserved,expanded
- Your answer: 

## 19. anomalyco/opencode#B25721 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/25721  A: https://github.com/anomalyco/opencode/pull/1428
- Repair action: when an Azure (or Azure Cognitive Services) model is loaded, the program picks the SDK entry point the deployment needs (responses API by default, chat with useCompletionUrls)
- Why: selectAzureLanguageModel adds a new case: SDKs without `responses` (the Anthropic SDK on Azure) now resolve through sdk.messages/chat. Before B they called the undefined sdk.responses. The responses and chat routes for OpenAI SDKs are unchanged. If the reviewer limits the action to choosing the responses API, the label is preserved, since only a broken path changes.
- Evidence: `G+: `if (useChat && sdk.chat) return sdk.chat(modelID); if (sdk.responses) return sdk.responses(modelID); if (sdk.messages) return sdk.messages(modelID)``
- Rule: S4, R2; DeepSeek runs: expanded,preserved,expanded
- Your answer: 

## 20. anomalyco/opencode#B42648 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/42648  A: https://github.com/anomalyco/opencode/pull/10303
- Repair action: when the Google Vertex provider is configured, the program sets GOOGLE_VERTEX_ENDPOINT to the hostname that matches the location (global vs regional)
- Why: The multi-region locations `eu` and `us` are a newly matched case that now gets the REP hostname (aiplatform.eu.rep.googleapis.com) instead of the broken eu-aiplatform host. The global and standard regional cases are kept (the PR says so). If the reviewer reads it as the same always-run action with a new output, the label is preserved.
- Evidence: `G+ googleVertexEndpoint: `if (location === "eu" || location === "us") return `aiplatform.${location}.rep.googleapis.com```
- Rule: Boundary 1; DeepSeek runs: expanded,expanded,preserved
- Your answer: 

## 21. anomalyco/opencode#B63022 (lean): suggest **preserved**

- B: https://github.com/anomalyco/opencode/pull/63022  A: https://github.com/anomalyco/opencode/pull/62827
- Repair action: when a stored OAuth credential's token is refreshed, the program re-reads the row under the shared credential lock, skips the refresh if another process already rotated it, and saves only if the row is unchanged
- Why: B moves the read-check-refresh-compare-and-swap sequence from mcp/oauth.ts into Credential.refresh, and the MCP connection calls it with the same stale rule (`current.refresh === token`). The PR title calls it a refactor that shares the refresh. The provider-login caller in integration.ts is cut from the input, so it cannot be checked whether provider logins newly gain the stale check (then the label is expanded).
- Evidence: `Title B: "refactor(core): share OAuth credential refresh between provider logins and MCP"; G+: `credentials.refresh(id, { stale: (current) => current.refresh === token, ... })``
- Rule: S4, R11; DeepSeek runs: preserved,expanded,preserved
- Your answer: 

## 22. Kilo-Org/kilocode#B11133 (sure): suggest **expanded**

- B: https://github.com/Kilo-Org/kilocode/pull/11133  A: https://github.com/Kilo-Org/kilocode/pull/9450
- Repair action: when a `permission.asked` SSE event carries a `directory`, the program records that directory by request ID so the permission reply is routed to the backend instance that owns the request
- Why: Recording moves from each KiloProvider's filter callback into KiloConnectionService's `sse.onEvent`, before provider filtering, into one shared map. New situations enter: events when no provider is subscribed, and replies (manual or auto-approve) from a provider other than the one that saw the event. Clearing the map on reconnect only drops requests of a dead server, so no real use case leaves.
- Evidence: `sse.onEvent((event, directory) => { ... this.handlePermissionEvent(event, directory) ...  getPermissionDirectory: (id) => this.connectionService.getPermissionDirectory(id)`
- Rule: S4, R1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 23. Kilo-Org/kilocode#B13229 (sure): suggest **expanded**

- B: https://github.com/Kilo-Org/kilocode/pull/13229  A: https://github.com/Kilo-Org/kilocode/pull/12560
- Repair action: when a webview reports a focus change, the program sets VS Code context keys so focus-aware shortcuts dispatch to the right target
- Why: The old `webviewFocusChanged` -> `focusContext` path is kept. B adds a new message type `agentManagerFocusChanged` and new context keys (`focusTargetContext.prompt/mainTerminal/sideTerminal`), so focus changes inside the Agent Manager prompt and its terminals now set context keys too. Nothing left.
- Evidence: `if (message.type !== "agentManagerFocusChanged") return ... this.setFocusTarget(target)  // contexts.prompt, contexts.mainTerminal, contexts.sideTerminal`
- Rule: S4 (boundary 1); DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 24. OpenHands/OpenHands#B18419 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/18419  A: https://github.com/OpenHands/OpenHands/pull/17237
- Repair action: when a launch would fall back to the legacy `agent_settings` path, the program keeps a profile that has restricted `secret_refs` (or whose detail cannot be read) on the server-resolved profile path
- Why: The guard moves into the shared `resolveConversationLaunch`/`launchConversation`, which new call sites now use: child-conversation launches (`child-conversation-launch.ts` imports `launchConversation`) and `/new` (PR title). Before B these created conversations without the guard. The override path keeps the profile anyway, so no real use case loses its protection.
- Evidence: `child-conversation-launch.ts G+: import { launchConversation } from "#/hooks/mutation/resolve-conversation-launch"; title: keep the profile on per-launch LLM picks and in /new`
- Rule: S4, R1, R2; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 25. OpenHands/OpenHands#B18686 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/18686  A: https://github.com/OpenHands/OpenHands/pull/16860
- Repair action: when a skill is a public catalog skill that is not on the enabled allow-list (or is on the deny-list), the program filters it out so it is not loaded
- Why: The allow-list check used to apply only to skills in the bundled `SKILLS_CATALOG` (`isCatalogSkill`). B makes the predicate injectable, and `publicSkillTest(catalog)` treats every server-reported skill with `origin === "public"` as allow-listed. Server public skills that are not bundled now enter, starting with the new agent-profile editor call site. The default stays `isCatalogSkill`, so the old callers keep their cases.
- Evidence: `isPublic: (name: string) => boolean = isCatalogSkill ... return !isPublic(skillName) || enabled.has(skillName); publicSkillTest: catalog.filter((skill) => skill.origin === "public")`
- Rule: S4 (boundary 1); DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 26. OpenHands/OpenHands#B2998 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/2998  A: https://github.com/OpenHands/OpenHands/pull/1943
- Repair action: when an LLMConfig is serialized, the program masks the sensitive fields `api_key`, `aws_access_key_id`, `aws_secret_access_key` as '******' (or None if empty)
- Why: `__str__` keeps the same fields, now taken from `LLM_SENSITIVE_FIELDS`. B adds `to_safe_dict()`, a new dict-serialization path that applies the same masking, used for evaluation metadata (PR title: evaluation leaks api_key in metadata). Nothing left.
- Evidence: `def to_safe_dict(self): ... if k in LLM_SENSITIVE_FIELDS: ret[k] = '******' if v else None`
- Rule: S4, R1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 27. QwenLM/qwen-code#B11684 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/11684  A: https://github.com/QwenLM/qwen-code/pull/8169
- Repair action: when the Responses endpoint rejects a replayed reasoning id, the program drops the incompatible reasoning item or downgrades it to an assistant message with its visible summary before retrying
- Why: For rejected items the trigger is unchanged, and removing their call group, outputs and media follow-up is only a bigger action (K3). Two new situations enter. A kept, non-rejected reasoning item whose successor was removed with another rejected unit is now downgraded or dropped (`unitDroppedOriginals.has(successor)`). In `cleanOrphanedFunctionCalls`, reasoning items whose whole following call group is orphaned are now removed. No old case leaves.
- Evidence: `if (successor !== undefined && unitDroppedOriginals.has(successor)) { changed = true; ... finalized.push({ type: 'message', role: 'assistant', ...`
- Rule: S5/K3 (bigger action), S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 28. QwenLM/qwen-code#B13833 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/13833  A: https://github.com/QwenLM/qwen-code/pull/9540
- Repair action: when the execCommand copy fallback runs, the program appends the hidden textarea inside the focused element's enclosing Radix layer (`[role="dialog"]` or popper wrapper) and restores focus afterwards
- Why: The layer lookup now goes down into `shadowRoot.activeElement` and climbs shadow hosts (`root.host`). A dialog or popover reached through Shadow DOM is now found, where G- fell back to `document.body`. B also adds a new caller, the `SelectionCopyMenu` popover copy buttons (`writeClipboardText`). Light-DOM cases resolve the same way.
- Evidence: `while (previousFocus?.shadowRoot?.activeElement) previousFocus = previousFocus.shadowRoot.activeElement; ... ancestor = root instanceof ShadowRoot ? root.host : null;`
- Rule: S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 29. QwenLM/qwen-code#B18726 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/18726  A: https://github.com/QwenLM/qwen-code/pull/13627
- Repair action: when a sdk-java CI job runs on the self-hosted ECS pool (trusted triggers), the workflow runs the pool hygiene steps (restore workspace ownership, clean stale .qwen) and the self-hosted Maven setup so the job survives hosted-queue starvation
- Why: B turns the mysql-integration hygiene and Maven steps into YAML anchors (`&sdk_java_restore_workspace`, `&sdk_java_clean_stale_qwen`, `&sdk_java_setup_pool_maven`) and, per the title, routes the Hosted Java E2E lanes (Hosted process fault gates / MySQL 8.4, hosted-failover-e2e, which was `ubuntu-latest` at G-) to ECS reusing them. The G+ job bodies are cut, but the anchors and the title agree. mysql-integration is unchanged.
- Evidence: `title: fix(ci): run Hosted Java E2E lanes on ECS; G+: - &sdk_java_restore_workspace / - &sdk_java_clean_stale_qwen / - &sdk_java_setup_pool_maven`
- Rule: R1, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 30. QwenLM/qwen-code#B3723 (sure): suggest **preserved**

- B: https://github.com/QwenLM/qwen-code/pull/3723  A: https://github.com/QwenLM/qwen-code/pull/2763
- Repair action: when plan mode is active and a tool's confirmation type is `info`, the program lets it continue to the normal approval flow instead of blocking it
- Why: The plan-mode check moves verbatim into the shared `isPlanModeBlocked` and is called from the same two sites (CoreToolScheduler and ACP Session). The `info` exception is unchanged. Treating `finalPermission === 'default'` as needing confirmation is described in the code as an edge case of getDefaultPermission, so no real situation enters.
- Evidence: `export function isPlanModeBlocked(...) { return isPlanMode && !isExitPlanModeTool && !isAskUserQuestionTool && confirmationDetails?.type !== 'info'; }`
- Rule: S4 (moved), S1; DeepSeek runs: preserved,expanded,preserved
- Your answer: 

## 31. QwenLM/qwen-code#B4153 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/4153  A: https://github.com/QwenLM/qwen-code/pull/2698
- Repair action: when a subagent's model selector names a model (bare id, `authType:modelId`, or `fast`), the program builds a dedicated ContentGenerator with the resolved model and authType instead of inheriting the parent's
- Why: Selection now goes through `resolveModelId` with `resolveAuthTypeForBareModel`. Two cases enter: a bare model id configured only under another authType now resolves to that authType (cross-auth), and a `fast` selector whose configured fastModel is authType-qualified is parsed instead of being used raw with the parent's authType. Models found under the current authType resolve as before.
- Evidence: `const configuredModel = context.getAvailableModels().find((model) => model.id === modelId); return configuredModel?.authType ?? context.currentAuthType;`
- Rule: boundary 1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 32. QwenLM/qwen-code#B7651 (sure): suggest **preserved**

- B: https://github.com/QwenLM/qwen-code/pull/7651  A: https://github.com/QwenLM/qwen-code/pull/5073
- Repair action: when the always-loaded context is estimated to exceed 15% of the model's context window, the program adds a startup warning in `Config.getWarnings()`
- Why: At G- the managed auto-memory section was appended into `userMemory` (`appendToUserMemory`). At G+ it is kept in `autoMemoryPrompt` and joined back with `getUserMemory()` before the same `buildMemoryContextWarning` check. The measured content and threshold are the same; only the warning wording changes.
- Evidence: `G+: this.buildMemoryContextWarning([this.getUserMemory(), this.autoMemoryPrompt]...); G-: this.setUserMemory(this.memoryManager.appendToUserMemory(memoryContent, ...))`
- Rule: S4 (moved), S5/K3; DeepSeek runs: expanded,preserved,preserved
- Your answer: 

## 33. QwenLM/qwen-code#B8763 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/8763  A: https://github.com/QwenLM/qwen-code/pull/8663
- Repair action: when an environment key is on the hardcoded loader/project-env denylist, the program refuses to apply it from project env (and scrubs inherited loader keys from daemon/ACP processes)
- Why: `isHardcodedProjectEnvExclusion` (one of A's changed lines) now also matches the numbered git-config pairs `GIT_CONFIG_KEY_<n>` and `GIT_CONFIG_VALUE_<n>`, so new keys are rejected. The title says the loader denylist is extended. The scrub trigger `isLoaderEnvKey` and its call sites stay. The snapshot and ref-counted restore change only what happens after close, not when the scrub runs.
- Evidence: `const HARDCODED_PROJECT_ENV_EXCLUSION_PATTERNS = [/^git_config_key_\d+$/u, /^git_config_value_\d+$/u]; ... HARDCODED_PROJECT_ENV_EXCLUSION_PATTERNS.some((p) => p.test(lowerKey))`
- Rule: boundary 1, R2; DeepSeek runs: expanded,preserved,preserved
- Your answer: 

## 34. QwenLM/qwen-code#B9917 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/9917  A: https://github.com/QwenLM/qwen-code/pull/9834
- Repair action: when JSON data is embedded in a tag-delimited envelope, the program escapes `<`, `>`, `&` to `\u003c`, `\u003e`, `\u0026` so the data cannot close or open tags
- Why: A's full escaping lived only in the Goal continuation serializer. B moves it into `escapeJsonTagCharacters` and calls it from new places that escaped only `<` before: ToolSearch `<function>` schema blocks, team plan-approval envelopes, screen-context `<appshot_json>` capture and the insight report's inline `<script>` data. The Goal path is unchanged.
- Evidence: `PR B: "Replaces the duplicated inline `<` escaping in tool search, team approval payloads, screen context capture, and insight template rendering. Extends coverage to `>`, `&`"`
- Rule: S4; DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 35. aaif-goose/goose#B11916 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/11916  A: https://github.com/aaif-goose/goose/pull/11220
- Repair action: when a provider does not report a cost for a usage chunk, the program estimates the cost from configured or canonical catalog pricing
- Why: New providers and models now get an estimate: chatgpt_codex resolves to OpenAI public rates, Azure Foundry deployments are re-tagged to their underlying model, and case-insensitive lookups like Phi-4 resolve. Unknown deployments were already unpriced, so no real use case leaves.
- Evidence: `PR B: "`chatgpt_codex` is added as a canonical alias for `openai`"; test `assert_cost("chatgpt_codex", "gpt-5.6-sol", 24.0)``
- Rule: R1, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 36. aaif-goose/goose#B5825 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/5825  A: https://github.com/aaif-goose/goose/pull/5257
- Repair action: when subagents should not be offered (gemini models, now also non-autonomous mode or no extensions), the program leaves the subagent tool out of the tool list
- Why: The action is an exclusion, and B adds a new situation that triggers it: a session with no extensions loaded (plus the non-Auto goose mode check in subagents_enabled). The gemini case stays, so nothing leaves.
- Evidence: `G+ subagents_enabled: `!self.extension_manager.list_extensions().await.map(|ext| ext.is_empty()).unwrap_or(true)`; PR B: "Disallow subagents with no extensions"`
- Rule: Boundary 6, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 37. anomalyco/opencode#B1762 (sure): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/1762  A: https://github.com/anomalyco/opencode/pull/624
- Repair action: when the config lists extra instruction files, the program resolves each entry to files and adds them to the system prompt
- Why: Absolute paths and ~/ paths in `instructions` are now resolved with a glob in their own directory. Before B they only went through globUp from the working directory, which does not handle them (issue #1763). Relative entries keep the old path, so nothing leaves.
- Evidence: `G+: `if (instruction.startsWith("~/")) ...`; `if (path.isAbsolute(instruction)) { matches = await Array.fromAsync(new Bun.Glob(path.basename(instruction)).scan(...)) }``
- Rule: S4, R1; DeepSeek runs: expanded,expanded,preserved
- Your answer: 

## 38. google-gemini/gemini-cli#B12651 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/12651  A: https://github.com/google-gemini/gemini-cli/pull/10611
- Repair action: when memory is refreshed, the program reloads hierarchical GEMINI.md memory using the configured trust, import format and file-filtering settings and updates the config and file count
- Why: B extracts the reload into the exported core helper refreshServerHierarchicalMemory, and the title says memory now reloads on extension load and unload, a new situation besides /memory refresh. That call site is cut (extensionLoader.ts not shown), but the helper is exported and emits MemoryChanged.
- Evidence: `Title B: "Reload gemini memory on extension load/unload + memory refresh refactor"; G+: `export async function refreshServerHierarchicalMemory(config: Config)``
- Rule: R1, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 39. google-gemini/gemini-cli#B17311 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/17311  A: https://github.com/google-gemini/gemini-cli/pull/15348
- Repair action: when an MCP stdio server is spawned, the program redacts sensitive environment variables from the environment passed to it
- Why: Redaction now also runs when the user disabled it (forced `enableEnvironmentVariableRedaction: true`) and over the server's own config env. GEMINI_API_KEY, GOOGLE_API_KEY and GOOGLE_APPLICATION_CREDENTIALS are added to the never-allowed set. The extension-setting allowlist covers variables that were not passed at all before, so no real use case leaves.
- Evidence: `G+: `sanitizeEnvironment({...process.env, ...getExtensionEnvironment(...), ...(mcpServerConfig.env || {})}, {..., enableEnvironmentVariableRedaction: true})`; added 'GEMINI_API_KEY'`
- Rule: Boundary 1, Boundary 6, R3; DeepSeek runs: preserved,expanded,expanded
- Your answer: 

## 40. google-gemini/gemini-cli#B19012 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/19012  A: https://github.com/google-gemini/gemini-cli/pull/18954
- Repair action: when a tool call is shown in the tool group UI, the program hides calls that a specialized UI handles (in-progress or result-less errored Ask User calls)
- Why: The hiding helper becomes shouldHideToolCall, which also hides WriteFile and Edit calls made in Plan Mode (approvalMode stored on the call). More calls being hidden means the action runs in more situations. The PR keeps the Ask User cases.
- Evidence: `PR B: "hides 'WriteFile' and 'Edit' tool operations ... executed while the agent is in Plan Mode"; G+: `!shouldHideToolCall({ displayName, status, approvalMode, hasResultDisplay })``
- Rule: R1, Boundary 6; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 41. google-gemini/gemini-cli#B29883 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/29883  A: https://github.com/google-gemini/gemini-cli/pull/16420
- Repair action: when string-width throws on a Unicode sequence while measuring display width, the program falls back to counting code points
- Why: getCachedStringWidth, which holds the crash fallback, is now registered as Ink's width function and replaces direct stringWidth calls in InputPrompt. Ink layout, wrapping and cursor measurement, plus prompt hit-testing, are new call sites where the fallback runs. The SARA AM replacement only changes the measured value.
- Evidence: `G+ interactiveCli.tsx: `setStringWidthFunction(getCachedStringWidth);`; PR: "Replaced direct `stringWidth` calls in ... InputPrompt.tsx with `getCachedStringWidth`"`
- Rule: S4, R1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 42. openai/codex#B15239 (sure): suggest **expanded**

- B: https://github.com/openai/codex/pull/15239  A: https://github.com/openai/codex/pull/9043
- Repair action: when a turn is interrupted, the program records a model-visible <turn_aborted> marker in history so the model does not repeat the aborted work
- Why: The marker is extracted into interrupted_turn_history_marker, which its doc comment says is shared by the real interrupt path and by interrupted fork snapshots (new fork snapshot modes). Forking a thread mid-turn is a new situation where the marker is written. The fork call site in thread_manager.rs and truncation.rs is cut from the input.
- Evidence: `G+: `/// Shared model-visible marker used by both the real interrupt path and /// interrupted fork snapshots.` `pub(crate) fn interrupted_turn_history_marker()``
- Rule: R1, S4; DeepSeek runs: expanded,expanded,expanded
- Your answer: 
