"""Step 1: find candidate (original fix A, later PR B) pairs from the local diffs.
Evidence of inheritance, computed only from diffs of the 8,260 population PRs:
  rewrite    : B removes source lines (>=25 chars, non-boilerplate) that A added, same file.
  new_caller : B adds a call to a function/identifier that A newly defined, in a file A did not touch.
Output: data/inside_rewrite_pairs.csv (one row per pair, ranked by evidence).
"""
import csv, json, re, sys, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent / "001_data_crawling" / "data"
OUT = pathlib.Path(__file__).resolve().parent
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|integration-tests?)/|\.(test|spec)\.|_test\.|/testdata/|\.md$|\.snap$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml|go\.sum)$")
DEF = re.compile(r"(?:function\*?\s+([A-Za-z_]\w{4,})|\bdef\s+([A-Za-z_]\w{4,})|\bfunc\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w{4,})|\bfn\s+([A-Za-z_]\w{4,})|(?:const|let)\s+([A-Za-z_]\w{4,})\s*=\s*(?:async\s*)?\()")
BOILER = re.compile(r"^(import |from |export \{|\}|\)|\]|//|#|/\*|\*|return;?$|else|try|catch|finally|\W+$)")
KEYS = re.compile(r"general|also|extend|consolidat|unif|shared|centraliz|reuse|apply .* to|all (paths|providers|models)|same (fix|logic|handling)|regression|follow-?up|complete", re.I)

prs = {}
for r in csv.DictReader(open(ROOT / "population_prs.csv")):
    prs[(r["repo"], int(r["pr_number"]))] = r

def parse(diff):
    """-> {file: (added_lines, removed_lines)}"""
    files, cur = {}, None
    for ln in diff.split("\n"):
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); cur = m.group(1) if m else None
            if cur and not TEST.search(cur): files[cur] = ([], [])
            else: cur = None
        elif cur and ln.startswith("+") and not ln.startswith("+++"): files[cur][0].append(ln[1:].strip())
        elif cur and ln.startswith("-") and not ln.startswith("---"): files[cur][1].append(ln[1:].strip())
    return files

def good(l): return len(l) >= 25 and not BOILER.match(l)

data = {}   # key -> (merged_at, files)
for f in (ROOT / "diffs").glob("*.json"):
    d = json.load(open(f))
    k = (d["repo"], d["pr_number"])
    if k in prs and d.get("diff"):
        data[k] = (prs[k]["merged_at"], parse(d["diff"]))
print("parsed", len(data), file=sys.stderr)

# index: (repo,file,line) -> [A]  ;  (repo,ident) -> [A,file]
add_idx = collections.defaultdict(set); def_idx = collections.defaultdict(set)
for k, (t, files) in data.items():
    for fn, (adds, rems) in files.items():
        for l in adds:
            if good(l): add_idx[(k[0], fn, l)].add(k)
            for m in DEF.finditer(l):
                name = next(g for g in m.groups() if g)
                def_idx[(k[0], name)].add(k)

pairs = collections.defaultdict(lambda: {"rewrite": 0, "new_caller": 0, "files": set(), "idents": set()})
for B, (tb, files) in data.items():
    for fn, (adds, rems) in files.items():
        for l in set(rems):
            if good(l):
                for A in add_idx.get((B[0], fn, l), ()):
                    if A != B and data[A][0] < tb:
                        p = pairs[(A, B)]; p["rewrite"] += 1; p["files"].add(fn)
        for l in adds:
            for ident in set(re.findall(r"\b([A-Za-z_]\w{4,})\s*\(", l)):
                for A in def_idx.get((B[0], ident), ()):
                    if A != B and data[A][0] < tb and fn not in data[A][1]:
                        p = pairs[(A, B)]; p["new_caller"] += 1; p["files"].add(fn); p["idents"].add(ident)

rows = []
for (A, B), p in pairs.items():
    ra, rb = prs[A], prs[B]
    rows.append(dict(repo=A[0], A=A[1], A_title=ra["pr_title"].strip(), A_merged=ra["merged_at"][:10],
        B=B[1], B_title=rb["pr_title"].strip(), B_merged=rb["merged_at"][:10],
        rewrite_lines=p["rewrite"], new_caller_hits=p["new_caller"], idents=";".join(sorted(p["idents"]))[:80],
        files=";".join(sorted(p["files"]))[:200], title_hint=int(bool(KEYS.search(rb["pr_title"])))))
rows.sort(key=lambda r: (-(r["rewrite_lines"] >= 3) - (r["new_caller_hits"] >= 1), -r["rewrite_lines"], -r["new_caller_hits"]))
with open(OUT / "data" / "inside_rewrite_pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "pairs", file=sys.stderr)
