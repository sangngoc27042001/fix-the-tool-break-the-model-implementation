# Task: fill one example card per candidate PR

Study background (plain words). A coding-agent repair has two parts:
- ACTION: what the repair does (e.g. strips a field from requests, retries, rewrites a path, hides a tool).
- CONDITION: when the repair applies, i.e. "for whom it holds". Typical forms: a check on provider/host, model name, API version, message or stream shape, platform (OS or product surface such as web/CLI/app), permission/mode, a config flag, a list of literal values.
A GENERALIZATION is a change that takes an earlier repair (or several special cases) and lifts it into a shared place, merges branches into one table, or rewrites it as one more general rule. We want to know what happened to the action and to the condition at that moment.

For each candidate file (briefs/Cxx.md) read it and write ONE card. Use only what is in the brief. Never invent. If something is not visible in the brief write "not visible". Quote short exact fragments (max 20 words) from the diff or text for condition_text and evidence.

Fields (JSON object per candidate):
- id: e.g. "C07"
- repo, pr (the PR in the "Candidate" heading), earlier_pr (the earlier PR if the brief has one, else null)
- repair_type: one of provider-api, security-permission, platform-os, auth-network, config-settings, mcp-tools, context-memory, ui, ci-docs, other
- action: one sentence, what the repair does
- condition_text: the exact condition (quote) that decides when the action applies; "none" if the repair has no condition ("remove it and see" test: delete the check; if the repair would then also change behaviour for cases it was not meant for, the check is a condition. A no-op guard is not a condition)
- condition_kind: provider-host | model-name | api-version | message-stream-shape | platform-runtime | product-surface | permission-mode | config-flag | literal-list | other | none
- is_generalization: yes | no | unclear. "yes" only if this PR (or the pair) shows a lift/merge/rewrite-as-general-rule.
- generalization_type: lift-to-shared-place | merge-into-table | rewrite-as-rule | widen-scope | narrow-scope | other | none
- action_after: kept | widened | moved | dropped | copied | not-applicable | unclear
- condition_after: kept-same | rewritten-more-general | replaced-by-literal-values | left-behind | narrowed | dropped | none | unclear
- outcome: what the brief shows happened next (later failure, revert, follow-up fix) or "not visible"
- fits_view: yes | partly | no  (does it fit the action+condition story cleanly?)
- why_not_fit: if not "yes", one sentence why
- evidence: 1-3 short exact quotes with where they come from (diff file name or issue/PR body)
- confidence: high | medium | low

Be honest: many candidates are NOT generalizations or have no condition. Saying "no"/"none" is a good answer and is wanted (counterexamples). Do not stretch to fit.

Output: write a JSON array of your cards to cards/<BATCH>.json (use the Write tool, path given in your prompt). Reply with only: the file path and one line per card "Cxx: fits_view / condition_kind / generalization_type".
