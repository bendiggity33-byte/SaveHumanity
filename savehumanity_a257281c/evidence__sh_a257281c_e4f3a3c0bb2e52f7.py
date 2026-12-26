"""Offline evidence normalization and trade-integrity auditing.

This module is intentionally independent of the canonical execution package.
It reads existing JSONL/SQLite evidence, never writes to a database, and never
places an order.  Its main safety rule is that a settlement is not realized
performance unless the record is non-synthetic, demo-only, settled, and backed
by a verified order id.
"""
from __future__ import annotations

from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Any, Iterable, Mapping
from urllib.parse import quote

from .statistics__sh_a257281c_b475efaa8d69d0c6 import (
    finite_float, pearson, wilson_interval,
)


SCHEMA_VERSION = "1.0.0"
TRADE_DECISIONS = {"TRADE", "BET", "BUY", "PLACED"}
SETTLED_STATUSES = {"SETTLED", "CLOSED", "RESOLVED"}
SUCCESSFUL_ORDER_STATUSES = {
    "SENT", "SUBMITTED", "ACCEPTED", "FILLED", "PARTIALLY_FILLED",
    "PARTIAL_FILL", "OPEN", "RESTING", "RECORDED_ORDER_ID",
}
UNSUCCESSFUL_ORDER_STATUSES = {
    "DRY_RUN", "PAPER", "SIMULATED", "FAILED", "FAILED_LOGGED", "REJECTED",
    "CANCELLED", "CANCELED", "EXPIRED", "DUPLICATE_PREVENTED", "INVALID",
}
SYNTHETIC_RE = re.compile(
    r"(?<![A-Z0-9])(?:SYN|SYNTH|SYNTHETIC|SEED|FIXTURE|MOCK)(?![A-Z0-9])",
    re.IGNORECASE,
)
# Narrative fields often explain that synthetic data is *not* being used, or
# describe the rule that synthetic seed data fails a gate.  They are useful for
# a human report but are not reliable labels for the record being audited.
_NARRATIVE_KEYS = {
    "reasoning", "detail", "entry_reasoning", "entry_reason", "exit_reasoning",
    "exit_reason", "exit_reasoning_planned", "decision_reasoning", "decision_reason",
    "gate_summary", "notes", "note", "description",
}


def _json_default(value: Any) -> Any:
    if isinstance(value, (datetime,)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    return str(value)


def _explicit_true(value: Any) -> bool:
    """Parse JSON boolean-like values without truthiness surprises."""
    if value is True:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1"}
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value == 1
    return False


def read_jsonl(path: str | Path) -> tuple[list[dict], list[dict]]:
    """Read JSON objects from JSONL, returning non-fatal parse errors.

    A JSON array is accepted as a convenience for small fixture files.  The
    error payload contains only the line number and parser message, never the
    raw input (which could contain credentials in another project).
    """
    source = Path(path)
    records: list[dict] = []
    errors: list[dict] = []
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as exc:
        return records, [{"source": str(source), "error": f"read failed: {exc}"}]
    if text.lstrip().startswith("["):
        try:
            value = json.loads(text)
            if isinstance(value, list):
                for index, item in enumerate(value):
                    if isinstance(item, dict):
                        records.append(item)
                    else:
                        errors.append({"source": str(source), "line": index + 1,
                                       "error": "array item is not an object"})
            else:
                errors.append({"source": str(source), "error": "top-level JSON value is not an array"})
            return records, errors
        except json.JSONDecodeError as exc:
            return records, [{"source": str(source), "error": f"JSON array parse failed: {exc.msg}"}]
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append({"source": str(source), "line": line_number,
                           "error": f"invalid JSON: {exc.msg}"})
            continue
        if isinstance(value, dict):
            records.append(value)
        else:
            errors.append({"source": str(source), "line": line_number,
                           "error": "JSONL row is not an object"})
    return records, errors


def file_metadata(path: str | Path) -> dict:
    """Return size and SHA-256 without loading a large file into memory."""
    source = Path(path)
    digest = hashlib.sha256()
    size = 0
    try:
        with source.open("rb") as handle:
            while True:
                block = handle.read(1024 * 1024)
                if not block:
                    break
                size += len(block)
                digest.update(block)
        return {"path": str(source), "bytes": size, "sha256": digest.hexdigest()}
    except OSError as exc:
        return {"path": str(source), "error": str(exc)}


@contextmanager
def readonly_sqlite(path: str | Path):
    """Open SQLite with ``mode=ro``; no journal or schema mutation is possible."""
    source = Path(path).resolve()
    uri = "file:" + quote(str(source), safe="/") + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def _table_exists(connection: sqlite3.Connection, table: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone() is not None


def iter_sqlite_table(path: str | Path, table: str, *, where: str = "",
                      params: Iterable[Any] = ()) -> Iterable[dict]:
    """Stream rows from an allowlisted table using a read-only connection."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
        raise ValueError("unsafe SQLite table name")
    sql = f'SELECT * FROM "{table}"'
    if where:
        # ``where`` is reserved for internal callers with constant SQL only.
        if not re.fullmatch(r"[A-Za-z0-9_ .()<>=,'\"?*+-]+", where):
            raise ValueError("unsafe SQLite where clause")
        sql += " WHERE " + where
    sql += " ORDER BY rowid"
    with readonly_sqlite(path) as connection:
        if not _table_exists(connection, table):
            return
        for row in connection.execute(sql, tuple(params)):
            yield dict(row)


def load_sqlite_evidence(path: str | Path) -> dict:
    """Load only the small trade/signal/gate tables, read-only."""
    result: dict[str, Any] = {"trades": [], "signals": [], "gates": [], "errors": []}
    try:
        with readonly_sqlite(path) as connection:
            for table, key in (("trades", "trades"), ("signals", "signals"),
                               ("validation_gates", "gates")):
                if not _table_exists(connection, table):
                    result["errors"].append({"source": str(path), "error": f"missing table {table}"})
                    continue
                result[key] = [dict(row) for row in connection.execute(f'SELECT * FROM "{table}" ORDER BY rowid')]
    except (OSError, sqlite3.Error) as exc:
        result["errors"].append({"source": str(path), "error": str(exc)})
    return result


def _kind(row: Mapping[str, Any]) -> str:
    return str(row.get("type") or row.get("kind") or row.get("event_kind") or "").upper()


def _payload(row: Mapping[str, Any]) -> dict:
    payload = row.get("payload")
    return dict(payload) if isinstance(payload, Mapping) else dict(row)


def _identifier(payload: Mapping[str, Any], sequence: int = 0) -> str:
    # Tickers and game labels are not unique join keys: the same market can be
    # quoted in multiple games/snapshots.  Only explicit pick/order IDs join
    # ledger events; otherwise retain a row-unique key instead of overwriting.
    for key in ("pick_id", "client_order_id"):
        value = payload.get(key)
        if value is not None and str(value):
            return str(value)
    label = payload.get("ticker") or payload.get("market_ticker") or payload.get("game_id") or "record"
    return f"__row_{sequence}:{label}"


def index_ledger(records: Iterable[Mapping[str, Any]]) -> dict:
    """Index the common hash-chain JSONL event types without changing them."""
    index: dict[str, Any] = {
        "picks": {}, "evaluations": {}, "evaluation_list": [],
        "orders": defaultdict(list), "settlements": {}, "direct_trades": [],
        "direct_evaluations": [], "records": [],
    }
    for sequence, row in enumerate(records, 1):
        if not isinstance(row, Mapping):
            continue
        kind = _kind(row)
        payload = _payload(row)
        payload["_ledger_sequence"] = sequence
        payload["_ledger_kind"] = kind
        index["records"].append(payload)
        if kind == "PICK_PUBLISHED":
            key = _identifier(payload, sequence)
            if key:
                index["picks"][key] = payload
        elif kind == "EVALUATION":
            index["evaluation_list"].append(payload)
            key = _identifier(payload, sequence)
            if key:
                index["evaluations"][key] = payload
            if payload.get("pick_id"):
                index["evaluations"][str(payload["pick_id"])] = payload
            if payload.get("client_order_id"):
                index["evaluations"][str(payload["client_order_id"])] = payload
        elif kind == "ORDER_ATTEMPT":
            coid = payload.get("client_order_id") or (payload.get("body") or {}).get("client_order_id")
            if coid:
                index["orders"][str(coid)].append(payload)
            elif payload.get("pick_id"):
                index["orders"][str(payload["pick_id"])].append(payload)
        elif kind == "PICK_SETTLED":
            if payload.get("pick_id"):
                index["settlements"][str(payload["pick_id"])] = payload
        elif kind in {"EVALUATION", "MATCHUP_EVALUATION"} or (
                not kind and "gates" in payload and ("model_prob" in payload or "final_prob" in payload)):
            index["direct_evaluations"].append(payload)
        elif kind in {"TRADE", "DB_TRADE", "TRADE_RECORD"} or (
                "contracts" in payload and kind not in {
                    "PICK_PUBLISHED", "EVALUATION", "ORDER_ATTEMPT", "PICK_SETTLED",
                    "STRATEGY_PREREGISTERED", "DATA_FETCH", "AUTH_CHECK", "FINDING",
                }):
            index["direct_trades"].append(payload)
    return index


def _lookup(mapping: Mapping[str, Any], record: Mapping[str, Any]) -> dict | None:
    for key in ("pick_id", "client_order_id"):
        value = record.get(key)
        if value is not None and str(value) in mapping:
            return mapping[str(value)]
    return None


def _merge_missing(base: dict, extra: Mapping[str, Any]) -> dict:
    """Fill missing fields while retaining the primary record's values."""
    for key, value in extra.items():
        if key.startswith("_"):
            continue
        if key not in base or base[key] is None or base[key] == "":
            base[key] = value
    return base


def _safe_order_attempt(attempt: Mapping[str, Any]) -> dict:
    response = attempt.get("response") or attempt.get("order_result") or attempt.get("order") or {}
    if not isinstance(response, Mapping):
        response = {}
    body = attempt.get("body") if isinstance(attempt.get("body"), Mapping) else {}
    return {
        "status": str(attempt.get("status") or attempt.get("order_status") or "UNKNOWN").upper(),
        "client_order_id": attempt.get("client_order_id") or body.get("client_order_id"),
        "ticker": attempt.get("ticker") or body.get("ticker"),
        "order_id": response.get("order_id") or response.get("id") or attempt.get("order_id"),
        "dry_run": _explicit_true(response.get("dry_run")) or _explicit_true(attempt.get("dry_run")),
        "paper": _explicit_true(response.get("paper")) or _explicit_true(attempt.get("paper")),
        "error": response.get("error") or attempt.get("error"),
        "response_status": response.get("status") or attempt.get("http_status"),
    }


def _safe_settlement(settlement: Mapping[str, Any] | None) -> dict | None:
    if not settlement:
        return None
    pnl = settlement.get("pnl") if isinstance(settlement.get("pnl"), Mapping) else {}
    return {
        "outcome_yes": settlement.get("outcome_yes"),
        "outcome": settlement.get("outcome"),
        "settled_at": settlement.get("settled_at") or settlement.get("ts"),
        "pnl_dollars": settlement.get("pnl_usd") or settlement.get("pnl_dollars") or pnl.get("pnl_dollars"),
        "roi": settlement.get("roi") or pnl.get("roi"),
    }


def _normalise_gates(raw: Any) -> list[dict]:
    if isinstance(raw, Mapping) and isinstance(raw.get("gates"), list):
        raw = raw["gates"]
    if not isinstance(raw, list):
        return []
    output = []
    for gate in raw:
        if not isinstance(gate, Mapping):
            continue
        status = str(gate.get("status") or "").upper()
        passed_value = gate.get("passed", gate.get("pass"))
        if passed_value is None and status:
            passed_value = status == "PASS"
        passed = _explicit_true(passed_value)
        if isinstance(passed_value, str) and passed_value.strip().upper() in {"PASS", "PASSED"}:
            passed = True
        if status in {"FAIL", "FAILED", "NA"}:
            passed = False
        output.append({
            "name": str(gate.get("gate_name") or gate.get("name") or gate.get("gate") or gate.get("id") or "UNKNOWN"),
            "passed": passed,
            "status": status or ("PASS" if passed else "FAIL"),
            "reasoning": str(gate.get("reasoning") or gate.get("detail") or ""),
        })
    return output


def _parse_gate_summary(text: Any) -> list[dict]:
    if not isinstance(text, str):
        return []
    output = []
    for part in re.split(r";\s*", text):
        match = re.match(r"\s*([A-Za-z0-9_ -]+?)\s*:\s*(PASS|FAIL|NA)\b", part, re.I)
        if match:
            output.append({"name": match.group(1).strip(), "passed": match.group(2).upper() == "PASS",
                           "status": match.group(2).upper(), "reasoning": part.strip()})
    return output


def _first(mapping: Mapping[str, Any], keys: Iterable[str], default: Any = None) -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None and mapping[key] != "":
            return mapping[key]
    return default


def _number(mapping: Mapping[str, Any], keys: Iterable[str]) -> float | None:
    return finite_float(_first(mapping, keys))


def _text(mapping: Mapping[str, Any], keys: Iterable[str], default: str = "") -> str:
    value = _first(mapping, keys, default)
    return str(value) if value is not None else default


def is_synthetic_record(record: Mapping[str, Any]) -> bool:
    """Conservatively identify fixture/synthetic evidence, including nested gates.

    ``demo`` and ``live`` alone are not synthetic markers.  Conversely, a
    record explicitly labelled SYN/SEED/FIXTURE/MOCK is never promoted into
    realized performance merely because it has a settlement or order id.
    """
    if _explicit_true(record.get("synthetic")) or _explicit_true(record.get("is_synthetic")):
        return True
    # Inspect values recursively, but do not follow arbitrary objects or
    # narrative explanations.  Field names are schema, not evidence: a False
    # ``synthetic`` field must not become a positive marker merely because its
    # key contains the word "synthetic".
    def has_marker(text: str) -> bool:
        for match in SYNTHETIC_RE.finditer(text):
            prefix = text[:match.start()].upper()
            # Do not interpret "non-synthetic", "non_synthetic", or
            # "not synthetic" as a positive fixture label.
            if re.search(r"(?:^|[^A-Z0-9])(?:NON|NOT)[\s_\-]*$", prefix):
                continue
            return True
        return False

    def visit(value: Any) -> bool:
        if isinstance(value, Mapping):
            for key, child in value.items():
                normalized_key = str(key).lower()
                if normalized_key in _NARRATIVE_KEYS:
                    continue
                if normalized_key in {"synthetic", "is_synthetic"} and _explicit_true(child):
                    return True
                if visit(child):
                    return True
            return False
        if isinstance(value, (list, tuple, set)):
            return any(visit(v) for v in value)
        if value is None or isinstance(value, bool):
            return False
        return has_marker(str(value))
    return visit(record)


def _demo_status(record: Mapping[str, Any]) -> tuple[str, str]:
    source = _text(record, ("source", "provider", "mode", "retrieved_via")).lower()
    mode = _text(record, ("mode", "status")).lower()
    structured = " ".join(str(record.get(key, "")) for key in
                          ("source", "provider", "mode", "retrieved_via", "environment", "account_type")).lower()
    # Do not let a narrative sentence such as "never use real-money" turn a
    # demo record into a non-demo record.  Only structured fields and explicit
    # booleans participate in the non-demo guard.
    if _explicit_true(record.get("allow_real_money")) or any(
            word in structured for word in ("production", "real_money", "real-money", "mainnet")):
        return "non_demo", "explicit_non_demo_marker"
    if _explicit_true(record.get("demo_simulated")) or any(word in mode for word in ("paper", "fixture", "dry_run")):
        return "paper", "paper_or_simulated_mode"
    if "kalshi_demo" in source or "demo-api" in source or "external-api.demo" in source:
        return "demo", "explicit_demo_source"
    if _explicit_true(record.get("demo_only_confirmed")) or _explicit_true(record.get("demo_only")):
        return "demo", "explicit_demo_gate"
    gate_text = json.dumps(record.get("gates") or record.get("validation_gates") or {},
                           sort_keys=True, default=_json_default).lower()
    gate_text += " " + str(record.get("gate_summary") or "").lower()
    if "live" in mode and "demo-only confirmed" in gate_text:
        return "demo", "recorded_demo_gate_not_live_reconciled"
    if "demo" in source and "simulated" not in source:
        return "demo", "demo_source"
    return "unknown", "demo_not_explicitly_verified"


def _order_id_from_response(response: Any) -> str | None:
    if not isinstance(response, Mapping):
        return None
    for key in ("order_id", "id"):
        value = response.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _order_details(record: Mapping[str, Any]) -> dict:
    attempts = []
    raw_attempts = record.get("order_attempts")
    if isinstance(raw_attempts, list):
        attempts.extend(_safe_order_attempt(a) for a in raw_attempts if isinstance(a, Mapping))
    # Evaluation records often carry the order result directly rather than a
    # separate ORDER_ATTEMPT row.  Treat that as one additional evidence item.
    direct_status = _text(record, ("order_status",), "").upper()
    response = record.get("order_response") or record.get("order_result") or record.get("response")
    if direct_status or isinstance(response, Mapping):
        attempts.append({
            "status": direct_status or "RECORDED_ORDER_ID",
            "client_order_id": record.get("client_order_id"),
            "ticker": record.get("ticker") or record.get("market_ticker"),
            "order_id": _order_id_from_response(response) or record.get("kalshi_order_id"),
            "dry_run": _explicit_true(response.get("dry_run") if isinstance(response, Mapping) else None) or _explicit_true(record.get("dry_run")),
            "paper": _explicit_true(response.get("paper") if isinstance(response, Mapping) else None) or _explicit_true(record.get("paper")),
            "error": record.get("error"),
            "response_status": record.get("http_status"),
        })
    # A DB trade has a verified exchange order id but no separate attempt row.
    db_order_id = record.get("kalshi_order_id")
    if db_order_id and not any(a.get("order_id") == db_order_id for a in attempts):
        attempts.append({
            "status": "RECORDED_ORDER_ID", "client_order_id": record.get("client_order_id"),
            "ticker": record.get("ticker"), "order_id": db_order_id,
            "dry_run": False, "paper": False, "error": None, "response_status": None,
        })
    # De-duplicate identical evidence while retaining distinct attempts.
    unique = []
    seen = set()
    for attempt in attempts:
        marker = json.dumps(attempt, sort_keys=True, default=_json_default)
        if marker not in seen:
            seen.add(marker)
            unique.append(attempt)
    successful = False
    verified_id = None
    for attempt in unique:
        status = str(attempt.get("status") or "").upper()
        response_error = attempt.get("error")
        if status in UNSUCCESSFUL_ORDER_STATUSES or attempt.get("dry_run") or attempt.get("paper") or response_error:
            continue
        if status not in SUCCESSFUL_ORDER_STATUSES:
            continue
        order_id = attempt.get("order_id")
        if order_id and not str(order_id).lower().startswith(("paper-", "dry-", "mock-")):
            successful = True
            verified_id = str(order_id)
            break
        # A submitted status without an id is an attempt, not verified proof.
        if status in {"SENT", "SUBMITTED", "ACCEPTED"}:
            successful = True
    return {"attempts": unique, "successful_attempt": successful,
            "verified_order_id": verified_id,
            "order_verified": bool(successful and verified_id)}


def _gate_fraction(record: Mapping[str, Any], gates: list[dict]) -> float | None:
    value = _number(record, ("gate_pass_fraction", "pass_fraction"))
    if value is not None:
        return value if 0 <= value <= 1 else value / 100.0 if value <= 100 else None
    passed = _number(record, ("gates_passed", "passed_gates"))
    total = _number(record, ("applicable_gates", "total_gates"))
    if passed is None and gates:
        passed = sum(1 for gate in gates if gate["passed"])
    if total is None and gates:
        total = len(gates)
    if passed is None:
        return None
    if total is None:
        total = 10.0
    return passed / total if total else None


def normalize_trade_record(record: Mapping[str, Any]) -> dict:
    """Convert parallel schemas into one audit record with no secret fields."""
    raw = dict(record)
    gates = _normalise_gates(raw.get("gates") or raw.get("validation_gates"))
    if not gates:
        gates = _parse_gate_summary(raw.get("gate_summary"))
    pnl_nested = raw.get("pnl") if isinstance(raw.get("pnl"), Mapping) else {}
    settlement = _safe_settlement(raw.get("settlement")) if isinstance(raw.get("settlement"), Mapping) else None
    pnl = _number(raw, ("pnl_usd", "pnl_dollars", "realized_pnl", "realized_pnl_usd"))
    if pnl is None:
        pnl = finite_float(pnl_nested.get("pnl_dollars"))
    if pnl is None and settlement is not None:
        pnl = finite_float(settlement.get("pnl_dollars"))
    price = _number(raw, ("price_dollars", "price_usd", "market_price", "price", "entry_price", "yes_price"))
    if price is None:
        cents = _number(raw, ("price_cents", "yes_price_cents"))
        price = cents / 100.0 if cents is not None else None
    contracts = _number(raw, ("contracts", "count", "count_fp"))
    units = _number(raw, ("units", "units_planned", "proposed_units"))
    decision = _text(raw, ("decision",), "").upper()
    origin = _text(raw, ("evidence_origin",), "unknown")
    if not decision and origin in {"sqlite_trades", "direct_trade", "ledger_direct_trade"}:
        decision = "TRADE"
    status = _text(raw, ("status",), "").upper()
    if settlement:
        status = "SETTLED"
    outcome = raw.get("outcome_yes", (settlement or {}).get("outcome_yes"))
    outcome_text = _text(raw, ("outcome",), "") or _text(settlement or {}, ("outcome",), "")
    if outcome is None and outcome_text.lower() in {"win", "won", "yes"}:
        outcome = True
    elif outcome is None and outcome_text.lower() in {"loss", "lost", "no"}:
        outcome = False
    order = _order_details(raw)
    synthetic = is_synthetic_record(raw)
    demo_status, demo_basis = _demo_status(raw)
    source = _text(raw, ("source", "provider", "mode", "retrieved_via"), "unknown")
    ticker = _text(raw, ("ticker", "market_ticker", "market_ticker"), "")
    event_label = _text(raw, ("event_label", "event", "title", "game_id"), ticker)
    event_family = _text(raw, ("event_family", "event_type", "category", "league"), "Other") or "Other"
    strategy = _text(raw, ("strategy_id", "strategy", "preregistration"), "unknown")
    coid = _text(raw, ("client_order_id",), "")
    pick_id = _text(raw, ("pick_id",), "")
    if pick_id:
        record_id = pick_id
    elif coid:
        record_id = coid
    elif _first(raw, ("id", "signal_id"), None) is not None:
        record_id = f"{origin}:{ticker}:{_text(raw, ('id', 'signal_id'), '')}"
    else:
        row_sequence = next((raw.get(key) for key in
                             ("_ledger_sequence", "_direct_sequence", "_db_sequence", "_record_sequence")
                             if raw.get(key) is not None), None)
        # A sequence makes repeated ID-less rows distinct; the payload hash is
        # a final safeguard for direct callers that supply no sequence.  Neither
        # a ticker nor a mutable dictionary iteration order is an identifier.
        identity_material = {
            "origin": origin, "ticker": ticker, "coid": coid, "pick": pick_id,
            "placed": _text(raw, ("placed_at", "published_at", "timestamp_utc")),
            "row": row_sequence,
        }
        if row_sequence is None:
            identity_material["payload"] = raw
        record_id = hashlib.sha256(json.dumps(
            identity_material, sort_keys=True, default=_json_default
        ).encode()).hexdigest()[:24]
    entry_reason = _text(raw, ("entry_reasoning", "entry_reason", "decision_reasoning", "reasoning"), "")
    exit_reason = _text(raw, ("exit_reasoning", "exit_reason", "exit_reasoning_planned"), "")
    settled_at = _first(raw, ("settled_at",), None) or (settlement or {}).get("settled_at")
    settled = bool(settlement) or status in SETTLED_STATUSES or settled_at is not None or pnl is not None and status in SETTLED_STATUSES
    # A closed early exit can have no final outcome; final settlements must have
    # an outcome or an explicit verified settlement timestamp.
    outcome_known = outcome is not None or bool(outcome_text)
    settlement_complete = pnl is not None and settled and (outcome_known or settled_at is not None or bool(exit_reason))
    normalized = {
        "record_id": record_id,
        "pick_id": pick_id or None,
        "client_order_id": coid or None,
        "evidence_origin": origin,
        "ticker": ticker,
        "event_label": event_label,
        "event_family": event_family,
        "strategy_id": strategy,
        "decision": decision or "UNKNOWN",
        "side": _text(raw, ("side", "action"), ""),
        "status": status or "UNKNOWN",
        "source": source,
        "synthetic": synthetic,
        "demo_status": demo_status,
        "demo_basis": demo_basis,
        "contracts": contracts,
        "price_usd": price,
        "units": units,
        "stake_usd": contracts * price if contracts is not None and price is not None else None,
        "model_prob": _number(raw, ("model_prob", "p_model", "final_prob")),
        "market_prob": _number(raw, ("market_prob", "market_price_prob")),
        "ev_per_contract": _number(raw, ("ev_per_contract", "ev_usd")),
        "gate_pass_fraction": _gate_fraction(raw, gates),
        "gates": gates,
        "entry_reasoning": entry_reason,
        "exit_reasoning": exit_reason,
        "order_attempts": order["attempts"],
        "successful_order_attempt": order["successful_attempt"],
        "verified_order_id": order["verified_order_id"],
        "order_verified": order["order_verified"],
        "settled": settled,
        "settled_at": settled_at,
        "outcome_yes": outcome,
        "outcome": outcome_text or None,
        "pnl_usd": pnl,
        "settlement_complete": settlement_complete,
        "placed_at": _first(raw, ("placed_at", "published_at", "timestamp_utc", "created_at"), None),
        "tick_size": _number(raw, ("tick_size", "price_tick_size")),
    }
    return normalized


def build_trade_records(ledger_records: Iterable[Mapping[str, Any]] = (),
                        db_evidence: Mapping[str, Any] | None = None,
                        direct_records: Iterable[Mapping[str, Any]] = ()) -> list[dict]:
    """Join ledger picks/evaluations/orders/settlements and optional DB trades."""
    index = index_ledger(ledger_records)
    candidates: list[dict] = []
    represented: set[tuple[str, str]] = set()

    def add_candidate(raw: Mapping[str, Any], origin: str) -> None:
        item = dict(raw)
        item["evidence_origin"] = origin
        if not any(item.get(key) is not None for key in
                   ("_ledger_sequence", "_direct_sequence", "_db_sequence")):
            item["_record_sequence"] = len(candidates) + 1
        pick = str(item.get("pick_id") or "")
        coid = str(item.get("client_order_id") or "")
        row_sequence = next((item.get(key) for key in
                             ("_ledger_sequence", "_direct_sequence", "_db_sequence", "_record_sequence")
                             if item.get(key) is not None), len(candidates) + 1)
        row_identity = pick or coid or f"row:{row_sequence}:{item.get('ticker', '')}"
        marker = (row_identity, origin)
        if marker in represented:
            return
        represented.add(marker)
        candidates.append(item)

    for pick in index["picks"].values():
        item = dict(pick)
        evaluation = _lookup(index["evaluations"], item)
        if evaluation:
            _merge_missing(item, evaluation)
            item["gates"] = evaluation.get("gates") or item.get("gates")
            item["gate_summary"] = evaluation.get("gate_summary") or item.get("gate_summary")
            item["order_status"] = evaluation.get("order_status") or item.get("order_status")
            item["order_response"] = evaluation.get("order_response") or item.get("order_response")
        coid = item.get("client_order_id") or (evaluation or {}).get("client_order_id")
        attempts = list(index["orders"].get(str(coid), [])) if coid else []
        if not attempts and item.get("pick_id"):
            attempts = list(index["orders"].get(str(item["pick_id"]), []))
        item["order_attempts"] = attempts
        settlement = index["settlements"].get(str(item.get("pick_id") or ""))
        if settlement:
            item["settlement"] = settlement
        add_candidate(item, "ledger_pick")

    # Evaluations without a published pick are still important rejected or
    # accepted signals; include trade decisions so missing evidence is visible.
    for evaluation in index["evaluation_list"]:
        if str(evaluation.get("decision") or "").upper() not in TRADE_DECISIONS:
            continue
        if _lookup(index["picks"], evaluation):
            continue
        item = dict(evaluation)
        coid = item.get("client_order_id")
        item["order_attempts"] = list(index["orders"].get(str(coid), [])) if coid else []
        add_candidate(item, "ledger_evaluation")

    for raw in index["direct_trades"]:
        add_candidate(raw, "direct_trade")
    for direct_sequence, raw in enumerate(direct_records, 1):
        raw = dict(raw)
        raw["_direct_sequence"] = direct_sequence
        gate_info = raw.get("gates") if isinstance(raw.get("gates"), Mapping) else {}
        if _kind(raw) in {"EVALUATION", "MATCHUP_EVALUATION"} or ("executed" in raw and gate_info):
            item = dict(raw)
            allowed = _explicit_true(gate_info.get("allowed", False))
            item["decision"] = "TRADE" if _explicit_true(raw.get("executed", False)) else ("ALLOWED_PROJECTION" if allowed else "REJECT")
            add_candidate(item, "direct_evaluation")
        else:
            add_candidate(raw, "direct_trade")
    for raw in index["direct_evaluations"]:
        item = dict(raw)
        gate_info = item.get("gates") if isinstance(item.get("gates"), Mapping) else {}
        allowed = _explicit_true(gate_info.get("allowed", False)) if gate_info else False
        executed = _explicit_true(item.get("executed", False))
        item["decision"] = "TRADE" if executed else ("ALLOWED_PROJECTION" if allowed else "REJECT")
        add_candidate(item, "direct_evaluation")

    if db_evidence:
        signals = {str(row.get("id")): row for row in db_evidence.get("signals", [])}
        gates_by_signal: dict[str, list[dict]] = defaultdict(list)
        for gate in db_evidence.get("gates", []):
            gates_by_signal[str(gate.get("signal_id"))].append(gate)
        for db_sequence, trade in enumerate(db_evidence.get("trades", []), 1):
            item = dict(trade)
            item["_db_sequence"] = db_sequence
            signal = signals.get(str(item.get("signal_id")))
            if signal:
                _merge_missing(item, signal)
                item["gates"] = gates_by_signal.get(str(signal.get("id")), [])
                item["gate_pass_fraction"] = signal.get("gate_pass_fraction")
            item["evidence_origin"] = "sqlite_trades"
            # Do not let the generic de-duplicator hide a DB record that has a
            # different origin but the same exchange order id.
            candidates.append(item)
        traded_signal_ids = {str(row.get("signal_id")) for row in db_evidence.get("trades", [])}
        for db_sequence, signal in enumerate(db_evidence.get("signals", []), 1):
            if str(signal.get("id")) in traded_signal_ids:
                continue
            item = dict(signal)
            item["_db_sequence"] = db_sequence
            item["gates"] = gates_by_signal.get(str(signal.get("id")), [])
            item["evidence_origin"] = "sqlite_signals"
            candidates.append(item)

    return [normalize_trade_record(item) for item in candidates]


def _flag(code: str, severity: str, reason: str) -> dict:
    return {"code": code, "severity": severity, "reason": reason}


def _price_grid_status(price: float | None, tick_size: float | None) -> str:
    if price is None:
        return "missing"
    if not 0 <= price <= 1:
        return "outside_0_1"
    if tick_size is None or tick_size <= 0:
        return "not_checked_without_market_tick_metadata"
    try:
        quotient = Decimal(str(price)) / Decimal(str(tick_size))
    except (InvalidOperation, ValueError):
        return "invalid"
    return "on_grid" if quotient == quotient.to_integral_value() else "off_grid"


def audit_trades(records: Iterable[Mapping[str, Any]], *, unit_usd: float | None = None,
                 max_units: float = 1.0) -> dict:
    """Audit normalized records and compute isolated performance buckets.

    ``unit_usd`` is optional because bankroll is not available in every input.
    When supplied, stake/risk above one unit is flagged in addition to the
    explicit units field.  No record is modified on disk.
    """
    if finite_float(max_units) is None or not 0 < float(max_units) <= 1.0:
        raise ValueError("max_units must be greater than 0 and no greater than the 1-unit policy cap")
    if unit_usd is not None and (finite_float(unit_usd) is None or float(unit_usd) <= 0):
        raise ValueError("unit_usd must be a positive finite number when supplied")
    normalized = [normalize_trade_record(r) if "record_id" not in r else dict(r) for r in records]
    # The builder already normalizes; direct callers may pass raw records.
    for record in normalized:
        if "demo_status" not in record or "order_verified" not in record:
            record.update(normalize_trade_record(record))
    record_id_counts: dict[str, int] = defaultdict(int)
    for record in normalized:
        record_id_counts[str(record.get("record_id") or "")] += 1

    coid_picks: dict[str, set[str]] = defaultdict(set)
    for record in normalized:
        if record.get("client_order_id"):
            identity = record.get("pick_id") or "|".join((
                str(record.get("record_id") or ""), str(record.get("ticker") or ""),
                str(record.get("placed_at") or ""),
            ))
            coid_picks[str(record["client_order_id"])].add(str(identity))

    audited = []
    for record in normalized:
        item = dict(record)
        flags: list[dict] = []
        decision = str(item.get("decision") or "").upper()
        if record_id_counts[str(item.get("record_id") or "")] > 1:
            flags.append(_flag("DUPLICATE_RECORD_ID", "critical",
                               "multiple normalized records share an ID; reconcile before performance use"))
        is_trade = decision in TRADE_DECISIONS or item.get("evidence_origin") in {"sqlite_trades", "direct_trade", "ledger_direct_trade"}
        units = finite_float(item.get("units"))
        contracts = finite_float(item.get("contracts"))
        price = finite_float(item.get("price_usd"))
        stake = finite_float(item.get("stake_usd"))
        if stake is None and contracts is not None and price is not None:
            stake = contracts * price
            item["stake_usd"] = stake
        if item.get("synthetic"):
            # Classification is not itself an irregularity; it controls the
            # performance bucket and is shown separately in the report.
            pass
        elif is_trade and item.get("demo_status") == "non_demo":
            flags.append(_flag("NON_DEMO_RECORD", "critical", "record is explicitly non-demo; demo-only policy forbids performance use"))
        elif is_trade and item.get("demo_status") == "paper":
            flags.append(_flag("PAPER_OR_SIMULATED_RECORD", "critical", "paper/simulated mode is not realized demo performance"))
        elif is_trade and item.get("demo_status") == "unknown":
            flags.append(_flag("DEMO_STATUS_UNVERIFIED", "critical", "demo-only status is not explicitly established by the evidence"))
        if is_trade and (contracts is None or contracts <= 0):
            flags.append(_flag("INVALID_CONTRACT_COUNT", "critical", "accepted/placed record has no positive contract count"))
        if is_trade and price is None:
            flags.append(_flag("MISSING_PRICE", "critical", "accepted/placed record has no numeric entry price"))
        if is_trade and units is None:
            flags.append(_flag("MISSING_UNIT_EVIDENCE", "critical", "accepted/placed record has no recorded unit size"))
        if is_trade and units is not None and units > max_units + 1e-9:
            flags.append(_flag("UNIT_CAP_VIOLATION", "critical",
                               f"recorded units={units} exceed the {max_units}-unit cap"))
        if is_trade and unit_usd is not None and stake is not None and stake > unit_usd * max_units + 0.005:
            flags.append(_flag("ONE_UNIT_STAKE_EXCEEDED", "critical",
                               f"stake ${stake:.4f} exceeds one assumed unit (${unit_usd * max_units:.4f})"))
        if is_trade and price is not None and price < 0.01:
            flags.append(_flag("SUB_CENT_PRICE_REVIEW", "critical",
                               f"price ${price:.6f} is below one cent; tick/grid must be verified"))
        if is_trade and price is not None and not 0 <= price <= 1:
            flags.append(_flag("INVALID_PRICE", "critical", f"price {price} is outside [0,1]"))
        grid = _price_grid_status(price, finite_float(item.get("tick_size")))
        item["price_grid_status"] = grid
        if grid == "off_grid":
            flags.append(_flag("OFF_GRID_PRICE", "critical", "price is off the supplied market tick grid"))
        if is_trade and not item.get("order_verified"):
            flags.append(_flag("NO_VERIFIED_ORDER", "critical",
                               "no successful non-dry-run order with a verified exchange order id"))
        if item.get("settled") and item.get("pnl_usd") is not None and not item.get("order_verified"):
            flags.append(_flag("SETTLEMENT_WITHOUT_VERIFIED_ORDER", "critical",
                               "settlement/PnL exists without verified order evidence; excluded from realized performance"))
        if is_trade and not item.get("entry_reasoning"):
            flags.append(_flag("MISSING_ENTRY_REASONING", "warning", "entry reasoning is missing"))
        if is_trade and not item.get("exit_reasoning"):
            flags.append(_flag("MISSING_EXIT_REASONING", "warning", "exit reasoning/plan is missing"))
        if item.get("settled") and item.get("pnl_usd") is None:
            flags.append(_flag("SETTLEMENT_PNL_MISSING", "critical", "settled record has no numeric PnL"))
        if item.get("status") == "SETTLED" and item.get("outcome_yes") is None and not item.get("outcome"):
            flags.append(_flag("FINAL_OUTCOME_MISSING", "critical", "final settlement has no yes/no or win/loss outcome"))
        coid = item.get("client_order_id")
        if coid and len(coid_picks[str(coid)]) > 1:
            flags.append(_flag("DUPLICATE_CLIENT_ORDER_ID", "critical",
                               f"client_order_id {coid} is associated with multiple picks"))
        item["flags"] = flags
        item["critical"] = any(flag["severity"] == "critical" for flag in flags)
        item["is_trade"] = is_trade
        item["performance_eligible"] = bool(
            is_trade and not item.get("synthetic") and item.get("demo_status") == "demo"
            and item.get("order_verified") and item.get("settled")
            and item.get("settlement_complete") and item.get("pnl_usd") is not None
            and not item["critical"]
        )
        if item.get("synthetic"):
            item["performance_bucket"] = "synthetic_history" if item.get("settled") else "synthetic_projection"
        elif item["performance_eligible"]:
            item["performance_bucket"] = "realized_demo"
        elif is_trade and item.get("demo_status") == "demo" and item.get("order_verified") and not item.get("settled"):
            item["performance_bucket"] = "open_demo"
        elif is_trade:
            item["performance_bucket"] = "flagged_or_unverified"
        else:
            item["performance_bucket"] = "projection_or_rejection"
        if item["pnl_usd"] is not None and stake and stake > 0:
            item["roi"] = item["pnl_usd"] / stake
        else:
            item["roi"] = None
        audited.append(item)

    realized = [r for r in audited if r["performance_eligible"]]
    synthetic_settled = [r for r in audited if r.get("synthetic") and r.get("settled") and r.get("pnl_usd") is not None]
    flagged = [r for r in audited if r["flags"] and not r.get("synthetic")]

    def aggregate(rows: list[dict]) -> dict:
        stake = sum(float(r.get("stake_usd") or 0) for r in rows)
        pnl = sum(float(r.get("pnl_usd") or 0) for r in rows)
        wins = sum(1 for r in rows if float(r.get("pnl_usd") or 0) > 0)
        losses = sum(1 for r in rows if float(r.get("pnl_usd") or 0) < 0)
        pushes = sum(1 for r in rows if float(r.get("pnl_usd") or 0) == 0)
        interval = wilson_interval(wins, len(rows))
        return {
            "n": len(rows), "wins": wins, "losses": losses, "pushes": pushes,
            "stake_usd": round(stake, 6), "pnl_usd": round(pnl, 6),
            "roi": pnl / stake if stake > 0 else None,
            "win_rate": wins / len(rows) if rows else None,
            "win_rate_wilson_95": interval,
            "reliable_sample": len(rows) >= 30,
        }

    def grouped(rows: list[dict], key: str) -> list[dict]:
        groups: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            groups[str(row.get(key) or "Other")].append(row)
        result = []
        for name, members in groups.items():
            result.append({key: name, **aggregate(members)})
        return sorted(result, key=lambda row: (
            row["roi"] is None, -(row["roi"] or 0), -row["pnl_usd"], row[key]
        ))

    ranked_trades = sorted(realized, key=lambda r: (
        r.get("roi") is None, -(r.get("roi") or 0), -float(r.get("pnl_usd") or 0), r["record_id"]
    ))
    gate_names = sorted({gate["name"] for r in audited for gate in r.get("gates", [])})
    gate_rows = []
    for name in gate_names:
        members = [gate for r in audited for gate in r.get("gates", []) if gate["name"] == name]
        passed = sum(1 for gate in members if gate["passed"])
        gate_rows.append({"gate_name": name, "evaluations": len(members), "passed": passed,
                          "pass_rate": passed / len(members) if members else None})
    gate_fractions = [float(r["gate_pass_fraction"]) for r in realized if r.get("gate_pass_fraction") is not None]
    gate_wins = [1 if float(r.get("pnl_usd") or 0) > 0 else 0 for r in realized if r.get("gate_pass_fraction") is not None]
    gate_corr = pearson(gate_fractions, gate_wins) if len(gate_fractions) == len(gate_wins) else None

    all_coids = [str(r["client_order_id"]) for r in audited if r.get("client_order_id")]
    duplicate_coids = sorted(coid for coid in set(all_coids) if coid_picks[coid] and len(coid_picks[coid]) > 1)
    summary = {
        "records": len(audited),
        "trade_records": sum(1 for r in audited if r["is_trade"]),
        "accepted_or_placed": sum(1 for r in audited if r["is_trade"]),
        "rejected_or_projection": sum(1 for r in audited if not r["is_trade"]),
        "synthetic_records": sum(1 for r in audited if r.get("synthetic")),
        "synthetic_settled_history": len(synthetic_settled),
        "synthetic_projection_records": sum(1 for r in audited if r["performance_bucket"] == "synthetic_projection"),
        "realized_demo_eligible": len(realized),
        "open_demo_records": sum(1 for r in audited if r["performance_bucket"] == "open_demo"),
        "flagged_or_unverified_trades": sum(1 for r in audited if r["is_trade"] and not r["performance_eligible"] and not r.get("synthetic") and r["performance_bucket"] != "open_demo"),
        "settled_records": sum(1 for r in audited if r.get("settled")),
        "verified_order_records": sum(1 for r in audited if r.get("order_verified")),
        "unit_cap_violations": sum(1 for r in audited if any(f["code"] in {"UNIT_CAP_VIOLATION", "ONE_UNIT_STAKE_EXCEEDED"} for f in r["flags"])),
        "settlements_without_verified_order": sum(1 for r in audited if any(f["code"] == "SETTLEMENT_WITHOUT_VERIFIED_ORDER" for f in r["flags"])),
        "duplicate_client_order_ids": len(duplicate_coids),
        "duplicate_record_ids": sum(1 for count in record_id_counts.values() if count > 1),
        "sub_cent_price_reviews": sum(1 for r in audited if any(f["code"] == "SUB_CENT_PRICE_REVIEW" for f in r["flags"])),
        "invalid_contract_counts": sum(1 for r in audited if any(f["code"] == "INVALID_CONTRACT_COUNT" for f in r["flags"])),
        "missing_prices": sum(1 for r in audited if any(f["code"] == "MISSING_PRICE" for f in r["flags"])),
        "missing_unit_evidence": sum(1 for r in audited if any(f["code"] == "MISSING_UNIT_EVIDENCE" for f in r["flags"])),
        "missing_reasoning": sum(1 for r in audited if any(f["code"] in {"MISSING_ENTRY_REASONING", "MISSING_EXIT_REASONING"} for f in r["flags"])),
        "parse_errors": 0,
    }
    questions = [
        "Which individual validation gates add out-of-sample predictive value after controlling for event type and sample size?",
        "Does estimator disagreement predict losses on a frozen, out-of-sample strategy pre-registration?",
        "How do fees, spread, and execution delay change realized EV relative to the quoted mid?",
        "Do weather forecast revisions precede price moves after controlling for time-to-close and market liquidity?",
        "What minimum settled sample size is required before ROI rankings are distinguishable from luck?",
    ]
    if not realized:
        questions.insert(0, "No verified non-synthetic settled demo trades are eligible: which missing order, provenance, or settlement fields must be reconciled before any ROI claim?")
    if summary["duplicate_client_order_ids"] or summary["settlements_without_verified_order"]:
        questions.insert(0, "Which flagged order/settlement records require exchange-side reconciliation rather than being included in performance?")
    if len(gate_names) > 10:
        questions.insert(0, "Which gate taxonomy is canonical, and how will reports prevent different gate definitions from being blended?")
    return {
        "schema_version": SCHEMA_VERSION,
        "summary": summary,
        "records": audited,
        "flagged_records": [{ "record_id": r["record_id"], "ticker": r["ticker"],
                              "performance_bucket": r["performance_bucket"], "flags": r["flags"]}
                             for r in flagged],
        "synthetic_history": aggregate(synthetic_settled),
        "realized_performance": aggregate(realized),
        "ranked_trades_best_first": [{
            "record_id": r["record_id"], "ticker": r["ticker"], "event_family": r["event_family"],
            "strategy_id": r["strategy_id"], "side": r["side"], "contracts": r["contracts"],
            "price_usd": r["price_usd"], "units": r["units"], "pnl_usd": r["pnl_usd"],
            "roi": r["roi"], "entry_reasoning": r["entry_reasoning"], "exit_reasoning": r["exit_reasoning"],
        } for r in ranked_trades],
        "event_type_ranking": grouped(realized, "event_family"),
        "strategy_ranking": grouped(realized, "strategy_id"),
        "gate_analysis": {"by_gate": gate_rows, "gate_names": gate_names,
                          "gate_pass_vs_win_correlation": gate_corr,
                          "note": "Gate correlations use eligible realized demo records only; empty samples yield null."},
        "open_questions": questions,
        "methodology": {
            "synthetic_excluded_from_realized": True,
            "dry_run_excluded": True,
            "verified_order_required": True,
            "demo_explicit_or_recorded_gate_required": True,
            "one_unit_cap": max_units,
            "unit_usd_assumption": unit_usd,
            "roi_definition": "sum(realized PnL) / sum(contracts * entry price), only eligible records",
            "small_sample_rule": "reliable_sample requires n>=30; Wilson interval is descriptive, not a profitability proof",
        },
    }


def load_and_audit(*, ledger_path: str | Path | None = None,
                   db_path: str | Path | None = None,
                   direct_path: str | Path | None = None,
                   unit_usd: float | None = None, max_units: float = 1.0) -> dict:
    """Load evidence from optional files and return an audit plus source metadata."""
    ledger_records, ledger_errors = (read_jsonl(ledger_path) if ledger_path else ([], []))
    direct_records, direct_errors = (read_jsonl(direct_path) if direct_path else ([], []))
    db_evidence = load_sqlite_evidence(db_path) if db_path else None
    records = build_trade_records(ledger_records, db_evidence, direct_records)
    audit = audit_trades(records, unit_usd=unit_usd, max_units=max_units)
    errors = list(ledger_errors) + list(direct_errors) + list((db_evidence or {}).get("errors", []))
    audit["summary"]["parse_errors"] = len(errors)
    audit["source_errors"] = errors
    audit["sources"] = [file_metadata(path) for path in (ledger_path, db_path, direct_path) if path]
    return audit
