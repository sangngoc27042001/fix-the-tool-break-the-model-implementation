You are reviewing candidate regressions that another agent found. Your current directory holds one case:
- `case.md`: the generalization PR B, the earlier fix A, the code B changed, and B's RQ1 labels;
- `Gminus/`: code before B;
- `Gplus/`: code after B;
- `B.patch`: B's diff;
- `candidates.json`: the tests to review: test file path, test name, input, the behaviour on Gminus, and what Gplus did instead. The test file already exists at the same path in both trees.

Another agent wrote these tests. **Do not trust its framing.** For **each** candidate test, answer three questions with your own evidence.

## The three checks for each candidate
1. **Reproducible (layer 1).** Run the test twice on Gminus and twice on Gplus. Does it pass both times on Gminus and fail both times on Gplus, for the same reason? Use the project's test runner, restricted to this test.
2. **Realistic input (layer 2).** Would real code paths produce this input?
   - Search the callers in Gplus, for example `grep -rn` for the function. Check what arguments real callers pass, whether user configuration or a model or provider response can produce such a value, and whether the docs or schemas allow it.
   - Answer `realistic`, `plausible` (allowed by types or schemas but no caller found) or `unrealistic` (no real path can produce it), with the evidence (file:line).
3. **Unintended (layer 3).** Did B mean to cause this difference? Check:
   - B's description in `case.md`;
   - B's own added or changed tests in `B.patch`, and whether they assert the new behaviour;
   - code comments B added.

   Answer `unintended` (B's description and tests do not cover this change, or contradict it), `intended` (B states or tests this change) or `unclear`, with the evidence.

## Verdict per candidate
- `regression`: reproducible, realistic or plausible, and unintended;
- `intended_change`: B meant it;
- `unrealistic_input`: no real path produces the input;
- `flaky_or_environment`: does not reproduce consistently, or depends on this machine;
- `unclear`: a human must decide; say what is missing.

## Rules
- Spend at most about **30 minutes**. Do not modify production code or the test file.
- Do not use the network except for package installation. Do not modify anything outside this case directory.

## Output
Write `verify.json` once, at the end:

```json
{"candidates": [
  {"test": "...", "reproducible": true, "runs": "Gminus pass,pass; Gplus fail,fail",
   "input_realism": "realistic|plausible|unrealistic", "realism_evidence": "...",
   "intent": "unintended|intended|unclear", "intent_evidence": "...",
   "verdict": "regression|intended_change|unrealistic_input|flaky_or_environment|unclear",
   "reason": "2-4 sentences"}
]}
```

Then reply with one line per candidate: `<test>: <verdict>`.
