"""Tests: Ed25519 against the RFC 8032 §7.1 vector, demo guard, duplicate guard."""
import base64
import pytest

from sh_arena8804f45e.config import (Settings, assert_demo_url, is_demo_url,
                                 DEMO_WRITE_BASE)
from sh_arena8804f45e.kalshi_client import (ed25519_sign, _publickey, _seed_from_pem,
                                        sign_request_text, KalshiDemoClient)

# RFC 8032 §7.1 TEST 1
SEED = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
PUB = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
SIG = ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33ba"
       "cc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")


def test_public_key_matches_rfc8032():
    assert _publickey(SEED).hex() == PUB


def test_signature_matches_rfc8032():
    assert ed25519_sign(SEED, b"").hex() == SIG


def test_sign_request_text_is_base64_64_bytes():
    sig = sign_request_text(SEED, "1766620800000", "GET", "/trade-api/v2/portfolio/balance?limit=5")
    raw = base64.b64decode(sig)
    assert len(raw) == 64


def test_query_string_stripped_before_signing():
    a = sign_request_text(SEED, "1", "GET", "/x?foo=bar", ) if False else None
    # deterministic message construction: same path with/without query -> same sig
    s1 = sign_request_text(SEED, "1000", "GET", "/trade-api/v2/markets?limit=5")
    s2 = sign_request_text(SEED, "1000", "GET", "/trade-api/v2/markets")
    assert s1 == s2


def test_seed_extraction_from_pkcs8_pem():
    # minimal PKCS#8 Ed25519 PEM built around the RFC seed
    der = bytes.fromhex("302e020100300506032b657004220420") + SEED
    pem = ("-----BEGIN PRIVATE KEY-----\n" + base64.b64encode(der).decode()
           + "\n-----END PRIVATE KEY-----\n")
    assert _seed_from_pem(pem) == SEED


@pytest.mark.parametrize("url", [
    "https://external-api.kalshi.com/trade-api/v2",
    "https://api.elections.kalshi.com/trade-api/v2",
    "http://example.com/trade-api/v2",
    "https://api.kalshi.com/trade-api/v2",
])
def test_non_demo_urls_refused(url):
    assert not is_demo_url(url)
    with pytest.raises(ValueError):
        assert_demo_url(url)


@pytest.mark.parametrize("url", [
    DEMO_WRITE_BASE,
    "https://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
])
def test_demo_urls_allowed(url):
    assert assert_demo_url(url) == url


def test_settings_refuses_production_host(monkeypatch):
    monkeypatch.setenv("KALSHI_DEMO_BASE_URL", "https://external-api.kalshi.com/trade-api/v2")
    with pytest.raises(ValueError):
        Settings.from_env()


def test_client_order_id_deterministic_and_unique():
    a = KalshiDemoClient.client_order_id("T", "yes", 55, 1, "2026-12-25", "n1")
    b = KalshiDemoClient.client_order_id("T", "yes", 55, 1, "2026-12-25", "n1")
    c = KalshiDemoClient.client_order_id("T", "no", 55, 1, "2026-12-25", "n1")
    d = KalshiDemoClient.client_order_id("T", "yes", 55, 1, "2026-12-25", "n2")
    assert a == b and a != c and a != d and len(a) == 36   # nonce -> new attempt


def test_duplicate_order_refused():
    s = Settings(kalshi_key_id="k", kalshi_private_key_pem="")
    c = KalshiDemoClient(s)
    seen = set()
    cid = KalshiDemoClient.client_order_id("T", "yes", 55, 1, "2026-12-25", "n1")
    seen.add(cid)
    r = c.place_order("T", "yes", 55, 1, "2026-12-25", seen, nonce="n1")
    assert r.status == "refused_duplicate"


def test_order_without_credentials_is_unavailable_not_an_order(tmp_path):
    s = Settings()
    c = KalshiDemoClient(s, tmp_path / "log.jsonl")
    r = c.place_order("T", "yes", 55, 1, "2026-12-25", set())
    assert r.status == "unavailable"


def _pem(seed: bytes = SEED) -> str:
    der = bytes.fromhex("302e020100300506032b657004220420") + seed
    return ("-----BEGIN PRIVATE KEY-----\n" + base64.b64encode(der).decode()
            + "\n-----END PRIVATE KEY-----\n")


def test_key_type_detection():
    from sh_arena8804f45e.kalshi_client import key_type
    assert key_type(_pem()) == "ed25519"


def test_client_signs_full_api_prefix_not_just_endpoint():
    """Kalshi requires /trade-api/v2/... in the signed path (401 otherwise)."""
    s = Settings(kalshi_key_id="KEYID", kalshi_private_key_pem=_pem())
    c = KalshiDemoClient(s)
    h = c._headers("GET", "/portfolio/balance")
    ts = h["KALSHI-ACCESS-TIMESTAMP"]
    expected = sign_request_text(SEED, ts, "GET",
                                 "/trade-api/v2/portfolio/balance", pem=_pem())
    wrong = sign_request_text(SEED, ts, "GET", "/portfolio/balance", pem=_pem())
    assert h["KALSHI-ACCESS-SIGNATURE"] == expected
    assert h["KALSHI-ACCESS-SIGNATURE"] != wrong
    assert h["KALSHI-ACCESS-KEY"] == "KEYID"


def test_sign_path_ignores_query_string():
    a = sign_request_text(SEED, "5", "GET", "/trade-api/v2/markets?limit=9")
    b = sign_request_text(SEED, "5", "GET", "/trade-api/v2/markets")
    assert a == b


# ---------------------------------------------------------------- V2 orders ---
def test_v2_buy_yes_is_bid_on_yes_scale():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient as K
    b = K.to_v2_order("T", "yes", 56, 1, "cid")
    assert b["side"] == "bid" and b["price"] == "0.5600"
    assert b["count"] == "1" and b["time_in_force"] == "good_till_canceled"
    assert b["self_trade_prevention_type"] == "taker_at_cross"


def test_v2_buy_no_is_ask_at_one_minus_price():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient as K
    for no_cents, yes_price in [(40, "0.6000"), (1, "0.9900"), (99, "0.0100")]:
        b = K.to_v2_order("T", "no", no_cents, 3, "cid")
        assert b["side"] == "ask" and b["price"] == yes_price


def test_v2_rejects_out_of_range_price_and_side():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient as K
    for bad in (0, 100, -5):
        try:
            K.to_v2_order("T", "yes", bad, 1, "cid"); raise AssertionError("price accepted")
        except ValueError:
            pass
    try:
        K.to_v2_order("T", "maybe", 50, 1, "cid"); raise AssertionError("side accepted")
    except ValueError:
        pass


def test_client_order_id_is_uuid_shaped_and_deterministic():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient as K
    a = K.client_order_id("T", "yes", 55, 1, "2026-12-25")
    b = K.client_order_id("T", "yes", 55, 1, "2026-12-25")
    import re
    assert a == b
    assert re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", a)


def test_cancel_requires_ticker_for_shard_routing():
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient
    c = KalshiDemoClient(Settings())
    r = c.cancel_order("", "T")
    assert r.status == "error"


# ------------------------------------------------------- shard transfers ----
def test_shard_transfer_amount_is_centicents_and_never_crosses_accounts():
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient
    c = KalshiDemoClient(Settings())          # no credentials -> no network
    # identical shards are refused before any request
    assert c.transfer_between_shards(3, 3, 100).status == "error"
    assert c.transfer_between_shards(0, 3, 0).status == "error"
    # with no credentials the request cannot be sent, but it must never raise
    assert c.transfer_between_shards(0, 3, 100).status == "unavailable"


def test_shard_transfer_body_uses_centicents():
    import json
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient
    sent = {}

    class Fake(KalshiDemoClient):
        def _request(self, method, path, body=None, timeout=15):
            sent.update({"method": method, "path": path, "body": body})
            from sh_arena8804f45e.kalshi_client import KalshiResult
            return KalshiResult("ok", path, {}, "", "")

    c = Fake(Settings(kalshi_key_id="k", kalshi_private_key_pem="x"))
    c.transfer_between_shards(0, 3, 100)        # $1.00 in cents
    assert sent["path"] == "/portfolio/intra_exchange_instance_transfer"
    assert sent["body"]["amount"] == 10000     # centicents: 1 USD = 10,000
    assert sent["body"]["source_exchange_shard"] == 0
    assert sent["body"]["destination_exchange_shard"] == 3
    assert sent["body"]["source"] == "event_contract"
    assert sent["body"]["destination"] == "event_contract"


class _HTTP429(Exception):
    pass


def test_retry_policy_is_read_only_and_bounded():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient
    assert KalshiDemoClient.RETRY_STATUSES == (429, 500, 502, 503, 504)
    import inspect
    src = inspect.getsource(KalshiDemoClient._request)
    assert "is_read and e.code in self.RETRY_STATUSES" in src
    assert "is_read = method.upper() == \"GET\"" in src


def test_throttle_interval_configured():
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient
    assert 0 < KalshiDemoClient.MIN_INTERVAL_S <= 1.0


def test_shard_balances_parses_dollar_strings_and_cents():
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient, KalshiResult

    class Fake(KalshiDemoClient):
        def _request(self, method, path, body=None, timeout=15, attempts=None):
            return KalshiResult("ok", path, {
                "balance": 19768, "balance_dollars": "197.6846",
                "balance_breakdown": [
                    {"exchange_index": 0, "balance": "73.6864"},
                    {"exchange_index": 1, "balance": "0.0000"},
                    {"exchange_index": 3, "balance": "50.0000"},
                ]}, "", "")

    b = Fake(Settings()).shard_balances()
    assert b[0] == 7369 and b[1] == 0 and b[3] == 5000   # 73.6864 -> 7369c


def test_transfer_body_sends_uuid_client_transfer_id():
    import uuid as _uuid
    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient, KalshiResult
    sent = {}

    class Fake(KalshiDemoClient):
        def _request(self, method, path, body=None, timeout=15, attempts=None):
            sent.update(body or {})
            return KalshiResult("ok", path, {}, "", "")

    Fake(Settings()).transfer_between_shards(0, 1, 35)
    cid = sent["client_transfer_id"]
    assert len(cid) == 36
    _uuid.UUID(cid)                     # parses as a real UUID
