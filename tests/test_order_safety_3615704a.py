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
                                        MockKalshiTransport,
                                        geo_blocks_category,
                                        geo_restricted_categories)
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
    assert contracts_for_units(1.0, 10.0, 0.005) == 0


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
    with pytest.raises(KalshiError, match="whole cents"):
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
def test_geo_message_parses_and_blocks_only_the_restricted_classes():
    assert geo_restricted_categories(GEO_MSG) == [
        "sports", "elections", "politics", "culture", "tech", "science", "mentions"]
    assert geo_blocks_category(GEO_MSG, "NBA")
    assert geo_blocks_category(GEO_MSG, "NCAA Men's Basketball")
    assert geo_blocks_category(GEO_MSG, "Elections/Politics")
    assert geo_blocks_category(GEO_MSG, "Mentions")
    assert not geo_blocks_category(GEO_MSG, "Weather")
    assert not geo_blocks_category(GEO_MSG, "Crypto")
    assert not geo_blocks_category(GEO_MSG, "Commodities")


def test_unparseable_geo_message_fails_closed():
    msg = "Trading is not currently allowed in Somewhere."
    assert geo_restricted_categories(msg) == []
    assert geo_blocks_category(msg, "Weather")  # unknown scope -> block everything


def test_non_geo_error_is_not_classified_as_geo():
    assert geo_restricted_categories("HTTP 400 invalid_price") is None
    assert not geo_blocks_category("HTTP 400 invalid_price", "NBA")


# ------------------------------------------- #109 settle only sent orders
def _final_game(conn, gid="GS"):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,"
                 "home_score,source,verified) VALUES(?,?,?,?,?,?,?,?,?,?)",
                 (gid, "NBA", "2026-12-25", "A", "H", "final", 100, 110, "official.nba.com", 1))
    conn.execute("INSERT INTO markets(ticker,game_id,market_kind,side_team,source,retrieved_at) "
                 "VALUES(?,?,?,?,?,?)", (f"MK-{gid}", gid, "moneyline", "H", "kalshi_demo", 0.0))


def _trade(conn, *, gid, status, kalshi_order_id, cid):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,status,source,"
        "kalshi_order_id) VALUES(?,?,?,?,?,?,?,?,?)",
        (cid, f"MK-{gid}", "yes", 10, 0.50, 1, status, "test", kalshi_order_id))
    conn.commit()
    return cur.lastrowid


@pytest.mark.parametrize("status,oid", [("placed_local", None), ("filled", None),
                                        ("placed_local", "KOID-X")])
def test_unsent_or_local_only_position_never_settles(tmp_path, status, oid):
    conn = dbmod.connect(tmp_path / "unsent.db")
    _final_game(conn)
    tid = _trade(conn, gid="GS", status=status, kalshi_order_id=oid, cid=f"u-{status}-{oid}")
    assert settle_ready_trades(conn) == []
    row = conn.execute("SELECT status, outcome, pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == status and row["outcome"] is None and row["pnl_usd"] is None


def test_sent_position_with_order_id_settles(tmp_path):
    conn = dbmod.connect(tmp_path / "sent.db")
    _final_game(conn)
    tid = _trade(conn, gid="GS", status="filled", kalshi_order_id="KOID-1", cid="s-1")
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


def test_geo_403_is_not_retried_and_later_sports_orders_are_skipped(tmp_path, monkeypatch):
    _gate_pass(monkeypatch)
    conn = dbmod.connect(tmp_path / "geo.db")
    tr = _GeoTransport()
    client = KalshiClient(transport=tr)
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "mode": "live"}

    _emit(conn, client, summary, "KXNBAGAME-26DEC27ATLSAS-ATL", "G-SPORT-1")
    _emit(conn, client, summary, "KXNBAPTS-26DEC27ATLSAS-ATLJHAYES-20", "G-SPORT-2")
    _emit(conn, client, summary, "KXHIGHNY-26DEC26-B48_5", "G-WX-1")

    # exactly one send for the sports class (no retry), none for the second sports
    # signal, and the weather order still goes out
    assert tr.posts == ["KXNBAGAME-26DEC27ATLSAS-ATL", "KXHIGHNY-26DEC26-B48_5"]
    assert summary["bets"] == 1
    assert summary["geo_skipped"] == 1
    assert len(summary["geo_restrictions"]) == 1

    kinds = [r[0] for r in conn.execute("SELECT kind FROM ledger ORDER BY seq").fetchall()]
    # ORDER_ATTEMPT is recorded before every send; the geo skip is recorded too
    assert kinds.count("order_attempt") == 2          # 1 sports send (refused) + 1 weather send
    assert kinds.count("order_failed") == 1           # the geo 403, logged once
    assert kinds.count("order_skipped_geo") == 1      # 2nd sports signal: never sent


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
