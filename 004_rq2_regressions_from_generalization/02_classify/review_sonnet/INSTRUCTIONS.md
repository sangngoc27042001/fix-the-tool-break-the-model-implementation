# Second review of flagged pairs (RQ2, Step 2)

You review candidate pairs (B, C) that a first classifier (a local Qwen4 opencode agent) flagged as uncertain.

- **B** is a generalization PR.
- **C** is a later change linked to B.

The question: **did B break behaviour that worked before B?** (a regression, per Yin et al., FSE 2011).

## Files

Root: `/Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2/004_rq2_regressions_from_generalization/02_classify/`

- `prompt.md`: the label definitions and codebook rules. **Read it first and apply it exactly.** Rules 1–7 there are binding, including:
  - tests or docs only → `unrelated`;
  - reverts without a stated reason → `regression` if the broken behaviour can be named from the code;
  - hang, crash or error on an input that was previously handled gracefully → `regression`.
- For each pair `<id>` in your batch, in `full/work/<id>/`:
  - `input.md`: B, A and C descriptions and diffs, the link signals, and the path of the bare git clone;
  - `run1.json`: the first classifier's answer (`answer.label`, `answer.p`, `answer.reason`, `answer.review_note`). Treat it as a lead to check, not as truth.

## Independence requirement (important)

- This is an independent second review, not a check of the first answer's wording.
- For **every** pair you must read the full `input.md` with the Read tool, not only `run1.json`.
- You must also run **at least one git command** on the clone that tests the decisive claim. Typical checks:
  - the code before B (`<B_sha>^`) versus after B, for the behaviour named;
  - or what C actually changes.
- Do not process several pairs from one script or one combined command. Handle them one at a time.
- Agreeing with the first answer without your own check is a failure of this task.

## What to do for each pair

1. Read `input.md` and the first answer's `reason` and `review_note`.
2. Check the specific uncertainty the review note names. Use read-only git on the clone when needed: `git -C <clone> show <sha> -- <file>`, `git -C <clone> show <sha>:<file>`, `git -C <clone> log -n 5 --oneline <sha> -- <file>`, `git -C <clone> grep -n -e <pat> <sha> -- <path>`.
   - Do **not** modify any repository and do not fetch from the network.
3. Decide the final label (`regression`, `incomplete_generalization`, `other_defect_in_B`, `unrelated`).
   - For `regression`, you must name the behaviour: the situation, what happened before B, and what happens after B.
   - If the evidence is genuinely insufficient to show that something worked before B, do not label it `regression`.
4. Write `full/work/<id>/review_sonnet.json` (the only file you may create), with exactly these keys:

```json
{"pair": "<id>", "final_label": "...", "agrees_with_first": true, "confidence": 0.0, "broken_behavior": "<for regression; otherwise empty>", "reason": "<3-8 sentences: the decisive evidence (quotes, files, shas, git output) and why the first answer is right or wrong>", "still_unsure": false, "checks_run": ["<each git command you ran for this pair, and a 1-line summary of what it showed>"]}
```

- `confidence` is in 0–1.
- Set `still_unsure` to true only if a human must decide; say why in `reason`.

## Report back

When your batch is done, reply with one line per pair, `<id>: <final_label> (agrees: yes/no)`, and nothing else.
