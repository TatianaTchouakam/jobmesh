# Connector reference

One entry per connector module in `jobmesh/connectors/`. The text of each entry
is the module's own documentation (its docstring), so this file and the code
never drift apart; regenerate it with `python scripts/gen_connector_docs.py`.

## What every connector shares

- **Interface:** `Connector(board).fetch() -> list[Job]` (`jobmesh/connectors/base.py`).
  `board` is the per-employer or per-board token listed under the platform's
  key in `config/companies.yaml`.
- **Identity:** an honest user agent, `JobmeshBot/1.0 (+https://jobmesh.world)`.
  No browser impersonation, no headless browser, no proxy.
- **robots.txt** is honoured (`jobmesh/robots.py`). No login, captcha, firewall or
  token workaround is used anywhere.
- **Failures:** a connector raises on a failed or partial read. The pipeline then
  records a *fetch failure* for that board and closes nothing; postings are
  closed only after a complete, successful read (`storage.close_absent`).
- **Rate limits:** HTTP 429 raises `RateLimited`; the board is retried later in the
  same cycle with backoff (`jobmesh/ratelimit.py`, `jobmesh/pipeline.py`).
- **Normalisation:** every connector maps to the same `Job` model
  (`jobmesh/models.py`); text, remote status and dedup keys go through
  `jobmesh/normalize.py`.
- **Tests:** offline tests with recorded or synthetic payloads live in `tests/`
  (`tests/test_<connector>.py` for most connectors).
- **Live status:** `/sources` and `/status` show, per platform, the open jobs and
  the last successful read; `COVERAGE.md` has the full 78-platform checklist.

## Index

| Connector | Required platform(s) | Boards configured |
|---|---|---|
| [`adp`](#adp) | ADP | 2 |
| [`adzuna`](#adzuna) | — | 0 |
| [`africarrieres`](#africarrieres) | bonus source | 4 |
| [`amazonjobs`](#amazonjobs) | bonus source | 1 |
| [`arbeitnow`](#arbeitnow) | bonus source | 1 |
| [`artha`](#artha) | Artha | 1 |
| [`ashby`](#ashby) | Ashby | 2869 |
| [`avature`](#avature) | Avature | 4 |
| [`bamboohr`](#bamboohr) | BambooHR | 3948 |
| [`breezy`](#breezy) | Breezy HR | 81 |
| [`bundesagentur`](#bundesagentur) | bonus source | 1 |
| [`careerplug`](#careerplug) | CareerPlug | 29 |
| [`careersite`](#careersite) | — | 0 |
| [`catsone`](#catsone) | bonus source | 2 |
| [`cbop`](#cbop) | bonus source | 1 |
| [`comeet`](#comeet) | Comeet | 11 |
| [`csod`](#csod) | CSOD (Cornerstone) | 3 |
| [`dayforce`](#dayforce) | Dayforce | 14 |
| [`deel`](#deel) | Deel | 4 |
| [`devitjobs`](#devitjobs) | bonus source | 1 |
| [`dover`](#dover) | Dover | 1 |
| [`dvinci`](#dvinci) | bonus source | 2 |
| [`eightfold`](#eightfold) | Eightfold AI | 1 |
| [`eures`](#eures) | bonus source | 1 |
| [`exenzo`](#exenzo) | jobboardsoftware.com | 4 |
| [`firststage`](#firststage) | FirstStage | 2 |
| [`fourdayweek`](#fourdayweek) | bonus source | 1 |
| [`francetravail`](#francetravail) | — | 0 |
| [`freshteam`](#freshteam) | Freshteam | 43 |
| [`gem`](#gem) | Gem.com | 12 |
| [`gohire`](#gohire) | GoHire | 1 |
| [`greenhouse`](#greenhouse) | Greenhouse | 4407 |
| [`gupy`](#gupy) | bonus source | 2030 |
| [`herp`](#herp) | bonus source | 1 |
| [`hibob`](#hibob) | HiBob | 13 |
| [`himalayas`](#himalayas) | bonus source | 1 |
| [`hirebridge`](#hirebridge) | HireBridge | 5 |
| [`hirehive`](#hirehive) | HireHive | 4 |
| [`hireology`](#hireology) | Hireology | 2 |
| [`hiringthing`](#hiringthing) | HiringThing | 11 |
| [`homerun`](#homerun) | bonus source | 3 |
| [`icims`](#icims) | iCIMS | 742 |
| [`isolvedhire`](#isolvedhire) | ApplicantPro, iSolvedHire | 9 |
| [`jazzhr`](#jazzhr) | JazzHR | 53 |
| [`jobbank`](#jobbank) | bonus source | 3 |
| [`jobboardcom`](#jobboardcom) | JobBoard.com | 1 |
| [`jobboardfire`](#jobboardfire) | JobBoardFire | 2 |
| [`jobfeed`](#jobfeed) | WP Job Manager, JobKit, Jobboardly, JBoard.io, SmartJobBoard, JobBoard.io, Wiley Madgex, jobBoardHQ, ejobsitesoftware.com | 76 |
| [`jobicy`](#jobicy) | bonus source | 1 |
| [`jobiqo`](#jobiqo) | Jobiqo | 1 |
| [`jobmount`](#jobmount) | JobMount | 7 |
| [`jobscore`](#jobscore) | bonus source | 2 |
| [`jobspresso`](#jobspresso) | bonus source | 1 |
| [`jobtech`](#jobtech) | bonus source | 1 |
| [`jobvite`](#jobvite) | Jobvite | 5 |
| [`join`](#join) | JOIN.com | 3732 |
| [`joinrise`](#joinrise) | — | 0 |
| [`jooble`](#jooble) | bonus source | 12 |
| [`keka`](#keka) | bonus source | 1 |
| [`kula`](#kula) | Kula.ai | 12 |
| [`lever`](#lever) | Lever.co | 265 |
| [`manatal`](#manatal) | Manatal | 2 |
| [`minajobs`](#minajobs) | bonus source | 1 |
| [`mpsv`](#mpsv) | bonus source | 1 |
| [`mycareersfuture`](#mycareersfuture) | bonus source | 1 |
| [`nav`](#nav) | — | 0 |
| [`navno`](#navno) | — | 0 |
| [`niceboard`](#niceboard) | Niceboard | 16 |
| [`nodex`](#nodex) | Nodex | 1 |
| [`oracle`](#oracle) | Oracle Recruiting | 312 |
| [`pageup`](#pageup) | PageUp | 17 |
| [`paycom`](#paycom) | Paycom | 90 |
| [`paycor`](#paycor) | — | 0 |
| [`paylocity`](#paylocity) | Paylocity | 66 |
| [`personio`](#personio) | Personio | 796 |
| [`phenom`](#phenom) | Phenom People | 2 |
| [`pinpoint`](#pinpoint) | Pinpoint | 106 |
| [`polymer`](#polymer) | Polymer | 3 |
| [`pythonjobs`](#pythonjobs) | bonus source | 1 |
| [`recooty`](#recooty) | Recooty | 1 |
| [`recruitcrm`](#recruitcrm) | bonus source | 1 |
| [`recruitee`](#recruitee) | Recruitee | 704 |
| [`reed`](#reed) | bonus source | 1 |
| [`reliefweb`](#reliefweb) | bonus source | 2 |
| [`remoteok`](#remoteok) | bonus source | 1 |
| [`remotive`](#remotive) | bonus source | 1 |
| [`rippling`](#rippling) | Rippling | 27 |
| [`rival`](#rival) | Rival | 10 |
| [`sitemapjsonld`](#sitemapjsonld) | Paradox, Talenetic, CareerSiteCloud, eJobBoard | 18 |
| [`smartjobboard`](#smartjobboard) | — | 0 |
| [`smartrecruiters`](#smartrecruiters) | SmartRecruiters | 1232 |
| [`softgarden`](#softgarden) | bonus source | 1 |
| [`successfactors`](#successfactors) | SAP SuccessFactors | 174 |
| [`taiwanjobs`](#taiwanjobs) | bonus source | 7 |
| [`talentlyft`](#talentlyft) | bonus source | 1 |
| [`taleo`](#taleo) | Taleo | 1 |
| [`teamtailor`](#teamtailor) | Teamtailor | 948 |
| [`themuse`](#themuse) | bonus source | 1 |
| [`trakstar`](#trakstar) | Trakstar | 4 |
| [`trinet`](#trinet) | TriNet | 11 |
| [`ultipro`](#ultipro) | UltiPro | 164 |
| [`uncareers`](#uncareers) | bonus source | 1 |
| [`usajobs`](#usajobs) | bonus source | 1 |
| [`vantaa`](#vantaa) | bonus source | 1 |
| [`werecruit`](#werecruit) | WeRecruit | 2 |
| [`weworkremotely`](#weworkremotely) | bonus source | 1 |
| [`workable`](#workable) | Workable | 307 |
| [`workday`](#workday) | Workday | 2249 |
| [`workingnomads`](#workingnomads) | bonus source | 1 |
| [`zohorecruit`](#zohorecruit) | Zoho Recruit | 54 |

## adp

- **Module:** `jobmesh/connectors/adp.py`
- **Covers:** ADP
- **Boards configured:** 2 (key `adp:` in `config/companies.yaml`)

ADP Workforce Now connector — public Career Center job feed.

An ADP Workforce Now career centre exposes a keyless, public JSON feed that
client websites embed directly (the `/public/` path is intended for exactly
this):

    GET https://workforcenow.adp.com/mascsr/default/careercenter/public/events/
        staffing/v1/job-requisitions?cid={cid}&ccId={ccId}&lang=en_US
    -> {"jobRequisitions": [ ... ], "meta": {"totalNumber": N}}

The two IDs come from a company's Career Center URL (`cid` + `ccId`). A `board`
is "cid|ccId|Company Name" (the company name is optional and only used for
display, since the feed does not name the employer per requisition).

## adzuna

- **Module:** `jobmesh/connectors/adzuna.py`
- **Covers:** —
- **Boards configured:** 0 (key `adzuna:` in `config/companies.yaml`)

Adzuna connector (job board, free API key).

Reads the public Adzuna Search API:
    https://api.adzuna.com/v1/api/jobs/{country}/search/{page}

Adzuna is a generalist aggregator covering ~20 countries and ALL sectors
(healthcare, trades, logistics, admin, finance, retail, ...), not just
tech. One `board` = one country code, e.g. "za" (South Africa), "de"
(Germany), "gb", "us", "fr", "in". That is how we get worldwide,
all-category coverage from a single connector.

Credentials are READ FROM THE ENVIRONMENT, never hard-coded:
    ADZUNA_APP_ID   and   ADZUNA_APP_KEY
Get them free at https://developer.adzuna.com (sign up -> app id + key).
If the variables are missing, the connector raises a clear error so the
pipeline logs it as a normal fetch failure rather than crashing.

## africarrieres

- **Module:** `jobmesh/connectors/africarrieres.py`
- **Covers:** bonus source
- **Boards configured:** 4 (key `africarrieres:` in `config/companies.yaml`)

Africarrieres connector — pan-African Francophone/multilingual job board.

Africarrieres (africarrieres.com) indexes jobs across African countries, with
per-country / per-language sitemaps (``/sitemap-{cc}-{lang}.xml``, e.g.
``sitemap-cm-fr.xml`` for Cameroon in French). Each job detail page
``/{country}/{lang}/emplois/{slug}`` embeds a clean schema.org ``JobPosting``
JSON-LD block (title, datePosted, hiringOrganization, a full PostalAddress
with addressLocality + addressCountry). No key, no cookie, no CSRF.

robots.txt explicitly welcomes citing search robots (``Content-Signal:
search=yes``, ``Allow: /`` for ``*``) and only blocks AI-training and
SEO-data-resale crawlers; it does not block citing job indexers. Jobmesh
links back to each original posting, so it fits both the letter and the
stated spirit ("on garde les robots qui citent"). The ``*`` group's private
zones (/dashboard, /employeur, /connexion, ...) are honoured by our robots
layer. A board is the ``{cc}-{lang}`` sitemap code (e.g. "cm-fr").

## amazonjobs

- **Module:** `jobmesh/connectors/amazonjobs.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `amazonjobs:` in `config/companies.yaml`)

Amazon Jobs connector.

Amazon's careers site exposes a public, keyless JSON search endpoint that its
own listing page calls:

    GET https://www.amazon.jobs/en/search.json?result_limit=100&offset=N&sort=recent

robots.txt allows it (only /internal is disallowed). One "board" covers the
whole of Amazon Jobs, so the board token is just a scope label ("all").

## arbeitnow

- **Module:** `jobmesh/connectors/arbeitnow.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `arbeitnow:` in `config/companies.yaml`)

Arbeitnow connector (job board) — Germany / EU.

Reads Arbeitnow's public, keyless "job-board-api":
    https://www.arbeitnow.com/api/job-board-api?page=N

Returns {"data": [...], "links": {...}, "meta": {...}}, paginated (300/page).
robots.txt is fully permissive (``User-agent: * / Disallow:``); only a
tracking query param is disallowed. The board argument is ignored; use "all".

## artha

- **Module:** `jobmesh/connectors/artha.py`
- **Covers:** Artha
- **Boards configured:** 1 (key `artha:` in `config/companies.yaml`)

Artha (Knovator) job-board connector — public guest search API.

Artha-powered job boards (e.g. fpnajobs.com) are Next.js sites fed by a keyless
public API. The tenant is identified by the request Origin, so we present the
board's own domain as the caller:

    POST https://api.arthajobboard.com/client/api/v1/jobs/search/guest
         Origin: https://{domain}
         {"page": N, "limit": 50}
    -> {"data": {"data": [ {title, slug, company:{nm}, loc:{city,state,country},
                            _id, activatedAt, useRedirectUrl, applyUrl}, ... ],
                 "paginator": {"hasNextPage": ..., "pageCount": ...}}}

robots.txt on the board domain is `User-agent: * / Allow: /`. A ``board`` is the
board's host, e.g. "www.fpnajobs.com".

## ashby

- **Module:** `jobmesh/connectors/ashby.py`
- **Covers:** Ashby
- **Boards configured:** 2869 (key `ashby:` in `config/companies.yaml`)

Ashby connector.

Reads the public Ashby job board API:
    https://api.ashbyhq.com/posting-api/job-board/{name}?includeCompensation=true

No API key. Response is {"jobs": [...]}. With includeCompensation=true,
salary bands are included when the employer exposes them. Roles with
isListed=false are excluded (not meant for a public board).

## avature

- **Module:** `jobmesh/connectors/avature.py`
- **Covers:** Avature
- **Boards configured:** 4 (key `avature:` in `config/companies.yaml`)

Avature connector — public RSS job feed.

Avature hosts each customer's career site at ``{tenant}.avature.net``. The
interactive ``/careers/SearchJobs`` page sits behind a bot-detection
challenge (HTTP 202 to non-browser clients), but Avature also publishes a
plain RSS syndication feed that is meant for machines and is not challenged:

    GET https://{tenant}.avature.net/careers/SearchJobs/feed/

Each ``<item>`` carries the job title, a link to its public
``/careers/JobDetail/{slug}/{id}`` page and a publish date. The feed is
keyless and robots-allowed (``Allow: /careers``). It returns the most recent
~20 postings (there is no public pagination), which is enough to index the
board. A board is the tenant slug (e.g. "delta").

## bamboohr

- **Module:** `jobmesh/connectors/bamboohr.py`
- **Covers:** BambooHR
- **Boards configured:** 3948 (key `bamboohr:` in `config/companies.yaml`)

BambooHR connector (ATS).

Reads the public BambooHR careers list (no key):
    https://{subdomain}.bamboohr.com/careers/list

Returns {"result": [...]}. The list has the core fields; full descriptions
live on a per-job detail page, so this indexes the list (title, company,
department, location, type, link) — description is enriched later.

## breezy

- **Module:** `jobmesh/connectors/breezy.py`
- **Covers:** Breezy HR
- **Boards configured:** 81 (key `breezy:` in `config/companies.yaml`)

Breezy HR connector.

Reads the public Breezy HR JSON feed:
    https://{company}.breezy.hr/json

No API key. The response is a bare array of positions, with the whole
company list returned in one response. Field shapes vary a little between
boards (some fields are strings, some are objects), so the mapping reads
defensively.

## bundesagentur

- **Module:** `jobmesh/connectors/bundesagentur.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `bundesagentur:` in `config/companies.yaml`)

Bundesagentur für Arbeit connector (Germany's federal job board).

The German Federal Employment Agency publishes its whole job board through
an official REST API. It covers EVERY sector across Germany — healthcare,
trades, logistics, retail, hospitality, administration, industry — so it is
the single best source of non-tech German roles.

    GET https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs
        ?size=100&page=1
    Header: X-API-Key: jobboerse-jobsuche

The API key is a fixed, documented public value used by the official job
search site itself — the same for everyone, with no registration. We pull a
bounded number of the most recent postings (no search term = all sectors)
so the index stays a reasonable size.

Docs: https://github.com/bundesAPI/jobsuche-api

## careerplug

- **Module:** `jobmesh/connectors/careerplug.py`
- **Covers:** CareerPlug
- **Boards configured:** 29 (key `careerplug:` in `config/companies.yaml`)

CareerPlug connector -- per-employer career portals on {board}.careerplug.com.

Each employer's public careers page lists its openings server-side at
``/jobs`` (robots allows it), with a ``/jobs/{id}`` link per posting, and every
posting page carries a schema.org ``JobPosting`` JSON-LD block. We read the
list, then pull the JSON-LD from each posting -- keyless, no headless browser,
same recipe as iCIMS. robots.txt is honoured on every request; the routes
CareerPlug disallows (``/apps/``, ``/j/``, ``/jobs.js`` ...) are never touched.

A ``board`` is the employer subdomain, e.g. ``scenthound-careers``.

## careersite

- **Module:** `jobmesh/connectors/careersite.py`
- **Covers:** —
- **Boards configured:** 0 (key `careersite:` in `config/companies.yaml`)

Generic career-page connector: schema.org JobPosting (JSON-LD).

Most ATS career pages and job-board-software sites embed their openings
as schema.org `JobPosting` JSON-LD. One parser therefore covers many
platforms. The module-level `parse_jobpostings` / `posting_to_job`
helpers are reused by other connectors (e.g. smartjobboard) that fetch
JSON-LD from individual job pages.

A careersite board is the full URL of a server-rendered page that
carries JobPosting JSON-LD (usually an individual job page, since Google
recommends JSON-LD on detail pages, not list pages).

## catsone

- **Module:** `jobmesh/connectors/catsone.py`
- **Covers:** bonus source
- **Boards configured:** 2 (key `catsone:` in `config/companies.yaml`)

CATS (catsone.com) connector — the career portal's own public data route.

CATS career portals ({slug}.catsone.com/careers/{portalId}) are a Remix app.
Every portal page has a keyless data twin the front end itself loads:

    GET https://{slug}.catsone.com/careers/{portalId}.data

It returns a Remix "turbo-stream" payload: a flat JSON array where objects
use "_<i>" keys pointing at other array slots. Decoded, the route
"portals/cats-careers/jobs" holds {"data": {"jobs": [{jobId, positionTitle,
city, state, zip, summary, datePosted, ...}]}} — every open job of the portal.

robots.txt on *.catsone.com is `User-agent: * / Disallow:` (everything
allowed). A `board` is "slug|portalId" (e.g. "sau|112762") or a full portal
URL/host path (e.g. "sau.catsone.com/careers/112762").

## cbop

- **Module:** `jobmesh/connectors/cbop.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `cbop:` in `config/companies.yaml`)

CBOP connector -- Poland's Central Database of Job Offers (oferty.praca.gov.pl).

The public job portal of the Polish public employment services exposes its
search as a keyless JSON API (the one its own web page calls):
``POST https://oferty.praca.gov.pl/portal-api/v3/oferta/wyszukiwanie``. An empty
filter returns every active offer, 500 per page. ``board`` is ignored; use "all".

Offers whose employer chose to be contacted through the local labour office
show "kontakt przez PUP"; for those the office is named instead. No contact
person, phone or e-mail is stored.

## comeet

- **Module:** `jobmesh/connectors/comeet.py`
- **Covers:** Comeet
- **Boards configured:** 11 (key `comeet:` in `config/companies.yaml`)

Comeet (Spark Hire Recruit) connector — public, keyless.

Two board formats are supported:

* ``"company/uid"`` (preferred) reads the Comeet-hosted careers page
  ``https://www.comeet.com/jobs/{company}/{uid}``. The page embeds every
  published position as a ``COMPANY_POSITIONS_DATA`` JSON array, so one
  request lists them all with no token. Example: ``"tripleten/98.008"``.

* ``"uid:token[:Company Name]"`` reads the public Careers API
  ``https://www.comeet.co/careers-api/2.0/company/{uid}/positions`` (the
  same uid/token a careers page embeds). Kept for boards that only expose
  the pair.

robots.txt on comeet.com allows /jobs/ and /careers-api/.

## csod

- **Module:** `jobmesh/connectors/csod.py`
- **Covers:** CSOD (Cornerstone)
- **Boards configured:** 3 (key `csod:` in `config/companies.yaml`)

Cornerstone (CSOD) connector -- public requisition pages with JSON-LD.

Cornerstone career sites live on ``{client}.csod.com``. Their robots.txt
allows the career-site routes, and each requisition page::

    https://{client}.csod.com/ux/ats/careersite/{site}/home/requisition/{id}?c={client}

is served, for SEO / Google for Jobs, with the posting embedded as a
schema.org ``JobPosting`` JSON-LD block. Cornerstone uses PascalCase keys
(``Title``, ``DatePosted``, ``HiringOrganization`` ...), so the posting is
read directly here rather than through the shared camelCase helper.

There is no robots-permitted listing, so a board carries the requisition
ids discovered from the public URL index::

    {client}:{site}:{id1},{id2},...

A closed or unknown requisition is still answered with HTTP 200, but the
page is the bare single-page-app shell with no JSON-LD -- it is simply
treated as absent (closed). A request that fails (429/5xx/timeout) is
raised, so the board is logged as failed and none of its listings are
closed by mistake.

## dayforce

- **Module:** `jobmesh/connectors/dayforce.py`
- **Covers:** Dayforce
- **Boards configured:** 14 (key `dayforce:` in `config/companies.yaml`)

Dayforce connector — public candidate-portal search API (Dayforce / Ceridian).

Dayforce career sites (jobs.dayforcehcm.com/{lang}/{namespace}/{BOARD}) are fed by
a keyless JSON API that the portal's own front end calls. It only needs the
public CSRF handshake every anonymous visitor gets (no login, no key):

    GET  https://jobs.dayforcehcm.com/api/auth/csrf        -> {"csrfToken": "..."} + cookie
    POST https://jobs.dayforcehcm.com/api/geo/{ns}/jobposting/search
         {"clientNamespace": ns, "jobBoardCode": BOARD, "cultureCode": "en-US",
          "distanceUnit": 0, "paginationStart": N}
    -> {"jobPostings": [...], "maxCount": M, "offset": N, "count": k}

robots.txt on jobs.dayforcehcm.com carries content signals only (no Disallow).
A `board` is the client namespace (e.g. "mydayforce"), optionally followed by
"|BOARDCODE" when the portal is not the default "CANDIDATEPORTAL".

## deel

- **Module:** `jobmesh/connectors/deel.py`
- **Covers:** Deel
- **Boards configured:** 4 (key `deel:` in `config/companies.yaml`)

Deel connector — public, server-rendered career sites with JSON-LD.

Deel's ATS hosts each customer's job board at ``jobs.deel.com/{org}``. The
listing is a Next.js app, but the server HTML carries links to every job's
detail page (``/{org}/job-details/{uuid}/overview``), and each detail page
embeds a clean schema.org ``JobPosting`` in a ``<script type=
"application/ld+json">`` block. We read the listing, collect the job URLs,
then fetch each and reuse the shared JSON-LD parser.

robots.txt is ``Allow: /`` with only ``/api/`` and ``/*/job-details/*/
application`` disallowed, so the listing and the ``/overview`` detail pages
are permitted; our shared robots guard enforces that. A board is the org
slug (e.g. "zonos"). No key, no CSRF.

## devitjobs

- **Module:** `jobmesh/connectors/devitjobs.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `devitjobs:` in `config/companies.yaml`)

DevITjobs connector (UK IT job board).

Reads the public DevITjobs XML feed (no key):
    https://devitjobs.uk/job_feed.xml

The `board` argument is ignored; use "all". Field names are read
defensively since the feed's exact tags aren't formally documented.

## dover

- **Module:** `jobmesh/connectors/dover.py`
- **Covers:** Dover
- **Boards configured:** 1 (key `dover:` in `config/companies.yaml`)

Dover connector — public, keyless job-board feed.

Dover (jobs.dover.com) hosts one career board per company. Each board
exposes a public, unauthenticated JSON feed:

    GET https://jobs.dover.com/feed/v1/boards/{tenant}/jobs
    -> {"jobs": [ {id, title, company_name, content, location, ...} ]}

The whole platform is discoverable: a single careers sitemap lists every
tenant, so the special board token "all" self-discovers and fetches them
all (bounded, concurrent). A specific tenant slug fetches just that board.

## dvinci

- **Module:** `jobmesh/connectors/dvinci.py`
- **Covers:** bonus source
- **Boards configured:** 2 (key `dvinci:` in `config/companies.yaml`)

d.vinci connector — public job-publication feed (German ATS).

d.vinci career sites expose a keyless, public JSON feed their own front end
reads:

    GET https://{tenant}.dvinci-hr.com/jobPublication/list.json
    -> [ { "id", "position", "jobPublicationURL", "jobOpening": {...} }, ... ]

The same path works on *.dvinci-easy.com and on clients' own domains. robots.txt
allows `/`. A `board` is the tenant slug (e.g. "cadenas") or a full host
(e.g. "jobs.example.de").

## eightfold

- **Module:** `jobmesh/connectors/eightfold.py`
- **Covers:** Eightfold AI
- **Boards configured:** 1 (key `eightfold:` in `config/companies.yaml`)

Eightfold connector (ATS / talent platform).

Reads the public, keyless Eightfold careers API:
    GET https://{tenant}.eightfold.ai/api/apply/v2/jobs?domain={domain}&start=&num=

Eightfold powers the careers sites of many LARGE, non-tech employers
(banks, retail, pharma, industrials), so it is a strong all-sectors,
worldwide source. `board` is the tenant, optionally with its domain:
    "fortive"            -> tenant fortive, domain fortive.com
    "paypal:paypal.com"  -> tenant paypal,  domain paypal.com

## eures

- **Module:** `jobmesh/connectors/eures.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `eures:` in `config/companies.yaml`)

EURES connector — the EU's job mobility portal (public search API).

EURES (europa.eu/eures) exposes a keyless public JSON search API over the EU/EEA
job market (millions of postings), like the national portals already indexed:

    POST https://europa.eu/eures/api/jv-searchengine/public/jv-search/search
         {"resultsPerPage":100,"page":N,"sortSearch":"BEST_MATCH","keywords":[], ...}
    -> {"numberRecords": 1923508,
        "jvs": [ {id, title, description, employer:{name,website},
                  locationMap:{"BE":["BE213"]}, creationDate:<epoch ms>,
                  positionScheduleCodes:[...], numberOfPosts}, ... ]}

robots.txt on europa.eu does not disallow /eures/api/. Capped at a few thousand
postings so this very large portal does not dominate the index. ``board`` is
unused (single portal); default "eures".

## exenzo

- **Module:** `jobmesh/connectors/exenzo.py`
- **Covers:** jobboardsoftware.com
- **Boards configured:** 4 (key `exenzo:` in `config/companies.yaml`)

Exenzo connector — job boards built on jobboardsoftware.com / exenzo.com.

Exenzo powers white-label job boards (mostly NL/EU). Each board exposes a
public, keyless JSON API:

    GET https://{tenant}.api.exenzo.com/api/public/v1/job-boards/1/jobs?page=N

The response is {"total", "data":[...], "currentPage", "lastPage"}; each job
carries title, organisation_name, city/country, apply_url, job_url, dates and
salary. A `board` is the tenant subdomain (e.g. "bb", "greenjobs", "overheid").

## firststage

- **Module:** `jobmesh/connectors/firststage.py`
- **Covers:** FirstStage
- **Boards configured:** 2 (key `firststage:` in `config/companies.yaml`)

FirstStage connector — public jobs page (server-rendered card list).

FirstStage career pages live at::

    https://{sub}.firststage.co/jobs

Each job is an anchor card in the server HTML::

    <a href="https://first.firststage.co/jobs/{id}/view?layout=list">
      <span class="font-medium ...link-text...">Founding Engineer</span>
      <span>...<svg class="lucide-map-pin">...</svg> London, United Kingdom </span>
    </a>

No robots.txt (SPA 404) — fail-open. A ``board`` is the subdomain, e.g. "firststage".

## fourdayweek

- **Module:** `jobmesh/connectors/fourdayweek.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `fourdayweek:` in `config/companies.yaml`)

4 Day Week connector (job board — four-day-week roles).

Reads the public 4dayweek.io v2 JSON API (no key):
    https://4dayweek.io/api/v2/jobs?page=1&limit=50

Response: {"data": [...], "page", "limit", "total", "has_more"}. Salary
figures are given in cents. The `board` argument is ignored; use "all".

Docs: https://4dayweek.io/developers

## francetravail

- **Module:** `jobmesh/connectors/francetravail.py`
- **Covers:** —
- **Boards configured:** 0 (key `francetravail:` in `config/companies.yaml`)

France Travail (ex-Pôle emploi) connector — France's public job board.

France's public employment service exposes its official "Offres d'emploi v2"
API. Free, but needs OAuth2 client credentials (self-service, instant, at
https://francetravail.io → create an app, subscribe to "Offres d'emploi v2").
Set them as env vars (never hard-coded):
    FRANCETRAVAIL_CLIENT_ID
    FRANCETRAVAIL_CLIENT_SECRET

Covers ALL sectors across France. `board` is ignored; use "all".
Docs: https://francetravail.io/data/api/offres-emploi

## freshteam

- **Module:** `jobmesh/connectors/freshteam.py`
- **Covers:** Freshteam
- **Boards configured:** 43 (key `freshteam:` in `config/companies.yaml`)

Freshteam connector — public, server-rendered career sites.

Freshteam (Freshworks) hosts each customer's career site at
``{tenant}.freshteam.com/jobs``. The admin API (``/api/v1/job_postings``)
needs a key, but the public ``/jobs`` page is server-rendered: each job is
an ``<a class="heading" href="/jobs/{id}/{slug}">`` whose data attributes
carry the location and remote flag, with the title in a ``job-title`` div.
A plain request returns everything -- no key, no CSRF.

robots.txt is ``Disallow: /`` with an explicit ``Allow: /jobs``, so the
listing is permitted; our shared robots guard enforces that. A board is the
tenant slug (e.g. "integralresources"). Freshteam is being sunset, so some
tenants are inactive (0 jobs).

## gem

- **Module:** `jobmesh/connectors/gem.py`
- **Covers:** Gem.com
- **Boards configured:** 12 (key `gem:` in `config/companies.yaml`)

Gem connector — public, keyless GraphQL careers API.

Gem (gem.com) hosts each customer's job board at
``jobs.gem.com/{board}``. The page is JS-rendered, but it reads a public,
unauthenticated GraphQL endpoint on the same origin:

    POST https://jobs.gem.com/api/public/graphql/batch
    body: [{operationName:"JobBoardList", variables:{boardId}, query:...}]

The ``oatsExternalJobPostings`` field returns every public posting with its
title, locations, department, employment and workplace type; the board's
display name comes from ``jobBoardExternal.teamDisplayName``. Each posting's
``extId`` is the slug used in its public URL ``jobs.gem.com/{board}/{extId}``.
No key, no CSRF. jobs.gem.com serves no robots.txt (404 -> allowed); we still
pass every request through the shared robots guard. A board is the vanity
slug (e.g. "nabla-bio").

## gohire

- **Module:** `jobmesh/connectors/gohire.py`
- **Covers:** GoHire
- **Boards configured:** 1 (key `gohire:` in `config/companies.yaml`)

GoHire connector — hosted career sites with schema.org JSON-LD.

GoHire (SMB ATS, UK) gives every customer a hosted careers page that is
built for Google for Jobs, so each job detail page server-renders a clean
schema.org ``JobPosting`` JSON-LD block (title, description, identifier,
datePosted, validThrough, hiringOrganization, jobLocation, employmentType,
baseSalary). The board also publishes a plain-text sitemap at
``/sitemap.txt`` listing every job URL (``/{slug}-{id}/``).

So this is the shared "sitemap + schema.org JobPosting" recipe: read
robots.txt, read the sitemap, parse the JSON-LD of each job — no token, no
DOM scraping. robots.txt is ``Allow: /``. A board is the careers host
(e.g. "careers.gohire.io" or a customer's "careers.acme.com").

## greenhouse

- **Module:** `jobmesh/connectors/greenhouse.py`
- **Covers:** Greenhouse
- **Boards configured:** 4407 (key `greenhouse:` in `config/companies.yaml`)

Greenhouse connector.

Reads the official, public Greenhouse Job Board API:
    https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true

No API key, no login. `content=true` returns each job's full description,
departments and offices in the same list response, so one request per
board is enough. The API returns every open job at once (no pagination).

Docs: https://developers.greenhouse.io/job-board.html

## gupy

- **Module:** `jobmesh/connectors/gupy.py`
- **Covers:** bonus source
- **Boards configured:** 2030 (key `gupy:` in `config/companies.yaml`)

Gupy connector (ATS, Brazil / Latin America).

Each Gupy customer has a public career site at ``https://{company}.gupy.io/``
(robots.txt: ``Allow: /``). The page is server-rendered and embeds its open
job list as JSON in the standard ``__NEXT_DATA__`` script, so one request per
company returns every published job -- no key, no login, no browser.

Board = the company subdomain (``localiza`` -> localiza.gupy.io).
"Talent pool" entries (``vacancy_type_talent_pool``) are open-ended CV
collections rather than a vacancy, so they are skipped.

## herp

- **Module:** `jobmesh/connectors/herp.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `herp:` in `config/companies.yaml`)

HERP connector — Japanese SMB/startup ATS with schema.org JSON-LD.

HERP hosts each customer at ``herp.careers/v1/{company}``. The list page
server-renders a link to every opening (``/v1/{company}/{shortId}``), and
each job page embeds one clean schema.org ``JobPosting`` in a
``<script type="application/ld+json">`` block (title, description,
datePosted, hiringOrganization, jobLocation). We read the listing, collect
the job URLs, then fetch each and reuse the shared JSON-LD parser.

robots.txt disallows only ``/ref/``, ``/*?viaCareers=`` and ``/apply$`` —
the listing and detail pages are permitted. A board is the company slug
(e.g. "herpinc"). No key, no CSRF.

## hibob

- **Module:** `jobmesh/connectors/hibob.py`
- **Covers:** HiBob
- **Boards configured:** 13 (key `hibob:` in `config/companies.yaml`)

HiBob connector — public, keyless career-site API.

HiBob ("Bob", hibob.com) hosts each customer's career site at
``{tenant}.careers.hibob.com``; the SPA front end reads a public,
unauthenticated JSON endpoint on the same origin:

    GET https://{tenant}.careers.hibob.com/api/job-ad
    -> {jobAdDetails: [...], filterGroups, jobOpeningMetadata}

The company's display name comes from ``/api/career-site``. Jobs carry
rich HTML sections (description / responsibilities / requirements /
benefits), structured posting locations, workspace type, employment
type and optional pay-transparency salary. A board is the tenant
subdomain prefix (e.g. "hibob-fa0ad69d0cb34a").

The endpoint is unauthenticated but returns 401 unless the request
carries a ``Referer`` from the career site itself, so we send one; the
job data is public and our User-Agent stays the honest JobmeshBot token.
The careers host has no real robots.txt (the SPA serves its shell for
unknown paths -> no rules), and we still pass every request through the
shared robots guard.

## himalayas

- **Module:** `jobmesh/connectors/himalayas.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `himalayas:` in `config/companies.yaml`)

Himalayas connector (job board, remote).

Reads the public Himalayas jobs API (no key):
    https://himalayas.app/jobs/api?limit=N

Returns jobs (every posting is remote). The `board` argument is ignored;
use "all" in config.

## hirebridge

- **Module:** `jobmesh/connectors/hirebridge.py`
- **Covers:** HireBridge
- **Boards configured:** 5 (key `hirebridge:` in `config/companies.yaml`)

HireBridge connector — public career-center job list (server-rendered HTML).

HireBridge career centers live at::

    https://recruit.hirebridge.com/v3/jobs/list.aspx?cid={cid}

The full job list is rendered server-side (no JS, no API key). Each row::

    <a href="/v3/Jobs/JobDetails.aspx?cid=5535&jid=393832&bid=1">Management Internship</a>

robots.txt on recruit.hirebridge.com disallows only /application, /company and
/jobseeker* — the /v3/jobs/ list and /v3/Jobs/JobDetails pages are allowed.

A ``board`` is the numeric client id ``cid`` (e.g. "5535").

## hirehive

- **Module:** `jobmesh/connectors/hirehive.py`
- **Covers:** HireHive
- **Boards configured:** 4 (key `hirehive:` in `config/companies.yaml`)

HireHive connector (ATS).

Reads the public HireHive jobs API (no key):
    GET https://{board}.hirehive.com/api/v1/jobs   (supports ?page=)

`board` is the company's HireHive subdomain. The exact JSON schema isn't
formally documented and some fields come back as nested objects, so every
text field is flattened defensively before use.

## hireology

- **Module:** `jobmesh/connectors/hireology.py`
- **Covers:** Hireology
- **Boards configured:** 2 (key `hireology:` in `config/companies.yaml`)

Hireology connector — public, keyless career-site API.

Hireology (hireology.com) hosts each customer's career site at
``careers.hireology.com/{tenant}``; that front end reads a public,
unauthenticated JSON API:

    GET https://api.hireology.com/v2/public/careers/{tenant}?page_size=200&page=N
    -> {data: [...], count, page, page_size}

Each job carries the full HTML description, structured locations,
job_family (department), employment_status and a compensation block.
A board is the tenant slug (e.g. "hireology2", "sandiegopadres").
api.hireology.com has no robots.txt (404 -> crawling allowed); we still
pass every request through the shared robots guard with an honest UA.

## hiringthing

- **Module:** `jobmesh/connectors/hiringthing.py`
- **Covers:** HiringThing
- **Boards configured:** 11 (key `hiringthing:` in `config/companies.yaml`)

HiringThing connector — public careers page (server-rendered job cards).

HiringThing career sites live at::

    https://{sub}.hiringthing.com/jobs

Each job is a server-rendered card::

    <div class="job-container" data-job-id="1077765">
      ... <a href="/job/1077765/slug"><h2>Institutional Giving - Development Officer</h2></a>
      <div class="job-location"> Portland, OR </div>

robots.txt: ``User-agent: * / Disallow: /admin`` — /jobs and /job/ are allowed.
A ``board`` is the subdomain, e.g. "smart" (or a full white-label host with a dot).

## homerun

- **Module:** `jobmesh/connectors/homerun.py`
- **Covers:** bonus source
- **Boards configured:** 3 (key `homerun:` in `config/companies.yaml`)

Homerun connector — career sites on the Homerun ATS ({company}.homerun.co).

Homerun is an SMB ATS (mostly NL/EU). Each board publishes a public `sitemap.xml`
listing job URLs (`/{slug}`), and every posting page carries a schema.org
JobPosting block. Boards are reachable at `{company}.homerun.co` or on a custom
domain the subdomain redirects to (requests follows the redirect). Like `phenom`
and `jobiqo`, we read the sitemap and parse per-posting JSON-LD — keyless, no
headless. A `board` is the site host (e.g. "vacatures.vpro.nl" or
"opensocial.homerun.co").

## icims

- **Module:** `jobmesh/connectors/icims.py`
- **Covers:** iCIMS
- **Boards configured:** 742 (key `icims:` in `config/companies.yaml`)

iCIMS connector — career portals on {portal}.icims.com.

iCIMS renders listings in an iframe, but every posting exposes a full schema.org
JobPosting when fetched with `?in_iframe=1`, and each portal publishes a public
`sitemap.xml` of its job URLs (`/jobs/{id}/{slug}/job`). Like `recooty` and
`isolvedhire`, we read the sitemap and parse per-posting JSON-LD — keyless, no
headless. A `board` is the portal subdomain (e.g. "careers-brightspring").

## isolvedhire

- **Module:** `jobmesh/connectors/isolvedhire.py`
- **Covers:** ApplicantPro, iSolvedHire
- **Boards configured:** 9 (key `isolvedhire:` in `config/companies.yaml`)

iSolvedHire connector — career sites on {tenant}.isolvedhire.com.

iSolvedHire (isolved Talent Acquisition, the ApplicantPro engine) renders its
job list as a Vue SPA, but every individual posting is server-rendered at
`/jobs/{id}.html` with a clean schema.org JobPosting block, and the board
exposes a public `sitemap.xml` listing those pages. So, like the `recooty`
connector, we read the sitemap and parse JSON-LD per posting — no headless, no
token. A `board` is the tenant subdomain (e.g. "isolved").

## jazzhr

- **Module:** `jobmesh/connectors/jazzhr.py`
- **Covers:** JazzHR
- **Boards configured:** 53 (key `jazzhr:` in `config/companies.yaml`)

JazzHR connector — career boards on {board}.applytojob.com.

JazzHR hosts each customer's careers page at `{board}.applytojob.com`, where the
list of open roles is server-rendered as `<li class="list-group-item">` rows —
each with the title, apply link (`/apply/{code}/{slug}`) and a location marker.
No token, no JSON API needed; one keyless GET of the board page. A `board` is
the slug before `.applytojob.com` (e.g. "easeinc").

## jobbank

- **Module:** `jobmesh/connectors/jobbank.py`
- **Covers:** bonus source
- **Boards configured:** 3 (key `jobbank:` in `config/companies.yaml`)

Job Bank connector -- Government of Canada national job board.

Reads the public search results at https://www.jobbank.gc.ca/jobsearch/jobsearch
(robots.txt allows everything with ``Crawl-delay: 5``). Only postings placed
directly by employers on Job Bank are read (``fsrc=16``); jobs that Job Bank
itself copies from other sites are left out, so every record is an original.

Board = one or more province / territory codes joined by ``+`` (``ON+NS+NL+PE``);
the three configured groups split the country into similar sizes so rotation
reads one group per cycle. Each results page holds 25 postings; pages are read
in order until one comes back empty.

The 5-second crawl delay is honoured process-wide: a module-level lock spaces
every request to the host, however many boards run in parallel. A failed page
fails the whole board (never a partial list, which would close live jobs).

## jobboardcom

- **Module:** `jobmesh/connectors/jobboardcom.py`
- **Covers:** JobBoard.com
- **Boards configured:** 1 (key `jobboardcom:` in `config/companies.yaml`)

JobBoard.com connector — public per-sector RSS feeds (rate-limited).

JobBoard.com boards publish RSS per sector::

    https://{host}/jobs/rss/?params=SectorIds={n}   -> RSS 2.0, ~20 latest jobs

The feed is rate-limited: most requests return 200, but some return a 503
anti-bot challenge page. We use a browser-style User-Agent, keep cookies across
requests (a Session), and retry a few times per sector; sectors still failing
are skipped. Iterating sectors aggregates the volume and dedupes by link.

robots.txt only disallows technical folders (/Scripts/, /_management/), not
/jobs/rss/. A ``board`` is the host, e.g. "preview.jobboard.com".

## jobboardfire

- **Module:** `jobmesh/connectors/jobboardfire.py`
- **Covers:** JobBoardFire
- **Boards configured:** 2 (key `jobboardfire:` in `config/companies.yaml`)

JobBoardFire connector — niche job boards built on Job Board Fire.

Job Board Fire (jobboardfire.com) is job-board software used by publishers
and communities to run their own branded boards (e.g. Product Marketing
Alliance, Trellis/GreenBiz). Every board ships Google-for-Jobs support, so
each board exposes a ``/sitemap-jobs.xml`` listing its job detail pages, and
every detail page embeds a clean schema.org ``JobPosting`` JSON-LD block
(title, datePosted, hiringOrganization, jobLocation). No key, no cookie, no
CSRF, no anti-bot bypass — just the sitemap and the public detail pages.

The job detail path varies per board (``/jobs/{slug}`` on one, ``/j/{slug}``
on another), so the connector trusts ``sitemap-jobs.xml`` for the URL list
rather than guessing a path. A board is the board host, e.g.
``jobs.productmarketingalliance.com``. robots.txt is honoured per host; the
seeded boards allow ``/`` and only block private zones (/api, /admin,
/employer, ...). Jobmesh links back to each original posting.

## jobfeed

- **Module:** `jobmesh/connectors/jobfeed.py`
- **Covers:** WP Job Manager, JobKit, Jobboardly, JBoard.io, SmartJobBoard, JobBoard.io, Wiley Madgex, jobBoardHQ, ejobsitesoftware.com
- **Boards configured:** 76 (key `jobfeed:` in `config/companies.yaml`)

Generic job XML/RSS feed connector.

Many job-board-software platforms (SmartJobBoard, WP Job Manager, and
others) publish every listing in a single public XML or RSS feed. One
parser therefore covers many boards: point it at a feed URL and it
returns every job entry it contains, in one request.

A board is the full feed URL, e.g.
    "https://jobs.example.org/feed"            (RSS <item> entries)
    "https://jobs.example.org/standard.xml"    (<jobs><job> entries)

Both common shapes are handled; XML namespaces and tag case are ignored.

## jobicy

- **Module:** `jobmesh/connectors/jobicy.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `jobicy:` in `config/companies.yaml`)

Jobicy connector (job board) — worldwide remote jobs.

Reads Jobicy's public, keyless v2 API (cursor-paginated):
    https://jobicy.com/api/v2/remote-jobs?count=50&cursor=...

robots.txt permits it for a citing crawler (``Content-Signal: search=yes``;
only query-param and private paths, plus some named SEO bots, are blocked —
the /api/ path is allowed). Jobicy's own notice asks only that it be credited
with a direct link to the source job URL, which we preserve as source_url /
apply_url. The board argument is ignored; use "all".

## jobiqo

- **Module:** `jobmesh/connectors/jobiqo.py`
- **Covers:** Jobiqo
- **Boards configured:** 1 (key `jobiqo:` in `config/companies.yaml`)

Jobiqo connector — job boards built on the Jobiqo (epiqo) platform.

Jobiqo is an API-first, SEO-focused job-board platform (United Way, energyjobline,
NYT Jobs, Newsday, etc.). Every posting carries a schema.org JobPosting block and
the site publishes a public `sitemap.xml` of job URLs (`/job/{slug}-{id}`). Like
`phenom`, we read the sitemap and parse per-posting JSON-LD — keyless, no headless.
A `board` is the full site host (e.g. "careers.unitedway.org").

## jobmount

- **Module:** `jobmesh/connectors/jobmount.py`
- **Covers:** JobMount
- **Boards configured:** 7 (key `jobmount:` in `config/companies.yaml`)

JobMount connector — public per-category RSS feeds.

JobMount powers municipal/association job boards (e.g. AWC JobNet at
jobnet.wacities.org). Each category page declares an RSS feed in <head>
(``application/rss+xml``) reachable at ``{board}?rss`` and returning up to
100 <item>s:

    <title>Water Resources Specialist I or II</title>
    <link>https://jobnet.wacities.org/career/45340/Water-...?utm...</link>
    <description>City of Port Townsend.
, Port Townsend <br />...</description>
    <category>Public Works/Maintenance, Water/Wastewater</category>

Company and location live at the head of <description>
("{Company}.
, {Location} <br />"). ``board`` is "{host}/{category-slug}"
(e.g. "jobnet.wacities.org/public-works-maintenance"); several category
boards for one host dedup in the index. robots.txt disallows only
/admin, /candidate/* and /employer/* — /career/ and ?rss are allowed.

## jobscore

- **Module:** `jobmesh/connectors/jobscore.py`
- **Covers:** bonus source
- **Boards configured:** 2 (key `jobscore:` in `config/companies.yaml`)

JobScore connector — official per-company JSON job feed.

JobScore career sites (careers.jobscore.com/careers/{slug}) declare an official
JSON feed in the page <head>:

    GET https://careers.jobscore.com/jobs/{slug}/feed.json
    -> {"company_name": ..., "jobs": [ ... ]}

(.xml and .atom variants exist too.) A `board` is the company slug (e.g.
"solutions2go"). robots.txt allows it (only /apply_flow/ is disallowed), so this
reads an official, unauthenticated feed — no scraping.

## jobspresso

- **Module:** `jobmesh/connectors/jobspresso.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `jobspresso:` in `config/companies.yaml`)

Jobspresso connector (job board, curated remote roles).

Jobspresso runs on WP Job Manager, which publishes a public job feed:
    https://jobspresso.co/?feed=job_feed

Items carry the standard RSS tags plus WP Job Manager's namespaced extras
(company, location, job_type). We read tags by local name so the
namespace prefix doesn't matter. The `board` argument is ignored; use
"all" in config.

## jobtech

- **Module:** `jobmesh/connectors/jobtech.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `jobtech:` in `config/companies.yaml`)

JobTech / Arbetsförmedlingen connector (Sweden's public job board).

Sweden's Public Employment Service publishes its entire job board (Platsbanken)
through JobTech Dev's open JobSearch API — no key, no registration. It covers
EVERY sector across Sweden (healthcare, trades, logistics, education, ...).

    GET https://jobsearch.api.jobtechdev.se/search?limit=100&offset=0

`board` is ignored; use "all".
Docs: https://jobtechdev.se/en/components/jobsearch

## jobvite

- **Module:** `jobmesh/connectors/jobvite.py`
- **Covers:** Jobvite
- **Boards configured:** 5 (key `jobvite:` in `config/companies.yaml`)

Jobvite connector — public, server-rendered career sites.

Jobvite hosts each customer's career site at ``jobs.jobvite.com/{slug}``.
The listing is server-rendered HTML (no JS needed): each job is a table row
with ``jv-job-list-name`` (title + link to ``.../job/{id}``) and
``jv-job-list-location``. Jobvite serves two URL shapes with the same markup
-- legacy ``/{slug}/search?p=N`` and modern ``/careers/{slug}/jobs`` -- so we
try both and use whichever returns rows. Results paginate 50 per page via
``?p=N``. No API key, no CSRF; the host serves no robots.txt (404 ->
allowed). A board is the company slug (e.g. "nutanix").

Individual job pages carry no JSON-LD, so we take title, location and the
job URL from the listing — enough for an index entry; descriptions are left
to the apply link.

## join

- **Module:** `jobmesh/connectors/join.py`
- **Covers:** JOIN.com
- **Boards configured:** 3732 (key `join:` in `config/companies.yaml`)

JOIN connector — public, keyless company career pages.

JOIN (join.com) is an ATS for small teams, very common across the DACH
region and wider Europe (20k+ hiring companies). Each company has a
public career page at:
    https://join.com/companies/{slug}

The page is server-rendered (Next.js); its open jobs live in the embedded
``__NEXT_DATA__`` JSON at ``props.pageProps.pageData.jobs.items``, with
``pageData.company`` for the employer name and ``jobs.pagination`` for
paging. No auth is required. A board is the company slug (e.g. "join").

The list carries no job description; title/location/type/category/date and
the per-job detail URL are mapped.

## joinrise

- **Module:** `jobmesh/connectors/joinrise.py`
- **Covers:** —
- **Boards configured:** 0 (key `joinrise:` in `config/companies.yaml`)

Rise (joinrise.io) connector (job board — all companies, one feed).

Reads the public Rise jobs API (no key):
    https://api.joinrise.io/api/v1/jobs/public?page=1&limit=50&sort=desc&sortedBy=createdAt

This is a cross-employer feed (no per-company token), so `board` is
ignored; use "all" in config. Rise asks that results link back and credit
Rise — jobmesh already links each posting to its source URL.

The exact response schema isn't formally documented, so the mapping reads
each field from a few likely names and degrades gracefully.

## jooble

- **Module:** `jobmesh/connectors/jooble.py`
- **Covers:** bonus source
- **Boards configured:** 12 (key `jooble:` in `config/companies.yaml`)

Jooble connector (job board, free API key).

Reads the public Jooble API:
    POST https://jooble.org/api/{apikey}
    body: {"keywords": "", "location": "<country or city>", "page": N}

Jooble aggregates listings from 70+ countries (including many African
markets) across ALL sectors, so it is a strong source for worldwide,
non-tech coverage. One `board` = one location string, e.g. "Nigeria",
"South Africa", "Germany"; use "all" for no location filter.

The API key is READ FROM THE ENVIRONMENT, never hard-coded:
    JOOBLE_API_KEY
Get it free at https://jooble.org/api/about. If it is missing, the
connector raises a clear error (logged as a normal fetch failure).

## keka

- **Module:** `jobmesh/connectors/keka.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `keka:` in `config/companies.yaml`)

Keka connector — public careers JSON API (India's leading SMB HR suite).

Keka hosts each customer at ``{sub}.keka.com/careers`` and serves the full
job list from a keyless JSON endpoint the embed widget calls:

    GET https://{host}/careers/api/embedjobs/default/active/{orgId}
    -> [ {id, title, description, departmentName, jobLocations:[{name,state,
          countryName,countryCode}], jobType, experience, jobNumber,
          salaryRange, publishedOn, skillNames}, ... ]

Job detail pages live at ``/careers/jobdetails/{id}``. robots.txt is
``Disallow: /`` with an explicit ``Allow: /careers/``, so the widget's
``/careers/api/...`` route is permitted. ``board`` is "host|orgId|Company"
(e.g. "hr.keka.com|<guid>|Keka"); jobType is an opaque integer enum, so we
leave employment_type unset rather than guess. No key, no CSRF.

## kula

- **Module:** `jobmesh/connectors/kula.py`
- **Covers:** Kula.ai
- **Boards configured:** 12 (key `kula:` in `config/companies.yaml`)

Kula.ai connector — official public RSS feed per company.

Kula's job list is a SPA served from the robots-disallowed /api/ route, but
every Kula career site also publishes an official RSS feed that robots.txt
explicitly permits (``Allow: /``, only ``/api/`` and ``/*/portal`` are
disallowed):

    https://careers.kula.ai/{slug}/feed      ->  application/rss+xml

Each <item> carries namespaced ``job:`` fields:
    <title>...</title>
    <link>https://careers.kula.ai/{slug}/{id}/apply</link>
    <pubDate>...</pubDate>
    <category>...</category>
    <job:employmentType>FULL_TIME</job:employmentType>
    <job:workplace>OFFICE|REMOTE|HYBRID</job:workplace>
    <job:location>
  City, Country
  <flags>
</job:location>

So this is the shared "official RSS feed" recipe, no token, no DOM scraping.
The feed carries no company name, so ``board`` is "slug|Company"
(e.g. "rocketlane|Rocketlane"); with no "|", the slug is used.

## lever

- **Module:** `jobmesh/connectors/lever.py`
- **Covers:** Lever.co
- **Boards configured:** 265 (key `lever:` in `config/companies.yaml`)

Lever connector.

Reads the public Lever postings API:
    https://api.lever.co/v0/postings/{site}?mode=json

No API key. Returns a JSON array of postings; descriptions already come
as plain text (`descriptionPlain`). An unknown site returns 404, which
surfaces as a fetch failure (so the pipeline won't close that board).

## manatal

- **Module:** `jobmesh/connectors/manatal.py`
- **Covers:** Manatal
- **Boards configured:** 2 (key `manatal:` in `config/companies.yaml`)

Manatal connector — public, keyless career-page API.

Manatal (manatal.com) hosts each customer's career page at
``careers-page.com/{tenant}``; the page's front end reads a public,
unauthenticated DRF API:

    GET https://www.careers-page.com/api/v1.0/c/{tenant}/jobs/?page_size=50&page=N
    -> {count, next, previous, results: [...]}

The server caps the page at 20, so we page through using ``count``/``next``.
Each job carries the full HTML description. A board is the tenant slug
(e.g. "manatal"). careers-page.com has no robots.txt (crawling allowed).

## minajobs

- **Module:** `jobmesh/connectors/minajobs.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `minajobs:` in `config/companies.yaml`)

MinaJobs connector — Cameroon job board (SimpleJobScript engine).

MinaJobs (cm.minajobs.net) is the largest general job board in Cameroon.
Every opening is server-rendered at ``/emplois/{slug}-{id}`` and carries a
clean schema.org ``JobPosting`` JSON-LD block (title, description,
datePosted, validThrough, employmentType, hiringOrganization, and a full
PostalAddress with addressLocality / addressRegion / addressCountry=CM).

We paginate the public listing ``/emplois?page=N`` to collect job URLs,
then fetch each detail page and reuse the shared JSON-LD parser. No key,
no cookie, no CSRF.

robots.txt (User-agent: *) disallows only /_lib, /_tpl, /_tools, /_config,
/js, /uploads and /admin — the /emplois listing and detail pages are
permitted. A board is the host (default "cm.minajobs.net").

## mpsv

- **Module:** `jobmesh/connectors/mpsv.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `mpsv:` in `config/companies.yaml`)

Czech Labour Office (Úřad práce ČR) connector — open data of job vacancies.

The Czech Ministry of Labour and Social Affairs publishes every vacancy
reported to the Labour Office as official open data, refreshed daily:

    https://data.mpsv.cz/od/soubory/volna-mista/volna-mista.json.gz

Municipality names come from the ministry's own code list
(``.../ciselniky/obce.json``). Only vacancies flagged for publication are
indexed, and no contact person's name or phone is stored. The file is read
as a stream, one vacancy at a time, so memory stays small. robots.txt allows
everything. ``board`` is ignored; use "all".

## mycareersfuture

- **Module:** `jobmesh/connectors/mycareersfuture.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `mycareersfuture:` in `config/companies.yaml`)

MyCareersFuture connector — Singapore's national jobs portal (public API).

The Singapore government's MyCareersFuture portal exposes a keyless public JSON
API (no auth), like the Bundesagentur/JobTech national portals:

    GET https://api.mycareersfuture.gov.sg/v2/jobs?limit=100&page=N
    -> {"results": [ {uuid, title, description, salary:{min,max,type},
                      postedCompany:{name}, address:{...,isOverseas,overseasCountry},
                      employmentTypes:[{employmentType}], positionLevels:[{position}],
                      metadata:{jobDetailsUrl, originalPostingDate}}, ... ],
        "total": 81373}

robots.txt: `User-agent: * / Disallow:` (empty = allow all). Capped at a few
thousand postings so one large national portal does not dominate the index.
``board`` is unused (single portal); default "mycareersfuture.gov.sg".

## nav

- **Module:** `jobmesh/connectors/nav.py`
- **Covers:** —
- **Boards configured:** 0 (key `nav:` in `config/companies.yaml`)

NAV Arbeidsplassen connector — Norway's public job-vacancy feed.

NAV (the Norwegian Labour and Welfare Administration) publishes an official
JSON-feed of job vacancies for arbeidsplassen.no, covering most publicly
advertised Norwegian vacancies. Its API terms (arbeidsplassen.nav.no/vilkar-api)
explicitly grant the right to republish and show the ads ("Konsumenter av
APIet har rett til å republisere og vise mottekne jobbannonsar"), free, with
one duty: drop ads once they turn INACTIVE.

    GET https://pam-stilling-feed.nav.no/api/v1/feed?last=true
        Authorization: Bearer <token>
    -> { items: [ { id, url, title, date_modified,
                    _feed_entry: { uuid, status, title, businessName,
                                   municipal, sistEndret } } ], next_url, ... }

Each item's ``_feed_entry`` already carries the fields we index, so no N+1
detail call is needed. robots.txt on the API host is 404 (nothing disallowed).

Credentials (free, no employer account):
    NAV_TOKEN   — a stable private token (email nav.team.arbeidsplassen@nav.no,
                  accept the terms). If unset, the connector falls back to NAV's
                  public experimentation token at /api/publicToken (fine for a
                  demo; use the private token in production).
``board`` is ignored; use "all".

## navno

- **Module:** `jobmesh/connectors/navno.py`
- **Covers:** —
- **Boards configured:** 0 (key `navno:` in `config/companies.yaml`)

NAV (arbeidsplassen.no) connector — Norway's public job board.

Norway's Labour and Welfare Administration (NAV) publishes its public job
board through an open feed — no key. Covers ALL sectors across Norway.

    GET https://arbeidsplassen.nav.no/public-feed/api/v1/ads?size=100&page=0

`board` is ignored; use "all".
Docs: https://github.com/navikt/pam-public-feed

## niceboard

- **Module:** `jobmesh/connectors/niceboard.py`
- **Covers:** Niceboard
- **Boards configured:** 16 (key `niceboard:` in `config/companies.yaml`)

Niceboard connector — public, keyless job-board read API.

Niceboard (niceboard.co) is modern white-label job-board software used by
hundreds of communities, associations and niche boards. Every hosted board
exposes a public, unauthenticated read API that its own frontend calls:

    GET https://{board}.niceboard.co/api/jobs?...&limit=100&page=N&sortby=newest
    -> {"jobs": [ ... ], "count": <total> }

A board is the subdomain slug (e.g. "unitedwayjobbank"). The response is
rich: title, company, location, HTML description, salary, job type, remote
flags and dates. We paginate with ``count`` and build the canonical job URL
as ``/job/{uid}``.

## nodex

- **Module:** `jobmesh/connectors/nodex.py`
- **Covers:** Nodex
- **Boards configured:** 1 (key `nodex:` in `config/companies.yaml`)

Nodex connector — job boards built on the Nodex / fabricjobs platform.

Nodex (fabricjobs) powers SEO-first niche job boards (e.g. work.healthcare).
Every posting page carries a schema.org JobPosting block and the site publishes
a public `sitemap.xml` of job URLs (`/job/{slug}`). Like `jobiqo`/`phenom`, we
read the sitemap and parse per-posting JSON-LD — keyless, no headless.

robots.txt on these boards allows `/job/*` and `/sitemap.xml`; only the
query-string search routes (`/find-jobs?*`) are disallowed, which we never use.
A `board` is the full site host (e.g. "www.work.healthcare").

## oracle

- **Module:** `jobmesh/connectors/oracle.py`
- **Covers:** Oracle Recruiting
- **Boards configured:** 312 (key `oracle:` in `config/companies.yaml`)

Oracle Recruiting Cloud connector (enterprise ATS).

Oracle's HCM "Candidate Experience" API is public and keyless. Many large,
often non-tech employers run on it (hospitality, retail, banking,
healthcare). Jobs for one career site:

    GET https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions
        ?onlyData=true&expand=requisitionList.secondaryLocations
        &finder=findReqs;siteNumber={site},limit=200,offset=0,sortBy=POSTING_DATES_DESC

A board packs the host and the site code (and an optional company label):

    ejwl.fa.us2.oraclecloud.com:CX              # Marriott
    ejwl.fa.us2.oraclecloud.com:CX:Marriott

The response nests jobs under items[].requisitionList, with TotalJobsCount
for pagination. Field names vary a little between tenants, so the mapping
reads each field from a few likely names.

## pageup

- **Module:** `jobmesh/connectors/pageup.py`
- **Covers:** PageUp
- **Boards configured:** 17 (key `pageup:` in `config/companies.yaml`)

PageUp connector — public per-client RSS job feed.

PageUp People hosts each customer on ``careers.pageuppeople.com/{clientId}/``
and publishes a rich public RSS feed at ``/{clientId}/cw/en/rss`` (declared
``application/rss+xml``). Each <item> carries namespaced ``job:`` fields:

    <link>https://careers.pageuppeople.com/513/cw/en/job/701817</link>
    <title>...</title>
    <job:refNo>701817</job:refNo>
    <job:location>Campus|Caulfield campus</job:location>
    <job:workType>Fixed-term (Full-time)</job:workType>
    <job:applyLink>https://secure.dc2.pageuppeople.com/apply/...</job:applyLink>
    <job:category>Academic|Scholarship</job:category>
    <pubDate>Fri, 20 Nov 2026 01:30:00 Z</pubDate>

This public feed avoids the bot-challenged HTML listing entirely. The client
name is not in the feed, so ``board`` is "clientId|Company"
(e.g. "513|Monash University"); with no "|", company falls back. robots.txt
on careers.pageuppeople.com disallows only /api/, /me/ and /jobs/search.

## paycom

- **Module:** `jobmesh/connectors/paycom.py`
- **Covers:** Paycom
- **Boards configured:** 90 (key `paycom:` in `config/companies.yaml`)

Paycom connector -- public job posting pages on paycomonline.net.

Paycom's career portals are client-rendered, but each individual posting page
is served with a full schema.org ``JobPosting`` JSON-LD block at the
robots-allowed route::

    https://www.paycomonline.net/v4/ats/web.php/portal/{key}/jobs/{id}

robots.txt is ``Disallow: /`` with ``Allow: /v4/ats/web.php/portal/`` -- the
posting route is permitted under the RFC 9309 longest-match rule (our shared
robots guard applies it). There is no public listing or sitemap, so a board
carries the portal key and the known posting ids, discovered from the public
URL index::

    {key}:{id1},{id2},...

Each cycle re-reads those pages; a posting that 404s is simply absent (the
pipeline marks it closed -- a 404 never mass-closes a board). New postings are
picked up when the discovered id set is refreshed.

## paycor

- **Module:** `jobmesh/connectors/paycor.py`
- **Covers:** —
- **Boards configured:** 0 (key `paycor:` in `config/companies.yaml`)

Paycor connector — public per-client ATOM job feed (Paycor Recruiting, ex-Newton).

Paycor Recruiting (formerly Newton Software, now part of Paychex) lets each
customer publish its open jobs as a public ATOM feed, documented by Paycor for
the "Use an iFrame and ATOM Feed" careers-page option. There is no central
feed: each employer has its own, identified by its ``clientId``. Each <entry>
carries standard ATOM fields plus ``newton:`` namespaced fields:

    <entry>
      <title>Warehouse Associate</title>
      <link href="https://recruitingbypaycor.com/career/JobIntroduction.action?clientId=...&amp;id=..."/>
      <id>8a7883d0...</id>
      <updated>2026-11-20T14:02:11Z</updated>
      <summary type="html">&lt;p&gt;...&lt;/p&gt;</summary>
      <newton:jobid>WH-102</newton:jobid>
      <newton:department>Operations</newton:department>
      <newton:location>Cincinnati</newton:location>
      <newton:state>OH</newton:state>
      <newton:country>United States</newton:country>
    </entry>

``board`` is "clientId|Company" (the company name is not in the feed). The
feed URL is read from the employer's public careers page when it declares one
(``<link rel="alternate" type="application/atom+xml">``), otherwise the
documented hosts are tried in order. robots.txt is honoured on every host;
no key, no cookie, no session token is used. Every job links back to the
employer's own posting.

## paylocity

- **Module:** `jobmesh/connectors/paylocity.py`
- **Covers:** Paylocity
- **Boards configured:** 66 (key `paylocity:` in `config/companies.yaml`)

Paylocity connector — public, keyless recruiting boards.

Every Paylocity recruiting customer runs a public careers board at a
predictable URL:

    https://recruiting.paylocity.com/Recruiting/Jobs/All/{companyId}

where ``companyId`` is the board's GUID. The page is server-rendered and
embeds the complete job list as JSON in a ``window.pageData = {...};``
assignment — one GET returns every open posting (title, location,
department, published date, remote flag), with no key and no login.

A ``board`` is the company GUID (e.g. "0005a0af-b8ae-4a24-9ae3-458109fffbda").
Individual postings live at ``/Recruiting/Jobs/Details/{JobId}`` and the
apply page at ``/Recruiting/Jobs/Apply/{JobId}`` — links we store but never
fetch. robots.txt on recruiting.paylocity.com is 404 (no restriction); every
request still passes the shared robots guard with an honest User-Agent.

## personio

- **Module:** `jobmesh/connectors/personio.py`
- **Covers:** Personio
- **Boards configured:** 796 (key `personio:` in `config/companies.yaml`)

Personio connector (ATS, strong in Germany/DACH).

Reads the public Personio careers XML feed (no key):
    https://{company}.jobs.personio.de/xml

Root element is <workzag-jobs> with repeated <position> elements. The job
description is split across <jobDescriptions>/<jobDescription> blocks.

## phenom

- **Module:** `jobmesh/connectors/phenom.py`
- **Covers:** Phenom People
- **Boards configured:** 2 (key `phenom:` in `config/companies.yaml`)

Phenom connector — Phenom People career sites (on the employer's own domain).

Phenom builds career sites for Google Jobs, so every posting carries a schema.org
JobPosting block and the site publishes a public `sitemap.xml` (sometimes an
index of sub-sitemaps) listing job URLs (`.../job/{id}/{slug}`). We read the
sitemap and parse per-posting JSON-LD — keyless, no headless. A `board` is the
full career-site host (e.g. "careers.freedommortgage.com").

## pinpoint

- **Module:** `jobmesh/connectors/pinpoint.py`
- **Covers:** Pinpoint
- **Boards configured:** 106 (key `pinpoint:` in `config/companies.yaml`)

Pinpoint connector (ATS).

Reads the public Pinpoint postings feed (no key):
    https://{company}.pinpointhq.com/postings.json

The feed is JSON:API-shaped ({"data": [{"id", "attributes": {...}}]}). The
exact attribute names aren't publicly documented, so the mapping reads
defensively: an unexpected shape yields no jobs rather than bad data.

## polymer

- **Module:** `jobmesh/connectors/polymer.py`
- **Covers:** Polymer
- **Boards configured:** 3 (key `polymer:` in `config/companies.yaml`)

Polymer connector — public, keyless jobs API.

Polymer (api.polymer.co) is a lightweight ATS for early-stage startups.
Its public API returns one organization's published jobs, no auth:
    GET https://api.polymer.co/v1/hire/organizations/{slug}/jobs

A board is the organization slug (e.g. "prospera"). The list endpoint
carries no description; title/company/location/url/type/date are mapped.

## pythonjobs

- **Module:** `jobmesh/connectors/pythonjobs.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `pythonjobs:` in `config/companies.yaml`)

Python.org Jobs connector (niche job board — Python roles).

Reads the official Python Job Board RSS feed (no key):
    https://www.python.org/jobs/feed/rss/

Item titles are of the form "Job Title: Company" (occasionally
"Job Title, Company"). The `board` argument is ignored; use "all".

## recooty

- **Module:** `jobmesh/connectors/recooty.py`
- **Covers:** Recooty
- **Boards configured:** 1 (key `recooty:` in `config/companies.yaml`)

Recooty connector — platform-wide sitemap + schema.org JSON-LD.

Recooty (jobs.recooty.com) hosts many employers' career pages on one
domain. Its single public sitemap lists every live job across the whole
platform, and each job page carries a schema.org JobPosting JSON-LD
block. One connector therefore covers all Recooty tenants with no
per-tenant discovery.

    GET https://jobs.recooty.com/sitemap.xml      -> every job URL
    GET https://jobs.recooty.com/{tenant}/{slug}  -> JobPosting JSON-LD

Board token is "all" (the platform root). Tunables:
    RECOOTY_MAX_JOBS  (default 2000)   RECOOTY_WORKERS (default 8)

## recruitcrm

- **Module:** `jobmesh/connectors/recruitcrm.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `recruitcrm:` in `config/companies.yaml`)

Recruit CRM connector — public agency jobs page API (keyless).

Recruit CRM hosted jobs pages live at ``recruitcrm.io/jobs/{account}`` and are
fed by a keyless public API on a companion host::

    POST https://albatross.recruitcrm.io/v1/external-pages/jobs-by-account/get?account={account}
         {}
    -> {"data": {"jobs": [
          {"slug": "...", "srno": "255", "name": "Procurement Engineer",
           "companyname": "", "showcompany": 0, "city": "Mumbai",
           "locality": "Andheri East", "jdtext": "<p>...</p>"}, ...]}}

robots.txt on recruitcrm.io: the ``User-agent: *`` group is ``Allow: /`` (the
per-path Disallow entries apply only to named search/AI crawlers). The apply
link for each posting is ``recruitcrm.io/apply/{slug}``.

A ``board`` is the agency account name, e.g. "Intver_Global".

## recruitee

- **Module:** `jobmesh/connectors/recruitee.py`
- **Covers:** Recruitee
- **Boards configured:** 704 (key `recruitee:` in `config/companies.yaml`)

Recruitee connector.

Reads the public Recruitee careers API:
    https://{company}.recruitee.com/api/offers/

No API key. Response is {"offers": [...]}, with the HTML description
included directly in the list response.

## reed

- **Module:** `jobmesh/connectors/reed.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `reed:` in `config/companies.yaml`)

Reed.co.uk connector — UK's largest job board (public API, free key).

Reed exposes an official public Jobseeker API. Free API key (self-service at
https://www.reed.co.uk/developers/jobseeker). Covers ALL sectors across the UK.

    GET https://www.reed.co.uk/api/1.0/search?resultsToTake=100&resultsToSkip=0
    Auth: HTTP Basic — username = API key, password = empty.

The API key is READ FROM THE ENVIRONMENT, never hard-coded:
    REED_API_KEY
`board` is ignored; use "all".
Docs: https://www.reed.co.uk/developers/jobseeker

## reliefweb

- **Module:** `jobmesh/connectors/reliefweb.py`
- **Covers:** bonus source
- **Boards configured:** 2 (key `reliefweb:` in `config/companies.yaml`)

ReliefWeb connector (UN humanitarian / NGO jobs, worldwide).

ReliefWeb (run by UN OCHA) exposes an official, public, keyless API. It
lists humanitarian and development jobs from thousands of NGOs and
agencies, with a very strong presence across Africa and the Global South —
mostly non-tech roles (programme, logistics, health, WASH, finance, M&E).

    GET https://api.reliefweb.int/v1/jobs
        ?appname=jobmesh&profile=full
        &limit=100&offset=0&sort[]=date.created:desc

`appname` is just a courtesy identifier (not a secret). `board` is
"all" for worldwide, or a country name (e.g. "Cameroon") to pull only that
country's jobs via the official country filter.

Docs: https://apidoc.reliefweb.int/

## remoteok

- **Module:** `jobmesh/connectors/remoteok.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `remoteok:` in `config/companies.yaml`)

Remote OK connector (job board).

Reads the public Remote OK API (no key):
    https://remoteok.com/api

Returns a JSON array whose first element is a legal/disclaimer object; the
rest are jobs. Every posting is remote. The `board` argument is ignored;
use "all" in config.

## remotive

- **Module:** `jobmesh/connectors/remotive.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `remotive:` in `config/companies.yaml`)

Remotive connector (job board).

Reads the public Remotive API (no key):
    https://remotive.com/api/remote-jobs

Returns {"jobs": [...]} in a single response. Remotive lists remote roles,
so every posting is marked remote. The `board` argument is ignored (a job
board has no per-company board); use "all" in config.

## rippling

- **Module:** `jobmesh/connectors/rippling.py`
- **Covers:** Rippling
- **Boards configured:** 27 (key `rippling:` in `config/companies.yaml`)

Rippling connector (ATS).

Reads the public, keyless Rippling job-board API:
    GET https://api.rippling.com/platform/api/ats/v1/board/{board}/jobs

`board` is the slug Rippling assigned the customer (usually the company
name in lowercase). The response is a flat JSON array of postings; a role
open in several locations appears once per location with the same `uuid`,
so we key on `uuid` (duplicates across locations collapse to one row).
Listing-level only — description, salary and date live on the posting
page.

## rival

- **Module:** `jobmesh/connectors/rival.py`
- **Covers:** Rival
- **Boards configured:** 10 (key `rival:` in `config/companies.yaml`)

Rival (SilkRoad Recruiting) connector — public career list (server-rendered).

Rival / SilkRoad career sites live at::

    https://jobs.silkroad.com/{Tenant}/{Board}

The vacancy list is rendered server-side (no JS, no key). Each card::

    <a class="sr-panel" href="/RAA/RAACareers/jobs/3248">
      <div class="sr-panel__title">AI Hub - Capability &amp; Change Lead</div>
      <div class="sr-panel__location"><span class="sr-panel__meta">Adelaide, SA</span></div>
    </a>

robots.txt disallows only /bin/, /Content/, /Scripts/, /Views/, /*/*/Ajax/ …
— the board page and /jobs/ pages are allowed. Crawl-Delay: 10.

A ``board`` is ``{Tenant}/{Board}`` exactly as it appears in the job links,
e.g. "RAA/RAACareers".

## sitemapjsonld

- **Module:** `jobmesh/connectors/sitemapjsonld.py`
- **Covers:** Paradox, Talenetic, CareerSiteCloud, eJobBoard
- **Boards configured:** 18 (key `sitemapjsonld:` in `config/companies.yaml`)

Generic sitemap + schema.org JobPosting (JSON-LD) connector.

Many employer career sites and ATS portals publish a public sitemap of
their job pages, and each job page carries a schema.org ``JobPosting``
JSON-LD block rendered server-side. This connector reads any such
sitemap (plain or gzip, a flat ``urlset`` or a ``sitemapindex``), then
pulls the ``JobPosting`` data from each listed page, reusing the shared
JSON-LD helpers (same recipe as the iCIMS connector, but not tied to one
host). It is keyless and headless, identifies itself as ``JobmeshBot``,
obeys robots.txt for that agent, and fetches at a low rate.

A board is ``"{sitemap_url}|{Company}"``::

    "https://careers.example.com/sitemap.xml|Example Corp"

The company segment is optional. When present it pins the employer name
— career-site sitemaps are usually one company, and some job pages omit
``hiringOrganization`` from their JSON-LD. Without it, the company is
read from each posting::

    "https://careers.example.com/sitemap.xml"

Tunables (environment variables):
    SITEMAP_MAX_JOBS   max job pages fetched per board   (default 300)
    SITEMAP_WORKERS    parallel page fetches             (default 6)

## smartjobboard

- **Module:** `jobmesh/connectors/smartjobboard.py`
- **Covers:** —
- **Boards configured:** 0 (key `smartjobboard:` in `config/companies.yaml`)

SmartJobBoard connector (sitemap -> job pages -> JSON-LD).

SmartJobBoard's public /rss feed is capped at 50 postings, but every
board publishes a full sitemap of its job pages, and each job page
carries a schema.org JobPosting JSON-LD block. This connector reads the
sitemap, then pulls JobPosting data from each job page -- unlocking the
whole board instead of the first 50.

A board is the site's base URL, e.g. "https://academiccareers.com".

Tunables (environment variables):
    SMARTJOBBOARD_MAX_JOBS   max job pages per board   (default 400)
    SMARTJOBBOARD_WORKERS    parallel page fetches     (default 8)

## smartrecruiters

- **Module:** `jobmesh/connectors/smartrecruiters.py`
- **Covers:** SmartRecruiters
- **Boards configured:** 1232 (key `smartrecruiters:` in `config/companies.yaml`)

SmartRecruiters connector.

Reads the public SmartRecruiters Posting API:
    https://api.smartrecruiters.com/v1/companies/{company}/postings

No API key. The list response is paginated ({content, totalFound, offset,
limit}). The full description lives on a per-posting detail endpoint; to
keep one board to a few requests, this connector indexes the list fields
(title, company, location, type, date, link) and leaves the description
to be enriched later.

## softgarden

- **Module:** `jobmesh/connectors/softgarden.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `softgarden:` in `config/companies.yaml`)

softgarden connector (ATS — very common in Germany/DACH).

Reads the public softgarden career feed (no key):
    https://{board}.career.softgarden.de/jobs.feed.json

`board` is the employer's softgarden career slug (e.g. "home24",
"goldbeck"). The feed's exact field names vary between employers (some
emit schema.org JobPosting objects), so the mapping reads each field from
a few likely names and degrades gracefully.

## successfactors

- **Module:** `jobmesh/connectors/successfactors.py`
- **Covers:** SAP SuccessFactors
- **Boards configured:** 174 (key `successfactors:` in `config/companies.yaml`)

SAP SuccessFactors connector — Career Site Builder (CSB) sites.

SuccessFactors CSB (formerly jobs2web) powers many large employers' career
sites (Boehringer Ingelheim, BASF, E.ON, Fraunhofer, ...). We never touch
the token-gated search API: instead we use the public, robots-permitted
surface each CSB site exposes for Google for Jobs —

  * ``/sitemap.xml`` lists every ``/job/{slug}/{id}/`` detail page, and
  * each detail page server-renders schema.org **microdata** (itemprop):
    datePosted, addressLocality/Region/Country, hiringOrganization,
    title/description — plus clean og:title / og:description.

So this is the shared "sitemap + schema.org JobPosting" recipe, in its
microdata form, with no session token and no DOM scraping. robots.txt on
CSB sites disallows only utility paths (/services/, /applybutton/, ...),
not /job/ or the sitemap. ``board`` is "host|Company"
(e.g. "jobs.boehringer-ingelheim.com|Boehringer Ingelheim").

## taiwanjobs

- **Module:** `jobmesh/connectors/taiwanjobs.py`
- **Covers:** bonus source
- **Boards configured:** 7 (key `taiwanjobs:` in `config/companies.yaml`)

Taiwan Jobs connector — Ministry of Labor public job webservice.

Taiwan's public employment service (taiwanjobs.gov.tw) exposes a keyless XML
webservice, published under the Open Government Data License 1.0:

    GET https://free.taiwanjobs.gov.tw/webservice_taipei/Webservice.ashx
        ?zipno={postalCode}&count=1000
    -> <DataList><Data>
         <OCCU_DESC（職務名稱）>title</OCCU_DESC（職務名稱）>
         <COMPNAME（公司名稱）>company</COMPNAME（公司名稱）>
         <CITYNAME（工作地點）>location</CITYNAME（工作地點）>
         <WK_TYPE（職務性質）>全職</WK_TYPE（職務性質）>
         <TRANDATE（職缺更新日期）>20261118</TRANDATE（職缺更新日期）>
         <URL_QUERY（職缺資料URL）>https://job.taiwanjobs.gov.tw/...HIRE_ID=...</URL_QUERY…>
       </Data>...</DataList>

The tag names embed fullwidth Chinese parentheses, which a strict XML parser
rejects, so fields are read by regex on the tag prefix. robots.txt is absent
(404) — nothing disallowed. No key. ``board`` is a postal code (zipno), e.g.
"802" (Kaohsiung); several cities together give national coverage.

## talentlyft

- **Module:** `jobmesh/connectors/talentlyft.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `talentlyft:` in `config/companies.yaml`)

TalentLyft connector — public career sites (sitemap + per-posting JSON-LD).

TalentLyft career sites ({board}.talentlyft.com) render the listing client-side,
but each posting page is server-rendered with a schema.org JobPosting block and
the site publishes a public `sitemap.xml` of `/jobs/{slug}` URLs. Like `nodex`
and `jobiqo`, we read the sitemap and parse per-posting JSON-LD — keyless.

robots.txt allows `/` and `/jobs/*` (only /JobList, /JobsSimple, /js are
disallowed, which we never use). Generic "talent pool / general application"
entries are skipped. A `board` is the full host, e.g.
"riverwalkertalentcareers.talentlyft.com".

## taleo

- **Module:** `jobmesh/connectors/taleo.py`
- **Covers:** Taleo
- **Boards configured:** 1 (key `taleo:` in `config/companies.yaml`)

Taleo connector — Oracle Taleo careersection public job search REST.

Taleo career sites (``{tenant}.taleo.net/careersection/{section}/jobsearch.ftl
?lang=en&portal={portal}``) render their job list through a keyless JSON
endpoint that the careersection's own front end calls:

    POST https://{tenant}.taleo.net/careersection/rest/jobboard/searchjobs
         ?lang=en&portal={portal}
         {... "pageNo": N}
    -> {"requisitionList": [
          {"jobId": "...", "contestNo": "...",
           "column": ["<title>", "["Country-State-City"]", "<date>"],
           "linkedColumn": 0, "locationsColumns": [1]}, ...]}

No login or API key — just the anonymous session cookie set by a GET to the
careersection. 25 rows per page; paginate ``pageNo`` until a short/empty page.
Detail URL: /careersection/{section}/jobdetail.ftl?job={contestNo}

A ``board`` is ``{tenant}|{portal}`` (careersection defaults to "ex"), or
``{tenant}|{section}|{portal}`` when the careersection name differs.
Taleo serves no robots.txt (404) -> fail-open, nothing disallowed.

## teamtailor

- **Module:** `jobmesh/connectors/teamtailor.py`
- **Covers:** Teamtailor
- **Boards configured:** 948 (key `teamtailor:` in `config/companies.yaml`)

Teamtailor connector (ATS, popular in the Nordics/Europe).

Each company on Teamtailor exposes a public RSS feed of its open jobs:
    https://{board}.teamtailor.com/jobs.rss

`board` is the company's Teamtailor subdomain. Items carry the standard
RSS tags (title, link, description, pubDate) plus some namespaced extras
(location, department, remote). We read tags by their local name so an
unknown namespace prefix doesn't matter.

Docs: https://support.teamtailor.com (RSS feed how-to)

## themuse

- **Module:** `jobmesh/connectors/themuse.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `themuse:` in `config/companies.yaml`)

The Muse connector (job board).

Reads the public The Muse API (no key):
    https://www.themuse.com/api/public/jobs?page=N

Returns {"results": [...], "page_count": N} and is paginated; this reads a
few pages. The `board` argument is ignored; use "all" in config.

## trakstar

- **Module:** `jobmesh/connectors/trakstar.py`
- **Covers:** Trakstar
- **Boards configured:** 4 (key `trakstar:` in `config/companies.yaml`)

Trakstar Hire connector — public careers page (server-rendered, ex-Recruiterbox).

Trakstar Hire career sites live at::

    https://{sub}.hire.trakstar.com/

The openings list is rendered server-side (no JS, no key). Each card::

    <div class="js-card ... js-careers-page-job-list-item" data-href="/jobs/fk0znk2/">
      <a href="/jobs/fk0znk2/">
        <h3 class="... js-job-list-opening-name ..." title="Assistant Manager - Company Secretary"> ... </h3>
        <div class="... js-job-list-opening-loc ..." title="Mumbai"> ... </div>

robots.txt ``User-agent: *``: ``Allow: /`` (only /prepare* and
/published_jobs_list_v2* are disallowed) — the openings list is allowed.

A ``board`` is the subdomain, e.g. "bookmyshow".

## trinet

- **Module:** `jobmesh/connectors/trinet.py`
- **Covers:** TriNet
- **Boards configured:** 11 (key `trinet:` in `config/companies.yaml`)

TriNet Hire connector — public company career list (server-rendered table).

TriNet Hire career sites live at::

    https://app.trinethire.com/companies/{slug}/jobs

The job list is a server-rendered HTML table (no JS, no API key). Each row::

    <tr class="job" id="position_82">
      <td><a href="/companies/{slug}/jobs/126424-senior-accountant">Senior Accountant</a></td>
      <td class="type">Full-time</td>
      <td class="location">Hybrid or Remote</td>
    </tr>

robots.txt: the ``User-agent: *`` group is ``Allow: /`` — the per-path
``Disallow: /`` entries apply only to named AI-training crawlers (GPTBot,
ClaudeBot, CCBot, ...), not to a job-indexing bot; our robots helper checks
JobmeshBot's own user-agent, which is allowed.

A ``board`` is the full company slug, e.g. "22943-cabaletta-bio-inc".

## ultipro

- **Module:** `jobmesh/connectors/ultipro.py`
- **Covers:** UltiPro
- **Boards configured:** 164 (key `ultipro:` in `config/companies.yaml`)

UltiPro (UKG Pro Recruiting) connector -- public job posting pages.

UKG career sites live on ``recruiting.ultipro.com``, ``recruiting2.ultipro.com``
and ``recruiting.ultipro.ca``. Their robots.txt closes the search endpoints
(``Disallow: */JobBoardView``) but allows ``*/JobBoard/``, which is where each
posting page lives::

    https://{host}/{tenant}/JobBoard/{board}/OpportunityDetail?opportunityId={id}

That page is served with the posting as a JSON object (title, locations,
dates, requisition number, description and an explicit ``OpportunityIsClosed``
flag). There is no robots-permitted listing, so a board carries the posting
ids discovered from the public URL index::

    {host}:{tenant}:{board}:{id1},{id2},...

Each cycle re-reads those pages through a polite per-host limiter. A page
that loads but carries no open posting is simply absent (closed). A request
that fails is raised, so the board is logged as failed and none of its
listings are closed by mistake.

## uncareers

- **Module:** `jobmesh/connectors/uncareers.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `uncareers:` in `config/companies.yaml`)

UN Careers connector — United Nations official job RSS feed (Inspira).

The UN publishes every opening in a public, keyless RSS 2.0 feed::

    https://careers.un.org/jobfeed

Each <item> carries the title and link; the <description> holds structured
fields as "Key : Value <br>" (Job ID, Level, Job Network, Job Family,
Department/Office, Duty Station). We parse those to recover a real location
(Duty Station), the numeric Job ID, the department and the level.

careers.un.org serves no robots.txt (the path redirects to the home page),
so access is allowed by convention. A ``board`` is the feed host, default
"careers.un.org".

## usajobs

- **Module:** `jobmesh/connectors/usajobs.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `usajobs:` in `config/companies.yaml`)

USAJobs connector (job board, free API key).

Reads the official US federal government job API:
    https://data.usajobs.gov/api/search

USAJobs lists United States federal openings across ALL sectors —
nursing and healthcare, administration, logistics, law enforcement,
engineering, finance, trades — so it is a strong NON-TECH, public-sector
source. One `board` = an optional keyword; use "all" for everything.

Credentials are READ FROM THE ENVIRONMENT, never hard-coded:
    USAJOBS_EMAIL     (the email you registered with)
    USAJOBS_API_KEY   (the Authorization-Key they email you)
Get them free at https://developer.usajobs.gov/APIRequest. If missing,
the connector raises a clear error (logged as a normal fetch failure).

## vantaa

- **Module:** `jobmesh/connectors/vantaa.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `vantaa:` in `config/companies.yaml`)

Vantaa connector — the City of Vantaa (Finland) open jobs API.

The City of Vantaa publishes its open positions as a keyless JSON array on
its public GIS open-data host (robots.txt absent / 404, nothing disallowed):

    GET https://gis.vantaa.fi/rest/tyopaikat/v1/kaikki
    -> [ {id, organisaatio, ammattiala, tyotehtava, tyoavain, osoite,
          haku_paattyy_pvm, x, y, linkki}, ... ]

``tyotehtava`` is the role title, ``linkki`` the apply URL (carrying a stable
``jid``), ``osoite`` the address, ``ammattiala`` the occupation field. No key.
``board`` is ignored; use "all".

## werecruit

- **Module:** `jobmesh/connectors/werecruit.py`
- **Covers:** WeRecruit
- **Boards configured:** 2 (key `werecruit:` in `config/companies.yaml`)

WeRecruit connector — public recruitment space (embedded JSON in server HTML).

WeRecruit career spaces live at::

    https://careers.werecruit.io/en/{account}

Each offer is an embedded JSON object in the server-rendered page, keyed off
its public URL::

    "Url":"https://careers.werecruit.io/en/atlantis/offers/{slug}-{id}",
    ... "TitleTranslated":"Compositor - Mid/Senior level F/M",
    "TimeTranslated":"Full time", "DepartmentId":"38---santa-cruz-de-tenerife"

robots.txt is ``User-agent: * / Allow: /`` — everything allowed. The numeric
``-{id}`` suffix distinguishes real offers from the "spontaneous application"
entry (hex id), which is skipped.

A ``board`` is the account slug, e.g. "atlantis".

## weworkremotely

- **Module:** `jobmesh/connectors/weworkremotely.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `weworkremotely:` in `config/companies.yaml`)

We Work Remotely connector (job board, remote).

Reads the public We Work Remotely RSS feed (no key):
    https://weworkremotely.com/remote-jobs.rss

RSS <item>s have a title of the form "Company: Position". The `board`
argument is ignored; use "all" in config.

## workable

- **Module:** `jobmesh/connectors/workable.py`
- **Covers:** Workable
- **Boards configured:** 307 (key `workable:` in `config/companies.yaml`)

Workable connector.

Reads the public Workable careers widget API:
    https://apply.workable.com/api/v1/widget/accounts/{slug}?details=true

No API key. Response is {"name": <company>, "jobs": [...]}. `details=true`
includes each job's description in the list response.

## workday

- **Module:** `jobmesh/connectors/workday.py`
- **Covers:** Workday
- **Boards configured:** 2249 (key `workday:` in `config/companies.yaml`)

Workday connector (enterprise ATS).

Workday powers the careers sites of many large companies (NVIDIA,
Salesforce, and thousands more). Each site exposes an undocumented but
public, no-auth JSON endpoint — the "CXS" API — used by the careers page
itself:

    POST https://{tenant}.wd{N}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs
    body: {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": ""}

A Workday board has three parts — the tenant, the datacenter shard
(wd1, wd3, wd5, wd12, ...), and the career-site id — so the config token
packs them together, with an optional display name:

    tenant:wd5:NVIDIAExternalCareerSite
    tenant:wd5:NVIDIAExternalCareerSite:NVIDIA   # 4th part = company label

The list response pages 20 at a time (larger limits return an empty page),
so we walk `offset` up to `total`. We index at the listing level (title,
location, link, req id) and skip the per-job detail request, which would
mean one extra HTTP call per posting.

The CXS API often returns an empty / non-JSON body when the request looks
unlike the careers page's own fetch (missing Origin/Referer) or when a
burst of requests trips bot-protection. So we send the same headers the
page sends and retry a few times on an empty/non-JSON response before
giving up, so a transient block is ridden out rather than logged as a
parse error.

## workingnomads

- **Module:** `jobmesh/connectors/workingnomads.py`
- **Covers:** bonus source
- **Boards configured:** 1 (key `workingnomads:` in `config/companies.yaml`)

Working Nomads connector (job board, remote).

Reads the public Working Nomads feed (no key):
    https://www.workingnomads.com/api/exposed_jobs/

Returns a JSON array of remote jobs. The `board` argument is ignored; use
"all" in config.

## zohorecruit

- **Module:** `jobmesh/connectors/zohorecruit.py`
- **Covers:** Zoho Recruit
- **Boards configured:** 54 (key `zohorecruit:` in `config/companies.yaml`)

Zoho Recruit connector — public, server-rendered career sites.

Zoho Recruit hosts each customer's career site at
``{tenant}.zohorecruit.com/jobs/Careers``. The listing is a JS app, but the
server HTML embeds every published job as an HTML-entity-encoded JSON object
(fields ``Posting_Title``, ``City``/``State``/``Country``, ``Remote_Job``,
``Job_Type``, ``Industry``, ``Job_Description``, ``Date_Opened``, ``id`` …),
so a plain request returns the full data -- no API key, no CSRF.

Zoho's robots.txt is ``Disallow: /`` with an explicit ``Allow: /jobs/*``,
so ``/jobs/Careers`` is permitted; our shared robots guard enforces that.
A board is the tenant slug (e.g. "thehireboost").

