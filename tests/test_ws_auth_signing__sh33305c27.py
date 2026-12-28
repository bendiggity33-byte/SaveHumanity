"""Regression (arena/33305c27): the Kalshi WebSocket handshake must sign the
bare WS path '/trade-api/ws/v2', not the REST-prefixed path. Scheduled runs
were rejected with HTTP 401 when the REST helper was reused."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_tracker():
    spec = importlib.util.spec_from_file_location(
        "ws_tracker", ROOT / "scripts" / "hc2c89f791f0__live_ws_tracker.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT / "src"))
    spec.loader.exec_module(mod)
    return mod


class _FakeClient:
    key_id = "test-key-id"

    def __init__(self):
        self.messages = []

    def _sign(self, ts, method, path):
        self.messages.append((ts, method, path))
        return "sig"


def test_ws_handshake_signs_bare_ws_path():
    mod = _load_tracker()
    client = _FakeClient()
    headers = mod.ws_auth_headers(client)
    assert headers["KALSHI-ACCESS-KEY"] == "test-key-id"
    assert headers["KALSHI-ACCESS-SIGNATURE"] == "sig"
    (_, method, path), = client.messages
    assert method == "GET"
    assert path == "/trade-api/ws/v2"


def test_ticker_price_uses_current_dollar_schema():
    """Official schema: price_dollars / yes_bid_dollars / yes_ask_dollars are
    dollar strings (docs.kalshi.com/websockets/market-ticker). The legacy integer
    `price` field alone must not drop frames silently."""
    mod = _load_tracker()
    assert mod.ticker_price_dollars({"price_dollars": "0.4800"}) == 0.48
    assert mod.ticker_price_dollars(
        {"price_dollars": None, "yes_bid_dollars": "0.45", "yes_ask_dollars": "0.53"}) == 0.49
    assert mod.ticker_price_dollars({"price": 42}) == 0.42
    assert mod.ticker_price_dollars({}) is None


def test_select_tickers_ranks_by_24h_volume_and_skips_missing():
    mod = _load_tracker()
    markets = [
        {"ticker": "LOW", "volume_24h": "1.00"},
        {"ticker": "HIGH", "volume_24h_fp": "900.00"},
        {"ticker": "MID", "volume_24h": 50},
        {"volume_24h": "999"},  # no ticker -> skipped
    ]
    assert mod.select_tickers(markets, limit=2) == ["HIGH", "MID"]
    assert mod.select_tickers([{"ticker": "X"}]) == ["X"]
