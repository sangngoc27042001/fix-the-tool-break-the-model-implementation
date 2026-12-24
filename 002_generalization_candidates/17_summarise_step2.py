"""Step 2a (TnT-LLM summarisation): one summary of trigger_location and trigger_basis per generalization event.
  python3 17_summarise_step2.py --run runs/<run> [--inputs runs/2026-12-22_step2_inputs] [--keys-file <file>] [--model deepseek/deepseek-v4.1-flash-1214]
         [--workers 8] [--max-usd 3] [--dry]
- Prompt: spec/proposal/idea4/prompts/step2_taxonomy/2a_summarise.md with {{use_case}} = use_case.md, {{summary_length}} = 60,
  {{explanation_length}} = 30 (labelling-and-taxonomy-plan.md, "Step 2 models and parameters"), {{input_text}} = the event input; sent as one user message.
- OpenRouter chat completions via exp01's runner.post (8 HTTP attempts with backoff, 10-minute deadline); an answer cut off by the token
  limit or missing a tag is retried once with twice the max_tokens; 2 extra passes over failed events. Resumable.
Writes <run>/config.json, <run>/prompt_template.md and <run>/raw.jsonl (one line per attempt: key, trigger_location, trigger_basis,
explanation, tokens, cost_usd from OpenRouter, latency_s, error)."""
import argparse, hashlib, json, os, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
H = pathlib.Path(__file__).resolve().parent
EXP_SRC = H.parent / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"; sys.path.insert(0, str(EXP_SRC))
import common as C, runner as R
PD = H.parent / "spec" / "proposal" / "idea4" / "prompts" / "step2_taxonomy"
PARAMS = {"summary_length": "60", "explanation_length": "30"}
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--inputs", default="runs/2026-12-22_step2_inputs")
ap.add_argument("--keys-file"); ap.add_argument("--model", default="deepseek/deepseek-v4.1-flash-1214"); ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--max-usd", type=float, default=3); ap.add_argument("--max-tokens", type=int, default=4000); ap.add_argument("--retry-rounds", type=int, default=2)
ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else H / p
RUN = P(a.run); RUN.mkdir(parents=True, exist_ok=True); OUT = RUN / "raw.jsonl"; IN = P(a.inputs) / "inputs"
TEMPLATE = (PD / "2a_summarise.md").read_text().replace("{{use_case}}", (PD / "use_case.md").read_text().strip())
for k, v in PARAMS.items(): TEMPLATE = TEMPLATE.replace("{{" + k + "}}", v)
name = lambda k: k.replace("/", "__").replace("#", "__")
keys = [l.strip() for l in open(a.keys_file) if l.strip()] if a.keys_file else [m["key"] for m in json.load(open(P(a.inputs) / "manifest.json")) if "chars" in m]

def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["key"]] = j
    return d
done_ok = lambda j: j is not None and not j.get("error")
if a.dry:
    todo = [k for k in keys if not done_ok(answered().get(k))]; ch = sum(len((IN / f"{name(k)}.txt").read_text()) for k in todo)
    print(f"events {len(keys)}, to do {len(todo)}, input chars {ch:,} (~{(ch + len(TEMPLATE) * len(todo)) // 4:,} tokens)"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
cfg = dict(model=a.model, template_sha256=hashlib.sha256(TEMPLATE.encode()).hexdigest()[:16], params=PARAMS, temperature=0.2, max_tokens=a.max_tokens,
           inputs=str(P(a.inputs)), started=time.strftime("%Y-%m-%d %H:%M:%S"))
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and (old["model"] != cfg["model"] or old["template_sha256"] != cfg["template_sha256"]): sys.exit("this run used another model or prompt; use a new --run folder")
json.dump(old or cfg, open(RUN / "config.json", "w"), indent=1); (RUN / "prompt_template.md").write_text(TEMPLATE)
tag = lambda t, s: (re.search(rf"<{t}>(.*?)</{t}>", s or "", re.S) or [None, None])[1]

def one(k, stop):
    if stop.is_set(): return None
    rec = {"key": k, "model": a.model}; t0 = time.time(); cost = 0.0; pt = ct = 0; mt = a.max_tokens
    try:
        msg = TEMPLATE.replace("{{input_text}}", (IN / f"{name(k)}.txt").read_text())
        for attempt in range(2):
            resp = R.post("chat/completions", {"model": a.model, "messages": [{"role": "user", "content": msg}], "temperature": 0.2, "max_tokens": mt, "usage": {"include": True}}, KEY)
            if "error" in resp: raise RuntimeError(str(resp["error"])[:300])
            u = resp.get("usage") or {}; cost += u.get("cost") or 0; pt += u.get("prompt_tokens", 0); ct += u.get("completion_tokens", 0)
            ch = resp["choices"][0]; txt = ch["message"].get("content") or ""
            loc, bas, exp = tag("trigger_location", txt), tag("trigger_basis", txt), tag("explanation", txt)
            if loc and bas: break
            mt *= 2
        rec.update(trigger_location=(loc or "").strip(), trigger_basis=(bas or "").strip(), explanation=(exp or "").strip(), finish_reason=ch.get("finish_reason"),
                   served_model=resp.get("model"), provider=resp.get("provider"), prompt_tokens=pt, completion_tokens=ct, cost_usd=cost,
                   error=None if (loc and bas) else f"missing tags: {txt[:200]}")
    except Exception as e:
        rec.update(cost_usd=cost, error=f"{type(e).__name__}: {e}"[:400])
    rec["latency_s"] = round(time.time() - t0, 1); return rec

spent = 0.0; stop = threading.Event(); lock = threading.Lock()
for rnd in range(1 + a.retry_rounds):
    done = answered(); todo = [k for k in keys if not done_ok(done.get(k))]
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
                if n % 20 == 0 or n == len(todo): print(f"\r  {n}/{len(todo)}  ${spent:.4f}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
fin = answered()
print(f"done: {sum(done_ok(fin.get(k)) for k in keys)} of {len(keys)} summarised; spent this invocation ${spent:.4f} (OpenRouter usage.cost)", file=sys.stderr)
