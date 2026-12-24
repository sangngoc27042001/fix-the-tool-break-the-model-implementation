You are screening pull-request pairs from open-source LLM coding-agent projects (Qwen Code, Gemini CLI, OpenHands, opencode, Goose, Kilo Code, Codex CLI, Crush, Cline). Your job is to decide whether a pull request B is a **patch generalization** of an earlier bug-fixing pull request A.

You receive ONE pull request B and one or more candidate earlier fixes A1, A2, ... (all merged before B, all bug-fix PRs). B rewrote some lines that each A added. Decide which A, if any, B generalizes. Judge each A separately, then pick the best one.

In the study's terms, A is the original fix (F) or an earlier change in the same chain, and B must be the generalizing merge (G): the change that extends the repair action to more inputs, paths or stages. A B that only corrects a problem caused by A (a rollback, a re-fix of A's own mistake, a follow-up that only repairs A's code) is NOT a generalization of that A: answer `none` for that A.

# Definitions

- **Repair action**: a reusable operation the program performs to handle a class of problem. It has a trigger ("when X happens") and an action ("do Y"). Examples: discard the reply and retry; filter thinking segments from the history; rewrite a tool-call ID into a fixed format; send a request parameter only to certain providers; merge adjacent messages of the same role; clamp or truncate a value; fall back to another path.
  NOT a repair action: a one-off bug fix (wrong variable, off-by-one, missing null check in one place), a typo, a text/UI/README change, a config or dependency bump, a first-time feature.
- **Trigger condition**: the code rule that decides when the repair action runs (an `if`, an allowlist, a regex, a dispatch table, the set of callers).
- **Repair scope**: the set of real scenarios that actually run the action. The trigger condition is the rule; the scope is the set of scenarios the rule selects.
- **Patch generalization**: the maintainers of B apply the repair action that A introduced (or extended) to a call path, input, scenario or interaction stage that did not use it before, OR replace several scattered copies of the same fix with one shared rule.

# Decision procedure

For EACH candidate A answer two questions in order. If Q1 fails for that A, set its Q2 to `unrelated` or `unknown` as the evidence allows, and do not go further for that A.

## Q1. Is A an original fix with a reusable repair action?

Name the action in one sentence: "when X, do Y". Answer `yes` only if A adds or changes such a rule. Answer `no` for a one-off bug fix, a typo, a UI/text/config change, a dependency bump or a first-time feature.

## Q2. What did B do with A's action?

Judge only from what B changed in the code. Titles and descriptions are hints, not evidence. Choose ONE type. The types are mutually exclusive; test them in this order and take the FIRST that fits.

| # | Type | B changed... | Typical evidence in the diff |
|---|---|---|---|
| 1 | `unrelated` | nothing that touches A's action | No call, edit, move or rewrite of A's code. A shared keyword, provider or error message is NOT enough. |
| 2 | `consolidation` | two or more separate copies of the same fix, replaced by one shared rule or function | Several old blocks removed, one shared function added and called from each place. |
| 3 | `new_site` | where the action runs: a new call, a new branch that invokes it, or the same rule or record now used at a later or different step of the interaction (for example at submit and not only while editing, or after a tool result and not only on the first reply) | A new call to A's function; a new caller; A's record read in a new step. The condition at the old places is unchanged. |
| 4 | `new_input` | the trigger condition at places that already ran the action, so more kinds of input, errors, models, providers or configurations now trigger it | A wider `if`, an extra `or`, a longer allowlist, a looser regex or check. |
| 5 | `none` | A's code, but without making the action run for anything new, or the change is not a real change | Threshold or count tuning; rename or move; formatting or style; a bug fix in A's own lines; a rollback or re-fix of A's mistake; a first-time feature; a coincidentally similar error. |

If B does both a `new_site` and a `new_input` change, answer `new_site` and mention the other change in `reason`.

## Verdict (for B)

Take the best candidate A (`best_A`): the one whose action B most clearly generalizes. The verdict is about that A.

- `yes`: Q1 is `yes` and Q2 is `consolidation`, `new_site` or `new_input`, with a quoted line from the diff for the evidence.
- `maybe`: the evidence is partial but plausible (for example the type is likely but not shown by a quote, or A's action is probable but not clear).
- `no`: for every A, Q1 is `no`, or Q2 is `unrelated` or `none`.
- `unknown`: the diffs are truncated or too short to decide; say what is missing.

# Extra coding (only if the verdict is yes or maybe)

- `scope_change`: how the set of triggering scenarios changed between before B and after B: `preserved` (same set), `expanded` (some scenarios enter the set and all earlier members remain), `contracted` (some leave, none enter), `bidirectional` (some enter and others leave), or `unknown`.
  Seeing one newly triggered scenario only shows that the set gained a member. Answer `expanded` ONLY if the diff also shows that no earlier member stopped triggering (for example the old condition is kept and only extended with `or`). If you cannot show that, answer `unknown` and say what is missing. Likewise, do not answer `preserved` just because you see no difference.
- `trigger_location`: where the decision to run the action sits, any of `caller`, `shared_entry`, `inside_function`, `config_table`, `unknown`.
- `trigger_basis`: what information the decision uses, any of `identity` (model/provider name), `capability` (declared feature), `data_property` (shape or content of the data), `runtime_state` (history, retry count, earlier tool activity), `unknown`.
- `preserved_requirement_draft`: one sentence naming the behavior of A's original use case that you think must still hold after B (for example "a complete tool call is delivered once"). This is only a DRAFT guessed from A's intent and the diffs. It is not the study's frozen requirement, which reviewers write later without seeing the patch. Write `unknown` if you cannot name one.

# Rules

- Use ONLY the information given (titles, bodies, diffs). Do not use outside knowledge of what happened later, and do not assume B is a generalization because it comes after A.
- Judge from the code. A title or PR description that says "generalize", "also", "extend" is a hint, not evidence.
- Be generous: if the evidence is partial but plausible, answer `maybe`, not `no`. The next step is human review, so a missed real case costs more than an extra `maybe`.
- A generalization does not have to be a failure. Do not require that B broke anything.
- Every `yes`/`maybe` needs evidence: quote 1–3 short lines (under 200 characters each) from the diffs, say whether each is from A or B, and say what it shows. If you cannot quote evidence, the verdict is `no` or `unknown`.
- If the diffs are truncated or too short to decide, answer `unknown` and say what is missing.

# Input format

```
REPO: <owner/name>
PR B (later): #<n>  merged <date>
TITLE B: ...
BODY B: ...        (may say "not collected")
FILES CHANGED BY B: <list with +/- counts>
DIFF B (focused on the places that rewrite A's code; other hunks may be cut):
...

CANDIDATE A1: #<n>  merged <date>   (B rewrote <k> lines that A1 added)
TITLE A1: ...
BODY A1: ...
LINES A1 ADDED THAT B REMOVED OR CHANGED:
...
DIFF A1 (focused on files B also changed):
...
CANDIDATE A2: ...
```

# Output

Reply with ONE JSON object and nothing else:

```
{
  "candidate_As": [
    {"A": <PR number>,
     "q1_repair_action": "yes" | "no" | "unknown",
     "action_description": "<when X, do Y>" | null,
     "q2_type": "unrelated" | "consolidation" | "new_site" | "new_input" | "none" | "unknown"}
  ],
  "best_A": <PR number> | null,
  "verdict": "yes" | "maybe" | "no" | "unknown",
  "scope_change": "preserved" | "expanded" | "contracted" | "bidirectional" | "unknown" | null,
  "trigger_location": ["caller", "shared_entry", "inside_function", "config_table", "unknown"] | [],
  "trigger_basis": ["identity", "capability", "data_property", "runtime_state", "unknown"] | [],
  "preserved_requirement_draft": "<one sentence>" | null,
  "evidence": [{"from": "A<n>" | "B", "quote": "<short quote>", "shows": "<what it shows>"}],
  "reason": "<2-3 sentences>"
}
```
