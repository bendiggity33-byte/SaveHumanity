"""Order-path safety pins for session arena/3615704a-savehumanity.

Covers the three open defects on the order path:

* #109 - a 3,000-contract TRADE at $0.005 was recorded with no sent order and
  then settled. Pins: sizing is capped at the 1-unit dollar stake, the size is
  computed from the same whole-cent price that is sent, sub-cent prices are
  untradable, and only trades with a Kalshi order id ever settle.
* #111 - half-cent limit prices (e.g. $0.5450) are off the Kalshi price grid
  and get rejected with invalid_price. Pins: whole cents only, validated
  locally before any request leaves the process.
* #110 - a geo 403 ("Trading is not currently allowed in <state> on markets in
  Sports, ...") must not be retried; the rest of the run skips that class and
  logs each skip for manual review.

Offline only: transports are in-process fakes. Nothing here contacts Kalshi.
"""
import itertools
import json

import pytest

from savehumanity import db as dbmod
from savehumanity import pipeline
from savehumanity.config import Config
from savehumanity.kalshi_client import (KalshiClient, KalshiError,
                                        is_geo_restriction)
from savehumanity.settlement import settle_ready_trades
from savehumanity.staking import (contracts_for_units, executable_limit_cents,
                                  order_plan)

GEO_MSG = ("Trading is not currently allowed in Washington on markets in Sports, "
           "Elections, Politics, Culture, Tech and Science, and Mentions.")


# ----------------------------------------------------------------- #109 sizing
def test_sub_cent_price_is_untradable_not_2000_contracts():
    # Regression: 1 unit of $10 at $0.005 used to size to 2,000 contracts.
    plan = order_plan(1.0, 10.0, 0.005)
    assert plan["contracts"] == 0 and plan["limit_cents"] is None


def test_live_order_paths_never_use_the_raw_price_sizer():
    # contracts_for_units is a legacy raw-price function (kept for reproduction
    # tests). Every live order block must size with order_plan instead.
    import pathlib
    root = pathlib.Path(pipeline.__file__).parent
    for name in ("pipeline.py", "market_slate.py"):
        src = (root / name).read_text()
        assert "contracts_for_units(" not in src, f"{name} sizes at the raw price"
        assert "order_plan(" in src, f"{name} must size via order_plan"


def test_limit_price_is_floored_to_whole_cent():
    assert executable_limit_cents(0.545) == 54
    assert executable_limit_cents(0.54) == 54       # float noise must not drop a cent
    assert executable_limit_cents(0.01) == 1
    assert executable_limit_cents(0.99) == 99
    assert executable_limit_cents(0.995) == 99       # floors, never rounds up to 100c
    assert executable_limit_cents(1.0) is None       # a $1.00 contract is not tradable here
    assert executable_limit_cents(0.0) is None


def test_units_are_capped_at_one_unit_dollars():
    plan = order_plan(1.5, 10.0, 0.50, max_units=1.0)
    assert plan["units"] == 1.0 and plan["stake_cap_usd"] == 10.0
    assert plan["cost_usd"] <= 10.0 + 1e-9


@pytest.mark.parametrize("units,price", list(itertools.product(
    [0.25, 0.5, 1.0, 2.0], [i / 100 for i in range(1, 100)])))
def test_cost_never_exceeds_stake_and_sizes_at_sent_price(units, price):
    plan = order_plan(units, 10.0, price, max_units=1.0)
    assert plan["cost_usd"] <= plan["stake_cap_usd"] + 1e-9
    if plan["contracts"]:
        # the size is computed from the price that is actually sent
        assert plan["limit_price_usd"] == pytest.approx(plan["limit_cents"] / 100.0)
        # integer arithmetic in cents avoids float-division artefacts
        stake_cents = int(round(plan["stake_cap_usd"] * 100))
        assert plan["contracts"] == stake_cents // plan["limit_cents"]


# ----------------------------------------------------------------- #111 price
def test_place_order_rejects_half_cent_prices_before_sending():
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        return 201, {"order_id": "x"}

    c = KalshiClient(transport=transport)
    with pytest.raises(KalshiError, match="whole-cent"):
        c.place_order(ticker="KXNBAGAME-26DEC25PHILAL-PHI", action="buy", side="yes",
                      count=3, yes_price_cents=54.5, client_order_id="c-half")
    with pytest.raises(KalshiError):
        c.place_order(ticker="T", action="buy", side="yes", count=3,
                      yes_price_cents=True, client_order_id="c-bool")
    assert calls == [], "a malformed price must never reach the network"


def test_place_order_accepts_whole_cents_and_sends_four_decimals():
    seen = {}

    def transport(method, url, headers, body):
        seen["body"] = json.loads(body)
        return 201, {"order_id": "ok-1", "client_order_id": "c-ok"}

    c = KalshiClient(transport=transport)
    c.place_order(ticker="T", action="buy", side="yes", count=3,
                  yes_price_cents=54, client_order_id="c-ok")
    assert seen["body"]["price"] == "0.5400"
    assert seen["body"]["count"] == "3.00"


# ----------------------------------------------------------------- #110 geo
def test_geo_403_is_classified_and_other_errors_are_not():
    assert is_geo_restriction(403, None, GEO_MSG)
    assert is_geo_restriction(403, {"error": GEO_MSG})
    assert not is_geo_restriction(400, None, GEO_MSG)          # only a 403 is geo
    assert not is_geo_restriction(400, None, "invalid_price")  # #111 is not geo


# ------------------------------------------- #109 settle only sent orders
def _final_game(conn, gid="GS"):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,"
                 "home_score,source,verified) VALUES(?,?,?,?,?,?,?,?,?,?)",
                 (gid, "NBA", "2026-12-25", "A", "H", "final", 100, 110, "official.nba.com", 1))
    conn.execute("INSERT INTO markets(ticker,game_id,market_kind,side_team,source,retrieved_at) "
                 "VALUES(?,?,?,?,?,?)", (f"MK-{gid}", gid, "moneyline", "H", "kalshi_demo", 0.0))


def _trade(conn, *, gid, status, kalshi_order_id, placed_at, cid):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,status,source,"
        "kalshi_order_id,placed_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (cid, f"MK-{gid}", "yes", 10, 0.50, 1, status, "kalshi_demo", kalshi_order_id, placed_at))
    conn.commit()
    return cur.lastrowid


def test_never_sent_live_row_does_not_settle(tmp_path):
    # Live row, local-only status, no order id, never stamped placed_at: the
    # pipeline cannot produce this, so it must never book P&L (#109).
    conn = dbmod.connect(tmp_path / "unsent.db")
    _final_game(conn)
    tid = _trade(conn, gid="GS", status="placed_local", kalshi_order_id=None,
                 placed_at=None, cid="unsent-1")
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status, outcome, pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "placed_local" and row["outcome"] is None and row["pnl_usd"] is None


def test_sent_position_with_order_id_settles(tmp_path):
    conn = dbmod.connect(tmp_path / "sent.db")
    _final_game(conn)
    tid = _trade(conn, gid="GS", status="filled", kalshi_order_id="KOID-1",
                 placed_at=1.0, cid="sent-1")
    out = settle_ready_trades(conn)
    assert [s["trade_id"] for s in out] == [tid]


# -------------------------------- #110 end-to-end through the real order block
class _GeoTransport:
    """Returns the Kalshi geo 403 for sports tickers, accepts everything else."""

    def __init__(self):
        self.posts = []

    def __call__(self, method, url, headers, body):
        if method == "POST":
            payload = json.loads(body)
            self.posts.append(payload["ticker"])
            if payload["ticker"].startswith("KXNBA"):
                return 403, {"error": GEO_MSG}
            return 201, {"order_id": f"OID-{len(self.posts)}", "status": "resting"}
        return 200, {}


def _gate_pass(monkeypatch):
    monkeypatch.setattr(pipeline, "evaluate_gates", lambda **kw: [
        {"gate_name": f"G{i:02d}", "passed": True, "value": None, "detail": "fixture"}
        for i in range(10)])
    monkeypatch.setattr(pipeline, "decision_from_gates",
                        lambda gates, cfg: {"decision": "BET", "n_pass": 10, "reason": "fixture"})


def _emit(conn, client, summary, ticker, gid):
    cfg = Config()
    pipeline._emit_signal(
        conn, cfg, game={"game_id": gid, "league": "NBA", "home_team": "H", "away_team": "A"},
        ticker=ticker, strategy_id="SH-TEST-3615704A", side="yes", p_final=0.70,
        market_p=0.50, price=0.50, disagreement=0.01, luck_z=0.0, n_sims=10000,
        mc_stderr=0.001, injury_swing=0.0, relied_out=False, spread=0.02,
        open_interest=1000, freshness={}, provenance_ok=True, kalshi_client=client,
        summary=summary, mode="live", sim={})


def test_geo_403_is_not_retried_and_later_orders_are_paused_for_the_run(tmp_path, monkeypatch):
    # Main's run-level circuit breaker (#110): after one geo 403 no further order is
    # attempted this run, so nothing is retried against the blocked region.
    _gate_pass(monkeypatch)
    conn = dbmod.connect(tmp_path / "geo.db")
    tr = _GeoTransport()
    client = KalshiClient(transport=tr)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "mode": "live"}

    _emit(conn, client, summary, "KXNBAGAME-26DEC27ATLSAS-ATL", "G-SPORT-1")
    _emit(conn, client, summary, "KXNBAPTS-26DEC27ATLSAS-ATLJHAYES-20", "G-SPORT-2")
    _emit(conn, client, summary, "KXHIGHNY-26DEC26-B48_5", "G-WX-1")

    assert tr.posts == ["KXNBAGAME-26DEC27ATLSAS-ATL"], "exactly one send; never retried"
    assert summary["bets"] == 0
    assert summary["geo_blocked"] is True
    assert summary["geo_skipped"] == 2  # the second sports signal and the weather signal
    kinds = [r[0] for r in conn.execute("SELECT kind FROM ledger ORDER BY seq").fetchall()]
    assert kinds.count("order_attempt") == 1  # the audit trail shows the one send
    limitations = conn.execute("SELECT issue FROM limitations_log WHERE area='kalshi'").fetchall()
    assert sum("geo-restriction" in r[0] for r in limitations) == 1  # logged once


def test_each_order_records_limit_price_and_stake_cap(tmp_path, monkeypatch):
    _gate_pass(monkeypatch)
    conn = dbmod.connect(tmp_path / "cap.db")
    tr = _GeoTransport()
    client = KalshiClient(transport=tr)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "mode": "live"}
    _emit(conn, client, summary, "KXHIGHNY-26DEC26-B48_5", "G-WX-2")
    row = conn.execute("SELECT contracts, price_usd, units, entry_reason, status, kalshi_order_id "
                       "FROM trades").fetchone()
    assert row is not None
    assert row["status"] == "resting" and row["kalshi_order_id"]
    assert row["contracts"] * row["price_usd"] <= Config().unit_usd * row["units"] + 1e-9
    assert "limit 50c" in row["entry_reason"] and "cap $" in row["entry_reason"]
