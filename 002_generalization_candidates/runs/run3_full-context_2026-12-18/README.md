# run3: full-context prompts (2026-12-18)
Same 8,512 B rows as run2 (`input/b_rows.json`). Prompts v4 (screening only) and coding v2; the prompt builders no longer cut relevant text.

What is included, uncut:
- B: every hunk of every file except tests, docs, lock files, generated/vendored/locale/binary files and whitespace-only hunks. Hunks that rewrite A's lines come first.
- A (screening): full hunks for the files B also changed; other files of A are listed with +/- counts only.
- PR bodies in full (HTML comments and empty checklist lines removed).
- Coding: each changed function from its start to its end, at G- and G+ (not 3 windows of fixed width).
- Up to 4 candidate A's per B (weaker ones omitted and counted).

No character cut. A prompt over 300,000 characters is not sent: its row is stored as an error `prompt_too_long` for a later rerun.

Dry-run sizes (characters): screening median 26,270, p95 103,802, 33 rows over the limit; coding median 30,480, p95 96,709, none over (6 rows have no merge commit).

Run: `python3 04_screen_b_rows.py --run runs/run3_full-context_2026-12-18` then `python3 05_code_scope.py --run runs/run3_full-context_2026-12-18 --src-tag screen_v4`.
