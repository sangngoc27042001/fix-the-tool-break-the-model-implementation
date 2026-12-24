"""How many rows are left for human review at each confidence threshold (Gemini Decision 2 run of 10_decide_gemini_all.py).
  python3 11_review_load.py --run runs/<run>
A row goes to a human when its confidence (probability of the chosen label) is below the threshold, or when it has no answer
(prompt over 300,000 characters, or still failing). The thresholds come from the 368-case golden set (README, Confidence thresholds).
Also checks determinism on the golden rows against the exp01 368-case run, and writes <run>/review_queue_<target>.csv for each target."""
import argparse, csv, json, os, pathlib
H = pathlib.Path(__file__).resolve().parent
THRESHOLDS = {"0.81": 0.630, "0.85": 0.690, "0.90": 0.735}   # lowest thresholds that reach the target κ on the golden set
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else H / a.run
last = {}
for l in open(RUN / "raw.jsonl"): j = json.loads(l); last[j["key"]] = j
rows = json.load(open(json.load(open(RUN / "config.json"))["rows_file"]))
golden = {f"{r['repo']}#B{r['B']}" for r in json.load(open(H / "data" / "golden_step1.json"))}
conf = lambda j: max(j["probability"], 1 - j["probability"]) if j and j.get("probability") is not None else None
keys = [f"{r['repo']}#B{r['B']}" for r in rows]
lab = [k for k in keys if conf(last.get(k)) is not None]; nolab = [k for k in keys if k not in set(lab)]
print(f"rows {len(keys)}: answered {len(lab)} (yes {sum(last[k]['label'] == 'yes' for k in lab)}, no {sum(last[k]['label'] == 'no' for k in lab)}), "
      f"no answer {len(nolab)} ({sum('prompt_too_long' in (last.get(k, {}).get('error') or '') for k in nolab)} too long)")
print(f"spent ${sum(j.get('cost_usd') or 0 for j in map(json.loads, open(RUN / 'raw.jsonl'))):.2f} (all attempts); served models: {sorted({j.get('served_model') for j in last.values() if j.get('served_model')})}")
# determinism check against the exp01 golden run
g368 = H.parent / "experiments/exp01_which-llm-screens-like-the-golden-set/runs/2026-12-21_decision-368-cases/raw/google__gemini-decision-2.jsonl"
if g368.exists():
    name2key = {m["name"]: f"{m['repo']}#B{m['B']}" for m in json.load(open(H / "golden_step1" / "manifest.json"))}
    ref = {}
    for l in open(g368): j = json.loads(l); ref[name2key[j["case"]]] = j.get("yes_score")
    both = [k for k in ref if ref[k] is not None and last.get(k, {}).get("yes_score") is not None]
    print(f"determinism: {sum(abs(ref[k] - last[k]['yes_score']) < 0.01 for k in both)}/{len(both)} golden rows have the same score as the exp01 run")
print(f"\n| Target κ | Threshold | Left for human (all rows) | of which golden (already labelled) | of which new | Accepted automatically |\n|---|---|---|---|---|---|")
for t_name, t in THRESHOLDS.items():
    q = [k for k in keys if conf(last.get(k)) is None or conf(last[k]) < t]
    print(f"| {t_name} | {t:.3f} | {len(q)} ({len(q) / len(keys):.1%}) | {sum(k in golden for k in q)} | {sum(k not in golden for k in q)} | {len(keys) - len(q)} |")
    with open(RUN / f"review_queue_kappa{t_name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["key", "repo", "B", "url", "in_golden", "gemini_label", "yes_score", "confidence", "reason_to_review"])
        for k in sorted(q, key=lambda k: (conf(last.get(k)) or 0)):
            j = last.get(k, {}); repo, b = k.split("#B")
            w.writerow([k, repo, b, f"https://github.com/{repo}/pull/{b}", int(k in golden), j.get("label") or "", j.get("yes_score") if j.get("yes_score") is not None else "",
                        round(conf(j), 4) if conf(j) is not None else "", "no answer: " + (j.get("error") or "not run")[:60] if conf(j) is None else "low confidence"])
