"""Central configuration. All thresholds live here so gates are auditable and
pre-registrations can pin them before the first bet."""
from __future__ import annotations

import os
from dataclasses import dataclass, field

# --- Kalshi (DEMO ONLY — real-money trading is hard-disabled) ---
KALSHI_DEMO_BASE_URLS = [
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
]
KALSHI_DEMO_WS_URLS = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]
ALLOW_REAL_MONEY = False  # hard guard: never place real-money orders


@dataclass
class Config:
    # staking: 1-unit confidence ladder
    bankroll_usd: float = 1000.0  # demo bankroll baseline; overwritten from API when live
    unit_fraction: float = 0.01  # 1 unit = 1% of bankroll
    max_units_per_trade: int = 5
    max_daily_units: int = 20
    min_ev_per_contract_usd: float = 0.03
    fee_rate: float = 0.07  # assumption on price*(1-price); VERIFY vs current Kalshi fee schedule
    # validation gates (a bet needs >=min_gate_fraction AND all hard gates)
    min_gate_fraction: float = 0.75
    hard_gates: tuple = ("PROVENANCE", "RISK_LIMITS")
    max_estimator_disagreement: float = 0.15
    max_luck_z: float = 2.0
    min_simulations: int = 10_000
    max_mc_stderr: float = 0.005
    max_injury_swing: float = 0.10
    max_market_spread_usd: float = 0.06
    min_market_open_interest: int = 50
    max_event_exposure_fraction: float = 0.20
    # simulation
    n_simulations: int = 20_000
    rng_seed: int = 20261225
    pace_sd: float = 0.05  # shared game-pace factor sd (drives prop correlation / rho)
    # freshness SLAs (hours)
    sla_schedule_h: float = 24.0
    sla_injuries_h: float = 12.0
    sla_stats_h: float = 168.0
    sla_market_h: float = 1.0
    # price-move alerting
    move_alert_usd: float = 0.10
    logloss_epsilon: float = 1e-12
    series_categories: dict = field(default_factory=lambda: {
        "KXNRA": "NBA", "KXNBAGAME": "NBA", "KXNBA": "NBA",
        "KXNFL": "NFL", "KXNCAAF": "NCAA Football",
        "KXNCAAM": "NCAA Men's Basketball", "KXNCAAWB": "NCAA Women's Basketball",
        "KXBTC": "Crypto", "KXETH": "Crypto",
        "KXHIGH": "Weather", "KXLOW": "Weather", "KXPRECIP": "Weather", "KXWIND": "Weather",
        "KXMENTION": "Mentions", "KXPRES": "Elections/Politics", "KXPRIM": "Elections/Politics",
        "KXGOLD": "Commodities", "KXOIL": "Commodities",
        "KXFED": "Economics", "KXCPI": "Economics",
        "KXCOMPANY": "Companies", "KXSPX": "Finance", "KXINX": "Finance",
    })

    @classmethod
    def from_env(cls) -> "Config":
        c = cls()
        env = os.environ
        def f(name, cur):
            return float(env[name]) if name in env else cur
        c.bankroll_usd = f("SH_BANKROLL_USD", c.bankroll_usd)
        c.n_simulations = int(env.get("SH_N_SIMULATIONS", c.n_simulations))
        c.rng_seed = int(env.get("SH_RNG_SEED", c.rng_seed))
        return c

    @property
    def unit_usd(self) -> float:
        return round(self.bankroll_usd * self.unit_fraction, 2)


def categorize_series(ticker_or_series: str, cfg: Config) -> str:
    s = (ticker_or_series or "").upper()
    for prefix, cat in sorted(cfg.series_categories.items(), key=lambda kv: -len(kv[0])):
        if s.startswith(prefix):
            return cat
    return "Other"
