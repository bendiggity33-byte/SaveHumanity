"""Session sh73ffd36c: src/ parallel client gets the same 410 fix.

The canonical client is savehumanity/kalshi_client.py; this pins the
secondary src/h265218fff19__kalshi_client.py so its market-data GETs also
route to the read host while orders stay on the trade base, and the demo
guard is an exact-hostname check (was substring).
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from h265218fff19__kalshi_client import KalshiDemoClient, _is_demo_url  # noqa: E402
from h3ddd1ed648b__config import KALSHI_DEMO_READ_BASE, KALSHI_DEMO_REST_BASE  # noqa: E402


def _capturing_client():
    c = KalshiDemoClient(force_simulated=True)
    calls = []

    def fake(method, path, payload=None, base_url=None):
        calls.append((method, path, base_url))
        return {"ok": True}

    c._request = fake  # type: ignore[assignment]
    return c, calls


def test_market_gets_route_to_read_host():
    c, calls = _capturing_client()
    c.list_markets(limit=5)
    c.get_market("KXTEST-1")
    c.get_orderbook("KXTEST-1")
    assert [b for _, _, b in calls] == [KALSHI_DEMO_READ_BASE] * 3
    assert calls[0][1] == "/markets?limit=5"


def test_portfolio_and_default_gets_stay_on_trade_base():
    c, calls = _capturing_client()
    c.get_orders(limit=5)
    assert calls[0][2] is None  # default -> self.base_url (trade)
    assert c.base_url == KALSHI_DEMO_REST_BASE


def test_demo_guard_is_exact_hostname():
    assert _is_demo_url(KALSHI_DEMO_READ_BASE)
    assert _is_demo_url(KALSHI_DEMO_REST_BASE)
    assert not _is_demo_url("https://external-api.demo.kalshi.co.evil.example/trade-api/v2")
    assert not _is_demo_url("https://external-api-read.demo.kalshi.co.evil.example/trade-api/v2")
    assert not _is_demo_url("https://api.kalshi.com/trade-api/v2")
    with pytest.raises(ValueError):
        KalshiDemoClient(base_url="https://external-api.demo.kalshi.co.evil.example/trade-api/v2",
                         force_simulated=True)


def test_post_to_read_host_refused():
    c = KalshiDemoClient(force_simulated=True)
    c.simulated = False  # exercise the guard inside _request
    with pytest.raises(ValueError, match="read-only"):
        c._request("POST", "/portfolio/events/orders", {}, base_url=KALSHI_DEMO_READ_BASE)
