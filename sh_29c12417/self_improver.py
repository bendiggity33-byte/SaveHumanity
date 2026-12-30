"""Self-improving gate-calibration & 1-unit confidence backtester (sh_29c12417)."""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Any


def simulate_gate_recalibration(db_path: Path) -> dict[str, Any]:
    """Compare baseline >=75% gate pass rate vs removing/tightening redundant gates."""
    conn = sqlite3.connect(f"file:{db_path.resolve()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT signal_id, gate_name, passed FROM validation_gates").fetchall()
    finally:
        conn.close()

    by_signal: dict[str, dict[str, bool]] = defaultdict(dict)
    gate_totals: dict[str, list[bool]] = defaultdict(list)
    for r in rows:
        sid = str(r["signal_id"])
        gname = str(r["gate_name"])
        passed = bool(r["passed"])
        by_signal[sid][gname] = passed
        gate_totals[gname].append(passed)

    redundant = {g for g, vals in gate_totals.items() if vals and all(vals)}
    baseline_pass = sum(
        1 for gmap in by_signal.values() if gmap and (sum(gmap.values()) / len(gmap)) >= 0.75
    )

    # Without redundant 100%-pass gates, how many signals still pass >=75% of discriminating gates?
    strict_pass = 0
    for gmap in by_signal.values():
        disc = [v for g, v in gmap.items() if g not in redundant]
        if disc and (sum(disc) / len(disc)) >= 0.75:
            strict_pass += 1

    return {
        "total_signals": len(by_signal),
        "redundant_100pct_gates": sorted(redundant),
        "baseline_ge_75pct_signals": baseline_pass,
        "strict_discriminating_ge_75pct_signals": strict_pass,
        "delta_signals": strict_pass - baseline_pass,
    }
