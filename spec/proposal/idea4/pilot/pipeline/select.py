import json, collections, csv, random
rows = json.load(open("features.json"))
def score(r):
    s = 0
    size = r["additions"] + r["deletions"]
    if size < 15 or size > 1500: return -1          # trivial or too big to read
    if r["nontest_files"] == 0: return -1           # test-only
    s += 3 if r["n_refs"] > 0 else 0                # links to an earlier population PR (a candidate original repair)
    s += 3 if r["moved_lines"] >= 8 else (1 if r["moved_lines"] >= 4 else 0)
    s += 2 if r["cue_generalize"] > 0 else 0
    s += 1 if r["cue_followup"] > 0 else 0
    s += 1 if r["cue_widen"] > 0 else 0
    s += 1 if r["cue_narrow"] > 0 else 0
    s += 1 if (r["cond_rem"] >= 1 and r["cond_add"] >= 1) else 0
    s += 1 if (r["lit_rem"] >= 1 and r["lit_add"] >= 1) else 0
    s += 3 if r["reverted"] > 0 else 0
    return s
for r in rows: r["score"] = score(r)
cands = [r for r in rows if r["score"] >= 5]
print("score>=5:", len(cands), "score>=7:", sum(r["score"]>=7 for r in rows))
by_repo = collections.Counter(r["repo"] for r in cands); print(by_repo)
by_area = collections.Counter(r["area"] for r in cands); print(by_area)
# Selection: per repo, round-robin over areas, highest score first; 8 per repo
random.seed(4)
sel = []
for repo in sorted(by_repo):
    pool = sorted([r for r in cands if r["repo"] == repo], key=lambda r: (-r["score"], r["pr"]))
    byarea = collections.defaultdict(list)
    for r in pool: byarea[r["area"]].append(r)
    picked = []
    while len(picked) < 8 and any(byarea.values()):
        for a in sorted(byarea, key=lambda a: -len(byarea[a])):
            if byarea[a] and len(picked) < 8:
                picked.append(byarea[a].pop(0))
    sel += picked
print("selected", len(sel))
json.dump(sel, open("selected.json", "w"), indent=1)
for r in sel: print(f'{r["repo"].split("/")[1][:10]:10} #{r["pr"]:<6} s={r["score"]:<2} {r["area"]:20} mv={r["moved_lines"]:<3} refs={r["refs"][:14]:14} rev={r["reverted"]} {r["title"][:70]}')
