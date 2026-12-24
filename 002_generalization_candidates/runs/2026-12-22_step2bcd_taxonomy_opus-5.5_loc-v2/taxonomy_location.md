|id|name|description|count|
|-|-|-|-|
|1|Same function as action|Decision sits in the same function, method, hook, workflow step, lifecycle body, or inline callback that performs the repair action inline, typically as a guard before it.|661|
|2|Caller invoking action implementation|Decision sits in code that conditionally calls a separate function or module implementing the action, or that selects at setup which repair implementation to install.|178|
|3|Separate predicate helper|A dedicated helper, predicate method, or helper module computes the decision and returns a result. The action site calls it and acts on that result.|181|
|4|Separate error-classification layer|Error, stream-validation, or response mapping code classifies a failure into a retryable error type, separate from the code that performs the retry or recovery.|16|
|5|Upstream parameter-passing code|Upstream code computes a flag, limit, output, or argument and passes it to the action code. The action code applies it without making the original decision.|64|
|6|Declarative rules or prompt text|Decision is encoded as data or text, such as permission maps, policy files, pattern tables, or LLM prompt rules, which separate consuming code or an agent evaluates.|23|
