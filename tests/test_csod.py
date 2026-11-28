"""CSOD connector -- offline: seeded requisition ids -> JSON-LD JobPosting."""
import json

import pytest
import requests

from jobmesh.connectors.csod import CsodConnector, _parse_board, parse_requisition
from jobmesh.ratelimit import reset_limiters

CLIENT, SITE = "turnerconstruction", "1"
ROBOTS = "User-agent: *\nDisallow:\n"


def _page(title, org="Turner Construction", city="Auckland", country="NZ"):
    ld = {"@context": "http://schema.org", "@type": "JobPosting",
          "DatePosted": "2025-08-20T00:00:00", "Title": title,
          "Description": "<p>Build &amp; ship</p>",
          "jobLocation": [{"@type": "Place", "Address": {
              "@type": "PostalAddress", "addressLocality": city,
              "addressCountry": {"@type": "Country", "Name": country}}}],
          "HiringOrganization": {"@type": "Organization", "Name": org}}
    return ('<html><head><script type="application/ld+json">'
            + json.dumps(ld) + "</script></head><body></body></html>")


SHELL = '<html><body><div id="app"></div></body></html>'   # closed: no JSON-LD


class _Resp:
    def __init__(self, text, status=200):
        self.text, self.status_code = text, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


class _Session:
    def __init__(self, pages):
        self.headers = {}
        self._pages = pages

    def get(self, url, timeout=None, **k):
        if url.endswith("/robots.txt"):
            return _Resp(ROBOTS)
        rid = url.split("requisition/", 1)[1].split("?", 1)[0]
        page = self._pages.get(rid, SHELL)         # unknown id -> shell (closed)
        if isinstance(page, int):
            return _Resp("", status=page)
        return _Resp(page)


@pytest.fixture(autouse=True)
def _fast(monkeypatch):
    monkeypatch.setenv("CSOD_MIN_INTERVAL", "0")
    reset_limiters()


def _board(*ids):
    return f"{CLIENT}:{SITE}:{','.join(ids)}"


def test_board_parsing():
    client, site, ids = _parse_board(_board("17596", "19013"))
    assert (client, site, ids) == (CLIENT, SITE, ["17596", "19013"])
    with pytest.raises(ValueError):
        _parse_board("turnerconstruction:only-two")


def test_open_mapped_closed_and_missing_skipped():
    pages = {"17596": _page("Traveling Field Engineer"),
             "17976": _page("Project Engineer", org="Turner Construction", city="Phoenix", country="US"),
             "19013": SHELL,            # closed -> shell, no JSON-LD
             "g1": 404}
    jobs = CsodConnector(_board("17596", "17976", "19013", "g1", "99999"),
                         session=_Session(pages)).fetch()
    by = {j.title: j for j in jobs}
    assert sorted(by) == ["Project Engineer", "Traveling Field Engineer"]
    j = by["Traveling Field Engineer"]
    assert j.company == "Turner Construction"
    assert j.location == "Auckland, NZ"
    assert j.description == "Build & ship"
    assert j.source_job_id == "17596"
    assert j.source_url.endswith("/home/requisition/17596?c=turnerconstruction")
    assert by["Project Engineer"].location == "Phoenix, US"


def test_server_error_fails_the_board_instead_of_closing():
    pages = {"17596": _page("Field Engineer"), "e1": 503}
    with pytest.raises(requests.HTTPError):
        CsodConnector(_board("17596", "e1"), session=_Session(pages)).fetch()


def test_parse_requisition_helper():
    assert parse_requisition(SHELL) is None
    assert parse_requisition("<html></html>") is None
    assert parse_requisition(_page("X"))["Title"] == "X"
