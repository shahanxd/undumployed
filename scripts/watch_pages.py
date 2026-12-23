#!/usr/bin/env python3
"""Reread the official page behind every entry and notice when its dates change.

Usage:  python scripts/watch_pages.py            # one run: writes the three files below
        python scripts/watch_pages.py --test     # check the date reader on sample sentences

A GitHub Action runs this once a day and reads each page once. It never edits an entry. It writes:

  sources/watch-state.json   what each page said last time (dates only, not the page)
  sources/watch.md           what needs a person: new dates, moved dates, pages that are gone
  site/data/watch.json       what the site shows: when a page was last read, and any new date, marked as automatic

A date only counts when the words next to it say it's a closing or opening date for applications.

No third-party dependencies.
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import html
import json
import os
import re
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"
STATE = ROOT / "sources" / "watch-state.json"
REPORT = ROOT / "sources" / "watch.md"
OUT = DATA / "watch.json"
TODAY = dt.date.today()
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; page-watch/1.0)", "Accept": "text/html,application/xhtml+xml",
           "Accept-Language": "en", "Accept-Encoding": "gzip"}
RUN_SECONDS = 8 * 60
MAX_BYTES = 3_000_000
GONE_AFTER = 3          # days in a row a page must say "not found" before it counts as gone
NEARBY = 75             # a found date must be this close (days) to the one we expect
NOT_THEIRS = {          # dates on a shared page that belong to something else, found by a person
    ("fellowships/india.md#dbt-jrf-bet", "2027-03-31"),
}

# ---------------------------------------------------------------- reading dates
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
MON = r"(?P<{0}>jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
DATE = re.compile("|".join([
    r"\b(?P<d1>\d{1,2})(?:st|nd|rd|th)?[\s,.-]*(?:of\s+)?" + MON.format("m1") + r"[\s,.-]*(?P<y1>20\d\d)\b",
    r"\b" + MON.format("m2") + r"\s*(?P<d2>\d{1,2})(?:st|nd|rd|th)?\s*,?\s*(?P<y2>20\d\d)\b",
    r"\b(?P<y3>20\d\d)-(?P<m3>\d\d)-(?P<d3>\d\d)\b",
    r"\b(?P<a4>\d{1,2})[/.-](?P<b4>\d{1,2})[/.-](?P<y4>20\d\d)\b",
]), re.I)
SPAN = re.compile("|".join([  # "March 1-4, 2027" and "1-4 March 2027": the first day
    r"\b" + MON.format("m5") + r"\s*(?P<d5>\d{1,2})(?:st|nd|rd|th)?\s*(?:-|–|—|to|&|and)\s*(?:[a-z]{3,9}\.?\s*)?\d{1,2}(?:st|nd|rd|th)?\s*,?\s*(?P<y5>20\d\d)\b",
    r"\b(?P<d6>\d{1,2})(?:st|nd|rd|th)?\s*(?:-|–|—|to|&|and)\s*\d{1,2}(?:st|nd|rd|th)?\s*" + MON.format("m6") + r"\s*,?\s*(?P<y6>20\d\d)\b",
]), re.I)
CLOSE = r"deadlines?|last date|closing date|clos(?:e|es|ed|ing)|due|apply (?:by|before)|submi(?:t|tted|ssions?) (?:by|before)|submission|no later than|not later than|until|till|register by|received by|extended (?:to|till|until)|end date|ends? on|expir(?:y|es)"
OPEN = r"open(?:s|ed|ing)?|start(?:s|ing)? accepting|launch(?:es|ed)?|call for applications|applications? (?:start|begin)s?"
OTHER = (r"notif\w*|results?|announce\w*|decisions?|interviews?|start date|starts?|begins?|commenc\w*|posted|published|updated|modified|held|takes? place|"
         r"arriv\w*|duration|shortlist\w*|born|birth|graduat\w*|enrol\w*|programme dates|program dates|conference|event|workshop|copyright|valid|issued|dated|early.?bird|camera.?ready|payment|visa|internship period|joining")
CUE = re.compile(rf"\b(?:(?P<close>{CLOSE})|(?P<open>{OPEN})|(?P<other>{OTHER}))\b", re.I)
NOT_APPLYING = re.compile(r"\b(held|conference|programme dates|program dates|internship period|duration|runs?|internships? (?:is|are|run|will)|course|semester|valid)\b", re.I)
NOW_OPEN = re.compile(r"\b(?:applications?|registrations?|nominations?|submissions?|call|portal)\b[^.!?]{0,60}\b(?:is|are)\s+(?:now\s+)?open\b(?! (?:to|for all))|\bnow accepting (?:applications|submissions|entries)|\b(?:applications?|registrations?|nominations?)\s+(?:now\s+)?open\s*(?:now)?[!.]?$", re.I)
NOW_CLOSED = re.compile(r"\b(?:applications?|registrations?|nominations?|submissions?|call|portal)\b[^.!?]{0,60}\b(?:is|are|have|has)\s+(?:now\s+|been\s+)?closed\b|\bno longer accepting (?:applications|submissions|entries)", re.I)
APPLY = re.compile(r"\b(appl(?:y|ication|ications|ying)|regist(?:er|ration)|submi(?:t|ssions?)|nominat\w*|entr(?:y|ies)|call|form|proposals?|abstracts?)\b", re.I)


def when(m: re.Match) -> dt.date | None:
    g = m.groupdict()
    try:
        for n in ("1", "2", "5", "6"):
            if g.get("y" + n):
                return dt.date(int(g["y" + n]), MONTHS[g["m" + n][:3].lower()], int(g["d" + n]))
        if "a4" not in g:
            return None
        if g["y3"]:
            return dt.date(int(g["y3"]), int(g["m3"]), int(g["d3"]))
        a, b = int(g["a4"]), int(g["b4"])
        if a > 12:
            return dt.date(int(g["y4"]), b, a)
        if b > 12:
            return dt.date(int(g["y4"]), a, b)
        return None  # 03/04/2027 could be March or April
    except ValueError:
        return None


def plain(page: str) -> list[str]:
    """The page's visible text as lines."""
    page = re.sub(r"(?is)<(script|style|noscript|svg|template)\b.*?</\1>|<!--.*?-->", " ", page)
    page = re.sub(r"(?i)</?(p|div|li|ul|ol|tr|h[1-6]|br|section|article|header|footer|table|dt|dd|details|summary|option)\b[^>]*>", "\n", page)
    page = html.unescape(re.sub(r"<[^>]+>", " ", page)).replace("\xa0", " ").replace("\u200b", "")
    return [s for s in (re.sub(r"\s+", " ", line).strip() for line in page.split("\n")) if s]


def embedded(page: str) -> list[str]:
    """Text kept as JSON inside the page, for sites that draw themselves with JavaScript."""
    out = []
    for blob in re.findall(r'(?is)<script[^>]*type="application/(?:ld\+)?json"[^>]*>(.*?)</script>', page):
        try:
            stack = [json.loads(blob)]
        except ValueError:
            continue
        while stack:
            v = stack.pop()
            if isinstance(v, dict):
                stack.extend(reversed(list(v.values())))
            elif isinstance(v, list):
                stack.extend(reversed(v))
            elif isinstance(v, str) and " " in v and len(v) < 20000:
                out.extend(plain(html.unescape(v)))
    return out


def read_dates(lines: list[str]) -> dict[str, list[str]]:
    """{'close': [...], 'open': [...], 'all': [...]}: the application dates a page gives, and every date on it."""
    found = {"close": set(), "open": set(), "all": set()}
    for i, line in enumerate(lines):
        found["all"].update(when(m).isoformat() for m in SPAN.finditer(line) if when(m))
        hits = [m for m in DATE.finditer(line) if when(m)]
        if not hits or len(line) > 4000:
            continue
        cues = [(m.start(), m.end(), m.lastgroup) for m in CUE.finditer(line)]
        above = " ".join(lines[max(0, i - 2):i])[-160:]
        for n, m in enumerate(hits):
            date = when(m)
            found["all"].add(date.isoformat())
            left = hits[n - 1].end() if n else 0
            right = hits[n + 1].start() if n + 1 < len(hits) else len(line)
            before = [c for c in cues if c[1] <= m.start() and m.start() - c[1] < 110 and c[0] >= left]
            after = [c for c in cues if c[0] >= m.end() and c[0] - m.end() < 60 and c[1] <= right]
            joined = re.fullmatch(r"\s*(?:\([^)]*\)|,?\s*\w+day,?)?\s*(?:to|till|until|[-–—]|and)\s*(?:\w+day,?\s*)?", line[left:m.start()], re.I) if n else None
            # the words that say what the range is: on the same line, or just above when the line is only dates
            about = line[max(0, hits[n - 1].start() - 140):hits[n - 1].start()] if n else ""
            if joined and len(about.strip()) < 12:
                about = above
            if joined and APPLY.search(about) and not NOT_APPLYING.search(about):
                kind = "close"  # "applications from 1 Dec 2026 to 31 Jan 2027"
            elif before:
                kind = before[-1][2]
            elif after:
                kind = after[0][2]
            else:
                up = list(CUE.finditer(above))
                kind = up[-1].lastgroup if up and len(line) < 90 else None
            if kind in ("close", "open"):
                found[kind].add(date.isoformat())
    return {k: sorted(v) for k, v in found.items()}


def read_status(lines: list[str]) -> str:
    """'open' or 'closed' when the page says so in words, else ''. Both at once means several rounds: no answer."""
    said = [n for n, rx in (("open", NOW_OPEN), ("closed", NOW_CLOSED)) if any(len(s) < 600 and rx.search(s) for s in lines)]
    return said[0] if len(said) == 1 else ""


# ---------------------------------------------------------------- fetching
_hosts: dict[str, threading.Lock] = {}
_hosts_lock = threading.Lock()


def host(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url).split("/")[0].lower()


def fetch(url: str) -> tuple[str, list[str]]:
    """('ok' | 'gone' | 'unread', lines). One request at a time per site."""
    with _hosts_lock:
        lock = _hosts.setdefault(host(url), threading.Lock())
    with lock:
        try:
            quoted = urllib.request.quote(url, safe=":/?#[]@!$&'()*+,;=%~")
            ctx = ssl.create_default_context()
            try:
                r = urllib.request.urlopen(urllib.request.Request(quoted, headers=HEADERS), timeout=15, context=ctx)
            except urllib.error.URLError as e:
                if not isinstance(getattr(e, "reason", None), ssl.SSLError):
                    raise
                # many Indian government and college sites have a broken certificate chain; we only read public text
                ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
                r = urllib.request.urlopen(urllib.request.Request(quoted, headers=HEADERS), timeout=15, context=ctx)
            with r:
                if "html" not in r.headers.get("Content-Type", "text/html"):
                    return "unread", []
                body = r.read(MAX_BYTES)
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                charset = r.headers.get_content_charset() or "utf-8"
            page = body.decode(charset, "replace")
            lines = plain(page)
            if sum(map(len, lines)) <= 400:
                lines += embedded(page)
            return ("ok", lines) if sum(map(len, lines)) > 400 else ("unread", [])  # a page drawn by JavaScript
        except urllib.error.HTTPError as e:
            return ("gone" if e.code in (404, 410) else "unread"), []
        except Exception:  # noqa: BLE001  one odd site must never stop the run
            return "unread", []
        finally:
            time.sleep(0.5)


# ---------------------------------------------------------------- what a page means for its entry
def expected(x: dict) -> tuple[str, str | None]:
    """How sure our date is ('exact' or 'expected'), and the date."""
    if "startDate" in x:
        return "event", x["startDate"]
    return ("exact" if x.get("deadlineKind") == "exact" else "expected"), x.get("deadlineDate")


def judge(x: dict, was: dict, now: dict) -> dict | None:
    """The news in a page, if any: {'kind': 'new' | 'moved' | 'same', 'date': ...}."""
    sure, ours = expected(x)
    if sure == "event":
        if not ours or ours in now["all"]:
            return {"kind": "same", "date": ours} if ours else None
        ahead = [d for d in now["all"] if d >= TODAY.isoformat()]
        return {"kind": "moved", "date": ahead[0]} if ahead and ours in was.get("all", []) else None
    if sure != "exact" and x.get("deadlineKind") != "rolling" and "said" in was and now["said"] == "open" != was["said"]:
        fresh = {"kind": "open", "date": TODAY.isoformat()}  # the page has just started saying so
    else:
        fresh = None
    if not ours:
        return fresh
    if sure == "exact" and ours in now["all"]:
        return {"kind": "same", "date": ours}
    ahead = [d for d in now["close"] if d >= TODAY.isoformat()]
    gap = lambda d: abs((dt.date.fromisoformat(d) - dt.date.fromisoformat(ours)).days)
    near = [d for d in ahead if gap(d) <= NEARBY]
    if sure == "exact":
        # only when the page used to show our date and doesn't any more
        return {"kind": "moved", "date": min(near, key=gap)} if near and ours in was.get("all", []) else None
    # ours is an estimate: one clear date near it is news; several could be rounds, so leave those to a person
    return {"kind": "new", "date": near[0]} if len(near) == 1 else {"kind": "several", "date": near[0]} if near else fresh


def pretty(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"


def main() -> None:
    entries = [x for n in ("opportunities", "events") for x in json.loads((DATA / f"{n}.json").read_text(encoding="utf-8")) if x.get("applyUrl")]
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    pages: dict[str, list[dict]] = {}
    for x in entries:
        pages.setdefault(x["applyUrl"].split("#")[0], []).append(x)
    pool = ThreadPoolExecutor(24)
    jobs = {pool.submit(fetch, url): url for url in pages}
    done, _ = wait(jobs, timeout=RUN_SECONDS)
    tally = {"ok": 0, "gone": 0, "unread": 0}
    for job in done:
        status, lines = job.result()
        tally[status] += 1
        now = {**read_dates(lines), "said": read_status(lines)} if status == "ok" else None
        for x in pages[jobs[job]]:
            s = state.setdefault(x["id"], {})
            if status != "gone":
                s["gone"] = 0
            elif s.get("tried") != TODAY.isoformat():
                s["gone"] = s.get("gone", 0) + 1
            s["tried"] = TODAY.isoformat()
            if status != "ok":
                continue
            now["close"] = [d for d in now["close"] if (x["id"], d) not in NOT_THEIRS]
            news = judge(x, s, now)
            sig = hashlib.sha1("|".join(now["close"] + ["/"] + now["open"]).encode()).hexdigest()[:10]
            if s.get("sig") and s["sig"] != sig:
                s["changed"] = TODAY.isoformat()
            if news and news["kind"] != "same" and news != s.get("news", {}).get("what"):
                s["news"] = {"what": news, "since": TODAY.isoformat()}
            elif not news or news["kind"] == "same":
                if not (s.get("news", {}).get("what", {}).get("kind") == "open" and now["said"] == "open" and x.get("deadlineKind") != "exact"):
                    s.pop("news", None)
            s.update(read=TODAY.isoformat(), sig=sig, said=now["said"], same=bool(news and news["kind"] == "same"),
                     close=now["close"][:12], open=now["open"][:12], all=[d for d in now["all"] if d >= TODAY.isoformat()][:40])
    ids = {x["id"]: x for x in entries}
    state = {k: v for k, v in sorted(state.items()) if k in ids}
    for k, s in state.items():  # an entry someone has since updated no longer has news
        if s.get("news") and ids[k].get("deadlineKind") == "exact" and ids[k].get("deadlineDate") == s["news"]["what"]["date"]:
            s.pop("news")
    write(ids, state)
    print(f"read {tally['ok']} pages, {tally['unread']} couldn't be read, {tally['gone']} not found; "
          f"{sum(1 for s in state.values() if s.get('news'))} with news; {len(jobs) - len(done)} ran out of time")
    sys.stdout.flush()
    os._exit(0)  # don't wait for a site that's still hanging


def write(ids: dict, state: dict) -> None:
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=0, separators=(",", ":")), encoding="utf-8", newline="\n")
    news = {k: s["news"] for k, s in state.items() if s.get("news")}
    public = {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
              "read": {k: s["read"] for k, s in state.items() if s.get("read")},
              "same": [k for k, s in state.items() if s.get("same")],
              "news": {k: {"kind": n["what"]["kind"], "date": n["what"]["date"], "since": n["since"]} for k, n in news.items() if n["what"]["kind"] != "several"}}
    OUT.write_text(json.dumps(public, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    link = lambda k: f"[{ids[k]['name']}](../{k})"
    page = lambda k: f"[page]({ids[k]['applyUrl']})"
    rows = lambda ks, f: "\n".join(f(k) for k in ks) or "| none | | | |"
    say = {"new": "gives a date", "moved": "date moved", "several": "gives several dates", "open": "says it's open, since"}
    gone = [k for k, s in state.items() if s.get("gone", 0) >= GONE_AFTER]
    never = sum(1 for s in state.values() if not s.get("read"))
    text = f"""# Page watch

> Written by `scripts/watch_pages.py` once a day. It rereads the official page behind every entry and lists what looks different. A lead, not a fact: open the page, then edit the entry. A row goes away once the entry matches.

## Dates to check

| Entry | We say | The page | Seen |
|-------|--------|----------|------|
{rows(sorted(news, key=lambda k: news[k]['what']['date']), lambda k: f"| {link(k)} | {(ids[k].get('deadline') or ids[k].get('dates') or '').replace('|', '/')[:90]} | {say[news[k]['what']['kind']]}: **{pretty(news[k]['what']['date'])}** ({page(k)}) | {news[k]['since']} |")}

## Pages not found

| Entry | Link | Days in a row | |
|-------|------|---------------:|---|
{rows(gone, lambda k: f"| {link(k)} | {page(k)} | {state[k]['gone']} | |")}

*{len(state)} pages watched. {never} have never been readable by script (drawn by JavaScript, a PDF, or closed to robots), so those still need a person.*
"""
    REPORT.write_text(text, encoding="utf-8", newline="\n")


def test() -> None:
    cases = [
        ("Application deadline: January 31, 2027", {"close": ["2027-01-31"]}),
        ("Applications open 1 December 2026 and close on 31st January 2027.", {"open": ["2026-12-01"], "close": ["2027-01-31"]}),
        ("Applications are accepted from 1 Dec 2026 to 15 Jan 2027", {"close": ["2027-01-15"]}),
        ("Last date to apply: 28/02/2027", {"close": ["2027-02-28"]}),
        ("The programme starts on June 1, 2027", {"close": []}),
        ("Results will be announced on March 15, 2027", {"close": []}),
        ("Posted on 12 December 2026. Deadline 5 February 2027", {"close": ["2027-02-05"]}),
        ("Submit by 03/04/2027", {"close": []}),
        ("Apply by 2027-03-10; interviews on 2027-04-02", {"close": ["2027-03-10"]}),
        ("15 January 2027 - Abstract submission deadline", {"close": ["2027-01-15"]}),
        ("Deadline\nFriday, 22 January 2027", {"close": ["2027-01-22"]}),
        ("The conference will be held from 10 March 2027 to 14 March 2027", {"close": []}),
        ("Interns work 30 hours a week. The internship runs from Dec. 7, 2026 to March 8, 2027.", {"close": []}),
        ("MWC takes place March 1-4, 2027 in Barcelona", {"all": ["2027-03-01"]}),
        ("Join us 10–14 March 2027", {"all": ["2027-03-10", "2027-03-14"]}),
        ("Application period\n1 February 2027 - 15 March 2027", {"close": ["2027-03-15"]}),
    ]
    bad = 0
    for text, want in cases:
        got = read_dates(text.split("\n"))
        ok = all(got[k] == v for k, v in want.items())
        bad += not ok
        print("ok  " if ok else "FAIL", text.replace("\n", " / "), "" if ok else f"-> {got}")
    for text, want in [("Applications for 2027 are now open!", "open"), ("Applications are closed for this year.", "closed"), ("Applications are open to all students", ""),
                       ("Applications will open in March", ""), ("We are no longer accepting applications.", "closed"), ("The library is open on Sundays", "")]:
        got = read_status([text])
        bad += got != want
        print("ok  " if got == want else "FAIL", text, "" if got == want else f"-> {got!r}")
    print("all date tests passed" if not bad else f"{bad} failed")
    sys.exit(bool(bad))


if __name__ == "__main__":
    test() if "--test" in sys.argv else main()
