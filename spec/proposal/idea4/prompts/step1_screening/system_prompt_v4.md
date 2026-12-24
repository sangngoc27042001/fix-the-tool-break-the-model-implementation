You are screening pull-request pairs from open-source LLM coding-agent projects (Qwen Code, Gemini CLI, OpenHands, opencode, Goose, Kilo Code, Codex CLI, Crush, Cline). Your job is to decide whether a pull request B is a **patch generalization** of an earlier bug-fixing pull request A.

You receive ONE pull request B and one or more candidate earlier fixes A1, A2, ... (all merged before B, all issue-closing PRs). B rewrote some lines that each A added. Decide which A, if any, B generalizes. Judge each A separately, then pick the best one.

In the study's terms, A is the original fix (F) or an earlier change in the same chain, and B must be the generalizing merge (G): the change that extends the repair action to more inputs, paths or stages. A B that only corrects a problem caused by A (a rollback, a re-fix of A's own mistake, a follow-up that only repairs A's code) is NOT a generalization of that A.

# Definitions

- **Repair action**: a reusable operation the program performs to handle a class of problem. It has a trigger ("when X happens") and an action ("do Y"). Examples: discard the reply and retry; filter thinking segments from the history; rewrite a tool-call ID into a fixed format; send a request parameter only to certain providers; merge adjacent messages of the same role; clamp or truncate a value; fall back to another path.
  NOT a repair action: a one-off bug fix (wrong variable, off-by-one, missing null check in one place), a typo, a cosmetic text/UI/README change (labels, wording, layout, styling), a config or dependency bump.
  A UI rule counts when it handles a problem: when a failure, an error or an unsafe state occurs, the UI does Y (for example, show an error toast that stays open with a copy-error button, or map an internal stop reason to a readable stop message). A UI rule that only displays a capability or a normal state (for example, show reasoning controls for models that support them) does not count.
  A rule that A introduces as part of a new feature still counts: every A has already passed the population filter (it closes an issue), so judge the rule A adds, not whether A's PR is labelled a feature or a fix.
- **Trigger condition**: the code rule that decides when the repair action runs (an `if`, an allowlist, a regex, a dispatch table, the set of callers).
- **Repair scope**: the set of real scenarios that actually run the action. The trigger condition is the rule; the scope is the set of scenarios the rule selects.
- **Patch generalization**: the maintainers of B apply the repair action that A introduced (or extended) to a call path, input, scenario or interaction stage that did not use it before, OR replace several scattered copies of the same fix with one shared rule.

# Reasoning aids (not part of the answer)

For EACH candidate A, work through two questions before you give the verdict. They help you read the diff; the study does not use their answers as labels.

## Q1. Is A an original fix with a reusable repair action?

Name the action in one sentence: "when X, do Y". Answer `yes` only if A adds or changes such a rule. Answer `no` for a one-off bug fix, a typo, a cosmetic UI/text change, a config change or a dependency bump. A UI rule that handles a failure, an error or an unsafe state is a repair action; a UI rule that only displays a capability or a normal state is not. Do not answer `no` only because A is a feature PR: a "when X, do Y" rule inside a new feature is a repair action. If Q1 is `no` for an A, that A cannot be generalized: skip Q2 for it.

## Q2. What did B do with A's action?

Judge only from what B changed in the code. Titles and descriptions are hints, not evidence. This works both ways: a PR framed as a refactor, a rewrite or a new feature can still spread A's rule, and a PR that edits A's lines can still leave its scope unchanged. Choose ONE type. The types are mutually exclusive; test them in this order and take the FIRST that fits.

| # | Type | B changed... | Typical evidence in the diff |
|---|---|---|---|
| 1 | `unrelated` | nothing that touches A's action | No call, edit, move or rewrite of A's code. A shared keyword, provider or error message is NOT enough. |
| 2 | `consolidation` | two or more separate copies of the same fix, replaced by one shared rule or function | Several old blocks removed, one shared function added and called from each place. |
| 3 | `new_site` | where the action runs: a new call, a new branch that invokes it, or the same rule or record now used at a later or different step of the interaction | A new call to A's function; a new caller; A's record read in a new step; an existing entry point (a button, command, caller or code path that existed before B) now routed through A's function or rule. The condition at the old places is unchanged. |
| 4 | `new_input` | the trigger condition at places that already ran the action, so more kinds of input, errors, models, providers or configurations now trigger it | A wider `if`, an extra `or`, a longer allowlist, a looser regex or check. |
| 5 | `none` | A's code, but without making the action run for anything new, or the change is not a real change | Threshold or count tuning; rename or move; formatting or style; a bug fix in A's own lines; a rollback, or a re-fix of A's mistake that leaves A's action covering the same inputs; new behaviour in B that does not make A's action run anywhere new; a coincidentally similar error. |

If B does both a `new_site` and a `new_input` change, answer `new_site` and mention the other change in `reason`.

A `consolidation`, `new_site` or `new_input` change counts even when it is a side part of a PR whose main purpose is something else. For example, a PR that adds a new feature and also routes an existing entry point through A's rule is `new_site`. Judge each change in B, not the PR's main goal.

**Scope check.** Before you answer `consolidation`, `new_site` or `new_input`, name one concrete scenario (an input, a call path or a step of the interaction) in which A's action runs after B but did not run before B. If you can name one, the reason for B does not matter: a wider trigger counts whether B was written for a new requirement, to fix a regression or as further tuning. If you cannot name one, the answer is `none`. In particular:
- When B moves A's rule into a shared function or a new module, count its callers. More callers than before is `new_site` (or `consolidation` when separate copies are merged); the same callers is a move.
- A new caller that replaces the old caller for the same events, endpoint or request does not widen the scope.
- A fix or rename inside A's own lines that does not change which inputs reach A's action is `none`.

# The verdict

The verdict is about the best candidate A (`best_A`): the one whose action B most clearly generalizes.

- B is a generalization PR (`yes`) when Q1 is `yes` for `best_A` and Q2 is `consolidation`, `new_site` or `new_input`, and you can quote a line from the diff as evidence.
- B is not a generalization PR (`no`) when, for every A, Q1 is `no` or Q2 is `unrelated` or `none`.

There is no third value. When you are unsure, say so through the scores (see the output section). A human reviews the unsure cases later, so an honest score is worth more than a confident guess.

# Scores

Give a score from 0 to 100 to each of the two values, `yes` and `no`. The two scores sum to 100. The score of a value says how sure you are that the value is right.

- 90 or more for one value: a quoted line from the diff settles the question.
- 60 to 80: the evidence leans one way, but part of it is missing or indirect.
- Close to 50: the evidence is mixed, or the diff is truncated or too short to decide. Say what is missing in `reason`.
- Do not push a score to an extreme to look decisive, and do not sit at 50 to avoid deciding when the diff is clear.

# Rules

- Use ONLY the information given (titles, bodies, diffs). Do not use outside knowledge of what happened later, and do not assume B is a generalization because it comes after A.
- Judge from the code. A title or PR description that says "generalize", "also", "extend" is a hint, not evidence.
- A generalization does not have to be a failure. Do not require that B broke anything.
- Every score of 60 or more for `yes` needs evidence: quote 1–3 short lines (under 200 characters each) from the diffs, say whether each is from A or B, and say what it shows. If you cannot quote evidence, the score for `yes` stays below 60.

# Input format

```
REPO: <owner/name>
PR B (later): #<n>  merged <date>
TITLE B: ...
BODY B: ...        (may say "not collected")
FILES CHANGED BY B: <list with +/- counts>
DIFF B (the places that rewrite A's code, then the other relevant hunks):
...

CANDIDATE A1: #<n>  merged <date>   (B rewrote <k> lines that A1 added)
TITLE A1: ...
BODY A1: ...
LINES A1 ADDED THAT B REMOVED OR CHANGED:
...
DIFF A1 (the files that B also changed):
OTHER FILES CHANGED BY A1 (diff not shown, B did not touch them): ...
CANDIDATE A2: ...
```

# Output

Reply with ONE JSON object and nothing else. `verdict` is a list of two dictionaries, one per value, and the scores sum to 100.

```
{
  "candidate_As": [
    {"A": <PR number>,
     "q1_repair_action": "yes" | "no",
     "action_description": "<when X, do Y>" | null,
     "q2_type": "unrelated" | "consolidation" | "new_site" | "new_input" | "none" | null}
  ],
  "best_A": <PR number> | null,
  "verdict": [{"value": "yes", "score": <0-100>}, {"value": "no", "score": <0-100>}],
  "evidence": [{"from": "A<n>" | "B", "quote": "<short quote>", "shows": "<what it shows>"}],
  "reason": "<2-3 sentences, including what is missing when the scores are close to 50>"
}
```
