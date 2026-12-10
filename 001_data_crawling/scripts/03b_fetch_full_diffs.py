"""Step 3b: fetch the diff of every population patch, keep every relevant file IN FULL (no size caps).

Replaces the diff part of 03_fetch_units.py, which capped each file at 4,000 characters and the whole diff at 12,000.
Kept from v1: the filter that drops irrelevant files (lock files, generated files, snapshots, minified/vendored code,
binaries and images, CHANGELOG paths; regex SKIP below, unchanged) and the order (source files before test files).
Removed: both size caps. Any truncation for LLM input is a later step.

How the diff is fetched:
  1. gh pr diff N -R repo --color=never --allow-escape-sequences   (GitHub's PR diff: merge-base(base, head)..head)
  2. if GitHub refuses because the diff is too large (HTTP 406 / stream error): rebuild the same diff locally from the
     bare clone in data/raw/repos: fetch refs/pull/N/head, then git diff merge-base(baseRefOid, headRefOid)..headRefOid
     (commit ids from GraphQL). The REST files endpoint is not used because it omits the patches of large files.
Rate limit: on a rate-limit error the script waits until the reset time GitHub reports, then retries.
Output: data/diffs/<repo>__<pr>.json with
  diff               the kept files, in full
  files_in_diff      kept file paths;  files_dropped: paths removed by the filter
  diff_chars_raw     size of the whole diff before the filter;  diff_chars: size of the kept diff
  method             gh_pr_diff or local_git;  error: null or the error text
Resumable: patches with an output file are skipped.
Usage: python3 scripts/03b_fetch_full_diffs.py [repo#pr ...]   (optional arguments: fetch only these, for testing)
"""
import csv, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from config import DATA, RAW, key

OUT = os.path.join(DATA, "diffs"); os.makedirs(OUT, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(DATA, "population_prs.csv"))))
ONLY = set(sys.argv[1:])

# unchanged from v1 (004 fetch_diffs.py / 006 fetch_units.py)
SKIP = re.compile(r"(lock\.json|\.lock|lockfile|-lock\.yaml|go\.sum|\.snap$|__snapshots__|\.min\.(js|css)$|"
                  r"(^|/)(dist|vendor|node_modules|generated)/|\.generated\.|\.pb\.go$|\.(png|jpg|jpeg|gif|svg|ico|webp|mp4|woff2?)$|"
                  r"(^|/)CHANGELOG)", re.I)
TEST = re.compile(r"(test|spec|__tests__|fixtures?)", re.I)


def wait_for_reset(kind="core"):
    """Primary limit used up -> wait until GitHub's reset time; otherwise it is a secondary (burst) limit -> wait 2 min."""
    r = subprocess.run(["gh", "api", "rate_limit", "--jq", f".resources.{kind} | \"\\(.remaining) \\(.reset)\""],
                       capture_output=True, text=True)
    try:
        remaining, reset = map(int, r.stdout.split())
    except ValueError:
        remaining, reset = 0, int(time.time()) + 120
    wait = max(reset - int(time.time()) + 30, 30) if remaining == 0 else 120
    print(f"rate limit ({'primary' if remaining == 0 else 'secondary'}): waiting {wait} s", flush=True)
    time.sleep(wait)


def run(args):
    while True:
        p = subprocess.run(args, capture_output=True)
        err = p.stderr.decode("utf-8", "replace")
        if "rate limit" in err.lower():
            wait_for_reset(); continue
        if p.returncode and any(s in err.lower() for s in ("timeout", "502", "503", "504", "connection", "tls")):
            time.sleep(15); continue
        return p.returncode, p.stdout, err


def local_diff(repo, n):
    o, name = repo.split("/")
    q = f'query{{repository(owner:"{o}",name:"{name}"){{pullRequest(number:{n}){{baseRefOid headRefOid}}}}}}'
    rc, out, err = run(["gh", "api", "graphql", "-f", "query=" + q])
    if rc:
        return None, "graphql: " + err[:200]
    pr = json.loads(out)["data"]["repository"]["pullRequest"]
    g = os.path.join(RAW, "repos", repo.replace("/", "_") + ".git")
    subprocess.run(["git", "-C", g, "fetch", "--quiet", "origin", f"+refs/pull/{n}/head:refs/pull/{n}/head"], capture_output=True)
    for oid in (pr["baseRefOid"], pr["headRefOid"]):
        if subprocess.run(["git", "-C", g, "cat-file", "-e", oid + "^{commit}"], capture_output=True).returncode:
            subprocess.run(["git", "-C", g, "fetch", "--quiet", "origin", oid], capture_output=True)
    mb = subprocess.run(["git", "-C", g, "merge-base", pr["baseRefOid"], pr["headRefOid"]], capture_output=True, text=True).stdout.strip()
    if not mb:
        return None, "local git: no merge-base"
    d = subprocess.run(["git", "-C", g, "diff", "--no-color", "--no-ext-diff", mb, pr["headRefOid"]], capture_output=True)
    if d.returncode:
        return None, "local git: " + d.stderr.decode("utf-8", "replace")[:200]
    return d.stdout, None


def keep_relevant(raw):
    kept, dropped = [], []
    for part in re.split(r"(?m)^(?=diff --git )", raw):
        if not part.startswith("diff --git"):
            continue
        m = re.match(r"diff --git a/(\S+) b/(\S+)", part)
        path = m.group(2) if m else "?"
        if SKIP.search(path) or "Binary files" in part[:400]:
            dropped.append(path); continue
        kept.append((bool(TEST.search(path)), path, part))
    kept.sort(key=lambda t: t[0])  # source files first, then tests (stable)
    return "".join(p for _, _, p in kept), [p for _, p, _ in kept], dropped


def one(r):
    path = os.path.join(OUT, key(r["repo"], r["pr_number"]) + ".json")
    if os.path.exists(path):
        return "cached"
    rc, out, err = run(["gh", "pr", "diff", r["pr_number"], "-R", r["repo"], "--color=never", "--allow-escape-sequences"])
    method, error = "gh_pr_diff", None
    if rc:
        if any(s in err for s in ("maximum number of lines", "too_large", "406", "stream error")):
            out, error = local_diff(r["repo"], r["pr_number"]); method = "local_git"
        else:
            out, error = b"", err.strip()[:300]
    raw = (out or b"").decode("utf-8", "replace")
    diff, files, dropped = keep_relevant(raw)
    rec = {"repo": r["repo"], "pr_number": int(r["pr_number"]), "diff": diff, "files_in_diff": files,
           "files_dropped": dropped, "diff_chars_raw": len(raw), "diff_chars": len(diff), "method": method, "error": error}
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False)
    os.replace(path + ".tmp", path)
    return "error" if error else method


todo = [r for r in rows if (not ONLY or f"{r['repo']}#{r['pr_number']}" in ONLY)
        and not os.path.exists(os.path.join(OUT, key(r["repo"], r["pr_number"]) + ".json"))]
print("diffs to fetch:", len(todo), "of", len(rows), flush=True)
done = {}
with ThreadPoolExecutor(3) as ex:  # 3 parallel requests: fewer secondary-limit hits
    for i, s in enumerate(ex.map(one, todo), 1):
        done[s] = done.get(s, 0) + 1
        if i % 500 == 0 or i == len(todo):
            print(f"diffs {i}/{len(todo)} {done}", flush=True)
print("DONE", done, flush=True)
