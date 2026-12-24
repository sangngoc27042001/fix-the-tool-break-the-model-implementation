# Permission, trust, approval state (11 items)

Question: does **Permission, trust, approval state** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B7159: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/Kilo-Org/kilocode/pull/7159
- Repair action: when the user approves or denies permission patterns as 'always', the program builds allow/deny rules from the pending request's valid patterns and persists them to global config
- Decision path: Inline in saveAlwaysRules: the pending request is looked up in s.pending; B changed validRules to metadata.rules plus always; each pattern is kept if it is in the caller's approvedAlways / deniedAlways sets; Config.updateGlobal runs when newRules is non-empty.
- Why: The deciding lists are the user's always-approve / always-deny choices for a permission request, which is approval state.
- Evidence: `if (approvedSet.has(pattern)) newRules.push({ permission, pattern, action: "allow" })`
- Rule: prompt boundary (data being examined)
- Your answer: 

## 2. QwenLM/qwen-code#B11524: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/QwenLM/qwen-code/pull/11524
- Repair action: when a tool's registration status is 'deferred' (e.g. not covered by the permissions allowlist), the program registers it through the permission-deferred factory instead of dropping it
- Decision path: registerLazyTool (B extracted it) tests the status returned by PermissionManager.getToolRegistrationStatus (allowlist, deny rules, tools.eager) and calls registerPermissionDeferredFactory for 'deferred'.
- Why: The deciding value is the permission manager's registration result computed from permission allow/deny rules, an authorization result rather than a plain setting.
- Evidence: `status = permissionManager ? await permissionManager.getToolRegistrationStatus(toolName) : 'registered';`
- Rule: taxonomy basis 11
- Your answer: 

## 3. QwenLM/qwen-code#B12531: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/12531
- Repair action: when a saved permission or disabled-tool rule names an MCP tool by its pre-normalization (raw or legacy) spelling, the program still matches it to the normalized registered tool (B narrowed this: legacy aliases only with a preserved server boundary, grants guarded against colliding servers, and a restrictive-only fallback for deny/ask lists)
- Decision path: matchesRule's MCP branch picks `restrictive && canonicalCtxToolName.startsWith('mcp__') ? matchesToolPattern(...) : matchesMcpName(...)` and returns false on no match; matchesMcpName/matchesMcpPattern compare the rule against registered, raw and published legacy spellings (resolveLegacyMcpSpelling requires the alias in toolAliases); matchesRestrictiveMcpName is the deny-only fallback; permissionAliases filters aliases with legacyReductionVouchesForServer; hasAmbiguousMcpGrant guards grants (its caller is not shown).
- Why: Whether the rule grants or restricts (restrictive deny/ask vs grant) decides whether the lossy legacy fallback may apply.
- Evidence: `// This fallback belongs only to deny/ask/blocklist matching, never grants.`
- Rule: taxonomy basis 11
- Your answer: 

## 4. QwenLM/qwen-code#B18726: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/18726
- Repair action: when a job runs on the self-hosted ECS pool, the workflow runs the pool-safe steps (restore ownership, sweep stale .qwen/.qwen.root-orig/trusted-ci-classifier entries, set up Maven); B reuses them via anchors in the Hosted Java E2E lanes it routes to ECS
- Decision path: Each step is guarded by `if: runner.environment == 'self-hosted'`; inside the sweep, each stale entry is removed only if it exists (`[ ! -e ] && [ ! -L ]` → continue). The runner environment is set by the job's runs-on routing (repository, kill-switch variable, trusted trigger).
- Why: The trusted-trigger and author-association routing in runs-on only picks the runner; the steps themselves test no permission or trust state.
- Evidence: `if: "${{ runner.environment == 'self-hosted' }}"`
- Rule: R6
- Your answer: 

## 5. google-gemini/gemini-cli#B13015: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/google-gemini/gemini-cli/pull/13015
- Repair action: when creating a checkpoint file snapshot throws, the program records the error and falls back to the current commit hash
- Decision path: The catch block in processRestorableToolCalls (now shared by CLI and a2a) performs the fallback; callers filter to edit tools (CLI also status awaiting_approval) and need checkpointing enabled and a git service.
- Why: The fallback is triggered by a caught snapshot error; the caller's awaiting_approval test is a tool-call status (runtime state), not a permission or approval mode, and only picks the moment to checkpoint.
- Evidence: `} catch (error) { ... commitHash = await gitService.getCurrentCommitHash(); }`
- Rule: R6, R14, R16
- Your answer: 

## 6. google-gemini/gemini-cli#B14737: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/14737
- Repair action: when the user confirms a tool with ProceedAlways or ProceedAlwaysAndSave, the program publishes an UPDATE_POLICY message (persisted for ProceedAlwaysAndSave)
- Decision path: publishPolicyUpdate in BaseToolInvocation tests the confirmation outcome and publishes; tools' onConfirm callbacks call it (MCP only for ProceedAlwaysAndSave).
- Why: The deciding value is the user's confirmation outcome (always allow), which is approval state; the alternative reading is a caller-supplied argument.
- Evidence: `outcome === ToolConfirmationOutcome.ProceedAlways || outcome === ToolConfirmationOutcome.ProceedAlwaysAndSave`
- Rule: prompt boundary (data being examined)
- Your answer: 

## 7. google-gemini/gemini-cli#B19991: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/19991
- Repair action: when the Gemini 3.1 launch flag is on (and, for the custom-tools variant, auth type is USE_GEMINI), the program resolves the preview model to the 3.1 variant, now also inside the preview policy chain with Flash fallback.
- Decision path: resolvePolicyChain reads the experiment flag and auth type and passes useGemini31/useCustomToolModel to resolveModel and getModelPolicyChain; getModelPolicyChain tests options.previewEnabled before calling resolveModel.
- Why: The deciding inputs are an experiment flag and auth type (identity); hasAccessToPreview is a pre-existing chain branch not changed by B.
- Evidence: `config.getContentGeneratorConfig?.()?.authType === AuthType.USE_GEMINI`
- Rule: R6, basis boundary
- Your answer: 

## 8. google-gemini/gemini-cli#B20972: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/20972
- Repair action: when in plan mode and the requested tool is in the plan allow list (now also codebase_investigator and cli_help), the policy engine allows it instead of the plan-mode deny
- Decision path: A TOML policy rule (plan.toml) matches the tool name against the toolName list and the active mode 'plan'; B only added entries to the list.
- Why: The rule applies only under modes = ["plan"], which is the approval mode in which the deny/allow policy holds.
- Evidence: `decision = "allow"
priority = 70
modes = ["plan"]`
- Rule: taxonomy basis 11
- Your answer: 

## 9. anomalyco/opencode#B68329: suggest **no** (sure; DeepSeek p=0.6)

- B: https://github.com/anomalyco/opencode/pull/68329
- Repair action: when a step or shell job is interrupted (not by the user) while a handoff is prepared (daemon ticket, or now a planned Code Mode handoff), the program leaves the tool calls unsettled / keeps the command running for the next server instead of settling or stopping them
- Decision path: step.ts: `(streamInterrupted || tools.interrupted) && tools.declines.length === 0 && input.interruption?.() !== 'user' && handingOff()` then Effect.interrupt; handingOff = `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`; the same is passed to tools as `handoff:`. shell plugin: onInterrupt `shell.handoffPrepared(info.id) ? void : stop`, where handoffPrepared(id) = `daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`.
- Why: The checks use interruption reason, handoff state and daemon run presence; no authorization, trust or approval state is read.
- Evidence: `input.interruption?.() !== "user" &&
          handingOff()`
- Rule: prompt basis rules
- Your answer: 

## 10. google-gemini/gemini-cli#B15006: suggest **yes** (sure; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/15006
- Repair action: when a shell command is chained, the program requires every sub-command to be allowed before auto-approving it (now also in the policy engine's ALLOW rules)
- Decision path: PolicyEngine.check now tests `SHELL_TOOL_NAMES.includes(toolCall.name) && rule.decision === PolicyDecision.ALLOW` and `if (command)`, then splits the command and checks each sub-command; isShellInvocationAllowlisted (moved) parses segments and matches each against allowlist patterns.
- Why: The new path runs only when the matched policy rule's decision is ALLOW.
- Evidence: `rule.decision === PolicyDecision.ALLOW`
- Rule: taxonomy basis 11
- Your answer: 

## 11. google-gemini/gemini-cli#B18295: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/18295
- Repair action: when skills are about to be installed (B: or linked), the program shows a security consent prompt describing them and cancels unless the user consents (B: wording switched by isLink)
- Decision path: linkSkill/installSkill: `if (!(await requestConsent(skills, targetDir))) throw`. handleLink's consent callback: `if (consent) return true` else requestConsentNonInteractive; skillsConsentString tests `isLink` to choose Linking/Installing wording.
- Why: Whether linking proceeds depends on the user's consent answer or the pre-given --consent acknowledgment.
- Evidence: `if (!(await requestConsent(skills, targetDir))) {
    throw new Error('Skill linking cancelled by user.');`
- Rule: taxonomy basis 11
- Your answer: 
