"""Label the rows of a review queue with a chat model on OpenRouter (Step 1 prompt in use), one request per row.
  python3 12_chat_label_queue.py --queue runs/<gemini_run>/review_queue_kappa0.90.csv --run runs/<run> [--model anthropic/claude-haiku-5.5]
         [--reasoning-effort medium] [--workers 8] [--max-usd 8] [--dry]
- Input per row: the same text as Gemini Decision 2 got (build() of 08_build_golden_inputs.py, line endings normalised); rows over 300,000
  characters are not sent (recorded as prompt_too_long; they stay with the human).
- Request, parsing, retries (8 HTTP attempts, 10-minute deadline; doubled max_tokens after an answer cut off by the limit) and cost logging
  come from exp01's run_models.py; 2 extra passes over failed rows.
Writes <run>/config.json, <run>/system_prompt.md and <run>/raw.jsonl (one line per attempt: key, label, yes_score, parsed answer, tokens incl.
reasoning, cost_usd, latency_s, error)."""
import argparse, csv, importlib.util, json, os, pathlib, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
H = pathlib.Path(__file__).resolve().parent
EXP_SRC = H.parent / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"
PROMPT = H.parent / "spec" / "proposal" / "idea4" / "prompts" / "step1_screening" / "system_prompt_in_use.md"
sys.path.insert(0, str(EXP_SRC)); sys.path.insert(0, str(H))
import common as C, runner as R, run_models as M
spec = importlib.util.spec_from_file_location("b08", H / "08_build_golden_inputs.py"); B08 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B08)
MAXC = 300000
ap = argparse.ArgumentParser(); ap.add_argument("--queue", required=True); ap.add_argument("--run", required=True)
ap.add_argument("--model", default="anthropic/claude-haiku-5.5"); ap.add_argument("--reasoning-effort", choices=["low", "medium", "high"])
ap.add_argument("--rows", default=str(H / "runs/run3_full-context_2026-12-18/input/b_rows.json"))
ap.add_argument("--workers", type=int, default=8); ap.add_argument("--max-usd", type=float, default=8); ap.add_argument("--retry-rounds", type=int, default=2)
ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else H / p
RUN = P(a.run); RUN.mkdir(parents=True, exist_ok=True); OUT = RUN / "raw.jsonl"
keys = [r["key"] for r in csv.DictReader(open(P(a.queue)))]
byk = {f"{r['repo']}#B{r['B']}": r for r in json.load(open(a.rows))}; rows = [byk[k] for k in keys]
M.SYSTEM = PROMPT.read_text(); M._P.update({"temperature": 0.2, "max_tokens": 16000})
if a.reasoning_effort: M._P["reasoning"] = {"effort": a.reasoning_effort}
norm = lambda t: t.replace("\r\n", "\n").replace("\r", "\n")

def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["key"]] = j
    return d
is_done = lambda j: j is not None and (not j.get("error") or str(j["error"]).startswith("ValueError: prompt_too_long"))
price = M.prices()[a.model]
if a.dry: print(f"queue rows {len(rows)}; to do {sum(not is_done(answered().get(k)) for k in keys)}"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
cfg = dict(model=a.model, prompt_file=str(PROMPT), params=M._P, queue=str(P(a.queue)), n_rows=len(rows), started=time.strftime("%Y-%m-%d %H:%M:%S"))
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and (old["params"] != cfg["params"] or old["model"] != cfg["model"]): sys.exit("this run used another model or params; use a new --run folder")
json.dump(old or cfg, open(RUN / "config.json", "w"), indent=1); (RUN / "system_prompt.md").write_text(M.SYSTEM)

def one(r, prev, stop):
    if stop.is_set(): return None
    rec = {"key": f"{r['repo']}#B{r['B']}", "repo": r["repo"], "B": r["B"], "model": a.model}; t0 = time.time()
    try:
        text = norm(B08.build(r))
        if len(text) > MAXC: raise ValueError(f"prompt_too_long: {len(text)} chars (limit {MAXC})")
        rec.update(M.work(a.model, text, prev, price, KEY))
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:400]
    rec["latency_s"] = round(time.time() - t0, 1); return rec

spent = 0.0; stop = threading.Event(); lock = threading.Lock()
for rnd in range(1 + a.retry_rounds):
    done = answered(); todo = [r for r in rows if not is_done(done.get(f"{r['repo']}#B{r['B']}"))]
    if not todo or stop.is_set(): break
    if rnd: time.sleep(30 * rnd)
    print(f"round {rnd}: {len(todo)} rows", file=sys.stderr); n = 0
    with open(OUT, "a") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(one, r, done.get(f"{r['repo']}#B{r['B']}"), stop) for r in todo]):
            rec = fut.result()
            if rec is None: continue
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                if spent > a.max_usd and not stop.is_set(): stop.set(); print(f"\nstopping: ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
                if n % 20 == 0 or n == len(todo): print(f"\r  {n}/{len(todo)}  ${spent:.3f}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
fin = answered()
print(f"done: {sum(1 for j in fin.values() if j.get('label'))} labelled, {sum('prompt_too_long' in (j.get('error') or '') for j in fin.values())} too long, "
      f"still failing {sum(not is_done(fin.get(k)) for k in keys)}; spent this invocation ${spent:.2f}", file=sys.stderr)
