"""Shared paths and helpers for exp01."""
import csv, json, pathlib, re
EXP = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = EXP.parent.parent / "002_generalization_candidates" / "golden_step1"
SYSTEM_PROMPT = GOLDEN / "step1_system_prompt.md"   # the Step 1 screening prompt (copy of spec/proposal/idea4/prompts/step1_screening/system_prompt.md)
REVIEW_CSV = GOLDEN / "golden_step1_review.csv"
slug = lambda model: model.replace("/", "__")

def load_env(path=EXP / ".env"):
    """Read KEY=VALUE lines from the experiment's .env into os.environ (an existing environment variable wins)."""
    import os
    if not path.exists(): return
    for ln in path.read_text().splitlines():
        k, sep, v = ln.strip().partition("=")
        if sep and k and not k.startswith("#") and v.strip() and k not in os.environ: os.environ[k.strip()] = v.strip().strip('"').strip("'")

def cases():
    """[(case_name, input_text_path)] in golden-set order."""
    man = json.load(open(GOLDEN / "manifest.json"))
    return [(m["name"], GOLDEN / "inputs" / f"{m['name']}.txt") for m in man]

def reference(kind):
    """{case: 'yes'|'no'} and a description of what the labels are.
    kind='opus'  -> Claude Opus draft labels (all 368, NOT human-verified)
    kind='human' -> Sang's labels, only rows with human_verified=1"""
    rows = list(csv.DictReader(open(REVIEW_CSV)))
    if kind == "opus":
        lab = {r["case"]: r["draft_label"] for r in rows if r["draft_label"] in ("yes", "no")}
        ver = "v2" if (GOLDEN / "CHANGES_v2.md").exists() else "v1"
        return lab, (f"golden-set labels {ver} (Claude Opus drafts" + (", revised under prompt v2 after review" if ver == "v2" else "") + "; not human-verified)")
    if kind == "human":
        lab = {r["case"]: r["human_label"].strip().lower() for r in rows if r.get("human_verified") == "1" and r["human_label"].strip().lower() in ("yes", "no")}
        return lab, f"human labels (Sang, human_verified=1, n={len(lab)})"
    raise ValueError(kind)

def parse_verdict(text):
    """-> (label, yes_score, parsed_json) or (None, None, None)."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m: return None, None, None
    try: j = json.loads(m.group(0), strict=False)
    except Exception: return None, None, None
    v = j.get("verdict")
    if isinstance(v, list):
        sc = {str(x.get("value")).lower(): x.get("score") for x in v if isinstance(x, dict)}
        y = sc.get("yes")
        if isinstance(y, (int, float)): return ("yes" if y > 50 else "no"), y, j
    if isinstance(v, str) and v.lower() in ("yes", "no"): return v.lower(), None, j
    return None, None, j

def view_models(name):
    """Model ids of a named comparison view in models.json["views"] (None when name is empty)."""
    if not name: return None
    v = json.load(open(EXP / "src" / "models.json")).get("views", {}).get(name)
    if not v: raise SystemExit(f"no view '{name}' in src/models.json")
    return set(v["models"])
