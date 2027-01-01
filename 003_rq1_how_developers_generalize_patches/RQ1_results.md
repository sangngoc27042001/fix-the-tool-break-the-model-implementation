## RQ1. How do developers generalize existing patches?

We characterize the 866 generalization PRs along three dimensions: how the set of situations that run the repair changes (scope evolution), where the decision that triggers the repair sits (trigger location) and which information it reads (trigger basis). The location and basis categories were mined bottom-up from the same PRs.

### 1a. Scope evolution

For each PR, we compare the situations that run the repair before and after the generalizing merge. A situation *leaves* when it ran the repair before the merge and no longer does after it. In 81.6% of the PRs (95% CI 78.9–84.1%) situations only enter (expanded). In 10.5% (8.6–12.7%) some situations leave: 6.5% also gain new situations (bidirectional) and 4.0% gain none (contracted). In 6.9% the situations stay the same (preserved), and 0.9% cannot be determined from the code (Fig. 1). Across the seven agents with at least 40 PRs, the share of expanded PRs ranges from 75.3% (OpenHands) to 86.5% (Qwen Code); Cline and Crush contribute only 9 and 5 PRs. The median time from the fix's merge to the generalization's merge is 39 days, and 77% of the generalizations are authored by a different developer than the fix.

![Fig. 1. Scope evolution of the 866 generalizations (95% Wilson CI)](figures/fig1_scope.png)

> **Finding 1a.** Most generalizations (81.6%) only extend the repair to new situations. About 1 in 10 (10.5%) also lets go of some situations the fix used to handle, either while reaching new ones (bidirectional, 6.5%) or without reaching any (contracted, 4.0%).

### 1b. Where the trigger decision sits

Six location categories emerge (Table 1). 78.2% of the PRs have a check in the function that performs the repair, and 24.9% have the whole decision there. In 61.9% the decision sits in two or more locations; the most frequent combination is the repair's own function together with a caller that decides whether to invoke the repair (13.9%).

**Table 1. Trigger location (multi-label; share of the 866 PRs)**

| Location | Definition | PRs |
|---|---|---|
| Same function as action | The function that performs the repair holds the check, typically as a guard | 78.2% |
| Separate predicate helper | A dedicated helper computes and returns the decision; the repair site acts on it | 41.1% |
| Caller invoking action implementation | A caller decides whether to call a separate repair implementation, or which one to install | 37.2% |
| Upstream parameter-passing code | Upstream code computes a flag or limit and passes it to the repair code | 17.1% |
| Declarative rules or prompt text | The situations are listed as data: tables, policy files, patterns, prompt rules | 11.3% |
| Separate error-classification layer | Separate code turns a failure into the error type the recovery acts on | 6.3% |

> **Finding 1b.** The trigger is most often checked right in the function that performs the repair (78.2%), and often also in a predicate helper (41.1%) or a caller (37.2%). In nearly two thirds of the generalizations (61.9%), the decision is spread over two or more locations.

### 1c. What information the trigger reads

Twelve basis categories emerge (Table 2). The most frequent is the structure and shape of a data object (34.5%), followed by runtime entity state (25.4%). 68.2% of the decisions read two or more kinds of information. The model or provider identity is read in 15.1% of the PRs, and is the only basis in 4.8%.

**Table 2. Trigger basis (multi-label; share of the 866 PRs)**

| Basis | Definition | PRs |
|---|---|---|
| Object structure and shape | Roles, part types, field presence or value types of messages, events, payloads | 34.5% |
| Runtime entity state | In-memory status: session, task or agent state, process liveness, queues | 25.4% |
| Configured settings and flags | User or project configuration, feature flags, setting-derived thresholds | 22.9% |
| Input text syntactic patterns | Lexical form of input: prefixes, regex matches, key codes, command words | 22.9% |
| Parse or lookup outcome | Whether parsing, resolution or a map lookup succeeded or came back empty | 22.6% |
| Errors, HTTP, network properties | Error class, code or message; HTTP status, headers, URL | 20.7% |
| Caller-supplied flags and options | Flags or option arguments passed in by the caller | 20.7% |
| Counts, sizes, durations, attempts | Quantities compared with limits: tokens, bytes, retries, elapsed time | 15.6% |
| Model, provider, auth identity | Model name or metadata, provider kind, authentication type | 15.1% |
| Filesystem existence, contents, paths | File existence, contents or modes; path structure and names | 14.7% |
| Environment variables and platform | Environment variables, OS or target platform, terminal identity | 12.1% |
| Permission, trust, approval state | Authorization results, workspace trust, approval modes | 5.4% |

Where the decision sits is also linked to what it reads. When the decision is made in a separate error-classification layer (55 PRs), it almost always reads the error or HTTP response (51 PRs, 93%). When a flag is computed upstream and passed down to the repair (148 PRs), the repair usually decides on that passed-in flag or option (98 PRs, 66%).

> **Finding 1c.** Generalized triggers most often look at the shape of data objects (34.5%) and the runtime state of the program (25.4%), while model or provider identity appears in 15.1%. Two in three decisions (68.2%) combine several kinds of information.

<!-- 1d commented out (2026-12-26): no clear link to RQ2; kept for reference.

### 1d. Categories associated with situations leaving

The two fields mined bottom-up give 18 categories in total: 6 for trigger location and 12 for trigger basis. For each category, we check whether its presence is related to some situations leaving (bidirectional or contracted). We split the PRs into those that have the category and those that do not, and compare the share of PRs in which some situations leave between the two groups (Fig. 2). The 8 PRs with unknown scope are excluded, leaving 858 PRs, 91 of them with situations leaving (10.6%). We test each difference with Fisher's exact test and correct for the 18 tests with the Benjamini–Hochberg procedure.

One category stands out. When the trigger reads configured settings and flags (196 PRs), some situations leave in 19.9% of the PRs, against 7.8% of the PRs whose trigger does not read them (odds ratio 2.9, q = 0.0001). For the other 17 categories, the differences are smaller and not significant after the correction; the largest are permission, trust and approval state (21.3% vs 10.0%) and a separate predicate helper (14.0% vs 8.3%).

![Fig. 2. Share of PRs in which some situations leave, for PRs with and without each of the 18 categories, grouped by field](figures/fig4_leaving_by_category.png)

> **Finding 1d.** Generalizations whose trigger reads configured settings are more likely to let go of situations: 19.9% of them do (39 of 196), compared with 7.8% of the others (OR 2.9, q = 0.0001). No other category shows a significant difference.

-->
