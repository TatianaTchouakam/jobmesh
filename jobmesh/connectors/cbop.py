"""CBOP connector -- Poland's Central Database of Job Offers (oferty.praca.gov.pl).

The public job portal of the Polish public employment services exposes its
search as a keyless JSON API (the one its own web page calls):
``POST https://oferty.praca.gov.pl/portal-api/v3/oferta/wyszukiwanie``. An empty
filter returns every active offer, 500 per page. ``board`` is ignored; use "all".

Offers whose employer chose to be contacted through the local labour office
show "kontakt przez PUP"; for those the office is named instead. No contact
person, phone or e-mail is stored.
"""

from __future__ import annotations

import os
import time

import requests

from ..models import Job, now_iso
from ..normalize import make_dedup_key
from .base import Connector

USER_AGENT = "Mozilla/5.0 (compatible; JobmeshBot/1.0; +https://jobmesh.world)"
API = "https://oferty.praca.gov.pl/portal-api/v3/oferta/wyszukiwanie"
DETAIL = "https://oferty.praca.gov.pl/portal/lista-ofert/szczegoly-oferty/{id}"
TIMEOUT = 60
PAGE_SIZE = 500
# A single malformed offer makes the API fail the whole page; such a page is
# re-read in smaller slices (each size divides the previous) so only that one
# offer is skipped.
_SLICES = (500, 100, 20, 4, 1)
MAX_PAGES = int(os.getenv("CBOP_MAX_PAGES", "200"))
PAUSE = float(os.getenv("CBOP_PAUSE_S", "1.0"))
_VIA_PUP = "kontakt przez pup"


def _date(s: str | None) -> str | None:
    parts = (s or "").split(".")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return f"{parts[2]}-{parts[1]}-{parts[0]}"
    return None


class CbopConnector(Connector):
    platform = "cbop"

    def __init__(self, board: str = "all", session: requests.Session | None = None):
        super().__init__(board)
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)
        self._session.headers.setdefault("Accept", "application/json")

    def _page(self, n: int, size: int = PAGE_SIZE, tries: int = 3) -> dict:
        last = None
        for attempt in range(tries):
            try:
                resp = self._session.post(API, params={"page": n, "size": size, "sort": "id,asc"},
                                          json={}, timeout=TIMEOUT)
                if resp.status_code >= 500:
                    raise requests.HTTPError(f"HTTP {resp.status_code}")
                resp.raise_for_status()
                page = (resp.json().get("payload") or {}).get("ofertyPracyPage")
                if not isinstance(page, dict) or not isinstance(page.get("content"), list):
                    raise RuntimeError("cbop: unexpected response shape")
                return page
            except (requests.RequestException, ValueError, RuntimeError) as exc:
                last = exc
                if attempt + 1 < tries:
                    time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"cbop: page {n} (size {size}) failed: {last}")

    def _slice(self, offset: int, level: int) -> list:
        """Items at [offset, offset + _SLICES[level]), bisecting around bad records."""
        size = _SLICES[level]
        try:
            return self._page(offset // size, size, tries=1 if level else 2)["content"]
        except RuntimeError:
            if level + 1 >= len(_SLICES):
                self.skipped += 1          # one unreadable offer: skip it
                return []
        out = []
        sub = _SLICES[level + 1]
        for o in range(offset, offset + size, sub):
            time.sleep(PAUSE / 4)
            out.extend(self._slice(o, level + 1))
        return out

    def fetch(self) -> list[Job]:
        at = now_iso()
        self.skipped = 0
        seen: dict[str, Job] = {}
        first = self._page(0)
        total = int(first.get("totalElements") or 0)
        pages = min(int(first.get("totalPages") or 1), MAX_PAGES)
        for n in range(pages):
            if n:
                time.sleep(PAUSE)
            items = first["content"] if n == 0 else self._slice(n * PAGE_SIZE, 0)
            for item in items:
                job = self._to_job(item, at)
                if job is not None:
                    seen.setdefault(job.source_job_id, job)
        # The list can shift a little while it is paged; a large gap means a
        # bad read, which must fail rather than close live offers.
        if self.skipped > 50 or (total and len(seen) < 0.9 * total):
            raise RuntimeError(f"cbop: read {len(seen)} of {total} offers")
        return list(seen.values())

    def _to_job(self, it, at: str) -> Job | None:
        if not isinstance(it, dict) or it.get("status") not in (None, "A"):
            return None
        jid, title = str(it.get("id") or ""), (it.get("stanowisko") or "").strip()
        if not jid or not title:
            return None
        employer = (it.get("pracodawca") or "").strip()
        if not employer or employer.lower() == _VIA_PUP:
            office = (it.get("placowkaOpis") or "").strip()
            employer = f"Employer via {office}" if office else "Employer via labour office"
        location = (it.get("miejscePracy") or "").strip()
        location = f"{location}, Polska" if location else ("Polska" if it.get("calaPolska") else None)
        desc = "\n\n".join(p.strip() for p in (it.get("zakresObowiazkow"), it.get("wymagania"))
                           if p and p.strip(" ,\n"))
        kind = it.get("rodzajUmowy") or None
        if it.get("typOfertyEnum") == "STAZ_UP":
            kind = "Internship"
        url = DETAIL.format(id=jid)
        return Job(
            source_platform=self.platform, source_board=self.board,
            source_job_id=jid,
            title=title, company=employer, location=location,
            description=desc or None,
            source_url=url, apply_url=url,
            salary=(it.get("wynagrodzenie") or "").replace("\xa0", " ") or None,
            employment_type=kind,
            workplace_type=None,
            category=None,
            remote=False,
            posted_at=_date(it.get("dataDodaniaCbop")),
            dedup_key=make_dedup_key(title, employer, location),
            first_seen=at, last_checked=at, is_open=True,
        )
