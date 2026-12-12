#!/usr/bin/env python3
"""D6-v2 analysis: census distributions, review-thread retention by merge year,
bot share per repo, and the within-PR carrier vs non-carrier file comparison.
Prints a report; writes no prose files.
"""
import json, pathlib, collections, statistics, sys, math

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data" / "review_attention"

BOT_SUFFIX = ("[bot]",)
# Hand-classified from the actual top review authors in the recent-window pull
# (scripts/review_attention_botshare.py), not guessed: several of these carry no
# "-bot" marker in the login at all. `chatgpt-codex-connector` is the clearest
# case -- it produces 30 of the 31 reviews in codex's 600 most recent merged PRs.
BOT_NAMES = {
    "chatgpt-codex-connector", "gemini-code-assist", "qwen-code-review-bot",
    "all-hands-bot", "qwen-code-dev-bot", "kilo-code-bot", "github-actions",
    "dependabot", "renovate", "coderabbitai", "codecov", "sourcery-ai",
    "copilot-pull-request-reviewer", "copilot", "cursor", "cursoragent",
    "greptile-apps", "devin-ai-integration", "claude", "codex", "openhands-agent",
    "roomote", "ellipsis-dev", "vercel", "netlify", "changeset-bot",
    "socket-security", "qodo-merge-pro", "pr-agent", "sweep-ai", "graphite-app",
    "trunk-io", "gitauto-ai", "codiumai-pr-agent-free", "sentry-io",
}


def is_bot(login):
    if not login:
        return True  # ghost / deleted account: cannot be attributed to a human
    l = login.lower()
    return l.endswith(BOT_SUFFIX) or l in BOT_NAMES or l.endswith("-bot") or l.endswith("_bot")


def pct(a, b):
    return f"{100.0*a/b:.1f}%" if b else "n/a"


def med(xs):
    return statistics.median(xs) if xs else float("nan")


# ---------- census ----------
census = collections.defaultdict(list)
for f in sorted((D / "census").glob("*.jsonl")):
    for line in f.open():
        j = json.loads(line)
        census[j["_repo"]].append(j)

print("=" * 100)
print("TABLE 1  merged-PR census, 12 repos")
print("=" * 100)
print(f"{'repo':30s} {'mergedPRs':>9s} {'rev=0':>7s} {'thr=0':>7s} {'medRev':>6s} "
      f"{'medThr':>6s} {'medChurn':>8s} {'medFiles':>8s} {'APPROVED':>8s}")
tot = 0
for repo, prs in sorted(census.items(), key=lambda kv: -len(kv[1])):
    n = len(prs); tot += n
    rev0 = sum(1 for p in prs if p["reviews"]["totalCount"] == 0)
    thr0 = sum(1 for p in prs if p["reviewThreads"]["totalCount"] == 0)
    print(f"{repo:30s} {n:9d} {pct(rev0,n):>7s} {pct(thr0,n):>7s} "
          f"{med([p['reviews']['totalCount'] for p in prs]):6.0f} "
          f"{med([p['reviewThreads']['totalCount'] for p in prs]):6.0f} "
          f"{med([p['additions']+p['deletions'] for p in prs]):8.0f} "
          f"{med([p['changedFiles'] for p in prs]):8.0f} "
          f"{pct(sum(1 for p in prs if p['reviewDecision']=='APPROVED'),n):>8s}")
print(f"{'TOTAL':30s} {tot:9d}")

# ---------- retention by merge year ----------
print()
print("=" * 100)
print("TABLE 2  review-thread retention by merge year (tests whether GitHub keeps old threads)")
print("=" * 100)
yr = collections.defaultdict(list)
for prs in census.values():
    for p in prs:
        if p["mergedAt"]:
            yr[p["mergedAt"][:4]].append(p)
print(f"{'year':6s} {'mergedPRs':>9s} {'PRs with >=1 thread':>20s} {'PRs with >=1 review':>20s} {'medThr|thr>0':>13s}")
for y in sorted(yr):
    prs = yr[y]; n = len(prs)
    t = sum(1 for p in prs if p["reviewThreads"]["totalCount"] > 0)
    r = sum(1 for p in prs if p["reviews"]["totalCount"] > 0)
    nz = [p["reviewThreads"]["totalCount"] for p in prs if p["reviewThreads"]["totalCount"] > 0]
    print(f"{y:6s} {n:9d} {pct(t,n):>20s} {pct(r,n):>20s} {med(nz):13.0f}")

# ---------- carriers ----------
cf = D / "carriers" / "carrier_commits.jsonl"
if not cf.exists():
    print("\n(no carrier file yet)"); sys.exit()
carr = [json.loads(l) for l in cf.open()]
print()
print("=" * 100)
print("TABLE 3  behaviour-carrier commits and the PRs that carried them")
print("=" * 100)
by = collections.defaultdict(lambda: collections.defaultdict(set))
ncommit = collections.Counter()
for r in carr:
    ncommit[(r["repo"], r["kind"])] += 1
    if r["pr"]:
        by[r["repo"]][r["kind"]].add(r["pr"])
allrepos = sorted(set(r["repo"] for r in carr))
print(f"{'repo':30s} {'identity':>18s} {'shared':>14s} {'other':>12s} {'mixed':>10s} {'anyPR':>7s}")
for repo in allrepos:
    cells = []
    for k in ("identity", "shared", "other", "mixed"):
        cells.append(f"{ncommit[(repo,k)]}c/{len(by[repo][k])}pr")
    anypr = len(set().union(*by[repo].values())) if by[repo] else 0
    print(f"{repo:30s} {cells[0]:>18s} {cells[1]:>14s} {cells[2]:>12s} {cells[3]:>10s} {anypr:7d}")
carrier_prs = {(repo, pr) for repo in by for k in by[repo] for pr in by[repo][k]}
# The census above may be partial (it is resumable); the T1 denominator is the
# full 12-repo merged-PR count from the local crawl, which is what the share
# must be taken against.
T1_MERGED = 83499
print(f"\ndistinct carrier PRs across all repos: {len(carrier_prs)}")
print(f"as a share of the full 12-repo T1 denominator ({T1_MERGED}): "
      f"{pct(len(carrier_prs), T1_MERGED)}")
print(f"(census rows actually on disk so far: {tot} -- the census is resumable "
      f"and need not be complete for this share)")

# task files
(D / "tasks").mkdir(exist_ok=True)
with (D / "tasks" / "carrier_prs.jsonl").open("w") as fh:
    for repo, pr in sorted(carrier_prs):
        fh.write(json.dumps({"repo": repo, "pr": pr}) + "\n")

import random
random.seed(20261211)
with (D / "tasks" / "sample_prs.jsonl").open("w") as fh:
    k = 0
    for repo, prs in census.items():
        pool = [p["number"] for p in prs if (repo, p["number"]) not in carrier_prs]
        for n_ in random.sample(pool, min(250, len(pool))):
            fh.write(json.dumps({"repo": repo, "pr": n_}) + "\n"); k += 1
print(f"wrote tasks: {len(carrier_prs)} carrier PRs + {k} sampled non-carrier PRs")

# ---------- detail: bot share + within-PR ----------
det_files = list((D / "detail").glob("*.jsonl")) if (D / "detail").exists() else []
if not det_files:
    print("\n(no detail file yet)"); sys.exit()
det = {}
for f in det_files:
    for line in f.open():
        j = json.loads(line)
        j["_src"] = "carrier" if f.name.startswith("carrier") else "sample"
        if not j.get("mergedAt"):
            continue                      # sampled numbers include issues and closed PRs
        key = (j["_repo"], j["number"])
        if key in det and det[key]["_src"] == "carrier":
            continue
        det[key] = j
n_car = sum(1 for j in det.values() if j["_src"] == "carrier")
n_sam = sum(1 for j in det.values() if j["_src"] == "sample")
print(f"\ndetail loaded: {n_car} carrier PRs + {n_sam} merged PRs from the uniform sample")
print()
print("=" * 100)
print(f"TABLE 4  who does the reviewing ({len(det)} PRs with full detail)")
print("=" * 100)
print(f"{'repo':30s} {'PRs':>6s} {'reviews':>8s} {'botReviews':>11s} {'botShare':>9s} "
      f"{'threads':>8s} {'botThreads':>11s} {'botThrShare':>12s}")
agg = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for (repo, _), j in det.items():
    if j["_src"] != "carrier":
        continue
    a = agg[repo]; a[0] += 1
    for rv in j["reviews"]["nodes"]:
        a[1] += 1
        if is_bot((rv.get("author") or {}).get("login")): a[2] += 1
    for th in j["reviewThreads"]["nodes"]:
        a[3] += 1
        cs = th["comments"]["nodes"]
        if cs and is_bot((cs[0].get("author") or {}).get("login")): a[4] += 1
for repo, a in sorted(agg.items(), key=lambda kv: -kv[1][1]):
    print(f"{repo:30s} {a[0]:6d} {a[1]:8d} {a[2]:11d} {pct(a[2],a[1]):>9s} "
          f"{a[3]:8d} {a[4]:11d} {pct(a[4],a[3]):>12s}")
T = [sum(a[i] for a in agg.values()) for i in range(5)]
print(f"{'POOLED':30s} {T[0]:6d} {T[1]:8d} {T[2]:11d} {pct(T[2],T[1]):>9s} "
      f"{T[3]:8d} {T[4]:11d} {pct(T[4],T[3]):>12s}")

# within-PR: carrier file vs non-carrier file, human threads only
CARRIER_PREFIX = collections.defaultdict(list)
for r in carr:
    CARRIER_PREFIX[r["repo"]].append((r["carrier_path"], r["kind"]))
for repo in CARRIER_PREFIX:
    CARRIER_PREFIX[repo] = sorted(set(CARRIER_PREFIX[repo]))


def carrier_kind(repo, path):
    best = None
    for pre, kind in CARRIER_PREFIX.get(repo, []):
        if path == pre or path.startswith(pre.rstrip("/") + "/"):
            if best is None or len(pre) > best[0]:
                best = (len(pre), kind)
    return best[1] if best else None


print()
print("=" * 100)
print("TABLE 5  within-PR: does a carrier file draw a human review thread as often as")
print("         an ordinary file in the SAME pull request?")
print("=" * 100)
a_ = b_ = c_ = d_ = 0      # carrier commented/not, noncarrier commented/not
disc_pos = disc_neg = 0    # McNemar-style discordant PRs
usable = 0
for (repo, num), j in det.items():
    if j["files"]["totalCount"] > 100:
        continue                      # truncated file list: cannot classify the PR
    files = [f["path"] for f in j["files"]["nodes"]]
    ck = {f: carrier_kind(repo, f) for f in files}
    carrier_files = [f for f in files if ck[f]]
    other_files = [f for f in files if not ck[f]]
    if not carrier_files or not other_files:
        continue                      # within-PR contrast needs both arms
    usable += 1
    hot = set()
    for th in j["reviewThreads"]["nodes"]:
        cs = th["comments"]["nodes"]
        if cs and not is_bot((cs[0].get("author") or {}).get("login")) and th["path"]:
            hot.add(th["path"])
    ca = sum(1 for f in carrier_files if f in hot)
    oa = sum(1 for f in other_files if f in hot)
    a_ += ca; b_ += len(carrier_files) - ca
    c_ += oa; d_ += len(other_files) - oa
    cr = ca / len(carrier_files); orr = oa / len(other_files)
    if cr > orr: disc_pos += 1
    elif cr < orr: disc_neg += 1
print(f"PRs with full file list AND both a carrier file and an ordinary file: {usable}")
print(f"carrier files:      {a_+b_:6d}, of which {a_} drew a human thread  ({pct(a_,a_+b_)})")
print(f"ordinary files:     {c_+d_:6d}, of which {c_} drew a human thread  ({pct(c_,c_+d_)})")
if a_ and b_ and c_ and d_:
    orv = (a_ / b_) / (c_ / d_)
    se = math.sqrt(1/a_ + 1/b_ + 1/c_ + 1/d_)
    print(f"odds ratio (carrier vs ordinary, pooled) = {orv:.2f}  "
          f"95% CI [{math.exp(math.log(orv)-1.96*se):.2f}, {math.exp(math.log(orv)+1.96*se):.2f}]")
print(f"PR-level sign test: carrier rate higher in {disc_pos} PRs, lower in {disc_neg} PRs")
if disc_pos + disc_neg:
    n_, k_ = disc_pos + disc_neg, min(disc_pos, disc_neg)
    p = 2 * sum(math.comb(n_, i) for i in range(k_ + 1)) / 2 ** n_
    print(f"  two-sided sign-test p = {min(1.0,p):.4f}  (n={n_} discordant PRs)")

# blast-radius gradient inside the carrier class
print()
print("=" * 100)
print("TABLE 6  inside the carrier class: identity-forked vs shared carriers")
print("=" * 100)
g = collections.defaultdict(lambda: [0, 0, 0, 0, 0])  # files, commented, PRs, reviews, churn list
seen = collections.defaultdict(set)
for (repo, num), j in det.items():
    if j["files"]["totalCount"] > 100:
        continue
    hot = set()
    for th in j["reviewThreads"]["nodes"]:
        cs = th["comments"]["nodes"]
        if cs and not is_bot((cs[0].get("author") or {}).get("login")) and th["path"]:
            hot.add(th["path"])
    kinds = set()
    for f in j["files"]["nodes"]:
        k = carrier_kind(repo, f["path"])
        if not k:
            continue
        kinds.add(k)
        g[k][0] += 1
        if f["path"] in hot:
            g[k][1] += 1
    for k in kinds:
        seen[k].add((repo, num))
        g[k][3] += sum(1 for rv in j["reviews"]["nodes"]
                       if not is_bot((rv.get("author") or {}).get("login")))
print(f"{'carrier kind':14s} {'PRs':>6s} {'files':>7s} {'filesWithThread':>16s} {'rate':>7s} {'medHumanReviews/PR':>19s}")
for k in ("identity", "shared", "mixed", "other"):
    if not g[k][0]:
        continue
    prs_k = seen[k]
    hr = [sum(1 for rv in det[p]["reviews"]["nodes"]
              if not is_bot((rv.get("author") or {}).get("login"))) for p in prs_k]
    print(f"{k:14s} {len(prs_k):6d} {g[k][0]:7d} {g[k][1]:16d} {pct(g[k][1],g[k][0]):>7s} {med(hr):19.1f}")


# ---------------------------------------------------------------- #
# The pooled odds ratio above ignores PR clustering and the sign test is biased
# when the two arms have very different sizes inside a PR. The estimator that
# matches the within-PR design is a PR-stratified (Mantel-Haenszel) odds ratio,
# which is the closed form of conditional logistic regression with PR strata.
# ---------------------------------------------------------------- #
def mh(strata):
    """strata: list of (a,b,c,d) = carrier commented/not, ordinary commented/not."""
    num = den = 0.0
    R = S = 0.0
    PR_ = PQ_PR = QS_ = 0.0
    used = 0
    for a, b, c, d in strata:
        n = a + b + c + d
        if n == 0 or (a + c) == 0 or (b + d) == 0:
            continue                      # uninformative stratum
        used += 1
        num += a * d / n
        den += b * c / n
        Ri, Si = a * d / n, b * c / n
        R += Ri; S += Si
        P, Q = (a + d) / n, (b + c) / n
        PR_ += P * Ri; PQ_PR += P * Si + Q * Ri; QS_ += Q * Si
    if den == 0 or num == 0:
        return None
    orv = num / den
    var = PR_ / (2 * R * R) + PQ_PR / (2 * R * S) + QS_ / (2 * S * S)
    se = math.sqrt(var)
    return orv, math.exp(math.log(orv) - 1.96 * se), math.exp(math.log(orv) + 1.96 * se), used


def arms(repo_filter=None):
    out = []
    for (repo, num), j in det.items():
        if repo_filter and repo != repo_filter:
            continue
        if j["files"]["totalCount"] > 100:
            continue
        files = [f["path"] for f in j["files"]["nodes"]]
        ck = {f: carrier_kind(repo, f) for f in files}
        cfs = [f for f in files if ck[f]]
        ofs = [f for f in files if not ck[f]]
        if not cfs or not ofs:
            continue
        hot = set()
        for th in j["reviewThreads"]["nodes"]:
            cs = th["comments"]["nodes"]
            if cs and not is_bot((cs[0].get("author") or {}).get("login")) and th["path"]:
                hot.add(th["path"])
        ca = sum(1 for f in cfs if f in hot)
        oa = sum(1 for f in ofs if f in hot)
        out.append((repo, ca, len(cfs) - ca, oa, len(ofs) - oa))
    return out


print()
print("=" * 100)
print("TABLE 7  the estimator the within-PR design actually calls for:")
print("         PR-stratified (Mantel-Haenszel) odds of a carrier file drawing a human thread")
print("=" * 100)
A = arms()
r = mh([(a, b, c, d) for _, a, b, c, d in A])
if r:
    print(f"ALL REPOS pooled over strata: OR={r[0]:.2f}  95% CI [{r[1]:.2f}, {r[2]:.2f}]  "
          f"(informative PRs={r[3]})")
print()
print(f"{'repo':30s} {'PRs':>5s} {'informative':>12s} {'MH odds ratio':>26s}")
for repo in sorted(set(x[0] for x in A)):
    sub = [(a, b, c, d) for rp, a, b, c, d in A if rp == repo]
    rr = mh(sub)
    cell = f"{rr[0]:.2f} [{rr[1]:.2f}, {rr[2]:.2f}]" if rr else "not estimable"
    inf = rr[3] if rr else 0
    print(f"{repo:30s} {len(sub):5d} {inf:12d} {cell:>26s}")

print()
print("=" * 100)
print("TABLE 8  the blast-radius gradient INSIDE the carrier class, computed within repo")
print("         (identity-forked carrier = reaches one model family;")
print("          shared carrier = reaches every session)")
print("=" * 100)
print(f"{'repo':30s} {'identity files':>16s} {'ident. w/thread':>16s} {'shared files':>14s} {'shared w/thread':>16s}")
rows8 = collections.defaultdict(lambda: [0, 0, 0, 0])
for (repo, num), j in det.items():
    if j["files"]["totalCount"] > 100:
        continue
    hot = set()
    for th in j["reviewThreads"]["nodes"]:
        cs = th["comments"]["nodes"]
        if cs and not is_bot((cs[0].get("author") or {}).get("login")) and th["path"]:
            hot.add(th["path"])
    for f in j["files"]["nodes"]:
        k = carrier_kind(repo, f["path"])
        if k == "identity":
            rows8[repo][0] += 1; rows8[repo][1] += f["path"] in hot
        elif k == "shared":
            rows8[repo][2] += 1; rows8[repo][3] += f["path"] in hot
for repo, v in sorted(rows8.items()):
    if v[0] and v[2]:
        print(f"{repo:30s} {v[0]:16d} {pct(v[1],v[0]):>16s} {v[2]:14d} {pct(v[3],v[2]):>16s}")
print("(repos with only one of the two arms omitted: the comparison is only")
print(" meaningful inside a repo, since review culture differs by project)")
for repo, v in sorted(rows8.items()):
    if not (v[0] and v[2]):
        print(f"   omitted {repo:28s} identity={v[0]:4d}f/{pct(v[1],v[0]):>6s}  shared={v[2]:4d}f/{pct(v[3],v[2]):>6s}")

# truncation + statusCheckRollup availability
print()
print("=" * 100)
print("TABLE 9  instrument limits measured on the fetched PRs")
print("=" * 100)
tr_f = sum(1 for j in det.values() if j["files"]["totalCount"] > 100)
tr_t = sum(1 for j in det.values() if j["reviewThreads"]["totalCount"] > 100)
tr_r = sum(1 for j in det.values() if j["reviews"]["totalCount"] > 100)
print(f"PRs whose file list exceeds one page (excluded from the within-PR analysis): "
      f"{tr_f} / {len(det)} ({pct(tr_f,len(det))})")
print(f"PRs with >100 review threads: {tr_t};  with >100 reviews: {tr_r}")
sc = collections.defaultdict(lambda: [0, 0])
for j in det.values():
    if not j["mergedAt"]:
        continue
    y = j["mergedAt"][:4]
    nodes = j["commits"]["nodes"]
    roll = nodes[0]["commit"]["statusCheckRollup"] if nodes else None
    sc[y][0] += 1
    sc[y][1] += roll is not None
print("\nCI-gate field availability by merge year:")
for y in sorted(sc):
    print(f"  {y}: {sc[y][1]}/{sc[y][0]} PRs carry a check rollup ({pct(sc[y][1],sc[y][0])})")



print()
print("=" * 100)
print("TABLE 10  the same question on the uniform random sample of merged PRs")
print("          (sampled uniformly over PR numbers, then conditioned on merged)")
print("=" * 100)
agg2 = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for (repo, _), j in det.items():
    if j["_src"] != "sample":
        continue
    a = agg2[repo]; a[0] += 1
    for rv in j["reviews"]["nodes"]:
        a[1] += 1
        if is_bot((rv.get("author") or {}).get("login")): a[2] += 1
    for th in j["reviewThreads"]["nodes"]:
        a[3] += 1
        cs = th["comments"]["nodes"]
        if cs and is_bot((cs[0].get("author") or {}).get("login")): a[4] += 1
print(f"{'repo':30s} {'PRs':>6s} {'reviews':>8s} {'botShare':>9s} {'threads':>8s} {'botThrShare':>12s}")
for repo, a in sorted(agg2.items(), key=lambda kv: -kv[1][0]):
    print(f"{repo:30s} {a[0]:6d} {a[1]:8d} {pct(a[2],a[1]):>9s} {a[3]:8d} {pct(a[4],a[3]):>12s}")
T2 = [sum(a[i] for a in agg2.values()) for i in range(5)]
if T2[0]:
    print(f"{'POOLED SAMPLE':30s} {T2[0]:6d} {T2[1]:8d} {pct(T2[2],T2[1]):>9s} "
          f"{T2[3]:8d} {pct(T2[4],T2[3]):>12s}")

print()
print("=" * 100)
print("TABLE 11  are review threads on OLD pull requests still served, with file paths?")
print("          (the one item the previous round listed as untested)")
print("=" * 100)
ret = collections.defaultdict(lambda: [0, 0, 0, 0])
for j in det.values():
    y = j["mergedAt"][:4]
    r = ret[y]; r[0] += 1
    nth = j["reviewThreads"]["totalCount"]
    if nth:
        r[1] += 1
        paths = [t for t in j["reviewThreads"]["nodes"] if t["path"]]
        r[2] += len(j["reviewThreads"]["nodes"])
        r[3] += len(paths)
print(f"{'merge year':11s} {'PRs':>6s} {'with >=1 thread':>16s} {'threads served':>15s} "
      f"{'threads carrying a path':>24s}")
for y in sorted(ret):
    r = ret[y]
    print(f"{y:11s} {r[0]:6d} {pct(r[1],r[0]):>16s} {r[2]:15d} "
          f"{(str(r[3]) + ' (' + pct(r[3], r[2]) + ')'):>24s}")


# ---------------------------------------------------------------------- #
# Breadth layer. Denominators are reported per type and NEVER pooled with T1.
# ---------------------------------------------------------------------- #
print()
print("=" * 100)
print("TABLE 12  who reviews, by agent-system type, on a recent window of merged PRs")
print("          (T1 = coding-agent harness, depth; T3/T6/T8 = breadth)")
print("=" * 100)
BS = D / "botshare"
if BS.exists():
    per = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    byt = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    logins = collections.defaultdict(collections.Counter)
    for f in sorted(BS.glob("*.jsonl")):
        for line in f.open():
            j = json.loads(line)
            repo, t = j["_repo"], j.get("_atype", "T1")
            for tgt in (per[repo], byt[t]):
                tgt[0] += 1
            for rv in j["reviews"]["nodes"]:
                lg = (rv.get("author") or {}).get("login")
                logins[repo][lg or "<ghost>"] += 1
                for tgt in (per[repo], byt[t]):
                    tgt[1] += 1
                    if is_bot(lg):
                        tgt[2] += 1
            for th in j["reviewThreads"]["nodes"]:
                cs = th["comments"]["nodes"]
                bot = bool(cs) and is_bot((cs[0].get("author") or {}).get("login"))
                for tgt in (per[repo], byt[t]):
                    tgt[3] += 1
                    if bot:
                        tgt[4] += 1
    TYPE_OF = {}
    for f in sorted(BS.glob("*.jsonl")):
        for line in f.open():
            j = json.loads(line)
            TYPE_OF[j["_repo"]] = j.get("_atype", "T1")
            break
    print(f"{'type':5s} {'repo':30s} {'PRs':>5s} {'reviews':>8s} {'rev/PR':>7s} "
          f"{'botShare':>9s} {'threads':>8s} {'botThrShare':>12s}")
    for repo, a in sorted(per.items(), key=lambda kv: (TYPE_OF.get(kv[0], "T1"), -kv[1][1])):
        print(f"{TYPE_OF.get(repo,'T1'):5s} {repo:30s} {a[0]:5d} {a[1]:8d} "
              f"{a[1]/a[0] if a[0] else 0:7.2f} {pct(a[2],a[1]):>9s} {a[3]:8d} {pct(a[4],a[3]):>12s}")
    print()
    print(f"{'PER-TYPE TOTALS (never pooled across types)':70s}")
    for t in sorted(byt):
        a = byt[t]
        print(f"{t:5s} {'':30s} {a[0]:5d} {a[1]:8d} {a[1]/a[0] if a[0] else 0:7.2f} "
              f"{pct(a[2],a[1]):>9s} {a[3]:8d} {pct(a[4],a[3]):>12s}")
    print("\ntop review authors per repo (hand-classify any login not yet in BOT_NAMES):")
    for repo in sorted(logins, key=lambda r: TYPE_OF.get(r, "T1")):
        top = ", ".join(f"{l}:{c}{'*' if is_bot(l) else ''}" for l, c in logins[repo].most_common(5))
        print(f"  [{TYPE_OF.get(repo,'T1')}] {repo:30s} {top}")
    print("  (* = classified as a machine reviewer)")

print()
print("=" * 100)
print("TABLE 13  do carrier changes even reach a pull request?")
print("          (carrier commits deduplicated by oid; a commit with no merged PR")
print("           was never seen by code review at all)")
print("=" * 100)


def load_carriers(path):
    seen, out = set(), []
    if not path.exists():
        return out
    for line in path.open():
        j = json.loads(line)
        k = (j["repo"], j["carrier_path"], j["oid"])
        if k in seen:
            continue
        seen.add(k); out.append(j)
    return out


print(f"{'layer':6s} {'repo':30s} {'commits':>8s} {'reach a PR':>11s} {'share':>7s} {'distinct PRs':>12s}")
for layer, path in (("T1", D / "carriers" / "carrier_commits.jsonl"),
                    ("T3/T8", D / "carriers_t3t6t8" / "carrier_commits.jsonl")):
    rows = load_carriers(path)
    if not rows:
        continue
    agg = collections.defaultdict(lambda: [0, 0, set()])
    for r in rows:
        a = agg[r["repo"]]; a[0] += 1
        if r["pr"]:
            a[1] += 1; a[2].add(r["pr"])
    for repo, a in sorted(agg.items(), key=lambda kv: -kv[1][0]):
        print(f"{layer:6s} {repo:30s} {a[0]:8d} {a[1]:11d} {pct(a[1],a[0]):>7s} {len(a[2]):12d}")
    tc = sum(a[0] for a in agg.values()); tw = sum(a[1] for a in agg.values())
    print(f"{layer:6s} {'-- layer total':30s} {tc:8d} {tw:11d} {pct(tw,tc):>7s} "
          f"{len(set().union(*[a[2] for a in agg.values()])):12d}")
print("NOTE: the breadth-layer walk is PARTIAL -- capped at 3 history pages per")
print("carrier path, and history(path:) is metered on its own tight budget.")
