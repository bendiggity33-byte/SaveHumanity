"""Canonical-path regression tests, session arena/98297a21.

Covers the fixes made while consolidating this session's work onto the
flagship ``savehumanity`` package:
  * ``python -m savehumanity`` entrypoint (was importing a missing .cli)
  * CreateOrder V2 order placement (legacy /portfolio/orders was removed
    by Kalshi in June 2026; verified against official docs 2026-12-25)
  * NO-side exit price conversion (YES-terms quoting)
  * live ingest continuing past a Kalshi auth failure (no early return)
  * market upsert preserving game linkage columns
"""
import json

import pytest

from savehumanity import __main__ as pkg_main
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.exits import apply_exit, evaluate_exit
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.kalshi_markets import ingest_kalshi_markets


def _mock_client(markets=None):
    return KalshiClient(transport=MockKalshiTransport(markets=markets or {}))


def test_package_main_entrypoint_resolves_to_pipeline():
    assert pkg_main.main is not None
    import savehumanity.pipeline as pipeline
    assert pkg_main.main is pipeline.main


def test_order_uses_v2_endpoint_with_bid_yes_dollar_string_price():
    c = _mock_client({"T1": {"ticker": "T1"}})
    c.place_order(ticker="T1", action="buy", side="yes", count=10,
                  yes_price_cents=55, client_order_id="ord-1")
    method, url, _h, body = c.transport.calls[-1]
    assert method == "POST"
    assert url.endswith("/trade-api/v2/portfolio/events/orders")
    payload = json.loads(body.decode())
    assert payload["side"] == "bid"          # buy YES -> bid
    assert payload["price"] == "0.5500"      # dollar string, Yes terms
    assert payload["count"] == "10.00"       # fixed-point string
    assert payload["time_in_force"] == "good_till_canceled"
    assert payload["self_trade_prevention_type"] == "taker_at_cross"
    assert "yes_price" not in payload and "action" not in payload


@pytest.mark.parametrize("action,side,book", [
    ("buy", "yes", "bid"), ("sell", "no", "bid"),
    ("buy", "no", "ask"), ("sell", "yes", "ask"),
])
def test_v2_book_side_mapping(action, side, book):
    c = _mock_client({"T1": {"ticker": "T1"}})
    c.place_order(ticker="T1", action=action, side=side, count=1,
                  yes_price_cents=40, client_order_id=f"o-{action}-{side}")
    payload = json.loads(c.transport.calls[-1][3].decode())
    assert payload["side"] == book
    assert payload["price"] == "0.4000"  # always Yes terms, never held-side


def test_mock_order_idempotent_on_v2_endpoint():
    c = _mock_client({"T1": {"ticker": "T1"}})
    kw = dict(ticker="T1", action="buy", side="yes", count=5,
              yes_price_cents=50, client_order_id="dup-1")
    r1 = c.place_order(**kw)
    r2 = c.place_order(**kw)
    assert r1["order"]["order_id"] == r2["order"]["order_id"]
    assert r2.get("duplicate_prevented") is True
    assert len(c.transport.orders) == 1


def test_no_side_exit_sends_yes_terms_price(tmp_path):
    """Held NO at $0.30 -> YES price $0.70 must be sent (side=bid for sell/no)."""
    conn = connect(tmp_path / "t.db")
    # Priority-1 (session arena/3cc2740c): the held position must be a
    # CONFIRMED FILL and the mock SELL must confirm its fill
    # (immediate_fill) — an unfilled entry or unconfirmed sell now defers
    # instead of booking PnL. Price-terms conversion is what's under test.
    conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,strategy_id,status,filled_contracts) "
                 "VALUES(1,'T1','no',10,0.30,'SH-STRAT-001-fullgame-dual-estimator-v2','executed',10)")
    conn.commit()
    client = KalshiClient(transport=MockKalshiTransport(markets={"T1": {"ticker": "T1"}},
                                                        immediate_fill=True))
    dec = evaluate_exit(entry_price=0.30, current_price=0.10, model_prob_now=None, cfg=Config())
    assert dec["action"] == "EXIT"
    out = apply_exit(conn, conn.execute("SELECT * FROM trades WHERE id=1").fetchone(),
                     dec, current_held_price=0.10, client=client, mode="live")
    assert out["action"] == "EXIT"
    payload = json.loads(client.transport.calls[-1][3].decode())
    assert payload["side"] == "bid"         # sell NO -> bid
    assert payload["price"] == "0.9000"     # YES terms: 1 - 0.10


def test_live_ingest_continues_after_kalshi_auth_failure(tmp_path, monkeypatch):
    """Auth failure must log + continue to official sports ingest (no early return)."""
    import savehumanity.pipeline as pl

    class FailingClient(KalshiClient):
        def get_balance(self):
            raise RuntimeError("401 from demo host")

    sports_ran = {}
    import savehumanity.sports_data as sd
    monkeypatch.setattr(sd, "fetch_official_nba",
                        lambda conn: sports_ran.setdefault("ran", True) or {"ok": False, "errors": []})
    monkeypatch.setattr(sd, "link_markets_to_games", lambda conn: 0)
    # Isolate the injury-report leg: _live_ingest otherwise performs a REAL
    # network fetch of the official NBA injury PDF and stores it into the
    # repo's data/injury_reports/ (default base_dir), which flips
    # test_sh5d9766f0's archived-defect audit REAL_PDF==0 -> 1 in CI (where
    # egress works) while passing offline. (cf882b50 fix, cf. S7/S13 class.)
    def _offline_injury(url, **kwargs):
        raise RuntimeError("offline injury fixture")
    monkeypatch.setattr(sd, "fetch_latest_injury_pdf", _offline_injury)
    conn = connect(tmp_path / "t.db")
    summary = {"errors": []}
    ok = pl._live_ingest(conn, Config(), FailingClient(transport=MockKalshiTransport()), summary)
    assert sports_ran.get("ran") is True
    assert any("auth failed" in e for e in summary["errors"])


def test_get_retries_on_429_but_post_never_retries(monkeypatch):
    """Live evidence 2026-12-25: GET /portfolio/balance returned HTTP 429.

    GETs (idempotent) back off and retry; POSTs must never auto-retry
    (duplicate-order risk) — the caller retries with the same
    deterministic client_order_id instead."""
    import savehumanity.kalshi_client as kc
    monkeypatch.setattr(kc.time, "sleep", lambda _s: None)
    calls = {"n": 0}

    def flaky(method, url, headers, body):
        calls["n"] += 1
        if calls["n"] <= 2:
            return 429, {"error": {"code": "too_many_requests"}}
        return 200, {"balance": 123}

    c = KalshiClient(transport=flaky)
    assert c.get_balance() == {"balance": 123}
    assert calls["n"] == 3

    posts = {"n": 0}

    def always429(method, url, headers, body):
        posts["n"] += 1
        return 429, {"error": {"code": "too_many_requests"}}

    c2 = KalshiClient(transport=always429)
    with pytest.raises(kc.KalshiError):
        c2.place_order(ticker="T1", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="no-retry-1")
    assert posts["n"] == 1  # exactly one attempt: no auto-retry on orders


def test_market_upsert_preserves_game_linkage(tmp_path):
    conn = connect(tmp_path / "t.db")
    # Preserve linkage only when it is attached to a non-synthetic official
    # game; synthetic and orphaned links are cleared by the safety contract.
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,source) "
                 "VALUES('GAME-1','NBA','2026-12-26','Away','Home','stats.nba.com')")
    conn.execute("INSERT INTO markets(ticker,game_id,market_kind,side_team,line,league,source) "
                 "VALUES('T1','GAME-1','moneyline','HOME',NULL,'NBA','kalshi_demo')")
    conn.commit()

    class C:
        def get_markets(self, **kw):
            return {"markets": [{
                "ticker": "T1", "event_ticker": "EV-1", "series_ticker": "KXNBAGAME",
                "title": "Home wins", "yes_bid_dollars": "0.5100",
                "yes_ask_dollars": "0.5300", "last_price_dollars": "0.5200",
                "open_interest_fp": "120", "volume_fp": "10", "status": "open",
            }], "cursor": ""}

    n = ingest_kalshi_markets(conn, C(), Config(), {})
    assert n == 1
    row = conn.execute("SELECT * FROM markets WHERE ticker='T1'").fetchone()
    assert row["game_id"] == "GAME-1"          # linkage preserved (was NULLed by REPLACE)
    assert row["market_kind"] == "moneyline"
    assert row["yes_mid"] == pytest.approx(0.52)
