"""Tests for the sh2b67ba44 session trade-analysis generator.

Invariants over the committed canonical DB (read-only): the generator must
never write to the DB, realized PnL must equal the sum over closed trades,
every closed trade carries an ROI, rankings tables render, and the slate
excludes past-date (decided) games by ticker date.
"""
import hashlib
import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location(
    "session_analysis_sh2b67ba44", ROOT / "savehumanity" / "session_analysis__sh2b67ba44.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

NOW = datetime(2026, 12, 28, 0, 32, tzinfo=timezone.utc).timestamp()


def _db_sha():
    return hashlib.sha256((ROOT / "data" / "savehumanity.db").read_bytes()).hexdigest()


def test_build_is_read_only_and_math_invariants():
    before = _db_sha()
    p = mod.build(now_epoch=NOW)
    assert _db_sha() == before, "session generator must never write to the canonical DB"
    assert len(p["trades"]) >= 1
    closed = [t for t in p["trades"] if t["pnl_usd"] is not None]
    assert closed and all(t["roi_pct"] is not None for t in closed)
    assert abs(p["realized_pnl_usd"] - round(sum(t["pnl_usd"] for t in closed), 2)) < 1e-9
    # every trade respects the standardized 1-unit cap
    assert all(t["units"] <= 1.0 for t in p["trades"])
    # stale-resting detector only flags resting trades
    assert all(t["status"] == "resting" for t in p["trades"] if t["stale_resting"])


def test_render_has_required_sections_and_rankings():
    md = mod.render(mod.build(now_epoch=NOW))
    for section in [
        "TRADE ANALYSIS & STRATEGY RESEARCH",
        "Every placed trade",
        "Rankings — best trades & best event types",
        "Validation gates — funnel, hard blocks, repair counterfactual",
        "Price vs time — today's slate (USD + seconds to close)",
        "Player props & daily parlays (9-of-10)",
        "Weather markets",
        "Injuries banner (revision vs retrieval)",
        "Open questions — ranked by expected performance impact",
        "Limitations & flagged for review",
    ]:
        assert section in md, section
    # two books are reported separately, never blended
    assert "Ledger book (separate)" in md


def test_slate_excludes_past_date_games():
    p = mod.build(now_epoch=NOW)
    for s in p["slate_today"]:
        assert "26DEC25" not in s["ticker"] and "26DEC26" not in s["ticker"] and "26DEC27" not in s["ticker"]
        assert "DKCOPY" not in s["ticker"]
        if s["seconds_to_close"] is not None:
            assert s["seconds_to_close"] > 0
