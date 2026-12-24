"""Group "llm": run the Step 1 screening prompt (chat completions) on golden-set cases with each model in models.json["llm"].
  key: OPENROUTER_API_KEY in the experiment's .env (or exported)
  python3 src/run_models.py --run runs/<run> [--prompt <file>] [--scope subset|full] [--only <ids>] [--limit N] [--workers 8] [--max-usd X] [--retry-rounds 2] [--dry]
Resumable and incremental: one answer per (model, case); going from subset to full sends only unanswered cases.
Retries: up to 8 HTTP attempts per request (rate limit, 5xx, timeout; 10-minute wall-clock deadline), then up to
--retry-rounds extra passes over failed cases; an answer cut off by the output limit is retried with max_tokens doubled (cap 64k).
Each model gets only the params it supports (e.g. GPT-6 Luna Pro takes no temperature); what was sent is logged per answer.
Logs raw/<model>.jsonl: label, yes score, parsed answer, prompt/completion/reasoning tokens, cost (USD), latency, error."""
import hashlib, json
import common as C, runner as R

GROUP = "llm"; SYSTEM = C.SYSTEM_PROMPT.read_text(); MAX_TOKENS_CAP = 64000
estimate_note = "1 token ~ 3.5 chars, 1,500 output tokens per case assumed; reasoning models can use far more"
_P = {}

PROMPT_FILE = str(C.SYSTEM_PROMPT)

def add_args(ap):
    ap.add_argument("--reasoning-effort", choices=["low", "medium", "high"], help="sent as reasoning: {effort: ...} to models that support it; recorded in the run's setting")
    ap.add_argument("--prompt", help="system prompt file (default: golden_step1/step1_system_prompt.md, the v1 prompt). "
                                     "v2: implementation_v2/spec/proposal/idea4/prompts/step1_screening/system_prompt_v2.md")

def configure(a):
    global SYSTEM, PROMPT_FILE
    if a.reasoning_effort: _P["reasoning"] = {"effort": a.reasoning_effort}
    if a.prompt:
        import pathlib; f = pathlib.Path(a.prompt).expanduser().resolve(); SYSTEM = f.read_text(); PROMPT_FILE = str(f)

def setting(gcfg):
    _P.update(gcfg.get("params", {}))
    return {"prompt_sha256": hashlib.sha256(SYSTEM.encode()).hexdigest()[:16], "prompt_file": PROMPT_FILE, "params": _P}

def prices():
    return {i: {"prompt_per_M": float(m["pricing"]["prompt"]) * 1e6, "completion_per_M": float(m["pricing"]["completion"]) * 1e6,
                "context_length": m.get("context_length"), "supported_parameters": m.get("supported_parameters") or []} for i, m in R.list_models().items()}

def price_str(p): return f"in ${p['prompt_per_M']:.3f}/M out ${p['completion_per_M']:.3f}/M"

def estimate(model, p, sizes):
    tin = sum(len(SYSTEM) + s for s in sizes) / 3.5; tout = 1500 * len(sizes)
    return tin / 1e6 * p["prompt_per_M"] + tout / 1e6 * p["completion_per_M"]

def snapshot(run): (run / "system_prompt.md").write_text(SYSTEM)

def work(model, text, prev, price, key):
    base = _P.get("max_tokens", 16000)
    mt = min(MAX_TOKENS_CAP, 2 * (prev.get("max_tokens") or base)) if prev and prev.get("finish_reason") == "length" else base
    sup = set(price["supported_parameters"])
    params = {k: v for k, v in {**_P, "max_tokens": mt}.items() if not sup or k in sup or (k == "max_tokens" and "max_completion_tokens" in sup)}
    r = R.post("chat/completions", {"model": model, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
                                    "usage": {"include": True}, **params}, key)
    if "error" in r: raise RuntimeError(str(r["error"])[:300])
    u = r.get("usage") or {}; ch = r["choices"][0]; content = ch["message"].get("content") or ""
    label, y, j = C.parse_verdict(content); pin, pout = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    cost = u.get("cost"); est = pin / 1e6 * price["prompt_per_M"] + pout / 1e6 * price["completion_per_M"]
    return dict(label=label, yes_score=y, parsed=j, text=None if j else content[:2000], max_tokens=mt, sent_params=sorted(params),
                generation_id=r.get("id"), provider=r.get("provider"), prompt_tokens=pin, completion_tokens=pout,
                reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"),
                cost_usd=cost if cost is not None else est, cost_source="openrouter" if cost is not None else "estimated_from_list_price",
                finish_reason=ch.get("finish_reason"), error=None if label else "unparsable_or_no_verdict")

if __name__ == "__main__":
    import sys; R.main(sys.modules[__name__], __doc__)
