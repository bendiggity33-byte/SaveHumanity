"""Official-source registry, provenance & freshness gates, schedule/rest/travel,
injury-report ingestion with PDF diffing.

Every datum used by the model must resolve to an entry here with a URL so that
no number enters the pipeline without a traceable source. Items that could not
be refreshed (network blocked, PDF changed, etc.) are marked stale=True and are
reported in the "Flagged for Review" section — they never silently pass.
"""
from __future__ import annotations
import hashlib, json, math, re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ---------------------------------------------------------------- sources ---
OFFICIAL_SOURCES = {
    "nba_schedule": "https://official.nba.com/nba-injury-report-2025-26-season/",
    "nba_injury_pdf_dir": "https://ak-static.cms.nba.com/referee/injury/",
    "nba_stats_traditional": "https://www.nba.com/stats/teams/boxscores-traditional",
    "nba_stats_advanced": "https://www.basketball-reference.com/leagues/NBA_2026_advanced.html",
    "nba_standings": "https://www.nba.com/standings",
    "ncaa_mbb_stats": "https://www.ncaa.com/stats/basketball-men/d1",
    "ncaa_wbb_stats": "https://www.ncaa.com/stats/basketball-women/d1",
    "nfl_stats": "https://www.nfl.com/stats/team-stats/",
    "ncaaf_stats": "https://www.ncaa.com/stats/football/fbs",
    "kalshi_markets": "https://docs.kalshi.com/api-reference/market/get-markets",
    "kalshi_demo": "https://docs.kalshi.com/getting_started/demo_env",
    "weather_nws": "https://www.weather.gov/documentation/services-web-api",
    "crypto_price": "https://api.coinbase.com/v2/prices/BTC-USD/spot",
}

FRESHNESS_WINDOWS = {  # hours
    "schedule": 12, "standings": 24, "team_stats": 48,
    "injuries": 1, "markets": 0.25, "weather": 3,
}

@dataclass
class Provenance:
    key: str
    url: str
    retrieved_at: str
    sha256: str = ""
    stale: bool = False
    note: str = ""

    def fresh(self, max_hours: float) -> bool:
        try:
            t = datetime.fromisoformat(self.retrieved_at.replace("Z", "+00:00"))
        except Exception:
            return False
        return (datetime.now(timezone.utc) - t) <= timedelta(hours=max_hours)

def provenance_gate(items: list[Provenance], max_hours: float) -> dict:
    """Gate: every input has a URL, and every input is within its freshness window."""
    missing = [p.key for p in items if not p.url]
    stale = [p.key for p in items if p.stale or not p.fresh(max_hours)]
    return {"passed": not missing and not stale, "missing_url": missing,
            "stale": stale, "checked": len(items), "max_hours": max_hours}

# --------------------------------------------------------- schedule / rest ---
@dataclass
class Game:
    date: str
    home: str
    away: str
    home_score: int | None = None
    away_score: int | None = None
    quarters: dict = field(default_factory=dict)   # {"h":[..],"a":[..]}
    status: str = "scheduled"
    venue: str = ""
    tip_utc: str = ""

def rest_profile(team: str, date: str, games: list[Game]) -> dict:
    """Rest days, back-to-back flag, 3-in-4 flag from the official schedule."""
    d = datetime.fromisoformat(date).date()
    prior = sorted({g.date for g in games
                    if team in (g.home, g.away) and g.date < date
                    and g.status in ("final", "scheduled")})
    if not prior:
        return {"team": team, "rest_days": None, "b2b": False, "in_3_of_4": False,
                "last_game": None, "note": "no prior games in schedule window"}
    last = datetime.fromisoformat(prior[-1]).date()
    rest = (d - last).days - 1
    window = [(d - timedelta(days=k)) for k in (1, 2, 3)]
    count = sum(1 for day in window if day.isoformat() in prior)
    return {"team": team, "rest_days": rest, "b2b": rest <= 0,
            "in_3_of_4": count >= 2, "last_game": prior[-1],
            "games_last_3_days": count}

_ARENAS = {  # measured arena coordinates (degrees) — sources: team arena pages
    "BOS": (42.3662, -71.0621), "NYK": (40.7505, -73.9934),
    "LAL": (34.0430, -118.2673), "GSW": (37.7679, -122.3874),
    "MIA": (25.7814, -80.1870), "PHI": (39.9012, -75.1720),
    "OKC": (35.4634, -97.5151), "MIN": (44.9795, -93.2761),
    "DEN": (39.7487, -105.0077), "SAS": (29.4270, -98.4375),
    "DAL": (32.7905, -96.8103), "HOU": (29.7508, -95.3621),
}

def travel_km(from_team: str, to_team: str) -> float | None:
    a, b = _ARENAS.get(from_team), _ARENAS.get(to_team)
    if not a or not b: return None
    R = 6371.0
    p1, l1 = map(math.radians, a); p2, l2 = map(math.radians, b)
    dp, dl = p2 - p1, l2 - l1
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * R * math.asin(math.sqrt(h)), 1)

def travel_profile(team: str, venue_team: str, date: str, games: list[Game]) -> dict:
    prev = sorted((g for g in games if team in (g.home, g.away) and g.date < date),
                  key=lambda g: g.date)
    if not prev:
        return {"team": team, "travel_km": None, "note": "no prior venue"}
    last_home = prev[-1].home if prev[-1].home != team else prev[-1].home
    km = travel_km(last_home, venue_team)
    return {"team": team, "from": last_home, "to": venue_team, "travel_km": km,
            "time_zones": None}

# ----------------------------------------------------------------- injuries ---
def pdf_text_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

_STATUS_RE = re.compile(r"\b(Out|Doubtful|Questionable|Probable|Available)\b")

def diff_injury_reports(prev_text: str, curr_text: str) -> dict:
    """Line-level + status-change diff between two consecutive official reports."""
    def statuses(text: str) -> dict[str, str]:
        out = {}
        for line in text.splitlines():
            m = _STATUS_RE.search(line)
            if m:
                # the entity key is everything before the status field, so a
                # status change is detected as a change, not as add+remove
                head = line.split("|")[0] if "|" in line else line
                key = re.sub(r"\s+", " ", head).strip()[:60]
                out[key] = m.group(1)
        return out
    a, b = statuses(prev_text), statuses(curr_text)
    changed = {k: (a.get(k), b[k]) for k in b if a.get(k) != b[k]}
    return {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)),
            "status_changes": changed, "n_changes": len(changed)}

def save_injury_pdf(data: bytes, out_dir: str | Path, ts: str) -> tuple[Path, str]:
    """Store the PDF with its timestamp; return (path, sha256)."""
    from .naming import hash_name
    d = Path(out_dir); d.mkdir(parents=True, exist_ok=True)
    h = pdf_text_hash(data)
    p = d / hash_name(f"injury-report-{ts}", data, "pdf")
    p.write_bytes(data)
    meta = p.with_suffix(".json")
    meta.write_text(json.dumps({"retrieved_at": ts, "sha256": h,
                                "bytes": len(data),
                                "source": OFFICIAL_SOURCES["nba_injury_pdf_dir"]},
                               indent=2))
    return p, h

# --------------------------------------------------------------- sample data ---
def load_json(path: str | Path, default=None):
    p = Path(path)
    if not p.exists(): return default
    return json.loads(p.read_text())
