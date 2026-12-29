"""Central configuration. All thresholds are explicit and versioned;
strategy pre-registrations (ledger.py) freeze the values in force at
first bet so later edits cannot rewrite history."""
from __future__ import annotations

from dataclasses import dataclass, field

# --- Kalshi DEMO only. Never point these at the production host. ---
KALSHI_DEMO_REST = "https://external-api.demo.kalshi.co/trade-api/v2"
KALSHI_DEMO_READ_REST = "https://external-api-read.demo.kalshi.co/trade-api/v2"
KALSHI_DEMO_REST_ALT = "https://demo-api.kalshi.co/trade-api/v2"
KALSHI_DEMO_WS = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
KALSHI_DEMO_WS_ALT = "wss://demo-api.kalshi.co/trade-api/ws/v2"
DEMO_ONLY_HOSTS = (
    "external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
    "demo-api.kalshi.co", "external-api-ws.demo.kalshi.co",
)

# --- Validation gates: 10 per event. A trade may be placed when at
# least `required_gate_fraction` of applicable gates pass. Per project
# instruction the required fraction is capped at 0.75 ("allow up to
# 75% of validation gates passed to place a trade"); pre-registrations
# may lower it to 0.70, never raise it without a new pre-registration.
MAX_REQUIRED_GATE_FRACTION = 0.75
MIN_REQUIRED_GATE_FRACTION = 0.70
DEFAULT_REQUIRED_GATE_FRACTION = 0.75


@dataclass(frozen=True)
class GateConfig:
    required_fraction: float = DEFAULT_REQUIRED_GATE_FRACTION
    max_data_age_hours: float = 30.0          # freshness gate
    min_edge: float = 0.05                    # EV gate: model_p - price
    max_estimator_disagreement: float = 0.12  # agreement gate (prob units)
    max_luck_z: float = 1.5                   # luck band gate
    market_anchor_tol: float = 0.15           # |blend - model| tolerance
    max_key_player_minutes_impact: float = 0.25  # injury gate
    max_travel_km: float = 2500.0             # rest/travel gate
    disallow_third_game_in_four: bool = True
    max_spread_cents: float = 6.0             # risk/liquidity gate
    price_floor: float = 0.05
    price_ceiling: float = 0.95

    def validate(self) -> None:
        if not (MIN_REQUIRED_GATE_FRACTION <= self.required_fraction <= MAX_REQUIRED_GATE_FRACTION):
            raise ValueError(
                f"required_fraction must be within "
                f"[{MIN_REQUIRED_GATE_FRACTION}, {MAX_REQUIRED_GATE_FRACTION}]"
            )


@dataclass(frozen=True)
class SimConfig:
    n_sims: int = 20_000
    margin_sd: float = 12.0        # typical NBA single-game margin SD (pts)
    total_mean: float = 224.0      # typical NBA combined-score mean
    total_sd: float = 18.0
    player_sd_floor: float = 4.0
    seed: int = 20261225


@dataclass(frozen=True)
class StakingConfig:
    """Standardised 1-unit confidence system: every bet is sized in
    units of `unit_dollars`, scaled 0.5x-2.0x by measured confidence.
    Full Kelly is computed for reporting but capped by the unit cap."""
    unit_dollars: float = 10.0     # DEMO dollars per 1.0 unit
    max_units: float = 2.0
    min_units: float = 0.5
    max_portfolio_heat_units: float = 20.0  # sum of open units cap


@dataclass(frozen=True)
class SystemConfig:
    gates: GateConfig = field(default_factory=GateConfig)
    sim: SimConfig = field(default_factory=SimConfig)
    staking: StakingConfig = field(default_factory=StakingConfig)
    # Weights of the two independent estimators in the *underneath*
    # blend, set by measured out-of-sample log-loss (ledger calibration).
    # Provisional 0.5/0.5 until >=30 settled picks are measured.
    estimator_weights: tuple[float, float] = (0.5, 0.5)
    market_prior_weight: float = 0.30  # provisional; log-loss weighted once measured
    jump_threshold_cents: float = 10.0  # price-jump news-flag threshold ($0.10)
