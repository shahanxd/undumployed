#!/usr/bin/env python3
"""Give everything on the site its own address that search engines, AI assistants and link previews can read.

Usage:  python scripts/build_pages.py            # writes the files below
        python scripts/build_pages.py --check    # exit 1 if any are stale

The site is one app, so every address loads the same index.html and the app opens the right view
(an opportunity opens in the side panel over the list). This script writes a copy of index.html for
each address with its own title, description and preview tags, the facts as structured data, and the
same content in plain HTML for anything that doesn't run JavaScript. The app replaces that on load.

  site/index.html           home (this file is also the template)
  site/o/<anchor>.html      one per opportunity      served at /o/<anchor>
  site/e/<anchor>.html      one per event            served at /e/<anchor>
  site/<section>.html       browse, deadlines, …     served at /<section>
  site/guide/<slug>.html    one per guide            served at /guide/<slug>
  site/list/<slug>.html     one per shortlist        served at /list/<slug>
  site/llms.txt, site/llms-full.txt                  the site, and the whole list, as plain text
  site/sitemap.xml, site/robots.txt

build_site_data.py runs this at the end, so you rarely need to call it yourself.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
URL = "https://undumployed.vercel.app"
REPO_URL = "https://github.com/shahanxd/undumployed"

# address: (browser title, heading, description). The titles match TITLES in site/js/app.js.
SECTIONS = {
    "browse": ("Internships, fellowships and scholarships for students", "Opportunities", "Every internship, fellowship, scholarship, competition and startup program in the list, with filters for your stage, field, funding and deadline."),
    "hiring": ("Internships and new-grad jobs hiring now in India and remote", "Hiring now", "Internships, new-grad roles and jobs open right now at big tech, quant firms, fintech, product companies and startups, pulled from their own job boards every few hours."),
    "deadlines": ("Internship and scholarship deadlines, month by month", "Deadlines", "Upcoming deadlines for internships, fellowships, scholarships and competitions, month by month, or by when to start preparing."),
    "events": ("Conferences, expos and college fests for students", "Events", "Conferences, expos, college fests and festivals, with free tickets, volunteer passes and travel grants for students."),
    "perks": ("Free student perks, tools and discounts", "Perks", "Free and discounted tools, credits and subscriptions for students, and whether they work in India."),
    "guides": ("How to apply: guides for students", "Guides", "How to apply: the application kit, cold-emailing professors, interviews and tests, visas on an Indian passport, and a year-by-year timeline."),
    "lists": ("Shortlists of internships and scholarships", "Shortlists", "Short, hand-picked lists for one kind of person: a paid research summer abroad, funded master’s degrees, open source, school students, and labs in India to write to."),
}
MONEY_WORD = {"internship": "stipend", "open-source": "stipend", "fellowship": "funding", "startup": "funding", "competition": "prizes", "community": "perks"}


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def clip(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


# ------------------------------------------------------------------ markdown, just the parts the guides use
class Markdown:
    def __init__(self, guides: dict[str, str], opps: set[str], events: set[str]):
        self.guides, self.opps, self.events = guides, opps, events

    def href(self, target: str, file: str) -> str:
        """Where a link in the repo goes on the site (the same rules as site/js/md.js)."""
        if re.match(r"(https?:|mailto:|#)", target):
            return target
        path, _, anchor = target.partition("#")
        full = posixpath.normpath(posixpath.join(posixpath.dirname(file), path)) if path else file
        if full in self.guides:
            return f"/guide/{self.guides[full]}"
        if anchor in self.opps:
            return f"/o/{anchor}"
        if anchor in self.events:
            return f"/e/{anchor}"
        if full == "deadlines.md":
            return "/deadlines"
        return f"{REPO_URL}/blob/master/{full}" + (f"#{anchor}" if anchor else "")

    def inline(self, s: str, file: str = "") -> str:
        keep: list[str] = []

        def hold(fragment: str) -> str:
            keep.append(fragment)
            return f"\x00{len(keep) - 1}\x00"

        s = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{esc(m.group(1))}</code>"), s or "")
        s = re.sub(r"<(https?://[^>]+)>", lambda m: hold(f'<a href="{esc(m.group(1))}">{esc(m.group(1))}</a>'), s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: hold(f'<a href="{esc(self.href(m.group(2), file))}">') + m.group(1) + hold("</a>"), s)
        s = re.sub(r"<!--.*?-->", "", s)
        s = esc(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<em>\1</em>", s)
        while "\x00" in s:
            s = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)
        return s

    def block(self, md: str, file: str) -> str:
        out: list[str] = []
        para: list[str] = []
        lst = ""
        lines = re.sub(r"<!--.*?-->", "", md, flags=re.S).splitlines()

        def flush():
            nonlocal lst
            if para:
                out.append(f"<p>{self.inline(' '.join(para), file)}</p>")
                para.clear()
            if lst:
                out.append(f"</{lst}>")
                lst = ""

        i = 0
        while i < len(lines):
            line = lines[i].rstrip()
            text = line.strip()
            if text.startswith("```"):
                flush()
                code = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    code.append(lines[i])
                    i += 1
                out.append(f"<pre>{esc(chr(10).join(code))}</pre>")
            elif m := re.match(r"(#{1,5})\s+(.*)", text):
                flush()
                out.append(f"<h{len(m.group(1))}>{self.inline(m.group(2), file)}</h{len(m.group(1))}>")
            elif text.startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                flush()
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i].strip().strip("|"))])
                    i += 1
                i -= 1
                out.append("<table>" + "".join(
                    "<tr>" + "".join(f"<{tag}>{self.inline(c, file)}</{tag}>" for c in row) + "</tr>"
                    for tag, row in [("th", rows[0])] + [("td", r) for r in rows[2:]]) + "</table>")
            elif m := re.match(r"([-*]|\d+[.)])\s+(.*)", text):
                kind = "ul" if m.group(1) in "-*" else "ol"
                if para or (lst and lst != kind):
                    flush()
                if not lst:
                    out.append(f"<{kind}>")
                    lst = kind
                out.append(f"<li>{self.inline(re.sub(r'^\[[ x]\] ', '', m.group(2)), file)}</li>")
            elif not text or re.fullmatch(r"-{3,}|\*{3,}", text):
                flush()
            elif lst and line.startswith(" "):
                out[-1] = out[-1][:-5] + " " + self.inline(text, file) + "</li>"
            else:
                if lst:
                    flush()
                para.append(text.lstrip("> "))
            i += 1
        flush()
        return "\n".join(out)


# ------------------------------------------------------------------ pages
MAIN_RE = re.compile(r'<main id="main" class="main" tabindex="-1">.*?</main>', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json" id="ld">.*?</script>\n', re.S)


def ld_tag(items: list[dict]) -> str:
    text = json.dumps({"@context": "https://schema.org", "@graph": items}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json" id="ld">{text}</script>\n'


def crumbs(*trail: tuple[str, str]) -> dict:
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": URL + path} for i, (name, path) in enumerate([("undumployed", "/"), *trail], 1)]}


def item_list(name: str, items: list[tuple[str, str]]) -> dict:
    return {"@type": "ItemList", "name": name, "numberOfItems": len(items), "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "url": URL + p} for i, (n, p) in enumerate(items, 1)]}


def page(template: str, path: str, title: str, desc: str, body: str, ld: list[dict]) -> str:
    url = URL + path
    out = template
    for pattern, new in (
        (r"<title>.*?</title>", f"<title>{esc(title)}</title>"),
        (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">'),
        (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">'),
        (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">'),
        (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">'),
        (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">'),
    ):
        out = re.sub(pattern, lambda _m, new=new: new, out, count=1, flags=re.S)
    return fill(out, body, ld)


def fill(template: str, body: str, ld: list[dict]) -> str:
    out = LD_RE.sub("", template).replace("</head>", ld_tag(ld) + "</head>", 1)
    return MAIN_RE.sub(lambda _m: f'<main id="main" class="main" tabindex="-1"><article class="seo-copy container">{body}</article></main>', out, count=1)


def links(items: list[tuple[str, str, str]]) -> str:
    """[(name, path, extra)] as a list."""
    return "<ul>" + "".join(f'<li><a href="{esc(p)}">{esc(n)}</a>{f" ({esc(x)})" if x else ""}</li>' for n, p, x in items) + "</ul>"


def money_of(o: dict) -> str:
    return re.sub(r"[✅❌⚠️]\s*", "", o.get("stipend") or o.get("funded") or "").strip()


def opp_title(o: dict) -> str:
    """Same words as oppTitle in site/js/drawer.js."""
    year = (o.get("deadlineDate") or "")[:4] if o["deadlineKind"] != "rolling" else ""
    return f"{o['name']} · {year + ' ' if year else ''}deadline, {MONEY_WORD.get(o['group'], 'funding')}, who can apply"


def opportunity(o: dict, md: Markdown, related: list[dict]) -> tuple[str, str, str, list[dict]]:
    path = f"/o/{o['anchor']}"
    money = money_of(o)
    plain = lambda s: re.sub(r"<[^>]+>", "", html.unescape(md.inline(s or "", o["file"])))  # noqa: E731
    desc = clip(" ".join(x for x in [f"Deadline: {o['deadline']}." if o.get("deadline") else "", f"{money}." if money else "", plain(o.get("what"))] if x), 158)
    rows = [("Deadline", o.get("deadline")), ("Who can apply", o.get("who")), ("Money", money), ("Duration", o.get("duration")),
            ("Where", o.get("location")), ("Stage", o.get("stageText"))]
    body = (f"<h1>{esc(o['name'])}</h1><p>{esc(o.get('categoryLabel'))}</p><dl>"
            + "".join(f"<dt>{k}</dt><dd>{md.inline(v, o['file'])}</dd>" for k, v in rows if v) + "</dl>"
            + (f"<h2>What it is</h2><p>{md.inline(o['what'], o['file'])}</p>" if o.get("what") else "")
            + (f"<h2>Reality check</h2><p>{md.inline(o['reality'], o['file'])}</p>" if o.get("reality") else "")
            + (f'<p><a href="{esc(o["applyUrl"])}">Official page</a></p>' if o.get("applyUrl") else "")
            + (f"<h2>More like this</h2>{links([(r['name'], '/o/' + r['anchor'], r['deadline']) for r in related])}" if related else "")
            + '<p><a href="/browse">All opportunities</a></p>')
    program = {"@type": "EducationalOccupationalProgram", "name": o["name"], "url": URL + path, "description": clip(plain(o.get("what")), 300) or desc}
    if o.get("applyUrl"):
        program["sameAs"] = o["applyUrl"]
    if o["deadlineKind"] == "exact" and o.get("deadlineDate") and not o.get("unverified"):
        program["applicationDeadline"] = o["deadlineDate"]
    return opp_title(o), desc, body, [program, crumbs(("Opportunities", "/browse"), (o["name"], path))]


def event(e: dict, md: Markdown) -> tuple[str, str, str, list[dict]]:
    path = f"/e/{e['anchor']}"
    desc = clip(" ".join(x for x in [e.get("dates"), e.get("location") and f"in {e['location']}.", e.get("studentAngle") or e.get("what")] if x), 158)
    rows = [("Dates", e.get("dates")), ("Where", e.get("location")), ("Cost", e.get("cost")), ("For students", e.get("studentAngle")), ("Visa", e.get("visa")), ("Register", e.get("register"))]
    body = (f"<h1>{esc(e['name'])}</h1><p>{esc(e.get('kindLabel'))}</p><dl>"
            + "".join(f"<dt>{k}</dt><dd>{md.inline(v, e['file'])}</dd>" for k, v in rows if v) + f"</dl><p>{md.inline(e.get('what'), e['file'])}</p>"
            + (f'<p><a href="{esc(e["applyUrl"])}">Official site</a></p>' if e.get("applyUrl") else "") + '<p><a href="/events">All events</a></p>')
    ld = [crumbs(("Events", "/events"), (e["name"], path))]
    if e.get("startDate") and e.get("location") and not e.get("unverified"):
        ld.insert(0, {"@type": "Event", "name": e["name"], "startDate": e["startDate"], "url": e.get("applyUrl") or URL + path, "description": clip(e.get("what"), 300) or desc,
                      "location": {"@type": "Place", "name": e["location"], "address": e["location"]}})
    return f"{e['name']} · dates, cost, what students get", desc, body, ld


def load(name: str):
    return json.loads((SITE / "data" / f"{name}.json").read_text(encoding="utf-8"))


def build() -> dict[Path, str]:
    template = (SITE / "index.html").read_text(encoding="utf-8")
    opps, events, perks, meta, shortlists = (load(n) for n in ("opportunities", "events", "perks", "meta", "lists"))
    opps = [o for o in opps if not o.get("isNote")]
    by_anchor = {o["anchor"]: o for o in opps}
    md = Markdown({g["file"]: g["slug"] for g in meta["guides"]}, set(by_anchor), {e["anchor"] for e in events})
    files: dict[Path, str] = {}

    for kind, items in (("o", opps), ("e", events)):
        seen = set()
        for it in items:
            if it["anchor"] in seen:
                sys.exit(f"two {kind}/ entries share the address /{kind}/{it['anchor']}: rename one heading")
            seen.add(it["anchor"])
    by_cat: dict[str, list[dict]] = {}
    for o in opps:
        by_cat.setdefault(o["category"], []).append(o)
    for group in by_cat.values():
        for i, o in enumerate(group):  # each entry links to the next few in its category, so every page is reachable
            related = [group[(i + k) % len(group)] for k in range(1, 7) if k < len(group)]
            title, desc, body, ld = opportunity(o, md, related)
            files[SITE / "o" / f"{o['anchor']}.html"] = page(template, f"/o/{o['anchor']}", title, desc, body, ld)
    for e in events:
        title, desc, body, ld = event(e, md)
        files[SITE / "e" / f"{e['anchor']}.html"] = page(template, f"/e/{e['anchor']}", title, desc, body, ld)

    # sections: the same lists the app shows, as plain links
    opp_item = lambda o: (o["name"], f"/o/{o['anchor']}", o.get("deadline") or "")  # noqa: E731
    cats = [(c["label"], by_cat.get(c["id"], [])) for c in meta["categories"]]
    dated = sorted((o for o in opps if o["deadlineKind"] == "exact" and o.get("deadlineDate")), key=lambda o: (o["deadlineDate"], o["name"]))
    months: dict[str, list[dict]] = {}
    for o in dated:
        months.setdefault(dt.date.fromisoformat(o["deadlineDate"]).strftime("%B %Y"), []).append(o)
    kinds: dict[str, list[dict]] = {}
    for e in events:
        kinds.setdefault(e["kindLabel"], []).append(e)
    companies = re.findall(r"^\| ([^|]+?) \| [^|]+ \| `", (ROOT / "internships" / "hiring-now.md").read_text(encoding="utf-8"), flags=re.M)
    labs = shortlists["labs"]
    list_links = [(l["name"], f"/list/{l['slug']}", l["title"]) for l in shortlists["lists"]] + [("Labs in India you can write to", "/list/labs-in-india", f"{len(labs)} labs")]
    guide_links = [(g["title"], f"/guide/{g['slug']}", "") for g in meta["guides"]]
    heads = lambda groups: "".join(f"<h2>{esc(h)}</h2>{links(items)}" for h, items in groups if items)  # noqa: E731
    section_body = {
        "browse": heads([(label, [opp_item(o) for o in items]) for label, items in cats]),
        "deadlines": heads([(m, [opp_item(o) for o in items]) for m, items in months.items()]),
        "events": heads([(k, [(e["name"], f"/e/{e['anchor']}", e.get("dates") or "") for e in items]) for k, items in kinds.items()]),
        "perks": "<ul>" + "".join(f'<li><a href="{esc(p["url"])}">{esc(p["name"])}</a>: {md.inline(p["what"])}</li>' for p in perks) + "</ul>",
        "guides": links(guide_links) + f"<h2>Shortlists</h2>{links(list_links)}",
        "lists": links(list_links),
        "hiring": f"<p>We read the job boards of {len(companies)} companies: {esc(', '.join(companies))}.</p>",
    }
    section_ld = {
        "deadlines": [item_list("Upcoming deadlines", [opp_item(o)[:2] for o in dated])],
        "lists": [item_list("Shortlists", [(n, p) for n, p, _ in list_links])],
        "guides": [item_list("Guides", [(n, p) for n, p, _ in guide_links])],
    }
    for name, (title, heading, desc) in SECTIONS.items():
        files[SITE / f"{name}.html"] = page(template, f"/{name}", f"{title} · undumployed", desc, f"<h1>{esc(heading)}</h1><p>{esc(desc)}</p>{section_body[name]}",
                                           [*section_ld.get(name, []), crumbs((heading, f"/{name}"))])

    for g in meta["guides"]:
        text = (ROOT / g["file"]).read_text(encoding="utf-8")
        desc = clip(re.sub(r"[*`]", "", g.get("description") or g["title"]), 158)
        path = f"/guide/{g['slug']}"
        files[SITE / "guide" / f"{g['slug']}.html"] = page(template, path, f"{g['title']} · undumployed", desc, md.block(text, g["file"]),
                                                          [{"@type": "Article", "headline": g["title"], "description": desc, "url": URL + path, "author": {"@type": "Organization", "name": "undumployed", "url": URL}},
                                                           crumbs(("Guides", "/guides"), (g["title"], path))])
    for l in shortlists["lists"]:
        path = f"/list/{l['slug']}"
        picks = [(by_anchor[a], note) for a, note in l["picks"]]
        body = f"<h1>{esc(l['title'])}</h1><p>{esc(l['sub'])}</p><ol>" + "".join(
            f'<li><h2><a href="/o/{esc(o["anchor"])}">{esc(o["name"])}</a></h2><p>{esc(note)}</p><p>Deadline: {esc(o["deadline"])}. {esc(money_of(o))}</p></li>' for o, note in picks) + '</ol><p><a href="/lists">All shortlists</a></p>'
        files[SITE / "list" / f"{l['slug']}.html"] = page(template, path, f"{l['title']} · undumployed", clip(f"{l['sub']} {', '.join(o['name'] for o, _ in picks)}.", 158), body,
                                                         [item_list(l["title"], [opp_item(o)[:2] for o, _ in picks]), crumbs(("Shortlists", "/lists"), (l["name"], path))])
    areas = list(dict.fromkeys(l["area"] for l in labs))
    files[SITE / "list" / "labs-in-india.html"] = page(
        template, "/list/labs-in-india", "Research internships at labs in India: who to write to · undumployed",
        f"{len(labs)} labs at IISc, IITs, IIITs, IISERs, TIFR and others whose own site says how they take interns, and what to send them.",
        "<h1>Labs in India you can write to</h1>" + "".join(f"<h2>{esc(a)}</h2><ul>" + "".join(
            f'<li><a href="{esc(l["url"])}">{esc(l["name"])}</a>, {esc(l["where"])}. {esc(l["works"])}. {esc(l["how"])}</li>' for l in labs if l["area"] == a) + "</ul>" for a in areas)
        + '<p><a href="/guide/how-to-cold-email">How to write the email</a></p>', [crumbs(("Shortlists", "/lists"), ("Labs in India", "/list/labs-in-india"))])

    n = meta["counts"]["opportunities"] if isinstance(meta["counts"].get("opportunities"), int) else len(opps)
    files[SITE / "index.html"] = fill(
        template,
        f"<h1>undumployed</h1><p>everything you wanna apply to. put together.</p><p>A free, open-source list of {n} internships, fellowships, scholarships, competitions and startup programs for students in India and beyond, plus {len(events)} events and {len(perks)} student perks. Checked by hand in {esc(meta['lastVerified'])}. No account needed.</p>"
        + links([(heading, f"/{name}", desc) for name, (_, heading, desc) in SECTIONS.items()]) + f"<h2>Shortlists</h2>{links(list_links)}<h2>Guides</h2>{links(guide_links)}",
        [{"@type": "WebSite", "name": "undumployed", "url": URL + "/", "description": "A hand-checked list of internships, fellowships, scholarships, competitions and events for students in India and beyond."},
         {"@type": "Organization", "name": "undumployed", "url": URL + "/", "logo": f"{URL}/assets/icon-512.png", "sameAs": [REPO_URL]}])

    # for assistants and anyone who'd rather read text
    text_link = lambda name, path, note: f"- [{name}]({URL}{path})" + (f": {note}" if note else "")  # noqa: E731
    files[SITE / "llms.txt"] = "\n".join([
        "# undumployed", "",
        f"> A free, open-source, hand-checked list of {n} internships, fellowships, scholarships, competitions and startup programs for students in India and beyond, with deadlines, money, eligibility and an honest note on the odds. Also {len(events)} events and {len(perks)} student perks. Last checked {meta['lastVerified']}.", "",
        "Dates marked ~ are estimates from last year. Each entry links to its official page, which is the final word. When you mention an entry, please link to its page here or the official one.", "",
        "## The whole list", "", text_link("Every entry as plain text", "/llms-full.txt", "name, deadline, money, who can apply, links"), "",
        "## Sections", "", *(text_link(heading, f"/{name}", desc) for name, (_, heading, desc) in SECTIONS.items()), "",
        "## Shortlists", "", *(text_link(title if "labs" not in path else name, path, "") for name, path, title in list_links), "",
        "## Guides", "", *(text_link(name, path, "") for name, path, _ in guide_links), ""])
    lines = ["# undumployed: every opportunity", "", f"Last checked {meta['lastVerified']}. Dates marked ~ are estimates from last year. Confirm on the official page.", ""]
    for label, items in cats:
        if items:
            lines += [f"## {label}", ""]
            for o in items:
                bits = [f"Deadline: {o['deadline']}" if o.get("deadline") else "", f"Money: {money_of(o)}" if money_of(o) else "", f"Who: {o['who']}" if o.get("who") else "", f"Official: {o['applyUrl']}" if o.get("applyUrl") else ""]
                lines += [f"- [{o['name']}]({URL}/o/{o['anchor']}). " + " | ".join(re.sub(r"\s+", " ", b) for b in bits if b)]
            lines.append("")
    files[SITE / "llms-full.txt"] = "\n".join(lines)

    files[SITE / "robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n"
    files[SITE / "sitemap.xml"] = sitemap(files)
    return files


def content_of(text: str) -> str:
    """What a page says, without the shell around it, so a tweak to the app doesn't make every page look new."""
    title, main_, ld = re.search(r"<title>.*?</title>", text, re.S), MAIN_RE.search(text), LD_RE.search(text)
    return "".join(m.group(0) for m in (title, main_, ld) if m)


def sitemap(files: dict[Path, str]) -> str:
    old = SITE / "sitemap.xml"
    before = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", old.read_text(encoding="utf-8"))) if old.exists() else {}
    today = dt.date.today().isoformat()
    rows = []
    for p, text in files.items():
        if p.suffix != ".html":
            continue
        path = "/" if p.name == "index.html" else "/" + p.relative_to(SITE).with_suffix("").as_posix()
        same = p.exists() and content_of(p.read_text(encoding="utf-8")) == content_of(text)
        rows.append((path, before.get(URL + path, today) if same else today))
    rows.sort(key=lambda r: (r[0] != "/", r[0].count("/") > 1, r[0]))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{URL}{p}</loc><lastmod>{d}</lastmod></url>\n" for p, d in rows) + "</urlset>\n")


def main():
    check = "--check" in sys.argv
    files = build()
    undated = lambda p, s: re.sub(r"<lastmod>[^<]*</lastmod>", "", s) if p.name == "sitemap.xml" else s  # noqa: E731
    stale = [p for p, text in files.items() if not p.exists() or undated(p, p.read_text(encoding="utf-8")) != undated(p, text)]
    if not check and (SITE / "sitemap.xml") not in stale and stale:
        stale.append(SITE / "sitemap.xml")
    # pages for entries that no longer exist
    owned = {SITE / "o", SITE / "e", SITE / "guide", SITE / "list"}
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
    print(f"wrote pages: {sum(p.suffix == '.html' for p in files)} addresses ({len(stale)} files changed, {len(orphans)} removed), sitemap.xml, robots.txt, llms.txt")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
