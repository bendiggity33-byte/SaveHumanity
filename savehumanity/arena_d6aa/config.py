"""Central configuration. DEMO ONLY — production hosts are hard-rejected."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent.parent  # subpackage: arena_d6aa -> savehumanity -> repo

# Only Kalshi DEMO hosts are permitted anywhere in this codebase.  REST
# reads and writes have separate dedicated hosts after December 2026; the
# shared host remains valid for either operation.
DEMO_HTTP_BASES = (
    "https://demo-api.kalshi.co",
    "https://external-api.demo.kalshi.co",
)
DEMO_READ_HTTP_BASES = (
    "https://external-api-read.demo.kalshi.co",
    "https://demo-api.kalshi.co",
)
DEMO_WRITE_HTTP_BASES = DEMO_HTTP_BASES
DEMO_WS_URLS = (
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
)
FORBIDDEN_HOSTS = ("api.elections.kalshi.com", "api.kalshi.com")


def assert_demo_url(url: str) -> str:
    """Validate a demo URL and normalize HTTP bases to their origin.

    The alternate client appends ``/trade-api/v2`` itself, so accepting a
    full REST base here without stripping it would create a double prefix.
    Parsed-host comparison also closes the old prefix/lookalike-host hole.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL is empty")
    value = url.strip()
    parsed = urlparse(value)
    if parsed.scheme == "https":
        if parsed.hostname in {
            "demo-api.kalshi.co", "external-api.demo.kalshi.co",
            "external-api-read.demo.kalshi.co",
        } and parsed.path.rstrip("/") in ("", "/trade-api/v2") \
                and not parsed.query and not parsed.fragment \
                and parsed.username is None and parsed.password is None \
                and parsed.port in (None, 443):
            return f"https://{parsed.hostname}"
    if parsed.scheme == "wss":
        if any(value.rstrip("/") == item for item in DEMO_WS_URLS):
            return value.rstrip("/")
    raise ValueError(f"URL is not an allowlisted Kalshi DEMO endpoint: {url}")


@dataclass
class Settings:
    kalshi_key_id: str = ""
    kalshi_private_key: str = ""
    http_base: str = "https://demo-api.kalshi.co"
    read_http_base: str = "https://external-api-read.demo.kalshi.co"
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
        base = os.environ.get("KALSHI_DEMO_BASE",
                              os.environ.get("KALSHI_DEMO_BASE_URL", s.http_base))
        normalized_base = assert_demo_url(base)
        read_base = os.environ.get("KALSHI_DEMO_READ_BASE", s.read_http_base)
        if urlparse(normalized_base).hostname == "external-api-read.demo.kalshi.co":
            # A caller supplied only a read URL: keep writes on the dedicated
            # trading host rather than accidentally using the read host.
            s.read_http_base = normalized_base
            s.http_base = assert_demo_url("https://external-api.demo.kalshi.co")
        else:
            s.http_base = normalized_base
            s.read_http_base = assert_demo_url(read_base)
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
