"""Step 2: classify each pair with an opencode sub-agent on the local model (vLLM on NAISS Arrhenius).
  python3 02_classify/run_opencode.py --work 02_classify/pilot/work [--workers 4] [--model arrhenius/qwen4] [--tag run1]
Each pair directory holds input.md. The agent runs with cwd = that directory, under 02_classify/opencode.json
(read + read-only git only). The run writes <pair>/<tag>.jsonl (raw event stream) and <pair>/<tag>.json (parsed answer,
tokens, seconds, tool calls). Resumable: pairs with a parsed answer are skipped.
"""
import argparse, concurrent.futures as cf, json, os, pathlib, re, shutil, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent
OC = shutil.which("opencode") or str(pathlib.Path.home() / ".opencode" / "bin" / "opencode")
PROMPT = (HERE / "prompt.md").read_text()

def last_json(text):
    for m in reversed(list(re.finditer(r"\{.*\}", text, re.S))):
        s = m.group(0)
        for i in range(len(s)):   # try suffixes that start with '{'
            if s[i] != "{": continue
            for cand in (s[i:], re.sub(r",\s*([}\]])", r"\1", s[i:])):   # also tolerate trailing commas
                try:
                    j = json.loads(cand)
                    if isinstance(j, dict) and "label" in j: return j
                except Exception: pass
    return None

import urllib.request
def wait_for_server(url="http://localhost:8000/v1/models"):
    """block while the vLLM endpoint (via the SSH tunnel) is down, so agents do not fail en masse"""
    key = (pathlib.Path.home() / ".config/opencode/vllm_api_key").read_text().strip(); warned = False
    while True:
        try:
            urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"}), timeout=10); return
        except Exception:
            if not warned: print("  [server down: waiting]", flush=True); warned = True
            time.sleep(30)

def run(d, model, tag, timeout):
    wait_for_server()
    t0 = time.time(); raw = d / f"{tag}.jsonl"
    (d / f"{tag}.started").write_text(str(t0))
    try:
        p = subprocess.run([OC, "run", "--archived", "--format", "json", "-m", model, PROMPT], cwd=d, capture_output=True, text=True, timeout=timeout)
        out = p.stdout; err = p.stderr[-2000:]
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""); err = "timeout"
    raw.write_text(out)
    texts, tools, tok = [], [], {"input": 0, "output": 0, "reasoning": 0}
    for l in out.splitlines():
        try: j = json.loads(l)
        except Exception: continue
        part = j.get("part", {})
        if part.get("type") == "text": texts.append(part.get("text", ""))
        elif part.get("type") == "tool": tools.append({"tool": part.get("tool"), "status": part.get("state", {}).get("status"), "input": str(part.get("state", {}).get("input"))[:300]})
        elif part.get("type") == "step-finish":
            for k in tok: tok[k] += (part.get("tokens") or {}).get(k, 0)
    ans = last_json(texts[-1] if texts else "") or last_json("\n".join(texts))
    res = {"pair": d.name, "model": model, "answer": ans, "final_text": texts[-1] if texts else "", "seconds": round(time.time() - t0, 1), "tokens": tok, "n_tool_calls": len(tools), "tools": tools, "error": None if ans else (err or "no JSON answer")}
    if not ans: wait_for_server()   # a failure may be the server going away; result stays without answer, so a rerun retries it
    (d / f"{tag}.json").write_text(json.dumps(res, indent=1)); (d / f"{tag}.started").unlink(missing_ok=True); return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--work", required=True); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--model", default="arrhenius/qwen4"); ap.add_argument("--tag", default="run1"); ap.add_argument("--timeout", type=int, default=1200)
    a = ap.parse_args()
    dirs = sorted(d for d in pathlib.Path(a.work).iterdir() if (d / "input.md").exists())
    todo = [d for d in dirs if not ((d / f"{a.tag}.json").exists() and json.loads((d / f"{a.tag}.json").read_text()).get("answer"))]
    print(f"{len(dirs)} pairs, {len(todo)} to run, {a.workers} workers"); t0 = time.time()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for r in ex.map(lambda d: run(d, a.model, a.tag, a.timeout), todo):
            lab = (r["answer"] or {}).get("label")
            print(f"  {r['pair']}: {lab}  {r['seconds']}s  tools={r['n_tool_calls']}  tok={r['tokens']}  {r['error'] or ''}", flush=True)
    print(f"wall {time.time() - t0:.0f}s")
