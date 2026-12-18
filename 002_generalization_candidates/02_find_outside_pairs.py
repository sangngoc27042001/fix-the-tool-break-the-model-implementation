"""Step 6: candidate B PRs that are NOT in the 8,260 population (they close no issue), read from the bare clones.
PR -> commit: first-parent history of the default branch; subject '(#N)' (squash/rebase) or 'Merge pull request #N'.
Diff of a PR = diff of that commit against its first parent. Same rewrite test and same cheap filters as steps 1-2.
Output: outside_pairs.csv (filtered) + outside_stats.json (coverage)."""
import csv, json, re, subprocess, sys, collections, pathlib, datetime as dt
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; D = H.parent / "001_data_crawling" / "data"
CUT = "2026-12-09T23:59:59Z"
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|integration-tests?)/|\.(test|spec)\.|_test\.|/testdata/|\.md$|\.snap$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml|go\.sum)$")
BOILER = re.compile(r"^(import |from |export \{|\}|\)|\]|//|#|/\*|\*|return;?$|else|try|catch|finally|\W+$)")
FIX = re.compile(r"^\W*(fix|bugfix|hotfix)\b|\bfix(es|ed)?\b", re.I)
BAD_B = re.compile(r"^\W*(revert|docs?|chore|ci|build|test|style|release|bump)\b|^\W*feat\b", re.I)
good = lambda l: len(l) >= 25 and not BOILER.match(l)
pop = {(r["repo"], int(r["pr_number"])): r for r in csv.DictReader(open(D / "population_prs.csv"))}
REPOS = sorted({r for r, _ in pop})
meta = {}
for repo in REPOS:
    for l in open(D / "raw/pr_links" / (repo.replace("/", "__") + ".jsonl")):
        j = json.loads(l)
        if j.get("mergedAt") and j["mergedAt"] <= CUT: meta[(repo, j["number"])] = j
# A side: added lines of population PRs, from the saved diffs
add_idx = collections.defaultdict(set); a_time = {}
for (repo, n), r in pop.items():
    f = D / "diffs" / f"{repo.replace('/', '__')}__{n}.json"
    d = json.load(open(f)); cur = None; a_time[(repo, n)] = r["merged_at"]
    for ln in (d.get("diff") or "").split("\n"):
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); cur = m.group(1) if m and not TEST.search(m.group(1)) else None
        elif cur and ln.startswith("+") and not ln.startswith("+++") and good(ln[1:].strip()): add_idx[(repo, cur, ln[1:].strip())].add(n)
print("A index", len(add_idx), file=sys.stderr)

def scan(repo):
    gd = D / "raw/repos" / (repo.replace("/", "_") + ".git")
    p = subprocess.Popen(["git", "-C", str(gd), "-c", "core.quotepath=off", "log", "--first-parent", "-m", "-p", "-U0", "--no-color", "--no-ext-diff", "--format=@@@%H\t%s"],
                         stdout=subprocess.PIPE, text=True, errors="replace", bufsize=1 << 20)
    st = collections.Counter(); out = []; pr = None; cur = None; rem = []; added = removed = 0; hits = collections.defaultdict(lambda: [0, set()])
    def flush():
        nonlocal pr
        if pr is None: return
        n = pr
        if (repo, n) in meta and (repo, n) not in pop:
            st["outside_scanned"] += 1
            for a, (c, fs) in hits.items():
                out.append((repo, a, n, c, sorted(fs), added, removed))
        pr = None
    for ln in p.stdout:
        if ln.startswith("@@@"):
            flush(); hits = collections.defaultdict(lambda: [0, set()]); added = removed = 0; cur = None; seen = set()
            sha, _, subj = ln[3:].rstrip("\n").partition("\t")
            m = re.search(r"\(#(\d+)\)\s*$", subj) or re.match(r"Merge pull request #(\d+)", subj)
            pr = int(m.group(1)) if m else None; st["commits"] += 1
            if pr: st["mapped"] += 1
            continue
        if pr is None: continue
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); cur = m.group(1).rstrip("\n") if m and not TEST.search(m.group(1)) else None
        elif cur and ln.startswith("+") and not ln.startswith("+++"): added += 1
        elif cur and ln.startswith("-") and not ln.startswith("---"):
            removed += 1; l = ln[1:].strip()
            if good(l):
                for A in add_idx.get((repo, cur, l), ()):
                    if A != pr and a_time[(repo, A)] < meta[(repo, pr)]["mergedAt"] if (repo, pr) in meta else False:
                        hits[A][0] += 1; hits[A][1].add(cur)
    flush(); p.wait(); st["merged_prs"] = sum(1 for k in meta if k[0] == repo); st["outside_prs"] = sum(1 for k in meta if k[0] == repo and k not in pop)
    print("done", repo, dict(st), file=sys.stderr); return repo, st, out
with ThreadPoolExecutor(5) as ex: res = list(ex.map(scan, REPOS))
stats = {r: dict(s) for r, s, _ in res}; json.dump(stats, open(H / "data" / "outside_stats.json", "w"), indent=1)
d = lambda s: dt.date.fromisoformat(s[:10]); rows = []; funnel = collections.Counter(); allrows = []
for repo, _, out in res:
    for _r, A, B, c, fs, add, rem in out:
        funnel["rewrite>=1"] += 1; ra = pop[(repo, A)]; mb = meta[(repo, B)]; tb = mb["title"] or ""
        allrows.append(dict(repo=repo, A=A, A_title=ra["pr_title"].strip(), A_merged=ra["merged_at"][:10], B=B, B_title=tb.strip(), B_merged=mb["mergedAt"][:10], rewrite_lines=c, B_added=add, B_removed=rem))
        if not FIX.search(ra["pr_title"]): continue
        funnel["A fix"] += 1
        if BAD_B.search(tb): continue
        funnel["B not feat/docs.."] += 1
        if add + rem > 300: continue
        funnel["B small"] += 1
        if not 0 <= (d(mb["mergedAt"]) - d(ra["merged_at"])).days <= 365: continue
        funnel["<=365d"] += 1
        rows.append(dict(repo=repo, A=A, A_title=ra["pr_title"].strip(), A_merged=ra["merged_at"][:10], B=B, B_title=tb.strip(), B_merged=mb["mergedAt"][:10],
            rewrite_lines=c, new_caller_hits=0, idents="", files=";".join(fs)[:200], title_hint=0, B_added=add, B_removed=rem, share=round(c / max(1, rem), 2), B_in_population=0))
with open(H / "data" / "outside_rewrite_pairs.csv", 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
rows.sort(key=lambda r: (-r["share"], -r["rewrite_lines"]))
with open(H / "data" / "outside_pairs_filtered_old.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(dict(funnel), len(rows), file=sys.stderr)
