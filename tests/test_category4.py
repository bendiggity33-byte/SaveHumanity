import json

from savehumanity.category4 import (
    DEMO_PUBLIC_BASE,
    audit_price_moves,
    collect_resolutions,
    verify_market_payload,
)
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport


def original(ticker="KXHIGHNY-26DEC25-T51", result="no"):
    return {
        "ticker": ticker,
        "title": "archived title",
        "result": result,
        "resolved_yes_no": result,
        "status": "finalized",
        "source": "kalshi_demo_poll",
        "detected_at": "2026-12-26T14:00:00Z",
    }


def market(ticker="KXHIGHNY-26DEC25-T51", result="no", **changes):
    value = {
        "ticker": ticker,
        "title": "Will the maximum temperature be <51° on Dec 25, 2026?",
        "status": "finalized",
        "result": result,
        "settlement_ts": "2026-12-26T13:26:12Z",
        "settlement_value_dollars": "1.0000" if result == "yes" else "0.0000",
        "rules_primary": "If the maximum temperature is less than 51, resolve Yes.",
        "rules_secondary": "DEMO rules",
        "strike_type": "less",
        "floor_strike": 51,
    }
    value.update(changes)
    return value


def test_verify_requires_consistent_final_demo_evidence():
    row, reason = verify_market_payload(original(), market(), retrieved_at="2026-12-28T00:00:00Z")
    assert reason == "verified"
    assert row["verification_status"] == "verified_exchange"
    assert row["verification"]["source_url"].startswith(DEMO_PUBLIC_BASE)
    assert row["verification"]["payload_sha256"]
    assert row["detected_at"] == original()["detected_at"]
    assert row["verification"]["independent_crosschecked"] is False


def test_verify_rejects_result_conflict_and_missing_rules():
    row, reason = verify_market_payload(original(result="no"), market(result="yes"))
    assert reason == "archived_official_result_conflict"
    assert row["verification_status"] == "unverified"
    row, reason = verify_market_payload(original(), market(rules_primary=""))
    assert reason == "missing_primary_settlement_rules"
    assert row["verification_status"] == "unverified"


def test_verify_rejects_settlement_value_mismatch():
    row, reason = verify_market_payload(original(), market(settlement_value_dollars="1.0000"))
    assert reason == "settlement_value_result_mismatch"
    assert row["verification_status"] == "unverified"


def test_collector_is_unsigned_get_and_preserves_prior_and_failures():
    ticker = "KXHIGHNY-26DEC25-T51"
    transport = MockKalshiTransport({ticker: market()})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    prior = [{
        **original("KXNBAGAME-26DEC25PHILAL-LAL", "no"),
        "verification_status": "verified",
        "verification": {"source_url": "https://example.com/final", "verified_at": "2026-12-26T00:00:00Z"},
    }]
    audited, summary = collect_resolutions(
        [original(), original("KXRAIN-26DEC25-NYC", "yes")],
        client,
        prior_verified=prior,
        now=lambda: "2026-12-28T00:00:00Z",
    )
    assert summary["requests_made"] == 2
    assert summary["verified_rows"] == 2  # one new DEMO row + reviewed prior row
    assert summary["orders_placed"] == 0
    assert all(call[0] == "GET" for call in transport.calls)
    assert all("KALSHI-ACCESS-SIGNATURE" not in call[2] for call in transport.calls)
    assert any(row["ticker"] == "KXRAIN-26DEC25-NYC" and row["verification_status"] == "unverified"
               for row in audited)
    assert any(row["ticker"] == prior[0]["ticker"] and row["verification_status"] == "verified"
               for row in audited)


def test_price_move_audit_excludes_open_book_and_warmup(tmp_path):
    path = tmp_path / "quotes.jsonl"
    rows = [
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 0,
         "yes_bid": 0.0, "yes_ask": 0.0, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 100,
         "yes_bid": 0.2, "yes_ask": 0.3, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 200,
         "yes_bid": 0.4, "yes_ask": 0.5, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 1000,
         "yes_bid": 0.6, "yes_ask": 0.7, "source": "kalshi_demo_ws"},
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    moves, counters = audit_price_moves(path, ["KXRAIN-26DEC25-NYC"], min_history_seconds=600)
    # The 0.25 -> 0.45 move is warm-up; the established 0.45 -> 0.65 move remains.
    assert len(moves) == 1
    assert moves[0]["from_price"] == 0.45
    assert moves[0]["to_price"] == 0.65
    assert moves[0]["news_status"] == "NOT_COLLECTED"
    assert counters["moves_ge_threshold"] == 1
