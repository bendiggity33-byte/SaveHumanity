"""Configuration. Demo-only by construction: production hosts are refused.

FILE-ID: sha256("src/savehumanity/config.py")[:12]  (see docs/FILE_IDENTIFIERS.md)
Sources: Kalshi docs API Environments https://docs.kalshi.com/getting_started/api_environments
"""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Kalshi demo hosts (read host for GET, trading host for writes) — verified in docs [3][4] search.
KALSHI_DEMO_READ = "https://external-api-read.demo.kalshi.co/trade-api/v2"
KALSHI_DEMO_TRADE = "https://external-api.demo.kalshi.co/trade-api/v2"
KALSHI_DEMO_WS = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
_PROD_MARKERS = ("api.kalshi.com", "external-api.kalshi.com", "external-api-read.kalshi.com")

LEAGUES = {
    "NBA":       dict(espn_slug="basketball/nba",                margin_sd=12.0, home_supported=True),
    "NFL":       dict(espn_slug="football/nfl",                  margin_sd=13.5, home_supported=True),
    "NCAAF":     dict(espn_slug="football/college-football",     margin_sd=17.0, home_supported=False),
    "NCAA_WBB":  dict(espn_slug="basketball/womens-college-basketball", margin_sd=15.0, home_supported=False),
    "NCAA_MBB":  dict(espn_slug="basketball/mens-college-basketball",   margin_sd=11.0, home_supported=False),
}

KALSHI_CATEGORIES = ["Sports", "Weather", "Culture", "Crypto", "Elections", "Politics",
                     "Tech and Science", "Mentions", "Economics", "Commodities", "Finance",
                     "Companies", "Perps", "Invest"]

@dataclass
class Settings:
    db_path: Path = ROOT / "data" / "savehumanity.sqlite3"
    unit_dollars: float = 100.0          # 1 unit = $100 risk budget (scaled by confidence <=1)
    min_gate_pass_fraction: float = 0.75 # >=75% of 10 gates => >=8/10
    max_units_per_event: float = 1.0     # standardized 1-unit confidence system
    max_open_units: float = 10.0         # portfolio heat cap
    min_edge: float = 0.03               # model prob - break-even, after fees proxy
    min_ev_per_unit: float = 0.02
    max_estimator_disagreement: float = 0.12
    stats_max_age_hours: float = 72.0
    schedule_max_age_hours: float = 48.0
    injury_max_age_hours: float = 14.0
    jump_usd: float = 0.10               # flag price moves >= $0.10
    order_path: str = field(default_factory=lambda: os.environ.get("KALSHI_ORDER_PATH", "/portfolio/events/orders"))
    allow_demo_trading: bool = field(default_factory=lambda: os.environ.get("KALSHI_ALLOW_DEMO_TRADES", "0") == "1")
    seed: int = 20261225

    def __post_init__(self):
        for h in (KALSHI_DEMO_READ, KALSHI_DEMO_TRADE):
            assert not any(m in h for m in _PROD_MARKERS), "production host configured — refused"

def demo_hosts() -> tuple[str, str]:
    return KALSHI_DEMO_READ, KALSHI_DEMO_TRADE

def assert_demo_url(url: str) -> str:
    if any(m in url for m in _PROD_MARKERS):
        raise ValueError(f"Refusing production Kalshi host: {url}")
    return url
