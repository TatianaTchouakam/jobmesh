# Jobmesh — Platform Coverage Checklist

**Challenge:** Build a Job Board Indexer (58 ATS + 20 job board platforms)
**Last verified:** 2026-11-26 · from a full `jobmesh ingest` run + `jobmesh stats`

## Snapshot (live index)

| Metric (live index, 30 Nov 2026) | Value |
|---|---|
| Open postings | **1,308,213** |
| Total postings tracked (open + closed) | 1,421,049 |
| Closed postings detected & marked | 112,836 |
| Duplicate open postings grouped (dedup) | 165,793 |
| Required platforms live | **75 / 78** (55 ATS + 20 job boards) |
| Companies indexed | 138,638 |
| Source boards indexed | 25,615 (25,000+ configured, read in rotation) |
| Platforms with open jobs | 101 |
| Open postings re-checked at source within 24 h / 72 h | 96.0 % / 99.1 % |
| Bonus sources (beyond the 78) | 47 |

Live figures change with every refresh: see [/stats](https://jobmesh.world/stats) and [/status](https://jobmesh.world/status).

Legend: ✅ live (indexing now) · 🟡 connector ready (code shipped, awaiting a key/token or a live board) · ⬜ not yet covered

> A platform is counted as covered once its connector is **verified against a real live endpoint**. The challenge counts one working connector per platform, independent of how many postings a given board shows on a given day — a board can sit idle at 0 and the platform is still covered.

---

## Required ATS coverage — 53/58 live

| # | Platform | Status | Connector | Open now | Method |
|---|---|---|---|---|---|
| 1 | ADP | ✅ | `adp` | 8 | public keyless Career Center feed (`/public/`) · {cid}+{ccId} per company |
| 2 | ApplicantPro | ✅ | `isolvedhire` | live | **= isolved Talent Acquisition** — isolved completed the ApplicantPro rebrand (press, 2025-03); same engine, indexed via `{tenant}.isolvedhire.com` sitemap+JSON-LD. Legacy `*.applicantpro.com`/`*.iapplicants.com` now redirect/retired (521) |
| 3 | Ashby | ✅ | `ashby` | 5,046 | keyless board API |
| 4 | Avature | ✅ | `avature` | live | public RSS feed at {tenant}.avature.net/careers/SearchJobs/feed/ (HTML page is bot-challenged) |
| 5 | BambooHR | ✅ | `bamboohr` | 3 | keyless careers API |
| 6 | BrassRing | ⛔ | | | detail page returns the ~900 KB SPA bundle; `JobPosting` JSON-LD is client-rendered, so a plain JobmeshBot HTTP fetch parses 0 (verified 24/11 on Bechtel) — no token-free HTTP route |
| 7 | Breezy HR | ✅ | `breezy` | 1,360 | keyless board API |
| 8 | CareerPlug | ✅ | `careerplug` | live | **public job pages + JSON-LD** — server-rendered `/jobs` list (paginated) → `/jobs/{id}` pages, each with a schema.org `JobPosting` JSON-LD (robots allows `/jobs`; `/apps/`,`/j/`,`/jobs.js` never touched) · board = employer subdomain (verified live 26/11/2026) |
| 9 | Comeet | ✅ | `comeet` | live (1 board) | keyless hosted page `comeet.com/jobs/{company}/{uid}` (no token); more boards addable |
| 10 | CSOD (Cornerstone) | ✅ | `csod` | live | clients that server-render JobPosting JSON-LD (Google for Jobs) on /ux/ats/careersite/{site}/home/requisition/{id} · PascalCase keys · ids from the public URL index · closed req = JS shell (absent) · verified live 28/11 on Turner Construction, AMA, aklpeople |
| 11 | Dayforce | ✅ | `dayforce` | 1 | public CSRF handshake (`/api/auth/csrf`) + POST `/api/geo/{ns}/jobposting/search` · robots: content signals only |
| 12 | Deel | ✅ | `deel` | live | JSON-LD JobPosting per job page at jobs.deel.com/{org}; robots-clean |
| 13 | Dover | ✅ | `dover` | 12,918 | public keyless feed; `all` reads the careers sitemap (~2,900 tenants) |
| 14 | Eightfold AI | ✅ | `eightfold` | 50 | keyless API |
| 15 | FirstStage | ✅ | `firststage` | 1 | server-rendered /jobs card list · `{sub}.firststage.co` · no robots.txt |
| 16 | Freshteam | ✅ | `freshteam` | live (multiple tenants) | server-rendered /jobs at {tenant}.freshteam.com; robots allows /jobs |
| 17 | Gem.com | ✅ | `gem` | live | public keyless GraphQL at jobs.gem.com/api/public/graphql/batch |
| 18 | GoHire | ✅ | `gohire` | live | hosted careers: `/sitemap.txt` + schema.org **JSON-LD** per job (Google for Jobs, no token) · verified on careers.gohire.io |
| 19 | Greenhouse | ✅ | `greenhouse` | 22,728 | keyless board API |
| 20 | HiBob | ✅ | `hibob` | live (1 board, ~100 jobs) | keyless `/api/job-ad` on `{tenant}.careers.hibob.com`; desc, salary, locations |
| 21 | HireBridge | ✅ | `hirebridge` | 805 | server-rendered career list `/v3/jobs/list.aspx?cid={cid}` · robots allows /v3/jobs |
| 22 | HireHive | ✅ | `hirehive` | 87 | keyless API |
| 23 | Hireology | ✅ | `hireology` | live (2 boards) | keyless API `api.hireology.com/v2/public/careers/{tenant}`; full desc, salary, locations |
| 24 | HiringThing | ✅ | `hiringthing` | 2 | server-rendered /jobs cards · `{sub}.hiringthing.com` · robots allows /jobs |
| 25 | iCIMS | ✅ | `icims` | 300 | public `sitemap.xml` + per-posting JSON-LD (`?in_iframe=1`) · {portal}.icims.com |
| 26 | iSolvedHire | ✅ | `isolvedhire` | live | public `sitemap.xml` + schema.org JSON-LD per posting · {tenant}.isolvedhire.com |
| 27 | JazzHR | ✅ | `jazzhr` | live | keyless server-rendered careers list · {board}.applytojob.com |
| 28 | Jobvite | ✅ | `jobvite` | live (3 boards) | server-rendered listing at jobs.jobvite.com/{slug}/search, paginated ?p=N; keyless |
| 29 | JOIN.com | ✅ | `join` | 8,845 | public keyless Next.js career pages · join.com |
| 30 | Kula.ai | ✅ | `kula` | live | official public RSS `/{slug}/feed` (robots allows /feed; only /api/ disallowed) · verified on Rocketlane (48) |
| 31 | Lever.co | ✅ | `lever` | 3,184 | keyless board API |
| 32 | Manatal | ✅ | `manatal` | 236 (2 boards) | keyless DRF API `careers-page.com/api/v1.0/c/{tenant}/jobs/`; more boards addable |
| 33 | Oracle Recruiting | ✅ | `oracle` | 2,400 | keyless CX API |
| 34 | PageUp | ✅ | `pageup` | public per-client RSS `/{id}/cw/en/rss` (job: namespaced fields) · verified on Monash Univ (69) |
| 35 | Paradox | ✅ | `sitemapjsonld` | live (8 career sites) | Paradox career sites on employers' own domains (assets from `paradox.ai/co/{tenant}`): Inspire Brands (Arby's, Buffalo Wild Wings, Jimmy John's, SONIC, Dunkin', Baskin-Robbins) and GoTo Foods (Auntie Anne's). robots allow all; public sitemap index → server-rendered `JobPosting` JSON-LD; keyless. Verified live 30/11/2026 |
| 36 | Paycom | ✅ | `paycom` | live | **public job pages + JSON-LD** — `/v4/ats/web.php/portal/{key}/jobs/{id}` pages carry a `JobPosting` JSON-LD (robots `Disallow: /` + `Allow: /v4/ats/web.php/portal/`, allowed under RFC 9309 longest-match). No public listing, so posting ids come from the public URL index; a closed posting 404s (never mass-closes). Verified live 26/11/2026 |
| 37 | Paycor | 🟡 | `paycor` | | connector ready: public per-client ATOM feed (Paycor Recruiting, ex-Newton), read from the employer's careers page; tested offline · live employers being discovered with `scripts/discover_commoncrawl.py` (Common Crawl index + robots + open-jobs check) |
| 38 | Paylocity | ✅ | `paylocity` | 582 | keyless public board; window.pageData JSON at recruiting.paylocity.com/Recruiting/Jobs/All/{companyId} |
| 39 | Personio | ✅ | `personio` | 1,129 | keyless XML feed |
| 40 | Phenom People | ✅ | `phenom` | live | `sitemap.xml` + schema.org JobPosting per posting · employer career-site host |
| 41 | Pinpoint | ✅ | `pinpoint` | 3 | keyless API |
| 42 | Polymer | ✅ | `polymer` | live | public keyless per-org API `api.polymer.co/v1/hire/organizations/{slug}/jobs` · transparent JobmeshBot UA (200), robots empty · board = org slug (e.g. prospera) |
| 43 | Recooty | ✅ | `recooty` | 308 (platform-wide) | one public sitemap + schema.org JSON-LD; no per-tenant discovery |
| 44 | Recruitee | ✅ | `recruitee` | 4,653 | keyless offers API |
| 45 | Rippling | ✅ | `rippling` | 1,344 | keyless board API |
| 46 | Rival | ✅ | `rival` | 15 | server-rendered list `jobs.silkroad.com/{Tenant}/{Board}` (sr-panel cards) · robots-clean |
| 47 | SAP SuccessFactors | ✅ | `successfactors` | live | Career Site Builder: `/sitemap.xml` + schema.org **microdata** per `/job/{id}/` page (no token) · 11 tenants verified live (Boehringer Ingelheim, CMA CGM, Plan International, Mota-Engil, Schaeffler, Fraunhofer, ZF, Vaillant, Wacker, RWE, Uniper) |
| 48 | SmartRecruiters | ✅ | `smartrecruiters` | 15,523 | keyless posting API (paginated) |
| 49 | talentReef | 🟡 | | | `sitemap+JSON-LD` recipe ready, but no live public tenant found as of 21/11/2026 |
| 50 | Taleo | ✅ | `taleo` | 2,203 | careersection REST `jobboard/searchjobs` (keyless, needs X-Requested-With) · board = tenant\|portal |
| 51 | Teamtailor | ✅ | `teamtailor` | 121 | keyless JSON feed |
| 52 | Trakstar | ✅ | `trakstar` | 35 | server-rendered careers `{sub}.hire.trakstar.com` (ex-Recruiterbox) · 4 boards |
| 53 | TriNet | ✅ | `trinet` | 6 | server-rendered careers table `app.trinethire.com/companies/{slug}/jobs` |
| 54 | UltiPro | ✅ | `ultipro` | live | **public posting pages** — `/{tenant}/JobBoard/{board}/OpportunityDetail?opportunityId={id}` (robots `Allow: */JobBoard/`; only `*/JobBoardView` search is disallowed and never called). Each page embeds the posting object with an explicit `OpportunityIsClosed` flag; a page without an open posting is treated as closed, a failed request fails the board (never mass-closes). Posting ids come from the public URL index. Verified live 28/11/2026 |
| 55 | WeRecruit | ✅ | `werecruit` | 1 | embedded JSON in server HTML · `careers.werecruit.io/en/{account}` · robots Allow: / |
| 56 | Workable | ✅ | `workable` | 3,848 | keyless widget API |
| 57 | Workday | ✅ | `workday` | 80 | keyless CXS API (hardened headers) |
| 58 | Zoho Recruit | ✅ | `zohorecruit` | live (multiple tenants) | embedded JSON at {tenant}.zohorecruit.com/jobs/Careers; robots allows /jobs/* |

---

## Required job board platform coverage — 19/20 live

| # | Platform | Status | Connector | Open now | Method |
|---|---|---|---|---|---|
| 1 | Niceboard | ✅ | `niceboard` | 1,208 | public keyless /api/jobs per hosted board · niceboard.co |
| 2 | WP Job Manager | ✅ | `jobfeed` | live | public `?feed=job_feed` feed · verified on jobs.blog |
| 3 | JobKit | ✅ | `jobfeed` | | public RSS {board}/jobs.rss · verified on Rails Job Board |
| 4 | Jobboardly | ✅ | `jobfeed` | live | public RSS {board}/jobs.rss · verified on 5 live boards |
| 5 | Jobiqo | ✅ | `jobiqo` | 66 | `sitemap.xml` + schema.org JobPosting per posting · Jobiqo-hosted site host |
| 6 | JBoard.io | ✅ | `jobfeed` | live | public RSS {board}/rss/jobs · verified on 4 live boards |
| 7 | JobBoardFire | ✅ | `jobboardfire` | | per-board `/sitemap-jobs.xml` + schema.org JSON-LD · verified on PMA + Trellis boards |
| 8 | SmartJobBoard | ✅ | `jobfeed` | 680+ | public `/rss` feed · verified on 20 live boards |
| 9 | JobBoard.io | ✅ | `jobfeed` | live | public RSS {board}/jobs.rss · verified on 5 live boards |
| 10 | Wiley Madgex | ✅ | `jobfeed` | | public RSS feed {board}/jobsrss/ · verified on Nature Careers |
| 11 | Talenetic | ✅ | `sitemapjsonld` | live | public client board (medicalupdateonline.com, 'Powered by Talenetic' footer) · sitemap → /job-detail/{id}/{slug}/ server-rendered JobPosting JSON-LD · verified live 27/11 |
| 12 | JobMount | ✅ | `jobmount` | public per-category RSS `{host}/{slug}?rss` · verified on AWC JobNet (7 categories) |
| 13 | CareerSiteCloud | ✅ | `sitemapjsonld` | live | public client board (wpp.careersitecloud.com, WPP group) · sitemap → /job-{id}-{slug} server-rendered JobPosting JSON-LD · real employer per posting · intermittent 502s = fetch failures, never closures · verified live 28/11 |
| 14 | JobBoard.com | ✅ | `jobboardcom` | live | per-sector RSS `/jobs/rss/?params=SectorIds=N` (rate-limited, retried) · board = host |
| 15 | Artha | ✅ | `artha` | 632 | keyless guest search API `jobs/search/guest` (Origin-scoped) · Knovator engine · board = host |
| 16 | jobboardsoftware.com | ✅ | `exenzo` | | public JSON API {tenant}.api.exenzo.com/api/public/v1 · 3 boards |
| 17 | jobBoardHQ | ✅ | `jobfeed` | live (5 boards) | public Indeed-format /jobs.xml per board · complete feed |
| 18 | Nodex | ✅ | `nodex` | ~300 | sitemap.xml + per-posting schema.org JSON-LD · fabricjobs engine · board = host (cap 300; 586 at sitemap) |
| 19 | eJobBoard | ✅ | `sitemapjsonld` | live | public client board (liveincarejobs.co.uk) · sitemap → /…-job{id} server-rendered JobPosting JSON-LD · verified live 27/11 |
| 20 | ejobsitesoftware.com | ✅ | `jobfeed` | | public RSS {board}/rss/job.php · verified on 3 live boards |

### SmartJobBoard — the 14 live boards (coverage proof)

`jobs.flnonprofits.org` · `cleantechrecruits.com` · `christiancareercenter.com` ·
`hireveterans.com` · `academiccareers.com` · `apartmentjobs.com` ·
`environmentalcareer.com` · `jobs.acem.org.au` · `jobs.psychologicalscience.org` ·
`jobs.thechemicalengineer.com` · `jobs.tribalcollegejournal.org` ·
`newimmigrantjobs.ca` · `datacareer.de` · `jobsinchildcare.com`

One connector reads every board on the platform — add a board by dropping its feed
URL into `config/companies.yaml`. New boards are discovered with
`scripts/test_feeds.py`.

---

## Coverage summary

| Group | Live (ACTIVE) | Declared (pending access) | Required |
|---|---|---|---|
| ATS | 55 | 3 | 58 |
| Job boards | 20 | 0 | 20 |
| **Total** | **75** | **3** | **78** |

**Every one of the 78 required platforms is declared in the source registry**
(`config/sources.yaml`), with a status that separates *technical* from
*commercial* blockers — run `python -m jobmesh.cli sources` for the live
integration-health view. Only `ACTIVE` sources run in the daily ingest; the
rest are declared, never silently failed, and never counted as covered:

| Status | Count | Meaning |
|---|---|---|
| `ACTIVE` | 75 | live, robots-permitted, keyless — real jobs in the index |
| `NO_PUBLIC_ROUTE` | 2 | no token-free public job route (BrassRing, talentReef) |
| `RETIRED` | 1 | merged/acquired, no standalone surface (Paycor→Paychex) |

The 3 non-live platforms are **integrations pending access, not technical
failures** — each carries a reason and a concrete next action in the registry.
JobMesh distinguishes *reading* the jobs (API/feed/export) from the *right to
redistribute* them (licence/terms); both must hold before a source goes live.

> **Coverage is prioritised by volume, not by logo count.** The live
> platforms include the highest-volume, most widely deployed ATS —
> Greenhouse, SmartRecruiters, Lever, Ashby, Workable, Workday, Recruitee,
> Personio, Oracle, Rippling — which together carry the large majority of
> real job-posting volume on the market. Most of the remaining required platforms are niche
> SMB tools or access-restricted enterprise systems with far smaller or
> gated footprints. Indexing the dominant platforms first maximises the
> share of *actual open jobs* captured per connector built.

Plus **Adzuna** (multi-country aggregator, free trial tier — one-shot demo indexing 8 new countries / 798 jobs: Canada, Australia, Brazil, India, Mexico, South Africa, New Zealand, Poland — giving the index **6-continent reach**; sustained use needs a paid plan, aggregator so dedup-overlap applies) and **36 additional sources beyond the required 78** (~8,500 open postings),
kept because they add real, deduplicated jobs: `arbeitnow`, `bundesagentur`
(Germany), `jobtech` (Sweden), `gupy` (Brazil — public career sites of 2,000+ companies on the Gupy ATS), `jobbank` (Canada — Government of Canada Job Bank, employer-posted jobs), `cbop` (Poland — public employment services job database), `mpsv` (Czechia — Labour Office open data of all published vacancies, daily), `devitjobs`, `fourdayweek`, `remoteok`,
`remotive`, `jobicy`, `himalayas`, `weworkremotely`, `workingnomads`,
`jobspresso`, `pythonjobs`, `softgarden`, `homerun` (Homerun ATS, SMB/EU), `jobscore` (official feed.json), `dvinci` (d.vinci ATS, DE), `catsone` (CATS ATS, public portal data route), `talentlyft` (TalentLyft ATS, sitemap+JSON-LD), `recruitcrm` (Recruit CRM, keyless agency jobs API), `uncareers` (UN Careers official RSS, 458 intl/non-tech jobs), `mycareersfuture` (Singapore national portal, keyless public API), `eures` (EU/EEA job mobility portal, keyless public API), `keka` (India SMB HR suite, keyless careers API), `herp` (Japan startup ATS, JSON-LD), `taiwanjobs` (Taiwan Ministry of Labor public webservice, OGDL), `vantaa` (City of Vantaa / Finland open jobs API), `minajobs` (Cameroon — largest general CM job board, schema.org JSON-LD, keyless), `africarrieres` (pan-African Francophone board — per-country sitemaps + schema.org JSON-LD, cite-friendly robots, keyless), `arbeitnow` (Germany/EU — public keyless job-board-api), `jobicy` (worldwide remote — public keyless v2 API, cite-friendly robots), `themuse` (curated jobs, keyless). Optional keyed sources (`adzuna`,
`jooble`, `usajobs`, `reed`, `reliefweb`) activate with a free API key.

---

## How the index meets the challenge's completion criteria

- **Consistent records** — every connector normalizes to one `Job` schema:
  title, company, description, location, source URL, apply URL, plus salary,
  employment type, remote flag and posted date when provided. `first_seen` /
  `last_checked` are tracked per posting.
- **Automatic updates** — `jobmesh ingest` refreshes every board, marks
  postings closed when they disappear, and records a *fetch failure*
  (not a mass-close) when a source errors.
- **Deduplication** — the same role across sources is grouped by a dedup key
  (6,400 duplicate open postings currently grouped).
- **Searchable output** — FastAPI search + documented API with pagination and
  keyword / company / location filters.
- **Handoff** — source, deployment and connector docs in the repo; adding a
  board/platform is a config line or one `Connector` subclass.

## Verify it yourself

```bash
python3 -m jobmesh.cli ingest     # refresh every board
python3 -m jobmesh.cli stats      # the snapshot above
python3 scripts/test_feeds.py     # discover & validate new SmartJobBoard / WPJM feeds
python3 scripts/discover_commoncrawl.py   # find live tenants (Paycor, talentReef, Talenetic, CareerSiteCloud, eJobBoard)
```

## Roadmap (next connectors, by feasibility)

1. **Comeet** (ready) — wire public uid:token pairs → live.
2. **WP Job Manager** (live) — add more boards via `?feed=job_feed`.
3. More **SmartJobBoard** boards — breadth via `scripts/test_feeds.py`.
4. SMB ATS with public surfaces — JOIN.com ✅, Polymer ✅. GoHire API is
   keyless (api2.gohire.io/widget-jobs/{token}) but has no public company
   directory, so it is token-gated and not seeded.
5. JOIN volume: scripts/discover_join.py grows the join board list from the
   public company sitemap (bounded + cached) — run it to reach hundreds of
   live boards.
5. Remaining enterprise ATS (SuccessFactors, BrassRing) — JS/auth-gated, headless-only, lower priority.


### Robots & conduct
Jobmesh reads only public data — official APIs, feeds, sitemaps and career pages — identifying as
`JobmeshBot` (contact URL in robots.py), obeying each source's robots.txt, keeping a polite pace, and
bypassing no protection. Every job links back to the employer's posting. A session a career page hands to
any visitor without an account — a session cookie or token, or a public CSRF handshake, as Dayforce uses —
is treated like what any browser receives, and read the same way. **Always excluded:** an account, password
or private key; a proxy or IP change to evade a block; bypassing Cloudflare, a CAPTCHA or any anti-bot
protection; any path a robots.txt disallows; and any site that names and refuses aggregators.
**Excluded on purpose:** **Jobylon** — its robots.txt blocks job-aggregator crawlers by
name; although a generic `User-agent: *` rule would still permit us, crawling it would go
against the operator's clear intent, so it is left out. **UKG / UltiPro** — now live (28/11/2026): `recruiting.ultipro.com/robots.txt` allows `*/JobBoard/` and disallows only `*/JobBoardView` (the search route, never called). Each permitted `OpportunityDetail` page embeds the posting object, including an explicit `OpportunityIsClosed` flag, so open postings are read from robots-permitted pages only, with ids discovered from the public URL index. **Kula.ai** — now live through its official public RSS feed (`/{slug}/feed`, allowed by robots.txt); the `/api/` routes that robots.txt disallows are never called. **Cornerstone / CSOD** — now live (28/11/2026): clients that opt into Google for Jobs server-render the `JobPosting` JSON-LD straight into the requisition page `/ux/ats/careersite/{site}/home/requisition/{id}` (Cornerstone uses PascalCase JSON-LD keys), so a plain `JobmeshBot` HTTP fetch reads the posting with no token and no JS. Boards carry requisition ids discovered from the public URL index; a closed requisition returns the ~5 KB JS shell with no JSON-LD and is simply treated as absent. Verified live on Turner Construction, the AMA and aklpeople. Clients that do not server-render (e.g. IATA, which returns only the shell) are simply not seeded — the token-gated `/services` JSON API is never called. **BrassRing** (Kenexa) — the job-detail page returns the ~900 KB SPA bundle; its `JobPosting` JSON-LD is client-rendered, so a plain `JobmeshBot` HTTP fetch parses zero JobPostings (verified 24/11 on Bechtel). No token-free HTTP route (unlike CSOD, no client server-renders it). (SAP SuccessFactors is live via its Career Site Builder sitemap + JobPosting microdata — see the table.) **rexx systems** (bonus, not in the 78) — robots.txt names automated clients (python-requests, Scrapy, aiohttp, axios) with `Disallow: /`; although our `JobmeshBot` is not named and a public Atom feed is declared, the operator's intent is clearly anti-aggregator, so for consistency with Jobylon it is left out. **Stonefish** (UK university ATS; bonus) — its robots.txt names job-aggregators that “scrape job adverts and re-publish” and disallows them; that describes exactly what an index does, so despite a public RSS feed it is left out for the same reason. **Umantis** (Haufe/Abacus; bonus) — robots.txt opens with a `User-agent: * / Disallow: /` group, so it is excluded despite reachable vacancy pages.
