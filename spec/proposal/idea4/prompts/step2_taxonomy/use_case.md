The data is a patch-generalization event from an open-source LLM coding-agent project: a pull request B generalized a repair action that an earlier bug-fixing pull request A had introduced. The repair action is what the program does to recover (retry, filter, normalize, fall back, and so on). The trigger condition is the code rule that decides when the repair action runs.

We want to describe the trigger condition in the code after B (G+) along two fields:

1. **trigger_location**: where the decision that makes the repair action run is made, **relative to the code that performs the repair action**. Describe only this relation (whether the decision sits in the same function as the action or in some other piece of code, and what kind of piece that is). Do not describe the application layer (for example UI or startup), the kind of statement (for example a loop or a catch block), or how many places hold the decision.
2. **trigger_basis**: which information that decision uses.

One event can have more than one location and more than one basis. The goal is a set of categories for each field that can be used to label new events.
