# Final adjudication of uncertain pairs (RQ2, Step 2)

You are the third and final reviewer for candidate pairs (B, C) that two earlier reviewers could not settle.

- **B** is a generalization PR. It extended an earlier fix A to more situations.
- **C** is a later change linked to B.

The question: **did B break behaviour that worked before B?** (a regression, per Yin et al., FSE 2011).

## Files

Root: `/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/004_rq2_regressions_from_generalization/02_classify/`

- **`prompt.md`**: the label definitions and codebook rules 1–7. Read it first; the rules are binding. The key rules:
  - the regression test is "worked before B, broken after B, because of B";
  - tests or docs only → `unrelated`;
  - reverts without a stated reason → `regression` if the broken behaviour can be named from the code;
  - hang, crash or error on an input previously handled gracefully → `regression`, but guarding against a hang that B's code cannot actually reach is not.
- **For each pair `<id>`, in `full/work/<id>/`:**
  - `input.md`: B, A and C descriptions and diffs, the link signals, and the path of the bare git clone;
  - `run1.json`: reviewer 1 (local Qwen4 agent): `answer.label`, `answer.reason`, `answer.review_note`;
  - `review_sonnet.json`: reviewer 2 (Sonnet): `final_label`, `reason`, `checks_run`, `still_unsure`.

## What to do for each pair (one at a time)

1. Read the full `input.md`, then both earlier reviews. Identify exactly where they disagree, or why reviewer 2 stayed unsure.
2. Settle that point with your own evidence. Use read-only git on the clone:
   - `git -C <clone> show <sha>:<file>` or `git -C <clone> show <sha> -- <file>`;
   - `git -C <clone> log -n 10 --oneline <sha> -- <file>`;
   - `git -C <clone> grep -n -e <pat> <sha> -- <path>`.

   The decisive comparison is usually the code before B (`<B merge sha>^`) versus after B, for the specific input or situation. Do not modify any repository and do not use the network.
3. Decide the final label (`regression`, `incomplete_generalization`, `other_defect_in_B`, `unrelated`).
   - For `regression`, name the behaviour: the situation, what happened before B, and what happens after B.
   - If the evidence cannot show that the behaviour worked before B, it is not a regression.
4. Write `full/work/<id>/review_opus.json` (the only file you may create):

```json
{"pair": "<id>", "final_label": "...", "confidence": 0.0, "agrees_with": "qwen4|sonnet|both|neither", "broken_behavior": "<for regression; otherwise empty>", "decisive_point": "<one sentence: the exact question that decided it>", "reason": "<4-10 sentences with the decisive evidence: quotes, files, shas, git output; and why the losing label is wrong>", "needs_human": false, "checks_run": ["<each git command and a 1-line summary of what it showed>"]}
```

- Set `needs_human` to true only if the codebook itself does not decide the case (a genuine rule gap). Explain the gap in `reason`.

## Report back

One line per pair, `<id>: <final_label> (agrees with: ...; needs_human: yes/no)`, and nothing else.
