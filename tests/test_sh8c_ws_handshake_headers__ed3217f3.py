"""Regression (arena/ed3217f3): the sh8c4f2a9e1b7d6c WebSocket and REST helpers
sent 'KALSHI-ACCESS-KEY-ID', which Kalshi does not recognise (401). The
official header is 'KALSHI-ACCESS-KEY'.
Sources: https://docs.kalshi.com/getting_started/api_keys ;
https://docs.kalshi.com/getting_started/quick_start_authenticated_requests"""
from pathlib import Path

from sh8c4f2a9e1b7d6c.wsfeed import build_handshake

ROOT = Path(__file__).resolve().parents[1]


class _FakeClient:
    configured = True
    key_id = "test-key-id"

    def _sign(self, method, path, ts):
        assert method == "GET" and path == "/trade-api/ws/v2"
        return "sig"


def test_handshake_uses_official_header_names():
    raw = build_handshake(_FakeClient(), "external-api-ws.demo.kalshi.co", "/trade-api/ws/v2").decode()
    assert "\r\nKALSHI-ACCESS-KEY: test-key-id\r\n" in raw
    assert "KALSHI-ACCESS-KEY-ID" not in raw
    assert "KALSHI-ACCESS-SIGNATURE: sig" in raw


def test_no_wrong_key_header_in_package():
    for f in (ROOT / "sh8c4f2a9e1b7d6c").glob("*.py"):
        assert "KALSHI-ACCESS-KEY-ID" not in f.read_text(), f.name


def test_rows_from_message_reads_current_string_dollar_schema():
    import json as _j
    from datetime import datetime, timezone
    from sh8c4f2a9e1b7d6c.wsfeed import rows_from_message
    frame = {"type": "ticker", "msg": {"market_ticker": "KX-TEST", "price_dollars": "0.4800",
                                       "yes_bid_dollars": "0.4500", "yes_ask_dollars": "0.5300"}}
    rows = rows_from_message(_j.dumps(frame).encode(), ts=datetime(2026, 12, 28, tzinfo=timezone.utc))
    assert len(rows) == 1
    assert rows[0]["ticker"] == "KX-TEST"
    assert abs(rows[0]["price_usd"] - 0.48) < 1e-9
