"""Cornerstone (CSOD) connector -- public requisition pages with JSON-LD.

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
"""

from __future__ import annotations

import json
import re
from typing import Optional

import requests

from ..models import Job, now_iso
from ..normalize import html_to_text, make_dedup_key
from ..ratelimit import get_limiter
from ..robots import allowed as robots_allowed, USER_AGENT
from .base import Connector

TIMEOUT = 25
_LDJSON = re.compile(
    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.I | re.S)


def _parse_board(board: str):
    parts = (board or "").split(":")
    if len(parts) != 3 or not all(p.strip() for p in parts[:2]):
        raise ValueError(
            f"CSOD board must be 'client:site:id,id,...', got {board!r}")
    client, site, ids = parts
    id_list = [i.strip() for i in ids.split(",") if i.strip()]
    return client.strip(), site.strip(), id_list


def parse_requisition(html: str) -> Optional[dict]:
    """The JobPosting object embedded in a requisition page, or None."""
    for m in _LDJSON.finditer(html or ""):
        try:
            obj = json.loads(m.group(1).strip())
        except ValueError:
            continue
        if isinstance(obj, list):
            obj = next((o for o in obj if isinstance(o, dict)
                        and o.get("@type") == "JobPosting"), None)
        if isinstance(obj, dict) and obj.get("@type") == "JobPosting" and obj.get("Title"):
            return obj
    return None


def _first(obj: dict, *keys):
    for k in keys:
        if obj.get(k) not in (None, ""):
            return obj[k]
    return None


def _location(opp: dict) -> Optional[str]:
    locs = opp.get("jobLocation") or opp.get("JobLocation") or []
    if isinstance(locs, dict):
        locs = [locs]
    for loc in locs:
        addr = (loc or {}).get("Address") or (loc or {}).get("address") or {}
        city = _first(addr, "addressLocality", "AddressLocality")
        region = _first(addr, "addressRegion", "AddressRegion")
        if isinstance(region, dict):
            region = _first(region, "Name", "name")
        country = _first(addr, "addressCountry", "AddressCountry")
        if isinstance(country, dict):
            country = _first(country, "Name", "name")
        parts = [p for p in (city, region, country) if p]
        if parts:
            return ", ".join(parts)
    return None


class CsodConnector(Connector):
    platform = "csod"

    def __init__(self, board: str, session: requests.Session | None = None):
        super().__init__(board)
        self.client, self.site, self.ids = _parse_board(board)
        self.host = f"{self.client}.csod.com"
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)

    def _url(self, rid: str) -> str:
        return (f"https://{self.host}/ux/ats/careersite/{self.site}"
                f"/home/requisition/{rid}?c={self.client}")

    def fetch(self) -> list[Job]:
        at = now_iso()
        jobs: list[Job] = []
        seen: set[str] = set()
        limiter = get_limiter("csod")
        for rid in self.ids:
            url = self._url(rid)
            if not robots_allowed(url, self._session):
                continue
            with limiter.slot(self.host):
                r = self._session.get(url, timeout=TIMEOUT)
            if r.status_code == 404:
                continue                          # requisition gone -> absent
            r.raise_for_status()                  # 429/5xx -> board fails, nothing closed
            opp = parse_requisition(r.text)
            if opp is None or rid in seen:        # SPA shell / no JSON-LD -> closed
                continue
            seen.add(rid)
            jobs.append(self._to_job(opp, rid, url, at))
        return jobs

    def _to_job(self, opp: dict, rid: str, url: str, at: str) -> Job:
        title = opp.get("Title") or "(untitled)"
        org = opp.get("HiringOrganization") or opp.get("hiringOrganization") or {}
        company = (org.get("Name") or org.get("name")
                   if isinstance(org, dict) else None) or self.client.replace("-", " ").title()
        location = _location(opp)
        return Job(
            source_platform=self.platform,
            source_board=self.board,
            source_job_id=rid,
            title=title,
            company=company,
            location=location,
            description=html_to_text(opp.get("Description") or opp.get("description")),
            source_url=url,
            apply_url=url,
            posted_at=_first(opp, "DatePosted", "datePosted"),
            dedup_key=make_dedup_key(title, company, location),
            first_seen=at,
            last_checked=at,
        )
