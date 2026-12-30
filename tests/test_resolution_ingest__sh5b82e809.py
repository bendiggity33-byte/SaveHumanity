"""Resolution ingest anti-crowding (session sh5b82e809).

Evidence: the generic status=settled sweep captured 600 resolutions but
ZERO KXNBAGAME moneyline markets (FX 15M/hourly series settle constantly
and crowd the newest-first listing), so settlement replay joined 0/243
signals via Kalshi's own result. ingest_resolutions must ALSO pull
settled markets per sports full-game series.
"""
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_markets import (SPORTS_FULLGAME_SERIES,
                                         ingest_resolutions)


class _SeriesClient:
    """Generic settled listing = FX only; per-series listing = that series."""

    def __init__(self):
        self.calls = []

    def get_markets(self, *, status="open", limit=100, cursor=None,
                    series_ticker=None, event_ticker=None, mve_filter=None):
        self.calls.append({"status": status, "series_ticker": series_ticker})
        if series_ticker == "KXNBAGAME":
            markets = [{"ticker": "KXNBAGAME-26DEC26LALBOS-LAL",
                        "series_ticker": "KXNBAGAME", "result": "yes",
                        "settlement_ts": "2026-12-27T03:00:00Z",
                        "close_time": "2026-12-27T02:30:00Z",
                        "title": "Los Angeles Lakers win"}]
        elif series_ticker is None:
            markets = [{"ticker": "KXUSDZAR15M-26DEC280200-30",
                        "series_ticker": "KXUSDZAR15M", "result": "no",
                        "settlement_ts": "2026-12-28T07:02:19Z",
                        "close_time": "2026-12-28T07:00:00Z",
                        "title": "FX hourly"}]
        else:
            markets = []
        return {"markets": markets, "cursor": ""}


def test_per_series_settled_pulls_store_game_resolutions(tmp_path):
    conn = connect(tmp_path / "res.db")
    client = _SeriesClient()
    summary = {"errors": []}
    n = ingest_resolutions(conn, client, Config(), summary)
    assert n == 2
    rows = {r["ticker"]: r["result"]
            for r in conn.execute("SELECT * FROM market_resolutions")}
    assert rows["KXNBAGAME-26DEC26LALBOS-LAL"] == "yes"
    assert rows["KXUSDZAR15M-26DEC280200-30"] == "no"
    # every sports full-game series got its own settled pull (session
    # arena/2f20767d extended the DEFAULT sweep to the verified non-sports
    # research series — RESEARCH_RESOLUTION_SERIES — so the assertion is
    # now superset-based; sports coverage is unchanged)
    pulled = {c["series_ticker"] for c in client.calls if c["series_ticker"]}
    assert set(SPORTS_FULLGAME_SERIES) <= pulled
    assert "KXTRUTHSOCIAL" in pulled and "KXTRUMPACT" in pulled
    assert all(c["status"] == "settled" for c in client.calls)
    assert summary["errors"] == []
    conn.close()


def test_series_failure_does_not_kill_generic_sweep(tmp_path):
    class Flaky(_SeriesClient):
        def get_markets(self, **kw):
            if kw.get("series_ticker") == "KXNFLGAME":
                raise RuntimeError("series boom")
            return super().get_markets(**kw)

    conn = connect(tmp_path / "res2.db")
    summary = {"errors": []}
    n = ingest_resolutions(conn, Flaky(), Config(), summary)
    assert n == 2  # generic + NBA still landed
    assert any("KXNFLGAME" in e for e in summary["errors"])
    conn.close()


# --- resolution-settlement planner lookahead guard -------------------------

def test_planner_skips_resolution_predating_order(tmp_path):
    """ISO settlement_ts <= placed_at must never settle the trade
    (session sh5b82e809 audit), while later evidence settles normally and
    missing evidence keeps prior behavior."""
    from savehumanity import db as dbmod
    from savehumanity.resolution_settlement import settle_from_resolutions

    conn = dbmod.connect(tmp_path / "plan.db")
    # placed_at 1798000000 = 2026-12-26T...; resolution ISO before that
    # Priority-1 (session arena/3cc2740c): filled_contracts=10 makes these
    # CONFIRMED positions so planning reaches the predates-order guard
    # (a zero-fill resting order now stops earlier at SKIP_UNFILLED).
    conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "status,placed_at,kalshi_order_id,source,filled_contracts) VALUES(1,'KXOLD-1','yes',10,0.40,"
                 "0.25,'S','resting',1798000000,'oid-old','kalshi_demo',10)")
    conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "status,placed_at,kalshi_order_id,source,filled_contracts) VALUES(2,'KXNEW-1','yes',10,0.40,"
                 "0.25,'S','resting',1798000000,'oid-new','kalshi_demo',10)")
    conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "status,placed_at,kalshi_order_id,source,filled_contracts) VALUES(3,'KXNODATE-1','yes',10,0.40,"
                 "0.25,'S','resting',1798000000,'oid-nodate','kalshi_demo',10)")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time,"
                 "source,retrieved_at) VALUES('KXOLD-1','yes','2026-12-01T00:00:00Z',"
                 "'2026-12-01T00:00:00Z','kalshi_demo',1797000000)")
    conn.execute("INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time,"
                 "source,retrieved_at) VALUES('KXNEW-1','yes','2026-12-28T07:02:19.041592Z',"
                 "'2026-12-28T07:00:00Z','kalshi_demo',1798000100)")
    conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) "
                 "VALUES('KXNODATE-1','no','kalshi_demo',1798000100)")
    conn.commit()
    plan = settle_from_resolutions(conn, dry_run=True, now_ts=1799000000.0)
    by_id = {p["trade_id"]: p["action"] for p in plan["planned"]}
    assert by_id[1] == "SKIP_PREDATES_ORDER"
    assert by_id[2] == "SETTLE"
    assert by_id[3] == "SETTLE"  # no evidence ts -> prior behavior preserved
    applied = settle_from_resolutions(conn, dry_run=False, now_ts=1799000000.0)
    assert [s["trade_id"] for s in applied["settled"]] == [2, 3]
    assert conn.execute("SELECT status FROM trades WHERE id=1").fetchone()[0] == "resting"
    conn.close()
