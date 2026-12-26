"""Live dashboard for the Step 2 classification run.
  python3 02_classify/monitor.py [--work 02_classify/full/work] [--tag run1] [--every 20]
Shows: done / running / waiting pairs, rate and ETA, labels, flagged for review, errors and blocked tool calls,
vLLM load (running/waiting requests, KV cache, token throughput), GPU memory and utilisation on the Slurm node,
and the time left on the vLLM job. Read-only; Ctrl-C to quit.
"""
import argparse, collections, glob, json, os, pathlib, re, subprocess, time, urllib.request
H = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--work", default=str(H / "full" / "work")); ap.add_argument("--tag", default="run1")
ap.add_argument("--every", type=int, default=20); ap.add_argument("--gpu-every", type=int, default=60); a = ap.parse_args()
KEY = (pathlib.Path.home() / ".config/opencode/vllm_api_key").read_text().strip()
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "arrhenius"]

def vllm():
    try:
        txt = urllib.request.urlopen(urllib.request.Request("http://localhost:8000/metrics", headers={"Authorization": f"Bearer {KEY}"}), timeout=8).read().decode()
    except Exception as e:
        return None
    m = {}
    for k in ("num_requests_running", "num_requests_waiting", "kv_cache_usage_perc", "prompt_tokens_total", "generation_tokens_total"):
        g = re.search(rf"^vllm:{k}\{{[^}}]*\}} ([0-9.e+]+)", txt, re.M); m[k] = float(g.group(1)) if g else None
    return m

def slurm():
    try:
        out = subprocess.run(SSH + ['squeue -u $USER -h -o "%i|%j|%N|%T|%M|%L"'], capture_output=True, text=True, timeout=25).stdout.strip()
    except Exception:
        return None, None
    jobs = [l.split("|") for l in out.splitlines() if "vllm" in l]
    if not jobs: return None, None
    jid, name, node, state, used, left = jobs[0]
    gpu = None
    try:
        g = subprocess.run(SSH + [f"srun --jobid {jid} --overlap nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu,power.draw --format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=40).stdout.strip().splitlines()
        if g: gpu = [x.strip() for x in g[-1].split(",")]
    except Exception:
        pass
    return dict(jid=jid, name=name, node=node, state=state, used=used, left=left), gpu

def fmt_t(s):
    s = int(s); return f"{s // 3600}h{s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m{s % 60:02d}s"

hist = collections.deque(maxlen=30); last_gpu_t = 0; job = gpu = None; prev_tok = None
while True:
    dirs = [d for d in glob.glob(os.path.join(a.work, "*")) if os.path.exists(os.path.join(d, "input.md"))]
    total = len(dirs); done = ok = 0; running = []; labels = collections.Counter(); flagged = 0; errors = []; blocked = 0; secs = []
    for d in dirs:
        rj = os.path.join(d, f"{a.tag}.json"); st = os.path.join(d, f"{a.tag}.started")
        if os.path.exists(rj):
            try: r = json.load(open(rj))
            except Exception: continue
            done += 1; secs.append(r.get("seconds", 0)); blocked += sum(1 for t in r.get("tools", []) if t.get("status") != "completed")
            ans = r.get("answer")
            if ans:
                ok += 1; labels[ans.get("label")] += 1; flagged += bool(ans.get("need_review_again"))
            else: errors.append((os.path.basename(d), (r.get("error") or "")[:60]))
        elif os.path.exists(st):
            running.append((os.path.basename(d), time.time() - float(open(st).read() or 0)))
    now = time.time(); hist.append((now, ok))
    rate = (hist[-1][1] - hist[0][1]) / (hist[-1][0] - hist[0][0]) * 60 if len(hist) > 1 and hist[-1][0] > hist[0][0] else 0
    eta = (total - ok) / rate * 60 if rate > 0 else None
    v = vllm()
    if now - last_gpu_t > a.gpu_every: job, gpu = slurm(); last_gpu_t = now
    runner = subprocess.run(["pgrep", "-f", "run_opencode.py"], capture_output=True, text=True).stdout.split()
    agents = subprocess.run(["pgrep", "-f", "opencode run"], capture_output=True, text=True).stdout.split()
    os.system("clear")
    print(f"RQ2 Step 2 — opencode sub-agents   {time.strftime('%H:%M:%S')}   work={a.work}  tag={a.tag}\n")
    bar = int(40 * ok / max(1, total))
    print(f"Progress  [{'#' * bar}{'.' * (40 - bar)}]  {ok}/{total} answered ({100 * ok / max(1, total):.1f}%)")
    print(f"          runner: {'RUNNING' if runner else 'NOT RUNNING'}   sub-agents running: {len(agents)} (pairs in progress: {len(running)})   waiting: {total - done - len(running)}")
    print(f"          rate: {rate:.1f} pairs/min   ETA: {fmt_t(eta) if eta else '-'}   mean {sum(secs) / max(1, len(secs)):.0f}s per pair")
    print(f"\nLabels    " + "   ".join(f"{k}: {n}" for k, n in labels.most_common()))
    print(f"Review    need_review_again: {flagged} of {ok} ({100 * flagged / max(1, ok):.0f}%)")
    print(f"Problems  no-answer results: {len(errors)}   blocked/failed tool calls: {blocked}")
    for p, e in errors[-3:]: print(f"          ! {p[:55]}: {e}")
    if running:
        print("\nIn progress (longest first)")
        for p, t in sorted(running, key=lambda x: -x[1])[:8]: print(f"          {fmt_t(t):>7}  {p[:70]}{'   <-- slow' if t > 600 else ''}")
    print("\nvLLM (via tunnel localhost:8000)")
    if v:
        tok = (now, v["prompt_tokens_total"] or 0, v["generation_tokens_total"] or 0); tp = ""
        if prev_tok and tok[0] > prev_tok[0]:
            dt_ = tok[0] - prev_tok[0]; tp = f"   prompt {(tok[1] - prev_tok[1]) / dt_:,.0f} tok/s   gen {(tok[2] - prev_tok[2]) / dt_:,.0f} tok/s"
        prev_tok = tok
        print(f"          requests running {v['num_requests_running']:.0f}   waiting {v['num_requests_waiting']:.0f}   KV cache {100 * (v['kv_cache_usage_perc'] or 0):.1f}%{tp}")
    else:
        print("          UNREACHABLE (tunnel down or job ended) — runner waits until it is back")
    print("\nGPU / Slurm (Arrhenius, refreshed every %ds)" % a.gpu_every)
    if job:
        print(f"          job {job['jid']} {job['name']} on {job['node']}  {job['state']}  used {job['used']}  LEFT {job['left']}")
        if gpu: print(f"          VRAM {int(gpu[0]):,} / {int(gpu[1]):,} MiB ({100 * int(gpu[0]) / int(gpu[1]):.0f}%)   util {gpu[2]}%   power {gpu[3]} W")
    else:
        print("          no vllm job found, or SSH ControlMaster expired (run `ssh -fN arrhenius` in a terminal)")
    time.sleep(a.every)
