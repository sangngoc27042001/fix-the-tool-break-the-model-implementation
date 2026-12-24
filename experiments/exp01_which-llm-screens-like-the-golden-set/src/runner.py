"""Shared engine for both model groups (run_models.py = chat LLMs, run_decisions.py = Decisions API).
It handles: scope (subset/full), resume (one answer per model and case), the comparability guard, retries
(HTTP-level attempts with backoff + extra passes over failed cases), the --max-usd budget, --dry estimates,
and the per-case log raw/<model>.jsonl with label, yes score, tokens and cost.
A backend supplies: GROUP, setting (dict the guard compares), prices(), estimate(), work()."""
import argparse, hashlib, http.client, json, os, pathlib, socket, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import common as C

API = "https://openrouter.ai/api/v1"
DEADLINE = 600      # seconds per request, wall clock (OpenRouter keep-alive bytes would otherwise reset a socket timeout forever)
ATTEMPTS = 8        # HTTP-level attempts per request: rate limits, 5xx, timeouts; backoff 5..120 s or Retry-After

def post(path, body, key):
    """POST JSON to OpenRouter with retries and a wall-clock deadline; returns the parsed response."""
    req = urllib.request.Request(f"{API}/{path}", json.dumps(body).encode(), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(ATTEMPTS):
        last = attempt == ATTEMPTS - 1; wait = min(120, 5 * 2 ** attempt)
        try:
            t0 = time.time(); buf = b""
            with urllib.request.urlopen(req, timeout=120) as resp:
                while True:
                    chunk = resp.read(8192)
                    if not chunk: break
                    buf += chunk
                    if time.time() - t0 > DEADLINE: raise TimeoutError(f"no complete answer within {DEADLINE}s")
            return json.loads(buf)
        except urllib.error.HTTPError as e:
            msg = e.read()[:400].decode(errors="replace")
            if e.code in (408, 429, 500, 502, 503, 504) and not last:
                ra = e.headers.get("Retry-After") if e.headers else None
                time.sleep(float(ra) if ra and ra.replace(".", "", 1).isdigit() else wait); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError, http.client.HTTPException, json.JSONDecodeError, OSError):
            if not last: time.sleep(wait); continue
            raise

def list_models(query=""):
    return {m["id"]: m for m in json.load(urllib.request.urlopen(f"{API}/models{query}", timeout=60))["data"]}

def main(backend, doc):
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True); ap.add_argument("--models", default=str(C.EXP / "src" / "models.json"))
    ap.add_argument("--only", help="comma-separated model ids (must be in the group)"); ap.add_argument("--limit", type=int, help="first N cases only (smoke test)")
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--max-usd", type=float, help="stop a model when its spend in this invocation passes this")
    ap.add_argument("--dry", action="store_true", help="estimate tokens and cost of the cases still to do, send nothing")
    ap.add_argument("--scope", choices=["subset", "full"], help="default: subset if the run has subset.json, else full")
    ap.add_argument("--retry-rounds", type=int, default=2, help="extra passes over failed cases after the main pass (default 2)")
    if hasattr(backend, "add_args"): backend.add_args(ap)
    a = ap.parse_args()
    if hasattr(backend, "configure"): backend.configure(a)
    RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run; (RUN / "raw").mkdir(parents=True, exist_ok=True)
    gcfg = json.load(open(a.models))[backend.GROUP]; models = gcfg["models"]
    if a.only:
        models = a.only.split(","); extra = [m for m in models if m not in gcfg["models"]]
        if extra: sys.exit(f"not in the '{backend.GROUP}' group of {a.models}: {extra}")
    MAXC = gcfg.get("max_chars", 300000)
    cases = C.cases(); scope = a.scope or ("subset" if (RUN / "subset.json").exists() else "full")
    if scope == "subset":
        if not (RUN / "subset.json").exists(): sys.exit("--scope subset needs subset.json in the run (src/make_subset.py)")
        keep = {x["case"] for x in json.load(open(RUN / "subset.json"))["cases"]}; cases = [c for c in cases if c[0] in keep]
    if a.limit: cases = cases[: a.limit]
    setting = {"group": backend.GROUP, **backend.setting(gcfg), "max_chars": MAXC}
    cfg_path = RUN / "config.json"; old = json.load(open(cfg_path)) if cfg_path.exists() else {}
    old_setting = old.get("setting") or {k: old[k] for k in ("prompt_sha256", "params", "max_chars") if k in old}  # older config layout
    diff = [k for k, v in setting.items() if k in old_setting and old_setting[k] != v]
    if old.get("setting", {}).get("group", backend.GROUP) != backend.GROUP: diff.append("group")
    if diff: sys.exit(f"this run was made with a different {', '.join(diff)} (see {cfg_path}); continuing would mix incomparable answers. Use a new --run folder.")

    def answered(model):
        out, f = {}, RUN / "raw" / f"{C.slug(model)}.jsonl"
        if f.exists():
            for l in open(f): j = json.loads(l); out[j["case"]] = j
        return out
    is_done = lambda rec: rec is not None and (not rec.get("error") or str(rec["error"]).startswith("ValueError: prompt_too_long"))

    PR = backend.prices(); bad = [m for m in models if m not in PR]
    if bad: sys.exit(f"unknown OpenRouter model ids for the {backend.GROUP} group: {bad}")
    if a.dry:
        size = {n: len(p.read_text()) for n, p in cases}; tot = 0
        print(f"group {backend.GROUP}, scope {scope}: {len(cases)} cases ({sum(v > MAXC for v in size.values())} over {MAXC} chars, never sent)")
        for m in models:
            dn = answered(m); todo = [n for n in size if not is_done(dn.get(n)) and size[n] <= MAXC]
            c = backend.estimate(m, PR[m], [size[n] for n in todo]); tot += c; nd = sum(is_done(dn.get(n)) for n in size)
            print(f"  {m:40s} answered {nd:3d}  too long {len(size) - nd - len(todo):d}  to do {len(todo):3d}  {backend.price_str(PR[m])}  ->  ~${c:.2f}")
        print(f"  total still to spend ~${tot:.2f} ({backend.estimate_note})"); return

    C.load_env(); key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in .env (experiment folder) or export it")
    backend.snapshot(RUN)
    json.dump({**{k: v for k, v in old.items() if k not in ("prompt_sha256", "params", "max_chars")}, "setting": setting,
               "models": sorted(set(old.get("models", [])) | set(models)), "scopes_run": sorted(set(old.get("scopes_run", [])) | {scope}),
               "prices": {**old.get("prices", old.get("prices_usd_per_M", {})), **{m: PR[m] for m in models}},
               "started": old.get("started") or time.strftime("%Y-%m-%d %H:%M:%S"), "golden_dir": str(C.GOLDEN)}, open(cfg_path, "w"), indent=1)

    for model in models:
        out = RUN / "raw" / f"{C.slug(model)}.jsonl"; spent = 0.0; stop = threading.Event(); lock = threading.Lock()
        for rnd in range(1 + max(0, a.retry_rounds)):
            done = answered(model); todo = [(nm, p) for nm, p in cases if not is_done(done.get(nm))]
            if not todo or stop.is_set(): break
            if rnd == 0: print(f"\n== {model} [{backend.GROUP}, {scope}]: {len(todo)} to do, {len(cases) - len(todo)} already answered", file=sys.stderr)
            else: time.sleep(30 * rnd); print(f"\n  retry round {rnd}: {len(todo)} failed cases", file=sys.stderr)
            n = 0
            def one(nm, p):
                if stop.is_set(): return None
                rec = {"case": nm, "model": model, "group": backend.GROUP}; t0 = time.time()
                try:
                    text = p.read_text()
                    if len(text) > MAXC: raise ValueError(f"prompt_too_long: {len(text)} chars (limit {MAXC}, same as the screening pipeline)")
                    rec.update(backend.work(model, text, done.get(nm), PR[model], key))
                except Exception as e:
                    rec["error"] = f"{type(e).__name__}: {e}"[:400]
                rec["latency_s"] = round(time.time() - t0, 1); return rec
            with open(out, "a") as f, ThreadPoolExecutor(a.workers) as ex:
                for fut in as_completed([ex.submit(one, nm, p) for nm, p in todo]):
                    rec = fut.result()
                    if rec is None: continue
                    with lock:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush(); n += 1; spent += rec.get("cost_usd") or 0
                        print(f"\r  {n}/{len(todo)}  ${spent:.4f}  last: {rec['case'][:40]} -> {rec.get('label') or (rec.get('error') or '')[:40]}      ", end="", file=sys.stderr, flush=True)
                        if a.max_usd is not None and spent > a.max_usd and not stop.is_set():
                            stop.set(); print(f"\n  stopping {model}: spend ${spent:.2f} > --max-usd {a.max_usd}", file=sys.stderr)
            print(file=sys.stderr)
        left = [nm for nm, _ in cases if not is_done(answered(model).get(nm))]
        print(f"  {model}: done; spent ${spent:.4f} in this invocation; still failing: {len(left)} {left[:5]}", file=sys.stderr)
