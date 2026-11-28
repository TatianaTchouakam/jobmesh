"""UltiPro connector -- offline: seeded posting ids -> embedded posting object."""
import json

import pytest
import requests

from jobmesh.connectors.ultipro import (UltiProConnector, _parse_board,
                                        company_from_page, parse_opportunity)
from jobmesh.ratelimit import reset_limiters

HOST, TENANT, JB = "recruiting2.ultipro.com", "ACM1000ACME", "3547e0e8-aaaa-bbbb-cccc-92095b904467"
ROBOTS = ("User-agent: *\nDisallow: /\nAllow: */JobBoard/\n"
          "Disallow: */JobBoardView\n")


def _page(title, closed=False, workplace=1):
    opp = {"Id": "x", "Title": title, "FullTime": True, "JobCategoryName": "Fabrication",
           "Locations": [{"Address": {"City": "Alexandria", "State": {"Code": "MN"},
                                      "Country": {"Name": "United States"}}}],
           "PostedDate": "2026-10-22T12:38:55.658Z", "RequisitionNumber": f"REQ-{title[:3]}",
           "Description": "<p>Build &amp; ship</p>", "OpportunityIsClosed": closed,
           "JobLocationType": workplace}
    return ("<html><script>var navHeader = React.createElement(RecNavHeader, "
            "{ logoHref: 'https://www.acme-tools.com/', });</script><script>$(function () {"
            f" var opportunity = new US.Opportunity.CandidateOpportunityDetail({json.dumps(opp)});"
            " });</script></html>")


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
        oid = url.rsplit("=", 1)[-1]
        page = self._pages.get(oid, "missing")
        if isinstance(page, int):
            return _Resp("", status=page)
        if page == "missing":
            return _Resp("<html>no posting</html>")   # loads, but no posting
        return _Resp(page)


@pytest.fixture(autouse=True)
def _fast(monkeypatch):
    monkeypatch.setenv("ULTIPRO_MIN_INTERVAL", "0")
    reset_limiters()


def _board(*ids):
    return f"{HOST}:{TENANT}:{JB}:{','.join(ids)}"


def test_board_parsing():
    host, tenant, jb, ids = _parse_board(_board("a", "b"))
    assert (host, tenant, jb, ids) == (HOST, TENANT, JB, ["a", "b"])
    with pytest.raises(ValueError):
        _parse_board("recruiting2.ultipro.com:only-two")


def test_open_postings_mapped_closed_and_missing_skipped():
    pages = {"o1": _page("CNC Router"), "o2": _page("Welder", workplace=2),
             "c1": _page("Old Role", closed=True), "g1": 404}
    jobs = UltiProConnector(_board("o1", "o2", "c1", "g1", "m1"),
                            session=_Session(pages)).fetch()
    by = {j.title: j for j in jobs}
    assert sorted(by) == ["CNC Router", "Welder"]
    j = by["CNC Router"]
    assert j.company == "Acme Tools"
    assert j.location == "Alexandria, MN, United States"
    assert j.employment_type == "Full-time" and j.workplace_type == "onsite"
    assert j.description == "Build & ship"
    assert j.source_job_id == "REQ-CNC"
    assert j.source_url.endswith("/OpportunityDetail?opportunityId=o1")
    assert by["Welder"].remote is True


def test_server_error_fails_the_board_instead_of_closing():
    pages = {"o1": _page("CNC Router"), "e1": 503}
    with pytest.raises(requests.HTTPError):
        UltiProConnector(_board("o1", "e1"), session=_Session(pages)).fetch()


def test_helpers():
    assert parse_opportunity("<html></html>") is None
    assert parse_opportunity(_page("X"))["Title"] == "X"
    assert company_from_page("<html></html>", "ACM1000ACME") == "ACM1000ACME"
