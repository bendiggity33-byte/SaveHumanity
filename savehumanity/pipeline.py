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
  official    read-only official-source refresh (NBA schedule/team stats/
              injuries -> canonical DB). No orders; exits non-zero when
              official provenance is unavailable.

Every run: freeze/verify pre-registrations -> ingest -> simulate ->
10-gate evaluation per signal -> (live+pass) demo order -> price ticks ->
>= $0.10 move detection -> settle verified finals -> regenerate reports
and the dashboard (projection and bet surfaces kept strictly separate).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .config import Config, categorize_series
from .db import (connect, log_limitation, rows)
from .estimators import (estimator_a, estimator_c_winpct_logit,
                          luck_zscore, rest_profile, three_way_disagreement)
from .ledger import append_entry, publish_pick_hash, verify_chain
from .market_slate import SLATE_SOURCE
from .simulation import blend_with_market, derived_seed, simulate_game
from .staking import (client_order_id, confidence_tier_units,
                      ev_per_contract, kelly_fraction, order_plan)
from .sports_data import load_arena_coords, load_seed_slate, seed_into_db, arena_travel_miles
from .sports_coverage import position_block_reason
from .strategies import evaluate_predictions, freeze_all, suggest_strategy_changes
from .validation import (align_moneyline, current_injury_rows, decision_from_gates,
                         evaluate_gates, game_provenance, input_freshness,
                         injury_rows_for_game, market_age_hours, market_provenance, prop_side)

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
        for r in conn.execute("SELECT player,status FROM injuries WHERE team=? ORDER BY retrieved_at DESC, id DESC", (t,)).fetchall():
            # Rows are newest-first; setdefault prevents an older revision from
            # overwriting the current status later in the loop.
            m.setdefault(r["player"], r["status"])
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
    from .db import OPEN_TRADE_STATUSES as _OPEN, open_status_sql as _sql
    r = conn.execute("SELECT COALESCE(SUM(contracts*price_usd),0) s FROM trades "
                     "WHERE " + _sql(), _OPEN).fetchone()
    return (r["s"] or 0.0) / cfg.bankroll_usd if cfg.bankroll_usd else 0.0


def _units_used_today(conn):
    r = conn.execute("SELECT COALESCE(SUM(units),0) u FROM trades WHERE date(placed_at,'unixepoch')=date('now')").fetchone()
    return float(r["u"] or 0)  # standardized tiers stake fractional units


def run_pipeline(mode: str = "seed", db_path: str | Path | None = None,
                 cfg: Config | None = None, kalshi_client=None,
                 artifact_root: str | Path | None = None,
                 tickers: list[str] | None = None) -> dict:
    """artifact_root: where reports/, docs/ and file_registry.json are
    written (default: repo ROOT, the live/Actions behavior). Tests MUST pass
    a tmp dir here: previously a seed run against a tmp DB still rewrote the
    tracked reports/docs/registry in-tree, dirtying `git status` after every
    pytest run and manufacturing merge conflicts between parallel agents
    (limitation S7, 2026-12-25). Input fixtures (seed slate, arena coords)
    are always read from the repo ROOT regardless."""
    cfg = cfg or Config.from_env()
    if tickers is not None:
        tickers = [str(t).strip() for t in tickers if str(t or "").strip()]
        if not tickers:
            raise ValueError("--tickers was supplied but contains no non-blank ticker")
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
    elif mode == "official":
        return _official_refresh(conn, cfg, summary, artifact_root=artifact_root)
    elif mode == "collect":
        return _collect(conn, cfg, kalshi_client, summary, artifact_root=artifact_root,
                        tickers=tickers)
    elif mode == "live":
        ok = _live_ingest(conn, cfg, kalshi_client, summary)
        summary["provenance_ok"] = ok
        if kalshi_client is None:
            # _live_ingest already attempted environment authentication.  Do
            # not retry it (or mistake a failed auth for a usable client).
            kalshi_client = (summary.pop("_live_client", None)
                             if "_live_client" in summary
                             else _client_from_env(summary, conn))
        else:
            summary.pop("_live_client", None)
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
    # The market-derived slate (source kalshi_demo_event_ticker) is handled by
    # savehumanity.market_slate below: its rows carry no official schedule, so
    # feeding them through the sports profile would score them against gates
    # (LUCK_BAND, INJURY_RISK) whose inputs they provably do not have.
    games = rows(conn, "SELECT * FROM games WHERE status='scheduled' "
                       "AND source!=? ORDER BY date, tip_time", (SLATE_SOURCE,))
    for game in games:
        try:
            _process_game(conn, cfg, game, coords, model_ll, market_ll,
                          freshness, provenance_ok, kalshi_client, summary, mode)
        except Exception as e:
            summary["errors"].append(f"{game['game_id']}: {e}")
            log_limitation(conn, "pipeline", f"game {game['game_id']} failed: {e}",
                           "signal skipped this run", "see traceback in run summary", status="open")

    # 3b) market-derived slate: real demo events the cycle already ingested.
    # Own ten-gate profile (validation.evaluate_market_gates), own frozen
    # strategy id, priced on the executable ask.
    if mode in ("live", "mock"):
        try:
            from .market_slate import evaluate_market_slate
            evaluate_market_slate(conn, cfg, kalshi_client=kalshi_client, mode=mode,
                                  summary=summary, model_ll=model_ll, market_ll=market_ll)
        except Exception as e:  # noqa: BLE001 - the slate must never break the sports cycle
            summary["errors"].append(f"market_slate: {e}")
            log_limitation(conn, "market_slate", f"slate evaluation failed: {e}",
                           "no market-slate signals this run",
                           "check team_abbreviations capture and demo batch hashes", status="open")

    # 4) price ticks + sharp-move detection (news links best-effort)
    _record_price_ticks(conn, kalshi_client, summary)
    from .price_tracker import detect_moves, google_news_rss
    try:
        move_diag: dict = {}
        moves = detect_moves(conn, threshold_usd=cfg.move_alert_usd,
                             news_fetcher=(lambda t: google_news_rss(t)) if mode == "live" else None,
                             diag=move_diag)
        summary["price_moves_flagged"] = len(moves)
        summary["price_move_scan"] = move_diag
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

    # 5) settle ONLY verified finals (official-final path, unchanged)
    from .settlement import settle_ready_trades
    settled = settle_ready_trades(conn) if chain["ok"] else []
    summary["settled"] = len(settled)

    # 5b) Exchange-resolution settlement (session sh_4b843912): plan from
    # Kalshi's own settled-market results; APPLY only when the owner policy
    # flag Config.settle_from_kalshi_resolutions is on (default OFF) and the
    # ledger chain verifies. Dry-run plans are always reported in summary.
    try:
        from .resolution_settlement import settle_from_resolutions
        _apply_res = bool(cfg.settle_from_kalshi_resolutions and chain["ok"])
        _res = settle_from_resolutions(conn, dry_run=not _apply_res)
        summary["resolution_settlement"] = {
            "dry_run": _res["dry_run"],
            "planned": sum(1 for x in _res["planned"] if x["action"] == "SETTLE"),
            "skipped_unsent": sum(1 for x in _res["planned"] if x["action"] == "SKIP_UNSENT"),
            "settled": len(_res["settled"])}
    except Exception as e:
        summary["errors"].append(f"resolution settlement: {e}")
        log_limitation(conn, "settlement", f"resolution settlement planner failed: {e}",
                       "open trades remain open; official-final path unaffected",
                       "see traceback in run summary", status="open")

    # 6) suggestions from OOS performance
    suggest_strategy_changes(conn, eval_state)

    # Bankroll carries REALIZED demo PnL only: synthetic fixtures excluded
    # (#108 residual, shaff3a749) — same rule as reports/dashboard.
    from .reports import is_synthetic_trade as _is_synth_trade
    _snap_rows = conn.execute(
        "SELECT ticker, source, pnl_usd FROM trades WHERE status='settled'").fetchall()
    snap = {"s": sum((r["pnl_usd"] or 0.0) for r in _snap_rows
                     if not _is_synth_trade(dict(r)))}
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
    # The ledger entry mutates data/savehumanity.db, so it MUST be sealed
    # BEFORE the registry is hashed — otherwise the committed registry is
    # stale the instant a run finishes and the integrity test fails for every
    # agent that regenerates artifacts (seen 2026-12-25: 724 vs 826 files).
    append_entry(conn, "pipeline_run", {"mode": mode, "signals": summary["signals"],
                                        "bets": summary["bets"], "settled": summary["settled"]})
    conn.commit()

    # 8) simple ROI ranking (session arena/214a4f89). Runs AFTER the ledger is
    #    sealed so the published DB hash matches the sealed file, and BEFORE the
    #    registry is hashed so the new artefacts are registered. Read-only on
    #    the DB; a failure is logged and never breaks a cycle.
    try:
        from .signal_roi import build as _roi_build, write_outputs as _roi_write
        _roi_payload = _roi_build(db_path, None, sources=("resolutions",))
        _roi_out = _roi_write(
            _roi_payload,
            artifact_root / "data" / "roi" / "signal_roi_latest.json",
            artifact_root / "reports" / "SIGNAL_ROI_RANKING.md",
            artifact_root / "data" / "roi" / "signal_roi_history.jsonl",
            artifact_root / "reports" / "ROI_BOTTOM_LINE.md")
        summary["roi_ranking"] = {
            "resolved": _roi_payload["totals"]["resolved"],
            "pending": _roi_payload["totals"]["pending"],
            "roi": _roi_payload["totals"]["roi"],
            "result_fingerprint": _roi_payload["reproduce"]["result_fingerprint"],
            **{k: v for k, v in _roi_out.items() if k != "history_appended"},
        }
    except Exception as e:  # pragma: no cover - defensive, logged not raised
        summary.setdefault("errors", []).append(f"roi ranking: {e}")
        log_limitation(conn, "roi_ranking",
                       f"simple ROI ranking step failed: {e}",
                       "reports/SIGNAL_ROI_RANKING.md stale for this cycle",
                       "run python3 -m savehumanity.signal_roi manually", status="open")
        conn.commit()

    # 8b) Authoritative research dashboard (arena/0b42067a): ONE pipeline
    #     reporting actual demo ROI (net fees, fill evidence), counterfactual
    #     signal ROI, model-implied backtest ROI, independent-vs-market
    #     calibration with event-clustered CIs, the realized gate tournament
    #     and per-category data coverage. Read-only; failure is logged and
    #     never breaks a cycle (same contract as the ROI step above).
    try:
        from .authoritative_report import build as _auth_build, write_outputs as _auth_write
        _auth_payload = _auth_build(db_path)
        _auth_out = _auth_write(
            _auth_payload,
            artifact_root / "reports" / "AUTHORITATIVE_RESEARCH_DASHBOARD.md",
            artifact_root / "data" / "research" / "authoritative_latest.json")
        _cf = _auth_payload["counterfactual_signal_roi"]["totals"]
        summary["authoritative_report"] = {
            "resolved_signals": _cf.get("resolved"),
            "unique_events": _cf.get("n_unique_events"),
            "counterfactual_roi": _cf.get("roi"),
            "actual_demo_net_pnl_usd": _auth_payload["actual_demo_account"]["actual_demo"]["net_pnl_usd"],
            **{k: v for k, v in _auth_out.items() if k.startswith("sha256")},
        }
    except Exception as e:  # pragma: no cover - defensive, logged not raised
        summary.setdefault("errors", []).append(f"authoritative report: {e}")
        log_limitation(conn, "authoritative_report",
                       f"authoritative dashboard step failed: {e}",
                       "reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md stale for this cycle",
                       "run python3 -m savehumanity.authoritative_report manually", status="open")
        conn.commit()

    from .ids import write_registry
    reg = write_registry(artifact_root)
    summary["file_registry_count"] = reg["count"]
    summary["file_registry_collisions"] = reg["collisions"]
    conn.close()
    return summary


def _official_refresh(conn, cfg, summary, artifact_root=None) -> dict:
    """Read-only official-source refresh: NBA schedule, team stats, players,
    injuries, scoreboard Tier-B and market linkage -> canonical DB.

    Canonical replacement for the legacy `savehumanity_ea3c7a92` official
    refresh workflow. Never places orders. Returns the summary with
    ``provenance_ok`` set from the official fetch; CLI exits non-zero when
    it is False so failed collection is visible instead of silent."""
    from .sports_data import fetch_official_nba, link_markets_to_games
    try:
        res = fetch_official_nba(conn)
    except Exception as e:
        summary.setdefault("errors", []).append(f"official refresh: {e}")
        log_limitation(conn, "sports_data", f"official refresh failed: {e}",
                       "official provenance unavailable this run",
                       "check stats.nba.com / ESPN reachability from Actions", status="open")
        res = {"ok": False, "errors": [str(e)]}
    summary["official_nba"] = res
    summary["provenance_ok"] = bool(res.get("ok"))
    summary["freshness_hours"] = _freshness_hours(conn)
    try:
        summary["markets_linked_to_games"] = link_markets_to_games(conn)
    except Exception as e:
        summary.setdefault("errors", []).append(f"market linkage: {e}")
    append_entry(conn, "official_refresh",
                 {"ok": summary["provenance_ok"], "errors": summary.get("errors", []),
                  "freshness_hours": summary.get("freshness_hours")})
    from .ids import write_registry
    write_registry(Path(artifact_root) if artifact_root else ROOT)
    conn.close()
    return summary


def _collect(conn, cfg, kalshi_client, summary, artifact_root=None,
             tickers: list[str] | None = None) -> dict:
    """Lightweight poller: Kalshi DEMO markets -> price_ticks -> >=$0.10
    move detection with news links. No simulations, no orders. Designed for
    the */15 GitHub Actions schedule; the daily refresh does full modeling.
    Auth is read-only first (balance); failures are logged and ticking
    continues from last-known markets.

    ``tickers`` (canonical live-tracker mode): poll ONLY those explicit
    DEMO tickers (one GET per ticker, failure-isolated) instead of the full
    paged listing. An empty list is refused loudly with no API calls."""
    client = kalshi_client or _client_from_env(summary, conn)
    fetched = 0
    if client is not None:
        from .kalshi_markets import ingest_kalshi_markets, ingest_tracked_markets
        if tickers is not None:
            fetched = ingest_tracked_markets(conn, client, cfg, tickers, summary)
        else:
            fetched = ingest_kalshi_markets(conn, client, cfg, summary)
    _record_price_ticks(conn, client, summary)
    from .price_tracker import detect_moves, google_news_rss
    try:
        move_diag: dict = {}
        moves = detect_moves(conn, threshold_usd=cfg.move_alert_usd,
                             news_fetcher=lambda t: google_news_rss(t), diag=move_diag)
        summary["price_moves_flagged"] = len(moves)
        summary["price_move_scan"] = move_diag
    except Exception as e:
        summary["errors"].append(f"move detection: {e}")
    # DB-size guard (session sh20e0bddf): duplicate-tick compaction + prune +
    # VACUUM keeps data/savehumanity.db under GitHub's 100MiB committed-file
    # limit (at 99.76MiB every artifact push was rejected). Self-healing here
    # so scheduled cycles recover without operator action.
    try:
        from .price_tracker import maybe_compact_db
        _db_file = conn.execute("PRAGMA database_list").fetchone()[2]
        summary["db_compaction"] = maybe_compact_db(conn, _db_file)
    except Exception as e:
        summary["errors"].append(f"db compaction: {e}")
    append_entry(conn, "collect_run", {"fetched": fetched, "errors": summary["errors"],
                                       "db_compaction": summary.get("db_compaction")})
    from .ids import write_registry
    write_registry(Path(artifact_root) if artifact_root else ROOT)
    conn.close()
    return summary


def _process_game(conn, cfg, game, coords, model_ll, market_ll, freshness,
                  provenance_ok, kalshi_client, summary, mode):
    league = game["league"]
    home_stats = _team_stats(conn, league, game["home_team"])
    away_stats = _team_stats(conn, league, game["away_team"])
    home_players = _players(conn, league, game["home_team"])
    away_players = _players(conn, league, game["away_team"])
    injury_rows = injury_rows_for_game(conn, game)
    game_ok, game_reasons = game_provenance(
        conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    game_provenance_ok = bool(provenance_ok and game_ok)
    game_freshness = input_freshness(
        conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    if not game_ok:
        # Keep generating clearly labelled projections/rejections for research,
        # but never let a global live flag authorize an order for this game.
        log_limitation(
            conn, "pipeline", f"game {game['game_id']} provenance: {'; '.join(game_reasons)}",
            "projection/rejection only; no demo order for this game",
            "refresh the missing official inputs before execution", status="open")
        summary["provenance_rejections"] = summary.get("provenance_rejections", 0) + 1
    if not home_stats or not away_stats:
        summary["errors"].append(f"{game['game_id']}: missing team stats")
        return
    hwr = _home_win_rate(conn, league)
    est_a = estimator_a(home_stats, away_stats, league, hwr)
    # Only rows belonging to this game and league are used for its injury map.
    # Missing rows remain unknown; they are not silently interpreted as healthy.
    injuries = {row["player"]: row["status"] for row in current_injury_rows(injury_rows)}
    home_rest = rest_profile(_schedule_dates(conn, league, game["home_team"]), game["date"])
    away_rest = rest_profile(_schedule_dates(conn, league, game["away_team"]), game["date"])
    home_travel = arena_travel_miles(game["home_team"], game["away_team"], coords) if home_rest["days_rest"] <= 1 else 0.0
    away_travel = arena_travel_miles(game["away_team"], game["home_team"], coords) if away_rest["days_rest"] <= 1 else 0.0

    prop_markets = rows(conn, "SELECT * FROM markets WHERE game_id=? AND market_kind='player_prop' ORDER BY ticker",
                        (game["game_id"],))
    prop_lines = []
    prop_side_by_ticker = {}
    player_name_by_id = {}
    pmap = {p["player_id"]: p for p in home_players + away_players}
    for pm in prop_markets:
        pid = pm.get("side_team")  # seed convention: side_team holds player_id for props
        if pid not in pmap or pm.get("line") is None:
            continue
        side = prop_side(pm)
        # The synthetic seed has an explicit legacy OVER convention.  It is
        # still provenance-failing and can never authorize a live order.
        if side is None and pm.get("source") == "SEED_SYNTHETIC":
            side = "over"
        prop_side_by_ticker[pm["ticker"]] = side
        if side is None:
            continue
        prop_lines.append({"player_id": pid, "line": pm["line"], "side": side})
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
        # Priority 4: per-event derived seed (independent MC stream per game,
        # fully reproducible from cfg.rng_seed + event identity; never one
        # shared stream replayed for every game in the slate).
        n_sims=cfg.n_simulations,
        seed=derived_seed(cfg.rng_seed, league, game["game_id"]),
        pace_sd=cfg.pace_sd,
        prop_lines=prop_lines, parlay_leg_ids=parlay_leg_ids)

    # Select a moneyline without ever treating an away-YES price as P(home).
    # Prefer an explicitly identified home-YES row.  For an away-YES row, use
    # the branch's 1-p conversion only when its demo batch is verified or its
    # title explicitly names the away team.  A bare, unverified away side is
    # skipped rather than guessed; this retains both sides' safety intent.
    _ml_candidates = []
    for row in conn.execute(
            "SELECT * FROM markets WHERE game_id=? AND market_kind='moneyline' ORDER BY ticker",
            (game["game_id"],)).fetchall():
        row = dict(row)
        side = align_moneyline(game, row)
        market_ok, reasons = market_provenance(conn, row)
        if row.get("game_id") != game["game_id"]:
            market_ok = False
            reasons.append("moneyline is linked to a different game")
        if side is None:
            market_ok = False
            reasons.append("YES side is ambiguous; refusing to guess home/away semantics")
        title = (row.get("title") or "").lower()
        _ml_candidates.append({
            "row": row, "side": side, "ok": market_ok, "reasons": reasons,
            "explicit_away_title": game["away_team"].lower() in title,
        })

    home_candidate = next((c for c in _ml_candidates
                           if c["side"] == game["home_team"]), None)
    away_candidate = next((c for c in _ml_candidates
                           if c["side"] == game["away_team"]
                           and (c["ok"] or c["explicit_away_title"])), None)
    if home_candidate is not None:
        selected = home_candidate
    elif away_candidate is not None:
        selected = away_candidate
    elif _ml_candidates and all(c["side"] == game["away_team"] for c in _ml_candidates):
        selected = None
        summary["moneyline_away_only_skipped"] = summary.get("moneyline_away_only_skipped", 0) + 1
    elif _ml_candidates:
        # Keep an ambiguous/legacy row visible as a rejection, but never use
        # it to invent a YES side or authorize execution.
        selected = _ml_candidates[0]
    else:
        selected = None

    if selected is None:
        moneyline = None
        moneyline_team = None
        moneyline_market_ok = False
        moneyline_reasons = ["moneyline market is missing or skipped"]
    else:
        moneyline = selected["row"]
        moneyline_team = selected["side"]
        moneyline_market_ok = selected["ok"]
        moneyline_reasons = selected["reasons"]
    market_p = None
    price = None
    if moneyline and moneyline_team:
        # Dead-book guard (sh_4b843912): a stored $0.50/$0.00 mid from an
        # empty book must never become the market probability.
        from .price_tracker import usable_yes_price as _uyp
        price = _uyp(moneyline["yes_bid"], moneyline["yes_ask"],
                     moneyline["yes_mid"], moneyline["last_price"])[0]
        if price is not None:
            price = float(price)
            market_p = price
    is_home_market = (moneyline_team == game["home_team"]) if moneyline_team else None
    # The simulator estimates HOME win probability.  Convert an away YES
    # market to the home scale before blending, then convert the final model
    # probability back to the market's actual YES side.
    home_market_p = None
    if market_p is not None:
        home_market_p = market_p if is_home_market else 1.0 - market_p
    blended_model = 0.5 * (sim["estimator_a_home_win"] + sim["estimator_b_home_win"])
    blend = blend_with_market(blended_model, home_market_p, model_ll, market_ll)
    if moneyline_team is None or is_home_market:
        final_prob = blend["final_prob"]
    else:
        final_prob = 1.0 - blend["final_prob"]

    # Estimator C (winpct-logit) logged for calibration research only; the
    # emitting A/B blend above is unchanged (sh_4b843912). three-way
    # disagreement goes to notes; legacy disagreement column keeps |A-B|.
    est_c = estimator_c_winpct_logit(home_stats, away_stats, league, hwr)
    dis3 = three_way_disagreement(sim["estimator_a_home_win"], sim["estimator_b_home_win"],
                                  est_c["home_win_prob"])
    # Idempotency (sh292edc48, Issue #275; merged round 2 by sh_4b843912):
    # deterministic reruns used to insert bit-identical simulation rows every
    # cycle (48 redundant rows / 4 games in the canonical DB). Skip exact
    # numeric re-insertions only (estimator_c is deterministic given inputs).
    _sim_dup = conn.execute(
        "SELECT 1 FROM simulations WHERE game_id=? AND n_sims=? "
        "AND abs(estimator_a_home_win-?)<1e-12 AND abs(estimator_b_home_win-?)<1e-12 "
        "AND abs(disagreement-?)<1e-12 AND abs(final_home_win-?)<1e-12 LIMIT 1",
        (game["game_id"], sim["n_sims"], sim["estimator_a_home_win"],
         sim["estimator_b_home_win"], sim["disagreement"], blend["final_prob"])).fetchone()
    if _sim_dup is not None:
        summary["duplicate_simulations_skipped"] = summary.get("duplicate_simulations_skipped", 0) + 1
    elif "independent_model_home_win" not in {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}:
        conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,estimator_c_home_win,disagreement,"
                 "blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                 (game["game_id"], time.time(), sim["estimator_a_home_win"], sim["estimator_b_home_win"],
                  est_c["home_win_prob"],
                  sim["disagreement"], blended_model, home_market_p, blend["final_prob"], sim["n_sims"],
                  sim["injury_swing_home_win"], json.dumps({
                      "weights": blend["weights"], "hca_pinned": est_a["hca_points_pinned"],
                      "estimator_c": est_c, "disagreement_3way": dis3,
                      "game_provenance_ok": game_provenance_ok,
                      "game_provenance_reasons": game_reasons,
                      "moneyline_yes_team": moneyline_team,
                       "injury_flow": sim.get("injury_flow"),
                       "parlay_subset": sim.get("parlay_subset")})))
    else:
        # v2 explicit bases: independent_model_home_win = pre-market A+B
        # blend (= blended_home_win legacy alias); market_anchored_home_win
        # = final_home_win legacy alias (contains the market by design).
        conn.execute("INSERT INTO simulations(game_id,ts,estimator_a_home_win,estimator_b_home_win,estimator_c_home_win,disagreement,"
                 "blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes,"
                 "independent_model_home_win,market_anchored_home_win) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (game["game_id"], time.time(), sim["estimator_a_home_win"], sim["estimator_b_home_win"],
                  est_c["home_win_prob"],
                  sim["disagreement"], blended_model, home_market_p, blend["final_prob"], sim["n_sims"],
                  sim["injury_swing_home_win"], json.dumps({
                      "weights": blend["weights"], "hca_pinned": est_a["hca_points_pinned"],
                      "estimator_c": est_c, "disagreement_3way": dis3,
                      "game_provenance_ok": game_provenance_ok,
                      "game_provenance_reasons": game_reasons,
                      "moneyline_yes_team": moneyline_team,
                       "injury_flow": sim.get("injury_flow"),
                       "parlay_subset": sim.get("parlay_subset")}),
                  blended_model, blend["final_prob"]))
    conn.commit()

    z_home = abs(luck_zscore(home_stats, league))
    z_away = abs(luck_zscore(away_stats, league))
    relied_z = max(z_home, z_away)
    relied_out = any(injuries.get(p["name"], "").upper() == "OUT" and
                     float(p.get("minutes_share") or 0) >= 0.28
                     for p in home_players + away_players)

    if moneyline and moneyline_team and price is not None and 0.0 < price < 1.0:
        moneyline_freshness = dict(game_freshness)
        moneyline_freshness["market"] = market_age_hours(moneyline)
        _emit_signal(
            conn, cfg, game=game, ticker=moneyline["ticker"],
            strategy_id="SH-STRAT-001-fullgame-dual-estimator-v2", side="yes",
            p_final=final_prob, market_p=market_p, price=float(price),
            # Side-scale independent probabilities (arena/0b42067a): YES-team
            # scale, converted from home scale when the market is away-YES.
            independent_prob=(blended_model if is_home_market else 1.0 - blended_model),
            estimator_a_prob=(sim["estimator_a_home_win"] if is_home_market else 1.0 - sim["estimator_a_home_win"]),
            estimator_b_prob=(sim["estimator_b_home_win"] if is_home_market else 1.0 - sim["estimator_b_home_win"]),
            estimator_c_prob=(est_c["home_win_prob"] if is_home_market else 1.0 - est_c["home_win_prob"]),
            probability_basis="market_anchored_blend",
            disagreement=sim["disagreement"], luck_z=relied_z, n_sims=sim["n_sims"],
            mc_stderr=sim["mc_stderr"], injury_swing=sim["injury_swing_home_win"],
            relied_out=relied_out,
            spread=(moneyline["yes_ask"] - moneyline["yes_bid"])
                   if moneyline["yes_ask"] is not None and moneyline["yes_bid"] is not None else None,
            open_interest=moneyline["open_interest"], freshness=moneyline_freshness,
            provenance_ok=bool(game_provenance_ok and moneyline_market_ok),
            kalshi_client=kalshi_client, summary=summary, mode=mode, sim=sim,
            extra_reason=(f"moneyline YES={moneyline_team}; "
                          + ("; ".join(moneyline_reasons) if moneyline_reasons else "side verified")))
    elif moneyline:
        summary["rejections"] += 1
        log_limitation(
            conn, "pipeline", f"game {game['game_id']} moneyline rejected: {'; '.join(moneyline_reasons)}",
            "no signal/order emitted for ambiguous or unpriced market",
            "verify market title, side, price and demo payload", status="open")
    # player props
    for pm in prop_markets:
        pid = pm.get("side_team")
        side = prop_side_by_ticker.get(pm["ticker"])
        if side is None:
            summary["rejections"] += 1
            log_limitation(
                conn, "pipeline", f"game {game['game_id']} prop {pm['ticker']} rejected: ambiguous OVER/UNDER side",
                "projection only; no order emitted", "verify the official market title and player linkage", status="open")
            continue
        pinfo = sim["props"].get(pid)
        if not pinfo:
            continue
        from .price_tracker import usable_yes_price as _uyp2
        p_price = _uyp2(pm["yes_bid"], pm["yes_ask"], pm["yes_mid"], pm["last_price"])[0]
        try:
            p_price = float(p_price) if p_price is not None else None
        except (TypeError, ValueError):
            p_price = None
        if p_price is None or not 0.0 < p_price < 1.0:
            summary["rejections"] += 1
            continue
        market_ok, market_reasons = market_provenance(conn, pm)
        if pm.get("game_id") != game["game_id"]:
            market_ok = False
            market_reasons.append("prop is linked to a different game")
        prop_freshness = dict(game_freshness)
        prop_freshness["market"] = market_age_hours(pm)
        _emit_signal(
            conn, cfg, game=game, ticker=pm["ticker"], strategy_id="SH-STRAT-002-player-prop-edge-z-v2",
            side="yes", p_final=pinfo["prob"], market_p=float(p_price), price=float(p_price),
            # Prop probabilities come straight from the simulation: they ARE
            # the independent model probability (no market blend is applied).
            independent_prob=pinfo["prob"],
            probability_basis="independent_simulation",
            disagreement=sim["disagreement"], luck_z=relied_z, n_sims=sim["n_sims"],
            mc_stderr=sim["mc_stderr"], injury_swing=sim["injury_swing_home_win"],
            relied_out=relied_out,
            spread=(pm["yes_ask"] - pm["yes_bid"])
                   if pm["yes_ask"] is not None and pm["yes_bid"] is not None else None,
            open_interest=pm["open_interest"], freshness=prop_freshness,
            provenance_ok=bool(game_provenance_ok and market_ok),
            kalshi_client=kalshi_client, summary=summary, mode=mode, sim=sim,
            extra_reason=(f"prop {player_name_by_id.get(pid, pid)} side={side} "
                          f"edge_z={pinfo['edge_z']:.2f} sim_mean={pinfo['sim_mean']:.1f} "
                          f"line={pinfo['line']}; " + ("; ".join(market_reasons) if market_reasons else "side verified")))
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
                 summary, mode, sim, extra_reason="",
                 independent_prob=None, estimator_a_prob=None, estimator_b_prob=None,
                 estimator_c_prob=None, probability_basis="legacy_unknown"):
    """Emit one signal. ``p_final`` is the decision probability (stored in
    legacy ``model_prob`` for compatibility); the probability BASIS is
    stored explicitly (arena/0b42067a):

    * ``market_anchored_blend`` — p_final blends the independent model
      with the market; ``independent_prob`` (pre-market) is stored
      separately and is the only probability calibration may call the
      model prediction.
    * ``independent_simulation`` — p_final IS the independent model
      probability (player props).
    * ``legacy_unknown`` — caller did not declare a basis (old tests /
      paths); calibration must not claim independence for it.
    """
    # Idempotency (sh292edc48, Issue #275; merged round 2 by sh_4b843912):
    # identical re-emissions inside the market-SLA window (same
    # ticker/strategy/side/model/price) inflate per-signal statistics.
    # Skip them; genuine re-evaluations after the window still emit.
    _dup_sig = conn.execute(
        "SELECT id FROM signals WHERE ticker=? AND strategy_id=? AND side=? "
        "AND abs(model_prob-?)<1e-9 AND abs(price_usd-?)<1e-9 AND ts>=? ORDER BY id DESC LIMIT 1",
        (ticker, strategy_id, side, p_final, price,
         time.time() - float(getattr(cfg, "sla_market_h", 1.0)) * 3600.0)).fetchone()
    if _dup_sig is not None:
        summary["duplicate_signals_skipped"] = summary.get("duplicate_signals_skipped", 0) + 1
        return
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
    # Cross-agent / anti-hedge guard (arena/145520e3): the client_order_id
    # check above only dedupes THIS strategy+ticker+side. Any open trade on
    # the same event from any agent/path — either leg, either side — now
    # blocks a new order (RISK_LIMITS duplicate): a second order on a held
    # event could only double the thesis or hedge it, and neither is done.
    # Existing positions are never touched by this check.
    dup = dup or position_block_reason(conn, ticker, side) is not None
    # A gate-passing model is not sufficient to execute.  Require an explicit
    # mock/live mode, an available client, successful live authentication, and
    # an exact demo base URL.  Otherwise RISK_LIMITS fails closed and no local
    # or remote trade row can be created.
    execution_ready = mode in ("mock", "live") and kalshi_client is not None
    if mode == "live":
        execution_ready = execution_ready and bool(summary.get("kalshi_authenticated", True))
    if kalshi_client is not None and (mode == "live" or hasattr(kalshi_client, "base_url")):
        try:
            from .kalshi_client import _assert_demo_base_url
            _assert_demo_base_url(getattr(kalshi_client, "base_url", None))
        except Exception:
            execution_ready = False
    gates = evaluate_gates(
        cfg=cfg, freshness_hours=freshness, provenance_ok=provenance_ok, ev_usd=ev,
        disagreement=disagreement, luck_z_abs=luck_z, n_sims=n_sims, mc_stderr=mc_stderr,
        injury_swing=injury_swing, relied_player_out_unpriced=relied_out,
        spread_usd=spread, open_interest=open_interest,
        exposure_after_fraction=exposure_after, units_planned=units,
        units_used_today=_units_used_today(conn), duplicate_open_order=dup,
        execution_ready=execution_ready)
    dec = decision_from_gates(gates, cfg)
    reason = (dec["reason"] + f"; EV=${ev:.3f}/contract; tier={stake['tier']} {stake['reason']}; "
              f"kelly={kelly_fraction(p_final, price):.3f}. " + extra_reason +
              (f" {stake['kelly_flag']}." if stake.get("kelly_flag") else "") +
              f" prob_basis={probability_basis}"
              + (f" independent={independent_prob:.4f}" if independent_prob is not None else ""))
    _market_anchored = p_final if probability_basis == "market_anchored_blend" else None
    _sig_cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    if "probability_basis" in _sig_cols:
        cur = conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
                           "ev_per_contract,units,decision,decision_reason,created_at,"
                           "independent_model_prob,estimator_a_prob,estimator_b_prob,estimator_c_prob,"
                           "market_anchored_prob,probability_basis) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           (time.time(), game["game_id"], ticker, strategy_id, side, p_final, market_p,
                            price, ev, units, dec["decision"], reason, time.time(),
                            independent_prob, estimator_a_prob, estimator_b_prob, estimator_c_prob,
                            _market_anchored, probability_basis))
    else:  # pre-v2 DB without migration (defensive)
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
            "probability_basis": probability_basis,
            "independent_model_prob": round(independent_prob, 4) if independent_prob is not None else None,
            "decision": dec["decision"], "gates_passed": dec["n_pass"]}
    publish_pick_hash(conn, pick)  # hashed BEFORE tip (signal created pre-game)

    if dec["decision"] != "BET":
        summary["rejections"] += 1
        return
    # --- gated demo order (demo hosts only; idempotent) ---
    # Issues #109 / #111: ONE plan sets the whole-cent limit that is SENT and the
    # contracts sized from it, so cost <= the 1-unit stake (sizing at the raw price
    # while sending a rounded cent price could overspend the stake).
    plan = order_plan(units, cfg.unit_usd, price, max_units=cfg.max_units_per_trade,
                      max_contracts=cfg.max_contracts_per_trade)
    contracts = plan["contracts"]
    if contracts <= 0:
        summary["rejections"] += 1
        return
    limit_px = plan["limit_price_usd"]
    if summary.get("geo_blocked"):
        # Circuit breaker (#110): an earlier order this run hit Kalshi's
        # 403 geo-restriction. Do not attempt more orders from a blocked
        # region; signals remain logged as projections/rejections.
        summary["geo_skipped"] = summary.get("geo_skipped", 0) + 1
        return
    coid = client_order_id(strategy_id, f"{ticker}|{game['game_id']}|{side}")
    if conn.execute("SELECT 1 FROM trades WHERE client_order_id=?", (coid,)).fetchone():
        return  # duplicate prevented
    placed_at = time.time()
    order_resp, status, kalshi_oid = {}, "placed_local", None
    if mode == "live" and kalshi_client is not None:
        # ORDER_ATTEMPT is recorded BEFORE the request, so the audit trail shows every send.
        append_entry(conn, "order_attempt", {"ticker": ticker, "signal_id": sid, "side": side,
                                             "contracts": contracts, "limit_price_usd": limit_px,
                                             "cost_usd": plan["cost_usd"], "client_order_id": coid})
        try:
            order_resp = kalshi_client.place_order(
                ticker=ticker, action="buy", side=side, count=contracts,
                yes_price_cents=plan["limit_cents"], client_order_id=coid)
            order = (order_resp or {}).get("order") or {}
            kalshi_oid = order.get("order_id")
            if not kalshi_oid:
                raise ValueError("demo order response did not include an order_id")
            status = order.get("status") or "resting"
            if status in {"rejected", "cancelled", "expired"}:
                raise ValueError(f"demo order was not accepted: {status}")
        except Exception as e:
            from .kalshi_client import GeoRestrictedError
            if isinstance(e, GeoRestrictedError) or getattr(e, "status", None) == 403:
                # Geo circuit breaker (#110): log ONCE per run, then skip
                # every remaining order instead of repeating doomed 403s.
                if not summary.get("geo_blocked"):
                    summary["geo_blocked"] = True
                    log_limitation(conn, "kalshi",
                                   f"Kalshi DEMO geo-restriction (403) on {ticker}: {e}",
                                   "orders blocked from this runner region this run; signals logged as projections",
                                   "run from a permitted region or accept no-trade for restricted categories; do not retry-loop", status="open")
                    summary["errors"].append(f"geo-restricted (403) on {ticker}: {e}")
                else:
                    summary["geo_skipped"] = summary.get("geo_skipped", 0) + 1
                return
            log_limitation(conn, "kalshi", f"order failed for {ticker}: {e}",
                           "signal logged; no position taken", "retry next run; check demo balance/limits", status="open")
            summary["errors"].append(f"order {ticker}: {e}")
            return
    # Priority 1: record the exchange-confirmed FILL separately from the
    # ORDERED quantity. `contracts` is what we asked for; `filled_contracts`
    # is what the exchange says executed (0 for a resting/unfilled order).
    from .order_lifecycle import order_fill_contracts as _ofc
    _filled = _ofc(order_resp) if order_resp else None
    if _filled is None and str(status).lower() in ("executed", "filled"):
        _filled = float(contracts)
    _fee_est = None
    if _filled:
        from .order_lifecycle import taker_fee_estimate as _tfe
        _fee_est = _tfe(limit_px, _filled)
    mkt = conn.execute("SELECT category, league FROM markets WHERE ticker=?", (ticker,)).fetchone()
    try:
        conn.execute("INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
                     "category,league,status,entry_reason,placed_at,kalshi_order_id,source,"
                     "filled_contracts,avg_fill_price_usd,entry_fee_usd) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (sid, coid, ticker, side, contracts, limit_px, units, strategy_id,
                      mkt["category"] if mkt else categorize_series(ticker, cfg),
                      mkt["league"] if mkt else game["league"], status,
                      f"gates {dec['n_pass']}/10; limit {plan['limit_cents']}c x {contracts} = "
                      f"${plan['cost_usd']:.2f} (cap ${plan['stake_cap_usd']:.2f}); {reason}", placed_at, kalshi_oid,
                      "kalshi_demo" if mode == "live" else "mock_kalshi_demo",
                      _filled, limit_px if _filled else None, _fee_est))
    except Exception:
        # A concurrent writer (Priority-3 race) may have inserted the same
        # deterministic client_order_id first: UNIQUE rejects the duplicate.
        # That is idempotency working — count it, never crash the cycle.
        conn.rollback()
        if conn.execute("SELECT 1 FROM trades WHERE client_order_id=?", (coid,)).fetchone():
            summary["duplicate_orders_prevented"] = summary.get("duplicate_orders_prevented", 0) + 1
            return
        raise
    conn.commit()
    append_entry(conn, "demo_order", {"ticker": ticker, "contracts": contracts, "price_usd": limit_px,
                                      "cost_usd": plan["cost_usd"],
                                      "client_order_id": coid, "kalshi_order_id": kalshi_oid,
                                      "exchange_status": status,
                                      "filled_contracts": _filled,
                                      "entry_fee_est_usd": _fee_est})
    summary["bets"] += 1  # orders submitted/accepted (NOT necessarily filled)
    if _filled and _filled >= contracts:
        summary["bets_filled"] = summary.get("bets_filled", 0) + 1
    elif _filled:
        summary["bets_partially_filled"] = summary.get("bets_partially_filled", 0) + 1
    else:
        summary["orders_unfilled_at_placement"] = summary.get("orders_unfilled_at_placement", 0) + 1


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
    """Record one price tick per market that actually has a live quote.

    Fixed 2026-12-25: this used to tick EVERY row in `markets`, including the
    5,000+ contracts whose book is empty (bid 0 / ask 0 or bid 0 / ask 100).
    Averaging those produced mid prices of $0.00 and $0.50 that never traded —
    39,461 of 39,967 stored ticks were dead-book noise, which poisoned both the
    time-price series and the >= $0.10 move feed. Dead-book contracts are now
    counted (for a liquidity statistic) instead of written as prices.
    """
    from .price_tracker import is_live_book, record_tick
    markets = rows(conn, "SELECT ticker,close_time,source,yes_bid,yes_ask,last_price,open_interest FROM markets")
    recorded = skipped = 0
    for m in markets:
        if not is_live_book(m["yes_bid"], m["yes_ask"]):
            skipped += 1
            continue
        src = "seed_synthetic" if m["source"] == "SEED_SYNTHETIC" else "kalshi_demo"
        record_tick(conn, m["ticker"], yes_bid=m["yes_bid"], yes_ask=m["yes_ask"],
                    last_price=m["last_price"], close_time=m["close_time"], source=src)
        recorded += 1
    summary["price_ticks_recorded"] = recorded
    summary["price_ticks_skipped_no_book"] = skipped


def _oos_evaluation(conn, cfg):
    """Build OOS predictions from settled/simulated-vs-final history.

    p_model = simulations.blended_home_win (pre-market blend of estimators
    A+B). Using signals.model_prob here would be circular: it is already
    the market-anchored final prob, so "model vs market" log-loss would
    partly compare the market to itself (fixed session sh76c8e7e5).

    Priority 4 look-ahead guard: a simulation stamped at/after the game
    tip time was computed with post-tip inputs and is NOT out-of-sample.
    When the tip time is unparseable the row is kept (cannot prove leakage);
    when parseable, leaked rows are excluded.

    Event de-duplication (arena/0b42067a): repeated simulations of the same
    game are ONE observation. Only the latest pre-tip simulation per game is
    scored, so a game simulated 15 times cannot inflate n.
    """
    from .price_tracker import parse_close_ts as _parse_ts
    from .research_stats import dedup_per_event
    raw = rows(conn, """SELECT sim.blended_home_win AS p_model, sim.market_home_win AS p_market,
                              sim.game_id AS game_id, sim.ts AS ts, g.tip_time,
                              g.home_score, g.away_score
                        FROM simulations sim JOIN games g ON g.game_id=sim.game_id
                        WHERE g.status='final' AND g.verified=1
                          AND sim.blended_home_win IS NOT NULL AND sim.market_home_win IS NOT NULL""")
    filtered = []
    for s in raw:
        _tip = _parse_ts(s.get("tip_time"))
        if _tip is not None and s.get("ts") is not None and float(s["ts"]) >= _tip:
            continue
        filtered.append(s)
    preds = []
    for s in dedup_per_event(filtered, event_key="game_id", ts_key="ts", keep="latest"):
        y = 1 if s["home_score"] > s["away_score"] else 0
        preds.append({"p_model": s["p_model"], "p_market": s["p_market"], "y": y,
                      "event_id": s["game_id"]})
    out = evaluate_predictions(preds)
    out["n_raw_simulations"] = len(raw)
    out["n_unique_events"] = len({p["event_id"] for p in preds})
    return out


def _client_from_env(summary, conn):
    import os
    from .kalshi_client import KalshiClient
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
    summary["kalshi_authenticated"] = False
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
            # Do NOT return: official-data research continues after auth
            # failure.  Disable this client for market ingest and keep the
            # false authentication flag so the execution gate stays closed.
            # The previous early return also aborted official ingest.
            client = None
            summary["_live_client"] = None
    if client is not None:  # real DEMO markets + prices (public endpoint, paged)
        # Session arena/2f20767d: the hourly live leg now ingests the full
        # RESEARCH universe (sports + weather + crypto/finance/econ +
        # politics/mentions/culture + dynamically discovered election
        # series) instead of global+sports only. Audit evidence: the old
        # global listing stored 0 Elections markets while 19,959 sat open
        # live, and ingest_research_markets previously had no production
        # caller. The */15 collect leg stays global-only (light cadence);
        # ticks for research markets are recorded from the markets table
        # either way. Per-series failures never raise (see kalshi_markets).
        from .kalshi_markets import ingest_research_markets, ingest_resolutions
        try:
            ingest_research_markets(conn, client, cfg, summary)
        except Exception as e:
            summary["errors"].append(f"research market ingest: {e}")
            log_limitation(conn, "kalshi", f"research market ingest failed: {e}",
                           "research universes stale this cycle; sports ingest continues",
                           "retry next cycle from Actions", status="open")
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
    # Multi-league Tier-B ESPN ingest (session sh_4b843912): standings
    # team_stats + scoreboard finals for NBA/NFL/NCAA-FB/NCAA-M/WB. Tier-B
    # drives projections/calibration only (verified=0; PROVENANCE still
    # requires the official league source). Also bridges decided finals
    # onto ticker-derived slate games so exits evaluate at true prices.
    try:
        from .sports_data import (ESPN_TIERB_LEAGUES, fetch_espn_league_tierb,
                                  link_espn_finals_to_slate_games)
        import datetime as _dt
        _today = _dt.date.today()
        _dates = [_today.isoformat(), (_today - _dt.timedelta(days=1)).isoformat()]
        _espn_summary = {}
        for _label in ESPN_TIERB_LEAGUES:
            _espn_summary[_label] = fetch_espn_league_tierb(
                conn, _label, season_year=_today.year, dates_iso=_dates)
        summary["espn_tierb"] = _espn_summary
        summary["slate_finals_linked"] = link_espn_finals_to_slate_games(conn)
        _any_rows = any(v.get("team_rows") or v.get("games_stored") for v in _espn_summary.values())
        if not _any_rows:
            log_limitation(conn, "sports_data",
                           f"Tier-B ESPN multi-league ingest stored no rows: {_espn_summary}",
                           "Tier-B league projections rely on stored rows only this cycle",
                           "verify ESPN scoreboard/standings reachability from Actions egress", status="open")
    except Exception as e:
        log_limitation(conn, "sports_data", f"Tier-B ESPN multi-league ingest failed: {e}",
                       "projections fall back to stored rows; provenance unaffected",
                       "retry next cycle from Actions", status="open")
        summary["errors"].append(f"espn tierb ingest: {e}")
    # Live weather revisions (session sh_4b843912): Kalshi Weather-market
    # events + Open-Meteo forecasts (NWS cannot cover the international
    # cities in the live universe). Best-effort; feeds the revision event
    # study (SH-STRAT-004), never settlement.
    try:
        from .weather import refresh_live_weather
        summary["weather_live"] = refresh_live_weather(conn)
        if summary["weather_live"].get("errors"):
            log_limitation(conn, "weather",
                           f"live weather refresh errors: {summary['weather_live']['errors'][:3]}",
                           "revision event study uses stored revisions this cycle",
                           "verify Open-Meteo reachability from Actions egress", status="open")
    except Exception as e:
        log_limitation(conn, "weather", f"live weather refresh failed: {e}",
                       "weather event study stalls this cycle; sports/Kalshi paths unaffected",
                       "retry next cycle from Actions", status="open")
        summary["errors"].append(f"weather live: {e}")
    # Injury report (best-effort): the official URL is an HTML landing page
    # (DEFECT #134) — resolve the real ak-static PDF behind it, verify %PDF
    # magic, then store content-addressed with revision+retrieval times.
    # HTML landings are stored honestly as .html, never as '*.pdf'.
    try:
        from .sports_data import OFFICIAL_SOURCES, fetch_latest_injury_pdf, store_injury_report
        resolved = fetch_latest_injury_pdf(OFFICIAL_SOURCES["nba_injuries_pdf"])
        stored = store_injury_report(resolved["blob"], resolved["source_url"], conn,
                                     league="NBA", report_time=resolved.get("revision_time"))
        summary["injury_report_stored"] = stored["path"]
        summary["injury_content_kind"] = resolved["content_kind"]
        summary["injury_revision_time"] = resolved.get("revision_time")
        if resolved["content_kind"] != "pdf":
            log_limitation(conn, "injuries",
                           "official landing page contained no resolvable injury PDF URL; HTML landing archived as .html",
                           "injury PDF diffing stalls until NBA page shape changes or a PDF URL resolves",
                           "re-probe __NEXT_DATA__ shape; see scripts/probe_cdn_nba__sh3cd693a6.py pattern", status="open")
    except Exception as e:
        log_limitation(conn, "injuries", f"official injury report fetch failed: {e}",
                       "injury freshness relies on last stored report",
                       "retry next cycle from Actions egress", status="open")
    # Cross-agent open-position audit (arena/145520e3): other agents may
    # have placed trades this cycle is unaware of. Report — read-only —
    # any event with duplicate/correlated/hedged open positions in the
    # summary for owner review. This code cancels, sells and hedges
    # NOTHING; it only makes conflicts visible and (via
    # position_block_reason in both emit paths) refuses NEW orders on
    # already-held events.
    try:
        from .sports_coverage import audit_open_positions
        summary["open_position_audit"] = audit_open_positions(conn)
    except Exception as e:
        summary["errors"].append(f"open position audit: {e}")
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
    ap.add_argument("--mode", choices=["seed", "mock", "live", "auth-check", "collect",
                                       "official"], default="seed")
    ap.add_argument("--db", default=None)
    ap.add_argument("--artifact-root", default=None,
                    help="reports/docs/registry output root (default: repo root; tests use tmp)")
    ap.add_argument("--tickers", nargs="*", default=None,
                    help="explicit Kalshi DEMO tickers to poll (collect mode); "
                         "empty list is rejected with a non-zero exit")
    args = ap.parse_args()
    cfg = Config.from_env()
    if args.tickers is not None and not any(str(t).strip() for t in args.tickers):
        print("::error::--tickers was supplied but no non-blank ticker was provided; "
              "no API calls made", file=sys.stderr)
        return 2
    result = run_pipeline(mode=args.mode, db_path=args.db, cfg=cfg,
                          artifact_root=args.artifact_root, tickers=args.tickers)
    print(json.dumps(result, indent=2, default=str))
    if args.mode == "official" and not result.get("provenance_ok"):
        print("::error::official refresh failed provenance gate (see errors above)",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
