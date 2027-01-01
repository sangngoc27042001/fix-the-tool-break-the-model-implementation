"""Step 5 smoke test: export G-, G+ and C+ snapshots (git archive) and patches for each case into the sandbox work folder.
  python3 05_reproduce/prepare_cases.py <pid> [<pid> ...]
Per case: ~/rq2-repro/cases/<pid>/{Gminus,Gplus,Cplus}/ (plain trees, no git), B.patch, C.patch, case.md."""
import csv, json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
W = pathlib.Path.home() / "rq2-repro" / "cases"
pairs = {f"{r['repo'].replace('/', '__')}__B{r['B']}__{r['C'].replace('#', '').replace(':', '_')}": r for r in csv.DictReader(open(RQ2 / "data/step2_pairs.csv"))}
tl = {json.loads(l)["key"]: json.loads(l) for l in open(RQ2 / "data/raw/b_timelines.jsonl")}
git = lambda repo, *a, **kw: subprocess.run(["git", "-C", str(L.gitdir(repo)), *a], capture_output=True, **kw)
def sha_of_pr(repo, n):
    s = L.commit_of(repo, n)
    if not s:
        s = subprocess.run(["gh", "pr", "view", str(n), "-R", repo, "--json", "mergeCommit", "-q", ".mergeCommit.oid"], capture_output=True, text=True).stdout.strip()
    return s
for pid in sys.argv[1:]:
    r = pairs[pid]; repo = r["repo"]; d = W / pid; d.mkdir(parents=True, exist_ok=True)
    b = (tl.get(r["key"], {}).get("node") or {}).get("mergeCommit", {}).get("oid") or sha_of_pr(repo, int(r["B"]))
    c = sha_of_pr(repo, int(r["C"].split("#")[1]))
    shas = {"Gminus": b + "^1", "Gplus": b, "Cplus": c}
    for name, s in shas.items():
        if not (d / name).exists():
            (d / name).mkdir(); arc = git(repo, "archive", "--format=tar", s)
            subprocess.run(["tar", "-x", "-C", str(d / name)], input=arc.stdout, check=True)
    (d / "B.patch").write_bytes(git(repo, "diff", "--no-ext-diff", f"{b}^1", b).stdout)
    (d / "C.patch").write_bytes(git(repo, "diff", "--no-ext-diff", f"{c}^1", c).stdout)
    cfiles = git(repo, "diff", "--name-only", f"{c}^1", c, text=True).stdout.split()
    tests = [f for f in cfiles if L.TEST.search(f) and not f.endswith((".md", ".snap", ".lock"))]
    bb = r["opus_label"] and r["opus_reason"] or r["review_broken_behavior"] or r["broken_behavior"]
    (d / "case.md").write_text(f"""# Case {pid}

- Repository: {repo}
- B (generalization PR): #{r['B']}, merge commit {b}. `Gminus/` = the code just before B (parent {b}^1), `Gplus/` = the code just after B.
- C (later fix): {r['C']} "{r['C_title']}", merge commit {c}. `Cplus/` = the code just after C.
- `B.patch` = B's full diff (Gminus -> Gplus). `C.patch` = C's full diff (C's parent -> Cplus).

## The regression (confirmed by review of the history)
Broken behaviour: {r['review_broken_behavior'] or r['broken_behavior']}

Reviewer evidence: {(r['opus_reason'] or r['review_reason'] or r['reason'])[:2500]}

## Test files C added or changed (candidates for the regression test)
{chr(10).join('- ' + t for t in tests) or '- (none detected)'}
""")
    print(pid, "ok", {k: v[:10] for k, v in shas.items()}, len(tests), "test files", subprocess.run(["du", "-sh", str(d)], capture_output=True, text=True).stdout.split()[0])
