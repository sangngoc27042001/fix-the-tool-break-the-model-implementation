"""Step 3 coding with a chat model on OpenRouter, split into TWO calls per event: scope (prompts/scope_prompt.md) and
trigger location + basis (prompts/trigger_prompt.md, with the main taxonomy filled in).
  python3 src/run_chat.py --model anthropic/claude-haiku-5.5 --run runs/<run> [--reasoning-effort medium] [--workers 8] [--max-usd 5] [--limit N] [--dry]
- Events: the 267 Step 3 golden events; the prompt is the system message, the Step 2 input of the event the user message.
- Each answer is parsed as JSON; scores become probabilities (score / 100) under the same keys as decide_gemini.py
  (scope_<value>, loc_<category>, bas_<category>), so src/evaluate.py scores both kinds of run.
- Retries: exp01 runner.post (8 HTTP attempts, 10-minute deadline); a call whose answer is cut off or does not parse is retried once with
  twice the max_tokens; 2 extra passes over failed events. Resumable. Cost = OpenRouter usage.cost.
--prompts DIR picks a prompt version folder (default prompts/); --keys-file takes the golden CSV or a plain list of keys.
A failed call's cost is still counted. --only-scope-with RUN runs only the scope call and copies the location and basis answers from RUN; --only-trigger-with RUN runs only the trigger call and copies the scope answer from RUN.
Writes <run>/config.json, <run>/scope_prompt.md, <run>/trigger_prompt.md, <run>/raw.jsonl."""
import argparse, csv, hashlib, json, os, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
EXP = pathlib.Path(__file__).resolve().parent.parent; ROOT = EXP.parent.parent; H = ROOT / "002_generalization_candidates"
sys.path.insert(0, str(ROOT / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"))
import common as C, runner as R
TAX = ROOT / "spec/proposal/idea4/taxonomy"
ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--run", required=True)
ap.add_argument("--reasoning-effort", choices=["low", "medium", "high"]); ap.add_argument("--keys-file", default=str(H / "golden_step3/golden_step3_sample.csv")); ap.add_argument("--prompts", default="prompts")
ap.add_argument("--inputs", default=str(H / "runs/2026-12-22_step2_inputs/inputs")); ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--max-usd", type=float, default=5); ap.add_argument("--max-tokens", type=int, default=8000); ap.add_argument("--retry-rounds", type=int, default=2)
ap.add_argument("--limit", type=int); ap.add_argument("--only-scope-with", help="run only the scope call; copy location and basis answers from this earlier run"); ap.add_argument("--only-trigger-with", help="run only the trigger call; copy the scope answer from this earlier run"); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else EXP / a.run; RUN.mkdir(parents=True, exist_ok=True); OUT = RUN / "raw.jsonl"
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1:3] for l in open(TAX / f).read().strip().split("\n")[2:]]
LOC, BAS = cats("taxonomy_location.md"), cats("taxonomy_basis.md")
PD = EXP / a.prompts
SCOPE_P = (PD / "scope_prompt.md").read_text()
TRIG_P = (PD / "trigger_prompt.md").read_text().replace("{{trigger_location_taxonomy}}", "\n".join(f"- **{n}**: {d}" for n, d in LOC)).replace("{{trigger_basis_taxonomy}}", "\n".join(f"- **{n}**: {d}" for n, d in BAS))
SV = ["preserved", "expanded", "contracted", "bidirectional", "unknown"]
name = lambda k: k.replace("/", "__").replace("#", "__")
keys = ([r["key"] for r in csv.DictReader(open(a.keys_file))] if a.keys_file.endswith(".csv") else [l.strip() for l in open(a.keys_file) if l.strip()])[: a.limit or None]
PARAMS = {"temperature": 0.2, "max_tokens": a.max_tokens, **({"reasoning": {"effort": a.reasoning_effort}} if a.reasoning_effort else {})}
def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["key"]] = j
    return d
ok = lambda j: j is not None and not j.get("error")
if a.dry:
    todo = [k for k in keys if not ok(answered().get(k))]; ch = sum(len(open(f"{a.inputs}/{name(k)}.txt").read()) for k in todo)
    print(f"events {len(todo)}, 2 calls each; input chars {2 * ch + len(todo) * (len(SCOPE_P) + len(TRIG_P)):,} (~{(2 * ch + len(todo) * (len(SCOPE_P) + len(TRIG_P))) // 3.5:,.0f} tokens)"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
sha = hashlib.sha256((SCOPE_P + TRIG_P).encode()).hexdigest()[:16]
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and (old["prompts_sha256"] != sha or old["model"] != a.model or old["params"] != PARAMS): sys.exit("this run used another model, prompt or params; use a new --run folder")
json.dump(old or dict(model=a.model, params=PARAMS, prompts_sha256=sha, keys_file=a.keys_file, inputs=a.inputs, only_scope_with=a.only_scope_with, only_trigger_with=a.only_trigger_with, started=time.strftime("%Y-%m-%d %H:%M:%S")), open(RUN / "config.json", "w"), indent=1)
(RUN / "scope_prompt.md").write_text(SCOPE_P); (RUN / "trigger_prompt.md").write_text(TRIG_P)

class CallError(Exception):
    def __init__(self, msg, cost): super().__init__(msg); self.cost = cost
if a.only_scope_with and a.only_trigger_with: sys.exit("use only one of --only-scope-with and --only-trigger-with")
TRIG_FROM = {}; COPY_FROM = a.only_scope_with or a.only_trigger_with
if COPY_FROM:
    for l in open(pathlib.Path(COPY_FROM) / "raw.jsonl" if os.path.isabs(COPY_FROM) else EXP / COPY_FROM / "raw.jsonl"):
        j = json.loads(l)
        if not j.get("error"): TRIG_FROM[j["key"]] = j
    keys = [k for k in keys if k in TRIG_FROM]
def call(prompt, text):
    cost = 0.0; pt = ct = 0; mt = a.max_tokens; last = ""
    for attempt in range(2):
        resp = R.post("chat/completions", {"model": a.model, "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": text}], **PARAMS, "max_tokens": mt, "usage": {"include": True}}, KEY)
        if "error" in resp: raise CallError(str(resp["error"])[:300], cost)
        u = resp.get("usage") or {}; cost += u.get("cost") or 0; pt += u.get("prompt_tokens", 0); ct += u.get("completion_tokens", 0)
        last = resp["choices"][0]["message"].get("content") or ""; m = re.search(r"\{.*\}", last, re.S)
        try: return json.loads(m.group(0)), cost, pt, ct, resp.get("model")
        except Exception: mt *= 2
    raise CallError(f"no parsable JSON: {last[:200]}", cost)

def one(k, stop):
    if stop.is_set(): return None
    rec = {"key": k, "model": a.model}; t0 = time.time(); cost = 0.0
    try:
        text = open(f"{a.inputs}/{name(k)}.txt").read()
        if a.only_trigger_with: sj, c1, p1, o1, served = TRIG_FROM[k]["scope_answer"], 0, 0, 0, None
        else: sj, c1, p1, o1, served = call(SCOPE_P, text); cost = c1
        if a.only_scope_with: tj, c2, p2, o2 = TRIG_FROM[k]["trigger_answer"], 0, 0, 0
        else: tj, c2, p2, o2, s2 = call(TRIG_P, text); cost += c2; served = served or s2
        p = {f"scope_{d['value']}": d["score"] / 100 for d in sj.get("scope", []) if d.get("value") in SV}
        for fld, pre, names in (("trigger_location", "loc", LOC), ("trigger_basis", "bas", BAS)):
            got = {d.get("value"): d.get("score") for d in tj.get(fld, [])}
            for n, _ in names: p[f"{pre}_{slug(n)}"] = (got.get(n) if isinstance(got.get(n), (int, float)) else None)
            for n, _ in names: p[f"{pre}_{slug(n)}"] = None if p[f"{pre}_{slug(n)}"] is None else p[f"{pre}_{slug(n)}"] / 100
        miss = [q for q in [f"scope_{v}" for v in SV] + [f"loc_{slug(n)}" for n, _ in LOC] + [f"bas_{slug(n)}" for n, _ in BAS] if p.get(q) is None]
        rec.update(p=p, scope_answer=sj, trigger_answer=tj, prompt_tokens=p1 + p2, completion_tokens=o1 + o2, cost_usd=cost, served_model=served, error=f"missing: {miss}" if miss else None)
    except Exception as e:
        rec.update(cost_usd=cost + getattr(e, "cost", 0), error=f"{type(e).__name__}: {e}"[:400])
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
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                if spent > a.max_usd and not stop.is_set(): stop.set(); print(f"\nstopping: ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
                if n % 20 == 0 or n == len(todo): print(f"\r  {n}/{len(todo)}  ${spent:.3f}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
fin = answered(); print(f"done: {sum(ok(fin.get(k)) for k in keys)} of {len(keys)}; spent this invocation ${spent:.3f} (OpenRouter usage.cost)", file=sys.stderr)
