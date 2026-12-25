"""Provenance records + official-domain allowlist.

Every datum used by estimators/simulations must carry:
  source_url, retrieved_at (UTC ISO), sha256 of the raw payload, http status.
Gate G1 refuses data without provenance from an allowlisted official domain.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from ..timeutil import now_iso

# Official domains we trust as primary sources. Anything else is rejected
# at gate G1 (data_provenance_ok=False) and logged, never silently used.
OFFICIAL_DOMAINS = {
    "nba.com", "cdn.nba.com", "stats.nba.com", "official.nba.com", "ak-static.cms.nba.com",
    "nfl.com", "static.nfl.com",
    "ncaa.com",
    "api.weather.gov", "weather.gov",
    "external-api.demo.kalshi.co", "demo-api.kalshi.co",
    "espn.com",  # scoreboards only where league official feeds unavailable; flagged in reports
}


@dataclass
class Provenance:
    source_url: str
    retrieved_at: str
    sha256: str
    http_status: int | None = None
    official: bool = False

    def to_dict(self) -> dict:
        return {"source_url": self.source_url, "retrieved_at": self.retrieved_at,
                "sha256": self.sha256, "http_status": self.http_status, "official": self.official}


def domain_of(url: str) -> str:
    from urllib.parse import urlparse
    return urlparse(url).hostname or ""


def is_official(url: str) -> bool:
    d = domain_of(url)
    return any(d == ok or d.endswith("." + ok) for ok in OFFICIAL_DOMAINS)


def make_provenance(url: str, raw: bytes, status: int | None = 200) -> Provenance:
    return Provenance(source_url=url, retrieved_at=now_iso(),
                      sha256=hashlib.sha256(raw).hexdigest(),
                      http_status=status, official=is_official(url))


def freshness_hours(prov: Provenance, *, now: str | None = None) -> float:
    from ..timeutil import hours_between
    return hours_between(prov.retrieved_at, now or now_iso())
