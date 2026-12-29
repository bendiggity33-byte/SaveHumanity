"""Central configuration for SaveHumanity.

Safety invariants enforced here (never overridden by strategy code):
  * Kalshi **demo** hosts only. Production hosts are hard-rejected.
  * Order placement is dry-run unless KALSHI_DEMO_LIVE=1 *and* keys exist.
  * No automatic retries of order POSTs (idempotency lives in the ledger).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import timezone
from urllib.parse import urlsplit

# ---------------------------------------------------------------------------
# Kalshi demo endpoints (verified against docs.kalshi.com, 2026-12-25).
# Production hosts (api.elections.kalshi.com / external-api.kalshi.com) are
# deliberately NOT listed anywhere in this codebase.
# ---------------------------------------------------------------------------
DEMO_READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
# ``rest_base`` remains the configured mutation/shared destination for
# backwards compatibility.  GETs are routed separately to DEMO_READ_BASE.
DEMO_REST_BASES = (
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
)
DEMO_READ_BASES = (
    DEMO_READ_BASE,
    "https://demo-api.kalshi.co/trade-api/v2",
)
DEMO_WS_URLS = (
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
)
_PROD_MARKERS = ("api.elections.kalshi.com", "external-api.kalshi.com")
_REST_HOSTS = {"external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
               "demo-api.kalshi.co"}
_WS_HOSTS = {"external-api-ws.demo.kalshi.co", "demo-api.kalshi.co"}


def assert_demo_url(url: str) -> str:
    """Return *url* unchanged only for an exact Kalshi demo endpoint.

    Full request URLs may include a query string (the signer removes it), but
    credentials, fragments, lookalike hostnames and non-demo schemes are refused.
    Bare API paths remain valid because they inherit the configured base.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Kalshi demo URL is empty")
    value = url.strip()
    if value.startswith("/") and not value.startswith("//"):
        return url
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid Kalshi demo URL: {url!r}") from exc
    host = (parsed.hostname or "").lower()
    if any(marker in value.lower() for marker in _PROD_MARKERS):
        raise ValueError(f"REFUSING non-demo Kalshi host in URL: {url!r}")
    valid_host = host in (_REST_HOSTS if parsed.scheme == "https" else _WS_HOSTS)
    valid_path = (
        parsed.path.rstrip("/") in {"", "/trade-api/v2"}
        or parsed.path.startswith("/trade-api/v2/")
        if parsed.scheme == "https"
        else parsed.path.rstrip("/") in {"", "/trade-api/ws/v2"}
        or parsed.path.startswith("/trade-api/ws/v2/")
    )
    if (parsed.scheme not in {"https", "wss"} or not valid_host or not valid_path
            or parsed.username is not None or parsed.password is not None
            or parsed.fragment or port not in (None, 443)):
        raise ValueError(f"URL is not an allow-listed Kalshi demo host: {url!r}")
    return url


def _assert_base_role(url: str, hosts: set[str], role: str) -> str:
    value = assert_demo_url(url).rstrip("/")
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.query or parsed.fragment
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}
            or (parsed.hostname or "").lower() not in hosts):
        raise ValueError(f"refusing non-{role} Kalshi demo base URL: {url!r}")
    return value


def assert_demo_read_base(url: str) -> str:
    return _assert_base_role(url, {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}, "read")


def assert_demo_trade_base(url: str) -> str:
    return _assert_base_role(url, {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}, "trade")


@dataclass(frozen=True)
class RiskConfig:
    """Standardised 1-unit confidence betting system (see docs)."""

    bankroll_default_demo_units: float = 1000.0  # used only when unauthenticated
    unit_is_bankroll_fraction: float = 0.01       # 1 unit risks 1% of bankroll
    # Hard safety cap: one unit = 1% of the demo bankroll.  Callers cannot
    # override this with a larger value; legacy 1.5/2.0-unit records remain
    # only as immutable history and are ineligible for new execution.
    max_units_per_event: float = 1.0
    kelly_fraction: float = 0.25                  # quarter-Kelly ceiling
    max_daily_risk_units: float = 10.0
    min_ev_per_contract: float = 0.0              # after estimated fees
    min_edge_vs_market: float = 0.03              # 3 cents of probability edge
    gate_pass_threshold: float = 0.75             # >=75% of applicable gates must pass
    max_estimator_disagreement: float = 0.15
    max_luck_z: float = 2.0
    max_spread_dollars: float = 0.10
    max_data_age_hours: float = 48.0
    kalshi_fee_rate: float = 0.07                 # documented approx; verify schedule


@dataclass(frozen=True)
class KalshiConfig:
    key_id: str = ""
    private_key_pem: str = ""
    rest_base: str = DEMO_REST_BASES[0]
    read_rest_base: str = DEMO_READ_BASE
    ws_url: str = DEMO_WS_URLS[0]
    live_demo: bool = False  # True only with KALSHI_DEMO_LIVE=1

    @property
    def has_credentials(self) -> bool:
        return bool(self.key_id and self.private_key_pem)

    @classmethod
    def from_env(cls) -> "KalshiConfig":
        key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
        pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
        # GitHub Actions may pass the PEM with literal \n escapes.
        if "\\n" in pem:
            pem = pem.replace("\\n", "\n")
        live = os.environ.get("KALSHI_DEMO_LIVE", "").strip() in ("1", "true", "True")
        return cls(
            key_id=key_id,
            private_key_pem=pem,
            rest_base=os.environ.get("KALSHI_DEMO_REST_BASE")
            or os.environ.get("KALSHI_DEMO_BASE_URL", DEMO_REST_BASES[0]),
            read_rest_base=os.environ.get("KALSHI_DEMO_READ_BASE_URL", DEMO_READ_BASE),
            ws_url=os.environ.get("KALSHI_DEMO_WS_URL", DEMO_WS_URLS[0]),
            live_demo=live,
        )


@dataclass
class Settings:
    risk: RiskConfig = field(default_factory=RiskConfig)
    kalshi: KalshiConfig = field(default_factory=KalshiConfig)
    timezone_name: str = "UTC"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(kalshi=KalshiConfig.from_env())


UTC = timezone.utc
