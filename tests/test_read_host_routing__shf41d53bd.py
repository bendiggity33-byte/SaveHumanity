"""Kalshi demo read/trading host routing (session shf41d53bd, claim #294).

Kalshi stopped accepting REST GETs on the demo trading host on 2026-12-28
(HTTP 410 ``read_endpoint_moved``; official docs:
https://docs.kalshi.com/getting_started/api_environments). GETs belong on
``external-api-read.demo.kalshi.co``; POST/PUT/DELETE stay on
``external-api.demo.kalshi.co``; the shared ``demo-api.kalshi.co`` host
serves both. These tests pin the routing matrix offline (recording fake
transport, no network, no credentials beyond a throwaway Ed25519 key).
"""
from __future__ import annotations

import base64

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from savehumanity.config import (KALSHI_DEMO_BASE_URLS, KALSHI_DEMO_READ_BASE_URL,
                                  KALSHI_DEMO_SHARED_BASE_URL, KALSHI_DEMO_TRADING_BASE_URL,
                                  demo_base_role, demo_read_base_url, demo_trading_base_url)
from savehumanity.kalshi_client import KalshiClient, KalshiError, is_read_endpoint_moved

READ = KALSHI_DEMO_READ_BASE_URL
TRADING = KALSHI_DEMO_TRADING_BASE_URL
SHARED = KALSHI_DEMO_SHARED_BASE_URL
ALL_BASES = [READ, TRADING, SHARED]


class Recorder:
    def __init__(self, status=200, payload=None):
        self.calls = []
        self.status = status
        self.payload = payload if payload is not None else {"ok": True}

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        return self.status, self.payload


def _pem():
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(serialization.Encoding.PEM,
                            serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()
    return key, pem


# --- config helpers -----------------------------------------------------------

def test_config_default_base_is_read_host():
    # GET-dominated callers default to KALSHI_DEMO_BASE_URLS[0].
    assert KALSHI_DEMO_BASE_URLS[0] == READ
    assert set(KALSHI_DEMO_BASE_URLS) == {READ, TRADING, SHARED}


@pytest.mark.parametrize("base,read,role", [
    (TRADING, READ, "trading"),
    (READ, READ, "read"),
    (SHARED, SHARED, "shared"),
])
def test_demo_read_base_url_matrix(base, read, role):
    assert demo_read_base_url(base) == read
    assert demo_base_role(base) == role


@pytest.mark.parametrize("base,trading,role", [
    (READ, TRADING, "read"),
    (TRADING, TRADING, "trading"),
    (SHARED, SHARED, "shared"),
])
def test_demo_trading_base_url_matrix(base, trading, role):
    assert demo_trading_base_url(base) == trading
    assert demo_base_role(base) == role


def test_trading_base_never_resolves_to_read_host():
    for base in ALL_BASES:
        assert demo_base_role(demo_trading_base_url(base)) != "read"


@pytest.mark.parametrize("bad", [
    "https://external-api-read.kalshi.com/trade-api/v2",          # production read host
    "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
    "https://demo-api.kalshi.co@evil.invalid/trade-api/v2",
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
    "",
    None,
])
def test_demo_base_role_rejects_non_allowlisted(bad):
    with pytest.raises(ValueError):
        demo_base_role(bad)


# --- client routing matrix -----------------------------------------------------

@pytest.mark.parametrize("base", ALL_BASES)
def test_gets_route_to_read_host(base):
    rec = Recorder()
    c = KalshiClient(base_url=base, transport=rec)
    c.exchange_status()
    c.get_markets(limit=1)
    c.get_balance()
    c.get_orders()
    expected = demo_read_base_url(base)
    assert [u for _, u, _, _ in rec.calls] == [
        f"{expected}/exchange/status",
        f"{expected}/markets?limit=1&status=open",
        f"{expected}/portfolio/balance",
        f"{expected}/portfolio/orders?status=resting",
    ]
    assert all(m == "GET" for m, _, _, _ in rec.calls)


@pytest.mark.parametrize("base", ALL_BASES)
def test_writes_route_to_trading_host(base):
    rec = Recorder(payload={"order": {"order_id": "o1"}})
    c = KalshiClient(base_url=base, transport=rec)
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="route-test-1")
    expected = demo_trading_base_url(base)
    assert rec.calls[0][0] == "POST"
    assert rec.calls[0][1] == f"{expected}/portfolio/events/orders"
    assert demo_base_role(expected) != "read"  # orders never hit the read host


def test_delete_routes_to_trading_host():
    rec = Recorder()
    c = KalshiClient(base_url=READ, transport=rec)
    c.request("DELETE", "/portfolio/events/orders/abc")
    assert rec.calls[0][1] == f"{TRADING}/portfolio/events/orders/abc"


def test_default_client_gets_read_and_posts_trading():
    rec = Recorder(payload={"order": {"order_id": "o2"}})
    c = KalshiClient(transport=rec)
    assert c.base_url == READ
    c.get_balance()
    c.place_order(ticker="KXTEST-1", action="buy", side="no", count=1,
                  yes_price_cents=50, client_order_id="route-test-2")
    assert rec.calls[0][1].startswith(READ)
    assert rec.calls[1][1].startswith(TRADING)


def test_mutated_base_url_is_revalidated_and_rerouted():
    rec = Recorder()
    c = KalshiClient(base_url=TRADING, transport=rec)
    c.base_url = READ  # caller mutation: GET stays read, POST must go trading
    c.get_balance()
    c.request("POST", "/portfolio/events/orders", body={})
    assert rec.calls[0][1].startswith(READ)
    assert rec.calls[1][1].startswith(TRADING)
    # Hostile mutation: refused before the transport is reached.
    rec.calls.clear()
    c.base_url = "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        c.get_balance()
    with pytest.raises(KalshiError):
        c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                      yes_price_cents=50, client_order_id="must-not-send")
    assert rec.calls == []


@pytest.mark.parametrize("bad", [
    "https://external-api-read.kalshi.com/trade-api/v2",
    "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
    "https://external-api.demo.kalshi.co:444/trade-api/v2",
])
def test_client_rejects_lookalike_and_production_read_hosts(bad):
    with pytest.raises(KalshiError):
        KalshiClient(base_url=bad, transport=Recorder())


def test_url_for_reports_effective_hosts():
    c = KalshiClient(base_url=TRADING, transport=Recorder())
    assert c.url_for("GET", "/markets") == f"{READ}/markets"
    assert c.url_for("POST", "/portfolio/events/orders") == f"{TRADING}/portfolio/events/orders"
    assert c.read_base_url == READ and c.trading_base_url == TRADING


# --- signing is host-independent ----------------------------------------------

@pytest.mark.parametrize("base", ALL_BASES)
def test_signature_covers_same_path_on_every_host(base):
    key, pem = _pem()
    c = KalshiClient(key_id="kid", private_key_pem=pem, base_url=base, transport=Recorder())
    h = c._headers("GET", "/portfolio/balance")
    msg = f"{h['KALSHI-ACCESS-TIMESTAMP']}GET/trade-api/v2/portfolio/balance".encode()
    key.public_key().verify(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]), msg)  # raises if wrong


def test_signed_get_actually_sent_to_read_host_with_valid_signature():
    key, pem = _pem()
    rec = Recorder()
    c = KalshiClient(key_id="kid", private_key_pem=pem, base_url=TRADING, transport=rec)
    c.get_balance()
    method, url, headers, _ = rec.calls[0]
    assert url == f"{READ}/portfolio/balance"
    msg = f"{headers['KALSHI-ACCESS-TIMESTAMP']}GET/trade-api/v2/portfolio/balance".encode()
    key.public_key().verify(base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), msg)


# --- 410 read_endpoint_moved detection -----------------------------------------

def test_is_read_endpoint_moved():
    payload = {"error": {"code": "read_endpoint_moved",
                         "message": "Use https://external-api-read.demo.kalshi.co with the same request path."}}
    assert is_read_endpoint_moved(410, payload)
    assert is_read_endpoint_moved(410, None, "read_endpoint_moved")
    assert not is_read_endpoint_moved(404, payload)
    assert not is_read_endpoint_moved(410, {"error": "other"})


def test_410_moved_error_names_both_hosts():
    rec = Recorder(status=410, payload={"error": {"code": "read_endpoint_moved"}})
    c = KalshiClient(base_url=TRADING, transport=rec)
    with pytest.raises(KalshiError) as excinfo:
        c.get_balance()
    assert excinfo.value.status == 410
    assert READ in str(excinfo.value) and TRADING in str(excinfo.value)
    # GET routed to read host even though it (simulated) still answered 410.
    assert rec.calls[0][1].startswith(READ)


# --- GET-only collectors ---------------------------------------------------------

def test_settled_history_transport_defaults_to_read_host():
    from savehumanity.settled_history__sh04453c81 import PublicTransport, _demo_base
    assert _demo_base() == READ
    assert PublicTransport().base_url == READ
    assert PublicTransport(base_url=TRADING).base_url == READ   # mapped: GETs only
    assert PublicTransport(base_url=READ).base_url == READ
    assert PublicTransport(base_url=SHARED).base_url == SHARED  # shared stays shared


def test_category_probe_default_client_reads_via_read_host():
    rec = Recorder(payload={"markets": [], "cursor": ""})
    c = KalshiClient(transport=rec)  # probe constructs with no explicit base
    c.get_markets(limit=1)
    assert rec.calls[0][1].startswith(READ)


# --- canonical auth_check module ---------------------------------------------------

def test_auth_check_module_no_credentials_exit2(monkeypatch):
    from savehumanity import auth_check
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    monkeypatch.delenv("KALSHI_DEMO_BASE_URL", raising=False)
    assert auth_check.main() == 2


def test_auth_check_module_bad_base_url_exit1(monkeypatch):
    from savehumanity import auth_check
    monkeypatch.setenv("KALSHI_DEMO_BASE_URL", "https://external-api-read.kalshi.com/trade-api/v2")
    assert auth_check.main() == 1


# --- targeted resolution pass for open trades -----------------------------------------

def test_ingest_resolutions_targeted_pass_covers_open_trade_tickers(tmp_path):
    """Global settled listing crowded out by other series must not starve
    open trades: ingest_resolutions fetches each unresolved open ticker."""
    from savehumanity.db import connect
    from savehumanity.kalshi_client import MockKalshiTransport
    from savehumanity.config import Config
    from savehumanity.kalshi_markets import ingest_resolutions

    class FakeClient:
        base_url = TRADING

        def get_markets(self, **kw):  # global sweep sees only an unrelated series
            return {"markets": [{"ticker": "KXBTC-1", "series_ticker": "KXBTC",
                                 "result": "yes", "title": "BTC"}], "cursor": ""}

        def get_market(self, ticker):
            data = {
                "KXNBAGAME-OPEN1": {"ticker": "KXNBAGAME-OPEN1", "series_ticker": "KXNBAGAME",
                                    "result": "yes", "title": "Home wins"},
                "KXNBAGAME-OPEN2": {"ticker": "KXNBAGAME-OPEN2", "series_ticker": "KXNBAGAME",
                                    "title": "Not settled yet"},
            }
            return {"market": data.get(ticker, {})}

    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO trades(ticker, side, contracts, price_usd, status, source) "
                 "VALUES ('KXNBAGAME-OPEN1','yes',10,0.40,'executed','kalshi_demo')")
    conn.execute("INSERT INTO trades(ticker, side, contracts, price_usd, status, source) "
                 "VALUES ('KXNBAGAME-OPEN2','yes',10,0.40,'executed','kalshi_demo')")
    conn.commit()
    summary = {"errors": []}
    n = ingest_resolutions(conn, FakeClient(), Config(), summary)
    assert n == 2  # KXBTC-1 (global) + KXNBAGAME-OPEN1 (targeted); OPEN2 unsettled, skipped
    assert summary.get("resolutions_targeted_recorded") == 1
    rows = {r["ticker"]: r["result"] for r in conn.execute("SELECT * FROM market_resolutions")}
    assert rows["KXNBAGAME-OPEN1"] == "yes"
    assert "KXNBAGAME-OPEN2" not in rows


# --- legacy auth-check tree (sh_arena8804f45e) ---------------------------------------

def test_legacy_client_routes_get_to_read_host(tmp_path, monkeypatch):
    """tools/auth_check.py's client: GET on configured trading base must be
    sent to the read base; writes on a read base must go to trading."""
    import urllib.request as _urlreq

    from sh_arena8804f45e.config import Settings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient

    _, pem = _pem()
    seen = []

    class _Resp:
        def read(self):
            return b'{"balance": 100}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        seen.append(req.full_url)
        return _Resp()

    monkeypatch.setattr(_urlreq, "urlopen", fake_urlopen)
    s = Settings(kalshi_key_id="kid", kalshi_private_key_pem=pem, demo_base_url=TRADING)
    c = KalshiDemoClient(s, log_path=str(tmp_path / "log.jsonl"))
    r = c._request("GET", "/portfolio/balance")
    assert r.status == "ok"
    assert seen[-1] == f"{READ}/portfolio/balance"

    s2 = Settings(kalshi_key_id="kid", kalshi_private_key_pem=pem, demo_base_url=READ)
    c2 = KalshiDemoClient(s2, log_path=str(tmp_path / "log2.jsonl"))
    c2._request("POST", "/portfolio/events/orders", body={})
    assert seen[-1] == f"{TRADING}/portfolio/events/orders"
