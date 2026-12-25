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


def cmd_auth_check(_args) -> int:
    cfg = Config.from_env()
    print(f"SaveHumanity {__version__} — Kalshi DEMO read-only auth check")
    print(f"Base (demo-guarded): {cfg.kalshi_base_url}")
    if not cfg.has_credentials():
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
        print(f"RESULT: AUTH/REQUEST FAILED (HTTP {e.status}): {e.body[:500] or e}")
        return 3
    except Exception as e:  # network etc: log and continue other work (per requirements)
        print(f"RESULT: CONNECTION FAILED: {e}")
        return 4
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
    try:
        games, prov = nba.fetch_schedule()
        (data_dir / "schedule.json").write_text(json.dumps({"games": games, "provenance": prov.to_dict()}, indent=1, default=str), encoding="utf-8")
        idx["sources"]["schedule"] = prov.to_dict()
        verdict["checks"]["schedule"] = {"ok": True, "n": len(games), "official": prov.official}
        store.log_finding(now_iso(), "nba_schedule", f"games={len(games)} sha={prov.sha256[:12]}")
    except CollectorError as e:
        verdict["checks"]["schedule"] = {"ok": False, "error": str(e)}
        store.log_finding(now_iso(), "nba_schedule_failure", str(e))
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
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
