import base64

from sh_c3c1f71f import kalshi_api
from sh_c3c1f71f.kalshi_api import (KalshiClient, build_order_legacy_payload,
                                    build_order_v2_payload, load_private_key,
                                    orderbook_mid, sign_text)


def _ed25519_pem():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    key = Ed25519PrivateKey.generate()
    return key, key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()).decode()


def test_signing_scheme_matches_official_spec():
    """message = ts + METHOD + path-without-query; base64 signature."""
    key, pem = _ed25519_pem()
    parsed = load_private_key(pem)
    sig = sign_text(parsed, "1700000000000GET/trade-api/v2/markets")
    raw = base64.b64decode(sig)
    assert len(raw) == 64  # Ed25519 signature length
    # verify round trip
    parsed.public_key().verify(raw, b"1700000000000GET/trade-api/v2/markets")


def test_v2_payload_bid_ask_mapping():
    p = build_order_v2_payload("KXDTEST", "yes", "buy", 5, 40, "coid-1")
    assert p["side"] == "bid" and p["price"] == "0.4000" and p["count"] == "5.00"
    p2 = build_order_v2_payload("KXDTEST", "no", "buy", 5, 40, "coid-2")
    assert p2["side"] == "ask" and p2["price"] == "0.6000"
    p3 = build_order_v2_payload("KXDTEST", "yes", "sell", 5, 40, "coid-3")
    assert p3["side"] == "ask"
    assert build_order_legacy_payload("KXDTEST", "no", "buy", 5, 40, "coid-4")["no_price"] == 40


def test_prod_host_refused():
    try:
        KalshiClient(base_url="https://api.elections.kalshi.com")
        raise AssertionError("prod host accepted")
    except kalshi_api.KalshiAuthError:
        pass


def test_mock_backend_read_only_flow():
    c = KalshiClient(backend="mock")
    out = c.auth_check()
    assert out["backend"] == "mock" and out["read_only"] is True
    assert out["authenticated"] is True
    assert "balance" in out


def test_mock_order_fill_and_duplicate_protection():
    c = KalshiClient(backend="mock")
    now = c.mock.now_s
    c.mock.upsert_market("KXTEST-DUP", "test market", "generic", 50,
                         now + 3600, 0.5)
    r1 = c.place_order("KXTEST-DUP", "yes", "buy", 10, 52, "coid-dup-1")
    assert r1["order"]["status"] == "FILLED"
    r2 = c.place_order("KXTEST-DUP", "yes", "buy", 10, 52, "coid-dup-1")
    assert r2.get("duplicate") is True and r2["order"]["order_id"] == r1["order"]["order_id"]


def test_orderbook_mid():
    book = {"orderbook": {"bids": [[40, 10]], "asks": [[44, 10]]}}
    assert orderbook_mid(book) == 42


def test_ws_price_extraction():
    from sh_c3c1f71f import kalshi_ws
    pts = kalshi_ws.extract_price_points([
        {"market_ticker": "A", "ts": 100, "price": 0.55},
        {"msg": {"market_ticker": "B", "ts": 101, "price": 0.31}},
        {"market_ticker": "C", "ts": 102},
    ])
    assert {p["ticker"] for p in pts} == {"A", "B"}
    assert pts[0]["price_c"] == 55
