# Hiring now: the companies we watch

The [Hiring now](https://undumployed.vercel.app/hiring) page lists internships, new-grad roles and jobs that are open right now: internships and new-grad roles anywhere, and other jobs in India or remote, leaving out senior ones. It's built for students in India: India and remote roles are shown first, and each company's roles abroad are capped at ten. Boards that couldn't be read in the last run are listed under `failed` in `site/data/postings.json`. Every few hours `scripts/fetch_postings.py` reads the public job board of each company below and keeps the roles that fit. A role shows up within hours of being posted and disappears once the company takes it down.

These are collected automatically, not hand-checked like the rest of the list. Each one links to the company's own application page.

**Add a company:** add a row with its job board. The board is where its careers page sends you: `greenhouse:<id>` for `boards.greenhouse.io/<id>`, `lever:<id>` for `jobs.lever.co/<id>`, `ashby:<id>` for `jobs.ashbyhq.com/<id>`, `smartrecruiters:<id>` for `jobs.smartrecruiters.com/<id>`, `workable:<id>` for `apply.workable.com/<id>`, `workday:<tenant>.wd<n>/<site>` for `<tenant>.wd<n>.myworkdayjobs.com/<site>`. Tiers: Big tech, Quant & trading, Banks, payments & fintech, Product & software, AI labs & AI startups, Indian product & startups, Core engineering & manufacturing, Chips & hardware.

Google, Apple, JPMorgan Chase and Goldman Sachs have their own careers search instead of a common job board; the fetcher has a reader for each (`google:`, `apple:`, `jpmorgan:`, `goldman:`). Not watched yet: Microsoft, Meta, Citadel, D. E. Shaw, Flipkart, PhonePe and Zoho, whose careers sites either block automated reading or load roles in a way that can't be read reliably. Their programs are in the hand-checked list ([tech companies](tech-companies.md), [finance and quant](finance-quant-consulting.md)).

**342 companies**

| Company | Tier | Job board |
|---------|------|-----------|
| Adobe | Big tech | `workday:adobe.wd5/external_experienced` |
| Airbnb | Big tech | `greenhouse:airbnb` |
| Amazon | Big tech | `amazon:` |
| Apple | Big tech | `apple:` |
| ByteDance | Big tech | `smartrecruiters:ByteDance` |
| Cisco | Big tech | `workday:cisco.wd5/Cisco_Careers` |
| Google | Big tech | `google:` |
| LinkedIn | Big tech | `smartrecruiters:LinkedIn3` |
| Netflix | Big tech | `eightfold:explore.jobs.netflix.net/netflix.com` |
| NVIDIA | Big tech | `workday:nvidia.wd5/NVIDIAExternalCareerSite` |
| Salesforce | Big tech | `workday:salesforce.wd12/External_Career_Site` |
| Samsung | Big tech | `workday:sec.wd3/Samsung_Careers` |
| Akuna Capital | Quant & trading | `greenhouse:akunacapital` |
| AlphaGrep | Quant & trading | `greenhouse:alphagrepsecurities` |
| Belvedere Trading | Quant & trading | `lever:belvederetrading` |
| DRW | Quant & trading | `greenhouse:drweng` |
| ExodusPoint | Quant & trading | `greenhouse:exoduspoint` |
| Flow Traders | Quant & trading | `greenhouse:flowtraders` |
| Graviton Research Capital | Quant & trading | `greenhouse:gravitonresearchcapital` |
| Hudson River Trading | Quant & trading | `greenhouse:wehrtyou` |
| IMC Trading | Quant & trading | `greenhouse:imc` |
| Jane Street | Quant & trading | `greenhouse:janestreet` |
| Jump Trading | Quant & trading | `greenhouse:jumptrading` |
| Man Group | Quant & trading | `greenhouse:mangroup` |
| NK Securities Research | Quant & trading | `greenhouse:nksecuritiesresearch` |
| Point72 | Quant & trading | `greenhouse:point72` |
| Qube Research & Technologies | Quant & trading | `greenhouse:quberesearchandtechnologies` |
| Schonfeld | Quant & trading | `greenhouse:schonfeld` |
| Squarepoint | Quant & trading | `greenhouse:squarepointcapital` |
| Tower Research Capital | Quant & trading | `greenhouse:towerresearchcapital` |
| Virtu | Quant & trading | `greenhouse:virtu` |
| WorldQuant | Quant & trading | `greenhouse:worldquant` |
| Adyen | Banks, payments & fintech | `greenhouse:adyen` |
| Affirm | Banks, payments & fintech | `greenhouse:affirm` |
| Airwallex | Banks, payments & fintech | `ashby:airwallex` |
| Bank of America | Banks, payments & fintech | `workday:ghr.wd1/Lateral-US` |
| Barclays | Banks, payments & fintech | `workday:barclays.wd3/External_Career_Site_Barclays` |
| Binance | Banks, payments & fintech | `greenhouse:binance` |
| BitGo | Banks, payments & fintech | `greenhouse:bitgo` |
| BlackRock | Banks, payments & fintech | `workday:blackrock.wd1/BlackRock_Professional` |
| Block | Banks, payments & fintech | `greenhouse:block` |
| Brex | Banks, payments & fintech | `greenhouse:brex` |
| Broadridge | Banks, payments & fintech | `workday:broadridge.wd5/Careers` |
| Chime | Banks, payments & fintech | `greenhouse:chime` |
| Circle | Banks, payments & fintech | `ashby:circle` |
| Citi | Banks, payments & fintech | `workday:citi.wd5/2` |
| Coinbase | Banks, payments & fintech | `greenhouse:coinbase` |
| Deutsche Bank | Banks, payments & fintech | `workday:db.wd3/DBWebsite` |
| FactSet | Banks, payments & fintech | `workday:factset.wd108/FactSetCareers` |
| Fireblocks | Banks, payments & fintech | `greenhouse:fireblocks` |
| Fiserv | Banks, payments & fintech | `workday:fiserv.wd5/EXT` |
| Gemini | Banks, payments & fintech | `greenhouse:gemini` |
| Goldman Sachs | Banks, payments & fintech | `goldman:` |
| Invesco | Banks, payments & fintech | `workday:invesco.wd1/IVZ` |
| JPMorgan Chase | Banks, payments & fintech | `jpmorgan:` |
| Marsh McLennan | Banks, payments & fintech | `workday:mmc.wd1/MMC` |
| Mastercard | Banks, payments & fintech | `workday:mastercard.wd1/CorporateCareers` |
| Monzo | Banks, payments & fintech | `greenhouse:monzo` |
| Morgan Stanley | Banks, payments & fintech | `workday:ms.wd5/External` |
| N26 | Banks, payments & fintech | `greenhouse:n26` |
| Nium | Banks, payments & fintech | `lever:nium` |
| Northern Trust | Banks, payments & fintech | `workday:ntrs.wd1/northerntrust` |
| Nubank | Banks, payments & fintech | `ashby:nubank` |
| OKX | Banks, payments & fintech | `greenhouse:okx` |
| Pagaya | Banks, payments & fintech | `greenhouse:pagaya` |
| Payoneer | Banks, payments & fintech | `greenhouse:payoneer` |
| PayPal | Banks, payments & fintech | `workday:paypal.wd1/jobs` |
| Plaid | Banks, payments & fintech | `ashby:plaid` |
| Ramp | Banks, payments & fintech | `ashby:ramp` |
| Ripple | Banks, payments & fintech | `greenhouse:ripple` |
| Robinhood | Banks, payments & fintech | `greenhouse:robinhood` |
| S&P Global | Banks, payments & fintech | `workday:spgi.wd5/SPGI_Careers` |
| SoFi | Banks, payments & fintech | `greenhouse:sofi` |
| State Street | Banks, payments & fintech | `workday:statestreet.wd1/Global` |
| Stripe | Banks, payments & fintech | `greenhouse:stripe` |
| Synchrony | Banks, payments & fintech | `workday:synchronyfinancial.wd5/careers` |
| Upstart | Banks, payments & fintech | `greenhouse:upstart` |
| Vanguard | Banks, payments & fintech | `workday:vanguard.wd5/vanguard_external` |
| Visa | Banks, payments & fintech | `workday:visa.wd5/Visa` |
| Wells Fargo | Banks, payments & fintech | `workday:wd1.myworkdaysite.com/wf/WellsFargoJobs` |
| Wise | Banks, payments & fintech | `smartrecruiters:Wise` |
| Agoda | Product & software | `greenhouse:agoda` |
| Airtable | Product & software | `greenhouse:airtable` |
| Algolia | Product & software | `greenhouse:algolia` |
| Amplitude | Product & software | `ashby:amplitude` |
| Asana | Product & software | `greenhouse:asana` |
| Attentive | Product & software | `greenhouse:attentive` |
| Autodesk | Product & software | `workday:autodesk.wd1/Ext` |
| Benchling | Product & software | `ashby:benchling` |
| Calendly | Product & software | `greenhouse:calendly` |
| Canva | Product & software | `smartrecruiters:Canva` |
| Carta | Product & software | `greenhouse:carta` |
| Celonis | Product & software | `greenhouse:celonis` |
| Checkr | Product & software | `greenhouse:checkr` |
| CircleCI | Product & software | `greenhouse:circleci` |
| Cloudflare | Product & software | `greenhouse:cloudflare` |
| Cockroach Labs | Product & software | `greenhouse:cockroachlabs` |
| Contentful | Product & software | `greenhouse:contentful` |
| Coupang | Product & software | `greenhouse:coupang` |
| Coursera | Product & software | `greenhouse:coursera` |
| CrowdStrike | Product & software | `workday:crowdstrike.wd5/crowdstrikecareers` |
| Databricks | Product & software | `greenhouse:databricks` |
| Datadog | Product & software | `greenhouse:datadog` |
| Dataiku | Product & software | `greenhouse:dataiku` |
| DigitalOcean | Product & software | `greenhouse:digitalocean98` |
| Discord | Product & software | `greenhouse:discord` |
| Docker | Product & software | `ashby:docker` |
| DoorDash | Product & software | `greenhouse:doordashusa` |
| Doximity | Product & software | `greenhouse:doximity` |
| Dropbox | Product & software | `greenhouse:dropbox` |
| Duolingo | Product & software | `greenhouse:duolingo` |
| Elastic | Product & software | `greenhouse:elastic` |
| Endava | Product & software | `smartrecruiters:Endava` |
| Epic Games | Product & software | `greenhouse:epicgames` |
| Expensify | Product & software | `ashby:expensify` |
| Experian | Product & software | `smartrecruiters:Experian` |
| Extreme Networks | Product & software | `lever:extremenetworks` |
| Faire | Product & software | `greenhouse:faire` |
| Figma | Product & software | `greenhouse:figma` |
| Five9 | Product & software | `greenhouse:five9` |
| Fivetran | Product & software | `greenhouse:fivetran` |
| Flexport | Product & software | `greenhouse:flexport` |
| GitLab | Product & software | `greenhouse:gitlab` |
| GoDaddy | Product & software | `greenhouse:godaddy` |
| Gong | Product & software | `smartrecruiters:Gong` |
| Grab | Product & software | `smartrecruiters:Grab` |
| Grafana Labs | Product & software | `greenhouse:grafanalabs` |
| Guidewire | Product & software | `workday:guidewire.wd5/external` |
| Gusto | Product & software | `greenhouse:gusto` |
| HackerRank | Product & software | `greenhouse:hackerrank` |
| Hex | Product & software | `ashby:hex` |
| Honeycomb | Product & software | `greenhouse:honeycomb` |
| HPE | Product & software | `workday:hpe.wd5/Jobsathpe` |
| Instacart | Product & software | `greenhouse:instacart` |
| JetBrains | Product & software | `greenhouse:jetbrains` |
| JFrog | Product & software | `greenhouse:jfrog` |
| Klaviyo | Product & software | `greenhouse:klaviyo` |
| Kong | Product & software | `ashby:kong` |
| Lattice | Product & software | `greenhouse:lattice` |
| LaunchDarkly | Product & software | `greenhouse:launchdarkly` |
| Linear | Product & software | `ashby:linear` |
| Lucid Software | Product & software | `greenhouse:lucidsoftware` |
| Lyft | Product & software | `greenhouse:lyft` |
| Mercury | Product & software | `greenhouse:mercury` |
| Miro | Product & software | `greenhouse:realtimeboardglobal` |
| Mixpanel | Product & software | `greenhouse:mixpanel` |
| MongoDB | Product & software | `greenhouse:mongodb` |
| Nasuni | Product & software | `greenhouse:nasuni` |
| Neo4j | Product & software | `greenhouse:neo4j` |
| Netlify | Product & software | `greenhouse:netlify` |
| Netskope | Product & software | `greenhouse:netskope` |
| New Relic | Product & software | `greenhouse:newrelic` |
| Nextdoor | Product & software | `greenhouse:nextdoor` |
| NICE | Product & software | `greenhouse:nice` |
| NielsenIQ | Product & software | `smartrecruiters:NielsenIQ` |
| Notion | Product & software | `ashby:notion` |
| Okta | Product & software | `greenhouse:okta` |
| Outreach | Product & software | `lever:outreach` |
| PagerDuty | Product & software | `greenhouse:pagerduty` |
| Palantir | Product & software | `lever:palantir` |
| Pendo | Product & software | `greenhouse:pendo` |
| Pinterest | Product & software | `greenhouse:pinterest` |
| Pure Storage | Product & software | `greenhouse:purestorage` |
| Qualtrics | Product & software | `greenhouse:qualtrics` |
| Quora | Product & software | `ashby:quora` |
| Red Hat | Product & software | `workday:redhat.wd5/jobs` |
| Reddit | Product & software | `greenhouse:reddit` |
| Redis | Product & software | `ashby:redis` |
| Riot Games | Product & software | `greenhouse:riotgames` |
| Roblox | Product & software | `greenhouse:roblox` |
| Rubrik | Product & software | `greenhouse:rubrik` |
| Samsara | Product & software | `greenhouse:samsara` |
| Saviynt | Product & software | `lever:saviynt` |
| Scopely | Product & software | `greenhouse:scopely` |
| Sentry | Product & software | `ashby:sentry` |
| ServiceNow | Product & software | `smartrecruiters:ServiceNow` |
| Sia | Product & software | `smartrecruiters:Sia` |
| Sigma Computing | Product & software | `greenhouse:sigmacomputing` |
| Snowflake | Product & software | `ashby:snowflake` |
| Snyk | Product & software | `ashby:snyk` |
| Sophos | Product & software | `ashby:sophos` |
| Spotify | Product & software | `lever:spotify` |
| Squarespace | Product & software | `greenhouse:squarespace` |
| Starburst | Product & software | `greenhouse:starburst` |
| Strava | Product & software | `ashby:strava` |
| Sumo Logic | Product & software | `greenhouse:sumologic` |
| Supabase | Product & software | `ashby:supabase` |
| Sutherland | Product & software | `smartrecruiters:Sutherland` |
| Tanium | Product & software | `greenhouse:tanium` |
| Target | Product & software | `workday:target.wd5/targetcareers` |
| Tekion | Product & software | `ashby:tekion` |
| Temporal | Product & software | `ashby:temporal` |
| Thomson Reuters | Product & software | `workday:thomsonreuters.wd5/External_Career_Site` |
| Tines | Product & software | `greenhouse:tines` |
| Toast | Product & software | `greenhouse:toast` |
| Toptal | Product & software | `lever:toptal` |
| Tripadvisor | Product & software | `greenhouse:tripadvisor` |
| Turing | Product & software | `greenhouse:turing` |
| Twilio | Product & software | `greenhouse:twilio` |
| Twitch | Product & software | `greenhouse:twitch` |
| Ubisoft | Product & software | `smartrecruiters:Ubisoft2` |
| Vercel | Product & software | `greenhouse:vercel` |
| Verkada | Product & software | `greenhouse:verkada` |
| Webflow | Product & software | `ashby:webflow` |
| Wiz | Product & software | `greenhouse:wizinc` |
| Workday | Product & software | `workday:workday.wd5/Workday` |
| Zapier | Product & software | `ashby:zapier` |
| Zendesk | Product & software | `workday:zendesk.wd1/zendesk` |
| Zscaler | Product & software | `greenhouse:zscaler` |
| Anthropic | AI labs & AI startups | `greenhouse:anthropic` |
| Anyscale | AI labs & AI startups | `ashby:anyscale` |
| Baseten | AI labs & AI startups | `ashby:baseten` |
| Cartesia | AI labs & AI startups | `ashby:cartesia` |
| Cerebras | AI labs & AI startups | `ashby:cerebras` |
| Character.AI | AI labs & AI startups | `ashby:character` |
| Cohere | AI labs & AI startups | `ashby:cohere` |
| CoreWeave | AI labs & AI startups | `greenhouse:coreweave` |
| Decagon | AI labs & AI startups | `ashby:decagon` |
| DevRev | AI labs & AI startups | `greenhouse:devrev` |
| ElevenLabs | AI labs & AI startups | `ashby:elevenlabs` |
| Etched | AI labs & AI startups | `ashby:etched` |
| Glean | AI labs & AI startups | `greenhouse:gleanwork` |
| Harvey | AI labs & AI startups | `ashby:harvey` |
| Imbue | AI labs & AI startups | `greenhouse:imbue` |
| Krea | AI labs & AI startups | `ashby:krea` |
| Lambda | AI labs & AI startups | `ashby:lambda` |
| LangChain | AI labs & AI startups | `ashby:langchain` |
| Lightmatter | AI labs & AI startups | `greenhouse:lightmatter` |
| Magic | AI labs & AI startups | `ashby:magic` |
| Modal | AI labs & AI startups | `ashby:modal` |
| Nebius | AI labs & AI startups | `greenhouse:nebius` |
| Nuro | AI labs & AI startups | `greenhouse:nuro` |
| OpenAI | AI labs & AI startups | `ashby:openai` |
| Perplexity | AI labs & AI startups | `ashby:perplexity` |
| Pika | AI labs & AI startups | `ashby:pika` |
| Pinecone | AI labs & AI startups | `ashby:pinecone` |
| Poolside | AI labs & AI startups | `ashby:poolside` |
| Reka | AI labs & AI startups | `ashby:reka` |
| Replit | AI labs & AI startups | `ashby:replit` |
| Runway | AI labs & AI startups | `ashby:runway` |
| Sarvam AI | AI labs & AI startups | `ashby:sarvam` |
| Scale AI | AI labs & AI startups | `greenhouse:scaleai` |
| Sierra | AI labs & AI startups | `ashby:sierra` |
| Skild AI | AI labs & AI startups | `greenhouse:skildai-careers` |
| Skydio | AI labs & AI startups | `ashby:skydio` |
| Stability AI | AI labs & AI startups | `greenhouse:stabilityai` |
| Suno | AI labs & AI startups | `ashby:suno` |
| Synthesia | AI labs & AI startups | `ashby:synthesia` |
| Together AI | AI labs & AI startups | `greenhouse:togetherai` |
| TrueFoundry | AI labs & AI startups | `greenhouse:truefoundry` |
| Waymo | AI labs & AI startups | `greenhouse:waymo` |
| Writer | AI labs & AI startups | `ashby:writer` |
| Acceldata | Indian product & startups | `lever:acceldata` |
| Atlan | Indian product & startups | `ashby:atlan` |
| Atlys | Indian product & startups | `ashby:atlys` |
| BlueStone | Indian product & startups | `smartrecruiters:BlueStone` |
| Bureau | Indian product & startups | `ashby:bureau` |
| Cars24 | Indian product & startups | `smartrecruiters:Cars24` |
| CloudSEK | Indian product & startups | `greenhouse:cloudsek` |
| CRED | Indian product & startups | `lever:cred` |
| CynLr | Indian product & startups | `ashby:cynlr` |
| Dozee | Indian product & startups | `lever:dozee` |
| Druva | Indian product & startups | `greenhouse:druva` |
| FamPay | Indian product & startups | `lever:fampay` |
| Fi Money | Indian product & startups | `lever:fi` |
| Freshworks | Indian product & startups | `smartrecruiters:Freshworks` |
| Glance | Indian product & startups | `greenhouse:glance` |
| Groww | Indian product & startups | `greenhouse:groww` |
| Gruve | Indian product & startups | `greenhouse:gruve` |
| Hevo Data | Indian product & startups | `lever:hevodata` |
| HighRadius | Indian product & startups | `greenhouse:highradius` |
| InMobi | Indian product & startups | `greenhouse:inmobi` |
| Ixigo | Indian product & startups | `smartrecruiters:Ixigo` |
| Lokal | Indian product & startups | `smartrecruiters:lokal` |
| Meesho | Indian product & startups | `lever:meesho` |
| Mindtickle | Indian product & startups | `lever:mindtickle` |
| Navi | Indian product & startups | `ashby:navi` |
| Netradyne | Indian product & startups | `greenhouse:netradyne` |
| Observe.AI | Indian product & startups | `greenhouse:observeai` |
| Paytm | Indian product & startups | `lever:paytm` |
| Plane | Indian product & startups | `ashby:plane` |
| Pocket FM | Indian product & startups | `lever:pocketfm` |
| Razorpay | Indian product & startups | `greenhouse:razorpaysoftwareprivatelimited` |
| Sigmoid | Indian product & startups | `greenhouse:sigmoid` |
| SigNoz | Indian product & startups | `ashby:signoz` |
| Slice | Indian product & startups | `greenhouse:slice` |
| SpotDraft | Indian product & startups | `ashby:spotdraft` |
| Swiggy | Indian product & startups | `smartrecruiters:Swiggy` |
| Truecaller | Indian product & startups | `greenhouse:truecaller` |
| Unacademy | Indian product & startups | `smartrecruiters:Unacademy` |
| upstox | Indian product & startups | `smartrecruiters:upstox` |
| Whatfix | Indian product & startups | `smartrecruiters:Whatfix` |
| Zeta | Indian product & startups | `lever:zeta` |
| Zomato | Indian product & startups | `lever:eternal` |
| 3M | Core engineering & manufacturing | `workday:3m.wd1/Search` |
| ABB | Core engineering & manufacturing | `workday:abb.wd3/External_Career_Page` |
| AECOM | Core engineering & manufacturing | `smartrecruiters:AECOM2` |
| Agilent | Core engineering & manufacturing | `workday:agilent.wd5/Agilent_Careers` |
| Airbus | Core engineering & manufacturing | `workday:ag.wd3/Airbus` |
| Aptiv | Core engineering & manufacturing | `workday:aptiv.wd5/APTIV_CAREERS` |
| Boeing | Core engineering & manufacturing | `workday:boeing.wd1/EXTERNAL_CAREERS` |
| Bosch | Core engineering & manufacturing | `smartrecruiters:BoschGroup` |
| Carrier | Core engineering & manufacturing | `workday:carrier.wd5/jobs` |
| Caterpillar | Core engineering & manufacturing | `workday:cat.wd5/CaterpillarCareers` |
| Chevron | Core engineering & manufacturing | `workday:chevron.wd5/jobs` |
| Continental | Core engineering & manufacturing | `smartrecruiters:Continental` |
| Eurofins | Core engineering & manufacturing | `smartrecruiters:Eurofins` |
| Flex | Core engineering & manufacturing | `workday:flextronics.wd1/Careers` |
| GE Aerospace | Core engineering & manufacturing | `workday:geaerospace.wd5/GE_ExternalSite` |
| GE Vernova | Core engineering & manufacturing | `workday:gevernova.wd5/Vernova_ExternalSite` |
| Hitachi | Core engineering & manufacturing | `workday:hitachi.wd1/hitachi` |
| Johnson Controls | Core engineering & manufacturing | `workday:jci.wd5/JCI` |
| Medtronic | Core engineering & manufacturing | `workday:medtronic.wd1/MedtronicCareers` |
| Merck (MSD) | Core engineering & manufacturing | `workday:msd.wd5/SearchJobs` |
| Motorola Solutions | Core engineering & manufacturing | `workday:motorolasolutions.wd5/Careers` |
| Philips | Core engineering & manufacturing | `workday:philips.wd3/jobs-and-careers` |
| Procter & Gamble | Core engineering & manufacturing | `workday:pg.wd5/1000` |
| Rockwell Automation | Core engineering & manufacturing | `workday:rockwellautomation.wd1/External_Rockwell_Automation` |
| RTX (Collins Aerospace) | Core engineering & manufacturing | `workday:globalhr.wd5/REC_RTX_Ext_Gateway` |
| Saint-Gobain | Core engineering & manufacturing | `smartrecruiters:SaintGobain` |
| Shell | Core engineering & manufacturing | `workday:shell.wd3/ShellCareers` |
| Stryker | Core engineering & manufacturing | `workday:stryker.wd1/StrykerCareers` |
| Thales | Core engineering & manufacturing | `workday:thales.wd3/Careers` |
| Valeo | Core engineering & manufacturing | `workday:valeo.wd3/valeo_jobs` |
| Wabtec | Core engineering & manufacturing | `smartrecruiters:Wabtec` |
| Analog Devices | Chips & hardware | `workday:analogdevices.wd1/External` |
| Applied Materials | Chips & hardware | `workday:amat.wd1/External` |
| Broadcom | Chips & hardware | `workday:broadcom.wd1/External_Career` |
| Cadence | Chips & hardware | `workday:cadence.wd1/External_Careers` |
| GlobalFoundries | Chips & hardware | `workday:globalfoundries.wd1/External` |
| Graphcore | Chips & hardware | `greenhouse:graphcore` |
| HP | Chips & hardware | `greenhouse:hp` |
| Intel | Chips & hardware | `workday:intel.wd1/External` |
| KLA | Chips & hardware | `workday:kla.wd1/Search` |
| Lucid | Chips & hardware | `greenhouse:lucidmotors` |
| Marvell | Chips & hardware | `workday:marvell.wd1/MarvellCareers` |
| Micron | Chips & hardware | `workday:micron.wd1/External` |
| SambaNova Systems | Chips & hardware | `greenhouse:sambanovasystems` |
| Silicon Labs | Chips & hardware | `workday:silabs.wd1/SiliconlabsCareers` |
| SpaceX | Chips & hardware | `greenhouse:spacex` |
| Western Digital | Chips & hardware | `smartrecruiters:WesternDigital` |
| Zebra Technologies | Chips & hardware | `workday:zebra.wd501/Zebra_Careers` |

---

*[← Back to README](../README.md) · [Tech companies](tech-companies.md) · [Contributing](../CONTRIBUTING.md)*
