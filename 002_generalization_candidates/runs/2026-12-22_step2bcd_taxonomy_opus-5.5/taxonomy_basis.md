|id|name|description|count|
|-|-|-|-|
|1|Model or provider identity|Uses the model name, model prefix, supported-model lists, provider kind, backend type, model capabilities, or configured model availability.|112|
|2|Persisted user and app settings|Uses stored user or app settings, such as enabled flags, policies, thresholds, or speeds, including defaults applied when unset. Per-call arguments are excluded.|141|
|3|Explicit caller parameters and flags|Uses arguments passed to the specific call, such as parsed CLI flags, option callbacks, or boolean parameters, to select the repair path.|80|
|4|Environment, platform, host network|Uses environment variables, OS or compile-time target platform, terminal type, host CI environment, or host network interfaces and address classification.|105|
|5|Trust and authorization checks|Uses workspace trust, sender or group approval, CORS origin allowlists, auth type, stored credential availability, path-access boundaries, or permission decisions.|66|
|6|Error and exit classification|Uses a thrown or returned error's class, errno code, message substring, HTTP status category, retryability, or a subprocess exit code.|138|
|7|Text syntax and parse results|Uses string prefixes and suffixes, regex matches, escape codes, JSON parse success, command tokens, or path canonical forms.|209|
|8|Runtime value type and shape|Uses a value's runtime type, array or object structure, null or undefined checks, or emptiness of resolved values.|197|
|9|Size, count, time thresholds|Compares token, line, character, or byte counts, lengths, attempt numbers, deficits, elapsed-time gaps, timeouts, or durations against limits.|121|
|10|Filesystem existence and paths|Uses file existence, file contents, real paths, ignore rules, directory membership, or file names and extensions.|97|
|11|Runtime application state|Uses in-memory session, task, approval-mode, streaming, cache, event-type, key-event, device, UI focus, or pending-item state, process liveness, or staleness.|279|
|12|Unconditional application|The repair always runs at its call sites, through fixed configuration or hard-coded constant overrides, and checks no runtime condition.|24|
