"""Select the pairs to classify from data/candidates.csv.
  python3 02_classify/make_pairs.py --set main  -> 02_classify/full/pairs.csv   (90-day window, B with the full window before the cutoff)
  python3 02_classify/make_pairs.py --set rest  -> 02_classify/rest/pairs.csv   (all other candidate pairs; mechanism coding only)"""
import argparse, csv, datetime as dt, pathlib
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
CUTOFF = dt.datetime(2026, 12, 9, 23, 59, 59, tzinfo=dt.timezone.utc); W = 90
ap = argparse.ArgumentParser(); ap.add_argument("--set", choices=["main", "rest"], required=True); a = ap.parse_args()
meta = {(r["repo"], r["number"]): r["merged_at"] for r in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/pr_metadata.csv"))}
rows = list(csv.DictReader(open(RQ2 / "data/candidates.csv")))
def main(r):
    age = (CUTOFF - dt.datetime.fromisoformat(meta[(r["repo"], r["B"])].replace("Z", "+00:00"))).days
    return age >= W and int(r["days"]) <= W
sel = [r for r in rows if main(r) == (a.set == "main")]
out = H / ("full" if a.set == "main" else "rest"); out.mkdir(exist_ok=True)
w = csv.DictWriter(open(out / "pairs.csv", "w", newline=""), rows[0].keys()); w.writeheader(); w.writerows(sel)
print(a.set, len(sel), "pairs ->", out / "pairs.csv")
