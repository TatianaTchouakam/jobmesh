"""Job Bank connector -- Government of Canada national job board.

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
"""

from __future__ import annotations

import html as _html
import os
import re
import threading
import time

import requests

from ..models import Job, now_iso
from ..normalize import make_dedup_key
from .base import Connector

USER_AGENT = "Mozilla/5.0 (compatible; JobmeshBot/1.0; +https://jobmesh.world)"
TIMEOUT = 40
BASE = "https://www.jobbank.gc.ca"
SEARCH = BASE + "/jobsearch/jobsearch"
CRAWL_DELAY = float(os.getenv("JOBBANK_CRAWL_DELAY_S", "5"))
MAX_PAGES = int(os.getenv("JOBBANK_MAX_PAGES", "700"))
PROVINCES = {"AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba",
             "NB": "New Brunswick", "NL": "Newfoundland and Labrador",
             "NS": "Nova Scotia", "NT": "Northwest Territories", "NU": "Nunavut",
             "ON": "Ontario", "PE": "Prince Edward Island", "QC": "Quebec",
             "SK": "Saskatchewan", "YT": "Yukon"}

_lock = threading.Lock()
_last = [0.0]

_ARTICLE = re.compile(r'<article id="article-(\d+)"(.*?)</article>', re.S)
_TITLE = re.compile(r'<span class="noctitle">\s*(.*?)\s*</span>', re.S)
_DATE = re.compile(r'<li class="date">\s*(.*?)\s*</li>', re.S)
_BUSINESS = re.compile(r'<li class="business">\s*(.*?)\s*</li>', re.S)
_LOCATION = re.compile(r'<li class="location">(.*?)</li>', re.S)
_SALARY = re.compile(r'<li class="salary">(.*?)</li>', re.S)
_TELEWORK = re.compile(r'<span class="telework">\s*(.*?)\s*</span>', re.S)
_TAGS = re.compile(r"<[^>]+>")
_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], 1)}


def _text(fragment: str | None) -> str:
    if not fragment:
        return ""
    t = _TAGS.sub(" ", fragment)
    return re.sub(r"\s+", " ", _html.unescape(t)).strip()


def _date(s: str) -> str | None:
    m = re.match(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", s or "")
    if not m or m.group(1).lower() not in _MONTHS:
        return None
    return f"{m.group(3)}-{_MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"


def parse_results(page: str) -> list[dict]:
    """Postings on one search-results page (empty list past the last page)."""
    out = []
    for jid, body in _ARTICLE.findall(page or ""):
        title = _text((_TITLE.search(body) or [None, None])[1] if _TITLE.search(body) else "")
        if not title:
            continue
        loc = _text(_LOCATION.search(body).group(1)) if _LOCATION.search(body) else ""
        loc = re.sub(r"^Location\s*", "", loc).strip()
        sal = _text(_SALARY.search(body).group(1)) if _SALARY.search(body) else ""
        sal = re.sub(r"^Salary\s*", "", sal).strip()
        tw = _TELEWORK.search(body)
        out.append({
            "id": jid, "title": title,
            "date": _date(_text(_DATE.search(body).group(1))) if _DATE.search(body) else None,
            "employer": _text(_BUSINESS.search(body).group(1)) if _BUSINESS.search(body) else "",
            "location": loc, "salary": sal or None,
            "telework": _text(tw.group(1)).lower() if tw else "",
        })
    return out


def _count(page: str) -> int:
    m = re.search(r'id="results-count">\s*([\d,]+)', page or "")
    return int(m.group(1).replace(",", "")) if m else 0


def _location(loc: str) -> str | None:
    m = re.match(r"^(.*?)\s*\(([A-Z]{2})\)\s*$", loc or "")
    if m:
        return f"{m.group(1)}, {m.group(2)}, Canada"
    return f"{loc}, Canada" if loc else None


class JobBankConnector(Connector):
    platform = "jobbank"

    def __init__(self, board: str, session: requests.Session | None = None):
        super().__init__(board)
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)

    def _provinces(self) -> list[str]:
        codes = [c.strip().upper() for c in self.board.split("+") if c.strip()]
        bad = [c for c in codes if c not in PROVINCES]
        if not codes or bad:
            raise ValueError(f"jobbank: unknown province in {self.board!r}")
        return codes

    def _get(self, province: str, page: int) -> str:
        params = {"sort": "D", "fsrc": "16", "fprov": province}
        if page > 1:
            params["page"] = str(page)
        for attempt in range(2):
            with _lock:   # crawl delay is per host, so it is shared by all boards
                wait = _last[0] + CRAWL_DELAY - time.monotonic()
                if wait > 0:
                    time.sleep(wait)
                try:
                    resp = self._session.get(SEARCH, params=params, timeout=TIMEOUT)
                finally:
                    _last[0] = time.monotonic()
            if resp.status_code < 500:
                resp.raise_for_status()
                return resp.text
        resp.raise_for_status()
        return resp.text

    def fetch(self) -> list[Job]:
        at = now_iso()
        seen: dict[str, Job] = {}
        for province in self._provinces():
            page_html = self._get(province, 1)
            expected = _count(page_html)
            got: set[str] = set()
            page = 1
            while True:
                if 'id="results-count"' not in page_html:
                    raise RuntimeError("jobbank: results page not recognised")
                rows = parse_results(page_html)
                if not rows:
                    break
                for r in rows:
                    got.add(r["id"])
                    if r["id"] not in seen:
                        seen[r["id"]] = self._to_job(r, at)
                page += 1
                if page > MAX_PAGES:
                    break
                page_html = self._get(province, page)
            # A short read (an error page mid-way) must fail the board rather
            # than close the postings it did not reach.
            if expected and len(got) < 0.9 * expected:
                raise RuntimeError(
                    f"jobbank {province}: read {len(got)} of {expected} postings")
        return list(seen.values())

    def _to_job(self, r: dict, at: str) -> Job:
        location = _location(r["location"])
        tw = r["telework"]
        workplace_type = ("remote" if "remote" in tw else "hybrid" if "hybrid" in tw
                          else "onsite" if "on site" in tw else None)
        url = f"{BASE}/jobsearch/jobposting/{r['id']}"
        company = r["employer"] or "Employer on Job Bank"
        return Job(
            source_platform=self.platform, source_board=self.board,
            source_job_id=r["id"],
            title=r["title"], company=company, location=location,
            description=None,
            source_url=url, apply_url=url,
            salary=r["salary"],
            employment_type=None,
            workplace_type=workplace_type,
            category=None,
            remote=workplace_type == "remote",
            posted_at=r["date"],
            dedup_key=make_dedup_key(r["title"], company, location),
            first_seen=at, last_checked=at, is_open=True,
        )
