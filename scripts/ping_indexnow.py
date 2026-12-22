#!/usr/bin/env python3
"""Tell search engines which pages changed, so new entries get picked up in hours instead of weeks.

Usage:  python scripts/ping_indexnow.py <old sitemap.xml>            # sends the pages whose date changed
        python scripts/ping_indexnow.py <old sitemap.xml> --dry-run  # only prints how many

IndexNow (https://www.indexnow.org) is used by Bing, Yandex, Naver and others; Bing's index also feeds
several AI assistants. Google doesn't use it and reads the sitemap instead. The key isn't a secret: it's
published at /<key>.txt to prove the request comes from whoever runs the site.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
HOST = "undumployed.vercel.app"


def dates(path: Path) -> dict[str, str]:
    return dict(re.findall(r"<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?", path.read_text(encoding="utf-8"))) if path.exists() else {}


def main():
    key = next(p.stem for p in SITE.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
    before, now = dates(Path(sys.argv[1])), dates(SITE / "sitemap.xml")
    changed = [u for u, d in now.items() if before.get(u) != d] + [u for u in before if u not in now]
    print(f"{len(changed)} pages changed")
    if not changed or "--dry-run" in sys.argv:
        return
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": changed[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow answered", r.status)


if __name__ == "__main__":
    main()
