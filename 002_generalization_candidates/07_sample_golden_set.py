"""Step 1 human subset (golden set) for the HITL workflow: a simple random sample of the B rows.
Size from Cochran's formula: 95% confidence (z=1.96), margin e=0.05, p=0.5, finite population correction.
Usage: python3 07_sample_golden_set.py [B_ROWS_JSON] [SEED]
Writes data/golden_step1.json (full rows, the same format as b_rows.json) and data/golden_step1_labels.csv (sheet for labelling)."""
import collections, csv, json, math, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H / "runs" / "run3_full-context_2026-12-18" / "input" / "b_rows.json"
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261218
rows = json.load(open(SRC)); N = len(rows)
z, p, e = 1.96, 0.5, 0.05
n0 = z * z * p * (1 - p) / (e * e); n = math.ceil(n0 / (1 + (n0 - 1) / N))
print(f"N={N}  n0={n0:.2f}  n={n}  seed={SEED}  source={SRC.relative_to(H)}")
rows.sort(key=lambda r: (r["repo"], r["B"]))  # fixed order so the seed alone fixes the sample
sample = random.Random(SEED).sample(rows, n)
sample.sort(key=lambda r: (r["repo"], r["B"]))
json.dump(sample, open(H / "data" / "golden_step1.json", "w"), ensure_ascii=False, indent=1)
url = lambda repo, k: f"https://github.com/{repo}/pull/{k}"
with open(H / "data" / "golden_step1_labels.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "repo", "B", "B_url", "B_title", "B_merged", "B_lines", "B_in_population", "n_As",
                "A1", "A1_url", "A1_title", "A1_rewrite_lines", "other_As_shown", "label_yes_no", "best_A", "note"])
    for i, r in enumerate(sample, 1):
        a = r["As"][0]; others = ";".join(str(x["A"]) for x in r["As"][1:4])
        w.writerow([i, r["repo"], r["B"], url(r["repo"], r["B"]), r["B_title"], r["B_merged"], r["B_added"] + r["B_removed"],
                    r["B_in_population"], len(r["As"]), a["A"], url(r["repo"], a["A"]), a["A_title"], a["rewrite_lines"], others, "", "", ""])
# representativeness check: sample share vs population share
def table(key, name):
    P, S = collections.Counter(map(key, rows)), collections.Counter(map(key, sample))
    print(f"\n| {name} | population | % | sample | % |\n|---|---|---|---|---|")
    for k in sorted(P, key=lambda k: -P[k]): print(f"| {k} | {P[k]:,} | {100*P[k]/N:.1f} | {S[k]} | {100*S[k]/n:.1f} |")
table(lambda r: r["repo"], "Repository")
table(lambda r: "inside 8,260" if r["B_in_population"] else "outside", "B in population")
table(lambda r: "1 A" if len(r["As"]) == 1 else "2+ A", "Candidate A's")
