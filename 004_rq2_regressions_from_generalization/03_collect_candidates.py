"""Step 1, part 3 (offline): merge the four signals into candidate corrections C for every generalization PR B.
  python3 03_collect_candidates.py
Signals (plan.md, Step 1):
  a  revert      a later commit reverts B (git_reverts.jsonl, or a candidate titled "Revert" that names B)
  b  xref        a later merged PR, or an issue opened after B (and the PRs that closed it), cross-references B;
                 or a later commit on the default branch references B
  c  trace       a later fix PR changes or deletes lines B added (02_trace_lines.py); fix = title matches FIX
                 or the PR closes an issue
  d  reopen      an issue B closed is reopened after B's merge
Only events after B's merge and on or before the crawl cutoff count; days = C date - B merge date.
Writes data/candidates.csv (one row per B x C) and results/step1_counts.md.
"""
import csv, collections, datetime as dt, json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
RAW = HERE / "data" / "raw"; OUT = HERE / "data"; RES = HERE / "results"; RES.mkdir(exist_ok=True)
CRAWL = ROOT / "001_data_crawling" / "data"
RQ1 = ROOT / "003_rq1_how_developers_generalize_patches" / "data"
CUTOFF = dt.datetime(2026, 12, 9, 23, 59, 59, tzinfo=dt.timezone.utc)
WINDOWS = (30, 90, 180)
FIX = re.compile(r"\b(fix|fixes|fixed|fixing|bug|bugs|regress\w*|revert\w*|broke|broken|break(?:s|ing)?|restore\w*|crash\w*|hotfix|incorrect\w*|wrong)\b", re.I)
RELEASE = re.compile(r"^\s*(release|changelog|chore\(release\)|chore: release|bump version|version bump|v?\d+\.\d+\.\d+\b)|changelog for v?\d|release notes", re.I)   # release/changelog PRs list every merged PR
PRNUM = re.compile(r"\(#(\d+)\)\s*$|^Merge pull request #(\d+)")
T = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None

evs = list(csv.DictReader(open(RQ1 / "rq1_events.csv")))
meta = {(r["repo"], int(r["number"])): r for r in csv.DictReader(open(RQ1 / "pr_metadata.csv"))}
pop = {(r["repo"], int(r["pr_number"])): r for r in csv.DictReader(open(CRAWL / "population_prs.csv"))}
tl = {json.loads(l)["key"]: json.loads(l) for l in open(RAW / "b_timelines.jsonl")}
issues = {json.loads(l)["key"]: json.loads(l) for l in open(RAW / "ref_issues.jsonl")} if (RAW / "ref_issues.jsonl").exists() else {}
trace = {json.loads(l)["key"]: json.loads(l) for l in open(RAW / "line_trace.jsonl")}
popissues = {}
for l in open(CRAWL / "raw" / "timelines" / "issues.jsonl"):
    j = json.loads(l); popissues[j["key"]] = j
reverts = [json.loads(l) for l in open(CRAWL / "git_reverts.jsonl")]
_fp = {}
def pr_of_commit(repo, oid, headline):
    m = PRNUM.search(headline or "")
    if m: return int(m.group(1) or m.group(2))
    if repo not in _fp:
        L.commit_of(repo, 1); _fp[repo] = {v: k for k, v in L._map[repo].items()}
    return _fp[repo].get(oid)

rows = []; per_b = {}; dropped_release = set()
for e in evs:
    repo, B, A = e["repo"], int(e["B"]), int(e["A"]); node = (tl.get(e["key"]) or {}).get("node") or {}
    merged = T((meta.get((repo, B)) or {}).get("merged_at") or node.get("mergedAt"))
    sha = (node.get("mergeCommit") or {}).get("oid") or L.commit_of(repo, B)
    closing = {n["number"] for n in (node.get("closingIssuesReferences") or {}).get("nodes", [])}
    if (repo, B) in pop: closing |= {int(x) for x in re.findall(r"\d+", pop[(repo, B)]["issues"] or "")}
    per_b[e["key"]] = dict(key=e["key"], repo=repo, B=B, merged=merged, age=(CUTOFF - merged).days)
    cands = {}   # C id -> dict
    def add(cid, signal, date, title, **kw):
        if date is None or not (merged < date <= CUTOFF): return
        if cid in (f"PR#{B}", f"PR#{A}"): return
        if RELEASE.search(title or ""): dropped_release.add((e["key"], cid)); return
        c = cands.setdefault(cid, dict(key=e["key"], repo=repo, B=B, C=cid, title=title, date=date, signals=set(), notes=[]))
        c["signals"].add(signal); c["date"] = min(c["date"], date); c["title"] = c["title"] or title
        for k, v in kw.items():
            if v: c["notes"].append(f"{k}={v}")
    # a: reverts
    for r in reverts:
        if r["repo"] == repo and (B in r["reverted_pr_nums"] or (sha and sha in r["reverted_shas"])):
            m = PRNUM.search(r["title"]); add(f"PR#{m.group(1) or m.group(2)}" if m else f"commit:{r['sha'][:12]}", "a_revert", T(r["date"]), r["title"])
    # b: cross-references and referencing commits
    for ev in (node.get("timelineItems") or {}).get("nodes", []):
        if ev["__typename"] == "CrossReferencedEvent":
            s = ev.get("source") or {}
            if (s.get("repository") or {}).get("nameWithOwner") != repo: continue
            if s["__typename"] == "PullRequest" and s.get("mergedAt"):
                if T(ev["createdAt"]) > merged: add(f"PR#{s['number']}", "b_xref_pr", T(s["mergedAt"]), s["title"])
            elif s["__typename"] == "Issue" and s["number"] not in closing and T(s["createdAt"]) > merged:
                iss = (issues.get(f"{repo}#{s['number']}") or {}).get("node") or {}
                closers = [(p["number"], p["title"], p.get("mergedAt")) for p in (iss.get("closedByPullRequestsReferences") or {}).get("nodes", [])]
                for t in (iss.get("timelineItems") or {}).get("nodes", []):
                    cl = t.get("closer") or {}
                    if t["__typename"] == "ClosedEvent" and cl.get("__typename") == "PullRequest": closers.append((cl["number"], cl["title"], cl.get("mergedAt")))
                    if t["__typename"] == "ClosedEvent" and cl.get("__typename") == "Commit":
                        n = pr_of_commit(repo, cl["oid"], cl.get("messageHeadline"))
                        if n: closers.append((n, cl.get("messageHeadline"), t["createdAt"]))
                closers = [c for c in closers if c[2]]
                for n, ti, md in closers: add(f"PR#{n}", "b_xref_issue", T(md), ti, via_issue=s["number"])
                if not closers: add(f"issue#{s['number']}", "b_xref_issue", T(s["createdAt"]), s["title"], state=iss.get("state"))
        elif ev["__typename"] == "ReferencedEvent":
            c = ev.get("commit") or {}
            if (ev.get("commitRepository") or {}).get("nameWithOwner") != repo or not c: continue
            n = pr_of_commit(repo, c["oid"], c.get("messageHeadline"))
            if n: add(f"PR#{n}", "b_ref_commit", T(c["committedDate"]), c.get("messageHeadline"))
    # c: forward line tracing, fix PRs only
    for c in (trace.get(e["key"]) or {}).get("commits", []):
        if not c.get("pr"): continue
        is_fix = bool(FIX.search(c["subject"])) or (repo, c["pr"]) in pop
        if is_fix: add(f"PR#{c['pr']}", "c_trace", T(c["date"]), c["subject"], lines_of_B=c["lines_of_B"])
    # d: reopened closing issues
    for n in closing:
        j = popissues.get(f"{repo}#{n}") or {}
        for t in ((j.get("node") or {}).get("timelineItems") or {}).get("nodes", []):
            if t["__typename"] == "ReopenedEvent": add(f"issue#{n}", "d_reopen", T(t["createdAt"]), "(reopened issue closed by B)")
    # a, again: candidates titled "Revert" that name B
    for c in cands.values():
        if re.match(r"\s*revert", c["title"] or "", re.I) and (f"#{B}" in c["title"] or (sha and sha[:7] in c["title"])): c["signals"].add("a_revert")
    for c in cands.values():
        c["days"] = (c["date"] - merged).days; c["signals"] = "+".join(sorted(c["signals"])); c["notes"] = "; ".join(c["notes"]); c["date"] = c["date"].isoformat()
        rows.append(c)

with open(OUT / "candidates.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["key", "repo", "B", "C", "signals", "date", "days", "title", "notes"]); w.writeheader()
    for r in sorted(rows, key=lambda r: (r["key"], r["days"])): w.writerow(r)

# counts
sig = lambda r, s: s in r["signals"]
lines = ["# Step 1 counts: candidate corrections", "",
         f"Crawl cutoff {CUTOFF.date()}. {len(evs)} generalization PRs B. A candidate is one (B, C) pair; C is a later PR, or an issue with no closing PR.", ""]
lines += ["## By window", "", "| Window | Eligible B (full window before cutoff) | Candidate pairs | B with ≥1 candidate | Share of eligible B |", "|---|---|---|---|---|"]
for w_ in WINDOWS:
    el = {k for k, b in per_b.items() if b["age"] >= w_}
    rr = [r for r in rows if r["days"] <= w_ and r["key"] in el]; bs = {r["key"] for r in rr}
    lines.append(f"| {w_} days | {len(el)} | {len(rr)} | {len(bs)} | {100*len(bs)/max(1,len(el)):.1f}% |")
lines += ["", "## By signal (90-day window, eligible B only)", "", "| Signal | Candidate pairs | B with ≥1 | Pairs found only by this signal |", "|---|---|---|---|"]
el90 = {k for k, b in per_b.items() if b["age"] >= 90}; r90 = [r for r in rows if r["days"] <= 90 and r["key"] in el90]
for s in ("a_revert", "b_xref_pr", "b_xref_issue", "b_ref_commit", "c_trace", "d_reopen"):
    rr = [r for r in r90 if sig(r, s)]
    lines.append(f"| {s} | {len(rr)} | {len({r['key'] for r in rr})} | {sum(1 for r in rr if r['signals'] == s)} |")
cnt = collections.Counter(len([r for r in r90 if r["key"] == k]) for k in el90)
lines += ["", "## Candidates per eligible B (90 days)", "", "| Candidates | B |", "|---|---|"] + [f"| {n} | {cnt[n]} |" for n in sorted(cnt)]
lines += ["", "## All B, any time up to the cutoff (no window, no eligibility rule)", "",
          f"Release/changelog PRs dropped by title: {len(dropped_release)} pairs. "
          f"{len(rows)} candidate pairs over {len({r['key'] for r in rows})} B; within 180 days: {sum(r['days'] <= 180 for r in rows)}."]
(RES / "step1_counts.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
