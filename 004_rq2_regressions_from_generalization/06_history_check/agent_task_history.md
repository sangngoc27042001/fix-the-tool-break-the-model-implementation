You are checking, for a software-engineering study, whether the project's own history records a regression that we found by testing.

**Background.** B is a merged pull request that generalized an earlier fix A. By running preservation tests on the code just before B (G−) and just after B (G+), we found one or more **regressions**: behaviours that worked before B and are broken after B. Each regression has an id (R1, R2, …) and is shown by one or more tests.

Later changes C were linked to B by automatic signals within 90 days after B's merge: a revert of B, a PR, issue or commit referring to B, a later fix changing or deleting lines B added, or a reopened issue that B closed. The link may be accidental.

**Your job.** For every pair (regression, C), decide whether C records **the same broken behaviour** as that regression.

## Files in the current directory

- `case.md`: B and A (descriptions, B's diff), then the regressions with their tests, inputs, G− and G+ results, then the list of Cs.
- `C_*.md`: one file per C, with its title, description, linked issues and diff.

Read `case.md` fully and every `C_*.md` file. Stay inside the current directory: never `cd` out of it and never read other paths. There is no repository clone, no network, and nothing to install or run.

## Verdicts (one per pair)

- `same`: C fixes, reverts, reports or discusses **this** behaviour. The situation in C must match the regression's input or situation, and what C describes as broken (or what C's change restores) must match what the regression's tests show is lost. A revert of B counts as `same` for a regression only if reverting B restores that behaviour.
- `different`: C concerns something else. Examples: another behaviour of B's code, a different input or situation, an extension of B, a refactoring, or a change that merely touches the same lines.
- `unclear`: the evidence is not enough to decide either way. Say what is missing.

Rules:
1. Touching the same file or lines is **not** enough for `same`. You must name the shared behaviour.
2. A later fix that restores the old behaviour for the regression's input counts as `same`, even if C does not mention B.
3. Judge each regression separately. One C can be `same` for one regression and `different` for another.

## Output

Write `history.json` in the current directory:

```json
{
  "candidates": [
    {
      "regression": "R1",
      "C": "PR#1234",
      "verdict": "same | different | unclear",
      "shared_behaviour": "if same: the behaviour both describe, in one sentence; else empty",
      "evidence": "quote or point to the lines in C (description, issue or diff) that support the verdict",
      "reason": "two or three sentences"
    }
  ]
}
```

There must be one entry for every (regression, C) pair listed at the end of `case.md`. Write the file once you have judged them all, then stop.
