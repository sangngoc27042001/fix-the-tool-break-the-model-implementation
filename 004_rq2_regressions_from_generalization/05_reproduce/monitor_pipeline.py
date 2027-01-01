"""Live dashboard for a Step 5 pipeline run. python3 05_reproduce/monitor_pipeline.py --run <name> [--keys <file>] [--every 30] [--once]
Shows: cases done / running / waiting, ETA, verdicts and candidate counts, verify verdicts, agents running (with last command),
free disk, vLLM load, and the watchdog status (job time left, successor, SSH master)."""
import argparse, collections, json, os, pathlib, re, shutil, sqlite3, statistics, subprocess, time, urllib.request
H = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "rq2-repro"
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--keys"); ap.add_argument("--every", type=int, default=30); ap.add_argument("--once", action="store_true"); a = ap.parse_args()
KEY = (pathlib.Path.home() / ".config/opencode/vllm_api_key").read_text().strip(); DB = W / "home/.local/share/opencode/opencode.db"
def vllm():
    try:
        t = urllib.request.urlopen(urllib.request.Request("http://localhost:8000/metrics", headers={"Authorization": f"Bearer {KEY}"}), timeout=10).read().decode()
        g = lambda k: float((re.search(rf"^vllm:{k}\{{[^}}]*\}} ([0-9.e+]+)", t, re.M) or [0, "0"])[1])
        return f"running {g('num_requests_running'):.0f}, waiting {g('num_requests_waiting'):.0f}, KV {100 * g('kv_cache_usage_perc'):.0f}%"
    except Exception: return "UNREACHABLE (watchdog relaunches if the job ended)"
def last_cmd(d):
    try:
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=2)
        sid = c.execute("select id from session_v2 where directory=? order by time_created desc limit 1", (str(d),)).fetchone()
        if not sid: return 0, ""
        rows = c.execute("select data from session_part where session_id=? and type='tool' order by time_created", (sid[0],)).fetchall()
        for (dat,) in rows[::-1]:
            inp = (json.loads(dat).get("state") or {}).get("input") or {}; s = inp.get("command") or inp.get("filePath") or ""
            if s: return len(rows), str(s).replace("\n", " ")[:60]
        return len(rows), ""
    except Exception: return 0, ""
while True:
    runs = H / "runs" / a.run; total = len([l for l in open(a.keys) if l.strip()]) if a.keys else None
    st = [json.loads((p / "status.json").read_text()) for p in runs.iterdir() if (p / "status.json").exists()] if runs.exists() else []
    live = sorted(p for p in (W / "pipeline" / a.run).iterdir() if p.is_dir()) if (W / "pipeline" / a.run).exists() else []
    verdicts = collections.Counter(s.get("verdict") or s.get("stage") for s in st)
    vv = collections.Counter()
    for p in runs.iterdir() if runs.exists() else []:
        if (p / "verify.json").exists():
            try: vv.update(c.get("verdict") for c in json.loads((p / "verify.json").read_text()).get("candidates", []))
            except Exception: pass
    mins = [s.get("minutes") for s in st if s.get("minutes")]; workers = max(1, len([d for d in live if list(d.glob("*.started"))]))
    eta = (total - len(st)) * statistics.median(mins) / workers if total and mins else None
    wd = json.loads((W / "watchdog.json").read_text()) if (W / "watchdog.json").exists() else {}
    free = shutil.disk_usage(pathlib.Path.home()).free / 2**30
    if not a.once: os.system("clear")
    print(f"Step 5 pipeline  run={a.run}  {time.strftime('%H:%M:%S')}")
    print(f"\nCases   done {len(st)}{'/' + str(total) if total else ''}   in progress {len(live)}   ETA {f'{eta / 60:.1f} h' if eta else '-'}   median {statistics.median(mins) if mins else '-'} min/case")
    print("Blind   " + "   ".join(f"{k}: {n}" for k, n in verdicts.most_common()))
    print(f"        cases with transitions: {sum(1 for s in st if s.get('candidates'))}   transitions total: {sum(s.get('candidates') or 0 for s in st)}")
    print("Verify  " + ("   ".join(f"{k}: {n}" for k, n in vv.most_common()) or "-"))
    print("\nIn progress")
    for d in live:
        stage = "verify" if (d / "verify.started").exists() else ("blind" if (d / "blind.started").exists() else "preparing/saving")
        n, cmd = last_cmd(d); print(f"  {d.name[:46]:46s} {stage:8s} tools={n:<3d} {cmd}")
    print(f"\nDisk free {free:.0f} GB{'   LOW: pipeline pauses below 100 GB' if free < 120 else ''}")
    print(f"vLLM    {vllm()}")
    jobs = ", ".join(f"{j['id']} {j['state']} {j.get('left_min', '?')} min left" for j in wd.get("jobs", []))
    print(f"Watchdog {wd.get('status', 'not running')}   jobs: {jobs or '-'}   checked {wd.get('checked', '-')}")
    if wd.get("status") == "ssh_master_down": print("  !!! SSH master down: run `ssh -fN arrhenius` in a terminal")
    if a.once: break
    time.sleep(a.every)
