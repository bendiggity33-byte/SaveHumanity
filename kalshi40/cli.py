"""Command line entry points: ``python3 -m kalshi40 <command>``.

Commands
--------
``audit``    load every source, build the event universe, print coverage.
``run``      pre-register the frozen roster, run the tournament, record the
             leaderboard run. Writes ``research/kalshi40/runs/run__*.json``.
``report``   regenerate every markdown artefact from the latest run.
``all``      ``run`` then ``report`` (the normal session command).
``verify``   re-hash every stored pre-registration and every leaderboard run.

No command places an order, opens a socket, or needs a credential.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import SESSION_ID, __version__
from . import deflated as DFL
from . import leaderboard as LB
from . import prereg as PR
from . import calibration as CAL
from . import sweeps as SW
from .archive import load_archive
from .backtest import run_strategy, tournament
from .events import build_events, build_settlement_events, event_summary
from .labels import complement_conflicts, label_audit, load_labels
from .report import write_all
from .strategies import EXIT_SETTLE, build_roster

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "kalshi40"
LATEST_RUN = OUT / "latest_run.json"


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_universe():
    """Load archive → labels → both event sets. Single source of truth.

    Complementary-market conflicts (the same two-sided event resolving the same
    way twice) disqualify both tickers from the settlement study rather than
    being silently averaged in.
    """
    archive = load_archive()
    labels = load_labels(archive)
    disputed = {t for c in complement_conflicts(archive, labels) for t in c["tickers"]}
    horizon_events = build_events(archive, labels)
    settle_events = build_settlement_events(archive, labels, exclude_tickers=disputed)
    return archive, labels, horizon_events, settle_events


def cost_stats(events) -> dict:
    """Measured cost of a round trip, so the report quotes data, not folklore."""
    from statistics import median

    from .execution import effective_fee_per_contract, entry_price, exit_price

    if not events:
        return {}
    spreads = [e.spread for e in events]
    round_trip = []
    for event in events:
        q = event.quote()
        buy = entry_price("yes", q)
        sell = exit_price("yes", q)
        if buy is None or sell is None:
            continue
        # cost of opening and immediately closing at the same book
        round_trip.append((buy - sell) + 2 * effective_fee_per_contract(buy))
    asks = [e.yes_ask for e in events]
    return {
        "median_spread_usd": round(median(spreads), 4),
        "median_round_trip_cost_usd": round(median(round_trip), 4) if round_trip else None,
        "median_yes_ask": round(median(asks), 4),
        "round_trip_cost_pct_of_price": (
            round(median(round_trip) / median(asks), 4)
            if round_trip and median(asks) > 0 else None
        ),
        "n_events": len(round_trip),
    }


def audit_payload(archive, labels, horizon_events, settle_events) -> dict:
    summary = archive.summary()
    l_audit = label_audit(labels, archive)
    h_summary = event_summary(horizon_events)
    s_summary = event_summary(settle_events)
    # S-40-02 diagnosis: why so few labelled markets reach the settlement
    # universe. Counted here so the generated docs quote the audit, not memory.
    settle_tickers = {e.ticker for e in settle_events}
    zero_quote = sum(
        1 for tk in labels
        if archive.series.get(tk) is not None and not archive.series[tk].quotes)
    settlement_coverage = {
        "labels": len(labels),
        "labels_with_series": sum(1 for tk in labels if tk in archive.series),
        "labels_zero_quotes": zero_quote,
        "tickers_in_settlement_universe": len(settle_tickers),
        "labels_excluded_from_settlement_universe": len(labels) - len(settle_tickers),
    }
    return {
        "version": __version__,
        "tickers": summary["tickers"],
        "quotes": summary["quotes"],
        "prints": summary["prints"],
        "sources": summary["row_counts"],
        "span_hours": summary["span_hours"],
        "first_ts": summary["first_ts"],
        "last_ts": summary["last_ts"],
        "categories": summary["categories"],
        "n_categories": len(summary["categories"]),
        "events": h_summary["events"],
        "event_tickers": h_summary.get("tickers", 0),
        "event_categories": h_summary.get("categories", {}),
        "settlement_events": s_summary["events"],
        "settlement_markets": s_summary.get("tickers", 0),
        "labels": l_audit["labels"],
        "labels_with_series": l_audit["with_price_series"],
        "label_categories": ", ".join(l_audit["by_category"].keys()),
        "label_sources": l_audit["by_source"],
        "label_conflicts": l_audit["conflicts"],
        "yes_share": l_audit["yes_share"],
        "settlement_coverage": settlement_coverage,
        "cost_stats": cost_stats(horizon_events),
    }


def cmd_audit(_args) -> int:
    archive, labels, horizon_events, settle_events = build_universe()
    payload = audit_payload(archive, labels, horizon_events, settle_events)
    print(json.dumps(payload, indent=1, default=str)[:6000])
    return 0


def cmd_run(args) -> int:
    archive, labels, horizon_events, settle_events = build_universe()
    audit = audit_payload(archive, labels, horizon_events, settle_events)

    roster = build_roster()
    prereg = PR.build(roster, SESSION_ID)
    prereg_path = PR.write(prereg)
    print(f"pre-registered {prereg.n_configurations} strategies -> "
          f"{prereg_path.relative_to(ROOT)} (digest {prereg.digest[:16]})")

    fee_rate = args.fee_rate
    slippage = args.slippage
    n_boot = args.bootstrap
    null_draws = args.null_draws

    horizon_roster = [s for s in roster if s.exit_rule != EXIT_SETTLE]
    settle_roster = [s for s in roster if s.exit_rule == EXIT_SETTLE]

    print(f"scoring {len(horizon_roster)} horizon strategies on "
          f"{len(horizon_events):,} events...")
    t_horizon = tournament(
        horizon_roster, horizon_events,
        fee_rate=fee_rate, slippage=slippage,
        n_boot=n_boot, include_ablations=not args.no_ablations,
        null_draws=null_draws,
    )
    print(f"scoring {len(settle_roster)} settlement strategies on "
          f"{len(settle_events):,} events...")
    t_settle = tournament(
        settle_roster, settle_events,
        fee_rate=fee_rate, slippage=slippage,
        n_boot=n_boot, include_ablations=not args.no_ablations,
        null_draws=null_draws,
    )

    merged = {
        "events": {"horizon": len(horizon_events), "settlement": len(settle_events)},
        "fee_rate": fee_rate,
        "slippage": slippage,
        "results": t_horizon["results"] + t_settle["results"],
    }
    merged["results"].sort(key=lambda r: (-r["metrics"]["roi"], r["metrics"]["p_value"]))

    # --- parameter sweeps (second axis of the gate experiment) -----------
    sweep_targets = [
        "K40-MOM-JUMP-H5", "K40-REV-JUMP-H5", "K40-FLOW-FOLLOW-H5",
        "K40-MAKER-FLOW-H5", "K40-EXTREME-FADE-H20",
    ]
    sweep_results = {}
    for sid in sweep_targets:
        strategy = next((s for s in horizon_roster if s.sid == sid), None)
        if strategy is None:
            continue
        sweep_results[sid] = SW.run_all(strategy, horizon_events)

    calibration = CAL.study(settle_events)

    n_tests = (sum(len(s.ladder) + 1 for s in roster)
               + sum(SW.n_configurations(s) for s in roster if s.sid in sweep_results))
    # --- deflated Sharpe (S-40-03): re-attach over the FULL search count,
    # sweeps included. The tournament-level pass used roster ladders only;
    # this is the number the report and leaderboard quote. Analysis only —
    # signals, gates and execution are untouched, so no version bump.
    dsr_summary = DFL.attach_deflated_sharpe(merged["results"], n_trials=n_tests)
    board = LB.record_run(
        merged,
        universe_version=PR.UNIVERSE["version"],
        execution_version=PR.EXECUTION["version"],
        prereg_digest=prereg.digest,
        session=SESSION_ID,
        event_summary={
            "horizon_events": len(horizon_events),
            "settlement_events": len(settle_events),
            "tickers": audit["tickers"],
            "labels": audit["labels"],
        },
        n_tests=n_tests,
    )
    print(f"leaderboard updated: {board['n_entries']} entries, "
          f"{len(board['runs'])} runs")

    run = {
        "version": __version__,
        "session": SESSION_ID,
        "branch": SESSION_ID,
        "stamp": _stamp(),
        "prereg_digest": prereg.digest,
        "prereg_path": str(prereg_path.relative_to(ROOT)),
        "universe_version": PR.UNIVERSE["version"],
        "execution_version": PR.EXECUTION["version"],
        "fee_rate": fee_rate,
        "slippage": slippage,
        "n_tests": n_tests,
        "deflated_sharpe": dsr_summary,
        "audit": audit,
        "tournament": merged,
        "sweeps": sweep_results,
        "calibration": calibration,
        "board": board,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    with open(LATEST_RUN, "w", encoding="utf-8") as handle:
        json.dump(run, handle, indent=1, sort_keys=True, default=str)
        handle.write("\n")
    print(f"wrote {LATEST_RUN.relative_to(ROOT)}")

    ordered = sorted(merged["results"],
                     key=lambda r: (0 if r["metrics"]["n_trades"] >= LB.MIN_RANK_TRADES else 1,
                                    -r["metrics"]["roi"]))
    for result in ordered:
        m = result["metrics"]
        dsr = (result.get("deflated") or {}).get("dsr")
        dsr_text = f"dsr={dsr:.3f}" if dsr is not None else "dsr=  n/a"
        print(f"  {result['key']:26s} n={m['n_trades']:6d} roi={m['roi']:+.3f} "
              f"oos={result['walk_forward']['out_of_sample']['roi']:+.3f} "
              f"p={m['p_value']:.3f} {dsr_text}")
    return 0


def cmd_report(_args) -> int:
    if not LATEST_RUN.exists():
        print("no run found — execute `python3 -m kalshi40 run` first", file=sys.stderr)
        return 2
    run = json.load(open(LATEST_RUN, encoding="utf-8"))
    # always re-read the live board so the report reflects every recorded run
    run["board"] = LB.load_board()
    written = write_all(run)
    for key, path in written.items():
        print(f"  {key:16s} {path}")
    return 0


def cmd_all(args) -> int:
    code = cmd_run(args)
    if code != 0:
        return code
    return cmd_report(args)


def cmd_verify(_args) -> int:
    preregs = PR.verify_all()
    bad = [p for p in preregs if not p["intact"]]
    board = LB.load_board()
    runs = board.get("runs", [])
    history_lines = 0
    if LB.HISTORY_PATH.exists():
        with open(LB.HISTORY_PATH, encoding="utf-8") as handle:
            history_lines = sum(1 for _ in handle)
    print(json.dumps({
        "preregistrations": len(preregs),
        "preregistrations_intact": len(preregs) - len(bad),
        "preregistrations_broken": bad,
        "leaderboard_entries": board.get("n_entries", 0),
        "leaderboard_runs": len(runs),
        "history_rows": history_lines,
    }, indent=1))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kalshi40", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("audit", help="data coverage report").set_defaults(func=cmd_audit)
    for name, func in (("run", cmd_run), ("all", cmd_all)):
        p = sub.add_parser(name, help="run the tournament")
        p.add_argument("--fee-rate", type=float, default=0.07)
        p.add_argument("--slippage", type=float, default=0.0)
        p.add_argument("--bootstrap", type=int, default=800)
        p.add_argument("--null-draws", type=int, default=200)
        p.add_argument("--no-ablations", action="store_true")
        p.set_defaults(func=func)
    sub.add_parser("report", help="regenerate markdown reports").set_defaults(func=cmd_report)
    sub.add_parser("verify", help="re-hash pre-registrations").set_defaults(func=cmd_verify)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
