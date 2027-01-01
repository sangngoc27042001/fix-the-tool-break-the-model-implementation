|id|name|description|count|
|-|-|-|-|
|W1|Error or warning text changed|The user sees a different message: it is reworded, reformatted, duplicated or new, or it has lost details such as the provider's error body, error code or source. What the program does is the same.|20|
|W2|Failure reported wrongly or hidden|A failure gets the wrong error type, status, exit code or retry treatment, or it is swallowed and the operation returns an empty or normal result with no error.|21|
|W3|Operation now crashes|An operation that worked now stops with an unintended exception, a crash or a failed external step. A deliberate rejection of input is W4, not W3.|13|
|W4|Valid input rejected or misread|Valid input (a file, a model response, an argument, a keystroke or a paste) is now rejected, not parsed, or treated as something else.|29|
|W5|Permission or safety decision changed|A permission, approval, sandbox, redaction or command-safety check decides differently: something that was blocked is now allowed, or something that was allowed is now blocked.|20|
|W6|User setting ignored|A user setting, command-line option, saved choice or default is ignored, overridden, or applied with a different priority.|13|
|W7|Different request sent to the model|What the agent sends to the model provider changes: the prompt, history, tool list or tool results, or request parameters such as headers, roles, budgets and flags.|29|
|W8|Wrong output or saved data|Text, files, paths, saved records, telemetry or cost and token estimates are changed, corrupted, or carry wrong or extra fields. What is sent to the model is W7; what is shown on screen is W10.|28|
|W9|Search or listing returns different items|A file search, directory listing, glob, crawl, or discovery of skills, commands or sessions returns a different set of items or counts.|8|
|W10|Screen shows something different|What the terminal or web interface displays changes: layout, visibility, colours, escape codes, duplicated lines or display timing.|12|
|W11|Action added or skipped|The program now does something extra (starts a service, opens a window, creates a repository or snapshot, makes an extra request), or no longer does something it used to (cleanup, events, notifications, hooks).|19|
