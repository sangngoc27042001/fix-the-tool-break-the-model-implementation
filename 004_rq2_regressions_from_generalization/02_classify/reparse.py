"""Re-parse answers from the saved final text for results with no answer (e.g. JSON with trailing commas).
  python3 02_classify/reparse.py --work 02_classify/full/work --tag run1"""
import argparse, glob, json, importlib.util, pathlib
spec = importlib.util.spec_from_file_location("r", pathlib.Path(__file__).with_name("run_opencode.py")); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
ap = argparse.ArgumentParser(); ap.add_argument("--work", required=True); ap.add_argument("--tag", default="run1"); a = ap.parse_args()
fixed = left = 0
for f in glob.glob(f"{a.work}/*/{a.tag}.json"):
    res = json.load(open(f))
    if res.get("answer"): continue
    ans = r.last_json(res.get("final_text") or "")
    if ans: res["answer"] = ans; res["error"] = None; res["reparsed"] = True; json.dump(res, open(f, "w"), indent=1); fixed += 1
    else: left += 1
print(f"re-parsed {fixed}, still without answer {left}")
