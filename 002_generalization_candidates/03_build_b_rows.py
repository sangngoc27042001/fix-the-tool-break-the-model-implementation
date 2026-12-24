"""Step 8: one row per B PR (B = any merged PR), listing every A (bug-fixing PR in the 8,260) whose added lines B rewrote.
Filters (relaxed): rewrite >= 1; B not revert/docs/ci/build/test/style/release/bump (feat and chore allowed);
B <= MAXLINES source+config lines changed; B merged 0..365 days after A. No condition on A's title (A is in the population = bug-fixing PR)."""
import csv, json, re, collections, datetime as dt, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; D = H.parent / "001_data_crawling" / "data"
MAXLINES = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|integration-tests?)/|\.(test|spec)\.|_test\.|/testdata/|\.md$|\.snap$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml|go\.sum)$")
BAD_B = re.compile(r"^\W*(revert|docs?|ci|build|test|style|release|bump)\b", re.I)
d = lambda s: dt.date.fromisoformat(s[:10])
def size(repo, n):
    j = json.load(open(D / "diffs" / f"{repo.replace('/', '__')}__{n}.json")); a = r = 0; cur = None
    for ln in (j.get("diff") or "").split("\n"):
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); cur = m.group(1) if m and not TEST.search(m.group(1)) else None
        elif cur and ln.startswith("+") and not ln.startswith("+++"): a += 1
        elif cur and ln.startswith("-") and not ln.startswith("---"): r += 1
    return a, r
recs = []
for x in csv.DictReader(open(H / "data" / "inside_rewrite_pairs.csv")):
    if int(x["rewrite_lines"]) >= 1:
        x["B_added"], x["B_removed"] = size(x["repo"], x["B"]); x["inside"] = 1; recs.append(x)
for x in csv.DictReader(open(H / "data" / "outside_rewrite_pairs.csv")):
    x["B_added"], x["B_removed"] = int(x["B_added"]), int(x["B_removed"]); x["inside"] = 0; x["files"] = x.get("files", ""); recs.append(x)
steps = [("rewrite>=1", lambda x: True), ("B not revert/docs/ci/build/test/style/release/bump", lambda x: not BAD_B.search(x["B_title"])),
 (f"B <= {MAXLINES} lines", lambda x: x["B_added"] + x["B_removed"] <= MAXLINES),
 ("B within 365 days after A", lambda x: 0 <= (d(x["B_merged"]) - d(x["A_merged"])).days <= 365)]
cur = recs; tab = []
for n, f in steps:
    cur = [x for x in cur if f(x)]
    tab.append((n, collections.Counter(x["repo"] for x in cur), len(cur), {(x["repo"], x["B"]) for x in cur}))
rows = {}
for x in cur:
    k = (x["repo"], x["B"]); r = rows.setdefault(k, dict(repo=x["repo"], B=int(x["B"]), B_title=x["B_title"], B_merged=x["B_merged"], B_added=x["B_added"], B_removed=x["B_removed"], B_in_population=x["inside"], As=[]))
    r["As"].append(dict(A=int(x["A"]), A_title=x["A_title"], A_merged=x["A_merged"], rewrite_lines=int(x["rewrite_lines"]), files=x.get("files", "")))
for r in rows.values(): r["As"].sort(key=lambda a: -a["rewrite_lines"])
json.dump(list(rows.values()), open(H / "data" / "b_rows.json", "w"), ensure_ascii=False)
print("| Repo | pairs rewrite>=1 | after B-type | after size | after 365d (pairs) | **B rows** |")
bc = collections.Counter(r["repo"] for r in rows.values())
for r in sorted(tab[0][1], key=lambda r: -bc[r]): print(f"| {r} | {tab[0][1][r]:,} | {tab[1][1][r]:,} | {tab[2][1][r]:,} | {tab[3][1][r]:,} | **{bc[r]:,}** |")
print(f"| **Total** | {tab[0][2]:,} | {tab[1][2]:,} | {tab[2][2]:,} | {tab[3][2]:,} | **{len(rows):,}** |")
mult = collections.Counter(len(r["As"]) for r in rows.values()); print("A's per B:", dict(sorted(mult.items())[:8]), "max", max(mult))
print("B rows with 1 A:", mult[1], "| 2+ A:", sum(v for k, v in mult.items() if k > 1))
