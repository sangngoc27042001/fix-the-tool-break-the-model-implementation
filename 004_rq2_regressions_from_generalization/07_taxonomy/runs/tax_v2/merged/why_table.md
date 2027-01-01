|id|name|description|count|
|-|-|-|-|
|Y1|Condition now matches too much|B broadened a pattern, list, normalisation or branch condition, so inputs or states that B did not target now match as well.|37|
|Y2|Condition now matches too little|B tightened an existing check or added a new one, so valid cases that passed before are now rejected or skipped.|20|
|Y3|Code runs without a needed check|B removed an existing guard, fallback or early return, or added a new step that runs on every path instead of only on the cases B targeted.|33|
|Y4|Steps run in a different order|B reordered statements, checks or awaits, so something runs earlier or later, or now overrides something else.|14|
|Y5|Error handling changed|B changed a catch, rethrow, wrapper or error mapping, so failures travel or are classified differently.|19|
|Y6|Existing code path rewritten|B rewrote an existing code path, in place or by routing it through a shared helper, and the new code behaves differently for existing callers, for example by dropping a parameter or using different defaults.|44|
|Y7|Fixed value or table changed|B rewrote a fixed string, constant, format or lookup table, or left entries out of it, so existing cases get a different value.|21|
|Y8|Bug in the new code|B's new code has a plain logic bug (an undefined name, shared mutable state, missing de-duplication) that has nothing to do with how far its condition reaches.|24|
