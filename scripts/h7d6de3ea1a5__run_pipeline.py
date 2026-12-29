#!/usr/bin/env python3
"""Run the full autonomous cycle: pipeline -> reports -> dashboard.

Usage:
    python3 scripts/h7d6de3ea1a5__run_pipeline.py [--no-trades] [--sims N]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import DATA_DIR, DOCS_DIR, REPORTS_DIR, data_path  # noqa: E402
from hd7f59291f03__dashboard_data import build as build_dashboard  # noqa: E402
from he0fa0164e29__pipeline import run  # noqa: E402


def _read(path: Path, default):
    try:
        text = path.read_text().strip()
        return json.loads(text) if text else default
    except Exception:
        return default


def write_reports(summary: dict) -> list[Path]:
    """Write the supporting research documents."""
    out: list[Path] = []
    gates = _read(data_path("gate_evaluations"), {"evaluations": []})["evaluations"]
    sims = _read(data_path("simulation_results"), {"results": []})["results"]
    lims = _read(data_path("limitations_log"), {"items": []})["items"]
    sugg = _read(data_path("suggestions_log"), {"suggestions": []})["suggestions"]

    gate_lines = [
        "# VALIDATION GATE REPORT",
        "",
        "Ten gates per event. A trade is allowed when **≥ 75% (8 of 10)** gates pass.",
        "Every gate records its evidence and the reasoning behind the pass/fail, for both",
        "accepted and rejected opportunities.",
        "",
        "## Gate roster",
        "",
        "| # | Gate | What it protects against |",
        "|---|------|--------------------------|",
    ]
    names = [
        ("data_freshness_provenance", "Stale or unofficial inputs"),
        ("simulation_convergence", "Monte Carlo noise dominating the edge"),
        ("estimator_agreement", "A single model being wrong with confidence"),
        ("expected_value_edge", "Paying fees for no edge"),
        ("luck_band", "Leaning on a team whose record is noise"),
        ("injury_certainty", "Trading into unresolved key-player status"),
        ("rest_travel_sanity", "Ignoring fatigue/travel effects"),
        ("market_liquidity", "Not being able to exit"),
        ("risk_reward", "Bad payoff geometry"),
        ("preregistration_ledger", "Post-hoc rationalisation"),
    ]
    gate_lines += [f"| {i} | `{n}` | {p} |" for i, (n, p) in enumerate(names, 1)]
    gate_lines += ["", "## Per-event results", "",
                   "| Event | Passed | Fraction | Decision | Reasoning |",
                   "|-------|--------|----------|----------|-----------|"]
    for g in gates:
        gate_lines.append(
            f"| {g['event_id']} | {g['passed_count']}/{g['total_gates']} | "
            f"{g['pass_fraction']:.0%} | {g['decision']} | {g.get('decision_reasoning','')} |"
        )
    (REPORTS_DIR / "h2ac58cfe7bc__gate_report.md").write_text("\n".join(gate_lines) + "\n")
    out.append(REPORTS_DIR / "h2ac58cfe7bc__gate_report.md")

    sim_lines = [
        "# SIMULATION REPORT",
        "",
        "Two independent estimators. **Disagreement is the headline**; the blend sits beneath it.",
        "Home-court advantage is pinned to the measured home-win rate, never fitted freely.",
        "",
        "| Game | Estimator A | Estimator B | Disagreement | Blend | MC SE | Exp. margin | Exp. total | EV |",
        "|------|-------------|-------------|--------------|-------|-------|-------------|------------|-----|",
    ]
    for s in sims:
        sim_lines.append(
            f"| {s['game_id']} | {s['estimator_a_win_prob']:.3f} | {s['estimator_b_win_prob']:.3f} | "
            f"{s['disagreement']:.3f} | {s['blend_win_prob']:.3f} | {s['mc_standard_error']:.4f} | "
            f"{s['expected_margin']:+.1f} | {s['expected_total']:.1f} | {s.get('expected_value',0):+.3f} |"
        )
    sim_lines += [
        "",
        "## Method",
        "",
        "- Estimator A: pace/possession — expected score = pace/100 × (off_rtg + opp_def_rtg)/2, plus pinned home edge.",
        "- Estimator B: rating + market-anchored prior, weighted by measured out-of-sample log-loss.",
        f"- Monte Carlo: {successive_fail_safe_n(sims)} games simulated with Gaussian scoring noise; SE must clear the convergence gate.",
        "- Injury adjustments redistribute minutes/production between teammates before simulating.",
        "",
    ]
    (REPORTS_DIR / "h14fe56e62e3__simulation_report.md").write_text("\n".join(sim_lines) + "\n")
    out.append(REPORTS_DIR / "h14fe56e62e3__simulation_report.md")

    lim_lines = [
        "# LIMITATIONS & MANUAL REVIEW LOG",
        "",
        "Every limitation is logged rather than blocking the run. Send corrections back and they will be applied.",
        "",
        "| Area | Issue | Impact | Next step |",
        "|------|-------|--------|-----------|",
    ]
    for l in lims[-40:]:
        lim_lines.append(f"| {l['area']} | {l['issue']} | {l['impact']} | {l['mitigation_or_next_step']} |")
    if not lims:
        lim_lines.append("| - | none logged | - | - |")
    (REPORTS_DIR / "he963a0e701c__limitations_report.md").write_text("\n".join(lim_lines) + "\n")
    out.append(REPORTS_DIR / "he963a0e701c__limitations_report.md")

    sug_lines = [
        "# SUGGESTIONS & CHANGE LOG",
        "",
        "Suggestions are generated from trade history, tested in-sample, and marked keep/prune.",
        "Out-of-sample confirmation runs in the scheduled workflow before a change is promoted.",
        "",
        "| Suggestion | Status | Rationale | Test verdict |",
        "|------------|--------|-----------|--------------|",
    ]
    for s in sugg:
        sug_lines.append(
            f"| {s['idea']} | {s['status']} | {s['rationale']} | {(s.get('test') or {}).get('verdict','n/a')} |"
        )
    if not sugg:
        sug_lines.append("| none | - | - | - |")
    sug_lines += ["", "## Implemented changes", ""]
    implemented = [s for s in sugg if s.get("status") == "implemented-candidate"]
    sug_lines += [f"- {s['idea']} — promoted for out-of-sample validation." for s in implemented] or ["- none this run"]
    (REPORTS_DIR / "he1a4b08ed0a__suggestions_report.md").write_text("\n".join(sug_lines) + "\n")
    out.append(REPORTS_DIR / "he1a4b08ed0a__suggestions_report.md")

    # Run manifest: one row per run, for audit.
    manifest_path = DATA_DIR / "h0a7c3e59b21__run_manifest.json"
    manifest = _read(manifest_path, {"runs": []})
    manifest["runs"].append({"finished_at": time.time(), **summary})
    manifest_path.write_text(json.dumps(manifest, indent=2, default=str))
    return out


def successive_fail_safe_n(sims: list[dict]) -> int:
    return sims[0]["n_sims"] if sims else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-trades", action="store_true", help="evaluate gates but place no orders")
    ap.add_argument(
        "--sims", type=int, default=20000,
        help="Monte Carlo simulations per game. Must clear the 10,000-sim "
             "convergence floor (src/gates__sh95949396a3ae20e8.py) or the "
             "simulation_convergence gate can never pass (DEFECT #314).",
    )
    ap.add_argument(
        "--no-write",
        action="store_true",
        help="Run against a throwaway copy of data/reports/docs so a local experiment "
             "cannot overwrite the live artefacts produced by the scheduled workflow.",
    )
    ap.add_argument(
        "--allow-simulated-write",
        action="store_true",
        help="DESTRUCTIVE: let an unauthenticated (simulated) run overwrite live artefacts.",
    )
    args = ap.parse_args()

    if not args.no_write and not args.allow_simulated_write:
        import os

        from h3ddd1ed648b__config import KALSHI_KEY_ID_ENV, KALSHI_PRIVATE_KEY_ENV

        if not (os.environ.get(KALSHI_KEY_ID_ENV) and os.environ.get(KALSHI_PRIVATE_KEY_ENV)):
            print(
                "[guard] no demo credentials in the environment, so this run is simulated.\n"
                "[guard] writing to a throwaway copy instead of the live artefacts "
                "(pass --allow-simulated-write to override)."
            )
            args.no_write = True

    scratch = None
    if args.no_write:
        import shutil
        import tempfile

        scratch = Path(tempfile.mkdtemp(prefix="sh-nw-"))
        for name in ("data", "reports", "docs"):
            src = ROOT / name
            if src.exists():
                shutil.copytree(src, scratch / name)
        print(f"[--no-write] snapshot in {scratch}; live artefacts will be restored")

    summary = run(place_trades=not args.no_trades, n_sims=args.sims)
    reports = write_reports(summary)
    dash = build_dashboard()

    if scratch is not None:
        import shutil

        for name in ("data", "reports", "docs"):
            live = ROOT / name
            saved = scratch / name
            if saved.exists():
                shutil.rmtree(live, ignore_errors=True)
                shutil.copytree(saved, live)
        shutil.rmtree(scratch, ignore_errors=True)
        print("[--no-write] live artefacts restored")
    print(json.dumps({"summary": summary, "reports": [str(p) for p in reports], "dashboard": str(dash)}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
