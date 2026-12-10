#!/usr/bin/env python3
"""Measure what the desktop homepage of https://sanoj.dev/ downloads, file by file.

Method (2026-12-10, run from the sine-portfolio repo root):
- Live files are fetched with Accept-Encoding: identity, so sizes are
  uncompressed bytes as served: the HTML, the font, the Cloudflare beacon
  file, the three linked favicons, and the three data files the desktop
  homepage fetches (layout-wide.json, glyphs-used.json, portraits.json).
- JavaScript is measured from dist/: every module reachable from
  dist/app/main.js by following ES imports. One file in dist,
  widgets/loader/main.js, is a standalone entry not imported by the homepage
  and is counted separately, not in the total.
- The beacon is NOT in the site's own HTML (grep the repo: no tag, no
  reference). Cloudflare injects it at the edge for browser traffic. The
  script fetches the file itself to size it, and the total is also printed
  without it, because whether a given visit downloads it depends on
  Cloudflare's edge injection, which an automated fetch cannot observe
  (this morning's fetches got Cloudflare's bot-check script instead).

Usage: python3 check-homepage-downloads.py [--dist DIR] [--out FILE]
Writes the table to stdout and the raw numbers to
check-homepage-downloads.json (or --out) next to the script.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

BASE = "https://sanoj.dev"

LIVE_FILES = [
    ("HTML", "/"),
    ("Font (JosefinSans-VF.ttf)", "/assets/fonts/JosefinSans-VF.ttf"),
    ("Cloudflare beacon (beacon.min.js)", "https://static.cloudflareinsights.com/beacon.min.js"),
    ("main.js (entry point)", "/app/main.js"),
    ("favicon.svg", "/assets/favicon.svg"),
    ("favicon-32.png", "/assets/favicon-32.png"),
    ("apple-touch-icon.png", "/assets/apple-touch-icon.png"),
    ("layout-wide.json", "/data/layout-wide.json"),
    ("glyphs-used.json", "/data/glyphs-used.json"),
    ("portraits.json", "/data/portraits.json"),
    ("layout-narrow.json (phone only, for reference)", "/data/layout-narrow.json"),
]

UA = {"User-Agent": "homepage-download-audit/1.0"}


def fetch_size(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return len(resp.read()), resp.status


def reachable_js(dist):
    """All JS modules reachable from dist/app/main.js, following ES imports."""
    mods = {}
    for dirpath, _, filenames in os.walk(dist):
        for name in filenames:
            if name.endswith(".js"):
                path = os.path.join(dirpath, name)
                with open(path, encoding="utf-8", errors="ignore") as fh:
                    mods[path] = fh.read()
    import_re = re.compile(r"""from['"]([^'"]+)['"]""")

    def resolve(base, spec):
        if spec.startswith("/"):
            return os.path.join(dist, spec.lstrip("/"))
        if spec.startswith("."):
            path = os.path.normpath(os.path.join(os.path.dirname(base), spec))
            return path if path.endswith(".js") else path + ".js"
        return None

    seen = set()
    stack = [os.path.join(dist, "app", "main.js")]
    while stack:
        cur = stack.pop()
        if cur in seen or cur not in mods:
            continue
        seen.add(cur)
        for spec in import_re.findall(mods[cur]):
            target = resolve(cur, spec)
            if target:
                stack.append(target)
    return seen, set(mods)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", default="dist")
    parser.add_argument("--out", default="check-homepage-downloads.json")
    args = parser.parse_args()

    rows = []
    for label, path in LIVE_FILES:
        url = path if path.startswith("http") else BASE + path
        try:
            size, status = fetch_size(url)
        except Exception as exc:  # noqa: BLE001 - report and keep going
            print(f"FAILED {label}: {exc}", file=sys.stderr)
            continue
        rows.append({"file": label, "url": url, "bytes": size, "status": status})

    reachable, all_mods = reachable_js(args.dist)
    js_bytes = sum(os.path.getsize(p) for p in reachable)
    unreached = sorted(all_mods - reachable)
    unreached_bytes = sum(os.path.getsize(p) for p in unreached)

    by_label = {r["file"]: r["bytes"] for r in rows}
    total = (
        by_label["HTML"]
        + by_label["Font (JosefinSans-VF.ttf)"]
        + by_label["Cloudflare beacon (beacon.min.js)"]
        + js_bytes
        + by_label["layout-wide.json"]
        + by_label["glyphs-used.json"]
        + by_label["portraits.json"]
        + by_label["favicon.svg"]
        + by_label["favicon-32.png"]
        + by_label["apple-touch-icon.png"]
    )
    result = {
        "files": rows,
        "js_modules_reachable": len(reachable),
        "js_bytes_reachable": js_bytes,
        "js_files_not_loaded": [
            {"file": p, "bytes": os.path.getsize(p)} for p in unreached
        ],
        "js_bytes_not_loaded": unreached_bytes,
        "total_desktop_bytes": total,
        "total_desktop_bytes_without_beacon": total
        - by_label["Cloudflare beacon (beacon.min.js)"],
        "total_desktop_kb": round(total / 1024, 1),
    }

    print(f"{'file':45s} {'bytes':>9s}")
    for r in rows:
        print(f"{r['file']:45s} {r['bytes']:9d}")
    print(f"{'JS modules reachable from main.js':45s} {js_bytes:9d}")
    print(f"{'JS shipped but not loaded':45s} {unreached_bytes:9d}")
    print(f"{'TOTAL (desktop first load)':45s} {total:9d}")
    print(
        f"{'TOTAL without Cloudflare beacon':45s} "
        f"{result['total_desktop_bytes_without_beacon']:9d}"
    )

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
