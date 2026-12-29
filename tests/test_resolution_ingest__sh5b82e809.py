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
    # every sports full-game series got its own settled pull
    pulled = {c["series_ticker"] for c in client.calls if c["series_ticker"]}
    assert pulled == set(SPORTS_FULLGAME_SERIES)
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
