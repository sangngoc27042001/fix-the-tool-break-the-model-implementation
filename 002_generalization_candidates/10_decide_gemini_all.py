"""Step 1 screening of all B rows with Gemini Decision 2 (OpenRouter Decisions API), one call per row (the model is deterministic).
  python3 10_decide_gemini_all.py --run runs/<run> [--rows runs/run3_full-context_2026-12-18/input/b_rows.json] [--workers 8] [--max-usd 25] [--limit N] [--dry]
- Input per row: the same text as the golden-set inputs (build() of 08_build_golden_inputs.py, line endings normalised to \\n);
  rows over 300,000 characters are not sent (recorded as prompt_too_long; they go to a human).
- Question: one true/false (noul) question built from the prompt in use
  (spec/proposal/idea4/prompts/step1_screening/system_prompt_in_use.md), exactly as in exp01's run_decisions.py.
- Retries: 8 HTTP attempts per request with backoff and a 10-minute deadline (exp01 runner.post), then 2 extra passes over failed rows.
- Resumable: rows already answered in raw.jsonl are skipped.
Writes <run>/config.json, <run>/decision_question.json, <run>/raw.jsonl (one line per attempt: key, repo, B, label, yes_score,
probability, confidence, tokens, cost_usd, served_model, latency_s, error) and <run>/progress.json."""
import argparse, importlib.util, json, os, pathlib, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
H = pathlib.Path(__file__).resolve().parent
EXP_SRC = H.parent / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"
PROMPT = H.parent / "spec" / "proposal" / "idea4" / "prompts" / "step1_screening" / "system_prompt_in_use.md"
sys.path.insert(0, str(EXP_SRC)); sys.path.insert(0, str(H))
import common as C, runner as R, run_decisions as D
spec = importlib.util.spec_from_file_location("b08", H / "08_build_golden_inputs.py"); B08 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B08)

MODEL = "google/gemini-decision-2"; MAXC = 300000
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--rows", default=str(H / "runs/run3_full-context_2026-12-18/input/b_rows.json"))
ap.add_argument("--workers", type=int, default=8); ap.add_argument("--max-usd", type=float, default=25); ap.add_argument("--limit", type=int)
ap.add_argument("--retry-rounds", type=int, default=2); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else H / a.run; RUN.mkdir(parents=True, exist_ok=True)
D.PROMPT_FILE = str(PROMPT); QUESTION = D.make_question()
rows = json.load(open(a.rows)); rows = rows[: a.limit] if a.limit else rows
key = lambda r: f"{r['repo']}#B{r['B']}"
norm = lambda t: t.replace("\r\n", "\n").replace("\r", "\n")
OUT = RUN / "raw.jsonl"

def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["key"]] = j
    return d
is_done = lambda j: j is not None and (not j.get("error") or str(j["error"]).startswith("ValueError: prompt_too_long"))

price = R.list_models("?output_modalities=decisions")[MODEL]["pricing"]; per_tok = float(price.get("prompt") or 0)
if a.dry:
    todo = [r for r in rows if not is_done(answered().get(key(r)))]
    print(f"rows {len(rows)}, to do {len(todo)}; estimate at $0.00128/row (golden-set average): ${0.00128 * len(todo):.2f}"); sys.exit()

C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env or export it")
cfg = dict(model=MODEL, prompt_file=str(PROMPT), question_sha256=D.setting({})["question_sha256"], max_chars=MAXC, rows_file=str(a.rows), n_rows=len(rows),
           price_per_input_token=per_tok, started=time.strftime("%Y-%m-%d %H:%M:%S"))
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and old["question_sha256"] != cfg["question_sha256"]: sys.exit("this run used a different question; use a new --run folder")
json.dump(old or cfg, open(RUN / "config.json", "w"), indent=1); json.dump(QUESTION, open(RUN / "decision_question.json", "w"), indent=1, ensure_ascii=False)

def one(r, stop):
    if stop.is_set(): return None
    rec = {"key": key(r), "repo": r["repo"], "B": r["B"], "in_population": r["B_in_population"]}; t0 = time.time()
    try:
        text = norm(B08.build(r))
        if len(text) > MAXC: raise ValueError(f"prompt_too_long: {len(text)} chars (limit {MAXC})")
        resp = R.post("decisions", {"model": MODEL, "state": text, "questions": QUESTION}, KEY)
        if "error" in resp: raise RuntimeError(str(resp["error"])[:300])
        u = resp.get("usage") or {}; ans = (resp.get("answers") or {}).get(D.QID) or {}; p = ans.get("noul") if ans.get("type") == "noul" else None
        ok = isinstance(p, (int, float)); cost = u.get("cost")
        rec.update(label=("yes" if p > 0.5 else "no") if ok else None, yes_score=round(100 * p, 2) if ok else None, probability=p,
                   confidence=ans.get("confidence"), prompt_tokens=u.get("input_tokens", 0), completion_tokens=u.get("output_tokens", 0),
                   cost_usd=cost if cost is not None else u.get("input_tokens", 0) * per_tok, cost_source="openrouter" if cost is not None else "estimated",
                   served_model=resp.get("model"), provider=resp.get("provider"), generation_id=resp.get("id"), chars=len(text),
                   error=None if ok else f"no_noul_answer: {json.dumps(ans)[:200]}")
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:400]
    rec["latency_s"] = round(time.time() - t0, 1); return rec

spent = 0.0; stop = threading.Event(); lock = threading.Lock(); t_start = time.time()
for rnd in range(1 + a.retry_rounds):
    done = answered(); todo = [r for r in rows if not is_done(done.get(key(r)))]
    if not todo or stop.is_set(): break
    if rnd: time.sleep(30 * rnd)
    print(f"round {rnd}: {len(todo)} rows to do", file=sys.stderr); n = 0
    with open(OUT, "a") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(one, r, stop) for r in todo]):
            rec = fut.result()
            if rec is None: continue
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                if spent > a.max_usd and not stop.is_set(): stop.set(); print(f"\nstopping: spend ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
                if n % 25 == 0 or n == len(todo):
                    el = time.time() - t_start
                    json.dump(dict(round=rnd, done_this_round=n, todo_this_round=len(todo), spent_usd=round(spent, 4), elapsed_min=round(el / 60, 1),
                                   eta_min=round((len(todo) - n) / (n / el) / 60, 1) if n else None, updated=time.strftime("%H:%M:%S")), open(RUN / "progress.json", "w"), indent=1)
                    print(f"\r  {n}/{len(todo)}  ${spent:.3f}  last {rec['key'][:40]} -> {rec.get('label') or (rec.get('error') or '')[:30]}   ", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
final = answered(); left = [k for k in (key(r) for r in rows) if not is_done(final.get(k))]
print(f"done: {sum(1 for j in final.values() if j.get('label'))} labelled, {sum(1 for j in final.values() if 'prompt_too_long' in (j.get('error') or ''))} too long, still failing {len(left)}; spent this invocation ${spent:.2f}", file=sys.stderr)
