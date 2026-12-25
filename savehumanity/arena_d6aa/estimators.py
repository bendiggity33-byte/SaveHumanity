"""Blending, calibration, market-anchored prior, EV & 1-unit sizing.

- Headline confidence = disagreement between Estimator A (ratings) and
  Estimator B (Monte Carlo). The blend is published underneath, never alone.
- Market-anchored prior: final = w*model + (1-w)*market, w from measured
  out-of-sample log-loss of each (inverse-loss weighting). Before enough
  settled history exists the prior is flagged UNCALIBRATED (w=0.5).
- 1-unit confidence system: 1 unit = 1% of bankroll. Units per bet come
  from edge and disagreement, then hard-capped. Every bet is an integer/
  quarter-unit multiple — no ad-hoc dollar sizing.
"""
from __future__ import annotations

import math


def log_loss(probs, outcomes) -> float:
    eps = 1e-9
    tot = 0.0
    n = 0
    for p, o in zip(probs, outcomes):
        p = min(max(float(p), eps), 1 - eps)
        tot += -(o * math.log(p) + (1 - o) * math.log(1 - p))
        n += 1
    return tot / n if n else float("nan")


def inverse_loss_weights(ll_model: float, ll_market: float) -> float:
    """Weight on model. Lower loss -> higher weight. Guards NaN/zero."""
    def inv(x):
        if x is None or (isinstance(x, float) and math.isnan(x)):
            return 0.0
        return 1.0 / max(float(x), 0.02)
    a, b = inv(ll_model), inv(ll_market)
    if a + b == 0:
        return 0.5
    return a / (a + b)


def blend_with_market_prior(model_prob: float, market_prob: float,
                            history: list | None) -> dict:
    """history: settled rows with keys model_prob, market_prob, outcome(0/1)."""
    if history and len(history) >= 20:
        ll_m = log_loss([h["model_prob"] for h in history], [h["outcome"] for h in history])
        ll_k = log_loss([h["market_prob"] for h in history], [h["outcome"] for h in history])
        w = inverse_loss_weights(ll_m, ll_k)
        calibrated = True
    else:
        ll_m = ll_k = float("nan")
        w, calibrated = 0.5, False
    final = w * model_prob + (1 - w) * market_prob
    return {"model_prob": model_prob, "market_prob": market_prob, "final_prob": final,
            "weight_on_model": w, "calibrated": calibrated,
            "log_loss_model": ll_m, "log_loss_market": ll_k,
            "n_history": len(history or [])}


def expected_value(prob: float, price_cents: float, fee_per_contract_cents=0.0) -> float:
    """EV per contract in cents. Betting YES at price p¢: win (100-p-fee) w.p. prob."""
    return prob * (100 - price_cents) - (1 - prob) * price_cents - fee_per_contract_cents


def kelly_fraction(prob: float, price_cents: float) -> float:
    """Full Kelly fraction of bankroll for a binary contract."""
    p = price_cents / 100.0
    if p <= 0 or p >= 1:
        return 0.0
    b = (1 - p) / p          # net odds
    q = 1 - prob
    return max(0.0, (b * prob - q) / b)


def units_for_bet(*, prob: float, price_cents: float, disagreement: float,
                  unit_fraction=0.01, max_units=3.0) -> dict:
    """Standardized 1-unit confidence sizing.

    raw = half-Kelly / 1-unit fraction, then penalized by estimator
    disagreement (disagreement >= 0.15 halves size; >= 0.25 quarters it),
    rounded DOWN to nearest 0.25 unit, floor 0.25 / cap max_units.
    A bet with EV <= 0 sizes to 0 (gate G4 will also block it)."""
    ev = expected_value(prob, price_cents)
    if ev <= 0:
        return {"units": 0.0, "ev_cents": ev, "kelly": 0.0, "reason": "non-positive EV"}
    kel = kelly_fraction(prob, price_cents)
    raw = (0.5 * kel) / unit_fraction
    if disagreement >= 0.25:
        raw *= 0.25
    elif disagreement >= 0.15:
        raw *= 0.5
    units = math.floor(raw * 4) / 4.0
    units = max(0.25, min(units, max_units))
    return {"units": units, "ev_cents": ev, "kelly": kel,
            "reason": f"½-Kelly × disagreement-penalty({disagreement:.3f}), rounded to 0.25u"}


def confidence_tier(disagreement: float, edge: float) -> str:
    if disagreement <= 0.05 and edge >= 0.08:
        return "A (high: estimators agree, large edge)"
    if disagreement <= 0.12 and edge >= 0.04:
        return "B (medium)"
    if disagreement <= 0.20:
        return "C (low)"
    return "D (avoid: estimators disagree strongly)"
