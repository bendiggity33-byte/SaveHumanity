"""Tests for the sh9531e0ea integrated cycle (offline, mock transport)."""
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity import db as dbmod  # noqa: E402
from savehumanity.config import Config  # noqa: E402
from savehumanity.cycle__sh9531e0ea import (detect_jump, run_cycle,  # noqa: E402
                                            seconds_to_close)
from savehumanity.kalshi_client import KalshiClient  # noqa: E402


class FakeTransport:
    """In-memory demo transport: balance ok, one open market, orders recorded."""

    def __init__(self):
        self.orders = []

    def __call__(self, method, url, headers, body):
        if "/portfolio/balance" in url:
            return 200, {"balance": 100000, "portfolio_value": 100000}
        if method == "GET" and "/markets" in url:
            return 200, {"markets": [{
                "ticker": "KXTEST-1", "series_ticker": "KXNBA", "title": "Test game",
                "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.42",
                "close_time": "2026-12-29T00:00:00Z", "status": "active"}]}
        if method == "POST" and "/orders" in url:
            self.orders.append(json.loads(body or b"{}"))
            return 200, {"order": {"order_id": "fake-order-1"}}
        return 404, {"error": "not found"}


def _seed_db(tmp_path):
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    conn = dbmod.connect(tmp_path / "data" / "savehumanity.db")
    conn.execute("INSERT INTO games VALUES ('g1','NBA','2026-12-28','2026-12-28T00:00:00Z',"
                 "'AAA','BBB','scheduled',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,"
                 "'https://example.invalid/sched',0,1700000000)")
    conn.execute("INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,model_prob,"
                 "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
                 "created_at) VALUES (1,1700000000,'g1','KXTEST-1','s','yes',0.75,0.41,"
                 "0.42,0.30,1.0,'BET','seed',1700000000)")
    conn.execute("INSERT INTO simulations (id,game_id,ts,estimator_a_home_win,"
                 "estimator_b_home_win,disagreement,blended_home_win,market_home_win,"
                 "final_home_win,n_sims,inj_swing,notes) VALUES (1,'g1',1700000000,0.74,"
                 "0.76,0.02,0.75,0.41,0.75,20000,0.0,'seed')")
    conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category,"
                 "league,yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,"
                 "game_id,market_kind,side_team,line,source,retrieved_at,price_ranges) "
                 "VALUES ('KXTEST-1','E','KXNBA','Test game','NBA','NBA',0.40,0.42,0.41,0.41,"
                 "500,100,'2026-12-29T00:00:00Z','g1','fullgame','BBB',NULL,"
                 "'https://external-api.demo.kalshi.co/trade-api/v2/markets',"
                 "1798700000,NULL)")
    conn.commit(); conn.close()
    return tmp_path


def test_jump_threshold():
    assert detect_jump(0.40, 0.50)["move_usd"] == pytest.approx(0.10)
    assert detect_jump(0.40, 0.49) is None
    assert detect_jump(None, 0.9) is None


def test_seconds_to_close():
    assert seconds_to_close("2026-12-29T00:00:00Z", 1798700000) is not None


def test_cycle_places_at_most_one_demo_order_and_is_idempotent(tmp_path):
    root = _seed_db(tmp_path)
    ft = FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft,
                          private_key_pem=None)
    # No signer: client still builds headers without signature; transport is fake.
    s1 = run_cycle(root, client=client, execute=True,
                   now_ts=1798700000.0, cfg=Config())
    assert s1["auth"]["verdict"] == "AUTHENTICATED"
    assert s1["ticks_recorded"] >= 1
    n_orders_1 = len(ft.orders)
    assert n_orders_1 <= 1  # BET only if gates pass; never more than one per signal
    # Second cycle: same deterministic client_order_id -> no duplicate order.
    run_cycle(root, client=client, execute=True, now_ts=1798700000.0, cfg=Config())
    assert len(ft.orders) == n_orders_1
    # Reports exist and contain the ranking + questions sections.
    rep = (root / "reports" / "TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh9531e0ea.md").read_text()
    assert "Ranking — best performing trades" in rep
    assert "Open questions" in rep
    assert "Price–time leaders" in rep
    slate = (root / "reports" / "DAILY_SLATE_PRICE_TIME__sh9531e0ea.md").read_text()
    assert "Seconds to close" in slate and "KXTEST-1" in slate


def test_cycle_without_credentials_still_reports(tmp_path):
    root = _seed_db(tmp_path)
    s = run_cycle(root, client=None, execute=True, now_ts=1798700000.0, cfg=Config())
    assert s["auth"]["verdict"] == "NO_CREDENTIALS"
    assert s["orders_placed"] == 0
    assert (root / "reports" / "DAILY_PARLAYS__sh9531e0ea.md").exists()


def test_categorize_glued_prefixes():
    from savehumanity.cycle__sh9531e0ea import categorize
    cfg = Config()
    assert categorize("KXTEMPMIAH-26DEC2802-T62.99", cfg) == "Weather"
    assert categorize("KXNBAGAME-26DEC28CLEBOS-CLE", cfg) == "NBA"
    assert categorize("KXNCAAM-26DEC28-X", cfg) == "NCAA Basketball (Men)"


# ---------------------------------------------------------------------------
# Placement guards (session arena/6a0f7ee3, claim #388): BET-only, side
# correlation, event-level duplicate/hedge refusal. A refused candidate must
# never reach the exchange, whatever the gates say.
# ---------------------------------------------------------------------------
def _set_signal(root, **kw):
    conn = dbmod.connect(root / "data" / "savehumanity.db")
    cols = ", ".join(f"{k}=?" for k in kw)
    conn.execute(f"UPDATE signals SET {cols} WHERE id=1", tuple(kw.values()))
    conn.commit(); conn.close()


def _place(root, now_ts=1798700000.0):
    ft = FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    summary = run_cycle(root, client=client, execute=True, now_ts=now_ts,
                        cfg=Config())
    return ft, summary


def test_cycle_never_orders_a_non_bet_signal(tmp_path):
    root = _seed_db(tmp_path)
    _set_signal(root, decision="REJECT", decision_reason="edge below floor")
    ft, summary = _place(root)
    assert ft.orders == []
    assert any("not BET" in r["reason"] for r in summary["rejections"])


def test_cycle_never_flips_the_signal_side(tmp_path):
    root = _seed_db(tmp_path)
    # Signal says NO but the model probability (0.25 => side yes? no: <0.5
    # => 'no') - force a genuine mismatch by keeping side='no' and a model
    # prob whose derived side is 'yes'.
    _set_signal(root, side="no", model_prob=0.75)
    ft, summary = _place(root)
    assert ft.orders == []
    reasons = " ".join(r["reason"] for r in summary["rejections"])
    assert "side flip refused" in reasons


_SECOND_LEG = ("INSERT INTO markets (ticker,event_ticker,series_ticker,title,"
               "category,league,yes_bid,yes_ask,yes_mid,last_price,"
               "open_interest,volume,close_time,game_id,market_kind,side_team,"
               "line,source,retrieved_at,price_ranges) VALUES (?,?,'KXNBA',"
               "'Test game','NBA','NBA',0.40,0.42,0.41,0.41,500,100,"
               "'2026-12-29T00:00:00Z','g1','fullgame',?,NULL,"
               "'https://external-api.demo.kalshi.co/trade-api/v2/markets',"
               "1798700000,NULL)")


def _add_leg(root, ticker, event="E", team="AAA"):
    conn = dbmod.connect(root / "data" / "savehumanity.db")
    conn.execute(_SECOND_LEG, (ticker, event, team))
    conn.commit(); conn.close()


def test_cycle_requires_a_stored_counterparty_leg(tmp_path):
    # A lone market row (no sibling leg) has no correlating counterparty:
    # fail closed rather than price a position nobody can hold against.
    root = _seed_db(tmp_path)
    ft, summary = _place(root)
    assert ft.orders == []
    reasons = " ".join(r["reason"] for r in summary["rejections"])
    assert "position correlation failed" in reasons


def test_cycle_refuses_second_order_on_same_event(tmp_path):
    root = _seed_db(tmp_path)
    _add_leg(root, "KXTEST-2")  # sibling leg -> event 'E' is now priceable
    ft1, s1 = _place(root)
    n_first = len(ft1.orders)
    # The same event can never be entered twice, whatever the ticker: a
    # fresh client_order_id would pass the old dedup, so exposure must be
    # refused at the event level (this is what produced #377's paired dups).
    conn = dbmod.connect(root / "data" / "savehumanity.db")
    conn.execute("INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,"
                 "model_prob,market_prob,price_usd,ev_per_contract,units,"
                 "decision,decision_reason,created_at) VALUES (2,1700000000,"
                 "'g1','KXTEST-2','s','yes',0.75,0.41,0.42,0.30,1.0,'BET',"
                 "'seed',1700000000)")
    conn.commit(); conn.close()
    ft2, s2 = _place(root)
    assert len(ft2.orders) == 0  # event 'E' already held -> refused
    assert any("duplicate open order/position on event" in r["reason"]
               for r in s2["rejections"])
    assert n_first <= 1
