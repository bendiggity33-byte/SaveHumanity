"""Regression: canonical live-tracker path (replaces frozen legacy poller).

P1 defects covered:
* live-tracker.yml called `savehumanity_534a81c9.pipeline` (legacy frozen
  code) and passed an empty `TRACKED_TICKERS` string into it -> invalid API
  calls / misleading success. Canonical `--mode collect --tickers ...` now
  polls explicit DEMO tickers through one code path and REFUSES an empty
  ticker list with no API calls.
* One bad ticker must not lose the others.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity import kalshi_markets, pipeline  # noqa: E402
from savehumanity.config import Config, KALSHI_DEMO_BASE_URLS  # noqa: E402
from savehumanity.db import connect  # noqa: E402


class _FakeClient:
    base_url = KALSHI_DEMO_BASE_URLS[0]

    def __init__(self):
        self.calls = []

    def get_market(self, ticker: str) -> dict:
        self.calls.append(ticker)
        if ticker == "BAD":
            raise RuntimeError("simulated network failure")
        return {"market": {
            "ticker": ticker, "event_ticker": ticker.split("-")[0],
            "series_ticker": "KXNBAGAME", "title": f"Test {ticker}",
            "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.44",
            "last_price_dollars": "0.42", "close_time": "2026-12-30T23:00:00Z",
            "status": "open", "result": "", "volume_fp": "10", "open_interest_fp": "5",
        }}


def test_ingest_tracked_markets_upserts_and_isolates_bad_tickers(tmp_path):
    conn = connect(tmp_path / "t.db")
    client = _FakeClient()
    summary: dict = {}
    n = kalshi_markets.ingest_tracked_markets(
        conn, client, Config(), ["KXNBAGAME-26DEC30AAA-BBB", "BAD"], summary)
    assert n == 1
    assert summary["tracked_tickers_fetched"] == 1
    assert summary["tracked_tickers_requested"] == 2
    assert any("BAD" in e for e in summary["errors"])
    row = conn.execute("SELECT yes_bid, yes_ask, yes_mid, source FROM markets WHERE ticker=?",
                       ("KXNBAGAME-26DEC30AAA-BBB",)).fetchone()
    assert row["yes_bid"] == pytest.approx(0.40)
    assert row["yes_ask"] == pytest.approx(0.44)
    assert row["yes_mid"] == pytest.approx(0.42)  # live book mid
    assert row["source"] == "kalshi_demo"
    conn.close()


def test_ingest_tracked_markets_empty_list_makes_no_api_calls(tmp_path):
    conn = connect(tmp_path / "t.db")
    client = _FakeClient()
    summary: dict = {}
    assert kalshi_markets.ingest_tracked_markets(conn, client, Config(), ["", "  "], summary) == 0
    assert client.calls == []  # no invalid API calls
    assert any("empty" in e for e in summary["errors"])
    lim = conn.execute("SELECT COUNT(*) FROM limitations_log WHERE issue LIKE '%empty%' "
                       "OR impact LIKE '%empty%'").fetchone()[0]
    assert lim == 1
    conn.close()


def test_run_pipeline_rejects_empty_tickers_before_touching_db(tmp_path):
    db = tmp_path / "should_not_exist.db"
    with pytest.raises(ValueError):
        pipeline.run_pipeline(mode="collect", db_path=db, tickers=["", "  "],
                              artifact_root=tmp_path)
    assert not db.exists()


def test_collect_with_tickers_records_price_ticks_and_registry(tmp_path, monkeypatch):
    from savehumanity import price_tracker
    monkeypatch.setattr(price_tracker, "google_news_rss", lambda q: [])
    monkeypatch.setattr(price_tracker, "detect_moves",
                        lambda *a, **k: {"moves": [], "diag": {}} if k.get("diag") is None else [])
    db = tmp_path / "t.db"
    client = _FakeClient()
    out = pipeline.run_pipeline(mode="collect", db_path=db, cfg=Config(),
                                kalshi_client=client, artifact_root=tmp_path,
                                tickers=["KXNBAGAME-26DEC30AAA-BBB"])
    assert out["tracked_tickers_requested"] == 1
    assert out["tracked_tickers_fetched"] == 1
    conn = sqlite3.connect(db)
    ticks = conn.execute("SELECT ticker, yes_bid, yes_ask, yes_mid FROM price_ticks "
                         "WHERE ticker=?", ("KXNBAGAME-26DEC30AAA-BBB",)).fetchall()
    assert ticks and ticks[0][3] == pytest.approx(0.42)
    conn.close()
    assert (tmp_path / "file_registry.json").exists()


def test_official_mode_is_read_only_and_reports_provenance(tmp_path, monkeypatch):
    import savehumanity.pipeline as pl
    from savehumanity import sports_data
    db = tmp_path / "official.db"

    def _fake_fetch(conn):
        return {"ok": True, "teams": 30, "errors": []}

    monkeypatch.setattr(sports_data, "fetch_official_nba", _fake_fetch)
    out = pl.run_pipeline(mode="official", db_path=db, cfg=Config(),
                          artifact_root=tmp_path)
    assert out["provenance_ok"] is True
    assert out["official_nba"]["ok"] is True
    # no orders path reached: trades table stays empty
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    conn.close()
    # CLI exits non-zero when the official provenance gate fails
    monkeypatch.setattr(sports_data, "fetch_official_nba", lambda conn: {"ok": False, "errors": ["x"]})
    monkeypatch.setattr(pl, "run_pipeline", lambda **kw: {"provenance_ok": False})
    monkeypatch.setattr(sys, "argv", ["savehumanity.pipeline", "--mode", "official"])
    assert pl.main() == 1


def test_live_tracker_workflow_uses_canonical_code_and_guards_empty_tickers():
    text = (ROOT / ".github" / "workflows" / "live-tracker.yml").read_text(encoding="utf-8")
    assert "savehumanity_534a81c9" not in text
    assert "savehumanity.pipeline" in text
    assert "--tickers" in text
    assert "TRACKED_TICKERS is empty" in text
    # no masking of failures in the polling/commit steps
    assert "|| true" not in text and "continue-on-error" not in text


def test_analysis_handles_null_pnl_without_crashing():
    from savehumanity.analysis import analyse_trades
    out = analyse_trades([
        {"ticker": "T", "strategy_id": "S", "pnl": None},
        {"ticker": "T2", "strategy_id": "S",
         "pnl": {"settled": True, "pnl_dollars": 1.0, "roi": 10.0}},
    ])
    assert out["settled"] == 1
    assert out["by_strategy"]["S"]["settled"] == 1
    assert out["by_strategy"]["S"]["pnl"] == 1.0
