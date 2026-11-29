"""Czech Labour Office open data -- offline: streamed gzip JSON -> jobs."""
import gzip
import io
import json

from jobmesh.connectors.mpsv import MpsvConnector, iter_items

ITEMS = [
    {"portalId": 1, "zverejnovat": {"id": "ZverejnovatVpm/ano"},
     "pozadovanaProfese": {"cs": "Kuchař"}, "zamestnavatel": {"nazev": "Bistro s.r.o."},
     "mistoVykonuPrace": {"pracoviste": [{"adresa": {"obec": {"id": "Obec/1"}}}]},
     "mesicniMzdaOd": 30000, "mesicniMzdaDo": 35000,
     "pracovnePravniVztahy": [{"id": "PracovnepravniVztah/plny"}],
     "datumVlozeni": "2026-11-04T00:00:00.000Z",
     "upresnujiciInformace": {"cs": "Práce na směny"},
     "prvniKontaktSeZamestnavatelem": {"komuSeHlasit": {"jmeno": "Jana", "telefon": "123"}}},
    {"portalId": 2, "zverejnovat": {"id": "ZverejnovatVpm/ne"},
     "pozadovanaProfese": {"cs": "Skrytá"}},
]


class _Resp:
    def __init__(self, js=None, raw=None):
        self._js, self.raw, self.status_code = js, raw, 200

    def raise_for_status(self):
        pass

    def json(self):
        return self._js


class _Session:
    def __init__(self):
        self.headers = {}

    def get(self, url, timeout=None, stream=False, **k):
        if url.endswith("robots.txt"):
            r = _Resp(); r.text = "User-Agent: *\nDisallow:\n"; return r
        if url.endswith("obce.json"):
            return _Resp({"polozky": [{"id": "Obec/1", "nazev": {"cs": "Brno"}}]})
        body = json.dumps({"polozky": ITEMS}, indent=2).encode()
        return _Resp(raw=io.BytesIO(gzip.compress(body)))


def test_stream_parser_reads_every_item():
    text = io.StringIO(json.dumps({"polozky": [{"a": i} for i in range(5000)]}, indent=1))
    assert [o["a"] for o in iter_items(text)] == list(range(5000))


def test_only_published_vacancies_mapped_without_contact_person():
    jobs = MpsvConnector("all", session=_Session()).fetch()
    assert len(jobs) == 1
    j = jobs[0]
    assert (j.title, j.company, j.location) == ("Kuchař", "Bistro s.r.o.", "Brno, Česko")
    assert j.salary == "30 000 – 35 000 CZK / month"
    assert j.employment_type == "Full-time"
    assert j.source_url.endswith("/volna-mista-detail/1")
    assert "Jana" not in (j.description or "") and "123" not in (j.description or "")
