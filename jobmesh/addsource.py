"""Add a company career page or job board from its public URL.

Given the link a person sees in their browser (``https://jobs.lever.co/acme``,
``https://acme.wd5.myworkdayjobs.com/en-US/Careers`` ...), recognise the hiring
platform, derive the board token the connector expects, read the board once
to prove it has open jobs, and remember it so every scheduled refresh keeps it
up to date. Only platforms with a keyless public route are accepted, and the
read goes through the normal connector (robots.txt, pacing, JobmeshBot).
"""

from __future__ import annotations

import re
from typing import Optional
from urllib.parse import urlparse

_SLUG = r"([A-Za-z0-9][A-Za-z0-9_.-]*)"

# (platform, host regex, path regex). The first group that matches is the
# board token; Workday is handled separately (it needs host + path parts).
_RULES = [
    ("greenhouse", r"^(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io$", rf"^/(?:embed/job_board\?for=)?{_SLUG}"),
    ("lever", r"^jobs(?:\.eu)?\.lever\.co$", rf"^/{_SLUG}"),
    ("ashby", r"^jobs\.ashbyhq\.com$", rf"^/{_SLUG}"),
    ("smartrecruiters", r"^(?:careers|jobs)\.smartrecruiters\.com$", rf"^/{_SLUG}"),
    ("workable", r"^apply\.workable\.com$", rf"^/{_SLUG}"),
    ("jobvite", r"^jobs\.jobvite\.com$", rf"^/{_SLUG}"),
    ("join", r"^join\.com$", rf"^/companies/{_SLUG}"),
]
_SUBDOMAIN_RULES = [
    ("recruitee", r"^{s}\.recruitee\.com$"),
    ("personio", r"^{s}\.jobs\.personio\.(?:de|com)$"),
    ("teamtailor", r"^{s}\.teamtailor\.com$"),
    ("bamboohr", r"^{s}\.bamboohr\.com$"),
    ("breezy", r"^{s}\.breezy\.hr$"),
    ("pinpoint", r"^{s}\.pinpointhq\.com$"),
    ("gupy", r"^{s}\.gupy\.io$"),
]
_WORKDAY_HOST = re.compile(r"^([a-z0-9-]+)\.(wd\d{1,3})\.myworkdayjobs\.com$", re.I)
_LOCALE = re.compile(r"^[a-z]{2}(?:-[A-Z]{2})?$")

SUPPORTED = sorted({r[0] for r in _RULES} | {r[0] for r in _SUBDOMAIN_RULES} | {"workday"})


def detect(url: str) -> Optional[tuple[str, str]]:
    """``(platform, board)`` for a supported career-page URL, else None."""
    url = (url or "").strip()
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url
    u = urlparse(url)
    host = (u.hostname or "").lower()
    path = u.path or "/"
    if u.query and "for=" in u.query:                 # greenhouse embed
        path = f"{path}?{u.query}"

    m = _WORKDAY_HOST.match(host)
    if m:
        tenant, wd = m.group(1), m.group(2).lower()
        parts = [p for p in path.split("/") if p]
        if parts and _LOCALE.match(parts[0]):
            parts = parts[1:]
        if not parts or parts[0] in ("wday", "job", "login"):
            return None
        return "workday", f"{tenant}:{wd}:{parts[0]}"

    for platform, host_re, path_re in _RULES:
        if re.match(host_re, host):
            pm = re.match(path_re, path)
            if pm and pm.group(1).lower() not in ("embed", "jobs", "job", "api"):
                return platform, pm.group(1)
            return None

    for platform, pattern in _SUBDOMAIN_RULES:
        hm = re.match(pattern.format(s=_SLUG), host)
        if hm and hm.group(1).lower() not in ("www", "app", "api"):
            return platform, hm.group(1)
    return None
