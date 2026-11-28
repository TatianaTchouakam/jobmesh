"""Rate-limit handling for shared-cluster platforms (Workday & friends).

Covers the per-cluster limiter (serialize, pace, cap parallel clusters), the
429 -> RateLimited surfacing (against a real fake server that returns 429),
and the pipeline deferring a rate-limited board to later in the cycle without
ever closing its listings.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import jobmesh.pipeline as pipeline
from jobmesh import storage
from jobmesh.models import Job
from jobmesh.ratelimit import (ClusterLimiter, RateLimited, parse_retry_after,
                               get_limiter, reset_limiters)


# ---------------------------------------------------------------- Retry-After
class _Resp:
    def __init__(self, headers):
        self.headers = headers


def test_parse_retry_after_forms():
    assert parse_retry_after(_Resp({"Retry-After": "30"})) == 30.0
    assert parse_retry_after(_Resp({})) is None
    assert parse_retry_after(_Resp({"Retry-After": "not-a-number"})) is None
    # HTTP-date form: a time in the past clamps to 0, not negative
    past = "Wed, 21 Oct 1990 07:28:00 GMT"
    assert parse_retry_after(_Resp({"Retry-After": past})) == 0.0


# ------------------------------------------------------------- ClusterLimiter
def test_same_cluster_is_paced(monkeypatch):
    # Deterministic virtual clock: no dependence on wall time (robust under load).
    import jobmesh.ratelimit as rl
    clock = [1000.0]
    sleeps = []
    monkeypatch.setattr(rl.time, "monotonic", lambda: clock[0])

    def fake_sleep(d):
        sleeps.append(d)
        clock[0] += d

    monkeypatch.setattr(rl.time, "sleep", fake_sleep)
    lim = rl.ClusterLimiter(min_interval=0.3, max_parallel_clusters=4)
    for _ in range(3):
        with lim.slot("wd5"):
            pass
    paced = [s for s in sleeps if s > 0]
    # first request isn't paced; the next two each wait exactly the interval
    assert len(paced) == 2
    assert all(abs(s - 0.3) < 1e-9 for s in paced)


def test_max_parallel_clusters_is_capped():
    lim = ClusterLimiter(min_interval=0.0, max_parallel_clusters=2)
    active = 0
    peak = 0
    guard = threading.Lock()

    def worker(cluster):
        nonlocal active, peak
        with lim.slot(cluster):
            with guard:
                active += 1
                peak = max(peak, active)
            time.sleep(0.05)
            with guard:
                active -= 1

    ts = [threading.Thread(target=worker, args=(f"wd{i}",)) for i in range(6)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert peak <= 2


# ------------------------------------------------------- fake 429 HTTP server
class _Handler(BaseHTTPRequestHandler):
    fail_times = 0
    _seen = 0

    def log_message(self, *a):
        pass

    def do_POST(self):
        cls = type(self)
        cls._seen += 1
        length = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(length)
        if cls._seen <= cls.fail_times:
            self.send_response(429)
            self.send_header("Retry-After", "0")
            self.end_headers()
            self.wfile.write(b"too many requests")
            return
        body = json.dumps({"total": 1, "jobPostings": [
            {"title": "Engineer", "externalPath": "/job/1",
             "locationsText": "Berlin", "bulletFields": ["R-1"]}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def fake_server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    _Handler._seen = 0
    try:
        yield srv, f"http://127.0.0.1:{srv.server_address[1]}"
    finally:
        srv.shutdown()


def _workday_pointing_at(base_url):
    from jobmesh.connectors.workday import WorkdayConnector

    class _Local(WorkdayConnector):
        @property
        def _base(self):
            return base_url

    return _Local("acme:wd5:AcmeCareers:Acme")


@pytest.fixture(autouse=True)
def _no_real_cooldown(monkeypatch):
    # Keep tests fast: the adaptive cool-down logic runs, but with 0 s pauses.
    monkeypatch.setattr(ClusterLimiter, "BASE_COOLDOWN", 0.0)


def test_workday_raises_ratelimited_on_429(fake_server, monkeypatch):
    reset_limiters()
    monkeypatch.setenv("WORKDAY_MIN_INTERVAL", "0")
    reset_limiters()
    _, base = fake_server
    _Handler.fail_times = 5
    c = _workday_pointing_at(base)
    with pytest.raises(RateLimited) as ei:
        c.fetch()
    assert ei.value.retry_after == 0.0


def test_workday_succeeds_through_limiter(fake_server, monkeypatch):
    monkeypatch.setenv("WORKDAY_MIN_INTERVAL", "0")
    reset_limiters()
    _, base = fake_server
    _Handler.fail_times = 0
    c = _workday_pointing_at(base)
    jobs = c.fetch()
    assert len(jobs) == 1 and jobs[0].title == "Engineer"


# ------------------------------------------------ pipeline defers 429 boards
class _FlakyConnector:
    """429s the first `fail_first` fetches of a board, then succeeds."""
    calls: dict = {}
    fail_first = 1

    def __init__(self, platform, board):
        self.platform, self.board = platform, board

    def fetch(self):
        n = _FlakyConnector.calls.get(self.board, 0) + 1
        _FlakyConnector.calls[self.board] = n
        if self.board == "always429":
            raise RateLimited(retry_after=0.0)
        if n <= _FlakyConnector.fail_first:
            raise RateLimited(retry_after=0.0)
        return [Job(self.platform, self.board, f"{self.board}-1", "Role", "Acme")]


def test_pipeline_defers_and_recovers_429(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "_RL_BACKOFF", [0.0, 0.0, 0.0])
    monkeypatch.setattr(pipeline, "build_connector",
                        lambda p, b: _FlakyConnector(p, b))
    monkeypatch.setenv("INGEST_WORKERS", "4")
    _FlakyConnector.calls = {}
    _FlakyConnector.fail_first = 1
    db = str(tmp_path / "rl.db")
    with storage.session(db) as conn:
        results = pipeline.ingest(conn, {"workday": ["one", "two", "three"]})
        total = storage.count(conn)
    ok = [r for r in results if r.status == "success"]
    assert len(ok) == 3            # each 429'd once, then recovered in a later round
    assert total == 3


def test_persistent_429_fails_without_closing(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "_RL_BACKOFF", [0.0, 0.0, 0.0])
    monkeypatch.setattr(pipeline, "build_connector",
                        lambda p, b: _FlakyConnector(p, b))
    monkeypatch.setenv("INGEST_WORKERS", "1")
    _FlakyConnector.calls = {}
    db = str(tmp_path / "rl2.db")
    with storage.session(db) as conn:
        # seed an open job for the board that will be perpetually rate-limited
        storage.upsert_jobs(conn, [Job("workday", "always429", "keep-1",
                                       "Existing", "Acme")])
        conn.commit()
        results = pipeline.ingest(conn, {"workday": ["always429"]})
        still_open = conn.execute(
            "SELECT is_open FROM jobs WHERE source_board='always429'"
        ).fetchone()[0]
    assert [r.status for r in results] == ["failure"]
    assert "429" in results[0].error
    assert still_open == 1          # a 429 never closes a board's listings


def test_plain_http_429_is_deferred_centrally(tmp_path, monkeypatch):
    """A connector that raises a plain HTTP 429 (no RateLimited) is still
    deferred by the pipeline, not failed in a burst."""
    import requests as _rq

    class _R429:
        status_code = 429
        headers = {"Retry-After": "0"}

    class _Conn:
        calls = {}
        def __init__(self, platform, board):
            self.platform, self.board = platform, board
        def fetch(self):
            n = _Conn.calls.get(self.board, 0) + 1
            _Conn.calls[self.board] = n
            if n == 1:
                raise _rq.HTTPError("429", response=_R429())
            return [Job(self.platform, self.board, f"{self.board}-1", "Role", "Acme")]

    monkeypatch.setattr(pipeline, "_RL_BACKOFF", [0.0, 0.0, 0.0])
    monkeypatch.setattr(pipeline, "build_connector", lambda p, b: _Conn(p, b))
    monkeypatch.setenv("INGEST_WORKERS", "2")
    _Conn.calls = {}
    db = str(tmp_path / "h429.db")
    with storage.session(db) as conn:
        results = pipeline.ingest(conn, {"greenhouse": ["a", "b"]})
    assert [r.status for r in results].count("success") == 2  # recovered after deferral


def test_host_semaphore_caps_concurrency():
    import threading, time as _t
    from jobmesh.ratelimit import host_semaphore, reset_limiters
    import os
    os.environ["GREENHOUSE_MAX_CONCURRENT"] = "3"
    reset_limiters()
    active = 0; peak = 0; g = threading.Lock()
    def worker():
        nonlocal active, peak
        with host_semaphore("greenhouse"):
            with g:
                active += 1; peak = max(peak, active)
            _t.sleep(0.03)
            with g:
                active -= 1
    ts = [threading.Thread(target=worker) for _ in range(10)]
    for t in ts: t.start()
    for t in ts: t.join()
    assert peak <= 3


# ------------------------------------------------ adaptive per-cluster pacing
def test_penalize_pauses_and_widens_only_that_cluster(monkeypatch):
    monkeypatch.setattr(ClusterLimiter, "BASE_COOLDOWN", 30.0)
    lim = ClusterLimiter(min_interval=2.0, max_parallel_clusters=2)
    pause = lim.penalize("wd5", retry_after=None)
    assert pause == 30.0
    assert lim.interval("wd5") > 2.0
    assert lim.interval("wd1") == 2.0            # other clusters untouched
    assert lim.penalize("wd5", retry_after=None) == 60.0   # exponential
    assert lim.penalize("wd5", retry_after=500.0) == 500.0  # Retry-After wins
    assert lim.interval("wd5") <= ClusterLimiter.MAX_INTERVAL


def test_reward_eases_back_after_a_run_of_successes():
    lim = ClusterLimiter(min_interval=2.0, max_parallel_clusters=2)
    lim.penalize("wd3", retry_after=0.0)
    slowed = lim.interval("wd3")
    for _ in range(25):
        lim.reward("wd3")
    assert 2.0 <= lim.interval("wd3") < slowed


def test_workday_retries_the_same_page_after_a_429(fake_server, monkeypatch):
    monkeypatch.setenv("WORKDAY_MIN_INTERVAL", "0")
    reset_limiters()
    _, base = fake_server
    _Handler.fail_times = 1          # one 429, then the page succeeds
    jobs = _workday_pointing_at(base).fetch()
    assert len(jobs) == 1
    assert _Handler._seen == 2       # retried in place, no whole-board restart


# ------------------------------------------------ Workday paging and job ids
def test_workday_job_id_skips_job_type_bullets():
    from jobmesh.connectors.workday import _job_id
    assert _job_id(["Permanent", "JR-71353"], "/job/x_JR-71353") == "JR-71353"
    assert _job_id(["R0123456"], "/job/y") == "R0123456"
    assert _job_id(["Full time"], "/job/z_123") == "/job/z_123"
    assert _job_id([], "/job/w") == "/job/w"


def test_workday_reads_past_the_first_page(monkeypatch):
    """Workday gives the real total on page 1 only (later pages say 0)."""
    from jobmesh.connectors import workday as wd
    monkeypatch.setenv("WORKDAY_MIN_INTERVAL", "0")
    reset_limiters()
    pages = []

    def fake_post(self, url, offset):
        pages.append(offset)
        n = min(wd.PAGE, 45 - offset)
        return {"total": 45 if offset == 0 else 0, "jobPostings": [
            {"title": f"Role {offset + i}", "externalPath": f"/job/p_{offset + i}",
             "bulletFields": ["Permanent", f"JR-{offset + i}"]} for i in range(n)]}

    monkeypatch.setattr(wd.WorkdayConnector, "_post_page", fake_post)
    jobs = wd.WorkdayConnector("acme:wd5:AcmeCareers:Acme").fetch()
    assert len(jobs) == 45 and len({j.uid for j in jobs}) == 45
    assert pages == [0, 20, 40]


def test_workday_board_over_time_budget_is_set_aside(monkeypatch):
    """A board that runs past its budget is deferred whole, never returned
    partially (a partial board would close real postings)."""
    from jobmesh.connectors import workday as wd
    monkeypatch.setenv("WORKDAY_MIN_INTERVAL", "0")
    monkeypatch.setattr(wd, "BOARD_BUDGET_S", -1.0)
    reset_limiters()
    with pytest.raises(RateLimited):
        wd.WorkdayConnector("acme:wd5:AcmeCareers:Acme").fetch()
