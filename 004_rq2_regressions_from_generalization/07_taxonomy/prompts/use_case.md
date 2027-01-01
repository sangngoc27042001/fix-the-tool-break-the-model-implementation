The data is one regression in an open-source LLM coding-agent project. A pull request B generalized a repair action that an earlier bug-fixing pull request A had introduced: it made the repair apply to more situations. While doing so, B broke a behaviour that worked before it. The regression was found by running the same preservation test on the code just before B (G−) and just after B (G+). The test passes on G− and fails on G+, its input is realistic, and B's description, tests and comments do not state this behaviour change.

We want to describe each regression along two fields:

1. **what**: what users lose. This is the observable effect of the regression: in which situation the program now behaves differently, and how its behaviour changes from G− to G+ (for example what it no longer does, or does wrongly). Describe the effect as seen from outside the changed code, not the code change that causes it.
2. **why**: what B's change did that breaks the behaviour. This is the cause inside B: which part of B's change reaches the regression's situation, and how that part changes the behaviour. Describe the kind of code change and why it reaches a situation that B was not meant to change, not the effect on users.

Each regression gets exactly one category per field. The goal is a set of categories for each field that can be used to label new regressions, so that the two fields can be cross-tabulated (which causes lead to which effects).
