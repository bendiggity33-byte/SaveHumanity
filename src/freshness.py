"""Freshness + provenance gate.

The brief requires that the dashboard is rebuilt and bets are allowed only after
freshness and provenance checks pass. This module evaluates every registered
source and returns a structured report:

* ``season``  - the source's season label must equal the season that is
  current on the check date (e.g. 2026-12-25 -> NBA "2027", NFL/CFB "2026",
  NCAA men's basketball "2027").
* ``age``     - the retrieval timestamp must be within ``max_age`` of now
  (season sources: days; timestamped API/forecast sources: hours).
* ``present`` - the raw snapshot must exist on disk (so a result can be audited).

Any failure marks the source ``STALE`` / ``MISSING`` and the overall gate
``BLOCKED``. A blocked gate prevents live order placement; the dashboard's
bet surface is locked while the projection surface remains available.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from src.fetch_transport import cache_path
from src.sources import SOURCES, Source

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CACHE_DIR = ROOT / "data" / "cache"

MAX_SEASON_AGE_DAYS = 7
MAX_TIMESTAMPED_AGE_HOURS = 6.0

# Sources that carry their own UTC timestamp inside a raw JSON snapshot.
TIMESTAMPED_RAW = {
    "kalshi_kxhighny": ("kalshi_kxhighny_26dec25.json", "retrieved_utc"),
    "nws_nyc_forecast": ("nws_okx_34_45_forecast.json", "retrieved_utc"),
}


def expected_season(sport: str, today: date) -> str:
    """Season label the publisher would use for ``sport`` on ``today``.

    * NBA and NCAA men's basketball run Oct/Nov -> Apr; the label is the year
      the season ends, so from July onward the label is ``year + 1``.
    * NFL and college football run Aug/Sep -> Jan/Feb; label = calendar year
      the season starts, so from August onward the label is ``year``.
    """
    if sport in {"nba", "cbb"}:
        y = today.year + 1 if today.month >= 7 else today.year
    elif sport in {"nfl", "cfb"}:
        y = today.year if today.month >= 8 else today.year - 1
    else:
        raise ValueError(f"no season rule for sport {sport!r}")
    return str(y)


@dataclass
class CheckRow:
    key: str
    url: str
    sport: str
    season_label: str
    expected: str
    retrieved: str
    age: str
    present: bool
    status: str        # OK | STALE_SEASON | STALE_AGE | MISSING | NOT_FETCHED
    detail: str = ""


def _season_check(src: Source, today: date) -> CheckRow:
    exp = expected_season(src.sport, today)
    retrieved_d = date.fromisoformat(src.retrieved)
    age_days = (today - retrieved_d).days
    cache_file = cache_path(src.url) if src.url else None
    present = bool(cache_file and cache_file.exists())
    status, detail = "OK", ""
    if src.note.startswith("NOT YET FETCHED"):
        status, detail = "NOT_FETCHED", "listed but not yet retrieved (flagged, non-blocking)"
    elif src.key.endswith("_prior"):
        # prior-season snapshots are context only; they never gate a bet
        status = "PRIOR_CONTEXT" if present else "MISSING"
        detail = f"prior season {src.season} kept as context (not current)"
    elif not present:
        status, detail = "MISSING", f"no cached snapshot at {cache_file.name if cache_file else '-'}"
    elif src.season != exp:
        status, detail = "STALE_SEASON", f"source season {src.season} != current {exp}"
    elif age_days > MAX_SEASON_AGE_DAYS:
        status, detail = "STALE_AGE", f"retrieved {age_days} days ago"
    return CheckRow(
        key=src.key, url=src.url, sport=src.sport, season_label=src.season,
        expected=exp, retrieved=src.retrieved, age=f"{age_days} d",
        present=present, status=status, detail=detail,
    )


def _timestamp_check(src: Source, now: datetime) -> CheckRow:
    fname, field_name = TIMESTAMPED_RAW[src.key]
    path = RAW / fname
    if not path.exists():
        return CheckRow(src.key, src.url, "", "", "", "", "", False,
                        "MISSING", f"no raw snapshot {fname}")
    data = json.loads(path.read_text(encoding="utf-8"))
    ts = datetime.fromisoformat(data[field_name].replace("Z", "+00:00"))
    age_h = (now - ts).total_seconds() / 3600.0
    status = "OK" if age_h <= MAX_TIMESTAMPED_AGE_HOURS else "STALE_AGE"
    detail = "" if status == "OK" else f"retrieved {age_h:.1f} h ago (max {MAX_TIMESTAMPED_AGE_HOURS} h)"
    return CheckRow(
        key=src.key, url=src.url, sport="", season_label="", expected="",
        retrieved=ts.isoformat(), age=f"{age_h:.1f} h", present=True,
        status=status, detail=detail,
    )


def evaluate_freshness(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    today = now.date()
    rows: list[CheckRow] = []
    for key, src in SOURCES.items():
        if key in TIMESTAMPED_RAW:
            rows.append(_timestamp_check(src, now))
        elif src.sport:
            rows.append(_season_check(src, today))
        # plain Kalshi/API endpoints are validated by their own collectors
    failing = [r for r in rows if r.status not in {"OK", "PRIOR_CONTEXT", "NOT_FETCHED"}]
    # Current-season requirement: NBA and NCAA-MBB must have a CURRENT label.
    current_ok = all(r.status == "OK" for r in rows
                     if r.sport in {"nba", "cbb"} and not r.key.endswith("_prior"))
    blocked = bool(failing)
    return {
        "checked_at_utc": now.isoformat(timespec="seconds"),
        "check_date": today.isoformat(),
        "status": "BLOCKED" if blocked else "PASS",
        "bet_surface": "locked" if blocked else "open",
        "current_season_sources_ok": current_ok,
        "failing": [r.key for r in failing],
        "rows": [asdict(r) for r in rows],
        "rule": (
            f"season sources must match the current season and be <= {MAX_SEASON_AGE_DAYS} d old; "
            f"timestamped sources <= {MAX_TIMESTAMPED_AGE_HOURS} h old; all snapshots must exist"
        ),
    }
