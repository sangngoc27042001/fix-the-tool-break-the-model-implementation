"""One (B, best A) pair per generalization PR, for Step 2 (taxonomy) and Step 3 (coding).
  python3 15_best_A.py [--labels runs/2026-12-21_gemini-decision-2_all-8512/final_labels.csv] [--run runs/2026-12-22_best-A_sonnet]
Best A per B labelled yes in final_labels.csv:
- 1 candidate A: that A ("only candidate");
- golden-set row with a best_A: best_A from golden_step1/opus/<case>.json ("golden set");
- reviewed queue row where Claude Opus said yes: Opus's best_A ("review queue, Opus");
- otherwise: Claude Sonnet subagent pick, <run>/out/<NAME>.json ("Sonnet pick", with the candidate's score).
Writes <run>/generalization_pairs.csv and prints a summary; rows still missing a best A are listed."""
import argparse, collections, csv, json, os, pathlib
H = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--labels", default="runs/2026-12-21_gemini-decision-2_all-8512/final_labels.csv")
ap.add_argument("--run", default="runs/2026-12-22_best-A_sonnet"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else H / p
RUN = P(a.run); G = P(a.labels).parent
rows = {f"{r['repo']}#B{r['B']}": r for r in json.load(open(H / "runs/run3_full-context_2026-12-18/input/b_rows.json"))}
gold = {f"{m['repo']}#B{m['B']}": m["name"] for m in json.load(open(H / "golden_step1/manifest.json"))}
opus = {r["key"]: r for r in csv.DictReader(open(G / "review_remaining_390_with_opus.csv"))}
name = lambda k: k.replace("/", "__").replace("#", "__")
out, missing = [], []
for f in csv.DictReader(open(P(a.labels))):
    if f["final_label"] != "yes": continue
    k = f["key"]; r = rows[k]; As = {x["A"]: x for x in r["As"]}; best, src, score, why = None, "", "", ""
    if len(As) == 1: best, src = next(iter(As)), "only candidate"
    elif k in gold and json.load(open(H / "golden_step1/opus" / f"{gold[k]}.json")).get("best_A"): best, src = json.load(open(H / "golden_step1/opus" / f"{gold[k]}.json"))["best_A"], "golden set"
    elif k in opus and opus[k]["opus_label"] == "yes" and opus[k]["opus_best_A"]: best, src = int(opus[k]["opus_best_A"]), "review queue, Opus"
    else:
        p = RUN / "out" / f"{name(k)}.json"
        if p.exists():
            j = json.load(open(p)); best, src = j.get("best_A"), "Sonnet pick"
            score = next((c.get("score") for c in j.get("candidates", []) if c.get("A") == best), ""); why = j.get("reason", "")
    if best is None or int(best) not in As: missing.append(k); best = best if best is not None else ""
    A = As.get(int(best)) if best != "" and int(best) in As else {}
    out.append(dict(key=k, repo=r["repo"], B=r["B"], B_url=f"https://github.com/{r['repo']}/pull/{r['B']}", B_title=r["B_title"], B_in_population=r["B_in_population"],
                    n_candidates=len(As), best_A=best, A_url=f"https://github.com/{r['repo']}/pull/{best}" if best != "" else "", A_title=A.get("A_title", ""),
                    A_merged=A.get("A_merged", ""), best_A_source=src, best_A_score=score, best_A_reason=why))
with open(RUN / "generalization_pairs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
print(f"pairs {len(out)}:", dict(collections.Counter(o["best_A_source"] for o in out)), f"| missing or invalid best A: {len(missing)} {missing[:10]}")
s = [o for o in out if o["best_A_source"] == "Sonnet pick" and o["best_A_score"] != ""]
print("Sonnet picks with score < 60:", sum(float(o["best_A_score"]) < 60 for o in s), "of", len(s))
