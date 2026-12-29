"""Central configuration for the SaveHumanity research & trading system.

All paths, universes, gate thresholds, staking parameters and official
source URLs live here so every other module reads from one place.
"""
from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"
CONFIG_DIR = PROJECT_ROOT / "config"

# ---------------------------------------------------------------------------
# Kalshi DEMO ONLY. Real-money hosts are refused by the client module.
# ---------------------------------------------------------------------------
KALSHI_DEMO_REST_BASE = "https://external-api.demo.kalshi.co/trade-api/v2"
KALSHI_DEMO_READ_REST_BASE = os.environ.get(
    "KALSHI_DEMO_READ_BASE_URL",
    os.environ.get("KALSHI_READ_BASE", "https://external-api-read.demo.kalshi.co/trade-api/v2"),
)
KALSHI_DEMO_REST_ALT = "https://demo-api.kalshi.co/trade-api/v2"
# Read-only market-data base: Kalshi moved public GET endpoints here
# (HTTP 410 read_endpoint_moved, 2026-12-29; session sh73ffd36c — same fix
# as canonical savehumanity/config.KALSHI_DEMO_READ_BASE_URLS). Orders must
# never be sent to this host.
# Backwards-compatible alias; both names must honor the same environment
# override and exact demo-host policy.
KALSHI_DEMO_READ_BASE = KALSHI_DEMO_READ_REST_BASE
KALSHI_DEMO_WS = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
KALSHI_DEMO_WS_ALT = "wss://demo-api.kalshi.co/trade-api/ws/v2"
KALSHI_KEY_ID_ENV = "KALSHI_KEY_ID"
KALSHI_PRIVATE_KEY_ENV = "KALSHI_PRIVATE_KEY"

# ---------------------------------------------------------------------------
# Universes
# ---------------------------------------------------------------------------
SPORTS_UNIVERSES = [
    "NBA",
    "NFL",
    "NCAA_FOOTBALL",
    "NCAA_WOMENS_BASKETBALL",
    "NCAA_MENS_BASKETBALL",
]

KALSHI_CATEGORIES = [
    "weather",
    "culture",
    "crypto",
    "elections",
    "politics",
    "tech_science",
    "mentions",
    "economics",
    "commodities",
    "finance",
    "companies",
    "perps",
    "invest",
]

# ---------------------------------------------------------------------------
# Validation gates: 10 per event, trade allowed when >= 75% pass.
# ---------------------------------------------------------------------------
GATE_PASS_FRACTION = 0.75  # 8 of 10 gates must pass (7.5 rounds up to 8)
GATE_NAMES = [
    "data_freshness_provenance",
    "simulation_convergence",
    "estimator_agreement",
    "expected_value_edge",
    "luck_band",
    "injury_certainty",
    "rest_travel_sanity",
    "market_liquidity",
    "risk_reward",
    "preregistration_ledger",
]

# ---------------------------------------------------------------------------
# Staking: 1-unit confidence system. 1 unit = 1% of bankroll (default).
# ---------------------------------------------------------------------------
UNIT_FRACTION_OF_BANKROLL = 0.01
MAX_UNITS_PER_EVENT = 1.0
KELLY_CAP = 0.25  # never stake more than 25% of a unit on Kelly alone
MIN_REWARD_RISK = 1.0

# ---------------------------------------------------------------------------
# Official data sources (allowlist for the provenance gate).
# ---------------------------------------------------------------------------
OFFICIAL_SOURCES = {
    "nba_stats": "https://stats.nba.com",
    "nba_injuries": "https://official.nba.com/injury-report",
    "nflverse": "https://nflverse.nflverse.com",
    "nfl_injuries": "https://www.nfl.com/injuries",
    "ncaa_stats": "https://stats.ncaa.org",
    "nws_weather": "https://api.weather.gov",
    "noaa": "https://www.noaa.gov",
    "kalshi_demo": KALSHI_DEMO_REST_BASE,
    "kalshi_demo_read": KALSHI_DEMO_READ_REST_BASE,
    "espn": "https://www.espn.com",
    "basketball_reference": "https://www.basketball-reference.com",
}

# Freshness limits (seconds) per data class.
FRESHNESS_MAX_AGE = {
    "schedule": 24 * 3600,
    "standings": 24 * 3600,
    "team_stats": 48 * 3600,
    "injury_report": 12 * 3600,
    "market_snapshot": 300,
    "weather_forecast": 3 * 3600,
}

# ---------------------------------------------------------------------------
# Simulation defaults
# ---------------------------------------------------------------------------
MONTE_CARLO_SIMS = 10_000
MC_SE_THRESHOLD = 0.01  # max standard error on win probability
DISAGREEMENT_THRESHOLD = 0.08  # max |estimator A - estimator B| win prob
LUCK_Z_BAND = 2.0  # refuse strategies leaning on teams outside |z| < 2
JUMP_THRESHOLD_USD = 0.10  # price jump that triggers news-link lookup

# ---------------------------------------------------------------------------
# Measured market constants (pinned, never fitted freely)
# ---------------------------------------------------------------------------
# Measured home-win rate across the tracked leagues (long-run, ESPN/NBA
# official standings). Pinned into the simulator via logit scaling.
MEASURED_HOME_WIN_RATE = 0.575
# Kalshi's published trading fee: 0.07 x contracts x price x (1 - price),
# rounded up to the cent per order. A 1c floor keeps micro-orders honest.
FEE_RATE = 0.07
FEE_MIN_PER_ORDER = 0.01
MIN_MARKET_PRICE = 0.05  # refuse dust-priced contracts (fee-dominated, illiquid)
MIN_EDGE = 0.03  # expected-value edge required by the EV gate
STARTING_BANKROLL = 1000.0  # demo bankroll, USD
MIN_LIQUIDITY_CONTRACTS = 25  # orderbook depth needed for entry/exit

# ---------------------------------------------------------------------------
# File registry (hashed names). See reports naming manifest.
# ---------------------------------------------------------------------------
FILES = {
    "arena_coordinates": "h3eb52d7d352__arena_coordinates.json",
    "team_stats_seed": "ha0b8734ddb0__team_stats_seed.json",
    "schedule_seed": "hea1409a23d8__schedule_seed.json",
    "results_feed": "h70aa3a98392__results_feed.json",
    "injury_reports_index": "h6d3472ed5f6__injury_reports_index.json",
    "market_snapshots": "h476fe101c42__market_snapshots.json",
    "trade_ledger": "h8bfe51cf408__trade_ledger.json",
    "backtest_ledger": "hf9285d8a43b__backtest_ledger.json",
    "backtest_evals": "h6f4c94c3dc6__backtest_evals.json",
    "parlays": "hb4cfa73aef9__parlays.json",
    "pre_registrations": "h9375a7ef404__pre_registrations.json",
    "simulation_results": "h2d037dc5999__simulation_results.json",
    "gate_evaluations": "h34ffd845025__gate_evaluations.json",
    "portfolio": "h1c335ebb9f3__portfolio.json",
    "jump_events": "hca571eda900__jump_events.json",
    "suggestions_log": "hb1a5c7e0b06__suggestions_log.json",
    "limitations_log": "h3ee9ed1f8bf__limitations_log.json",
    "coordination_board": "h04781b50083__coordination_board.json",
    "universes": "hf44041e6763__universes.json",
    "gates": "hafa91b6a7d6__gates.json",
    "staking": "ha7ce56db0e4__staking.json",
}


def data_path(key: str) -> Path:
    return DATA_DIR / FILES[key]


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, default)
