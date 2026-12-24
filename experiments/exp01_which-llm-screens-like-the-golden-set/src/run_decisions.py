"""Group "decision": ask decision models (OpenRouter Decisions API, POST /api/v1/decisions) the Step 1 question, for each model in models.json["decision"].
  key: OPENROUTER_API_KEY in the experiment's .env (or exported)
  python3 src/run_decisions.py --run runs/<run> [--prompt <file>] [--scope subset|full] [--only <ids>] [--limit N] [--workers 8] [--max-usd X] [--retry-rounds 2] [--dry]
Decision models do not generate text: they read `state` and return a typed answer with a probability.
  state     = the same case input as the chat models get (PR B, candidate A's, diffs)
  question  = one `noul` (true/false) question "is_generalization"; its instructions are the Step 1 prompt without the
              parts about scores and the JSON output format (see build_instructions(); saved as decision_question.json in the run)
  answer    = answers.is_generalization.noul = probability of "true"; label yes if > 0.5; yes_score = 100 * probability
Same engine as run_models.py: resumable, incremental subset->full, 8 HTTP attempts + retry rounds, budget cap, tokens and cost
per answer (decision models bill input tokens). A refusal or a missing answer is an error (counted as unanswered), not a "no"."""
import hashlib, json
import common as C, runner as R

GROUP = "decision"; QID = "is_generalization"
estimate_note = "1 token ~ 3.5 chars; decision models bill input tokens only"
DROP_SECTIONS = ("# Scores", "# Output")
DROP_LINES = ("There is no third value.", "- Every score of 60 or more")

PROMPT_FILE = str(C.SYSTEM_PROMPT)

def build_instructions():
    """The Step 1 prompt minus the sections/lines that only concern text scores and the JSON reply format."""
    src = open(PROMPT_FILE).read(); out, skip = [], False
    for ln in src.splitlines():
        if ln.startswith("# "): skip = ln.strip() in DROP_SECTIONS
        if skip or any(ln.startswith(d) for d in DROP_LINES): continue
        out.append(ln)
    text = "\n".join(out).strip()
    missing = [d for d in DROP_SECTIONS + DROP_LINES if d not in src]
    if missing: raise SystemExit(f"step1 prompt changed; update build_instructions(): {missing} not found")
    return text + ("\n\n# Your answer\n\nThe content to judge is given as the state, in the input format above. "
                   "Answer true when B is a patch generalization of at least one candidate A (the verdict is `yes`), and false otherwise (`no`).")

def make_question():
    return {QID: {"type": "noul", "instructions": build_instructions(),
                  "criteria": {"true": "B is a patch generalization of at least one candidate A: verdict yes",
                               "false": "B is not a generalization of any candidate A: verdict no"}}}
QUESTION = make_question()

def add_args(ap):
    ap.add_argument("--prompt", help="Step 1 prompt file the question is built from (default: golden_step1/step1_system_prompt.md, v1). "
                                     "v2: implementation_v2/spec/proposal/idea4/prompts/step1_screening/system_prompt_v2.md")

def configure(a):
    global PROMPT_FILE, QUESTION
    if a.prompt:
        import pathlib; PROMPT_FILE = str(pathlib.Path(a.prompt).expanduser().resolve()); QUESTION = make_question()

def setting(gcfg): return {"question_sha256": hashlib.sha256(json.dumps(QUESTION, sort_keys=True).encode()).hexdigest()[:16], "prompt_file": PROMPT_FILE}

def prices():
    return {i: {"prompt_per_M": float(m["pricing"].get("prompt") or 0) * 1e6, "completion_per_M": float(m["pricing"].get("completion") or 0) * 1e6,
                "request": float(m["pricing"].get("request") or 0), "context_length": m.get("context_length")}
            for i, m in R.list_models("?output_modalities=decisions").items()}

def price_str(p): return f"in ${p['prompt_per_M']:.3f}/M" + (f" + ${p['request']}/request" if p["request"] else "")

def estimate(model, p, sizes):
    ins = len(QUESTION[QID]["instructions"])
    return sum(ins + s for s in sizes) / 3.5 / 1e6 * p["prompt_per_M"] + p["request"] * len(sizes)

def snapshot(run): json.dump(QUESTION, open(run / "decision_question.json", "w"), indent=1, ensure_ascii=False)

def work(model, text, prev, price, key):
    r = R.post("decisions", {"model": model, "state": text, "questions": QUESTION}, key)
    if "error" in r: raise RuntimeError(str(r["error"])[:300])
    u = r.get("usage") or {}; ans = (r.get("answers") or {}).get(QID) or {}
    pin, pout = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = u.get("cost")
    est = pin / 1e6 * price["prompt_per_M"] + pout / 1e6 * price["completion_per_M"] + price["request"]
    p = ans.get("noul") if ans.get("type") == "noul" else None
    ok = isinstance(p, (int, float))
    return dict(label=("yes" if p > 0.5 else "no") if ok else None, yes_score=round(100 * p, 2) if ok else None,
                probability=p, confidence=ans.get("confidence"), answer=ans, generation_id=r.get("id"), provider=r.get("provider"),
                served_model=r.get("model"), prompt_tokens=pin, completion_tokens=pout,
                cached_tokens=(u.get("input_tokens_details") or {}).get("cached_tokens"),
                cost_usd=cost if cost is not None else est, cost_source="openrouter" if cost is not None else "estimated_from_list_price",
                error=None if ok else f"no_noul_answer: {json.dumps(ans)[:200]}")

if __name__ == "__main__":
    import sys; R.main(sys.modules[__name__], __doc__)
