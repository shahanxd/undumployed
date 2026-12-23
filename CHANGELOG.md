# Changelog

All notable changes to this collection. Dates are when the sweep was done.

## 2026-12-23: Wording, a license, and visit counts

- The site no longer says every entry was checked by hand. It says when the list was last updated, and entries we couldn't confirm still say so.
- Added a license: MIT for the code, CC BY 4.0 for the list.
- The site counts page visits with Vercel Web Analytics. No cookies, and searches, filters and shared lists are left out.

## 2026-12-22: Every page watched, and twice the companies

- **Every entry is now reread daily.** A script opens the official page behind each opportunity and event once a day and looks for the dates. If a page still says what we say, the entry says so. If it gives a new date, the entry points it out and it goes on [a list for a person to check](sources/watch.md). The script never edits an entry. About four in five pages can be read this way; the rest are drawn by JavaScript, are PDFs, or turn scripts away.
- Its first run confirmed five dates we only had as estimates: DESY (Jan 31, now open), Season of KDE (Jan 14), Newton International Fellowships (Mar 10), HFSP's letter of intent (May 11) and FIRST Tech Challenge India's qualifier video (Jan 1). EY Techathon's ideas are due Jan 17, not Jan 15. Dead links are replaced in 13 entries.
- **Hiring now reads 726 companies**, up from 342, and covers far more than tech: IT services and consulting, pharma and healthcare, energy and infrastructure, consumer, retail and travel, and media join the list. New ones include Accenture, Infosys, Wipro, HCLTech, Cognizant, Deloitte, EY, KPMG, PwC, HDFC Bank, Axis Bank, Kotak, HSBC, Microsoft, IBM, Oracle, Qualcomm, Mahindra, Tata Motors, Tata Steel, Sun Pharma, Cipla, Unilever and Nestlé. The Field filter has matching choices.
- Corrected: eight companies whose job board belonged to a different company with the same name (Navi, Slice, Zomato, BlueStone, Fi Money, Circle, Runway and Magic). Four now have the right board; the rest are gone until we find one.
- Not watched, because their sites turn scripts away or need a login: TCS, Reliance, Larsen & Toubro, Flipkart, Meta and [a few others](internships/hiring-now.md).

## 2026-12-21: Deep sweep, across every board

- **228 new entries**, the biggest addition so far: 187 opportunities and 41 events, plus 9 student perks. About 50 opportunity boards were read by script, some 4,200 leads were cut down to the ones not already here, and each entry was then written from the organiser's own page where it could be read. Anything that couldn't be confirmed says so.
- **Closing in the next month:** NFI's rural internship and Tata Capital Pankh (Dec 31), Jane Street's Bridge and INSIGHT London (Jan 3), Max Planck demographic research in Rostock (Jan 4), Yenching Global Symposium (Jan 11, flights covered), Vienna BioCenter Summer School (Jan 11), Santa Fe Institute (Jan 13, $7,000 with housing), KTH's India scholarship (Jan 15).
- **Research in India** gained 28 entries, including CMI, S. N. Bose Centre, IUAC, NCPOR, Bose Institute, IIT Tirupati, IIT Goa and BITS Goa. **Study abroad** gained 29, including UCL's Global Master's Scholarship (five places kept for India) and ENS de Lyon.
- **Law, writing, film and engineering students** have far more to enter: six moot courts, writing prizes, student film awards and vehicle-design contests.
- About 20 entries whose deadlines passed or changed this week have their next dates, and five events that finished rolled to 2027. Entrepreneur First and Jane Street opened new rounds.
- Corrected: Google's free plan for Indian students is now AI Plus with 400 GB (redeem by Dec 31); KubeCon India and Open Source Summit India are now one event, Open Nexus India (Sep 9–10, Bengaluru); picoCTF is now CyLab Prime CTF (Mar 10–17); Tryst and Techkriti moved to January.
- **Hiring now** watches 80 more companies, 342 in all, including LinkedIn, Samsung, Cisco, Visa, Red Hat, AlphaGrep and S&P Global. Companies on Workday are read a few at a time so that a busy server no longer leaves some of them empty for weeks.

## 2026-12-14: When to start, what fits you, and shortlists

- **When to start.** Every dated entry now has a start-by date, counted back from the deadline by the slowest thing it asks for (four weeks for recommendation letters, three for a statement). It's an estimate and says so. Sort opportunities by it, or switch the Deadlines page to it.
- **What fits you.** Change "I'm an undergrad and I'm into software" once and the site remembers: the home page shows what to start on first, Opportunities gets a "Fits me" button, and each entry says whether it looks open to you. It stays in your browser. There's no account and nothing is sent anywhere.
- **Calendar, without signing in.** Add one deadline to Google Calendar, or follow a calendar of your saved list, your stage and field, or everything. Dates we change should change there too. The feed is `api/calendar.js`.
- **Saved is now a plan.** It works out what to do next across everything you've saved, and shared work shows up once: one "Ask for recommendation letters" for five programs. Tick things off, or take the whole list to another device with a link.
- **Shortlists.** Seven short lists as cards you can swipe, save, send or download as pictures, plus 22 [labs in India](internships/labs-india.md) whose own site says how they take interns.
- **Easier to find.** Search engines and AI assistants can now read every page without running the site: full text, structured data, `llms.txt`, dated sitemap entries, and a ping to IndexNow when pages change.
- IIT Hyderabad's SURE is tagged as a stipend, not fully funded: interns pay their own mess charges.

## 2026-12-14: December sweep

- 32 deadlines that had passed were rolled to their next cycle (`Next: ~Mon 2027`). Recurring programs stay listed.
- About 120 entries were checked against official pages and updated: CERN (Jan 21), ETH SSRF (Dec 16), Caltech SURF (Feb 22, earlier than listed), UTRIP (Dec 25, funding corrected), JNCASR SRFP (Jan 15, stipend now ₹12,500), RBI summer placement (₹25,000/mo), GSoC 2027 dates, Y Combinator's 2027 deadlines, Imagine Cup, START Hack, INOI, Swift Student Challenge, Gates Cambridge, Eiffel, LAMP, Young India Fellowship, Teach For India, Gandhi Fellowship and more. Citi India's 2027 summer analyst roles are open.
- New: JNCASR North-East Summer Research Fellowship, MoSPI statistics internship, Stipendium Hungaricum, FFE Scholarship, AICTE Pragati and Saksham, Azim Premji Scholarship, Hack-Nation Global AI Hackathon, DeveloperWeek 2027 Hackathon, Lee Kuan Yew Global Business Plan Competition, Entrepreneurship World Cup, a Google Quantum AI Kaggle drop, and four conferences with student travel support (ICSE, EGU, The Web Conference, SIGCSE).
- Events rolled to their 2027 editions. Student perks rechecked: GitHub Copilot for students is now limited, and JetBrains AI is a trial.
- Moved to defunct: Processing Foundation Fellowship (US-only now). React India moved to dormant after its final edition.

## 2026-11-30: Hiring now, and real addresses

- **Hiring now**, a new page: internships, new-grad roles and jobs open right now at 238 companies across big tech, quant and trading, banks and fintech, product companies, AI labs, Indian startups and chips and hardware. A GitHub Action reads each company's own job board every six hours, so a role appears within hours of being posted and leaves when it's taken down. Internships and new-grad roles are kept from anywhere; other jobs only in India or remote, without senior roles, and at most 40 per company. A filter separates internships, new grad and jobs. It shows India and remote by default, with roles abroad one click away. The newest five also show on the home page. The companies are listed in [internships/hiring-now.md](internships/hiring-now.md).
- Every entry now has its own address, like `/o/iit-kanpur-surge`, that search engines can find and link previews can read. The site looks and works the same: an entry still opens in the side panel over the list. Old `#/` links keep working.

## 2026-11-30: November sweep

- 32 deadlines that had passed were rolled to their next cycle (`Next: ~Mon 2027`). Ones still open got their current dates instead: US Regular Decision (Jan 1), Erasmus Mundus (per programme, Dec–Feb), Jane Street FOCUS and Bridge, IUSSTF, and NITI Aayog's monthly window. Expired drops stay listed under "Recently ended".
- India fellowships re-checked: Young India Fellowship (rounds to Mar 21, 2027), LAMP (opened Nov 29), NSP schemes, PM YASASVI, Amazon Future Engineer (now Nov 30, fresh applications), INSPIRE SHE, UGC-NET and CSIR-NET December exam dates, Aditya Birla and Jagriti Yatra moved to their next cycles.
- New: MPIA Summer Internship (Heidelberg), Purdue SURF, Rockefeller University SURF, Tsinghua Global Research Program, NGSF Internship Program, NL Scholarship, Lund University Global Scholarship, NFL Big Data Bowl 2027, and two drops: Google's Physical-Engineering's Last Exam on Kaggle and the Open Agentic Web Challenge.
- The README's dated list now shows December's deadlines.

## 2026-11-03: A new home page

- The bay is now a rendered scene instead of hand-drawn SVG. It appears at once, and the water, clouds, surf, smoke and the lighthouse's beam are live. The beam turns on its own and swings toward your cursor or the search box. Theme and scroll fade between dusk, night and the storm.
- The first screen no longer holds for a long scroll: the list's edge shows from the start, and the list sits on a solid sheet. The page ends with "What's undumployed" and the dedication over the night sea.
- With reduced motion, or without WebGL, the home page shows a still picture. Other pages don't load the scene at all.
- `scripts/scene/` has the tools that render the pictures.

## 2026-10-26: October sweep, Drops

**Drops: one-off opportunities**
- New [drops.md](drops.md) for one-off and limited-edition opportunities (a lab's first hackathon, a sponsored Kaggle competition). Each drop is a normal entry in its category file, tagged `edition=one-off` with an `expires` date, so it also shows under its category. `scripts/build_drops.py` generates the list and CI checks it.
- A quality bar in [CONTRIBUTING.md](CONTRIBUTING.md#drops-one-off-opportunities) keeps it from filling with filler: free to enter, an official page with dates and eligibility, open to students in India, a named organiser, plus at least two signals (a known backer, ≥$5k / ₹2L in prizes, credits/interviews/travel, recognisable mentors, a good track record).
- First drops: Lexsi AI Safety & Alignment Hackathon (with Cohere Labs and Hugging Face), Meta VR Start Developer Competition 2026 and Google DeepMind's Gemma 4 Developer Agent Competition on Kaggle.
- [sources/watchlist.md](sources/watchlist.md) lists where we look for them; a "Spotted a drop" issue template lets anyone send one in.
- Website: a Drop badge, a "One-off drops" filter, a Drops strip on the home page; drops hide themselves once they expire.

**Sweep**
- Every deadline that passed since Sep 29 was rolled to its next cycle, and windows that have since opened got their real dates: UGC-NET (Oct 28), CSIR-NET (Nov 5), NVIDIA Graduate Fellowship (Oct 30), IEEEXtreme (Oct 28), ZIO (Nov 21), speedrun SR008 (Nov 1), Twilio Champions (open to Feb 28), Imagine Cup 2027 and TreeHacks 2027 (open now), among others.
- New recurring entries: Apart Research AI-safety sprints, and hackaTUM, HackUPC and START Hack for the thin Europe hackathon section.
- 14 past events rolled to their 2027 editions (IROS 2027 Florence, IAC 2027 Poznań and more); two 2026 entries dropped because their 2027 entry already existed.
- Removed after two or more years without an edition, or with a dead official page: CSIR Innovation Award for School Children, KPMG Ideation Challenge, Mahindra War Room, Glow & Lovely Foundation Scholarship, Google Research India AI Summer School, FOSSASIA Codeheat, Twitch Ambassador, plus the one-off Figma Config India. Each is in its file's removed/defunct table. Khorana Program and Meta Hacker Cup are marked paused/unannounced rather than removed.
- Entries still marked ⚠️ unverified: 56 (from 61).

## 2026-09-29: Verification pass, tags, website

- Every entry flagged ⚠️ in the rebuild was re-checked against its official source. Each proposed fix was challenged by a second, independent check before it went in, and every file was audited for contradictions, stale dates and broken formatting. Entries still marked unverified went from more than 140 to 61.
- Programs that ended, became paid-only or closed to students in India were removed. Each file's "Removed this cycle" section says what went and why.
- A program listed in two files now has one full entry and a short cross-reference, and the website shows it once, under both categories.
- Corporate hackathons link to their official registration pages instead of Unstop search results. Flipkart GRiD and Myntra HackerRamp now run on MyCareernet.
- The writing was edited into plainer language: long dashes and stock phrases were replaced, and a second reader checked every rewritten line for changes in meaning. Headings written "X — Y" now read "X: Y", and every link to them was updated.
- Facet tag lines (`<!-- tags: … -->`) added under every entry heading so the site can filter by stage, field, region, funding, gates and format.
- New static website in `site/`: search with dropdown filters, a month-by-month deadlines page, events, perks, guides, and saved items with calendar export. Built from the markdown by `scripts/build_site_data.py` and deployed on Vercel. The home page opens on a hand-drawn Arcadia Bay: as you scroll, the sun sets, the lighthouse comes on and a storm rolls in.
- CI now also checks `site/data` freshness and internal links.

## 2026-09-29: Full rebuild

**Structure**
- Split `internships/` into research-india, research-global, tech-companies, finance-quant-consulting, government-and-non-tech.
- New top-level folders: `open-source/`, `competitions/`, `communities/` (replaces `insider-programs/`), `student-perks/`, `startups/` (replaces `startup-programs/`).
- `fellowships/global.md` → `fellowships/study-abroad.md`; new `fellowships/research-and-networking.md` (forums, PhD fellowships, travel grants, summer schools, AI-safety programs).
- `events/` split into tech-global, research-conferences, india, arts-culture. Visa table moved to `guides/visas-for-indian-passport.md`.
- New guides: timeline-by-year, visas-for-indian-passport, interviews-and-tests.
- Added GitHub issue/PR templates and a monthly link-check workflow.

**Content**
- Every entry re-verified against official sources for the 2026–27 cycle. Passed deadlines (Schwarzman, Mitacs Globalink, Jane Street SEE India, DEF CON 34, Gamescom, IFA, Tokyo Game Show, Ars Electronica, Ziro, Venice, TIFF, Tomorrowland, Tour de France, Burning Man, Farnborough, HackMIT, etc.) rolled to their next edition.
- Roughly 5× more entries. New coverage: government & policy internships, econ/RA roles, law, journalism, design, social-sector fellowships, Indian state startup grants, school-level scholarships, women-in-tech programs, student design awards, college fests, conference travel grants, PhD fellowships, ambassador programs, and free student perks.
- Discontinued programs removed or marked (see each file's report line).

## 2026-08: Initial collection

- First public version: ~120 entries across fellowships, internships, hackathons, events, insider programs, startup programs, and two guides.
