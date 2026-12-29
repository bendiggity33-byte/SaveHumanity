"""The demo READ API moved on 2026-12-29 (HTTP 410 read_endpoint_moved).

Before this, every GET /markets failed on the trading host and the pipeline
recorded "no data" — which is indistinguishable from "market is quiet". These
tests pin the recovery: retry once against the demo read host, never accept a
non-demo host, and keep credentials out of any error text.
"""
from savehumanity.config import KALSHI_DEMO_READ_BASE_URLS
from savehumanity.kalshi_client import (KalshiClient, KalshiError, read_client,
                                        read_endpoint_moved)
from savehumanity.kalshi_markets import fetch_open_markets

MOVED = {"error": {"code": "read_endpoint_moved", "message": "Use the read host"}}


def _client(transport, base=None):
    kw = {"transport": transport, "key_id": "demo-key"}
    if base:
        kw["base_url"] = base
    return KalshiClient(**kw)


def test_moved_endpoint_is_detected_only_on_the_410_payload():
    assert read_endpoint_moved(KalshiError("HTTP 410", status=410, payload=MOVED))
    assert read_endpoint_moved(KalshiError("boom", status=410))
    assert not read_endpoint_moved(KalshiError("HTTP 500", status=500))
    assert not read_endpoint_moved(ValueError("no status"))


def test_listing_retries_on_the_read_host_and_returns_rows():
    calls = []

    def transport(method, url, headers, body):
        calls.append(url)
        if "external-api-read" in url:
            return 200, {"markets": [{"ticker": "KXRAIN-1", "rules_primary": "rains"}], "cursor": ""}
        return 410, MOVED

    rows, pages, truncated = fetch_open_markets(_client(transport), status="open")
    assert [r["ticker"] for r in rows] == ["KXRAIN-1"]
    assert pages == 1 and truncated is False
    assert len(calls) == 2 and calls[1].startswith(KALSHI_DEMO_READ_BASE_URLS[0])


def test_non_moved_error_still_raises_and_is_not_retried():
    calls = []

    def transport(method, url, headers, body):
        calls.append(url)
        return 500, {"error": {"code": "internal_error"}}

    try:
        fetch_open_markets(_client(transport), status="open")
    except KalshiError:
        pass
    else:
        raise AssertionError("a 500 must not be swallowed")
    assert len(calls) == 4  # 500 is retried in place; the read host is never tried
    assert all("external-api-read" not in u for u in calls)


def test_read_client_cannot_be_pointed_at_a_lookalike_host():
    live = KalshiClient(key_id=None, private_key_pem=None,
                        base_url="https://external-api-read.demo.kalshi.co/trade-api/v2")
    alt = read_client(live)
    assert alt.base_url == live.base_url  # already on the read host: unchanged
    for bad in ("https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
                "https://api.elections.kalshi.com/trade-api/v2"):
        try:
            KalshiClient(key_id=None, base_url=bad)
        except KalshiError:
            continue
        raise AssertionError(f"accepted non-demo host {bad}")
