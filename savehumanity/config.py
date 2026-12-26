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
    # staking: STANDARDIZED 1-unit confidence system (v2 pre-registrations,
    # session arena/3210d634). 1 unit = 1 unit_fraction of bankroll, and NO
    # trade ever exceeds 1.0 units. Confidence tiers (mirrors
    # config/ha7ce56db0e4__staking.json):
    #   High   1.00 units  disagreement <= tier_high_max_disagreement AND EV >= tier_high_min_ev
    #   Medium 0.50 units  disagreement <= tier_med_max_disagreement  AND EV >= tier_med_min_ev
    #   Low    0.25 units  EV > 0 but below Medium thresholds
    #   None   0 units     EV <= 0
    # Fractional Kelly is logged as a cross-check only; it never sizes a bet.
    bankroll_usd: float = 1000.0  # demo bankroll baseline; overwritten from API when live
    unit_fraction: float = 0.01  # 1 unit = 1% of bankroll
    max_units_per_trade: float = 1.0  # standardized cap: one unit maximum per event
    tier_high_units: float = 1.0
    tier_medium_units: float = 0.5
    tier_low_units: float = 0.25
    tier_high_max_disagreement: float = 0.03
    tier_high_min_ev_usd: float = 0.05
    tier_med_max_disagreement: float = 0.08
    tier_med_min_ev_usd: float = 0.02
    max_daily_units: float = 20.0
    # exit discipline (pre-registered in v2 specs; see exits.py). Evaluated
    # every cycle for every open position; first matching rule wins.
    exit_hard_stop_fraction: float = 0.50   # held-side price <= 50% of entry -> EXIT
    exit_stop_loss_usd: float = 0.10        # adverse move >= $0.10 (same threshold as jump alerts) -> EXIT
    exit_take_profit_usd: float = 0.30      # favorable move >= $0.30 -> EXIT (lock in; re-entry must re-pass gates)
    exit_take_profit_price: float = 0.90    # held-side price >= $0.90 -> EXIT regardless of entry
    min_ev_per_contract_usd: float = 0.03
    # SH-STRAT-005 (market-derived slate): the model must disagree with the
    # executable ASK by at least this probability before a signal is
    # considered, so a 1-cent quote noise cannot be read as an edge.
    min_edge_prob: float = 0.03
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
    # Decided-event refusal (session 0a49a1c5, 2026-12-26). A demo event whose
    # book already prices one club at >= this YES bid (equivalently the other
    # club's YES ask <= 1 - this) has been decided on the exchange even when
    # its close_time is still in the future. Live cycle 2026-12-26T00:45Z
    # bought 125 LAL YES at $0.02 while PHI was quoted bid 0.99/ask 1.00.
    slate_decided_price_usd: float = 0.95
    # A demo event whose date (from the event ticker) is before today is
    # refused: a stale slate row must never be ordered. Off only for replays.
    slate_allow_past_event_dates: bool = False
    # Slate-only hard gates: AGREEMENT is hard here (the live incident passed
    # 9/10 gates with a 0.52 estimator disagreement). The global
    # ``hard_gates`` tuple, used by the sports profile, is unchanged.
    slate_hard_gates: tuple = ("PROVENANCE", "RISK_LIMITS", "AGREEMENT")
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
