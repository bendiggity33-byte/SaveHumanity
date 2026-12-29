"""Central configuration. Demo-only guard lives here — it cannot be disabled
by environment variables that point at production hosts."""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from urllib.parse import urlparse

# --- Kalshi demo endpoints (official demo environment) -----------------------
# Source: https://docs.kalshi.com/getting_started/demo_env
DEMO_READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_WRITE_BASE = "https://external-api.demo.kalshi.co/trade-api/v2"
DEMO_WS = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
DEMO_ALT_BASE = "https://demo-api.kalshi.co/trade-api/v2"
PROD_MARKERS = ("kalshi.com/trade-api", "external-api.kalshi.com",
                "api.elections.kalshi.com")

def is_demo_url(url: str) -> bool:
    try:
        parsed = urlparse(url or "")
        return (parsed.scheme in {"https", "wss"}
                and (parsed.hostname or "").lower() in {
                    "external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
                    "demo-api.kalshi.co", "external-api-ws.demo.kalshi.co"}
                and parsed.username is None and parsed.password is None
                and parsed.port in (None, 443))
    except (TypeError, ValueError):
        return False


def assert_demo_url(url: str) -> str:
    if not is_demo_url(url):
        raise ValueError(f"REFUSED: non-demo Kalshi URL blocked: {url!r}. "
                         "This system is demo-only.")
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    valid_path = (path in {"", "/trade-api/v2", "/trade-api/ws/v2"}
                  or path.startswith("/trade-api/v2/")
                  or path.startswith("/trade-api/ws/v2/"))
    if not valid_path or parsed.query or parsed.fragment:
        raise ValueError(f"REFUSED: invalid Kalshi demo endpoint: {url!r}")
    return url


def _assert_role(url: str, hosts: set[str], role: str) -> str:
    value = assert_demo_url(url).rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme != "https" or (parsed.hostname or "") not in hosts \
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}:
        raise ValueError(f"REFUSED: non-{role} Kalshi demo base URL: {url!r}")
    return value


def assert_demo_read_base(url: str) -> str:
    return _assert_role(url, {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}, "read")


def assert_demo_trade_base(url: str) -> str:
    return _assert_role(url, {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}, "trade")

@dataclass
class Settings:
    kalshi_key_id: str = ""
    kalshi_private_key_pem: str = ""          # PEM text (from GH secret)
    kalshi_private_key_path: str = ""         # or a path to a .pem file
    demo_base_url: str = DEMO_WRITE_BASE       # configured trading/shared host
    read_base_url: str = DEMO_READ_BASE         # all REST GETs
    unit_dollars: float = 100.0               # 1 unit = $100 paper/demo value
    max_exposure_units: float = 10.0
    gate_pass_threshold: float = 0.75         # >=75% of gates must pass
    seed: int = 42
    slate_date: str = "2026-12-25"
    out_dir: str = "reports"
    data_dir: str = "data"
    dashboard_dir: str = "reports"

    @classmethod
    def from_env(cls) -> "Settings":
        s = cls(
            kalshi_key_id=os.environ.get("KALSHI_KEY_ID", ""),
            kalshi_private_key_pem=os.environ.get("KALSHI_PRIVATE_KEY", ""),
            kalshi_private_key_path=os.environ.get("KALSHI_PRIVATE_KEY_PATH", ""),
            demo_base_url=os.environ.get("KALSHI_DEMO_BASE_URL", DEMO_WRITE_BASE),
            slate_date=os.environ.get("SLATE_DATE", "2026-12-25"),
            seed=int(os.environ.get("PIPELINE_SEED", "42")),
        )
        s.demo_base_url = assert_demo_trade_base(s.demo_base_url)
        s.read_base_url = assert_demo_read_base(
            os.environ.get("KALSHI_DEMO_READ_BASE_URL", s.read_base_url))
        return s

    @property
    def has_credentials(self) -> bool:
        return bool(self.kalshi_key_id and (self.kalshi_private_key_pem
                                            or self.kalshi_private_key_path))

# Event categories covered by the system
SPORTS = ["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"]
KALSHI_CATEGORIES = ["weather", "culture", "crypto", "elections", "politics",
                     "tech_science", "mentions", "economics", "commodities",
                     "finance", "companies", "perps", "invest"]
ALL_CATEGORIES = SPORTS + KALSHI_CATEGORIES
