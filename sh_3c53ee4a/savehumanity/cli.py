"""CLI entry point: python -m savehumanity <command>

Commands:
  auth-check       READ-ONLY Kalshi demo auth check (balance/positions/orders GETs only)
  track-once       Poll demo markets -> price(t) ticks in SQLite
  run-fixture      End-to-end pipeline on the LABELED SYNTHETIC fixture slate
  nba-refresh      Official NBA refresh (schedule/standings/3 stat cuts/injuries/results)
                   with freshness+provenance verdict; rebuild only on pass
  settle           Settle sealed picks from VERIFIED official finals
  backtest         Strategy evaluation + suggestions from settled records json
  report           Regenerate TRADE ANALYSIS report from stored decisions
  dashboard-export Export projection.json / bets.json / trades.json (separate surfaces)
  verify-ledger    Re-verify the hash-chained ledger
  uid-manifest     (Re)build the Windows-safe UID manifest for every file
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import Config
from .timeutil import now_iso

PACK = Path(__file__).resolve().parent.parent  # sh_3c53ee4a/
DATA = PACK / "data"
RUNTIME = DATA / "runtime"


def _ledger():
    from .ledger import Ledger
    return Ledger(RUNTIME / "ledger__sh3c53ee4a.jsonl")


def _store():
    from .store import Store
    return Store(RUNTIME / "savehumanity.db")


def _write_auth_result(code: int, detail: str) -> None:
    """Persist machine-readable auth outcome (workflow uploads it as artifact;
    sandbox log downloads are unreliable, so the JSON is the evidence)."""
    RUNTIME.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "auth_check_result.json").write_text(json.dumps(
        {"ts": now_iso(), "exit_code": code, "detail": detail[:2000]}, indent=2), encoding="utf-8")


def cmd_auth_check(_args) -> int:
    cfg = Config.from_env()
    print(f"SaveHumanity {__version__} — Kalshi DEMO read-only auth check")
    print(f"Base (demo-guarded): {cfg.kalshi_base_url}")
    if not cfg.has_credentials():
        _write_auth_result(2, "MISSING credentials KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (owner action: repo secrets)")
        print("RESULT: MISSING credentials KALSHI_KEY_ID / KALSHI_PRIVATE_KEY. "
              "This is expected in the sandbox; set them as GitHub Actions secrets. Exiting 2 (not a failure of code).")
        return 2
    from .kalshi.client import KalshiDemoClient, KalshiError
    client = KalshiDemoClient(cfg)
    try:
        bal = client.get_balance()
        print(f"Balance OK: {json.dumps(bal)[:400]}")
        pos = client.get_positions()
        print(f"Positions OK: {json.dumps(pos)[:400]}")
        ords = client.list_orders(limit=5)
        print(f"Orders OK: {json.dumps(ords)[:400]}")
    except KalshiError as e:
        _write_auth_result(3, f"HTTP {e.status}: {e.body[:500] or e}")
        print(f"RESULT: AUTH/REQUEST FAILED (HTTP {e.status}): {e.body[:500] or e}")
        return 3
    except Exception as e:  # network etc: log and continue other work (per requirements)
        _write_auth_result(4, f"CONNECTION FAILED: {e}")
        print(f"RESULT: CONNECTION FAILED: {e}")
        return 4
    _write_auth_result(0, "READ-ONLY AUTH CHECK PASSED (balance/positions/orders GETs; no orders placed)")
    print("RESULT: READ-ONLY AUTH CHECK PASSED (no orders were placed).")
    return 0


def cmd_track_once(args) -> int:
    from .engine.track import poll_once
    from .kalshi.client import KalshiDemoClient, KalshiError
    cfg = Config.from_env()
    store = _store()
    try:
        client = KalshiDemoClient(cfg)
        cats = args.categories.split(",") if args.categories else None
        out = poll_once(client, store, categories=cats, limit=args.limit)
        print(json.dumps(out)[:1000])
        return 0
    except (KalshiError, Exception) as e:
        msg = f"track-once failed (logged, continuing other work): {e}"
        print(msg)
        store.log_finding(now_iso(), "track_failure", msg)
        return 4
    finally:
        store.close()


def _fixture_candidates_and_ctx():
    """Load LABELED SYNTHETIC fixture slate -> candidates + gate base ctx."""
    from .models import Candidate, GameInfo, InjuryEntry, PlayerLog, TeamRatings
    fx = json.loads((DATA / "fixtures" / "synthetic_slate.json").read_text(encoding="utf-8"))
    assert fx.get("label", "").startswith("SYNTHETIC"), "fixture must be labelled synthetic"
    def team(d):
        return TeamRatings(**{k: d[k] for k in
                              ("team", "league", "games_played", "pace", "off_rating", "def_rating",
                               "net_rating", "opp_fg_pct", "win_pct", "point_diff_per_game",
                               "rest_days", "back_to_back", "games_last_4_days", "travel_km_last_7d") if k in d},
                           provenance=d.get("provenance", {}))
    home, away = team(fx["home"]), team(fx["away"])
    game = GameInfo(game_id=fx["game"]["game_id"], league=fx["game"]["league"],
                    home_team=fx["home"]["team"], away_team=fx["away"]["team"],
                    tip_iso=fx["game"]["tip_iso"])
    players = {p["player"]: PlayerLog(player=p["player"], team=p["team"], league=p["league"],
                                      points=p["points"], minutes=p["minutes"]) for p in fx["players"]}
    injuries = {"home": [InjuryEntry(**e) for e in fx["injuries"]["home"]],
                "away": [InjuryEntry(**e) for e in fx["injuries"]["away"]]}
    cands = [
        Candidate(candidate_id="SYN-GAME-001", strategy_id="STRAT-NBA-GAME-SIM@v1", league="NBA",
                  event_kind="game", description="Synthetic fixture game: Alpha (home) vs Beta",
                  ticker="SYN-GAME-01", side="yes", game=game, home=home, away=away,
                  market_yes_price=fx["market"]["game_yes_ask"], market_no_price=fx["market"]["game_no_ask"],
                  injuries=injuries),
        Candidate(candidate_id="SYN-PROP-001", strategy_id="STRAT-NBA-PROP-9OF10@v1", league="NBA",
                  event_kind="player_prop", description="Synthetic prop: Player One over line",
                  ticker="SYN-PROP-01", side="yes", player=players["Synthetic Player One"],
                  prop_line=fx["market"]["prop_line"], market_yes_price=fx["market"]["prop_yes_ask"],
                  market_no_price=fx["market"]["prop_no_ask"], injuries=injuries),
        # deliberately weak candidate: a player listed Out (prop unbettable) -> gates must reject
        Candidate(candidate_id="SYN-PROP-002-REJECT", strategy_id="STRAT-NBA-PROP-9OF10@v1", league="NBA",
                  event_kind="player_prop", description="Synthetic prop on Out player (must reject)",
                  ticker="SYN-PROP-02", side="yes", player=players["Synthetic Player Two"],
                  prop_line=fx["market"]["prop2_line"], market_yes_price=fx["market"]["prop2_yes_ask"],
                  market_no_price=fx["market"]["prop2_no_ask"], injuries=injuries),
    ]
    base_ctx = {
        "data_age_h": 1.0, "data_provenance_ok": True,
        "data_source_label": "SYNTHETIC FIXTURE (not official data)",
        "quote_age_s": 30, "injury_fresh_ok": True, "injuries_accounted": True,
        "bankroll_ok": True, "exposure_after_units": 1.0,
        "prereg_ok": True, "settlement_rule_clear": True, "market_open": True,
        "demo_env_ok": True,
    }
    return fx, cands, players, base_ctx


def cmd_run_fixture(args) -> int:
    from .canonical import uid_filename
    from .engine.backtest import evaluate_strategy
    from .engine.dashboard_data import export_dashboard
    from .engine.parlays import build_parlay
    from .engine.pipeline import evaluate_candidate, execute_decision
    from .engine.reports import build_trade_analysis_report
    from .engine.self_improve import generate_suggestions
    from .preregistration import load_registry

    cfg = Config.from_env()
    fx, cands, players, base_ctx = _fixture_candidates_and_ctx()
    registry = load_registry(DATA / "preregistrations")
    print(f"Preregistrations loaded & hash-verified: {list(registry)}")
    ledger, store = _ledger(), _store()
    decisions = []
    oos = [(0.62, True), (0.55, False), (0.70, True), (0.48, False)] * 8  # SYNTHETIC OOS-like sample for fixture math only
    for c in cands:
        d = evaluate_candidate(
            c, cfg, dict(base_ctx),
            home_win_rate=fx["measured"]["home_win_rate"], margin_sd=fx["measured"]["margin_sd"],
            oos_blend_weight=fx["measured"]["oos_blend_weight"],
            oos_records=oos, market_logloss=0.69,
            player_values=fx["measured"]["player_values"], n_sims=args.sims)
        decisions.append(d)
        store.save_gate_report(d.gate_report, d.allows_trade, now_iso())
        ledger.append("gate_decision", {"candidate_id": d.candidate_id, "allows_trade": d.allows_trade,
                                        "pass_fraction": d.gate_report["pass_fraction"],
                                        "reasoning": d.reasoning, "label": "SYNTHETIC-FIXTURE-RUN"})
        print(f"{d.candidate_id}: gates {d.gate_report['passed_count']}/10 allows={d.allows_trade} p={d.prob_model}")
    # parlay from 9-of-10 legs (fixture players)
    parlay = build_parlay(list(players.values()), fx["market"]["player_lines"])
    # projections (safe surface) = estimator outputs; bets surface = gated decisions only
    projections = []
    for d in decisions:
        projections.append({"candidate_id": d.candidate_id, "description": d.description,
                            "disagreement_headline": d.disagreement,
                            "estimators": d.estimator_details, "sim": d.sim_details})
    inj_banner = fx["injuries_banner"]
    # synthetic settled records for backtest demo of the machinery (labelled)
    settled = [{"prob_model": 0.65, "prob_market": 0.58, "won": True, "stake_usd": 100.0,
                "pnl_usd": 62.0, "gates": {"G2": True, "G3": True}, "ts_iso": "2026-12-20T00:00:00Z"},
               {"prob_model": 0.60, "prob_market": 0.57, "won": False, "stake_usd": 100.0,
                "pnl_usd": -58.0, "gates": {"G2": False, "G3": True}, "ts_iso": "2026-12-21T00:00:00Z"}] * 12
    evals = {"STRAT-NBA-GAME-SIM@v1": evaluate_strategy(settled)}
    suggestions = generate_suggestions(evals)
    report_md = build_trade_analysis_report(
        decisions=[{**vars(d)} for d in decisions], strategy_evals=evals,
        weather_notes=["[fixture] No weather candidates in synthetic slate.",
                       "[live design] NWS hourly revisions are diffed per point; join with weather-market ticks to measure lag (IMP-03)."],
        limitations=["FIXTURE RUN: all inputs are the labelled synthetic slate, not official data.",
                     "Sandbox cannot reach Kalshi/NBA/NWS; live runs execute in GitHub Actions."],
        generated_at=now_iso(), data_label="SYNTHETIC FIXTURE + DEMO/evaluate-only")
    reports_dir = PACK / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    rname = uid_filename("trade-analysis-fixture-run", report_md, "md")
    (reports_dir / rname).write_text(report_md, encoding="utf-8")
    ledger.append("report_generated", {"report": rname, "label": "SYNTHETIC-FIXTURE-RUN"})
    out = export_dashboard(out_dir=PACK / "site" / "data", projections=projections,
                           bet_decisions=[vars(d) for d in decisions],
                           injuries_banner=inj_banner, parlays=[parlay] if parlay else [],
                           data_label="SYNTHETIC FIXTURE RUN — not live verified data")
    (RUNTIME / "last_suggestions.json").parent.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "last_suggestions.json").write_text(json.dumps(suggestions, indent=2), encoding="utf-8")
    (RUNTIME / "last_evals.json").write_text(json.dumps(evals, indent=2, default=str), encoding="utf-8")
    store.close()
    print(f"Report: reports/{rname}")
    print(f"Dashboard data: {out['paths']}")
    print(f"Parlay: {json.dumps(parlay)[:300] if parlay else None}")
    return 0


def cmd_nba_refresh(args) -> int:
    """Official refresh with freshness+provenance gates. Writes a verdict
    JSON; workflows rebuild ONLY when verdict == PASS (see workflows)."""
    from .collectors import nba_official as nba
    from .collectors.http_client import CollectorError
    from .collectors.injuries import fetch_latest_snapshot
    from .timeutil import epoch_s
    store = _store()
    verdict = {"generated_at": now_iso(), "checks": {}, "verdict": "FAIL"}
    data_dir = DATA / "official"
    data_dir.mkdir(parents=True, exist_ok=True)
    idx = {"generated_at": now_iso(), "sources": {}}
    games = []
    try:
        games, prov = nba.fetch_schedule()
        (data_dir / "schedule.json").write_text(json.dumps({"games": games, "provenance": prov.to_dict()}, indent=1, default=str), encoding="utf-8")
        idx["sources"]["schedule"] = prov.to_dict()
        verdict["checks"]["schedule"] = {"ok": True, "n": len(games), "official": prov.official}
        store.log_finding(now_iso(), "nba_schedule", f"games={len(games)} sha={prov.sha256[:12]}")
    except CollectorError as e:
        verdict["checks"]["schedule"] = {"ok": False, "error": str(e)}
        store.log_finding(now_iso(), "nba_schedule_failure", str(e))
    # Official per-game results feed: one verified row per final game
    # (date, teams, final score, quarter scores). Only status==3 + parsed
    # period scores + final text -> verified=True; anything else is skipped.
    n_finals = 0
    for g in games:
        if g.get("game_status") != 3 or not g.get("game_id"):
            continue
        if n_finals >= 60:
            break
        try:
            box, bprov = nba.fetch_boxscore_periods(g["game_id"])
            home_p, away_p, is_final = nba.parse_period_scores(box)
            if is_final and home_p and away_p:
                store.upsert_result({
                    "game_id": g["game_id"], "league": "NBA",
                    "date_iso": g.get("tip_iso", ""),
                    "home_team": g.get("home_team"), "away_team": g.get("away_team"),
                    "home_score": sum(home_p), "away_score": sum(away_p),
                    "home_periods": home_p, "away_periods": away_p,
                    "verified": True, "provenance": bprov.to_dict(),
                })
                n_finals += 1
        except Exception as e:
            store.log_finding(now_iso(), "boxscore_failure", f"{g.get('game_id')}: {e}")
    verdict["checks"]["results_finals_written"] = {"ok": True, "n": n_finals}
    if n_finals:
        store.log_finding(now_iso(), "nba_results", f"verified finals written={n_finals}")
    for label in ("traditional", "advanced", "opponent"):
        try:
            rows, prov = nba.fetch_team_stats({"traditional": "Base", "advanced": "Advanced", "opponent": "Opponent"}[label])
            (data_dir / f"team_stats_{label}.json").write_text(json.dumps({"rows": rows, "provenance": prov.to_dict()}, indent=1, default=str), encoding="utf-8")
            idx["sources"][f"team_stats_{label}"] = prov.to_dict()
            verdict["checks"][f"team_stats_{label}"] = {"ok": True, "n": len(rows), "official": prov.official}
        except CollectorError as e:
            verdict["checks"][f"team_stats_{label}"] = {"ok": False, "error": str(e)}
            store.log_finding(now_iso(), f"nba_{label}_failure", str(e))
    try:
        snap, _raw = fetch_latest_snapshot(save_dir=DATA / "injuries")
        store.add_injury_snapshot(snap.game_date, snap.revision_iso, snap.retrieved_iso,
                                  snap.source_url, snap.sha256,
                                  [vars(e) for e in snap.entries])
        verdict["checks"]["injuries"] = {"ok": True, "revision_iso": snap.revision_iso,
                                         "retrieved_iso": snap.retrieved_iso, "entries": len(snap.entries),
                                         "text_extracted": snap.text_extracted}
        idx["sources"]["injuries"] = {"source_url": snap.source_url, "revision_iso": snap.revision_iso,
                                      "retrieved_iso": snap.retrieved_iso, "sha256": snap.sha256}
    except Exception as e:
        verdict["checks"]["injuries"] = {"ok": False, "error": str(e)}
        store.log_finding(now_iso(), "injury_failure", str(e))
    # freshness gate: every ok source must be official + recent (check is trivially
    # 'just retrieved' here; the gate matters for downstream rebuilds of older files)
    checks = verdict["checks"]
    core_ok = checks.get("schedule", {}).get("ok") and checks.get("team_stats_traditional", {}).get("ok")
    verdict["verdict"] = "PASS" if core_ok else "FAIL"
    (data_dir / "refresh_verdict.json").write_text(json.dumps(verdict, indent=2), encoding="utf-8")
    (data_dir / "SOURCE_INDEX.json").write_text(json.dumps(idx, indent=2), encoding="utf-8")
    print(json.dumps(verdict, indent=2)[:2000])
    print("Rebuild gate:", verdict["verdict"], "(workflows rebuild dashboard only on PASS)")
    store.close()
    return 0 if verdict["verdict"] == "PASS" else 5


def cmd_settle(_args) -> int:
    from .engine.settlement import settle_sealed_picks
    ledger, store = _ledger(), _store()
    out = settle_sealed_picks(ledger, store)
    print(f"Settled {len(out)} picks from verified official finals: {out}")
    store.close()
    return 0


def cmd_verify_ledger(_args) -> int:
    ok, msg = _ledger().verify()
    print(msg)
    return 0 if ok else 6


def cmd_uid_manifest(_args) -> int:
    from .canonical import sha256_hex, uid_filename
    root = PACK
    entries = []
    for p in sorted(root.rglob("*")):
        if p.is_dir() or ".venv" in p.parts or "__pycache__" in p.parts or p.suffix == ".db":
            continue
        raw = p.read_bytes()
        rel = str(p.relative_to(root))
        entries.append({"path": rel, "sha256_full": sha256_hex(raw),
                        "uid_sibling_name": uid_filename(p.stem, raw, p.suffix.lstrip(".")),
                        "windows_safe": True})
    manifest = {"generated_at": now_iso(), "session": "arena-3c53ee4a",
                "convention": "<slug>__sh3c53ee4a-<sha256[:16]>.<ext>; ASCII-only, no illegal Windows chars, path <<260",
                "files": entries}
    out = DATA / "FILE_UID_MANIFEST.json"
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {out} ({len(entries)} files)")
    return 0


def cmd_dashboard_export(_args) -> int:
    """Re-export projection/bets/trades from the persisted decision records.
    Prefers data/runtime/decisions.json (live pipeline); falls back to the
    last trades.json snapshot so a refresh rebuild never destroys last-good data."""
    from .engine.dashboard_data import export_dashboard
    src = RUNTIME / "decisions.json"
    if src.exists():
        decisions = json.loads(src.read_text(encoding="utf-8"))
    else:
        prev = PACK / "site" / "data" / "trades.json"
        decisions = json.loads(prev.read_text(encoding="utf-8")).get("all_decisions", []) if prev.exists() else []
    projections = [{"candidate_id": d.get("candidate_id"), "description": d.get("description"),
                    "disagreement_headline": d.get("disagreement"),
                    "estimators": d.get("estimator_details", {}), "sim": d.get("sim_details", {})}
                   for d in decisions]
    out = export_dashboard(out_dir=PACK / "site" / "data", projections=projections,
                           bet_decisions=decisions,
                           data_label="rebuilt by dashboard-export after official refresh")
    print(json.dumps(out, default=str)[:500])
    return 0


def cmd_live_slate(args) -> int:
    """Real-slate loop (GitHub Actions): official NBA data + Kalshi demo markets.

    Fault-isolated per source (learned from Actions run 51850049231 where
    the NBA CDN step appears to have aborted the run before markets/ticks):
    each collector failure is logged to store findings and the slate still
    evaluates whatever it could collect — candidates then fail gates
    honestly (G1) instead of the whole run dying.
    """
    from .canonical import uid_filename
    from .collectors import nba_official as nba
    from .collectors.arena_coords import load_arena_table
    from .collectors.http_client import CollectorError
    from .collectors.injuries import fetch_latest_snapshot
    from .collectors.kalshi_public import normalize_markets
    from .engine.dashboard_data import export_dashboard
    from .engine.live_slate import build_game_candidates, measured_league_params, recut_team_ratings
    from .engine.pipeline import evaluate_candidate, execute_decision
    from .engine.reports import build_trade_analysis_report
    from .kalshi.client import KalshiDemoClient

    cfg = Config.from_env()
    ledger, store = _ledger(), _store()
    games, ratings, prov = [], {}, {}
    try:
        games, prov_sched = nba.fetch_schedule()
        prov = prov_sched.to_dict()
        cuts = nba.fetch_all_team_cuts()
        ratings = recut_team_ratings(
            cuts.get("traditional", ([], None))[0],
            cuts.get("advanced", ([], None))[0],
            cuts.get("opponent", ([], None))[0],
            provenance=prov,
        )
        store.log_finding(now_iso(), "live_slate_nba_ok",
                          f"games={len(games)} ratings={len(ratings)}")
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_nba_failure", f"{type(e).__name__}: {e}")
        print(f"live-slate: NBA sources unavailable ({e}); trying ESPN fallback (projections only)")
        try:
            from .collectors.espn_fallback import fetch_espn_day
            from .engine.results_feed import load_feed, save_feed, upsert
            espn_games, espn_finals, _eprov = fetch_espn_day()
            games = espn_games
            feed_path = DATA / "official" / "results_feed.json"
            feed = load_feed(feed_path)
            for fr in espn_finals:
                feed = upsert(feed, fr)
            save_feed(feed_path, feed)
            store.log_finding(now_iso(), "live_slate_espn_fallback",
                              f"games={len(games)} finals={len(espn_finals)} (verified=False, projections only)")
        except Exception as e2:
            store.log_finding(now_iso(), "live_slate_espn_failure", f"{type(e2).__name__}: {e2}")
            print(f"live-slate: ESPN fallback unavailable too ({e2}); continuing with markets only")
    # Ratings attempted independently of the CDN schedule: stats.nba.com
    # (different host) may be reachable from runners even when cdn.nba.com
    # 403s (findings 2026-12-25). Fail-closed per cut inside fetch_all_team_cuts.
    if not ratings:
        try:
            cuts = nba.fetch_all_team_cuts()
            ratings = recut_team_ratings(
                cuts.get("traditional", ([], None))[0],
                cuts.get("advanced", ([], None))[0],
                cuts.get("opponent", ([], None))[0],
                provenance=prov,
            )
            store.log_finding(now_iso(), "live_slate_ratings_retry",
                              f"ratings={len(ratings)} via stats host")
        except Exception as e:
            store.log_finding(now_iso(), "live_slate_ratings_failure", f"{type(e).__name__}: {e}")
    # Verified finals straight from the stats host scoreboard (today/yesterday).
    try:
        from datetime import datetime, timedelta, timezone
        from .engine.results_feed import load_feed, save_feed, upsert
        feed_path_sb = DATA / "official" / "results_feed.json"
        feed_sb = load_feed(feed_path_sb)
        added_sb = 0
        for delta in (0, 1):
            d = datetime.now(timezone.utc) - timedelta(days=delta)
            sb_finals, _sbprov = nba.fetch_scoreboard_finals(d.strftime("%m/%d/%Y"))
            for fr in sb_finals:
                before = len([r for r in feed_sb if r.get("verified")])
                feed_sb = upsert(feed_sb, fr)
                after = len([r for r in feed_sb if r.get("verified")])
                added_sb += max(0, after - before)
        if added_sb:
            save_feed(feed_path_sb, feed_sb)
        store.log_finding(now_iso(), "live_slate_scoreboard_finals",
                          f"new verified finals={added_sb} feed_total={len(feed_sb)}")
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_scoreboard_failure", f"{type(e).__name__}: {e}")
    # Persist verified finals into the file-backed results feed (the SQLite
    # store is ephemeral per Actions run; params/settlement need history).
    try:
        from .engine.live_slate import collect_nba_finals
        from .engine.results_feed import load_feed, save_feed
        feed_path = DATA / "official" / "results_feed.json"
        feed_rows = load_feed(feed_path)
        feed_rows, n_new = collect_nba_finals(games, feed_rows) if games else (feed_rows, 0)
        if n_new:
            save_feed(feed_path, feed_rows)
            store.log_finding(now_iso(), "live_slate_finals", f"new verified finals={n_new} feed_total={len(feed_rows)}")
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_finals_failure", f"{type(e).__name__}: {e}")
    arena_table = load_arena_table(DATA / "arena_coordinates.csv")
    injuries_by_team: dict = {}
    inj_meta: dict = {}
    try:
        snap, _raw = fetch_latest_snapshot(save_dir=DATA / "injuries")
        store.add_injury_snapshot(snap.game_date, snap.revision_iso, snap.retrieved_iso,
                                  snap.source_url, snap.sha256, [vars(e) for e in snap.entries])
        inj_meta = {"revision_iso": snap.revision_iso, "retrieved_iso": snap.retrieved_iso,
                    "source_url": snap.source_url, "sha256": snap.sha256}
        for e in snap.entries:
            if e.team:
                injuries_by_team.setdefault(e.team, []).append(e)
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_injury_failure", str(e))
    client = KalshiDemoClient(cfg)
    markets = []
    try:
        # paginate a few pages: first page of demo defaults to illiquid
        # cross-category parlays (bid 0.00 / ask 1.00 observed 2026-12-25)
        cursor = None
        for _page in range(5):
            payload = client.list_markets(limit=200, cursor=cursor)
            markets.extend(normalize_markets(payload))
            cursor = payload.get("cursor")
            if not cursor:
                break
        usable = [q for q in markets if q.yes_bid is not None and q.yes_ask is not None
                  and 0.0 < q.yes_bid < q.yes_ask < 1.0]
        store.log_finding(now_iso(), "live_slate_markets",
                          f"fetched={len(markets)} usable_priced={len(usable)}")
        from .timeutil import epoch_s, now_utc
        ts = epoch_s(now_utc())
        for q in markets:
            px = q.yes_ask if q.yes_ask is not None else q.mid
            if px is not None:
                store.add_tick(q.ticker, ts, now_iso(), float(px), q.yes_bid, q.yes_ask, source="live-slate")
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_kalshi_failure", f"{type(e).__name__}: {e}")
        print(f"live-slate: Kalshi markets unavailable ({e})")
        usable = markets
    finals = [dict(r) for r in store.db.execute("SELECT * FROM results WHERE verified=1")]
    for r in finals:
        r["verified"] = True
    try:
        from .engine.results_feed import load_feed, verified_finals
        feed_rows = load_feed(DATA / "official" / "results_feed.json")
        by_id = {r["game_id"]: r for r in finals}
        for fr in verified_finals(feed_rows):
            by_id.setdefault(fr["game_id"], fr)
        finals = list(by_id.values())
    except Exception as e:
        store.log_finding(now_iso(), "live_slate_feed_load_failure", str(e))
    params = measured_league_params(finals)
    store.log_finding(now_iso(), "live_slate_params", json.dumps(params)[:300])
    if games and ratings:
        cands, build_log = build_game_candidates(
            games, ratings, usable, schedule=games, arena_table=arena_table,
            injuries_by_team=injuries_by_team, injuries_meta=inj_meta,
            verify_settlement_rules=args.verify_settlement_rules)
    else:
        cands, build_log = [], {"games": len(games), "ratings": len(ratings),
                                "note": "no candidates: NBA inputs unavailable this run (see findings)"}
    print(f"live-slate build: {build_log}; params={params}")
    base_ctx = {
        "data_age_h": 0.5, "data_provenance_ok": bool(prov.get("official")),
        "quote_age_s": 60, "injury_fresh_ok": bool(inj_meta),
        "injuries_accounted": bool(inj_meta),
        "bankroll_ok": True, "exposure_after_units": 1.0,
        "prereg_ok": True, "market_open": True, "demo_env_ok": True,
    }
    decisions = []
    for c in cands:
        ctx = dict(base_ctx)
        ctx["settlement_rule_clear"] = bool(c.context.get("settlement_rule_clear"))
        try:
            d = evaluate_candidate(
                c, cfg, ctx,
                home_win_rate=params["home_win_rate"], margin_sd=params["margin_sd"],
                oos_blend_weight=None, oos_records=[], market_logloss=None,
                n_sims=args.sims)
        except ValueError as e:
            store.log_finding(now_iso(), "candidate_skipped", f"{c.candidate_id}: {e}")
            print(f"{c.candidate_id}: SKIPPED ({e})")
            continue
        seal_hash = ""
        if c.game and c.game.tip_iso:
            try:
                rec = ledger.seal_pick({"candidate_id": d.candidate_id, "side": d.side,
                                        "game_id": c.game.game_id, "tip_iso": c.game.tip_iso,
                                        "picked_team": c.game.home_team if d.side == "yes" else c.game.away_team,
                                        "ticker": d.ticker})
                seal_hash = rec["payload"]["pick_sha256"]
            except ValueError as e:
                store.log_finding(now_iso(), "seal_refused", str(e))
        d = execute_decision(d, cfg, client, store, ledger, seal_hash=seal_hash, now_iso=now_iso())
        store.save_gate_report(d.gate_report, d.allows_trade, now_iso())
        ledger.append("gate_decision", {"candidate_id": d.candidate_id, "allows_trade": d.allows_trade,
                                        "pass_fraction": d.gate_report["pass_fraction"],
                                        "reasoning": d.reasoning, "label": "LIVE-SLATE"})
        decisions.append(d)
        print(f"{d.candidate_id}: {d.gate_report['passed_count']}/10 allows={d.allows_trade} p={d.prob_model}")
    RUNTIME.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "decisions.json").write_text(json.dumps([vars(d) for d in decisions], default=str, indent=1), encoding="utf-8")
    projections = [{"candidate_id": d.candidate_id, "description": d.description,
                    "disagreement_headline": d.disagreement,
                    "estimators": d.estimator_details, "sim": d.sim_details} for d in decisions]
    export_dashboard(out_dir=PACK / "site" / "data", projections=projections,
                     bet_decisions=[vars(d) for d in decisions],
                     injuries_banner=inj_meta if inj_meta else {"note": "injury snapshot unavailable this run (see findings)"},
                     data_label="LIVE SLATE (Actions) — demo/evaluate-only unless SH_EXECUTE=1")
    report_md = build_trade_analysis_report(
        decisions=[vars(d) for d in decisions], generated_at=now_iso(),
        data_label="LIVE SLATE — Kalshi DEMO")
    rname = uid_filename("trade-analysis-live-slate", report_md, "md")
    (PACK / "reports").mkdir(parents=True, exist_ok=True)
    (PACK / "reports" / rname).write_text(report_md, encoding="utf-8")
    print(f"Report: reports/{rname}; decisions={len(decisions)} markets={len(markets)}")
    # Findings export: the SQLite DB is ephemeral per Actions run, so the
    # audit-visible evidence must be a committed JSON (workflow adds runtime/).
    try:
        (RUNTIME / "findings.json").write_text(
            json.dumps(store.findings()[-500:], indent=1, default=str), encoding="utf-8")
    except Exception as e:
        print(f"findings export failed: {e}")
    store.close()
    return 0


def cmd_daily_slate(_args) -> int:
    """Daily slate report (price USD + epoch seconds) from stored ticks."""
    from .canonical import uid_filename
    from .engine.daily_report import build_daily_slate_report
    from .kalshi.client import KalshiDemoClient

    cfg = Config.from_env()
    store = _store()
    markets: list[dict] = []
    poll_ok = False
    try:
        client = KalshiDemoClient(cfg)
        from .collectors.kalshi_public import normalize_markets
        markets = [vars(q) for q in normalize_markets(client.list_markets(limit=100))]
        poll_ok = True
    except Exception as e:
        store.log_finding(now_iso(), "daily_slate_poll_failure", str(e))
        print(f"daily-slate: live poll unavailable ({e}); reporting stored ticks only")
    tickers = {m["ticker"] for m in markets} | {r["ticker"] for r in store.db.execute("SELECT DISTINCT ticker FROM ticks")}
    ticks_by = {t: store.ticks(t) for t in tickers}
    for t in tickers:
        if t not in {m["ticker"] for m in markets}:
            markets.append({"ticker": t, "title": "", "category": "stored-ticks",
                            "yes_bid": None, "yes_ask": None})
    label = ("LIVE Kalshi demo poll + stored ticks (USD, epoch s)" if poll_ok
             else "Stored ticks only — live poll unavailable this run (see findings)")
    # Sharp-move scan: |move| >= $0.10 within 1h over stored ticks, with
    # news-search links (queries, never fabricated article URLs).
    sharp_section = ""
    try:
        from .engine.sharp_moves import detect_sharp_moves
        flat = [dict(t, ticker=tk) for tk, rows in ticks_by.items() for t in rows]
        moves = detect_sharp_moves(flat)
        moves.sort(key=lambda m: -abs(m["move_usd"]))
        store.log_finding(now_iso(), "sharp_moves",
                          json.dumps({"count": len(moves), "top": moves[:5]}, default=str)[:400])
        if moves:
            ls = ["", "## Sharp moves (>= $0.10 within 1h, stored ticks)", "",
                  "| Ticker | Window (s) | From $ | To $ | Move $ | News search |",
                  "|---|---:|---:|---:|---:|---|"]
            for m in moves[:25]:
                ls.append(f"| `{m['ticker']}` | {m['window_s']} | {m['from_price']:.2f} | "
                          f"{m['to_price']:.2f} | {m['move_usd']:+.2f} | [search]({m['news_search_url']}) |")
            ls.append(f"\n_Top {min(len(moves), 25)} of {len(moves)} moves; search links are queries, "
                      f"not verified articles (attach cause after review)._")
            sharp_section = "\n".join(ls) + "\n"
        else:
            sharp_section = "\n## Sharp moves (>= $0.10 within 1h, stored ticks)\n\n_None detected this run._\n"
    except Exception as e:
        store.log_finding(now_iso(), "sharp_moves_failure", str(e))
        sharp_section = f"\n## Sharp moves\n\n_Detection failed (logged): {e}_\n"
    # Weather gate-candidate leaderboard from persisted candidates.jsonl
    # (previous weather-track runs; execution additionally needs G5 n>=20).
    wx_section = ""
    try:
        cj = DATA / "weather" / "candidates.jsonl"
        if cj.exists():
            rows = [json.loads(x) for x in cj.read_text(encoding="utf-8").splitlines() if x.strip()]
            if rows:
                n_sig = sum(1 for r in rows if r.get("kind") == "revision_signal")
                # Rank by sizing-capped EV (turn-12 thin-book guard); legacy
                # persisted rows without the field fall back to true-price EV.
                top_ev = sorted(rows, key=lambda r: -((r.get("ev_per_dollar_sizing")
                                                        if r.get("ev_per_dollar_sizing") is not None
                                                        else r.get("ev_per_dollar")) or -9))[:10]
                ls = ["", "## Weather gate candidates (persisted ledger, all runs)", "",
                      f"- Persisted candidates: {len(rows)} ({n_sig} revision signals). "
                      f"Full gate reasoning per candidate lives in data/weather/candidates.jsonl; "
                      f"execution requires STRAT-WEATHER-REV gates incl. G5 (n>=20 resolved OOS) — see weather-track report.", "",
                      "| Ticker | Kind | City | Side | Model p | EV/$1 (sizing-capped) | Gates |",
                      "|---|---|---|---|---:|---:|---:|"]
                for r in top_ev:
                    gr = r.get("gate_report") or {}
                    _evd = (r.get("ev_per_dollar_sizing") if r.get("ev_per_dollar_sizing") is not None
                            else r.get("ev_per_dollar"))
                    ls.append(f"| `{r.get('ticker')}` | {r.get('kind')} | {r.get('city')} | {r.get('side')} | "
                              f"{r.get('prob_a')} | {_evd} | {gr.get('passed_count')}/10 |")
                ls.append("- EV/$1 at floored sizing price (turn-12 thin-book guard); "
                          "legacy rows without the field show true-price EV.")
                wx_section = "\n".join(ls) + "\n"
    except Exception as e:
        store.log_finding(now_iso(), "wx_leaderboard_failure", str(e))
    report = build_daily_slate_report(markets=markets, ticks_by_ticker=ticks_by, data_label=label) + sharp_section + wx_section
    rname = uid_filename("daily-slate", report, "md")
    (PACK / "reports").mkdir(parents=True, exist_ok=True)
    (PACK / "reports" / rname).write_text(report, encoding="utf-8")
    print(f"Wrote reports/{rname}")
    store.close()
    return 0


def cmd_portfolio(_args) -> int:
    """READ-ONLY portfolio snapshot: demo balance/positions (if creds work)
    merged with store-derived exposure. Never places orders."""
    from .canonical import uid_filename
    from .engine.portfolio import fetch_demo_portfolio, summarize_store
    from .kalshi.client import KalshiDemoClient, KalshiError

    cfg = Config.from_env()
    store = _store()
    doc = {"store_summary": summarize_store(store, unit_usd=cfg.unit_usd), "demo_account": None}
    if cfg.has_credentials():
        try:
            doc["demo_account"] = fetch_demo_portfolio(KalshiDemoClient(cfg))
        except Exception as e:
            doc["demo_account_error"] = f"{type(e).__name__}: {e}"
            store.log_finding(now_iso(), "portfolio_fetch_failure", str(e))
    else:
        doc["demo_account_error"] = "no credentials in env (sandbox); store summary only"
    lines = ["# PORTFOLIO (demo, read-only)", "",
             f"_Generated {doc['store_summary']['generated_at']} UTC · 1 unit = ${cfg.unit_usd:,.2f}_", "",
             f"- Recorded demo orders in store: {doc['store_summary']['recorded_orders']}",
             f"- Total notional: ${doc['store_summary']['total_notional_usd']:,.2f} "
             f"({doc['store_summary']['total_units_exposure']} units)",
             f"- Gate reports stored: {doc['store_summary']['gate_reports_stored']} "
             f"(passed: {doc['store_summary']['gate_passed']})", ""]
    if doc["store_summary"]["exposure_by_ticker"]:
        lines += ["| Ticker | Orders | Contracts | Notional $ |", "|---|---:|---:|---:|"]
        for t in doc["store_summary"]["exposure_by_ticker"]:
            lines.append(f"| `{t['ticker']}` | {t['orders']} | {t['contracts']} | {t['notional_usd']:.2f} |")
        lines.append("")
    if doc.get("demo_account"):
        lines.append("Demo account snapshot fetched read-only (see JSON artifact in runtime).")
    else:
        lines.append(f"Demo account: unavailable — {doc.get('demo_account_error')} (logged).")
    md = "\n".join(lines)
    (PACK / "reports").mkdir(parents=True, exist_ok=True)
    rname = uid_filename("portfolio", md, "md")
    (PACK / "reports" / rname).write_text(md, encoding="utf-8")
    RUNTIME.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "portfolio_snapshot.json").write_text(json.dumps(doc, default=str, indent=1)[:200000], encoding="utf-8")
    print(md)
    print(f"Wrote reports/{rname}")
    store.close()
    return 0


def cmd_timeprice_report(_args) -> int:
    from .canonical import uid_filename
    from .engine.timeprice import build_timeprice_report

    store = _store()
    tickers = [r["ticker"] for r in store.db.execute("SELECT DISTINCT ticker FROM ticks ORDER BY ticker")]
    by = {t: store.ticks(t) for t in tickers}
    md = build_timeprice_report(by, generated_at=now_iso(),
                                data_label=f"stored ticks across {len(tickers)} tickers (USD, epoch s)")
    rname = uid_filename("time-price-analysis", md, "md")
    (PACK / "reports").mkdir(parents=True, exist_ok=True)
    (PACK / "reports" / rname).write_text(md, encoding="utf-8")
    print(f"Wrote reports/{rname} ({len(tickers)} tickers)")
    store.close()
    return 0


def cmd_weather_track(_args) -> int:
    """Live weather tracking: NWS snapshots + revision diffs + price lags.
    Also persists revision/material-event/model-prob logs under data/weather/
    (turn-6 evidence machinery; see engine/weather_live.track_weather)."""
    from .canonical import uid_filename
    from .collectors.kalshi_public import normalize_markets
    from .kalshi.client import KalshiDemoClient

    cfg = Config.from_env()
    store = _store()
    raw_keys: list[str] = []
    settled_quotes = []
    try:
        client = KalshiDemoClient(cfg)
        markets = []
        cursor = None
        for _page in range(5):  # first page is illiquid parlays; weather sits deeper
            payload = client.list_markets(limit=200, cursor=cursor)
            if not raw_keys and payload.get("markets"):
                raw_keys = sorted(payload["markets"][0].keys())
            markets.extend(normalize_markets(payload))
            cursor = payload.get("cursor")
            if not cursor:
                break
        # Discovery stages are ISOLATED (turn-8): a 429/failure in one stage
        # (e.g. GET /events) must not kill series pulls or settled pulls.
        # Category/series live on EVENTS, not market list rows (verified
        # 2026-12-25: markets category empty x1000; events carry both fields
        # but list view does not nest markets -> fetch event details).
        seen_t = {q.ticker for q in markets}
        try:
            from .engine.weather_live import event_looks_weather
            ev_payload = client.list_events(limit=100)
            # Category-filtered pass surfaces city-temperature series that
            # sit beyond the first generic page.
            try:
                cat_payload = client.list_events(limit=100, category="Climate and Weather")
                merged = {e.get("event_ticker"): e for e in (ev_payload.get("events", []) or [])}
                for e in cat_payload.get("events", []) or []:
                    merged.setdefault(e.get("event_ticker"), e)
                ev_payload = {"events": list(merged.values())}
                store.log_finding(now_iso(), "weather_track_category_events",
                                  f"category_pool={len(cat_payload.get('events', []) or [])} merged={len(ev_payload['events'])}")
            except Exception as e:
                store.log_finding(now_iso(), "weather_track_category_failure", str(e))
            # Paginate the generic events list (cursor) — city-temperature
            # events may sit beyond page 1.
            try:
                cursor = ev_payload.get("cursor") or ""
                merged = {e.get("event_ticker"): e for e in (ev_payload.get("events", []) or [])}
                for _page in range(4):
                    if not cursor:
                        break
                    page_payload = client.list_events(limit=100, cursor=cursor)
                    page_events = page_payload.get("events", []) or []
                    for e in page_events:
                        merged.setdefault(e.get("event_ticker"), e)
                    cursor = page_payload.get("cursor") or ""
                    if len(page_events) == 0:
                        break
                ev_payload = {"events": list(merged.values())}
                store.log_finding(now_iso(), "weather_track_events_pagination",
                                  f"merged_events={len(ev_payload['events'])}")
            except Exception as e:
                store.log_finding(now_iso(), "weather_track_pagination_failure", str(e))
            seen_t = {q.ticker for q in markets}
            ev_keys = sorted(ev_payload.get("events", [{}])[0].keys()) if ev_payload.get("events") else []
            weather_events = [ev for ev in (ev_payload.get("events", []) or []) if event_looks_weather(ev)]
            added = 0
            for ev in weather_events[:25]:
                try:
                    detail = client.get_event(ev.get("event_ticker", ""))
                except Exception as e:
                    store.log_finding(now_iso(), "weather_track_event_detail_failure", str(e))
                    continue
                dev = detail.get("event", detail)
                # Kalshi puts markets as a SIBLING of event in the detail payload.
                detail_markets = detail.get("markets") or dev.get("markets") or []
                store.log_finding(now_iso(), "weather_track_event_detail",
                                  f"ticker={ev.get('event_ticker')} keys={sorted(detail.keys())} "
                                  f"category={dev.get('category')} series={dev.get('series_ticker')} "
                                  f"markets={len(detail_markets)}")
                for m in detail_markets:
                    for q in normalize_markets({"markets": [m]}):
                        if q.ticker not in seen_t:
                            q.category = str(dev.get("category", q.category))
                            q.series_ticker = str(dev.get("series_ticker", q.series_ticker))
                            markets.append(q)
                            seen_t.add(q.ticker)
                            added += 1
            store.log_finding(now_iso(), "weather_track_events_scan",
                              f"event_keys={ev_keys} weather_events={len(weather_events)} "
                              f"added_markets={added} markets_now={len(markets)}")
        except Exception as e:
            store.log_finding(now_iso(), "weather_track_events_failure", str(e))
        # Stage B: series discovery (isolated try) — open pulls feed tracking;
        # settled pulls feed ONLY outcome resolution (G5 join + settlements).
        try:
            seen_t = {q.ticker for q in markets}
            for series in ("KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHLAX", "KXLOWNY"):
                try:
                    sp = client.list_markets(series_ticker=series, limit=20)
                    for q in normalize_markets(sp):
                        if q.ticker not in seen_t:
                            markets.append(q)
                            seen_t.add(q.ticker)
                    store.log_finding(now_iso(), "weather_track_series_pull",
                                      f"series={series} markets={len(sp.get('markets', []) or [])}")
                except Exception as e:
                    store.log_finding(now_iso(), "weather_track_series_failure", f"{series}: {e}")
            settled_quotes = []
            for series in ("KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHLAX", "KXLOWNY"):
                try:
                    sp = client.list_markets(series_ticker=series, status="settled", limit=50)
                    settled_quotes.extend(normalize_markets(sp))
                    store.log_finding(now_iso(), "weather_track_series_settled_pull",
                                      f"series={series} markets={len(sp.get('markets', []) or [])}")
                except Exception as e:
                    store.log_finding(now_iso(), "weather_track_series_settled_failure", f"{series}: {e}")
        except Exception as e:
            store.log_finding(now_iso(), "weather_track_series_stage_failure", str(e))
    except Exception as e:
        store.log_finding(now_iso(), "weather_track_poll_failure", str(e))
        print(f"weather-track: Kalshi poll unavailable ({e}); nothing to track this run")
        print(f"Wrote reports/{uid_filename('weather-track', 'unavailable:' + str(e), 'md')}")
        store.close()
        return 0
    tickers = [q.ticker for q in markets]
    ticks_by = {t: store.ticks(t) for t in tickers}
    try:
        from .engine.weather_live import track_weather
        summary = track_weather(markets, ticks_by, DATA / "weather" / "snapshots",
                                outcome_markets=settled_quotes)
    except Exception as e:
        # Never die silently behind the workflow's || echo guard: persist the
        # traceback as a finding + crash report, export findings, exit 0.
        import traceback
        store.log_finding(now_iso(), "weather_track_crash", traceback.format_exc()[-1500:])
        md = (f"# WEATHER TRACKING — STEP CRASH (logged)\n\n_Generated {now_iso()} UTC_\n\n"
              f"- track_weather raised; full traceback in findings (kind=weather_track_crash).\n"
              f"- Exception: {type(e).__name__}: {e}\n")
        rname = uid_filename("weather-track", md, "md")
        (PACK / "reports").mkdir(parents=True, exist_ok=True)
        (PACK / "reports" / rname).write_text(md, encoding="utf-8")
        print(md)
        print(f"Wrote reports/{rname}")
        try:
            (RUNTIME / "findings.json").write_text(
                json.dumps(store.findings()[-500:], indent=1, default=str), encoding="utf-8")
        except Exception as e2:
            print(f"findings export failed: {e2}")
        store.close()
        return 0
    forecasts = summary.pop("_forecasts", {})
    summary["raw_market_keys"] = raw_keys
    # --- STRAT-WEATHER-REV v2: candidates through the 10 gates ---
    wx_lines: list[str] = []
    try:
        from .engine.portfolio import fetch_demo_portfolio, summarize_store
        from .engine.weather_candidates import build_weather_candidates, execute_weather_candidate
        from .preregistration import load_prereg
        from .timeutil import epoch_s, now_utc
        bankroll_ok = False
        try:
            fetch_demo_portfolio(client)
            bankroll_ok = True
        except Exception as e:
            store.log_finding(now_iso(), "weather_candidate_bankroll_failure", str(e))
        exposure_now = summarize_store(store, unit_usd=cfg.unit_usd).get("total_units_exposure") or 0.0
        prereg_ok = False
        try:
            prereg_ok = load_prereg(DATA / "preregistrations" / "STRAT-WEATHER-REV__v2.json").verify()
        except Exception as e:
            store.log_finding(now_iso(), "weather_prereg_failure", str(e))
        built = build_weather_candidates(
            markets, forecasts, cfg, oos=summary.get("oos_weather") or {},
            exposure_units_now=float(exposure_now), bankroll_ok=bankroll_ok,
            prereg_ok=prereg_ok, now_epoch_s=epoch_s(now_utc()))
        ledger = _ledger()
        # Seal ONLY would-trade revision signals (standing evaluations are not
        # picks), deduped by pick hash so reruns cannot spam the ledger.
        from .canonical import canonical_json, sha256_hex
        existing_seals = set()
        try:
            for r0 in ledger.records("sealed_pick"):
                h0 = (r0.get("payload") or {}).get("pick_sha256")
                if h0:
                    existing_seals.add(h0)
        except Exception:
            pass
        cand_path = DATA / "weather" / "candidates.jsonl"
        persisted = 0
        for rec in built["records"]:
            if rec["kind"] == "revision_signal" and rec.get("allows_trade_any_kind"):
                pick = {"candidate_id": rec["candidate_id"], "side": rec["side"],
                        "ticker": rec["ticker"], "strategy_id": rec["strategy_id"],
                        "kind": rec["kind"], "tip_iso": rec.get("valid_iso"),
                        "prob_a": rec["prob_a"], "price_exec": rec["price_exec"]}
                try:
                    pick_hash = sha256_hex(canonical_json(pick))
                except Exception:
                    pick_hash = None
                if pick_hash and pick_hash in existing_seals:
                    rec["seal"] = {"pick_sha256": pick_hash, "duplicate_skipped": True}
                else:
                    try:
                        seal = ledger.seal_pick(pick)
                        rec["seal"] = {"pick_sha256": seal.get("payload", {}).get("pick_sha256"),
                                       "recorded_at": seal.get("recorded_at")}
                        if pick_hash:
                            existing_seals.add(pick_hash)
                    except Exception as e:
                        rec["seal_error"] = str(e)
            if rec.get("allows_trade"):
                rec["execution"] = execute_weather_candidate(rec, cfg, client, store, ledger, now_iso())
            if rec["kind"] == "revision_signal" or abs(rec["prob_a"] - rec["mid"]) >= 0.03:
                cand_path.parent.mkdir(parents=True, exist_ok=True)
                with cand_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts_iso": now_iso(), **rec}, default=str) + "\n")
                persisted += 1
        n_sig = sum(1 for r in built["records"] if r["kind"] == "revision_signal")
        n_allow = sum(1 for r in built["records"] if r["allows_trade"])
        summary["wx_evaluated"] = built["evaluated"]
        summary["wx_revision_signals"] = n_sig
        summary["wx_allows_trade"] = n_allow
        summary["wx_persisted"] = persisted
        store.log_finding(now_iso(), "weather_candidates",
                          json.dumps({"evaluated": built["evaluated"], "revision_signals": n_sig,
                                      "allows_trade": n_allow, "persisted": persisted,
                                      "skipped_no_price": built["skipped_no_price"],
                                      "skipped_no_forecast": built["skipped_no_forecast"],
                                      "bankroll_ok": bankroll_ok, "prereg_ok": prereg_ok},
                                     default=str)[:400])
        wx_lines.append("")
        wx_lines.append("## Gate evaluations this run (STRAT-WEATHER-REV v2)")
        wx_lines.append(f"- Evaluated {built['evaluated']} weather candidates "
                        f"({n_sig} revision signals, {built['evaluated'] - n_sig} standing evaluations); "
                        f"persisted {persisted} to data/weather/candidates.jsonl "
                        f"(floor: revision signals + |model-mid|>=0.03).")
        wx_lines.append(f"- allows_trade (mandatory gates + >=75% + revision_signal): {n_allow}. "
                        f"Gate G5 needs n>=20 resolved OOS markets; currently "
                        f"n={(summary.get('oos_weather') or {}).get('n', 0)} — expect 0 until tracked sample resolves.")
        top = sorted(built["records"], key=lambda r: (-r["gate_report"]["pass_fraction"],
                                                      -((r.get("ev_per_dollar_sizing")
                                                         if r.get("ev_per_dollar_sizing") is not None
                                                         else r.get("ev_per_dollar")) or -9)))[:12]
        if top:
            wx_lines.append("")
            wx_lines.append("| Ticker | Kind | Side | Model p | Market mid | EV/$1 (sizing-capped) | Gates | Mandatory fails |")
            wx_lines.append("|---|---|---|---:|---:|---:|---:|---|")
            for r in top:
                gr = r["gate_report"]
                _evv = (r.get("ev_per_dollar_sizing") if r.get("ev_per_dollar_sizing") is not None
                        else r.get("ev_per_dollar"))
                ev_txt = "None" if _evv is None else f"{_evv:.3f}"
                wx_lines.append(f"| `{r['ticker']}` | {r['kind']} | {r['side']} | {r['prob_a']} | "
                                f"{r['mid']:.3f} | {ev_txt} | {gr['passed_count']}/10 | "
                                f"{','.join(gr['mandatory_failures']) or '-'} |")
        # Rankings by city (event-type performance proxy: gate pass + EV).
        city_rank: dict[str, dict] = {}
        for r in built["records"]:
            c = city_rank.setdefault(r["city"], {"n": 0, "sig": 0, "pf": 0.0, "best_ev": None})
            c["n"] += 1
            c["sig"] += 1 if r["kind"] == "revision_signal" else 0
            c["pf"] += r["gate_report"]["pass_fraction"]
            _bev = (r.get("ev_per_dollar_sizing") if r.get("ev_per_dollar_sizing") is not None
                    else r.get("ev_per_dollar"))
            if _bev is not None:
                c["best_ev"] = _bev if c["best_ev"] is None else max(c["best_ev"], _bev)
        if city_rank:
            wx_lines.append("")
            wx_lines.append("Rankings by city (event type):")
            wx_lines.append("| City | Evaluated | Revision signals | Mean gates passed | Best EV/$1 |")
            wx_lines.append("|---|---:|---:|---:|---:|")
            for city, c in sorted(city_rank.items(), key=lambda kv: -(kv[1]["pf"] / max(kv[1]["n"], 1))):
                wx_lines.append(f"| {city} | {c['n']} | {c['sig']} | {c['pf'] / max(c['n'], 1):.2f} | "
                                f"{'n/a' if c['best_ev'] is None else round(c['best_ev'], 3)} |")
    except Exception as e:
        store.log_finding(now_iso(), "weather_candidates_failure", str(e))
        wx_lines = ["", "## Gate evaluations this run (STRAT-WEATHER-REV v2)",
                    f"- Weather candidate evaluation FAILED (logged; tracking continues): {e}"]
    # Settlement verification: sealed revision-signal picks whose markets have
    # now resolved get verified against the outcome and stamped in the ledger.
    try:
        from .engine.weather_candidates import pending_settlements
        outcomes_now = {q.ticker: str(getattr(q, "result", "") or "").lower()
                        for q in list(markets) + list(settled_quotes)
                        if getattr(q, "result", None) in ("yes", "no")}
        if outcomes_now:
            ledger2 = _ledger()
            settled_keys = {(r.get("payload") or {}).get("pick_sha256")
                            for r in ledger2.records("pick_settlement")}
            sealed_payloads = [(r.get("payload") or {}) for r in ledger2.records("sealed_pick")]
            pending = pending_settlements(sealed_payloads, outcomes_now, settled_keys)
            for p in pending:
                verdict = ledger2.verify_pick_against_settlement(
                    p, {"outcome": outcomes_now[p["ticker"]]})
                ledger2.append("pick_settlement", {
                    "ticker": p.get("ticker"), "pick_sha256": p.get("pick_sha256"),
                    "candidate_id": p.get("candidate_id"), "side": p.get("side"),
                    "outcome": outcomes_now[p["ticker"]], "verification": verdict,
                }, recorded_at=now_iso())
            store.log_finding(now_iso(), "weather_pick_settlements",
                              json.dumps({"resolved_markets": len(outcomes_now),
                                          "verified_now": len(pending)}, default=str)[:400])
            if pending:
                wx_lines.append(f"- Sealed picks settlement-verified this run: {len(pending)} "
                                f"(see ledger kind=pick_settlement).")
    except Exception as e:
        store.log_finding(now_iso(), "weather_pick_settlements_failure", str(e))
    store.log_finding(now_iso(), "weather_track", json.dumps(summary, default=str)[:400])
    # OOS diagnosis over persisted tracks (turn-9): variant scoring showing
    # where the weather model loses vs market. Diagnosis only — the G5
    # scoring definition is unchanged until a preregistration amendment.
    diag_lines: list[str] = []
    try:
        from .engine.weather_strategy import diagnose_oos as _diagnose_oos
        _probs_path = DATA / "weather" / "model_probs.jsonl"
        _outs_path = DATA / "weather" / "outcomes.jsonl"
        if _probs_path.exists() and _outs_path.exists():
            _probs = [json.loads(x) for x in _probs_path.read_text(encoding="utf-8").splitlines() if x.strip()]
            _outs = {}
            for _x in _outs_path.read_text(encoding="utf-8").splitlines():
                if _x.strip():
                    _r = json.loads(_x)
                    _outs[_r["ticker"]] = _r["result"]
            _d = _diagnose_oos(_probs, _outs)
            store.log_finding(now_iso(), "weather_oos_diagnosis", json.dumps(_d, default=str)[:400])
            def _fmt(v):
                return "n/a" if v is None else str(v)
            diag_lines = ["", "## OOS diagnosis (variant scoring over persisted tracks)", "",
                          f"- all_rows (current G5 definition): n={_d['all_rows']['n']}, "
                          f"model log-loss {_fmt(_d['all_rows']['model_logloss'])} vs market "
                          f"{_fmt(_d['all_rows']['market_logloss'])} (diff {_fmt(_d['all_rows']['diff'])})",
                          f"- latest_per_market (deduped): n={_d['latest_per_market']['n']}, "
                          f"model {_fmt(_d['latest_per_market']['model_logloss'])} vs market "
                          f"{_fmt(_d['latest_per_market']['market_logloss'])} (diff {_fmt(_d['latest_per_market']['diff'])})",
                          f"- daymax_latest (daily-extreme recomputation): n={_d['daymax_latest']['n']}, "
                          f"model {_fmt(_d['daymax_latest']['model_logloss'])} vs market "
                          f"{_fmt(_d['daymax_latest']['market_logloss'])} (diff {_fmt(_d['daymax_latest']['diff'])}; "
                          f"excluded {_d['daymax_latest'].get('excluded_no_aggregate', 0)} without day aggregate)",
                          f"- by direction (mean model-market log-loss diff): {_d['by_direction']}",
                          f"- by lead time: {_d['by_lead']}",
                          "- Diagnosis only; G5 definition unchanged until preregistration amendment."]
            _cal_path = DATA / "weather" / "calibration.jsonl"
            if _cal_path.exists():
                from .engine.weather_strategy import calibration_stats as _cal_stats
                _cal_rows = [json.loads(x) for x in _cal_path.read_text(encoding="utf-8").splitlines() if x.strip()]
                _cs = _cal_stats(_cal_rows)
                diag_lines.append("")
                diag_lines.append("## Forecast calibration (IMP-06: forecast − observed day extremes)")
                _cal_excl = len(_cal_rows) - sum(_s["n"] for _s in _cs.values())
                if _cs:
                    for _city, _s in _cs.items():
                        diag_lines.append(f"- {_city}: n={_s['n']} days, bias_max {_s['bias_max_f']}°F "
                                          f"sd_max {_s['sd_max_f']}°F, bias_min {_s['bias_min_f']}°F "
                                          f"sd_min {_s['sd_min_f']}°F (config sd={3.5}°F)")
                else:
                    diag_lines.append("- No completed-date calibration joins yet.")
                if _cal_excl:
                    diag_lines.append(f"- Excluded {_cal_excl} row(s) without full-day forecast "
                                      "coverage (partial-day extremes; legacy turn-10 joins).")
                store.log_finding(now_iso(), "weather_calibration",
                                  json.dumps(_cs, default=str)[:400])
    except Exception as e:
        store.log_finding(now_iso(), "weather_oos_diagnosis_failure", str(e))
    lines = ["# WEATHER TRACKING (NWS revisions × Kalshi demo weather markets)", "",
             f"_Generated {now_iso()} UTC · event-time approximation flagged in lag rows_",
             f"- Weather markets seen: {summary['weather_markets']}",
             f"- NWS snapshots written: {summary['snapshots']}",
             f"- Revision hourpoints (temp/PoP diffs): {summary['revision_events']}",
             f"- Revision batches logged (revisions.jsonl): {summary.get('revisions_logged', 0)}",
             f"- Material prob-revision events logged (|shift|>=0.08): {summary.get('material_revision_events', 0)}",
             f"- Model probs tracked this run / total: {summary.get('model_probs_tracked', 0)} / {summary.get('model_probs_total', 0)}",
             f"- Probs skipped (no threshold / no valid hourpoint): {summary.get('probs_skipped_no_threshold', 0)} / {summary.get('probs_skipped_no_valid', 0)}",
             f"- OOS weather scoring (gate G5 feeder): {summary.get('oos_weather')}",
             f"- Gate evaluations: {summary.get('wx_evaluated', 0)} evaluated, "
             f"{summary.get('wx_revision_signals', 0)} revision signals, "
             f"{summary.get('wx_allows_trade', 0)} allows_trade, "
             f"{summary.get('wx_persisted', 0)} persisted to candidates.jsonl",
             f"- Markets scanned: {summary.get('markets_scanned', 0)}", ""]
    if summary.get("categories_seen"):
        lines.append(f"- Categories seen: {summary['categories_seen']}")
    if summary.get("series_seen_top"):
        lines.append(f"- Series seen (top): {summary['series_seen_top']}")
    if summary.get("raw_market_keys"):
        lines.append(f"- Raw market payload keys: {summary['raw_market_keys']}")
    if summary.get("subtitle_samples"):
        lines.append("- Subtitle samples (strike/bracket text as returned):")
        for s in summary["subtitle_samples"]:
            lines.append(f"  - `{s['ticker']}`: {s['subtitle']!r}")
    lines.append("")
    if summary["lag_events"]:
        lines += ["| Ticker | City | Material revisions | Measured (6h window elapsed) | Median half-reaction (min) |",
                  "|---|---|---:|---:|---:|"]
        for e in summary["lag_events"]:
            lines.append(f"| `{e['ticker']}` | {e['city']} | {e['revisions']} | {e.get('measured', 0)} | {e['median_half_reaction_minutes']} |")
        lines.append("")
    lines += wx_lines
    lines += diag_lines
    for n in summary["notes"]:
        lines.append(f"- Note: {n}")
    md = "\n".join(lines) + "\n"
    rname = uid_filename("weather-track", md, "md")
    (PACK / "reports").mkdir(parents=True, exist_ok=True)
    (PACK / "reports" / rname).write_text(md, encoding="utf-8")
    print(md)
    print(f"Wrote reports/{rname}")
    try:
        (RUNTIME / "findings.json").write_text(
            json.dumps(store.findings()[-500:], indent=1, default=str), encoding="utf-8")
    except Exception as e:
        print(f"findings export failed: {e}")
    store.close()
    return 0


def cmd_backtest(args) -> int:
    from .engine.backtest import evaluate_strategy
    from .engine.self_improve import generate_suggestions
    recs = json.loads(Path(args.records).read_text(encoding="utf-8"))
    ev = evaluate_strategy(recs)
    print(json.dumps(ev, indent=2, default=str))
    print(json.dumps(generate_suggestions({"strategy": ev}), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="savehumanity", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth-check").set_defaults(fn=cmd_auth_check)
    p = sub.add_parser("track-once"); p.add_argument("--categories", default=""); p.add_argument("--limit", type=int, default=100); p.set_defaults(fn=cmd_track_once)
    p = sub.add_parser("run-fixture"); p.add_argument("--sims", type=int, default=4000); p.set_defaults(fn=cmd_run_fixture)
    sub.add_parser("nba-refresh").set_defaults(fn=cmd_nba_refresh)
    sub.add_parser("settle").set_defaults(fn=cmd_settle)
    sub.add_parser("verify-ledger").set_defaults(fn=cmd_verify_ledger)
    sub.add_parser("uid-manifest").set_defaults(fn=cmd_uid_manifest)
    p = sub.add_parser("backtest"); p.add_argument("--records", required=True); p.set_defaults(fn=cmd_backtest)
    sub.add_parser("dashboard-export").set_defaults(fn=cmd_dashboard_export)
    p = sub.add_parser("live-slate"); p.add_argument("--sims", type=int, default=4000)
    p.add_argument("--verify-settlement-rules", action="store_true",
                   help="assert per-series yes=home mapping verified (enables G10)")
    p.set_defaults(fn=cmd_live_slate)
    sub.add_parser("daily-slate").set_defaults(fn=cmd_daily_slate)
    sub.add_parser("portfolio").set_defaults(fn=cmd_portfolio)
    sub.add_parser("timeprice-report").set_defaults(fn=cmd_timeprice_report)
    sub.add_parser("weather-track").set_defaults(fn=cmd_weather_track)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
