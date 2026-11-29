"""Gupy connector (ATS, Brazil / Latin America).

Each Gupy customer has a public career site at ``https://{company}.gupy.io/``
(robots.txt: ``Allow: /``). The page is server-rendered and embeds its open
job list as JSON in the standard ``__NEXT_DATA__`` script, so one request per
company returns every published job -- no key, no login, no browser.

Board = the company subdomain (``localiza`` -> localiza.gupy.io).
"Talent pool" entries (``vacancy_type_talent_pool``) are open-ended CV
collections rather than a vacancy, so they are skipped.
"""

from __future__ import annotations

import json
import re

import requests

from ..models import Job, now_iso
from ..normalize import make_dedup_key
from .base import Connector

USER_AGENT = "Mozilla/5.0 (compatible; JobmeshBot/1.0; +https://jobmesh.world)"
TIMEOUT = 30

_NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

_TYPES = {
    "effective": "Full-time",
    "internship": "Internship",
    "temporary": "Temporary",
    "apprentice": "Apprenticeship",
    "trainee": "Trainee",
    "freelancer": "Freelance",
    "autonomous": "Contract",
    "outsource": "Contract",
    "associate": "Associate",
    "lecturer": "Lecturer",
    "summer": "Internship",
    "volunteer": "Volunteer",
}


def parse_page(html: str) -> dict | None:
    """Return the career page's ``pageProps`` dict, or None if absent."""
    m = _NEXT.search(html or "")
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return None
    props = (data.get("props") or {}).get("pageProps")
    return props if isinstance(props, dict) else None


class GupyConnector(Connector):
    platform = "gupy"

    def __init__(self, board: str, session: requests.Session | None = None):
        super().__init__(board)
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)

    def fetch(self) -> list[Job]:
        url = f"https://{self.board}.gupy.io/"
        resp = self._session.get(url, timeout=TIMEOUT)
        resp.raise_for_status()
        props = parse_page(resp.text)
        if props is None or not isinstance(props.get("jobs"), list):
            # Page served but no job list: a changed layout must not be
            # mistaken for "zero open jobs" (that would close everything).
            raise RuntimeError(f"gupy {self.board}: job list not found")
        career = props.get("careerPage") or {}
        company = (career.get("name") or career.get("publicationName")
                   or self.board.replace("-", " ").title())
        at = now_iso()
        jobs = []
        for item in props["jobs"]:
            job = self._to_job(item, company, at)
            if job is not None:
                jobs.append(job)
        return jobs

    def _to_job(self, item, company: str, at: str) -> Job | None:
        if not isinstance(item, dict):
            return None
        title = (item.get("title") or item.get("name") or "").strip()
        job_id = str(item.get("id") or "")
        if not title or not job_id:
            return None
        kind = str(item.get("type") or "").replace("vacancy_type_", "")
        if kind == "talent_pool":
            return None

        wp = item.get("workplace") if isinstance(item.get("workplace"), dict) else {}
        addr = wp.get("address") if isinstance(wp.get("address"), dict) else {}
        parts = [addr.get("city"), addr.get("stateShortName") or addr.get("state"),
                 addr.get("country")]
        location = ", ".join(p for p in parts if p) or None
        wtype = str(wp.get("workplaceType") or "").lower()
        workplace_type = {"remote": "remote", "hybrid": "hybrid",
                          "on-site": "onsite", "onsite": "onsite"}.get(wtype)
        if workplace_type == "remote" and not location:
            location = "Remote"

        url = f"https://{self.board}.gupy.io/jobs/{job_id}"
        return Job(
            source_platform=self.platform, source_board=self.board,
            source_job_id=job_id,
            title=title, company=company, location=location,
            description=None,
            source_url=url, apply_url=url,
            salary=None,
            employment_type=_TYPES.get(kind),
            workplace_type=workplace_type,
            category=item.get("department") or None,
            remote=(workplace_type == "remote") if workplace_type else False,
            posted_at=None,
            dedup_key=make_dedup_key(title, company, location),
            first_seen=at, last_checked=at, is_open=True,
        )
