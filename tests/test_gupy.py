"""Offline mapping test for the Gupy connector."""
from __future__ import annotations
import json

import pytest

from jobmesh.connectors.gupy import GupyConnector, parse_page

PROPS = {"props": {"pageProps": {
    "careerPage": {"name": "Acme Brasil", "subdomain": "acme"},
    "jobs": [
        {"id": 101, "title": "Analista de Dados Jr", "type": "vacancy_type_effective",
         "department": "Dados",
         "workplace": {"address": {"city": "Recife", "stateShortName": "PE", "country": "Brasil"},
                       "workplaceType": "hybrid"}},
        {"id": 102, "title": "Estágio em TI", "type": "vacancy_type_internship",
         "workplace": {"address": {}, "workplaceType": "remote"}},
        {"id": 103, "title": "Banco de Talentos", "type": "vacancy_type_talent_pool"},
        {"id": None, "title": "broken"},
    ]}}}
HTML = ('<html><script id="__NEXT_DATA__" type="application/json">'
        + json.dumps(PROPS) + '</script></html>')


class _Resp:
    def __init__(self, text): self.text = text; self.status_code = 200
    def raise_for_status(self): pass


class _Session:
    def __init__(self, text): self.headers = {}; self._t = text
    def get(self, *a, **k): return _Resp(self._t)


def test_gupy_maps_jobs_and_skips_talent_pool():
    jobs = GupyConnector("acme", session=_Session(HTML)).fetch()
    assert [j.source_job_id for j in jobs] == ["101", "102"]
    j = jobs[0]
    assert j.source_platform == "gupy" and j.company == "Acme Brasil"
    assert j.location == "Recife, PE, Brasil"
    assert j.employment_type == "Full-time" and j.workplace_type == "hybrid"
    assert j.source_url == "https://acme.gupy.io/jobs/101"
    assert jobs[1].remote is True and jobs[1].location == "Remote"
    assert jobs[1].employment_type == "Internship"


def test_gupy_missing_list_raises_not_empty():
    # A changed layout must fail the board, never read as "0 open jobs".
    with pytest.raises(RuntimeError):
        GupyConnector("acme", session=_Session("<html>no data</html>")).fetch()


def test_parse_page_none_on_garbage():
    assert parse_page("") is None
    assert parse_page('<script id="__NEXT_DATA__">{bad</script>') is None
