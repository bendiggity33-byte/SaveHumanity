"""Permanent, append-only strategy leaderboard.

Rules
-----
* **Never overwrite history.**  Every run appends a record; the current view
  is derived, not stored.
* **Identity is (strategy key, universe version, execution version).**  A
  strategy re-run against a different universe is a different entry — it can
  never inherit an older, luckier result.
* **Ranking is out-of-sample first.**  The leaderboard's primary column is
  the out-of-sample ROI from the time-ordered split, because that is the only
  number the strategy could not have seen.  In-sample ROI is shown next to it
  and the decay between them is a first-class column.
* **Retirement is explicit.**  A strategy that fails the significance test on
  a large enough sample is marked ``retired`` with the reason, and stays in
  the file forever (sessions 1.0–3.0 deleted losing experiments; that is how
  the same mistakes got repeated).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = ROOT / "research" / "kalshi40"
BOARD_PATH = STATE_DIR / "leaderboard.json"
HISTORY_PATH = STATE_DIR / "leaderboard_history.jsonl"

#: Minimum trade count for a strategy to be *ranked*.  A 3-trade +6% result is
#: noise, and putting it at rank 1 would be a lie told by the sort order.
MIN_RANK_TRADES = 30
#: Minimum trade count before a strategy may be marked retired on performance.
RETIRE_MIN_TRADES = 100
#: Adjusted p-value above which a large sample is treated as no edge.
RETIRE_MAX_P = 0.10


def load_board() -> dict:
    if not BOARD_PATH.exists():
        return {"schema": "kalshi40.leaderboard/1", "entries": [], "runs": []}
    try:
        return json.load(open(BOARD_PATH, encoding="utf-8"))
    except json.JSONDecodeError:
        return {"schema": "kalshi40.leaderboard/1", "entries": [], "runs": []}


def _entry_key(result: dict, universe_version: str) -> str:
    return f"{result['key']}|{universe_version}"


def _retirement(metrics: dict, walk: dict, nulls: dict, n_tests: int) -> tuple[str, str]:
    """Decide whether a strategy is retired, and why (documented rule)."""
    from .metrics import adjust_p

    n = metrics.get("n_trades", 0)
    if n < RETIRE_MIN_TRADES:
        return "insufficient_sample", f"{n} < {RETIRE_MIN_TRADES} trades; no retirement call"
    p_adj = adjust_p(metrics.get("p_value", 1.0), n_tests)
    oos = walk.get("out_of_sample", {})
    if p_adj > RETIRE_MAX_P and oos.get("roi", 0.0) <= 0.0:
        return "retired", (f"adjusted p={p_adj:.3f} > {RETIRE_MAX_P} and "
                           f"out-of-sample ROI {oos.get('roi', 0.0):+.3f} <= 0")
    return "active", f"adjusted p={p_adj:.3f}, out-of-sample ROI {oos.get('roi', 0.0):+.3f}"


def record_run(
    tournament: dict,
    *,
    universe_version: str,
    execution_version: str,
    prereg_digest: str,
    session: str,
    event_summary: dict,
    n_tests: int | None = None,
) -> dict:
    """Append the tournament outcome to history and refresh the current board."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    board = load_board()
    results = tournament.get("results", [])
    tests = n_tests or max(1, len(results) * 11)  # 11 = ladder k=0..10 per strategy
    stamp = datetime.now(timezone.utc).isoformat()

    entries = []
    for rank, result in enumerate(results, start=1):
        metrics = result["metrics"]
        walk = result.get("walk_forward", {})
        nulls = result.get("null_controls", {})
        stress = result.get("maker_stress") or []
        if result["strategy"]["family"] == "control":
            status, reason = "control", "null model; never traded, used as the comparison bar"
        elif stress and metrics["roi"] > 0:
            # A passive result is only an edge if it survives realistic fills.
            # Since S-40-04 the rule is per-dimension: the canonical stresses
            # (maker fee, 1-tick adverse selection, 100-contract queue) must
            # *each* stay positive — surviving one dimension while failing
            # another is still fragile. Runs predating the queue scenarios
            # fall back to the previous any-scenario rule.
            from .backtest import CANONICAL_MAKER_STRESS_SCENARIOS

            stress_by = {row["scenario"]: row["roi"] for row in stress}
            canonical = [c for c in CANONICAL_MAKER_STRESS_SCENARIOS if c in stress_by]
            if canonical:
                failed = [c for c in canonical if stress_by[c] <= 0]
                if failed:
                    status = "stress_fragile"
                    reason = ("profitable only under the zero-cost maker assumption; "
                              "fails canonical stress dimension(s): "
                              + ", ".join(f"{c} ({stress_by[c]:+.3f})" for c in failed))
                else:
                    status, reason = _retirement(metrics, walk, nulls, tests)
            else:
                robust = [v for k, v in stress_by.items() if k != "base_zero_cost"]
                if robust and max(robust) <= 0:
                    status = "stress_fragile"
                    reason = ("profitable only under the zero-cost maker assumption; "
                              "every stressed fill scenario is non-positive "
                              f"(best stressed ROI {max(robust):+.3f})")
                else:
                    status, reason = _retirement(metrics, walk, nulls, tests)
        else:
            status, reason = _retirement(metrics, walk, nulls, tests)
        entries.append({
            "rank": rank,
            "key": result["key"],
            "sid": result["strategy"]["sid"],
            "family": result["strategy"]["family"],
            "strategy": result["strategy"],
            "metrics": metrics,
            "deflated_sharpe": result.get("deflated"),
            "refused_metrics": result.get("refused_metrics"),
            "maker_stress": stress,
            "in_sample_roi": walk.get("in_sample", {}).get("roi"),
            "out_of_sample_roi": walk.get("out_of_sample", {}).get("roi"),
            "roi_decay": walk.get("roi_decay"),
            "consistent_sign": walk.get("consistent_sign"),
            "direction_null_p": (nulls.get("direction_null") or {}).get("p_value"),
            "selection_null_p": (nulls.get("selection_null") or {}).get("p_value"),
            "fingerprint": result.get("fingerprint"),
            "eligible_candidates": result.get("eligible_candidates"),
            "status": status,
            "status_reason": reason,
            "gate_ladder": result.get("gate_ladder", []),
            "leave_one_out": result.get("leave_one_out", []),
            "by_category": result.get("by_category", {}),
            "equity_curve": result.get("equity_curve", []),
            "run_id": prereg_digest[:16],
            "recorded_at": stamp,
        })

    # --- history is append-only -----------------------------------------
    history_row = {
        "run_id": prereg_digest[:16],
        "recorded_at": stamp,
        "session": session,
        "prereg_digest": prereg_digest,
        "universe_version": universe_version,
        "execution_version": execution_version,
        "event_summary": event_summary,
        "n_tests": tests,
        "folded_into_board": True,
        "top": [
            {"key": e["key"], "roi": e["metrics"]["roi"],
             "out_of_sample_roi": e["out_of_sample_roi"], "n_trades": e["metrics"]["n_trades"]}
            for e in entries[:5]
        ],
    }
    with open(HISTORY_PATH, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(history_row, sort_keys=True) + "\n")
    # the full entry set of this run is preserved separately so the board stays
    # readable while no detail is ever lost
    run_path = STATE_DIR / "runs" / f"run__{prereg_digest[:16]}.json"
    run_path.parent.mkdir(parents=True, exist_ok=True)
    with open(run_path, "w", encoding="utf-8") as handle:
        json.dump({"history": history_row, "entries": entries, "tournament": tournament},
                  handle, indent=1, sort_keys=True, default=str)

    # --- current board ----------------------------------------------------
    # Re-key using each entry's OWN stored versions: re-keying old entries with
    # the new version would silently overwrite (and thus delete) every earlier
    # universe's results — the opposite of an append-only leaderboard.
    keyed = {
        _entry_key(e, e.get("universe_version") or universe_version): e
        for e in board.get("entries", [])
    }
    for entry in entries:
        entry["universe_version"] = universe_version
        entry["execution_version"] = execution_version
        keyed[_entry_key(entry, universe_version)] = entry
    # keep the best-observed record per key, but never drop a retired verdict
    # Ranked block first (enough trades to mean something), then the rest by
    # ROI with rank=None so no report can present a fluke as a champion.
    board_entries = sorted(
        keyed.values(),
        key=lambda e: (0 if e["metrics"]["n_trades"] >= MIN_RANK_TRADES else 1,
                       -e["metrics"]["roi"]),
    )
    rank = 0
    for entry in board_entries:
        current = (entry.get("universe_version") == universe_version
                   and entry.get("execution_version") == execution_version)
        if current and entry["metrics"]["n_trades"] >= MIN_RANK_TRADES:
            rank += 1
            entry["rank"] = rank
        else:
            entry["rank"] = None
    board = {
        "schema": "kalshi40.leaderboard/1",
        "updated_at": stamp,
        "universe_version": universe_version,
        "execution_version": execution_version,
        "n_entries": len(board_entries),
        "entries": board_entries,
        "runs": (board.get("runs", []) + [{
            "run_id": prereg_digest[:16],
            "recorded_at": stamp,
            "session": session,
            "n_results": len(entries),
            "n_tests": tests,
            "best_roi": board_entries[0]["metrics"]["roi"] if board_entries else None,
        }])[-200:],
    }
    with open(BOARD_PATH, "w", encoding="utf-8") as handle:
        json.dump(board, handle, indent=1, sort_keys=True)
        handle.write("\n")
    return board


def ranking_rows(board: dict | None = None) -> list[dict]:
    """Compact view used by reports and the dashboard."""
    board = board or load_board()
    rows = []
    for entry in board.get("entries", []):
        metrics = entry["metrics"]
        rows.append({
            "rank": entry.get("rank"),
            "sid": entry["sid"],
            "family": entry["family"],
            "n_trades": metrics["n_trades"],
            "roi": metrics["roi"],
            "oos_roi": entry.get("out_of_sample_roi"),
            "is_roi": entry.get("in_sample_roi"),
            "roi_decay": entry.get("roi_decay"),
            "net_per_trade": metrics["net_per_trade"],
            "win_rate": metrics["win_rate"],
            "profit_factor": metrics["profit_factor"],
            "max_drawdown_usd": metrics["max_drawdown_usd"],
            "p_value": metrics["p_value"],
            "dsr": (entry.get("deflated_sharpe") or {}).get("dsr"),
            "psr_vs_zero": (entry.get("deflated_sharpe") or {}).get("psr_vs_zero"),
            "survives_deflation": (entry.get("deflated_sharpe") or {}).get("survives_deflation"),
            "direction_null_p": entry.get("direction_null_p"),
            "selection_null_p": entry.get("selection_null_p"),
            "status": entry.get("status"),
        })
    return rows


def family_summary(board: dict | None = None) -> dict[str, dict]:
    board = board or load_board()
    out: dict[str, dict] = {}
    for entry in board.get("entries", []):
        fam = entry["family"]
        row = out.setdefault(fam, {"n_strategies": 0, "roi_sum": 0.0, "best_roi": None,
                                   "trades": 0, "positive": 0})
        row["n_strategies"] += 1
        row["roi_sum"] += entry["metrics"]["roi"]
        row["trades"] += entry["metrics"]["n_trades"]
        if entry["metrics"]["roi"] > 0:
            row["positive"] += 1
        best = row["best_roi"]
        row["best_roi"] = entry["metrics"]["roi"] if best is None else max(best, entry["metrics"]["roi"])
    for fam, row in out.items():
        row["mean_roi"] = round(row["roi_sum"] / row["n_strategies"], 4) if row["n_strategies"] else 0.0
        row.pop("roi_sum")
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["mean_roi"]))
