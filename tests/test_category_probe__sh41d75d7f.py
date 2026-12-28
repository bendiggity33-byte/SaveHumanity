"""Tests for the read-only category probe (issue #206, session arena/41d75d7f).

Offline only: a fake transport stands in for the Kalshi DEMO host, so no
network, no credentials, and no order endpoint is ever reached.
"""
import json
from urllib.parse import parse_qs, urlparse

import pytest

from savehumanity import category_probe__sh41d75d7f as probe
from savehumanity.kalshi_client import KalshiClient, is_geo_restriction

NOW = 1_798_300_000.0  # fixed clock for deterministic time-to-close


def _iso(epoch):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class FakeKalshi:
    """Routes demo-host URLs to canned pages and records every call."""

    def __init__(self, event_pages, market_pages, status=None, status_code=200):
        self.event_pages = list(event_pages)
        self.market_pages = list(market_pages)
        self.status = status or {"trading_active": True, "exchange_active": True}
        self.status_code = status_code
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, body))
        parsed = urlparse(url)
        if parsed.path.endswith("/exchange/status"):
            return self.status_code, self.status
        if parsed.path.endswith("/events"):
            return 200, self.event_pages.pop(0)
        if parsed.path.endswith("/markets"):
            return 200, self.market_pages.pop(0)
        return 404, {"error": "unrouted in test"}


def _client(fake):
    return KalshiClient(transport=fake)


def _event(ticker, category, series="S1"):
    return {"event_ticker": ticker, "series_ticker": series, "category": category, "title": ticker}


def _market(ticker, event, bid, ask, close_epoch, status="open"):
    return {
        "ticker": ticker, "event_ticker": event, "status": status,
        "yes_bid_dollars": bid, "yes_ask_dollars": ask,
        "close_time": _iso(close_epoch), "title": f"title {ticker}",
    }


# --- read-only guard -------------------------------------------------------

def test_every_call_is_unsigned_get_to_allowlisted_public_paths():
    fake = FakeKalshi(
        event_pages=[{"events": [_event("E1", "Crypto")], "cursor": ""}],
        market_pages=[{"markets": [_market("M1", "E1", "0.40", "0.45", NOW + 3600)], "cursor": ""}],
    )
    result = probe.run_probe(_client(fake), now_s=NOW)
    assert result["requests_made"] == 3
    for method, url, body in fake.calls:
        assert method == "GET"
        assert body is None  # no request body -> no order payload possible
        path = urlparse(url).path
        assert path.endswith(("/exchange/status", "/events", "/markets")), url
        assert "order" not in url.lower() and "portfolio" not in url.lower()


def test_guard_refuses_order_and_portfolio_paths():
    guard = probe._ReadOnlyGuard(_client(FakeKalshi([], [])))
    for bad in ("/portfolio/events/orders", "/portfolio/orders?limit=1", "/orders",
                "/portfolio/balance", "/markets/X/orderbook", "/series/S1", "/events/multivariate"):
        with pytest.raises(PermissionError):
            guard.get(bad)
    assert guard.calls == []  # nothing reached the transport


def test_no_credentials_are_sent_on_probe_requests():
    seen_headers = []

    def transport(method, url, headers, body):
        seen_headers.append(headers)
        return 200, {"events": [], "markets": [], "cursor": ""}

    client = KalshiClient(key_id="SHOULD-NOT-BE-SENT", private_key_pem=None, transport=transport)
    probe.run_probe(client, now_s=NOW)
    assert seen_headers
    for h in seen_headers:
        assert "KALSHI-ACCESS-KEY" not in h and "KALSHI-ACCESS-SIGNATURE" not in h


# --- pagination ------------------------------------------------------------

def test_pagination_follows_cursor_until_empty_and_url_encodes_it():
    fake = FakeKalshi(
        event_pages=[
            {"events": [_event("E1", "Crypto")], "cursor": "abc=/+"},
            {"events": [_event("E2", "Sports")], "cursor": ""},
        ],
        market_pages=[{"markets": [], "cursor": ""}],
    )
    result = probe.run_probe(_client(fake), now_s=NOW)
    event_urls = [u for _, u, _ in fake.calls if urlparse(u).path.endswith("/events")]
    assert len(event_urls) == 2
    assert parse_qs(urlparse(event_urls[1]).query)["cursor"] == ["abc=/+"]
    assert result["events_seen"] == 2
    assert result["events_truncated"] is False


def test_truncation_is_flagged_not_silent(monkeypatch):
    monkeypatch.setattr(probe, "MAX_PAGES", 2)
    fake = FakeKalshi(
        event_pages=[{"events": [_event("E1", "Crypto")], "cursor": "c1"},
                     {"events": [_event("E2", "Crypto")], "cursor": "c2"}],
        market_pages=[{"markets": [], "cursor": ""}],
    )
    result = probe.run_probe(_client(fake), now_s=NOW)
    assert result["events_truncated"] is True
    assert result["markets_truncated"] is False


# --- aggregation -----------------------------------------------------------

def test_two_sided_rule_matches_price_integrity_fix():
    assert probe.is_two_sided(0.40, 0.45)
    assert probe.is_two_sided(0.01, 0.99)
    assert not probe.is_two_sided(0.0, 0.0)      # dead book
    assert not probe.is_two_sided(0.0, 1.0)      # empty book pseudo-price
    assert not probe.is_two_sided(0.99, 0.10)    # crossed
    assert not probe.is_two_sided(None, 0.5)     # missing side
    assert not probe.is_two_sided(0.5, 1.0)      # ask at $1.00 is not a live price


def test_category_grouping_counts_and_time_to_close():
    events = [_event("E1", "Crypto", "KXBTC"), _event("E2", "Crypto", "KXETH"),
              _event("E3", "Climate and Weather", "KXHIGHNY"), _event("E4", "Sports", "KXNBAGAME")]
    markets = [
        _market("M1", "E1", "0.40", "0.45", NOW + 600),
        _market("M2", "E2", "0.00", "0.00", NOW + 1200),        # dead book
        _market("M3", "E3", "0.20", "0.25", NOW + 7200),
        _market("M4", "E4", "0.50", "0.52", NOW + 300, status="closed"),  # not open -> skipped
    ]
    s = probe.build_summary(events, markets, NOW, False, False, {})
    by = {c["category"]: c for c in s["categories"]}
    assert by["Crypto"]["open_events"] == 2 and by["Crypto"]["series_count"] == 2
    assert by["Crypto"]["open_markets"] == 2 and by["Crypto"]["two_sided_markets"] == 1
    assert by["Crypto"]["seconds_to_close_median"] == 900.0
    assert by["Climate and Weather"]["universe_label"] == "weather"
    assert "Sports" in by and by["Sports"]["open_markets"] == 0  # closed market not counted
    assert by["Sports"]["documented_geo_block"] is True
    assert by["Crypto"]["documented_geo_block"] is False


def test_universe_mapping_and_missing_labels():
    s = probe.build_summary([_event("E1", "Crypto")], [_market("M1", "E1", "0.4", "0.5", NOW + 5)],
                            NOW, False, False, {})
    assert s["universe_cover"]["crypto"] == ["Crypto"]
    assert s["universe_cover"]["weather"] == []
    assert "weather" in s["universe_labels_with_no_open_market"]
    assert probe.map_universe("Science and Technology") == "tech and science"
    assert probe.map_universe("Something New") == "other"


def test_eligibility_is_never_claimed_as_tested():
    s = probe.build_summary([], [], NOW, False, False, {})
    assert s["eligibility_tested"] is False


def test_market_without_listed_event_is_counted_separately():
    s = probe.build_summary([], [_market("M9", "GHOST", "0.4", "0.5", NOW + 5)], NOW, False, False, {})
    assert s["markets_without_event_in_listing"] == 1
    assert any(c["category"] == "(no event in listing)" for c in s["categories"])


# --- documented geo evidence ----------------------------------------------

def test_documented_geo_message_is_classified_as_geo_restriction():
    msg = probe.DOCUMENTED_GEO_BLOCK_MESSAGE
    assert is_geo_restriction(403, {"error": {"message": msg}})
    assert not is_geo_restriction(400, {"error": {"message": msg}})


def test_documented_block_list_matches_repo_evidence():
    # The 403 category list must match the exact (underscore-encoded) text
    # recorded in reports/LIMITATIONS.md rows 62-64 - not a loose substring hit.
    import pathlib
    text = (pathlib.Path(__file__).resolve().parents[1] / "reports" / "LIMITATIONS.md").read_text()
    encoded = "Sports,_Elections,_Politics,_Culture,_Tech_and_Science,_and_Mentions"
    assert encoded in text
    assert probe.DOCUMENTED_GEO_BLOCK_CATEGORIES == (
        "Sports", "Elections", "Politics", "Culture", "Tech and Science", "Mentions")


# --- CLI / rendering -------------------------------------------------------

def test_cli_render_only_is_offline(tmp_path):
    result = probe.build_summary([_event("E1", "Crypto")], [_market("M1", "E1", "0.4", "0.5", NOW + 5)],
                                 NOW, False, False, {})
    result["requests_made"] = 3
    result["base_url"] = "https://external-api.demo.kalshi.co/trade-api/v2"
    out = tmp_path / "r.json"
    out.write_text(json.dumps(result))
    report = tmp_path / "r.md"
    assert probe.main(["--render-only", "--out", str(out), "--report", str(report)]) == 0
    md = report.read_text()
    assert "Eligibility tested: False" in md
    assert "| Crypto |" in md


def test_probe_uses_demo_base_url_only():
    with pytest.raises(Exception):
        KalshiClient(base_url="https://api.elections.kalshi.com/trade-api/v2")


def test_top_series_counts_open_and_two_sided_per_series():
    events = [_event("E1", "Climate and Weather", "KXHIGHNY"),
              _event("E2", "Climate and Weather", "KXRAINNYC")]
    markets = [
        _market("A1", "E1", "0.40", "0.45", NOW + 60),
        _market("A2", "E1", "0.00", "0.00", NOW + 60),   # dead book, same series
        _market("A3", "E2", "0.30", "0.35", NOW + 60),
    ]
    s = probe.build_summary(events, markets, NOW, False, False, {})
    weather = next(c for c in s["categories"] if c["category"] == "Climate and Weather")
    top = {t["series"]: t for t in weather["top_series"]}
    assert top["KXHIGHNY"] == {"series": "KXHIGHNY", "open_markets": 2, "two_sided_markets": 1}
    assert top["KXRAINNYC"]["two_sided_markets"] == 1


def test_totals_split_documented_block_from_rest():
    events = [_event("E1", "Sports", "KXNBA"), _event("E2", "Crypto", "KXBTCD")]
    markets = [_market("S1", "E1", "0.40", "0.45", NOW + 60),
               _market("C1", "E2", "0.30", "0.35", NOW + 60),
               _market("C2", "E2", "0.00", "0.00", NOW + 60)]
    t = probe.build_summary(events, markets, NOW, False, False, {})["totals"]
    assert t["open_markets_all"] == 3 and t["two_sided_all"] == 2
    assert t["open_markets_documented_block"] == 1 and t["two_sided_documented_block"] == 1
    assert t["open_markets_not_documented_block"] == 2 and t["two_sided_not_documented_block"] == 1


def test_weather_category_keeps_full_series_list():
    events = [_event("E1", "Climate and Weather", "KXHIGHNY"), _event("E2", "Climate and Weather", "KXRAINNYC"),
              _event("E3", "Crypto", "KXBTCD")]
    markets = [_market("A1", "E1", "0.4", "0.5", NOW + 60), _market("A2", "E2", "0.0", "0.0", NOW + 60),
               _market("C1", "E3", "0.3", "0.4", NOW + 60)]
    s = probe.build_summary(events, markets, NOW, False, False, {})
    weather = next(c for c in s["categories"] if c["category"] == "Climate and Weather")
    crypto = next(c for c in s["categories"] if c["category"] == "Crypto")
    assert {x["series"] for x in weather["all_series"]} == {"KXHIGHNY", "KXRAINNYC"}
    assert "all_series" not in crypto


def test_science_and_technology_is_inside_the_documented_block():
    # Kalshi labels the category "Science and Technology"; the 403 text says
    # "Tech and Science". Both must be treated as the same restricted class.
    assert probe.is_documented_block("Science and Technology")
    assert probe.is_documented_block("Tech and Science")
    assert probe.is_documented_block("Sports")
    assert not probe.is_documented_block("Crypto")
    assert not probe.is_documented_block("Climate and Weather")
    events = [_event("E1", "Science and Technology", "KXAI")]
    markets = [_market("T1", "E1", "0.3", "0.4", NOW + 60)]
    t = probe.build_summary(events, markets, NOW, False, False, {})["totals"]
    assert t["open_markets_documented_block"] == 1
