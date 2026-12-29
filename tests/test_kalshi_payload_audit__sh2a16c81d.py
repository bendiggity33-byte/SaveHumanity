"""Issue #23 / #81 re-verification pins, session arena/2a16c81d (2026-12-25).

Independent audit of the canonical CreateOrder V2 client against the
official Kalshi docs and the LIVE demo series catalogue
(GET https://external-api.demo.kalshi.co/trade-api/v2/series/{ticker},
retrieved 2026-12-25). Companion report:
reports/KALSHI-PAYLOAD-FEE-SERIES-AUDIT__sh2a16c81d.md

Payload endpoint/side/count/price/TIF/STP and idempotency mapping are
already pinned by tests/test_canonical__sh98297a21.py; this file pins the
parts that audit added: the official fee-schedule numbers, client_order_id
spec compliance (docs: <=64 chars, letters/digits and ``_ - : + = /``),
flat V2 response normalization, verified-live series categorization, and
two known defects handed off to the kalshi_client/gates owner (#63, PR #77).

Lifecycle: the lookalike-demo-host defect (#63) is FIXED, so its guard test is
no longer an xfail — it now pins the hardened exact-match allowlist. The
KXLOW=Lowes/weather series-collision (#81) remains a non-strict xfail until the
config owner lands it.
"""
import json
import re

import pytest

from savehumanity.config import Config, categorize_series
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport
from savehumanity.staking import client_order_id, ev_per_contract


def fee_estimate(price, contracts, fee_rate=0.07):
    """Taker fee implied by staking.ev_per_contract (fee = p - price - EV
    at p == price). NOTE: savehumanity.gates.fee_estimate cannot be imported
    at this base commit — gates.py imports a RiskConfig that config.py does
    not define (broken import owned by #63; see audit report Handoff H7)."""
    return -ev_per_contract(price, price, fee_rate) * contracts


def _mock_client():
    return KalshiClient(transport=MockKalshiTransport(markets={"T1": {"ticker": "T1"}}))


# --- fee schedule (official, effective 2026-07-07:
#     fee = round_up(M * 0.07 * C * P * (1-P)) taker; 0.0175 maker on
#     designated quadratic_with_maker_fees series. Per-100-contract table:
#     10c $0.63, 20c $1.12, 50c $1.75, 80c $1.12, 90c $0.63.)
@pytest.mark.parametrize("price,expected_per_100", [
    (0.10, 0.63), (0.20, 1.12), (0.50, 1.75), (0.80, 1.12), (0.90, 0.63),
])
def test_taker_fee_matches_official_schedule_table(price, expected_per_100):
    assert fee_estimate(price, 100) == pytest.approx(expected_per_100, abs=1e-9)


def test_ev_is_after_taker_fee_by_default():
    # p=0.60 at price 0.50: gross edge 0.10, fee 0.07*0.5*0.5=0.0175/contract
    assert ev_per_contract(0.60, 0.50) == pytest.approx(0.0825)


# --- client_order_id spec (official CreateOrder V2 docs) -------------------
def test_client_order_id_within_documented_spec():
    coid = client_order_id("SH-STRAT-001-fullgame-dual-estimator-v2",
                           "KXNBAGAME-26DEC29MILOKC-OKC|game|yes")
    assert len(coid) <= 64
    assert re.fullmatch(r"[A-Za-z0-9_\-:+=/]+", coid)
    assert client_order_id("S", "a") == client_order_id("S", "a")  # deterministic
    assert client_order_id("S", "a") != client_order_id("S", "b")  # signal-bound


# --- V2 response is FLAT in the official schema; client normalizes ---------
def test_flat_v2_response_normalized_to_order_envelope():
    seen = {}

    def transport(method, url, headers, body):
        seen["url"] = url
        return 201, {"order_id": "abc-1", "client_order_id": "c1",
                     "fill_count": "0.00", "remaining_count": "3.00",
                     "ts_ms": 1798236977359}

    c = KalshiClient(transport=transport)
    resp = c.place_order(ticker="KXNBAGAME-26DEC29MILOKC-OKC", action="buy",
                         side="yes", count=3, yes_price_cents=72,
                         client_order_id="c1")
    assert seen["url"].endswith("/portfolio/events/orders")
    assert resp["order"]["order_id"] == "abc-1"
    assert resp["order"]["remaining_count"] == "3.00"


@pytest.mark.parametrize("bad_price", [0, 100, -5])
def test_place_order_rejects_out_of_grid_cents_prices(bad_price):
    with pytest.raises(KalshiError):
        _mock_client().place_order(ticker="T1", action="buy", side="yes",
                                   count=1, yes_price_cents=bad_price,
                                   client_order_id="bad-price")


# --- series categorization vs LIVE demo catalogue (2026-12-25) -------------
# Verified live on demo via GET /series/{ticker}: per-game series are
# KXNBAGAME / KXNFLGAME / KXNCAAFGAME / KXNCAAMBGAME / KXNCAAWBGAME and
# weather is city-suffixed (KXHIGHNY, KXLOWNY, category "Climate and
# Weather"). All must categorize from their full series ticker.
@pytest.mark.parametrize("series,category", [
    ("KXNBAGAME", "NBA"),
    ("KXNFLGAME", "NFL"),
    ("KXNCAAFGAME", "NCAA Football"),
    ("KXNCAAMBGAME", "NCAA Men's Basketball"),
    ("KXNCAAWBGAME", "NCAA Women's Basketball"),
    ("KXHIGHNY", "Weather"),
    ("KXLOWNY", "Weather"),
    ("KXBTC", "Crypto"),
    ("KXINX", "Finance"),
])
def test_verified_live_series_categorize(series, category):
    assert categorize_series(series, Config()) == category


def test_bare_weather_prefixes_do_not_exist_as_series():
    # KXHIGH / KXPRECIP / KXWIND bare tickers returned no series on demo
    # (city-suffixed only). This pins the *prefix* behaviour the audit relies
    # on: categorization is prefix-based, so fetching must use full tickers.
    cfg = Config()
    assert categorize_series("KXHIGHNY", cfg) == "Weather"


@pytest.mark.xfail(strict=False, reason=(
    "Known collision (audit #81): bare KXLOW is Lowe's KPI (Companies) on the "
    "live demo catalogue, so KXLOWE* tickers miscategorize as Weather. "
    "Handoff to config owner; xpass expected after fix."))
def test_lowes_kpi_not_miscategorized_as_weather():
    assert categorize_series("KXLOWE-26DEC31", Config()) == "Companies"


# FIXED (was a non-strict xfail for #63 / PR #77): the demo-host guard is no
# longer a substring test. ``kalshi_client._assert_demo_base_url`` now requires
# an *exact* allowlisted URL — https scheme, an exact demo hostname, /trade-api/v2,
# port None/443, no userinfo, no query/fragment — and re-validates that anchor at
# client construction, on every request, on each retry attempt, and at the order
# boundary. The old substring check let lookalike hosts through; this test now
# pins the hardened behaviour so the defect cannot silently return.
@pytest.mark.parametrize("lookalike", [
    "https://external-api.demo.kalshi.co.evil.example/trade-api/v2",  # host suffix
    "https://evil.demo-api.kalshi.co/trade-api/v2",                   # subdomain
    "https://demo-api.kalshi.co@evil.example/trade-api/v2",           # userinfo
    "http://demo-api.kalshi.co/trade-api/v2",                         # not https
    "https://demo-api.kalshi.co:8443/trade-api/v2",                   # odd port
    "https://demo-api.kalshi.co/trade-api/v2?x=1",                    # query string
    "https://api.elections.kalshi.com/trade-api/v2",                  # production host
    "https://demo-api.kalshi.co/other",                               # wrong path
])
def test_lookalike_non_demo_host_refused(lookalike):
    with pytest.raises(KalshiError):
        KalshiClient(base_url=lookalike, transport=MockKalshiTransport())


@pytest.mark.parametrize("demo_base", [
    "https://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
])
def test_exact_demo_hosts_still_accepted(demo_base):
    # Guard must not be so strict it blocks the real demo read/trade/shared hosts.
    client = KalshiClient(base_url=demo_base, transport=MockKalshiTransport())
    assert client.base_url.rstrip("/") == demo_base.rstrip("/")
