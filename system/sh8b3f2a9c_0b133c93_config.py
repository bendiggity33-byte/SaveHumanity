"""SaveHumanity configuration — single source of truth for thresholds.

Logical name: config.py  (hashed filename sh8b3f2a9c_0b133c93_config.py)
All thresholds that affect a bet live here so a frozen pre-registration
file can cite them verbatim.
"""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYSTEM_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
DASHBOARD_DIR = ROOT / "dashboard"
REGISTRY_DIR = ROOT / "registry"

# --- Kalshi DEMO only. Production hosts are deliberately absent. ---
KALSHI_READ_BASE = os.environ.get(
    "KALSHI_READ_BASE", "https://external-api-read.demo.kalshi.co/trade-api/v2")
KALSHI_WRITE_BASE = os.environ.get(
    "KALSHI_WRITE_BASE", "https://external-api.demo.kalshi.co/trade-api/v2")
KALSHI_WS = os.environ.get(
    "KALSHI_WS", "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2")

def kalshi_key_id() -> str:
    return os.environ.get("KALSHI_KEY_ID", "")

def kalshi_private_key_pem() -> str:
    # Secret may be supplied as a full PEM or as \n-escaped text (GitHub secret).
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    return pem.replace("\\n", "\n") if pem else ""

# --- Validation gates -------------------------------------------------
# "Allow up to 75% validation gates passed to place a trade" is encoded as:
# a trade may be placed when the fraction of gates passed is AT LEAST 75%.
# With 10 gates that means >= 8 of 10 must pass (7/10 = 70% fails).
GATE_PASS_THRESHOLD = 0.75
N_GATES = 10

# --- 1-unit confidence sizing (standardized) ---------------------------
UNIT_USD = 1.00          # one "unit" of confidence-based stake, in USD risk
MAX_UNITS = 3.0          # hard cap regardless of Kelly
KELLY_FRACTION = 0.25    # quarter-Kelly shrinkage
MIN_EDGE_EV = 0.02       # minimum expected value per contract ($) to consider

# --- Estimators / simulation ------------------------------------------
LEAGUE = {
    # sd = typical std-dev of (home_score - away_score) margin, points
    # home_edge_pts is NOT fitted freely; see estimators.measured_home_edge
    "NBA":   {"margin_sd": 12.0, "total_mean": 230.0, "total_sd": 18.0},
    "NFL":   {"margin_sd": 13.5, "total_mean": 47.0,  "total_sd": 10.0},
    "NCAAF": {"margin_sd": 17.0, "total_mean": 56.0,  "total_sd": 14.0},
    "NCAAM": {"margin_sd": 11.0, "total_mean": 145.0, "total_sd": 13.0},
    "NCAAW": {"margin_sd": 11.5, "total_mean": 135.0, "total_sd": 13.0},
}
DEFAULT_HOME_WIN_RATE = 0.58   # prior only; replaced by measured rate when data exist
ELO_K = 20.0
ELO_HOME_PTS = 3.0             # initial prior (points); re-pinned to measured home-win rate in estimators

# --- Freshness / provenance gates --------------------------------------
STATS_MAX_AGE_HOURS = 72
INJURY_MAX_AGE_HOURS = 36
PRICE_MAX_AGE_MINUTES = 30
SHARP_MOVE_USD = 0.10          # flag price jumps >= $0.10 (10c) either direction

# --- Sports data sources (official-first adapters; see data_collectors) -
ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
LEAGUES_ESPN = {
    "NBA":   "basketball/nba",
    "NFL":   "football/nfl",
    "NCAAF": "football/college-football",
    "NCAAM": "basketball/mens-college-basketball",
    "NCAAW": "basketball/womens-college-basketball",
}
# Candidate Kalshi series tickers (discovery-first: collectors call
# GET /series and match; these are fallbacks, flagged for review).
KALSHI_SERIES_CANDIDATES = {
    "NBA": ["KXNBAGAME", "KXNBA"], "NFL": ["KXNFLGAME", "KXNFL"],
    "NCAAF": ["KXCFB"], "NCAAM": ["KXCBB", "KXNCAA"], "NCAAW": ["KXWBB"],
    "weather": ["KXHIGHNY", "KXHIGH", "KXRAIN"], "crypto": ["KXBTC", "KXDOGE15M"],
    "elections": ["KXPRES"], "politics": ["KXCONGRESS"], "economics": ["KXFED"],
    "finance": ["KXINX"], "commodities": ["KXWTI"], "culture": ["KXENT"],
    "tech": ["KXAAPL"], "mentions": ["KXMENTION"],
}
KALSHI_CATEGORIES = ["weather", "culture", "crypto", "elections", "politics",
                     "tech", "science", "mentions", "economics", "commodities",
                     "finance", "companies", "perps", "invest", "sports"]

# --- Simulation ---------------------------------------------------------
DEFAULT_SIMS = 10_000
PARLAY_RHO_DEFAULT = 0.30     # Gaussian-copula correlation for same-game legs
PARLAY_RHO_CROSS_GAME = 0.05

# --- Live tracking --------------------------------------------------------
LIVE_POLL_SECONDS = 60
