#!/usr/bin/env python3
"""Give every entry its own address that search engines and link previews can read.

Usage:  python scripts/build_pages.py            # writes the files below
        python scripts/build_pages.py --check    # exit 1 if any are stale

The site is one app, so every address loads the same index.html and the app opens the right view
(an opportunity opens in the side panel over the list). This script writes a copy of index.html for
each address with that entry's own title, description and preview tags, plus a plain-text summary
for anything that doesn't run JavaScript. Visitors never see the summary: the app replaces it.

  site/o/<anchor>.html      one per opportunity      served at /o/<anchor>
  site/e/<anchor>.html      one per event            served at /e/<anchor>
  site/<section>.html       browse, deadlines, …     served at /<section>
  site/guide/<slug>.html    one per guide            served at /guide/<slug>
  site/sitemap.xml, site/robots.txt

build_site_data.py runs this at the end, so you rarely need to call it yourself.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
URL = "https://undumployed.vercel.app"

SECTIONS = {
    "browse": ("Opportunities", "Search every internship, fellowship, scholarship, competition and startup program in the list, with filters for your stage, field, funding and deadline."),
    "hiring": ("Hiring now", "Internships, new-grad roles and jobs open right now at big tech, quant firms, fintech, product companies and startups, pulled from their own job boards every few hours."),
    "deadlines": ("Deadlines", "Every dated deadline in the list, month by month."),
    "events": ("Events", "Conferences, expos, college fests and festivals, with free tickets, volunteer passes and travel grants for students."),
    "perks": ("Perks", "Free and discounted tools, credits and subscriptions for students."),
    "guides": ("Guides", "How to apply: the application kit, cold-emailing professors, interviews and tests, visas on an Indian passport, and a year-by-year timeline."),
}


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def clip(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def page(template: str, path: str, title: str, desc: str, body: str) -> str:
    url = URL + path
    out = template
    out = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", out, count=1, flags=re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', out, count=1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', out, count=1)
    out = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', out, count=1)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', out, count=1)
    out = out.replace('<main id="main" class="main" tabindex="-1"></main>',
                      f'<main id="main" class="main" tabindex="-1"><article class="seo-copy container">{body}</article></main>', 1)
    return out


def opportunity(o: dict) -> tuple[str, str, str]:
    title = f"{o['name']} · undumployed"
    deadline = f"Deadline: {o['deadline']}." if o.get("deadline") else ""
    funded = re.sub(r"[✅❌⚠️]\s*", "", o.get("funded") or "")
    desc = clip(" ".join(x for x in [deadline, f"{funded}." if funded else "", o.get("what", "")] if x), 158)
    facts = " · ".join(x for x in [o.get("categoryLabel"), o.get("deadline") and f"Deadline {o['deadline']}", funded, o.get("who")] if x)
    body = (f"<h1>{esc(o['name'])}</h1><p>{esc(facts)}</p><p>{esc(o.get('what'))}</p>"
            + (f"<p><strong>Reality check:</strong> {esc(o.get('reality'))}</p>" if o.get("reality") else "")
            + (f'<p><a href="{esc(o["applyUrl"])}">Official page</a></p>' if o.get("applyUrl") else ""))
    return title, desc, body


def event(e: dict) -> tuple[str, str, str]:
    title = f"{e['name']} · undumployed"
    desc = clip(" ".join(x for x in [e.get("dates"), e.get("location") and f"in {e['location']}.", e.get("studentAngle") or e.get("what")] if x), 158)
    facts = " · ".join(x for x in [e.get("kindLabel"), e.get("dates"), e.get("location"), e.get("cost")] if x)
    body = (f"<h1>{esc(e['name'])}</h1><p>{esc(facts)}</p><p>{esc(e.get('what'))}</p>"
            + (f"<p><strong>For students:</strong> {esc(e.get('studentAngle'))}</p>" if e.get("studentAngle") else "")
            + (f'<p><a href="{esc(e["applyUrl"])}">Official page</a></p>' if e.get("applyUrl") else ""))
    return title, desc, body


def build() -> dict[Path, str]:
    template = (SITE / "index.html").read_text(encoding="utf-8")
    data = SITE / "data"
    opps = json.loads((data / "opportunities.json").read_text(encoding="utf-8"))
    events = json.loads((data / "events.json").read_text(encoding="utf-8"))
    guides = json.loads((data / "meta.json").read_text(encoding="utf-8"))["guides"]
    files: dict[Path, str] = {}
    urls = ["/"]
    for kind, items, make in (("o", [o for o in opps if not o.get("isNote")], opportunity), ("e", events, event)):
        seen = set()
        for it in items:
            slug = it["anchor"]
            if slug in seen:
                sys.exit(f"two {kind}/ entries share the address /{kind}/{slug}: rename one heading")
            seen.add(slug)
            title, desc, body = make(it)
            files[SITE / kind / f"{slug}.html"] = page(template, f"/{kind}/{slug}", title, desc, body)
            urls.append(f"/{kind}/{slug}")
    for name, (label, desc) in SECTIONS.items():
        files[SITE / f"{name}.html"] = page(template, f"/{name}", f"{label} · undumployed", desc, f"<h1>{esc(label)}</h1><p>{esc(desc)}</p>")
        urls.append(f"/{name}")
    for g in guides:
        desc = clip(g.get("description") or g["title"], 158)
        files[SITE / "guide" / f"{g['slug']}.html"] = page(template, f"/guide/{g['slug']}", f"{g['title']} · undumployed", desc,
                                                          f"<h1>{esc(g['title'])}</h1><p>{esc(desc)}</p>")
        urls.append(f"/guide/{g['slug']}")
    files[SITE / "sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                   + "".join(f"<url><loc>{URL}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    files[SITE / "robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n"
    return files


def main():
    check = "--check" in sys.argv
    files = build()
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    # pages for entries that no longer exist
    owned = {SITE / "o", SITE / "e", SITE / "guide"}
    orphans = [p for d in owned if d.exists() for p in d.glob("*.html") if p not in files]
    if check:
        ok = not stale and not orphans
        print("pages are up to date" if ok else f"pages are stale ({len(stale)} changed, {len(orphans)} orphaned) - run: python scripts/build_site_data.py")
        return ok
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(files[p], encoding="utf-8", newline="\n")
    for p in orphans:
        p.unlink()
    print(f"wrote pages: {len(files) - 2} addresses ({len(stale)} changed, {len(orphans)} removed), sitemap.xml, robots.txt")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
