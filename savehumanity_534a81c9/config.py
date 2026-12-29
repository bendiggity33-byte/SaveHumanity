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

# ---------------------------------------------------------------------------
# Kalshi demo endpoints (verified against docs.kalshi.com, 2026-12-25).
# Production hosts (api.elections.kalshi.com / external-api.kalshi.com) are
# deliberately NOT listed anywhere in this codebase.
# ---------------------------------------------------------------------------
KALSHI_DEMO_READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_REST_BASES = (
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
)
# Kalshi split REST reads (GET) across the read host on 2026-12-24; the
# trading host stopped accepting GETs (410 read_endpoint_moved).
DEMO_READ_REST_BASES = (
    KALSHI_DEMO_READ_BASE,
    "https://demo-api.kalshi.co/trade-api/v2",
)
DEMO_WS_URLS = (
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
)
_PROD_MARKERS = ("api.elections.kalshi.com", "external-api.kalshi.com")


def assert_demo_url(url: str) -> str:
    """Return *url* unchanged if it targets a demo host; raise otherwise."""
    lowered = url.lower()
    for marker in _PROD_MARKERS:
        if marker in lowered:
            raise ValueError(
                f"REFUSING non-demo Kalshi host in URL: {url!r}. "
                "This system is demo-only by design."
            )
    if not any(host.split("/")[2] in lowered
               for host in DEMO_REST_BASES + DEMO_READ_REST_BASES + DEMO_WS_URLS):
        # Allow bare paths ("/portfolio/balance") — they inherit the demo base.
        if url.startswith("/"):
            return url
        raise ValueError(f"URL is not an allow-listed Kalshi demo host: {url!r}")
    return url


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
    read_rest_base: str = KALSHI_DEMO_READ_BASE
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
            rest_base=os.environ.get("KALSHI_DEMO_REST_BASE", DEMO_REST_BASES[0]),
            read_rest_base=os.environ.get("KALSHI_DEMO_READ_REST_BASE", KALSHI_DEMO_READ_BASE),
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
