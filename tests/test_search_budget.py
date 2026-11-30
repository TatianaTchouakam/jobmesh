"""Search, count and facet queries stay bounded on a large index."""
import os
import sqlite3

os.environ.setdefault("SECRET_KEY", "test-secret-please-change")

from fastapi.testclient import TestClient

import jobmesh.api as api
from jobmesh import storage

client = TestClient(api.app)


def test_company_and_location_filters_use_prefix_match():
    r = client.get("/jobs", params={"company": "Acm", "limit": 50}).json()
    assert r["count"] > 0 and all("Acme" in j["company"] for j in r["results"])
    r = client.get("/jobs", params={"location": "Berl", "limit": 50}).json()
    assert r["count"] > 0 and all("Berlin" in j["location"] for j in r["results"])
    r = client.get("/jobs", params={"q": "engineer", "company": "Acme",
                                    "location": "Berlin"}).json()
    assert r["count"] > 0
    assert all(j["company"] == "Acme GmbH" for j in r["results"])
    assert client.get("/jobs", params={"company": "Nosuchco"}).json()["count"] == 0


def test_listing_falls_back_and_count_caps_when_over_budget(monkeypatch):
    def slow(*a, **k):
        raise sqlite3.OperationalError("interrupted")
    monkeypatch.setattr(storage, "search", slow)
    monkeypatch.setattr(storage, "count", slow)
    r = client.get("/jobs", params={"workplace_type": "remote", "limit": 5}).json()
    assert r["total_capped"] is True
    r = client.get("/jobs", params={"limit": 5}).json()
    assert r["count"] == 5            # index-order fallback still lists jobs


def test_facets_partial_when_over_budget(monkeypatch):
    def slow(*a, **k):
        raise sqlite3.OperationalError("interrupted")
    monkeypatch.setattr(storage, "facets", slow)
    r = client.get("/facets", params={"keyword": "engineer"}).json()
    assert r["partial"] is True and r["total"] > 0


def test_facets_unfiltered_answers_immediately():
    r = client.get("/facets").json()
    assert "total" in r


def test_listing_never_errors_when_everything_is_over_budget(monkeypatch):
    def slow(*a, **k):
        raise sqlite3.OperationalError("interrupted")
    for name in ("search", "search_recent", "count"):
        monkeypatch.setattr(storage, name, slow)
    r = client.get("/jobs", params={"company": "Google"})
    assert r.status_code == 200 and r.json()["count"] == 0
