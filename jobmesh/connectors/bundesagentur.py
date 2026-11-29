"""Bundesagentur für Arbeit connector (Germany's federal job board).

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
"""

from __future__ import annotations

import requests

from ..models import Job, now_iso
from ..normalize import make_dedup_key
from .base import Connector

API = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
# Documented public client id, used as the API key by the official site.
API_KEY = "jobboerse-jobsuche"
USER_AGENT = "JobmeshBot/1.0 (+https://jobmesh.world)"
TIMEOUT = 30
SIZE = 100
MAX_PAGES = 100    # the API serves at most 10,000 results (100 x 100) per query
# One query per federal state (the official site's own "Bundesland" search),
# so the 10,000-result window applies per state instead of to all of Germany.
STATES = ["Baden-Württemberg", "Bayern", "Berlin", "Brandenburg", "Bremen",
          "Hamburg", "Hessen", "Mecklenburg-Vorpommern", "Niedersachsen",
          "Nordrhein-Westfalen", "Rheinland-Pfalz", "Saarland", "Sachsen",
          "Sachsen-Anhalt", "Schleswig-Holstein", "Thüringen"]
PARALLEL_STATES = 4


def _first(d: dict, *keys):
    for k in keys:
        v = d.get(k)
        if v:
            return v
    return None


class BundesagenturConnector(Connector):
    platform = "bundesagentur"

    def __init__(self, board: str = "all", session: requests.Session | None = None):
        super().__init__(board)
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)
        self._session.headers.setdefault("Accept", "application/json")
        self._session.headers.setdefault("X-API-Key", API_KEY)

    def fetch(self) -> list[Job]:
        at = now_iso()
        jobs: list[Job] = []
        seen: set[str] = set()
        # A few states at a time (each one paged sequentially): polite, and the
        # whole board still finishes in minutes. Any failed state fails the
        # board, so no posting is ever closed on a partial read.
        from concurrent.futures import ThreadPoolExecutor
        parts: dict[str, list] = {}

        def run(state: str) -> None:
            got: list = []
            self._fetch_query({"wo": state}, at, got, set())
            parts[state] = got

        with ThreadPoolExecutor(max_workers=PARALLEL_STATES) as pool:
            for fut in [pool.submit(run, st) for st in STATES]:
                fut.result()
        for state in STATES:
            for job in parts.get(state, []):
                if job.source_job_id not in seen:
                    seen.add(job.source_job_id)
                    jobs.append(job)
        return jobs

    def _fetch_query(self, extra: dict, at: str, jobs: list, seen: set) -> None:
        for page in range(1, MAX_PAGES + 1):
            resp = self._session.get(
                API, params={"size": SIZE, "page": page, **extra}, timeout=TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            batch = data.get("ergebnisliste") or data.get("stellenangebote") or data.get("jobs") or []
            if not batch:
                break
            for d in batch:
                job = self._to_job(d, at)
                if job.source_job_id in seen:
                    continue
                seen.add(job.source_job_id)
                jobs.append(job)
            if len(batch) < SIZE:
                break

    def _to_job(self, d: dict, at: str) -> Job:
        title = _first(d, "stellenangebotsTitel", "titel", "beruf") or "(untitled)"
        company = _first(d, "firma", "arbeitgeber", "arbeitgeberName") or "Unbekannt"
        location = _bund_location(d.get("stellenlokationen")) or _format_location(d.get("arbeitsort"))
        ref = _first(d, "referenznummer", "refnr", "hashId") or title
        ext = d.get("externeUrl")
        url = ext or f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{ref}"
        # `beruf` (occupation) is a strong category signal; feed it to the
        # categoriser alongside the title.
        beruf = _first(d, "hauptberuf", "beruf")
        return Job(
            source_platform=self.platform, source_board=self.board,
            source_job_id=str(ref),
            title=title, company=company, location=location,
            description=None,
            source_url=url, apply_url=url,
            salary=None,
            employment_type=_first(d, "stellenangebotsart", "arbeitszeit", "angebotsart"),
            category=beruf,
            remote=None,
            posted_at=_first(d, "datumErsteVeroeffentlichung", "aenderungsdatum",
                             "aktuelleVeroeffentlichungsdatum", "eintrittsdatum"),
            dedup_key=make_dedup_key(title, company, location),
            first_seen=at, last_checked=at, is_open=True,
        )


def _format_location(ort) -> str | None:
    if not ort:
        return None
    if isinstance(ort, str):
        return ort or None
    if isinstance(ort, dict):
        parts = [ort.get("ort"), ort.get("region")]
        loc = ", ".join(p for p in parts if p)
        land = ort.get("land")
        if land and land.lower() not in (loc or "").lower():
            loc = (loc + ", " + land) if loc else land
        return loc or None
    return None


def _bund_location(locs) -> "str | None":
    """v6: stellenlokationen is a list of dicts; every posting is in Germany."""
    if isinstance(locs, list) and locs and isinstance(locs[0], dict):
        o = locs[0]
        parts = [o.get("ort") or o.get("plz"), o.get("region")]
        loc = ", ".join(p for p in parts if p)
        if loc:
            return loc if "deutschland" in loc.lower() else loc + ", Deutschland"
    return "Deutschland"
