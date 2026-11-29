"""Add a career page by URL: platform detection and the /sources/add flow."""
import os

os.environ.setdefault("SECRET_KEY", "test-secret-please-change")

import pytest
from fastapi.testclient import TestClient

import jobmesh.api as api
import jobmesh.connectors as connectors
from jobmesh import storage
from jobmesh.addsource import detect
from jobmesh.models import Job


@pytest.mark.parametrize("url,expected", [
    ("https://boards.greenhouse.io/gitlab", ("greenhouse", "gitlab")),
    ("job-boards.greenhouse.io/acme/jobs/123", ("greenhouse", "acme")),
    ("https://jobs.lever.co/acme?team=x", ("lever", "acme")),
    ("https://jobs.ashbyhq.com/acme", ("ashby", "acme")),
    ("https://careers.smartrecruiters.com/AcmeGroup", ("smartrecruiters", "AcmeGroup")),
    ("https://apply.workable.com/acme/", ("workable", "acme")),
    ("https://acme.jobs.personio.de/", ("personio", "acme")),
    ("https://acme.bamboohr.com/careers", ("bamboohr", "acme")),
    ("https://join.com/companies/acme", ("join", "acme")),
    ("https://acme.wd5.myworkdayjobs.com/en-US/AcmeCareers/job/x", ("workday", "acme:wd5:AcmeCareers")),
    ("https://acme.wd1.myworkdayjobs.com/wday/cxs/x", None),
    ("https://localiza.gupy.io/jobs/123", ("gupy", "localiza")),
    ("https://example.com/careers", None),
    ("", None),
])
def test_detect(url, expected):
    assert detect(url) == expected


class _Fake:
    def __init__(self, platform, board):
        self.platform, self.board = platform, board

    def fetch(self):
        if self.board == "empty":
            return []
        if self.board == "broken":
            raise RuntimeError("404")
        return [Job(self.platform, self.board, str(i), f"Engineer {i}", "Acme",
                    location="Berlin", source_url=f"https://x/{i}") for i in range(3)]


@pytest.fixture
def client(tmp_path, monkeypatch):
    db = str(tmp_path / "add.db")
    with storage.session(db):
        pass
    monkeypatch.setattr(api, "DB_PATH", db)
    monkeypatch.setattr(connectors, "build_connector", lambda p, b: _Fake(p, b))
    api._add_hits.clear()
    return TestClient(api.app), db


def test_add_then_already_indexed_and_refreshed(client):
    c, db = client
    r = c.post("/sources/add", json={"url": "https://jobs.ashbyhq.com/newco-test"})
    assert r.status_code == 201
    d = r.json()
    assert d["status"] == "added" and d["platform"] == "ashby" and d["open_jobs"] == 3
    assert d["sample"][0]["title"] == "Engineer 0"
    again = c.post("/sources/add", json={"url": "https://jobs.ashbyhq.com/newco-test"}).json()
    assert again["status"] == "already_indexed" and again["open_jobs"] == 3
    with storage.session(db) as conn:
        assert storage.user_sources(conn) == {"ashby": ["newco-test"]}
        merged = storage.merge_boards({"ashby": ["a"]}, storage.user_sources(conn))
        assert merged == {"ashby": ["a", "newco-test"]}


def test_unsupported_empty_and_broken(client):
    c, _ = client
    r = c.post("/sources/add", json={"url": "https://example.com/jobs"})
    assert r.status_code == 422 and "supported_platforms" in r.json()
    assert c.post("/sources/add", json={"url": "https://jobs.lever.co/empty"}).json()["status"] == "no_open_jobs"
    assert c.post("/sources/add", json={"url": "https://jobs.lever.co/broken"}).json()["status"] == "not_found"


def test_rate_limit(client):
    c, _ = client
    codes = [c.post("/sources/add", json={"url": f"https://jobs.lever.co/co{i}"}).status_code
             for i in range(api._ADD_PER_IP + 1)]
    assert codes[-1] == 429


def test_add_page_served(client):
    c, _ = client
    r = c.get("/add")
    assert r.status_code == 200 and "Add a career page" in r.text
