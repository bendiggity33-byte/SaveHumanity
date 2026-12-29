"""Offline safety and checkpoint tests for the isolated DEMO collector."""
from __future__ import annotations

import json

import pytest

from sh_d0bdd66f.readonly_collect import (
    DemoReadClient,
    DemoRedirectError,
    Response,
    append_jsonl,
    compress_jsonl,
    dedup,
    new_result,
    paginate,
    quote_state,
    read_jsonl,
    sanitize,
    validate_read_path,
    write_jsonl,
)


def make_response(path: str, payload: dict, *, cursor: str = "", status: int = 200,
                  query: str = "") -> Response:
    if cursor:
        payload = {**payload, "cursor": cursor}
    return Response(path, query, status, payload, 1, None if status == 200 else "http_error",
                    "2026-12-29T00:00:00Z")


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, path, params=None, *, authenticated=True):
        self.calls.append((path, params, authenticated))
        return self.responses.pop(0)


def test_read_path_allowlist_rejects_mutations_and_nonlocal_urls():
    assert validate_read_path("/markets") == "/markets"
    assert validate_read_path("/markets/KXTEST-1") == "/markets/KXTEST-1"
    assert validate_read_path("/events/KXTEST-1") == "/events/KXTEST-1"
    assert validate_read_path("/series/KXTEST/markets/KXTEST-1/candlesticks") == \
        "/series/KXTEST/markets/KXTEST-1/candlesticks"
    for path in (
        "/portfolio/orders", "/portfolio/events/orders", "/markets/trades", "/events/multivariate",
        "/markets/../balance", "https://external-api.demo.kalshi.co/trade-api/v2/markets",
        "/markets?status=open",
    ):
        with pytest.raises(PermissionError):
            validate_read_path(path)


def test_sanitize_removes_credentials_recursively_but_keeps_market_evidence():
    payload = {
        "ticker": "KXTEST-1",
        "primary_participant_key": "not-for-storage",
        "nested": {"api_key": "not-for-storage", "access_token": "not-for-storage"},
        "rules_primary": "official final score",
        "yes_bid_dollars": "0.4000",
    }
    clean = sanitize(payload)
    assert clean["ticker"] == "KXTEST-1"
    assert clean["rules_primary"] == "official final score"
    assert clean["yes_bid_dollars"] == "0.4000"
    assert "primary_participant_key" not in clean
    assert "api_key" not in clean["nested"]
    assert "access_token" not in clean["nested"]
    assert "not-for-storage" not in json.dumps(clean)


def test_quote_states_keep_boundary_quotes_without_inventing_midpoints():
    assert quote_state({"yes_bid_dollars": "0", "yes_ask_dollars": "1"}) == "boundary"
    assert quote_state({"yes_bid_dollars": "0.4000", "yes_ask_dollars": "0.6000"}) == "two_sided_strict"
    assert quote_state({"yes_bid_dollars": "0.6000", "yes_ask_dollars": "0.4000"}) == "crossed"
    assert quote_state({"yes_bid_dollars": "0.4000"}) == "missing"


def test_paginate_writes_checkpoint_and_dedup_keeps_latest(tmp_path):
    result = new_result("offline-test")
    client = FakeClient([
        make_response("/markets", {"markets": [{"ticker": "A"}, {"ticker": "B"}]}, cursor="next"),
        make_response("/markets", {"markets": [{"ticker": "C"}]}),
    ])
    paginate(client, result, tmp_path, stage="open_markets", path="/markets",
             params={"status": "open", "limit": 2}, key="markets", id_field="ticker",
             max_pages=2, resume=False)
    assert result["stages"]["open_markets"]["status"] == "complete"
    assert result["stages"]["open_markets"]["rows"] == 3
    assert (tmp_path / "checkpoint.json").exists()
    assert len((tmp_path / "open_markets.jsonl").read_text().splitlines()) == 3

    rows = [
        {"id": "A", "received_utc": "2026-01-01T00:00:00Z", "data": {"ticker": "A", "price": 1}},
        {"id": "A", "received_utc": "2026-01-02T00:00:00Z", "data": {"ticker": "A", "price": 2}},
    ]
    unique, duplicates = dedup(rows)
    assert duplicates == 1
    assert len(unique) == 1
    assert unique[0]["data"]["price"] == 2


def test_partial_pagination_resumes_with_a_larger_page_cap(tmp_path):
    result = new_result("offline-test")
    first = FakeClient([
        make_response("/markets", {"markets": [{"ticker": "A"}]}, cursor="next")
    ])
    paginate(first, result, tmp_path, stage="open_markets", path="/markets",
             params={}, key="markets", id_field="ticker", max_pages=1, resume=False)
    assert result["stages"]["open_markets"]["status"] == "complete_partial"
    second = FakeClient([make_response("/markets", {"markets": [{"ticker": "B"}]})])
    paginate(second, result, tmp_path, stage="open_markets", path="/markets",
             params={}, key="markets", id_field="ticker", max_pages=2, resume=True)
    assert len(second.calls) == 1
    assert result["stages"]["open_markets"]["status"] == "complete"
    assert result["stages"]["open_markets"]["rows"] == 2


def test_gzip_evidence_roundtrip_and_deterministic_compression(tmp_path):
    raw = tmp_path / "open_markets.jsonl"
    rows = [{"id": "A", "data": {"ticker": "A", "value": "0.4000"}}]
    write_jsonl(raw, rows)
    compressed = compress_jsonl(tmp_path)
    assert compressed == [tmp_path / "open_markets.jsonl.gz"]
    assert not raw.exists()
    assert read_jsonl(raw) == rows
    first_bytes = compressed[0].read_bytes()
    append_jsonl(raw, {"id": "B", "data": {"ticker": "B"}})
    assert [row["id"] for row in read_jsonl(raw)] == ["A", "B"]
    compress_jsonl(tmp_path)
    assert [row["id"] for row in read_jsonl(raw)] == ["A", "B"]
    write_jsonl(raw, rows)
    compress_jsonl(tmp_path)
    assert compressed[0].read_bytes() == first_bytes


def test_completed_pagination_does_not_make_another_request(tmp_path):
    result = new_result("offline-test")
    result["stages"]["open_markets"] = {"status": "complete", "next_page": 1, "rows": 1}
    client = FakeClient([])
    paginate(client, result, tmp_path, stage="open_markets", path="/markets",
             params={}, key="markets", id_field="ticker", max_pages=1, resume=True)
    assert client.calls == []


def test_client_refuses_redirect_and_only_sends_get(tmp_path):
    class RedirectOpener:
        def __init__(self):
            self.requests = []

        def open(self, request, timeout):
            self.requests.append(request)
            raise DemoRedirectError("redirect refused")

    opener = RedirectOpener()
    client = DemoReadClient("offline-key", None, opener=opener)
    response = client.get("/markets", {"status": "open"}, authenticated=False)
    assert response.error_code == "redirect_refused"
    assert len(opener.requests) == 1
    assert opener.requests[0].get_method() == "GET"
    assert opener.requests[0].full_url.startswith(
        "https://external-api-read.demo.kalshi.co/trade-api/v2/markets?"
    )


def test_missing_secrets_fail_before_any_collection(tmp_path, monkeypatch):
    from sh_d0bdd66f.readonly_collect import main

    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    output = tmp_path / "run"
    assert main(["--run-id", "offline-missing", "--output-dir", str(output)]) == 2
    result = json.loads((output / "run_summary.json").read_text())
    assert result["authenticated"] is False
    assert result["orders_placed"] == 0
    assert not (output / "responses.jsonl").exists()
