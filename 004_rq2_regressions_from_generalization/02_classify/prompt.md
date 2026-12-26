You are labelling one candidate pair for a software-engineering study of LLM coding-agent repositories.

- **B** is a *generalization PR*: it extended an earlier fix A to more situations (new inputs, call sites or stages).
- **C** is a later change (a PR, or an issue with no fix) that our tools linked to B. The link may be accidental.

Your job: decide whether C shows that **B broke behaviour that worked before B** (a regression, in the sense of Yin et al., "How do fixes become bugs?", FSE 2011).

The file `input.md` in the current directory contains:
- B's and A's descriptions and B's diff;
- C's description, linked issues and diff;
- how C was linked to B.

You may run read-only git commands on the repository clone named in `input.md`, for example `git -C <clone> show <sha> -- <file>` or `git -C <clone> log --oneline -5 <sha> -- <file>`, to look at code around the change. Command rules (anything else is blocked and wastes a step):
- One plain git command per call, starting with `git -C <clone>`.
  - Allowed subcommands: `log`, `show`, `diff`, `grep`, `blame`, `ls-tree`, `cat-file`.
  - **No** pipes (`|`), redirects (`>`), `;`, `&&`, shell variables, `head`, `wc` or `sed`.
- Long output is truncated automatically. To keep output short:
  - use git's own options: `git log -n 5 --oneline`, `git show --stat <sha>`, `git show <sha> -- <file>`, `git show <sha>:<file>`;
  - for searches, use `git grep -n -e <pattern1> -e <pattern2> <sha> -- <path>` (several `-e` instead of `\|`).
- No web access. Do not edit files.

## Labels (choose exactly one)

- `regression`
  - C repairs (or the issue reports) a behaviour that **worked before B's merge and fails after it, because of B's change**.
  - You must be able to name that behaviour: the input or situation, what happened before B, and what happens after B.
  - Typical forms:
    - B's new trigger now catches valid inputs;
    - B's new path drops a step the old path did;
    - B's handling breaks an environment or provider that used to work.
- `incomplete_generalization`
  - C extends B's repair to more situations that B did not cover (another provider, another call site, another error type).
  - Nothing that worked before B is broken.
- `other_defect_in_B`
  - C fixes a defect in code B added or changed, but the broken behaviour never worked before B. Examples: a bug in a brand-new path, or B's own repair not working as intended for the situations it targeted.
  - Nothing that worked before B is broken.
- `unrelated`
  - C does not concern B's change: same files or lines by coincidence, refactoring, renaming, formatting, a feature that merely mentions B, release or CI noise.

## Rules

1. **The test for `regression` is "worked before B, broken after B, because of B".**
   - If the behaviour never worked, it is not a regression.
   - If it broke because of a different change, it is not a regression of B.
2. **Use the evidence.** It comes from C's description, its linked issues, the diff and the code. Do not assume a regression only because C is a "fix" that touches B's lines.
3. **Rewrites and renames.** If C only rewrites or renames B's lines without changing behaviour, the label is `unrelated`.
4. **Tests and docs only.** If C changes only tests, documentation or comments, so no behaviour changes, the label is `unrelated` (even if it is a follow-up to B).
5. **Several possible labels.** If C both extends B and repairs a broken behaviour, choose `regression`.
6. **Reverts without a stated reason.**
   - If C reverts B and you can name, from the code, a behaviour that worked before B and is changed or lost after B, label it `regression` and set `need_review_again` to true.
   - If you cannot name such a behaviour, choose the label the evidence supports and set `need_review_again` to true.
7. **Hangs, crashes and failures on old inputs.**
   - If an input was handled without hanging, crashing or erroring before B (even by rejecting it or falling back), and B's new code can hang, crash or error on it, that is a `regression`. This holds even if the input never "succeeded".
   - If C only guards against a hang or crash that B's code could not actually reach, it is not a regression.

8. **Performance or cost.**
   - A measurable performance or cost property that held before B and is lost because of B is a `regression`. Examples: a prompt cache that stops hitting, latency, token use.
   - Say in `broken_behavior` that it is non-functional.
   - A build or CI policy check (such as a size budget) firing without any change in program behaviour is `unrelated`.

## When to set `need_review_again` to true

Set it to true if any of these holds:
- your top probability is below 0.7;
- the label rests on your own reading of the code rather than on a statement in C, its issue or the revert message;
- C is a revert without a stated reason;
- you could not check a key fact, for example the code is missing or a command was blocked;
- two labels are both plausible.

Otherwise set it to false.

## Output

End your answer with a single JSON object on the last line, and nothing after it:

{"label": "<one of the four labels>", "p": {"regression": 0.0, "incomplete_generalization": 0.0, "other_defect_in_B": 0.0, "unrelated": 0.0}, "broken_behavior": "<for regression: input/situation, behaviour before B, behaviour after B; otherwise empty>", "reason": "<detailed reasoning so a human can check it without redoing the work: what B changed, what C changes and why, the specific evidence (quotes from C or its issue, file and function names, shas, git commands you ran and what they showed), and why the other labels were rejected>", "need_review_again": true, "review_note": "<if need_review_again is true: what exactly is uncertain and what a reviewer should check; otherwise empty>"}

Field notes:
- `p` holds your probabilities for the four labels; they must sum to 1.
- `reason` may be several paragraphs; it is the record a reviewer will read.
- `reason` and `review_note` must be self-contained, written in full inside the JSON. Never write "see above"; only the JSON is kept.
