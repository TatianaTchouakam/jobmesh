"""Workday connector (enterprise ATS).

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
"""

from __future__ import annotations

import os
import re
import time

import requests

from ..models import Job, now_iso
from ..normalize import detect_remote, make_dedup_key
from ..ratelimit import get_limiter, parse_retry_after, RateLimited
from .base import Connector

# An honest, identifiable client name -- no browser impersonation.
USER_AGENT = "JobmeshBot/1.0 (+https://jobmesh.world)"
TIMEOUT = 25
# 429s tolerated per page (each followed by a cluster cool-down) before
# the board is set aside for later in the cycle.
RL_PAGE_RETRIES = int(os.getenv("WORKDAY_RL_PAGE_RETRIES", "1"))
# Wall-clock budget for one board. A board that cannot be read in time (a
# throttled cluster) is set aside instead of holding up the whole cycle.
BOARD_BUDGET_S = float(os.getenv("WORKDAY_BOARD_BUDGET_S", "240"))
PAGE = 20          # Workday caps the page size at 20.
# Up to 1,000 postings per board per run (50 pages of 20); Workday's own
# ceiling is 2,000. Tunable with WORKDAY_MAX_PAGES.
MAX_PAGES = int(os.getenv("WORKDAY_MAX_PAGES", "50"))


_REQ_ID = re.compile(r"^[A-Za-z]{0,8}[-_ ]?\d[\w.-]*$")


def _job_id(bullets: list, path: str) -> str | None:
    """The posting's requisition id.

    Most sites put it in ``bulletFields``, but not always first: some lead
    with the job type ("Permanent", "Full time"), which would merge every
    posting of the board into one. Take the first bullet that looks like an
    id (letters then digits, e.g. ``JR-71353`` or ``R0123``); otherwise fall
    back to the posting path, which is unique per job.
    """
    for b in bullets:
        if isinstance(b, str) and _REQ_ID.match(b.strip()):
            return b.strip()
    return path or None


class WorkdayConnector(Connector):
    platform = "workday"

    def __init__(self, board: str, session: requests.Session | None = None):
        super().__init__(board)
        self.tenant, self.wd, self.site, self.company = _parse_board(board)
        self._session = session or requests.Session()
        base = f"https://{self.tenant}.{self.wd}.myworkdayjobs.com"
        # Send the same headers the careers page sends; the CXS API tends to
        # return an empty body to requests without a matching Origin/Referer.
        self._session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            "Accept-Language": "en-US",
            "Content-Type": "application/json",
            "Origin": base,
            "Referer": f"{base}/en-US/{self.site}",
            "X-Requested-With": "XMLHttpRequest",
        })

    @property
    def _base(self) -> str:
        return f"https://{self.tenant}.{self.wd}.myworkdayjobs.com"

    def fetch(self) -> list[Job]:
        url = f"{self._base}/wday/cxs/{self.tenant}/{self.site}/jobs"
        at = now_iso()
        jobs: list[Job] = []
        offset = 0
        total = None
        started = time.monotonic()
        for _ in range(MAX_PAGES):
            if time.monotonic() - started > BOARD_BUDGET_S:
                # Never return a partial board (it would close real postings):
                # set the whole board aside for later instead.
                raise RateLimited("rate limited: board time budget exceeded")
            data = self._post_page(url, offset)
            batch = data.get("jobPostings") or []
            if not batch:
                break
            jobs.extend(self._to_job(j, at) for j in batch)
            offset += PAGE
            # Workday reports the real total on the first page only; later
            # pages say 0, so keep the first figure for the stop condition.
            if total is None:
                total = data.get("total") or 0
            if len(batch) < PAGE or (total and offset >= total):
                break
        return jobs

    def _post_page(self, url: str, offset: int) -> dict:
        """POST one page, retrying on an empty / non-JSON body.

        Workday sometimes answers a 200 with an empty or HTML body (bot
        protection, or a burst of requests). We back off and retry a few
        times; only then do we raise, so the pipeline logs a real failure
        instead of a confusing JSON parse error.
        """
        body = {"appliedFacets": {}, "limit": PAGE,
                "offset": offset, "searchText": ""}
        # Workday rate-limits by IP per cluster (wd1, wd3, wd5, ...). Every
        # request goes through the shared per-cluster limiter so we never
        # burst a cluster. A 429 is surfaced (not retried in place) so the
        # pipeline can set this board aside and pick it up later in the cycle.
        limiter = get_limiter("workday")
        throttled = 0
        attempt = 0
        while attempt < 3:
            with limiter.slot(self.wd):
                resp = self._session.post(url, json=body, timeout=TIMEOUT)
            if resp.status_code == 429:
                # Pause this whole cluster (at least the server's Retry-After)
                # and slow it down, then retry the same page -- so pages already
                # fetched for this board are not thrown away and re-requested.
                # After a few 429s in a row we give up on the board for now and
                # let the pipeline come back to it later in the cycle.
                limiter.penalize(self.wd, parse_retry_after(resp))
                throttled += 1
                if throttled > RL_PAGE_RETRIES:
                    raise RateLimited(retry_after=parse_retry_after(resp))
                continue
            resp.raise_for_status()
            try:
                data = resp.json()
            except ValueError:
                # empty / non-JSON body (bot-protection or transient) -> retry
                attempt += 1
                time.sleep(2.0 * attempt)
                continue
            limiter.reward(self.wd)
            return data
        raise RuntimeError(
            f"Workday returned an empty/non-JSON body after retries: {url}"
        )

    def _to_job(self, d: dict, at: str) -> Job:
        title = d.get("title") or "(untitled)"
        path = d.get("externalPath") or ""
        location = d.get("locationsText") or None
        # Human-facing careers URL for this posting.
        url = f"{self._base}/en-US/{self.site}{path}" if path else self._base
        # req id lives in bulletFields on most sites; else fall back to path.
        job_id = _job_id(d.get("bulletFields") or [], path) or title
        return Job(
            source_platform=self.platform, source_board=self.board,
            source_job_id=str(job_id),
            title=title, company=self.company, location=location,
            description=None,           # listing-level only (no detail call)
            source_url=url, apply_url=url,
            salary=None,
            employment_type=None,
            remote=detect_remote(location),
            posted_at=None,             # Workday gives a localized label, not a date
            dedup_key=make_dedup_key(title, self.company, location),
            first_seen=at, last_checked=at, is_open=True,
        )


def _parse_board(board: str):
    """Split 'tenant:wd5:site[:Company]' into its parts.

    The optional 4th segment is a friendly company name; without it we
    title-case the tenant.
    """
    parts = (board or "").split(":")
    if len(parts) < 3:
        raise ValueError(
            f"Workday board must be 'tenant:wdN:site[:Company]', got {board!r}"
        )
    tenant, wd, site = parts[0], parts[1], parts[2]
    company = parts[3] if len(parts) > 3 and parts[3] else tenant.title()
    return tenant, wd, site, company
