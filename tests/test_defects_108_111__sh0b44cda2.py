"""Regression tests for Issues #108-#111 (session sh0b44cda2).

#108 synthetic (SYN) settled picks must not enter realized PnL/ROI/rankings.
#109 3,000-contract TRADE at $0.005 with no ORDER_ATTEMPT: hard contract
     cap in staking + settle-only-if-sent.
#110 Kalshi DEMO 403 geo-restriction: classify + circuit-break per run.
#111 invalid_price 400 on 0.5450-style prices: tick-grid snapping via
     Decimal dollars + per-market price_ranges (never integer-cent rounding).
"""
import json
import time
from decimal import Decimal

import pytest

from savehumanity import db as dbmod
from savehumanity.analysis import analyse_trades, is_synthetic_record
from savehumanity.config import Config
from savehumanity.kalshi_client import (
    GeoRestrictedError, KalshiClient, MockKalshiTransport, is_geo_restriction,
    parse_price_ranges, snap_to_tick, tick_for_price,
)
from savehumanity.reports import _trade_stats, _category_ranking, is_synthetic_trade
from savehumanity.settlement import settle_ready_trades, was_order_sent
from savehumanity.staking import contracts_for_units

CFG = Config()


# ---------------------------------------------------------------- #109 cap
def test_contracts_hard_capped_at_penny_prices():
    # The defect case: $0.005 price, 1 unit ($10) would naively buy 2000.
    n = contracts_for_units(1.0, 10.0, 0.005)
    assert n <= CFG.max_contracts_per_trade == 500
    assert contracts_for_units(1.0, 10.0, 0.01) == 500
    # Normal prices unaffected:
    assert contracts_for_units(1.0, 10.0, 0.50) == 20
    assert contracts_for_units(0.5, 10.0, 0.50) == 10
    # Explicit override still works for legacy reproduction:
    assert contracts_for_units(1.0, 10.0, 0.005, max_contracts=None) == 2000


def _settled_trade_fixture(tmp_path, *, source, status, order_id, ticker="KXTEST-1",
                           placed_at="now"):
    conn = dbmod.connect(tmp_path / f"t-{ticker}-{status}.db")
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,"
        "q3_home,q4_home,source,verified) VALUES"
        "('G1','NBA','2026-12-26','Away','Home','final',100,110,"
        "25,25,25,25,28,28,27,27,'stats.nba.com',1)")
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,close_time,game_id,market_kind,side_team,line,"
        "source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, "t", "NBA", "NBA", 0.58, 0.62, 0.60, 0.60, 500,
         "2026-12-29T00:00:00Z", "G1", "moneyline", "Home", None,
         "kalshi_demo", time.time()))
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"coid-{ticker}-{status}", ticker, "yes", 20, 0.60, 1.0, "S",
         status, "test", time.time() if placed_at == "now" else None,
         order_id, source))
    conn.commit()
    return conn, cur.lastrowid


def test_settle_only_if_sent_blocks_local_only_live_row(tmp_path):
    # placed_at=None: the row never went through order placement at all
    # (the pipeline stamps placed_at before attempting; live rows must
    # also carry the exchange order_id — see pipeline._emit_signal).
    conn, tid = _settled_trade_fixture(
        tmp_path, source="kalshi_demo", status="placed_local", order_id=None,
        placed_at=None)
    t = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    assert was_order_sent(t) is False
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "placed_local" and row["pnl_usd"] is None
    lim = conn.execute("SELECT COUNT(*) FROM limitations_log WHERE area='settlement'").fetchone()[0]
    assert lim == 1
    settle_ready_trades(conn)  # idempotent logging
    assert conn.execute("SELECT COUNT(*) FROM limitations_log WHERE area='settlement'").fetchone()[0] == 1


def test_sent_live_and_mock_rows_still_settle(tmp_path):
    # Session 454d39a0: a live row settles only when the exchange confirmed a
    # fill ('executed'). The original fixture used 'resting' (zero fills) and
    # asserted a full-size settlement; that is the defect fixed in this session
    # (see test_resting_unfilled_live_row_never_settles below).
    conn, tid = _settled_trade_fixture(
        tmp_path, source="kalshi_demo", status="executed", order_id="abc-123")
    out = settle_ready_trades(conn)
    assert [o["outcome"] for o in out] == ["win"]
    conn2, tid2 = _settled_trade_fixture(
        tmp_path, source="mock_kalshi_demo", status="placed_local", order_id=None,
        ticker="KXTEST-2")
    out2 = settle_ready_trades(conn2)
    assert [o["outcome"] for o in out2] == ["win"]


# ---------------------------------------------------------------- #108 SYN
def _insert_settled(conn, ticker, source, pnl):
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,category,status,outcome,pnl_usd,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"c-{ticker}", ticker, "yes", 10, 0.50, 1.0, "S", "NBA",
         "settled", "win" if pnl > 0 else "loss", pnl, source))
    conn.commit()


def test_synthetic_trades_excluded_from_report_stats(tmp_path):
    conn = dbmod.connect(tmp_path / "s.db")
    _insert_settled(conn, "KXNRA-GAME1", "kalshi_demo", 5.0)          # real win
    _insert_settled(conn, "KXNBAGAME-SYN-BOS", "kalshi_demo", 100.0)  # SYN ticker
    _insert_settled(conn, "KXREAL-2", "SEED_SYNTHETIC", -50.0)        # seed source
    _insert_settled(conn, "KXREAL-3", "mock_kalshi_demo", 50.0)       # mock source
    stats = _trade_stats(conn)
    assert stats["settled"] == 1
    assert stats["pnl"] == pytest.approx(5.0)
    assert stats["win_rate"] == pytest.approx(1.0)
    assert stats["synthetic_excluded"]["n"] == 3
    assert stats["synthetic_excluded"]["pnl"] == pytest.approx(100.0)
    assert is_synthetic_trade({"ticker": "X-SYN-Y", "source": "kalshi_demo"})
    assert _category_ranking(conn)[0]["pnl"] == pytest.approx(5.0)


def test_synthetic_records_excluded_from_analysis():
    real = {"decision": "TRADE", "strategy_id": "S1", "event_family": "NBA",
            "side": "yes", "price_dollars": 0.5, "contracts": 10,
            "event_label": "NBA: A @ B", "ticker": "KXNBA-1",
            "ev_per_contract": 0.05,
            "pnl": {"settled": True, "pnl_dollars": 5.0, "roi": 1.0}}
    syn = {**real, "event_label": "NBA: X (SYN) @ Y", "ticker": "KXNBAGAME-SYN-X",
           "pnl": {"settled": True, "pnl_dollars": 999.0, "roi": 9.0}}
    assert is_synthetic_record(syn) and not is_synthetic_record(real)
    out = analyse_trades([real, syn])
    assert out["synthetic_excluded"]["n"] == 1
    assert out["synthetic_excluded"]["pnl_dollars"] == pytest.approx(999.0)
    assert out["by_strategy"]["S1"]["pnl"] == pytest.approx(5.0)
    assert out["ranked_trades_best_first"][0]["pnl_dollars"] == pytest.approx(5.0)


# ---------------------------------------------------------------- #111 ticks
TAPERED = [  # $0.001 below $0.10 / above $0.90, $0.01 between (Kalshi docs)
    {"start": "0.00", "end": "0.10", "tick_size": "0.001"},
    {"start": "0.10", "end": "0.90", "tick_size": "0.01"},
    {"start": "0.90", "end": "1.00", "tick_size": "0.001"},
]


def test_tick_lookup_by_band():
    ranges = parse_price_ranges(TAPERED)
    assert tick_for_price("0.545", ranges) == Decimal("0.01")
    assert tick_for_price("0.05", ranges) == Decimal("0.001")
    assert tick_for_price("0.95", ranges) == Decimal("0.001")
    assert tick_for_price("0.50", None) == Decimal("0.01")  # default grid
    assert parse_price_ranges("not json") == []


def test_snap_off_grid_prices():
    # The defect: 0.5450 is invalid on a 1c market; snapped, never sent raw.
    assert snap_to_tick("0.5450", "0.01") == Decimal("0.55")
    assert snap_to_tick("0.5449", "0.01") == Decimal("0.54")
    assert snap_to_tick("0.5455", "0.001") == Decimal("0.546")
    assert snap_to_tick("0.999", "0.01") < 1
    assert snap_to_tick("0.001", "0.01") == Decimal("0.01")


def _capture_transport(status=201, payload=None):
    seen = {}
    def transport(method, url, headers, body):
        seen["method"], seen["url"] = method, url
        seen["body"] = json.loads(body.decode()) if body else {}
        return status, payload or {"order": {"order_id": "o-1", "status": "resting"}}
    return seen, transport


def test_place_order_snaps_to_market_tick_before_sending():
    seen, transport = _capture_transport()
    client = KalshiClient(transport=transport)
    client.place_order(ticker="KXNBAGAME-X", action="buy", side="yes", count=10,
                       yes_price_dollars="0.5450", price_ranges=TAPERED,
                       client_order_id="c-111")
    assert seen["body"]["price"] == "0.5500"  # snapped to 1c band, not 0.5450
    # Sub-cent band keeps milli precision:
    client.place_order(ticker="KXNBAGAME-X", action="buy", side="yes", count=10,
                       yes_price_dollars="0.0545", price_ranges=TAPERED,
                       client_order_id="c-111b")
    assert seen["body"]["price"] == "0.0550"  # 0.0545 snapped half-up to 0.001 tick
    # Legacy cents path unchanged:
    client.place_order(ticker="KXNBAGAME-X", action="buy", side="yes", count=10,
                       yes_price_cents=55, client_order_id="c-111c")
    assert seen["body"]["price"] == "0.5500"


def test_place_order_requires_a_price():
    client = KalshiClient(transport=MockKalshiTransport())
    with pytest.raises(Exception):
        client.place_order(ticker="X", action="buy", side="yes", count=1,
                           client_order_id="no-price")


# ---------------------------------------------------------------- #110 geo
def test_geo_restriction_classification():
    assert is_geo_restriction(403, {"error": "Trading is not currently allowed in Washington on markets in Sports"})
    assert is_geo_restriction(403, None, "HTTP 403 (geo-restricted)")
    assert not is_geo_restriction(403, {"error": "bad key"})
    assert not is_geo_restriction(400, "Washington")


def test_geo_403_raises_typed_error_once():
    def transport(method, url, headers, body):
        return 403, {"error": "Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions."}
    client = KalshiClient(transport=transport)
    with pytest.raises(GeoRestrictedError):
        client.place_order(ticker="KXNFLGAME-X", action="buy", side="yes", count=5,
                           yes_price_dollars="0.50", client_order_id="geo-1")


def test_geo_circuit_breaker_in_pipeline_emit(tmp_path):
    """First geo-403 trips summary['geo_blocked']; later signals in the same
    run attempt NO further orders (no repeated doomed 403s)."""
    from savehumanity.pipeline import _emit_signal

    conn = dbmod.connect(tmp_path / "g.db")
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified)"
        " VALUES('G1','NBA','2026-12-26','Away','Home','scheduled','stats.nba.com',1)")
    conn.commit()

    class GeoClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        def __init__(self):
            self.calls = 0
        def place_order(self, **kw):
            self.calls += 1
            raise GeoRestrictedError("HTTP 403 geo", 403, "allowed in Washington")

    client = GeoClient()
    summary = {"signals": 0, "rejections": 0, "bets": 0, "errors": [],
               "kalshi_authenticated": True}
    game = conn.execute("SELECT * FROM games WHERE game_id='G1'").fetchone()
    for ticker in ("KXGEO-1", "KXGEO-2"):
        _emit_signal(
            conn, CFG, game=game, ticker=ticker,
            strategy_id="SH-STRAT-001-fullgame-dual-estimator-v2", side="yes",
            p_final=0.75, market_p=0.50, price=0.50, disagreement=0.01,
            luck_z=0.5, n_sims=20000, mc_stderr=0.003, injury_swing=0.01,
            relied_out=False, spread=0.02, open_interest=500,
            freshness={"schedule": 1, "stats": 1, "injuries": 1, "market": 0.1},
            provenance_ok=True, kalshi_client=client, summary=summary,
            mode="live", sim=None)
    assert client.calls == 1, "second signal must be circuit-broken, not re-attempted"
    assert summary.get("geo_blocked") is True
    assert summary.get("geo_skipped", 0) >= 1
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    assert conn.execute(
        "SELECT COUNT(*) FROM limitations_log WHERE issue LIKE '%geo-restriction%'"
    ).fetchone()[0] == 1


def test_resting_unfilled_live_row_never_settles(tmp_path):
    """Session 454d39a0 regression: an exchange-accepted order with zero
    confirmed fills must not settle at its requested size, must not book P&L,
    and must stay open (exposure). Mirrors the 10 resting trades in the
    committed demo DB that the old settler would have settled."""
    conn, tid = _settled_trade_fixture(
        tmp_path, source="kalshi_demo", status="resting", order_id="abc-resting")
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status, pnl_usd, outcome FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "resting" and row["pnl_usd"] is None and row["outcome"] is None
