"""UltiPro (UKG Pro Recruiting) connector -- public job posting pages.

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
"""

from __future__ import annotations

import json
import re
from typing import Optional
from urllib.parse import urlparse

import requests

from ..models import Job, now_iso
from ..normalize import html_to_text, make_dedup_key
from ..ratelimit import get_limiter
from ..robots import allowed as robots_allowed, USER_AGENT
from .base import Connector

TIMEOUT = 25
_MARK = "CandidateOpportunityDetail("
_LOGO = re.compile(r"logoHref:\s*'https?://([^/']+)")
_WORKPLACE = {2: "remote", 3: "hybrid", 1: "onsite"}


def _parse_board(board: str):
    parts = (board or "").split(":")
    if len(parts) != 4 or not all(parts[:3]):
        raise ValueError(
            f"UltiPro board must be 'host:tenant:board:id,id,...', got {board!r}")
    host, tenant, jb, ids = parts
    id_list = [i.strip() for i in ids.split(",") if i.strip()]
    return host.strip().lower(), tenant.strip(), jb.strip(), id_list


def parse_opportunity(html: str) -> Optional[dict]:
    """The posting object embedded in an OpportunityDetail page, or None."""
    i = html.find(_MARK)
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(html[i + len(_MARK):])
    except ValueError:
        return None
    return obj if isinstance(obj, dict) and obj.get("Title") else None


def company_from_page(html: str, fallback: str) -> str:
    """Employer name from the career site's logo link (e.g. aagard.com)."""
    m = _LOGO.search(html)
    if m:
        host = m.group(1).lower()
        if host.startswith("www."):
            host = host[4:]
        label = host.split(".")[0]
        if label and "ultipro" not in label:
            return label.replace("-", " ").title()
    return fallback


def _location(opp: dict) -> Optional[str]:
    for loc in opp.get("Locations") or []:
        addr = (loc or {}).get("Address") or {}
        city = addr.get("City")
        state = (addr.get("State") or {}).get("Code") or (addr.get("State") or {}).get("Name")
        country = (addr.get("Country") or {}).get("Name")
        parts = [p for p in (city, state, country) if p]
        if parts:
            return ", ".join(parts)
        if loc.get("LocalizedName"):
            return loc["LocalizedName"]
    return None


class UltiProConnector(Connector):
    platform = "ultipro"

    def __init__(self, board: str, session: requests.Session | None = None):
        super().__init__(board)
        self.host, self.tenant, self.jobboard, self.ids = _parse_board(board)
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)

    def _url(self, oid: str) -> str:
        return (f"https://{self.host}/{self.tenant}/JobBoard/{self.jobboard}"
                f"/OpportunityDetail?opportunityId={oid}")

    def fetch(self) -> list[Job]:
        at = now_iso()
        jobs: list[Job] = []
        seen: set[str] = set()
        limiter = get_limiter("ultipro")
        for oid in self.ids:
            url = self._url(oid)
            if not robots_allowed(url, self._session):
                continue
            with limiter.slot(self.host):
                r = self._session.get(url, timeout=TIMEOUT)
            if r.status_code == 404:
                continue                          # posting gone -> absent
            r.raise_for_status()                  # 429/5xx -> board fails, nothing closed
            opp = parse_opportunity(r.text)
            if opp is None or opp.get("OpportunityIsClosed") or oid in seen:
                continue
            seen.add(oid)
            jobs.append(self._to_job(opp, oid, url, company_from_page(r.text, self.tenant), at))
        return jobs

    def _to_job(self, opp: dict, oid: str, url: str, company: str, at: str) -> Job:
        title = opp.get("Title") or "(untitled)"
        location = _location(opp)
        workplace = _WORKPLACE.get(opp.get("JobLocationType"))
        full = opp.get("FullTime")
        return Job(
            source_platform=self.platform,
            source_board=self.board,
            source_job_id=opp.get("RequisitionNumber") or oid,
            title=title,
            company=company,
            location=location,
            description=html_to_text(opp.get("Description")),
            source_url=url,
            apply_url=url,
            employment_type=("Full-time" if full else "Part-time") if full is not None else None,
            workplace_type=workplace,
            category=opp.get("JobCategoryName"),
            remote=(True if workplace == "remote" else (False if workplace else None)),
            posted_at=opp.get("PostedDate"),
            dedup_key=make_dedup_key(title, company, location),
            first_seen=at,
            last_checked=at,
        )
