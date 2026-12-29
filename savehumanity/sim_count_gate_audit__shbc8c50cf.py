"""Read-only audit: simulation count vs the SAMPLE_MC validation gate (session arena/bc8c50cf).

Why this exists
---------------
``validation.py`` gate SAMPLE_MC passes only when ``n_sims >= cfg.min_simulations``
(10,000) AND ``mc_stderr <= cfg.max_mc_stderr`` (0.005), where mc_stderr is the
binomial standard error ``sqrt(p*(1-p)/n)`` (``simulation.py``).  Several
canonical workflows still set ``SH_N_SIMULATIONS=6000`` (or ``--n-sims 6000``).
At n=6000 the stderr limit is met only for p <= ~0.184 or p >= ~0.816, and the
sample floor is never met.  This script measures the consequence on the stored
database.  It never writes to the DB and never edits workflows, specs or gates.

Outputs (run with ``python -m savehumanity.sim_count_gate_audit__shbc8c50cf``):
* ``research/arena-bc8c50cf/SIM_COUNT_GATE_AUDIT__shbc8c50cf.json``
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import re
import sqlite3
import sys
from pathlib import Path

DEFAULT_DB = "data/savehumanity.db"
DEFAULT_OUT = "research/arena-bc8c50cf/SIM_COUNT_GATE_AUDIT__shbc8c50cf.json"
SAMPLE_GATE = "SAMPLE_MC"
THRESHOLD_FRACTION = 0.75  # cfg.min_gate_fraction
_HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
_N_RE = re.compile(r"n=(\d+)")

_WORKFLOW_PATTERNS = (
    re.compile(r'SH_N_SIMULATIONS:\s*"?(\d+)"?'),
    re.compile(r"--n-sims\s+(\d+)"),
    re.compile(r'SIMS="\$\{SIMS:-(\d+)\}"'),
)


def stderr_ok_probability_band(n: int, max_stderr: float) -> tuple[float, float] | None:
    """Return (lo, hi) such that sqrt(p(1-p)/n) <= max_stderr  <=>  p <= lo or p >= hi.

    The PASSING region is the two outer tails, not the middle.  Returns
    ``(0.0, 1.0)`` when every p passes (c >= 0.25) and ``None`` for n <= 0.
    Solves p(1-p) <= c with c = max_stderr^2 * n.
    """
    if n <= 0:
        return None
    c = (max_stderr ** 2) * n
    if c >= 0.25:
        return (0.0, 1.0)
    root = math.sqrt(1.0 - 4.0 * c)
    lo = (1.0 - root) / 2.0
    return (lo, 1.0 - lo)


def workflow_sim_settings(root: str | Path) -> list[dict]:
    """Scan GitHub workflow files for simulation-count settings (read-only)."""
    found: list[dict] = []
    wf_dir = Path(root) / ".github" / "workflows"
    if not wf_dir.is_dir():
        return found
    for path in sorted(wf_dir.glob("*.yml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for pat in _WORKFLOW_PATTERNS:
            for m in pat.finditer(text):
                found.append({"file": path.name, "n_sims": int(m.group(1)),
                              "pattern": pat.pattern})
    return found


def _connect_ro(db_path: str) -> sqlite3.Connection:
    uri = Path(os.path.abspath(db_path)).as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def audit(db_path: str, *, min_simulations: int = 10_000, max_mc_stderr: float = 0.005,
          repo_root: str | None = None) -> dict:
    conn = _connect_ro(db_path)
    try:
        conn.row_factory = sqlite3.Row
        sim_counts = [dict(r) for r in conn.execute(
            "SELECT n_sims, COUNT(*) AS rows_, COUNT(DISTINCT game_id) AS games "
            "FROM simulations GROUP BY n_sims ORDER BY n_sims")]
        dup_groups = conn.execute(
            "SELECT COUNT(*) FROM (SELECT game_id, n_sims, estimator_a_home_win, "
            "estimator_b_home_win, disagreement, final_home_win, COUNT(*) AS c "
            "FROM simulations GROUP BY 1,2,3,4,5,6 HAVING c > 1)").fetchone()[0]
        redundant = conn.execute(
            "SELECT COALESCE(SUM(c-1),0) FROM (SELECT COUNT(*) AS c FROM simulations "
            "GROUP BY game_id, n_sims, estimator_a_home_win, estimator_b_home_win, "
            "disagreement, final_home_win HAVING c > 1)").fetchone()[0]

        gates: dict[int, dict] = collections.defaultdict(lambda: {"rows": 0, "passed": 0})
        gate_rows = conn.execute(
            "SELECT signal_id, gate_name, passed, value FROM validation_gates").fetchall()
        by_signal: dict[int, dict[str, tuple[int, str]]] = collections.defaultdict(dict)
        for r in gate_rows:
            by_signal[r["signal_id"]][r["gate_name"]] = (int(r["passed"]), r["value"] or "")
            if r["gate_name"] == SAMPLE_GATE:
                m = _N_RE.search(r["value"] or "")
                n = int(m.group(1)) if m else -1
                gates[n]["rows"] += 1
                gates[n]["passed"] += int(r["passed"])

        decisions = {int(r["id"]): r["decision"] for r in conn.execute(
            "SELECT id, decision FROM signals")}
    finally:
        conn.close()

    sample_mc_by_n = [{"n_sims": n, "rows": v["rows"], "passed": v["passed"],
                       "pass_rate": round(v["passed"] / v["rows"], 4) if v["rows"] else None,
                       "below_sample_floor": n < min_simulations}
                      for n, v in sorted(gates.items())]

    # Counterfactual: if SAMPLE_MC had passed on the rows where it failed only
    # because n was below the floor.  Upper bound on decision flips, because
    # it ignores every gate other than SAMPLE_MC.
    flip_candidates = []
    total_signals = 0
    for sid, gd in by_signal.items():
        total_signals += 1
        if SAMPLE_GATE not in gd:
            continue
        passed_sample, value = gd[SAMPLE_GATE]
        m = _N_RE.search(value)
        n = int(m.group(1)) if m else -1
        if passed_sample or n >= min_simulations:
            continue
        total = len(gd)
        passes = sum(p for p, _ in gd.values())
        frac_now = passes / total
        frac_cf = (passes + 1) / total
        hard_ok = all(gd.get(h, (1, ""))[0] for h in _HARD_GATES)
        flip_candidates.append({
            "signal_id": sid, "decision": decisions.get(sid), "n_sims": n,
            "fraction_now": round(frac_now, 4), "fraction_if_sample_ok": round(frac_cf, 4),
            "hard_gates_ok": hard_ok,
            "would_flip_upper_bound": bool(decisions.get(sid) != "BET" and frac_cf >= THRESHOLD_FRACTION
                                           and hard_ok and frac_now < THRESHOLD_FRACTION),
        })

    stderr_table = []
    for n in (6000, 10_000, 20_000):
        band = stderr_ok_probability_band(n, max_mc_stderr)
        stderr_table.append({"n_sims": n, "p_passing_outside": None if band is None else
                             [round(band[0], 4), round(band[1], 4)],
                             "meets_sample_floor": n >= min_simulations})

    result = {
        "db_path": db_path,
        "min_simulations": min_simulations,
        "max_mc_stderr": max_mc_stderr,
        "simulations_by_n": sim_counts,
        "simulation_rows": sum(r["rows_"] for r in sim_counts),
        "exact_duplicate_groups_simulations": int(dup_groups),
        "redundant_duplicate_rows_simulations": int(redundant),
        "sample_mc_by_n": sample_mc_by_n,
        "signals_total": total_signals,
        "flip_candidates_n_below_floor": flip_candidates,
        "decisions_flipped_upper_bound": sum(1 for f in flip_candidates if f["would_flip_upper_bound"]),
        "stderr_feasibility": stderr_table,
        "workflow_sim_settings": workflow_sim_settings(repo_root) if repo_root else [],
    }
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--root", default=".")
    args = ap.parse_args(argv)
    # Read thresholds from the live config so the audit tracks the real gate.
    sys.path.insert(0, str(Path(args.root).resolve()))
    from savehumanity.config import Config
    cfg = Config()
    res = audit(args.db, min_simulations=cfg.min_simulations,
                max_mc_stderr=cfg.max_mc_stderr, repo_root=args.root)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("simulation_rows", "exact_duplicate_groups_simulations",
                                          "decisions_flipped_upper_bound")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
