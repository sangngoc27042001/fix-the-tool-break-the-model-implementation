"""Step 2: build one input.md per candidate pair (B, C) for the opencode classifier.
  python3 02_classify/build_inputs.py --pairs 02_classify/pilot/pairs.csv --out 02_classify/pilot/work
B side: the Step 2/3 input file of B (B, A, B's diff; from 002). C side: C's title, body, linked issues (GitHub, read-only),
C's diff (non-test, non-generated files; B's files first), the link signals.
"""
import argparse, csv, json, pathlib, re, subprocess, sys, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; RQ2 = HERE.parent; ROOT = RQ2.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
B_INPUTS = ROOT / "002_generalization_candidates" / "runs" / "2026-12-22_step2_inputs" / "inputs"
C_BUDGET = 30000
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
PRQ = """query($o:String!,$n:String!,$num:Int!) { repository(owner:$o,name:$n) {
  pullRequest(number:$num) { number title body mergedAt mergeCommit { oid } closingIssuesReferences(first:5) { nodes { number title body } } }
  issue(number:$num) { number title body createdAt state } } }"""

def gql(var):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": PRQ, "variables": var}).encode(),
                                 {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120)).get("data", {}).get("repository") or {}

def git(repo, *a):
    return subprocess.run(["git", "-C", str(L.gitdir(repo)), "-c", "core.quotepath=off", *a], capture_output=True, text=True, errors="replace").stdout

def cut(s, n): return s if len(s) <= n else s[:n] + f"\n...[cut {len(s) - n} chars]"

def build(p, tl):
    repo, B = p["repo"], int(p["B"]); o, n = repo.split("/")
    if p["C"].startswith("commit:"): kind, num = "commit", 0
    else: kind, num = p["C"].split("#"); num = int(num)
    btxt = (B_INPUTS / f"{repo.replace('/', '__')}__B{B}.txt").read_text()
    out = [f"# Candidate pair\n\nREPO: {repo}\nCLONE (bare git repository, read-only): {L.gitdir(repo)}\n"
           f"LINK: C = {p['C']}, found by signals [{p['signals']}], {p['days']} days after B's merge. {p['notes']}\n",
           "# Part 1. B (the generalization PR) and A (the earlier fix it generalizes)\n", btxt, "\n# Part 2. C (the later change)\n"]
    if kind == "commit":
        c = p["C"].split(":")[1]; sha = git(repo, "rev-parse", c).strip()
        out.append(f"COMMIT C: {sha[:12]}\n{git(repo, 'show', '-s', '--format=%cI%n%B', sha)}\n")
        text, dropped = L.relevant_diff(git(repo, "diff", "--no-ext-diff", "-U5", f"{sha}^1", sha))
        out.append(f"DIFF C:\n{cut(text, C_BUDGET)}\n"); return "\n".join(out)
    d = gql({"o": o, "n": n, "num": num})
    if kind == "PR":
        pr = d.get("pullRequest") or {}; sha = (pr.get("mergeCommit") or {}).get("oid") or L.commit_of(repo, num)
        out.append(f"PR C: #{num}  merged {(pr.get('mergedAt') or '')[:10]}  merge commit {(sha or '')[:12]}\nTITLE C: {pr.get('title')}\nBODY C:\n{cut(L.clean_body(pr.get('body')), 6000)}\n")
        for i in (pr.get("closingIssuesReferences") or {}).get("nodes", []):
            out.append(f"ISSUE closed by C: #{i['number']} {i['title']}\n{cut(L.clean_body(i.get('body')), 4000)}\n")
        via = re.search(r"via_issue=(\d+)", p.get("notes") or "")
        if via:
            iss = gql({"o": o, "n": n, "num": int(via.group(1))}).get("issue") or {}
            out.append(f"ISSUE that links B and C: #{iss.get('number')} {iss.get('title')}\n{cut(L.clean_body(iss.get('body')), 4000)}\n")
        if sha:
            bfiles = set(L.files_of(git(repo, "diff", "--no-ext-diff", f"{tl[p['key']]}^1", tl[p["key"]])))
            diff = git(repo, "diff", "--no-ext-diff", "-U5", f"{sha}^1", sha)
            text, dropped = L.relevant_diff(diff, {f: set() for f in bfiles})
            out.append(f"DIFF C (non-test files; files B also changed first; {len(dropped)} test/generated/whitespace-only files omitted):\n{cut(text, C_BUDGET)}\n")
            tests = [f for f in re.findall(r"^diff --git a/\S+ b/(\S+)", diff, re.M) if L.TEST.search(f)]
            if tests: out.append("TEST FILES changed by C (not shown): " + ", ".join(tests[:20]) + "\n")
        else: out.append("(merge commit of C not found in the clone)\n")
    else:
        iss = d.get("issue") or {}
        out.append(f"ISSUE C (no closing PR found): #{num} opened {(iss.get('createdAt') or '')[:10]} state {iss.get('state')}\nTITLE: {iss.get('title')}\nBODY:\n{cut(L.clean_body(iss.get('body')), 8000)}\n")
    return "\n".join(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--pairs", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    tl = {}
    for l in open(RQ2 / "data" / "raw" / "b_timelines.jsonl"):
        j = json.loads(l); tl[j["key"]] = ((j["node"] or {}).get("mergeCommit") or {}).get("oid")
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for p in csv.DictReader(open(a.pairs)):
        pid = f"{p['repo'].replace('/', '__')}__B{p['B']}__{p['C'].replace('#', '').replace(':', '_')}"
        d = out / pid; d.mkdir(exist_ok=True); txt = build(p, tl); (d / "input.md").write_text(txt)
        print(pid, len(txt))
