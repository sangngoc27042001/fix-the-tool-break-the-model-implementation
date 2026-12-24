#!/usr/bin/env python3
"""Weekly forward-looking snapshot of per-version npm download counts for the agent CLIs.

WHY THIS MUST RUN EVERY WEEK
----------------------------
`https://api.npmjs.org/versions/<pkg>/last-week` is the ONLY endpoint that splits downloads by
version, and it only ever returns the trailing week. `last-day`, `last-month`, `last-year` and
explicit `<from>:<to>` ranges all return HTTP 404 on that path (measured, see the .md). The
package-level daily series (`downloads/range/<a>:<b>/<pkg>`) goes back years but carries NO version
breakdown. Therefore the "install share by version over time" curve CANNOT be reconstructed
retroactively -- it can only be accumulated forward, one snapshot per week. Every skipped week is a
permanently missing data point for D2 (exposure window), D5 (install-side version distribution) and
D7 (guard scope).

WHAT IT WRITES  (data/npm_snapshots/<YYYY-MM-DD>/)
-------------------------------------------------
  raw/registry/<pkg>.json.gz            full registry document, body archived verbatim (gzipped)
  raw/downloads_versions/<pkg>.json.gz  versions/last-week body, verbatim
  raw/downloads_point/<pkg>.json.gz     downloads/point/last-week body, verbatim (gives the window)
  versions.csv      snapshot_date, package, version, published_at, downloads_last_week
  dist_tags.csv     snapshot_date, package, tag, version
  packages.csv      per-package totals and cross-endpoint reconciliation
  suspect_pinned.csv  diagnostic: single versions with >5% share AND age >180d (see .md caveat 2)
  errors.csv        snapshot_date, package, endpoint, url, http_status, error, attempts
  manifest.json     run metadata, sha256 of every archived body, per-package counts

Idempotent: re-running on the same date rewrites the same directory in place (no duplicate rows,
no dated suffixes). Sequential, one request at a time, with a sleep between requests. Public data
only -- no token, no auth. Stdlib only.

Usage
-----
  python3 scripts/npm_version_snapshot.py                 # snapshot for today (UTC)
  python3 scripts/npm_version_snapshot.py --date 2026-12-11
  python3 scripts/npm_version_snapshot.py --sleep 2.0
  python3 scripts/npm_version_snapshot.py --packages cline,@kilocode/cli
  python3 scripts/npm_version_snapshot.py --slim-registry  # archive only name/dist-tags/time
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SCRIPT_VERSION = "1.0"
# Generic client name on purpose: identifies the tool, carries no personal contact details.
USER_AGENT = f"npm-version-snapshot/{SCRIPT_VERSION} (research data collection; public npm API; no auth)"

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 001_data_crawling
SNAP_ROOT = os.path.join(HERE, "data", "npm_snapshots")

# ---------------------------------------------------------------------------------------------
# Package manifest. Every name below was verified against https://registry.npmjs.org on
# 2026-12-11 (HTTP 200 + repository/maintainers consistent with the upstream project).
# Names that were checked and REJECTED are listed in REJECTED_NAMES and in the .md.
# role: "primary"   = the package the project currently tells users to install
#       "superseded" = older package name, still published and still downloaded
#       "secondary"  = additional genuine package from the same org (smaller / experimental)
# ---------------------------------------------------------------------------------------------
PACKAGES = [
    {"name": "@anthropic-ai/claude-code", "agent": "Claude Code", "role": "primary",
     "note": "verified; repo anthropics/claude-code"},
    {"name": "@openai/codex", "agent": "Codex CLI", "role": "primary",
     "note": "verified; version strings include per-platform variants, e.g. 0.174.0-linux-x64"},
    {"name": "@qwen-code/qwen-code", "agent": "Qwen Code", "role": "primary",
     "note": "verified; repo QwenLM/qwen-code"},
    {"name": "@google/gemini-cli", "agent": "Gemini CLI", "role": "primary",
     "note": "verified; repo google-gemini/gemini-cli. Unscoped 'gemini-cli' is an empty placeholder"},
    {"name": "@opencode/cli", "agent": "opencode", "role": "primary",
     "note": "current name; repo anomalyco/opencode, maintainer thdxr"},
    {"name": "opencode-ai", "agent": "opencode", "role": "superseded",
     "note": "older name, same maintainer; stuck one major behind yet downloaded ~2.9x more than "
             "@opencode/cli -- the gap is itself a finding, keep collecting both"},
    {"name": "cline", "agent": "Cline", "role": "primary",
     "note": "verified; repo cline/cline (apps/cli). CAUTION: this npm name was created 2013-09-04 "
             "by an unrelated project; versions 0.1.0-0.8.2 (2013-2015) are NOT Cline and still draw "
             "downloads -- filter by published_at, not by version string"},
    {"name": "@cline/cli", "agent": "Cline", "role": "secondary",
     "note": "same org (maintainers match 'cline'), repo cline/sdk, self-described [EXPERIMENTAL]"},
    {"name": "@kilocode/cli", "agent": "Kilo Code", "role": "primary",
     "note": "verified; repo Kilo-Org/kilocode. Unscoped 'kilocode' is a 3-version stub, not the agent"},
]

# Checked against the registry and deliberately NOT collected. Kept here so the decision is auditable.
REJECTED_NAMES = {
    "gemini-cli": "HTTP 200 but 0 published versions, no repository -- reserved/empty name, not Gemini CLI",
    "kilocode": "3 versions (last 2025-10-01), no repository, maintainers unrelated to Kilo-Org -- "
                "the real package is @kilocode/cli",
    "claude-dev": "2 versions (2025-04), third-party publisher 'vijjapu'; 'claude-dev' is Cline's "
                  "VS Code extension id, not an npm package Cline publishes",
    "kilo-code": "HTTP 404 -- does not exist",
    "openhands-ai": "HTTP 404 on npm; OpenHands ships on PyPI, out of scope for this script",
    "goose": "out of scope: Goose is not on npm. NOTE the homebrew trap -- brew formula 'goose' is the "
             "database migration tool; the AI agent is the cask 'block-goose'. brew is not covered here",
}

REGISTRY = "https://registry.npmjs.org/{pkg}"
DL_VERSIONS = "https://api.npmjs.org/versions/{pkg}/last-week"
DL_POINT = "https://api.npmjs.org/downloads/point/last-week/{pkg}"

PINNED_SHARE_THRESHOLD = 0.05   # >5% of the package's weekly version-split downloads
PINNED_AGE_DAYS = 180           # and older than 180 days  -> flag as probable pinned mirror / CI


def safe_name(pkg):
    """@scope/name -> scope__name, usable as a filename."""
    return pkg.replace("@", "").replace("/", "__")


def fetch(url, sleep, timeout=90, max_attempts=4):
    """GET url, return (body_bytes, status, error_str, attempts). Never raises.

    Retries only on 429 / 5xx / transport errors. A 404 is a fact about the package, not a
    transient failure, so it is returned immediately for the caller to record.
    """
    attempts = 0
    last_status, last_err = None, None
    while attempts < max_attempts:
        attempts += 1
        req = urllib.request.Request(url, headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                return raw, r.status, None, attempts
        except urllib.error.HTTPError as e:
            last_status, last_err = e.code, f"HTTPError {e.code} {e.reason}"
            if e.code not in (429, 500, 502, 503, 504):
                return None, e.code, last_err, attempts
        except Exception as e:                                  # URLError, socket.timeout, gzip, ...
            last_status, last_err = None, f"{type(e).__name__}: {e}"
        if attempts < max_attempts:
            back = sleep * (2 ** attempts)
            print(f"      retry {attempts}/{max_attempts - 1} in {back:.1f}s ({last_err})", flush=True)
            time.sleep(back)
    return None, last_status, last_err, attempts


def archive(body, path, slim=False):
    """gzip the response body to path; return sha256 of the UNCOMPRESSED body and its length."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = body
    if slim:
        d = json.loads(body)
        out = json.dumps({k: d.get(k) for k in ("name", "dist-tags", "time")},
                         separators=(",", ":"), sort_keys=True).encode()
    tmp = path + ".tmp"
    with gzip.open(tmp, "wb", compresslevel=6) as fh:
        fh.write(out)
    os.replace(tmp, path)
    return hashlib.sha256(out).hexdigest(), len(out)


def write_csv(path, header, rows):
    """Atomic full rewrite -- this is what makes a same-day re-run idempotent."""
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    os.replace(tmp, path)


def days_between(iso_ts, ref_dt):
    try:
        t = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
    return (ref_dt - t).total_seconds() / 86400.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", help="snapshot date YYYY-MM-DD (default: today, UTC)")
    ap.add_argument("--sleep", type=float, default=1.5, help="seconds between requests (default 1.5)")
    ap.add_argument("--packages", help="comma-separated subset of package names to fetch")
    ap.add_argument("--slim-registry", action="store_true",
                    help="archive only name/dist-tags/time from the registry doc instead of the full "
                         "body (~5%% of the size; use only if disk-constrained -- the full body is "
                         "the whole point of raw archiving)")
    ap.add_argument("--out", help="override the snapshot root directory")
    args = ap.parse_args()

    started = datetime.now(timezone.utc)
    snapshot_date = args.date or started.strftime("%Y-%m-%d")
    datetime.strptime(snapshot_date, "%Y-%m-%d")                 # validate, fail loudly
    root = args.out or SNAP_ROOT
    outdir = os.path.join(root, snapshot_date)
    os.makedirs(outdir, exist_ok=True)

    pkgs = PACKAGES
    if args.packages:
        want = {p.strip() for p in args.packages.split(",") if p.strip()}
        pkgs = [p for p in PACKAGES if p["name"] in want]
        missing = want - {p["name"] for p in pkgs}
        if missing:
            sys.exit(f"not in the manifest: {sorted(missing)} "
                     f"(add it to PACKAGES after verifying it on the registry)")
    if not pkgs:
        sys.exit("no packages selected")

    print(f"snapshot {snapshot_date} -> {outdir}")
    print(f"{len(pkgs)} packages, {args.sleep}s between requests, UA={USER_AGENT!r}\n")

    version_rows, tag_rows, pkg_rows, pinned_rows, err_rows = [], [], [], [], []
    files = {}

    for i, spec in enumerate(pkgs, 1):
        pkg = spec["name"]
        enc = urllib.parse.quote(pkg, safe="")
        sn = safe_name(pkg)
        print(f"[{i}/{len(pkgs)}] {pkg}", flush=True)

        bodies = {}
        for endpoint, url_t, subdir in (
            ("registry", REGISTRY, "registry"),
            ("downloads_versions", DL_VERSIONS, "downloads_versions"),
            ("downloads_point", DL_POINT, "downloads_point"),
        ):
            url = url_t.format(pkg=enc)
            body, status, err, attempts = fetch(url, args.sleep)
            time.sleep(args.sleep)
            if body is None:
                err_rows.append([snapshot_date, pkg, endpoint, url, status if status is not None else "",
                                 err or "", attempts])
                print(f"      FAIL {endpoint}: HTTP {status} {err}", flush=True)
                continue
            path = os.path.join(outdir, "raw", subdir, f"{sn}.json.gz")
            try:
                digest, nbytes = archive(body, path, slim=(args.slim_registry and endpoint == "registry"))
            except Exception as e:
                err_rows.append([snapshot_date, pkg, endpoint, url, status, f"archive failed: {e}", attempts])
                print(f"      FAIL archive {endpoint}: {e}", flush=True)
                continue
            files[os.path.relpath(path, outdir)] = {
                "package": pkg, "endpoint": endpoint, "url": url,
                "sha256_uncompressed": digest, "bytes_uncompressed": nbytes,
                "bytes_on_disk": os.path.getsize(path), "slim": bool(args.slim_registry and endpoint == "registry"),
            }
            try:
                bodies[endpoint] = json.loads(body)
            except json.JSONDecodeError as e:
                err_rows.append([snapshot_date, pkg, endpoint, url, status, f"invalid JSON: {e}", attempts])
                print(f"      FAIL parse {endpoint}: {e}", flush=True)

        reg = bodies.get("registry") or {}
        dlv = (bodies.get("downloads_versions") or {}).get("downloads") or {}
        point = bodies.get("downloads_point") or {}

        times = reg.get("time") or {}
        reg_versions = list((reg.get("versions") or {}).keys())
        published = {v: times.get(v, "") for v in reg_versions}
        # Keys present in the download data but absent from the registry. These are NOT all yanked
        # versions: the downloads endpoint derives its keys from request paths, so some are mangled
        # tarball URLs carrying a mirror's tracking query string, e.g.
        #   "1.0.59.tgz?spm=a2ty_o01.<id>&file=claude-code-1.0.59"
        # i.e. the keys are not guaranteed to be valid semver. Archive them, but join on the
        # registry version list before computing anything.
        downloads_only = [v for v in dlv if v not in published]
        for v in downloads_only:
            published[v] = times.get(v, "")

        total = sum(dlv.values())
        for v in sorted(published):
            version_rows.append([snapshot_date, pkg, v, published[v], dlv.get(v, 0)])
            n = dlv.get(v, 0)
            age = days_between(published[v], started) if published[v] else None
            if total and n / total > PINNED_SHARE_THRESHOLD and age is not None and age > PINNED_AGE_DAYS:
                pinned_rows.append([snapshot_date, pkg, v, published[v], n, round(n / total, 6), round(age, 1)])

        for tag, v in sorted((reg.get("dist-tags") or {}).items()):
            tag_rows.append([snapshot_date, pkg, tag, v])

        latest = (reg.get("dist-tags") or {}).get("latest", "")
        pkg_rows.append([
            snapshot_date, pkg, spec["agent"], spec["role"],
            len(reg_versions), len(dlv), len(published), len(downloads_only), total,
            point.get("downloads", ""), point.get("start", ""), point.get("end", ""),
            latest, published.get(latest, ""),
            times.get("created", ""), times.get("modified", ""),
            sum(1 for r in pinned_rows if r[1] == pkg),
        ])
        print(f"      versions(registry)={len(reg_versions)} with_downloads={len(dlv)} "
              f"version_sum={total:,} package_point={point.get('downloads', 'n/a')} "
              f"window={point.get('start', '?')}..{point.get('end', '?')}", flush=True)

    write_csv(os.path.join(outdir, "versions.csv"),
              ["snapshot_date", "package", "version", "published_at", "downloads_last_week"],
              version_rows)
    write_csv(os.path.join(outdir, "dist_tags.csv"),
              ["snapshot_date", "package", "tag", "version"], tag_rows)
    write_csv(os.path.join(outdir, "packages.csv"),
              ["snapshot_date", "package", "agent", "role", "n_versions_registry",
               "n_versions_with_downloads", "n_versions_csv_rows", "n_keys_downloads_only",
               "sum_version_downloads",
               "package_point_downloads", "point_window_start", "point_window_end",
               "latest_version", "latest_published_at", "registry_created", "registry_modified",
               "n_suspect_pinned"], pkg_rows)
    write_csv(os.path.join(outdir, "suspect_pinned.csv"),
              ["snapshot_date", "package", "version", "published_at", "downloads_last_week",
               "share_of_version_sum", "age_days"], pinned_rows)
    write_csv(os.path.join(outdir, "errors.csv"),
              ["snapshot_date", "package", "endpoint", "url", "http_status", "error", "attempts"],
              err_rows)

    finished = datetime.now(timezone.utc)
    manifest = {
        "snapshot_date": snapshot_date,
        "script": os.path.basename(__file__),
        "script_version": SCRIPT_VERSION,
        "user_agent": USER_AGENT,
        "started_utc": started.isoformat(),
        "finished_utc": finished.isoformat(),
        "duration_s": round((finished - started).total_seconds(), 1),
        "sleep_between_requests_s": args.sleep,
        "slim_registry": bool(args.slim_registry),
        "endpoints": {
            "registry": REGISTRY,
            "downloads_versions": DL_VERSIONS,
            "downloads_point": DL_POINT,
        },
        "endpoint_notes": {
            "downloads_versions": "ONLY last-week exists. last-day / last-month / last-year / "
                                  "<from>:<to> all return HTTP 404 on /versions/<pkg>/. The response "
                                  "has no start/end field, so the exact window is not self-described. "
                                  "Its keys come from request paths and are not guaranteed to be "
                                  "semver (mangled mirror tarball URLs appear); join on the registry "
                                  "version list -- see n_keys_downloads_only in packages.csv.",
            "downloads_point": "fetched solely to pin the trailing-week window (start/end) and to give "
                               "a package-level total. Its total does NOT equal sum_version_downloads "
                               "(measured +12% to +28% on the version side); the two endpoints are not "
                               "reconcilable -- never mix them in one ratio.",
            "registry": "full document; 'time' maps version -> publish timestamp, 'dist-tags' maps tag "
                        "-> version. The abbreviated doc (vnd.npm.install-v1+json) omits 'time'.",
        },
        "packages_requested": [p["name"] for p in pkgs],
        "package_notes": {p["name"]: p["note"] for p in pkgs},
        "rejected_names": REJECTED_NAMES,
        "pinned_flag_rule": {"share_gt": PINNED_SHARE_THRESHOLD, "age_days_gt": PINNED_AGE_DAYS,
                             "use": "diagnostic only; requires manual attribution before any "
                                    "percentage is reported"},
        "counts": {"packages_ok": len(pkg_rows), "version_rows": len(version_rows),
                   "dist_tag_rows": len(tag_rows), "suspect_pinned_rows": len(pinned_rows),
                   "errors": len(err_rows)},
        "files": files,
    }
    tmp = os.path.join(outdir, "manifest.json.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=False)
        fh.write("\n")
    os.replace(tmp, os.path.join(outdir, "manifest.json"))

    print(f"\ndone in {manifest['duration_s']}s: {len(pkg_rows)}/{len(pkgs)} packages, "
          f"{len(version_rows):,} version rows, {len(pinned_rows)} pinned-suspect, "
          f"{len(err_rows)} errors -> {outdir}")
    return 1 if err_rows else 0


if __name__ == "__main__":
    sys.exit(main())
