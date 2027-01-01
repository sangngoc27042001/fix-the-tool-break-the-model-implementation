"""RQ2 2b, stage 2a rerun for regressions whose `why` summary was "not shown" because B's diff was cut in the input.
  RQ2_MODEL='openrouter/deepseek/deepseek-v4.1-flash-1214' python3 07_taxonomy/02_rerun_cut.py --src 07_taxonomy/runs/2a_all --run 2a_cut_agent
Same model and prompt (2a_summarise.md) as 01_summarise.py, but run as a sandboxed opencode agent (05_reproduce pipeline, per-case isolation
from review.py) in a folder with: input.txt (the same input as stage 2a), B.patch (B's full diff), Gminus/ and Gplus/ (code before and after B).
The agent may read these files to find the part of B that causes the regression. The RQ1 labels that pipeline.prepare writes (case.md) are
deleted before the agent starts. Answer: summary.json. Results: 07_taxonomy/runs/<run>/<id>/ ; merged rows appended to <run>/raw.jsonl."""
import argparse, concurrent.futures as cf, csv, json, pathlib, shutil, sys, time
HERE = pathlib.Path(__file__).resolve().parent; RQ2 = HERE.parent; sys.path.insert(0, str(RQ2 / "05_reproduce"))
import pipeline as P, review as RV          # RV installs the per-case isolated sandbox into P.agent
P.H = HERE                                  # P.log writes to 07_taxonomy/runs/<run>/log.jsonl
PD = HERE / "prompts"
EXTRA = """

# How to work in this folder

The input above is also in `input.txt`. In it, B's diff was cut because of its length, so the part of B that causes the regression may be missing.
The current directory also holds:
- `B.patch`: B's full diff;
- `Gminus/`: the code just before B; `Gplus/`: the code just after B.

Use `B.patch` (and, if needed, the code in `Gminus/` and `Gplus/`) to find the part of B that causes the regression, then answer the questions above.
Search with grep inside `B.patch`, `Gminus/` and `Gplus/` only, and exclude `node_modules`. Stay inside the current directory: never `cd` out of it
and never read other paths. Do not install anything, run tests or edit code.

Write your answer to `summary.json` in the current directory, as one JSON object with the keys "what", "why", "one_behaviour" and "explanation"
(the answers to Q1 for what, Q1 for why, Q2 and Q3). Then stop."""

def final(path, kind):
    try: j = json.loads(path.read_text()); return bool(j.get("what")) and bool(j.get("why"))
    except Exception: return False
P.final = final

def run_one(a, x, task):
    out = HERE / "runs" / a.run / x["id"]
    if (out / "status.json").exists(): return
    d = P.W / "pipeline" / a.run / x["id"]; t0 = time.time()
    P.prepare(x["key"], d); (d / "case.md").unlink(missing_ok=True)          # remove RQ1 labels
    shutil.copy(HERE / "inputs" / f"{x['id']}.txt", d / "input.txt")
    msg = task.replace("{{input_text}}", (HERE / "inputs" / f"{x['id']}.txt").read_text()) + EXTRA
    P.log(a.run, case=x["id"], event="start", key=x["key"])
    r = P.run_with_resume(a.run, x["id"], d, msg, "summary.json", "summary", a.max_resumes, a.timeout, "summary")
    out.mkdir(parents=True, exist_ok=True)
    for f in ["summary.json"] + [p.name for p in d.glob("summary_[0-9].jsonl")]:
        if (d / f).exists(): shutil.copy(d / f, out / f)
    (out / "status.json").write_text(json.dumps({"id": x["id"], "key": x["key"], **r, "minutes": round((time.time() - t0) / 60, 1)}))
    P.log(a.run, case=x["id"], event="done", **r); shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--run", required=True)
    ap.add_argument("--workers", type=int, default=5); ap.add_argument("--max-resumes", type=int, default=2); ap.add_argument("--timeout", type=int, default=1800); a = ap.parse_args()
    src = {}
    for l in open(RQ2 / a.src / "raw.jsonl" if not pathlib.Path(a.src).is_absolute() else pathlib.Path(a.src) / "raw.jsonl"): j = json.loads(l); src[j["id"]] = j
    reg = {r["id"]: r for r in csv.DictReader(open(HERE / "regressions.csv"))}
    todo = [reg[i] for i, j in sorted(src.items()) if not j.get("error") and "not shown" in (j["why"] + j["what"]).lower()]
    print(f"rerun {len(todo)}: {[x['id'] for x in todo]}")
    task = (PD / "2a_summarise.md").read_text().replace("{{use_case}}", (PD / "use_case.md").read_text().strip())
    for k, v in {"summary_length": "60", "explanation_length": "30"}.items(): task = task.replace("{{" + k + "}}", v)
    (HERE / "runs" / a.run).mkdir(parents=True, exist_ok=True)
    P.EV = {e["key"]: e for e in csv.DictReader(open(P.ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv"))}
    P.TL = {json.loads(l)["key"]: json.loads(l) for l in open(P.RQ2 / "data/raw/b_timelines.jsonl")}
    json.dump({"model": P.MODEL, "ids": [x["id"] for x in todo], "started": time.strftime("%Y-%m-%d %H:%M:%S")}, open(HERE / "runs" / a.run / "config.json", "w"), indent=1)
    def safe(x):
        try: run_one(a, x, task)
        except Exception as e: P.log(a.run, case=x["id"], event="case_error", error=f"{type(e).__name__}: {e}"[:300]); shutil.rmtree(P.W / "pipeline" / a.run / x["id"], ignore_errors=True)
    with cf.ThreadPoolExecutor(a.workers) as ex: list(ex.map(safe, todo))
    with open(HERE / "runs" / a.run / "raw.jsonl", "w") as f:
        for x in todo:
            s = HERE / "runs" / a.run / x["id"] / "summary.json"
            if s.exists() and final(s, None): j = json.loads(s.read_text()); f.write(json.dumps({"id": x["id"], "model": P.MODEL, "source": "agent_full_diff", **{k: str(j.get(k, "")) for k in ("what", "why", "one_behaviour", "explanation")}, "error": None}) + "\n")
    P.log(a.run, event="run_end")
