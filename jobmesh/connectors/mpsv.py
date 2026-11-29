"""Czech Labour Office (Úřad práce ČR) connector — open data of job vacancies.

The Czech Ministry of Labour and Social Affairs publishes every vacancy
reported to the Labour Office as official open data, refreshed daily:

    https://data.mpsv.cz/od/soubory/volna-mista/volna-mista.json.gz

Municipality names come from the ministry's own code list
(``.../ciselniky/obce.json``). Only vacancies flagged for publication are
indexed, and no contact person's name or phone is stored. The file is read
as a stream, one vacancy at a time, so memory stays small. robots.txt allows
everything. ``board`` is ignored; use "all".
"""

from __future__ import annotations

import gzip
import io
import json
from typing import Iterator, Optional

import requests

from ..models import Job, now_iso
from ..normalize import make_dedup_key
from ..robots import allowed as robots_allowed, USER_AGENT
from .base import Connector

DATA = "https://data.mpsv.cz/od/soubory/volna-mista/volna-mista.json.gz"
TOWNS = "https://data.mpsv.cz/od/soubory/ciselniky/obce.json"
DETAIL = "https://www.uradprace.cz/web/cz/vyhledani-volnych-mist#/volna-mista-detail/"
TIMEOUT = 120
_CHUNK = 1 << 20

_CONTRACT = {"plny": "Full-time", "zkraceny": "Part-time", "dpp": "Contract",
             "dpc": "Contract", "sluzebni": "Full-time"}


def iter_items(text: io.TextIOBase) -> Iterator[dict]:
    """Yield each object of the top-level ``polozky`` array, streaming."""
    dec = json.JSONDecoder()
    buf = text.read(_CHUNK)
    i = buf.find("[")
    if i < 0:
        return
    i += 1
    while True:
        while i < len(buf) and buf[i] in " \n\r\t,":
            i += 1
        if i >= len(buf) or buf[i] != "]":
            try:
                obj, j = dec.raw_decode(buf, i)
            except ValueError:
                more = text.read(_CHUNK)
                if not more:
                    return
                buf, i = buf[i:] + more, 0
                continue
            yield obj
            i = j
            if i > _CHUNK:
                buf, i = buf[i:], 0
            continue
        if i < len(buf) and buf[i] == "]":
            return
        more = text.read(_CHUNK)
        if not more:
            return
        buf, i = buf[i:] + more, 0


def _cs(v) -> Optional[str]:
    if isinstance(v, dict):
        v = v.get("cs") or next(iter(v.values()), None)
    return v.strip() if isinstance(v, str) and v.strip() else None


class MpsvConnector(Connector):
    platform = "mpsv"

    def __init__(self, board: str = "all", session: requests.Session | None = None):
        super().__init__(board or "all")
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", USER_AGENT)

    def _towns(self) -> dict:
        r = self._session.get(TOWNS, timeout=TIMEOUT)
        r.raise_for_status()
        return {t.get("id"): _cs(t.get("nazev")) for t in (r.json() or {}).get("polozky") or []}

    def fetch(self) -> list[Job]:
        if not robots_allowed(DATA, self._session):
            return []
        towns = self._towns()
        at = now_iso()
        r = self._session.get(DATA, timeout=TIMEOUT, stream=True)
        r.raise_for_status()
        text = io.TextIOWrapper(gzip.GzipFile(fileobj=r.raw), encoding="utf-8")
        jobs: list[Job] = []
        seen: set[str] = set()
        for item in iter_items(text):
            job = self._to_job(item, towns, at)
            if job is not None and job.source_job_id not in seen:
                seen.add(job.source_job_id)
                jobs.append(job)
        return jobs

    def _to_job(self, d: dict, towns: dict, at: str) -> Optional[Job]:
        if not str((d.get("zverejnovat") or {}).get("id", "")).endswith("/ano"):
            return None                       # not flagged for publication
        pid = d.get("portalId")
        title = _cs(d.get("pozadovanaProfese"))
        if not pid or not title:
            return None
        company = _cs((d.get("zamestnavatel") or {}).get("nazev")) or "Zaměstnavatel"
        town = None
        for place in (d.get("mistoVykonuPrace") or {}).get("pracoviste") or []:
            obec = ((place or {}).get("adresa") or {}).get("obec") or {}
            town = towns.get(obec.get("id")) or town
            if town:
                break
        location = f"{town}, Česko" if town else "Česko"
        lo, hi = d.get("mesicniMzdaOd"), d.get("mesicniMzdaDo")
        salary = None
        if lo or hi:
            rng = f"{lo:,}".replace(",", " ") if lo else ""
            if hi:
                rng = f"{rng} – {hi:,}".replace(",", " ") if lo else f"{hi:,}".replace(",", " ")
            salary = f"{rng} CZK / month"
        contracts = [str(x.get("id", "")).rsplit("/", 1)[-1]
                     for x in d.get("pracovnePravniVztahy") or [] if isinstance(x, dict)]
        employment = next((_CONTRACT[c] for c in contracts if c in _CONTRACT), None)
        url = DETAIL + str(pid)
        return Job(
            source_platform=self.platform,
            source_board=self.board,
            source_job_id=str(pid),
            title=title,
            company=company,
            location=location,
            description=_cs(d.get("upresnujiciInformace")),
            source_url=url,
            apply_url=d.get("urlAdresa") or url,
            salary=salary,
            employment_type=employment,
            posted_at=d.get("datumVlozeni"),
            dedup_key=make_dedup_key(title, company, location),
            first_seen=at,
            last_checked=at,
        )
