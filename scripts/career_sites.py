"""Readers for careers systems that don't publish a tidy public job board. Used by fetch_postings.py.

Two kinds:
  - shared systems, where one reader covers many employers: Oracle, SuccessFactors, Phenom, Eightfold,
    Radancy, RippleHire (Indian banks and IT firms)
  - single employers big enough to deserve their own reader: Accenture, Infosys, IBM, Zoho, Cognizant, Atlassian

Every reader yields (title, place, url, posted), newest first where the site allows it. They only read the
same public search a visitor's browser does, a few pages at a time. Where a site says how many years of
experience a job needs, jobs above MAX_YEARS are left out here, because the title often doesn't say.
"""
from __future__ import annotations

import html as h
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

HEADERS = {"User-Agent": "undumployed-hiring-now/1.0 (+https://github.com/shahanxd/undumployed)", "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
           "Accept-Language": "en"}
MAX_YEARS = 2  # a job asking for more than this many years isn't for students or new graduates
PAUSE = 0.6    # seconds between two requests to one employer


def fetch(url: str, body: dict | None = None, form: dict | None = None, agent: str = "") -> str:
    data = json.dumps(body).encode() if body is not None else urllib.parse.urlencode(form).encode() if form is not None else None
    headers = {**HEADERS, **({"Content-Type": "application/json"} if body is not None else {}), **({"User-Agent": agent} if agent else {})}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=25) as r:
        return r.read(6_000_000).decode("utf-8", "replace")


def text(s: str) -> str:
    return re.sub(r"\s+", " ", h.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


ELSEWHERE = re.compile(  # another country, by name or by a code that isn't also an Indian state's
    r"\b(france|germany|united states|usa|united kingdom|england|scotland|canada|china|hong kong|japan|singapore|brazil|brasil|m[eé]xico|spain|italy|poland|australia|new zealand|netherlands|ireland|"
    r"philippines|malaysia|vietnam|thailand|indonesia|switzerland|sweden|norway|denmark|finland|austria|belgium|portugal|romania|hungary|czech\w*|greece|korea|taiwan|turkey|t[uü]rkiye|egypt|"
    r"south africa|nigeria|kenya|uae|united arab emirates|dubai|saudi arabia|qatar|israel|argentina|chile|colombia|peru|bangladesh|sri lanka|nepal|pakistan)\b"
    r"|(?:^|[,/]\s*)(?-i:FR|DE|US|GB|CN|HK|JP|SG|MX|PH|MY|VN|TH|ID|IT|ES|PL|SE|NO|DK|FI|BE|AT|CA|AU|NZ|IE|PT|RO|HU|CZ|GR|KR|TW|AE|SA|QA|ZA|EG|IL|CL|CO|PE|BD|LK)(?=$|\s*/|,)", re.I)


def india(place: str) -> str:
    """Sites that were asked for jobs in India often write only the city, or the code IN or IND.
    Some ignore the question and send everything, so a place that names another country stays as it is."""
    place = re.sub(r"\s*(<br/?>|\|)\s*", " / ", place or "").strip(" ,/")
    if ELSEWHERE.search(place) and not re.search(r"\bindia\b|,\s*(?-i:IN|IND)\b", place, re.I):
        return place
    place = re.sub(r"(,\s*(IN|IND|IND-\d+|\d{6}))(?=$|\s*/|,)", "", place).strip(" ,")
    return place if re.search(r"\bindia\b", place, re.I) else f"{place}, India" if place else "India"


def years(value) -> float:
    m = re.search(r"\d+(\.\d+)?", str(value or ""))
    return float(m[0]) if m else 0


# ---------------------------------------------------------------- shared systems
def oracle(ref):
    """host/site, e.g. ibqbjb.fa.ocs.oraclecloud.com/Honeywell. Finds the site's own id for India first."""
    host, site = ref.split("/", 1)
    base = f"https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true"
    job = f"https://{host}/hcmUI/CandidateExperience/en/sites/{site}/job/"
    first = json.loads(fetch(f"{base}&finder=findReqs;siteNumber={site},facetsList=LOCATIONS,limit=1"))["items"][0]
    here = next((x["Id"] for x in first.get("locationsFacet") or [] if x.get("Name") == "India"), None)
    searches = ([(f"selectedLocationsFacet={here}", 6)] if here else [("keyword=India", 1)]) + [("keyword=intern", 1)]
    for search, pages in searches:
        for offset in range(0, pages * 25, 25):
            time.sleep(PAUSE)
            it = json.loads(fetch(f"{base}&expand=requisitionList&finder=findReqs;siteNumber={site},{search},limit=25,offset={offset},sortBy=POSTING_DATES_DESC"))["items"][0]
            reqs = it.get("requisitionList") or []
            for j in reqs:
                yield j["Title"], j.get("PrimaryLocation") or "", job + str(j["Id"]), j.get("PostedDate")
            if len(reqs) < 25:
                break


def successfactors(ref):
    """A SuccessFactors careers site, by address. address/all skips the location filter, for an employer
    whose site can't search by country and only hires in India."""
    ref, _, everywhere = ref.partition("/")
    where = "" if everywhere else "India"
    seen = set()
    for _ in range(12):
        page = fetch(f"https://{ref}/search/?q=&locationsearch={where}&startrow={len(seen)}&sortColumn=referencedate&sortDirection=desc")
        links = list(re.finditer(r'<a\b(?=[^>]*class="jobTitle-link)[^>]*?href="(/[^"]+)"[^>]*>(.*?)</a>', page, re.S))
        new = 0
        for n, m in enumerate(links):
            if m[1] in seen:
                continue
            seen.add(m[1])
            new += 1
            # everything up to the next job belongs to this one
            stop = next((x.start() for x in links[n + 1:] if x[1] != m[1]), m.end() + 6000)
            row = page[m.end():stop]
            place = re.search(r'\bid="[^"]*section-location-value"[^>]*>([^<]+)', row) or re.search(r'class="jobLocation[^"]*">\s*(?:<span class="jobLocation">)?([^<]+)', row)
            date = re.search(r'class="jobDate[^"]*">\s*([^<]+)', row)
            yield text(m[2]), india(text(place[1]) if place else ""), f"https://{ref}{h.unescape(m[1])}", text(date[1]) if date else None
        if new < 10 or len(seen) >= 200:
            break
        time.sleep(PAUSE)


def sfjobs(ref):
    """The newer SuccessFactors careers site: address/language, e.g. jobs.standardchartered.com/en_GB.
    address/language/keyword searches for the word India instead, where the location search is empty."""
    host, locale, *keyword = ref.split("/")
    for page in range(8):
        data = json.loads(fetch(f"https://{host}/services/recruiting/v1/jobs", {
            "locale": locale, "pageNumber": page, "sortBy": "date", "keywords": "India" if keyword else "", "location": "" if keyword else "India", "facetFilters": {}, "brand": "",
            "skills": [], "categoryId": 0, "alertId": "", "rcmCandidateId": ""}))
        jobs = [j["response"] for j in data.get("jobSearchResult") or []]
        for j in jobs:
            place = " / ".join(text(x) for x in (j.get("jobLocationShort") or [])[:4])
            country = ", ".join(j.get("custCountryRegion") or j.get("jobLocationCountry") or [])
            yield (text(j.get("unifiedStandardTitle", "")), ", ".join(x for x in (j.get("custprimecity") or place, country) if x) if keyword else india(place),
                   f"https://{host}/job/{h.unescape(j.get('unifiedUrlTitle') or 'job')}/{j['id']}-{locale}", j.get("unifiedStandardStart"))
        if len(jobs) < 10:
            break
        time.sleep(PAUSE)


def phenom(ref):
    """A Phenom careers site, by address."""
    for start in range(0, 200, 50):
        found = json.loads(fetch(f"https://{ref}/widgets", {
            "lang": "en_global", "deviceType": "desktop", "country": "global", "pageName": "search-results", "ddoKey": "refineSearch", "sortBy": "Most recent",
            "subsearch": "", "from": start, "jobs": True, "counts": True, "all_fields": ["country"], "size": 50, "clearAll": False, "jdsource": "facets",
            "isSliderEnable": False, "pageId": "page20", "siteType": "external", "keywords": "", "global": True, "selected_fields": {"country": ["India"]}, "locationData": {}}))["refineSearch"]
        jobs = (found.get("data") or {}).get("jobs") or []
        for j in jobs:
            yield j["title"], j.get("cityStateCountry") or j.get("location") or "India", f"https://{ref}/job/{j['jobId']}", j.get("postedDate")
        if start + 50 >= (found.get("totalHits") or 0):
            break
        time.sleep(PAUSE)


def pcsx(ref):
    """Eightfold's newer careers site: address/domain, e.g. careers.qualcomm.com/qualcomm.com."""
    host, domain = ref.split("/", 1)
    for query, pages in (("location=India&query=", 12), ("location=&query=intern", 2)):
        for page in range(pages):
            try:
                data = json.loads(fetch(f"https://{host}/api/pcsx/search?domain={domain}&{query}&start={page * 10}&sort_by=timestamp"))["data"]
            except urllib.error.HTTPError as e:
                if e.code == 429 and page:
                    return  # asked to slow down: the newest jobs are already read
                raise
            jobs = data.get("positions") or []
            for j in jobs:
                yield j["name"], " / ".join(j.get("locations") or []), f"https://{host}{j['positionUrl']}", j.get("postedTs")
            if (page + 1) * 10 >= (data.get("count") or 0):
                break
            time.sleep(PAUSE * 3)


def radancy(ref):
    """A Radancy (TalentBrew) careers site, by address. The job's address carries its city."""
    seen = set()
    for page in range(1, 7):
        t = fetch(f"https://{ref}/search-jobs/India?p={page}" if page > 1 else f"https://{ref}/search-jobs/India")
        new = 0
        for m in re.finditer(r'<a\b[^>]*href="((?:/[a-z-]+)?/job/([^/"]+)/([^/"]+)/\d+/\d+)"[^>]*>(.*?)</a>', t, re.S):
            if m[1] in seen:
                continue
            seen.add(m[1])
            new += 1
            title = re.search(r"<h[2-4][^>]*>(.*?)</h[2-4]>", m[4], re.S)
            name = text(title[1] if title else m[4]) or m[3].replace("-", " ").title()
            yield name, urllib.parse.unquote(m[2]).replace("-", " ").title(), f"https://{ref}{m[1]}", None
        if new < 5:
            break
        time.sleep(PAUSE)


def ripplehire(ref):
    """RippleHire: name/token, or name/token/global for an employer that also hires abroad there, where a job
    counts as India only if its city says so. The token is the one in the address of the public careers page."""
    name, token, *wide = ref.split("/")
    for page in range(8):
        params = {"campaignSeq": "", "search": "*:*", "token": token, "source": "CAREERSITE", "pagesize": 50, "page": page}
        data = json.loads(fetch(f"https://{name}.ripplehire.com/candidate/candidatejobsearch", form={"careerSiteUrlParams": json.dumps(params), "lang": "en"}))
        jobs = data.get("jobVoList") or []
        for j in jobs:
            if years(j.get("jobMinExp")) <= MAX_YEARS:
                place = j.get("locations") or j.get("jobLocation") or ""
                yield (j["jobTitle"], place.title() if wide else india(place),
                       f"https://{name}.ripplehire.com/candidate/?token={token}&source=CAREERSITE#detail/job/{j['jobSeq']}", j.get("jobPostedDate"))
        if (page + 1) * 50 >= (data.get("totalJobCount") or 0):
            break
        time.sleep(PAUSE)


# ---------------------------------------------------------------- one employer each
def accenture(_ref):
    for page in range(10):
        jobs = json.loads(fetch("https://www.accenture.com/api/accenture/elastic/findjobs", form={
            "startIndex": page * 48, "maxResultSize": 48, "jobKeyword": "", "jobCountry": "India", "jobLanguage": "en", "countrySite": "in-en",
            "sortBy": 1, "searchType": "vectorSearch"})).get("data") or []
        for j in jobs:
            if j.get("careerLevel") in ("New Associate", "Associate", "Analyst", "Intern", "Internship"):  # "Senior Analyst" and up need years
                yield j["title"], india(" / ".join(j.get("location") or [])), j["jobDetailUrl"].replace("{0}", "in-en").rstrip("&"), (j.get("updateDate") or "")[:10]
        if len(jobs) < 48:
            break
        time.sleep(PAUSE)


def infosys(_ref):
    for j in json.loads(fetch("https://intapgateway.infosysapps.com/careersci/search/intapjbsrch/getCareerSearchJobs?sourceId=1,21&searchText=ALL")):
        if years(j.get("minExperienceLevel")) <= MAX_YEARS:
            title = j.get("postingTitle") or j.get("roleDesignation") or ""
            yield (f"{title} ({j['roleDesignation']})" if j.get("roleDesignation") and j["roleDesignation"].lower() not in title.lower() else title,
                   f"{(j.get('location') or '').title()}, {j.get('country') or 'India'}",
                   f"https://career.infosys.com/jobdesc?jobReferenceCode={j['referenceCode']}", (j.get("createdOn") or "")[:10])


def ibm(_ref):
    for level in ("Internship", "Entry Level"):
        for start in (0, 100, 200):
            data = json.loads(fetch("https://www-api.ibm.com/search/api/v2", {
                "appId": "careers", "scopes": ["careers2"], "query": {"bool": {"must": []}},
                "post_filter": {"bool": {"must": [{"term": {"field_keyword_05": "India"}}, {"term": {"field_keyword_18": level}}]}},
                "size": 100, "from": start, "sort": [{"dcdate": "desc"}], "lang": "zz", "localeSelector": {}, "sm": {"query": "", "lang": "zz"},
                "_source": ["title", "url", "field_keyword_18", "field_keyword_19", "dcdate"]}))["hits"]["hits"]
            for j in (x["_source"] for x in data):
                yield j["title"] + (" (entry level)" if level == "Entry Level" and "entry" not in j["title"].lower() else ""), india(j.get("field_keyword_19") or ""), j["url"], (j.get("dcdate") or "")[:10]
            if len(data) < 100:
                break
            time.sleep(PAUSE)


def zoho(_ref):
    page = fetch("https://careers.zohocorp.com/jobs/Careers")
    blob = max((h.unescape(v) for v in re.findall(r'<input[^>]*value="(\[[^"]*Posting_Title[^"]*\])"', page)), key=len)
    for j in json.loads(blob):
        if years(j.get("Work_Experience")) <= MAX_YEARS:
            yield j.get("Posting_Title") or j["Job_Opening_Name"], ", ".join(x for x in [j.get("City"), j.get("Country") or j.get("Country1")] if x), \
                f"https://careers.zohocorp.com/jobs/Careers/{j['id']}", j.get("Date_Opened")


def cognizant(_ref):
    for page in range(1, 16):
        t = fetch(f"https://careers.cognizant.com/india-en/jobs/?page={page}")
        found = re.findall(r'<a class="stretched-link js-view-job" href="(/india-en/jobs/[^"]+)">(.*?)</a>(.*?)(?=<a class="stretched-link js-view-job"|</main>|$)', t, re.S)
        for link, title, rest in found:
            place = re.search(r'job-location[^>]*>(.*?)</li>|class="list-inline-item[^"]*">\s*([^<]+)<', rest, re.S)
            yield text(title), india(text((place[1] or place[2]) if place else "")), f"https://careers.cognizant.com{link}", None
        if len(found) < 5:
            break
        time.sleep(PAUSE)


def atlassian(_ref):
    page = fetch("https://www.atlassian.com/company/careers/all-jobs")
    for m in re.finditer(r'\{"applyUrl":"([^"]+)","category":"[^"]*","id":"(\d+)","locations":(\[[^\]]*\])', page):
        slug = re.search(r"/jobs/\d+/([^/]+)/", m[1])
        title = re.search(r'"id":"' + m[2] + r'".{0,6000}?"title":"([^"]+)"', page[m.start():m.start() + 60000], re.S)
        name = title[1] if title else slug[1].replace("-", " ").title() if slug else ""
        if name:
            yield name, " / ".join(json.loads(m[3])), f"https://www.atlassian.com/company/careers/details/{m[2]}", None


def servicenow(_ref):
    seen = set()
    for page in range(1, 20):
        t = fetch(f"https://careers.servicenow.com/jobs/?page={page}&country=India", agent="Mozilla/5.0 (compatible; undumployed-hiring-now/1.0; +https://github.com/shahanxd/undumployed)")
        new = 0
        for card in t.split('class="card card-job"')[1:]:
            link = re.search(r'js-view-job" href="(/jobs/[^"]+)">([^<]+)', card)
            if link and link[1] not in seen:
                seen.add(link[1])
                new += 1
                yield text(link[2]), " / ".join(text(x) for x in re.findall(r'job-location-item">([^<]+)', card)), f"https://careers.servicenow.com{link[1]}", None
        if not new:
            break
        time.sleep(PAUSE)


def tataelxsi(_ref):
    """tataelxsi.com lists its openings in plain HTML, with the years of experience asked for."""
    seen = set()
    for page in range(1, 20):
        t = fetch(f"https://www.tataelxsi.com/careers/job-openings?page={page}")
        rows = re.findall(r"<h3>([^<]+)</h3>\s*<p>([^<]*)</p>.*?<p>([^<]*)</p>\s*<a href=\"([^\"]+)\" class=\"jknmre\"", t, re.S)
        new = [r for r in rows if r[3] not in seen]
        for title, facts, date, url in new:
            seen.add(url)
            place, asked = (text(facts).split("|") + [""])[:2]
            if years(asked) <= MAX_YEARS:
                yield text(title), india(place), url, text(date)
        if not new:
            break


READERS = {f.__name__: f for f in (oracle, successfactors, sfjobs, phenom, pcsx, radancy, ripplehire, accenture, infosys, ibm, zoho, cognizant, atlassian, servicenow, tataelxsi)}
