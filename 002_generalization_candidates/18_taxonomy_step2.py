"""Step 2b-2d (TnT-LLM Phase 1, taxonomy generation): build the trigger_location and trigger_basis category tables from the Step 2a summaries.
  python3 18_taxonomy_step2.py --summaries runs/2026-12-22_step2a_deepseek-v4.1-flash_all --run runs/<run> [--model anthropic/claude-opus-5.5]
         [--batch-size 50] [--seed 2026] [--max-usd 10] [--dry]
- Events: every summarised event, in a fixed random order (seed), split into minibatches of --batch-size.
- Call 1, generate (2b_generate.md) on batch 1. Then update (2c_update.md) on batches 1..N: batch 1 is fed again so that every category gets
  a count from the same mechanism (earlier batches: 0 events). Code adds each row's batch_count to the counts of its from_ids. Last call:
  review (2d_review.md) of the final tables with counts.
- Parameters (labelling-and-taxonomy-plan.md, "Step 2 models and parameters"): explanation 30 words, suggestion 40, max 12 categories per
  field, names 5 words, descriptions 30 words.
- Sequential and resumable: each call's prompt, answer, parsed tables, tokens and OpenRouter cost are saved in <run>/steps/NN_<kind>.json;
  a rerun continues after the last saved step. Final tables: <run>/taxonomy_location.md, <run>/taxonomy_basis.md."""
import argparse, json, os, pathlib, random, re, sys, time
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "experiments" / "exp01_which-llm-screens-like-the-golden-set" / "src"))
import common as C, runner as R
PD = H.parent / "spec" / "proposal" / "idea4" / "prompts" / "step2_taxonomy"
PARAMS = {"explanation_length": "30", "suggestion_length": "40", "max_num_clusters": "12", "cluster_name_length": "5", "cluster_description_length": "30"}
ap = argparse.ArgumentParser(); ap.add_argument("--summaries", required=True); ap.add_argument("--run", required=True)
ap.add_argument("--model", default="anthropic/claude-opus-5.5"); ap.add_argument("--batch-size", type=int, default=50); ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--max-usd", type=float, default=10); ap.add_argument("--max-tokens", type=int, default=16000); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else H / p
RUN = P(a.run); (RUN / "steps").mkdir(parents=True, exist_ok=True)

def fill(t, **kw):
    t = t.replace("{{requirements}}", (PD / "requirements.md").read_text().strip()).replace("{{use_case}}", (PD / "use_case.md").read_text().strip())
    for k, v in {**PARAMS, **kw}.items(): t = t.replace("{{" + k + "}}", str(v))
    left = set(re.findall(r"{{(\w+)}}", t)) & {"requirements", "use_case", "batch_size", "batch_index", "samples_seen", "data_table", "location_table", "basis_table", *PARAMS}
    assert not left, left; return t   # summaries may contain "{{" from code, so only known placeholder names count
last = {}
for l in open(P(a.summaries) / "raw.jsonl"): j = json.loads(l); last[j["key"]] = j
ev = sorted(k for k, j in last.items() if not j.get("error")); random.Random(a.seed).shuffle(ev)
batches = [ev[i:i + a.batch_size] for i in range(0, len(ev), a.batch_size)]
cell = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
def data_table(b): return "|id|trigger_location|trigger_basis|\n|-|-|-|\n" + "\n".join(f"|{i}|{cell(last[k]['trigger_location'])}|{cell(last[k]['trigger_basis'])}|" for i, k in enumerate(b, 1))
def parse_table(s):
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))] for l in (s or "").strip().split("\n") if l.strip().startswith("|")]
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r if c)]
    head = [h.lower() for h in rows[0]]; return [dict(zip(head, r)) for r in rows[1:]]
def md(tab, cols): return "|" + "|".join(cols) + "|\n|" + "|".join("-" for _ in cols) + "|\n" + "\n".join("|" + "|".join(str(r.get(c, "")) for c in cols) + "|" for r in tab)
tag = lambda t, s: (re.search(rf"<{t}>(.*?)</{t}>", s or "", re.S) or [None, None])[1]

plan = [("generate", 1)] + [("update", i) for i in range(1, len(batches) + 1)] + [("review", None)]
if a.dry:
    print(f"events {len(ev)}, batches {len(batches)} (sizes {sorted({len(b) for b in batches})}), calls {len(plan)}"); sys.exit()
C.load_env(); KEY = os.environ.get("OPENROUTER_API_KEY") or sys.exit("put OPENROUTER_API_KEY in the exp01 .env")
json.dump(dict(model=a.model, summaries=str(P(a.summaries)), batch_size=a.batch_size, seed=a.seed, params=PARAMS, n_events=len(ev), order=ev), open(RUN / "config.json", "w"), indent=1)
loc = bas = None; spent = 0.0
for n, (kind, bi) in enumerate(plan, 1):
    f = RUN / "steps" / f"{n:02d}_{kind}{'' if bi is None else f'_batch{bi:02d}'}.json"
    if f.exists():
        s = json.load(open(f)); loc, bas = s["location_table"], s["basis_table"]; spent += s.get("cost_usd") or 0; continue
    if kind == "generate": prompt = fill((PD / "2b_generate.md").read_text(), batch_size=len(batches[0]), data_table=data_table(batches[0]))
    elif kind == "update":
        seen = sum(len(b) for b in batches[:bi - 1])
        prompt = fill((PD / "2c_update.md").read_text(), batch_index=bi, batch_size=len(batches[bi - 1]), samples_seen=seen, data_table=data_table(batches[bi - 1]),
                      location_table=md(loc, ["id", "name", "description", "count"]), basis_table=md(bas, ["id", "name", "description", "count"]))
    else: prompt = fill((PD / "2d_review.md").read_text(), location_table=md(loc, ["id", "name", "description", "count"]), basis_table=md(bas, ["id", "name", "description", "count"]))
    for attempt in range(3):
        resp = R.post("chat/completions", {"model": a.model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "max_tokens": a.max_tokens, "usage": {"include": True}}, KEY)
        if "error" in resp: raise SystemExit(f"step {n}: {resp['error']}")
        u = resp.get("usage") or {}; spent += u.get("cost") or 0; txt = resp["choices"][0]["message"].get("content") or ""
        try:
            nl, nb = parse_table(tag("location_table", txt)), parse_table(tag("basis_table", txt)); break
        except Exception as e:
            print(f"step {n}: could not parse tables ({e}), retrying", file=sys.stderr); nl = None
    if nl is None: raise SystemExit(f"step {n}: no parsable tables after 3 attempts")
    def counted(new, old):
        oc = {str(r["id"]): int(r.get("count") or 0) for r in (old or [])}
        for r in new:
            ids = [x.strip() for x in str(r.get("from_ids", "")).split(",") if x.strip()]
            r["count"] = sum(oc.get(x, 0) for x in ids) + int(re.sub(r"\D", "", str(r.get("batch_count", "0"))) or 0)
        return new
    if kind == "generate":
        for r in nl + nb: r["count"] = 0
    elif kind == "update":
        if bi == 1:   # batch 1 again: counts come only from this batch
            for t in (loc, bas):
                for r in t: r["count"] = 0
        nl, nb = counted(nl, loc), counted(nb, bas)
    else:
        for r in nl + nb: r["count"] = int(re.sub(r"\D", "", str(r.get("count", "0"))) or 0)
    loc, bas = nl, nb
    json.dump(dict(step=n, kind=kind, batch=bi, events=batches[bi - 1] if bi else None, prompt=prompt, answer=txt, rating=tag("rating", txt), explanation=tag("explanation", txt),
                   edits=tag("edits", txt), uncovered=tag("uncovered", txt), location_table=loc, basis_table=bas, prompt_tokens=u.get("prompt_tokens"),
                   completion_tokens=u.get("completion_tokens"), cost_usd=u.get("cost"), served_model=resp.get("model")), open(f, "w"), indent=1, ensure_ascii=False)
    print(f"step {n}/{len(plan)} {kind} {bi or ''}: location {len(loc)} categories, basis {len(bas)}; rating {tag('rating', txt) or '-'}; ${spent:.3f}", file=sys.stderr)
    if spent > a.max_usd: raise SystemExit(f"stopping: ${spent:.2f} > --max-usd {a.max_usd}")
for fld, t in (("location", loc), ("basis", bas)): (RUN / f"taxonomy_{fld}.md").write_text(md(t, ["id", "name", "description", "count"]) + "\n")
print(f"done; total ${spent:.3f} (OpenRouter usage.cost)", file=sys.stderr)
