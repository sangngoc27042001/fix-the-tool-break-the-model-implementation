|id|name|description|count|
|-|-|-|-|
|1|Errors, HTTP, network properties|Uses caught or returned errors (class, code, message) or HTTP status codes, headers, method, and URL. Also uses network connection properties such as peer address.|146|
|2|Model, provider, auth identity|Uses the model name or prefix, model catalog metadata such as release date, provider kind, backend type, or authentication type to decide.|111|
|3|Configured settings and flags|Uses user or project configuration values, secrets, feature or experiment flags, or setting-derived thresholds and options, read directly by the deciding code.|148|
|4|Environment variables and platform|Uses process environment variables, OS or compile-time target platform, runner environment, or terminal identification to decide.|86|
|5|Filesystem existence, contents, paths|Uses whether files or directories exist, their contents or modes, or the structure and containment of file paths and names.|87|
|6|Input text syntactic patterns|Uses the lexical form of input strings or tokens, such as key codes, prefixes, regex matches, comment markers, or command words.|175|
|7|Object structure and shape|Uses roles, part types, field presence, or runtime value types of messages, events, payloads, response objects, or imported module exports.|154|
|8|Parse or lookup outcome|Uses whether parsing, resolution, or a map or set lookup succeeded, or returned an empty or missing value. Excludes lexical pattern tests on input text.|154|
|9|Counts, sizes, durations, attempts|Uses numeric quantities such as token, line, or byte counts, list lengths, retry attempts, elapsed time, or deadlines compared against limits.|140|
|10|Caller-supplied flags and options|Uses explicit boolean flags or option arguments passed by the caller to the deciding function, rather than configuration or environment it reads directly.|95|
|11|Permission, trust, approval state|Uses authorization results, workspace trust, sender or group approval, author association, or permission and approval modes.|45|
|12|Runtime entity state|Uses in-memory state of runtime entities: session identity or history, task or agent status, process liveness, pending queues or drafts, editor cursor, or schedules.|168|
