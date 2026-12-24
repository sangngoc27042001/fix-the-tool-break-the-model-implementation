"""Final Step 1 labels for all 8,512 B rows (Gemini Decision 2 + human review of the κ 0.90 queue).
  python3 14_final_labels.py [--run runs/2026-12-21_gemini-decision-2_all-8512]
- Rows with Gemini Decision 2 confidence >= 0.735: Gemini's label.
- The 798 queue rows (confidence < 0.735 or no answer), all verified by Sang (2026-12-21):
  408 where Gemini and Claude Haiku 5.5 agreed (reviewed_agreement_408.csv); 154 where Claude Opus agreed with Gemini against Haiku
  (reviewed_opus_gemini_agree_154.csv); 86 where Opus sided with Haiku with yes score outside 30-70 (reviewed_opus_confident_86.csv);
  117 uncertain rows labelled with the reviewer decisions D1-D7 (review_remaining_117_inferred.csv, inferred_label);
  33 oversized rows (no Gemini answer) with Opus's label (review_remaining_390_with_opus.csv).
- The 368 golden-set rows always keep their golden label (golden_step1/opus/<case>.json, yes = yes score > 50; Sang, 2026-12-22).
Writes <run>/final_labels.csv (key, repo, B, url, gemini_label, gemini_confidence, final_label, source, changed) and prints a summary."""
import argparse, collections, csv, json, os, pathlib
H = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--run", default="runs/2026-12-21_gemini-decision-2_all-8512"); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else H / a.run
last = {}
for l in open(RUN / "raw.jsonl"): j = json.loads(l); last[j["key"]] = j
rows = json.load(open(json.load(open(RUN / "config.json"))["rows_file"]))
rd = lambda f: list(csv.DictReader(open(RUN / f)))
rev = {}
for r in rd("reviewed_agreement_408.csv"): rev[r["key"]] = (r["final_label"], "human review: Gemini and Haiku agreed")
for r in rd("reviewed_opus_gemini_agree_154.csv"): rev[r["key"]] = (r["final_label"], "human review: Opus agreed with Gemini")
for r in rd("reviewed_opus_confident_86.csv"): rev[r["key"]] = (r["final_label"], "human review: Opus confident, sided with Haiku")
for r in rd("review_remaining_117_inferred.csv"): rev[r["key"]] = (r["inferred_label"], "human review: uncertain, decided with D1-D7")
for r in rd("review_remaining_390_with_opus.csv"):
    if r["why_listed"] != "models disagree": rev[r["key"]] = (r["opus_label"], "human review: oversized, Opus label")
queue = {r["key"] for r in rd("review_queue_kappa0.90.csv")}
assert set(rev) == queue, (len(rev), len(queue))
gold = {}
for m in json.load(open(H / "golden_step1" / "manifest.json")):
    v = {x["value"]: x["score"] for x in json.load(open(H / "golden_step1" / "opus" / f"{m['name']}.json"))["verdict"]}
    gold[f"{m['repo']}#B{m['B']}"] = "yes" if v.get("yes", 0) > 50 else "no"
out = []
for r in rows:
    k = f"{r['repo']}#B{r['B']}"; j = last.get(k, {}); g = j.get("label") or ""
    c = max(j["probability"], 1 - j["probability"]) if j.get("probability") is not None else None
    lab, src = rev[k] if k in rev else (g, "Gemini Decision 2, confidence >= 0.735")
    if k in gold: lab, src = gold[k], "golden set"
    out.append(dict(key=k, repo=r["repo"], B=r["B"], url=f"https://github.com/{r['repo']}/pull/{r['B']}", gemini_label=g,
                    gemini_confidence=round(c, 4) if c is not None else "", final_label=lab, source=src, changed=int(k in rev and g != "" and lab != g)))
with open(RUN / "final_labels.csv", "w", newline="") as f: w = csv.DictWriter(f, list(out[0])); w.writeheader(); w.writerows(out)
q = [o for o in out if o["key"] in queue]
print(f"rows {len(out)}: final yes {sum(o['final_label'] == 'yes' for o in out)}, no {sum(o['final_label'] == 'no' for o in out)}")
print(f"queue {len(q)}: no Gemini answer {sum(o['gemini_label'] == '' for o in q)}, changed {sum(o['changed'] for o in q)} "
      f"(yes->no {sum(o['changed'] and o['gemini_label'] == 'yes' for o in q)}, no->yes {sum(o['changed'] and o['gemini_label'] == 'no' for o in q)})")
for s, n in collections.Counter(o["source"] for o in q).items(): print(f"  {s}: {n}, changed {sum(o['changed'] for o in q if o['source'] == s)}")
print("golden rows:", sum(o["source"] == "golden set" for o in out), "| final label differs from what the route alone gave:", sum(1 for o in out if o["source"] == "golden set" and o["final_label"] != (rev[o["key"]][0] if o["key"] in rev else o["gemini_label"])))
print("accepted automatically:", len(out) - len(q), dict(collections.Counter(o["final_label"] for o in out if o["key"] not in queue)))
