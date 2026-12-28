"""Strategy registry, pre-registration freeze, and 1-unit sizing.

Every strategy MUST be pre-registered (signal, thresholds, universe and the
exact settlement rule) and its file hash-frozen in the tamper-evident ledger
*before its first bet*. Changing a frozen strategy requires a new version.

Standardised betting (1-unit confidence system):
  1 unit = 1% of bankroll risk (default). Stake for an event is chosen from
  confidence tiers {0.25, 0.5, 1.0} mapped from edge + estimator agreement,
  capped at quarter-Kelly and hard-capped at 1.0 unit. Larger values in old
  ledger records are history only and can never authorize a new order.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import RiskConfig
from .unique_names import unique_name

CONFIDENCE_TIERS = (0.25, 0.5, 1.0)
HARD_MAX_UNITS_PER_EVENT = 1.0


@dataclass(frozen=True)
class Strategy:
    strategy_id: str
    version: str
    hypothesis: str
    universe: str
    signal: str
    thresholds: dict
    settlement_rule: str
    sport_or_family: str = ""

    def preregistration(self) -> dict:
        # The hash covers the strategy *content* only (not frozen_at), so
        # re-running the freezer is idempotent; frozen_at records when the
        # file was first written.
        core = {
            "strategy_id": self.strategy_id,
            "version": self.version,
            "hypothesis": self.hypothesis,
            "universe": self.universe,
            "signal": self.signal,
            "thresholds": self.thresholds,
            "settlement_rule": self.settlement_rule,
            "sport_or_family": self.sport_or_family,
            "gate_policy": ">=75% of applicable validation gates must pass; G10 hard-blocks regardless",
        }
        body = dict(core)
        body["frozen_at"] = datetime.now(timezone.utc).isoformat()
        body["preregistration_sha256"] = hashlib.sha256(
            json.dumps(core, sort_keys=True).encode()).hexdigest()
        return body


DEFAULT_STRATEGIES: list[Strategy] = [
    Strategy(
        strategy_id="SH-FULLGAME-FADE-BLEND-V1",
        version="1.0.0",
        hypothesis=("Full-game simulation (two independent estimators) identifies "
                    "mispriced Kalshi game markets; positions only when estimators "
                    "agree and gates pass."),
        universe="NBA, NFL, NCAAF, NCAAMB, NCAWB full-game moneyline-equivalent Kalshi markets",
        signal="p_home_blend vs market p, edge>=thresholds.edge, disagreement<=thresholds.disagreement",
        thresholds={"edge": 0.03, "disagreement": 0.15, "luck_z_max": 2.0},
        settlement_rule="Kalshi official market result (yes/no). Internal PnL uses verified final score feed.",
        sport_or_family="FULL_GAME",
    ),
    Strategy(
        strategy_id="SH-PROP-9OF10-V1",
        version="1.0.0",
        hypothesis=("Players who cleared a prop line in >=9 of the last 10 games remain "
                    "mispriced when market line implies a materially lower probability."),
        universe="NBA/NCAAMB/NCAWB player props with >=10-game logs from verified sources",
        signal="clear_rate(last10)>=0.9 AND simulated p_over - market_implied >= thresholds.edge",
        thresholds={"min_clears_last_10": 9, "edge": 0.03},
        settlement_rule="Official box score stat strictly greater than the Kalshi line.",
        sport_or_family="PLAYER_PROP",
    ),
    Strategy(
        strategy_id="SH-WEATHER-FORECAST-REVISION-V1",
        version="1.0.0",
        hypothesis=("Kalshi weather contracts underreact to forecast revisions and "
                    "overreact to salient one-day forecasts; revisions vs settlement "
                    "station observations create tradable drift."),
        universe="Kalshi weather series (temperature/precipitation) with NWS forecast points",
        signal="|forecast-implied prob - market prob| >= thresholds.edge AND revision direction persists >=2 forecast cycles",
        thresholds={"edge": 0.03, "min_cycles": 2},
        settlement_rule="Kalshi official settlement (station observation per contract rules).",
        sport_or_family="WEATHER",
    ),
    Strategy(
        strategy_id="SH-PRICE-TIME-JUMP-V1",
        version="1.0.0",
        hypothesis=("Sharp >=$0.10 price moves in <15min without matching fundamental "
                    "news partially revert within 2h; moves with verified news persist."),
        universe="Liquid Kalshi markets across sports/crypto/finance/politics with tick history",
        signal="abs(delta_price)>=0.10 in window AND news-match classification per tracking module",
        thresholds={"jump_dollars": 0.10, "window_seconds": 900},
        settlement_rule="Kalshi official result; internal study outcome = price 2h after jump.",
        sport_or_family="PRICE_TIME",
    ),
]


def freeze_preregistrations(strategies: list[Strategy], root: Path,
                            ledger=None) -> list[Path]:
    """Write frozen pre-registration files and (optionally) ledger-stamp them."""
    out_dir = Path(root) / "strategies_prereg"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for s in strategies:
        body = s.preregistration()
        path = out_dir / unique_name(f"strategies_prereg/{s.strategy_id}_v{s.version}.json")
        if path.exists():
            existing = json.loads(path.read_text(encoding="utf-8"))
            if existing.get("preregistration_sha256") == body["preregistration_sha256"]:
                written.append(path)
                continue
            raise FileExistsError(
                f"Pre-registration already frozen with different content: {path}. "
                "Bump the strategy version instead of editing history.")
        path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
        if ledger is not None:
            ledger.append("STRATEGY_PREREGISTERED", {
                "strategy_id": s.strategy_id, "version": s.version,
                "file": path.name, "sha256": body["preregistration_sha256"]})
        written.append(path)
    return written


# ---------------------------------------------------------------------------
# 1-unit confidence sizing
# ---------------------------------------------------------------------------
def kelly_fraction(p_model: float, price: float) -> float:
    """Full-Kelly fraction of bankroll to risk on a binary at *price*."""
    if price <= 0 or price >= 1 or p_model <= price:
        return 0.0
    b = (1 - price) / price
    q = 1 - p_model
    return max(0.0, (b * p_model - q) / b)


def confidence_units(p_model: float, price: float, disagreement: float,
                     risk: RiskConfig) -> dict:
    """Map edge+agreement to standardised units, capped by quarter-Kelly."""
    edge = p_model - price
    if disagreement <= 0.05:
        tier = 1.0
    elif disagreement <= 0.15:
        tier = 1.0 if edge >= 0.08 else 0.5
    elif disagreement <= 0.30:
        tier = 0.5
    else:
        tier = 0.25
    full_kelly = kelly_fraction(p_model, price)
    kelly_units = (full_kelly * risk.kelly_fraction) / risk.unit_is_bankroll_fraction
    # The cap is deliberately independent of the dataclass value: a caller
    # constructing RiskConfig(max_units_per_event=2.0) must not bypass the
    # project's standardized one-unit policy.
    hard_cap = min(HARD_MAX_UNITS_PER_EVENT, max(0.0, float(risk.max_units_per_event)))
    units = min(tier, max(kelly_units, 0.0), hard_cap)
    # Round DOWN to the standard tier grid (never round a stake up).
    grid = [t for t in CONFIDENCE_TIERS if t <= units + 1e-12]
    units = grid[-1] if grid else 0.0
    return {"units": units, "tier_before_kelly_cap": tier,
            "full_kelly_bankroll_fraction": round(full_kelly, 4),
            "quarter_kelly_units_equivalent": round(kelly_units, 3),
            "hard_max_units_per_event": HARD_MAX_UNITS_PER_EVENT,
            "note": "1 unit = 1% bankroll risk; grid {0.25,0.5,1.0}; quarter-Kelly and hard 1-unit caps"}


def contracts_for_units(units: float, bankroll: float, price: float,
                        risk: RiskConfig) -> dict:
    """Return contracts costing no more than ``units`` standardized units.

    Both this function and :func:`confidence_units` enforce the hard cap, so
    a direct caller cannot accidentally turn a legacy 1.5/2.0-unit request
    into an executable order. Invalid/non-finite inputs fail closed.
    """
    try:
        requested = float(units)
        bankroll = float(bankroll)
        price = float(price)
    except (TypeError, ValueError):
        requested, bankroll, price = 0.0, 0.0, 0.0
    if (not math.isfinite(requested) or not math.isfinite(bankroll)
            or not math.isfinite(price) or requested <= 0 or bankroll <= 0 or price <= 0):
        return {"unit_dollars": 0.0, "risk_dollars": 0.0, "contracts": 0,
                "price_dollars": price if math.isfinite(price) else 0.0,
                "actual_risk_dollars": 0.0, "units": 0.0,
                "within_unit_cap": True, "reason": "invalid or non-positive sizing input"}
    units = min(requested, HARD_MAX_UNITS_PER_EVENT,
                max(0.0, float(risk.max_units_per_event)))
    unit_dollars = bankroll * risk.unit_is_bankroll_fraction
    risk_dollars = units * unit_dollars
    contracts = int(math.floor(risk_dollars / price)) if units > 0 else 0
    return {"unit_dollars": round(unit_dollars, 2), "risk_dollars": round(risk_dollars, 2),
            "contracts": contracts, "price_dollars": price, "units": units,
            "actual_risk_dollars": round(contracts * price, 2),
            "within_unit_cap": units <= HARD_MAX_UNITS_PER_EVENT + 1e-12,
            "reason": ("requested units exceeded 1.0 and were capped"
                       if requested > HARD_MAX_UNITS_PER_EVENT else "")}


# ---------------------------------------------------------------------------
# Daily parlay builder: players who cleared the line in 9 of last 10
# ---------------------------------------------------------------------------
def build_daily_parlays(player_props: list[dict], min_clears: int = 9,
                        last_n: int = 10, max_legs: int = 5) -> list[dict]:
    """Select prop legs clearing in >=min_clears of last *last_n*, price them."""
    legs = []
    for p in player_props:
        values = p.get("last_n_values", [])[-last_n:]
        clears = sum(1 for v in values if v > p["line"])
        if len(values) >= last_n and clears >= min_clears:
            legs.append({
                "player": p["player"], "stat": p["stat"], "line": p["line"],
                "clears_last_10": clears,
                "hit_rate": clears / last_n,
                "sim_p_over": p.get("sim_p_over"),
                "market_price": p.get("market_price"),
            })
    legs.sort(key=lambda d: (-d["hit_rate"], -(d["sim_p_over"] or 0)))
    legs = legs[:max_legs]
    naive = 1.0
    for leg in legs:
        p = leg["sim_p_over"] if leg["sim_p_over"] is not None else leg["hit_rate"]
        naive *= p
    return [{"legs": legs, "n_legs": len(legs), "p_naive_product_all_hit": round(naive, 4),
             "note": "Price legs with copula rho (models.price_parlay_copula) before betting; "
                     "correlated same-game legs must not use the naive product."}]
