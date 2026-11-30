# Jobmesh — Handoff

Everything a new team needs to run, operate and extend Jobmesh.
See also: [README.md](README.md) (architecture & quickstart) and
[COVERAGE.md](COVERAGE.md) (platform coverage checklist).

## Stack

- **Backend:** Python 3.12 · FastAPI + Uvicorn · SQLite · requests · PyYAML
- **Frontend:** one static `jobmesh/web/index.html`, no build step; libraries
  are vendored locally in `jobmesh/web/vendor/` (d3, topojson-client, pdf.js +
  worker, countries-110m.json) — **no CDN, no npm**.
- **Connectors:** 100+ connector modules; 75 of the 78 required platforms live
  plus 47 bonus sources (101 platforms with open jobs), 25,000+ configured
  employer boards and job boards
  (config in `config/companies.yaml`, registry in `config/sources.yaml`).
  Per-connector documentation: `docs/CONNECTORS.md` (generated from each
  module's docstring by `scripts/gen_connector_docs.py`). Security notes:
  `SECURITY.md`.

## Deployment

- **Host:** Render — one **Standard web service** (2 GB RAM, always on) with a **10 GB persistent disk** at `/var/data`, auto-deploys from GitHub `main`.
- **Build:** `pip install -r requirements.txt` (the index is **not** rebuilt at build; a background thread ingests at runtime onto the disk).
- **Start:** `uvicorn jobmesh.api:app --host 0.0.0.0 --port $PORT`
- **Database:** `jobmesh.db` (SQLite) lives on the **persistent disk** (`JOBMESH_DB=/var/data/jobmesh.db`), so the index **survives redeploys**; a background thread refreshes it every `INGEST_INTERVAL_HOURS` (4) with per-chunk commits.
- **Domain:** `jobmesh.world` → DNS pointed at Render.
- **Deploys:** a push to `main` redeploys automatically. Because the index sits
  on a persistent disk, Render restarts the instance in place (about 20 s of
  downtime); schema migrations run in the background after start-up, so the API
  answers immediately. Do not deploy while `/stats` shows `"ingesting": true`.
- **Backups:** Render snapshots the persistent disk automatically every day
  (restorable from the dashboard). For an off-site copy, run
  `sqlite3 /var/data/jobmesh.db ".backup /var/data/jobmesh-backup.db"` in the
  Render Shell and download it. The index can also be rebuilt from scratch
  with one ingest, since every record comes from public sources.

### Run it locally / take over
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m jobmesh.cli ingest        # build the index
uvicorn jobmesh.api:app --reload    # serve API + UI at http://127.0.0.1:8000
python -m pytest -q                 # 311 offline tests, under a minute (no network)
```
Keep the index fresh automatically: set `INGEST_INTERVAL_HOURS` (production
uses `4`) and the app re-ingests on that cadence from a background thread,
guarded by a single-host lock. The largest platforms are read in rotating
shards (Workday 1/6; Greenhouse, Ashby, SmartRecruiters, JOIN, iCIMS and
BambooHR 1/3; UltiPro, Personio, Recruitee and Teamtailor 1/2) so a cycle
stays short while every board is still refreshed at least once a day. The
slowest, throttled platforms (Workday, iCIMS) run last inside a per-cycle
time budget, so they can never hold up the rest. `/status` and the home page show the
last refresh. A fetch failure is logged, never treated as all-jobs-closed.
(An external cron / Render Cron Job works too.)
**Add a board on a supported platform** = paste its public link at
`/add` (or `POST /sources/add {"url": ...}`): the platform is recognised,
the board is read once and stored in the `user_sources` table, and every
later refresh includes it. Boards can also be listed in
`config/companies.yaml`.
**Add a platform** = one `Connector` subclass + one line in
`config/companies.yaml` (details in README).

## Operating costs

Estimated cost for a new owner to run the service, at public list prices:

| Item | What is needed | Estimated cost |
|---|---|---|
| Web service | 1 instance, 2 GB RAM, always on (Render Standard or equivalent) | ≈ $25 / month |
| Persistent disk | 10 GB for the SQLite index | ≈ $2.50 / month |
| Domain | any registrar | ≈ $1 / month |
| Data | public APIs, feeds and posting pages | $0 |
| **Total** | | **≈ $30 / month** |

> A smaller index also runs on a 512 MB instance: set `INGEST_WORKERS=2` and
> `INGEST_MAX_BOARDS` low so the ingest fits. 2 GB gives headroom for the
> full index and the search load.

## External service & data dependencies

- **Runtime services:** Render (hosting, disk snapshots), a domain registrar
  (DNS). No paid third-party data provider.
- **Data sources:** each platform's **public API or RSS/XML feed**, the
  schema.org `JobPosting` data that sites publish for search engines, or a
  public posting page. Every request identifies itself as `JobmeshBot` with a
  contact URL, follows robots.txt and is paced per host (shared hosts such as
  Workday clusters get one request at a time, with an automatic slow-down on
  HTTP 429). No login-walled data, no anti-bot bypass.
- **No key needed for the core:** the large majority of connectors
  (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Recruitee, Personio,
  Workday, BambooHR, Oracle, Rippling, Teamtailor, Eightfold, Breezy, HireHive,
  Pinpoint, and the `jobfeed` engine for SmartJobBoard / WP Job Manager) use
  **public, keyless** endpoints.
- **Optional free API keys** (set as Render environment variables) that unlock
  extra bonus sources — all free tiers, none required for core coverage:

  | Env var(s) | Source |
  |---|---|
  | `JOOBLE_API_KEY` | Jooble |
  | `REED_API_KEY` | Reed (UK) |
  | `USAJOBS_EMAIL`, `USAJOBS_API_KEY` | USAJobs (US gov) |
  | `RELIEFWEB_APPNAME` | ReliefWeb |
  | `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | Adzuna (free tier is 25 test calls — not used in production) |
  | `FRANCETRAVAIL_CLIENT_ID`, `FRANCETRAVAIL_CLIENT_SECRET` | France Travail (not currently wired) |

- **Tunables** (env vars, optional): `SMARTJOBBOARD_MAX_JOBS`,
  `SMARTJOBBOARD_WORKERS` (SmartJobBoard sitemap crawler);
  `<PLATFORM>_ROTATION_SHARDS` (rotation); `<PLATFORM>_MIN_INTERVAL` and
  `<PLATFORM>_MAX_PARALLEL_CLUSTERS` (pacing); `WORKDAY_MAX_PAGES`,
  `ORACLE_MAX_PAGES`, `ICIMS_MAX_JOBS` (caps per board);
  `WORKDAY_CYCLE_BUDGET_S`, `ICIMS_CYCLE_BUDGET_S` (time budget per cycle);
  `INGEST_WORKERS`, `INGEST_MAX_BOARDS` (concurrency, boards per platform).
- **Memory:** the index holds over a million open postings on a 2 GB
  instance. `MALLOC_ARENA_MAX=2` (set in `render.yaml`) keeps the threaded
  ingest from fragmenting memory, each chunk of boards is released as soon
  as it is stored, and descriptions are capped at 20,000 characters.

## Monitoring

- `/health` — liveness (used by Render's health check; answered on the
  event loop so a busy refresh never delays it).
- `/stats`, `/coverage`, `/sources` and `/geo` are computed once at the end
  of each refresh cycle and served from a cache, so they answer instantly on
  the full index; if a restart skips that step, they are rebuilt shortly
  after start-up.
- `/stats` — totals, last refresh, cycle duration, failed sources, rotation,
  and **freshness**: the share of open postings re-checked at their source
  within 24 h, 72 h and 7 days.
- `/coverage` — per platform: open jobs, boards, last run, boards ok / failed /
  rate-limited. `/sources` — the 78 required platforms with status and, for
  each non-live one, the documented reason. `/status` — the same, as a page.

## Where things live

| Path | What |
|---|---|
| `jobmesh/connectors/` | one module per platform (+ `base.py`, `__init__.py` registry) |
| `config/companies.yaml` | the boards/companies to index, grouped by platform |
| `jobmesh/pipeline.py` · `storage.py` | fetch → normalize → upsert → close-absent, SQLite |
| `jobmesh/api.py` · `mcp_server.py` | FastAPI service + MCP endpoint |
| `jobmesh/web/` | the single-file frontend + vendored libs |
| `scripts/test_feeds.py` | validate new SmartJobBoard / WP Job Manager feeds |
| `tests/` | offline unit tests (no network) |
