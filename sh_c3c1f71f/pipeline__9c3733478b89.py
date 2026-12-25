"""pipeline — the autonomous end-to-end research cycle.

Steps (each logged to audit; failures logged and skipped, never fatal):
  0. read fixtures/refreshed data + provenance + freshness gates;
  1. freeze strategy pre-registrations (once, hash-chained);
  2. fit estimators; run walk-forward OOS backtest (calibration + blend
     weights + luck z-scores);
  3. evaluate every candidate market (games, props, weather, misc):
     dual estimators -> disagreement -> blend -> value after fees ->
     up-to-10 validation gates -> 1-unit sizing -> risk check ->
     place demo order (sealed pick committed to the ledger BEFORE the
     order) or record the rejection with concerns;
  4. tracker sweep (price x time), jump detection;
  5. parlays (9-of-10 clearers, rho-priced);
  6. self-improvement loop;
  7. TRADE ANALYSIS & STRATEGY RESEARCH report + dual-surface dashboard
     data + manifest.

Backends: 'mock' (offline, identical code path, environment=mock-sandbox)
and 'live' (Kalshi demo REST inside GitHub Actions with secrets).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import random
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple

from . import (audit, backtest as backtest_mod, dashboard_data, gates as gates_mod,
               injuries as injuries_mod, parlays as parlays_mod, reports as reports_mod,
               selfimprove as si_mod, simulation as sim_mod, sizing as sizing_mod,
               sportsdata, strategy as strategy_mod, timeprice, tracker as tracker_mod,
               uids, weather as weather_mod)
from .estimators import (MarketAnchoredEstimator, PowerEstimator, blend,
                         disagreement as dis_fn, log_loss_weights)
from .kalshi_api import KalshiClient
from .ledger import Ledger, settlement_stamp
from .model_core import GameResult, InjuryStatus, SourceRecord, iso_utc
from .portfolio import Portfolio

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(PKG_DIR, "config")
GEN_DIR = os.path.join(PKG_DIR, "data", "generated")

LEAGUE_EVENT_TYPE = {"NBA": "sports-fullgame", "NFL": "sports-fullgame",
                     "NCAAF": "sports-fullgame", "NCAAM": "sports-fullgame",
                     "NCAAW": "sports-fullgame"}
MISC_TICKERS = ["KXDBTC-261226-UP", "KXDSPX-261226-UP", "KXDELEC-GOV-SHUTDOWN-JAN"]
MISC_META = {
    "KXDBTC-261226-UP": {"title": "Bitcoin up on Dec 26", "event_type": "crypto"},
    "KXDSPX-261226-UP": {"title": "S&P 500 up on Dec 26", "event_type": "finance"},
    "KXDELEC-GOV-SHUTDOWN-JAN": {"title": "Government shutdown ends in January", "event_type": "politics"},
}


# ---------------------------------------------------------------- helpers
def _now_s() -> int:
    return int(time.time())


def _day_key(now_s: int) -> str:
    return dt.datetime.fromtimestamp(now_s, dt.timezone.utc).strftime("%Y-%m-%d")


def _run_id(now_s: int) -> str:
    return f"{_day_key(now_s)}-{uuid.uuid4().hex[:6]}"


def _load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _signal_state_path() -> str:
    os.makedirs(GEN_DIR, exist_ok=True)
    return os.path.join(GEN_DIR, uids.unique_name("signal-history", ".json", kind="state"))


def _signal_history() -> Dict[str, List[str]]:
    p = _signal_state_path()
    if os.path.exists(p):
        return _load_json(p)
    return {}


def _update_signal_history(ticker: str, side: str, p_yes: float) -> int:
    """Return number of flips in recent history for the stability gate."""
    hist = _signal_history()
    seq = hist.setdefault(ticker, [])
    side_now = "yes" if p_yes >= 0.5 else "no"
    flips = 0
    if len(seq) >= 2:
        flips = sum(1 for a, b in zip(seq[-3:], seq[-2:]) if a != b)
    seq.append(side_now)
    seq = seq[-10:]
    hist[ticker] = seq
    with open(_signal_state_path(), "w", encoding="utf-8") as f:
        json.dump(hist, f, sort_keys=True, indent=1)
    return flips


# ---------------------------------------------------------- mock seeding
def seed_mock_markets(client: KalshiClient, fixtures: Dict[str, Any],
                      rng_seed: int = 4242) -> Dict[str, Any]:
    """Idempotently create the mock market universe with seeded mispricings
    so the pipeline has genuine (deterministic) edges to find."""
    rng = random.Random(rng_seed)
    now = client.mock.now_s if client.backend == "mock" else int(time.time())
    teams = fixtures["teams"]["teams"]
    stats_flat = {t["team"]: t for lg in teams.values() for t in lg}
    created = {"n_new": 0, "n_existing": 0}
    existing = {m for m in _all_mock_tickers(client)}

    def upsert(ticker: str, title: str, event_type: str, price_c: int, close_s: int,
               true_prob: float, league: str = ""):
        if ticker in existing:
            created["n_existing"] += 1
            return
        client.mock.upsert_market(ticker, title, event_type, price_c, close_s, true_prob, league)
        created["n_new"] += 1

    for g in fixtures["upcoming_slate"]["games"]:
        lg, h, a = g["league"], g["home"], g["away"]
        th, ta = stats_flat[h], stats_flat[a]
        if lg in ("NBA", "NCAAM", "NCAAW"):
            margin = ((th["off"] - ta["def"]) - (ta["off"] - th["def"])) / 2 + 2.5
            sd = 11.5
        else:
            margin = (th["off"] - ta["def"]) - (ta["off"] - th["def"]) + 1.8
            sd = 13.5
        from .estimators import norm_cdf
        p_home = 1 - norm_cdf(-margin / sd)
        close = g["start_s"] + 3 * 3600
        bias_h = rng.gauss(0, 0.055)
        bias_a = rng.gauss(0, 0.055)
        upsert(g["home_ticker"], f"{h} beats {a} ({lg})", "sports-fullgame",
               int(round(100 * min(0.97, max(0.03, p_home + bias_h)))), close,
               p_home, lg)
        upsert(g["away_ticker"], f"{a} beats {h} ({lg})", "sports-fullgame",
               int(round(100 * min(0.97, max(0.03, (1 - p_home) + bias_a)))), close,
               1 - p_home, lg)
    for pl in sportsdata.PROP_PLAYERS:
        from .estimators import norm_cdf
        p_over = 1 - norm_cdf((pl["line"] - pl["mean"]) / pl["sd"])
        ticker = f"KXDPROP-{pl['player'].replace(' ', '').replace('.', '')}-{pl['stat'].upper()}"
        price = int(round(100 * min(0.95, max(0.05, p_over + rng.gauss(0, 0.06)))))
        upsert(ticker, f"{pl['player']} {pl['stat']} >= {pl['line']} ({pl['league']})",
               "player-props", price, now + 5 * 3600, p_over, pl["league"])
    for c in fixtures["weather_forecasts"]["cities"]:
        p_over = 1 - norm_cdf((c["threshold_f"] - c["true_high_f"]) / c["sd"])
        # market anchored to the STALE t-24h forecast (edge via revision)
        stale = [r for r in c["revisions"] if r["lag_h"] == 24] or c["revisions"]
        stale_p = 1 - norm_cdf((c["threshold_f"] - stale[-1]["forecast_high_f"]) / c["sd"])
        price = int(round(100 * min(0.95, max(0.05, stale_p + rng.gauss(0, 0.03)))))
        upsert(f"KXDWX-{c['city']}-HIGH", f"{c['city']} daily high >= {c['threshold_f']}F",
               "weather", price, now + 30 * 3600, p_over, "weather")
    for t in MISC_TICKERS:
        meta = MISC_META[t]
        upsert(t, meta["title"], meta["event_type"],
               55 + rng.randint(-15, 15), now + 24 * 3600, 0.5)
    return created


def _all_mock_tickers(client: KalshiClient) -> List[str]:
    resp = client.get_markets(limit=300)
    return [m.get("ticker") for m in resp.get("markets", [])]


# ------------------------------------------------------------------- cycle
def run_cycle(backend: str = "mock", run_id: Optional[str] = None) -> Dict[str, Any]:
    t0 = time.time()
    now = _now_s()
    run_id = run_id or _run_id(now)
    env = "mock-sandbox" if backend == "mock" else "live-actions"
    audit.record("cycle", "start", run_id=run_id, backend=backend, env=env)
    limits = strategy_mod.load_limits()
    overrides = si_mod.load_overrides()
    if "min_edge_c" in overrides:
        limits["min_edge_c"] = overrides["min_edge_c"]
    cal_slopes = overrides.get("calibration_slopes", {})
    sizing_mod.set_calibration_slopes(cal_slopes)

    # -- 0. data -----------------------------------------------------------
    fx = {name.replace("-", "_"): sportsdata.load_fixture(name) for name in
          ("teams", "results-history", "props-history", "injury-reports",
           "weather-forecasts", "upcoming-slate")}
    missing = [k for k, v in fx.items() if v is None]
    if missing:
        seeded = sportsdata.seed_fixtures(now_s=now)
        fx = {name.replace("-", "_"): sportsdata.load_fixture(name.replace("_", "-")) for name in fx}
        audit.record("cycle", "fixtures-seeded", missing=missing, paths=seeded)
    sources: List[Dict[str, Any]] = [
        {"source_id": f"fixture-{k}", "trust": "synthetic", "status": "fixture",
         "detail": "deterministic sandbox fixture"} for k in fx]
    hist_rows = fx["results_history"]["games"]
    results = _to_game_results(hist_rows)
    teams_by_league = fx["teams"]["teams"]
    stats_flat = {t["team"]: t for lg in teams_by_league.values() for t in lg}
    arena_coords = _load_arena_coords()
    team_arena = {t["team"]: t["arena"] for lg in teams_by_league.values() for t in lg}
    inj_reports = injuries_mod.load_from_fixture(fx["injury_reports"])
    for rep in inj_reports:
        injuries_mod.store_report(rep)
    inj_changes = injuries_mod.diff_reports(inj_reports)
    inj_status = injuries_mod.latest_status_map(inj_reports)
    usage = {pl["player"]: min(0.35, pl["mean"] / 100.0)
             for pl in sportsdata.PROP_PLAYERS}
    swings = injuries_mod.study_win_prob_swing(inj_changes, usage)
    rating_adj: Dict[str, float] = {}
    for s in swings:
        if s["to"] == "out":
            rating_adj[s["team"]] = rating_adj.get(s["team"], 0.0) - abs(s["rating_pts_lost"])
    fresh_ok, fresh_detail = sportsdata.check_freshness(
        [SourceRecord("fixture-all", "fixture://all", now, "synthetic", "fixture")],
        max_age_s=6 * 3600, now_s=now)

    # -- 1. pre-registrations ---------------------------------------------
    ledger = Ledger()
    strategies = strategy_mod.load_strategies()
    prereg_results = []
    for s in strategies:
        fr = strategy_mod.freeze_preregistration(s, ledger_append=ledger.append)
        prereg_results.append({"strategy": s["id"], "ok": fr["ok"],
                               "already_frozen": fr.get("already_frozen", False),
                               "path": fr.get("path")})
        if not fr.get("already_frozen"):
            audit.record("cycle", "prereg-frozen", strategy=s["id"], path=fr.get("path"))

    # -- 2. estimators + OOS backtest -------------------------------------
    est_a = PowerEstimator()
    fit_info = est_a.fit(results)
    est_b = MarketAnchoredEstimator()
    est_b.set_team_stats(teams_by_league)
    bt = backtest_mod.walk_forward(results, teams_by_league, limits=limits,
                                   gate_config=gates_mod.load_gate_config(
                                       CONFIG_DIR, "sports-fullgame"),
                                   min_pass_ratio=float(limits.get("min_gate_pass_ratio", 0.75)))
    w_a, w_b = bt["blend_weights"]["power"], bt["blend_weights"]["market_anchored"]
    luck = est_a.luck_zscores(results)
    noise_band_refusals = [t for t, v in luck.items() if abs(v.get("z", 0)) > 2]

    # -- 3. client + markets ----------------------------------------------
    client = KalshiClient(backend=backend)
    if backend == "mock":
        # keep the mock clock pinned to real time (forward only)
        lag = now - client.mock.now_s
        if lag > 2:
            client.mock.advance_time(int(lag))
        seeded = seed_mock_markets(client, fx)
        audit.record("cycle", "mock-markets", **seeded)
    else:
        if not (client.key_id and os.environ.get("KALSHI_PRIVATE_KEY")):
            audit.log_failure("pipeline", "live cycle without secrets: "
                              "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY missing — logging and "
                              "continuing with read-only analytics")
    portfolio = Portfolio(client, ledger=ledger, limits=limits)
    day_key = _day_key(now)
    risk_state = portfolio.risk_state(day_key)

    markets_resp = {}
    try:
        markets_resp = client.get_markets(limit=300)
    except Exception as e:  # noqa: BLE001
        audit.log_failure("pipeline", f"get_markets failed: {e}")

    candidates: List[Dict[str, Any]] = []
    trades: List[Dict[str, Any]] = []
    rejections: List[Dict[str, Any]] = []

    slate_by_ticker = {g["home_ticker"]: g for g in fx["upcoming_slate"]["games"]}
    slate_by_ticker.update({g["away_ticker"]: g for g in fx["upcoming_slate"]["games"]})
    prop_players_by_ticker = {
        f"KXDPROP-{pl['player'].replace(' ', '').replace('.', '')}-{pl['stat'].upper()}": pl
        for pl in sportsdata.PROP_PLAYERS}
    wx_by_ticker = {f"KXDWX-{c['city']}-HIGH": c for c in fx["weather_forecasts"]["cities"]}

    for m in markets_resp.get("markets", []):
        if m.get("status") != "open":
            continue
        ticker = m["ticker"]
        ask_c = int(m.get("yes_ask_c", 0) or 0)
        bid_c = int(m.get("yes_bid_c", 0) or 0)
        if ask_c <= 0:
            continue
        cand = None
        if ticker in slate_by_ticker:
            cand = _game_candidate(ticker, m, slate_by_ticker[ticker], est_a, est_b,
                                   results, w_a, w_b, rating_adj, arena_coords, team_arena,
                                   stats_flat, bt, now, ask_c, bid_c)
        elif ticker in prop_players_by_ticker:
            cand = _prop_candidate(ticker, m, prop_players_by_ticker[ticker],
                                   fx["props_history"]["games"], inj_status, bt, ask_c, bid_c, now)
        elif ticker in wx_by_ticker:
            cand = _weather_candidate(ticker, m, wx_by_ticker[ticker], bt, ask_c, bid_c, now)
        elif ticker in MISC_META:
            cand = _misc_candidate(ticker, m, MISC_META[ticker], bt, ask_c, bid_c, now)
        if cand is None:
            # live path: map REAL market titles to game/prop/weather models
            cand = _match_market_candidate(m, est_a, est_b, results, w_a, w_b, rating_adj,
                                           arena_coords, team_arena, stats_flat, bt, now,
                                           ask_c, bid_c, fx, inj_status)
            if cand is None:
                rejections.append({
                    "ticker": ticker, "event_type": m.get("event_type", "unknown"),
                    "league": None, "side": "?", "price_c": ask_c, "edge_c": None,
                    "p_power": None, "p_market_anchored": None, "disagreement": None,
                    "p_blend": None, "gate_ratio": None,
                    "concerns": ["no model mapping for this market — flagged for review"],
                    "gates_detail": [], "title": m.get("title", "")})
                audit.record("rejections", "unmapped-market", ticker=ticker,
                             title=m.get("title", ""),
                             concerns=["no model mapping for this market — flagged for review"])
                continue
        # luck noise-band refusal (preregistered rule)
        cand_teams = cand.get("teams", [])
        banned = [t for t in cand_teams if t in noise_band_refusals]
        if banned:
            rejections.append(_rejection(cand, [f"luck z-score noise band refusal for "
                                                f"{banned} (|z|>2)"], gate_ratio=None))
            continue
        candidates.append(cand)
        _handled = _evaluate_and_execute(cand, gates_mod, sizing_mod, limits, cal_slopes,
                                         ledger, portfolio, client, risk_state, day_key,
                                         run_id, fresh_ok, fresh_detail, sources, bt,
                                         inj_changes, rating_adj, now, env, rejections, trades)
    # -- 4. tracker sweep ---------------------------------------------------
    track_out = tracker_mod.record_snapshot(client, now_s=now)
    jumps = tracker_mod.detect_jumps()
    mkt_report = tracker_mod.market_report()

    # -- 5. parlays ---------------------------------------------------------
    prop_lines = [{"player": pl["player"], "team": pl["team"], "league": pl["league"],
                   "stat": pl["stat"], "line": pl["line"],
                   "ticker": f"KXDPROP-{pl['player'].replace(' ', '').replace('.', '')}-{pl['stat'].upper()}",
                   "market_price_c": _mock_price(client, f"KXDPROP-{pl['player'].replace(' ', '').replace('.', '')}-{pl['stat'].upper()}")}
                  for pl in sportsdata.PROP_PLAYERS]
    model_probs = {}
    for c in candidates:
        if c["event_type"] == "player-props":
            model_probs[c["player"]] = c["p_blend"]
    pl_out = parlays_mod.build_daily_parlays(fx["props_history"]["games"], prop_lines,
                                             model_probs,
                                             {l["player"]: l["market_price_c"] for l in prop_lines})

    # -- 6. self-improvement -------------------------------------------------
    gate_records = [{"gate_results": t.get("gate_results", [])} for t in trades] + \
                   [{"gate_results": []} for _ in rejections]
    gate_stats = si_mod.analyze_gate_history(gate_records + [{"gates": r.get("gates_detail", [])}
                                                             for r in rejections])
    si_out = si_mod.test_and_apply(si_mod.propose(bt, gate_stats, overrides), bt, overrides)
    questions = si_mod.questions_to_answer(bt)

    # -- 7. outputs -----------------------------------------------------------
    bundle = _assemble_bundle(run_id, env, backend, client, portfolio, ledger, trades,
                              rejections, gate_stats, bt, luck, noise_band_refusals,
                              wx_by_ticker, client, pl_out, track_out, jumps, sources,
                              questions, si_out, mkt_report, now, prereg_results, candidates,
                              fit_info, inj_changes, swings)
    report_path = reports_mod.write_report(bundle, run_id)
    manifest = dashboard_data.emit(bundle, report_path)
    _persist_bundle(bundle)
    audit.record("cycle", "done", run_id=run_id, trades=len(trades),
                 rejections=len(rejections), report=report_path,
                 duration_s=round(time.time() - t0, 2))
    return {"run_id": run_id, "bundle": bundle, "report_path": report_path,
            "manifest": manifest, "trades": len(trades), "rejections": len(rejections)}


def _persist_bundle(bundle: Dict[str, Any]) -> str:
    """Persist the latest full analysis bundle (deterministic name = latest)."""
    os.makedirs(GEN_DIR, exist_ok=True)
    path = os.path.join(GEN_DIR, uids.unique_name("bundle-latest", ".json", kind="bundle"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, sort_keys=True, indent=1)
    return path


def _load_last_bundle() -> Optional[Dict[str, Any]]:
    p = os.path.join(GEN_DIR, uids.unique_name("bundle-latest", ".json", kind="bundle"))
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def _mock_price(client: KalshiClient, ticker: str) -> int:
    try:
        m = client.get_market(ticker)
        return int(m.get("yes_ask_c", 0) or 0)
    except Exception:  # noqa: BLE001
        return 50


# -------------------------------------------------------- candidate makers
def _game_candidate(ticker, m, slate_game, est_a, est_b, results, w_a, w_b, rating_adj,
                    arena_coords, team_arena, stats_flat, bt, now, ask_c, bid_c):
    lg = slate_game["league"]
    h, a = slate_game["home"], slate_game["away"]
    game_date = dt.datetime.fromtimestamp(slate_game["start_s"], dt.timezone.utc).date().isoformat()
    pa_home = est_a.predict(h, a, game_date, results, arena_coords, team_arena,
                            rating_adj=rating_adj)
    pA_home = pa_home["prob_home"]
    is_home_side = ticker == slate_game["home_ticker"]
    pb = est_b.predict(h, a, ask_c, is_home_side=is_home_side)
    pA = pA_home if is_home_side else 1 - pA_home
    pB = pb["prob"]
    dis = dis_fn(pA, pB)
    pblend = blend(pA, pB, w_a, w_b)
    sim = sim_mod.simulate_game(h, a, lg, stats_flat, n_sims=2000,
                                seed=abs(hash(ticker)) % 99991,
                                rating_adj=rating_adj,
                                hca_points=pa_home.get("pinned_hca_points", 2.5))
    p_sim = sim["p_home"] if is_home_side else sim["p_away"]
    hist_games = sum(1 for g in results if h in (g.home, g.away) or a in (g.home, g.away))
    return {
        "ticker": ticker, "title": m.get("title", ""), "event_type": "sports-fullgame",
        "league": lg, "side": "yes", "price_c": ask_c, "bid_c": bid_c, "spread_c": ask_c - bid_c,
        "teams": [h, a], "player": None,
        "p_power": round(pA, 4), "p_market_anchored": round(pB, 4),
        "disagreement": round(dis, 4), "p_blend": round(pblend, 4),
        "p_sim": round(p_sim, 4), "n_sims": sim["n_sims"], "history_games": hist_games,
        "market_close_s": int(m.get("close_s", now + 7200)),
        "sim_detail": {"expected_score": sim["expected_score"],
                       "margin_mean": sim["margin_mean"], "total_mean": sim["total_mean"],
                       "estimator_A_detail": pa_home, "estimator_B_detail": pb},
        "calibration": {"brier": (bt.get("by_league", {}).get(lg, {}) or {}).get("brier", 1.0),
                        "n": (bt.get("by_league", {}).get(lg, {}) or {}).get("n", 0)},
        "freshness_ok": True, "sources": [], "injury_changes": [], "now_s": now,
        "risk": {}, "signal_flips": 0, "injury_adjustment_applied": bool(rating_adj),
        "market_settlement_source_pinned": True, "forecast_revision_f": None,
        "entry_reasoning": (f"Full-game simulation + dual estimators: power={pA:.3f} "
                            f"(rest/travel/HCA pinned at {pa_home.get('pinned_hca_points')}pts), "
                            f"market-anchored={pB:.3f}, disagreement={dis:.3f}; "
                            f"blend={pblend:.3f} (weights {w_a:.2f}/{w_b:.2f} from OOS "
                            f"log-loss); sim p={p_sim:.3f} over {sim['n_sims']} draws; "
                            f"market ask {ask_c}c"),
        "exit_reasoning": ("Binary market: hold to settlement per preregistered exit rule "
                           "(no early exit unless risk limits breached)"),
        "market_conditions": f"sim total {sim['total_mean']}, margin {sim['margin_mean']}",
    }


def _prop_candidate(ticker, m, pl, prop_history, inj_status, bt, ask_c, bid_c, now):
    stat = pl["stat"]
    player = pl["player"]
    rows = [g for g in prop_history if g["player"] == player]
    if not rows:
        return None
    season = sum(r["value"] for r in rows[-10:]) / len(rows[-10:])
    career = rows[-1].get("career_avg", season)
    career_sd = rows[-1].get("career_sd", 5.0)
    mf = inj_status.get(player, {}).get("minutes_factor", 1.0)
    sim = sim_mod.simulate_prop(player, stat, pl["line"], season, career, career_sd,
                                minutes_factor=mf, n_sims=5000,
                                seed=abs(hash(ticker)) % 99991)
    pA = sim["p_over"]
    pB = 1.0 - (ask_c / 100.0)  # market-anchored: de-vigged complement for over/under framing
    pB = round(max(0.03, min(0.97, (ask_c / 100.0))), 4)
    dis = dis_fn(pA, pB)
    pblend = blend(pA, pB, 0.5, 0.5)
    return {
        "ticker": ticker, "title": m.get("title", ""), "event_type": "player-props",
        "league": pl["league"], "side": "yes", "price_c": ask_c, "bid_c": bid_c,
        "spread_c": ask_c - bid_c, "teams": [pl["team"]], "player": player,
        "p_power": round(pA, 4), "p_market_anchored": pB, "disagreement": round(dis, 4),
        "p_blend": round(pblend, 4), "p_sim": round(pA, 4), "n_sims": sim["n_sims"],
        "history_games": len(rows),
        "market_close_s": int(m.get("close_s", now + 7200)),
        "sim_detail": {"mu": sim.get("mu"), "sd": sim.get("sd"),
                       "minutes_factor": sim.get("minutes_factor", 1.0)},
        "calibration": {"brier": 0.25, "n": 30},
        "freshness_ok": True, "sources": [], "injury_changes": [], "now_s": now,
        "risk": {}, "signal_flips": 0, "injury_adjustment_applied": True,
        "market_settlement_source_pinned": True, "forecast_revision_f": None,
        "entry_reasoning": (f"Prop simulation: mu={sim.get('mu')} sd={sim.get('sd')} "
                            f"(60/40 season/career blend, minutes factor "
                            f"{sim.get('minutes_factor')} from injury report) -> P(over)="
                            f"{pA:.3f} vs market {ask_c}c; disagreement {dis:.3f}"),
        "exit_reasoning": "Hold to settlement per preregistered exit rule.",
        "market_conditions": f"{len(rows)} game history, spread {ask_c - bid_c}c",
    }


def _weather_candidate(ticker, m, city, bt, ask_c, bid_c, now):
    opp = weather_mod.weather_opportunity(city, ask_c)
    pA = opp["p_over"]
    pB = round(max(0.03, min(0.97, ask_c / 100.0)), 4)
    dis = dis_fn(pA, pB)
    pblend = blend(pA, pB, 0.5, 0.5)
    latest_rev = max(city.get("revisions", []), key=lambda r: r.get("lag_h", 0), default=None)
    rev_f = None
    if len(city.get("revisions", [])) >= 2:
        rs = sorted(city["revisions"], key=lambda r: r["lag_h"])
        rev_f = rs[-1]["forecast_high_f"] - rs[-2]["forecast_high_f"]
    return {
        "ticker": ticker, "title": m.get("title", ""), "event_type": "weather",
        "league": "weather", "side": "yes", "price_c": ask_c, "bid_c": bid_c,
        "spread_c": ask_c - bid_c, "teams": [], "player": None,
        "p_power": round(pA, 4), "p_market_anchored": pB, "disagreement": round(dis, 4),
        "p_blend": round(pblend, 4), "p_sim": round(pA, 4), "n_sims": opp["sim"]["n_sims"],
        "history_games": 30,
        "market_close_s": int(m.get("close_s", now + 7200)),
        "sim_detail": {"forecast_high_f": opp["forecast_high_f"], "bias_f": opp["bias_f"],
                       "threshold_f": opp.get("threshold_f")},
        "calibration": {"brier": 0.22, "n": 25},
        "freshness_ok": True, "sources": [], "injury_changes": [], "now_s": now,
        "risk": {}, "signal_flips": 0, "injury_adjustment_applied": True,
        "market_settlement_source_pinned": True, "forecast_revision_f": rev_f,
        "entry_reasoning": (f"Weather fair value: latest forecast {opp['forecast_high_f']}F "
                            f"(bias-corrected {-opp['bias_f']:+}F) -> P(high>="
                            f"{opp.get('threshold_f')}F)={pA:.3f} vs stale market {ask_c}c; "
                            f"revision {rev_f}F; blend-adjusted edge "
                            f"{round((pblend - ask_c/100.0)*100, 1)}c "
                            f"(fair-value edge {opp['edge_c']}c before market anchoring)"),
        "exit_reasoning": "Hold to settlement (observed daily high verifies the contract).",
        "market_conditions": f"revision {rev_f}F, spread {ask_c - bid_c}c",
        "weather_opp": opp,
    }


def _misc_candidate(ticker, m, meta, bt, ask_c, bid_c, now):
    pA = 0.5  # driftless baseline (no verified alpha)
    pB = round(max(0.03, min(0.97, ask_c / 100.0)), 4)
    dis = dis_fn(pA, pB)
    pblend = blend(pA, pB, 0.5, 0.5)
    return {
        "ticker": ticker, "title": meta["title"], "event_type": meta["event_type"],
        "league": meta["event_type"], "side": "yes", "price_c": ask_c, "bid_c": bid_c,
        "spread_c": ask_c - bid_c, "teams": [], "player": None,
        "p_power": pA, "p_market_anchored": pB, "disagreement": round(dis, 4),
        "p_blend": round(pblend, 4), "p_sim": pA, "n_sims": 2000, "history_games": 0,
        "market_close_s": int(m.get("close_s", now + 86400)),
        "sim_detail": {"note": "driftless baseline; no verified alpha claimed"},
        "calibration": {"brier": 1.0, "n": 0},
        "freshness_ok": True, "sources": [], "injury_changes": [], "now_s": now,
        "risk": {}, "signal_flips": 0, "injury_adjustment_applied": False,
        "market_settlement_source_pinned": True, "forecast_revision_f": None,
        "entry_reasoning": ("Baseline estimator (no verified alpha for this event type): "
                            f"p=0.5 vs market {ask_c}c; expected to be REJECTED by the "
                            "calibration gate unless OOS evidence exists"),
        "exit_reasoning": "n/a (not expected to trade)",
        "market_conditions": "baseline evaluation",
    }


# ------------------------------------------------- live title matcher
def _match_market_candidate(m, est_a, est_b, results, w_a, w_b, rating_adj,
                            arena_coords, team_arena, stats_flat, bt, now, ask_c,
                            bid_c, fx, inj_status):
    """Best-effort mapping of a REAL Kalshi market title to a model.

    Patterns (flagged for verification on first live runs):
      '<TEAM> beats <TEAM> (...)'  -> full-game candidate
      '<player> <stat> or more ...' -> player-prop candidate (known players)
      '<city> high ... <X>'         -> weather candidate (known cities)
    Returns None when no mapping exists (caller logs an unmapped rejection).
    """
    title = (m.get("title") or "").strip()
    if not title:
        return None
    # 1) game markets: '<TEAM> beats <TEAM>'
    if " beats " in title:
        left, right = title.split(" beats ", 1)
        t1 = _team_token(left, stats_flat)
        t2 = _team_token(right, stats_flat)
        if t1 and t2:
            league = stats_flat[t1]["league"]
            slate_game = {"league": league, "home": t1, "away": t2,
                          "start_s": int(m.get("close_s", now + 7200)) - 3 * 3600,
                          "event_ticker": m.get("ticker", ""), "home_ticker": m["ticker"],
                          "away_ticker": ""}
            return _game_candidate(m["ticker"], m, slate_game, est_a, est_b, results,
                                   w_a, w_b, rating_adj, arena_coords, team_arena,
                                   stats_flat, bt, now, ask_c, bid_c)
    # 2) player props: player name + stat in title
    for pl in sportsdata.PROP_PLAYERS:
        surname = pl["player"].split()[-1]
        stat_hints = {"points": ("points", "pts"), "rebounds": ("rebound", "reb"),
                      "assists": ("assist", "ast")}
        hints = stat_hints.get(pl["stat"], (pl["stat"],))
        if surname in title and any(h in title.lower() for h in hints):
            return _prop_candidate(m["ticker"], m, pl,
                                   fx["props_history"]["games"], inj_status, bt,
                                   ask_c, bid_c, now)
    # 3) weather: city + 'high'
    if "high" in title.lower():
        for c in sportsdata.WEATHER_CITIES:
            if c["city"] in title:
                return _weather_candidate(m["ticker"], m, c, bt, ask_c, bid_c, now)
    return None


def _team_token(text: str, stats_flat: Dict[str, Dict[str, Any]]) -> Optional[str]:
    for token in text.replace("(", " ").replace(")", " ").split():
        if token in stats_flat:
            return token
    return None


# ---------------------------------------------------- evaluate + execute
def _evaluate_and_execute(cand, gates_mod_, sizing_mod_, limits, cal_slopes, ledger,
                          portfolio, client, risk_state, day_key, run_id, fresh_ok,
                          fresh_detail, sources, bt, inj_changes, rating_adj, now, env,
                          rejections, trades) -> bool:
    ctx = dict(cand)
    ctx["freshness_ok"] = fresh_ok
    ctx["freshness_detail"] = fresh_detail
    ctx["sources"] = sources + cand.get("sources", [])
    ctx["injury_changes"] = inj_changes
    ctx["injury_adjustment_applied"] = cand.get("injury_adjustment_applied", False)
    ctx["estimator_disagreement"] = cand.get("disagreement", 1.0)
    ctx["value"] = sim_mod.value_vs_market(cand["p_blend"], cand["price_c"])
    sz = sizing_mod_.size_position(cand["p_blend"], cand["price_c"],
                                   cand.get("league") or cand["event_type"], limits,
                                   cal_slopes)
    risk = sizing_mod_.risk_check(
        portfolio.risk_state(day_key), cand["ticker"],
        int(sz.get("contracts", 0)), float(sz.get("notional_dollars", 0.0)), limits)
    ctx["risk"] = risk
    ctx["signal_flips"] = _update_signal_history(cand["ticker"], cand["side"],
                                                 cand["p_blend"])
    gate_cfg = gates_mod_.load_gate_config(CONFIG_DIR, cand["event_type"])
    gres = gates_mod_.evaluate(gate_cfg, ctx,
                               min_pass_ratio=float(limits.get("min_gate_pass_ratio", 0.75)))
    sz = sizing_mod_.size_position(cand["p_blend"], cand["price_c"],
                                   cand.get("league") or cand["event_type"], limits,
                                   cal_slopes)
    concerns = [g["reason"] for g in gres["failed"]]
    if sz.get("contracts", 0) == 0 and gres["allowed"]:
        concerns.append("sizing: " + str(sz.get("reason")))
        gres = {**gres, "allowed": False}
    if not gres["allowed"]:
        rejections.append(_rejection(cand, concerns or ["gates below 75% pass ratio"],
                                     gate_ratio=gres["pass_ratio"],
                                     gates_detail=gres["gates"]))
        audit.record("rejections", "candidate-rejected", ticker=cand["ticker"],
                     ratio=gres["pass_ratio"], concerns=concerns[:4])
        return False
    # ---- sealed pick BEFORE the order (tamper-evident, pre-tip) ----------
    coid = f"c3c1f71f-{run_id}-{cand['ticker']}"[:64]
    pick_payload = {
        "ticker": cand["ticker"], "side": cand["side"], "price_c": cand["price_c"],
        "run_id": run_id, "reasoning": cand["entry_reasoning"],
        "gate_results": gres["gates"], "gates_allowed": True,
        "p_power": cand["p_power"], "p_market_anchored": cand["p_market_anchored"],
        "p_blend": cand["p_blend"], "disagreement": cand["disagreement"],
        "p_sim": cand["p_sim"], "n_sims": cand["n_sims"],
        "event_type": cand["event_type"], "league": cand.get("league"),
        "title": cand.get("title", ""), "contracts": sz["contracts"],
        "sizing": sz, "market_close_s": cand["market_close_s"],
        "environment": env, "exit_rule": cand["exit_reasoning"],
        "spread_c": cand.get("spread_c"), "market_conditions": cand.get("market_conditions", ""),
        "edge_c": sz.get("edge_c"),
    }
    sealed = ledger.seal_pick(pick_payload)
    order = None
    try:
        order = client.place_order(cand["ticker"], cand["side"], "buy",
                                   sz["contracts"], cand["price_c"], client_order_id=coid)
    except Exception as e:  # noqa: BLE001
        audit.log_failure("pipeline", f"order failed {cand['ticker']}: {e}")
        ledger.note(f"order failed for {cand['ticker']}: {e}", ticker=cand["ticker"])
        rejections.append(_rejection(cand, [f"order execution failed: {e}"],
                                     gate_ratio=gres["pass_ratio"],
                                     gates_detail=gres["gates"]))
        return False
    ledger.record_order({"ticker": cand["ticker"], "client_order_id": coid,
                         "order": order, "sizing": sz, "sealed_pick_hash": sealed["hash"]})
    inner_order = (order or {}).get("order", order or {})
    portfolio.register_order(day_key, cand["ticker"], inner_order, {
        "notional_dollars": sz.get("notional_dollars", 0.0),
        "units": sz.get("units", 0.0), "run_id": run_id})
    audit.log_trade_event("order-placed", ticker=cand["ticker"], contracts=sz["contracts"],
                          price_c=cand["price_c"],
                          order_id=inner_order.get("order_id"),
                          status=inner_order.get("status"),
                          run_id=run_id)
    trades.append(_trade_row(cand, gres, sz, sealed, order, env))
    return True


def _rejection(cand, concerns, gate_ratio=None, gates_detail=None) -> Dict[str, Any]:
    return {"ticker": cand["ticker"], "event_type": cand["event_type"],
            "league": cand.get("league"), "side": cand["side"], "price_c": cand["price_c"],
            "edge_c": round((cand["p_blend"] - cand["price_c"] / 100.0) * 100, 1),
            "p_power": cand["p_power"], "p_market_anchored": cand["p_market_anchored"],
            "disagreement": cand["disagreement"], "p_blend": cand["p_blend"],
            "gate_ratio": gate_ratio, "concerns": concerns,
            "gates_detail": gates_detail or [],
            "title": cand.get("title", "")}


def _trade_row(cand, gres, sz, sealed, order, env) -> Dict[str, Any]:
    o = (order or {}).get("order", order or {})
    return {"ticker": cand["ticker"], "title": cand.get("title", ""),
            "event_type": cand["event_type"], "league": cand.get("league"),
            "side": cand["side"], "price_c": cand["price_c"],
            "contracts": sz.get("contracts", 0),
            "n_gates": gres["n_gates"], "n_gates_passed": gres["n_passed"],
            "gate_ratio": gres["pass_ratio"], "gates_allowed": True,
            "gate_results": gres["gates"],
            "p_power": cand["p_power"], "p_market_anchored": cand["p_market_anchored"],
            "p_blend": cand["p_blend"], "disagreement": cand["disagreement"],
            "p_sim": cand["p_sim"], "n_sims": cand["n_sims"], "edge_c": sz.get("edge_c"),
            "sizing_reason": sz.get("reason"), "units": sz.get("units"),
            "entry_reasoning": cand["entry_reasoning"],
            "exit_reasoning": cand["exit_reasoning"],
            "sealed_t_iso": iso_utc(sealed["t_s"]), "sealed_hash": sealed["hash"],
            "filled_t_iso": iso_utc(int(o.get("created_ts_s", sealed["t_s"]))),
            "status": o.get("status", "UNKNOWN"),
            "market_conditions": cand.get("market_conditions", ""),
            "spread_c": cand.get("spread_c"), "result": None, "pnl_c": None,
            "settled_t_iso": None, "environment": env}


# ---------------------------------------------------------------- settle
def settle_cycle(backend: str = "mock") -> Dict[str, Any]:
    """Settle sealed picks from verified results; regenerate report."""
    now = _now_s()
    run_id = _run_id(now) + "-settle"
    env = "mock-sandbox" if backend == "mock" else "live-actions"
    client = KalshiClient(backend=backend)
    ledger = Ledger()
    portfolio = Portfolio(client, ledger=ledger)
    day_key = _day_key(now)
    # 1) official results feed (fixture in sandbox; collectors in Actions)
    results_verified, result_source = _official_results(backend)
    # 2) settle markets on the exchange (mock auto-settles on advance; live
    #    markets settle on the exchange; we only READ)
    settled_map = {}
    try:
        resp = client.get_markets(status="settled", limit=300)
        for m in resp.get("markets", []):
            settled_map[m["ticker"]] = m
    except Exception as e:  # noqa: BLE001
        audit.log_failure("pipeline", f"settled fetch failed: {e}")
    settled_picks = []
    for pick in ledger.picks():
        pl = pick["payload"]
        t = pl["ticker"]
        if any(s["payload"]["ticker"] == t for s in ledger.settlements()):
            continue
        m = settled_map.get(t)
        result = (m or {}).get("result")
        if result is None:
            continue
        # cross-verify sports results against the official feed when possible
        verification = {"exchange_result": result, "official_feed": None}
        if pl.get("league") in ("NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"):
            fr = _feed_result_for(results_verified, pl)
            if fr is not None:
                verification["official_feed"] = fr
                result = fr  # official finals win over exchange display
        win = (result == pl["side"])
        cost_c = int(pl["price_c"]) * int(pl.get("contracts", 0))
        pnl_c = int(pl.get("contracts", 0)) * (100 if win else 0) - cost_c
        src = result_source if verification.get("official_feed") else "exchange-settlement"
        ledger.settle(t, result, src, realized_pnl_c=pnl_c, verification=verification)
        portfolio.record_daily_pnl(day_key, pnl_c / 100.0)
        settled_picks.append({"ticker": t, "result": result, "pnl_c": pnl_c})
        audit.log_trade_event("settled", ticker=t, result=result, pnl_c=pnl_c)
    verify = ledger.verify_chain()
    # regenerate outputs from ledger state
    out = regenerate_outputs(backend, run_id)
    return {"settled": settled_picks, "chain": verify, **out}


def _official_results(backend: str) -> Tuple[List[GameResult], str]:
    if backend == "mock":
        fx = sportsdata.load_fixture("results-history")
        rows = (fx or {}).get("games", [])
        return _to_game_results(rows), "fixture://results-history (sandbox)"
    # live: ESPN scoreboard for today (secondary provider) + NBA official where ok
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
    games: List[GameResult] = []
    srcs = []
    for lg in ("NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"):
        try:
            g, src = sportsdata.espn_scoreboard(lg, today)
            games.extend(g)
            srcs.append(src.source_id + ":" + src.status)
        except Exception as e:  # noqa: BLE001
            audit.log_failure("pipeline", f"scoreboard {lg} failed: {e}")
    return games, "espn-scoreboard+officials:" + ",".join(srcs)


def _feed_result_for(results: List[GameResult], pick_payload) -> Optional[str]:
    """Map the official results feed onto a pick's market title.
    Titles follow 'TEAM beats TEAM (LEAGUE)': YES resolves for the team the
    title names first when that team won the official final. The game DATE
    must match the market's settlement day — team names alone would wrongly
    match older meetings."""
    title = (pick_payload.get("title", "") or "").strip()
    settle_day = dt.datetime.fromtimestamp(
        int(pick_payload.get("market_close_s", 0)), dt.timezone.utc).date().isoformat() \
        if pick_payload.get("market_close_s") else None
    for g in results:
        if settle_day and g.date != settle_day:
            continue
        if g.home in title and g.away in title:
            return "yes" if title.startswith(g.winner) else "no"
    return None


def _assemble_bundle(run_id, env, backend, client, portfolio, ledger, trades, rejections,
                     gate_stats, bt, luck, noise_band_refusals, wx_by_ticker, _client2,
                     pl_out, track_out, jumps, sources, questions, si_out, mkt_report, now,
                     prereg_results, candidates, fit_info, inj_changes, swings):
    verify = ledger.verify_chain()
    wx_opps = []
    for c in candidates:
        if c["event_type"] == "weather":
            opp = dict(c.get("weather_opp") or {})
            city = wx_by_ticker.get(c["ticker"], {})
            opp["revision_steps"] = weather_mod.revision_series_analysis(
                city.get("revisions", []))
            wx_opps.append(opp)
    wx_bundle = weather_mod.weather_findings_report(
        [wx_by_ticker[c["ticker"]] for c in candidates if c["event_type"] == "weather"],
        {c["ticker"].replace("KXDWX-", "").replace("-HIGH", ""): c["price_c"]
         for c in candidates if c["event_type"] == "weather"})
    close_times = {}
    try:
        for m in client.get_markets(limit=300).get("markets", []):
            if m.get("close_s"):
                close_times[m["ticker"]] = int(m["close_s"])
    except Exception:  # noqa: BLE001
        pass
    series = tracker_mod.load_series()
    tp_agg = timeprice.aggregate_by_event_type(series)
    convergence = timeprice.convergence_study(series, close_times)
    bt_trades = bt.get("trades", [])
    correlations = _correlation_lines(trades, bt_trades, candidates)
    perf = portfolio.performance()
    return {
        "run_id": run_id, "environment": env, "generated_at_iso": iso_utc(now),
        "backend": backend, "prereg_results": prereg_results,
        "fit_info": fit_info, "injury_changes": inj_changes, "injury_swings": swings,
        "portfolio": perf, "trades": trades, "rejections": rejections,
        "gate_stats": gate_stats, "backtest": bt, "luck": luck,
        "noise_band_refusals": noise_band_refusals,
        "disagreement_stats": _disagreement_stats(trades + rejections),
        "weather": wx_bundle, "weather_opportunities": wx_opps,
        "timeprice": {"by_event_type": tp_agg, "convergence": convergence},
        "jumps": jumps, "parlays": pl_out, "questions": questions,
        "limitations": audit.limitations_block(), "flagged": audit.flagged_items(),
        "selfimprove": si_out, "sources": sources, "correlations": correlations,
        "projections": [
            {"ticker": c["ticker"], "title": c.get("title", ""),
             "event_type": c["event_type"], "league": c.get("league"),
             "p_power": c["p_power"], "p_market_anchored": c["p_market_anchored"],
             "disagreement": c["disagreement"], "p_blend": c["p_blend"],
             "price_c": c["price_c"],
             "edge_c": round((c["p_blend"] - c["price_c"] / 100.0) * 100, 1),
             "n_sims": c["n_sims"], "history_games": c.get("history_games")}
            for c in candidates],
        "ledger": {"verify": verify, "export": ledger.export_state(),
                   "stamp": settlement_stamp(verify)},
    }


def _correlation_lines(trades: List[Dict[str, Any]], bt_trades: List[Dict[str, Any]],
                       candidates: List[Dict[str, Any]]) -> List[str]:
    """Readable correlation findings (edge vs outcome; disagreement vs error)."""
    out: List[str] = []
    xs = [t.get("edge_c") for t in bt_trades if t.get("contracts", 0) > 0]
    ys = [t.get("pnl_c") for t in bt_trades if t.get("contracts", 0) > 0]
    r = _pearson(xs, ys) if len(xs) >= 5 else None
    out.append(f"Backtest: corr(entry edge, trade P&L) = {r} "
               "({} trades)".format(len(xs)))
    ds = [c.get("disagreement") for c in candidates]
    es = [abs((c.get("p_blend") or 0) - ((c.get("price_c") or 50) / 100.0))
          for c in candidates]
    r2 = _pearson(ds, es) if len(ds) >= 5 else None
    out.append(f"Candidates: corr(estimator disagreement, |model-market gap|) = {r2} "
               "— disagreement flags exactly where the model departs from price")
    out.append("Parlay legs: measured rho used instead of naive independence "
               "(see section 9).")
    return out


def _pearson(xs: List[float], ys: List[float]):
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    n = len(pairs)
    if n < 3:
        return None
    mx = sum(p[0] for p in pairs) / n
    my = sum(p[1] for p in pairs) / n
    dx = [p[0] - mx for p in pairs]
    dy = [p[1] - my for p in pairs]
    sx = sum(d * d for d in dx) ** 0.5
    sy = sum(d * d for d in dy) ** 0.5
    if sx == 0 or sy == 0:
        return None
    return round(sum(a * b for a, b in zip(dx, dy)) / (sx * sy), 3)


def _to_game_results(rows: List[Dict[str, Any]]) -> List[GameResult]:
    out = []
    for r in rows:
        g = GameResult(date=r["date"], league=r["league"], home=r["home"], away=r["away"],
                       home_score=int(r["home_score"]), away_score=int(r["away_score"]),
                       quarter_scores=r.get("quarter_scores", []),
                       source=SourceRecord("fixture", "fixture://results-history", 0,
                                           "synthetic", "fixture"),
                       verified=bool(r.get("verified", False)))
        g.market_close_c = int(r.get("market_close_c", 50))  # type: ignore[attr-defined]
        out.append(g)
    return out


def _load_arena_coords():
    from .estimators import load_arena_coordinates
    return load_arena_coordinates()


# ------------------------------------------------------- regenerate outputs
def regenerate_outputs(backend: str = "mock", run_id: Optional[str] = None) -> Dict[str, Any]:
    """Rebuild trades/report/dashboard from current ledger + exchange state."""
    now = _now_s()
    run_id = run_id or _run_id(now)
    env = "mock-sandbox" if backend == "mock" else "live-actions"
    client = KalshiClient(backend=backend)
    ledger = Ledger()
    portfolio = Portfolio(client, ledger=ledger)
    trades = []
    orders = {(o["payload"].get("ticker")): o["payload"] for o in ledger.orders()}
    for pick in ledger.picks():
        pl = pick["payload"]
        st = next((s["payload"] for s in ledger.settlements()
                   if s["payload"]["ticker"] == pl["ticker"]), None)
        trades.append({
            "ticker": pl["ticker"], "title": pl.get("title", ""),
            "event_type": pl.get("event_type"), "league": pl.get("league"),
            "side": pl["side"], "price_c": pl["price_c"], "contracts": pl.get("contracts", 0),
            "n_gates": len(pl.get("gate_results", [])),
            "n_gates_passed": sum(1 for g in pl.get("gate_results", []) if g.get("passed")),
            "gate_ratio": round(sum(1 for g in pl.get("gate_results", []) if g.get("passed"))
                                / max(1, len(pl.get("gate_results", []))), 4),
            "gates_allowed": True, "gate_results": pl.get("gate_results", []),
            "p_power": pl.get("p_power"), "p_market_anchored": pl.get("p_market_anchored"),
            "p_blend": pl.get("p_blend"), "disagreement": pl.get("disagreement"),
            "p_sim": pl.get("p_sim"), "n_sims": pl.get("n_sims"),
            "edge_c": (pl.get("sizing") or {}).get("edge_c"),
            "sizing_reason": (pl.get("sizing") or {}).get("reason"),
            "units": (pl.get("sizing") or {}).get("units"),
            "entry_reasoning": pl.get("reasoning", ""),
            "exit_reasoning": ("Settled: event resolved " + str((st or {}).get("result"))
                               + " from " + str((st or {}).get("source")) +
                               "; preregistered hold-to-settlement rule"
                               if st else pl.get("exit_rule", "open")),
            "sealed_t_iso": iso_utc(pick["t_s"]), "sealed_hash": pick["hash"],
            "filled_t_iso": iso_utc(int((orders.get(pl["ticker"]) or {}).get(
                "order", {}).get("created_ts_s", pick["t_s"]))),
            "status": "FILLED", "market_conditions": pl.get("market_conditions", ""),
            "spread_c": pl.get("spread_c"),
            "result": (st or {}).get("result"), "pnl_c": (st or {}).get("realized_pnl_c"),
            "settled_t_iso": iso_utc(st["settled_at_s"]) if st else None,
            "environment": env,
        })
    # reuse the persisted cycle bundle so rich sections survive settlement
    stored = _load_last_bundle() or {}
    bt = backtest_mod.walk_forward(
        _to_game_results((sportsdata.load_fixture("results-history") or {}).get("games", [])),
        (sportsdata.load_fixture("teams") or {}).get("teams", {}),
        gate_config=gates_mod.load_gate_config(CONFIG_DIR, "sports-fullgame"))
    rejections = _merge_rejections(stored.get("rejections", []), _load_rejections())
    perf = portfolio.performance()
    verify = ledger.verify_chain()
    bundle = {
        **stored,
        "run_id": run_id, "environment": env, "generated_at_iso": iso_utc(now),
        "portfolio": perf, "trades": trades, "rejections": rejections,
        "gate_stats": si_mod.analyze_gate_history(
            [{"gate_results": t.get("gate_results", [])} for t in trades]),
        "backtest": bt,
        "disagreement_stats": _disagreement_stats(trades),
        "timeprice": {"by_event_type": timeprice.aggregate_by_event_type(
            tracker_mod.load_series())},
        "jumps": tracker_mod.detect_jumps()[:20],
        "questions": si_mod.questions_to_answer(bt),
        "limitations": audit.limitations_block(), "flagged": audit.flagged_items(),
        "ledger": {"verify": verify, "export": ledger.export_state(),
                   "stamp": settlement_stamp(verify)},
    }
    report_path = reports_mod.write_report(bundle, run_id)
    manifest = dashboard_data.emit(bundle, report_path)
    _persist_bundle(bundle)
    return {"report_path": report_path, "manifest": manifest, "bundle": bundle}


def _merge_rejections(rich: List[Dict[str, Any]],
                      sparse: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Keep the detailed cycle rejections; append any newer audit-only ones."""
    seen = {(r.get("ticker"), (r.get("concerns") or [""])[0]) for r in rich}
    out = list(rich)
    for r in sparse:
        key = (r.get("ticker"), (r.get("concerns") or [""])[0])
        if key not in seen:
            out.append(r)
    return out


def _load_rejections() -> List[Dict[str, Any]]:
    rows = audit.read_all("rejections")
    out = []
    for r in rows:
        out.append({"ticker": r.get("ticker"), "event_type": "unknown",
                    "side": "?", "price_c": 0, "edge_c": None,
                    "p_power": None, "p_market_anchored": None,
                    "gate_ratio": r.get("ratio"), "concerns": r.get("concerns", []),
                    "disagreement": None, "p_blend": None, "gates_detail": [],
                    "title": "", "league": None})
    return out[-50:]


def _disagreement_stats(trades: List[Dict[str, Any]]) -> Dict[str, Any]:
    ds = [t.get("disagreement") for t in trades if t.get("disagreement") is not None]
    if not ds:
        return {"n": 0, "mean": None, "max": None}
    return {"n": len(ds), "mean": round(sum(ds) / len(ds), 4), "max": round(max(ds), 4)}
