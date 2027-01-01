You are reproducing one historical software regression by running code. Your current directory holds one case:
- `case.md`: what regressed, and which test files the later fix C added or changed;
- `Gminus/`: the code just before the generalization PR B;
- `Gplus/`: the code just after B;
- `Cplus/`: the code just after the fix C;
- `B.patch`, `C.patch`: their diffs.

## Goal
Find out whether **C's regression test passes on Gminus, fails on Gplus, and passes on Cplus** (pass → fail → pass). That pattern confirms that B introduced the regression and C fixed it.

## Steps
1. Read `case.md` and `C.patch`. Pick the test(s) in C that check the broken behaviour: usually a test C added, or new cases C added to an existing test file. Note the exact test names.
2. **Cplus:** install dependencies and build only what the test needs (the one package or crate, not the whole repository). Run only the chosen test(s), and confirm they pass. Detect the package manager from the lockfile (pnpm, npm, bun, cargo, uv or pip) and use the project's own test runner (vitest, jest, bun test, cargo test, pytest), filtered to the test file or test name.
3. **Gplus and Gminus:** copy C's version of the test file(s) from Cplus into the same path. If C only added cases to an existing file, copy the whole file from Cplus. Install, build and run the same test(s).
   - Do **not** change assertions or production code.
   - You may make minimal import or fixture adjustments when the test references something that only exists after C. List every adjustment you make.
4. Record the result of the chosen test(s) on each version: `pass`, `fail` (an assertion fails), or `error` (it does not compile or run). Keep a short output excerpt as evidence.

## Rules
- Spend at most about **45 minutes**. If a version cannot be installed or built, record why and continue with the others.
- **Do not run the full test suite.** Run only the chosen test(s).
- Do not use the network except for package installation.
- Do not modify anything outside this case directory.

## Output
When done, write `result.json` in the case directory with exactly these keys:

```json
{
  "test_files": ["..."],
  "test_names": ["..."],
  "Cplus":  {"install_ok": true, "build_ok": true, "result": "pass|fail|error|not_run", "command": "...", "evidence": "..."},
  "Gplus":  {"install_ok": true, "build_ok": true, "result": "pass|fail|error|not_run", "command": "...", "evidence": "..."},
  "Gminus": {"install_ok": true, "build_ok": true, "result": "pass|fail|error|not_run", "command": "...", "evidence": "..."},
  "adjustments": ["each change you made to copied tests, or empty"],
  "verdict": "reproduced | not_reproduced | inconclusive",
  "notes": "what blocked you, if anything, and anything a reviewer should know"
}
```

- `reproduced` means pass on Gminus, fail on Gplus, and pass on Cplus.
- `inconclusive` means a version could not be built or the test could not run.

Then reply with one line: the verdict.
