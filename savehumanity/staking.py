"""Expected value + the standardized 1-unit confidence staking ladder.

Kalshi contracts pay $1. Per-contract EV at model probability p and price c
(after an assumed fee on c*(1-c)):

    EV = p*(1-c) - (1-p)*c - fee_rate * c*(1-c)      [== p - c - fee_term]

STANDARDIZED SIZING (v2, governing rule): ``confidence_tier_units`` maps
simulation confidence to exactly one of 1.00 / 0.50 / 0.25 / 0 units
(1 unit = 1% of bankroll). High confidence (both estimators agree within
0.03 and EV >= $0.05) stakes the full unit; disagreement de-stakes
automatically. No trade exceeds 1 unit. Fractional Kelly is a logged
cross-check only and never sizes a bet.

``units_for_trade`` is the LEGACY v1 integer ladder (0-5 units), retained
unchanged for v1 pre-registration reproducibility and existing tests. New
signals emitted by the pipeline use the standardized tiers under the v2
strategy IDs; v1 IDs/specs remain frozen in the ledger as history.
"""
from __future__ import annotations

import math


def ev_per_contract(p: float, price_usd: float, fee_rate: float = 0.07) -> float:
    return p - price_usd - fee_rate * price_usd * (1 - price_usd)


def kelly_fraction(p: float, price_usd: float) -> float:
    if price_usd <= 0 or price_usd >= 1:
        return 0.0
    b = (1.0 - price_usd) / price_usd  # net odds
    return max(0.0, (b * p - (1 - p)) / b)


def units_for_trade(*, p_final: float, price_usd: float, disagreement: float,
                    max_units: int = 5, min_edge_pct: float = 0.0) -> dict:
    if price_usd <= 0:
        return {"units": 0, "reason": "non-positive price"}
    edge_pct = (p_final - price_usd) / price_usd
    if edge_pct <= min_edge_pct:
        return {"units": 0, "reason": f"edge_pct {edge_pct:.3f} <= minimum {min_edge_pct}"}
    raw = 1 + int(math.floor(edge_pct * 20)) - int(math.floor(disagreement * 10))
    units = max(0, min(max_units, raw))
    return {"units": units, "edge_pct": edge_pct,
            "reason": (f"1 + floor({edge_pct:.3f}*20) - floor({disagreement:.3f}*10) "
                       f"= {raw}, clamped [0,{max_units}]")}


def confidence_tier_units(*, p_final: float, price_usd: float, disagreement: float,
                          ev_usd: float | None = None, fee_rate: float = 0.07,
                          cfg=None) -> dict:
    """STANDARDIZED 1-unit confidence tiers (v2). The governing sizing rule.

    Every bet is sized from the same ladder, driven by simulation-derived
    confidence (estimator disagreement) and after-fee EV per contract:

        High   1.00 unit   disagreement <= 0.03 and EV >= $0.05
        Medium 0.50 units  disagreement <= 0.08 and EV >= $0.02
        Low    0.25 units  EV > 0 (below Medium thresholds)
        None   0 units     EV <= 0

    Thresholds come from ``cfg`` (defaults mirror config.py / the staking
    JSON). Fractional Kelly is computed and returned as a cross-check flag
    only — by design it can never push a bet above 1 unit. ``units`` is a
    float; SQLite INTEGER-affinity columns store 0.25/0.5 losslessly as REAL.
    """
    if cfg is None:
        from .config import Config
        cfg = Config()
    if price_usd is None or price_usd <= 0 or price_usd >= 1:
        return {"units": 0.0, "tier": "None", "reason": "non-tradable price",
                "kelly": 0.0, "kelly_flag": "", "edge_pct": 0.0}
    ev = ev_per_contract(p_final, price_usd, fee_rate) if ev_usd is None else float(ev_usd)
    edge_pct = (p_final - price_usd) / price_usd
    kelly = kelly_fraction(p_final, price_usd)
    kelly_flag = ""
    if kelly > 0.35:
        kelly_flag = (f"Kelly cross-check {kelly:.3f} > 0.35 would size up, but the "
                      "standardized 1-unit cap binds by design (Kelly never sizes)")
    if ev <= 0:
        return {"units": 0.0, "tier": "None",
                "reason": f"EV=${ev:.4f} <= 0 after fees; no stake",
                "kelly": kelly, "kelly_flag": kelly_flag, "edge_pct": edge_pct, "ev_usd": ev}
    if disagreement <= cfg.tier_high_max_disagreement and ev >= cfg.tier_high_min_ev_usd:
        units, tier = float(cfg.tier_high_units), "High"
    elif disagreement <= cfg.tier_med_max_disagreement and ev >= cfg.tier_med_min_ev_usd:
        units, tier = float(cfg.tier_medium_units), "Medium"
    else:
        units, tier = float(cfg.tier_low_units), "Low"
    units = min(units, float(cfg.max_units_per_trade))
    return {"units": units, "tier": tier,
            "reason": (f"{tier} tier: disagreement={disagreement:.4f} EV=${ev:.4f}/contract "
                       f"edge_pct={edge_pct:.3f} -> {units} unit(s) (1 unit = ${cfg.unit_usd:.2f}); "
                       f"kelly_crosscheck={kelly:.3f}"),
            "kelly": kelly, "kelly_flag": kelly_flag, "edge_pct": edge_pct, "ev_usd": ev}


#: Default hard cap on contracts per trade (#109). At a $0.005 price the
#: raw floor() formula bought 3,000 contracts for a nominal 1-unit stake;
#: the dollar risk was capped but the position was not tradable/sane.
DEFAULT_MAX_CONTRACTS_PER_TRADE = 500


def contracts_for_units(units: float, unit_usd: float, price_usd: float,
                        max_contracts: int | None = DEFAULT_MAX_CONTRACTS_PER_TRADE) -> int:
    """Contracts for `units` at `price_usd`, hard-capped.

    Dollar stake is floor(units * unit_usd / price) contracts (never spends
    more than the unit budget), additionally capped at `max_contracts`
    (default 500; the pipeline passes ``Config.max_contracts_per_trade``).
    Pass ``max_contracts=None`` only in legacy-reproduction tests.
    """
    if units <= 0 or price_usd <= 0 or unit_usd <= 0:
        return 0
    n = int(math.floor(units * unit_usd / price_usd))
    if max_contracts is not None:
        n = min(n, int(max_contracts))
    return max(0, n)


def client_order_id(strategy_id: str, signal_key: str) -> str:
    """Deterministic idempotency key: the same signal can never double-order."""
    import hashlib
    return "sh-" + hashlib.sha256(f"{strategy_id}|{signal_key}".encode()).hexdigest()[:24]
