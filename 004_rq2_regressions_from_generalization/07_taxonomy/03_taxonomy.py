"""RQ2 2b, taxonomy generation (TnT-LLM Phase 1) in two variants, with provisional coding from the assignments.
  python3 07_taxonomy/03_taxonomy.py --variant v1|v2      # parse the answers present, then write the next prompt (or the final result)
Variant v1 (batches): 00 2b_generate on batch 1; 01..05 2c_update on batches 1..5 (batch 1 again, as in RQ1); 06 2d_review.
Variant v2 (one prompt): 00 2s_single on all 212; 01 2d_review.
Batches: the 212 regression ids in a fixed random order (seed 2026), 50 per batch.
Each step: runs/tax_<v>/steps/NN_<kind>.prompt.md is answered by Claude Opus (Claude Code subagent that sees only the prompt file) in
NN_<kind>.answer.md. This script parses the tables and the assignment, and keeps for each regression its current category per field:
- a regression assigned in the step keeps that category;
- an earlier assignment is carried through `from_ids`: kept if exactly one new row lists its category; marked `split` if several rows
  list it, `removed` if none does;
- `none` assignments are kept as `none`.
Counts shown to the next prompt are recomputed from these assignments (single-label), not taken from the model.
Final: runs/tax_<v>/what_table.md, why_table.md, assignment.csv (id, what, why, flags)."""
import argparse, csv, json, pathlib, random, re, sys
HERE = pathlib.Path(__file__).resolve().parent; PD = HERE / "prompts"
PARAMS = {"explanation_length": "30", "suggestion_length": "40", "cluster_name_length": "5", "cluster_description_length": "30"}
ap = argparse.ArgumentParser(); ap.add_argument("--variant", choices=["v1", "v2"], required=True); ap.add_argument("--batch-size", type=int, default=50)
ap.add_argument("--seed", type=int, default=2026); a = ap.parse_args()
RUN = HERE / "runs" / f"tax_{a.variant}"; ST = RUN / "steps"; ST.mkdir(parents=True, exist_ok=True)
S = {r["id"]: r for r in csv.DictReader(open(HERE / "runs" / "2a_final" / "summaries.csv"))}
ids = sorted(S); random.Random(a.seed).shuffle(ids); B = [ids[i:i + a.batch_size] for i in range(0, len(ids), a.batch_size)]
PLAN = ([("generate", 0)] + [("update", i) for i in range(len(B))] + [("review", None)]) if a.variant == "v1" else [("single", None), ("review", None)]
FIELDS = ("what", "why")

def fill(t, **kw):
    t = t.replace("{{requirements}}", (PD / "requirements.md").read_text().strip()).replace("{{use_case}}", (PD / "use_case.md").read_text().strip())
    for k, v in {**PARAMS, **kw}.items(): t = t.replace("{{" + k + "}}", str(v))
    left = set(re.findall(r"{{(\w+)}}", t)); assert not left, left; return t
cell = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
def data_table(b): return "|id|what|why|\n|-|-|-|\n" + "\n".join(f"|{i}|{cell(S[i]['what'])}|{cell(S[i]['why'])}|" for i in b)
tag = lambda t, s: (re.search(rf"<{t}>(.*?)</{t}>", s or "", re.S) or [None, None])[1]
def parse_table(s):
    rows = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))] for l in (s or "").strip().split("\n") if l.strip().startswith("|")]
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r if c)]
    head = [h.lower().strip("* ") for h in rows[0]]; return [dict(zip(head, r)) for r in rows[1:]]
def md(tab, cols): return "|" + "|".join(cols) + "|\n|" + "|".join("-" for _ in cols) + "|\n" + "\n".join("|" + "|".join(cell(str(r.get(c, ""))) for c in cols) + "|" for r in tab)
norm = lambda x: str(x).strip().strip("`").lower()

state = {"tables": {f: [] for f in FIELDS}, "assign": {}, "flags": {}}   # assign[id][field] = category id or 'none'; flags[id][field] = split/removed
def counts(f):
    c = {}
    for i, v in state["assign"].items():
        if f in v and not state["flags"].get(i, {}).get(f): c[v[f]] = c.get(v[f], 0) + 1
    return c
def with_counts(f): c = counts(f); return [{**r, "count": c.get(norm(r["id"]), 0)} for r in state["tables"][f]]
def remap(f, new_rows):
    """carry earlier assignments of field f through from_ids"""
    if not state["tables"][f]: return
    succ = {}
    for r in new_rows:
        for o in re.split(r"[,\s]+", r.get("from_ids", "") or ""):
            if o.strip(): succ.setdefault(norm(o), []).append(norm(r["id"]))
    for i, v in state["assign"].items():
        if f not in v or v[f] == "none" or state["flags"].get(i, {}).get(f): continue
        s = succ.get(v[f], [])
        if len(s) == 1: v[f] = s[0]
        else: state["flags"].setdefault(i, {})[f] = "split" if s else "removed"

def ingest(n, kind, bi, txt):
    tabs = {f: parse_table(tag(f"{f}_table", txt)) for f in FIELDS}
    for f in FIELDS:
        assert tabs[f], f"step {n}: no {f}_table"
        if kind in ("update", "review"): remap(f, tabs[f])
        state["tables"][f] = [{k: r.get(k, "") for k in ("id", "name", "description")} | {"id": norm(r.get("id"))} for r in tabs[f]]
    if kind != "review":
        rows = parse_table(tag("assignment", txt)); want = set(B[bi]) if kind in ("generate", "update") else set(ids)
        got = {r["id"].strip(): r for r in rows if r.get("id", "").strip() in want}
        miss = sorted(want - set(got)); assert not miss, f"step {n}: assignment misses {miss[:10]} ({len(miss)})"
        valid = {f: {r["id"] for r in state["tables"][f]} for f in FIELDS}
        for i, r in got.items():
            state["assign"][i] = {f: (norm(r.get(f, "none")) if norm(r.get(f, "none")) in valid[f] else "none") for f in FIELDS}
            state["flags"].pop(i, None)
    json.dump({"step": n, "kind": kind, "tables": state["tables"], "assign": state["assign"], "flags": state["flags"]}, open(ST / f"{n:02d}_{kind}.state.json", "w"), indent=1)

for n, (kind, bi) in enumerate(PLAN):
    p, ans = ST / f"{n:02d}_{kind}.prompt.md", ST / f"{n:02d}_{kind}.answer.md"
    if ans.exists(): ingest(n, kind, bi, ans.read_text()); continue
    if kind == "generate": t = fill((PD / "2b_generate.md").read_text(), batch_size=len(B[0]), data_table=data_table(B[0]))
    elif kind == "single": t = fill((PD / "2s_single.md").read_text(), n_regressions=len(ids), data_table=data_table(ids))
    elif kind == "update":
        seen = sum(len(B[j]) for j in range(bi)) if bi else 0
        t = fill((PD / "2c_update.md").read_text(), batch_index=bi + 1, batch_size=len(B[bi]), samples_seen=seen,
                 what_table=md(with_counts("what"), ["id", "name", "description", "count"]), why_table=md(with_counts("why"), ["id", "name", "description", "count"]),
                 data_table=data_table(B[bi]))
    else: t = fill((PD / "2d_review.md").read_text(), what_table=md(with_counts("what"), ["id", "name", "description", "count"]),
                   why_table=md(with_counts("why"), ["id", "name", "description", "count"]))
    p.write_text(t); print(json.dumps({"next": str(p), "answer": str(ans), "kind": kind, "chars": len(t)})); sys.exit(0)

# ---- final ----
for f in FIELDS: (RUN / f"{f}_table.md").write_text(md(with_counts(f), ["id", "name", "description", "count"]) + "\n")
with open(RUN / "assignment.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["id", "key", "what", "what_name", "why", "why_name", "flag_what", "flag_why"])
    nm = {f: {r["id"]: r["name"] for r in state["tables"][f]} for f in FIELDS}
    for i in sorted(ids):
        v = state["assign"].get(i, {}); fl = state["flags"].get(i, {})
        w.writerow([i, S[i]["key"], v.get("what", ""), nm["what"].get(v.get("what"), ""), v.get("why", ""), nm["why"].get(v.get("why"), ""), fl.get("what", ""), fl.get("why", "")])
fl = {f: sum(1 for i in ids if state["flags"].get(i, {}).get(f) or state["assign"].get(i, {}).get(f, "none") == "none") for f in FIELDS}
print(json.dumps({"done": True, "what_categories": len(state["tables"]["what"]), "why_categories": len(state["tables"]["why"]), "to_review": fl}))
