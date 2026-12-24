"""Write the Step 1 screening input (same text as 04_screen_b_rows.py builds) for each golden-set row, one file per row.
  python3 08_build_golden_inputs.py   -> golden_step1/inputs/<NNN>__<owner>__<repo>__B<n>.txt and golden_step1/manifest.json"""
import json, pathlib
import lib_prs as L
H = L.HERE; OUT = H / "golden_step1"; MAX_A = 4

def build(r):  # copy of build() in 04_screen_b_rows.py (max_a = 4), kept identical so the input matches the LLM screening
    bt, bb, bd = L.load(r["repo"], r["B"], r["B_title"], bool(r["B_in_population"]))
    Bc = L.counts(bd); As = r["As"][:MAX_A]; hot = {}; per_a = []
    for A in As:
        at, ab, ad = L.load(r["repo"], A["A"]); Aadd = L.added_set(ad); lines = []; files = set()
        for f, ls in L.files_of(bd).items():
            for l in ls:
                if L.minus(l) and l[1:].strip() in Aadd.get(f, ()):
                    hot.setdefault(f, set()).add(l[1:].strip()); lines.append(l[1:].strip()); files.add(f)
        per_a.append((A, at, ab, ad, list(dict.fromkeys(lines))[:40], files))
    bfocus, bdrop = L.relevant_diff(bd, hot)
    out = [f"REPO: {r['repo']}", f"PR B (later): #{r['B']}  merged {r['B_merged']}", f"TITLE B: {bt}", f"BODY B: {L.clean_body(bb)}",
           "FILES CHANGED BY B: " + ", ".join(f"{f} (+{p}/-{m})" for f, (p, m) in Bc.items()),
           "DIFF B (all relevant hunks; those that rewrite A's code come first; tests, docs, lock, generated and whitespace-only changes omitted" + (f"; omitted files: {len(bdrop)}" if bdrop else "") + "):\n" + bfocus, ""]
    for i, (A, at, ab, ad, lines, files) in enumerate(per_a, 1):
        akeep, aother = L.restrict(ad, set(L.files_of(bd))); adiff, adrop = L.relevant_diff(akeep)
        adiff += ("\n\nOTHER FILES CHANGED BY A (diff not shown, B did not touch them): " + ", ".join(f"{f} (+{p}/-{m})" for f, p, m in aother)) if aother else ""
        out += [f"CANDIDATE A{i}: #{A['A']}  merged {A['A_merged']}   (B rewrote {A['rewrite_lines']} lines that A added)", f"TITLE A{i}: {at}", f"BODY A{i}: {L.clean_body(ab)}",
                f"LINES A{i} ADDED THAT B REMOVED OR CHANGED:\n" + "\n".join(lines or ["(none)"]), f"DIFF A{i} (all relevant hunks in the files B also changed):\n{adiff}", ""]
    if len(r["As"]) > MAX_A: out.append(f"({len(r['As']) - MAX_A} more candidate A's omitted: weaker evidence)")
    return "\n".join(out)

if __name__ == "__main__":  # build only when run as a script; other scripts import build()
    (OUT / "inputs").mkdir(parents=True, exist_ok=True)
    rows = json.load(open(H / "data" / "golden_step1.json")); man = []
    for i, r in enumerate(rows, 1):
        name = f"{i:03d}__{r['repo'].replace('/', '__')}__B{r['B']}"; txt = build(r)
        (OUT / "inputs" / f"{name}.txt").write_text(txt)
        man.append(dict(id=i, name=name, repo=r["repo"], B=r["B"], A_list=[a["A"] for a in r["As"]], chars=len(txt)))
    json.dump(man, open(OUT / "manifest.json", "w"), indent=1)
    c = sorted(m["chars"] for m in man); print(f"{len(man)} inputs  chars median {c[len(c)//2]}  p95 {c[int(.95*len(c))]}  max {c[-1]}  total {sum(c):,}")
