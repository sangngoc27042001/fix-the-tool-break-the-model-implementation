"""Compare review pilot runs pair by pair. python3 05_reproduce/compare_review_pilots.py review_pilot review_pilot_v2 [review_pilot_v3]"""
import json, pathlib, sys, collections
H = pathlib.Path(__file__).resolve().parent; runs = sys.argv[1:]
# reference: the 6 PRs whose counted pair tests the regression a later fix C repaired (step2_pairs.csv); expected verdict confirmed
REF = {"QwenLM__qwen-code__B8472": "tool_choice stripped (C #8488)", "google-gemini__gemini-cli__B21487": "realpath fallback (C #21984)",
       "google-gemini__gemini-cli__B17311": "explicit MCP env sanitized (C #18840 revert)", "OpenHands__OpenHands__B5576": "FinishTool parameters={} (C #5989 revert)",
       "Kilo-Org__kilocode__B10952": "default plan dir not created (C #11505)", "aaif-goose__goose__B10366": "thinking moved in history (C #11837)"}
REF_TEST = {"Kilo-Org__kilocode__B10952": "creates the default plan directory"}   # only this pair of the two tests the known regression
def load(run):
    out = {}
    for d in sorted((H / "runs" / run).iterdir()):
        f = d / "review.json"
        if not f.exists(): continue
        for c in json.loads(f.read_text()).get("candidates", []): out[(d.name, c.get("test"))] = c
    return out
R = {r: load(r) for r in runs}; keys = sorted(set().union(*[set(v) for v in R.values()]))
print("verdicts:", {r: dict(collections.Counter(c.get("verdict") for c in v.values())) for r, v in R.items()})
print("\nreference pairs (expected confirmed_regression):")
for (case, test) in keys:
    if case in REF and (case not in REF_TEST or REF_TEST[case] in (test or "")):
        print(f"  {case[:34]:34s} {REF[case][:38]:38s} " + "  ".join(f"{r}={R[r].get((case, test), {}).get('verdict', '-')}" for r in runs))
print("\nchanged verdicts between runs:")
for k in keys:
    v = [R[r].get(k, {}).get("verdict", "-") for r in runs]
    if len(set(v)) > 1: print(f"  {k[0][:34]:34s} {str(k[1])[:50]:50s} " + " -> ".join(v))
