"""Data models for the branch-local, paper-only walk-forward harness.

The models deliberately carry an evidence class on every observation.  A
synthetic fixture can be used to test the mechanism, but it can never become
an official result or a verified Kalshi fill by changing a boolean elsewhere.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


SYNTHETIC_FIXTURE_EVIDENCE = "synthetic_fixture"
# Backward-compatible name used by the original fixture harness.  It denotes
# fixture *inputs*, not the separate paper execution class below.
PAPER_EVIDENCE = SYNTHETIC_FIXTURE_EVIDENCE
PAPER_RECORD_CLASS = "paper"
OFFICIAL_EVIDENCE = "official_verified"
DEMO_ARCHIVE_EVIDENCE = "kalshi_demo_archive"
"""Evidence and execution classes are intentionally separate.

``PAPER_RECORD_CLASS`` identifies paper records without implying a fill.
``SYNTHETIC_FIXTURE_EVIDENCE`` identifies mechanism-test inputs.
``DEMO_ARCHIVE_EVIDENCE`` describes a persisted Kalshi **demo** quote.  It can
be paired with an official final through ``metadata.settlement_evidence_class``
for paper research, but it is never an official sports feed or a verified fill.
"""


def default_thresholds() -> dict[str, Any]:
    """Pre-registered defaults; change requires a new strategy_id."""
    return {
        "gate_pass_fraction": 0.75,
        "hard_gates": [
            "FRESHNESS", "PROVENANCE", "SAMPLE_MC", "INJURY_RISK",
            "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS",
        ],
        "min_ev_per_contract_usd": 0.01,
        "max_estimator_disagreement": 0.15,
        "max_luck_z": 3.0,
        "min_simulations": 500,
        "max_mc_stderr": 0.03,
        "max_injury_swing": 0.10,
        "max_spread_usd": 0.06,
        "min_open_interest": 50,
        "max_data_age_hours": 24.0,
        "max_event_exposure_fraction": 0.20,
        "max_daily_units": 20.0,
        "unit_fraction": 0.01,
        "max_units_per_trade": 1.0,
        "tier_high_units": 1.0,
        "tier_high_max_disagreement": 0.03,
        "tier_high_min_ev_usd": 0.05,
        "tier_medium_units": 0.5,
        "tier_medium_max_disagreement": 0.08,
        "tier_medium_min_ev_usd": 0.02,
        "tier_low_units": 0.25,
        "fee_rate": 0.07,
        "min_calibration_events": 8,
        "default_home_win_rate": 0.59,
        "margin_sd": {
            "NBA": 12.0,
            "NFL": 13.5,
            "NCAA Football": 17.0,
            "NCAA Men's Basketball": 11.0,
            "NCAA Women's Basketball": 13.0,
        },
        "pythagorean_exponent": {
            "NBA": 13.91,
            "NFL": 2.37,
            "NCAA Football": 2.36,
            "NCAA Men's Basketball": 10.0,
            "NCAA Women's Basketball": 10.0,
        },
    }


@dataclass(frozen=True)
class StrategySpec:
    """A frozen strategy definition.

    ``thresholds`` is serialized verbatim into the pre-registration hash.
    Callers must create a new strategy_id when any threshold changes.
    """

    strategy_id: str
    signal: str
    universe: tuple[str, ...]
    thresholds: dict[str, Any] = field(default_factory=default_thresholds)
    settlement_rule: str = (
        "Settle only when verified_final=true and both final scores are present; "
        "paper fixtures remain explicitly synthetic and never count as official settlements"
    )
    account: str = "paper_only_no_orders"

    def __post_init__(self) -> None:
        # Copy mutable inputs so a caller cannot silently alter a frozen spec.
        object.__setattr__(self, "universe", tuple(self.universe))
        object.__setattr__(self, "thresholds", dict(self.thresholds))

    def payload(self) -> dict[str, Any]:
        return {
            "strategy_id": self.strategy_id,
            "signal": self.signal,
            "universe": list(self.universe),
            "thresholds": self.thresholds,
            "settlement_rule": self.settlement_rule,
            "account": self.account,
        }


@dataclass(frozen=True)
class Observation:
    """One pre-game market observation and, optionally, its later result.

    Stats may be per-game values or totals when ``games_played`` is supplied;
    the simulator uses the explicit ``*_per_game`` keys when present.
    """

    game_id: str
    date: str
    league: str
    home: str
    away: str
    market_ticker: str
    market_home_price: float
    market_away_price: float | None = None
    home_stats: dict[str, Any] = field(default_factory=dict)
    away_stats: dict[str, Any] = field(default_factory=dict)
    home_score: int | None = None
    away_score: int | None = None
    verified_final: bool = False
    evidence_class: str = PAPER_EVIDENCE
    source_url: str = ""
    retrieved_at: float | str | None = None
    evaluated_at: float | str | None = None
    tip_time: float | str | None = None
    final_at: float | str | None = None
    injury_status_known: bool = True
    injury_adjustment: float = 0.0
    relied_player_out_unpriced: bool = False
    spread_usd: float | None = 0.04
    open_interest: int | None = 100
    rest_home_days: int = 2
    rest_away_days: int = 2
    travel_home_miles: float = 0.0
    travel_away_miles: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.game_id or not self.league or not self.home or not self.away:
            raise ValueError("game_id, league, home and away are required")
        # Boundary prices are real archived quotes.  They are retained for
        # audit and sizing rejects them; they are never replaced by a midpoint.
        if not 0.0 <= float(self.market_home_price) <= 1.0:
            raise ValueError("market_home_price must be between 0 and 1 inclusive")
        if self.market_away_price is not None and not 0.0 <= float(self.market_away_price) <= 1.0:
            raise ValueError("market_away_price must be between 0 and 1 inclusive when supplied")

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Observation":
        known = {f.name for f in cls.__dataclass_fields__.values()}  # type: ignore[attr-defined]
        kwargs = {k: v for k, v in value.items() if k in known}
        return cls(**kwargs)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
