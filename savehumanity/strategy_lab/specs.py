"""Frozen strategy and validation-gate specifications for Strategy Lab v1 and v2.

A specification is immutable by convention and content addressed by SHA-256.
Changing any signal, gate, threshold, universe, sizing, fee, or settlement rule
requires a new strategy_id/version; existing frozen files are never overwritten.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable


GATE_NAMES = (
    "ENTRY_TIMING",      # hard: valid quote strictly before resolution observation
    "PROVENANCE",        # hard: demo-sourced quote and resolution; no synthetic rows
    "QUOTE_VALID",       # hard: executable two-sided book and sane side price
    "RISK_LIMITS",       # hard: one unit cap, daily/open/series exposure and duplicate cap
    "SAMPLE_SIZE",       # soft: established pre-signal history
    "LIQUIDITY",         # soft: spread and observed volume
    "MOVE_SIZE",         # soft: established long-lookback move meets threshold
    "MOVE_Z",            # soft: short move is not an extreme outlier vs prior changes
    "AGREEMENT",         # soft: two price-only estimators disagree by too much
    "EXPECTED_VALUE",    # soft: positive net EV and bounded model/market gap
)
HARD_GATES = ("ENTRY_TIMING", "PROVENANCE", "QUOTE_VALID", "RISK_LIMITS")
SOFT_GATES = tuple(name for name in GATE_NAMES if name not in HARD_GATES)

ALL_GATES = GATE_NAMES
CORE8_GATES = tuple(name for name in GATE_NAMES if name not in {"MOVE_Z", "AGREEMENT"})
CORE6_GATES = tuple(name for name in GATE_NAMES if name not in {"MOVE_Z", "AGREEMENT", "SAMPLE_SIZE", "LIQUIDITY"})
HARD4_GATES = HARD_GATES
NO_AGREEMENT9_GATES = tuple(name for name in GATE_NAMES if name != "AGREEMENT")
# Nested v2 ladder: every configuration retains the four hard vetoes, then
# adds one soft gate at a time.  This makes gate-count ablations comparable.
V2_GATE_LADDER = HARD_GATES + (
    "SAMPLE_SIZE", "LIQUIDITY", "MOVE_SIZE", "MOVE_Z", "AGREEMENT", "EXPECTED_VALUE",
)
V2_MODELS = ("market", "momentum_short", "momentum_blend", "reversion_short", "reversion_blend")


def common_thresholds() -> dict[str, Any]:
    """Pre-registered common terms; values are research assumptions, not live fills."""
    return {
        "bankroll_usd": 1000.0,
        "unit_fraction": 0.01,
        "max_units_per_trade": 1.0,
        "max_contracts_per_trade": 500,
        "max_daily_units": 20.0,
        "max_open_exposure_usd": 200.0,
        "max_series_exposure_usd": 200.0,
        "fee_rate": 0.07,
        "fee_model": "approximate fee_rate * entry_price * (1-entry_price) per contract; verify actual series fees before execution",
        "min_history_quotes": 3,
        "min_history_seconds": 600.0,
        "min_history_deltas": 3,
        "lookback_seconds": 3600.0,
        "max_reference_age_seconds": 604800.0,
        "max_quote_gap_seconds": 86400.0,
        "max_move_z": 4.0,
        "min_move_usd": 0.05,
        "max_spread_usd": 0.06,
        "min_entry_price_usd": 0.10,
        "max_entry_price_usd": 0.95,
        "max_estimator_disagreement": 0.15,
        "min_ev_per_contract_usd": 0.03,
        "max_model_market_gap": 0.20,
        "momentum_beta_short": 0.25,
        "momentum_beta_long": 0.25,
        "tier_high_units": 1.0,
        "tier_high_max_disagreement": 0.03,
        "tier_high_min_ev_usd": 0.05,
        "tier_medium_units": 0.5,
        "tier_medium_max_disagreement": 0.08,
        "tier_medium_min_ev_usd": 0.02,
        "tier_low_units": 0.25,
        "side_rule": "evaluate YES and implied-NO independently; rank by net EV, then lower entry price, then YES; first eligible signal per ticker wins",
        "complement_rule": "paper NO entry price = 1 - YES bid (implied NO ask); flag complement_assumed and report a YES-only sensitivity",
        "settlement_rule": "hold to the first finalized/determined YES/NO resolution observed after entry; YES pays 1 if result=yes, NO pays 1 if result=no; no early exit",
        "resolution_time_rule": "use detected_at as a conservative resolution-availability timestamp; entry ts must be strictly earlier; same-timestamp and post-resolution quotes are excluded",
        "account": "paper_research_only_no_orders",
        "universe": "archived Kalshi DEMO binary markets with finalized/determined YES/NO resolutions",
        "development_holdout_rule": "sort resolved tickers by resolution detected_at; first 70% development, remaining 30% chronological holdout; no outcome from the holdout is used to fit or select a v1 threshold",
    }


@dataclass(frozen=True)
class StrategySpec:
    strategy_id: str
    model: str
    gate_names: tuple[str, ...]
    min_gate_fraction: float
    thresholds: dict[str, Any] = field(default_factory=common_thresholds)
    version: str = "1.0.0"

    def __post_init__(self) -> None:
        object.__setattr__(self, "gate_names", tuple(self.gate_names))
        object.__setattr__(self, "thresholds", dict(self.thresholds))
        if self.model not in {"market", "momentum_short", "momentum_blend", "reversion_short", "reversion_blend"}:
            raise ValueError(f"unknown model {self.model!r}")
        if not self.gate_names or len(set(self.gate_names)) != len(self.gate_names):
            raise ValueError("gate_names must be non-empty and unique")
        unknown = set(self.gate_names) - set(GATE_NAMES)
        if unknown:
            raise ValueError(f"unknown gates: {sorted(unknown)}")
        missing_hard = set(HARD_GATES) - set(self.gate_names)
        # HARD4 and all normal configurations contain every hard gate.  A
        # configuration that drops a hard gate is not a valid trading policy.
        if missing_hard:
            raise ValueError(f"hard gates missing: {sorted(missing_hard)}")
        if not 0.0 < float(self.min_gate_fraction) <= 1.0:
            raise ValueError("min_gate_fraction must be in (0, 1]")

    def payload(self) -> dict[str, Any]:
        return {
            "strategy_id": self.strategy_id,
            "version": self.version,
            "model": self.model,
            "gate_names": list(self.gate_names),
            "min_gate_fraction": self.min_gate_fraction,
            "thresholds": self.thresholds,
            "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        }


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def spec_sha256(spec: StrategySpec) -> str:
    return hashlib.sha256(canonical_json(spec.payload()).encode("utf-8")).hexdigest()


def _spec(
    strategy_id: str,
    model: str,
    gates: Iterable[str] = ALL_GATES,
    fraction: float = 0.75,
    **changes: Any,
) -> StrategySpec:
    thresholds = common_thresholds()
    thresholds.update(changes)
    return StrategySpec(strategy_id, model, tuple(gates), fraction, thresholds)


def v1_specs() -> list[StrategySpec]:
    """The complete frozen v1 experiment grid, fixed before archived outcomes run."""
    return [
        _spec("SL-MARKET-FULL10-V1", "market", min_move_usd=0.0),
        _spec("SL-MARKET-HARD4-V1", "market", HARD4_GATES, 1.0, min_move_usd=0.0),
        _spec("SL-MOMENTUM-SHORT-FULL10-V1", "momentum_short", min_move_usd=0.05),
        _spec("SL-MOMENTUM-SHORT-CORE8-V1", "momentum_short", CORE8_GATES, min_move_usd=0.05),
        _spec("SL-MOMENTUM-SHORT-STRICT10-V1", "momentum_short", ALL_GATES, 0.90, min_move_usd=0.05),
        _spec("SL-MOMENTUM-BLEND-FULL10-V1", "momentum_blend", min_move_usd=0.05),
        _spec("SL-MOMENTUM-BLEND-CORE8-V1", "momentum_blend", CORE8_GATES, min_move_usd=0.05),
        _spec("SL-MOMENTUM-BLEND-CORE6-V1", "momentum_blend", CORE6_GATES, 2 / 3, min_move_usd=0.05),
        _spec("SL-MOMENTUM-BLEND-HARD4-V1", "momentum_blend", HARD4_GATES, 1.0, min_move_usd=0.05),
        _spec("SL-MOMENTUM-BLEND-NOAGR9-V1", "momentum_blend", NO_AGREEMENT9_GATES, min_move_usd=0.05),
        _spec("SL-REVERSION-SHORT-FULL10-V1", "reversion_short", min_move_usd=0.05),
        _spec("SL-REVERSION-BLEND-FULL10-V1", "reversion_blend", min_move_usd=0.05),
        _spec("SL-REVERSION-BLEND-CORE8-V1", "reversion_blend", CORE8_GATES, min_move_usd=0.05),
        _spec("SL-JUMP-MOMENTUM-FULL10-V1", "momentum_blend", min_move_usd=0.10),
        _spec("SL-JUMP-MOMENTUM-CORE8-V1", "momentum_blend", CORE8_GATES, min_move_usd=0.10),
    ]


def v2_specs() -> list[StrategySpec]:
    """Pre-registered nested gate-count ablation; does not alter v1 specs.

    All configurations use the same 75% selected-gate threshold.  Hard gates
    remain mandatory, so G4 is the hard-veto baseline and G10 uses all ten
    gates.  A new version is required for any subsequent threshold change.
    """
    output: list[StrategySpec] = []
    for model in V2_MODELS:
        for gate_count in range(4, 11):
            thresholds = common_thresholds()
            thresholds["min_move_usd"] = 0.0 if model == "market" else 0.05
            strategy_id = f"SL2-{model.upper()}-G{gate_count}-T75-V1"
            output.append(StrategySpec(
                strategy_id=strategy_id, model=model,
                gate_names=V2_GATE_LADDER[:gate_count], min_gate_fraction=0.75,
                thresholds=thresholds, version="2.0.0",
            ))
    return output


def specs_for_set(name: str) -> list[StrategySpec]:
    if name == "v1":
        return v1_specs()
    if name == "v2":
        return v2_specs()
    raise ValueError(f"unknown strategy spec set {name!r}")


def specs_by_id() -> dict[str, StrategySpec]:
    return {spec.strategy_id: spec for spec in v1_specs()}


def safe_stem(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._") or "strategy"


def write_frozen_specs(directory: str | Path, specs: Iterable[StrategySpec] | None = None) -> list[Path]:
    """Write each spec once; refuse any in-place change under the same strategy_id."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for spec in specs if specs is not None else v1_specs():
        digest = spec_sha256(spec)
        path = directory / f"{safe_stem(spec.strategy_id)}__{digest[:16]}.json"
        payload = {"spec": spec.payload(), "payload_sha256": digest}
        # A new hash must mean a new strategy version, not a silent second
        # pre-registration under the same public strategy_id.
        for old_path in sorted(directory.glob(f"{safe_stem(spec.strategy_id)}__*.json")):
            old = json.loads(old_path.read_text(encoding="utf-8"))
            if old.get("spec", {}).get("strategy_id") == spec.strategy_id and old.get("payload_sha256") != digest:
                raise ValueError(f"frozen specification changed in place: {old_path}")
        if path.exists():
            if json.loads(path.read_text(encoding="utf-8")) != payload:
                raise ValueError(f"frozen specification changed in place: {path}")
        else:
            path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        paths.append(path)
    return paths
