|id|name|description|count|
|-|-|-|-|
|1|Config and startup resolution|Decision is made while loading configuration, resolving settings or timeouts, building payloads, or constructing clients and objects at startup.|165|
|2|Request and command entry handlers|Decision sits in HTTP middleware, OAuth wiring, inbound message preflight, or CLI command handlers that validate, route, or reject requests and arguments.|42|
|3|Service and workflow methods|Decision sits in service or workflow methods managing sessions, turns, tasks, history, compression, downloads, server connections, observers, ownership claims, or resource recovery.|128|
|4|Stream and input event branches|Branches inside stream-chunk processing, SSE events, escape-code parsing, or raw key and paste input decoding decide the repair while events are consumed.|65|
|5|UI component logic|Decision lives in frontend or TUI component code, such as render branches, memos, lifecycle hooks, submission handlers, menu selections, or cancel callbacks. Raw input decoding belongs elsewhere.|102|
|6|Per-item loop or callback|Decision is made per element inside a loop, recursive copy, map, filter, or regex-replace callback over entries, tools, tokens, or config values.|126|
|7|Parse, transform, dispatch functions|Decision sits inside functions that parse, validate, sanitize, convert, or format data, including match arms or switch cases dispatching on a value or type.|204|
|8|Dedicated predicate helper|A named helper or predicate function, such as `isX`, `shouldX`, `getX`, or `detectX`, computes the trigger decision, and callers use its result.|206|
|9|Error, exit, cleanup handlers|Decision sits in catch or finally blocks, error or failed-response branches, retry callbacks, teardown cleanup, process exit or signal handlers, or uncaught-exception handlers.|129|
|10|Multiple distributed call sites|Trigger logic is split across several functions, strategies, or call-site guards, with each site gating part of the repair. Apply it alongside the specific location labels.|286|
|11|Build, CI, declarative tables|Decision sits outside imperative branching: build scripts, CI workflow conditionals, compile-time platform attributes, declarative policy rule files, or static pattern and lookup tables.|47|
