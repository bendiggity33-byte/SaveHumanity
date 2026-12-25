"""Strategy registry, pre-registrations, and the scientific evaluation loop.

Hypothesis (pre-registered per strategy): full-game Monte Carlo simulation
probabilities disagree with market prices systematically enough that
gated, disagreement-aware 1-unit staking has positive expected value
out-of-sample. Each strategy freezes its signal, thresholds, universe and
settlement rule BEFORE its first bet. Evaluation is strictly out-of-sample:
in-sample fits never promote a strategy; promotion requires beating the
market's log-loss on held-out games (ties broken toward the market prior).
"""
from __future__ import annotations

import json
import time

from .config import Config
from .simulation import inverse_logloss_weights, log_loss


def default_strategies(cfg: Config) -> list[dict]:
    # v2 (session arena/3210d634): standardized 1-unit tiers replace the v1
    # integer 0-5 ladder, and pre-registered exit rules are added. Per the
    # freeze rule, changed specs get NEW strategy_ids; the v1 specs remain
    # frozen in the preregistrations table / ledger as audit history.
    base = {
        "settlement": "verified official final only (games.verified=1, status=final); totals push = no settle; props settle from player_game_stats verified rows only",
        "staking": ("standardized 1-unit confidence tiers: High 1.0u if disagreement<=0.03 & EV>=$0.05; "
                    "Medium 0.5u if disagreement<=0.08 & EV>=$0.02; Low 0.25u if EV>0; else 0. "
                    "1 unit = 1% of bankroll; Kelly logged as cross-check, never sizes"),
        "exits": ("pre-registered exit rules evaluated every cycle (exits.py): HARD_STOP held-side price <=50% of entry; "
                  "STOP_LOSS adverse move >=$0.10; THESIS_INVALIDATED model EV<0 at current price; "
                  "TAKE_PROFIT favorable move >=$0.30 or held-side price >=$0.90; first match wins, "
                  "every exit logged with reasoning; re-entry must re-pass all gates"),
        "gates": ">=75% of 10 passed AND hard gates PROVENANCE+RISK_LIMITS",
        "account": "Kalshi DEMO only",
    }
    tiers = {"tier_high": [cfg.tier_high_units, cfg.tier_high_max_disagreement, cfg.tier_high_min_ev_usd],
             "tier_medium": [cfg.tier_medium_units, cfg.tier_med_max_disagreement, cfg.tier_med_min_ev_usd],
             "tier_low": [cfg.tier_low_units]}
    return [
        {"strategy_id": "SH-STRAT-001-fullgame-dual-estimator-v2",
         "signal": "Estimator A (points, pinned HCA) vs B (player rotation) blend vs Kalshi moneyline price; EV>min",
         "universe": ["NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"],
         "market_kinds": ["moneyline"],
         "thresholds": {"min_ev_usd": cfg.min_ev_per_contract_usd,
                        "max_disagreement": cfg.max_estimator_disagreement,
                        "max_luck_z": cfg.max_luck_z, **tiers},
         **base},
        {"strategy_id": "SH-STRAT-002-player-prop-edge-z-v2",
         "signal": "Simulated player points distribution vs prop line; |edge_z| and EV gates",
         "universe": ["NBA", "NCAA Men's Basketball", "NCAA Women's Basketball"],
         "market_kinds": ["player_prop"],
         "thresholds": {"min_ev_usd": cfg.min_ev_per_contract_usd,
                        "min_abs_edge_z": 0.5, **tiers},
         **base},
        {"strategy_id": "SH-STRAT-003-parlay-rho-9of10-v2",
         "signal": "Same-game parlay of legs cleared in 9/10 last games; priced at JOINT simulated prob (shared pace rho), naive product printed beside",
         "universe": ["NBA", "NCAA Men's Basketball", "NCAA Women's Basketball"],
         "market_kinds": ["parlay"],
         "thresholds": {"min_leg_hit_rate_last10": "9/10", "max_legs": 4, **tiers},
         **base},
        {"strategy_id": "SH-STRAT-004-weather-revision-drift-v2",
         "signal": "Kalshi weather contract price drift after NWS forecast revisions (event-study beta)",
         "universe": ["Weather"],
         "market_kinds": ["weather_threshold"],
         "thresholds": {"min_abs_dprice_usd": 0.10, "window_s": 900, **tiers},
         **base},
    ]


def freeze_all(conn, cfg: Config) -> list[dict]:
    from .ledger import freeze_preregistration
    out = []
    for spec in default_strategies(cfg):
        out.append(freeze_preregistration(conn, spec["strategy_id"], spec))
    return out


def evaluate_predictions(preds: list[dict]) -> dict:
    """Out-of-sample scorer. preds: [{p_model, p_market, y}] -> log-losses,
    Brier scores, and the inverse-logloss blend weights for the NEXT slate.
    This is the market-anchored prior calibration loop."""
    if not preds:
        return {"n": 0, "model_logloss": None, "market_logloss": None,
                "model_brier": None, "market_brier": None, "weights": {"model": 1.0, "market": 0.0}}
    def agg(key):
        ll = sum(log_loss(p[key], p["y"]) for p in preds) / len(preds)
        br = sum((p[key] - p["y"]) ** 2 for p in preds) / len(preds)
        return ll, br
    m_ll, m_br = agg("p_model")
    k_ll, k_br = agg("p_market")
    return {"n": len(preds), "model_logloss": m_ll, "market_logloss": k_ll,
            "model_brier": m_br, "market_brier": k_br,
            "weights": inverse_logloss_weights({"model": m_ll, "market": k_ll}),
            "model_beats_market_logloss": m_ll < k_ll}


def calibration_table(preds: list[dict], key: str = "p_model", buckets=5) -> list[dict]:
    """Reliability bins: mean predicted vs observed frequency per bin."""
    if not preds:
        return []
    out = []
    for i in range(buckets):
        lo, hi = i / buckets, (i + 1) / buckets
        sel = [p for p in preds if lo <= p[key] < hi or (i == buckets - 1 and p[key] == 1.0)]
        if not sel:
            continue
        out.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(sel),
                    "mean_pred": round(sum(p[key] for p in sel) / len(sel), 4),
                    "observed": round(sum(p["y"] for p in sel) / len(sel), 4)})
    return out


def suggest_strategy_changes(conn, eval_result: dict) -> list[dict]:
    """Rule-based suggestions from measured performance (logged, reviewable).
    Never auto-applies threshold changes — pre-registrations are frozen."""
    sugs = []
    if eval_result.get("n", 0) >= 30 and not eval_result.get("model_beats_market_logloss", True):
        sugs.append({"title": "Model log-loss worse than market OOS — increase market-anchor weight",
                     "rationale": f"model={eval_result['model_logloss']:.4f} market={eval_result['market_logloss']:.4f} n={eval_result['n']}",
                     "status": "proposed"})
    if eval_result.get("n", 0) < 30:
        sugs.append({"title": "Collect more out-of-sample games before tuning thresholds",
                     "rationale": f"only n={eval_result.get('n',0)} OOS predictions; tuning now would overfit",
                     "status": "proposed"})
    ts = time.time()
    for s in sugs:
        conn.execute("INSERT INTO suggestions(ts,title,rationale,status) VALUES(?,?,?,?)",
                     (ts, s["title"], s["rationale"], s["status"]))
    conn.commit()
    return sugs
