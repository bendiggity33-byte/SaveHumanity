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
)
DEMO_WS_URLS = (
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
)
FORBIDDEN_HOSTS = ("api.elections.kalshi.com", "api.kalshi.com")


_DEMO_HTTP_HOSTS = frozenset(urlparse(_b).hostname for _b in DEMO_HTTP_BASES)
_DEMO_WS_HOSTS = frozenset(urlparse(_b).hostname for _b in DEMO_WS_URLS)


def assert_demo_url(url: str) -> str:
    """Return `url` only when its parsed hostname is an allowlisted DEMO host.

    Exact-hostname matching, never substring/prefix: both
    'https://demo-api.kalshi.co.evil.example/...' and the userinfo trick
    'https://demo-api.kalshi.co@evil.example/...' start with an allowlisted
    prefix but are not Kalshi (defect #63 pattern; the canonical client in
    savehumanity/kalshi_client.py enforces the same rule). FORBIDDEN_HOSTS is
    retained for import compatibility but no longer used — the allowlist
    alone decides, and fails closed.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError(f"URL is not an allowlisted Kalshi DEMO endpoint: {url!r}")
    candidate = url.strip()
    parsed = urlparse(candidate)
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f"URL is not an allowlisted Kalshi DEMO endpoint: {url}") from exc
    hosts = (_DEMO_HTTP_HOSTS if parsed.scheme == "https"
             else _DEMO_WS_HOSTS if parsed.scheme == "wss" else frozenset())
    if (parsed.hostname in hosts and parsed.username is None
            and parsed.password is None and port in (None, 443)
            and not parsed.fragment):
        return candidate.rstrip("/")
    raise ValueError(f"URL is not an allowlisted Kalshi DEMO endpoint: {url}")


@dataclass
class Settings:
    kalshi_key_id: str = ""
    kalshi_private_key: str = ""
    http_base: str = "https://demo-api.kalshi.co"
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
        s.http_base = assert_demo_url(base)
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
