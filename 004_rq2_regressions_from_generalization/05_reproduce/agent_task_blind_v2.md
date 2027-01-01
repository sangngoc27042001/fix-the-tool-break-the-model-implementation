You are testing whether one merged pull request B changed behaviour that it was not meant to change. Your current directory holds one case:
- `case.md`: B, the earlier fix A that B generalizes, the code B changed, and B's RQ1 labels (scope evolution, trigger location, trigger basis);
- `Gminus/`: the code just before B;
- `Gplus/`: the code just after B;
- `B.patch`: B's diff.

You do not know whether B broke anything. Most merged changes do not.

## Goal
Write **preservation tests**: tests of behaviour that worked on Gminus and that B was not meant to change. Run them on both versions and **report every difference**. You do **not** decide whether a difference is a regression or B's intended change; a separate reviewer does that. Just report facts.

## Steps
1. **List every function B edits** (from `B.patch`), including small side edits that B's description does not mention. For each one, write down:
   - (a) what B's description says it should now do;
   - (b) which inputs reached it before B and should behave the same.
2. **Design 4–10 tests** that together cover **every edited function**, not only B's main feature. Each test:
   - fixes one input and asserts the **observable result** that Gminus produces: a return value, a request payload sent to a model provider, file contents, emitted events, generated prompt or message text, a thrown or not-thrown error;
   - **combines the conditions B's new branches check**: for example model × endpoint × option, or every pair of flags B tests together. That way the combinations next to B's new situations are covered;
   - when B changes generated text (prompts, reminders, messages, labels), asserts on that **text**.

   **Never** write a test that only checks whether some function, field or code from B exists or not.
3. Put the tests in **one new test file at the same path in both trees**, using the project's test framework, for example `<module>.preservation.test.ts` or `test_<module>_preservation.py`.
   - **Make them pass on Gminus first**: adjust only the tests, until they describe Gminus's behaviour.
   - Then copy the **same file, unchanged** to Gplus and run it there.
4. **Run each Gplus failure a second time** to rule out flakiness.

## Rules
- Spend at most about **45 minutes**.
- Install and build only what the tests need. Run only your test file, never the full suite.
- Do not modify production code. Do not use the network except for package installation. Do not modify anything outside this case directory.

## Output
At the very end, write `result.json` once, in the case directory, with exactly these keys:

```json
{
  "test_file": "path of your test file (same in both trees)",
  "edited_functions": ["each function or method B edits"],
  "intended_change": "1-2 sentences: what B's description says it changes",
  "tests": [
    {"name": "...", "covers_function": "...", "input": "the input in one line", "asserted_behaviour": "what Gminus produces",
     "Gminus": "pass|fail|error", "Gplus": "pass|fail|error", "Gplus_rerun": "pass|fail|error|not_needed",
     "difference": "for a Gplus failure: what Gplus produced instead (short output excerpt); otherwise empty"}
  ],
  "install_ok": {"Gminus": true, "Gplus": true},
  "transitions": 0,
  "verdict": "transitions_found | no_transition | inconclusive",
  "notes": "anything a reviewer should know"
}
```

- `transitions` is the number of tests that pass on Gminus and fail on Gplus in both Gplus runs.
- `inconclusive` means the tests could not be run on both versions.

Then reply with one line: the verdict.
