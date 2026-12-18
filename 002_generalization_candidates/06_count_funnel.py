"""Counts before coding: unique A (bug-fixing PRs from the 8,260) and unique B (any merged PR) after each filtering step. Same steps as 03_build_b_rows.py."""
import csv, json, re, collections, datetime as dt, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; D = H.parent / "001_data_crawling" / "data"
sys.argv = [sys.argv[0]]; src = open(H / "03_build_b_rows.py").read()
ns = {"__file__": str(H / "03_build_b_rows.py")}; exec(src.split("recs = []")[0], ns)       # reuse size(), BAD_B, d, MAXLINES
size, BAD_B, d, MAXLINES = ns["size"], ns["BAD_B"], ns["d"], ns["MAXLINES"]
recs = []
for x in csv.DictReader(open(H / "data" / "inside_rewrite_pairs.csv")):
    if int(x["rewrite_lines"]) >= 1: x["B_added"], x["B_removed"] = size(x["repo"], x["B"]); x["inside"] = 1; recs.append(x)
for x in csv.DictReader(open(H / "data" / "outside_rewrite_pairs.csv")):
    x["B_added"], x["B_removed"] = int(x["B_added"]), int(x["B_removed"]); x["inside"] = 0; recs.append(x)
steps = [("B removes lines that an A added (rewrite >= 1)", lambda x: True), ("B title is not revert/docs/ci/build/test/style/release/bump", lambda x: not BAD_B.search(x["B_title"])),
 (f"B changes at most {MAXLINES:,} source/config lines", lambda x: x["B_added"] + x["B_removed"] <= MAXLINES), ("B merged 0 to 365 days after A", lambda x: 0 <= (d(x["B_merged"]) - d(x["A_merged"])).days <= 365)]
out = []; cur = recs
for n, f in steps:
    cur = [x for x in cur if f(x)]; B = {(x["repo"], x["B"]) for x in cur}; A = {(x["repo"], x["A"]) for x in cur}
    out.append(dict(step=n, pairs=len(cur), B=len(B), A=len(A), B_in=len({(x["repo"], x["B"]) for x in cur if x["inside"]}), B_out=len({(x["repo"], x["B"]) for x in cur if not x["inside"]})))
byrepo = collections.Counter(x["repo"] for x in {(x["repo"], x["B"]): x for x in cur}.values())
json.dump(dict(steps=out, B_by_repo=byrepo), open(H / "data" / "funnel_counts.json", "w"), indent=1)
for o in out: print(o)
print(dict(byrepo))
