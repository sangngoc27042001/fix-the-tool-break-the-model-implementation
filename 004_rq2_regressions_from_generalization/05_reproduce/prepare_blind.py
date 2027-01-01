"""Step 5 blind detection run: prepare cases that contain ONLY B (no C, no later history, no regression label).
  python3 05_reproduce/prepare_blind.py
Cases: the 10 normal PRs in blind_normal_keys.txt + the B's of the 10 smoke-test regression cases. Each case gets an opaque id (case01..case20,
order shuffled) so the agent cannot tell regression cases from normal ones. The key -> group mapping is kept outside the sandbox in
05_reproduce/blind_mapping.csv.
Per case: ~/rq2-repro/blind/<id>/{Gminus,Gplus}/ (plain trees), B.patch, case.md (B and A descriptions, focused diff context, RQ1 labels)."""
import csv, json, pathlib, random, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; RQ2 = H.parent; ROOT = RQ2.parent
sys.path.insert(0, str(ROOT / "002_generalization_candidates")); import lib_prs as L
OUT = pathlib.Path.home() / "rq2-repro" / "blind"; OUT.mkdir(parents=True, exist_ok=True)
STEP2_INPUTS = ROOT / "002_generalization_candidates/runs/2026-12-22_step2_inputs/inputs"
ev = {e["key"]: e for e in csv.DictReader(open(ROOT / "003_rq1_how_developers_generalize_patches/data/rq1_events.csv"))}
tl = {json.loads(l)["key"]: json.loads(l) for l in open(RQ2 / "data/raw/b_timelines.jsonl")}
normal = [l.strip() for l in open(H / "blind_normal_keys.txt") if l.strip()]
smoke = ["QwenLM__qwen-code__B6751__PR6767", "QwenLM__qwen-code__B8472__PR8488", "google-gemini__gemini-cli__B21487__PR21984", "google-gemini__gemini-cli__B17311__PR18840",
         "anomalyco__opencode__B10109__PR11665", "anomalyco__opencode__B13659__PR14912", "Kilo-Org__kilocode__B10952__PR11245", "OpenHands__OpenHands__B5576__PR5989",
         "OpenHands__OpenHands__B14316__PR14318", "aaif-goose__goose__B10366__PR11837"]
reg_keys = {}
for s in smoke:
    owner, repo, b, c = s.split("__"); reg_keys[f"{owner}/{repo}#{b}"] = s
items = [(k, "normal", "") for k in normal] + [(k, "regression", v) for k, v in reg_keys.items()]
random.Random(2026).shuffle(items)
LOC = [c for c in next(iter(ev.values())) if c.startswith("loc_")]; BAS = [c for c in next(iter(ev.values())) if c.startswith("bas_")]
with open(H / "blind_mapping.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["case_id", "key", "group", "smoke_case"])
    for i, (k, g, s) in enumerate(items, 1):
        cid = f"case{i:02d}"; w.writerow([cid, k, g, s]); e = ev[k]; repo = e["repo"]; bnum = int(e["B"]); d = OUT / cid; d.mkdir(exist_ok=True)
        b = ((tl.get(k) or {}).get("node") or {}).get("mergeCommit", {}).get("oid") or L.commit_of(repo, bnum)
        for name, sha in (("Gminus", b + "^1"), ("Gplus", b)):
            if not (d / name).exists():
                (d / name).mkdir(); arc = subprocess.run(["git", "-C", str(L.gitdir(repo)), "archive", "--format=tar", sha], capture_output=True)
                subprocess.run(["tar", "-x", "-C", str(d / name)], input=arc.stdout, check=True)
        (d / "B.patch").write_bytes(subprocess.run(["git", "-C", str(L.gitdir(repo)), "diff", "--no-ext-diff", f"{b}^1", b], capture_output=True).stdout)
        ctx = (STEP2_INPUTS / f"{repo.replace('/', '__')}__B{bnum}.txt").read_text()
        labels = (f"- Scope evolution (RQ1): **{e['scope']}**\n"
                  f"- Trigger location (RQ1): {', '.join(c[4:].replace('_', ' ') for c in LOC if e[c] == '1') or '-'}\n"
                  f"- Trigger basis (RQ1): {', '.join(c[4:].replace('_', ' ') for c in BAS if e[c] == '1') or '-'}\n")
        (d / "case.md").write_text(f"# {cid}\n\nRepository: {repo}. B = generalization PR #{bnum}, merge commit {b}.\n"
                                   f"`Gminus/` = code just before B, `Gplus/` = code just after B, `B.patch` = B's diff.\n\n"
                                   f"## RQ1 labels of B\n{labels}\n## B, the earlier fix A it generalizes, and the code B changed\n{ctx}\n")
        print(cid, g, k, subprocess.run(["du", "-sh", str(d)], capture_output=True, text=True).stdout.split()[0])
