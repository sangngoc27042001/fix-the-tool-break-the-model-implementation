#!/usr/bin/env python3
"""Classify closed issues by closing verdict + attribution + model-identifier shape.

Rules (deliberately conservative; every firing records WHICH pattern and WHERE):
  - NR / NEEDINFO / STALE patterns are matched on LABELS and on the LAST 3 COMMENTS only,
    never on the issue body (bodies contain the template header "Steps to reproduce",
    which would be a pure word-form false positive).
  - Model-identifier extraction runs on the issue BODY only.
"""
import gzip, json, os, re, sys, collections

D = os.path.dirname(os.path.abspath(__file__))
ISS = os.path.join(D, "issues")

TIERS = json.load(open(os.path.join(D, "tiers.json")))

NR = [
 ("nr_cant_reproduce", r"\b(?:can(?:'|’|)t|cannot|can\s+not|could\s*n(?:'|’|)t|could\s+not|unable\s+to|not\s+able\s+to|fail(?:ed|s)?\s+to|didn(?:'|’|)t\s+manage\s+to)\s+(?:re)?produce\b"),
 ("nr_cant_replicate", r"\b(?:can(?:'|\u2019|)t|cannot|can\s+not|could\s*n(?:'|\u2019|)t|could\s+not|unable\s+to|not\s+able\s+to|fail(?:ed|s)?\s+to)\s+replicat\w*"),
 ("nr_cant_repro",    r"\b(?:can(?:'|’|)t|cannot|unable\s+to|no|not|couldn(?:'|’|)t)\s+repro\b"),
 ("nr_not_reproducible", r"\bnot\s+(?:be\s+)?reproducible\b|\bnon[-\s]?reproducible\b|\birreproducible\b|\bunreproducible\b"),
 ("nr_no_longer",     r"\bno\s+longer\s+(?:able\s+to\s+)?reproduc\w*|\bcan\s+no\s+longer\s+reproduc\w*"),
 ("nr_doesnt_reproduce", r"\b(?:does\s*n(?:'|’|)t|does\s+not|do\s+not|don(?:'|’|)t)\s+reproduce\b"),
 ("nr_unable_repro_zh", r"无法复现|不能复现|复现不了|没有复现|无法重现|重现不了"),
 ("nr_cannot_confirm", r"\b(?:cannot|can(?:'|’|)t|unable\s+to)\s+(?:confirm|observe|see)\s+(?:this|the\s+(?:issue|bug|problem|behaviou?r))\b"),
]

NEEDINFO = [
 ("ni_more_info", r"\b(?:need|require)s?\s+(?:more|additional|further)\s+(?:info|information|details?|context)\b|\b(?:more|additional|further)\s+(?:info|information|details?)\s+(?:is|are)?\s*(?:needed|required)\b"),
 ("ni_insufficient", r"\binsufficient\s+(?:info|information|details?)\b|\bnot\s+enough\s+(?:info|information|details?)\b"),
 ("ni_no_repro_given", r"\bwithout\s+(?:a\s+)?(?:repro(?:duction)?|minimal\s+example|more\s+info)\b|\bno\s+(?:repro(?:duction)?|reproducer)\s+(?:was\s+)?(?:provided|given|supplied)\b"),
 ("ni_awaiting", r"\bawaiting\s+(?:a\s+)?(?:response|reply|repro\w*|more\s+info)\b|\bno\s+response\s+from\s+(?:the\s+)?(?:reporter|author|OP|original\s+poster)\b"),
 ("ni_please_provide_repro", r"\b(?:please|could\s+you|can\s+you)\b[^.\n]{0,80}\b(?:provide|share|attach|give\s+us)\b[^.\n]{0,80}\b(?:repro\w*|minimal\s+(?:example|reproduction)|steps)\b"),
 ("ni_minimal_repro", r"\bminimal\s+(?:reproduc\w+|repro\b|example)\b"),
]

STALE = [
 ("st_stale_label_text", r"\bstale\b"),
 ("st_inactivity", r"\b(?:in)?activity\b[^.\n]{0,40}\bclos|\bclos\w*[^.\n]{0,40}\b(?:in)?activity\b|\bno\s+(?:further\s+)?activity\b"),
 ("st_autoclose", r"\b(?:automatically|auto[-\s]?)clos\w*\b"),
]

# attribution: the cell that is structurally impossible in non-LLM software
MODELSIDE = [
 ("ms_model_changed", r"\bmodel\s+(?:was\s+|has\s+been\s+|have\s+been\s+|got\s+|been\s+|is\s+now\s+)?(?:updated|update|changed|change|upgraded|deprecat\w*|retired|sunset\w*|swapped|replaced|removed)\b"),
 ("ms_provider_fixed", r"\b(?:provider|upstream|vendor|the\s+API|openai|anthropic|google|deepseek|mistral|groq|venice|bedrock|vertex|azure)\b[^.\n]{0,60}\b(?:has\s+)?(?:fixed|changed|updated|added\s+support|resolved|rolled\s+out|patched)\b"),
 ("ms_theyve_fixed", r"\bthey(?:'|’|)ve\s+(?:added|fixed|changed|updated|resolved)\b|\bthey\s+(?:have\s+)?(?:added|fixed|changed|updated|resolved)\s+(?:support|it|this)\b"),
 ("ms_server_side", r"\bserver[-\s]?side\s+(?:change|fix|update|issue)\b|\bon\s+(?:their|the\s+provider(?:'|’)?s?)\s+(?:end|side)\b"),
 ("ms_snapshot", r"\bdated\s+snapshot\b|\bmodel\s+snapshot\b|\bsnapshot\s+(?:id|version)\b"),
 ("ms_silent", r"\bsilent(?:ly)?\s+(?:updat\w*|chang\w*|swap\w*)\b"),
 ("ms_version_change", r"\bnew\s+model\s+version\b|\bmodel\s+version\s+(?:chang|bump|differ)\w*\b"),
]

NONDET_HARD = [
 ("nd_nondeterministic", r"\bnon[-\s]?determinis\w*\b|\bnot\s+determinis\w*\b|\black\s+of\s+determinism\b"),
 ("nd_flaky", r"\bflak(?:y|iness|ey)\b"),
 ("nd_intermittent", r"\bintermittent\w*\b|\bsporadic\w*\b"),
 ("nd_random", r"\brandom(?:ly|ness)?\b|\bstochastic\b|\btemperature\s*[=:]?\s*0\b"),
 ("nd_pct_of_time", r"\b\d{1,3}\s?%\s+of\s+the\s+time\b"),
]
NONDET_SOFT = [
 ("nd_sometimes", r"\bsometimes\b|\boccasionally\b|\bnot\s+always\b|\bnot\s+every\s+time\b|\bevery\s+(?:now\s+and\s+then|other\s+time)\b|\bhit\s+or\s+miss\b|\bon\s+and\s+off\b"),
]

# the inverse inference: the bug is declared gone WITHOUT a code change
SELFGONE = [
 ("sg_went_away", r"\b(?:went|goes)\s+away\s+(?:on\s+its\s+own|by\s+itself|now)?\b|\bresolved\s+itself\b|\bfixed\s+itself\b|\bself[-\s]?resolv\w*\b|\bdisappeared\s+(?:on\s+its\s+own|by\s+itself)?\b"),
 ("sg_works_now", r"\b(?:works?|working)\s+(?:fine\s+|ok\s+|correctly\s+)?(?:now|again)\b|\bno\s+longer\s+(?:happen\w*|occur\w*|an\s+issue|a\s+problem|see(?:ing)?\s+(?:this|it))\b"),
 ("sg_seems_fixed", r"\bseems?\s+(?:to\s+be\s+)?(?:fixed|resolved|gone|ok(?:ay)?)\b|\bappears?\s+(?:to\s+be\s+)?(?:fixed|resolved|gone)\b"),
 ("sg_no_change", r"\bwithout\s+(?:any\s+)?(?:code\s+)?chang\w*\b|\bnothing\s+(?:was\s+)?chang\w*\b|\bno\s+(?:code\s+)?chang\w*\s+(?:on\s+our\s+(?:end|side)|were\s+made|was\s+made)\b|\bI\s+did\s*n(?:'|’|)t\s+chang\w*\b"),
]

def compile_all(pats):
    return [(n, re.compile(p, re.I)) for n, p in pats]

NR_C, NI_C, ST_C = compile_all(NR), compile_all(NEEDINFO), compile_all(STALE)
MS_C, NDH_C, NDS_C = compile_all(MODELSIDE), compile_all(NONDET_HARD), compile_all(NONDET_SOFT)
SG_C = compile_all(SELFGONE)

WFM = [
 ("wfm_works_for_me", r"(?<!not )(?<!n't )(?<!n\u2019t )\bworks?\s+(?:fine\s+|ok\s+|well\s+)?(?:for|on)\s+me\b|\bworks?\s+on\s+my\s+machine\b|\bWFM\b"),
]
WFM_NEG = re.compile(r"\b(?:does\s*n(?:'|\u2019|)t|does\s+not|did\s*n(?:'|\u2019|)t|did\s+not|do\s*n(?:'|\u2019|)t|do\s+not|never)\s+work\w*\s+(?:for|on)\s+me\b", re.I)

WFM_C = compile_all(WFM)

BOT = re.compile(r"\[bot\]$|^github-actions$|^dependabot|^renovate|^stale|^codecov|^linear", re.I)

# model identifier shapes
DATED = re.compile(r"\b[a-z][a-z0-9.]*(?:[-_][a-z0-9.]+)*[-_](?:20\d{6}|20\d{2}[-_]\d{2}[-_]\d{2}|\d{4})\b", re.I)
MODEL_TOK = re.compile(
  r"\b("
  r"gpt-[0-9][\w.\-]*|o[134](?:-[\w.\-]+)?|chatgpt-[\w.\-]+|"
  r"claude-[\w.\-]+|"
  r"gemini-[\w.\-]+|"
  r"deepseek[\w.\-]*|"
  r"qwen[\w.\-]*|"
  r"llama-?[\w.\-]*|"
  r"mistral[\w.\-]*|mixtral[\w.\-]*|codestral[\w.\-]*|"
  r"grok-[\w.\-]*|"
  r"kimi-[\w.\-]*|glm-[\w.\-]*|minimax[\w.\-]*|"
  r"gpt-oss[\w.\-]*|"
  r"command-r[\w.\-]*|"
  r"sonnet[\w.\-]*|opus[\w.\-]*|haiku[\w.\-]*"
  r")\b", re.I)
# A 4-digit suffix only counts as a dated snapshot if it parses as MMDD (e.g. -0613, -1106).
# This rejects context-length suffixes such as llama3-70b-8192, which the naive \d{4} rule ate.
SNAP_SUFFIX = re.compile(r"[-_](?:20\d{6}|20\d{2}[-_]\d{2}[-_]\d{2}|(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01]))(?:[-_]v\d+)?$", re.I)
LATEST_ALIAS = re.compile(r"[-_](?:latest|preview|exp|experimental)\b", re.I)
# tool / repo / label names that the family regex catches but which are not model identifiers
STOP = set("""qwen-code qwenlm claude-code llama.cpp llama-cpp gpt-engineer gpt-pilot
qwen-main-ci-failure qwen-main-ci-failure-test qwen-managed-agent-ci-failure
qwen-main-ci-failure-occurrences qwen-main-ci-failure-sig gpt-researcher
claude-code-action claude-code-router opus-mt grok-cli qwen-agent qwen-vl-utils""".split())


def is_model_id(t):
    """A token counts as a model identifier only if it carries a digit (so bare family
    words like `sonnet`, `deepseek`, `qwen` do not count) and is not a known tool name."""
    if t in STOP:
        return False
    if "ci-failure" in t:
        return False
    return any(ch.isdigit() for ch in t)


def fire(compiled, text):
    out = []
    for n, rx in compiled:
        if rx.search(text):
            out.append(n)
    return out


def analyze_repo(path):
    slug = os.path.basename(path).replace(".jsonl.gz", "").replace("__", "/")
    tier = TIERS.get(slug, "?")
    rows = []
    with gzip.open(path, "rt") as f:
        for line in f:
            d = json.loads(line)
            labels = [l["name"] for l in d["labels"]["nodes"]]
            labtxt = " ; ".join(labels)
            cmts = d["comments"]["nodes"]
            ctxt = "\n".join((c.get("body") or "") for c in cmts)
            body = d.get("body") or ""
            verdict_txt = labtxt + "\n" + ctxt
            nr = fire(NR_C, verdict_txt)
            ni = fire(NI_C, verdict_txt)
            st = fire(ST_C, verdict_txt)
            # where did NR fire
            nr_in_label = bool(fire(NR_C, labtxt))
            nr_human = False
            nr_which = []
            for c in cmts:
                hit = fire(NR_C, c.get("body") or "")
                if hit:
                    nr_which.append({"author": (c.get("author") or {}).get("login"),
                                     "bot": bool(BOT.search(((c.get("author") or {}).get("login") or ""))),
                                     "pats": hit})
                    if not BOT.search(((c.get("author") or {}).get("login") or "")):
                        nr_human = True
            ms = fire(MS_C, verdict_txt + "\n" + body)
            ndh = fire(NDH_C, verdict_txt + "\n" + body)
            nds = fire(NDS_C, verdict_txt + "\n" + body)
            sg = fire(SG_C, ctxt)
            wfm = fire(WFM_C, verdict_txt) if not WFM_NEG.search(verdict_txt) else []
            # model identifiers in body
            toks = set(m.group(1).lower().rstrip(".,;:)") for m in MODEL_TOK.finditer(body))
            toks = set(t for t in toks if is_model_id(t))
            dated = sorted(t for t in toks if SNAP_SUFFIX.search(t))
            latest = sorted(t for t in toks if LATEST_ALIAS.search(t))
            rows.append({
                "slug": slug, "tier": tier, "n": d["number"],
                "created": d["createdAt"], "closed": d["closedAt"],
                "reason": d.get("stateReason"), "labels": labels,
                "ncomments": d["comments"]["totalCount"],
                "nr": nr, "nr_in_label": nr_in_label, "nr_human": nr_human,
                "nr_where": nr_which,
                "ni": ni, "st": st, "ms": ms, "ndh": ndh, "nds": nds, "sg": sg, "wfm": wfm,
                "models": sorted(toks), "dated": dated, "latest": latest,
                "author_bot": bool(BOT.search(((d.get("author") or {}).get("login")) or "")),
            })
    return slug, tier, rows


if __name__ == "__main__":
    allrows = []
    for fn in sorted(os.listdir(ISS)):
        if not fn.endswith(".jsonl.gz"):
            continue
        slug, tier, rows = analyze_repo(os.path.join(ISS, fn))
        allrows += rows
        sys.stderr.write("%s (%s): %d\n" % (slug, tier, len(rows)))
    with gzip.open(os.path.join(D, "classified.jsonl.gz"), "wt") as f:
        for r in allrows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("rows", len(allrows))
