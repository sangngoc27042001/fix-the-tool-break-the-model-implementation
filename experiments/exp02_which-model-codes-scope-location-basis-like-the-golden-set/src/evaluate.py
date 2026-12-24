"""Score a Step 3 Gemini Decision 2 run against the Step 3 golden set and find the confidence threshold per field.
  python3 src/evaluate.py --run runs/<run> [--min-pos 20] [--targets 0.7,0.81,0.85,0.9]
Compared against: golden_step3/golden_step3_final.csv (Opus drafts + decisions S1-S6, reviewed and accepted by Sang).
- Location and basis: per category, label yes = probability > 0.5; Cohen's kappa per category; field kappa = mean over the categories with at
  least --min-pos golden positives (the mean over all categories is also shown).
- Scope: label = value with the highest of the 5 probabilities; confidence = that probability / sum of the 5; plain Cohen's kappa.
- Thresholds (HITL routing, one threshold per field): an item goes to a human when its confidence (max(p, 1-p) for a category, normalised top
  probability for scope) is below t, and the human gives the golden label. For each target kappa, the lowest t (step 0.005) that reaches it,
  with the number of events that would need a human (an event counts when at least one of its items in that field is routed).
- v2 runs: also a scope label derived from part_enter / part_leave / part_settled (not settled -> unknown; enter and leave -> bidirectional;
  enter -> expanded; leave -> contracted; neither -> preserved), confidence = the lowest confidence of the parts used.
--keys-file restricts scoring to a list of keys (e.g. the tune or test half); --tag names the output eval<tag>.json.
Writes <run>/eval.json and prints the tables."""
import argparse, csv, json, os, pathlib
EXP = pathlib.Path(__file__).resolve().parent.parent; ROOT = EXP.parent.parent; H = ROOT / "002_generalization_candidates"
ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--min-pos", type=int, default=20); ap.add_argument("--targets", default="0.7,0.81,0.85,0.9"); ap.add_argument("--keys-file"); ap.add_argument("--tag", default=""); a = ap.parse_args()
RUN = pathlib.Path(a.run) if os.path.isabs(a.run) else EXP / a.run
G = {r["key"]: r for r in csv.DictReader(open(H / "golden_step3/golden_step3_final.csv"))}
P = {}
for l in open(RUN / "raw.jsonl"):
    j = json.loads(l)
    if not j.get("error"): P[j["key"]] = j["p"]
keys = [k for k in G if k in P and (not a.keys_file or k in set(l.strip() for l in open(a.keys_file)))]; N = len(keys)
def kappa(x, y):
    n = len(x); po = sum(a == b for a, b in zip(x, y)) / n; labs = set(x) | set(y)
    pe = sum((x.count(l) / n) * (y.count(l) / n) for l in labs); return 1.0 if pe == 1 else (po - pe) / (1 - pe)
cols = {pre: [c for c in next(iter(G.values())) if c.startswith(pre + "_")] for pre in ("loc", "bas")}
SV = ["preserved", "expanded", "contracted", "bidirectional", "unknown"]
def field_items(pre):   # {category: [(golden, model, conf)]}
    return {c: [(G[k][c], "yes" if P[k][c] > 0.5 else "no", max(P[k][c], 1 - P[k][c])) for k in keys] for c in cols[pre]}
def scope_items():
    out = []
    for k in keys:
        s = {v: P[k][f"scope_{v}"] for v in SV}; top = max(s, key=s.get); out.append((G[k]["scope"], top, s[top] / (sum(s.values()) or 1)))
    return out
def routed_kappa_multi(items, t, use):
    ks = []
    for c in use:
        g = [i[0] for i in items[c]]; m = [i[0] if i[2] < t else i[1] for i in items[c]]; ks.append(kappa(g, m))
    return sum(ks) / len(ks)
def load_multi(items, t, use): return sum(any(items[c][e][2] < t for c in use) for e in range(N))
res = {"compared_against": "golden_step3_final.csv (Opus drafts + decisions S1-S6, reviewed and accepted by Sang)", "n_events": N, "min_pos": a.min_pos, "fields": {}}
targets = [float(x) for x in a.targets.split(",")]; grid = [round(0.5 + 0.005 * i, 3) for i in range(101)]
for pre, fld in (("loc", "trigger_location"), ("bas", "trigger_basis")):
    it = field_items(pre); per = []
    for c in cols[pre]:
        g = [i[0] for i in it[c]]; m = [i[1] for i in it[c]]; tp = sum(x == y == "yes" for x, y in zip(g, m)); fp = sum(x == "no" and y == "yes" for x, y in zip(g, m)); fn = sum(x == "yes" and y == "no" for x, y in zip(g, m))
        per.append(dict(category=c, golden_pos=g.count("yes"), model_pos=m.count("yes"), acc=sum(x == y for x, y in zip(g, m)) / N, precision=tp / (tp + fp) if tp + fp else 0, recall=tp / (tp + fn) if tp + fn else 0, kappa=kappa(g, m)))
    use = [p["category"] for p in per if p["golden_pos"] >= a.min_pos]
    th = {}
    for T in targets:
        t = next((t for t in grid if routed_kappa_multi(it, t, use) >= T), None)
        th[str(T)] = dict(threshold=t, kappa=routed_kappa_multi(it, t, use) if t else None, events_to_human=load_multi(it, t, use) if t else None)
    res["fields"][fld] = dict(per_category=per, kappa_mean_used=sum(p["kappa"] for p in per if p["category"] in use) / len(use), kappa_mean_all=sum(p["kappa"] for p in per) / len(per), used=use, thresholds=th)
si = scope_items(); g = [i[0] for i in si]; m = [i[1] for i in si]; th = {}
for T in targets:
    t = next((t for t in [round(0.2 + 0.005 * i, 3) for i in range(161)] if kappa(g, [x[0] if x[2] < t else x[1] for x in si]) >= T), None)
    th[str(T)] = dict(threshold=t, kappa=kappa(g, [x[0] if x[2] < t else x[1] for x in si]) if t else None, events_to_human=sum(x[2] < t for x in si) if t else None)
res["fields"]["scope"] = dict(kappa=kappa(g, m), acc=sum(x == y for x, y in zip(g, m)) / N, golden_dist={v: g.count(v) for v in SV}, model_dist={v: m.count(v) for v in SV},
                              confusion={f"{x}->{y}": sum(1 for p, q in zip(g, m) if p == x and q == y) for x in SV for y in SV if sum(1 for p, q in zip(g, m) if p == x and q == y)}, thresholds=th)
if all("part_enter" in P[k] for k in keys):   # v2+: scope derived from the three part questions (v4+: part_unseen = 1 - settled)
    def derive(k):
        e, l = P[k]["part_enter"], P[k]["part_leave"]; st = P[k]["part_settled"] if "part_settled" in P[k] else 1 - P[k]["part_unseen"]
        lab = "unknown" if st < 0.5 else ("bidirectional" if e > 0.5 and l > 0.5 else "expanded" if e > 0.5 else "contracted" if l > 0.5 else "preserved")
        conf = min(max(st, 1 - st), max(e, 1 - e), max(l, 1 - l)) if st >= 0.5 else max(st, 1 - st)
        return lab, conf
    di = [(G[k]["scope"],) + derive(k) for k in keys]; dg = [x[0] for x in di]; dm = [x[1] for x in di]; th = {}
    for T in targets:
        t = next((t for t in grid if kappa(dg, [x[0] if x[2] < t else x[1] for x in di]) >= T), None)
        th[str(T)] = dict(threshold=t, kappa=kappa(dg, [x[0] if x[2] < t else x[1] for x in di]) if t else None, events_to_human=sum(x[2] < t for x in di) if t else None)
    res["fields"]["scope_derived"] = dict(kappa=kappa(dg, dm), acc=sum(x == y for x, y in zip(dg, dm)) / N, model_dist={v: dm.count(v) for v in SV},
        confusion={f"{x}->{y}": sum(1 for p, q in zip(dg, dm) if p == x and q == y) for x in SV for y in SV if sum(1 for p, q in zip(dg, dm) if p == x and q == y)}, thresholds=th)
json.dump(res, open(RUN / f"eval{a.tag}.json", "w"), indent=1)
print(f"events {N}; compared against {res['compared_against']}")
for fld in ("trigger_location", "trigger_basis"):
    f = res["fields"][fld]; print(f"\n{fld}: mean kappa over categories with >= {a.min_pos} positives {f['kappa_mean_used']:.3f} ({len(f['used'])} cats); over all {f['kappa_mean_all']:.3f}")
    print("| category | golden yes | model yes | acc | precision | recall | kappa |\n|---|---|---|---|---|---|---|")
    for p in f["per_category"]: print(f"| {p['category']} | {p['golden_pos']} | {p['model_pos']} | {p['acc']:.3f} | {p['precision']:.3f} | {p['recall']:.3f} | {p['kappa']:.3f} |")
    print("thresholds:", f["thresholds"])
s = res["fields"]["scope"]; print(f"\nscope: kappa {s['kappa']:.3f}, acc {s['acc']:.3f}; golden {s['golden_dist']}; model {s['model_dist']}\nconfusion: {s['confusion']}\nthresholds: {s['thresholds']}")
if "scope_derived" in res["fields"]:
    d = res["fields"]["scope_derived"]; print(f"\nscope derived from part questions: kappa {d['kappa']:.3f}, acc {d['acc']:.3f}; model {d['model_dist']}\nconfusion: {d['confusion']}\nthresholds: {d['thresholds']}")
