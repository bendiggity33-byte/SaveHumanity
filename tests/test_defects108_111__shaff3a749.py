"""Residual #108-#111 completion — session shaff3a749 (claim #227).

Core fixes landed earlier (sh0b44cda2): reports exclusion, order_plan +
settle-only-if-sent, geo breaker, tick snapping. These strict tests pin
the RESIDUAL gaps verified 2026-12-28:
- #108: SYN detector missed prefix-token tickers ('SYN-T'); dashboard and
  pipeline-snapshot PnL aggregates included synthetic fixtures.
- #109/#110/#111: live-path verification pins (order_plan sent-price
  caps, was_order_sent guard, geo predicate, whole-cent enforcement).
"""
import pytest

from savehumanity.analysis import is_synthetic_record
from savehumanity.config import Config
from savehumanity.dashboard import generate_dashboard
from savehumanity.db import connect
from savehumanity.kalshi_client import (
    KalshiClient, MockKalshiTransport, is_geo_restriction,
)
from savehumanity.reports import _trade_stats, is_synthetic_trade
from savehumanity.settlement import was_order_sent
from savehumanity.staking import executable_limit_cents, order_plan


# ---------------------------------------------------------------- #108 detector
@pytest.mark.parametrize("ticker", ["SYN-T", "KX-SYN-1", "KXPLATFORM(SYN)", "syn-2"])
def test_detector_catches_synthetic_token_shapes(ticker):
    assert is_synthetic_trade({"ticker": ticker, "source": "kalshi_demo"}) is True
    assert is_synthetic_record({"ticker": ticker, "source": "kalshi_demo"}) is True


@pytest.mark.parametrize("ticker", [
    "KXNBAGAME-26DEC26TORORL-TOR",   # real demo ticker
    "KXSYNTH-1",                      # SYN inside a word: not a token
    "KXASYNC-1",                      # SYN flanked by letters
])
def test_detector_does_not_false_flag_real_or_word_tickers(ticker):
    assert is_synthetic_trade({"ticker": ticker, "source": "kalshi_demo"}) is False
    assert is_synthetic_record({"ticker": ticker, "source": "kalshi_demo"}) is False


def test_detector_sources_and_labels():
    assert is_synthetic_trade({"ticker": "KX1", "source": "SEED_SYNTHETIC"}) is True
    assert is_synthetic_trade({"ticker": "KX1", "source": "mock_kalshi_demo"}) is True
    assert is_synthetic_trade({"ticker": "KX1", "event_label": "(SYN demo)"}) is True
    assert is_synthetic_trade({"ticker": "KX1", "source": "kalshi_demo"}) is False


def _insert_trade(conn, ticker, status, pnl, source="kalshi_demo", contracts=10, price=0.50):
    conn.execute(
        "INSERT INTO trades(ticker,status,pnl_usd,source,contracts,price_usd,outcome) "
        "VALUES(?,?,?,?,?,?,?)",
        (ticker, status, pnl, source, contracts, price,
         "win" if (pnl or 0) >= 0 else "loss"))


def test_trade_stats_exclude_prefix_token_synthetic(tmp_path):
    """The #136 pin shape: settled 'SYN-T' fixture must not enter PnL."""
    conn = connect(":memory:")
    _insert_trade(conn, "SYN-T", "settled", 5.0, source=None)
    _insert_trade(conn, "KXNBAGAME-26DEC26TORORL-TOR", "settled", -1.25)
    conn.commit()
    stats = _trade_stats(conn)
    assert stats["settled"] == 1
    assert stats["pnl"] == pytest.approx(-5.175)  # NET restated from price/contracts/outcome: -5.0 gross - 0.175 fee (arena/0b42067a)
    conn.close()


def test_dashboard_aggregates_exclude_synthetic(tmp_path):
    conn = connect(tmp_path / "d.db")
    _insert_trade(conn, "KXNBAGAME-26DEC26TORORL-TOR", "settled", -1.25)
    _insert_trade(conn, "SYN-T", "closed", 99.0, source=None)  # would poison realized
    conn.commit()
    out = tmp_path / "docs"
    generate_dashboard(conn, Config(), out)
    page = (out / "trades.html").read_text()
    assert "Synthetic fixtures excluded from aggregates: 1" in page
    # NET restated (arena/0b42067a): stored -1.25 is legacy gross-era fixture
    # pnl; dashboard restates settled loss 10@0.50 -> -5.0 gross - 0.175 fee.
    assert "Realized (settled+exited): $-5.17" in page
    assert "SYN-T †" in page  # fixture still listed, marked, never aggregated
    conn.close()


def test_pipeline_snapshot_filters_synthetic():
    """Pin: bankroll snapshot must use the #108 helper, not a raw SUM."""
    import inspect
    from savehumanity import pipeline
    src = inspect.getsource(pipeline.run_pipeline)
    assert "is_synthetic_trade" in src
    assert "SELECT COALESCE(SUM(pnl_usd),0) s FROM trades WHERE status='settled'" not in src


# ---------------------------------------------------------------- #109 live path
def test_order_plan_caps_units_and_cost_at_sent_price():
    plan = order_plan(2.0, 10.0, 0.50, max_units=1.0, max_contracts=500)
    assert plan["units"] == 1.0                 # 1-unit standardization cap
    assert plan["contracts"] == 20
    assert plan["cost_usd"] <= plan["stake_cap_usd"] + 1e-9


def test_order_plan_refuses_sub_cent_prices():
    plan = order_plan(0.25, 10.0, 0.005)        # the #109 defect price
    assert plan["contracts"] == 0
    assert "non-tradable" in plan["reason"]
    assert executable_limit_cents(0.545) == 54  # floored: never pay above model
    assert executable_limit_cents(0.005) is None


def test_was_order_sent_guard():
    base = {"source": "kalshi_demo", "status": "placed_local",
            "kalshi_order_id": None, "placed_at": None}
    assert was_order_sent(base) is False                       # never sent
    assert was_order_sent({**base, "placed_at": 123.0}) is True  # pipeline-stamped
    assert was_order_sent({**base, "kalshi_order_id": "abc"}) is True
    assert was_order_sent({**base, "status": "resting"}) is True
    assert was_order_sent({**base, "source": "mock_kalshi_demo"}) is True


# ---------------------------------------------------------------- #110 geo + #111 wire
def test_geo_predicate():
    assert is_geo_restriction(403, "Trading is not currently allowed in Washington") is True
    assert is_geo_restriction(403, "generic forbidden") is False
    assert is_geo_restriction(500, "not currently allowed") is False


def test_client_rejects_non_integer_cents_and_sends_on_grid():
    from savehumanity.kalshi_client import KalshiError
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    with pytest.raises(KalshiError):
        client.place_order(ticker="KX1", action="buy", side="yes", count=1,
                           yes_price_cents=54.5, client_order_id="t-1")
    client.place_order(ticker="KX1", action="buy", side="yes", count=1,
                       yes_price_cents=54, client_order_id="t-2")
    import json as _json
    _, _, _, body = transport.calls[-1]
    if isinstance(body, (bytes, bytearray)):
        body = _json.loads(body.decode())
    assert body["price"] == "0.5400"  # whole-cent grid, never 0.5450
