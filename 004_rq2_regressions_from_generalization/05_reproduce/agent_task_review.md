You are the second reviewer of candidate regressions. A generalization PR B was tested: another agent wrote preservation tests, and some of them pass on the code before B and fail on the code after B (each was reproduced twice). A first reviewer then judged some of these failures to be regressions. **Your job is to decide, for each one, whether it really is a regression.** Your current directory holds one case:
- `case.md`: B, the earlier fix A that B generalizes, the code B changed, and B's RQ1 labels;
- `Gminus/`: code before B; `Gplus/`: code after B; `B.patch`: B's diff;
- the preservation test file, at the same path in both trees (path in `review_candidates.json`);
- `review_candidates.json`: the candidates. For each: the test name, its input, what Gminus produced, what Gplus produced instead, and the first reviewer's evidence and reason.

A regression here means: **behaviour that worked before B, that real usage reaches, and that B did not mean to change, is broken after B.** The first reviewer is often wrong, in both directions. **Do not trust its evidence: check every claim yourself in the code.**

## For each candidate, check
1. **Sound test.** Read the test. Does it assert on real observable behaviour (a return value, a payload, file contents, emitted text, an error)? Or does it only reflect a test artefact, such as a mock B no longer calls, an internal name, timing, or a detail of the machine? Answer `sound: true|false` with a note.
2. **Realistic input.** Find the real callers in Gplus (`grep -rn`), the configuration or model or provider responses that reach this code, and the docs or schemas. Would real usage produce this exact input, or one that triggers the same difference? Answer `realistic` (a real path produces it; cite file:line), `plausible` (allowed by types or schemas, no caller found) or `unrealistic`.
3. **Unintended.** Read B's description in `case.md`, the tests B adds or changes in `B.patch`, and the comments B adds.
   - `intended` **only** if B's description, B's tests or B's comments state **this specific behaviour change** for this kind of input. Quote the sentence, test assertion or comment.
   - `unintended` if B deliberately edits this code but **does not mention its effect on this input**. Examples: a side effect of a refactor; a new check that also catches inputs B never discusses; an old fallback or default B silently removes. That B's general goal "explains" or "motivates" the edit is **not** enough to call the change intended.
   - `unclear` if B's text is ambiguous about this specific behaviour.

   Give the evidence (quote or file:line).

## Verdict per candidate
- `confirmed_regression`: sound, realistic and unintended;
- `not_regression`: unsound, not realistic, or intended by the rule above (say which, and quote B's statement);
- `unclear`: the evidence does not settle it; say what a human must check.

Set `need_review_again: true` if a human should look, for example because the call is close, or B's intent is ambiguous.

## Group into distinct regressions
Several candidates may fail for the same underlying reason, for example one dropped field seen through three callers. Give every `confirmed_regression` a group id (`R1`, `R2`, …). Candidates that share a cause share the id. Describe each group in one sentence: what users lose.

## Rules
- Do **not** install packages, build, or run tests; reproduction is already established. Read and search only.
- Spend at most about **25 minutes**. Do not modify any file except your output.
- **Stay inside the current case directory.** Never `cd` out of it and never search parent directories: other folders hold unrelated cases. Search `Gminus/` and `Gplus/` only, and exclude `node_modules`.

## Output
Write `review.json` once, at the end, in the case directory:

```json
{"candidates": [
  {"test": "...", "sound": true, "sound_note": "...",
   "input_realism": "realistic|plausible|unrealistic", "realism_evidence": "file:line ...",
   "intent": "unintended|intended|unclear", "intent_evidence": "...",
   "verdict": "confirmed_regression|not_regression|unclear", "group": "R1 or empty",
   "need_review_again": false, "reason": "2-4 self-contained sentences"}
],
 "groups": [{"id": "R1", "tests": ["..."], "what_users_lose": "one sentence"}]}
```

Then reply with one line per candidate: `<test>: <verdict>`.
