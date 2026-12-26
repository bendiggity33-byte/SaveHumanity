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
