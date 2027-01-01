"""Live view of the Step 5 smoke test. python3 05_reproduce/monitor_cases.py [--every 20] [--once]
Per case: state (waiting / running for N min / done), number of tool calls so far, the last command the agent ran, and the verdict;
plus vLLM load and the time left on the Slurm job."""
import argparse, json, os, pathlib, re, subprocess, time, urllib.request
CASEDIR = os.environ.get("RQ2_CASEDIR", "cases"); W = pathlib.Path.home() / "rq2-repro" / CASEDIR
ap = argparse.ArgumentParser(); ap.add_argument("--every", type=int, default=20); ap.add_argument("--once", action="store_true"); a = ap.parse_args()
KEY = (pathlib.Path.home() / ".config/opencode/vllm_api_key").read_text().strip()
def vllm():
    try:
        t = urllib.request.urlopen(urllib.request.Request("http://localhost:8000/metrics", headers={"Authorization": f"Bearer {KEY}"}), timeout=8).read().decode()
        g = lambda k: (re.search(rf"^vllm:{k}\{{[^}}]*\}} ([0-9.e+]+)", t, re.M) or [0, "0"])[1]
        return f"running {float(g('num_requests_running')):.0f}, waiting {float(g('num_requests_waiting')):.0f}, KV {100 * float(g('kv_cache_usage_perc')):.0f}%"
    except Exception: return "UNREACHABLE"
def job():
    try: return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", "arrhenius", 'squeue -u $USER -h -o "%i %T left %L"'], capture_output=True, text=True, timeout=20).stdout.strip() or "no job"
    except Exception: return "ssh failed"
import sqlite3
DB = pathlib.Path.home() / "rq2-repro/home/.local/share/opencode/opencode.db"
def last_cmd(d):
    """number of tool calls so far and the last shell command, read live from the sandbox opencode session store (read-only)"""
    try:
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=2)
        sid = c.execute("select id from session_v2 where directory=? order by time_created desc limit 1", (str(d),)).fetchone()
        if not sid: return 0, ""
        rows = c.execute("select data from session_part where session_id=? and type='tool' order by time_created", (sid[0],)).fetchall()
        last = ""
        for (dat,) in rows[::-1]:
            j = json.loads(dat); inp = (j.get("state") or {}).get("input") or {}
            last = inp.get("command") or inp.get("filePath") or inp.get("path") or j.get("tool", "")
            if last: break
        return len(rows), str(last).replace("\n", " ")[:70]
    except Exception as e: return 0, f"(db: {e.__class__.__name__})"
while True:
    rows = []
    for d in sorted(p for p in W.iterdir() if (p / "case.md").exists()):
        if (d / "agent.started").exists(): st = f"running {(time.time() - float((d / 'agent.started').read_text())) / 60:.0f} min"
        elif (d / "result.json").exists():
            try: r = json.load(open(d / "result.json")); st = f"DONE {r.get('verdict')}  " + (f"C+={r.get('Cplus', {}).get('result')} G+={r.get('Gplus', {}).get('result')} G-={r.get('Gminus', {}).get('result')}" if 'Cplus' in r else f"candidates={r.get('candidate_regressions')} tests={len(r.get('tests', []))}")+""
            except Exception: st = "DONE (result.json unreadable)"
        elif (d / "agent.json").exists(): st = "ENDED without result.json"
        else: st = "waiting"
        size = subprocess.run(["du", "-sh", str(d)], capture_output=True, text=True).stdout.split()[0]
        n, cmd = last_cmd(d) if st.startswith("running") else (0, "")
        rows.append(f"  {d.name[:46]:46s} {size:>6s}  {st}" + (f"  tools={n}  last: {cmd}" if st.startswith("running") else ""))
    agents = len(subprocess.run(["pgrep", "-f", "opencode run --standalone"], capture_output=True, text=True).stdout.split())
    if not a.once: os.system("clear")
    print(f"Step 5 smoke test  {time.strftime('%H:%M:%S')}   agents running: {agents}\n" + "\n".join(rows))
    print(f"\nvLLM: {vllm()}   |   Slurm: {job()}")
    if a.once: break
    time.sleep(a.every)
