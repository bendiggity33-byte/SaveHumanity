# SH-UID:unique_id('sh8c4f2a9e1b7d6c/gates.py')
"""Per-event validation gates: up to TEN distinct gates evaluated for
every candidate trade, each returning pass/fail with evidence text that
is logged whether the trade is accepted or rejected. A trade requires
>= required_fraction (default 75%, capped at 75% by config) of gates
passed AND no hard blocker (duplicate / negative EV)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .config import GateConfig
from .core import GameInput
from .estimators import EstimatorResult


@dataclass
class GateResult:
    name: str
    passed: bool | None          # None = insufficient data (counts as not passed)
    evidence: str
    value: float | None = None


@dataclass
class GateContext:
    game: GameInput
    est_a: EstimatorResult
    est_b: EstimatorResult
    blended_p: float
    anchored_p: float
    disagreement: float
    luck: dict
    rest_home: dict
    rest_away: dict
    travel_home_km: float | None
    travel_away_km: float | None
    max_minutes_impact: float
    now: datetime
    p_side: float = 0.5        # anchored probability of the BACKED side
    price_side: float = 0.5    # market price of the backed side (YES or NO)
    paper_sample_mode: bool = False  # True: sample data may paper-trade, never live-order
    open_tickers: set[str] = field(default_factory=set)
    is_parlay_leg: bool = False
    parlay_correlation_ok: bool = True


def _official_source(game: GameInput) -> bool:
    return game.source in {"official", "exchange"} and bool(game.source_url)


def gate_freshness(ctx: GateContext, cfg: GateConfig) -> GateResult:
    ts = ctx.game.data_retrieved_at or ctx.game.retrieved_at
    if ts is None:
        return GateResult("1_freshness", None, "no data retrieval timestamp recorded")
    age_h = (ctx.now - ts).total_seconds() / 3600
    return GateResult("1_freshness", age_h <= cfg.max_data_age_hours,
                      f"data age {age_h:.1f}h (limit {cfg.max_data_age_hours}h)", age_h)


def gate_provenance(ctx: GateContext, cfg: GateConfig) -> GateResult:
    ok = _official_source(ctx.game)
    if ok:
        ev = f"source={ctx.game.source} url={ctx.game.source_url} (official/exchange with URL)"
    elif ctx.paper_sample_mode and ctx.game.source == "sample":
        ok = True  # paper-only waiver: live orders from sample data are hard-blocked in evaluate_gates
        ev = (f"source=sample (url={ctx.game.source_url or 'MISSING'}) — PAPER SAMPLE MODE: "
              f"recorded as a paper trade, live demo order suppressed")
    else:
        ev = (f"source={ctx.game.source} url={ctx.game.source_url or 'MISSING'} "
              f"(sample/unlabelled data cannot justify a bet)")
    return GateResult("2_provenance_official", ok, ev)


def gate_simulation_edge(ctx: GateContext, cfg: GateConfig) -> GateResult:
    if ctx.game.market is None:
        return GateResult("3_simulation_edge", None, "no market price available")
    edge = ctx.p_side - ctx.price_side
    ok = edge >= cfg.min_edge and 0.02 < ctx.p_side < 0.98
    return GateResult("3_simulation_edge", ok,
                      f"backed-side anchored p={ctx.p_side:.3f} vs price={ctx.price_side:.3f} "
                      f"-> edge {edge:+.3f} (min {cfg.min_edge})", edge)


def gate_estimator_agreement(ctx: GateContext, cfg: GateConfig) -> GateResult:
    ok = ctx.disagreement <= cfg.max_estimator_disagreement
    return GateResult("4_estimator_agreement", ok,
                      f"|pA-pB|={ctx.disagreement:.3f} (max {cfg.max_estimator_disagreement}); "
                      f"disagreement is the headline confidence signal", ctx.disagreement)


def gate_luck_band(ctx: GateContext, cfg: GateConfig) -> GateResult:
    zh = ctx.luck["home"]["z"]; za = ctx.luck["away"]["z"]
    z = zh if ctx.anchored_p >= 0.5 else za
    side = "home" if ctx.anchored_p >= 0.5 else "away"
    ok = abs(z) <= cfg.max_luck_z
    return GateResult("5_luck_band", ok,
                      f"{side} luck z={z:+.2f} (band ±{cfg.max_luck_z}); "
                      f"refusing to lean on a team outside the noise band", z)


def gate_market_anchor(ctx: GateContext, cfg: GateConfig) -> GateResult:
    drift = abs(ctx.anchored_p - ctx.blended_p)
    ok = drift <= cfg.market_anchor_tol
    return GateResult("6_market_anchor", ok,
                      f"|anchored-blend|={drift:.3f} (tol {cfg.market_anchor_tol}); "
                      f"blend={ctx.blended_p:.3f} anchored={ctx.anchored_p:.3f}", drift)


def gate_injury(ctx: GateContext, cfg: GateConfig) -> GateResult:
    rev = ctx.game.injury_revision_at
    age_note = "no injury-report revision time recorded"
    fresh = False
    if rev is not None:
        age_h = (ctx.now - rev).total_seconds() / 3600
        age_note = f"injury report revised {age_h:.1f}h ago"
        fresh = age_h <= cfg.max_data_age_hours
    ok = ctx.max_minutes_impact <= cfg.max_key_player_minutes_impact and fresh
    return GateResult("7_injury_certainty", ok,
                      f"max key-player minutes impact={ctx.max_minutes_impact:.2f} "
                      f"(cap {cfg.max_key_player_minutes_impact}); {age_note}", ctx.max_minutes_impact)


def gate_rest_travel(ctx: GateContext, cfg: GateConfig) -> GateResult:
    trav = max(ctx.travel_home_km or 0.0, ctx.travel_away_km or 0.0)
    third = ctx.rest_home.get("third_game_in_four") or ctx.rest_away.get("third_game_in_four")
    reasons = []
    if cfg.disallow_third_game_in_four and third:
        reasons.append("3rd game in 4 days on one side")
    if trav > cfg.max_travel_km:
        reasons.append(f"travel {trav:.0f}km > {cfg.max_travel_km:.0f}km")
    ok = not reasons
    return GateResult("8_rest_travel", ok,
                      "; ".join(reasons) if reasons else
                      f"rest home={ctx.rest_home.get('rest_days')}d away={ctx.rest_away.get('rest_days')}d; "
                      f"max travel {trav:.0f}km", trav)


def gate_correlation(ctx: GateContext, cfg: GateConfig) -> GateResult:
    if not ctx.is_parlay_leg:
        return GateResult("9_correlation", True, "single-leg market: no parlay correlation to price")
    return GateResult("9_correlation", ctx.parlay_correlation_ok,
                      "parlay priced with measured rho (copula), not naive product"
                      if ctx.parlay_correlation_ok else "measured-rho parlay price fails edge floor")


def gate_risk_liquidity(ctx: GateContext, cfg: GateConfig) -> GateResult:
    m = ctx.game.market
    if m is None:
        return GateResult("10_risk_liquidity", None, "no market quote")
    spread = None
    if m.yes_bid is not None and m.yes_ask is not None:
        spread = (m.yes_ask - m.yes_bid) * 100
    dup = m.ticker in ctx.open_tickers
    problems = []
    if dup:
        problems.append(f"duplicate open position on {m.ticker} — order blocked")
    if spread is not None and spread > cfg.max_spread_cents:
        problems.append(f"spread {spread:.1f}c > {cfg.max_spread_cents}c")
    if not (cfg.price_floor <= ctx.price_side <= cfg.price_ceiling):
        problems.append(f"backed-side price {ctx.price_side:.2f} outside [{cfg.price_floor},{cfg.price_ceiling}]")
    return GateResult("10_risk_liquidity", not problems,
                      "; ".join(problems) if problems else
                      f"spread={spread if spread is None else round(spread,1)}c backed-side price={ctx.price_side:.2f} no duplicate",
                      spread)


ALL_GATES = [
    gate_freshness, gate_provenance, gate_simulation_edge, gate_estimator_agreement,
    gate_luck_band, gate_market_anchor, gate_injury, gate_correlation,
    gate_rest_travel, gate_risk_liquidity,
]


@dataclass
class GateVerdict:
    results: list[GateResult]
    passed_fraction: float
    trade_allowed: bool
    blockers: list[str]

    def summary(self) -> str:
        return (f"{sum(1 for r in self.results if r.passed)}/10 gates passed "
                f"({self.passed_fraction:.0%}); allowed={self.trade_allowed}"
                + (f"; blockers={self.blockers}" if self.blockers else ""))


def evaluate_gates(ctx: GateContext, cfg: GateConfig) -> GateVerdict:
    cfg.validate()
    results = [g(ctx, cfg) for g in ALL_GATES]
    passed = sum(1 for r in results if r.passed)
    frac = passed / len(results)
    blockers = []
    by_name = {r.name: r for r in results}
    if by_name["10_risk_liquidity"].passed is False and "duplicate" in by_name["10_risk_liquidity"].evidence:
        blockers.append("duplicate_order_prevented")
    if by_name["3_simulation_edge"].value is not None and by_name["3_simulation_edge"].value < 0:
        blockers.append("negative_expected_value")
    if not ctx.paper_sample_mode and by_name["2_provenance_official"].passed is False:
        blockers.append("provenance_not_official_for_live_order")
    allowed = frac >= cfg.required_fraction and not blockers
    return GateVerdict(results, frac, allowed, blockers)
