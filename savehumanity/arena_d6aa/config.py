"""Central configuration. DEMO ONLY — production hosts are hard-rejected."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent.parent  # subpackage: arena_d6aa -> savehumanity -> repo

# Only Kalshi DEMO hosts are permitted anywhere in this codebase.
DEMO_HTTP_BASES = (
    "https://demo-api.kalshi.co",
    "https://external-api.demo.kalshi.co",
    "https://external-api-read.demo.kalshi.co",
)
DEMO_READ_HTTP_BASE = "https://external-api-read.demo.kalshi.co"
DEMO_WS_URLS = (
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
)
FORBIDDEN_HOSTS = ("api.elections.kalshi.com", "api.kalshi.com")


def assert_demo_url(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Kalshi DEMO URL is empty")
    value = url.strip()
    try:
        parsed = urlparse(value)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid Kalshi DEMO URL: {url!r}") from exc
    host = (parsed.hostname or "").lower()
    if parsed.scheme == "https":
        valid = host in {"demo-api.kalshi.co", "external-api.demo.kalshi.co",
                         "external-api-read.demo.kalshi.co"}
        valid_path = (parsed.path.rstrip("/") in {"", "/trade-api/v2"}
                      or parsed.path.startswith("/trade-api/v2/"))
    elif parsed.scheme == "wss":
        valid = host in {"demo-api.kalshi.co", "external-api-ws.demo.kalshi.co"}
        valid_path = (parsed.path.rstrip("/") in {"", "/trade-api/ws/v2"}
                      or parsed.path.startswith("/trade-api/ws/v2/"))
    else:
        valid = valid_path = False
    if (not valid or not valid_path or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or port not in (None, 443)):
        raise ValueError(f"URL is not an allowlisted Kalshi DEMO endpoint: {url}")
    return value.rstrip("/")


def _assert_role(url: str, hosts: set[str], role: str) -> str:
    value = assert_demo_url(url)
    parsed = urlparse(value)
    if parsed.scheme != "https" or (parsed.hostname or "") not in hosts \
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}:
        raise ValueError(f"refusing non-{role} Kalshi DEMO base URL: {url}")
    return value


def assert_demo_trade_url(url: str) -> str:
    return _assert_role(url, {"demo-api.kalshi.co", "external-api.demo.kalshi.co"}, "trade")


def assert_demo_read_url(url: str) -> str:
    return _assert_role(url, {"demo-api.kalshi.co", "external-api-read.demo.kalshi.co"}, "read")


@dataclass
class Settings:
    kalshi_key_id: str = ""
    kalshi_private_key: str = ""
    http_base: str = "https://demo-api.kalshi.co"  # configured mutation/shared host
    read_http_base: str = DEMO_READ_HTTP_BASE       # all REST GETs
    ws_url: str = "wss://demo-api.kalshi.co/trade-api/ws/v2"
    bankroll_cents: int = 100000          # $1,000 demo bankroll for unit sizing
    unit_fraction: float = 0.01           # 1 unit = 1% of bankroll
    gate_threshold: float = 0.75          # trade allowed iff pass_fraction >= 0.75 (8/10 integer gates)
    max_units_per_bet: float = 3.0
    sim_games: int = 20000
    db_path: Path = field(default_factory=lambda: REPO_ROOT / "data" / "savehumanity.sqlite3")
    data_dir: Path = field(default_factory=lambda: REPO_ROOT / "data")

    @classmethod
    def from_env(cls) -> "Settings":
        s = cls()
        s.kalshi_key_id = os.environ.get("KALSHI_KEY_ID", "")
        pk = os.environ.get("KALSHI_PRIVATE_KEY", "")
        if "\\n" in pk:
            pk = pk.replace("\\n", "\n")
        s.kalshi_private_key = pk.strip()
        base = os.environ.get("KALSHI_DEMO_BASE", s.http_base)
        s.http_base = assert_demo_trade_url(base)
        read_base = os.environ.get("KALSHI_DEMO_READ_BASE", s.read_http_base)
        s.read_http_base = assert_demo_read_url(read_base)
        ws = os.environ.get("KALSHI_DEMO_WS", s.ws_url)
        s.ws_url = assert_demo_url(ws)
        if os.environ.get("KALSHI_BANKROLL_CENTS"):
            s.bankroll_cents = int(os.environ["KALSHI_BANKROLL_CENTS"])
        return s

    @property
    def has_credentials(self) -> bool:
        return bool(self.kalshi_key_id and self.kalshi_private_key)

    @property
    def unit_cents(self) -> float:
        return self.bankroll_cents * self.unit_fraction


SPORTS = ("NBA", "NFL", "NCAAF", "MBB", "WBB")

# Kalshi series/category families in scope (demo market discovery filters).
KALSHI_CATEGORIES = (
    "sports", "weather", "culture", "crypto", "elections", "politics",
    "tech", "science", "mentions", "economics", "commodities", "finance",
    "companies", "perps", "invest",
)
