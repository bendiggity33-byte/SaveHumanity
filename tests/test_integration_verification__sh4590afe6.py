"""Integration-verification regression tests (session arena/4590afe6, #136).

Hermetic checks over the committed repo/DB plus two xfail(strict=False)
markers that pin open defects #108/#109 for their claimant (#123): they
report XPASS visibly once fixed, without failing the suite beforehand.
"""
import importlib.util
import json
import re
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "data" / "savehumanity.db"
VOLATILE_REGISTRY_PATHS = {"data/savehumanity.db", "data/live_tracker_status.json"}


def _is_volatile_registry_path(path: str) -> bool:
    """Run-output files rewritten by pipeline/tracker cycles between commits
    (session sh2b67ba44): the DB, tracker status, the live-slate snapshot,
    and per-ticker price-series files under data/processed/. The strict
    full-tree invariant remains test_file_registry_... in
    h9c4e2a7b803__test_data_integrity.py, checked at commit time after a
    registry regeneration."""
    if path in VOLATILE_REGISTRY_PATHS:
        return True
    if path == "data/h2b8d4f6a013__live_slate.json":
        return True
    return path.startswith("data/processed/") and "PRICE_SERIES" in path


def _ro():
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


@pytest.mark.skipif(not DB_PATH.exists(), reason="canonical DB not present")
def test_bet_signals_satisfy_gate_floor_and_unit_cap():
    """Every BET cleared >=75% of 10 gates (i.e. >=8) and every trade
    respects the standardized 1-unit cap (observed max 0.25)."""
    con = _ro()
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT s.decision, COALESCE(SUM(v.passed),0) passed FROM signals s "
        "LEFT JOIN validation_gates v ON v.signal_id=s.id GROUP BY s.id").fetchall()
    bets = [r["passed"] for r in rows if r["decision"] == "BET"]
    assert bets and min(bets) >= 8, bets
    max_units = con.execute("SELECT MAX(units) FROM trades").fetchone()[0]
    assert max_units is None or max_units <= 1.0
    con.close()


@pytest.mark.skipif(not DB_PATH.exists(), reason="canonical DB not present")
def test_no_settled_synthetic_trades_in_pnl_universe():
    """Guard for #108 at the data layer: no settled trade may trace to a
    SEED_SYNTHETIC game (vacuously true today: 0 settled trades)."""
    con = _ro()
    n = con.execute(
        "SELECT COUNT(*) FROM trades t JOIN signals s ON t.signal_id=s.id "
        "JOIN games g ON s.game_id=g.game_id "
        "WHERE t.status='settled' AND g.source='SEED_SYNTHETIC'").fetchone()[0]
    assert n == 0
    con.close()


def test_dashboard_local_links_resolve():
    """Every local href/src in docs/*.html resolves to a real file
    (JS template placeholders like ${...} excluded)."""
    broken = []
    for html in (ROOT / "docs").rglob("*.html"):
        for url in re.findall(r'(?:href|src)="([^"#]+)"', html.read_text(errors="ignore")):
            if url.startswith(("http", "//", "mailto:", "data:")) or "${" in url:
                continue
            if not (html.parent / url.split("?")[0]).exists():
                broken.append((html.name, url))
    assert not broken, broken


def test_registry_current_except_volatile_run_outputs():
    """Committed file_registry.json matches a fresh rebuild for every
    non-volatile path. Volatile = files rewritten by pipeline/tracker
    runs (sqlite DB, live tracker status); the canonical strict test in
    h9c4e2a7b803 covers the full-tree invariant at commit time."""
    from savehumanity.ids import build_registry
    reg = json.loads((ROOT / "file_registry.json").read_text())
    fresh = build_registry(ROOT)
    committed = {r["path"]: r["sha256"] for r in reg["files"]
                 if not _is_volatile_registry_path(r["path"])}
    rebuilt = {r["path"]: r["sha256"] for r in fresh["files"]
               if not _is_volatile_registry_path(r["path"])}
    assert committed == rebuilt


@pytest.mark.skipif(not DB_PATH.exists(), reason="canonical DB not present")
def test_daily_slate_snapshot_generator_builds_today():
    spec = importlib.util.spec_from_file_location(
        "slate_snapshot", ROOT / "scripts" / "daily_slate_snapshot__sh4590afe6.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    text = mod.build("2026-12-26")
    assert "KXNBAGAME-26DEC26CHAATL-CHA" in text
    assert "Seconds to close" in text
    assert "Seed-synthetic games today (SYNTHETIC" in text  # labeled, never mixed in


@pytest.mark.xfail(reason="#108: reports._trade_stats counts settled SYN trades in PnL (no provenance exclusion); claimant #123", strict=False)
def test_syn_settled_trades_excluded_from_portfolio_stats():
    from savehumanity.db import connect
    from savehumanity.reports import _trade_stats
    con = connect(":memory:")
    con.execute("INSERT INTO games(game_id,league,date,source) VALUES(?,?,?,?)",
                ("SEED-TEST-1", "NBA", "2026-12-26", "SEED_SYNTHETIC"))
    con.execute("INSERT INTO signals(game_id,ticker) VALUES(?,?)", ("SEED-TEST-1", "SYN-T"))
    sid = con.execute("SELECT id FROM signals").fetchone()[0]
    con.execute(
        "INSERT INTO trades(signal_id,ticker,status,contracts,price_usd,pnl_usd,outcome) "
        "VALUES(?,?,?,?,?,?,?)", (sid, "SYN-T", "settled", 10, 0.50, 5.0, "win"))
    con.commit()
    stats = _trade_stats(con)
    assert stats["settled"] == 0 and stats["pnl"] == 0.0


@pytest.mark.xfail(reason="#109: contracts_for_units has no penny-price floor / contract cap (3000 @ $0.005 in LEDGER.jsonl seq82); claimant #123", strict=False)
def test_penny_price_contract_count_capped():
    from savehumanity.staking import contracts_for_units
    # 0.25u x $10 @ $0.005 must not explode to 500 contracts.
    assert contracts_for_units(0.25, 10.0, 0.005) <= 250
