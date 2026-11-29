"""Bundesagentur connector -- offline: one query per federal state, merged."""
import pytest

import jobmesh.connectors.bundesagentur as ba


class _Resp:
    def __init__(self, js, status=200):
        self._js, self.status_code = js, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(str(self.status_code))

    def json(self):
        return self._js


class _Session:
    def __init__(self, fail_state=None):
        self.headers = {}
        self.fail_state = fail_state

    def get(self, url, params=None, timeout=None):
        st, page = params.get("wo"), params["page"]
        if st == self.fail_state:
            return _Resp({}, status=503)
        if page > 1:
            return _Resp({"ergebnisliste": []})
        rows = [{"refnr": f"{st}-1", "titel": "Koch", "arbeitgeber": "A"},
                {"refnr": "shared-1", "titel": "Fahrer", "arbeitgeber": "B"}]
        return _Resp({"ergebnisliste": rows})


def test_one_query_per_state_merged_without_duplicates(monkeypatch):
    monkeypatch.setattr(ba, "STATES", ["Bayern", "Berlin"])
    jobs = ba.BundesagenturConnector("all", session=_Session()).fetch()
    ids = sorted(j.source_job_id for j in jobs)
    assert ids == ["Bayern-1", "Berlin-1", "shared-1"]


def test_a_failed_state_fails_the_board(monkeypatch):
    monkeypatch.setattr(ba, "STATES", ["Bayern", "Berlin"])
    with pytest.raises(RuntimeError):
        ba.BundesagenturConnector("all", session=_Session(fail_state="Berlin")).fetch()
