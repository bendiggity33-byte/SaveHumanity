"""Quote-quality regression tests (session arena/cef4217e, 2026-12-26).

Bug: a Kalshi market with an empty book reports ``yes_bid=0, yes_ask=0`` (and
often ``last_price=0``). The old recorder averaged those zeros into
``yes_mid=0.00`` and the old move detector compared the first real quote with
that zero tick. In the committed DB that produced 401,778 zero-mid ticks
(70% of all ticks) and 3,186 of 4,231 ">= $0.10 sharp move" alerts that were
quote initialisation, not news. Both artefact classes also inflated the
time-price study (mean |Δmid|, jump rate, spreads).

Invariants locked here:
  * ``quote_mid`` is None unless the book is two-sided (0 < bid <= ask < 1);
  * ``record_tick`` stores NULL mid / NULL last for an empty book;
  * ``detect_moves`` needs a two-sided reference at least ~lookback/2 old;
  * legacy rows are *labelled*, never deleted, and reports exclude them.
"""
import time

from savehumanity.db import backfill_price_move_quality, connect
from savehumanity.deep_analysis import time_price
from savehumanity.price_tracker import (detect_moves, quote_mid, record_tick,
                                        sane_price, time_price_summary)
from savehumanity.reports import _price_time_report


def test_quote_mid_rejects_empty_and_one_sided_books():
    assert quote_mid(0.0, 0.0) is None
    assert quote_mid(0.0, 0.56) is None, "one-sided book has no mid"
    assert quote_mid(None, 0.56) is None
    assert quote_mid(0.40, 1.0) is None, "ask at 1.00 with no bid is an empty book"
    assert quote_mid(0.44, 0.40) is None, "crossed quote is not a mid"
    assert quote_mid(0.40, 0.44) == 0.42
    assert quote_mid("0.10", "0.20") == 0.15
    assert quote_mid("bad", 0.2) is None


def test_sane_price_bounds():
    assert sane_price(0) is None and sane_price(1) is None and sane_price(1.5) is None
    assert sane_price(None) is None and sane_price("x") is None
    assert sane_price(0.37) == 0.37


def test_record_tick_stores_null_for_empty_book(tmp_path):
    conn = connect(tmp_path / "t.db")
    tick = record_tick(conn, "EMPTY", yes_bid=0.0, yes_ask=0.0, last_price=0.0, source="test")
    assert tick["yes_mid"] is None and tick["last_price"] is None
    row = conn.execute("SELECT * FROM price_ticks WHERE ticker='EMPTY'").fetchone()
    assert row["yes_mid"] is None and row["last_price"] is None
    assert row["yes_bid"] == 0.0 and row["yes_ask"] == 0.0, "raw book kept for audit"
    good = record_tick(conn, "GOOD", yes_bid=0.40, yes_ask=0.44, source="test")
    assert good["yes_mid"] == 0.42 and good["last_price"] == 0.42


def test_first_real_quote_is_not_a_move(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    record_tick(conn, "INIT", yes_bid=0.0, yes_ask=0.0, ts=now - 7200, source="test")
    record_tick(conn, "INIT", yes_bid=0.0, yes_ask=0.0, ts=now - 5400, source="test")
    record_tick(conn, "INIT", yes_bid=0.25, yes_ask=0.31, ts=now, source="test")  # first real quote
    assert detect_moves(conn, threshold_usd=0.10, lookback_s=3600) == []


def test_short_baseline_does_not_flag(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    record_tick(conn, "FRESH", yes_bid=0.10, yes_ask=0.14, ts=now - 5, source="test")
    record_tick(conn, "FRESH", yes_bid=0.70, yes_ask=0.74, ts=now, source="test")
    assert detect_moves(conn, threshold_usd=0.10, lookback_s=3600) == [], \
        "a 5s-old baseline cannot support a lookback move claim"


def test_genuine_move_is_flagged_with_quality_ok(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    record_tick(conn, "REAL", yes_bid=0.30, yes_ask=0.34, ts=now - 7200, source="test")
    record_tick(conn, "REAL", yes_bid=0.52, yes_ask=0.56, ts=now, source="test")
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600,
                         news_fetcher=lambda t: ["https://example.com/" + t])
    assert len(moves) == 1
    assert moves[0]["quote_quality"] == "ok" and moves[0]["news_status"] == "LINKED"
    assert moves[0]["reference_age_s"] >= 3600
    row = conn.execute("SELECT * FROM price_moves WHERE id=?", (moves[0]["id"],)).fetchone()
    assert row["quote_quality"] == "ok" and row["from_price"] == 0.32


def test_legacy_artifacts_are_labelled_not_deleted(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_status) "
                 "VALUES('OLD',1,0.0,0.28,0.28,'NO_NEWS_FOUND')")
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_status) "
                 "VALUES('NEW',2,0.30,0.45,0.15,'LINKED')")
    conn.commit()
    n = backfill_price_move_quality(conn)
    assert n == 1
    quals = {r["ticker"]: r["quote_quality"] for r in conn.execute("SELECT * FROM price_moves")}
    assert quals == {"OLD": "stale_reference_no_quote", "NEW": "ok"}
    assert backfill_price_move_quality(conn) == 0, "idempotent"
    report = _price_time_report(conn, cfg=None)
    assert "stale_reference_no_quote" in report
    assert "OLD" not in report, "artifacts excluded from the watchlist table"


def test_time_price_study_ignores_unquoted_ticks(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    for i in range(5):
        record_tick(conn, "X", yes_bid=0.0, yes_ask=0.0, ts=now - 300 + i, source="test")
    record_tick(conn, "X", yes_bid=0.40, yes_ask=0.44, ts=now, source="test")
    tp = time_price(conn)
    assert tp["unquoted_ticks"] == 5 and tp["quoted_ticks"] == 1
    assert all((b["pairs"] or 0) == 0 for b in tp["buckets"]), "no fake deltas from zero quotes"
    summary = time_price_summary(conn, "X")
    assert summary["quoted_ticks"] == 1 and summary["first_usd"] == 0.42
