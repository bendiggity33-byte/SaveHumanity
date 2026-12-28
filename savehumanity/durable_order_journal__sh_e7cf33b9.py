"""Durable, fail-closed order-intent journaling for Kalshi DEMO clients.

This module is deliberately independent of the canonical pipeline.  It gives
an integrator a small wrapper around an existing demo client:

* an order intent is appended and fsynced BEFORE the wrapped order call;
* a client_order_id is mandatory and bound to the complete order fingerprint;
* a retry with the same fingerprint returns the recorded response without a
  second exchange call;
* a crash after an exchange call but before its response is journalled leaves
  an unresolved intent, and every later retry is refused until a human
  reconciles the exchange state;
* the JSONL chain is verified before every append and by the read-only audit.

The CLI only verifies/audits local files.  It never constructs a network
client, reads credentials, or places an order.  The wrapper reuses the
canonical exact demo-base-URL validator; it does not weaken it.

Session: arena/e7cf33b9-savehumanity (issue #278).  Kalshi DEMO only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

from .kalshi_client import _assert_demo_base_url
from .ledger import GENESIS, _entry_hash, verify_chain

JOURNAL_VERSION = 1
CLIENT_ORDER_ID_RE = re.compile(r"^[A-Za-z0-9_\-:+=/]{1,64}$")
ORDER_FIELDS = frozenset({
    "ticker", "action", "side", "count", "yes_price_cents",
    "yes_price_dollars", "price_ranges", "time_in_force", "client_order_id",
})
SENSITIVE_KEY_PARTS = (
    "private_key", "key_id", "access_key", "api_key", "token",
    "secret", "password", "signature", "credential", "pem",
)
OPEN_TRADE_STATUSES = frozenset({
    "pending", "accepted", "open", "resting", "matched", "executed",
    "filled", "placed", "placed_local",
})


class JournalError(Exception):
    """A durable-journal or order-safety invariant failed."""


def _json_text(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def sha256_value(value: Any) -> str:
    return hashlib.sha256(_json_text(value).encode("utf-8")).hexdigest()


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _fsync_directory(path: Path) -> None:
    """Best-effort directory fsync; some platforms/filesystems do not support it."""
    try:
        fd = os.open(path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except (OSError, AttributeError):
        pass


@contextmanager
def _file_lock(path: Path):
    """Inter-process lock without leaving a lock file in the repository."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as lock:
        if os.name == "nt":  # pragma: no cover - exercised on Windows only
            import msvcrt
            lock.seek(0, os.SEEK_END)
            if lock.tell() == 0:
                lock.write(b"\0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":  # pragma: no cover
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _verify_records(records: list[dict]) -> dict:
    previous = GENESIS
    for index, record in enumerate(records, start=1):
        try:
            if record.get("seq") != index:
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"expected seq {index}"}
            if record.get("prev_hash") != previous:
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"prev_hash mismatch at seq {index}"}
            if not isinstance(record.get("payload"), str):
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"payload is not JSON text at seq {index}"}
            if not isinstance(record.get("kind"), str) or not record["kind"]:
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"kind is not a non-empty string at seq {index}"}
            try:
                payload_object = json.loads(record["payload"])
            except json.JSONDecodeError:
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"payload is not valid JSON at seq {index}"}
            if not isinstance(payload_object, dict):
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"payload is not a JSON object at seq {index}"}
            ts = float(record["ts"])
            expected = _entry_hash(previous, ts, str(record["kind"]), record["payload"])
            if expected != record.get("entry_hash"):
                return {"ok": False, "entries": len(records), "first_bad_seq": index,
                        "reason": f"entry_hash mismatch at seq {index}"}
            previous = record["entry_hash"]
        except (KeyError, TypeError, ValueError) as exc:
            return {"ok": False, "entries": len(records), "first_bad_seq": index,
                    "reason": f"invalid record at seq {index}: {exc}"}
    return {"ok": True, "entries": len(records), "first_bad_seq": None,
            "head_hash": previous, "reason": ""}


class OrderJournal:
    """A small hash-chained JSONL journal with durable append semantics."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        # Keep construction/verification read-only.  The parent directory is
        # created only when an intent or response is actually appended.
        # Keep the lock outside the checkout so generated locks never enter the
        # file registry or get committed as evidence.
        lock_name = hashlib.sha256(str(self.path.resolve()).encode()).hexdigest()[:20]
        self.lock_path = Path(tempfile.gettempdir()) / f"savehumanity-journal-{lock_name}.lock"

    def _read_unlocked(self) -> list[dict]:
        if not self.path.exists():
            return []
        records: list[dict] = []
        with self.path.open("r", encoding="utf-8") as fh:
            for line_number, line in enumerate(fh, start=1):
                if not line.strip():
                    raise JournalError(f"blank JSONL record at line {line_number}")
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise JournalError(f"invalid JSONL at line {line_number}: {exc}") from exc
                if not isinstance(record, dict):
                    raise JournalError(f"non-object JSONL record at line {line_number}")
                records.append(record)
        return records

    def snapshot(self) -> tuple[list[dict], dict]:
        """Return records and their verification from one locked snapshot."""
        try:
            with _file_lock(self.lock_path):
                records = self._read_unlocked()
                result = _verify_records(records)
                result.update({
                    "exists": self.path.exists(),
                    "path": self.path.as_posix(),
                    # Hash while still holding the lock so the digest describes
                    # the same bytes that were verified above.
                    "sha256": sha256_file(self.path),
                })
                return records, result
        except (JournalError, OSError) as exc:
            return [], {"ok": False, "entries": 0, "first_bad_seq": None,
                        "reason": str(exc), "exists": self.path.exists(),
                        "path": self.path.as_posix(), "sha256": ""}

    def verify(self) -> dict:
        return self.snapshot()[1]

    def records(self, kind: str | None = None) -> list[dict]:
        records, result = self.snapshot()
        if not result["ok"]:
            raise JournalError(result["reason"])
        return [r for r in records if kind is None or r.get("kind") == kind]

    def append(self, kind: str, payload: dict, *, ts: float | None = None) -> dict:
        if not isinstance(kind, str) or not kind.strip():
            raise JournalError("journal kind must be a non-empty string")
        if not isinstance(payload, dict):
            raise JournalError("journal payload must be an object")
        _assert_no_sensitive_value(payload, context=f"journal {kind}")
        with _file_lock(self.lock_path):
            records = self._read_unlocked()
            verification = _verify_records(records)
            if not verification["ok"]:
                raise JournalError(f"refusing to append to broken journal: {verification['reason']}")
            timestamp = time.time() if ts is None else float(ts)
            payload_text = _json_text(payload)
            previous = records[-1]["entry_hash"] if records else GENESIS
            entry_hash = _entry_hash(previous, timestamp, kind, payload_text)
            record = {
                "seq": len(records) + 1,
                "ts": timestamp,
                "kind": kind,
                "payload": payload_text,
                "prev_hash": previous,
                "entry_hash": entry_hash,
                "journal_version": JOURNAL_VERSION,
            }
            line = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
            self.path.parent.mkdir(parents=True, exist_ok=True)
            # O_APPEND plus one write gives each intent a single durable record;
            # a partial/corrupt line is detected by verify and blocks later use.
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                written = os.write(fd, line)
                if written != len(line):
                    raise JournalError(f"short journal write: {written}/{len(line)} bytes")
                os.fsync(fd)
            finally:
                os.close(fd)
            _fsync_directory(self.path.parent)
            return record

    def head(self) -> dict:
        records = self.records()
        return records[-1] if records else {"seq": 0, "entry_hash": GENESIS}


def _payload(record: dict) -> dict:
    try:
        value = json.loads(record.get("payload", "{}"))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def _assert_no_sensitive_value(value: Any, *, context: str) -> None:
    """Reject credentials before they can enter a committed journal artifact."""
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).lower()
            if normalized == "key" or any(part in normalized for part in SENSITIVE_KEY_PARTS):
                raise JournalError(f"sensitive field is not allowed in {context}")
            _assert_no_sensitive_value(child, context=context)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _assert_no_sensitive_value(child, context=context)
    elif isinstance(value, str) and (
        "-----BEGIN" in value or "KALSHI_PRIVATE_KEY" in value
        or "KALSHI-ACCESS-SIGNATURE" in value
    ):
        raise JournalError(f"credential material is not allowed in {context}")


def _safe_error(exc: BaseException) -> dict:
    # Do not persist arbitrary exception text: HTTP errors can echo request
    # headers or credentials.  Type/status are sufficient for audit routing.
    return {
        "error_type": type(exc).__name__,
        "status": getattr(exc, "status", None),
        "message": "redacted to prevent credential disclosure",
    }


class JournalledDemoClient:
    """Wrap a KalshiClient with durable intent and idempotent order semantics.

    Only ``place_order`` is wrapped for writes.  Other client attributes are
    delegated for read-only research; direct non-GET ``request`` calls are
    refused so callers cannot bypass the journal by using the wrapper as a
    general HTTP client.
    """

    def __init__(self, client, journal: OrderJournal):
        if not hasattr(client, "place_order"):
            raise JournalError("wrapped client must provide place_order")
        self.client = client
        self.journal = journal
        # Validate at wrapper construction, before any order or network call.
        _assert_demo_base_url(getattr(client, "base_url", None))

    @property
    def base_url(self) -> str:
        return self.client.base_url

    def __getattr__(self, name: str):
        return getattr(self.client, name)

    def request(self, method: str, path: str, body: dict | None = None, signed: bool = True) -> dict:
        if str(method).upper() != "GET":
            raise JournalError("direct non-GET requests are disabled; use place_order")
        return self.client.request(method, path, body=body, signed=signed)

    @staticmethod
    def _validate_client_order_id(client_order_id: Any) -> str:
        if not isinstance(client_order_id, str) or not CLIENT_ORDER_ID_RE.fullmatch(client_order_id):
            raise JournalError("client_order_id must be 1-64 documented safe characters")
        return client_order_id

    def _existing(self, client_order_id: str) -> tuple[dict | None, dict | None, dict | None]:
        intents = []
        responses = []
        errors = []
        for record in self.journal.records():
            payload = _payload(record)
            if payload.get("client_order_id") != client_order_id:
                continue
            if record.get("kind") == "order_intent":
                intents.append(record)
            elif record.get("kind") == "order_response":
                responses.append(record)
            elif record.get("kind") == "order_error":
                errors.append(record)
        if len(intents) > 1 or len(responses) > 1 or len(errors) > 1:
            raise JournalError(f"duplicate journal outcomes for client_order_id {client_order_id}")
        if responses and errors:
            raise JournalError(f"conflicting journal outcomes for client_order_id {client_order_id}")
        intent = intents[0] if intents else None
        response = responses[0] if responses else None
        error = errors[0] if errors else None
        if intent is not None:
            expected = _payload(intent).get("fingerprint")
            for outcome in (response, error):
                if outcome is not None and _payload(outcome).get("fingerprint") != expected:
                    raise JournalError("journal outcome fingerprint does not match its intent")
        elif response is not None or error is not None:
            raise JournalError("journal outcome has no matching order intent")
        if response is not None:
            payload = _payload(response)
            if payload.get("response_sha256") != sha256_value(payload.get("response")):
                raise JournalError("journal response hash does not match its response")
        return intent, response, error

    def place_order(self, **order: Any) -> Any:
        client_order_id = self._validate_client_order_id(order.get("client_order_id"))
        order = dict(order)
        order["client_order_id"] = client_order_id
        unknown = set(order) - ORDER_FIELDS
        if unknown:
            raise JournalError(f"unsupported order fields: {sorted(unknown)}")
        _assert_no_sensitive_value(order, context="order")
        # Revalidate at the actual order boundary, including callers that mutate
        # the wrapped client's base_url after construction.
        _assert_demo_base_url(getattr(self.client, "base_url", None))
        fingerprint = sha256_value(order)
        intent, response, error = self._existing(client_order_id)
        if intent is not None:
            old = _payload(intent)
            if old.get("fingerprint") != fingerprint:
                raise JournalError("client_order_id already bound to a different order fingerprint")
            if response is not None:
                # Idempotent replay: no second exchange request.
                return _payload(response).get("response")
            if error is not None:
                raise JournalError(f"previous order attempt failed; reconcile before retry: {_payload(error)}")
            raise JournalError("unresolved order intent; reconcile exchange state before retry")

        intent_payload = {
            "client_order_id": client_order_id,
            "fingerprint": fingerprint,
            "order": order,
        }
        # This append+fsync is the safety boundary.  If it fails, no order call
        # is made.  If the process dies after it, the intent remains durable.
        self.journal.append("order_intent", intent_payload)
        try:
            # A read-only authentication/balance check is mandatory before the
            # first order attempt.  It never sends order data and its balance
            # is deliberately not copied into the journal.
            auth_check = getattr(self.client, "auth_check", None)
            if not callable(auth_check):
                raise JournalError("wrapped client has no read-only auth_check")
            auth = auth_check()
            if not isinstance(auth, dict) or auth.get("authenticated") is not True:
                raise JournalError("read-only Kalshi authentication check failed")
            result = self.client.place_order(**order)
            _assert_no_sensitive_value(result, context="order response")
        except BaseException as exc:
            error_payload = {
                "client_order_id": client_order_id,
                "fingerprint": fingerprint,
                **_safe_error(exc),
            }
            self.journal.append("order_error", error_payload)
            raise
        response_payload = {
            "client_order_id": client_order_id,
            "fingerprint": fingerprint,
            "response": result,
            "response_sha256": sha256_value(result),
        }
        self.journal.append("order_response", response_payload)
        return result


def _readonly_connection(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path).resolve()
    uri = f"file:{quote(path.as_posix(), safe='/')}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def audit_order_journal(journal: OrderJournal, db_path: str | Path) -> dict:
    """Read-only comparison of local trades, DB ledger, and order journal."""
    result: dict[str, Any] = {
        "status": "ERROR",
        "journal": None,
        "db_path": str(db_path),
        "db_sha256": sha256_file(db_path),
        "db_ledger": None,
        "trades": 0,
        "journal_intents": 0,
        "journal_responses": 0,
        "journal_errors": 0,
        "journal_client_ids": [],
        "db_client_order_ids": [],
        "open_tickers": [],
        "unresolved_intents": [],
        "unrecorded_intents": [],
        "db_without_intent": [],
        "open_unjournaled": [],
        "duplicate_journal_client_ids": [],
        "orphan_outcomes": [],
        "outcome_fingerprint_mismatches": [],
        "invalid_outcomes": [],
        "conflicting_outcomes": [],
        "errors": [],
    }
    records, journal_verification = journal.snapshot()
    result["journal"] = journal_verification
    if not journal_verification.get("ok"):
        result["errors"].append(journal_verification.get("reason", "journal verification failed"))
        return result
    intents = [r for r in records if r.get("kind") == "order_intent"]
    responses = [r for r in records if r.get("kind") == "order_response"]
    errors = [r for r in records if r.get("kind") == "order_error"]
    result["journal_intents"] = len(intents)
    result["journal_responses"] = len(responses)
    result["journal_errors"] = len(errors)

    intent_by_cid: dict[str, list[dict]] = {}
    for record in intents:
        cid = _payload(record).get("client_order_id")
        if isinstance(cid, str):
            intent_by_cid.setdefault(cid, []).append(record)
    result["duplicate_journal_client_ids"] = sorted(
        cid for cid, rows in intent_by_cid.items() if len(rows) > 1)
    result["journal_client_ids"] = sorted(intent_by_cid)

    outcome_by_cid: dict[str, list[dict]] = {}
    for record in responses + errors:
        cid = _payload(record).get("client_order_id")
        if isinstance(cid, str):
            outcome_by_cid.setdefault(cid, []).append(record)
    for cid, outcomes in outcome_by_cid.items():
        matching_intents = intent_by_cid.get(cid, [])
        if not matching_intents:
            result["orphan_outcomes"].append({"client_order_id": cid,
                                               "seq": [r.get("seq") for r in outcomes]})
        if len({r.get("kind") for r in outcomes}) > 1:
            result["conflicting_outcomes"].append({"client_order_id": cid})
        expected = _payload(matching_intents[0]).get("fingerprint") if len(matching_intents) == 1 else None
        for record in outcomes:
            payload = _payload(record)
            if expected is not None and payload.get("fingerprint") != expected:
                result["outcome_fingerprint_mismatches"].append({
                    "client_order_id": cid, "seq": record.get("seq")})
            if record.get("kind") == "order_response":
                if payload.get("response_sha256") != sha256_value(payload.get("response")):
                    result["invalid_outcomes"].append({"client_order_id": cid, "seq": record.get("seq")})

    outcome_cids = set(outcome_by_cid)
    for record in intents:
        payload = _payload(record)
        cid = payload.get("client_order_id")
        if cid not in outcome_cids:
            result["unresolved_intents"].append({
                "client_order_id": cid, "seq": record.get("seq"),
                "fingerprint": payload.get("fingerprint"),
            })

    try:
        conn = _readonly_connection(db_path)
        try:
            # Keep ledger verification and trade comparison on one SQLite
            # read snapshot while the connection remains open.
            conn.execute("BEGIN")
            result["db_ledger"] = verify_chain(conn)
            trades = [dict(r) for r in conn.execute(
                "SELECT id,client_order_id,kalshi_order_id,ticker,status,source FROM trades ORDER BY id")]
        finally:
            conn.close()
    except (sqlite3.Error, OSError) as exc:
        result["errors"].append(f"DB read: {type(exc).__name__}: {exc}")
        return result

    result["trades"] = len(trades)
    db_cids = {t.get("client_order_id") for t in trades if t.get("client_order_id")}
    result["db_client_order_ids"] = sorted(db_cids)
    result["open_tickers"] = sorted({
        t.get("ticker") for t in trades
        if str(t.get("status") or "").lower() in OPEN_TRADE_STATUSES and t.get("ticker")
    })
    for cid, rows in intent_by_cid.items():
        if cid not in db_cids:
            result["unrecorded_intents"].append({
                "client_order_id": cid, "intent_seqs": [r.get("seq") for r in rows],
            })
    for trade in trades:
        cid = trade.get("client_order_id")
        if not cid or cid not in intent_by_cid:
            item = {
                "trade_id": trade.get("id"), "client_order_id": cid,
                "ticker": trade.get("ticker"), "status": trade.get("status"),
            }
            result["db_without_intent"].append(item)
            if str(trade.get("status") or "").lower() in OPEN_TRADE_STATUSES:
                result["open_unjournaled"].append(item)

    if not result["journal"].get("ok") or not (result["db_ledger"] or {}).get("ok"):
        result["status"] = "ERROR"
    elif result["errors"]:
        result["status"] = "ERROR"
    elif any(result[key] for key in (
        "unresolved_intents", "unrecorded_intents", "db_without_intent",
        "open_unjournaled", "duplicate_journal_client_ids", "orphan_outcomes",
        "outcome_fingerprint_mismatches", "invalid_outcomes", "conflicting_outcomes",
    )):
        result["status"] = "BLOCK_PENDING_MIGRATION"
    else:
        result["status"] = "OK"
    return result


def pretrade_decision(journal: OrderJournal, db_path: str | Path, *,
                      client_order_id: str, ticker: str,
                      exchange_reconciliation: dict | None = None) -> dict:
    """Return ALLOW only after local checks and an explicit DEMO reconciliation.

    The attestation must come from a fresh GET-only exchange reconciliation and
    contain ``ok=True``, ``mode="demo"``, ``orders_checked=True``, and a
    ``reconciled_at`` timestamp.  This function cannot perform that network
    reconciliation itself, so its default is fail-closed.
    """
    audit = audit_order_journal(journal, db_path)
    if audit["status"] != "OK":
        return {"decision": "BLOCK", "reason": f"journal audit {audit['status']}", "audit": audit}
    try:
        JournalledDemoClient._validate_client_order_id(client_order_id)
    except JournalError as exc:
        return {"decision": "BLOCK", "reason": str(exc), "audit": audit}
    if not isinstance(exchange_reconciliation, dict) or not (
        exchange_reconciliation.get("ok") is True
        and exchange_reconciliation.get("mode") == "demo"
        and exchange_reconciliation.get("orders_checked") is True
        and exchange_reconciliation.get("reconciled_at")
    ):
        return {"decision": "BLOCK",
                "reason": "fresh DEMO exchange reconciliation attestation required",
                "audit": audit}
    # Use the same audited snapshot for all subsequent decisions; do not
    # re-read a changing journal/DB and accidentally approve a stale view.
    if client_order_id in set(audit["journal_client_ids"]):
        return {"decision": "BLOCK", "reason": "client_order_id already journalled", "audit": audit}
    same_id = client_order_id in set(audit["db_client_order_ids"])
    duplicate = ticker in set(audit["open_tickers"])
    if same_id or duplicate:
        return {"decision": "BLOCK", "reason": "duplicate client id or open ticker exposure", "audit": audit}
    return {"decision": "ALLOW",
            "reason": "clean local journal and explicit DEMO reconciliation attestation",
            "audit": audit}


def _atomic_write_json(path: str | Path, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=target.name + ".", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(value, fh, indent=2, sort_keys=True, default=str)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temporary, target)
        _fsync_directory(target.parent)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def write_checkpoint(path: str | Path, audit: dict, *, metadata: dict | None = None) -> dict:
    checkpoint = {
        "checkpoint_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metadata": metadata or {},
        "audit": audit,
    }
    _assert_no_sensitive_value(checkpoint, context="checkpoint")
    _atomic_write_json(path, checkpoint)
    return checkpoint


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify", help="verify a JSONL order journal")
    verify.add_argument("--journal", required=True)
    audit = sub.add_parser("audit", help="read-only DB + journal audit")
    audit.add_argument("--journal", required=True)
    audit.add_argument("--db", default="data/savehumanity.db")
    audit.add_argument("--output", help="optional JSON checkpoint path")
    audit.add_argument("--require-clean", action="store_true",
                       help="return exit 2 unless audit status is OK")
    args = parser.parse_args(list(argv) if argv is not None else None)
    journal = OrderJournal(args.journal)
    if args.command == "verify":
        result = journal.verify()
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("ok") else 2
    result = audit_order_journal(journal, args.db)
    if args.output:
        write_checkpoint(args.output, result, metadata={"branch": "arena/e7cf33b9-savehumanity"})
    print(json.dumps(result, indent=2, sort_keys=True, default=str))
    if args.require_clean and result.get("status") != "OK":
        return 2
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI smoke tested separately
    raise SystemExit(main())
