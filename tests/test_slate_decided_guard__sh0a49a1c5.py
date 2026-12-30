"""SH-STRAT-006 entry-precondition tests (session 0a49a1c5, 2026-12-26).

Pins the three defects the first live SH-STRAT-005 cycle exposed on the Kalshi
DEMO exchange (run 51871641985, commit 0ff02eb):

1. A demo event that was already decided on the book (PHI quoted bid 0.99 /
   ask 1.00) still had a future close_time, so the slate bought 125 LAL YES at
   $0.02. Refused now: at build time, and again on every cycle for games that
   were created before the guard existed.
2. A failed AGREEMENT gate was non-hard, so 9/10 passed and the trade was a
   BET. For the slate, AGREEMENT is hard now. The sports profile is untouched.
3. The client_order_id dedup is keyed by strategy id, so a strategy-id change
   would let a second order onto a market already held under the old id.
   Dedup is now event-level across all strategy ids.

No network and no credentials. Everything lives under ``tmp_path``.
"""
import datetime as dt
import time
from dataclasses import replace

import pytest

from savehumanity import db as dbmod
from savehumanity import market_slate as ms
from savehumanity.config import Config
from savehumanity.market_slate import build_market_slate, evaluate_market_slate
from savehumanity.sports_data import record_ingestion, upsert_team_abbreviations
from savehumanity.strategies import STRATEGY_ID_MARKET_SLATE, STRATEGY_ID_SLATE_V1
from savehumanity.validation import decision_from_gates

CODES = {"BUF": "Buffalo Bills", "DEN": "Denver Broncos", "LAL": "Los Angeles Lakers",
         "PHI": "Philadelphia 76ers", "GSW": "Golden State Warriors", "PHX": "Phoenix Suns",
         "OKC": "Oklahoma City Thunder", "MIN": "Minnesota Timberwolves",
         "MIL": "Milwaukee Bucks", "ATL": "Atlanta Hawks", "CHI": "Chicago Bulls",
         "IND": "Indiana Pacers"}
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def _ticker_event(series, a, b, days):
    d = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days)
    return f"{series}-{d:%y}{MONTHS[d.month - 1]}{d:%d}{a}{b}"


def _cfg(**over):
    cfg = Config()
    cfg.n_simulations = 4000
    cfg.min_simulations = 2000
    cfg.max_mc_stderr = 0.02
    for k, v in over.items():
        setattr(cfg, k, v)
    return cfg


_BATCH_TS = {"ts": None}   # one shared retrieval time per fixture, like one real batch


def _market(conn, ticker, event, series, bid, ask, oi=64501, retrieved=None):
    """Insert or re-quote a demo market, keeping its game link.

    Production ingestion (kalshi_markets.py) preserves an existing game_id on
    re-ingest, so a re-quote must not clear it. Using INSERT OR REPLACE here
    once made the tests look as if the pipeline dropped slate links.
    """
    when = retrieved if retrieved is not None else (_BATCH_TS["ts"] or time.time())
    mid = (bid + ask) / 2
    exists = conn.execute("SELECT 1 FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if exists:
        conn.execute("UPDATE markets SET yes_bid=?, yes_ask=?, yes_mid=?, last_price=?, "
                     "open_interest=?, retrieved_at=? WHERE ticker=?",
                     (bid, ask, mid, ask, oi, when, ticker))
    else:
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,league,"
            "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,"
            "market_kind,side_team,line,source,retrieved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ticker, event, series, f"{ticker} wins", "NFL", bid, ask, mid, ask, oi, oi * 3,
             "2099-12-27T21:30:00Z", None, None, None, None, "kalshi_demo", when))
    conn.commit()


def _seed(conn, ts):
    demo = record_ingestion(conn, "kalshi_demo",
                            "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                            b'{"markets": []}', "kalshi_demo_markets", 10259, "demo", retrieved_at=ts)
    ratings = record_ingestion(conn, "site.api.espn.com",
                               "https://site.api.espn.com/apis/v2/sports/football/nfl/standings",
                               b'{"children": []}', "espn_standings_fallback", 2,
                               "Tier-B fallback", retrieved_at=ts)
    for team, pf, pa in (("Buffalo Bills", 27.4, 21.0), ("Denver Broncos", 22.1, 24.8)):
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,wins,losses,points_for,"
            "points_against,source,retrieved_at,payload_sha256) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("NFL", team, "2026", 15, 9, 6, pf * 15, pa * 15,
             "site.api.espn.com (Tier B fallback)", ts, ratings["sha256"]))
    conn.commit()
    assert demo["sha256"] and ratings["sha256"]


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "decided.db")
    ts = time.time()
    _BATCH_TS["ts"] = ts
    _seed(c, ts)
    upsert_team_abbreviations(c, CODES, "NFL", "site.api.espn.com (Tier B fallback)", ts)
    yield c
    c.close()


def _fair_event(conn, ev, *, days_ok=True):
    _market(conn, f"{ev}-BUF", ev, "KXNFLGAME", 0.76, 0.78)
    _market(conn, f"{ev}-DEN", ev, "KXNFLGAME", 0.23, 0.24)


# ---------------------------------------------------------------- 1. decided


def test_event_decided_on_the_book_is_refused_even_with_a_future_close(conn):
    """The live incident shape: one club bid 0.97 while close_time is 2 days away."""
    ev = _ticker_event("KXNFLGAME", "BUF", "DEN", days=2)
    _market(conn, f"{ev}-BUF", ev, "KXNFLGAME", 0.97, 0.99)
    _market(conn, f"{ev}-DEN", ev, "KXNFLGAME", 0.01, 0.03)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 0
    assert out["reasons"].get("event already decided on the book") == 1
    assert conn.execute("SELECT COUNT(*) c FROM games").fetchone()["c"] == 0


def test_fair_event_is_not_refused_by_the_decided_rule(conn):
    ev = _ticker_event("KXNFLGAME", "BUF", "DEN", days=2)
    _fair_event(conn, ev)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 1, out
    assert "event already decided on the book" not in out["reasons"]


def test_decided_threshold_is_configurable_and_symmetric():
    cfg = _cfg()
    open_book = [{"ticker": "T-A", "yes_bid": 0.80, "yes_ask": 0.82},
                 {"ticker": "T-B", "yes_bid": 0.18, "yes_ask": 0.20}]
    assert ms.decided_reason(open_book, cfg) is None
    # the other club's ask of 0.04 implies this club is priced at >= 0.96: decided
    by_ask = [{"ticker": "T-A", "yes_bid": 0.80, "yes_ask": 0.82},
              {"ticker": "T-B", "yes_bid": 0.02, "yes_ask": 0.04}]
    assert "decided on the book" in ms.decided_reason(by_ask, cfg)
    # the same book is NOT decided under a looser configured threshold
    assert ms.decided_reason(by_ask, _cfg(slate_decided_price_usd=0.99)) is None
    # a bid at the threshold is decided (>=, not >)
    by_bid = [{"ticker": "T-A", "yes_bid": 0.95, "yes_ask": 0.97},
              {"ticker": "T-B", "yes_bid": 0.02, "yes_ask": 0.05}]
    assert "decided on the book" in ms.decided_reason(by_bid, cfg)


# ------------------------------------------------------------- 2. past dates


def test_event_dated_before_today_is_refused(conn):
    ev = _ticker_event("KXNFLGAME", "BUF", "DEN", days=-3)
    _fair_event(conn, ev)
    out = build_market_slate(conn, _cfg())
    assert out["created"] == 0
    assert out["reasons"].get("event date already past") == 1


def test_past_date_switch_is_off_by_default():
    assert Config().slate_allow_past_event_dates is False
    assert ms.event_date_is_past("2000-01-01", Config()) is True
    assert ms.event_date_is_past("2099-01-01", Config()) is False
    assert ms.event_date_is_past(None, Config()) is False


# ------------------------------------------- 3. pre-existing game re-checked


def test_game_created_before_the_guard_is_retired_once_decided(conn):
    """A slate row that exists from an earlier cycle must not be ordered later."""
    ev = _ticker_event("KXNFLGAME", "BUF", "DEN", days=2)
    _fair_event(conn, ev)
    assert build_market_slate(conn, _cfg())["created"] == 1
    # the book moves: BUF is now decided
    _market(conn, f"{ev}-BUF", ev, "KXNFLGAME", 0.97, 0.99)
    _market(conn, f"{ev}-DEN", ev, "KXNFLGAME", 0.01, 0.03)

    class Boom:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

        def place_order(self, **kw):  # must never be reached
            raise AssertionError("ordered a decided event")

    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, _cfg(min_ev_per_contract_usd=0.0, min_edge_prob=0.0,
                                     max_estimator_disagreement=0.99),
                          kalshi_client=Boom(), mode="live", summary=summary)
    assert summary["signals"] == 0 and summary["bets"] == 0
    assert f"MK-{ev}" in summary["slate"]["refused_live"]
    assert "decided on the book" in summary["slate"]["refused_live"][f"MK-{ev}"]


# --------------------------------------------- 4. AGREEMENT hard for slate only


def _gates_with_only(failed: str):
    names = ["FRESHNESS", "PROVENANCE", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT", "SAMPLE_MC",
             "LIQUIDITY", "EVENT_INTEGRITY", "CONCENTRATION", "RISK_LIMITS"]
    return [{"gate_name": n, "passed": n != failed, "value": "", "detail": ""} for n in names]


def test_agreement_failure_is_a_reject_for_the_slate_only():
    cfg = Config()
    gates = _gates_with_only("AGREEMENT")           # 9/10 pass, AGREEMENT is the one failure
    slate_cfg = replace(cfg, hard_gates=ms.slate_hard_gates(cfg))
    assert decision_from_gates(gates, slate_cfg)["decision"] == "REJECT"
    # the policy this replaces: 9/10 with no hard AGREEMENT is a BET
    assert decision_from_gates(gates, replace(cfg, hard_gates=("PROVENANCE", "RISK_LIMITS")))[
        "decision"] == "BET"


def test_sports_profile_hard_gates_are_unchanged():
    assert Config().hard_gates == ("PROVENANCE", "RISK_LIMITS")
    assert "AGREEMENT" in Config().slate_hard_gates


def test_slate_hard_gates_is_the_union_of_both_hard_sets():
    cfg = Config()
    hard = ms.slate_hard_gates(cfg)
    assert set(hard) == {"PROVENANCE", "RISK_LIMITS", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT"}
    assert len(hard) == len(set(hard))


def test_slate_strategy_is_a_new_preregistered_id_and_v1_is_frozen_history():
    from savehumanity.strategies import default_strategies
    ids = [s["strategy_id"] for s in default_strategies(Config())]
    assert STRATEGY_ID_MARKET_SLATE == "SH-STRAT-006-market-slate-neutral-fullgame-v2"
    assert STRATEGY_ID_SLATE_V1 == "SH-STRAT-005-market-slate-neutral-fullgame-v1"
    assert STRATEGY_ID_MARKET_SLATE in ids and STRATEGY_ID_SLATE_V1 in ids
    spec = next(s for s in default_strategies(Config()) if s["strategy_id"] == STRATEGY_ID_MARKET_SLATE)
    assert "decided_market" in spec and "agreement" in spec and "dedup" in spec
    assert "AGREEMENT*" in spec["gates"]


# --------------------------------------- 5. event-level dedup across strategies


def _forced_bet_cfg():
    # max_model_market_gap widened: EDGE_VS_MARKET now measures the
    # INDEPENDENT edge (2026-12-30), and this fixture's independent gap
    # is legitimately above the 0.20 production sanity cap.
    cfg = _cfg(min_ev_per_contract_usd=0.0, min_edge_prob=0.0,
               max_estimator_disagreement=0.99, max_market_spread_usd=0.5,
               max_model_market_gap=0.99)
    return cfg


class FakeClient:
    base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

    def __init__(self):
        self.calls = []

    def place_order(self, **kw):
        self.calls.append(kw)
        return {"order": {"order_id": f"demo-{len(self.calls)}", "status": "accepted"}}


def _bet_setup(conn):
    ev = _ticker_event("KXNFLGAME", "BUF", "DEN", days=2)
    _market(conn, f"{ev}-BUF", ev, "KXNFLGAME", 0.30, 0.32)
    _market(conn, f"{ev}-DEN", ev, "KXNFLGAME", 0.68, 0.70)
    return ev


def test_control_a_clean_event_does_place_an_order(conn):
    _bet_setup(conn)
    client = FakeClient()
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "kalshi_authenticated": True}
    evaluate_market_slate(conn, _forced_bet_cfg(), kalshi_client=client, mode="live", summary=summary)
    assert summary["bets"] >= 1 and client.calls, summary


def test_open_position_under_the_old_strategy_id_blocks_a_new_order(conn):
    """The SH-STRAT-005 resting position must stop a SH-STRAT-006 order on the same event."""
    ev = _bet_setup(conn)
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,placed_at,kalshi_order_id,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        ("legacy-005", f"{ev}-BUF", "yes", 6, 0.31, 0.25, STRATEGY_ID_SLATE_V1,
         "resting", time.time(), "legacy-order", "kalshi_demo"))
    conn.commit()
    client = FakeClient()
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "kalshi_authenticated": True}
    evaluate_market_slate(conn, _forced_bet_cfg(), kalshi_client=client, mode="live", summary=summary)
    assert client.calls == [], "a second order was placed on an event already held"


def test_closed_position_does_not_block_a_new_order(conn):
    ev = _bet_setup(conn)
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,placed_at,kalshi_order_id,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        ("legacy-closed", f"{ev}-BUF", "yes", 6, 0.31, 0.25, STRATEGY_ID_SLATE_V1,
         "closed", time.time(), "legacy-order", "kalshi_demo"))
    conn.commit()
    assert ms._open_position_in_event(conn, ev) is False
    client = FakeClient()
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [], "kalshi_authenticated": True}
    evaluate_market_slate(conn, _forced_bet_cfg(), kalshi_client=client, mode="live", summary=summary)
    assert client.calls, "a closed position must not block trading"
