"""Print progress of a run step. Usage: python3 status.py runs/<run>/screen/progress_screen_v3.json [--watch]  (default: latest screen progress)"""
import json, sys, time, pathlib, glob
args = [x for x in sys.argv[1:] if not x.startswith("--")]
here = pathlib.Path(__file__).resolve().parent
p = pathlib.Path(args[0]) if args else pathlib.Path(max(glob.glob(str(here / "runs/*/*/progress_*.json")), key=lambda f: pathlib.Path(f).stat().st_mtime))
while True:
    d = json.load(open(p)); w = 40; f = d["finished"] / max(1, d["total"])
    print(f"\r{p.parent.parent.name}/{p.parent.name} [{'#'*int(w*f)}{'.'*(w-int(w*f))}] {d['finished']}/{d['total']} ({f:.0%})  {d['state']}  {d['pairs_per_min']}/min  ETA {d['eta_min']} min  {d['verdicts']}   ", end="", flush=True)
    if "--watch" not in sys.argv or d["state"] == "finished": print(); break
    time.sleep(5)
