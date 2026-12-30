"""Offline tests for issue #412 fail-closed exchange reconciliation.

All transports and databases are synthetic.  No credentials, network, live
orders, cancels, offsets, or hedges are used.
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from savehumanity import db as dbmod
from savehumanity.config import KALSHI_DEMO_READ_BASE_URLS
from savehumanity import exchange_reconciliation__sh831347c0 as rec

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "reconcile_exchange_positions__sh831347c0",
    ROOT / "scripts" / "reconcile_exchange_positions__sh831347c0.py")
cli = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(cli)

TICKER = "KXTEST-26DEC30-A"


def local_trade(**changes):
    row = {
        "id": 1, "signal_id": 11, "client_order_id": "sh-local",
        "ticker": TICKER, "side": "yes", "contracts": 10,
        "strategy_id": "SH-TEST", "status": "executed",
        "kalshi_order_id": "oid-1", "source": "kalshi_demo",
        "signal_decision": "BET", "signal_ticker": TICKER,
        "signal_side": "yes", "signal_strategy": "SH-TEST",
    }
    row.update(changes)
    return row


def remote_order(**changes):
    row = {
        "order_id": "oid-1", "client_order_id": "sh-local", "ticker": TICKER,
        "outcome_side": "yes", "book_side": "bid", "side": "yes", "action": "buy",
        "status": "executed", "fill_count_fp": "10.00",
        "initial_count_fp": "10.00", "remaining_count_fp": "0.00",
        "exchange_index": 0,
    }
    row.update(changes)
    return row


def remote_fill(**changes):
    row = {
        "fill_id": "fill-1", "order_id": "oid-1", "ticker": TICKER,
        "outcome_side": "yes", "book_side": "bid", "side": "yes", "action": "buy",
        "count_fp": "10.00", "exchange_index": 0,
    }
    row.update(changes)
    return row


def remote_position(**changes):
    row = {"ticker": TICKER, "position_fp": "10.00", "exchange_index": 0}
    row.update(changes)
    return row


def snapshot(*, orders=(), fills=(), positions=(), complete=True, coverage=None):
    orders = list(orders)
    order_ids = [o["order_id"] for o in orders if o.get("order_id")]
    return {
        "schema": rec.SCHEMA,
        "complete": complete,
        "orders": orders,
        "fills": list(fills),
        "positions": list(positions),
        "fetch": {},
        "fill_coverage": coverage or {oid: "complete" for oid in order_ids},
        "untargeted_order_ids": [],
    }


def codes(report):
    return {finding["code"] for finding in report["findings"]}


def test_fully_correlated_fill_and_position_is_complete():
    report = rec.reconcile_snapshot(
        [local_trade()],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position()]),
    )
    assert report["status"] == "COMPLETE"
    assert report["evidence_complete"] is True
    assert report["findings"] == []
    assert report["trades"][0]["classification"] == "POSITION_CORROBORATED"
    assert report["trades"][0]["filled_contracts"] == "10.00"
    assert report["trades"][0]["position_contracts"] == "10.00"
    assert rec.exit_code(report) == 0
    assert report["orders_emitted"] == report["hedge_orders_emitted"] == 0


def test_resting_zero_fill_order_is_not_called_a_position():
    order = remote_order(status="resting", fill_count_fp="0.00", remaining_count_fp="10.00")
    report = rec.reconcile_snapshot(
        [local_trade(status="resting")], snapshot(orders=[order]),
    )
    assert report["status"] == "COMPLETE"
    assert report["trades"][0]["classification"] == "WORKING_ORDER_ONLY"
    assert report["trades"][0]["filled_contracts"] == "0.00"
    assert report["trades"][0]["position_contracts"] is None


def test_partially_filled_resting_order_requires_partial_position():
    order = remote_order(status="resting", fill_count_fp="4.00", remaining_count_fp="6.00")
    fill = remote_fill(count_fp="4.00")
    position = remote_position(position_fp="4.00")
    report = rec.reconcile_snapshot(
        [local_trade(status="resting")],
        snapshot(orders=[order], fills=[fill], positions=[position]),
    )
    assert report["status"] == "COMPLETE"
    assert report["trades"][0]["classification"] == "POSITION_CORROBORATED"
    assert report["trades"][0]["filled_contracts"] == "4.00"


def test_non_bet_signal_blocks_even_with_matching_remote_rows():
    report = rec.reconcile_snapshot(
        [local_trade(signal_decision="REJECT")],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position()]),
    )
    assert report["status"] == "CRITICAL"
    assert "NON_BET_SIGNAL" in codes(report)
    assert rec.exit_code(report) == 1


def test_signal_side_flip_is_critical():
    report = rec.reconcile_snapshot(
        [local_trade(signal_side="no")],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position()]),
    )
    assert "SIGNAL_SIDE_MISMATCH" in codes(report)


def test_missing_position_is_critical():
    report = rec.reconcile_snapshot(
        [local_trade()], snapshot(orders=[remote_order()], fills=[remote_fill()]),
    )
    assert report["status"] == "CRITICAL"
    assert "POSITION_MISSING" in codes(report)
    assert report["trades"][0]["classification"] == "POSITION_UNPROVEN"


def test_nonzero_position_with_wrong_quantity_does_not_pass():
    report = rec.reconcile_snapshot(
        [local_trade()],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position(position_fp="9.00")]),
    )
    assert "POSITION_QUANTITY_MISMATCH" in codes(report)
    assert report["status"] == "CRITICAL"


def test_opposite_signed_position_does_not_pass():
    report = rec.reconcile_snapshot(
        [local_trade()],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position(position_fp="-10.00")]),
    )
    assert "POSITION_DIRECTION_MISMATCH" in codes(report)


def test_closed_row_cannot_mask_a_different_open_trade():
    closed = local_trade(id=1, signal_id=11, client_order_id="sh-closed",
                         kalshi_order_id="oid-closed", status="closed")
    open_row = local_trade(id=2, signal_id=12, client_order_id="sh-open",
                           kalshi_order_id="oid-open", status="executed")
    closed_order = remote_order(order_id="oid-closed", client_order_id="sh-closed")
    closed_fill = remote_fill(order_id="oid-closed", fill_id="fill-closed")
    report = rec.reconcile_snapshot(
        [closed, open_row],
        snapshot(orders=[closed_order], fills=[closed_fill],
                 positions=[remote_position()], coverage={"oid-closed": "complete"}),
        include_closed=False,
    )
    assert "REMOTE_ORDER_MISSING" in codes(report)
    open_report = next(t for t in report["trades"] if t["trade_id"] == 2)
    assert "REMOTE_ORDER_MISSING" in open_report["finding_codes"]
    closed_report = next(t for t in report["trades"] if t["trade_id"] == 1)
    assert closed_report["classification"] == "CLOSED_ATTRIBUTION_ONLY"


def test_open_only_scope_does_not_require_archived_closed_evidence():
    closed = local_trade(status="closed", kalshi_order_id="oid-archived")
    report = rec.reconcile_snapshot([closed], snapshot(), include_closed=False)
    assert report["status"] == "COMPLETE"
    assert report["scope"] == "open_local_trades"
    assert report["trades"][0]["classification"] == "OUT_OF_SCOPE"


def test_closed_scope_marks_missing_historical_evidence_inconclusive():
    closed = local_trade(status="closed", kalshi_order_id="oid-archived")
    report = rec.reconcile_snapshot([closed], snapshot(), include_closed=True)
    assert report["status"] == "INCONCLUSIVE"
    assert "HISTORICAL_ORDER_MISSING" in codes(report)
    assert rec.exit_code(report) == 2


def test_unrecorded_active_remote_order_blocks_clean_verdict():
    report = rec.reconcile_snapshot(
        [], snapshot(orders=[remote_order(status="resting", fill_count_fp="0.00",
                                          remaining_count_fp="10.00")]),
    )
    assert "UNRECORDED_REMOTE_ORDER" in codes(report)
    assert report["status"] == "CRITICAL"


def test_unrecorded_canceled_zero_fill_order_is_not_active_exposure():
    order = remote_order(status="canceled", fill_count_fp="0.00", remaining_count_fp="0.00")
    report = rec.reconcile_snapshot([], snapshot(orders=[order]))
    assert report["status"] == "COMPLETE"
    assert "UNRECORDED_REMOTE_ORDER" not in codes(report)


def test_unattributed_remote_position_is_critical():
    report = rec.reconcile_snapshot([], snapshot(positions=[remote_position()]))
    assert "UNATTRIBUTED_REMOTE_POSITION" in codes(report)
    assert report["status"] == "CRITICAL"


def test_same_ticker_opposing_filled_direction_is_flagged_without_auto_hedge():
    yes_local = local_trade(id=1, signal_id=11, client_order_id="sh-yes", kalshi_order_id="oid-yes")
    no_local = local_trade(id=2, signal_id=12, client_order_id="sh-no", kalshi_order_id="oid-no",
                           side="no", signal_side="no")
    yes_order = remote_order(order_id="oid-yes", client_order_id="sh-yes")
    no_order = remote_order(order_id="oid-no", client_order_id="sh-no", outcome_side="no",
                            book_side="ask", side="no", action="buy")
    yes_fill = remote_fill(order_id="oid-yes", fill_id="fill-yes")
    no_fill = remote_fill(order_id="oid-no", fill_id="fill-no", outcome_side="no",
                          book_side="ask", side="no", action="buy")
    report = rec.reconcile_snapshot(
        [yes_local, no_local],
        snapshot(orders=[yes_order, no_order], fills=[yes_fill, no_fill],
                 positions=[remote_position()],
                 coverage={"oid-yes": "complete", "oid-no": "complete"}),
    )
    assert "OPPOSING_FILLED_DIRECTION" in codes(report)
    assert report["hedge_orders_emitted"] == 0
    assert report["cancel_orders_emitted"] == 0


def test_same_ticker_opposing_working_orders_are_flagged_before_fill():
    yes_local = local_trade(id=1, signal_id=11, client_order_id="sh-yes",
                            kalshi_order_id="oid-yes", status="resting")
    no_local = local_trade(id=2, signal_id=12, client_order_id="sh-no", kalshi_order_id="oid-no",
                           side="no", signal_side="no", status="resting")
    yes_order = remote_order(order_id="oid-yes", client_order_id="sh-yes", status="resting",
                             fill_count_fp="0.00", remaining_count_fp="10.00")
    no_order = remote_order(order_id="oid-no", client_order_id="sh-no", status="resting",
                            fill_count_fp="0.00", remaining_count_fp="10.00",
                            outcome_side="no", book_side="ask", side="no", action="buy")
    report = rec.reconcile_snapshot(
        [yes_local, no_local],
        snapshot(orders=[yes_order, no_order],
                 coverage={"oid-yes": "complete", "oid-no": "complete"}),
    )
    assert "OPPOSING_WORKING_ORDERS" in codes(report)


def test_cross_ticker_event_equivalence_is_never_inferred():
    other_ticker = "KXTEST-26DEC30-B"
    first = local_trade(status="resting")
    second = local_trade(id=2, signal_id=12, client_order_id="sh-other",
                         kalshi_order_id="oid-other", ticker=other_ticker,
                         signal_ticker=other_ticker, side="no", signal_side="no",
                         status="resting")
    first_order = remote_order(status="resting", fill_count_fp="0.00", remaining_count_fp="10.00")
    second_order = remote_order(order_id="oid-other", client_order_id="sh-other",
                                ticker=other_ticker, status="resting", fill_count_fp="0.00",
                                remaining_count_fp="10.00", outcome_side="no",
                                book_side="ask", side="no", action="buy")
    report = rec.reconcile_snapshot(
        [first, second],
        snapshot(orders=[first_order, second_order],
                 coverage={"oid-1": "complete", "oid-other": "complete"}),
    )
    assert "OPPOSING_WORKING_ORDERS" not in codes(report)
    assert "OPPOSING_FILLED_DIRECTION" not in codes(report)


def test_local_order_id_is_required_even_when_client_id_matches():
    report = rec.reconcile_snapshot(
        [local_trade(kalshi_order_id=None)],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position()]),
    )
    assert "LOCAL_ORDER_ID_MISSING" in codes(report)


def test_conflicting_order_identity_is_critical():
    other = remote_order(order_id="oid-other", client_order_id="sh-other")
    report = rec.reconcile_snapshot(
        [local_trade()], snapshot(orders=[remote_order(), other], fills=[remote_fill()],
                                  positions=[remote_position()],
                                  coverage={"oid-1": "complete", "oid-other": "complete"}),
    )
    # The local IDs agree here; a separate remote order is simply unknown.
    assert "UNRECORDED_REMOTE_ORDER" in codes(report)
    conflict = rec.reconcile_snapshot(
        [local_trade(client_order_id="sh-other")],
        snapshot(orders=[remote_order(), other], fills=[remote_fill()],
                 positions=[remote_position()],
                 coverage={"oid-1": "complete", "oid-other": "complete"}),
    )
    assert "ORDER_IDENTITY_CONFLICT" in codes(conflict)


def test_direction_normalization_uses_official_exposure_semantics():
    assert rec.direction_view({"action": "buy", "side": "yes"}) == ("yes", None)
    assert rec.direction_view({"action": "sell", "side": "no"}) == ("yes", None)
    assert rec.direction_view({"action": "buy", "side": "no"}) == ("no", None)
    assert rec.direction_view({"action": "sell", "side": "yes"}) == ("no", None)
    assert rec.direction_view({"book_side": "bid"}) == ("yes", None)
    assert rec.direction_view({"book_side": "ask"}) == ("no", None)
    assert rec.direction_view({"outcome_side": "yes", "book_side": "ask"}) == (
        None, "CONFLICTING_DIRECTION_FIELDS")
    assert rec.direction_view({"side": "yes"}) == (None, "INVALID_DIRECTION_FIELDS")
    assert rec.direction_view({"outcome_side": "YES"}) == ("yes", None)


def test_decimal_quantities_reject_nan_conflict_and_negative_fill():
    assert rec._decimal_view({"count_fp": "NaN"}, ("count_fp",)) == (None, "INVALID_QUANTITY")
    assert rec._decimal_view({"count_fp": "1.00", "count": "2.00"},
                             ("count_fp", "count")) == (None, "CONFLICTING_QUANTITY_FIELDS")
    assert rec._decimal_view({"count_fp": "-1.00"}, ("count_fp",)) == (None, "NEGATIVE_QUANTITY")
    assert rec._decimal_view({"position_fp": "-2.50"}, ("position_fp",), signed=True)[0] == rec.Decimal("-2.50")


def test_unknown_local_source_fails_closed_but_explicit_mock_is_exempt():
    unknown = rec.reconcile_snapshot([local_trade(source="legacy-agent")], snapshot())
    assert "REMOTE_ORDER_MISSING" in codes(unknown)
    assert unknown["status"] == "CRITICAL"

    mock = rec.reconcile_snapshot(
        [local_trade(source="mock_kalshi_demo", kalshi_order_id="mock-1")], snapshot(),
    )
    assert mock["status"] == "COMPLETE"
    assert mock["trades"][0]["classification"] == "OUT_OF_SCOPE"


def test_invalid_local_side_is_critical():
    report = rec.reconcile_snapshot([local_trade(side="YES-ish")], snapshot())
    assert "LOCAL_SIDE_INVALID" in codes(report)


def test_duplicate_local_order_identity_cannot_share_remote_evidence():
    first = local_trade(id=1, signal_id=11)
    second = local_trade(id=2, signal_id=12, client_order_id="sh-duplicate")
    report = rec.reconcile_snapshot(
        [first, second],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position()]),
    )
    assert "DUPLICATE_LOCAL_ORDER_ID" in codes(report)
    assert "REMOTE_ORDER_MULTIPLE_LOCAL_TRADES" in codes(report)


def test_quantity_mismatch_is_not_labeled_corroborated():
    report = rec.reconcile_snapshot(
        [local_trade()],
        snapshot(orders=[remote_order()], fills=[remote_fill()],
                 positions=[remote_position(position_fp="9.00")]),
    )
    assert report["trades"][0]["classification"] == "POSITION_QUANTITY_MISMATCH"


def test_closed_history_does_not_create_current_opposing_exposure():
    first = local_trade(id=1, signal_id=11, client_order_id="sh-old-yes",
                        kalshi_order_id="oid-old-yes", status="closed")
    second = local_trade(id=2, signal_id=12, client_order_id="sh-old-no",
                         kalshi_order_id="oid-old-no", side="no", signal_side="no",
                         status="closed")
    yes_order = remote_order(order_id="oid-old-yes", client_order_id="sh-old-yes")
    no_order = remote_order(order_id="oid-old-no", client_order_id="sh-old-no",
                            outcome_side="no", book_side="ask", side="no", action="buy")
    yes_fill = remote_fill(order_id="oid-old-yes", fill_id="fill-old-yes")
    no_fill = remote_fill(order_id="oid-old-no", fill_id="fill-old-no", outcome_side="no",
                          book_side="ask", side="no", action="buy")
    report = rec.reconcile_snapshot(
        [first, second],
        snapshot(orders=[yes_order, no_order], fills=[yes_fill, no_fill],
                 coverage={"oid-old-yes": "complete", "oid-old-no": "complete"}),
        include_closed=True,
    )
    assert "OPPOSING_FILLED_DIRECTION" not in codes(report)
    assert "OPPOSING_WORKING_ORDERS" not in codes(report)


def test_exchange_index_string_and_integer_are_same_shard():
    order = remote_order(exchange_index="0")
    report = rec.reconcile_snapshot(
        [local_trade()],
        snapshot(orders=[order], fills=[remote_fill()], positions=[remote_position()]),
    )
    assert report["status"] == "COMPLETE"


def test_canceled_unfilled_history_is_not_treated_as_a_settled_fill():
    order = remote_order(status="canceled", fill_count_fp="0.00", remaining_count_fp="10.00")
    report = rec.reconcile_snapshot(
        [local_trade(status="canceled")], snapshot(orders=[order]), include_closed=True,
    )
    assert "FILL_QUANTITY_MISMATCH" not in codes(report)
    assert report["status"] == "COMPLETE"
    assert report["trades"][0]["classification"] == "HISTORICAL_ORDER_CORROBORATED"


class FakeClient:
    """Cursor-paginating, GET-only fake with allowlisted synthetic payloads."""

    def __init__(self, *, order_pages=None, fill_pages=None, position_pages=None,
                 balance_error=None, base_url=KALSHI_DEMO_READ_BASE_URLS[0]):
        self.order_pages = order_pages or {}
        self.fill_pages = fill_pages or {}
        self.position_pages = position_pages or [[]]
        self.balance_error = balance_error
        self.base_url = base_url
        self.calls = []

    @staticmethod
    def _page(pages, cursor):
        index = int(cursor or 0)
        batch = pages[index] if index < len(pages) else []
        next_cursor = str(index + 1) if index + 1 < len(pages) else ""
        return batch, next_cursor

    def request(self, method, path):
        assert method == "GET"
        self.calls.append((method, path))
        parsed = urlparse(path)
        query = parse_qs(parsed.query)
        cursor = (query.get("cursor") or [None])[0]
        if parsed.path == "/portfolio/balance":
            if self.balance_error:
                raise self.balance_error
            return {"balance": 123, "user_id": "must-not-be-copied"}
        if parsed.path == "/exchange/user_data_timestamp":
            return {"last_validated_ts": 1798240000}
        if parsed.path == "/portfolio/orders":
            status = (query.get("status") or ["resting"])[0]
            batch, next_cursor = self._page(self.order_pages.get(status, [[]]), cursor)
            return {"orders": batch, "cursor": next_cursor}
        if parsed.path == "/portfolio/fills":
            oid = (query.get("order_id") or [""])[0]
            batch, next_cursor = self._page(self.fill_pages.get(oid, [[]]), cursor)
            return {"fills": batch, "cursor": next_cursor}
        if parsed.path == "/portfolio/positions":
            batch, next_cursor = self._page(self.position_pages, cursor)
            return {"market_positions": batch, "event_positions": [], "cursor": next_cursor}
        raise AssertionError(f"unexpected path {path}")


def test_fetch_follows_empty_page_with_cursor_and_targets_exact_fill_order():
    client = FakeClient(
        order_pages={"resting": [[], [remote_order(status="resting", fill_count_fp="0.00",
                                                   remaining_count_fp="10.00")]]},
        fill_pages={"oid-1": [[remote_fill(count_fp="0.00")]]},
    )
    # A zero fill is invalid for reconciliation, but fetch must still follow the
    # empty first orders page and request fills for the exact remote order ID.
    snap = rec.fetch_snapshot(client, max_pages=5)
    assert any(o.get("order_id") == "oid-1" for o in snap["orders"])
    assert any("/portfolio/fills?" in path and "order_id=oid-1" in path
               for _method, path in client.calls)
    assert all(method == "GET" for method, _path in client.calls)
    assert all("user_id" not in row for row in snap["orders"])


def test_fetch_page_cap_and_untargeted_fills_fail_closed():
    orders = [
        remote_order(order_id="oid-1", client_order_id="sh-1"),
        remote_order(order_id="oid-2", client_order_id="sh-2"),
    ]
    client = FakeClient(order_pages={"executed": [orders]})
    snap = rec.fetch_snapshot(client, max_targeted_orders=1)
    assert snap["complete"] is False
    assert snap["untargeted_order_ids"] == ["oid-2"]
    assert snap["fill_coverage"]["oid-2"] == "not_requested"
    report = rec.reconcile_snapshot([], snap)
    assert report["status"] in ("INCONCLUSIVE", "CRITICAL")
    assert "FILLS_NOT_FETCHED" in codes(report)
    assert rec.exit_code(report) != 0


def test_requested_but_failed_auth_is_inconclusive_not_clean():
    client = FakeClient(balance_error=RuntimeError("super-secret-value"))
    snap = rec.fetch_snapshot(client)
    report = rec.reconcile_snapshot([], snap)
    assert snap["complete"] is False
    assert report["status"] == "INCONCLUSIVE"
    assert rec.exit_code(report) == 2
    assert "super-secret-value" not in json.dumps(snap)
    assert "super-secret-value" not in json.dumps(report)


def test_non_demo_host_is_refused_before_transport():
    client = FakeClient(base_url="https://external-api.kalshi.com/trade-api/v2")
    snap = rec.fetch_snapshot(client)
    assert client.calls == []
    assert snap["complete"] is False
    report = rec.reconcile_snapshot([], snap)
    assert report["status"] == "INCONCLUSIVE"


def test_repeated_cursor_marks_snapshot_incomplete():
    class RepeatedCursorClient(FakeClient):
        def request(self, method, path):
            self.calls.append((method, path))
            if urlparse(path).path == "/portfolio/positions":
                return {"market_positions": [], "cursor": "same"}
            return super().request(method, path)

    client = RepeatedCursorClient()
    snap = rec.fetch_snapshot(client, max_pages=3)
    assert snap["complete"] is False
    assert snap["fetch"]["positions"]["complete"] is False


def test_account_change_during_fetch_is_inconclusive():
    class ChangingTimestampClient(FakeClient):
        def __init__(self):
            super().__init__()
            self.timestamp_reads = 0

        def request(self, method, path):
            if urlparse(path).path == "/exchange/user_data_timestamp":
                self.calls.append((method, path))
                self.timestamp_reads += 1
                return {"last_validated_ts": self.timestamp_reads}
            return super().request(method, path)

    client = ChangingTimestampClient()
    snap = rec.fetch_snapshot(client)
    assert snap["account_snapshot_consistent"] is False
    assert snap["complete"] is False
    assert snap["fetch"]["user_data_timestamp"]["complete"] is False
    report = rec.reconcile_snapshot([], snap)
    assert report["status"] == "INCONCLUSIVE"
    assert rec.exit_code(report) == 2


def _write_db(path: Path, rows):
    conn = dbmod.connect(path)
    for row in rows:
        conn.execute(
            "INSERT INTO signals(id,ticker,strategy_id,side,decision) VALUES(?,?,?,?,?)",
            (row["signal_id"], row["signal_ticker"], row["signal_strategy"],
             row["signal_side"], row["signal_decision"]))
        conn.execute(
            "INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,strategy_id,"
            "status,kalshi_order_id,source) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (row["id"], row["signal_id"], row["client_order_id"], row["ticker"], row["side"],
             row["contracts"], row["strategy_id"], row["status"], row["kalshi_order_id"],
             row["source"]))
    conn.commit()
    conn.close()


def test_reconcile_account_opens_db_readonly_and_hash_is_unchanged(tmp_path):
    path = tmp_path / "audit.db"
    _write_db(path, [local_trade()])
    before = rec.sha256_file(path)
    client = FakeClient(
        order_pages={"executed": [[remote_order()]]},
        fill_pages={"oid-1": [[remote_fill()]]},
        position_pages=[[remote_position()]],
    )
    report = rec.reconcile_account(client, path)
    assert report["status"] == "COMPLETE"
    assert report["db"]["unchanged"] is True
    assert report["db"]["sha256_before"] == before == rec.sha256_file(path)
    assert report["db_writes"] == 0


def test_missing_db_is_not_created(tmp_path):
    path = tmp_path / "missing.db"
    with pytest.raises(FileNotFoundError):
        rec.reconcile_account(FakeClient(), path)
    assert not path.exists()


def test_load_local_trades_is_select_only(tmp_path):
    path = tmp_path / "select.db"
    _write_db(path, [local_trade()])
    conn = rec.connect_readonly(path)
    try:
        assert len(rec.load_local_trades(conn)) == 1
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM trades")
    finally:
        conn.close()


def test_cli_missing_secrets_is_nonzero_and_does_not_construct_client(tmp_path):
    out = tmp_path / "missing.json"
    called = False

    def factory(**_kwargs):
        nonlocal called
        called = True
        raise AssertionError("must not be called")

    result = cli.main(["--out", str(out)], environ={}, client_factory=factory)
    assert result == 2
    assert called is False
    report = json.loads(out.read_text())
    assert report["status"] == "INCONCLUSIVE"
    assert report["findings"][0]["code"] == "SECRETS_ABSENT"


def test_cli_complete_uses_existing_secret_env_without_serializing_it(tmp_path):
    db_path = tmp_path / "cli.db"
    out = tmp_path / "complete.json"
    _write_db(db_path, [local_trade()])
    client = FakeClient(
        order_pages={"executed": [[remote_order()]]},
        fill_pages={"oid-1": [[remote_fill()]]},
        position_pages=[[remote_position()]],
    )
    seen = {}

    def factory(**kwargs):
        seen.update(kwargs)
        return client

    env = {"KALSHI_KEY_ID": "synthetic-key-id", "KALSHI_PRIVATE_KEY": "synthetic-private-key"}
    result = cli.main(["--db", str(db_path), "--out", str(out)],
                      environ=env, client_factory=factory)
    assert result == 0
    assert seen == {"key_id": "synthetic-key-id", "private_key_pem": "synthetic-private-key"}
    serialized = out.read_text()
    assert json.loads(serialized)["status"] == "COMPLETE"
    assert "synthetic-key-id" not in serialized
    assert "synthetic-private-key" not in serialized
    assert all(method == "GET" for method, _path in client.calls)


def test_cli_critical_mismatch_returns_one(tmp_path):
    db_path = tmp_path / "critical.db"
    out = tmp_path / "critical.json"
    _write_db(db_path, [local_trade()])
    result = cli.main(
        ["--db", str(db_path), "--out", str(out)],
        environ={"KALSHI_KEY_ID": "synthetic", "KALSHI_PRIVATE_KEY": "synthetic"},
        client_factory=lambda **_kwargs: FakeClient(),
    )
    assert result == 1
    assert json.loads(out.read_text())["status"] == "CRITICAL"


def test_cli_exception_text_and_credentials_are_not_written(tmp_path):
    out = tmp_path / "error.json"
    secret = "do-not-echo-this-private-key"

    def factory(**_kwargs):
        raise RuntimeError(secret)

    result = cli.main(
        ["--out", str(out)],
        environ={"KALSHI_KEY_ID": "synthetic-key", "KALSHI_PRIVATE_KEY": secret},
        client_factory=factory,
    )
    assert result == 2
    serialized = out.read_text()
    assert secret not in serialized
    assert "synthetic-key" not in serialized
    report = json.loads(serialized)
    assert report["status"] == "INCONCLUSIVE"
    assert report["findings"][0]["error"]["type"] == "RuntimeError"
    assert "message" not in report["findings"][0]["error"]
