"""Compare two chat runs on the same events against the Step 3 golden set: wrong labels per field and per category (FP/FN).
  python3 src/compare.py runs/<run A> runs/<run B> [--keys-file <file>]"""
import argparse, csv, json, os, pathlib, collections
EXP = pathlib.Path(__file__).resolve().parent.parent; H = EXP.parent.parent / "002_generalization_candidates"
ap = argparse.ArgumentParser(); ap.add_argument("runs", nargs=2); ap.add_argument("--keys-file"); a = ap.parse_args()
G = {r["key"]: r for r in csv.DictReader(open(H / "golden_step3/golden_step3_final.csv"))}
SV = ["preserved", "expanded", "contracted", "bidirectional", "unknown"]
def load(r):
    d = {}
    for l in open((EXP / r if not os.path.isabs(r) else pathlib.Path(r)) / "raw.jsonl"): j = json.loads(l); d[j["key"]] = j
    return {k: j for k, j in d.items() if not j.get("error")}
A, B = load(a.runs[0]), load(a.runs[1])
keys = [l.strip() for l in open(a.keys_file)] if a.keys_file else list(G)
both = [k for k in keys if k in A and k in B]
cats = [c for c in next(iter(G.values())) if c[:4] in ("loc_", "bas_")]
def stats(R):
    s = collections.Counter(); fpfn = collections.Counter()
    for k in both:
        p = R[k]["p"]; sc = {v: p[f"scope_{v}"] for v in SV}; s["scope wrong"] += max(sc, key=sc.get) != G[k]["scope"]
        for pre in ("loc_", "bas_"):
            bad = 0
            for c in cats:
                if not c.startswith(pre): continue
                m = "yes" if p[c] > 0.5 else "no"
                if m != G[k][c]: bad += 1; fpfn[(c, "FP" if m == "yes" else "FN")] += 1
            s[pre + " events wrong"] += bad > 0; s[pre + " labels wrong"] += bad
    return s, fpfn
sa, fa = stats(A); sb, fb = stats(B)
print(f"events answered by both: {len(both)} (of {len(keys)}); A only {sum(k in A for k in keys)}, B only {sum(k in B for k in keys)}")
for k in ["scope wrong", "loc_ events wrong", "loc_ labels wrong", "bas_ events wrong", "bas_ labels wrong"]: print(f"  {k:20s} A {sa[k]:4d}  B {sb[k]:4d}")
print("per category (A -> B):")
for key in sorted(set(fa) | set(fb), key=lambda x: -(fa[x] + fb[x])): print(f"  {key[0]:45s} {key[1]} {fa[key]:3d} -> {fb[key]:3d}")
