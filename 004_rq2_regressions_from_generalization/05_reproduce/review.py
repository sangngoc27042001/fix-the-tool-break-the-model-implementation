"""Second review of counted Step 5 regressions (verifier verdict regression + realistic input).
  RQ2_MODEL='openrouter/deepseek/deepseek-v4.1-flash-1214#max' python3 05_reproduce/review.py --run <name> --keys <file> [--workers 6]
Per PR: rebuild G-/G+ from the bare clone, put the saved preservation test file back in both trees, write review_candidates.json
(the counted pairs with the verifier's evidence), run the sandboxed reviewer (agent_task_review.md), save review.json + logs to
runs/<name>/<case>/, delete the working folder. Resumable (skips cases with status.json)."""
import argparse, concurrent.futures as cf, csv, json, os, pathlib, shutil, sys, time
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import pipeline as P
PER_PR = {r["key"]: r for r in csv.DictReader(open(H / "all866_per_pr.csv"))}
BASE_SB = (P.W / "sandbox.sb").read_text()

def case_profile(d):
    """sandbox profile for one review: the base rules, plus no reading of other cases, earlier runs or run logs (only this case folder)"""
    R = str(P.W)
    prof = BASE_SB + f"""
; --- review isolation: no reading of other cases, earlier runs or run logs ---
(deny file-read-data (subpath "{R}/pipeline") (subpath "{R}/blind") (subpath "{R}/cases") (regex #"^{R}/[^/]+[.](log|txt|json|sb)$"))
(deny file-write* (subpath "{R}/pipeline"))
(allow file-read-data (subpath "{d}"))
(allow file-write* (subpath "{d}"))
"""
    f = P.W / "sb" / f"{d.name}.sb"; f.parent.mkdir(exist_ok=True); f.write_text(prof); return f

def agent(d, task, session=None, timeout=3600):
    """P.agent with a per-case sandbox profile"""
    args = f'--session "$SID" "$MSG"' if session else '--archived "$MSG"'
    cmd = ["sandbox-exec", "-f", str(case_profile(d)), "/bin/bash", "-c",
           f'source "{P.W}/env.sh"; cd "{d}"; exec "{P.OC}" run --standalone --format json -m {P.MODEL} {args}']
    env = {"PATH": "/usr/bin:/bin", "MSG": P.NUDGE if session else task, "SID": session or ""}
    try: out = P.subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=timeout, env=env).stdout
    except P.subprocess.TimeoutExpired as e: out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    sid = session
    for l in out.splitlines():
        try: sid = sid or json.loads(l)["sessionID"]; break
        except Exception: pass
    return sid, out
P.agent = agent   # run_with_resume looks agent up in P's namespace

def counted(src_dir):
    """verifier-counted pairs of one PR, joined with the blind test's input and outputs"""
    v = json.loads((src_dir / "verify.json").read_text()); cands = v.get("candidates", []) if isinstance(v, dict) else v
    res = json.loads((src_dir / "result.json").read_text()); tests = {t.get("name"): t for t in res.get("tests", []) if isinstance(t, dict)}
    out = []
    for c in cands:
        if not isinstance(c, dict) or c.get("verdict") != "regression" or not str(c.get("input_realism", "")).startswith("realistic"): continue
        t = tests.get(c.get("test"), {})
        out.append({"test_file": res.get("test_file"), "test": c.get("test"), "input": t.get("input", ""),
                    "Gminus_behaviour": t.get("asserted_behaviour", ""), "Gplus_instead": t.get("difference", ""),
                    "first_reviewer": {k: c.get(k) for k in ("input_realism", "realism_evidence", "intent", "intent_evidence", "reason")}})
    return out, res.get("test_file")

def review_case(a, key):
    case = key.replace("/", "__").replace("#", "__"); out = H / "runs" / a.run / case
    if (out / "status.json").exists(): return case, "skipped"
    src = H / "runs" / PER_PR[key]["source"] / case; cands, tf = counted(src)
    d = P.W / "pipeline" / a.run / case; P.wait_disk(a.run, 100); t0 = time.time()
    try: P.prepare(key, d)
    except Exception as e:
        P.log(a.run, case=case, event="prepare_failed", error=str(e)[:200]); out.mkdir(parents=True, exist_ok=True)
        (out / "status.json").write_text(json.dumps({"done": True, "key": key, "stage": "prepare_failed"})); return case, "prepare_failed"
    for tree in ("Gminus", "Gplus"):
        s = src / f"{tree}__{pathlib.Path(tf).name}"
        if tf and s.exists(): (d / tree / tf).parent.mkdir(parents=True, exist_ok=True); shutil.copy(s, d / tree / tf)
    (d / "review_candidates.json").write_text(json.dumps(cands, indent=1)); P.log(a.run, case=case, event="review_start", candidates=len(cands))
    r = P.run_with_resume(a.run, case, d, TASK, "review.json", "verify", a.max_resumes, a.timeout, "review")
    rv = json.loads((d / "review.json").read_text()) if r["final"] else {}
    P.log(a.run, case=case, event="review_done", verdicts=",".join(c.get("verdict", "?") for c in rv.get("candidates", [])), **r)
    out.mkdir(parents=True, exist_ok=True)
    for f in ["review.json", "review_candidates.json"] + [p.name for p in d.glob("review_[0-9].jsonl")]:
        if (d / f).exists(): shutil.copy(d / f, out / f)
    (out / "status.json").write_text(json.dumps({"done": True, "key": key, "review": r, "candidates": len(cands), "minutes": round((time.time() - t0) / 60, 1)}, indent=1))
    shutil.rmtree(d, ignore_errors=True); return case, "reviewed"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--keys", required=True)
    ap.add_argument("--workers", type=int, default=6); ap.add_argument("--max-resumes", type=int, default=2); ap.add_argument("--timeout", type=int, default=2400); a = ap.parse_args()
    (H / "runs" / a.run).mkdir(parents=True, exist_ok=True); TASK = (H / "agent_task_review.md").read_text()
    P.EV = {e["key"]: e for e in csv.DictReader(open(P.ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv"))}
    P.TL = {json.loads(l)["key"]: json.loads(l) for l in open(P.RQ2 / "data/raw/b_timelines.jsonl")}
    json.dump({"mode": "review", "model": P.MODEL, "args": vars(a), "task_sha": __import__("hashlib").sha256(TASK.encode()).hexdigest()[:12],
               "started": time.strftime("%Y-%m-%d %H:%M:%S")}, open(H / "runs" / a.run / "config.json", "w"), indent=1)
    keys = [l.strip() for l in open(a.keys) if l.strip()]; P.log(a.run, event="run_start", mode="review", cases=len(keys), workers=a.workers)
    def safe(k):
        try: return review_case(a, k)
        except Exception as e:
            c = k.replace("/", "__").replace("#", "__"); P.log(a.run, case=c, event="case_error", error=f"{type(e).__name__}: {e}"[:300])
            o = H / "runs" / a.run / c; o.mkdir(parents=True, exist_ok=True); (o / "status.json").write_text(json.dumps({"done": True, "key": k, "stage": "case_error", "error": str(e)[:300]}))
            shutil.rmtree(P.W / "pipeline" / a.run / c, ignore_errors=True); return c, "case_error"
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for _ in ex.map(safe, keys): pass
    P.log(a.run, event="run_end")
