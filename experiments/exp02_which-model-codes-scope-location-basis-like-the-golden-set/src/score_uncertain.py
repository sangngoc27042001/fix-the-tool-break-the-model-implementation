"""Score a Claude Code subagent run (one JSON per event in <run>/out/) on the golden items DeepSeek is uncertain about.
  python3 src/score_uncertain.py runs/<cc_run>
For each field: items where the DeepSeek 3-run average is below the kappa-0.81 threshold; % correct vs the golden label for
DeepSeek, Haiku (earlier v2 run) and the subagent model, plus the always-majority baseline. Also writes <run>/raw.jsonl in run_chat format."""
import csv, json, pathlib, re, sys
EXP = pathlib.Path(__file__).resolve().parent.parent; ROOT = EXP.parent.parent; H = ROOT / "002_generalization_candidates"; TAX = ROOT / "spec/proposal/idea4/taxonomy"
RUN = pathlib.Path(sys.argv[1]); RUN = RUN if RUN.is_absolute() else EXP / RUN
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]
cats = lambda f: [[c.strip() for c in l.strip().strip("|").split("|")][1:3] for l in open(TAX / f).read().strip().split("\n")[2:]]
LOC, BAS = cats("taxonomy_location.md"), cats("taxonomy_basis.md"); SV = ["preserved", "expanded", "contracted", "bidirectional", "unknown"]
G = {r["key"]: r for r in csv.DictReader(open(H / "golden_step3/golden_step3_final.csv"))}
def to_p(sj, tj):
    p = {f"scope_{d['value']}": d["score"] / 100 for d in sj.get("scope", []) if d.get("value") in SV}
    for fld, pre, names in (("trigger_location", "loc", LOC), ("trigger_basis", "bas", BAS)):
        got = {d.get("value"): d.get("score") for d in tj.get(fld, [])}
        for n, _ in names: p[f"{pre}_{slug(n)}"] = got[n] / 100 if isinstance(got.get(n), (int, float)) else None
    return p
S, bad = {}, []
for f in sorted((RUN / "out").glob("*.json")):
    try:
        j = json.load(open(f)); p = to_p(j["scope_answer"], j["trigger_answer"]); miss = [q for q, v in p.items() if v is None] + [f"scope_{v}" for v in SV if f"scope_{v}" not in p]
        if miss: bad.append((j["key"], f"missing {len(miss)}")); continue
        S[j["key"]] = p
    except Exception as e: bad.append((f.name, str(e)[:80]))
with open(RUN / "raw.jsonl", "w") as o:
    for k, p in S.items(): o.write(json.dumps({"key": k, "p": p}) + "\n")
keys = [l.strip() for l in open(RUN / "keys.txt") if l.strip()]
print(f"subagent answers: {len(S)} of {len(keys)} events; problems: {bad}")
load = lambda r: {j["key"]: j["p"] for j in map(json.loads, open(EXP / "runs" / r / "raw.jsonl")) if not j.get("error")}
D = load("_avg3_all-v10"); HK = load("2026-12-22_haiku-5.5-medium_split-v2")
top = lambda p: max(SV, key=lambda v: p[f"scope_{v}"])
rows = {"scope": [], "location": [], "basis": []}   # (golden, deepseek, haiku, sonnet)
for k in keys:
    if k not in S: continue
    p, s, h = D[k], S[k], HK.get(k)
    sc = max(p[f"scope_{v}"] for v in SV) / (sum(p[f"scope_{v}"] for v in SV) or 1)
    if sc < 0.87: rows["scope"].append((G[k]["scope"], top(p), top(h) if h else None, top(s)))
    for pre, fld, t in (("loc", "location", 0.805), ("bas", "basis", 0.635)):
        for q, v in p.items():
            if q.startswith(pre + "_") and max(v, 1 - v) < t:
                yn = lambda x: None if x is None else ("yes" if x > 0.5 else "no")
                rows[fld].append((G[k][q], yn(v), yn(h.get(q)) if h else None, yn(s[q])))
print("\n| Field | uncertain items | DeepSeek correct | Haiku correct | Sonnet correct | always-majority |\n|---|---|---|---|---|---|")
for fld, r in rows.items():
    n = len(r); pc = lambda i: f"{sum(x[0] == x[i] for x in r if x[i] is not None) / max(1, sum(x[i] is not None for x in r)):.0%}"
    g = [x[0] for x in r]; maj = max(g.count(v) for v in set(g)) / n if n else 0
    print(f"| {fld} | {n} | {pc(1)} | {pc(2)} | {pc(3)} | {maj:.0%} |")
