"""Fetch author, merge time and size of every PR B and its best PR A from GitHub (read-only GraphQL via gh).
  python3 01_fetch_pr_metadata.py
Reads ../002_generalization_candidates/runs/2026-12-23_step3_deepseek/step3_final_labels.csv (866 PRs).
Writes data/pr_metadata.csv (repo, number, author, author_type, created_at, merged_at, additions, deletions, changed_files).
Resumable: PRs already in the output are skipped."""
import csv, json, pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent; LAB = H.parent / "002_generalization_candidates/runs/2026-12-23_step3_deepseek/step3_final_labels.csv"
OUT = H / "data/pr_metadata.csv"
F = ["repo", "number", "author", "author_type", "created_at", "merged_at", "additions", "deletions", "changed_files"]
want = set()
for r in csv.DictReader(open(LAB)):
    repo = r["key"].split("#")[0]; want.add((repo, int(r["key"].split("#B")[1]))); want.add((repo, int(r["best_A"])))
have = {(r["repo"], int(r["number"])) for r in csv.DictReader(open(OUT))} if OUT.exists() else set()
todo = sorted(want - have); print(f"{len(want)} PRs, {len(todo)} to fetch")
new = not OUT.exists(); f = open(OUT, "a", newline=""); w = csv.DictWriter(f, F)
if new: w.writeheader()
for i in range(0, len(todo), 40):
    chunk = todo[i:i + 40]; q = []
    for j, (repo, n) in enumerate(chunk):
        o, name = repo.split("/")
        q.append(f'p{j}: repository(owner:"{o}", name:"{name}") {{ pullRequest(number:{n}) {{ number author {{ login __typename }} createdAt mergedAt additions deletions changedFiles }} }}')
    res = json.loads(subprocess.run(["gh", "api", "graphql", "-f", "query={" + " ".join(q) + "}"], capture_output=True, text=True).stdout)
    for j, (repo, n) in enumerate(chunk):
        p = ((res.get("data") or {}).get(f"p{j}") or {}).get("pullRequest")
        if not p: print("missing", repo, n); continue
        a = p.get("author") or {}
        w.writerow(dict(repo=repo, number=n, author=a.get("login", "ghost"), author_type=a.get("__typename", "Ghost"), created_at=p["createdAt"], merged_at=p["mergedAt"],
                        additions=p["additions"], deletions=p["deletions"], changed_files=p["changedFiles"]))
    f.flush(); print(f"  {min(i + 40, len(todo))}/{len(todo)}")
