# RQ1: how do developers generalize existing patches?

Comparison base: all numbers are Qwen4 labels over 952 generalization events, and none has been checked against human labels. Terms follow the proposal (§2.2, §4.2, §5.1). See `INSIGHTS.md`.

Developers mostly generalize a patch by extending the trigger of the existing repair inside the function that already makes the decision. In 69% of events the trigger set expanded, in 12% it changed in both directions, in 15% it stayed unknown, in 4% it was preserved and in 1% it contracted. The trigger depends on an input property in 71% of events and on runtime state in 38%. A declared capability appears in 17% of events. The model-name share is not reported until the basis is re-coded. Consolidation into a shared function is the smallest type (12%) and the one whose scope is most often preserved.
