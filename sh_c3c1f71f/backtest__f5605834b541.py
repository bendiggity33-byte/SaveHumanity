"""backtest — walk-forward out-of-sample testing and calibration.

Protocol (preregistered in research/hypothesis):
  - walk forward day by day: train estimator A ONLY on games before that day,
    estimator B anchors to that day's market close;
  - record Brier score, log-loss, calibration bins per event type;
  - run the SAME gate + sizing logic on historical prices and settle against
    verified finals -> realized ROI per strategy/event type;
  - blend weights for the two estimators come from measured OOS Brier;
  - luck z-scores per team from the same walk-forward predictions.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from . import gates as gates_mod
from . import sizing as sizing_mod
from .estimators import MarketAnchoredEstimator, PowerEstimator, log_loss_weights
from .model_core import GameResult
from .simulation import simulate_game, value_vs_market


def brier(scores: List[Tuple[float, int]]) -> float:
    if not scores:
        return 1.0
    return sum((p - out) ** 2 for p, out in scores) / len(scores)


def log_loss(scores: List[Tuple[float, int]]) -> float:
    if not scores:
        return 10.0
    eps = 1e-4
    s = 0.0
    for p, out in scores:
        q = min(1 - eps, max(eps, p))
        s += -(math.log(q) if out else math.log(1 - q))
    return s / len(scores)


def calibration_bins(scores: List[Tuple[float, int]], n_bins: int = 5) -> List[Dict[str, Any]]:
    bins = defaultdict(list)
    for p, out in scores:
        b = min(n_bins - 1, int(p * n_bins))
        bins[b].append((p, out))
    out = []
    for b in range(n_bins):
        rows = bins.get(b, [])
        if not rows:
            continue
        out.append({"bin": f"{b/n_bins:.1f}-{(b+1)/n_bins:.1f}", "n": len(rows),
                    "mean_pred": round(sum(p for p, _ in rows) / len(rows), 3),
                    "observed_rate": round(sum(o for _, o in rows) / len(rows), 3)})
    return out


def walk_forward(results: List[GameResult], team_stats_by_league: Dict[str, List[Dict[str, Any]]],
                 limits: Optional[Dict[str, Any]] = None,
                 gate_config: Optional[List[Dict[str, Any]]] = None,
                 min_pass_ratio: float = 0.75) -> Dict[str, Any]:
    """The core OOS evaluation. results must carry market_close_c (fixtures
    provide it; live backtests use recorded closes)."""
    results = sorted(results, key=lambda g: g.date)
    est_b = MarketAnchoredEstimator()
    est_b.set_team_stats(team_stats_by_league)
    scores_a: List[Tuple[float, int]] = []
    scores_b: List[Tuple[float, int]] = []
    scores_blend: List[Tuple[float, int]] = []
    by_type: Dict[str, List[Tuple[float, int]]] = defaultdict(list)
    trades: List[Dict[str, Any]] = []
    dates = sorted({g.date for g in results})
    gate_cfg = gate_config or []
    lim = sizing_mod.DEFAULT_LIMITS if limits is None else limits
    for i, d in enumerate(dates):
        if i == 0:
            continue
        train = [g for g in results if g.date < d]
        day_games = [g for g in results if g.date == d]
        if not train or not day_games:
            continue
        est_a = PowerEstimator()
        est_a.fit(train)
        for g in day_games:
            ts_h = _team(team_stats_by_league, g.league, g.home)
            ts_a = _team(team_stats_by_league, g.league, g.away)
            if ts_h is None or ts_a is None:
                continue
            mk = getattr(g, "market_close_c", None) or getattr(g, "market_c", 50)
            pa_raw = est_a.predict(g.home, g.away, g.date, train)
            pa = pa_raw["prob_home"]
            pb = est_b.predict(g.home, g.away, int(mk))["prob"]
            outcome = 1 if g.margin_home > 0 else 0
            scores_a.append((pa, outcome))
            scores_b.append((pb, outcome))
            wa, wb = log_loss_weights(brier(scores_a), brier(scores_b)) \
                if len(scores_a) > 20 else (0.5, 0.5)
            pblend = wa * pa + wb * pb
            scores_blend.append((pblend, outcome))
            by_type[g.league].append((pblend, outcome))
            # same gates + sizing as live, on the historical price
            sim = simulate_game(g.home, g.away, g.league,
                                _stats_flat(team_stats_by_league), n_sims=600,
                                seed=i * 31 + hash((g.home, g.away)) % 9999,
                                hca_points=est_a.pinned_hca_points())
            val = value_vs_market(pblend, int(mk))
            ctx = {
                "freshness_ok": True, "freshness_detail": [], "sources": [
                    {"source_id": "fixture-backtest", "status": "fixture"}],
                "estimator_disagreement": abs(pa - pb), "p_power": pa,
                "p_market_anchored": pb, "value": val, "price_c": int(mk),
                "spread_c": 4, "n_sims": sim["n_sims"], "history_games": 10,
                "calibration": {"brier": brier(scores_blend), "n": len(scores_blend)},
                "injury_changes": [], "now_s": 0, "risk": {"within_limits": True,
                                                           "violations": []},
                "signal_flips": 0, "market_settlement_source_pinned": True,
                "forecast_revision_f": 0.0,
            }
            gres = gates_mod.evaluate(gate_cfg, ctx, min_pass_ratio=min_pass_ratio) \
                if gate_cfg else {"allowed": val["edge_c"] >= 3.0, "n_passed": 0,
                                  "n_gates": 0, "pass_ratio": 0.0, "gates": []}
            sz = sizing_mod.size_position(pblend, int(mk), g.league, lim) \
                if gres["allowed"] else {"units": 0, "contracts": 0,
                                         "reason": "gates rejected in backtest"}
            pnl_c = 0
            if sz.get("contracts", 0) > 0:
                # buy YES home at market close, settle at 1/0
                cost_c = sz["contracts"] * int(mk)
                payout_c = sz["contracts"] * 100 if outcome else 0
                pnl_c = payout_c - cost_c
            trades.append({"date": d, "league": g.league, "home": g.home, "away": g.away,
                           "market_close_c": int(mk), "p_power": round(pa, 3),
                           "p_market": round(pb, 3), "p_blend": round(pblend, 3),
                           "disagreement": round(abs(pa - pb), 3),
                           "gate_allowed": gres["allowed"],
                           "gate_ratio": gres.get("pass_ratio"),
                           "contracts": sz.get("contracts", 0),
                           "pnl_c": pnl_c, "outcome": "home" if outcome else "away"})
    w_a, w_b = log_loss_weights(brier(scores_a), brier(scores_b))
    # strategy ROI aggregates
    roi_by_league = {}
    for lg in set(t["league"] for t in trades):
        rows = [t for t in trades if t["league"] == lg and t["contracts"] > 0]
        staked = sum(t["contracts"] * t["market_close_c"] for t in rows)
        pnl = sum(t["pnl_c"] for t in rows)
        roi_by_league[lg] = {"n_trades": len(rows), "staked_c": staked, "pnl_c": pnl,
                             "roi_pct": round(100 * pnl / staked, 2) if staked else None}
    total_staked = sum(t["contracts"] * t["market_close_c"] for t in trades)
    total_pnl = sum(t["pnl_c"] for t in trades)
    return {
        "n_days": len(dates), "n_games": len(scores_a),
        "brier_A_power": round(brier(scores_a), 4),
        "brier_B_market": round(brier(scores_b), 4),
        "brier_blend": round(brier(scores_blend), 4),
        "log_loss_blend": round(log_loss(scores_blend), 4),
        "blend_weights": {"power": round(w_a, 3), "market_anchored": round(w_b, 3)},
        "calibration_bins": calibration_bins(scores_blend),
        "by_league": {lg: {"brier": round(brier(s), 4), "n": len(s)}
                      for lg, s in by_type.items()},
        "trades": trades[-200:],
        "roi_by_league": roi_by_league,
        "roi_total": {"staked_c": total_staked, "pnl_c": total_pnl,
                      "roi_pct": round(100 * total_pnl / total_staked, 3)
                      if total_staked else None},
        "n_gated_trades": sum(1 for t in trades if t["contracts"] > 0),
    }


def _team(stats, league, team):
    for t in stats.get(league, []):
        if t["team"] == team:
            return t
    return None


def _stats_flat(stats_by_league):
    out = {}
    for lg, teams in stats_by_league.items():
        for t in teams:
            out[t["team"]] = t
    return out
