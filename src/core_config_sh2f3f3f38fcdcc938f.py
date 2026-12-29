"""Central configuration. DEMO ONLY - this system can never trade real money.

Safety invariants enforced in code, not just documented:
- at least one base URL must contain 'demo' or trading is refused;
- credentials come only from env (GitHub Actions secrets KALSHI_KEY_ID /
  KALSHI_PRIVATE_KEY), never from files;
- trades are additionally blocked unless KALSHI_TRADING_ENABLED=1;
- duplicate suppression via deterministic client_order_id + ledger check.
"""
import os
from urllib.parse import urlparse

# --- Kalshi DEMO endpoints (never api.elections.kalshi.com / production) ---
KALSHI_DEMO_READ_BASE = os.environ.get(
    "KALSHI_DEMO_READ_BASE_URL",
    os.environ.get("KALSHI_READ_BASE", "https://external-api-read.demo.kalshi.co/trade-api/v2"),
)
KALSHI_DEMO_BASES = [
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
]
KALSHI_WS_DEMO = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]
PRODUCTION_MARKERS = ("api.elections.kalshi.com", "kalshi.com/trade-api", "wss://api.kalshi.com")

LEAGUES = {  # ESPN league keys (official scoreboard/summary feeds)
    "NBA": ("basketball", "nba"),
    "NFL": ("football", "nfl"),
    "NCAAF": ("football", "college-football"),
    "NCAAMB": ("basketball", "mens-college-basketball"),
    "NCAAWB": ("basketball", "womens-college-basketball"),
}
# Typical single-game margin standard deviations per league (points).
LEAGUE_SIGMA = {"NBA": 12.0, "NFL": 13.5, "NCAAF": 14.0, "NCAAMB": 11.0, "NCAAWB": 11.0}
LEAGUE_DEFAULT_HOME_WIN_RATE = {"NBA": 0.58, "NFL": 0.54, "NCAAF": 0.60, "NCAAMB": 0.62, "NCAAWB": 0.63}

# Kalshi universes tracked every cycle (price-as-function-of-time store).
KALSHI_UNIVERSES = [
    "sports", "weather", "culture", "crypto", "elections", "politics",
    "tech_science", "mentions", "economics", "commodities", "finance",
    "companies", "perps", "invest",
]

# --- Validation gates: trade allowed only if >=75% of applicable gates pass
# --- AND every hard gate passes. See core_gates module for definitions.
GATE_PASS_FRACTION = 0.75          # "allow up to 75% validation gates passed"
GATE_EDGE_MIN = 0.04               # model prob - market price (probability units)
GATE_DISAGREE_MAX = 0.12           # |p_estA - p_estB| ceiling
GATE_MC_SE_MAX = 0.010             # Monte-Carlo standard error ceiling
GATE_LUCK_Z_MAX = 2.0              # refuse to lean on a team outside noise band
GATE_MAX_SPREAD_USD = 0.06         # Kalshi bid/ask spread ceiling
GATE_MIN_PRICE, GATE_MAX_PRICE = 0.05, 0.95
GATE_DATA_MAX_AGE_H = 6.0          # schedule/stats freshness

# --- Standardized 1-unit confidence sizing ---------------------------------
UNIT_USD = 10.0                    # 1.00 unit == $10 of max risk at entry price
MAX_UNITS = 2.0
MIN_UNITS = 0.25
MAX_EVENT_EXPOSURE_UNITS = 2.5
MAX_PORTFOLIO_EXPOSURE_UNITS = 20.0
MC_SIMULATIONS = 10000
MC_SEED = 20261225

TICK_JUMP_ALERT_USD = 0.10         # >=$0.10 move triggers news-link hunt

NBA_INJURY_REPORT_URL = "https://official.nba.com/nba-injury-report/"
OPEN_METEO_FORECAST = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def kalshi_key_id() -> str:
    return os.environ.get("KALSHI_KEY_ID", "").strip()


def kalshi_private_key_pem() -> str:
    # Actions secret may be stored as literal PEM or base64-of-PEM.
    import base64
    raw = os.environ.get("KALSHI_PRIVATE_KEY", "")
    if not raw:
        return ""
    if "-----BEGIN" in raw:
        return raw
    try:
        decoded = base64.b64decode(raw).decode("utf-8")
        return decoded if "-----BEGIN" in decoded else raw
    except Exception:
        return raw


def trading_enabled() -> bool:
    return os.environ.get("KALSHI_TRADING_ENABLED", "0") == "1" and bool(kalshi_key_id()) and bool(kalshi_private_key_pem())


def assert_demo_only(base: str) -> None:
    parsed = urlparse(base)
    host = (parsed.hostname or "").lower()
    allowed = {"external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
               "demo-api.kalshi.co", "external-api-ws.demo.kalshi.co"}
    valid_path = (parsed.path.rstrip("/") in {"", "/trade-api/v2", "/trade-api/ws/v2"}
                  or parsed.path.startswith("/trade-api/v2/")
                  or parsed.path.startswith("/trade-api/ws/v2/"))
    if (any(p in base for p in PRODUCTION_MARKERS) or parsed.scheme not in {"https", "wss"}
            or host not in allowed or not valid_path or parsed.username is not None
            or parsed.password is not None or parsed.fragment
            or parsed.port not in (None, 443)):
        raise RuntimeError(f"REFUSED non-demo Kalshi base URL: {base!r} (demo-only invariant)")
