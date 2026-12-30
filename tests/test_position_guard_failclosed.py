"""Priority-3 fail-closed position-guard regressions (2026-12-30).

Directive P3: "Database errors, missing tables, unknown events, and
incomplete exposure information must block new orders." The DB wrapper
``position_block_reason`` used to return ``None`` (= "event flat, proceed")
when the trades query raised, making every database failure a fail-open
position guard. It now returns a blocking reason string; these tests pin
that contract for the three failure shapes plus the normal paths.
"""
from savehumanity.db import connect
from savehumanity.sports_coverage import (
    block_reason_for_new_trade,
    position_block_reason,
)


def _fresh_db(tmp_path):
    return connect(tmp_path / "guard.db")


def test_missing_trades_table_blocks(tmp_path):
    conn = _fresh_db(tmp_path)
    conn.execute("DROP TABLE trades")
    reason = position_block_reason(conn, "KXNBAGAME-26DEC26ATLSAS-ATL", "yes")
    assert reason is not None
    assert "fail-closed" in reason
    assert "could not read open trades" in reason


def test_dropped_connection_blocks(tmp_path):
    conn = _fresh_db(tmp_path)
    conn.close()  # any subsequent execute raises ProgrammingError
    reason = position_block_reason(conn, "KXNBAGAME-26DEC26ATLSAS-ATL", "yes")
    assert reason is not None and "fail-closed" in reason


def test_non_database_object_blocks(tmp_path):
    reason = position_block_reason(object(), "KXNBAGAME-X", "yes")
    assert reason is not None and "fail-closed" in reason


def test_open_position_on_same_event_blocks(tmp_path):
    conn = _fresh_db(tmp_path)
    conn.execute(
        "INSERT INTO trades(ticker, side, contracts, price_usd, status, source) "
        "VALUES('KXNBAGAME-26DEC26ATLSAS-ATL', 'yes', 10, 0.4, 'resting', 'kalshi_demo')")
    reason = position_block_reason(conn, "KXNBAGAME-26DEC26ATLSAS-ATL", "yes")
    assert reason is not None and "open position" in reason


def test_flat_event_with_trades_table_does_not_block(tmp_path):
    conn = _fresh_db(tmp_path)
    conn.execute(
        "INSERT INTO trades(ticker, side, contracts, price_usd, status, source) "
        "VALUES('KXNBAGAME-26DEC25MIABOS-MIA', 'yes', 10, 0.4, 'settled', 'kalshi_demo')")
    # A settled trade is not open, and a different event is flat.
    assert position_block_reason(conn, "KXNBAGAME-26DEC26ATLSAS-ATL", "yes") is None


def test_pure_core_unidentifiable_event_blocks():
    # Only an empty/None ticker is unidentifiable (event_base_for_ticker
    # derives a key from any non-empty string); it must block, not proceed.
    assert block_reason_for_new_trade([], ticker="", side="yes") is not None
    assert block_reason_for_new_trade([], ticker=None, side="yes") is not None


def test_schema_only_db_reads_empty_exposure(tmp_path):
    conn = _fresh_db(tmp_path)
    # A healthy DB with no open trades is genuinely flat — not a failure.
    assert position_block_reason(conn, "KXNBAGAME-26DEC26ATLSAS-ATL", "yes") is None
