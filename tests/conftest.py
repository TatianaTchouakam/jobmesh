import os as _os
import tempfile as _tempfile

# The API tests read a database. A fresh clone has none (the real index lives
# on the server's disk), so unless JOBMESH_TEST_USE_LOCAL_DB is set we point
# the app at a temporary database seeded with a small, realistic sample.
if not _os.environ.get("JOBMESH_TEST_USE_LOCAL_DB"):
    _os.environ["JOBMESH_DB"] = _os.path.join(_tempfile.mkdtemp(), "test.db")
    from jobmesh import storage as _storage
    from jobmesh.models import Job as _Job

    def _seed(db: str) -> None:
        jobs = []
        rows = [
            ("Data Engineer", "Acme GmbH", "Berlin, Germany", "Full-time", "€60,000 – €75,000"),
            ("Senior Data Engineer", "Acme GmbH", "Berlin, Germany", "Full-time", None),
            ("Data Analyst", "Beta AG", "Munich, Germany", "Part-time", None),
            ("Machine Learning Engineer", "Gamma SAS", "Paris, France", "Full-time", "€55k"),
            ("Software Engineer", "Delta Inc", "Remote", "Full-time", None),
            ("Product Manager", "Epsilon Ltd", "London, United Kingdom", "Contract", None),
            ("Data Scientist", "Zeta BV", "Amsterdam, Netherlands", "Full-time", None),
            ("Backend Developer", "Eta GmbH", "Hamburg, Germany", "Full-time", None),
        ]
        for i, (title, company, loc, et, sal) in enumerate(rows * 3):
            jobs.append(_Job(
                "greenhouse", f"board{i % 4}", f"job-{i}", title, company,
                location=loc, description=f"{title} at {company}. Python, SQL.",
                source_url=f"https://example.org/jobs/{i}",
                apply_url=f"https://example.org/jobs/{i}/apply",
                employment_type=et, salary=sal,
                posted_at="2026-11-20T09:00:00+00:00",
                remote=(loc == "Remote")))
        with _storage.session(db) as conn:
            _storage.upsert_jobs(conn, jobs)
            # one board read again without one posting -> a detected closure
            seen = {j.uid for j in jobs if j.source_board == "board0"} - {jobs[0].uid}
            _storage.close_absent(conn, "greenhouse", "board0", seen)
            _storage.log_fetch(conn, "greenhouse", "board0", "success", job_count=len(seen))
            _storage.set_meta(conn, "last_ingest_finished", "2026-11-29T10:00:00Z")

    _seed(_os.environ["JOBMESH_DB"])

import os as _os
# Neutralize cluster rate-limit pacing during tests (the dedicated ratelimit
# tests construct their own ClusterLimiter with explicit intervals).
_os.environ.setdefault("CLUSTER_MIN_INTERVAL", "0")
_os.environ.setdefault("CLUSTER_MAX_PARALLEL", "32")
try:
    import jobmesh.ratelimit as _rl
    _rl.reset_limiters()
except Exception:
    pass
"""Disable rate-limit *enforcement* during the test suite (headers still set),
so the volume of test requests never trips a 429. The dedicated rate-limit
test re-enables it locally with a low limit."""
import jobmesh.api as _api
_api.RATE_LIMIT_ENABLED = False
