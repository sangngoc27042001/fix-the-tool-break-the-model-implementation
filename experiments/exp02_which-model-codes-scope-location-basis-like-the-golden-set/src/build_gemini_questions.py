"""Build the Gemini Decision 2 question set (v3 and later) as a JSON file: one self-contained true/false question per label, with the
label's own decision rule in `instructions` and explicit true/false conditions in `criteria`. No worked examples.
  python3 src/build_gemini_questions.py --version v3 --out prompts_gemini/questions_v3.json
Labels: 5 scope values, 3 scope parts (enter / leave / settled), 6 location and 12 basis categories (names and descriptions from the main taxonomy).
Edit RULES / CRITERIA below for a new version and give it a new --version name."""
import argparse, json, pathlib, re
EXP = pathlib.Path(__file__).resolve().parent.parent; ROOT = EXP.parent.parent; TAX = ROOT / "spec/proposal/idea4/taxonomy"
ap = argparse.ArgumentParser(); ap.add_argument("--version", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1:3] for l in open(TAX / f).read().strip().split("\n")[2:]]

CTX = ("The state is one patch-generalization event from an LLM coding-agent project: pull request B generalized a repair action that an earlier "
       "bug-fixing pull request A introduced. It shows both PRs, the lines of A that B changed, and the code B changed before B (G-) and after B (G+). "
       "Use only the code and PR texts shown. The repair action is what A added to handle the problem it fixed, taken from the behaviour in A's lines that B changed; "
       "name it from the side of the fix: if A's fix is an allowance, exception or fallback (admit, accept, include, open, use another value), the action is that allowance, "
       "not the rejection or default that still applies to other cases. The trigger condition is the code rule that decides when the repair action runs.")
PATH = (" The decision path is every check at G+ that decides which kinds of situations run the repair action on B's changed or reused path: the guard at the action site, "
        "a guard in a caller that decides whether to call the code that performs the action, and the checks inside a helper whose result decides it. "
        "Leave out defensive checks that only protect against missing or malformed values (null checks, typeof object checks before reading a field), helpers that only "
        "convert or resolve a value the action then uses, and code after the decision (logging, formatting, messages).")
SCOPE_CTX = (" Repair scope is the set of kinds of real situations in which the repair action runs. Compare G- with G+ situation by situation. Count situations, not condition text: "
             "a refactor that moves the logic into a shared helper and calls it from a place that did not run the action before adds a situation; code that only moved adds nothing; "
             "a new caller adds nothing if it always switches the action off. A situation leaves when the G- code ran the action for it and the G+ code does not, for example because of "
             "an added guard, a stricter pattern, a value read from a different source, a platform or mode limit, an earlier return, or a removed branch or mapping arm. "
             "A situation leaving counts only if it is a real use case; a new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count, "
             "but a new condition that blocks valid, realistic inputs (a capability check, a budget or fit check, a configuration switch) does. If the trigger is unchanged and the action "
             "only does more each time, nothing enters or leaves.")
SCOPE = {
 "preserved": ("No kind of situation enters and no real use case leaves.", "at least one new kind of situation runs the action, or a real use case no longer runs it, or the code shown cannot settle it"),
 "expanded": ("At least one new kind of situation runs the action after B, and no real use case leaves.", "nothing new runs the action, or a real use case leaves, or the code shown cannot settle it"),
 "contracted": ("At least one real use case no longer runs the action after B, and no new kind of situation enters.", "no real use case leaves, or a new situation also enters, or the code shown cannot settle it"),
 "bidirectional": ("At least one real use case no longer runs the action after B, and at least one new kind of situation enters.", "nothing leaves, or nothing enters, or the code shown cannot settle it"),
 "unknown": ("The trigger condition is not in the code shown, or whether a situation enters or leaves depends on code that is not shown (callers, external SDK behaviour, configuration defaults).",
             "the code shown is enough to decide whether situations enter or leave, even if some unrelated code is missing")}
PARTS = {
 "enter": ("Does at least one new kind of real situation run the repair action at G+ that did not run it at G-?", "a new call site, input class, provider, error code, mode or other kind of situation now runs the action", "every situation that runs the action at G+ already ran it at G-"),
 "leave": ("Does at least one real use case that ran the repair action at G- no longer run it at G+?", "a G- situation that is a real use case no longer reaches the action at G+", "every real G- use case still runs the action at G+ (dropping only degenerate inputs does not count)"),
 "settled": ("Is the code shown enough to decide whether situations enter or leave?", "the trigger condition is shown at G+ and the comparison can be made from the code shown, even if unrelated code is missing",
             "the trigger condition is not shown at all, or the answer to enter or leave hinges on code that is not shown (a caller, an external SDK, a configuration default)")}
LOC_FIELD = (" Field trigger_location: where the checks on the decision path sit, relative to the code that performs the repair action (not the application layer, the kind of statement "
             "or the number of places). Several location categories apply when parts of the decision sit in different places.")
BAS_FIELD = (" Field trigger_basis: which kinds of information the checks on the decision path read. Score the information of every check on the decision path, not only the main one; "
             "basis is the kind of information, not the operation used to test it.")
LOC = {  # category -> (rule, true condition, false condition)
 "Same function as action": ("A check on the decision path is written in the function, method, hook or callback that performs the repair action, including an if at the action site that tests a helper's result.",
     "the function that performs the action contains a check on the decision path", "the function that performs the action has no check of its own and only runs when other code decides; a function that only computes and returns a decision value does not perform the action"),
 "Caller invoking action implementation": ("The code that performs the action is a separate function or module, and a place that calls it decides whether to call it: an if or branch around the call, or an event or error handler whose firing triggers the call.",
     "a caller holds a check or branch, or is an event or error handler, that decides whether the separate action implementation is called", "the action is performed inline where the decision is made, or the call has no choice of its own"),
 "Separate predicate helper": ("A separately named function computes the decision (a predicate, a classifier, or a function that returns whether or which way the repair applies) and the action site uses its result.",
     "a named helper returns the decision that the action site acts on", "no separate function computes the decision, or the helper only converts or resolves a value the action uses"),
 "Separate error-classification layer": ("Error, stream-validation or response-mapping code turns a failure into an error type, status or code that other code then retries or recovers from.",
     "the decision includes classifying a failure into a type or status in code separate from the retry or recovery", "no separate code classifies failures for this action"),
 "Upstream parameter-passing code": ("The code that performs the action receives the deciding value (a flag, a limit, a list, an option, a mode) as an argument, field or setting that other code computed or chose.",
     "the action code tests a value that some other code computed and passed to it", "the action code computes or reads the deciding value itself"),
 "Declarative rules or prompt text": ("The deciding entries are data rather than code branches: a table, a list or pattern constant, a policy or rule file, or prompt text that other code or an agent evaluates.",
     "the situations that run the action are listed in data (a table, list, pattern constant, rule file or prompt text)", "the situations are decided only by code branches"),
}
BAS = {
 "Errors, HTTP, network properties": ("The decision reads an error or failure: its class, code, status or message, an HTTP status, header, method or URL, or network properties; also a check that runs because an error happened (a catch block, an error callback, an error result).",
     "a check on the decision path reads an error, failure, HTTP or network property, or runs only because a failure happened", "no check on the decision path depends on an error, failure, HTTP or network property"),
 "Model, provider, auth identity": ("The decision reads the model name or prefix, model catalogue metadata, the provider kind, backend type or authentication type, including pattern or list tests on a model or provider name.",
     "a check reads which model, provider, backend or auth type is in use", "no check depends on the model, provider, backend or auth type"),
 "Configured settings and flags": ("The decision reads a value from user or project configuration, settings, secrets or experiment flags, read directly by the deciding code.",
     "a check reads a configuration value, setting or flag", "no check reads configuration; a value passed in by the caller is a caller-supplied option instead"),
 "Environment variables and platform": ("The decision reads a process environment variable, the OS or compile-time target platform, the runner environment or terminal identification.",
     "a check reads an environment variable, the platform, the runner or the terminal", "no check depends on the environment or platform"),
 "Filesystem existence, contents, paths": ("The decision reads whether files or directories exist, their contents or modes, or the structure and containment of file paths and names.",
     "a check reads file existence, contents, modes, paths or file names", "no check depends on files or paths"),
 "Input text syntactic patterns": ("The decision reads the lexical form of user, tool, command or file text: key codes, prefixes, regex matches, comment markers, command words.",
     "a check tests the lexical form of user, tool, command or file text", "no check tests text form, or the text tested is a model name (model identity) or an error message or code (errors)"),
 "Object structure and shape": ("The decision reads the type, kind, role, part type or field presence of a message, event, payload or response object, and that check separates the situations that run the repair.",
     "a type, kind, role or field-presence check on an object is part of what selects the situations that run the repair", "the only object checks are defensive guards before the real check, or a more specific category describes the information"),
 "Parse or lookup outcome": ("The decision reads whether parsing, resolving or finding something succeeded: a null or missing result, not found, a failed parse, an empty lookup result.",
     "a check tests whether a parse, resolution or lookup succeeded or returned a missing value", "no check depends on success or failure of a parse or lookup; a membership test against a fixed list of known values is not a lookup outcome"),
 "Counts, sizes, durations, attempts": ("The decision compares a quantity with a limit or threshold (token, line, byte or item counts, lengths, elapsed time, deadlines) or tests an attempt number.",
     "a check compares a count, size, duration or attempt number with a limit", "no such comparison; a plain emptiness check (zero length, non-empty) is not a count"),
 "Caller-supplied flags and options": ("The decision reads a value passed in as a function argument, prop or option by the caller, of any type (a boolean, an identifier, a list, a mode).",
     "a check reads an argument, prop or option given by the caller of the deciding code", "the deciding code reads its values from configuration, environment or program state rather than from its caller"),
 "Permission, trust, approval state": ("The decision reads authorization results, workspace trust, sender or group approval, author association, or permission and approval modes.",
     "a check reads a permission, trust or approval decision or mode", "no check depends on permission, trust or approval"),
 "Runtime entity state": ("The decision reads in-memory state of the running program: session identity or history, task or agent status, process liveness, stored collections, recent items, timers, pending queues or drafts, store or cached values.",
     "a check reads in-memory state of a session, task, process, store or queue", "no check depends on in-memory program state"),
}
NOCOND = " If the repair action runs on every call path with no runtime condition, no basis category applies."
V = int(a.version.lstrip("v"))
if V >= 4:   # clarifications from the v3 false positives
    LOC["Same function as action"] = ("A check on the decision path is written in the function, method, hook or callback that itself performs the repair action, including an if at the action site that tests a helper's result.",
        "the function that performs the action contains a check on the decision path",
        "the function that performs the action has no check of its own; a function whose checks only produce a returned decision value (true or false, a category, a resolved choice) used by other code is a predicate helper, not the function that performs the action")
    LOC["Separate predicate helper"] = ("A separately named function computes the decision and returns it (true or false, a category, a route, or the chosen value), and other code acts on that result. The checks written inside such a function belong to this category.",
        "a named function returns the decision that other code acts on", "no separate function returns the decision, or the helper only converts a value without deciding whether or which way the repair applies")
    LOC["Declarative rules or prompt text"] = ("The deciding entries are maintained as data separate from the deciding branch: a lookup table or pattern constant defined apart from the check, a policy, rule or configuration file, or prompt text that an agent evaluates.",
        "the situations that run the action are listed in a separate table, pattern constant, rule file or prompt text",
        "the situations are decided by code branches; a short list or set written inline in the condition is still code")
    BAS["Caller-supplied flags and options"] = ("The decision reads an explicit flag, option or mode that the caller passes in to switch the behaviour (a boolean, a mode name, an options field, an allow or force switch).",
        "a check reads a switch, flag, option or mode argument given by the caller",
        "the arguments only carry the data being examined (a path, a message list, a settings object, an error, a model name); score the category for what that data is instead")
    PARTS.pop("settled")
    PARTS["unseen"] = ("Does deciding whether situations enter or leave depend on code that is not shown?",
        "the trigger condition is not in the code shown, or the answer hinges on a caller, an external SDK or a configuration default that is not shown",
        "the trigger condition is shown and the comparison can be made from the code shown; missing code that does not change the answer does not matter")
if V >= 5:   # per label, keep the wording that worked best in v2-v4: v2-style rules for these two, v3 "settled" question for scope
    LOC["Same function as action"] = ("The condition itself is written in the function that performs the repair action. If a separately named function computes the decision and the action site only uses its result, that is 'Separate predicate helper', even when the action site wraps the call in an if.",
        "the condition that decides is written in the function that performs the action", "the decision is computed in a separate predicate, in a caller, or upstream, and the action's function only uses the result")
    BAS["Caller-supplied flags and options"] = ("The decision reads a value passed in as a function argument, prop or option by the caller, of any type (a boolean, an identifier, a list, a mode); decide by where the value comes from at the point of the decision.",
        "a check reads an argument, prop or option given by the caller of the deciding code", "the deciding code reads its values from configuration, environment or program state rather than from its caller")
    PARTS.pop("unseen", None)
    PARTS["settled"] = ("Is the code shown enough to decide whether situations enter or leave?", "the trigger condition is shown at G+ and the comparison can be made from the code shown, even if unrelated code is missing",
             "the trigger condition is not shown at all, or the answer to enter or leave hinges on code that is not shown (a caller, an external SDK, a configuration default)")
if V >= 6:   # boundary patterns: general patterns of the cases that usually fail (written from the tune half only, not copied cases)
    SCOPE_CTX += (" Boundary patterns. (1) The guard looks unchanged but a new item is added to the list or set it checks, a new call site or branch reuses the same check, "
        "or the action now handles a new kind of case it did not handle before: expanded, not preserved. (2) Code that only routes the same calls through a new shared helper, "
        "with the same situations: preserved, not expanded. (3) A rewrite that adds new entry points or new matching forms and at the same time limits an old entry point "
        "(for example to some platforms), flips a fallback order so an old case rarely runs, removes an endpoint or branch that used to trigger the action, or stops accepting "
        "some forms the old code accepted: bidirectional, not expanded. (4) A match made stricter (wildcard modifiers or patterns made exact, an extra condition joined with and) "
        "with nothing new added: contracted, not preserved. (5) A single predicate split into several, where one of the new predicates drops an old rule while new cases are added: "
        "bidirectional. (6) Unknown only when the missing code could change whether situations enter or leave (the deciding helper, the consuming code of a constant, the caller "
        "that chooses the mode, a configuration default); if the trigger is shown and the missing code is only a helper whose role is clear, the scope is settled.")
    PATH_BOUNDARY = (" Boundary patterns for location. An if at the action site that tests a helper, if (isX(...)) then repair: 'Same function as action' and 'Separate predicate helper'. "
        "A function whose checks only end in return true or false, or return the chosen value, used by other code: 'Separate predicate helper' only. "
        "A value computed by a helper and used directly, value = resolveX(...), with no check at the action site: 'Separate predicate helper' only. "
        "An event or error handler, or a branch, that calls a separate function performing the repair: 'Caller invoking action implementation', plus 'Same function as action' if that function has its own guard. "
        "A flag or limit computed elsewhere and tested in the action code: 'Upstream parameter-passing code' plus 'Same function as action'. "
        "A short list or set written inside the condition: code, not 'Declarative rules or prompt text'.")
    LOC_FIELD += PATH_BOUNDARY if V == 6 else ""
if V >= 7:   # keep the scope patterns, add the polarity pattern; keep only the two location patterns that helped on the tune half
    SCOPE_CTX += (" (7) If the repair action is itself a skip, exclusion, omission, filter or pass-through, more inputs being skipped, excluded or passed through means "
        "the action runs in more situations: expanded, not contracted.")
    if V == 7: LOC_FIELD += (" Boundary patterns for location. An event or error handler, or a branch, that calls a separate function performing the repair: 'Caller invoking action implementation'. "
        "A short list or set written inside the condition is code, not 'Declarative rules or prompt text'.")
    # v8 (final): location and basis questions as in v5 (best on the tune half), scope questions as in v7
if V >= 9:   # codebook decisions K2-K4 (Sang, 2026-12-22): polarity = branch A's lines added; oversized / malformed input is degenerate; strict S5
    CTX = CTX.replace("name it from the side of the fix: if A's fix is an allowance, exception or fallback (admit, accept, include, open, use another value), the action is that allowance, "
                      "not the rejection or default that still applies to other cases.",
                      "take it as the branch that A's own lines added: if A added a guard that blocks, drops, warns or shows a recovery screen, that branch is the action and an exemption added by B "
                      "makes situations leave it; if A added an exception or fallback that allows or substitutes something, that branch is the action and widening it makes situations enter.")
    SCOPE_CTX = SCOPE_CTX.replace("a new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count",
                                  "a new guard against degenerate input (empty, whitespace-only, null, oversized values, malformed or unusual syntax) does not count")
    SCOPE_CTX += " If the trigger is unchanged, the scope is preserved even if the action now covers more each time it runs."
Q = {}
for v, (rule, false) in SCOPE.items():
    Q[f"scope_{v}"] = {"type": "noul", "instructions": f"{CTX}{SCOPE_CTX} Scope value '{v}': {rule} Exactly one scope value applies. Is the scope of this event '{v}'?",
                       "criteria": {"true": f"scope is {v}: {rule}", "false": f"scope is not {v}: {false}"}}
for k, (q, t, f) in PARTS.items():
    Q[f"part_{k}"] = {"type": "noul", "instructions": f"{CTX}{SCOPE_CTX} {q}", "criteria": {"true": t, "false": f}}
names = {n for n, _ in cats("taxonomy_location.md")} | {n for n, _ in cats("taxonomy_basis.md")}
assert set(LOC) | set(BAS) == names, (set(LOC) | set(BAS)) ^ names
for pre, f, field, rules, extra in (("loc", "taxonomy_location.md", LOC_FIELD, LOC, ""), ("bas", "taxonomy_basis.md", BAS_FIELD, BAS, NOCOND)):
    for n, desc in cats(f):
        rule, t, fa = rules[n]
        Q[f"{pre}_{slug(n)}"] = {"type": "noul", "instructions": f"{CTX}{PATH}{field}{extra} Category '{n}': {desc} Rule: {rule} Several categories of the field can apply. Does '{n}' apply to this event?",
                                 "criteria": {"true": f"'{n}' applies: {t}", "false": f"'{n}' does not apply: {fa}"}}
pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True); json.dump(Q, open(a.out, "w"), indent=1, ensure_ascii=False)
print(f"{a.version}: {len(Q)} questions -> {a.out}")
