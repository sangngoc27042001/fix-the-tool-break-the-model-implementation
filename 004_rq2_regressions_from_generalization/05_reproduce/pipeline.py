"""Step 5 blind pipeline, safe for all 866 PRs: per case prepare -> blind preservation tests -> verify transitions -> save -> clean up.
  python3 05_reproduce/pipeline.py blind  --run <name> --keys <file with B keys> [--workers 6] [--max-resumes 3] [--keep]
  python3 05_reproduce/pipeline.py verify --run <name> --cases <dir with existing case folders> [--workers 4]
blind:
  1. Export G- and G+ (git archive) plus B.patch and case.md into ~/rq2-repro/pipeline/<run>/<case>/. The case contains only B: no C, no history.
  2. Run the sandboxed opencode agent (local Qwen4) with agent_task_blind_v2.md. If it stops without a final result (malformed
     tool call), resume the same session up to --max-resumes times.
  3. If transitions were found, run the verification agent (agent_task_verify.md) in the same folder, so dependencies are reused.
  4. Copy case.md, result.json, verify.json, agent logs and the test file (both trees) to 05_reproduce/runs/<run>/<case>/,
     write status.json, then delete the working folder (unless --keep).
  Resumable: cases whose runs/<run>/<case>/status.json says done are skipped.
  Guards: waits while the vLLM endpoint is unreachable; pauses while free disk space is below --min-free-gb.
verify: run only step 3 on existing case folders (for example ~/rq2-repro/blind/caseNN from the first blind run), building candidates.json
  from the earlier result.json (tests assessed as regression, or v2 transitions). Writes verify.json next to it and copies it to runs/<run>/."""
import argparse, concurrent.futures as cf, csv, json, os, pathlib, shutil, subprocess, sys, threading, time, urllib.request
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
W = pathlib.Path.home() / "rq2-repro"; OC = pathlib.Path.home() / ".opencode/bin/opencode"
KEYF = pathlib.Path.home() / ".config/opencode/vllm_api_key"
STEP2_INPUTS = ROOT / "002_generalization_candidates/runs/2026-12-22_step2_inputs/inputs"
NUDGE = ("Continue the task from where you stopped. If your last tool call was printed as text instead of executed, reissue it as a real "
         "tool call. Carry on until the output file is written exactly as specified.")
LOCK = threading.Lock()
MODEL = os.environ.get("RQ2_MODEL", "arrhenius/qwen4")

def log(run, **kw):
    kw["t"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with LOCK, open(H / "runs" / run / "log.jsonl", "a") as f: f.write(json.dumps(kw) + "\n")
    print(f"[{kw['t'][11:]}] " + " ".join(f"{k}={v}" for k, v in kw.items() if k != "t"), flush=True)

def wait_server(run):
    if not MODEL.startswith("arrhenius/"): return   # hosted model: no local endpoint to wait for
    key = KEYF.read_text().strip(); warned = False
    while True:
        try: urllib.request.urlopen(urllib.request.Request("http://localhost:8000/v1/models", headers={"Authorization": f"Bearer {key}"}), timeout=30); return
        except Exception:
            if not warned: log(run, event="server_unreachable_waiting"); warned = True
            time.sleep(60)

def wait_disk(run, min_gb):
    warned = False
    while shutil.disk_usage(pathlib.Path.home()).free / 2**30 < min_gb:
        if not warned: log(run, event="low_disk_waiting", free_gb=round(shutil.disk_usage(pathlib.Path.home()).free / 2**30)); warned = True
        time.sleep(120)

def agent(d, task, session=None, timeout=3600):
    """one sandboxed opencode run in case folder d; returns (session_id, stream)"""
    args = f'--session "$SID" "$MSG"' if session else '--archived "$MSG"'
    cmd = ["sandbox-exec", "-f", str(W / "sandbox.sb"), "/bin/bash", "-c",
           f'source "{W}/env.sh"; cd "{d}"; exec "{OC}" run --standalone --format json -m {MODEL} {args}']
    env = {"PATH": "/usr/bin:/bin", "MSG": NUDGE if session else task, "SID": session or ""}
    try: out = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=timeout, env=env).stdout
    except subprocess.TimeoutExpired as e: out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    sid = session
    for l in out.splitlines():
        try: sid = sid or json.loads(l)["sessionID"]; break
        except Exception: pass
    return sid, out

def final(path, kind):
    if not path.exists(): return False
    try: r = json.loads(path.read_text())
    except Exception: return False
    if kind == "verify": return bool(r.get("candidates")) and all(c.get("verdict") for c in r["candidates"])
    return bool(r.get("verdict")) and "draft" not in str(r.get("notes", "")).lower() and isinstance(r.get("tests"), list)

def run_with_resume(run, case, d, task, outfile, kind, max_resumes, timeout, tag):
    t0 = time.time(); (d / f"{tag}.started").write_text(str(t0)); sid = None; n = 0; streams = []
    wait_server(run); sid, out = agent(d, task, timeout=timeout); streams.append(out)
    while not final(d / outfile, kind) and n < max_resumes and sid:
        n += 1; log(run, case=case, event=f"{tag}_resume", n=n); wait_server(run); sid, out = agent(d, task, session=sid, timeout=timeout); streams.append(out)
    for i, s in enumerate(streams): (d / f"{tag}_{i}.jsonl").write_text(s)
    (d / f"{tag}.started").unlink(missing_ok=True)
    return dict(seconds=round(time.time() - t0), resumes=n, final=final(d / outfile, kind))

def prepare(case_key, d):
    ev = EV[case_key]; repo = ev["repo"]; bnum = int(ev["B"])
    b = ((TL.get(case_key) or {}).get("node") or {}).get("mergeCommit", {}).get("oid") or L.commit_of(repo, bnum)
    d.mkdir(parents=True, exist_ok=True)
    for name, sha in (("Gminus", b + "^1"), ("Gplus", b)):
        if not (d / name).exists():
            (d / name).mkdir(); arc = subprocess.run(["git", "-C", str(L.gitdir(repo)), "archive", "--format=tar", sha], capture_output=True)
            subprocess.run(["tar", "-x", "-C", str(d / name)], input=arc.stdout, check=True)
    (d / "B.patch").write_bytes(subprocess.run(["git", "-C", str(L.gitdir(repo)), "diff", "--no-ext-diff", f"{b}^1", b], capture_output=True).stdout)
    LOC = [c for c in ev if c.startswith("loc_")]; BAS = [c for c in ev if c.startswith("bas_")]
    labels = (f"- Scope evolution (RQ1): **{ev['scope']}**\n- Trigger location (RQ1): {', '.join(c[4:].replace('_', ' ') for c in LOC if ev[c] == '1') or '-'}\n"
              f"- Trigger basis (RQ1): {', '.join(c[4:].replace('_', ' ') for c in BAS if ev[c] == '1') or '-'}\n")
    ctx = (STEP2_INPUTS / f"{repo.replace('/', '__')}__B{bnum}.txt").read_text()
    (d / "case.md").write_text(f"# {d.name}\n\nRepository: {repo}. B = generalization PR #{bnum}, merge commit {b}.\n`Gminus/` = code just before B, "
                               f"`Gplus/` = code just after B, `B.patch` = B's diff.\n\n## RQ1 labels of B\n{labels}\n## B, the earlier fix A it generalizes, and the code B changed\n{ctx}\n")

def candidates_from(result):
    out = []
    tests = result.get("tests", []) if isinstance(result, dict) else []
    for t in tests if isinstance(tests, list) else []:
        if not isinstance(t, dict): continue   # malformed entry (e.g. a plain string): skip
        v1 = t.get("assessment") == "regression"
        g = lambda k, dflt="": str(t.get(k, dflt)).strip().lower()
        v2 = g("Gminus").startswith("pass") and g("Gplus").startswith("fail") and (g("Gplus_rerun", "fail").startswith("fail") or g("Gplus_rerun") == "not_needed")
        if v1 or ("assessment" not in t and v2):
            out.append({"test_file": result.get("test_file"), "test": t.get("name"), "input": t.get("input", ""),
                        "Gminus_behaviour": t.get("asserted_behaviour") or t.get("behaviour", ""), "Gplus_instead": t.get("difference") or t.get("evidence", "")})
    return out

def save(run, case, d, extra):
    out = H / "runs" / run / case; out.mkdir(parents=True, exist_ok=True)
    for f in ("case.md", "result.json", "verify.json", "candidates.json"):
        if (d / f).exists(): shutil.copy(d / f, out / f)
    for f in d.glob("*_[0-9].jsonl"): shutil.copy(f, out / f.name)
    try:
        tf = json.loads((d / "result.json").read_text()).get("test_file")
        for tree in ("Gminus", "Gplus"):
            if tf and (d / tree / tf).is_file(): shutil.copy(d / tree / tf, out / f"{tree}__{pathlib.Path(tf).name}")
    except Exception: pass
    (out / "status.json").write_text(json.dumps(extra, indent=1))

def blind_case(a, key):
    case = key.replace("/", "__").replace("#", "__"); d = W / "pipeline" / a.run / case
    if (H / "runs" / a.run / case / "status.json").exists() and json.loads((H / "runs" / a.run / case / "status.json").read_text()).get("done"): return case, "skipped"
    wait_disk(a.run, a.min_free_gb); t0 = time.time()
    try: prepare(key, d)
    except Exception as e:
        log(a.run, case=case, event="prepare_failed", error=str(e)[:200]); save(a.run, case, d, {"done": True, "stage": "prepare_failed", "error": str(e)[:300]}); return case, "prepare_failed"
    log(a.run, case=case, event="blind_start")
    b = run_with_resume(a.run, case, d, TASK_BLIND, "result.json", "blind", a.max_resumes, a.timeout, "blind")
    res = json.loads((d / "result.json").read_text()) if b["final"] else {}
    cands = candidates_from(res); v = None
    log(a.run, case=case, event="blind_done", verdict=res.get("verdict"), transitions=len(cands), **b)
    if cands:
        (d / "candidates.json").write_text(json.dumps(cands, indent=1))
        v = run_with_resume(a.run, case, d, TASK_VERIFY, "verify.json", "verify", a.max_resumes, a.timeout, "verify")
        vr = json.loads((d / "verify.json").read_text()) if v["final"] else {}
        log(a.run, case=case, event="verify_done", verdicts=",".join(c.get("verdict", "?") for c in vr.get("candidates", [])), **v)
    save(a.run, case, d, {"done": True, "key": key, "blind": b, "verify": v, "verdict": res.get("verdict"), "candidates": len(cands), "minutes": round((time.time() - t0) / 60, 1)})
    if not a.keep: shutil.rmtree(d, ignore_errors=True)
    return case, res.get("verdict")

def verify_case(a, d):
    case = d.name; r = json.loads((d / "result.json").read_text()); cands = candidates_from(r)
    if not cands: return case, "no_candidates"
    if final(d / "verify.json", "verify"): return case, "already_verified"
    (d / "candidates.json").write_text(json.dumps(cands, indent=1)); log(a.run, case=case, event="verify_start", candidates=len(cands))
    v = run_with_resume(a.run, case, d, TASK_VERIFY, "verify.json", "verify", a.max_resumes, a.timeout, "verify")
    vr = json.loads((d / "verify.json").read_text()) if v["final"] else {}
    log(a.run, case=case, event="verify_done", verdicts=",".join(c.get("verdict", "?") for c in vr.get("candidates", [])), **v)
    save(a.run, case, d, {"done": True, "verify": v, "candidates": len(cands)}); return case, "verified"

def reverify_case(a, case):
    """rebuild G-/G+ for a finished blind case, put its saved test file back, and run only the verification stage"""
    out = H / "runs" / a.run / case; st = json.loads((out / "status.json").read_text()); r = json.loads((out / "result.json").read_text())
    cands = candidates_from(r)
    if not cands: return case, "no_candidates"
    d = W / "pipeline" / a.run / case; wait_disk(a.run, a.min_free_gb); prepare(st["key"], d)
    tf = r.get("test_file")
    for tree in ("Gminus", "Gplus"):
        src = out / f"{tree}__{pathlib.Path(tf).name}"
        if tf and src.exists(): (d / tree / tf).parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, d / tree / tf)
    shutil.copy(out / "result.json", d / "result.json"); (d / "candidates.json").write_text(json.dumps(cands, indent=1))
    log(a.run, case=case, event="reverify_start", candidates=len(cands))
    v = run_with_resume(a.run, case, d, TASK_VERIFY, "verify.json", "verify", a.max_resumes, a.timeout, "verify")
    vr = json.loads((d / "verify.json").read_text()) if v["final"] else {}
    log(a.run, case=case, event="verify_done", verdicts=",".join(c.get("verdict", "?") for c in vr.get("candidates", [])), **v)
    st.update(verify=v, candidates=len(cands), reverified=True); save(a.run, case, d, st)
    if not a.keep: shutil.rmtree(d, ignore_errors=True)
    return case, "reverified"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["blind", "verify", "reverify"]); ap.add_argument("--run", required=True)
    ap.add_argument("--keys"); ap.add_argument("--cases"); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--max-resumes", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=3600); ap.add_argument("--min-free-gb", type=int, default=100); ap.add_argument("--keep", action="store_true"); a = ap.parse_args()
    (H / "runs" / a.run).mkdir(parents=True, exist_ok=True)
    TASK_BLIND = (H / "agent_task_blind_v2.md").read_text(); TASK_VERIFY = (H / "agent_task_verify.md").read_text()
    json.dump({"mode": a.mode, "model": MODEL, "args": vars(a), "blind_task_sha": __import__("hashlib").sha256(TASK_BLIND.encode()).hexdigest()[:12],
               "verify_task_sha": __import__("hashlib").sha256(TASK_VERIFY.encode()).hexdigest()[:12], "started": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(H / "runs" / a.run / "config.json", "w"), indent=1)
    if a.mode == "blind":
        EV = {e["key"]: e for e in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv"))}
        TL = {json.loads(l)["key"]: json.loads(l) for l in open(RQ2 / "data/raw/b_timelines.jsonl")}
        keys = [l.strip() for l in open(a.keys) if l.strip()]; log(a.run, event="run_start", mode="blind", cases=len(keys), workers=a.workers)
        def safe(k):
            try: return blind_case(a, k)
            except Exception as e:   # one bad case must never stop the run
                case = k.replace("/", "__").replace("#", "__"); log(a.run, case=case, event="case_error", error=f"{type(e).__name__}: {e}"[:300])
                try: save(a.run, case, W / "pipeline" / a.run / case, {"done": True, "key": k, "stage": "case_error", "error": f"{type(e).__name__}: {e}"[:300]})
                except Exception: pass
                if not a.keep: shutil.rmtree(W / "pipeline" / a.run / case, ignore_errors=True)
                return case, "case_error"
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for case, st in ex.map(safe, keys): pass
    elif a.mode == "reverify":
        EV = {e["key"]: e for e in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv"))}
        TL = {json.loads(l)["key"]: json.loads(l) for l in open(RQ2 / "data/raw/b_timelines.jsonl")}
        todo = []
        for p in sorted((H / "runs" / a.run).iterdir()):
            if (p / "result.json").exists() and (p / "status.json").exists() and not (p / "verify.json").exists():
                if candidates_from(json.loads((p / "result.json").read_text())): todo.append(p.name)
        log(a.run, event="run_start", mode="reverify", cases=len(todo), which=",".join(todo))
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for case, st in ex.map(lambda c: reverify_case(a, c), todo): log(a.run, case=case, event="case_end", status=st)
    else:
        dirs = sorted(p for p in pathlib.Path(a.cases).iterdir() if (p / "result.json").exists()); log(a.run, event="run_start", mode="verify", cases=len(dirs))
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for case, st in ex.map(lambda d: verify_case(a, d), dirs): log(a.run, case=case, event="case_end", status=st)
    log(a.run, event="run_end")
