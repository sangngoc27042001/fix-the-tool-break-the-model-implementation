"""Step 1, part 2 (local bare clones, read-only): forward line tracing.
For every B, take the non-test lines B added (at B's merge commit) and find the later first-parent commits that
changed or deleted them, up to min(B merge + 180 days, crawl cutoff). Uses `git blame --reverse --first-parent`:
for each line it gives the last commit where the line still exists; the next first-parent commit touching the file
is the one that changed or deleted it. (Forward direction of the SZZ line link; Sliwerski et al. 2005.)
  python3 02_trace_lines.py [--workers 8]
Writes data/raw/line_trace.jsonl: per B, per later commit: sha, date, subject, PR number, lines of B touched.
"""
import argparse, concurrent.futures as cf, csv, datetime as dt, json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
RAW = HERE / "data" / "raw"; RAW.mkdir(parents=True, exist_ok=True)
EVENTS = ROOT / "003_rq1_how_developers_generalize_patches" / "data" / "rq1_events.csv"
CUTOFF = dt.datetime(2026, 12, 9, 23, 59, 59, tzinfo=dt.timezone.utc)
MAXDAYS = 180

def git(repo, *a):
    return subprocess.run(["git", "-C", str(L.gitdir(repo)), "-c", "core.quotepath=off", *a], capture_output=True, text=True, errors="replace").stdout

def added_ranges(repo, sha):
    """{file: [(start, end)]} of added lines in B's merge commit (new-file numbering), non-test, non-generated"""
    out, cur = {}, None
    for ln in git(repo, "diff", "--no-ext-diff", "-U0", f"{sha}^1", sha).split("\n"):
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); f = m.group(1) if m else None
            cur = f if f and not L.TEST.search(f) and not L.GENERATED.search(f) else None
        elif cur and ln.startswith("@@"):
            m = re.search(r"\+(\d+)(?:,(\d+))? @@", ln); s, c = int(m.group(1)), int(m.group(2) or 1)
            if c: out.setdefault(cur, []).append((s, s + c - 1))
    return out

PRNUM = re.compile(r"\(#(\d+)\)\s*$|^Merge pull request #(\d+)")
def trace(e, sha, merged):
    repo = e["repo"]; end_date = min(merged + dt.timedelta(days=MAXDAYS), CUTOFF)
    end = git(repo, "rev-list", "--first-parent", "-1", f"--before={end_date.isoformat()}", "HEAD").strip()
    res = {"key": e["key"], "repo": repo, "B": int(e["B"]), "sha": sha, "end": end, "end_date": end_date.isoformat(), "files": 0, "lines": 0, "commits": []}
    if not end or end == sha: return res
    if subprocess.run(["git", "-C", str(L.gitdir(repo)), "merge-base", "--is-ancestor", sha, end]).returncode != 0:
        res["error"] = "B not an ancestor of end"; return res
    rng = added_ranges(repo, sha); touched = {}
    for f, rs in rng.items():
        res["files"] += 1; res["lines"] += sum(b - a + 1 for a, b in rs)
        args = ["blame", "--reverse", f"{sha}..{end}", "--first-parent", "-w", "--porcelain"]
        for a, b in rs: args += ["-L", f"{a},{b}"]
        out = git(repo, *args, "--", f); last = {}
        for ln in out.split("\n"):
            m = re.match(r"^([0-9a-f]{40}) \d+ \d+", ln)
            if m: last[m.group(1)] = last.get(m.group(1), 0) + 1
        for c, n in last.items():
            if c.startswith(end): continue
            nxt = git(repo, "rev-list", "--first-parent", "--reverse", f"{c}..{end}", "--", f).split("\n")[0].strip()
            if not nxt:   # file renamed/moved: take the next first-parent commit
                nxt = git(repo, "rev-list", "--first-parent", "--reverse", f"{c}..{end}").split("\n")[0].strip()
            if nxt: d = touched.setdefault(nxt, {"lines": 0, "files": set()}); d["lines"] += n; d["files"].add(f)
    for c, d in touched.items():
        date, subj = git(repo, "show", "-s", "--format=%cI\t%s", c).strip().split("\t", 1)
        m = PRNUM.search(subj); pr = int(m.group(1) or m.group(2)) if m else None
        res["commits"].append({"sha": c, "date": date, "subject": subj, "pr": pr, "lines_of_B": d["lines"], "files": sorted(d["files"])})
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--only"); a = ap.parse_args()
    tl = {json.loads(l)["key"]: json.loads(l) for l in open(RAW / "b_timelines.jsonl")} if (RAW / "b_timelines.jsonl").exists() else {}
    out = RAW / "line_trace.jsonl"; have = {json.loads(l)["key"] for l in open(out)} if out.exists() else set()
    evs = [e for e in csv.DictReader(open(EVENTS)) if e["key"] not in have and (not a.only or e["key"] == a.only)]
    meta = {(r["repo"], r["number"]): r["merged_at"] for r in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches" / "data" / "pr_metadata.csv"))}
    jobs = []
    for e in evs:
        node = (tl.get(e["key"]) or {}).get("node") or {}
        sha = (node.get("mergeCommit") or {}).get("oid") or L.commit_of(e["repo"], int(e["B"]))
        merged = meta.get((e["repo"], e["B"])) or node.get("mergedAt")
        if not sha or not merged: print("skip", e["key"], file=sys.stderr); continue
        jobs.append((e, sha, dt.datetime.fromisoformat(merged.replace("Z", "+00:00"))))
    print(f"{len(have)} cached, {len(jobs)} to trace")
    with open(out, "a") as f, cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(trace, *j): j[0]["key"] for j in jobs}
        for i, fu in enumerate(cf.as_completed(futs), 1):
            try: r = fu.result()
            except Exception as err: r = {"key": futs[fu], "error": repr(err)[:300], "commits": []}
            f.write(json.dumps(r) + "\n"); f.flush()
            if i % 50 == 0: print(f"  {i}/{len(jobs)}")

if __name__ == "__main__": main()
