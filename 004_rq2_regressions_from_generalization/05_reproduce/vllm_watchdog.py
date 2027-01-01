"""Keep the Qwen4 vLLM endpoint alive for a long Step 5 run.
  python3 05_reproduce/vllm_watchdog.py [--every 120] [--lead-min 25]
Every --every seconds:
  - SSH ControlMaster down -> status "ssh_master_down" (the user must run `ssh -fN arrhenius` in a terminal; 2FA cannot be automated).
  - No vllm-qwen4 job running or pending while a pipeline is running -> submit one.
  - The serving job has less than --lead-min minutes left and no successor yet -> submit a successor on its own port.
  - A successor is serving (healthy) -> move the localhost:8000 forward to it, then cancel the old job (saves GPU-hours).
  - No pipeline running -> never submits; reports idle (does not cancel a running job; the user decides).
Writes ~/rq2-repro/watchdog.json (status for monitor_pipeline.py) and appends to ~/rq2-repro/watchdog.log."""
import argparse, json, pathlib, random, subprocess, time
ME = "/nobackup/proj/disk/naiss2026-4-2272/personal/ngocsang"
SBATCH = pathlib.Path(__file__).resolve().parents[3] / "gpu_resources/NAISS_SUPR/vllm/serve_qwen4.sbatch"
OUT = pathlib.Path.home() / "rq2-repro"; STATE = OUT / "watchdog.json"; LOG = OUT / "watchdog.log"
ssh = lambda cmd, t=40: subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "arrhenius", cmd], capture_output=True, text=True, timeout=t)
def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"; print(line, flush=True); LOG.open("a").write(line + "\n")
def left_minutes(s):   # squeue %L: [days-]hh:mm:ss or mm:ss
    if not s or s in ("INVALID", "UNLIMITED"): return 9999
    d = 0
    if "-" in s: d, s = s.split("-"); d = int(d)
    p = [int(x) for x in s.split(":")]; p = [0] * (3 - len(p)) + p
    return d * 1440 + p[0] * 60 + p[1] + p[2] / 60
def pipeline_running():
    return subprocess.run(["pgrep", "-f", "05_reproduce/pipeline.py"], capture_output=True).returncode == 0
def forwarded():
    return json.loads(STATE.read_text()).get("forward") if STATE.exists() else None
def forward(node, port):
    old = forwarded()
    if old: subprocess.run(["ssh", "-O", "cancel", "-L", f"8000:{old['node']}:{old['port']}", "arrhenius"], capture_output=True)
    subprocess.run(["ssh", "-O", "cancel", "-L", f"8000:{node}:{port}", "arrhenius"], capture_output=True)
    r = subprocess.run(["ssh", "-O", "forward", "-L", f"8000:{node}:{port}", "arrhenius"], capture_output=True, text=True)
    return r.returncode == 0
def tick(a, st):
    if subprocess.run(["ssh", "-O", "check", "arrhenius"], capture_output=True).returncode != 0:
        st.update(status="ssh_master_down", hint="run `ssh -fN arrhenius` in a terminal (password + 2FA)"); return
    q = ssh('squeue -u $USER -h -n vllm-qwen4 -o "%i|%T|%L|%N"').stdout.strip().splitlines()
    jobs = [dict(zip(["id", "state", "left", "node"], l.split("|"))) for l in q if l]
    for j in jobs: j["left_min"] = round(left_minutes(j["left"]))
    ep = ssh(f"cat {ME}/vllm_endpoint 2>/dev/null").stdout.split(); ep = dict(node=ep[0], port=ep[1], job=ep[2]) if len(ep) == 3 else None
    running = [j for j in jobs if j["state"] == "RUNNING"]; pending = [j for j in jobs if j["state"] == "PENDING"]
    fw = forwarded() if not st.get("forward") else st["forward"]
    serving = next((j for j in running if fw and j["id"] == fw.get("job")), None)
    st.update(status="ok", jobs=jobs, endpoint=ep, forward=fw, pipeline_running=pipeline_running())
    # move the forward to the job named in the endpoint file once it is healthy
    if ep and (not fw or fw.get("job") != ep["job"]) and any(j["id"] == ep["job"] for j in running):
        h = ssh(f"curl -sf -m 5 http://{ep['node']}:{ep['port']}/health && echo OK").stdout
        if "OK" in h and forward(ep["node"], ep["port"]):
            log(f"forward localhost:8000 -> {ep['node']}:{ep['port']} (job {ep['job']})")
            if fw and fw.get("job") and fw["job"] != ep["job"]:
                ssh(f"scancel {fw['job']}"); log(f"cancelled previous job {fw['job']}")
            st["forward"] = dict(node=ep["node"], port=ep["port"], job=ep["job"])
        else: st["status"] = f"waiting for job {ep['job']} to become healthy"
        return
    if not st["pipeline_running"]:
        st["status"] = "idle (no pipeline running; not submitting)"; return
    need = (not running and not pending) or (serving and serving["left_min"] < a.lead_min and len(running) + len(pending) < 2)
    if need:
        port = random.randint(8100, 8899)
        r = ssh(f"cd {ME} && PORT={port} sbatch --parsable --export=ALL,PORT={port} {ME}/serve_qwen4.sbatch")
        log(f"submitted successor job {r.stdout.strip() or r.stderr.strip()[:200]} on port {port}")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--every", type=int, default=120); ap.add_argument("--lead-min", type=int, default=25); a = ap.parse_args()
    subprocess.run(["scp", "-q", str(SBATCH), f"arrhenius:{ME}/serve_qwen4.sbatch"], capture_output=True)
    st = json.loads(STATE.read_text()) if STATE.exists() else {}
    while True:
        try: tick(a, st)
        except Exception as e: st.update(status=f"error: {str(e)[:150]}")
        st["checked"] = time.strftime("%Y-%m-%d %H:%M:%S"); STATE.write_text(json.dumps(st, indent=1))
        time.sleep(a.every)
