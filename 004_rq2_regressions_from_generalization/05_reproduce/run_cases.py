"""Step 5 smoke test runner: one sandboxed opencode agent (local Qwen4) per case.
  python3 05_reproduce/run_cases.py [--workers 4] [--timeout 4500] <pid> ...
Each agent runs under sandbox-exec (~/rq2-repro/sandbox.sb: no reads of ~/.ssh, ~/.config, Documents...; writes only in ~/rq2-repro and the
toolchains) with HOME=~/rq2-repro/home, opencode --standalone so its commands inherit the sandbox. Writes <case>/agent.jsonl (event stream),
<case>/agent.json (summary: seconds, tokens, tool calls, final text) and the agent's own <case>/result.json; <case>/agent.started while running."""
import argparse, concurrent.futures as cf, json, pathlib, subprocess, time
W = pathlib.Path.home() / "rq2-repro"; H = pathlib.Path(__file__).resolve().parent
OC = pathlib.Path.home() / ".opencode/bin/opencode"
import os
CASEDIR = os.environ.get("RQ2_CASEDIR", "cases"); TASK = (H / os.environ.get("RQ2_TASK", "agent_task.md")).read_text()
import urllib.request
def wait_server():
    key = (pathlib.Path.home() / ".config/opencode/vllm_api_key").read_text().strip()
    while True:
        try: urllib.request.urlopen(urllib.request.Request("http://localhost:8000/v1/models", headers={"Authorization": f"Bearer {key}"}), timeout=30); return
        except Exception: print("  [server unreachable: waiting]", flush=True); time.sleep(60)
def run(pid, timeout):
    wait_server()
    d = W / CASEDIR / pid; t0 = time.time(); (d / "agent.started").write_text(str(t0))
    cmd = ["sandbox-exec", "-f", str(W / "sandbox.sb"), "/bin/bash", "-c",
           f'source "{W}/env.sh"; cd "{d}"; exec "{OC}" run --standalone --archived --format json -m arrhenius/qwen4 "$TASK"']
    try:
        p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=timeout, env={"TASK": TASK, "PATH": "/usr/bin:/bin"})
        out, err = p.stdout, p.stderr[-3000:]
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""); err = "timeout"
    (d / "agent.jsonl").write_text(out)
    texts, tools, tok = [], 0, {"input": 0, "output": 0}
    for l in out.splitlines():
        try: part = json.loads(l).get("part", {})
        except Exception: continue
        if part.get("type") == "text": texts.append(part.get("text", ""))
        elif part.get("type") == "tool": tools += 1
        elif part.get("type") == "step-finish":
            for k in tok: tok[k] += (part.get("tokens") or {}).get(k, 0)
    res = {"pid": pid, "seconds": round(time.time() - t0), "tool_calls": tools, "tokens": tok, "final_text": texts[-1] if texts else "",
           "result_json": (d / "result.json").exists(), "stderr_tail": err}
    (d / "agent.json").write_text(json.dumps(res, indent=1)); (d / "agent.started").unlink(missing_ok=True); return res
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--timeout", type=int, default=4500); ap.add_argument("pids", nargs="+"); a = ap.parse_args()
    todo = [p for p in a.pids if not (W / CASEDIR / p / "result.json").exists()]
    print(f"{len(todo)} cases, {a.workers} workers", flush=True)
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for r in ex.map(lambda p: run(p, a.timeout), todo):
            print(f"  {r['pid']}: {r['seconds']}s tools={r['tool_calls']} result.json={r['result_json']} | {r['final_text'][-120:]!r} {r['stderr_tail'][-150:] if not r['result_json'] else ''}", flush=True)
