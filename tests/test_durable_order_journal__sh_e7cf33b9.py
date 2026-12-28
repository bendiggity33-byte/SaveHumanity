"""Offline safety tests for the durable DEMO order-intent journal.

No test contacts Kalshi, reads credentials, or writes the canonical DB.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.durable_order_journal__sh_e7cf33b9 import (
    JournalError,
    JournalledDemoClient,
    OrderJournal,
    audit_order_journal,
    main,
    pretrade_decision,
    sha256_value,
)
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport
from savehumanity.ledger import append_entry


CID = "sh-e7cf33b9-test00000001"


def _client():
    transport = MockKalshiTransport()
    return KalshiClient(transport=transport), transport


def _posts(transport):
    return [call for call in transport.calls if call[0] == "POST"]


def _order(**changes):
    value = {
        "ticker": "KXTEST-DEMO",
        "action": "buy",
        "side": "yes",
        "count": 1,
        "yes_price_cents": 50,
        "client_order_id": CID,
    }
    value.update(changes)
    return value


def _intent(journal: OrderJournal, order: dict) -> None:
    journal.append("order_intent", {
        "client_order_id": order["client_order_id"],
        "fingerprint": sha256_value(order),
        "order": order,
    })


def _response(order: dict, response: dict | None = None) -> dict:
    response = response or {"order": {"order_id": "mock-1"}}
    return {
        "client_order_id": order["client_order_id"],
        "fingerprint": sha256_value(order),
        "response": response,
        "response_sha256": sha256_value(response),
    }


def test_chain_append_verify_and_tamper_fail_closed(tmp_path):
    journal = OrderJournal(tmp_path / "orders.jsonl")
    journal.append("order_intent", {"client_order_id": CID, "n": 1}, ts=10.0)
    journal.append("order_response", {"client_order_id": CID, "ok": True}, ts=11.0)
    assert journal.verify()["ok"] is True
    assert journal.head()["seq"] == 2

    lines = journal.path.read_text().splitlines()
    first = json.loads(lines[0])
    first["payload"] = json.dumps({"client_order_id": CID, "n": 999})
    lines[0] = json.dumps(first)
    journal.path.write_text("\n".join(lines) + "\n")
    verification = journal.verify()
    assert verification["ok"] is False
    assert verification["first_bad_seq"] == 1
    with pytest.raises(JournalError, match="broken journal"):
        journal.append("order_error", {"client_order_id": CID})


def test_wrapper_persists_intent_before_order_and_replays_without_post(tmp_path):
    client, transport = _client()
    journal = OrderJournal(tmp_path / "orders.jsonl")
    wrapped = JournalledDemoClient(client, journal)
    first = wrapped.place_order(**_order())
    assert first["order"]["order_id"] == "mock-1"
    assert [r["kind"] for r in journal.records()] == ["order_intent", "order_response"]
    assert len(_posts(transport)) == 1
    assert journal.verify()["ok"] is True

    second = wrapped.place_order(**_order())
    assert second == first
    assert len(_posts(transport)) == 1, "idempotent replay must not send another order"

    with pytest.raises(JournalError, match="different order fingerprint"):
        wrapped.place_order(**_order(yes_price_cents=51))
    assert len(_posts(transport)) == 1


def test_unresolved_intent_blocks_retry_without_exchange_call(tmp_path):
    client, transport = _client()
    journal = OrderJournal(tmp_path / "orders.jsonl")
    order = _order()
    _intent(journal, order)
    wrapped = JournalledDemoClient(client, journal)
    with pytest.raises(JournalError, match="unresolved order intent"):
        wrapped.place_order(**order)
    assert transport.calls == []


def test_crash_after_exchange_accept_is_not_blindly_retried(tmp_path):
    class CrashAfterSend(KalshiClient):
        def place_order(self, **kwargs):
            super().place_order(**kwargs)
            raise RuntimeError("simulated crash after exchange accepted order")

    transport = MockKalshiTransport()
    client = CrashAfterSend(transport=transport)
    journal = OrderJournal(tmp_path / "orders.jsonl")
    wrapped = JournalledDemoClient(client, journal)
    with pytest.raises(RuntimeError, match="simulated crash"):
        wrapped.place_order(**_order())
    assert len(_posts(transport)) == 1
    assert [r["kind"] for r in journal.records()] == ["order_intent", "order_error"]
    with pytest.raises(JournalError, match="previous order attempt failed"):
        wrapped.place_order(**_order())
    assert len(_posts(transport)) == 1


def test_sensitive_fields_never_reach_journal_or_transport(tmp_path):
    client, transport = _client()
    journal = OrderJournal(tmp_path / "orders.jsonl")
    wrapped = JournalledDemoClient(client, journal)
    order = _order()
    order["private_key"] = "not-for-storage"
    with pytest.raises(JournalError, match="unsupported order fields"):
        wrapped.place_order(**order)
    assert transport.calls == []
    assert not journal.path.exists()
    with pytest.raises(JournalError, match="sensitive field"):
        journal.append("order_intent", {"private_key": "not-for-storage"})
    assert not journal.path.exists()

    class SecretResponseClient(KalshiClient):
        def place_order(self, **kwargs):
            result = super().place_order(**kwargs)
            result["private_key"] = "not-for-storage"
            return result

    secret_client = SecretResponseClient(transport=MockKalshiTransport())
    secret_journal = OrderJournal(tmp_path / "secret-response.jsonl")
    wrapped = JournalledDemoClient(secret_client, secret_journal)
    with pytest.raises(JournalError, match="sensitive field"):
        wrapped.place_order(**_order())
    assert "not-for-storage" not in secret_journal.path.read_text()
    assert [r["kind"] for r in secret_journal.records()] == ["order_intent", "order_error"]


def test_read_only_auth_failure_prevents_order_post(tmp_path):
    class UnauthenticatedClient(KalshiClient):
        def auth_check(self):
            return {"authenticated": False}

    transport = MockKalshiTransport()
    client = UnauthenticatedClient(transport=transport)
    journal = OrderJournal(tmp_path / "orders.jsonl")
    wrapped = JournalledDemoClient(client, journal)
    with pytest.raises(JournalError, match="authentication check failed"):
        wrapped.place_order(**_order())
    assert _posts(transport) == []
    assert [r["kind"] for r in journal.records()] == ["order_intent", "order_error"]


def test_wrapper_requires_exact_demo_url_and_disallows_direct_post(tmp_path):
    class Fake:
        base_url = "https://demo-api.kalshi.co.evil.invalid/trade-api/v2"

        def place_order(self, **kwargs):
            raise AssertionError("must not be called")

    with pytest.raises(KalshiError):
        JournalledDemoClient(Fake(), OrderJournal(tmp_path / "bad.jsonl"))

    client, transport = _client()
    wrapped = JournalledDemoClient(client, OrderJournal(tmp_path / "good.jsonl"))
    with pytest.raises(JournalError, match="direct non-GET"):
        wrapped.request("POST", "/portfolio/events/orders", body={})
    assert transport.calls == []


def test_client_order_id_is_mandatory_and_validated(tmp_path):
    client, transport = _client()
    wrapped = JournalledDemoClient(client, OrderJournal(tmp_path / "orders.jsonl"))
    for bad in (None, "", "has spaces", "x" * 65):
        with pytest.raises(JournalError):
            wrapped.place_order(**_order(client_order_id=bad))
    assert transport.calls == []


def _db_with_trade(path: Path, *, cid=CID, status="resting"):
    conn = connect(path)
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,status,source) VALUES(?,?,?,?)",
        (cid, "KXTEST-DEMO", status, "kalshi_demo"),
    )
    conn.commit()
    conn.close()
    return path


def test_audit_detects_legacy_open_trade_without_intent_and_does_not_write_db(tmp_path):
    db = _db_with_trade(tmp_path / "legacy.db")
    before = db.read_bytes()
    journal = OrderJournal(tmp_path / "empty.jsonl")
    result = audit_order_journal(journal, db)
    assert result["status"] == "BLOCK_PENDING_MIGRATION"
    assert len(result["db_without_intent"]) == 1
    assert len(result["open_unjournaled"]) == 1
    assert db.read_bytes() == before


def test_clean_matching_journal_allows_new_non_duplicate_decision(tmp_path):
    db = _db_with_trade(tmp_path / "clean.db", status="closed")
    journal = OrderJournal(tmp_path / "clean.jsonl")
    order = _order()
    _intent(journal, order)
    journal.append("order_response", _response(order))
    result = audit_order_journal(journal, db)
    assert result["status"] == "OK", result
    decision = pretrade_decision(journal, db, client_order_id="sh-new00000000002", ticker="KXTEST-OTHER")
    assert decision["decision"] == "BLOCK"
    assert "reconciliation" in decision["reason"]
    reconciliation = {"ok": True, "mode": "demo", "orders_checked": True,
                      "reconciled_at": "2026-12-28T00:00:00Z"}
    decision = pretrade_decision(journal, db, client_order_id="sh-new00000000002",
                                 ticker="KXTEST-OTHER", exchange_reconciliation=reconciliation)
    assert decision["decision"] == "ALLOW"
    blocked = pretrade_decision(journal, db, client_order_id=CID, ticker="KXTEST-OTHER",
                                exchange_reconciliation=reconciliation)
    assert blocked["decision"] == "BLOCK"


def test_audit_rejects_orphan_and_mismatched_outcomes(tmp_path):
    db_path = tmp_path / "empty.db"
    connect(db_path).close()
    orphan = OrderJournal(tmp_path / "orphan.jsonl")
    orphan.append("order_response", _response(_order()))
    result = audit_order_journal(orphan, db_path)
    assert result["status"] == "BLOCK_PENDING_MIGRATION"
    assert result["orphan_outcomes"]

    mismatched = OrderJournal(tmp_path / "mismatched.jsonl")
    order = _order()
    _intent(mismatched, order)
    payload = _response(order)
    payload["fingerprint"] = "0" * 64
    mismatched.append("order_response", payload)
    result = audit_order_journal(mismatched, tmp_path / "empty.db")
    assert result["status"] == "BLOCK_PENDING_MIGRATION"
    assert result["outcome_fingerprint_mismatches"]

    corrupt = OrderJournal(tmp_path / "corrupt.jsonl")
    _intent(corrupt, order)
    payload = _response(order)
    payload["response_sha256"] = "1" * 64
    corrupt.append("order_response", payload)
    result = audit_order_journal(corrupt, tmp_path / "empty.db")
    assert result["status"] == "BLOCK_PENDING_MIGRATION"
    assert result["invalid_outcomes"]


def test_wrapper_rejects_duplicate_or_orphan_journal_records(tmp_path):
    client, transport = _client()
    journal = OrderJournal(tmp_path / "duplicate.jsonl")
    _intent(journal, _order())
    _intent(journal, _order())
    wrapped = JournalledDemoClient(client, journal)
    with pytest.raises(JournalError, match="duplicate journal outcomes"):
        wrapped.place_order(**_order())
    assert transport.calls == []

    orphan = OrderJournal(tmp_path / "orphan-wrapper.jsonl")
    orphan.append("order_response", _response(_order()))
    wrapped = JournalledDemoClient(client, orphan)
    with pytest.raises(JournalError, match="outcome has no matching order intent"):
        wrapped.place_order(**_order())
    assert transport.calls == []


def test_audit_fails_closed_on_broken_db_ledger(tmp_path):
    db = _db_with_trade(tmp_path / "broken.db", status="closed")
    conn = connect(db)
    append_entry(conn, "test", {"value": 1}, ts=1.0)
    conn.execute("UPDATE ledger SET payload='tampered' WHERE seq=1")
    conn.commit()
    conn.close()
    result = audit_order_journal(OrderJournal(tmp_path / "orders.jsonl"), db)
    assert result["status"] == "ERROR"
    assert result["db_ledger"]["ok"] is False


def test_cli_verify_and_checkpoint_are_local_and_read_only(tmp_path):
    db = _db_with_trade(tmp_path / "cli.db", status="closed")
    journal = OrderJournal(tmp_path / "orders.jsonl")
    order = _order()
    _intent(journal, order)
    journal.append("order_response", _response(order))
    assert main(["verify", "--journal", str(journal.path)]) == 0
    output = tmp_path / "checkpoint.json"
    before = db.read_bytes()
    assert main(["audit", "--journal", str(journal.path), "--db", str(db), "--output", str(output)]) == 0
    assert output.exists()
    assert json.loads(output.read_text())["audit"]["status"] == "OK"
    assert db.read_bytes() == before


def test_workflow_is_dispatch_only_offline_and_has_no_credentials_or_order_post():
    root = Path(__file__).resolve().parents[1]
    workflow = root / ".github/workflows/order-journal-verify__sh-e7cf33b9.yml"
    text = workflow.read_text()
    assert "workflow_dispatch" in text
    assert "schedule:" not in text
    assert "contents: read" in text
    # Credential variable names may occur only in non-printing existence checks.
    assert "secrets:" not in text
    assert "env | grep" not in text
    assert "${KALSHI_KEY_ID:-}" in text
    assert "${KALSHI_PRIVATE_KEY:-}" in text
    assert "POST" not in text and "place_order" not in text
