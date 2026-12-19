"""Tell Bing (and other IndexNow search engines) which pages of midnightsatellite.space changed.

Reads every page listed in the site's sitemaps, compares each page with the copy
seen on the last run (a hash kept in STATE_FILE), and sends only the new or
changed addresses to IndexNow. The first run, with no saved state, sends them all.

Usage: python3 scripts/indexnow.py [--dry-run]
"""
import hashlib
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HOST = "midnightsatellite.space"
KEY = "a1e0e68a915c69969b55277ed3ad047d"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
SITEMAPS = [
    f"https://{HOST}/sitemap.xml",
    f"https://{HOST}/space/sitemap.xml",
    f"https://{HOST}/explorer/sitemap.xml",
]
STATE_FILE = os.environ.get("INDEXNOW_STATE", ".indexnow-state.json")
UA = "midnightsatellite-indexnow/1.0"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def sitemap_urls():
    urls = []
    for sm in SITEMAPS:
        try:
            _, body = get(sm)
        except Exception as e:
            print(f"Could not read {sm}: {e}")
            continue
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body.decode("utf-8", "replace")):
            loc = loc.replace("&amp;", "&")
            if loc.startswith(f"https://{HOST}/") and loc not in urls:
                urls.append(loc)
    return urls


def page_hash(url):
    try:
        status, body = get(url)
    except Exception as e:
        print(f"Skipped {url}: {e}")
        return url, None
    if status != 200:
        return url, None
    return url, hashlib.sha256(body).hexdigest()


def main():
    dry_run = "--dry-run" in sys.argv
    urls = sitemap_urls()
    print(f"{len(urls)} pages in the sitemaps")
    if not urls:
        return

    try:
        with open(STATE_FILE) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}

    with ThreadPoolExecutor(max_workers=8) as pool:
        new = {u: h for u, h in pool.map(page_hash, urls) if h}

    changed = [u for u, h in new.items() if old.get(u) != h]
    print(f"{len(changed)} new or changed pages")
    for u in changed[:20]:
        print("  " + u)
    if len(changed) > 20:
        print(f"  ... and {len(changed) - 20} more")

    if changed and not dry_run:
        payload = json.dumps({
            "host": HOST,
            "key": KEY,
            "keyLocation": KEY_LOCATION,
            "urlList": changed[:10000],
        }).encode()
        req = urllib.request.Request(
            "https://api.indexnow.org/indexnow",
            data=payload,
            headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"IndexNow answered {r.status}")
        except urllib.error.HTTPError as e:
            print(f"IndexNow answered {e.code}: {e.read()[:300]!r}")
            sys.exit(1)

    if not dry_run:
        with open(STATE_FILE, "w") as f:
            json.dump(new, f, indent=0, sort_keys=True)


if __name__ == "__main__":
    main()
