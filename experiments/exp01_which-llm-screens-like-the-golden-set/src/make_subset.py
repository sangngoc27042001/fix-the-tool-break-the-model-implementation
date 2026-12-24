"""Draw a stratified subset of the golden set: every Opus-yes case plus a random sample of Opus-no cases.
  python3 src/make_subset.py --run runs/<run_name> [--n 100] [--seed 20261220]
Writes runs/<run_name>/subset.json: the cases, their stratum (the Opus draft label at sampling time) and a weight
(stratum size / sampled cases). evaluate.py uses the weights so that precision, F1 and accuracy estimate the full 368;
recall and specificity need no weights. Strata stay fixed when the reference later changes to human labels."""
import argparse, json, os, pathlib, random
import common as C
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--n", type=int, default=100); ap.add_argument("--seed", type=int, default=20261220)
ap.add_argument("--max-chars", type=int, default=300000); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else C.EXP / a.run; RUN.mkdir(parents=True, exist_ok=True)
opus, _ = C.reference("opus"); size = {n: len(p.read_text()) for n, p in C.cases()}
yes = sorted(c for c, l in opus.items() if l == "yes"); no_all = sorted(c for c, l in opus.items() if l == "no")
no_ok = [c for c in no_all if size[c] <= a.max_chars]          # sampled no-cases must fit the prompt limit, so no slot is wasted
k = a.n - len(yes); no = sorted(random.Random(a.seed).sample(no_ok, k))
w = {"yes": 1.0, "no": len(no_all) / k}
cases = [dict(case=c, stratum="yes", weight=w["yes"]) for c in yes] + [dict(case=c, stratum="no", weight=w["no"]) for c in no]
json.dump(dict(n=len(cases), seed=a.seed, strata={"yes": dict(population=len(yes), sampled=len(yes)), "no": dict(population=len(no_all), sampled=k)},
               weights=w, note="stratum = Claude Opus draft label at sampling time", cases=cases), open(RUN / "subset.json", "w"), indent=1)
print(f"{len(cases)} cases: {len(yes)} yes (weight 1), {k} no (weight {w['no']:.3f}); yes over the prompt limit: {sum(size[c] > a.max_chars for c in yes)}")
