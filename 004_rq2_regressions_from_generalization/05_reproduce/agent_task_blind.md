You are testing whether one merged pull request B broke behaviour that worked before it. Your current directory holds one case:
- `case.md`: B, the earlier fix A that B generalizes, the code B changed, and B's RQ1 labels (scope evolution, trigger location, trigger basis);
- `Gminus/`: the code just before B;
- `Gplus/`: the code just after B;
- `B.patch`: B's diff.

You do not know whether B caused any regression. Most merged changes do not.

## Goal
Write **preservation tests** for behaviour that worked on Gminus and that B was **not meant to change**. Then run them on both versions. A test that passes on Gminus and fails on Gplus is a **candidate regression**.

## Steps
1. Read `case.md` and `B.patch`. Work out:
   - (a) what B intended to change (the new situations it covers, per its description and its own tests);
   - (b) which existing behaviours B's edit could affect without meaning to. Look especially at:
     - inputs or situations next to the new ones;
     - situations that B's change removes from the old behaviour (see the scope label);
     - callers of the functions B changed.
2. Design **3–8 small tests** of category (b). Each test fixes an input and asserts the **observable behaviour** that Gminus produces: a return value, a request payload, the written file contents, emitted events, a thrown or not-thrown error.
   - Do **not** assert B's intended new behaviour.
   - Never write a test that only checks whether some function, field or code from B exists or not.
3. Put the tests in a new test file at the same path in both trees, using the project's test framework, for example `<module>.preservation.test.ts` or `test_<module>_preservation.py`.
   - **First run them on Gminus and adjust them until they pass there.** They must describe Gminus's behaviour.
   - Then run the **same file unchanged** on Gplus.
4. For every test that passes on Gminus and fails on Gplus, explain whether the difference is:
   - a likely **regression**: behaviour that should have stayed, broken by B;
   - an **intended change**: what B was meant to do;
   - **noise**: environment or flakiness.

## Rules
- Spend at most about **45 minutes**.
- Install and build only what the tests need. Run only your test file, never the full suite.
- Do not modify production code. Do not use the network except for package installation. Do not modify anything outside this case directory.

## Output
When done, write `result.json` in the case directory with exactly these keys:

```json
{
  "test_file": "path of your test file (same in both trees)",
  "intended_change": "1-2 sentences: what B meant to change",
  "tests": [
    {"name": "...", "behaviour": "what it checks and why B should not change it",
     "Gminus": "pass|fail|error", "Gplus": "pass|fail|error",
     "assessment": "regression|intended_change|noise|none", "evidence": "short output excerpt for any Gplus failure"}
  ],
  "install_ok": {"Gminus": true, "Gplus": true},
  "candidate_regressions": 0,
  "verdict": "candidate_regression | no_regression_found | inconclusive",
  "notes": "anything a reviewer should know"
}
```

- `candidate_regressions` is the number of tests assessed as `regression`.
- `inconclusive` means the tests could not be run on both versions.

Write `result.json` only once, at the very end. Then reply with one line: the verdict.
