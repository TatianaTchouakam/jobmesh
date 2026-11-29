"""JobTech connector -- offline: nationwide query plus one query per county."""
import jobmesh.connectors.jobtech as jt


class _Resp:
    def __init__(self, js):
        self._js, self.status_code = js, 200

    def raise_for_status(self):
        pass

    def json(self):
        return self._js


class _Session:
    def __init__(self):
        self.headers = {}
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append(dict(params))
        if params["offset"] > 0:
            return _Resp({"hits": []})
        reg = params.get("region", "all")
        return _Resp({"hits": [{"id": f"{reg}-1", "headline": "Kock"},
                               {"id": "shared", "headline": "Lärare"}]})


def test_queries_each_region_and_merges(monkeypatch):
    monkeypatch.setattr(jt, "REGIONS", ["01", "14"])
    s = _Session()
    jobs = jt.JobTechConnector("all", session=s).fetch()
    assert sorted(j.source_job_id for j in jobs) == ["01-1", "14-1", "all-1", "shared"]
    assert sorted(c.get("region", "-") for c in s.calls if c["offset"] == 0) == ["-", "01", "14"]
