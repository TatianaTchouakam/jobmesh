"""Offline tests for the Job Bank (Canada) connector."""
from __future__ import annotations

import pytest

import jobmesh.connectors.jobbank as jb
from jobmesh.connectors.jobbank import JobBankConnector, parse_results

ART = '''<article id="article-{id}" class="action-buttons"><a href="/jobsearch/jobposting/{id}">
<h3 class="title"><span class="flag"><span class="telework">{tw}</span></span>
<span class="noctitle"> {title} </span></h3><ul class="list-unstyled">
<li class="date">November 27, 2026 </li><li class="business">ACME &amp; Sons LTD</li>
<li class="location"><span class="wb-inv">Location</span> Winnipeg (MB) </li>
<li class="salary"><span class="wb-inv"></span> Salary $24.00 hourly</li></ul></a></article>'''


def _page(*rows):
    return f'<span class="found" id="results-count">{len(rows)}</span>' + "".join(
        ART.format(id=i, title=t, tw=w) for i, t, w in rows)


class _Resp:
    def __init__(self, text, code=200): self.text = text; self.status_code = code
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


class _Session:
    def __init__(self, pages): self.headers = {}; self.pages = pages; self.calls = []
    def get(self, url, params=None, timeout=None):
        self.calls.append(dict(params))
        key = (params["fprov"], int(params.get("page", 1)))
        return _Resp(self.pages.get(key, '<span id="results-count">0</span>'))


@pytest.fixture(autouse=True)
def _no_delay(monkeypatch):
    monkeypatch.setattr(jb, "CRAWL_DELAY", 0.0)


def test_parse_results_fields():
    rows = parse_results(_page(("1", "floor covering installer", "On site")))
    assert rows == [{"id": "1", "title": "floor covering installer", "date": "2026-11-27",
                     "employer": "ACME & Sons LTD", "location": "Winnipeg (MB)",
                     "salary": "$24.00 hourly", "telework": "on site"}]


def test_fetch_pages_provinces_and_dedup():
    pages = {("MB", 1): _page(("1", "cook", "On site"), ("2", "dev", "Remote")),
             ("MB", 2): _page(("2", "dev", "Remote")),
             ("PE", 1): _page(("3", "nurse", "Hybrid"))}
    s = _Session(pages)
    jobs = JobBankConnector("MB+PE", session=s).fetch()
    assert [j.source_job_id for j in jobs] == ["1", "2", "3"]
    assert all(c["fsrc"] == "16" for c in s.calls)
    j = jobs[0]
    assert j.location == "Winnipeg, MB, Canada" and j.company == "ACME & Sons LTD"
    assert j.salary == "$24.00 hourly" and j.source_board == "MB+PE"
    assert j.source_url == "https://www.jobbank.gc.ca/jobsearch/jobposting/1"
    assert jobs[1].remote is True and jobs[2].workplace_type == "hybrid"


def test_unknown_province_and_bad_page_raise():
    with pytest.raises(ValueError):
        JobBankConnector("XX").fetch()
    with pytest.raises(RuntimeError):
        JobBankConnector("MB", session=_Session({("MB", 1): "<html>maintenance</html>"})).fetch()


def test_short_read_fails_board():
    big = _page(("1", "cook", "On site")).replace('results-count">1', 'results-count">50')
    with pytest.raises(RuntimeError):
        JobBankConnector("MB", session=_Session({("MB", 1): big})).fetch()
