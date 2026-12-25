"""Configuration. DEMO-ONLY guard rails live here so no other module can
accidentally point the system at production.

Environment variables (GitHub Actions secrets in CI):
  KALSHI_KEY_ID        demo API key id (never commit the value)
  KALSHI_PRIVATE_KEY   demo Ed25519/RSA PEM (never commit the value)
  KALSHI_DEMO_BASE_URL optional override; must still contain 'demo.kalshi.co'
  SH_BANKROLL_USD      demo bankroll for 1-unit sizing (default 10000.00 fake $)
  SH_UNIT_FRACTION     fraction of bankroll per 1 unit (default 0.01 = 1%)
  SH_EXECUTE           "1" to actually place demo orders when gates pass
                       (default "0" = evaluate & log only)
"""
from __future__ import annotations

import os
from dataclasses import dataclass

DEMO_BASE_URL = "https://external-api.demo.kalshi.co/trade-api/v2"
DEMO_WS_URL = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
# Alternate demo host documented by Kalshi; signing path is identical.
DEMO_ALT_BASE_URL = "https://demo-api.kalshi.co/trade-api/v2"

ALLOWED_DEMO_HOSTS = ("external-api.demo.kalshi.co", "demo-api.kalshi.co")


def assert_demo_environment(base_url: str) -> str:
    if not any(h in base_url for h in ALLOWED_DEMO_HOSTS):
        raise RuntimeError(
            f"Refusing non-demo Kalshi host: {base_url!r}. "
            "This system is demo-only by design (see user requirement)."
        )
    return base_url.rstrip("/")


@dataclass(frozen=True)
class Config:
    kalshi_base_url: str = DEMO_BASE_URL
    kalshi_ws_url: str = DEMO_WS_URL
    key_id: str = ""
    private_key_pem: str = ""
    bankroll_usd: float = 10_000.0
    unit_fraction: float = 0.01          # 1 unit = 1% of demo bankroll
    max_units_per_event: float = 2.0     # confidence multiplier cap
    max_daily_exposure_units: float = 10.0
    gate_pass_threshold: float = 0.75    # >=75% of 10 gates must pass
    execute: bool = False                # evaluate-only unless SH_EXECUTE=1
    min_sims: int = 2000
    max_disagreement: float = 0.12       # |pA-pB| gate threshold (prob units)
    min_edge_after_costs: float = 0.03   # EV per $1 staked gate threshold
    quote_max_age_s: int = 120
    data_freshness_max_age_h: float = 36.0

    @classmethod
    def from_env(cls) -> "Config":
        base = assert_demo_environment(os.environ.get("KALSHI_DEMO_BASE_URL", DEMO_BASE_URL))
        return cls(
            kalshi_base_url=base,
            key_id=os.environ.get("KALSHI_KEY_ID", ""),
            private_key_pem=os.environ.get("KALSHI_PRIVATE_KEY", ""),
            bankroll_usd=float(os.environ.get("SH_BANKROLL_USD", "10000")),
            unit_fraction=float(os.environ.get("SH_UNIT_FRACTION", "0.01")),
            execute=os.environ.get("SH_EXECUTE", "0") == "1",
        )

    @property
    def unit_usd(self) -> float:
        return self.bankroll_usd * self.unit_fraction

    def has_credentials(self) -> bool:
        return bool(self.key_id and self.private_key_pem)
