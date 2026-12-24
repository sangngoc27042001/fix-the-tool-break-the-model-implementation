"""Step 3 coding with Gemini Decision 2 (OpenRouter Decisions API): scope, trigger_location and trigger_basis, all in ONE request per event.
  python3 src/decide_gemini.py --run runs/<run> [--version v1|v2] [--keys-file golden_step3/golden_step3_sample.csv] [--workers 8] [--max-usd 2] [--dry]
- State: the Step 2 input of the event (runs/2026-12-22_step2_inputs/inputs/<NAME>.txt): PR B, PR A, A's changed lines, functions at G- and G+.
- 23 true/false (noul) questions: 5 for scope (one per value; the label is the value with the highest probability), 6 for the location
  categories and 12 for the basis categories (spec/proposal/idea4/taxonomy/). Each question is self-contained: the event context, the
  field definition, Sang's decisions S1-S6 where they apply, and the category or value description.
- Retries: exp01 runner.post (8 HTTP attempts, 10-minute deadline), 2 extra passes over failed events. Resumable.
--split sends one request per location / basis category and one request with all scope questions (19 requests per event).
v2 adds the clarifications from the v1 failure cases to every question and three scope-part questions (part_enter, part_leave,
part_settled) from which src/evaluate.py derives a second scope label.
Writes <run>/config.json, <run>/questions.json and <run>/raw.jsonl (one line per attempt: key, probabilities per question, tokens, cost_usd, error)."""
import argparse, csv, hashlib, json, os, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
EXP = pathlib.Path(__file__).resolve().parent.parent; ROOT = EXP.parent.parent; H = ROOT / "002_generalization_candidates"
sys.path.insert(0, str(H.parent / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"))
import common as C, runner as R
TAX = H.parent / "spec/proposal/idea4/taxonomy"; MODEL = "google/gemini-decision-2"
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--keys-file", default=str(H / "golden_step3/golden_step3_sample.csv"))
ap.add_argument("--inputs", default=str(H / "runs/2026-12-22_step2_inputs/inputs")); ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--max-usd", type=float, default=2); ap.add_argument("--version", choices=["v1", "v2"], default="v1"); ap.add_argument("--split", action="store_true"); ap.add_argument("--questions-file"); ap.add_argument("--retry-rounds", type=int, default=2); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else EXP / a.run; RUN.mkdir(parents=True, exist_ok=True); OUT = RUN / "raw.jsonl"
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1:3] for l in open(TAX / f).read().strip().split("\n")[2:]]
CTX = ("The state is one patch-generalization event from an LLM coding-agent project: pull request B generalized a repair action that an earlier "
       "bug-fixing pull request A introduced. It shows both PRs, the lines of A that B changed, and the code B changed before B (G-) and after B (G+). "
       "The repair action is the behaviour in A's lines that B changed (what the program does to recover or avoid a problem). The trigger condition "
       "is the code rule that decides when that action runs. Use only the code and PR texts shown.")
TRIG = " Describe only the trigger condition that B changed or reused, at G+; ignore other checks in the same code."
SCOPE = {
 "preserved": "The repair action runs in the same kinds of situations before and after B. A check that only moved, or an action that now does more under the same trigger, is preserved.",
 "expanded": "After B the repair action runs in at least one new kind of real situation (for example a new call site, provider, error code or input class), and no real use case of the action leaves. A new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count as a situation leaving.",
 "contracted": "After B some real use cases of the repair action no longer run it, and no new kind of situation enters.",
 "bidirectional": "After B some real use cases of the repair action no longer run it, and at least one new kind of situation enters.",
 "unknown": "The code shown does not settle the scope: the trigger condition is not shown, or whether a situation enters or leaves depends on code that is not shown (callers, SDK behaviour, configuration defaults)."}
Q = {}
for v, d in SCOPE.items():
    Q[f"scope_{v}"] = {"type": "noul", "instructions": f"{CTX} Repair scope is the set of kinds of situations in which the repair action runs. Compare G- with G+. Scope value '{v}': {d} Is the scope of this event '{v}'? Exactly one scope value applies.",
                       "criteria": {"true": f"scope is {v}", "false": f"scope is not {v}"}}
for pre, f, what in [("loc", "taxonomy_location.md", "trigger_location: where the decision that makes the repair action run sits, at G+, relative to the code that performs the repair action (not the application layer, the kind of statement or the number of places). Location is where the condition is evaluated."),
                     ("bas", "taxonomy_basis.md", "trigger_basis: which information the decision that makes the repair action run uses, at G+. If the repair runs on every call path with no runtime condition, no basis category applies.")]:
    for name, desc in cats(f):
        Q[f"{pre}_{slug(name)}"] = {"type": "noul", "instructions": f"{CTX} Field {what}{TRIG} Category '{name}': {desc} Does this category apply to this event? Several categories of the field can apply.",
                                    "criteria": {"true": f"'{name}' applies", "false": f"'{name}' does not apply"}}
if a.version == "v2":   # clarifications from the v1 failure cases (README, "Prompt v2"); no worked examples
    SCOPE_RULES = (" Count kinds of situations, not condition text: a refactor that moves the logic into a shared helper and calls it from a place that did not run the action before adds a situation; "
                   "code that only moved adds nothing; a new caller adds nothing if it always switches the action off. Check every narrowing at G+ (added guards, stricter patterns, a value read from a different source, "
                   "platform or mode limits, an earlier return, a removed branch or mapping) for G- situations that no longer run the action. A situation leaving counts only if it is a real use case of the repair action; "
                   "a new guard against degenerate input (empty, whitespace-only, oversized, malformed, null) does not count. Letting more inputs reach the action (for example an exception to an exclusion) makes situations enter; "
                   "letting fewer reach it makes them leave. If the trigger is unchanged and the action only does more each time, nothing enters or leaves.")
    for v in SCOPE: Q[f"scope_{v}"]["instructions"] = Q[f"scope_{v}"]["instructions"].replace(" Is the scope of this event", SCOPE_RULES + " Is the scope of this event")
    PARTS = {"enter": "Does at least one new kind of real situation run the repair action after B (G+) that did not run it before B (G-)?",
             "leave": "Does at least one real use case of the repair action that ran it before B (G-) no longer run it after B (G+)?",
             "settled": "Does the code shown settle whether situations enter or leave? Answer false if the trigger condition is not shown, or if the answer depends on code that is not shown (callers, external SDK behaviour, configuration defaults)."}
    for k, qq in PARTS.items():
        Q[f"part_{k}"] = {"type": "noul", "instructions": f"{CTX} Repair scope is the set of kinds of situations in which the repair action runs.{SCOPE_RULES} {qq}", "criteria": {"true": "yes", "false": "no"}}
    CL = {
     "loc": " The location is where the condition is evaluated. If a separately named function computes the decision (a predicate, a resolver, a classifier) and the action site only uses its result, that is 'Separate predicate helper', even when the action site wraps the call in an if; 'Same function as action' applies only when the condition itself is written in the function that performs the action. 'Caller invoking action implementation' applies when the code that performs the action is a separate function or module and the place that tests the condition calls it. 'Upstream parameter-passing code' applies when the code that performs the action receives the deciding value (a flag, a limit, a list, an option) as an argument, field or setting that other code computed or chose; it can apply together with another category.",
     "bas": " Basis is the kind of information the condition reads, not the operation it uses. A pattern, prefix or set-membership test on a model name or provider is 'Model, provider, auth identity'; on an error code, status or error message it is 'Errors, HTTP, network properties'; 'Input text syntactic patterns' is for the lexical form of user, tool, command or file text. 'Configured settings and flags' is a value read from configuration or flags; 'Caller-supplied flags and options' is a value passed in as an argument, prop or option by the caller, of any type; decide by where the value comes from. 'Parse or lookup outcome' applies only when the decision depends on whether parsing, resolving or finding something succeeded; a membership test against a fixed list of known values is not a lookup outcome. 'Counts, sizes, durations, attempts' applies when a quantity is compared with a limit or an attempt number is tested; a plain emptiness check is not a count. 'Object structure and shape' applies only when no more specific category describes the information."}
    for q in Q:
        if q[:3] in CL: Q[q]["instructions"] = Q[q]["instructions"].replace(" Category '", CL[q[:3]] + " Category '", 1)
if a.questions_file: Q = json.load(open(a.questions_file if os.path.isabs(a.questions_file) else EXP / a.questions_file))   # v3+: built by src/build_gemini_questions.py
qsha = hashlib.sha256(json.dumps(Q, sort_keys=True).encode()).hexdigest()[:16]
name = lambda k: k.replace("/", "__").replace("#", "__")
keys = [r["key"] for r in csv.DictReader(open(a.keys_file))]
def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["key"]] = j
    return d
ok = lambda j: j is not None and not j.get("error")
if a.dry:
    todo = [k for k in keys if not ok(answered().get(k))]; ch = sum(len(open(f"{a.inputs}/{name(k)}.txt").read()) for k in todo)
    print(f"events {len(keys)}, to do {len(todo)}, questions {len(Q)}, state chars {ch:,}"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and old["questions_sha256"] != qsha: sys.exit("this run used other questions; use a new --run folder")
json.dump(old or dict(model=MODEL, version=a.questions_file or a.version, split=a.split, questions_sha256=qsha, n_questions=len(Q), keys_file=a.keys_file, inputs=a.inputs, started=time.strftime("%Y-%m-%d %H:%M:%S")), open(RUN / "config.json", "w"), indent=1)
json.dump(Q, open(RUN / "questions.json", "w"), indent=1, ensure_ascii=False)

def one(k, stop):
    if stop.is_set(): return None
    rec = {"key": k}; t0 = time.time()
    try:
        state = open(f"{a.inputs}/{name(k)}.txt").read()
        groups = [[q for q in Q if q.startswith(("scope_", "part_"))]] + [[q] for q in Q if q.startswith(("loc_", "bas_"))] if a.split else [list(Q)]
        ans = {}; u = {"input_tokens": 0, "cost": 0.0}; resp = {}
        for grp in groups:   # --split: one request per location / basis category, one for the scope questions (19 requests per event)
            resp = R.post("decisions", {"model": MODEL, "state": state, "questions": {q: Q[q] for q in grp}}, KEY)
            if "error" in resp: raise RuntimeError(str(resp["error"])[:300])
            uu = resp.get("usage") or {}; u["input_tokens"] += uu.get("input_tokens") or 0; u["cost"] += uu.get("cost") or 0; ans.update(resp.get("answers") or {})
        rec["requests"] = len(groups)
        p = {q: (ans.get(q) or {}).get("noul") for q in Q}; miss = [q for q, v in p.items() if not isinstance(v, (int, float))]
        rec.update(p=p, input_tokens=u.get("input_tokens"), cost_usd=u.get("cost"), served_model=resp.get("model"), error=f"missing answers: {miss}" if miss else None)
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:400]
    rec["latency_s"] = round(time.time() - t0, 1); return rec

spent = 0.0; stop = threading.Event(); lock = threading.Lock()
for rnd in range(1 + a.retry_rounds):
    todo = [k for k in keys if not ok(answered().get(k))]
    if not todo or stop.is_set(): break
    if rnd: time.sleep(30 * rnd)
    print(f"round {rnd}: {len(todo)} events", file=sys.stderr); n = 0
    with open(OUT, "a") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(one, k, stop) for k in todo]):
            rec = fut.result()
            if rec is None: continue
            with lock:
                f.write(json.dumps(rec) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                if spent > a.max_usd and not stop.is_set(): stop.set(); print(f"\nstopping: ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
                if n % 25 == 0 or n == len(todo): print(f"\r  {n}/{len(todo)}  ${spent:.3f}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
fin = answered(); print(f"done: {sum(ok(fin.get(k)) for k in keys)} of {len(keys)}; spent this invocation ${spent:.3f} (OpenRouter usage.cost)", file=sys.stderr)
