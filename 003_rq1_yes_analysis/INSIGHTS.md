# RQ1 notable insights: how do developers generalize existing patches?

## Terms
All terms come from the proposal (`Patch_Generalization_Research_Analysis_EN.md`, §2.2, §4.1, §4.2, §5.1).

- A **generalization event** is one generalizing merge together with the original repair it extends. This analysis covers 952 events that the screening model judged to be generalizations.
- **Scope evolution** (§4.2, §5.1) states how the trigger set changed between G− and G+. Its values are preserved, expanded, contracted, bidirectional and unknown.
- **Trigger location** (§5.1) names where the decision sits: the caller, a shared function or a configuration table.
- **Trigger basis** (§5.1) names what the decision depends on: a model name, a declared capability, an input property or runtime state.
- **Types of generalization (not in the proposal).** The proposal defines no types. I defined three in the screening prompt so the model could reason about each event: whether the merge applies the repair to additional inputs, to additional execution paths or stages, or consolidates scattered repairs into a shared function. The wording echoes §2.2 and §4.2, but the categories and their names are mine.
- **Also not in the proposal.** † marks one trigger location, "inside the decision function", that my coder used because most triggers sit in the same function that performs the repair. The proposal lists only three locations, so Wei should decide whether to add this value.

Every number below is a Qwen4 label, and none has been checked against human labels. Some of the 952 events are probably not real generalizations. The full tables are in `results/tables.md`.

## 1. In most events the trigger set expanded
![scope evolution by type](figures/fig1_scope_by_type.png)

Overall, the trigger set expanded in 69% of events. It stayed unknown in 15%, changed in both directions in 12%, stayed preserved in 4% and contracted in 1%. The unknown cases come mostly from the code shown to the coder: of the 140 unknown events, the coder could not tell whether an earlier member still triggers in 102, it saw no trigger code at G− or G+ in 20, and it listed no earlier members in 18. In the cases I read, the deciding code lay outside the window of code shown.

## 2. Consolidation behaves differently from the other two types
Consolidation into a shared function accounts for 12% of events (115 events), the smallest share. It is the only type whose scope is often preserved (23%, against almost none for additional inputs), and it has the largest share of unknown scope (37%).

## 3. The decision usually stays in the same function and depends on the input
![trigger location and basis](figures/fig2_location_basis.png)

† Not a value in the proposal; see Terms.

In 85% of events the trigger sits inside the function that makes the decision. A shared function is involved in 20% of events, the caller in 12% and a configuration table in 5%. The trigger depends on an input property in 71% of events, on runtime state in 38% and on a declared capability in 17%. We do not report a model-name share, because the coder gave that label to 199 events but only 87 of them mention a model or provider in the quoted trigger; the rest test other names, such as a shell name or environment-variable names. The capability label has not been audited.

For example, in Qwen Code #11216 the function `isRateLimitError` decides whether an error is a rate limit, and the caller then retries. Before the merge it returned `false` when the error had no status code (`if (code === null) return false;`). After the merge it returns `isStatuslessThrottle(error)` in that case, so rate-limit errors without a status code now trigger the retry. The trigger stayed inside the same function and still depends on an input property, the error code.

## 4. About one generalization in eight changes the scope in both directions
In 12% of events (113 events) new scenarios enter the trigger set while at least one earlier member leaves. Another 1% only contract it.

## 5. The pattern appears in every large repository
![scope evolution by repository](figures/fig3_scope_by_repo.png)

In each repository with at least 60 events, the trigger set expanded in 62% to 75% of events. Qwen Code (34%) and Gemini CLI (21%) contribute the most events.

## 6. Generalizations follow the original repair closely
![days between the original repair and the generalizing merge](figures/fig4_gap_days.png)

The median gap between the original repair and the generalizing merge is 32 days, and the interquartile range is 8 to 89 days.

## Still unknown
We do not know how many of the 952 events are real generalizations. A stratified sample of about 50 events, labelled by hand, would answer that. We also do not know how many events exact-line matching missed, such as moved or renamed code, and the model-name share, which needs the trigger basis to be re-coded with a stricter definition.
