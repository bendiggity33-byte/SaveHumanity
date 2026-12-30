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

import time

from .config import Config
from .simulation import inverse_logloss_weights, log_loss

# frozen in the spec below; kept as a constant so pipeline/reports reference
# one value (session sh685652bf market-derived slate)
# SH-STRAT-005 v1 is frozen history (its resting demo positions are still
# serviced by exits/settlement). Two independent v2 fixes were preregistered
# in parallel sessions and reconciled at merge (2026-12-26, sh20e0bddf):
#   * SH-STRAT-005-v2 (sh20e0bddf): estimator B independent of the market
#     (win-rate logistic) + margin sigma fix — v1's B was the market quote,
#     so v1 disagreement measured edge, not model uncertainty.
#   * SH-STRAT-006 (session 0a49a1c5): decided-market/past-date refusal,
#     event-level dedup, AGREEMENT-hard on the v1 estimator definition.
# Reconciliation: the EMITTING strategy is SH-STRAT-005-v2 (market_slate),
# amended before its first bet to also carry 006's decided/past-date/dedup
# protections and AGREEMENT as a hard gate (union in
# market_slate.slate_hard_gates). SH-STRAT-006 remains frozen-not-emitting
# audit history. Neither v2 spec had been frozen in the canonical DB or
# emitted a signal at merge time, so amending both texts here is pre-bet.
STRATEGY_ID_SLATE_V1 = "SH-STRAT-005-market-slate-neutral-fullgame-v1"
STRATEGY_ID_MARKET_SLATE_V2 = "SH-STRAT-005-market-slate-neutral-fullgame-v2"
STRATEGY_ID_MARKET_SLATE = "SH-STRAT-006-market-slate-neutral-fullgame-v2"
# SH-STRAT-007 (session ffb9decc): the sport-expansion slate. A changed
# universe/model REQUIRES a new strategy id under the freeze rule — the
# 005-v2 spec (Normal-margin binary slate over NBA/NFL/NCAA) is frozen
# history for ITS universe and is not stretched over soccer's 3-way
# Poisson pricing or the NHL. Routing lives in slate_strategy_id_for_league.
STRATEGY_ID_SPORT_EXPANSION_SLATE = "SH-STRAT-007-sport-expansion-slate-v1"

_LEGACY_SLATE_LEAGUES = frozenset({
    "NBA", "NFL", "NCAA Football",
    "NCAA Men's Basketball", "NCAA Women's Basketball",
})


def slate_strategy_id_for_league(league: str | None) -> str:
    """Emitting slate strategy id for a league: legacy five keep the
    frozen SH-STRAT-005-v2; expansion slate leagues (NHL + soccer
    competitions, sport_leagues.SLATE_LEAGUES beyond the legacy set)
    emit under SH-STRAT-007."""
    return (STRATEGY_ID_MARKET_SLATE_V2 if league in _LEGACY_SLATE_LEAGUES
            else STRATEGY_ID_SPORT_EXPANSION_SLATE)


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
    specs = [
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
        {"strategy_id": STRATEGY_ID_SLATE_V1,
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
        # SH-STRAT-005 v2 (session sh20e0bddf): same universe/provenance/venue
        # as v1; the changes are (1) estimator B independent of the market,
        # (2) margin sigma = MARGIN_SD (v1 used sd*sqrt(2), inconsistent with
        # estimators.py/simulation.py), (3) exits v3 (penny guard + unfilled
        # deferral). Frozen before the first v2 signal is emitted.
        {"strategy_id": STRATEGY_ID_MARKET_SLATE_V2,
         "signal": ("Estimator A: Normal-margin Monte Carlo, exp_margin from stored team ratings, "
                    "sigma = MARGIN_SD[league] (margin s.d.). Estimator B (independent of the market): "
                    "win-rate logistic pB = 0.5 + 0.5*(wp_home - wp_away) with wins shrunk "
                    "(wins+2)/(games+4). Headline confidence = |pA - pB|. Model prob = mean(pA, pB), "
                    "then market-anchored blend with the opposite-leg quote (a prior, NOT an "
                    "estimator); signal priced on the executable ASK"),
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
                        "margin_sigma": "MARGIN_SD[league] (not sd*sqrt(2))",
                        "estimator_b": "win-rate logistic, shrinkage (wins+2)/(games+4); fat-tail margin fallback only if wins/games absent",
                        "slate_decided_price_usd": cfg.slate_decided_price_usd,
                        "slate_allow_past_event_dates": cfg.slate_allow_past_event_dates,
                        **tiers},
         "decided_market": ("refused before any signal is emitted when either leg of the event "
                            "has yes_bid >= slate_decided_price_usd (0.95) or yes_ask <= 0.05, "
                            "whatever close_time says; both at build time and at every cycle "
                            "(carried in from SH-STRAT-006 at merge reconciliation)"),
         "event_date": ("refused when the event-ticker date is before today (UTC) unless "
                        "slate_allow_past_event_dates is set (it is False and not for live)"),
         "dedup": ("one open position per event across all strategy ids (event-level, both legs); "
                   "client_order_id dedup is kept as a second check"),
         "gates": ("ten market-profile gates (validation.evaluate_market_gates): FRESHNESS, PROVENANCE*, "
                   "EDGE_VS_MARKET*, EDGE_EV*, AGREEMENT*, SAMPLE_MC, LIQUIDITY, EVENT_INTEGRITY, "
                   "CONCENTRATION, RISK_LIMITS*; >=75% of ten AND every hard gate (*) required "
                   "(union in market_slate.slate_hard_gates). AGREEMENT compares the two MODEL "
                   "estimators (v1 compared model vs market, punishing large edges); "
                   "edge-vs-market is gated separately by EDGE_VS_MARKET"),
         "staking": ("standardized 1-unit confidence tiers: High 1.0u if disagreement<=0.03 & EV>=$0.05; "
                     "Medium 0.5u if disagreement<=0.08 & EV>=$0.02; Low 0.25u if EV>0; else 0. "
                     "1 unit = 1% of bankroll; Kelly logged as cross-check, never sizes"),
         "exits": ("pre-registered exit rules v3 (exits.py), evaluated every cycle: HARD_STOP held-side "
                   "price <=50% of entry AND adverse move >=$0.05 (penny-noise guard: a 1-cent adverse "
                   "move on a $0.02 contract must not force exit); STOP_LOSS adverse >=$0.10; "
                   "THESIS_INVALIDATED model EV<0 at current price; TAKE_PROFIT favorable >=$0.30 or "
                   "held-side >=$0.90. Resting/unfilled orders are never blindly sold: the exit is "
                   "deferred until an exchange fill is confirmed. First match wins; every decision "
                   "logged with reasoning; re-entry must re-pass all gates"),
         "settlement": ("verified official final only (games.verified=1, status=final); totals push = "
                        "no settle; a slate position whose event closes without a verified official "
                        "final is exited by the v3 ladder from live demo prices and the unresolved "
                        "settlement is logged, never back-filled from a guessed outcome"),
         "supersedes": STRATEGY_ID_SLATE_V1,
         "account": "Kalshi DEMO only"},
    ]
    # SH-STRAT-006 (session 0a49a1c5, 2026-12-26): same signal and staking as
    # 005, stricter entry preconditions. Frozen BEFORE its first bet, under a
    # new id, because changing a frozen spec is refused by the freeze rule.
    slate_v1 = next(s for s in specs if s["strategy_id"] == STRATEGY_ID_SLATE_V1)
    specs.append({
        **slate_v1,
        "strategy_id": STRATEGY_ID_MARKET_SLATE,
        "emitting": False,
        "note": ("Frozen-not-emitting after merge reconciliation (sh20e0bddf): its protections "
                 "(decided/past-date refusal, event dedup, AGREEMENT-hard) were carried into "
                 "SH-STRAT-005-v2, the emitting slate strategy. Kept as audit history; "
                 "activating it requires a new pre-registration."),
        "decided_market": ("refused before any signal is emitted when either leg of the event "
                           "has yes_bid >= slate_decided_price_usd (0.95) or yes_ask <= 0.05, "
                           "whatever close_time says; both at build time and at every cycle"),
        "event_date": ("refused when the event-ticker date is before today (UTC) unless "
                       "slate_allow_past_event_dates is set (it is False and not for live)"),
        "agreement": ("AGREEMENT (|p_MC - p_market_complement| <= max_estimator_disagreement) is a "
                      "HARD gate for this strategy: a 9/10 pass with a failed AGREEMENT is a REJECT"),
        "dedup": ("one open position per event across all strategy ids (event-level, both legs); "
                  "client_order_id dedup is kept as a second check"),
        "gates": (slate_v1["gates"].replace("EDGE_VS_MARKET, EDGE_EV, AGREEMENT,",
                                            "EDGE_VS_MARKET*, EDGE_EV*, AGREEMENT*,")
                  .replace("AND both hard gates (*) required",
                           "AND every hard gate (*) required: PROVENANCE, RISK_LIMITS, "
                           "EDGE_VS_MARKET, EDGE_EV, AGREEMENT (the union in market_slate.slate_hard_gates)")),
        "thresholds": {**slate_v1["thresholds"],
                       "slate_decided_price_usd": cfg.slate_decided_price_usd,
                       "slate_allow_past_event_dates": cfg.slate_allow_past_event_dates},
    })
    # SH-STRAT-007 (session ffb9decc, frozen BEFORE its first bet): the
    # sport-expansion slate. Same provenance/dedup/decided-market discipline
    # as 005-v2; different universe and estimators per league family:
    #   NHL    — Normal goal-margin MC (estimator A) + winpct logistic (B)
    #   soccer — bivariate-Poisson 1X2 with Dixon-Coles correction (A,
    #            analytic + seeded MC) + shrunk W/D/L record rates (B);
    #            headline disagreement is the max across the 3 outcomes;
    #            the market prior is the vig-normalized implied 1X2.
    # Research-tier leagues (cricket/tennis/MMA/boxing/golf/rugby) are NOT
    # in this universe: they have models + fetch/resolution coverage only
    # (sport_leagues) and no order path under any strategy id.
    from .sport_leagues import SLATE_LEAGUES as _SLATE_LEAGUES
    specs.append({
        "strategy_id": STRATEGY_ID_SPORT_EXPANSION_SLATE,
        "signal": ("Per-league-family slate pricing on the executable ASK: NHL = Normal "
                   "goal-margin Monte Carlo (sigma=MARGIN_SD[league]) vs market-free "
                   "win-rate logistic; soccer competitions = bivariate-Poisson 1X2 "
                   "(attack/defense lambdas, Dixon-Coles rho frozen in sport_models) "
                   "vs shrunk W/D/L record rates, headline disagreement = max outcome "
                   "disagreement, market prior = vig-normalized implied 1X2. Model prob "
                   "= mean(A, B) for the leg's outcome, then market-anchored blend"),
        "universe": [lg for lg in _SLATE_LEAGUES if lg not in _LEGACY_SLATE_LEAGUES],
        "market_kinds": ["moneyline_market_slate"],
        "provenance": ("identical to SH-STRAT-005-v2: hashed kalshi_demo batch + hashed, "
                       "timed, non-synthetic Tier-B team_stats for both clubs + sourced "
                       "club codes (never hand-written); games.source="
                       "'kalshi_demo_event_ticker', neutral venue (HCA/home-goal factor = 0/1.0)"),
        "venue": ("home side not derivable from market data: HCA pinned to 0 (soccer "
                  "home_goal_factor 1.0) exactly as 005-v2"),
        "thresholds": {"min_ev_usd": cfg.min_ev_per_contract_usd,
                       "min_edge_prob": cfg.min_edge_prob,
                       "max_disagreement": cfg.max_estimator_disagreement,
                       "max_market_spread_usd": cfg.max_market_spread_usd,
                       "min_market_open_interest": cfg.min_market_open_interest,
                       "max_event_exposure_fraction": cfg.max_event_exposure_fraction,
                       "sla_market_h": cfg.sla_market_h, "sla_stats_h": cfg.sla_stats_h,
                       "slate_decided_price_usd": cfg.slate_decided_price_usd,
                       "slate_allow_past_event_dates": cfg.slate_allow_past_event_dates,
                       "soccer_rho": -0.03,
                       **tiers},
        "decided_market": ("refused before any signal when any leg has yes_bid >= "
                           "slate_decided_price_usd (0.95) or yes_ask <= 0.05 "
                           "(005-v2/006 carry-over, all legs incl. the soccer draw leg)"),
        "event_date": ("refused when the event-ticker date is before today (UTC) "
                       "unless slate_allow_past_event_dates is set (False)"),
        "dedup": ("one open position per event across ALL strategy ids and agents "
                  "(event-level, every leg incl. draw/complement); never place a "
                  "second leg to hedge — enforced by market_slate event check and "
                  "position_audit.ticker_has_open_event_position on the sports path"),
        "gates": ("ten market-profile gates (validation.evaluate_market_gates) as "
                  "005-v2: >=75% of ten AND every hard gate in the union "
                  "(PROVENANCE, RISK_LIMITS, EDGE_VS_MARKET, EDGE_EV, AGREEMENT)"),
        "staking": ("standardized 1-unit confidence tiers identical to 005-v2 "
                    "(High 1.0u / Medium 0.5u / Low 0.25u); Kelly cross-check only"),
        "exits": ("pre-registered exit rules v3 (exits.py) as 005-v2; resting/unfilled "
                  "orders deferred until exchange fill confirmed; every exit logged"),
        "settlement": ("verified official final only (games.verified=1, status=final), "
                       "DRAW-AWARE (settlement._side_won): in soccer/rugby/cricket a "
                       "'<Team> wins' YES pays only on a strict win and a draw settles "
                       "NO on both team legs; the '-TIE'/'Draw' leg pays YES only on a "
                       "draw. Unresolved slate positions exit via the v3 ladder at live "
                       "prices; outcomes are never back-filled from Tier-B/ESPN scores."),
        "account": "Kalshi DEMO only",
    })
    return specs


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
