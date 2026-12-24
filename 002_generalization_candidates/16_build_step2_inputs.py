"""Step 2 (taxonomy) input per generalization event: PR B, its best PR A, and the code of the functions B changed around A's rule,
before B (G-, B's parent commit) and after B (G+, B's merge commit), read from git (not from the crawled PR diff).
  python3 16_build_step2_inputs.py [--pairs runs/2026-12-22_best-A_sonnet/generalization_pairs.csv] [--out runs/2026-12-22_step2_inputs]
           [--budget 40000] [--limit N] [--keys k1,k2]
- Files: B's changed files without tests, docs, lock and generated files (lib_prs.TEST / GENERATED). Files where B removes or changes
  lines that A added ("A's lines") or adds lines identical to lines A added (A's code moved there, e.g. into a new shared helper) come first,
  then other files that A also changed, then B's other files, until the code budget is used.
- Code: `git diff -W` (whole enclosing function as context) between G- and G+, shown as a G- block and a G+ block per function.
  When a file's function context is too large (a hunk over 300 lines, e.g. a whole Python class), that file uses `git diff -U30` instead.
Writes <out>/inputs/<owner>__<repo>__B<n>.txt and <out>/manifest.json (key, A, files shown/omitted, chars)."""
import argparse, csv, json, os, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import lib_prs as L
ap = argparse.ArgumentParser(); ap.add_argument("--pairs", default="runs/2026-12-22_best-A_sonnet/generalization_pairs.csv")
ap.add_argument("--out", default="runs/2026-12-22_step2_inputs"); ap.add_argument("--budget", type=int, default=40000)
ap.add_argument("--limit", type=int); ap.add_argument("--keys"); a = ap.parse_args()
P = lambda p: pathlib.Path(p) if os.path.isabs(p) else H / p
OUT = P(a.out); (OUT / "inputs").mkdir(parents=True, exist_ok=True)
rows = {f"{r['repo']}#B{r['B']}": r for r in json.load(open(H / "runs/run3_full-context_2026-12-18/input/b_rows.json"))}
pairs = list(csv.DictReader(open(P(a.pairs))))
if a.keys: pairs = [p for p in pairs if p["key"] in set(a.keys.split(","))]
if a.limit: pairs = pairs[: a.limit]
git = lambda repo, *args: subprocess.run(["git", "-C", str(L.gitdir(repo)), "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace").stdout
name = lambda k: k.replace("/", "__").replace("#", "__")
skip = lambda f: bool(L.TEST.search(f) or L.GENERATED.search(f))

def sides(hunk):
    """one -W hunk -> (header, G- text, G+ text)"""
    ls = hunk.split("\n"); head = ls[0]; mi, pl = [], []
    for l in ls[1:]:
        if l.startswith("-"): mi.append(l[1:])
        elif l.startswith("+"): pl.append(l[1:])
        elif l.startswith("\\"): continue
        else: mi.append(l[1:] if l.startswith(" ") else l); pl.append(l[1:] if l.startswith(" ") else l)
    return head, "\n".join(mi), "\n".join(pl)

manifest = []
for p in pairs:
    k = p["key"]; repo = p["repo"]; B = int(p["B"]); A = int(p["best_A"]); r = rows[k]
    sha = L.commit_of(repo, B)
    if not sha:   # not on the first-parent history: ask GitHub for the merge commit and use it if the local clone has it
        g = subprocess.run(["gh", "pr", "view", str(B), "-R", repo, "--json", "mergeCommit", "-q", ".mergeCommit.oid"], capture_output=True, text=True).stdout.strip()
        if g and git(repo, "cat-file", "-t", g).strip() == "commit": sha = g
    if not sha: manifest.append(dict(key=k, A=A, error="merge commit not found")); continue
    bt, bb, _ = L.load(repo, B, r["B_title"], bool(r["B_in_population"])); at, ab, ad = L.load(repo, A)
    def split(text):
        d = {}; cur = None
        for ln in text.split("\n"):
            if ln.startswith("diff --git"):
                m = re.search(r" b/(.+)$", ln); cur = m.group(1) if m and not skip(m.group(1)) else None
                if cur: d[cur] = []
            elif cur is not None: d[cur].append(ln)
        return d
    fs = split(git(repo, "diff", "--no-ext-diff", "-W", f"{sha}^1", sha)); narrow = split(git(repo, "diff", "--no-ext-diff", "-U30", f"{sha}^1", sha))
    ctx = {}
    for f in fs:
        if any(h.count("\n") > 300 for h in L.hunks(fs[f])[1]) and f in narrow: fs[f] = narrow[f]; ctx[f] = "30 lines of context"
        else: ctx[f] = "whole function"
    aadd = L.added_set(ad); afiles = set(L.files_of(ad))
    aall = set().union(*aadd.values()) if aadd else set()
    hot = {f: {l[1:].strip() for l in ls if L.minus(l) and l[1:].strip() in aadd.get(f, ())} for f, ls in fs.items()}
    moved = {f: {l[1:].strip() for l in ls if L.plus(l) and l[1:].strip() in aall} for f, ls in fs.items()}   # A's lines that B adds here (moved code)
    a_lines = [x for f in fs for x in sorted(hot[f])][:40]
    order = sorted(fs, key=lambda f: (0 if hot[f] or moved[f] else 1 if f in afiles else 2, -len(hot[f] | moved[f])))
    blocks, shown, omitted, used = [], [], [], 0
    for f in order:
        _, hs = L.hunks(fs[f]); tag = "A's lines" if hot[f] else "A's lines moved here" if moved[f] else "file A also changed" if f in afiles else "other file changed by B"
        hs = sorted(hs, key=lambda h: not any((L.minus(l) and l[1:].strip() in hot[f]) or (L.plus(l) and l[1:].strip() in moved[f]) for l in h.split("\n")))
        parts = []
        for h in hs:
            head, gm, gp = sides(h)
            parts.append(f"{head}\n--- G- (before B) ---\n{gm}\n--- G+ (after B) ---\n{gp}")
        txt = f"=== FILE {f} ({tag}; {ctx[f]}) ===\n" + "\n\n".join(parts)
        if used >= a.budget: omitted.append(f); continue
        if used + len(txt) > a.budget: txt = txt[: a.budget - used] + "\n...[cut: code budget reached]"
        blocks.append(txt); shown.append(f); used += len(txt)
    text = "\n".join([f"REPO: {repo}",
        f"PR B (generalization PR): #{B}  merged {r['B_merged']}  merge commit {sha[:12]}", f"TITLE B: {bt}", f"BODY B: {L.clean_body(bb)}", "",
        f"PR A (earlier fix that introduced the repair action): #{A}  merged {p['A_merged']}", f"TITLE A: {at}", f"BODY A: {L.clean_body(ab)}", "",
        "LINES A ADDED THAT B REMOVED OR CHANGED:\n" + ("\n".join(a_lines) or "(none found by exact match)"), "",
        "CODE OF THE FUNCTIONS B CHANGED, BEFORE B (G-) AND AFTER B (G+). Files with A's lines come first; tests, docs, lock and generated files are left out"
        + (f"; files not shown (budget): {', '.join(omitted)}" if omitted else "") + ":", *blocks])
    (OUT / "inputs" / f"{name(k)}.txt").write_text(text)
    manifest.append(dict(key=k, A=A, merge_commit=sha, files_shown=shown, files_omitted=omitted, files_with_A_lines=[f for f in fs if hot[f]], files_with_moved_A_lines=[f for f in fs if moved[f] and not hot[f]], chars=len(text)))
old = {m["key"]: m for m in json.load(open(OUT / "manifest.json"))} if (OUT / "manifest.json").exists() else {}
old.update({m["key"]: m for m in manifest}); json.dump(list(old.values()), open(OUT / "manifest.json", "w"), indent=1)
ok = [m for m in manifest if "chars" in m]; c = sorted(m["chars"] for m in ok)
print(f"built {len(ok)} of {len(manifest)}; errors {len(manifest) - len(ok)}; no A lines found {sum(not m['files_with_A_lines'] for m in ok)}; "
      f"chars median {c[len(c)//2] if c else 0} max {c[-1] if c else 0}")
