# Security notes

A short review of how Jobmesh handles data, secrets and untrusted input, for
whoever operates or takes over the service. Every point below is backed by the
code it names.

## Data collected

- **Only public job postings** that their publisher exposes without a login,
  read from sources whose `robots.txt` allows it (`jobmesh/robots.py`). No
  account, cookie wall, captcha, firewall or token is bypassed; no proxy and no
  browser impersonation are used. The crawler identifies itself as
  `JobmeshBot/1.0 (+https://jobmesh.world)`.
- **No personal contact data is stored** from postings where a source exposes
  it (e.g. the Czech and Polish public portals: contact names, phone numbers and
  e-mails are deliberately not mapped — see `connectors/mpsv.py`,
  `connectors/cbop.py`).
- The only user-submitted data is optional **feedback** (message ≤ 2,000 chars,
  name ≤ 80 chars, validated by Pydantic in `jobmesh/api.py`) and **career-page
  URLs** submitted on `/add`.

## Secrets

- No secret is committed. `.gitignore` excludes local databases and virtual
  environments; secrets live only in the host's environment variables
  (listed in `HANDOFF.md`).
- **Premium API keys are stateless and signed** with HMAC-SHA256 using
  `SECRET_KEY` (`jobmesh/pro.py`). The signature is checked with
  `hmac.compare_digest` (constant time) and each key carries an expiry. Nothing
  is stored server-side, so a database leak exposes no key. Rotating
  `SECRET_KEY` revokes every key at once. The server refuses to sign keys if
  `SECRET_KEY` is unset.

## Untrusted input

- **SQL:** every user value reaches SQLite as a bound parameter. The few
  f-strings in `jobmesh/storage.py` only interpolate column names from fixed
  in-code lists, never request data. Full-text queries quote each term before
  it reaches the FTS5 `MATCH` expression (`storage._fts_match`).
- **`/add` (submit a career page):** the URL is limited to 500 characters and
  must match a known hiring-platform host pattern (`jobmesh/addsource.py`,
  `detect`) before anything is fetched, so the endpoint cannot be used to make
  the server request arbitrary or internal addresses. Additions are limited to
  10 per hour per client, the fetch has a timeout, and the total number of
  user-added sources is capped.
- **Request sizes:** search results are capped per request (50 without a key,
  1,000 with one) and exports are paginated.

## Abuse and availability

- **Rate limiting** on the API (`/jobs`, `/export`, `/changes`, `/companies`,
  `/suggest`, `/facets`, `/geo`, `/mcp`): 240 requests/minute per client without
  a key, 2,400 with a Premium key; over the limit the API answers HTTP 429
  (`RATE_LIMIT_*` settings in `jobmesh/api.py`).
- **Bounded queries:** search, count and facet queries run under a time budget
  (SQLite progress handler). A very broad filter degrades to a capped count or
  a listing in index order instead of tying up a worker.
- **Ingestion is isolated from serving:** it runs in a background thread with
  per-platform time budgets and adaptive per-host pacing
  (`jobmesh/pipeline.py`, `jobmesh/ratelimit.py`). A failing source is logged as
  a fetch failure and never closes postings.
- **Health check** (`/health`) is async and does no database work, so the host
  can tell the service is alive even during a heavy ingest.

## Dependencies and supply chain

- Python dependencies are declared in `requirements.txt` (minimum versions); the web page loads its
  libraries from `jobmesh/web/vendor/` (no CDN at runtime).
- CI (`.github/workflows/tests.yml`) runs the offline test suite on every push.

## Reporting

Security issues: contact@jobmesh.world.
