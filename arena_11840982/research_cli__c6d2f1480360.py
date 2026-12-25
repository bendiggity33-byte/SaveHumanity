#!/usr/bin/env python3
"""Command-line entry point for the isolated SaveHumanity research module."""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any, Mapping

from research_core__3810383b529b import (
    HashChainLedger,
    PreregistrationStore,
    analyze_time_price,
    assess_opportunity,
    generate_trade_report,
    simulate_game,
    unique_filename,
    utc_now,
)
from kalshi_demo__7c57a83984d0 import auth_check_from_environment
from research_features__7778d077b1d1 import (
    analyze_weather_revisions,
    price_daily_parlay,
    schedule_rest_features,
    walk_forward_backtest,
)

HERE = Path(__file__).resolve().parent
DEFAULT_FIXTURE = HERE / "fixtures" / "synthetic_slate__e34cd6152c4c.json"
DEFAULT_ARTIFACTS = HERE / "artifacts"


def _repo_relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(HERE.parent))
    except ValueError:
        return str(path)


def make_synthetic_fixture() -> dict[str, Any]:
    """Create an explicitly non-official fixture for code-path testing only."""
    teams = ["Synthetic Alpha", "Synthetic Beta", "Synthetic Gamma", "Synthetic Delta"]
    games = []
    for index in range(36):
        home = teams[index % len(teams)]
        away = teams[(index + 1) % len(teams)]
        home_score = 96 + (index * 7) % 19 + (3 if index % 3 == 0 else 0)
        away_score = 94 + (index * 11) % 21
        games.append({
            "event_id": f"SYNTHETIC-HIST-{index + 1:03d}",
            "date": f"2026-11-{(index % 28) + 1:02d}",
            "home_team": home,
            "away_team": away,
            "home_score": home_score,
            "away_score": away_score,
            "quarter_scores": {"home": [24, 25, 24, home_score - 73], "away": [23, 24, 25, away_score - 72]},
            "status": "final",
            "source_verified": False,
            "synthetic": True,
            "source_url": "synthetic-fixture-not-official",
        })
    events = [
        {
            "event_id": "SYNTHETIC-NBA-001",
            "sport": "NBA",
            "event_type": "full_game",
            "home_team": "Synthetic Alpha",
            "away_team": "Synthetic Beta",
            "target_team": "Synthetic Alpha",
            "target_is_home": True,
            "start_time": "2026-12-26T00:00:00Z",
            "data_timestamp": "2026-12-25T21:00:00Z",
            "source_verified": False,
            "synthetic": True,
            "settled": False,
            "final_score_verified": False,
            "market": {"yes_price_cents": 58, "volume": 500, "open_interest": 200},
            "backtest": {"out_of_sample": True, "source_verified": False, "sample_size": 40, "log_loss": 0.60, "roi": 0.08, "synthetic": True},
            "risk": {"max_units": 1, "max_notional_usd": 10},
        },
        {
            "event_id": "SYNTHETIC-NFL-001",
            "sport": "NFL",
            "event_type": "full_game",
            "home_team": "Synthetic Gamma",
            "away_team": "Synthetic Delta",
            "target_team": "Synthetic Gamma",
            "target_is_home": True,
            "start_time": "2026-12-27T01:00:00Z",
            "data_timestamp": "2026-12-25T21:00:00Z",
            "source_verified": False,
            "synthetic": True,
            "settled": False,
            "final_score_verified": False,
            "market": {"yes_price_cents": 52, "volume": 250, "open_interest": 100},
            "backtest": {"out_of_sample": True, "source_verified": False, "sample_size": 40, "log_loss": 0.61, "roi": 0.04, "synthetic": True},
            "risk": {"max_units": 1, "max_notional_usd": 10},
        },
    ]
    return {
        "fixture_id": "SYNTHETIC-NOT-OFFICIAL-11840982",
        "synthetic": True,
        "source_verified": False,
        "as_of": "2026-12-25T21:00:00Z",
        "games": games,
        "events": events,
        "player_stats": {
            "player_id": "SYNTHETIC-PLAYER-001",
            "synthetic": True,
            "source_verified": False,
            "current_season": {"points_per_game": 21.0, "points_std": 5.0, "minutes_per_game": 32.0},
            "career_season": {"points_per_game": 18.0, "points_std": 6.0, "minutes_per_game": 29.0},
        },
        "price_observations": [
            {"event_id": "SYNTHETIC-NBA-001", "timestamp": "2026-12-25T20:00:00Z", "price_cents": 50},
            {"event_id": "SYNTHETIC-NBA-001", "timestamp": "2026-12-25T20:10:00Z", "price_cents": 52},
            {"event_id": "SYNTHETIC-NBA-001", "timestamp": "2026-12-25T20:20:00Z", "price_cents": 55},
            {"event_id": "SYNTHETIC-NBA-001", "timestamp": "2026-12-25T20:30:00Z", "price_cents": 44},
            {"event_id": "SYNTHETIC-NBA-001", "timestamp": "2026-12-25T20:40:00Z", "price_cents": 54},
        ],
    }


def load_or_create_fixture(path: Path) -> dict[str, Any]:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    fixture = make_synthetic_fixture()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return fixture


def _dashboard(fixture: Mapping[str, Any], assessments: list[Mapping[str, Any]], simulations: list[Mapping[str, Any]], report_name: str) -> str:
    """Render separate projection and bet surfaces with no shared data section."""
    projection_rows = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            html.escape(str(sim.get("event_id", sim.get("type", "simulation")))),
            html.escape(str(sim.get("type", ""))),
            html.escape(f"{100 * float(sim.get('target_win_probability', sim.get('selected_probability', 0))):.2f}%"),
            "yes" if sim.get("synthetic") else "no",
        )
        for sim in simulations
    ) or "<tr><td colspan='4'>No simulations</td></tr>"
    bet_rows = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}/{}</td><td>{}</td><td>{}</td></tr>".format(
            html.escape(str(a.get("event_id"))), html.escape(str(a.get("side"))),
            html.escape(str(a["validation"]["passed"])), html.escape(str(a["validation"]["total"])),
            html.escape(str(a["decision"])), html.escape("; ".join(a.get("concerns", [])) or "none"),
        )
        for a in assessments
    ) or "<tr><td colspan='5'>No gated candidates</td></tr>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity isolated research — projection and gated bets</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;background:#101827;color:#e5e7eb}}section{{margin:1.5rem 0;padding:1rem;border:1px solid #475569;border-radius:.5rem}}table{{border-collapse:collapse;width:100%}}th,td{{padding:.45rem;border-bottom:1px solid #475569;text-align:left;vertical-align:top}}th{{color:#93c5fd}}.warning{{color:#fbbf24}}.projection{{border-color:#38bdf8}}.bet{{border-color:#f59e0b}}a{{color:#93c5fd}}</style></head>
<body><h1>SaveHumanity — isolated research</h1>
<p class="warning"><strong>Synthetic fixture / paper research only.</strong> No real-money trades and no verified demo orders. Projection and bet surfaces are intentionally separate.</p>
<nav><a href="{html.escape(report_name)}">Detailed trade analysis report</a></nav>
<section class="projection"><h2>Projection — safe-to-publish research surface</h2>
<p>These are synthetic model outputs, not official statistics or betting recommendations.</p>
<table><thead><tr><th>Event</th><th>Type</th><th>Target probability</th><th>Synthetic</th></tr></thead><tbody>{projection_rows}</tbody></table></section>
<section class="bet"><h2>Bet — gated surface</h2>
<p>No order placement is implemented here. A candidate requires at least 75% of ten gates and mandatory provenance, positive value, risk, out-of-sample performance, and freshness gates.</p>
<table><thead><tr><th>Event</th><th>Side</th><th>Gates</th><th>Decision</th><th>Concerns</th></tr></thead><tbody>{bet_rows}</tbody></table></section>
<section><h2>Review questions</h2><ul><li>Do estimator disagreements predict out-of-sample error?</li><li>Which verified weather or injury revisions precede price moves?</li><li>Does one-unit sizing remain profitable after costs?</li><li>Can every pick hash be verified after official settlement?</li></ul></section>
</body></html>"""


def run_demo(fixture_path: Path, output_dir: Path) -> dict[str, Any]:
    fixture = load_or_create_fixture(fixture_path)
    if not fixture.get("synthetic"):
        raise ValueError("the demo command requires an explicitly synthetic fixture")
    output_dir.mkdir(parents=True, exist_ok=True)
    assessments: list[dict[str, Any]] = []
    simulations: list[dict[str, Any]] = []
    for event in fixture["events"]:
        simulation = simulate_game(
            fixture["games"], event["home_team"], event["away_team"],
            target_team=event["target_team"], target_is_home=event["target_is_home"],
            iterations=2000, seed=11840982,
            player_stats=fixture["player_stats"], player_team=event["home_team"],
            player_line=20.5, player_side="over",
        )
        simulation["event_id"] = event["event_id"]
        if simulation.get("player_prop"):
            simulation["player_prop"]["event_id"] = event["event_id"]
        simulations.append(simulation)
        assessment = assess_opportunity(
            event, fixture["games"], event["market"], side="YES",
            backtest=event["backtest"], risk=event["risk"], simulation=simulation,
            now=fixture["as_of"],
        )
        assessments.append(assessment)
    time_price = analyze_time_price(fixture.get("price_observations", []))
    report_name = "trade_analysis__9a3704836f8a.md"
    report_path = output_dir / report_name
    report_path.write_text(
        generate_trade_report(assessments, simulations, time_price, generated_at=utc_now(), data_as_of=fixture["as_of"]),
        encoding="utf-8",
    )
    dashboard_name = "dashboard__e48fda3a6bfd.html"
    (output_dir / dashboard_name).write_text(_dashboard(fixture, assessments, simulations, report_name), encoding="utf-8")

    ledger = HashChainLedger(output_dir / "audit_ledger__e0a46e7cdfda.jsonl")
    ledger.append("synthetic_research_run", {
        "fixture_id": fixture["fixture_id"], "synthetic": True, "demo_only": True,
        "assessment_count": len(assessments), "simulation_count": len(simulations),
        "orders_placed": 0,
    })
    verification = ledger.verify()
    prereg = PreregistrationStore(output_dir / "preregistrations").freeze({
        "strategy_id": "synthetic_research_only_11840982",
        "signal": "synthetic two-estimator disagreement and Monte Carlo output; no live signal",
        "thresholds": {"required_gate_pass_ratio": 0.75, "maximum_gates": 10, "units": 1},
        "universe": [event["event_id"] for event in fixture["events"]],
        "settlement_rule": "synthetic research only; no bet and no settlement",
    })
    manifest = {
        "session": "arena-11840982-savehumanity",
        "generated_at": utc_now(),
        "fixture_id": fixture["fixture_id"],
        "synthetic": True,
        "source_verified": False,
        "orders_placed": 0,
        "real_money_trades": 0,
        "ledger": verification,
        "preregistration_verified": prereg.get("sha256") is not None,
        "report": _repo_relative(report_path),
        "dashboard": _repo_relative(output_dir / dashboard_name),
        "limitations": [
            "Synthetic data is not official or verified.",
            "Kalshi demo credentials and outbound Kalshi access are unavailable locally.",
            "No order placement, live settlement, or WebSocket connection was tested.",
        ],
    }
    manifest_path = output_dir / unique_filename("run_manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "status": "synthetic_demo_complete",
        "assessments": len(assessments),
        "eligible_candidates": sum(a["decision"] == "DEMO_CANDIDATE" for a in assessments),
        "orders_placed": 0,
        "ledger_valid": verification["valid"],
        "report": str(report_path),
        "dashboard": str(output_dir / dashboard_name),
        "manifest": str(manifest_path),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    demo_parser = subparsers.add_parser("demo", help="run the explicitly synthetic end-to-end research demo")
    demo_parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURE)
    demo_parser.add_argument("--output", type=Path, default=DEFAULT_ARTIFACTS)
    auth_parser = subparsers.add_parser("auth-check", help="read-only Kalshi demo authentication check")
    auth_parser.add_argument("--json", action="store_true", help="accepted for consistent scripting")
    verify_parser = subparsers.add_parser("verify-ledger", help="verify a hash-chained JSONL ledger")
    verify_parser.add_argument("path", type=Path)
    time_parser = subparsers.add_parser("time-price", help="analyze a JSON array of price observations")
    time_parser.add_argument("path", type=Path)
    name_parser = subparsers.add_parser("unique-name", help="generate a Windows-safe unique filename")
    name_parser.add_argument("logical_name")
    backtest_parser = subparsers.add_parser("backtest", help="run chronological walk-forward analysis on a JSON record array")
    backtest_parser.add_argument("path", type=Path)
    backtest_parser.add_argument("--initial-train", type=int, default=30)
    backtest_parser.add_argument("--step", type=int, default=10)
    parlay_parser = subparsers.add_parser("parlay", help="screen 9-of-10 players and price a research parlay")
    parlay_parser.add_argument("path", type=Path)
    parlay_parser.add_argument("--rho", type=float, default=0.0)
    weather_parser = subparsers.add_parser("weather", help="analyze forecast revisions, actual errors, and price jumps")
    weather_parser.add_argument("path", type=Path)
    schedule_parser = subparsers.add_parser("schedule", help="compute rest features from a JSON schedule object")
    schedule_parser.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "demo":
        result = run_demo(args.fixture, args.output)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["ledger_valid"] else 1
    if args.command == "auth-check":
        result = auth_check_from_environment()
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("status") in {"success", "skipped"} else 1
    if args.command == "verify-ledger":
        result = HashChainLedger(args.path).verify()
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["valid"] else 1
    if args.command == "time-price":
        observations = json.loads(args.path.read_text(encoding="utf-8"))
        print(json.dumps(analyze_time_price(observations), indent=2, sort_keys=True))
        return 0
    if args.command == "backtest":
        records = json.loads(args.path.read_text(encoding="utf-8"))
        result = walk_forward_backtest(records, initial_train=args.initial_train, step=args.step)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if args.command == "parlay":
        players = json.loads(args.path.read_text(encoding="utf-8"))
        print(json.dumps(price_daily_parlay(players, args.rho), indent=2, sort_keys=True))
        return 0
    if args.command == "weather":
        observations = json.loads(args.path.read_text(encoding="utf-8"))
        print(json.dumps(analyze_weather_revisions(observations), indent=2, sort_keys=True))
        return 0
    if args.command == "schedule":
        payload = json.loads(args.path.read_text(encoding="utf-8"))
        result = schedule_rest_features(payload["schedule"], payload["team"], payload["target_date"])
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if args.command == "unique-name":
        print(unique_filename(args.logical_name))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
