# Jobmesh — reviewer guide

A short path through every completion criterion, with a live link to check
each one and the place in the code that implements it. Live service:
**https://jobmesh.world** · status page: **https://jobmesh.world/status**.

| # | Criterion | Check it live | Where it lives |
|---|---|---|---|
| 1 | Coverage across the 78 platforms | [/status](https://jobmesh.world/status) · [/sources](https://jobmesh.world/sources) (JSON) · [/coverage](https://jobmesh.world/coverage) | [COVERAGE.md](COVERAGE.md), `config/sources.yaml`, `jobmesh/connectors/` |
| 2 | Consistent job records | [/jobs?q=data engineer&location=Berlin](https://jobmesh.world/jobs?q=data%20engineer&location=Berlin) | `jobmesh/models.py`, `jobmesh/normalize.py` |
| 3 | Automatic updates, failures ≠ closures | [/stats](https://jobmesh.world/stats) · [/changes](https://jobmesh.world/changes) | `jobmesh/pipeline.py`, `jobmesh/storage.py` |
| 4 | Deduplication | [/jobs?q=software engineer](https://jobmesh.world/jobs?q=software%20engineer) (`group_size`, `other_source_urls`) | `jobmesh/normalize.py` (`make_dedup_key`), `jobmesh/storage.py` |
| 5 | Search interface + documented API | [Search](https://jobmesh.world) · [API page](https://jobmesh.world/api) · [OpenAPI docs](https://jobmesh.world/docs) | `jobmesh/api.py`, `jobmesh/web/` |
| 6 | Complete handoff | — | [HANDOFF.md](HANDOFF.md), [DEPLOY.md](DEPLOY.md), [docs/CONNECTORS.md](docs/CONNECTORS.md), [SECURITY.md](SECURITY.md), [README.md](README.md) |
| + | Add a career page or job board yourself | [/add](https://jobmesh.world/add) · `POST /sources/add` | `jobmesh/addsource.py`, `jobmesh/api.py` |

## 1. Coverage across the 78 platforms

- **/status** shows the required-platform checklist: each platform, its
  status, its live open jobs and when it was last read. Non-live platforms
  carry the verified reason (for example an anti-bot firewall, an
  authentication token, or a robots.txt that closes the route).
- **/coverage** shows, per platform, the open jobs, the number of employer
  boards, and the last fetch health (boards ok / failed / rate-limited), so
  "works across different employers" is visible for each one.
- [COVERAGE.md](COVERAGE.md) is the written checklist: route used per
  platform, live examples, and the documented reason for each platform that
  is not live. Bonus sources beyond the 78 are listed separately and never
  counted toward coverage.
- Every connector reads a public route only: robots.txt is honoured, every
  request identifies itself as `JobmeshBot` with a contact URL, and no
  login wall, token or anti-bot check is bypassed.

## 2. Consistent job records

Every record carries `title`, `company`, `description`, `location`,
`source_url`, `apply_url`, and, when the source provides them, `salary`,
`employment_type`, `workplace_type` / `remote` and `posted_at`. Jobmesh adds
`first_seen`, `last_checked`, `last_changed`, `is_open` and `country`.
One record in full: `GET /jobs/{uid}`, or `GET /jobs/by-url?url=…` from a
posting link.

## 3. Automatic updates

- A background refresh runs every 4 hours (`INGEST_INTERVAL_HOURS`). The
  largest platforms are read in rotating shards, and throttled hosts run last
  inside their own time budget, so one slow platform never delays the rest.
- **/stats** reports the last refresh, its duration, the sources that failed,
  and **freshness**: the share of open postings re-checked at their source in
  the last 24 hours, 72 hours and 7 days.
- Closures are detected per board, and **only after a successful read**: a
  failed request is logged in `fetch_log` as a failure (see `/coverage`) and
  never closes a listing. Tests: `tests/test_pipeline.py`,
  `tests/test_storage.py`, `tests/test_ratelimit.py`.
- **/changes?since=…** is an incremental feed of new, changed and closed
  postings.

## 4. Deduplication

The same opening seen on several sources gets the same `dedup_key`
(normalised title + company + location). Search returns one result per
group, with `group_size` and every other source link in `other_source_urls`;
the underlying records stay separate, so distinct roles are never merged
away. `include_closed=true` and `GET /jobs/{uid}` expose each record.

## 5. Search and API

- Search page: https://jobmesh.world (keyword, company, location, country,
  remote, contract type, level, salary, recency).
- API: `GET /jobs` with `q` (or `keyword`), `company`, `location`,
  `country`, `platform`, `workplace_type`, `employment_type`, `level`,
  `posted_after`, `seen_within`, `has_salary`, `include_closed`, and
  pagination with `limit` / `offset` (`total` and `has_more` in every
  response). Also `/companies`, `/facets`, `/filter-values`, `/suggest`,
  `/changes`, CSV / JSON / NDJSON exports, and an MCP endpoint for agents.
- Reference: https://jobmesh.world/api and https://jobmesh.world/docs.

## 6. Handoff

[HANDOFF.md](HANDOFF.md) covers the stack, deployment (Render web service +
persistent disk), backups and restore, operating costs, external services and
data dependencies, tunables and monitoring. [DEPLOY.md](DEPLOY.md) has the
step-by-step deployment; [README.md](README.md) the architecture and quick
start; each module in `jobmesh/connectors/` documents its route in its
docstring.

## Adding a career page

Paste a career page link at https://jobmesh.world/add (or
`POST /sources/add {"url": "https://jobs.lever.co/company"}`). Jobmesh
recognises the platform, reads the board once through the normal connector,
stores its open jobs and keeps the board in every scheduled refresh.

## Run it yourself

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q                  # 311 offline tests, under a minute, no network
python -m jobmesh.cli ingest         # build a local index
uvicorn jobmesh.api:app --reload     # http://127.0.0.1:8000
```
