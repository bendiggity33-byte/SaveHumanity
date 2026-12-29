"""Central configuration. Demo-only by construction.

Interpretation decisions (logged in docs/02_validation_gates.md):
* "Allow up to 75% validation gates passed to place trade" is implemented as a
  configurable minimum pass fraction GATE_PASS_FRACTION = 0.75 (i.e. a trade
  needs >=75% of applicable gates to pass, plus hard gates). It can be lowered
  to 0.70 etc. in config, never silently.
* "1 unit confidence" default: every executed bet is exactly 1 standard unit,
  so ROI is comparable across trades. An optional capped-Kelly mode exists but
  is OFF by default.
"""
from __future__ import annotations
import os

DEMO_REST_BASE = os.environ.get("KALSHI_DEMO_BASE", "https://external-api.demo.kalshi.co/trade-api/v2")
DEMO_READ_BASE = os.environ.get(
    "KALSHI_DEMO_READ_BASE_URL",
    os.environ.get("KALSHI_DEMO_READ_BASE", "https://external-api-read.demo.kalshi.co/trade-api/v2"),
)
DEMO_WS_URL = os.environ.get("KALSHI_DEMO_WS", "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2")
# Hard guard: only demo hosts are ever allowed.
ALLOWED_HOSTS = {"external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
                 "demo-api.kalshi.co", "external-api-ws.demo.kalshi.co"}

GATE_PASS_FRACTION = float(os.environ.get("GATE_PASS_FRACTION", "0.75"))
BANKROLL_USD = float(os.environ.get("BANKROLL_USD", "1000"))
UNIT_USD = float(os.environ.get("UNIT_USD", "10"))          # 1 standard unit
SIZING_MODE = os.environ.get("SIZING_MODE", "standardized_1unit")  # or capped_kelly_1unit_max
LIVE_DEMO_TRADING = os.environ.get("ENABLE_LIVE_DEMO", "0") == "1"

# Kalshi series universe discovered from public docs (verify live in Actions;
# series tickers change). Categories requested by the user:
SERIES_BY_CATEGORY = {
    "sports_nba": ["KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBAPTS", "KXNBAREB",
                   "KXNBAAST", "KXNBA3PT", "KXNBAPRA", "KXNBABL", "KXNBASTL"],
    "sports_nfl": ["KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNFL1H", "KXNFLRECYDS",
                   "KXNFLRSHYDS", "KXNFLPASSYDSPROT", "KXNFLANYTD"],
    "sports_ncaa_fb": ["KXNCAAF", "KXNCAAFGAME"],
    "sports_ncaa_mb": ["KXNCAA", "KXNCAAMBGAME"],
    "sports_ncaa_wb": ["KXNCAAWBGAME"],
    "weather": ["KXHIGHNY", "KXHIGHCHI", "KXHIGHLAX", "KXLOWNY", "KXRAINNYC"],
    "crypto": ["KXBTC", "KXETH", "KXBTCD", "KXETHD"],
    "economics": ["KXFED", "KXCPI", "KXGDP"],
    "politics_elections": ["KXPRESPRES", "KXSENATE", "KXHOUSE"],
    "finance_companies": ["KXSPX", "KXNASDAQ100", "KXDJI"],
    "commodities": ["KXOIL", "KXGOLD", "KXCOPPERW"],
    "tech_science": ["KXAI", "KXSPACEX"],
    "culture_mentions": ["KXMENTION", "KXMOVIE", "KXGRAMMY"],
    "invest_perps": ["KXINX", "KXSPXPERP"],
}
# NOTE: tickers above are seeds from public Kalshi docs/articles at build time
# (docs.kalshi.com). Live discovery via GET /series is the source of truth;
# unknown tickers simply return no markets and are logged, never invented.

NBA_STATS = {
    "traditional": "https://stats.nba.com/stats/leaguedashteamstats?LeagueID=00&Season={season}&PerMode=PerGame&MeasureType=Base",
    "opponent": "https://stats.nba.com/stats/leaguedashteamstats?LeagueID=00&Season={season}&PerMode=PerGame&MeasureType=Opponent",
    "advanced": "https://stats.nba.com/stats/leaguedashteamstats?LeagueID=00&Season={season}&PerMode=PerGame&MeasureType=Advanced",
}
NBA_SCHEDULE_URL = "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json"
NBA_INJURY_PAGE = "https://official.nba.com/nba-injury-report-{season}-season/"
SHARP_MOVE_USD = 0.10
