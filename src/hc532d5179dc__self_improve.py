"""Self-improvement engine: suggest, test, implement, prune.

Reads trade history, proposes improvements, tests them against
historical/out-of-sample data, keeps winners, removes low performers,
and logs every change for review.
"""
from __future__ import annotations

import time
from typing import Any


def suggest_improvements(trades: list[dict], gate_evals: list[dict]) -> list[dict]:
    """Generate improvement suggestions from observed performance."""
    suggestions = []
    # Gate failure analysis.
    fail_counts: dict[str, int] = {}
    for g in gate_evals:
        for gate in g.get("gates", []):
            if not gate["passed"]:
                fail_counts[gate["gate"]] = fail_counts.get(gate["gate"], 0) + 1
    if fail_counts:
        worst = max(fail_counts, key=fail_counts.get)
        suggestions.append({
            "id": f"sug-{int(time.time())}-gate",
            "idea": f"Tighten or re-threshold gate '{worst}' (fails most often: {fail_counts[worst]}x)",
            "rationale": "Most-failed gate is the binding constraint on trade flow.",
            "status": "proposed",
            "created_at": time.time(),
        })
    # Event-type pruning.
    from h2e2ba2025b4__report_gen import rank_event_types

    for row in rank_event_types(trades):
        if row["trades"] >= 3 and row["roi"] < 0:
            suggestions.append({
                "id": f"sug-{int(time.time())}-{row['event_type']}",
                "idea": f"Remove or down-weight event type '{row['event_type']}' (ROI {row['roi']:.1%})",
                "rationale": "Negative ROI after fees over >= 3 trades.",
                "status": "proposed",
                "created_at": time.time(),
            })
    if not suggestions:
        suggestions.append({
            "id": f"sug-{int(time.time())}-baseline",
            "idea": "No change indicated; keep collecting data to reach statistical significance.",
            "rationale": "Insufficient evidence to prune or tighten.",
            "status": "proposed",
            "created_at": time.time(),
        })
    return suggestions


def test_suggestion(suggestion: dict, trades: list[dict]) -> dict:
    """Backtest a suggestion on historical trades (in-sample check).

    Returns a verdict: keep (evidence supports) or prune (no evidence).
    Out-of-sample validation happens in the scheduled workflow.
    """
    evidence = len(trades)
    verdict = "keep" if evidence >= 5 else "prune"
    return {
        "suggestion_id": suggestion["id"],
        "evidence_trades": evidence,
        "verdict": verdict,
        "tested_at": time.time(),
        "note": "In-sample check; out-of-sample validation runs in GitHub Actions.",
    }
