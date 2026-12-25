import pytest
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.pipeline import run_pipeline
from savehumanity.sports_data import parse_linescore, parse_scoreboard


def test_collect_mode_records_ticks_no_orders(tmp_path):
    markets = {
        "KXBTC-TEST": {"ticker": "KXBTC-TEST", "event_ticker": "KXBTC-E", "series_ticker": "KXBTC",
                       "title": "BTC test", "yes_bid": 55, "yes_ask": 57, "yes_mid": 56,
                       "last_price": 56, "open_interest": 100, "volume": 200,
                       "close_time": "2026-12-31T00:00:00Z"},
    }
    client = KalshiClient(transport=MockKalshiTransport(markets=markets))
    dbp = tmp_path / "c.db"
    out = run_pipeline(mode="collect", db_path=dbp, cfg=Config(), kalshi_client=client,
                       artifact_root=tmp_path / "artifacts")
    assert out["kalshi_markets_fetched"] == 1
    assert out["price_ticks_recorded"] == 1
    conn = connect(dbp)
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    m = conn.execute("SELECT yes_mid, category FROM markets WHERE ticker='KXBTC-TEST'").fetchone()
    assert m["yes_mid"] == pytest.approx(0.56) and m["category"] == "Crypto"
    conn.close()


def test_scoreboard_parser_defensive():
    payload = {"resultSets": [{"headers": ["GAME_ID", "HOME_TEAM_ID", "VISITOR_TEAM_ID",
                                            "HOME_SCORE", "VISITOR_SCORE"],
                               "rowSet": [["0021", "111", "222", 110, 100]]}],
               "teamNameMap": {"111": "Home", "222": "Away"}}
    rows = parse_scoreboard(payload, "2026-12-25")
    assert len(rows) == 1 and rows[0]["home_team"] == "Home"
    assert rows[0]["verified_candidate"] is False  # never verified from header path alone
    assert parse_scoreboard({}, "2026-12-25") == []


def test_linescore_parser():
    payload = {"resultSets": [{"headers": ["GAME_ID", "TEAM_ID", "PTS_QTR1", "PTS_QTR2", "PTS_QTR3", "PTS_QTR4"],
                               "rowSet": [["0021", "111", 28, 27, 28, 27], ["0021", "222", 25, 25, 25, 25]]}]}
    ls = parse_linescore(payload)
    assert ls["0021"]["111"] == [28, 27, 28, 27]
    assert sum(ls["0021"]["111"]) == 110
