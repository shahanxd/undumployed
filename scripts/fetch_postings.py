#!/usr/bin/env python3
"""Collect open internships, new-grad roles and jobs from the job boards in internships/hiring-now.md.

Usage:  python scripts/fetch_postings.py          # writes site/data/postings.json

A GitHub Action runs this every few hours. It only reads the public job lists companies publish for
their own careers pages (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, Workday, Amazon,
Eightfold, and the careers systems and single employers in career_sites.py), keeps internships and new-grad roles anywhere, and other jobs in India or remote that
aren't senior, notes where each is, and remembers the day it was first seen. A role that's gone from its board is dropped. The file
is only rewritten when the set of roles changes, so a quiet run makes no commit.

No third-party dependencies.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

import career_sites

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "internships" / "hiring-now.md"
OUT = ROOT / "site" / "data" / "postings.json"
HEADERS = {"User-Agent": "undumployed-hiring-now/1.0 (+https://github.com/shahanxd/undumployed)", "Accept": "application/json"}
TODAY = dt.date.today()
JOBS_PER_COMPANY = 25     # jobs (India or remote) kept per company, newest first
BOARD_SECONDS = 120       # one board's limit
RUN_SECONDS = 10 * 60     # the whole run's limit, well inside the workflow's
FIELDS = ("company", "title", "location", "url", "type", "area", "where", "firstSeen")  # what the page needs; it downloads all of this
KEEP_DAYS = 7             # a board's roles are kept this long after it was last read
WORKDAY_PER_RUN = 110     # Workday boards read per run, longest-unread first
WORKDAY_PAUSE = 1.5       # seconds between two requests to one Workday cluster
ABROAD_PER_COMPANY = 10  # internships and new-grad roles abroad kept per company: the page is mainly for students in India

INTERN = re.compile(r"\b(interns?|internships?|co-?op|apprentice(ship)?|trainee|summer (analyst|associate|engineer|student))\b", re.I)
GRAD = re.compile(r"\b(new grad(uate)?s?|graduate (engineer|program(me)?|analyst|trainee|software|developer|scheme)|university grad(uate)?s?|"
                  r"campus (hire|hiring)|fresher|early[- ]career|entry[- ]level|class of 202\d|202\d grad(uate)?s?|recent grad(uate)?s?)\b", re.I)
LEVELLED = re.compile(r"\b(ii|iii|iv|l[4-9]|sde[- ]?[23]|swe[- ]?[23]|[5-9]\+? ?(years|yrs))\b", re.I)  # mid-career jobs
SENIOR = re.compile(r"\b(senior|sr\.?|staff|principal|lead|manager|director|head of|vp|team lead(er)?|expert|specialist ii|vice president|architect)\b", re.I)
NOT_A_JOB = re.compile(r"\breferrals? only\b|\b(test|dummy) (requisition|job|posting)\b|\bdo not apply\b|\bno applications accepted\b|\btesting only\b|\btalent (pool|community|network)\b|^general application|\bexpressions? of interest\b|^connect with us\b", re.I)
INDIA = re.compile(r"\b(india|bengaluru|bangalore|hyderabad|pune|mumbai|delhi|new delhi|gurgaon|gurugram|noida|chennai|kolkata|ahmedabad|"
                   r"jaipur|kochi|chandigarh|indore|coimbatore|thiruvananthapuram|trivandrum|mysuru|mysore|vadodara|bhubaneswar|goa)\b", re.I)
REMOTE_OK = re.compile(r"\b(anywhere|worldwide|global|apac|asia)\b", re.I)
AREAS = [  # the first that matches wins, so the narrow ones come first
    ("software", re.compile(r"\b(software|swe|sde|developer|full[- ]?stack|back-?end|front-?end|devops|sre|programmer)\b", re.I)),
    ("science", re.compile(r"\b(clinical|pharma\w*|medical|medicine|biolog\w*|bio(tech|process|statistic|informatic|medical|similar)\w*|drug|regulatory affairs|toxicolog\w*|microbiolog\w*|"
                           r"chemist|chemistry|laborator\w*|lab (technician|analyst|assistant)|formulation|analytical development|nurs(e|ing)|physician|doctor|patient|hospital|health ?care|genom\w*|vaccine\w*|epidemiolog\w*|agronom\w*|food (technolog|scien)\w*)", re.I)),
    ("people", re.compile(r"\b(hr|human resources?|people (ops|operations|partner|analyst|team)|recruit\w*|talent|legal|law(yer)?|counsel|paralegal|compliance|company secretar\w*|policy|public affairs|learning (and|&) development)\b", re.I)),
    ("marketing", re.compile(r"\b(marketing|brand|content|social media|communications?|journalis\w*|editor(ial)?|copywrit\w*|public relations|pr|advertis\w*|media|sales|account (executive|manager)|business development|customer (success|service|support|care|experience)|relationship (officer|executive)|client (service|servicing)|merchandis\w*|seo|technical writer|writer)\b", re.I)),
    ("data", re.compile(r"\b(data|machine learning|ml|ai|research|scientist|analytics|quant(itative)?|statistic)", re.I)),
    ("hardware", re.compile(r"\b(hardware|electronics?|embedded|firmware|silicon|vlsi|asic|fpga|soc|rtl|analog|rf|design verification|dft|physical design|semiconductor|circuit|pcb)", re.I)),
    ("core", re.compile(r"\b(mechanical|electrical|civil|chemical|manufactur|production|quality|maintenance|automotive|vehicle|powertrain|aerospace|propulsion|avionics|cae|cad|process engineer|instrumentation|power|thermal|hvac|structural|materials|metallurg|plant|robotics|mechatronics|industrial|battery|energy|ehs|site engineer|safety|technician|operator|field service|apprentice|architectur|geotech|environment|surveyor|bim)", re.I)),
    ("product", re.compile(r"\b(product|designer|design|ux|ui|creative|animat\w*|game artist)", re.I)),
    ("supply", re.compile(r"\b(supply chain|logistics|procurement|warehouse|buyer|purchas\w*|import|export|store|retail|hotel|guest|front office|housekeeping|kitchen|chef|food (and|&) beverage|f&b|restaurant|cabin crew|airport|ground staff|beauty|commis|bakery|material planner|demand planner|planner|sourcing|packaging|transportation|ocean|travel)", re.I)),
    ("software", re.compile(r"\b(engineer(ing)?|mobile|android|ios|infrastructure|(cyber ?)?security|platform|systems?|technology|application|cloud|network|sap|salesforce|it support|technical support|technical (consultant|specialist)|tester|testing|test automation|qa|sdet)\b", re.I)),
    ("business", re.compile(r"\b(business|finance|financial|analyst|operations|ops|strategy|consult\w*|account\w*|audit\w*|tax\w*|growth|trading|risk|bank\w*|loan\w*|credit|investment|treasury|insurance|actuar\w*|economi\w*|underwrit\w*|claims?|payroll|wealth|funds?|billing|teller|branch|investor relations|project (management|coordinator|specialist)|program (management|coordinator)|pmo|process (associate|executive|specialist|excellence)|transformation|commercial|corporate|administrative|facilities|private equity|m&a|equity|payments?|order management|reporting|controller)\b", re.I)),
]


def get(url: str, body: dict | None = None, retry: bool = True):
    data = json.dumps(body).encode() if body is not None else None
    headers = {**HEADERS, **({"Content-Type": "application/json"} if body is not None else {})}
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=20) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            # Asked to slow down: wait once, briefly, then give up on this board for the run (its last roles are kept).
            if e.code != 429 or attempt == 1 or not retry:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(int(wait), 15) if wait.isdigit() else 10)


class TooSlow(Exception):
    """A board that took longer than BOARD_SECONDS; its last known roles are kept."""


def day(value) -> str | None:
    """A posting date from any board's format, as YYYY-MM-DD."""
    if not value:
        return None
    if isinstance(value, (int, float)):
        return dt.datetime.fromtimestamp(value / (1000 if value > 1e11 else 1), dt.timezone.utc).date().isoformat()
    s = str(value)
    m = re.match(r"\d{4}-\d{2}-\d{2}", s)
    if m:
        return m.group(0)
    m = re.search(r"Posted (Today|Yesterday|(\d+)\+? Days? Ago)", s, re.I)  # Workday
    if m:
        n = 0 if m.group(1).lower() == "today" else 1 if m.group(1).lower() == "yesterday" else int(m.group(2))
        return (TODAY - dt.timedelta(days=n)).isoformat()
    for form in ("%B %d, %Y", "%b %d, %Y", "%d/%m/%Y", "%m/%d/%y", "%d %b %Y", "%d-%b-%Y"):  # Amazon, then the SuccessFactors sites
        try:
            return min(dt.datetime.strptime(s.strip(), form).date(), TODAY).isoformat()
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------- one reader per kind of job board
def greenhouse(ref):
    for j in get(f"https://boards-api.greenhouse.io/v1/boards/{ref}/jobs")["jobs"]:
        yield j["title"], (j.get("location") or {}).get("name", ""), j["absolute_url"], j.get("first_published") or j.get("updated_at")


def lever(ref):
    for j in get(f"https://api.lever.co/v0/postings/{ref}?mode=json"):
        c = j.get("categories") or {}
        place = " / ".join(c.get("allLocations") or [c.get("location", "")])
        yield j["text"], place + (" (remote)" if j.get("workplaceType") == "remote" else ""), j["hostedUrl"], j.get("createdAt")


def ashby(ref):
    for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{ref}")["jobs"]:
        if j.get("isListed") is False:
            continue
        places = [j.get("location", "")] + [s.get("location", "") for s in j.get("secondaryLocations") or []]
        yield j["title"], " / ".join(p for p in places if p) + (" (remote)" if j.get("isRemote") else ""), j["jobUrl"], j.get("publishedAt")


def workable(ref):
    for j in get(f"https://apply.workable.com/api/v1/widget/accounts/{ref}")["jobs"]:
        place = ", ".join(x for x in [j.get("city"), j.get("country")] if x) + (" (remote)" if j.get("telecommuting") else "")
        yield j["title"], place, j["url"], j.get("published_on")


def smartrecruiters(ref):
    for country in ("in", None):  # India first, then everything else for remote roles
        offset = 0
        while offset < 1000:
            q = f"https://api.smartrecruiters.com/v1/companies/{ref}/postings?limit=100&offset={offset}" + (f"&country={country}" if country else "&q=remote")
            page = get(q)
            for j in page.get("content", []):
                loc = j.get("location") or {}
                place = ", ".join(x for x in [loc.get("city"), loc.get("country", "").upper()] if x) + (" (remote)" if loc.get("remote") else "")
                place = place.replace(", IN", ", India")
                yield j["name"], place, f"https://jobs.smartrecruiters.com/{ref}/{j['id']}", j.get("releasedDate")
            offset += 100
            if offset >= page.get("totalFound", 0):
                break


def workday(ref):
    m = re.match(r"([a-z0-9-]+)\.(wd\d+)/(.+)", ref)
    host, tenant, site = (f"{m[1]}.{m[2]}.myworkdayjobs.com", m[1], m[3]) if m else ref.split("/", 2)
    # A few requests per board, spaced out: Workday throttles shared machines like GitHub's quickly.
    for text, offsets in (("India", (0, 20, 40)), ("intern", (0,))):
        for offset in offsets:
            page = get(f"https://{host}/wday/cxs/{tenant}/{site}/jobs", {"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": text})
            for j in page.get("jobPostings", []):
                if not (j.get("title") and j.get("externalPath")):
                    continue  # Workday sends the odd blank row; one shouldn't cost the whole board
                yield j["title"], j.get("locationsText", ""), f"https://{host}/en-US/{site}{j['externalPath']}", j.get("postedOn")
            time.sleep(WORKDAY_PAUSE)
            if offset + 20 >= page.get("total", 0):
                break


def amazon(_ref):
    for text in ("intern", "graduate", ""):
        page = get(f"https://www.amazon.jobs/en/search.json?base_query={text}&loc_query=India&result_limit=100&offset=0")
        for j in page.get("jobs", []):
            place = j.get("normalized_location") or ", ".join(x for x in [j.get("city"), j.get("country_code")] if x)
            yield j["title"], place.replace("IND", "India"), "https://www.amazon.jobs" + j["job_path"], j.get("posted_date")


def eightfold(ref):
    host, domain = ref.split("/", 1)
    for search in ("query=intern", "query=graduate", "location=India", "location=India&start=100"):
        page = get(f"https://{host}/api/apply/v2/jobs?domain={domain}&num=100&{search}" + ("" if "start=" in search else "&start=0"))
        for j in page.get("positions", []):
            place = " / ".join(j.get("locations") or [j.get("location", "")])
            yield j["name"], place, j.get("canonicalPositionUrl") or f"https://{host}/careers/job/{j['id']}", j.get("t_create")


# ---------------------------------------------------------------- companies with their own careers search
def html(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers={**HEADERS, "Accept": "text/html"}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def google(_ref):
    """google.com/about/careers: the results page carries its jobs as JSON (20 a page)."""
    for query, pages in (("location=India", 15), ("q=intern", 6)):
        for page in range(1, pages + 1):
            h = html(f"https://www.google.com/about/careers/applications/jobs/results?{query}&page={page}")
            m = re.search(r"AF_initDataCallback\(\{key: 'ds:1', hash: '[^']*', data:(.*?), sideChannel: \{\}\}\);</script>", h, re.S)
            jobs = json.loads(m.group(1))[0] if m else None
            if not jobs:
                break
            for j in jobs:
                place = " / ".join(loc[0] for loc in (j[9] or []) if loc and loc[0])
                yield j[1], place, f"https://www.google.com/about/careers/applications/jobs/results/{j[0]}", (j[12] or [None])[0]
            time.sleep(1)


def apple(_ref):
    """jobs.apple.com: each search page embeds its 20 results."""
    for query, pages in (("en-in/search?location=india-INDC", 12), ("en-us/search?search=intern", 5)):
        for page in range(1, pages + 1):
            h = html(f"https://jobs.apple.com/{query}&page={page}")
            m = re.search(r'window\.__staticRouterHydrationData = JSON\.parse\("(.*?)"\);', h, re.S)
            jobs = json.loads(json.loads(f'"{m.group(1)}"'))["loaderData"]["search"]["searchResults"] if m else []
            if not jobs:
                break
            for j in jobs:
                place = " / ".join(", ".join(x for x in [l.get("city"), l.get("countryName") or l.get("name")] if x) for l in j.get("locations") or [])
                yield j["postingTitle"], place or "India", f"https://jobs.apple.com/en-in/details/{j['positionId']}/{j.get('transformedPostingTitle', '')}", j.get("postDateInGMT")
            time.sleep(1)


def jpmorgan(_ref):
    """JPMorgan Chase's Oracle careers site, filtered to India."""
    base = "https://jpmc.fa.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList"
    for offset in range(0, 500, 25):
        it = get(f"{base}&finder=findReqs;siteNumber=CX_1001,selectedLocationsFacet=300000000289360,limit=25,offset={offset},sortBy=POSTING_DATES_DESC")["items"][0]
        reqs = it.get("requisitionList") or []
        for j in reqs:
            yield j["Title"], j.get("PrimaryLocation", ""), f"https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/{j['Id']}", j.get("PostedDate")
        if len(reqs) < 25:
            break


def goldman(_ref):
    """higher.gs.com: Goldman Sachs' careers search."""
    query = "query GetRoles($searchQueryInput: RoleSearchQueryInput!) { roleSearch(searchQueryInput: $searchQueryInput) { totalCount items { roleId jobTitle locations { city country } } } }"
    for term in ("India", "intern"):
        for page in range(10):
            body = {"operationName": "GetRoles", "query": query, "variables": {"searchQueryInput": {
                "page": {"pageSize": 20, "pageNumber": page}, "sort": {"sortStrategy": "RELEVANCE", "sortOrder": "DESC"},
                "filters": [], "experiences": ["EARLY_CAREER", "PROFESSIONAL"], "searchTerm": term}}}
            items = get("https://api-higher.gs.com/gateway/api/v1/graphql", body)["data"]["roleSearch"]["items"]
            for j in items:
                place = " / ".join(", ".join(x for x in [l.get("city"), l.get("country")] if x) for l in j.get("locations") or [])
                yield j["jobTitle"], place, f"https://higher.gs.com/roles/{j['roleId']}", None
            if len(items) < 20:
                break


READERS = {"google": google, "apple": apple, "jpmorgan": jpmorgan, "goldman": goldman,"greenhouse": greenhouse, "lever": lever, "ashby": ashby, "workable": workable, "smartrecruiters": smartrecruiters,
           "workday": workday, "amazon": amazon, "eightfold": eightfold, **career_sites.READERS}


def companies():
    rows = []
    for line in LIST.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`([a-z]+):([^`]*)`\s*\|", line)
        if m:
            rows.append({"company": m[1], "tier": m[2], "kind": m[3], "ref": m[4]})
    return rows


def area(title: str) -> str:
    return next((a for a, rx in AREAS if rx.search(title)), "other")


def keep(title: str, place: str):
    """(kind, area, where) if the role belongs on the page, else None. where is india, remote or abroad."""
    title = title.replace("_", " ")  # "IN_RBAI_Senior Engineer"
    if NOT_A_JOB.search(title):
        return None
    kind = "intern" if INTERN.search(title) else "grad" if GRAD.search(title) else "job"
    # "Sr. Executive, Trainee Engagement" is not for students; "Senior Analyst Intern" still is
    if SENIOR.search(title) and not re.search(r"\bintern(ship)?s?\b|associate product manager|\bapm\b", title, re.I):
        return None
    if kind == "job" and LEVELLED.search(title):
        return None
    remote = re.search(r"\bremote\b", f"{title} {place}", re.I)
    shown, _, hint = place.partition(" ~ ")
    if INDIA.search(shown) or (INDIA.search(f"{title} {hint}") and not career_sites.ELSEWHERE.search(shown)):  # "India Options Trader" in Singapore isn't in India
        where = "india"
    elif remote and (REMOTE_OK.search(place) or not re.sub(r"(?i)[\s()]|remote", "", place)):
        where = "remote"
    else:
        where = "abroad"
    if kind == "job" and where == "abroad":
        return None  # jobs abroad would bury everything else, and mostly need a work visa
    return kind, area(title), where


WORKDAY_REFUSED = set()  # Workday clusters (wd1, wd3, ...) that turned this run away: each limits requests on its own
WORKDAY_READ = []        # Workday boards read so far this run (the clusters share this count)
RESTING = "resting"      # not tried this run: its last known roles are kept and it isn't a failure


def cluster(ref: str) -> str:
    m = re.search(r"\bwd\d+", ref)
    return m[0] if m else ref


def collect(c):
    if c["kind"] == "workday" and (cluster(c["ref"]) in WORKDAY_REFUSED or len(WORKDAY_READ) >= WORKDAY_PER_RUN):
        return c, [], RESTING
    try:
        found, started = [], time.monotonic()
        for title, place, url, posted in READERS[c["kind"]](c["ref"]):
            if time.monotonic() - started > BOARD_SECONDS:
                raise TooSlow(f"over {BOARD_SECONDS}s")
            hit = keep(title, place)
            if hit:
                found.append({"company": c["company"], "title": re.sub(r"\s+", " ", title).strip(),
                              "location": re.sub(r"\s+", " ", (place or "").split(" ~ ")[0]).strip(" /,") or "Remote",
                              "url": url, "type": hit[0], "area": hit[1], "where": hit[2], "posted": day(posted)})
        if c["kind"] == "workday":
            WORKDAY_READ.append(c["company"])
        return c, found, None
    except Exception as e:  # noqa: BLE001  one odd board must never stop the run: its last known roles are kept
        if c["kind"] == "workday" and getattr(e, "code", None) == 429:
            WORKDAY_REFUSED.add(cluster(c["ref"]))
        return c, [], f"{type(e).__name__}: {e}"[:120]


def main():
    watched = companies()
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"postings": []}
    first_seen = {p["url"]: p["firstSeen"] for p in old.get("postings", [])}
    postings, failed = [], []
    # read: the last day each board was read in full. A board that hasn't been for KEEP_DAYS loses its kept roles,
    # so nothing stale lingers while a board keeps failing.
    read = dict(old.get("read") or {p["company"]: (old.get("updated") or TODAY.isoformat())[:10] for p in old.get("postings", [])})
    fresh = lambda name: (TODAY - dt.date.fromisoformat(read.get(name, "2000-01-01"))).days <= KEEP_DAYS
    # Workday boards are read longest-unread first, WORKDAY_PER_RUN a run, and not twice in a day. Each Workday cluster
    # is its own queue, one board at a time, because each limits requests on its own; one that refuses rests until the next run.
    # Everything else is read every run, sixteen at a time. All of it within RUN_SECONDS: a board still going
    # when time's up counts as failed for this run, and its last known roles are kept too.
    workdays = sorted((c for c in watched if c["kind"] == "workday"), key=lambda c: (read.get(c["company"], ""), c["company"]))
    resting = [c for c in workdays if read.get(c["company"]) == TODAY.isoformat()]
    reading = [c for c in watched if c["kind"] != "workday"] + [c for c in workdays if c not in resting]
    pools, queue = {"": ThreadPoolExecutor(16)}, lambda c: cluster(c["ref"]) if c["kind"] == "workday" else ""
    for c in reading:
        pools.setdefault(queue(c), ThreadPoolExecutor(1))
    futures = {pools[queue(c)].submit(collect, c): c for c in reading}
    done, late = wait(futures, timeout=RUN_SECONDS)
    results = [f.result() for f in done] + [(futures[f], [], f"still running after {RUN_SECONDS}s") for f in late]
    for pool in pools.values():
        pool.shutdown(wait=False, cancel_futures=True)
    rest = {c["company"] for c in resting} | {c["company"] for c, _, err in results if err == RESTING}
    results = [r for r in results if r[2] != RESTING]
    postings += [p for p in old.get("postings", []) if p["company"] in rest]
    postings = [p for p in postings if fresh(p["company"])]
    for c, found, err in results:
        if err:
            failed.append(c["company"])
            # keep a board's last known roles through a bad fetch rather than flicker them away
            if fresh(c["company"]):
                postings += [p for p in old.get("postings", []) if p["company"] == c["company"]]
            print(f"  skipped {c['company']}: {err}", file=sys.stderr)
            continue
        read[c["company"]] = TODAY.isoformat()
        for p in found:
            p["firstSeen"] = first_seen.get(p["url"]) or min(p["posted"] or TODAY.isoformat(), TODAY.isoformat())
            postings.append(p)
    # Per company, keep the newest JOBS_PER_COMPANY jobs and ABROAD_PER_COMPANY roles abroad, so a few big hirers
    # don't bury the rest and the page stays about India. Internships and new-grad roles in India are never capped.
    count, capped = {}, []
    for p in sorted(postings, key=lambda p: p["firstSeen"], reverse=True):
        bucket = "job" if p["type"] == "job" else "abroad" if p["where"] == "abroad" else None
        if bucket:
            key = (p["company"], bucket)
            count[key] = count.get(key, 0) + 1
            if count[key] > (JOBS_PER_COMPANY if bucket == "job" else ABROAD_PER_COMPANY):
                continue
        capped.append(p)
    postings = capped
    seen, unique = set(), []
    for p in sorted(postings, key=lambda p: (p["firstSeen"], p["company"], p["title"]), reverse=True):
        if p["url"] not in seen:
            seen.add(p["url"])
            unique.append({k: v for k, v in p.items() if k in FIELDS} | {"area": area(p["title"].replace("_", " "))})
    # failed: boards that couldn't be read this run, so a wrong or retired board is easy to spot and fix
    watching = {c["company"] for c in watched}
    read = {k: v for k, v in sorted(read.items()) if k in watching}
    data = {"updated": old.get("updated"), "companies": len(watched), "failed": sorted(failed), "read": read,
            "tiers": {c["company"]: c["tier"] for c in watched}, "postings": unique}
    if (unique != old.get("postings") or data["tiers"] != old.get("tiers") or data["companies"] != old.get("companies")
            or data["failed"] != old.get("failed") or data["read"] != old.get("read")):
        data["updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        rows = ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in unique)  # a line each, so a commit shows what changed
        head = json.dumps({**data, "postings": []}, ensure_ascii=False, separators=(",", ":"))
        OUT.write_text(f"{head[:-2]}\n{rows}\n]}}\n", encoding="utf-8", newline="\n")
        here = sum(1 for p in unique if p["where"] != "abroad")
        print(f"wrote {OUT.relative_to(ROOT)}: {len(unique)} roles ({here} in India or remote) at {len({p['company'] for p in unique})} of {len(watched)} companies")
    else:
        print(f"no change: {len(unique)} roles")
    if failed:
        print(f"{len(failed)} boards failed this run: {', '.join(failed)}")
    sys.stdout.flush()
    os._exit(0)  # don't wait for a board that's still hanging; everything is written


if __name__ == "__main__":
    main()
