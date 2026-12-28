"""Offline regression tests for the isolated arena/9d216590 read-only pack."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.ids import validate_windows_safe
from savehumanity.kalshi_client import KalshiError, MockKalshiTransport


MODULE_PATH = Path(__file__).resolve().parents[1] / "read_only_research__sh-0cabfab98b9fe4ec.py"
SPEC = importlib.util.spec_from_file_location("arena_9d216590_read_only_research", MODULE_PATH)
research = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(research)


def test_inherited_order_method_is_rejected_before_transport():
    transport = MockKalshiTransport()
    client = research.ReadOnlyDemoClient(transport=transport)
    with pytest.raises(KalshiError, match="read-only"):
        client.place_order(
            ticker="MOCK-NBA-GAME",
            action="buy",
            side="yes",
            count=1,
            yes_price_cents=53,
            client_order_id="must-not-be-created",
        )
    assert transport.calls == []


def test_low_level_and_transport_writes_cannot_bypass_read_only_guard():
    transport = MockKalshiTransport()
    client = research.ReadOnlyDemoClient(transport=transport)
    for method, body in (("POST", {"ticker": "MOCK"}), ("DELETE", None), ("GET", {"unexpected": True})):
        with pytest.raises(KalshiError, match="read-only"):
            client._request_once(method, "/portfolio/events/orders", body=body)
    with pytest.raises(KalshiError, match="read-only"):
        client.transport("POST", client.base_url + "/portfolio/events/orders", {}, b"{}")
    assert transport.calls == []

    # The same guard still permits an ordinary bodyless GET.
    response = client._request_once("GET", "/markets", signed=False)
    assert "markets" in response
    assert len(transport.calls) == 1
    assert transport.calls[0][0] == "GET"
    assert transport.calls[0][3] is None


def test_only_exact_https_demo_hosts_are_accepted():
    for bad in (
        "https://demo.kalshi.co.evil.example/trade-api/v2",
        "https://external-api.demo.kalshi.co/trade-api/v2.evil",
        "http://demo-api.kalshi.co/trade-api/v2",
        "https://demo-api.kalshi.co/other",
        "https://demo-api.kalshi.co/trade-api/v2;unexpected",
        "https://demo-api.kalshi.co/trade-api/v2\\@evil.example",
    ):
        with pytest.raises(KalshiError):
            research.ReadOnlyDemoClient(base_url=bad)


def test_read_only_client_rejects_unsafe_paths_before_transport():
    transport = MockKalshiTransport()
    client = research.ReadOnlyDemoClient(transport=transport)
    for path in (
        "//evil.example/trade-api/v2/markets",
        "https://evil.example/trade-api/v2/markets",
        "/../portfolio/balance",
        "/markets#fragment",
    ):
        with pytest.raises(KalshiError):
            client._request_once("GET", path, signed=False)
    assert transport.calls == []


def test_client_encodes_cursors_and_rejects_direct_series_injection():
    transport = MockKalshiTransport()
    client = research.ReadOnlyDemoClient(transport=transport)
    client.get_markets(series_ticker="KXNBAGAME", cursor="a&b=c")
    assert len(transport.calls) == 1
    url = transport.calls[0][1]
    assert "cursor=a%26b%3Dc" in url
    assert "cursor=a&b=c" not in url
    for bad in ("KXNBAGAME&status=closed", "KXNBAGAME\nInjected", "KX/NBA"):
        with pytest.raises(KalshiError):
            client.get_markets(series_ticker=bad)
    assert len(transport.calls) == 1

    with pytest.raises(KalshiError):
        research.capture_repeated_ticks(
            client, targeted_series=["KXNBAGAME&status=closed"], captures=1, delay_s=0
        )
    assert len(transport.calls) == 1


def test_signed_get_redirect_is_rejected_before_second_request(monkeypatch):
    class RedirectOpener:
        def __init__(self, handler):
            self.handler = handler
            self.requests = []

        def open(self, request, timeout):
            self.requests.append(request)
            self.handler.redirect_request(
                request, None, 302, "Found", {},
                "https://evil.example/trade-api/v2/portfolio/balance",
            )
            raise AssertionError("redirect handler must reject before a second request")

    opener = None

    def build_opener(handler):
        nonlocal opener
        opener = RedirectOpener(handler)
        return opener

    monkeypatch.setattr(research.urllib.request, "build_opener", build_opener)
    client = research.ReadOnlyDemoClient()
    client.key_id = "offline-test-key"
    client._signer = lambda message: "offline-signature"
    with pytest.raises(KalshiError, match="redirect"):
        client._request_once("GET", "/portfolio/balance")
    assert opener is not None
    assert len(opener.requests) == 1
    assert "evil.example" not in opener.requests[0].full_url


def test_network_transport_rechecks_response_host_and_allows_exact_demo_url(monkeypatch):
    class Response:
        status = 200

        def __init__(self, url):
            self.url = url

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def geturl(self):
            return self.url

        def read(self, limit):
            return b'{"markets": []}'

    class Opener:
        def __init__(self, response_url):
            self.response_url = response_url

        def open(self, request, timeout):
            url = self.response_url or request.full_url
            return Response(url)

    monkeypatch.setattr(
        research.urllib.request, "build_opener", lambda handler: Opener(None)
    )
    client = research.ReadOnlyDemoClient()
    assert client._request_once("GET", "/markets", signed=False) == {"markets": []}

    monkeypatch.setattr(
        research.urllib.request, "build_opener",
        lambda handler: Opener("https://evil.example/trade-api/v2/markets"),
    )
    with pytest.raises(KalshiError):
        client._request_once("GET", "/markets", signed=False)


def test_mock_capture_is_get_only_and_labels_every_market_synthetic():
    transport = MockKalshiTransport(
        markets={m["ticker"]: m for m in research.MOCK_MARKETS}
    )
    client = research.ReadOnlyDemoClient(transport=transport)
    captured_at = 1798241686.0
    evidence = research.capture_read_only(
        client,
        mode="mock",
        include_portfolio=False,
        captured_at=captured_at,
    )
    assert evidence["data_class"] == "SYNTHETIC_MOCK"
    assert evidence["orders_placed"] == 0
    assert evidence["write_methods_attempted"] == []
    assert evidence["authentication"]["authenticated"] is True
    assert evidence["coverage"]["unique_markets"] == 3
    assert all(m["source"] == "SYNTHETIC_MOCK" for m in evidence["markets"])
    assert all(m["seconds_to_close_s"] is not None for m in evidence["markets"])
    assert evidence["markets"][0]["yes_mid_usd"] is not None
    assert transport.calls
    assert all(call[0] == "GET" for call in transport.calls)
    assert transport.calls[0][1].endswith("/portfolio/balance")


def test_specific_crypto_series_gets_explicit_heuristic_category():
    row = research.normalize_market(
        {
            "ticker": "KXCRYPTOLEAD15M-26DEC260015-BTC",
            "series_ticker": "KXCRYPTOLEAD15M",
            "yes_bid_dollars": "0.5000",
            "yes_ask_dollars": "0.5200",
        },
        1798241686.0,
        research.Config(),
    )
    assert row["category"] == "Crypto"


def test_pagination_dedupes_forwards_series_and_stops_on_repeated_cursor():
    class PagedClient:
        def __init__(self):
            self.calls = []

        def get_markets(self, **kwargs):
            self.calls.append(kwargs)
            if kwargs.get("cursor") is None:
                return {"markets": [{"ticker": "A"}, {"ticker": "A"}], "cursor": "next"}
            return {"markets": [{"ticker": "A"}, {"ticker": "B"}], "cursor": "next"}

    client = PagedClient()
    errors = []
    result = research.fetch_listing(
        client,
        label="KXNBAGAME",
        series_ticker="KXNBAGAME",
        max_pages=5,
        page_size=200,
        errors=errors,
    )
    assert [row["ticker"] for row in result["rows"]] == ["A", "B"]
    # One duplicate within page one and one repeated ticker on page two.
    assert result["duplicates"] == 2
    assert result["truncated"] is True
    assert client.calls[0]["series_ticker"] == "KXNBAGAME"
    assert len(client.calls) == 2
    assert any("repeated pagination cursor" in e["message"] for e in errors)


def test_live_network_failure_is_degraded_and_still_read_only():
    class FailingClient:
        base_url = "https://demo-api.kalshi.co/trade-api/v2"
        key_id = None
        _signer = None

        def exchange_status(self):
            raise KalshiError("network unavailable")

        def get_markets(self, **kwargs):
            raise KalshiError("network unavailable")

    evidence = research.capture_read_only(
        FailingClient(),
        mode="live_demo",
        include_portfolio=False,
        captured_at=1798241686.0,
    )
    assert evidence["data_class"] == "KALSHI_DEMO_LIVE_DEGRADED"
    assert evidence["authentication"]["authenticated"] is False
    assert evidence["orders_placed"] == 0
    assert evidence["write_methods_attempted"] == []
    assert len(evidence["errors"]) >= 2


def test_error_sanitizer_removes_private_key_material():
    secret = "DO-NOT-PUBLISH-THIS-PRIVATE-KEY"
    exc = KalshiError(
        "failed -----BEGIN PRIVATE KEY-----\n" + secret + "\n-----END PRIVATE KEY-----"
    )
    record = research.sanitize_error(exc)
    assert secret not in json.dumps(record)
    assert "REDACTED" in json.dumps(record)


def test_historical_sanitizer_preserves_reasoning_while_redacting_credentials():
    reason = "entry reasoning " + ("x" * 400)
    cleaned = research.sanitize_payload(
        {
            "trades": [{
                "entry_reason": reason,
                "exit_reason": "order_id=do-not-publish",
                "account_id": "do-not-publish",
            }]
        },
        truncate_lists=False,
        truncate_strings=False,
    )
    row = cleaned["trades"][0]
    assert row["entry_reason"] == reason
    assert "account_id" not in row
    assert "do-not-publish" not in json.dumps(cleaned)


def test_payload_sanitizer_removes_account_order_and_cursor_identifiers():
    payload = research.sanitize_payload(
        {
            "ticker": "KXNBAGAME-TEST",
            "status": "resting",
            "user_id": "account-identifier",
            "subaccount_number": "subaccount-identifier",
            "account_id": "account-id-identifier",
            "client_order_id": "client-identifier",
            "order_id": "order-identifier",
            "cursor": "pagination-token",
            "nested": {"key_id": "key-identifier", "yes_price_dollars": "0.5000"},
        }
    )
    encoded = json.dumps(payload)
    for identifier in ("account-identifier", "subaccount-identifier", "account-id-identifier", "client-identifier", "order-identifier", "pagination-token", "key-identifier"):
        assert identifier not in encoded
    assert payload["ticker"] == "KXNBAGAME-TEST"
    assert payload["nested"]["yes_price_dollars"] == "0.5000"


def test_historical_view_is_read_only_and_excludes_synthetic_ticks(tmp_path):
    db_path = tmp_path / "historical.sqlite3"
    conn = connect(db_path)
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,source,verified) VALUES(?,?,?,?,?,?,?)",
        ("g1", "NBA", "2026-12-25", "A", "B", "SEED_SYNTHETIC", 0),
    )
    signal_ids = []
    for i, (ev, pnl) in enumerate(((0.10, 0.40), (0.00, -0.20), (0.20, 0.60)), 1):
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,price_usd,ev_per_contract,units,decision,decision_reason) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (float(i), "g1", f"T{i}", "test-strategy", "yes", 0.6, 0.5, ev, 0.25, "REJECT", "test"),
        )
        signal_ids.append(cur.lastrowid)
        conn.execute(
            "INSERT INTO trades(signal_id,ticker,side,contracts,price_usd,units,strategy_id,category,status,outcome,pnl_usd,source,entry_reason,exit_reason) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (cur.lastrowid, f"T{i}", "yes", 2, 0.5, 0.25, "test-strategy", "NBA", "settled", "win" if pnl > 0 else "loss", pnl, "kalshi_demo", "entry", "exit"),
        )
        conn.execute(
            "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?,?)",
            (cur.lastrowid, "PROVENANCE", 0, "0", "synthetic"),
        )
    for seconds, price in ((3600, 0.4), (1800, 0.5), (0, 0.6)):
        conn.execute(
            "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
            ("DEMO-TICK", seconds, seconds, price, "kalshi_demo"),
        )
    # Duplicate timestamps and negative time-to-close values must not distort
    # the regression or be silently counted as additional observations.
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
        ("DEMO-TICK", 1800, 1800, 0.99, "kalshi_demo"),
    )
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
        ("DEMO-TICK", 4000, -1, 0.99, "kalshi_demo"),
    )
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
        ("SEED-TICK", 1, 1, 0.99, "SEED_SYNTHETIC"),
    )
    conn.execute(
        "INSERT INTO markets(ticker,series_ticker,category) VALUES(?,?,?)",
        ("WEATHER-CANDIDATE", "KXHIGHCEHAM", "Weather"),
    )
    conn.execute(
        "INSERT INTO markets(ticker,series_ticker,category) VALUES(?,?,?)",
        ("CRYPTO-CANDIDATE", "KXCRYPTOLEAD15M", "Other"),
    )
    conn.execute(
        "INSERT INTO markets(ticker,series_ticker,category) VALUES(?,?,?)",
        ("NBA-NOT-CANDIDATE", "KXNBAGAME", "NBA"),
    )
    conn.commit()
    conn.close()
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()

    result = research.historical_summary(db_path)

    assert result["available"] is True
    assert result["read_only"] is True
    assert result["performance_scope"] == "DESCRIPTIVE_HISTORICAL_ROWS_NOT_VERIFIED_DEMO_PERFORMANCE"
    assert len(result["trades"]) == 3
    assert result["ranked_trades"][0]["roi"] == pytest.approx(0.6)
    assert result["event_type_ranking"][0]["category"] == "NBA"
    bucket = result["event_type_ranking"][0]
    assert bucket["win_rate_ci_95"]["low"] < 2 / 3 < bucket["win_rate_ci_95"]["high"]
    assert bucket["mean_roi_per_trade"] == pytest.approx((0.4 - 0.2 + 0.6) / 3)
    assert bucket["median_roi_per_trade"] == pytest.approx(0.4)
    assert bucket["roi_standard_error"] > 0
    assert result["signals"][0]["gate_count"] == 1
    assert result["signals"][0]["hard_ok"] is False
    assert result["gate_audit"]["signal_rows"] == 3
    assert result["gate_audit"]["signals_with_hard_gate_failure"] == 3
    assert result["price_time"][0]["ticker"] == "DEMO-TICK"
    assert result["price_time"][0]["n"] == 3
    assert result["price_time"][0]["correlation_seconds_to_close_vs_price"] == pytest.approx(-1.0)
    assert result["price_time"][0]["correlation_observation_time_vs_price"] == pytest.approx(-1.0)
    assert result["price_time"][0]["observation_span_s"] == pytest.approx(3600.0)
    assert result["price_time_summary"]["eligible_series"] == 1
    assert result["price_time_summary"]["provenance_verified"] is False
    assert result["price_time_summary"]["inference_ready_series"] == 0
    assert result["price_time_summary"]["reliable_series"] == 0
    assert result["price_time_summary"]["displayed_series"] == 1
    assert result["price_time_summary"]["omitted_series"] == 0
    assert result["price_time_summary"]["point_count_distribution"] == {"3": 1}
    assert result["price_time_summary"]["median_seconds_to_close_correlation"] == pytest.approx(-1.0)
    assert result["price_time_summary"]["median_observation_time_correlation"] == pytest.approx(-1.0)
    assert result["price_time_summary"]["defined_correlation_series"] == 1
    assert result["price_time_summary"]["undefined_correlation_series"] == 0
    assert result["price_time_summary"]["constant_price_series"] == 0
    assert result["price_time"][0]["price_range_usd"] == pytest.approx(0.2)
    assert result["price_time_summary"]["negative_seconds_correlation_series"] == 1
    assert result["price_time_summary"]["series_with_first_last_price_change"] == 1
    assert result["price_time_summary"]["median_observation_span_s"] == pytest.approx(3600.0)
    assert result["price_time_summary"]["duplicate_timestamps_excluded"] == 1
    assert result["price_time_summary"]["excluded_negative_seconds"] == 1
    assert research.discover_targeted_series(db_path) == ["KXCRYPTOLEAD15M", "KXHIGHCEHAM"]
    report = research.render_report(
        research.capture_read_only(
            research._mock_client(), mode="mock", include_portfolio=False,
            captured_at=1798241686.0,
        ),
        result,
    )
    assert "95% CI" in report
    assert "Mean ROI/trade" in report
    assert "Historical gate audit" in report
    assert "Provenance boundary" in report
    assert "issues/64" in report
    assert hashlib.sha256(db_path.read_bytes()).hexdigest() == before


def test_wilson_interval_handles_empty_and_small_samples():
    assert research.wilson_interval(0, 0) is None
    assert research.wilson_interval(11, 10) is None
    interval = research.wilson_interval(5, 10)
    assert interval is not None
    assert 0 <= interval["low"] < 0.5 < interval["high"] <= 1
    assert interval["low"] == pytest.approx(0.236593, abs=0.00001)
    assert interval["high"] == pytest.approx(0.763407, abs=0.00001)


def test_price_time_summary_counts_omissions_and_prioritizes_reliable(tmp_path):
    db_path = tmp_path / "price-time.sqlite3"
    conn = connect(db_path)
    for index in range(27):
        for ts, seconds, price in ((0, 300, 0.4), (1, 200, 0.5), (2, 100, 0.6)):
            conn.execute(
                "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
                (f"T{index}", ts, seconds, price, "kalshi_demo"),
            )
    for index in range(10):
        conn.execute(
            "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_mid,source) VALUES(?,?,?,?,?)",
            ("RELIABLE", index, 900 - index * 100, 0.4 + index * 0.01, "kalshi_demo"),
        )
    conn.commit()
    conn.close()

    result = research.historical_summary(db_path)
    summary = result["price_time_summary"]
    assert summary["eligible_series"] == 28
    assert summary["reliable_series"] == 1
    assert summary["displayed_series"] == 25
    assert summary["omitted_series"] == 3
    assert summary["point_count_distribution"] == {"3": 27, "10": 1}
    assert result["price_time"][0]["ticker"] == "RELIABLE"
    assert result["price_time"][0]["reliable"] is True


def test_gate_audit_separates_numeric_threshold_from_hard_gates():
    signals = [
        {
            "decision": "REJECT", "gate_count": 10, "passed_gates": 8,
            "failed_gates": ["PROVENANCE", "EDGE_EV"], "hard_ok": False,
        },
        {
            "decision": "BET", "gate_count": 10, "passed_gates": 9,
            "failed_gates": ["LIQUIDITY"], "hard_ok": True,
        },
        {
            "decision": "REJECT", "gate_count": 10, "passed_gates": 7,
            "failed_gates": ["PROVENANCE", "RISK_LIMITS", "EDGE_EV"], "hard_ok": False,
        },
    ]
    audit = research.summarize_gate_audit(signals)
    assert audit["signal_rows"] == 3
    assert audit["ten_gate_rows"] == 3
    assert audit["decision_counts"] == {"REJECT": 2, "BET": 1}
    assert audit["observed_threshold_met"] == 2
    assert audit["observed_threshold_met_but_rejected"] == 1
    assert audit["observed_threshold_met_with_hard_failure"] == 1
    assert audit["signals_with_hard_gate_failure"] == 2
    assert audit["hard_gate_failure_counts"] == {"PROVENANCE": 2, "RISK_LIMITS": 1}
    assert audit["gate_failure_counts"]["LIQUIDITY"] == 1


def test_pearson_rejects_constant_vectors_despite_float_rounding():
    assert research.pearson([1.0, 2.0, 3.0], [0.5, 0.5, 0.5]) is None
    assert research.pearson([1.0, 1.0, 1.0], [0.2, 0.3, 0.4]) is None
    assert research.pearson([1.0, 2.0, 3.0], [0.1, 0.2, 0.3]) == pytest.approx(1.0)
    assert research.pearson([1.0, 2.0], [0.1, 0.2]) is None


def test_live_price_jump_review_handles_threshold_duplicates_and_public_allowlist():
    def tick(ticker, capture, epoch, price, seconds):
        return {
            "ticker": ticker, "capture": capture, "captured_at_epoch_s": epoch,
            "seconds_to_close_s": seconds, "yes_mid_usd": price,
            "last_price_usd": price, "source": "kalshi_demo",
        }

    ticks = [
        tick("A", 1, 1000, 0.40, 500),
        tick("A", 2, 1001, 0.50, 400),
        tick("A", 3, 1002, 0.62, 300),
        tick("A", 3, 1002, 0.99, 300),  # duplicate epoch must not create a jump
        tick("B", 1, 1000, 0.50, 500),
        tick("B", 2, 1001, 0.51, 400),
        tick("C", 1, 1000, 0.0, 500),
        tick("C", 2, 1001, 0.0, 400),
    ]
    review = research.analyze_live_price_jumps(ticks)
    summary = review["summary"]
    assert summary["scope"] == "LIVE_DEMO_DESCRIPTIVE_NOT_NEWS_OR_CAUSAL_EVIDENCE"
    assert summary["tickers_with_rows"] == 3
    assert summary["series_with_prices"] == 2
    assert summary["series_without_prices"] == 1
    assert summary["series_with_price_change"] == 2
    assert summary["series_with_threshold_jump"] == 1
    assert summary["threshold_jump_events"] == 2
    assert summary["max_abs_jump_usd"] == pytest.approx(0.12)
    assert summary["duplicate_timestamp_rows_excluded"] == 1

    by_ticker = {row["ticker"]: row for row in review["series"]}
    assert by_ticker["A"]["points"] == 3
    assert by_ticker["A"]["price_change_count"] == 2
    assert by_ticker["A"]["threshold_jump_count"] == 2
    assert by_ticker["A"]["first_price_usd"] == pytest.approx(0.40)
    assert by_ticker["A"]["last_price_usd"] == pytest.approx(0.62)
    assert by_ticker["B"]["threshold_jump_count"] == 0
    assert [event["abs_delta_usd"] for event in review["jump_events"]] == [0.12, 0.10]
    assert review["jump_events"][0]["from_capture"] == 2
    assert review["jump_events"][0]["to_capture"] == 3
    assert review["jump_events"][0]["from_seconds_to_close_s"] == 400
    assert review["jump_events"][0]["to_seconds_to_close_s"] == 300

    marker = "DO-NOT-PUBLISH-REVIEW-FIELD"
    review["series"][0]["account_id"] = marker
    review["unknown"] = marker
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1798241686.0,
    )
    evidence["live_price_jump_review"] = review
    public = research.public_evidence(evidence)
    assert marker not in json.dumps(public)
    assert "unknown" not in public["live_price_jump_review"]
    assert "account_id" not in public["live_price_jump_review"]["series"][0]


def test_live_jump_review_survives_artifact_publication(tmp_path):
    class JumpClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        key_id = "offline-test-key"
        _signer = lambda message: "offline-signature"
        signing_key_type = "ed25519"

        def __init__(self):
            self.market_calls = 0

        def get_balance(self):
            return {"balance": 1}

        def exchange_status(self):
            return {"trading_active": True}

        def get_positions(self):
            raise AssertionError("repeated ticks must not read positions")

        def get_orders(self):
            raise AssertionError("repeated ticks must not read orders")

        def get_markets(self, **kwargs):
            self.market_calls += 1
            price = 0.40 if self.market_calls == 1 else 0.60
            return {"markets": [{
                "ticker": "KXNBAGAME-OFFLINE", "event_ticker": "KXNBAGAME-EVENT",
                "series_ticker": "KXNBAGAME", "title": "SYNTHETIC jump review",
                "status": "open", "yes_bid_dollars": str(price),
                "yes_ask_dollars": str(price), "last_price_dollars": str(price),
                "close_time": "2027-01-01T00:00:00Z",
            }]}

    evidence = research.capture_repeated_ticks(
        JumpClient(), targeted_series=["KXNBAGAME"], captures=2, delay_s=0
    )
    assert evidence["live_price_jump_review"]["summary"]["threshold_jump_events"] == 1
    assert evidence["live_price_jump_review"]["jump_events"][0]["abs_delta_usd"] == pytest.approx(0.20)
    paths = research.write_artifacts(evidence, {"available": False}, tmp_path)
    snapshot = json.loads(Path(paths["snapshot"]).read_text())
    assert snapshot["live_price_jump_review"]["summary"]["threshold_jump_events"] == 1
    assert "Timestamped threshold jump events" in Path(paths["trade_analysis"]).read_text()
    verified = research.verify_artifact_directory(tmp_path)
    assert verified["ok"] is True


def test_artifacts_are_windows_safe_and_report_has_required_sections(tmp_path):
    evidence = research.capture_read_only(
        research._mock_client(),
        mode="mock",
        include_portfolio=False,
        captured_at=1798241686.0,
    )
    paths = research.write_artifacts(evidence, {"available": False}, tmp_path)
    for path in paths.values():
        validate_windows_safe(Path(path).name)
        assert Path(path).exists()
    report = Path(paths["trade_analysis"]).read_text()
    for section in (
        "TRADE ANALYSIS & STRATEGY RESEARCH",
        "Best performing trades and event types",
        "Validation-gate record and 1-unit confidence staking",
        "Questions to answer to significantly increase performance",
        "Flagged for Review",
    ):
        assert section in report
    assert "Flagged semantics" in report
    assert "up to 75%" in report
    assert ">=75%" in report
    assert "Gate threshold semantics" in Path(paths["limitations"]).read_text()
    snapshot = json.loads(Path(paths["snapshot"]).read_text())
    assert snapshot["orders_placed"] == 0
    assert snapshot["data_class"] == "SYNTHETIC_MOCK"


def test_artifact_verifier_accepts_clean_set_and_fails_closed_on_tampering(tmp_path, capsys):
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1798241686.0,
    )
    paths = research.write_artifacts(evidence, {"available": False}, tmp_path)
    clean = research.verify_artifact_directory(tmp_path)
    assert clean["ok"] is True
    assert clean["snapshots_checked"] == 1
    assert clean["manifests_checked"] == 1

    snapshot_path = Path(paths["snapshot"])
    payload = json.loads(snapshot_path.read_text())
    payload["account_id"] = "do-not-publish-this-value"
    payload["orders_placed"] = 1
    payload["write_methods_attempted"] = ["POST"]
    payload["authentication"]["balance"] = {"received": True, "amount_dollars": 123}
    snapshot_path.write_text(json.dumps(payload), encoding="utf-8")
    tampered = research.verify_artifact_directory(tmp_path)
    assert tampered["ok"] is False
    kinds = {item["kind"] for item in tampered["findings"]}
    assert {"forbidden_key", "raw_marker", "nonzero_orders", "write_attempts", "hash_mismatch", "content_address_mismatch"} <= kinds
    assert research.main(["--verify-artifacts", "--output-dir", str(tmp_path)]) == 2
    assert "do-not-publish-this-value" not in capsys.readouterr().out


def test_zero_price_rows_are_not_counted_as_priced():
    zero = dict(research.MOCK_MARKETS[0])
    zero.update(
        ticker="MOCK-ZERO-PRICE",
        yes_bid_dollars="0.0000",
        yes_ask_dollars="0.0000",
        last_price_dollars="0.0000",
    )
    markets = {m["ticker"]: m for m in (*research.MOCK_MARKETS, zero)}
    client = research.ReadOnlyDemoClient(
        transport=MockKalshiTransport(markets=markets)
    )
    evidence = research.capture_read_only(
        client,
        mode="mock",
        include_portfolio=False,
        captured_at=1798241686.0,
    )
    assert evidence["coverage"]["unique_markets"] == 4
    assert evidence["coverage"]["priced_markets"] == 3
    assert evidence["coverage"]["unpriced_markets"] == 1


def test_public_evidence_and_report_withhold_raw_account_state(tmp_path):
    evidence = research.capture_read_only(
        research._mock_client(),
        mode="mock",
        include_portfolio=True,
        captured_at=1798241686.0,
    )
    marker = "DO-NOT-PUBLISH-ACCOUNT-STATE"
    evidence["authentication"]["balance"] = {"balance_dollars": marker}
    evidence["portfolio"] = {
        "balance": {"balance_dollars": marker},
        "positions": {
            "event_positions": [{"event_ticker": marker, "event_exposure_dollars": "1"}],
            "market_positions": [{"ticker": marker, "position_fp": "2"}],
        },
        "orders": {"orders": [{"order_id": marker, "yes_price_dollars": "0.5"}]},
    }
    evidence["exchange_status"] = {
        "trading_active": True,
        "account_id": marker,
        "balance_dollars": marker,
    }
    evidence["market_listings"] = [{
        "label": "legacy",
        "pages": 1,
        "rows": [{"order_id": marker, "position_fp": marker}],
    }]
    evidence["raw_account"] = {"order_id": marker}
    evidence["markets"] = [
        *evidence["markets"],
        {"ticker": "LEGACY-SAFE", "account_id": marker, "yes_bid_usd": 0.5},
    ]
    evidence["coverage"] = {**evidence["coverage"], "account_id": marker}
    evidence["historical_view"] = {
        "available": True,
        "trades": [{"id": 1, "ticker": "LEGACY-SAFE", "account_id": marker}],
    }

    public = research.public_evidence(evidence)
    encoded = json.dumps(public)
    assert marker not in encoded
    assert public["portfolio"]["event_position_rows"] == 1
    assert public["portfolio"]["market_position_rows"] == 1
    assert public["portfolio"]["resting_order_rows"] == 1
    assert public["portfolio"]["raw_account_state_published"] is False
    assert public["authentication"]["balance"] == {"received": True}
    assert public["exchange_status"] == {"trading_active": True}
    assert "rows" not in public["market_listings"][0]
    assert "raw_account" not in public
    assert all("account_id" not in row for row in public["markets"])
    assert "account_id" not in public["coverage"]
    assert "account_id" not in public["historical_view"]["trades"][0]

    report = research.render_report(evidence)
    assert marker not in report
    assert "raw account state withheld" in report
    historical = {
        "available": True,
        "trades": [research._trade_view({"id": 1, "ticker": "LEGACY-SAFE", "account_id": marker})],
    }
    paths = research.write_artifacts(evidence, historical, tmp_path)
    for path in paths.values():
        assert marker not in Path(path).read_text()


def test_ed25519_key_type_is_recorded_without_key_material():
    pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    key = ed25519.Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    assert research.signing_key_type(pem) == "ed25519"
    assert pem not in json.dumps({"key_type": research.signing_key_type(pem)})


def test_repeated_targeted_ticks_are_get_only_partial_and_analyzed(monkeypatch):
    times = iter((1000.0, 1001.0, 1002.0))
    monkeypatch.setattr(research.time, "time", lambda: next(times))

    class TickClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        key_id = "offline-test-key"
        _signer = lambda message: "offline-signature"
        signing_key_type = "ed25519"

        def __init__(self):
            self.calls = []
            self.sequence = 0

        def get_balance(self):
            return {"balance": 1}

        def exchange_status(self):
            return {"trading_active": True}

        def get_positions(self):
            raise AssertionError("targeted ticks must not read positions")

        def get_orders(self):
            raise AssertionError("targeted ticks must not read orders")

        def get_markets(self, **kwargs):
            self.calls.append(kwargs)
            series = kwargs["series_ticker"]
            self.sequence += 1
            price = f"{0.40 + self.sequence * 0.01:.4f}"
            return {
                "markets": [{
                    "ticker": f"{series}-OFFLINE",
                    "event_ticker": f"{series}-EVENT",
                    "series_ticker": series,
                    "title": "SYNTHETIC offline tick",
                    "status": "open",
                    "yes_bid_dollars": price,
                    "yes_ask_dollars": price,
                    "last_price_dollars": price,
                    "close_time": "2026-12-27T00:00:00Z",
                }]
            }

    client = TickClient()
    evidence = research.capture_repeated_ticks(
        client,
        targeted_series=["KXNBAGAME", "KXNFLGAME"],
        captures=3,
        delay_s=0,
    )
    assert evidence["data_class"] == "KALSHI_DEMO_LIVE_PARTIAL"
    assert evidence["coverage"]["capture_count"] == 3
    assert evidence["coverage"]["tick_rows"] == 6
    assert evidence["coverage"]["captures_with_rows"] == 3
    assert evidence["coverage"]["empty_captures"] == 0
    assert evidence["coverage"]["distinct_capture_epochs"] >= 2
    assert len(evidence["capture_metadata"]) == 3
    assert [tick["capture"] for tick in evidence["price_ticks"]] == [1, 1, 2, 2, 3, 3]
    assert evidence["capture_window"]["first_captured_at_epoch_s"] == 1000.0
    assert evidence["capture_window"]["last_captured_at_epoch_s"] == 1002.0
    assert evidence["coverage"]["unique_markets"] == 2
    assert evidence["coverage"]["complete_universe"] is False
    assert evidence["targeted_series_source"] == "explicit_cli"
    assert evidence["portfolio"]["scope"] == "AUTH_BALANCE_CHECK_ONLY_NO_POSITION_OR_ORDER_READS"
    assert not any("/portfolio/positions" in url or "/portfolio/orders" in url for url in evidence["source_urls"])
    assert len(evidence["price_ticks"]) == 6
    assert len({tick["captured_at_epoch_s"] for tick in evidence["price_ticks"]}) >= 2
    assert all(call.get("series_ticker") in {"KXNBAGAME", "KXNFLGAME"} for call in client.calls)
    assert evidence["orders_placed"] == 0
    assert evidence["write_methods_attempted"] == []
    analysis = research.analyze_price_ticks(evidence["price_ticks"])
    assert len(analysis) == 2
    assert all(row["n"] == 3 for row in analysis)
    report = research.render_report(evidence)
    assert "Repeated targeted REST tick sample" in report
    assert "Live price-jump review" in report
    assert evidence["live_price_jump_review"]["summary"]["series_with_prices"] == 2
    assert evidence["live_price_jump_review"]["summary"]["threshold_jump_events"] == 0
    assert "Repeated capture audit" in report
    assert "Capture window first UTC" in report
    assert "not fetched; no position rows claimed" in report
    assert "not fetched; no resting-order rows claimed" in report


def test_repeated_capture_records_empty_capture_and_public_metadata(monkeypatch):
    times = iter((1000.0, 1001.0))
    monkeypatch.setattr(research.time, "time", lambda: next(times))

    class EmptySecondClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        key_id = "offline-test-key"
        _signer = lambda message: "offline-signature"
        signing_key_type = "ed25519"

        def __init__(self):
            self.market_calls = 0

        def get_balance(self):
            return {"balance": 1}

        def exchange_status(self):
            return {"trading_active": True}

        def get_markets(self, **kwargs):
            self.market_calls += 1
            if self.market_calls > 1:
                return {"markets": []}
            return {"markets": [{
                "ticker": "KXNBAGAME-OFFLINE",
                "event_ticker": "KXNBAGAME-EVENT",
                "series_ticker": "KXNBAGAME",
                "title": "SYNTHETIC offline tick",
                "status": "open",
                "yes_bid_dollars": "0.4000",
                "yes_ask_dollars": "0.4100",
                "last_price_dollars": "0.4050",
                "close_time": "2026-12-27T00:00:00Z",
            }]}

    evidence = research.capture_repeated_ticks(
        EmptySecondClient(), targeted_series=["KXNBAGAME"], captures=2, delay_s=0
    )
    assert evidence["coverage"]["tick_rows"] == 1
    assert evidence["coverage"]["captures_with_rows"] == 1
    assert evidence["coverage"]["empty_captures"] == 1
    assert evidence["coverage"]["distinct_capture_epochs"] == 1
    assert evidence["capture_metadata"][1]["market_rows"] == 0
    assert evidence["price_ticks"][0]["capture"] == 1
    assert evidence["capture_window"]["last_captured_at_epoch_s"] == 1001.0
    public = research.public_evidence(evidence)
    assert public["capture_metadata"] == evidence["capture_metadata"]
    assert public["capture_window"] == evidence["capture_window"]
    assert "Empty captures" in research.render_report(evidence)


@pytest.mark.parametrize(
    "argv",
    [
        ["--mode", "live_demo", "--targeted-series", "KXNBAGAME"],
        ["--mode", "live_demo", "--targeted-only", "--targeted-series", "KXNBAGAME", "--include-sports-series"],
        ["--mode", "live_demo", "--targeted-only", "--targeted-series", "KXNBAGAME", "--series-from-db", "data/savehumanity.db"],
        ["--mode", "live_demo", "--repeat-captures", "2"],
        ["--mode", "live_demo", "--series", "KXNBAGAME&status=closed"],
    ],
)
def test_targeted_cli_rejects_conflicting_or_ignored_inputs(argv):
    with pytest.raises(SystemExit) as exc:
        research.main(argv)
    assert exc.value.code == 2


@pytest.mark.parametrize(
    "extra",
    [
        ["--repeat-captures", "21"],
        ["--repeat-delay-s", "nan"],
        ["--repeat-delay-s", "inf"],
        ["--repeat-delay-s", "61"],
    ],
)
def test_targeted_cli_rejects_unsafe_repeat_bounds(extra):
    argv = [
        "--mode", "live_demo", "--targeted-only", "--targeted-series", "KXNBAGAME",
        *extra,
    ]
    with pytest.raises(SystemExit) as exc:
        research.main(argv)
    assert exc.value.code == 2


def test_workflow_passes_dispatch_inputs_through_quoted_environment():
    workflow = Path(__file__).resolve().parents[3] / ".github/workflows/arena-9d216590-read-only__sh-5ea3e0967acdd0b7.yml"
    text = workflow.read_text()
    assert '--repeat-captures "${{' not in text
    assert '--repeat-delay-s "${{' not in text
    assert "REPEAT_CAPTURES: ${{ inputs.repeat_captures" in text
    assert "REPEAT_DELAY_S: ${{ inputs.repeat_delay_s" in text
    assert '--repeat-captures "$REPEAT_CAPTURES"' in text
    assert '--repeat-delay-s "$REPEAT_DELAY_S"' in text


def test_repeated_capture_preserves_setup_errors_once(monkeypatch):
    monkeypatch.setattr(research.time, "time", lambda: 1000.0)

    class EmptyClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        key_id = None
        _signer = None

        def exchange_status(self):
            return {}

        def get_markets(self, **kwargs):
            return {"markets": []}

    setup_error = research.error_record("setup", "offline setup warning")
    evidence = research.capture_repeated_ticks(
        EmptyClient(),
        targeted_series=["KXNBAGAME"],
        captures=2,
        delay_s=0,
        initial_errors=[setup_error],
    )
    assert sum(error["area"] == "setup" for error in evidence["errors"]) == 1
    capture_errors = [error for error in evidence["errors"] if error["area"] != "setup"]
    assert {error["area"].split(":", 1)[0] for error in capture_errors} == {"capture-1", "capture-2"}


def _clean_artifact_paths(tmp_path):
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1798241686.0,
    )
    return research.write_artifacts(evidence, {"available": False}, tmp_path)


@pytest.mark.parametrize(
    "contents",
    [
        '{"orders_placed": 0, "orders_placed": 1}',
        '{"orders_placed": NaN}',
    ],
)
def test_artifact_verifier_rejects_duplicate_and_nonfinite_json(tmp_path, contents):
    paths = _clean_artifact_paths(tmp_path)
    Path(paths["snapshot"]).write_text(contents, encoding="utf-8")
    result = research.verify_artifact_directory(tmp_path)
    assert result["ok"] is False
    assert "invalid_json" in {item["kind"] for item in result["findings"]}


def test_artifact_verifier_rejects_broken_manifest_linkage(tmp_path):
    paths = _clean_artifact_paths(tmp_path)
    manifest_path = Path(paths["manifest"])
    manifest = json.loads(manifest_path.read_text())
    manifest["artifacts"]["snapshot"] = manifest["artifacts"]["trade_analysis"]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    result = research.verify_artifact_directory(tmp_path)
    kinds = {item["kind"] for item in result["findings"]}
    assert result["ok"] is False
    assert {"invalid_manifest_link", "duplicate_manifest_link", "unreferenced_snapshot"} <= kinds


def test_artifact_verifier_rejects_unexpected_nested_and_symlink_files(tmp_path):
    paths = _clean_artifact_paths(tmp_path)
    (tmp_path / "notes.txt").write_text("unexpected", encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "payload.json").write_text("{}", encoding="utf-8")
    (tmp_path / "linked.json").symlink_to(Path(paths["snapshot"]))
    result = research.verify_artifact_directory(tmp_path)
    kinds = {item["kind"] for item in result["findings"]}
    assert result["ok"] is False
    assert {"unexpected_artifact_file", "nested_artifact", "symlink"} <= kinds


def test_publication_redacts_write_attempts_and_verifier_still_fails(tmp_path):
    marker = "DO-NOT-PUBLISH-WRITE-DETAIL"
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1798241686.0,
    )
    evidence["write_methods_attempted"] = [
        "POST", "POST account_id=" + marker, {"detail": marker},
    ]
    public = research.public_evidence(evidence)
    assert marker not in json.dumps(public)
    assert public["write_methods_attempted"] == [
        "POST", "[REDACTED_WRITE_ATTEMPT]", "[REDACTED_WRITE_ATTEMPT]",
    ]
    paths = research.write_artifacts(evidence, {"available": False}, tmp_path)
    for path in paths.values():
        assert marker not in Path(path).read_text(encoding="utf-8")
    result = research.verify_artifact_directory(tmp_path)
    assert result["ok"] is False
    assert "write_attempts" in {item["kind"] for item in result["findings"]}

    evidence["write_methods_attempted"] = "POST " + marker
    public = research.public_evidence(evidence)
    assert public["write_methods_attempted"] == ["[REDACTED_WRITE_ATTEMPT]"]
    assert marker not in json.dumps(public)


def test_close_time_quality_distinguishes_future_at_close_past_missing_and_invalid():
    captured_at = 1_800_000_000.0
    rows = []
    for value in (
        research.utc_iso(captured_at + 3600),
        research.utc_iso(captured_at),
        research.utc_iso(captured_at - 1),
        None,
        "not-a-timestamp",
    ):
        seconds, status = research.classify_close_time(value, captured_at)
        rows.append({
            "close_time": value,
            "seconds_to_close_s": seconds,
            "close_time_status": status,
        })
    assert [row["close_time_status"] for row in rows] == [
        "future", "at_close", "past", "missing", "invalid",
    ]
    assert research.summarize_close_times(rows) == {
        "with_parseable_close_time": 3,
        "with_nonnegative_seconds_to_close": 2,
        "negative_seconds_to_close": 1,
        "missing_close_time": 1,
        "invalid_close_time": 1,
    }


def test_close_time_labels_use_unrounded_delta_when_stored_value_rounds_to_zero():
    captured_at = 1_800_000_000.0
    rows = []
    for delta in (0.0004, -0.0004):
        seconds, status = research.classify_close_time(captured_at + delta, captured_at)
        rows.append({
            "close_time": captured_at + delta,
            "seconds_to_close_s": seconds,
            "close_time_status": status,
        })
    assert [row["close_time_status"] for row in rows] == ["future", "past"]
    assert research.summarize_close_times(rows) == {
        "with_parseable_close_time": 2,
        "with_nonnegative_seconds_to_close": 1,
        "negative_seconds_to_close": 1,
        "missing_close_time": 0,
        "invalid_close_time": 0,
    }


def test_nonfinite_close_times_are_invalid_not_at_close():
    assert research.classify_close_time(float("nan"), 1_800_000_000.0) == (None, "invalid")
    assert research.classify_close_time(float("inf"), 1_800_000_000.0) == (None, "invalid")


def test_normalized_market_retains_negative_seconds_and_quality_status():
    captured_at = 1_800_000_000.0
    row = research.normalize_market(
        {
            "ticker": "CLOSE-PAST-TEST",
            "close_time": research.utc_iso(captured_at - 60),
            "yes_bid_dollars": "0.4000",
            "yes_ask_dollars": "0.4200",
        },
        captured_at,
        research.Config(),
    )
    assert row["close_time_status"] == "past"
    assert row["seconds_to_close_s"] == pytest.approx(-60)


def test_legacy_artifact_close_time_summary_is_derived_in_report():
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1_798_241_686.0,
    )
    for row in evidence["markets"]:
        row.pop("close_time_status")
    for key in (
        "with_nonnegative_seconds_to_close", "negative_seconds_to_close",
        "missing_close_time", "invalid_close_time",
    ):
        evidence["coverage"].pop(key)
    public = research.public_evidence(evidence)
    report = research.render_report(public)
    assert "Nonnegative seconds-to-close" in report
    assert "Negative seconds-to-close" in report
    assert "Missing close times" in report
    assert "Invalid close times" in report
    assert public["markets"][0]["seconds_to_close_s"] is not None


def test_public_evidence_preserves_close_time_quality_fields():
    evidence = research.capture_read_only(
        research._mock_client(), mode="mock", include_portfolio=False,
        captured_at=1_798_241_686.0,
    )
    public = research.public_evidence(evidence)
    assert all("close_time_status" in row for row in public["markets"])
    assert public["coverage"]["with_nonnegative_seconds_to_close"] == len(public["markets"])
    assert public["coverage"]["negative_seconds_to_close"] == 0
