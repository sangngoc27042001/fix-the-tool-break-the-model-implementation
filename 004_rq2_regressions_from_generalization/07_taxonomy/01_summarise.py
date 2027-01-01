"""RQ2 2b, stage 2a (TnT-LLM summarisation): one `what` and one `why` summary per regression (212).
  python3 07_taxonomy/01_summarise.py --run 07_taxonomy/runs/<run> [--limit 20] [--model deepseek/deepseek-v4.1-flash-1214] [--max-usd 2] [--dry]
- Regressions: 05_reproduce/review228_final_pairs.csv, final_regression = 1, grouped by (key, group); an ungrouped revealing test is its own
  regression. Stable ids r001.. in (key, group) order; written to 07_taxonomy/regressions.csv.
- Input per regression: the Step 2 input of B (002 runs/2026-12-22_step2_inputs: B and A texts, B's diff; no RQ1 labels), then the regression
  (what_users_lose; per revealing test: name, input, G- result, G+ result). Written to 07_taxonomy/inputs/<id>.txt.
- Prompt: 07_taxonomy/prompts/2a_summarise.md, {{use_case}} = use_case.md, summary_length 60, explanation_length 30; one user message.
- Same call settings as RQ1's 002/17_summarise_step2.py (exp01 runner.post, temperature 0.2, max_tokens 4000, retry once with twice the
  tokens if a tag is missing, 2 extra passes over failures). Resumable. Writes <run>/config.json, prompt_template.md, raw.jsonl."""
import argparse, collections, csv, hashlib, json, os, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = pathlib.Path(__file__).resolve().parent; RQ2 = HERE.parent; ROOT = RQ2.parent
sys.path.insert(0, str(ROOT / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src")); import common as C, runner as R
PD = HERE / "prompts"; B_IN = ROOT / "002_generalization_candidates" / "runs" / "2026-12-22_step2_inputs" / "inputs"
PARAMS = {"summary_length": "60", "explanation_length": "30"}
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--model", default="deepseek/deepseek-v4.1-flash-1214"); ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--max-usd", type=float, default=2); ap.add_argument("--max-tokens", type=int, default=4000); ap.add_argument("--retry-rounds", type=int, default=2)
ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else pathlib.Path.cwd() / a.run; RUN.mkdir(parents=True, exist_ok=True); OUT = RUN / "raw.jsonl"

# ---- regressions and inputs ----
rows = [r for r in csv.DictReader(open(RQ2 / "05_reproduce" / "review228_final_pairs.csv")) if r["final_regression"] == "1"]
grp = collections.OrderedDict(); extra = collections.Counter()
for r in sorted(rows, key=lambda r: (r["key"], r["group"] or "~", r["test"])):
    g = r["group"]
    if not g: extra[r["key"]] += 1; g = f"X{extra[r['key']]}"
    grp.setdefault((r["key"], g), []).append(r)
REG = [{"id": f"r{i:03d}", "key": k, "group": g, "agent": v[0]["agent"], "tests": len(v), "rows": v} for i, ((k, g), v) in enumerate(grp.items(), 1)]
with open(HERE / "regressions.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "key", "agent", "group", "revealing_tests"]); [w.writerow([x["id"], x["key"], x["agent"], x["group"], x["tests"]]) for x in REG]
(HERE / "inputs").mkdir(exist_ok=True)
for x in REG:
    repo, b = x["key"].split("#B"); btxt = (B_IN / f"{repo.replace('/', '__')}__B{b}.txt").read_text()
    L = ["# Part 1. B (the generalization PR) and A (the earlier fix it generalizes)\n", btxt.strip(), "\n# Part 2. The regression\n",
         f"What users lose: {x['rows'][0]['what_users_lose'] or '(not stated)'}\n", "Revealing tests (each passes on G-, before B, and fails on G+, after B):\n"]
    for r in x["rows"]: L.append(f"- Test: {r['test']}\n  - Input: {r['input']}\n  - G- (before B): {r['Gminus']}\n  - G+ (after B): {r['Gplus']}")
    (HERE / "inputs" / f"{x['id']}.txt").write_text("\n".join(L) + "\n")
ids = [x["id"] for x in REG][: a.limit or None]

TEMPLATE = (PD / "2a_summarise.md").read_text().replace("{{use_case}}", (PD / "use_case.md").read_text().strip())
for k, v in PARAMS.items(): TEMPLATE = TEMPLATE.replace("{{" + k + "}}", v)
def answered():
    d = {}
    if OUT.exists():
        for l in open(OUT): j = json.loads(l); d[j["id"]] = j
    return d
done_ok = lambda j: j is not None and not j.get("error")
if a.dry:
    ch = sum(len((HERE / "inputs" / f"{i}.txt").read_text()) for i in ids)
    print(f"regressions {len(REG)}, this run {len(ids)}, input chars {ch:,} (~{(ch + len(TEMPLATE) * len(ids)) // 4:,} tokens)"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
cfg = dict(model=a.model, template_sha256=hashlib.sha256(TEMPLATE.encode()).hexdigest()[:16], params=PARAMS, temperature=0.2, max_tokens=a.max_tokens,
           started=time.strftime("%Y-%m-%d %H:%M:%S"))
old = json.load(open(RUN / "config.json")) if (RUN / "config.json").exists() else None
if old and (old["model"] != cfg["model"] or old["template_sha256"] != cfg["template_sha256"]): sys.exit("this run used another model or prompt; use a new --run folder")
json.dump(old or cfg, open(RUN / "config.json", "w"), indent=1); (RUN / "prompt_template.md").write_text(TEMPLATE)
tag = lambda t, s: (re.search(rf"<{t}>(.*?)</{t}>", s or "", re.S) or [None, None])[1]

def one(i, stop):
    if stop.is_set(): return None
    rec = {"id": i, "model": a.model}; t0 = time.time(); cost = 0.0; pt = ct = 0; mt = a.max_tokens
    try:
        msg = TEMPLATE.replace("{{input_text}}", (HERE / "inputs" / f"{i}.txt").read_text())
        for attempt in range(2):
            resp = R.post("chat/completions", {"model": a.model, "messages": [{"role": "user", "content": msg}], "temperature": 0.2, "max_tokens": mt, "usage": {"include": True}}, KEY)
            if "error" in resp: raise RuntimeError(str(resp["error"])[:300])
            u = resp.get("usage") or {}; cost += u.get("cost") or 0; pt += u.get("prompt_tokens", 0); ct += u.get("completion_tokens", 0)
            ch = resp["choices"][0]; txt = ch["message"].get("content") or ""
            wh, wy = tag("what", txt), tag("why", txt)
            if wh and wy: break
            mt *= 2
        rec.update(what=(wh or "").strip(), why=(wy or "").strip(), one_behaviour=(tag("one_behaviour", txt) or "").strip(), explanation=(tag("explanation", txt) or "").strip(),
                   finish_reason=ch.get("finish_reason"), served_model=resp.get("model"), provider=resp.get("provider"), prompt_tokens=pt, completion_tokens=ct, cost_usd=cost,
                   error=None if (wh and wy) else f"missing tags: {txt[:200]}")
    except Exception as e:
        rec.update(cost_usd=cost, error=f"{type(e).__name__}: {e}"[:400])
    rec["latency_s"] = round(time.time() - t0, 1); return rec

spent = 0.0; stop = threading.Event(); lock = threading.Lock()
for rnd in range(1 + a.retry_rounds):
    done = answered(); todo = [i for i in ids if not done_ok(done.get(i))]
    if not todo or stop.is_set(): break
    if rnd: time.sleep(30 * rnd)
    print(f"round {rnd}: {len(todo)} regressions", file=sys.stderr); n = 0
    with open(OUT, "a") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(one, i, stop) for i in todo]):
            rec = fut.result()
            if rec is None: continue
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                if spent > a.max_usd and not stop.is_set(): stop.set(); print(f"\nstopping: ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
                if n % 10 == 0 or n == len(todo): print(f"  {n}/{len(todo)}  ${spent:.4f}", file=sys.stderr, flush=True)
fin = answered()
print(f"done: {sum(done_ok(fin.get(i)) for i in ids)} of {len(ids)} summarised; spent ${spent:.4f} (OpenRouter usage.cost)", file=sys.stderr)
