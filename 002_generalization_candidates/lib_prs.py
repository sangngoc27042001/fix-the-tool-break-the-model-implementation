"""Shared helpers: read a PR's title/body/diff (population PRs from local files, others from the bare clones), focused diffs."""
import json, re, subprocess, pathlib
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "001_data_crawling" / "data"; CLONES = DATA / "raw" / "repos"
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|integration-tests?)/|\.(test|spec)\.|_test\.|/testdata/|\.md$|\.snap$|\.lock$|(^|/)(package-lock\.json|pnpm-lock\.yaml|go\.sum)$")
_map = {}
def gitdir(repo): return CLONES / (repo.replace("/", "_") + ".git")
def commit_of(repo, n):
    if repo not in _map:
        out = subprocess.run(["git", "-C", str(gitdir(repo)), "log", "--first-parent", "--format=%H\t%s"], capture_output=True, text=True, errors="replace").stdout; m = {}
        for ln in out.split("\n"):
            sha, _, subj = ln.partition("\t"); g = re.search(r"\(#(\d+)\)\s*$", subj) or re.match(r"Merge pull request #(\d+)", subj)
            if g: m[int(g.group(1))] = sha
        _map[repo] = m
    return _map[repo].get(int(n))
def load(repo, n, title=None, inside=True):
    """-> (title, body, diff_text)"""
    s = f"{repo.replace('/', '__')}__{n}.json"
    if inside:
        u = json.load(open(DATA / "units" / s)); d = json.load(open(DATA / "diffs" / s))
        return u["pr_title"], u.get("pr_body") or "", d.get("diff") or ""
    sha = commit_of(repo, n)
    d = subprocess.run(["git", "-C", str(gitdir(repo)), "-c", "core.quotepath=off", "diff", "--no-ext-diff", f"{sha}^1", sha], capture_output=True, text=True, errors="replace").stdout if sha else ""
    return title or "", "(body not collected: PR closes no issue; read from git)", d
def files_of(diff):
    """{file: [lines]} for non-test files"""
    out, cur = {}, None
    for ln in (diff or "").split("\n"):
        if ln.startswith("diff --git"):
            m = re.search(r" b/(.+)$", ln); cur = m.group(1) if m and not TEST.search(m.group(1)) else None
            if cur: out[cur] = [ln]
        elif cur: out[cur].append(ln)
    return out
def hunks(lines):
    """split one file's diff lines into (header_lines, [hunk_text])"""
    head, hs, cur = [], [], None
    for ln in lines:
        if ln.startswith("@@"): cur = [ln]; hs.append(cur)
        elif cur is None: head.append(ln)
        else: cur.append(ln)
    return "\n".join(head), ["\n".join(h) for h in hs]
def plus(l): return l.startswith("+") and not l.startswith("+++")
def minus(l): return l.startswith("-") and not l.startswith("---")
def added_set(diff, minlen=25):
    return {f: {l[1:].strip() for l in ls if plus(l) and len(l[1:].strip()) >= minlen} for f, ls in files_of(diff).items()}
def counts(diff):
    return {f: (sum(plus(l) for l in ls), sum(minus(l) for l in ls)) for f, ls in files_of(diff).items()}
def focused_diff(diff, hot_lines_by_file, budget):
    """hunks containing a 'hot' removed/added line first, then the other hunks of hot files; other files only listed."""
    fs = files_of(diff); out = []; used = 0; rest = []
    order = sorted(fs, key=lambda f: (f not in hot_lines_by_file, -len(hot_lines_by_file.get(f, ()))))
    for f in order:
        head, hs = hunks(fs[f]); hot = hot_lines_by_file.get(f, set())
        hs_sorted = sorted(hs, key=lambda h: not any(l[1:].strip() in hot for l in h.split("\n") if minus(l) or plus(l)))
        if f not in hot_lines_by_file: rest.append(f); continue
        txt = head + "\n" + "\n".join(hs_sorted)
        if used + len(txt) > budget: txt = txt[:max(0, budget - used)] + "\n...[cut]"
        out.append(txt); used += len(txt)
        if used >= budget: break
    return "\n".join(out), rest

GENERATED = re.compile(r"(^|/)(dist|build|vendor|node_modules|third_party|generated|__generated__|locales?|i18n|translations?|l10n)/|\.min\.(js|css)$|\.(svg|png|jpe?g|gif|ico|woff2?|ttf|pdf|map)$|\.pb\.go$|_pb2?\.py$|\.generated\.")
def _ws(l): return re.sub(r"\s+", "", l[1:])
def relevant_diff(diff, hot=None):
    """All relevant diff text, nothing cut. Drops: test/doc/lock files (files_of), generated/vendored/locale/binary files, whitespace-only hunks.
    Files and hunks that rewrite `hot` lines come first. Returns (text, dropped_files)."""
    hot = hot or {}; fs = files_of(diff); dropped = []; blocks = []
    for f, ls in fs.items():
        if GENERATED.search(f): dropped.append(f); continue
        head, hs = hunks(ls); keep = []
        for h in hs:
            body = [l for l in h.split("\n")[1:] if plus(l) or minus(l)]
            if body and sorted(_ws(l) for l in body if plus(l)) == sorted(_ws(l) for l in body if minus(l)): continue   # whitespace/reorder-only
            keep.append((not any(l[1:].strip() in hot.get(f, ()) for l in body), h))
        if not keep: dropped.append(f); continue
        keep.sort(key=lambda x: x[0]); blocks.append((f not in hot, -len(hot.get(f, ())), head + "\n" + "\n".join(h for _, h in keep)))
    blocks.sort(key=lambda b: (b[0], b[1]))
    return "\n".join(b[2] for b in blocks), dropped
def clean_body(b):
    b = re.sub(r"<!--.*?-->", "", b or "", flags=re.S); return "\n".join(l for l in b.split("\n") if l.strip() and not re.match(r"^\s*[-*]\s*\[[ xX]\]", l)).strip()

def restrict(diff, files):
    """diff text of only the given files (non-test), and (file, plus, minus) of the other non-test files"""
    fs = files_of(diff); keep = "\n".join("\n".join(v) for f, v in fs.items() if f in files)
    others = [(f, sum(plus(l) for l in v), sum(minus(l) for l in v)) for f, v in fs.items() if f not in files]
    return keep, others
