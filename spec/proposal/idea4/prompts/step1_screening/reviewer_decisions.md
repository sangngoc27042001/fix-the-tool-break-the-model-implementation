# Step 1 codebook decisions (Sang, 2026-12-21)

These decisions settle questions that the prompt in use (`system_prompt_in_use.md`, = v2) leaves open. They apply to human review and to Claude Code labellers. They are not part of the question sent to Gemini Decision 2, whose prompt stays v2.

They come from the 117 hard cases of the review queue, where Claude Opus was unsure (yes score 30–70).

**D1. A place or input type that B itself creates counts.** When B adds a new feature, command, state, format, provider, transport or list entry and runs A's rule on it, that is `new_site` or `new_input`. This includes upkeep, such as adding B's own new platform key or enum value to A's list.

**D2. Re-fix versus generalization.** If B makes A's rule cover cases of the same problem that A targeted but missed (a gap or bug in A's own coverage), it is a re-fix: `none`. It is a generalization only when A's rule now reaches a different class of input or situation than the problem A fixed.

**D3. A repair action is a code block that tries to fix something under given conditions.** "When X happens, do Y to fix or avoid a problem." This includes a config fallback, a UI rule or a build/CI rule when it fixes a problem. It excludes code that only adds a capability, shows or hides something, or provides a utility, when nothing is being fixed (for example a feature-flag visibility filter, a path-normalisation helper, a token estimator or a plain field-type check).

**D4. Origin of the rule.** B counts only if A itself introduced or changed the rule that B extends. If A only touched nearby lines, or copied an existing pattern without changing the rule, B does not generalize A.

**D5. Copying A's idea does not count.** B must run A's own rule (A's code, function or record). A separate mechanism written in B that only imitates A's idea is `none` for A.

**D6. Widening plus narrowing counts.** If B both narrows A's rule and widens it, it is a generalization as long as a real widening remains.

**D7. A rule removed before B.** If a PR between A and B had already removed A's rule, and B brings it back (even in a wider form), B does not generalize A: `none`.

**Already settled (prompt v2):** a `consolidation`, `new_site` or `new_input` change counts even when it is a side part of a PR whose main purpose is something else.
