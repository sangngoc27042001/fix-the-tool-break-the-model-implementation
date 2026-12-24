#!/usr/bin/env python3
"""Fetch .github/ISSUE_TEMPLATE/* (and legacy single templates) for each repo."""
import base64, json, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "templates")
os.makedirs(OUT, exist_ok=True)


def api(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    try:
        return json.loads(p.stdout)
    except Exception:
        return None


res = {}
for slug in [l.strip() for l in open(os.path.join(D, "repos.txt")) if l.strip()]:
    got = {}
    listing = api("repos/%s/contents/.github/ISSUE_TEMPLATE" % slug)
    files = []
    if isinstance(listing, list):
        files = [e["path"] for e in listing if e.get("type") == "file"]
    else:
        for cand in [".github/ISSUE_TEMPLATE.md", ".github/issue_template.md",
                     ".github/ISSUE_TEMPLATE/config.yml"]:
            if api("repos/%s/contents/%s" % (slug, cand)):
                files.append(cand)
    for fp in files:
        d = api("repos/%s/contents/%s" % (slug, fp))
        if d and d.get("content"):
            try:
                got[fp] = base64.b64decode(d["content"]).decode("utf-8", "replace")
            except Exception:
                pass
    res[slug] = got
    sys.stderr.write("%s: %d template files\n" % (slug, len(got)))

with open(os.path.join(OUT, "templates.json"), "w") as f:
    json.dump(res, f, ensure_ascii=False)
print("wrote", os.path.join(OUT, "templates.json"))
