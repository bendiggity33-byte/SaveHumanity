"""Priority-7 regression tests (session arena/e20c04a8, 2026-12-30).

Defect pinned: simulation outputs were not reproducible from the DB —
the ``simulations`` table had no seed column at all (seeds existed only
in memory), Monte Carlo diagnostics (batch stderr / convergence) were
computed but never stored, and market-slate simulations were not
persisted in ANY form (they drove signals, then vanished).

Pins: schema + migration carry seed/mc columns; the pipeline path and
the market-slate path both persist seed + diagnostics; re-running the
same market slate does not duplicate the identical simulation row.
No network, no credentials.
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
import time
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.market_slate import evaluate_market_slate
from savehumanity.pipeline import run_pipeline
from savehumanity.research_stats import event_seed

ROOT = Path(__file__).resolve().parents[1]

# Reuse the market-slate fixture builders from the sibling suite (same
# verbatim-from-production ticker shapes; ratings are synthetic fixtures).
_spec = importlib.util.spec_from_file_location(
    "slate_fixtures", ROOT / "tests" / "test_market_slate_signals__sh685652bf.py")
_fx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fx)

_NEW_COLS = {"seed", "mc_stderr", "mc_stderr_batch", "mc_batches", "mc_converged"}


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "sim.db")
    yield c
    c.close()


def test_fresh_schema_has_seed_and_mc_columns(conn):
    cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    assert _NEW_COLS <= cols


def test_migration_adds_columns_to_legacy_db(tmp_path):
    path = tmp_path / "legacy.db"
    raw = sqlite3.connect(path)
    raw.execute(
        "CREATE TABLE simulations(id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " game_id TEXT, ts REAL, estimator_a_home_win REAL,"
        " estimator_b_home_win REAL, disagreement REAL, blended_home_win REAL,"
        " market_home_win REAL, final_home_win REAL, n_sims INTEGER,"
        " inj_swing REAL, notes TEXT)")
    raw.execute("INSERT INTO simulations(game_id,ts) VALUES('G-legacy', 1.0)")
    raw.commit()
    raw.close()
    conn = dbmod.connect(path)  # must migrate in place, preserving rows
    cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    assert _NEW_COLS <= cols
    assert conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0] == 1
    conn.close()


def test_market_slate_persists_simulation_with_event_seed(conn):
    _fx._live_setup(conn)
    cfg = _fx._cfg()
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, cfg, kalshi_client=None, mode="live",
                          summary=summary)
    rows = [dict(r) for r in conn.execute("SELECT * FROM simulations")]
    assert rows, "market-slate simulations must be persisted"
    for r in rows:
        assert r["seed"] is not None
        assert r["seed"] == event_seed(cfg.rng_seed, r["game_id"])
        assert r["mc_stderr"] is not None and r["mc_stderr"] >= 0
        assert r["mc_batches"] is not None
        notes = json.loads(r["notes"] or "{}")
        assert notes.get("source") == "market_slate"
        assert notes.get("seed") == r["seed"]
    # persistence failures are logged, never silent — and here there are none
    bad = conn.execute(
        "SELECT COUNT(*) FROM limitations_log WHERE issue LIKE "
        "'simulation persistence failed%'").fetchone()[0]
    assert bad == 0
    # idempotent rerun: identical inputs -> no duplicate simulation rows
    evaluate_market_slate(conn, cfg, kalshi_client=None, mode="live",
                          summary=dict(summary))
    n2 = conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0]
    assert n2 == len(rows)


def test_pipeline_seed_run_persists_simulations_with_seeds(tmp_path):
    cfg = Config()
    cfg.n_simulations = 300
    db_path = tmp_path / "seed.db"
    run_pipeline(mode="seed", db_path=db_path, cfg=cfg,
                 artifact_root=tmp_path / "artifacts")
    conn = dbmod.connect(db_path)
    n, with_seed = conn.execute(
        "SELECT COUNT(*), SUM(seed IS NOT NULL) FROM simulations").fetchone()
    assert n > 0 and with_seed == n
    assert conn.execute(
        "SELECT COUNT(*) FROM simulations WHERE mc_stderr IS NULL").fetchone()[0] == 0
    conn.close()
