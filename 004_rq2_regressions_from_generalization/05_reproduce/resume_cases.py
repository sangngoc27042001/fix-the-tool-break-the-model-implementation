"""Resume Step 5 agents that ended without result.json (typically a malformed tool call printed as text, which ends the turn).
  python3 05_reproduce/resume_cases.py [--max-resumes 5] [--workers 3] [--timeout 4500]   (loops until the main runner is done and nothing is left)
Continues the same opencode session (sandboxed, --standalone, --session <id>) with a short nudge. Appends each continuation's stream
to <case>/agent_resume_<n>.jsonl and logs to <case>/resumes.json."""
import argparse, concurrent.futures as cf, json, pathlib, subprocess, time
import os
CASEDIR = os.environ.get("RQ2_CASEDIR", "cases")
W = pathlib.Path.home() / "rq2-repro"; OC = pathlib.Path.home() / ".opencode/bin/opencode"
NUDGE = ("Continue the task from where you stopped. Your last tool call was not executed because it was printed as text "
         "instead of a proper tool call. Reissue it as a real tool call and carry on until result.json is written as specified.")
def final_result(d):
    """result.json counts as final only if the agent is not running and the file is not a draft (all versions not_run / notes say draft)"""
    f = d / "result.json"
    if not f.exists() or (d / "agent.started").exists(): return False
    try: r = json.loads(f.read_text())
    except Exception: return False
    if "tests" in r:   # blind detection result
        return bool(r.get("verdict")) and "draft" not in str(r.get("notes", "")).lower()
    draft = "draft" in str(r.get("notes", "")).lower() or all((r.get(v) or {}).get("result") in (None, "not_run") for v in ("Cplus", "Gplus", "Gminus"))
    return not draft
def session_id(d):
    for f in sorted(d.glob("agent*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True):
        for l in f.read_text().splitlines():
            try: return json.loads(l)["sessionID"]
            except Exception: pass
def resume(d, n, timeout):
    sid = session_id(d); t0 = time.time(); (d / "agent.started").write_text(str(t0))
    cmd = ["sandbox-exec", "-f", str(W / "sandbox.sb"), "/bin/bash", "-c",
           f'source "{W}/env.sh"; cd "{d}"; exec "{OC}" run --standalone --format json -m arrhenius/qwen4 --session "$SID" "$NUDGE"']
    try:
        out = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=timeout, env={"SID": sid, "NUDGE": NUDGE, "PATH": "/usr/bin:/bin"}).stdout
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    (d / f"agent_resume_{n}.jsonl").write_text(out); (d / "agent.started").unlink(missing_ok=True)
    log = json.loads((d / "resumes.json").read_text()) if (d / "resumes.json").exists() else []
    log.append({"n": n, "session": sid, "seconds": round(time.time() - t0), "result_json": final_result(d)}); (d / "resumes.json").write_text(json.dumps(log, indent=1))
    return d.name, n, final_result(d)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--max-resumes", type=int, default=5); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--timeout", type=int, default=4500); a = ap.parse_args()
    busy = set()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {}
        while True:
            for d in sorted(p for p in (W / CASEDIR).iterdir() if (p / "case.md").exists()):
                n = len(json.loads((d / "resumes.json").read_text())) if (d / "resumes.json").exists() else 0
                if d.name in busy or final_result(d) or not (d / "agent.json").exists() or (d / "agent.started").exists() or n >= a.max_resumes: continue
                busy.add(d.name); futs[ex.submit(resume, d, n + 1, a.timeout)] = d.name
            for f in [f for f in futs if f.done()]:
                name, n, ok = f.result(); busy.discard(name); del futs[f]; print(f"  resumed {name} #{n}: result.json={ok}", flush=True)
            main_alive = subprocess.run(["pgrep", "-f", "run_cases.py"], capture_output=True).returncode == 0
            if not main_alive and not futs:
                left = [d.name for d in (W / CASEDIR).iterdir() if (d / "case.md").exists() and not final_result(d)
                        and (not (d / "resumes.json").exists() or len(json.loads((d / "resumes.json").read_text())) < a.max_resumes)]
                if not left: break
            time.sleep(20)
    print("resumer done", flush=True)
