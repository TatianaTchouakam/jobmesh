"""Offline tests for the CBOP (Poland) connector."""
from __future__ import annotations

import pytest

import jobmesh.connectors.cbop as cb
from jobmesh.connectors.cbop import CbopConnector


def _item(i, **kw):
    base = {"id": f"id{i}", "stanowisko": f"Job {i}", "status": "A",
            "pracodawca": "ACME Sp. z o.o.", "miejscePracy": "Gdańsk, pomorskie",
            "wynagrodzenie": "od 4\xa0806 PLN", "rodzajUmowy": "Umowa o pracę",
            "dataDodaniaCbop": "28.11.2026", "typOfertyEnum": "OFERTA_PRACY",
            "zakresObowiazkow": "Obsługa klienta", "wymagania": "wykształcenie średnie",
            "telefon": "123", "email": "x@y.pl", "osobaDoKontaktu": "Jan"}
    base.update(kw)
    return base


class _Resp:
    def __init__(self, js): self._js = js; self.status_code = 200
    def raise_for_status(self): pass
    def json(self): return self._js


class _Session:
    """Serves ``items``; any page containing an item marked bad errors out."""
    def __init__(self, items, size_cap=None):
        self.headers = {}; self.items = items
    def post(self, url, params=None, json=None, timeout=None):
        n, size = int(params["page"]), int(params["size"])
        chunk = self.items[n * size:(n + 1) * size]
        if any(it.get("bad") for it in chunk):
            return _Resp({"status": 500, "msg": "error", "payload": None})
        total = len(self.items)
        return _Resp({"status": 200, "payload": {"ofertyPracyPage": {
            "content": chunk, "totalElements": total,
            "totalPages": (total + size - 1) // size}}})


@pytest.fixture(autouse=True)
def _fast(monkeypatch):
    monkeypatch.setattr(cb, "PAUSE", 0.0)
    monkeypatch.setattr(cb.time, "sleep", lambda s: None)


def test_maps_fields_and_hides_contacts():
    items = [_item(1), _item(2, pracodawca="kontakt przez PUP",
                             placowkaOpis="Powiatowy Urząd Pracy w Kartuzach",
                             typOfertyEnum="STAZ_UP")]
    jobs = CbopConnector(session=_Session(items)).fetch()
    j = jobs[0]
    assert j.source_platform == "cbop" and j.title == "Job 1"
    assert j.company == "ACME Sp. z o.o." and j.location == "Gdańsk, pomorskie, Polska"
    assert j.salary == "od 4 806 PLN" and j.posted_at.startswith("2026-11-28")
    assert "123" not in (j.description or "") and "x@y.pl" not in (j.description or "")
    assert jobs[1].company == "Employer via Powiatowy Urząd Pracy w Kartuzach"
    assert jobs[1].employment_type == "Internship"


def test_bad_record_skips_only_that_offer():
    items = [_item(i) for i in range(1200)]
    items[777]["bad"] = True
    c = CbopConnector(session=_Session(items))
    jobs = c.fetch()
    assert len(jobs) == 1199 and c.skipped == 1
    assert "id777" not in {j.source_job_id for j in jobs}
