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

# frozen in the spec below; kept as a constant so pipeline/reports reference
# one value (session sh685652bf market-derived slate)
STRATEGY_ID_MARKET_SLATE = "SH-STRAT-005-market-slate-neutral-fullgame-v1"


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
        # SH-STRAT-005 (session sh685652bf, frozen BEFORE its first bet): the
        # market-derived slate. Its provenance rule is deliberately different
        # from SH-STRAT-001's, because its inputs are different: there is no
        # official schedule or injury feed behind a ticker-derived event, so
        # instead of pretending the sports gates apply, the spec freezes (a) a
        # hashed kalshi_demo batch requirement, (b) hashed + timed non-synthetic
        # team ratings, (c) neutral-venue pricing, and (d) its own ten gates.
        # It is NOT a relaxation of the sports profile: a SEED_SYNTHETIC market
        # fails here too (no demo batch), and the sports path still refuses
        # anything that is not stats.nba.com-verified.
        {"strategy_id": STRATEGY_ID_MARKET_SLATE,
         "signal": ("Full-game Monte Carlo of the margin from stored team ratings (estimator A) "
                    "vs the same demo event's opposite-leg executable quote (estimator B); "
                    "disagreement published as the headline; signal priced on the ASK, never the mid"),
         "universe": ["NBA", "NFL", "NCAA Men's Basketball", "NCAA Women's Basketball", "NCAA Football"],
         "market_kinds": ["moneyline_market_slate"],
         "provenance": ("market row must match a hashed kalshi_demo ingestion batch AND both clubs must "
                        "have non-synthetic team_stats rows carrying payload_sha256 + retrieved_at with a "
                        "matching ingestion batch; club codes come from the sourced payload, never a "
                        "hand-written map; games.source='kalshi_demo_event_ticker' is neutral-venue"),
         "venue": ("home side is NOT derivable from market data, so HCA is pinned to 0 points "
                   "(cfg-pinned measured HCA is not applied); a venue-aware variant requires a new, "
                   "separately frozen strategy id once an official schedule feed is verified"),
         "thresholds": {"min_ev_usd": cfg.min_ev_per_contract_usd,
                        "min_edge_prob": cfg.min_edge_prob,
                        "max_disagreement": cfg.max_estimator_disagreement,
                        "max_market_spread_usd": cfg.max_market_spread_usd,
                        "min_market_open_interest": cfg.min_market_open_interest,
                        "max_event_exposure_fraction": cfg.max_event_exposure_fraction,
                        "sla_market_h": cfg.sla_market_h, "sla_stats_h": cfg.sla_stats_h,
                        **tiers},
         "gates": ("ten market-profile gates (validation.evaluate_market_gates): FRESHNESS, PROVENANCE*, "
                   "EDGE_VS_MARKET, EDGE_EV, AGREEMENT, SAMPLE_MC, LIQUIDITY, EVENT_INTEGRITY, "
                   "CONCENTRATION, RISK_LIMITS*; >=75% of ten AND both hard gates (*) required"),
         "settlement": ("same rule as base, plus: a slate position whose event closes without a verified "
                        "official final is exited by the pre-registered exit ladder from live demo prices "
                        "(TAKE_PROFIT at price >= $0.90 / HARD_STOP at <= 50% of entry) and the unresolved "
                        "settlement is logged, never back-filled from a guessed outcome"),
         "account": "Kalshi DEMO only"},
    ]


def freeze_all(conn, cfg: Config) -> list[dict]:
    """Freeze every strategy spec AND the settlement policy, before any bet.

    The settlement policy is pre-registered like a strategy because it changes
    how realized PnL is produced: an exchange resolution may close a position
    only where no official verified final exists (see kalshi_settlement.py).
    """
    from .kalshi_settlement import POLICY, POLICY_ID
    from .ledger import freeze_preregistration
    out = []
    for spec in default_strategies(cfg):
        out.append(freeze_preregistration(conn, spec["strategy_id"], spec))
    out.append(freeze_preregistration(conn, POLICY_ID, POLICY))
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
    """Rule-based suggestions from MEASURED performance (logged, reviewable).

    Every rule below fires only on a measured condition in the database and
    quotes the number that triggered it, so the reviewable list in
    SUGGESTIONS_AND_CHANGES.md is evidence-backed rather than boilerplate.
    Never auto-applies anything: pre-registrations are frozen, so a change
    requires a new strategy id.
    """
    sugs = []
    if eval_result.get("n", 0) >= 30 and not eval_result.get("model_beats_market_logloss", True):
        sugs.append({"title": "Model log-loss worse than market OOS — increase market-anchor weight",
                     "rationale": f"model={eval_result['model_logloss']:.4f} market={eval_result['market_logloss']:.4f} n={eval_result['n']}",
                     "status": "proposed"})
    if eval_result.get("n", 0) < 30:
        sugs.append({"title": "Collect more out-of-sample games before tuning thresholds",
                     "rationale": f"only n={eval_result.get('n',0)} OOS predictions; tuning now would overfit",
                     "status": "proposed"})

    # --- measured fan-out: each block quotes its own trigger number ---------
    from .db import real_performance_sql, resolved_sql
    resolved = conn.execute(
        f"SELECT COUNT(*), COALESCE(SUM(pnl_usd),0) FROM trades WHERE {real_performance_sql()}"
    ).fetchone()
    n_res, pnl = int(resolved[0] or 0), float(resolved[1] or 0)

    cheap = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(CASE WHEN pnl_usd IS NOT NULL THEN pnl_usd ELSE 0 END),0) "
        f"FROM trades WHERE price_usd < 0.05 AND {resolved_sql()}").fetchone()
    if cheap[0]:
        sugs.append({"title": "Test a minimum executable-price floor (>= $0.05) in a v3 gate profile",
                     "rationale": (f"{cheap[0]} resolved position(s) entered below $0.05 booked "
                                   f"${cheap[1]:+.2f}. At a 2-cent ask one cent of quote noise is a "
                                   "50% PnL move; pre-register v3 with a price floor, replay the stored "
                                   "signals through both profiles and compare decisions before adopting"),
                     "status": "proposed"})

    sub5 = conn.execute(
        "SELECT COUNT(*) FROM signals WHERE price_usd < 0.05 AND decision='BET'").fetchone()[0]
    if sub5:
        sugs.append({"title": "Widen EDGE_VS_MARKET with a price-aware floor for sub-5c quotes",
                     "rationale": (f"{sub5} BET signal(s) were priced below $0.05. The >=75% rule lets "
                                    "these through when AGREEMENT fails but EDGE_EV passes; require a "
                                    "larger model-vs-ask gap as price approaches 0 to stop stale-book edges"),
                     "status": "proposed"})

    try:
        from .counterfactual import exit_vs_hold
        cf = exit_vs_hold(conn, log_ledger=False)
        meas = cf["summary"]["measured_from_verified_final"] + \
            cf["summary"]["measured_from_exchange_resolution"]
        if meas >= cf["summary"]["min_n_for_verdict"] and cf["summary"]["delta_total"] < 0:
            sugs.append({"title": "Exit ladder underperforms holding to resolution - review the rules",
                         "rationale": (f"measured on n={meas} positions: realized "
                                       f"${cf['summary']['realized_pnl_total']:+.2f} vs hold "
                                       f"${cf['summary']['hold_pnl_total']:+.2f} "
                                       f"(delta ${cf['summary']['delta_total']:+.2f}); a new frozen "
                                       "strategy id is required to change any exit threshold"),
                         "status": "proposed"})
    except Exception:  # noqa: BLE001 - suggestions must never break a cycle
        pass

    gate_rows = conn.execute(
        "SELECT v.gate_name, COUNT(*) n FROM validation_gates v JOIN signals s ON s.id=v.signal_id "
        "WHERE s.decision='REJECT' AND v.passed=0 GROUP BY v.gate_name ORDER BY n DESC").fetchall()
    if gate_rows:
        top = gate_rows[0]
        sugs.append({"title": f"Fix the binding rejection gate: {top['gate_name']}",
                     "rationale": (f"{top['n']} rejections blocked by {top['gate_name']} (the largest "
                                    "single blocker). Decide per value-string whether it is a data-quality "
                                    "gap (fix ingestion) or absent edge (do not loosen); see "
                                    "deep_analysis.gate_profile attribution notes"),
                     "status": "proposed"})

    try:
        from .time_edge import drift_after_signal
        drift = drift_after_signal(conn, max_tickers=500)
        if drift["tickers"] >= 20 and (drift["share_moved_toward_model"] is not None
                                       and drift["share_moved_toward_model"] < 0.45):
            sugs.append({"title": "Do not pre-register a post-signal drift strategy yet",
                         "rationale": (f"only {drift['share_moved_toward_model']:.0%} of "
                                       f"{drift['tickers']} signaled tickers moved toward the model "
                                       f"(mean {drift['mean_move_toward_model_usd']:+.4f}/contract). "
                                       "Price does not yet follow the model in this snapshot; revisit "
                                       "after n>=30 resolved trades rather than fitting noise"),
                         "status": "proposed"})
    except Exception:  # noqa: BLE001
        pass

    if n_res < 30:
        sugs.append({"title": "Unblock settlement coverage instead of tuning the model",
                     "rationale": (f"only {n_res} resolved trade(s) (${pnl:+.2f}). Calibration, ROI "
                                    "rankings and the exit counterfactual are all starved of outcomes; "
                                    "the highest-value next step is settlement coverage (official finals "
                                    "feed + SH-SETTLE-POLICY-002 closeout on the next Actions cycle)"),
                     "status": "proposed"})

    ts = time.time()
    inserted = []
    for s in sugs:
        exists = conn.execute("SELECT 1 FROM suggestions WHERE title=?", (s["title"],)).fetchone()
        if exists:
            continue  # dedupe: the same measured suggestion is not re-logged every cycle
        conn.execute("INSERT INTO suggestions(ts,title,rationale,status) VALUES(?,?,?,?)",
                     (ts, s["title"], s["rationale"], s["status"]))
        inserted.append(s)
    conn.commit()
    return inserted
