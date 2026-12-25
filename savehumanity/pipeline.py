"""End-to-end autonomous pipeline.

Modes:
  seed      offline: synthetic slate + mock Kalshi. Provenance gate FAILS by
            design (seed is not official data) => projections + logged
            rejections only, never bets. This is the safe default run.
  live      Kalshi DEMO REST (+ official sports providers) via network.
            Read-only auth check FIRST; orders only for signals passing
            >=75% gates incl. hard gates; duplicates prevented by
            deterministic client_order_id. Any connection failure is logged
            to limitations_log and the pipeline continues with what worked.
  auth-check  read-only: GET /portfolio/balance only. No orders, ever.

Every run: freeze/verify pre-registrations -> ingest -> simulate ->
10-gate evaluation per signal -> (live+pass) demo order -> price ticks ->
>= $0.10 move detection -> settle verified finals -> regenerate reports
and the dashboard (projection and bet surfaces kept strictly separate).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from .config import Config, KALSHI_DEMO_BASE_URLS, categorize_series
from .db import connect, log_limitation, rows
from .estimators import (adjusted_player_minutes, estimator_a, luck_zscore,
                          rest_profile)
from .ledger import append_entry, publish_pick_hash, verify_chain
from .simulation import blend_with_market, simulate_game
from .staking import (client_order_id, confidence_tier_units,
                      contracts_for_units, ev_per_contract, kelly_fraction)
from .sports_data import load_arena_coords, load_seed_slate, seed_into_db, arena_travel_miles
from .strategies import evaluate_predictions, freeze_all, suggest_strategy_changes
from .validation import decision_from_gates, evaluate_gates

ROOT = Path(__file__).resolve().parents[1]


def _team_stats(conn, league, team):
    r = conn.execute("SELECT * FROM team_stats WHERE league=? AND team=? ORDER BY id DESC LIMIT 1",
                     (league, team)).fetchone()
    return dict(r) if r else None


def _players(conn, league, team):
    return rows(conn, "SELECT * FROM players WHERE league=? AND team=?", (league, team))


def _injury_map(conn, teams):
    m = {}
    for t in teams:
        for r in conn.execute("SELECT player,status FROM injuries WHERE team=? ORDER BY retrieved_at DESC", (t,)).fetchall():
            m[r["player"]] = r["status"]
            # also key by player_id when a players row name matches
    return m


def _home_win_rate(conn, league):
    g = conn.execute("SELECT COUNT(*) n, SUM(CASE WHEN home_score>away_score THEN 1 ELSE 0 END) hw "
                     "FROM games WHERE league=? AND status='final'", (league,)).fetchone()
    if g and g["n"] >= 4 and g["hw"] is not None:
        return g["hw"] / g["n"]
    return 0.59  # documented prior default until official finals accumulate


def _schedule_dates(conn, league, team):
    return [r[0] for r in conn.execute(
        "SELECT date FROM games WHERE league=? AND (home_team=? OR away_team=?)",
        (league, team, team)).fetchall()]


def _freshness_hours(conn):
    """Per-kind ingestion ages (hours). Live kinds are distinct
    (nba_scoreboard / nba_stats_* / injury_report_pdf); the synthetic seed
    records a single seed_slate kind and maps to schedule+stats+injuries as
    before (provenance still fails there by design)."""
    out = {}
    kind_groups = {
        "schedule": ("nba_scoreboard", "seed_slate"),
        "stats": ("nba_stats_traditional", "nba_stats_opponent",
                  "nba_stats_advanced", "nba_player_stats", "seed_slate"),
        "injuries": ("injury_report_pdf", "seed_slate"),
    }
    for key, kinds in kind_groups.items():
        ph = ",".join("?" * len(kinds))
        r = conn.execute(f"SELECT MAX(retrieved_at) m FROM ingestions WHERE kind IN ({ph})",
                         kinds).fetchone()
        if r and r["m"]:
            out[key] = (time.time() - r["m"]) / 3600.0
    r = conn.execute("SELECT MAX(retrieved_at) m FROM markets").fetchone()
    if r and r["m"]:
        out["market"] = (time.time() - r["m"]) / 3600.0
    return out


def _open_exposure(conn, cfg: Config) -> float:
    r = conn.execute("SELECT COALESCE(SUM(contracts*price_usd),0) s FROM trades "
                     "WHERE status IN ('open','resting','filled')").fetchone()
    return (r["s"] or 0.0) / cfg.bankroll_usd if cfg.bankroll_usd else 0.0


def _units_used_today(conn):
    r = conn.execute("SELECT COALESCE(SUM(units),0) u FROM trades WHERE date(placed_at,'unixepoch')=date('now')").fetchone()
    return float(r["u"] or 0)  # standardized tiers stake fractional units


def run_pipeline(mode: str = "seed", db_path: str | Path | None = None,
                 cfg: Config | None = None, kalshi_client=None,
                 artifact_root: str | Path | None = None) -> dict:
    """artifact_root: where reports/, docs/ and file_registry.json are
    written (default: repo ROOT, the live/Actions behavior). Tests MUST pass
    a tmp dir here: previously a seed run against a tmp DB still rewrote the
    tracked reports/docs/registry in-tree, dirtying `git status` after every
    pytest run and manufacturing merge conflicts between parallel agents
    (limitation S7, 2026-12-25). Input fixtures (seed slate, arena coords)
    are always read from the repo ROOT regardless."""
    cfg = cfg or Config.from_env()
    artifact_root = Path(artifact_root) if artifact_root else ROOT
    db_path = db_path or (ROOT / "data" / "savehumanity.db")
    conn = connect(db_path)
    summary = {"mode": mode, "ts": time.time(), "signals": 0, "bets": 0,
               "rejections": 0, "settled": 0, "errors": [], "provenance_ok": False}

    # 1) pre-registrations (frozen before any bet; verify chain integrity)
    prereg = freeze_all(conn, cfg)
    summary["preregistrations"] = prereg
    chain = verify_chain(conn)
    summary["ledger_verify"] = chain
    if not chain["ok"]:
        log_limitation(conn, "ledger", f"hash chain BROKEN at seq {chain['first_bad_seq']}",
                       "published picks cannot be trusted until investigated",
                       "pipeline halted bet placement this run", status="open")
        summary["errors"].append("ledger chain broken — bets halted")

    # 2) ingest
    if mode in ("seed", "mock"):
        seed = load_seed_slate(ROOT / "data" / "seed_slate.json")
        seed_into_db(conn, seed)
        summary["provenance_ok"] = False
        log_limitation(conn, "pipeline", "seed mode uses SYNTHETIC data (fictional players)",
                       "provenance gate fails by design; projections only, no bets",
                       "run --mode live in GitHub Actions with official sources", status="open")
        _seed_weather_demo(conn, seed)
        if kalshi_client is None:
            from .kalshi_client import KalshiClient, MockKalshiTransport
            seed_markets = {m["ticker"]: {"ticker": m["ticker"]} for m in seed.get("markets", [])}
            kalshi_client = KalshiClient(transport=MockKalshiTransport(markets=seed_markets))
    elif mode == "auth-check":
        return _auth_check(conn, cfg, kalshi_client)
    elif mode == "collect":
        return _collect(conn, cfg, kalshi_client, summary, artifact_root=artifact_root)
    elif mode == "live":
        ok = _live_ingest(conn, cfg, kalshi_client, summary)
        summary["provenance_ok"] = ok
        kalshi_client = kalshi_client or summary.pop("_live_client", None) or _client_from_env(summary, conn)
    else:
        raise ValueError(f"unknown mode {mode!r}")

    coords = {}
    coord_path = ROOT / "data" / "arena_coordinates.csv"
    if coord_path.exists():
        coords = load_arena_coords(coord_path)

    # OOS calibration state (market-anchored prior weights)
    eval_state = _oos_evaluation(conn, cfg)
    model_ll = eval_state["model_logloss"] if eval_state["model_logloss"] is not None else 0.60
    market_ll = eval_state["market_logloss"] if eval_state["market_logloss"] is not None else 0.60

    freshness = _freshness_hours(conn)
    provenance_ok = bool(summary["provenance_ok"] and chain["ok"])

    # 3) simulate + gate every upcoming game/market
    games = rows(conn, "SELECT * FROM games WHERE status='scheduled' ORDER BY date, tip_time")
    for game in games:
        try:
            _process_game(conn, cfg, game, coords, model_ll, market_ll,
                          freshness, provenance_ok, kalshi_client, summary, mode)
        except Exception as e:
            summary["errors"].append(f"{game['game_id']}: {e}")
            log_limitation(conn, "pipeline", f"game {game['game_id']} failed: {e}",
                           "signal skipped this run", "see traceback in run summary", status="open")

    # 4) price ticks + sharp-move detection (news links best-effort)
    _record_price_ticks(conn, kalshi_client, summary)
    from .price_tracker import detect_moves, google_news_rss
    try:
        moves = detect_moves(conn, threshold_usd=cfg.move_alert_usd,
                             news_fetcher=(lambda t: google_news_rss(t)) if mode == "live" else None)
        summary["price_moves_flagged"] = len(moves)
    except Exception as e:
        summary["errors"].append(f"move detection: {e}")

    # 4b) exit discipline: evaluate pre-registered exit rules for every open
    # position (demo SELL in live mode; logged locally otherwise). Runs
    # BEFORE settlement; positions on final+verified games are skipped by
    # the exiter and resolved by settlement at expiry value instead.
    try:
        from .exits import evaluate_open_exits
        exited = evaluate_open_exits(conn, cfg, client=kalshi_client, mode=mode)
        summary["exits"] = len(exited)
        summary["exit_detail"] = exited
    except Exception as e:
        summary["errors"].append(f"exit evaluation: {e}")
        log_limitation(conn, "exits", f"exit evaluation failed: {e}",
                       "open positions held unevaluated this cycle",
                       "see traceback in run summary; exits retry next cycle", status="open")

    # 5) settle ONLY verified finals
    from .settlement import settle_ready_trades
    settled = settle_ready_trades(conn) if chain["ok"] else []
    summary["settled"] = len(settled)

    # 6) suggestions from OOS performance
    suggest_strategy_changes(conn, eval_state)

    snap = conn.execute("SELECT COALESCE(SUM(pnl_usd),0) s FROM trades WHERE status='settled'").fetchone()
    conn.execute("INSERT INTO portfolio_snapshots(ts,bankroll_usd,open_exposure_usd,note) VALUES(?,?,?,?)",
                 (time.time(), cfg.bankroll_usd + (snap["s"] or 0),
                  _open_exposure(conn, cfg) * cfg.bankroll_usd, f"mode={mode}"))
    conn.commit()

    # 7) reports + dashboard (integration step)
    from .reports import generate_all_reports
    from .dashboard import generate_dashboard
    (artifact_root / "reports").mkdir(parents=True, exist_ok=True)
    (artifact_root / "docs").mkdir(parents=True, exist_ok=True)
    summary["reports"] = generate_all_reports(conn, cfg, artifact_root / "reports")
    summary["dashboard"] = generate_dashboard(conn, cfg, artifact_root / "docs")
    from .ids import write_registry
    reg = write_registry(artifact_root)
    summary["file_registry_count"] = reg["count"]
    summary["file_registry_collisions"] = reg["collisions"]
    append_entry(conn, "pipeline_run", {"mode": mode, "signals": summary["signals"],
                                        "bets": summary["bets"], "settled": summary["settled"]})
    conn.close()
    return summary


def _collect(conn, cfg, kalshi_client, summary, artifact_root=None) -> dict:
    """Lightweight poller: Kalshi DEMO markets -> price_ticks -> >=$0.10
    move detection with news links. No simulations, no orders. Designed for
    the */15 GitHub Actions schedule; the daily refresh does full modeling.
    Auth is read-only first (balance); failures are logged and ticking
    continues from last-known markets."""
    client = kalshi_client or _client_from_env(summary, conn)
    fetched = 0
    if client is not None:
        from .kalshi_markets import ingest_kalshi_markets
        fetched = ingest_kalshi_markets(conn, client, cfg, summary)
    _record_price_ticks(conn, client, summary)
    from .price_tracker import detect_moves, google_news_rss
    try:
        moves = detect_moves(conn, threshold_usd=cfg.move_alert_usd,
                             news_fetcher=lambda t: google_news_rss(t))
        summary["price_moves_flagged"] = len(moves)
    except Exception as e:
        summary["errors"].append(f"move detection: {e}")
    append_entry(conn, "collect_run", {"fetched": fetched, "errors": summary["errors"]})
    from .ids import write_registry
    write_registry(Path(artifact_root) if artifact_root else ROOT)
    conn.close()
    return summary


def _process_game(conn, cfg, game, coords, model_ll, market_ll, freshness,
                  provenance_ok, kalshi_client, summary, mode):
    league = game["league"]
    home_stats, away_stats = _team_stats(conn, league, game["home_team"]), _team_stats(conn, league, game["away_team"])
    if not home_stats or not away_stats:
        summary["errors"].append(f"{game['game_id']}: missing team stats")
        return
    hwr = _home_win_rate(conn, league)
    est_a = estimator_a(home_stats, away_stats, league, hwr)
    home_players, away_players = _players(conn, league, game["home_team"]), _players(conn, league, game["away_team"])
    injuries = _injury_map(conn, [game["home_team"], game["away_team"]])
    home_rest = rest_profile(_schedule_dates(conn, league, game["home_team"]), game["date"])
    away_rest = rest_profile(_schedule_dates(conn, league, game["away_team"]), game["date"])
    home_travel = arena_travel_miles(game["home_team"], game["away_team"], coords) if home_rest["days_rest"] <= 1 else 0.0
    away_travel = arena_travel_miles(game["away_team"], game["home_team"], coords) if away_rest["days_rest"] <= 1 else 0.0

    prop_markets = rows(conn, "SELECT * FROM markets WHERE game_id=? AND market_kind='player_prop'", (game["game_id"],))
    prop_lines = []
    player_name_by_id = {}
    pmap = {p["player_id"]: p for p in home_players + away_players}
    for pm in prop_markets:
        pid = pm.get("side_team")  # seed convention: side_team holds player_id for props
        if pid in pmap:
            prop_lines.append({"player_id": pid, "line": pm["line"], "side": "over"})
            player_name_by_id[pid] = pmap[pid]["name"]

    # 9-of-10 parlay legs (players clearing their line in >=9 of last 10).
    # Computed BEFORE simulation so the legs are priced in the same run:
    # simulate_game prices the subset jointly (shared pace factor = the
    # measured rho) and we print the naive independence product beside it
    # — a parlay is never left unpriced. One line per player in the sim
    # (line_map limitation): a market prop line already present wins.
    nine_legs = []
    for p in home_players + away_players:
        try:
            counts = json.loads(p.get("last10_over_counts") or "{}")
        except Exception:
            counts = {}
        for line_key, hits in counts.items():
            try:
                hits_n = int(hits)
            except (TypeError, ValueError):
                continue
            if hits_n >= 9:
                nine_legs.append({"player_id": p["player_id"], "line": _num(line_key),
                                  "side": "over", "player": p["name"], "hits_last10": hits_n})
    _line_pids = {l["player_id"] for l in prop_lines}
    for leg in nine_legs:
        if leg["player_id"] not in _line_pids:
            prop_lines.append({"player_id": leg["player_id"], "line": leg["line"], "side": "over"})
            _line_pids.add(leg["player_id"])
    parlay_leg_ids = [l["player_id"] for l in nine_legs] or None

    sim = simulate_game(
        league=league, home_players=home_players, away_players=away_players,
        home_base_ppg=(home_stats["points_for"] / home_stats["games_played"]),
        away_base_ppg=(away_stats["points_for"] / away_stats["games_played"]),
        exp_margin_a=est_a["expected_home_margin"], injuries=injuries,
        home_rest=home_rest, away_rest=away_rest,
        home_travel_miles=home_travel, away_travel_miles=away_travel,
        n_sims=cfg.n_simulations, seed=cfg.rng_seed, pace_sd=cfg.pace_sd,
        prop_lines=prop_lines, parlay_leg_ids=parlay_leg_ids)

    # Moneyline market semantics: the signal below prices P(home wins) on a
    # YES-side market, so the chosen market MUST be a home-YES market.
    # Legacy seed markets have side_team=NULL with home-coded suffixes (and
    # titles naming the home team) -- those remain eligible. Live markets
    # linked by ticker (sh3b07645c) carry an explicit side_team; an
    # away-YES market must never be priced as P(home). If only away-YES
    # moneylines are linked, emit no moneyline signal this cycle (market_p
    # stays None and the blend is model-only) rather than invert silently.
    _ml_rows = conn.execute("SELECT * FROM markets WHERE game_id=? AND market_kind='moneyline' ORDER BY ticker",
                            (game["game_id"],)).fetchall()
    moneyline = next((r for r in _ml_rows
                      if not r["side_team"] or r["side_team"] == game["home_team"]), None)
    if moneyline is None and _ml_rows:
        summary["moneyline_away_only_skipped"] = summary.get("moneyline_away_only_skipped", 0) + 1
    market_p = None
    price = None
    if moneyline:
        price = moneyline["yes_mid"] if moneyline["yes_mid"] is not None else moneyline["last_price"]
        market_p = price
    blended_model = 0.5 * (sim["estimator_a_home_win"] + sim["estimator_b_home_win"])
    blend = blend_with_market(blended_model, market_p, model_ll, market_ll)

    conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,disagreement,"
                 "blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                 (game["game_id"], time.time(), sim["estimator_a_home_win"], sim["estimator_b_home_win"],
                  sim["disagreement"], blended_model, market_p, blend["final_prob"], sim["n_sims"],
                  sim["injury_swing_home_win"], json.dumps({"weights": blend["weights"], "hca_pinned": est_a["hca_points_pinned"],
                                                      "injury_flow": sim.get("injury_flow"),
                                                      "parlay_subset": sim.get("parlay_subset")})))
    conn.commit()

    z_home = abs(luck_zscore(home_stats, league))
    z_away = abs(luck_zscore(away_stats, league))
    relied_z = max(z_home, z_away)
    relied_out = any(injuries.get(p["name"], "").upper() == "OUT" and
                     float(p.get("minutes_share") or 0) >= 0.28
                     for p in home_players + away_players)

    if moneyline and price:
        _emit_signal(conn, cfg, game=game, ticker=moneyline["ticker"], strategy_id="SH-STRAT-001-fullgame-dual-estimator-v2",
                     side="yes", p_final=blend["final_prob"], market_p=market_p, price=float(price),
                     disagreement=sim["disagreement"], luck_z=relied_z, n_sims=sim["n_sims"],
                     mc_stderr=sim["mc_stderr"], injury_swing=sim["injury_swing_home_win"],
                     relied_out=relied_out, spread=(moneyline["yes_ask"] - moneyline["yes_bid"]) if moneyline["yes_ask"] is not None and moneyline["yes_bid"] is not None else None,
                     open_interest=moneyline["open_interest"], freshness=freshness,
                     provenance_ok=provenance_ok, kalshi_client=kalshi_client, summary=summary, mode=mode,
                     sim=sim)
    # player props
    for pm in prop_markets:
        pid = pm.get("side_team")
        pinfo = sim["props"].get(pid)
        if not pinfo:
            continue
        p_price = pm["yes_mid"] if pm["yes_mid"] is not None else pm["last_price"]
        if not p_price:
            continue
        _emit_signal(conn, cfg, game=game, ticker=pm["ticker"], strategy_id="SH-STRAT-002-player-prop-edge-z-v2",
                     side="yes", p_final=pinfo["prob"], market_p=float(p_price), price=float(p_price),
                     disagreement=sim["disagreement"], luck_z=relied_z, n_sims=sim["n_sims"],
                     mc_stderr=sim["mc_stderr"], injury_swing=sim["injury_swing_home_win"],
                     relied_out=relied_out,
                     spread=(pm["yes_ask"] - pm["yes_bid"]) if pm["yes_ask"] is not None and pm["yes_bid"] is not None else None,
                     open_interest=pm["open_interest"], freshness=freshness,
                     provenance_ok=provenance_ok, kalshi_client=kalshi_client, summary=summary, mode=mode,
                     sim=sim, extra_reason=f"prop {player_name_by_id.get(pid,pid)} edge_z={pinfo['edge_z']:.2f} sim_mean={pinfo['sim_mean']:.1f} line={pinfo['line']}")
    # daily parlay candidate (9-of-10 legs) — PRICED at the joint simulated
    # probability (shared pace factor = measured rho) with the naive
    # independence product printed beside it; never withheld. Bet only via
    # a gated Kalshi parlay market when one exists and passes the gates.
    legs = nine_legs
    subset = sim.get("parlay_subset") or {}
    if legs:
        append_entry(conn, "parlay_candidate",
                     {"game_id": game["game_id"], "legs": legs,
                      "measured_prob": subset.get("measured_prob"),
                      "naive_prob": subset.get("naive_prob"),
                      "rho_note": subset.get("rho_note", "measured from shared pace-factor simulation"),
                      "note": "9-of-10 hit-rate legs; joint (measured-rho) price vs naive product; bet only via gated Kalshi parlay market when available"})
    summary.setdefault("parlay_candidates", 0)
    summary["parlay_candidates"] += 1 if legs else 0
    if legs and subset.get("measured_prob") is not None:
        summary.setdefault("parlays_priced", 0)
        summary["parlays_priced"] += 1


def _num(s):
    try:
        return float(str(s).rsplit("_", 1)[-1])
    except Exception:
        return 0.0


def _emit_signal(conn, cfg, *, game, ticker, strategy_id, side, p_final, market_p, price,
                 disagreement, luck_z, n_sims, mc_stderr, injury_swing, relied_out,
                 spread, open_interest, freshness, provenance_ok, kalshi_client,
                 summary, mode, sim, extra_reason=""):
    ev = ev_per_contract(p_final, price, cfg.fee_rate)
    # STANDARDIZED 1-unit confidence tiers (v2 governing rule). Units are
    # fractional (1.0/0.5/0.25/0); below the EDGE_EV gate minimum the stake
    # is forced to 0 so RISK_LIMITS sees an honest zero.
    stake = confidence_tier_units(p_final=p_final, price_usd=price,
                                  disagreement=disagreement, ev_usd=ev, cfg=cfg)
    units = float(stake["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
    exposure_after = _open_exposure(conn, cfg) + (units * cfg.unit_usd * price / cfg.bankroll_usd if units and price else 0.0)
    dup = conn.execute("SELECT 1 FROM trades WHERE client_order_id=?", 
                       (client_order_id(strategy_id, f"{ticker}|{game['game_id']}|{side}"),)).fetchone() is not None
    gates = evaluate_gates(
        cfg=cfg, freshness_hours=freshness, provenance_ok=provenance_ok, ev_usd=ev,
        disagreement=disagreement, luck_z_abs=luck_z, n_sims=n_sims, mc_stderr=mc_stderr,
        injury_swing=injury_swing, relied_player_out_unpriced=relied_out,
        spread_usd=spread, open_interest=open_interest,
        exposure_after_fraction=exposure_after, units_planned=units,
        units_used_today=_units_used_today(conn), duplicate_open_order=dup)
    dec = decision_from_gates(gates, cfg)
    reason = (dec["reason"] + f"; EV=${ev:.3f}/contract; tier={stake['tier']} {stake['reason']}; "
              f"kelly={kelly_fraction(p_final, price):.3f}. " + extra_reason +
              (f" {stake['kelly_flag']}." if stake.get("kelly_flag") else ""))
    cur = conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
                       "ev_per_contract,units,decision,decision_reason,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       (time.time(), game["game_id"], ticker, strategy_id, side, p_final, market_p,
                        price, ev, units, dec["decision"], reason, time.time()))
    sid = cur.lastrowid
    for g in gates:
        conn.execute("INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?,?)",
                     (sid, g["gate_name"], 1 if g["passed"] else 0, g["value"], g["detail"]))
    conn.commit()
    summary["signals"] += 1
    pick = {"signal_id": sid, "ticker": ticker, "game_id": game["game_id"], "strategy_id": strategy_id,
            "side": side, "price_usd": price, "model_prob": round(p_final, 4),
            "decision": dec["decision"], "gates_passed": dec["n_pass"]}
    publish_pick_hash(conn, pick)  # hashed BEFORE tip (signal created pre-game)

    if dec["decision"] != "BET":
        summary["rejections"] += 1
        return
    # --- gated demo order (demo hosts only; idempotent) ---
    contracts = contracts_for_units(units, cfg.unit_usd, price)
    if contracts <= 0:
        summary["rejections"] += 1
        return
    coid = client_order_id(strategy_id, f"{ticker}|{game['game_id']}|{side}")
    if conn.execute("SELECT 1 FROM trades WHERE client_order_id=?", (coid,)).fetchone():
        return  # duplicate prevented
    placed_at = time.time()
    order_resp, status, kalshi_oid = {}, "placed_local", None
    if mode == "live" and kalshi_client is not None:
        try:
            order_resp = kalshi_client.place_order(
                ticker=ticker, action="buy", side=side, count=contracts,
                yes_price_cents=max(1, min(99, round(price * 100))), client_order_id=coid)
            status = (order_resp.get("order") or {}).get("status", "resting")
            kalshi_oid = (order_resp.get("order") or {}).get("order_id")
        except Exception as e:
            log_limitation(conn, "kalshi", f"order failed for {ticker}: {e}",
                           "signal logged; no position taken", "retry next run; check demo balance/limits", status="open")
            summary["errors"].append(f"order {ticker}: {e}")
            return
    mkt = conn.execute("SELECT category, league FROM markets WHERE ticker=?", (ticker,)).fetchone()
    conn.execute("INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "category,league,status,entry_reason,placed_at,kalshi_order_id,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (sid, coid, ticker, side, contracts, price, units, strategy_id,
                  mkt["category"] if mkt else categorize_series(ticker, cfg),
                  mkt["league"] if mkt else game["league"], status,
                  f"gates {dec['n_pass']}/10; {reason}", placed_at, kalshi_oid,
                  "kalshi_demo" if mode == "live" else "mock_kalshi_demo"))
    conn.commit()
    append_entry(conn, "demo_order", {"ticker": ticker, "contracts": contracts, "price_usd": price,
                                      "client_order_id": coid, "kalshi_order_id": kalshi_oid})
    summary["bets"] += 1


def _seed_weather_demo(conn, seed):
    """Synthetic weather revisions + ticks so the event-study method is
    demonstrable offline. Source is labeled SEED_SYNTHETIC everywhere."""
    wd = seed.get("weather_demo") or {}
    ticker = wd.get("ticker")
    if not ticker:
        return
    from .weather import record_revision
    base = time.time()
    conn.execute("INSERT OR IGNORE INTO weather_events(ticker,station,event_date,threshold_value,threshold_unit,source) VALUES(?,?,?,?,?,?)",
                 (ticker, wd.get("station"), "SEED", wd.get("threshold_value"), wd.get("threshold_unit"), "SEED_SYNTHETIC"))
    price = 0.40
    for rev in wd.get("revisions", []):
        ts = base + float(rev["offset_s"])
        record_revision(conn, ticker, float(rev["forecast_value"]), "SEED_SYNTHETIC", ts=ts)
        # synthetic tick path: drift toward threshold-prob after each revision
        for dt, dp in ((-60, 0.0), (60, 0.03), (600, 0.05)):
            conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) VALUES(?,?,?,?,?,?,?,?)",
                         (ticker, ts + dt, 86400 - (ts + dt - base), price, price + 0.04, price + 0.02, price + 0.02, "SEED_SYNTHETIC"))
        price = round(min(0.9, price + 0.08), 2)
    conn.commit()


def _record_price_ticks(conn, kalshi_client, summary):
    from .price_tracker import record_tick
    markets = rows(conn, "SELECT ticker,close_time,source,yes_bid,yes_ask,last_price FROM markets")
    for m in markets:
        src = "seed_synthetic" if m["source"] == "SEED_SYNTHETIC" else "kalshi_demo"
        record_tick(conn, m["ticker"], yes_bid=m["yes_bid"], yes_ask=m["yes_ask"],
                    last_price=m["last_price"], close_time=m["close_time"], source=src)
    summary["price_ticks_recorded"] = len(markets)


def _oos_evaluation(conn, cfg):
    """Build OOS predictions from settled/simulated-vs-final history."""
    preds = []
    # p_model = simulations.blended_home_win (pre-market blend of estimators
    # A+B). Using signals.model_prob here would be circular: it is already
    # the market-anchored final prob, so "model vs market" log-loss would
    # partly compare the market to itself (fixed session sh76c8e7e5).
    for s in rows(conn, """SELECT sim.blended_home_win AS p_model, sim.market_home_win AS p_market,
                                  g.home_score, g.away_score
                            FROM simulations sim JOIN games g ON g.game_id=sim.game_id
                            WHERE g.status='final' AND g.verified=1
                              AND sim.blended_home_win IS NOT NULL AND sim.market_home_win IS NOT NULL"""):
        y = 1 if s["home_score"] > s["away_score"] else 0
        preds.append({"p_model": s["p_model"], "p_market": s["p_market"], "y": y})
    return evaluate_predictions(preds)


def _client_from_env(summary, conn):
    import os
    from .kalshi_client import KalshiClient, KalshiError
    summary.setdefault("errors", [])  # auth-check summary had no 'errors' key -> KeyError crash
    key_id, pem = os.environ.get("KALSHI_KEY_ID"), os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        msg = "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (expected as GitHub Actions secrets); live trading skipped"
        summary["errors"].append(msg)
        log_limitation(conn, "kalshi", msg, "live mode cannot authenticate",
                       "set repo secrets; see auth-check workflow", status="open")
        return None
    try:
        return KalshiClient(key_id=key_id, private_key_pem=pem)
    except Exception as e:
        summary["errors"].append(f"Kalshi client init failed: {e}")
        log_limitation(conn, "kalshi", f"client init failed: {e}", "live mode disabled this run",
                       "verify Ed25519/RSA/ECDSA PEM format in secret", status="open")
        return None


def _auth_check(conn, cfg, kalshi_client=None) -> dict:
    """READ-ONLY authentication check. Never places orders."""
    summary = {"mode": "auth-check", "ts": time.time(), "errors": []}
    client = kalshi_client or _client_from_env(summary, conn)
    if client is None:
        summary["authenticated"] = False
        summary["errors"] = summary.get("errors", [])
        conn.close()
        return summary
    try:
        st = client.exchange_status()
        bal = client.get_balance()
        summary.update({"authenticated": True, "exchange_status": st, "balance": bal})
        append_entry(conn, "auth_check", {"ok": True})
    except Exception as e:
        summary.update({"authenticated": False, "error": str(e)})
        log_limitation(conn, "kalshi", f"auth check failed: {e}",
                       "credentials or network unavailable; trading skipped, research continues",
                       "check secrets + demo host reachability from Actions", status="open")
    conn.close()
    return summary


def _ingest_kalshi_markets(conn, cfg, client, summary) -> int:
    """Fetch open Kalshi DEMO markets (all categories) into markets table.

    Delegates to kalshi_markets.ingest_kalshi_markets — the single canonical
    ingest path (dollar-string fields, cursor paging, linkage-preserving
    upsert). The previous duplicate implementation used a lossy
    cents heuristic (``v/100 if v>1``) and is removed (session sh98297a21)."""
    from .kalshi_markets import ingest_kalshi_markets
    return ingest_kalshi_markets(conn, client, cfg, summary)


def _live_ingest(conn, cfg, kalshi_client, summary) -> bool:
    """Best-effort live ingest: Kalshi DEMO markets + PARSED official NBA
    stats (three team pages + players + scoreboard). Returns True only if
    official team rows were parsed and stored this run (provenance). A
    Kalshi auth failure no longer aborts sports ingest — research continues
    and the failure is logged (per project spec)."""
    client = kalshi_client or _client_from_env(summary, conn)
    summary["_live_client"] = client
    kalshi_ok = False
    if client is not None:
        try:
            client.get_balance()  # auth first, read-only
            summary["kalshi_authenticated"] = True
            kalshi_ok = True
        except Exception as e:
            summary["errors"].append(f"Kalshi auth failed: {e}")
            log_limitation(conn, "kalshi", f"live auth failed: {e}", "market ingest skipped; sports ingest continues",
                           "verify secrets; demo hosts reachable only from Actions egress", status="open")
            # Do NOT return: per project spec a failed connection must not stop
            # other meaningful work — official sports ingest below still runs.
            # (The previous `return False` here aborted official ingest too,
            # so a Kalshi auth failure also destroyed provenance for that cycle.
            # Same fix landed independently in sh98297a21 and sh3b07645c.)
    if client is not None:  # real DEMO markets + prices (public endpoint, paged)
        from .kalshi_markets import ingest_kalshi_markets, ingest_resolutions
        ingest_kalshi_markets(conn, client, cfg, summary)
        try:
            ingest_resolutions(conn, client, cfg, summary)
        except Exception as e:
            summary["errors"].append(f"resolution sweep: {e}")
    official_ok = False
    try:
        from .sports_data import fetch_official_nba, link_markets_to_games
        res = fetch_official_nba(conn)
        summary["official_nba"] = res
        official_ok = bool(res.get("ok"))
        if res.get("errors"):
            log_limitation(conn, "sports_data", f"partial official ingest errors: {res['errors']}",
                           "affected feeds stale this cycle; parsed rows still provenance-valid",
                           "check stats.nba.com endpoint responses in Actions logs", status="open")
        summary["markets_linked_to_games"] = link_markets_to_games(conn)
    except Exception as e:
        log_limitation(conn, "sports_data", f"official NBA ingest failed: {e}",
                       "provenance gate will fail; projections only",
                       "retry from Actions; check stats.nba.com blocking/headers", status="open")
        summary["errors"].append(f"official NBA ingest: {e}")
    # Injury report blob (best-effort): store the official page/PDF payload
    # verbatim with timestamp; parsed row diffs use diff_injuries().
    try:
        from .sports_data import OFFICIAL_SOURCES, fetch_bytes, store_injury_report
        blob = fetch_bytes(OFFICIAL_SOURCES["nba_injuries_pdf"])
        stored = store_injury_report(blob, OFFICIAL_SOURCES["nba_injuries_pdf"], conn, league="NBA")
        summary["injury_report_stored"] = stored["path"]
    except Exception as e:
        log_limitation(conn, "injuries", f"official injury report fetch failed: {e}",
                       "injury freshness relies on last stored report",
                       "retry next cycle from Actions egress", status="open")
    # Seed fallback ONLY when no real team rows exist at all. Previously any
    # official failure seeded fictional rows that shadowed real fallback rows
    # (session sh0672a977): ESPN Tier-B rows are real measurements and must
    # take precedence over seed fiction for projections (provenance still
    # fails -> no bets, which is correct).
    have_rows = conn.execute("SELECT 1 FROM team_stats LIMIT 1").fetchone() is not None
    if not official_ok and not have_rows:
        # fall back to seed for computation continuity, clearly non-provenance
        seed = load_seed_slate(ROOT / "data" / "seed_slate.json")
        seed_into_db(conn, seed)
    return official_ok

def main():
    ap = argparse.ArgumentParser(description="SaveHumanity pipeline (Kalshi DEMO only)")
    ap.add_argument("--mode", choices=["seed", "mock", "live", "auth-check", "collect"], default="seed")
    ap.add_argument("--db", default=None)
    ap.add_argument("--artifact-root", default=None,
                    help="reports/docs/registry output root (default: repo root; tests use tmp)")
    args = ap.parse_args()
    cfg = Config.from_env()
    result = run_pipeline(mode=args.mode, db_path=args.db, cfg=cfg, artifact_root=args.artifact_root)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
