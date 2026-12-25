#!/usr/bin/env python3
"""Read-only provenance, market, ledger, and trade-report audit.

This is deliberately branch-local (arena/2ce1e202-savehumanity).  It never
writes to the shared database, reports, dashboard, workflow, or master links.
It also never sends an order.  A stored ``kalshi_demo`` row is called a *stored
demo snapshot*, not a newly verified live quote; synthetic and paper records
are excluded from verified-demo performance rankings.

Run from the repository root:
    python research/arena-2ce1e202/2ce1e202_audit__sh-b0fd0d6182e2.py
    python research/arena-2ce1e202/2ce1e202_audit__sh-b0fd0d6182e2.py --help

Only the Python standard library is required.  The optional output CSVs contain
safe summary fields, never credentials or raw API response bodies.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SESSION = "arena/2ce1e202-savehumanity"
ROOT = Path(__file__).resolve().parents[2]
GENESIS = "0" * 64
SYNTHETIC_RE = re.compile(r"seed|synthetic|paper|backtest|replay|fixture|mock", re.I)
DEMO_RE = re.compile(r"kalshi|demo", re.I)
SENSITIVE_KEY_RE = re.compile(r"private_?key|secret|password|access_?token|api_?key|credential", re.I)
TRADE_DECISIONS = {"TRADE", "BUY", "ALLOW", "ALLOWED", "EXECUTED", "EXECUTED_DEMO"}
# Only gates explicitly intended as hard vetoes are treated as hard here.
# Edge and liquidity are important, but the repository's 75% rule can allow a
# non-hard gate to fail; conflating them creates false audit findings.
HARD_GATE_RE = re.compile(r"provenance|risk[_ ]limits?|demo_only|duplicate|settlement|official", re.I)
REQUESTED_CATEGORY_ALIASES = {
    "NBA": {"nba"},
    "NFL": {"nfl"},
    "NCAA football": {"ncaa football", "ncaa fb"},
    "NCAA men's basketball": {"ncaa men's basketball", "ncaa mb"},
    "NCAA women's basketball": {"ncaa women's basketball", "ncaa wb"},
    "Weather": {"weather"},
    "Culture": {"culture"},
    "Crypto": {"crypto", "cryptocurrency"},
    "Elections": {"elections", "election"},
    "Politics": {"politics"},
    "Technology/science": {"technology/science", "technology science", "tech/science", "tech science"},
    "Mentions": {"mentions"},
    "Economics": {"economics", "economic"},
    "Commodities": {"commodities", "commodity"},
    "Finance": {"finance", "financial"},
    "Companies": {"companies", "company", "stocks"},
    "Perps": {"perps", "perpetuals", "perpetual futures"},
    "Invest": {"invest", "investing"},
}


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def as_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def first_number(record: dict, keys: Iterable[str]) -> float | None:
    for key in keys:
        value = as_float(record.get(key))
        if value is not None:
            # The alternate schemas use cents rather than dollars.
            if key in {"price_cents", "price_c", "fill_price_c", "pnl_cents", "edge_c"}:
                return value / 100.0
            return value
    return None


def iso_utc(value: Any) -> str | None:
    number = as_float(value)
    if number is None:
        return None
    try:
        return datetime.fromtimestamp(number, timezone.utc).isoformat().replace("+00:00", "Z")
    except (OverflowError, OSError, ValueError):
        return None


def parse_time(value: Any) -> float | None:
    number = as_float(value)
    if number is not None:
        return number
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    except ValueError:
        return None


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def input_key(path: Path, root: Path) -> str:
    path = path.resolve()
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)


def snapshot_inputs(paths: Iterable[Path], root: Path) -> dict[str, dict]:
    """Hash the exact input set without writing or copying any source artifact."""
    snapshot = {}
    for path in sorted(set(paths), key=lambda item: str(item)):
        path = path.resolve()
        key = input_key(path, root)
        try:
            stat = path.stat()
            snapshot[key] = {"path": key, "status": "ok", "size": stat.st_size,
                             "mtime_ns": stat.st_mtime_ns, "sha256": file_sha256(path)}
        except (OSError, ValueError) as exc:
            snapshot[key] = {"path": key, "status": "unavailable", "error": str(exc)}
    return snapshot


def excerpt(value: Any, limit: int = 220) -> str:
    text = str(value).replace("\n", " ").replace("\r", " ")
    text = re.sub(r"\s+", " ", text).strip()
    if SENSITIVE_KEY_RE.search(text) or re.search(r"BEGIN [A-Z ]*PRIVATE KEY", text, re.I):
        return "[redacted: sensitive-looking evidence]"
    return text if len(text) <= limit else text[: limit - 1] + "…"


class Findings:
    """Deduplicated findings with stable, reviewable locations."""

    def __init__(self) -> None:
        self.rows: list[dict] = []
        self._seen: set[tuple] = set()

    def add(self, rule: str, severity: str, location: str, summary: str,
            evidence: str = "", recommendation: str = "") -> None:
        key = (rule, location, summary)
        if key in self._seen:
            return
        self._seen.add(key)
        self.rows.append({
            "rule": rule,
            "severity": severity,
            "location": location,
            "summary": summary,
            "evidence": excerpt(evidence),
            "recommendation": recommendation,
        })

    def counts(self) -> dict[str, int]:
        return dict(Counter(row["severity"] for row in self.rows))


def contains_sensitive_key(obj: Any) -> bool:
    if isinstance(obj, dict):
        return any(SENSITIVE_KEY_RE.search(str(key)) or contains_sensitive_key(value)
                   for key, value in obj.items())
    if isinstance(obj, list):
        return any(contains_sensitive_key(value) for value in obj)
    return False


def classify_record(record: dict) -> str:
    """Conservative provenance class; never infer official from a label alone."""
    text = canonical(record).lower()
    if any(token in text for token in ("mock-sandbox", "mock_sandbox", "mock_market", "mock-exchange")):
        return "synthetic_mock"
    source = str(record.get("source") or "").lower()
    if source in {"paper", "paper_unverified", "synthetic_paper"}:
        return "synthetic_paper"
    if source in {"backtest", "synthetic_backtest", "replay"}:
        return "synthetic_backtest"
    paper_markers = (
        '"paper": true', '"paper":true', '\\"paper\\": true', '\\"paper\\":true',
        "paper_unverified", "simulated_demo", "demo_simulated", "no kalshi demo execution", "dry_run", "nothing sent",
    )
    if record.get("client_order_id") == "paper" or any(token in text for token in paper_markers):
        return "synthetic_paper"
    if any(token in text for token in ("backtest_synthetic", "synthetic backtest", '"replay": true',
                                        '"replay":true', '\\"replay\\":true', "seed_result_feed")):
        return "synthetic_backtest"
    if any(token in text for token in ("seed_fixture_synthetic", "seed-fixture://", "seed_synthetic",
                                        "seedsynthetic", "synthetic seed", "synthetic fixture", "synthetic",
                                        "syn-", "(syn)", "seed_", "seed-")):
        return "synthetic_seed"
    if DEMO_RE.search(text) and not SYNTHETIC_RE.search(text):
        return "stored_demo_snapshot"
    return "unverified"


def is_trade_record(record: dict) -> bool:
    decision = str(record.get("decision", "")).upper()
    if decision in TRADE_DECISIONS or record.get("type") == "trade":
        return True
    if not record.get("ticker") and not record.get("market_ticker"):
        return False
    return any(key in record for key in ("action", "contracts", "count", "price_cents", "price_usd",
                                         "price_dollars", "pnl_usd", "pnl_cents")) and any(
        key in record for key in ("status", "outcome", "strategy", "strategy_id", "side")
    )


def record_name(record: dict) -> str:
    for key in ("id", "event_id", "game_id", "ticker", "market_ticker", "hash", "seq"):
        if record.get(key) not in (None, ""):
            return str(record[key])
    return "record"


def gate_list(record: dict) -> list[dict]:
    gates = record.get("gates", record.get("gate_results"))
    if isinstance(gates, list):
        return [g for g in gates if isinstance(g, dict)]
    raw = record.get("gates_json")
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and isinstance(parsed.get("gates"), list):
                return [g for g in parsed["gates"] if isinstance(g, dict)]
        except (TypeError, ValueError):
            pass
    return []


def gate_is_na(gate: dict) -> bool:
    # Only an explicit not-applicable status/value is NA.  A failed gate with
    # an empty optional value must not silently disappear from the denominator.
    return (str(gate.get("status", "")).upper() in {"NA", "N/A", "NOT_APPLICABLE"}
            or gate.get("not_applicable") is True)


def gate_fraction(record: dict, gates: list[dict]) -> tuple[int, int, float | None]:
    """Return passed, applicable, fraction while respecting explicit NA gates."""
    applicable_gates = [g for g in gates if not gate_is_na(g)]
    passed = sum(g.get("passed", g.get("pass")) is True for g in applicable_gates)
    applicable = len(applicable_gates)
    declared = as_float(record.get("applicable_gates"))
    if declared is not None and declared >= 0:
        applicable = int(declared)
    fraction = passed / applicable if applicable > 0 else None
    return passed, applicable, fraction


def explicit_fill(record: dict, record_class: str | None = None) -> bool:
    # A synthetic/paper/mock record cannot become a verified fill merely by
    # carrying a boolean flag.  Nested mock orders are also excluded by their
    # parent provenance where available; unverified remains ineligible.
    if (record_class or classify_record(record)) != "stored_demo_snapshot":
        return False
    for key in ("demo_fill_verified", "execution_verified", "fill_verified"):
        if record.get(key) is True:
            return True
    status = str(record.get("fill_status", record.get("status", ""))).lower()
    return status in {"filled", "fill", "partially_filled"} and bool(record.get("kalshi_order_id"))


def official_settlement(record: dict, record_class: str | None = None) -> bool:
    text = canonical(record).lower()
    # Check contamination before verification flags: a synthetic fixture must
    # not become official just because it says verified_final=true.
    if (record_class or classify_record(record)) != "stored_demo_snapshot":
        return False
    for key in ("official_settlement_verified", "settlement_verified", "verified_final"):
        if record.get(key) is True:
            return True
    # A source URL alone is not enough: require an explicit verification field.
    return any(record.get(key) is True for key in ("final_verified", "result_verified"))


def gate_integrity(record: dict, gates: list[dict]) -> dict:
    """Recompute the gate decision instead of trusting a stored allowed flag."""
    if not gates:
        return {"status": "not_recorded", "eligible": None, "passed": 0,
                "applicable": 0, "fraction": None, "hard_failures": []}
    passed, applicable, fraction = gate_fraction(record, gates)
    hard_failures = [str(g.get("gate") or g.get("name") or g.get("gate_id") or "")
                     for g in gates if not gate_is_na(g)
                     and not (g.get("passed", g.get("pass")) is True)
                     and HARD_GATE_RE.search(str(g.get("gate") or g.get("name") or g.get("gate_id") or ""))]
    eligible = fraction is not None and fraction >= 0.75 and not hard_failures
    return {"status": "valid" if eligible else "invalid", "eligible": eligible,
            "passed": passed, "applicable": applicable, "fraction": fraction,
            "hard_failures": hard_failures}


def trade_row(record: dict, location: str, record_class: str | None = None) -> dict:
    ticker = record.get("ticker") or record.get("market_ticker") or ""
    sizing = record.get("sizing") if isinstance(record.get("sizing"), dict) else {}

    def number(keys: Iterable[str]) -> float | None:
        value = first_number(record, keys)
        return first_number(sizing, keys) if value is None and sizing else value

    price = number(("price_usd", "price_dollars", "market_price", "price_cents", "price_c", "fill_price_c"))
    contracts = number(("contracts", "count", "quantity"))
    units = number(("units", "unit_size"))
    unit_dollars = number(("unit_dollars", "unit_size_usd", "unit_usd"))
    stake = number(("stake_usd", "stake_dollars"))
    declared_notional = number(("notional_dollars", "notional_usd"))
    calculated_notional = contracts * price if contracts is not None and price is not None else None
    notional = declared_notional if declared_notional is not None else calculated_notional
    pnl = first_number(record, ("pnl_usd", "pnl_dollars", "pnl_cents"))
    edge = first_number(record, ("edge", "ev_per_contract", "expected_value", "edge_c"))
    gates = gate_list(record)
    integrity = gate_integrity(record, gates)
    passed, applicable, computed_fraction = gate_fraction(record, gates)
    pass_fraction = as_float(record.get("gate_pass_fraction", record.get("pass_fraction")))
    if pass_fraction is None and computed_fraction is not None:
        pass_fraction = computed_fraction
    cls = record_class or classify_record(record)
    fill = explicit_fill(record, cls)
    settled = official_settlement(record, cls)
    reasons: list[str] = []
    if cls != "stored_demo_snapshot":
        reasons.append("not_a_verified_demo_execution")
    if not fill:
        reasons.append("no_explicit_verified_fill")
    if not settled:
        reasons.append("no_verified_official_settlement")
    if contracts is not None and contracts <= 0:
        reasons.append("non_positive_contracts")
    if integrity["eligible"] is False:
        reasons.append("gate_threshold_or_hard_veto_failed")
    eligible = not reasons
    return {
        "source_file": location.split(":", 1)[0],
        "record_path": location,
        "record_id": record_name(record),
        "event_id": str(record.get("event_id") or record.get("game_id") or ""),
        "observed_at": next((record.get(key) for key in ("placed_at", "ts", "ts_ms", "evaluated_at", "created_at", "settled_at")
                             if record.get(key) not in (None, "")), None),
        "class": cls,
        "decision": str(record.get("decision") or record.get("action") or record.get("type") or "").upper(),
        "ticker": str(ticker),
        "event_type": str(record.get("event_type") or record.get("category") or record.get("sport") or ""),
        "strategy": str(record.get("strategy_id") or record.get("strategy") or ""),
        "side": str(record.get("side") or ""),
        "price_usd": price,
        "contracts": contracts,
        "units": units,
        "unit_dollars": unit_dollars,
        "stake_usd": stake,
        "notional_usd": notional,
        "declared_notional_usd": declared_notional,
        "calculated_notional_usd": calculated_notional,
        "edge": edge,
        "gate_pass_fraction": pass_fraction,
        "computed_gate_pass_fraction": computed_fraction,
        "gate_integrity": integrity,
        "status": str(record.get("status") or ""),
        "outcome": str(record.get("outcome") or ""),
        "pnl_usd": pnl,
        "verified_fill": fill,
        "verified_official_settlement": settled,
        "eligible_verified_demo": eligible,
        "exclusion_reason": ";".join(reasons) if reasons else "eligible",
    }


def audit_record(record: dict, location: str, findings: Findings, trade_rows: list[dict],
                 record_class: str | None = None) -> None:
    """Audit one dictionary and its nested gate/source metadata."""
    if contains_sensitive_key(record):
        return
    text = canonical(record)
    lower = text.lower()
    name = record_name(record)
    if ("seed-fixture://" in lower or "seed_fixture_synthetic" in lower) and (
        re.search(r'"official"\s*:\s*true', lower)
        or re.search(r"provenance[^\n]{0,100}pass", lower)
        or "official_source\"" in lower and "true" in lower
    ):
        findings.add(
            "SEED_FIXTURE_MARKED_OFFICIAL", "critical", location,
            f"{name}: synthetic fixture is represented as an official/provenance-passing input.",
            text[:500],
            "Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.",
        )
    if "verified final" in lower and any(token in lower for token in ("seed_fixture_synthetic", "seed-fixture://", "synthetic")):
        findings.add(
            "SYNTHETIC_FINAL_CALLED_VERIFIED", "critical", location,
            f"{name}: a synthetic final is described as verified.",
            text[:500],
            "Require an official final-score source and content hash before settlement.",
        )
    gates = gate_list(record)
    integrity = gate_integrity(record, gates)
    declared_fraction = as_float(record.get("gate_pass_fraction", record.get("pass_fraction")))
    if gates and declared_fraction is not None and integrity.get("fraction") is not None \
            and abs(declared_fraction - integrity["fraction"]) > 0.001:
        findings.add(
            "GATE_FRACTION_MISMATCH", "high", location,
            f"{name}: stored gate fraction disagrees with the gate list.",
            canonical({"declared": declared_fraction, "recomputed": integrity["fraction"],
                       "passed": integrity["passed"], "applicable": integrity["applicable"]}),
            "Recompute the applicable-gate denominator and threshold before allowing a trade.",
        )
    replay = record.get("replay") is True or "replay" in str(record.get("event_type", "")).lower()
    waived = [g for g in gates if g.get("waived_replay") is True or g.get("waived") is True]
    allowed = (any(record.get(key) is True for key in ("trade_allowed", "gates_allowed", "allowed"))
               or str(record.get("decision") or record.get("action") or "").upper() in TRADE_DECISIONS)
    if replay and waived and allowed:
        findings.add(
            "REPLAY_WAIVER_ALLOWS_TRADE", "high", location,
            f"{name}: replay waiver(s) contribute to a TRADE/allowed decision.",
            canonical({"replay": record.get("replay"), "waived_gates": [g.get("gate", g.get("name")) for g in waived],
                       "decision": record.get("decision"), "trade_allowed": record.get("trade_allowed")}),
            "Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.",
        )
    if gates and allowed and not replay:
        passed, applicable, fraction = gate_fraction(record, gates)
        hard_failures = [g for g in gates if not gate_is_na(g)
                         and not (g.get("passed", g.get("pass")) is True)
                         and HARD_GATE_RE.search(str(g.get("gate") or g.get("name") or g.get("gate_id") or ""))]
        if fraction is not None and fraction < 0.75:
            findings.add(
                "TRADE_BELOW_75_PERCENT", "critical", location,
                f"{name}: allowed decision has only {passed}/{applicable} applicable gates passed.",
                canonical({"passed": passed, "applicable": applicable, "decision": record.get("decision")}),
                "Enforce the 75% threshold and hard-gate veto before order submission.",
            )
        if hard_failures:
            findings.add(
                "HARD_GATE_VETO_BYPASSED", "critical", location,
                f"{name}: allowed decision has non-waived hard-gate failure(s).",
                canonical([g.get("gate", g.get("name", g.get("gate_id"))) for g in hard_failures]),
                "Block the order until every hard gate passes without a replay waiver.",
            )
    if not is_trade_record(record):
        return
    row = trade_row(record, location, record_class)
    trade_rows.append(row)
    decision = row["decision"]
    if decision in TRADE_DECISIONS and row["contracts"] is not None and row["contracts"] <= 0:
        findings.add(
            "ZERO_CONTRACT_TRADE", "high", location,
            f"{name}: TRADE decision has zero/non-positive contracts.",
            canonical({"contracts": row["contracts"], "decision": record.get("decision")}),
            "Treat as a rejected/no-order evaluation, not a placed trade.",
        )
    if decision in TRADE_DECISIONS and row["edge"] is not None and row["edge"] < 0:
        findings.add(
            "NEGATIVE_EDGE_TRADE", "high", location,
            f"{name}: TRADE decision has negative edge/EV.",
            canonical({"edge": row["edge"], "decision": record.get("decision")}),
            "Require positive net EV after fees before allowing an entry.",
        )
    if row["units"] is not None and row["units"] > 1.0:
        findings.add(
            "LEGACY_UNIT_CAP_REVIEW", "review", location,
            f"{name}: recorded size exceeds the v2 one-unit confidence cap.",
            canonical({"units": row["units"], "strategy": row["strategy"]}),
            "Confirm the frozen legacy pre-registration; otherwise cap at 1.0 unit and version the strategy.",
        )
    if row["units"] is not None and row["units"] <= 0 and (
        row["decision"] in TRADE_DECISIONS or (row["contracts"] or 0) > 0
    ):
        findings.add(
            "NON_POSITIVE_UNIT_SIZE", "review", location,
            f"{name}: recorded unit size is zero or negative.",
            canonical({"units": row["units"], "contracts": row["contracts"], "decision": row["decision"]}),
            "Treat as a no-size evaluation, not a placed or sized trade.",
        )
    calculated = row.get("calculated_notional_usd")
    declared = row.get("declared_notional_usd")
    stake = row.get("stake_usd")
    if calculated is not None and ((declared is not None and abs(calculated - declared) > 0.05)
                                   or (stake is not None and abs(calculated - stake) > 0.05)):
        findings.add(
            "SIZE_NOTIONAL_MISMATCH", "high", location,
            f"{name}: contracts × price does not match the recorded dollar size.",
            canonical({"contracts": row["contracts"], "price_usd": row["price_usd"],
                       "calculated_notional_usd": calculated, "declared_notional_usd": declared,
                       "stake_usd": stake}),
            "Reconcile contract count, USD price, and unit/notional definitions before using ROI or sizing.",
        )
    if row["class"] in {"synthetic_paper", "synthetic_backtest", "synthetic_seed", "synthetic_mock"} and (
        row["status"].lower() in {"settled", "final", "win", "loss"}
        or row["outcome"].lower() in {"win", "loss", "yes", "no"}
    ) and any(token in lower for token in ("verified", "official", "demo_verified", "executed_demo")):
        findings.add(
            "SYNTHETIC_RECORD_WITH_VERIFIED_LABEL", "high", location,
            f"{name}: synthetic/paper record carries a verified/executed label.",
            canonical({"class": row["class"], "status": row["status"], "outcome": row["outcome"]}),
            "Separate mechanism-test results from demo execution and official settlement.",
        )


def walk_records(obj: Any, location: str):
    if isinstance(obj, dict):
        yield location, obj
        for key, value in obj.items():
            yield from walk_records(value, f"{location}.{key}")
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from walk_records(value, f"{location}[{index}]")


def explicit_mock(record: dict) -> bool:
    """Look only at scalar fields so a mock sibling does not taint its parent."""
    scalar = {key: value for key, value in record.items() if not isinstance(value, (dict, list))}
    text = canonical(scalar).lower()
    return any(token in text for token in ("mock-sandbox", "mock_sandbox", "mock_market", "mock-exchange"))


def walk_records_with_context(obj: Any, location: str, inherited_mock: bool = False):
    """Yield records with mock provenance inherited from an immediate parent."""
    if isinstance(obj, dict):
        mock_context = inherited_mock or explicit_mock(obj)
        own_class = classify_record(obj)
        if mock_context and own_class == "unverified":
            own_class = "synthetic_mock"
        yield location, obj, own_class
        for key, value in obj.items():
            yield from walk_records_with_context(value, f"{location}.{key}", mock_context)
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from walk_records_with_context(value, f"{location}[{index}]", inherited_mock)


def sensitive_file(path: Path) -> bool:
    lowered = path.name.lower()
    return any(token in lowered for token in ("secret", "credential", "private_key", "private-key", ".pem", "source_probe", "auth-check", "auth_check"))


def audit_structured_file(path: Path, findings: Findings, trade_rows: list[dict], root: Path | None = None) -> dict:
    """Parse JSON/JSONL/CSV without modifying the source artifact."""
    root = (root or ROOT).resolve()
    path = path.resolve()
    result = {"file": str(path.relative_to(root)) if path.is_relative_to(root) else str(path),
              "records": 0, "parse_error": None}
    if sensitive_file(path):
        result["skipped"] = "sensitive-name exclusion"
        return result
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        result["parse_error"] = str(exc)
        return result
    if path.suffix.lower() == ".jsonl" and '"prev_hash"' in text:
        result["ledger"] = verify_jsonl_chain(path)
    if path.suffix.lower() == ".csv":
        try:
            rows = list(csv.DictReader(text.splitlines()))
        except csv.Error as exc:
            result["parse_error"] = str(exc)
            return result
        for index, row in enumerate(rows, 2):
            result["records"] += 1
            for location, record, record_class in walk_records_with_context(row, f"{path.name}:line{index}"):
                audit_record(record, location, findings, trade_rows, record_class)
        return result
    try:
        whole = json.loads(text)
    except json.JSONDecodeError:
        # Several repository artifacts use a .json suffix for JSONL.
        parsed_lines = []
        for line_number, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                parsed_lines.append((line_number, json.loads(line)))
            except json.JSONDecodeError as exc:
                result["parse_error"] = f"line {line_number}: {exc}"
                return result
        if parsed_lines and any(isinstance(obj, dict) and "prev_hash" in obj for _, obj in parsed_lines):
            result["ledger"] = verify_jsonl_chain(path)
        mock_hashes = {
            obj.get("hash") for _, obj in parsed_lines
            if isinstance(obj, dict) and isinstance(obj.get("payload"), dict)
            and explicit_mock(obj["payload"]) and obj.get("hash")
        }
        for line_number, obj in parsed_lines:
            result["records"] += 1
            payload = obj.get("payload") if isinstance(obj, dict) else None
            linked_mock = isinstance(payload, dict) and payload.get("sealed_pick_hash") in mock_hashes
            for location, record, record_class in walk_records_with_context(
                obj, f"{path.name}:line{line_number}", linked_mock
            ):
                audit_record(record, location, findings, trade_rows, record_class)
        return result
    result["records"] = 1
    for location, record, record_class in walk_records_with_context(whole, path.name):
        audit_record(record, location, findings, trade_rows, record_class)
    return result


def audit_markdown(path: Path, findings: Findings, root: Path | None = None) -> dict:
    root = (root or ROOT).resolve()
    path = path.resolve()
    result = {"file": str(path.relative_to(root)) if path.is_relative_to(root) else str(path),
              "lines": 0, "findings": 0}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        result["parse_error"] = str(exc)
        return result
    result["lines"] = len(lines)
    before = len(findings.rows)
    for index, line in enumerate(lines, 1):
        lower = line.lower()
        location = f"{path.name}:line{index}"
        if "seed-fixture://" in lower and "official" in lower and ("true" in lower or "pass" in lower):
            findings.add("MARKDOWN_SEED_OFFICIAL", "critical", location,
                         "Markdown pairs a seed fixture with an official/pass label.", line,
                         "Correct the provenance label and exclude the pick from live performance.")
        if "seed_fixture_synthetic" in lower and "verified final" in lower:
            findings.add("MARKDOWN_SYNTHETIC_VERIFIED_FINAL", "critical", location,
                         "Markdown calls a synthetic final verified.", line,
                         "Require an official final feed before settlement.")
        if "paper_unverified" in lower and "demo_verified" in lower:
            findings.add("MARKDOWN_PAPER_DEMO_MIX", "high", location,
                         "Markdown mixes paper and verified-demo labels in one record.", line,
                         "Keep execution classes separate.")
        if "backtest_synthetic" in lower and ("live-surface" in lower or "demo_verified" in lower):
            findings.add("MARKDOWN_BACKTEST_LIVE_MIX", "high", location,
                         "Markdown mixes synthetic backtest and live/demo labels.", line,
                         "Do not include synthetic PnL in live ROI.")
        if re.search(r"\bTRADE\b", line, re.I) and re.search(r"contracts\D{0,12}0(?:\D|$)", line, re.I):
            findings.add("MARKDOWN_ZERO_CONTRACT_TRADE", "high", location,
                         "Markdown trade row has zero contracts.", line,
                         "Classify as no-order evaluation.")
    # Catch the common multi-line report format: a trade heading followed by
    # edge/result lines.  This is heuristic and is labelled as such.
    for index, line in enumerate(lines):
        if not re.search(r"\*\*Trade\s+\d+", line, re.I):
            continue
        block = "\n".join(lines[index:index + 12])
        lower = block.lower()
        location = f"{path.name}:line{index + 1}"
        if re.search(r"edge[^\n]{0,80}-\d", lower) and "trade" in lower:
            findings.add("MARKDOWN_NEGATIVE_EDGE_TRADE", "high", location,
                         "Trade block reports negative edge while labelled TRADE.", excerpt(block, 400),
                         "Require positive net EV before entry.")
        if "paper_unverified" in lower and "demo_verified" in lower:
            findings.add("MARKDOWN_TRADE_CLASS_MIX", "high", location,
                         "Trade block mixes paper-unverified and demo-verified classes.", excerpt(block, 400),
                         "Assign exactly one execution class to each trade.")
    result["findings"] = len(findings.rows) - before
    # A report that explicitly combines surfaces is a useful integration flag,
    # even when individual rows do not contain the same line.
    whole = "\n".join(lines).lower()
    if "all-trades pnl" in whole and "synthetic backtest" in whole and "live surface" in whole:
        findings.add("MIXED_PERFORMANCE_HEADLINE", "high", path.name,
                     "Report headline combines synthetic and live-surface PnL.",
                     "All-trades P&L headline with separate synthetic/live surfaces",
                     "Publish separate verified-demo and synthetic totals; never add them.")
    return result


def quote_quality(bid: Any, ask: Any) -> str:
    b, a = as_float(bid), as_float(ask)
    if b is None or a is None:
        return "missing"
    if not (0 <= b <= 1 and 0 <= a <= 1):
        return "invalid"
    if a < b:
        return "crossed"
    if a == b:
        return "locked"
    if b == 0 and a == 1:
        return "zero_one_wide"
    if a - b > 0.10:
        return "wide"
    if b == 0 or a == 1:
        return "one_sided"
    return "two_sided"


def infer_market_kind(record: dict) -> str:
    explicit = record.get("market_kind")
    if explicit:
        return str(explicit)
    series = str(record.get("series_ticker") or "").upper()
    title = str(record.get("title") or "").lower()
    category = str(record.get("category") or record.get("league") or "").lower()
    if any(token in category for token in ("nba", "nfl", "ncaa", "basketball", "football")):
        if any(token in series for token in ("GAME", "MONEYLINE", "ML")):
            return "full_game_moneyline_inferred"
        if any(token in series for token in ("PROP", "AST", "PTS", "REB", "STL", "BLK", "3P", "YDS", "TD", "SACK")) \
                or any(token in title for token in (" over ", " under ", "points", "rebounds", "assists", "yards", "touchdown")):
            return "player_prop_or_total_inferred"
        return "sports_other_inferred"
    return "other"


def normalize_market(record: dict) -> dict:
    bid, ask = as_float(record.get("yes_bid")), as_float(record.get("yes_ask"))
    mid = as_float(record.get("yes_mid"))
    if mid is None and bid is not None and ask is not None:
        mid = (bid + ask) / 2
    retrieved = parse_time(record.get("retrieved_at"))
    close = parse_time(record.get("close_time"))
    return {
        "ticker": str(record.get("ticker") or ""),
        "series_ticker": str(record.get("series_ticker") or ""),
        "title": str(record.get("title") or ""),
        "category": str(record.get("category") or ""),
        "league": str(record.get("league") or ""),
        "market_kind": infer_market_kind(record),
        "yes_bid": bid,
        "yes_ask": ask,
        "yes_mid": mid,
        "last_price": as_float(record.get("last_price")),
        "open_interest": as_float(record.get("open_interest")),
        "volume": as_float(record.get("volume")),
        "close_time": record.get("close_time"),
        "retrieved_at": retrieved,
        "retrieved_utc": iso_utc(retrieved),
        "seconds_to_close": close - retrieved if close is not None and retrieved is not None else None,
        "source": str(record.get("source") or ""),
        "quote_quality": quote_quality(bid, ask),
    }


def linear_stats(points: list[dict]) -> dict:
    """Descriptive OLS price/time statistics with explicit inference guards."""
    points = sorted(points, key=lambda p: p["ts"])
    n = len(points)
    if n < 2:
        return {"n": n, "status": "insufficient_observations"}
    xs = [p["ts"] for p in points]
    ys = [p["price"] for p in points]
    x0, y0 = xs[0], ys[0]
    xbar, ybar = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - xbar) ** 2 for x in xs)
    syy = sum((y - ybar) ** 2 for y in ys)
    sxy = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    span = xs[-1] - xs[0]
    slope = sxy / sxx if sxx > 0 else None
    correlation = sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None
    residual = 0.0
    slope_z = None
    if slope is not None and n >= 3:
        residuals = [y - (ybar + slope * (x - xbar)) for x, y in zip(xs, ys)]
        residual = sum(r * r for r in residuals)
        if sxx > 0 and residual > 0:
            se = math.sqrt((residual / (n - 2)) / sxx)
            slope_z = slope / se if se > 0 else None
    r2 = correlation * correlation if correlation is not None else None
    inference_ready = n >= 30 and span >= 3600 and n >= 3 and slope is not None
    return {
        "n": n,
        "first_ts": x0,
        "last_ts": xs[-1],
        "first_utc": iso_utc(x0),
        "last_utc": iso_utc(xs[-1]),
        "span_seconds": span,
        "first_price": y0,
        "last_price": ys[-1],
        "net_change": ys[-1] - y0,
        "min_price": min(ys),
        "max_price": max(ys),
        "mean_price": statistics.mean(ys),
        "slope_usd_per_second": slope,
        "slope_usd_per_hour": slope * 3600 if slope is not None else None,
        "pearson_r": correlation,
        "r_squared": r2,
        "slope_z": slope_z,
        "residual_sum_squares": residual,
        "inference_ready": inference_ready,
        "status": "descriptive_only_insufficient_span_or_n" if not inference_ready else "descriptive_not_out_of_sample",
        "note": "OLS is descriptive; no causal/news attribution or out-of-sample claim.",
    }


def verify_jsonl_chain(path: Path) -> dict:
    """Verify only hash formats whose exact algorithm is implemented here."""
    try:
        entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {"path": str(path), "status": "unverified", "reason": str(exc)}
    if not entries:
        return {"path": str(path), "status": "empty", "entries": 0}
    first = entries[0]
    # Each tuple is (body builder, hash field).  Unknown formats are explicitly
    # unverified rather than being declared intact.
    algorithms = []
    if "entry_hash" in first:
        algorithms.append("entry_hash_chain")
    if "payload" in first and "kind" in first and "ts" in first and "hash" in first:
        algorithms.append("core_ledger")
    if "payload" in first and "kind" in first and "seq" in first and "ts" in first and "hash" in first:
        algorithms.append("body_with_seal_fields")
    if "payload" in first and "type" in first and "t_s" in first and "hash" in first:
        algorithms.append("payload_only")
    if "payload" in first and "type" in first and "ts" in first and "hash" in first:
        algorithms.append("entry_without_hash")
    if "payload" in first and "type" in first and "hash" in first:
        algorithms.append("body_without_seal")
    if "type" in first and "hash" in first and "prev_hash" in first:
        algorithms.append("body_without_seal")
    if not algorithms:
        return {"path": str(path), "status": "unverified", "entries": len(entries),
                "reason": "no supported hash-chain format detected"}
    # Try each candidate and require every row to match.  This avoids calling a
    # different implementation's chain broken merely because it uses another
    # documented canonicalization.
    errors = []
    for algorithm in algorithms:
        previous = GENESIS
        broken = None
        unhashed_fields: set[str] = set()
        for index, entry in enumerate(entries):
            if entry.get("prev_hash") != previous:
                broken = f"line {index + 1}: prev_hash mismatch"
                break
            if algorithm == "entry_hash_chain":
                body = {k: v for k, v in entry.items() if k != "entry_hash"}
                expected = hashlib.sha256(canonical(body).encode()).hexdigest()
                actual = entry.get("entry_hash")
            elif algorithm == "core_ledger":
                body = {k: entry[k] for k in ("kind", "ts", "payload", "prev_hash") if k in entry}
                expected = hashlib.sha256((previous + canonical(body)).encode()).hexdigest()
                actual = entry.get("hash")
            elif algorithm == "payload_only":
                body = entry.get("payload")
                expected = hashlib.sha256((previous + canonical(body)).encode()).hexdigest()
                actual = entry.get("hash")
            elif algorithm == "body_with_seal_fields":
                body = {k: v for k, v in entry.items() if k != "hash"}
                expected = hashlib.sha256((previous + canonical(body)).encode()).hexdigest()
                actual = entry.get("hash")
            elif algorithm == "entry_without_hash":
                body = {k: v for k, v in entry.items() if k != "hash"}
                expected = hashlib.sha256((previous + canonical(body)).encode()).hexdigest()
                actual = entry.get("hash")
            else:
                body = {k: v for k, v in entry.items() if k not in {"hash", "prev_hash", "sealed_at"}}
                expected = hashlib.sha256((previous + canonical(body)).encode()).hexdigest()
                actual = entry.get("hash")
            if isinstance(body, dict):
                covered_top_level = set(body) | ({"payload"} if algorithm == "payload_only" else set())
                unhashed_fields.update(
                    key for key in entry if key not in covered_top_level
                    and key not in {"hash", "entry_hash", "prev_hash"}
                )
            if actual != expected:
                broken = f"line {index + 1}: {algorithm} hash mismatch"
                break
            previous = actual
        if broken is None:
            excluded = sorted(unhashed_fields)
            return {"path": str(path),
                    "status": "verified_with_exclusions" if excluded else "verified",
                    "entries": len(entries), "algorithm": algorithm, "tip_hash": previous,
                    "unhashed_fields": excluded,
                    "coverage": ("hash body plus previous-hash link; listed envelope fields are not hashed"
                                 if excluded else "all entry fields except the hash; previous-hash link checked")}
        errors.append(broken)
    return {"path": str(path), "status": "failed", "entries": len(entries),
            "reason": "; ".join(errors)}


def verify_sqlite_ledger(conn: sqlite3.Connection, path: Path) -> dict:
    columns = [row[1] for row in conn.execute("PRAGMA table_info(ledger)")]
    if not columns:
        return {"path": str(path), "status": "not_present"}
    rows = [dict(row) for row in conn.execute("SELECT * FROM ledger ORDER BY seq")]
    if not rows:
        return {"path": str(path), "status": "empty", "entries": 0}
    if "entry_hash" in columns:
        previous = GENESIS
        for row in rows:
            if row["prev_hash"] != previous:
                return {"path": str(path), "status": "failed", "entries": len(rows),
                        "reason": f"prev_hash mismatch at seq {row['seq']}"}
            material = f"{row['prev_hash']}|{row['ts']:.6f}|{row['kind']}|{row['payload']}".encode()
            expected = hashlib.sha256(material).hexdigest()
            if expected != row["entry_hash"]:
                return {"path": str(path), "status": "failed", "entries": len(rows),
                        "reason": f"entry_hash mismatch at seq {row['seq']}"}
            previous = row["entry_hash"]
        return {"path": str(path), "status": "verified", "entries": len(rows), "algorithm": "sqlite_v1",
                "tip_hash": previous}
    if "payload_json" in columns and "ref" in columns and "hash" in columns:
        previous = GENESIS
        for row in rows:
            body = {"ts": row["ts"], "kind": row["kind"], "ref": row["ref"],
                    "payload": json.loads(row["payload_json"]), "prev_hash": row["prev_hash"]}
            expected = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
            if row["prev_hash"] != previous or expected != row["hash"]:
                return {"path": str(path), "status": "failed", "entries": len(rows),
                        "reason": f"ledger mismatch at seq {row['seq']}"}
            previous = row["hash"]
        return {"path": str(path), "status": "verified", "entries": len(rows), "algorithm": "arena_d6aa_sqlite",
                "tip_hash": previous}
    return {"path": str(path), "status": "unverified", "entries": len(rows),
            "reason": "SQLite ledger schema is not supported by this audit"}


def audit_sqlite(path: Path, findings: Findings, trade_rows: list[dict]) -> dict:
    result: dict[str, Any] = {"path": str(path), "exists": path.exists()}
    if not path.exists():
        result["status"] = "missing"
        return result
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
    except sqlite3.Error as exc:
        result["status"] = "error"
        result["error"] = str(exc)
        return result
    try:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        result["tables"] = {table: conn.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0] for table in tables}
        result["ledger"] = verify_sqlite_ledger(conn, path)
        if "markets" in tables:
            markets = [normalize_market(dict(row)) for row in conn.execute("SELECT * FROM markets")]
            result["markets"] = markets
            for market in markets:
                if market["seconds_to_close"] is not None and market["seconds_to_close"] < 0:
                    findings.add(
                        "MARKET_CLOSE_BEFORE_RETRIEVAL", "high", f"{path.name}:markets:{market['ticker']}",
                        "Stored market close time precedes its retrieval timestamp.",
                        canonical({"ticker": market["ticker"], "close_time": market["close_time"],
                                   "retrieved_utc": market["retrieved_utc"],
                                   "seconds_to_close": market["seconds_to_close"]}),
                        "Treat seconds-to-close and quote freshness as invalid until the source timestamps are reconciled.",
                    )
        if "price_ticks" in tables:
            ticks = [dict(row) for row in conn.execute("SELECT * FROM price_ticks")]
            result["price_ticks"] = ticks
        if "price_moves" in tables:
            result["price_moves"] = [dict(row) for row in conn.execute("SELECT * FROM price_moves")]
        if "trades" in tables:
            for row in conn.execute("SELECT * FROM trades"):
                record = dict(row)
                location = f"{path.name}:trades[{record.get('id', '?')}]"
                audit_record(record, location, findings, trade_rows)
                result.setdefault("trade_records", 0)
                result["trade_records"] += 1
        if "finals" in tables:
            for row in conn.execute("SELECT * FROM finals"):
                record = dict(row)
                if SYNTHETIC_RE.search(str(record.get("source", ""))):
                    findings.add("SYNTHETIC_FINAL_IN_LEDGER", "high", f"{path.name}:finals[{record.get('game_id')}]",
                                 "Synthetic final is present in a settlement-results table.", canonical(record)[:400],
                                 "Do not settle or rank a trade from this row; replace with an official final and hash.")
        if "signals" in tables and "validation_gates" in tables:
            gate_rows = defaultdict(list)
            for row in conn.execute("SELECT * FROM validation_gates"):
                gate_rows[row["signal_id"]].append(dict(row))
            for row in conn.execute("SELECT * FROM signals"):
                signal = dict(row)
                gates = gate_rows[signal["id"]]
                passed = sum(bool(g["passed"]) for g in gates)
                fraction = passed / len(gates) if gates else 0
                decision = str(signal.get("decision", "")).upper()
                if decision in TRADE_DECISIONS and (fraction < 0.75 or any(
                    not bool(g["passed"]) and HARD_GATE_RE.search(g["gate_name"]) for g in gates
                )):
                    findings.add("DB_GATE_VETO_BYPASS", "critical", f"{path.name}:signals[{signal['id']}]",
                                 "Stored signal allows a trade despite gate threshold/hard failure.",
                                 canonical({"decision": decision, "passed": passed, "total": len(gates)}),
                                 "Block the signal and preserve the gate evidence.")
                result.setdefault("signal_gate_checks", 0)
                result["signal_gate_checks"] += 1
        result["status"] = "ok"
    except (sqlite3.Error, ValueError, TypeError, json.JSONDecodeError) as exc:
        result["status"] = "error"
        result["error"] = str(exc)
    finally:
        conn.close()
    return result


def category_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def requested_category_coverage(demo_markets: list[dict]) -> list[dict]:
    """Exact stored category labels only; do not infer coverage from 'Other'."""
    output = []
    for label, aliases in REQUESTED_CATEGORY_ALIASES.items():
        normalized = {category_key(alias) for alias in aliases}
        count = sum(category_key(market.get("category")) in normalized for market in demo_markets)
        output.append({"category": label, "exact_label_markets": count,
                       "interpretation": "exact stored category label; Other is not inferred"})
    return output


def market_summary(markets: list[dict]) -> dict:
    demo = [m for m in markets if m["source"].lower() == "kalshi_demo"]
    synthetic = [m for m in markets if m["source"].lower() != "kalshi_demo"]
    def coverage(rows: list[dict], key: str) -> list[dict]:
        groups = defaultdict(list)
        for row in rows:
            groups[row.get(key) or "(unspecified)"].append(row)
        output = []
        for name, items in groups.items():
            output.append({
                key: name,
                "markets": len(items),
                "valid_quotes": sum(m["quote_quality"] not in {"missing", "invalid", "crossed", "locked"} for m in items),
                "two_sided": sum(m["quote_quality"] == "two_sided" for m in items),
                "zero_one_wide": sum(m["quote_quality"] == "zero_one_wide" for m in items),
                "open_interest_markets": sum((m["open_interest"] or 0) > 0 for m in items),
            })
        return sorted(output, key=lambda row: (-row["markets"], row[key]))
    return {
        "total": len(markets),
        "stored_demo": len(demo),
        "synthetic_or_other": len(synthetic),
        "quote_quality": dict(Counter(m["quote_quality"] for m in demo)),
        "by_category": coverage(demo, "category"),
        "by_league": coverage(demo, "league"),
        "by_kind": coverage(demo, "market_kind"),
        "requested_categories": requested_category_coverage(demo),
        "demo_markets": demo,
        "synthetic_markets": synthetic,
    }


def time_series_summary(ticks: list[dict], markets: list[dict]) -> dict:
    close_by_ticker = {m["ticker"]: parse_time(m["close_time"]) for m in markets}
    groups = defaultdict(list)
    jump_groups = defaultdict(list)
    jumps = []
    demo_ticks = 0
    wide_excluded = 0
    locked_excluded = 0
    for tick in ticks:
        source = str(tick.get("source") or "")
        if source.lower() != "kalshi_demo":
            continue
        demo_ticks += 1
        ticker = str(tick.get("ticker") or "")
        ts = as_float(tick.get("ts"))
        bid, ask = as_float(tick.get("yes_bid")), as_float(tick.get("yes_ask"))
        quality = quote_quality(bid, ask)
        mid = as_float(tick.get("yes_mid"))
        if mid is None and bid is not None and ask is not None:
            mid = (bid + ask) / 2
        if quality in {"wide", "zero_one_wide"}:
            wide_excluded += 1
        if quality in {"locked", "missing", "invalid", "crossed"}:
            locked_excluded += 1
        if ts is None or mid is None or quality in {"missing", "invalid", "crossed", "locked"}:
            continue
        jump_groups[ticker].append({"ts": ts, "price": mid, "quality": quality})
        # Wide and locked books are not used to fit a price/time slope.  They
        # remain visible in the market extract and in explicitly labelled jump
        # diagnostics, but a 0/1 mid is not treated as a reliable tradable price.
        if quality not in {"two_sided", "one_sided"}:
            continue
        close = close_by_ticker.get(ticker)
        seconds_to_close = as_float(tick.get("seconds_to_close"))
        if seconds_to_close is None and close is not None:
            seconds_to_close = close - ts
        groups[ticker].append({"ts": ts, "price": mid, "bid": bid, "ask": ask,
                               "quality": quality, "seconds_to_close": seconds_to_close})
    stats = []
    for ticker, points in groups.items():
        points.sort(key=lambda p: p["ts"])
        stat = linear_stats(points)
        stat["ticker"] = ticker
        stat["quote_quality"] = dict(Counter(p["quality"] for p in points))
        stats.append(stat)
    for ticker, points in jump_groups.items():
        points.sort(key=lambda p: p["ts"])
        for previous, current in zip(points, points[1:]):
            dt = current["ts"] - previous["ts"]
            delta = current["price"] - previous["price"]
            if dt > 0 and abs(delta) >= 0.10:
                jumps.append({
                    "ticker": ticker, "from_price": previous["price"], "to_price": current["price"],
                    "delta_usd": delta, "window_seconds": dt, "start_utc": iso_utc(previous["ts"]),
                    "end_utc": iso_utc(current["ts"]), "direction": "UP" if delta > 0 else "DOWN",
                    "quote_quality": f"{previous['quality']}->{current['quality']}",
                    "slope_eligible": previous["quality"] in {"two_sided", "one_sided"}
                                      and current["quality"] in {"two_sided", "one_sided"},
                    "news_attribution": "not_verified_by_this_audit",
                })
    stats.sort(key=lambda row: (-row.get("n", 0), -(row.get("span_seconds") or 0),
                                -abs(row.get("net_change") or 0), row["ticker"]))
    jumps.sort(key=lambda row: (-abs(row["delta_usd"]), row["ticker"]))
    return {"series": stats, "jumps": jumps,
            "demo_ticks": demo_ticks,
            "wide_ticks_excluded_from_slopes": wide_excluded,
            "locked_or_invalid_ticks_excluded": locked_excluded,
            "inference_ready_count": sum(bool(s.get("inference_ready")) for s in stats),
            "series_with_at_least_two": sum(s.get("n", 0) >= 2 for s in stats),
            "series_with_three_plus": sum(s.get("n", 0) >= 3 for s in stats),
            "series_with_span_one_hour": sum((s.get("span_seconds") or 0) >= 3600 for s in stats),
            "max_observations": max((s.get("n", 0) for s in stats), default=0),
            "reliable_jump_count": sum(bool(j.get("slope_eligible")) for j in jumps)}


def dedupe_trade_rows(rows: list[dict]) -> list[dict]:
    unique: dict[str, dict] = {}
    for row in rows:
        identity = canonical({k: row.get(k) for k in (
            "ticker", "event_id", "record_id", "observed_at", "decision", "side", "price_usd",
            "contracts", "units", "unit_dollars", "stake_usd", "notional_usd", "strategy",
            "status", "outcome", "pnl_usd", "class", "verified_fill", "verified_official_settlement")})
        digest = hashlib.sha256(identity.encode()).hexdigest()
        if digest not in unique:
            unique[digest] = dict(row)
        else:
            unique[digest].setdefault("duplicate_locations", []).append(row["record_path"])
    return list(unique.values())


def performance_summary(rows: list[dict]) -> dict:
    eligible = [r for r in rows if r["eligible_verified_demo"]]
    settled = [r for r in eligible if r["pnl_usd"] is not None and r["outcome"]]
    by_event = defaultdict(list)
    for row in settled:
        by_event[row["event_type"] or "(unspecified)"].append(row)
    event_ranking = []
    for event, items in by_event.items():
        stake = sum((r["contracts"] or 0) * (r["price_usd"] or 0) for r in items)
        pnl = sum(r["pnl_usd"] or 0 for r in items)
        event_ranking.append({"event_type": event, "settled": len(items), "pnl_usd": pnl,
                              "roi": pnl / stake if stake > 0 else None})
    event_ranking.sort(key=lambda r: (r["roi"] is None, -(r["roi"] or 0)))
    ranked = sorted(settled, key=lambda r: (r["pnl_usd"] or 0), reverse=True)
    return {
        "unique_trade_records": len(rows),
        "class_counts": dict(Counter(r["class"] for r in rows)),
        "verified_demo_fills": sum(r["verified_fill"] and r["class"] == "stored_demo_snapshot" for r in rows),
        "verified_official_settlements": sum(r["verified_official_settlement"] and r["class"] == "stored_demo_snapshot" for r in rows),
        "eligible_verified_demo_settled": len(settled),
        "best_trades": ranked,
        "event_type_ranking": event_ranking,
        "correlations": correlation_summary(rows),
        "suppression_note": "Synthetic, paper, replay, accepted-but-unfilled, and unverified records are not performance evidence.",
    }


def correlation_summary(rows: list[dict]) -> list[dict]:
    """Correlations use eligible settled demo rows only and require n>=3."""
    settled = [row for row in rows if row["eligible_verified_demo"] and row["pnl_usd"] is not None
               and row["outcome"]]

    def outcome_value(row: dict) -> float | None:
        value = row["outcome"].strip().lower()
        if value in {"yes", "win", "won", "true", "1"}:
            return 1.0
        if value in {"no", "lose", "lost", "false", "0"}:
            return 0.0
        return None

    pairs = [
        ("gate pass fraction vs win", "gate_pass_fraction", "outcome"),
        ("entry price USD vs PnL USD", "price_usd", "pnl_usd"),
        ("units vs PnL USD", "units", "pnl_usd"),
    ]
    output = []
    for label, x_key, y_key in pairs:
        values = []
        for row in settled:
            x = outcome_value(row) if y_key == "outcome" else row.get(y_key)
            y = row.get(x_key)
            if x is not None and y is not None:
                values.append((float(y), float(x)))
        if len(values) < 3:
            output.append({"relationship": label, "n": len(values), "pearson_r": None,
                           "status": "insufficient_eligible_settled_sample"})
            continue
        xs = [value[0] for value in values]
        ys = [value[1] for value in values]
        xbar, ybar = statistics.mean(xs), statistics.mean(ys)
        sxx = sum((x - xbar) ** 2 for x in xs)
        syy = sum((y - ybar) ** 2 for y in ys)
        if sxx <= 0 or syy <= 0:
            output.append({"relationship": label, "n": len(values), "pearson_r": None,
                           "status": "undefined_zero_variance"})
            continue
        r = sum((x - xbar) * (y - ybar) for x, y in values) / math.sqrt(sxx * syy)
        output.append({"relationship": label, "n": len(values), "pearson_r": r,
                       "status": "descriptive_only_not_out_of_sample"})
    return output


def unit_summary(rows: list[dict]) -> dict:
    """Summarize sizing without assuming that legacy unit dollars are comparable."""
    groups = defaultdict(list)
    for row in rows:
        if row.get("units") is not None:
            groups[row["class"]].append(row)
    output = {}
    for cls, items in groups.items():
        values = [row["units"] for row in items]
        unit_dollars = sorted({row["unit_dollars"] for row in items if row.get("unit_dollars") is not None})
        over_one = [row for row in items if row["units"] > 1.0]
        mismatches = []
        for row in items:
            calculated = row.get("calculated_notional_usd")
            declared = row.get("declared_notional_usd")
            stake = row.get("stake_usd")
            if calculated is not None and declared is not None and abs(calculated - declared) > 0.05:
                mismatches.append(row["record_path"])
            elif calculated is not None and stake is not None and abs(calculated - stake) > 0.05:
                mismatches.append(row["record_path"])
        output[cls] = {
            "n": len(items), "min": min(values), "max": max(values),
            "over_one_unit": len(over_one),
            "over_one_unit_records": [row["record_path"] for row in over_one],
            "non_positive_units": sum(value <= 0 for value in values),
            "unit_dollars": unit_dollars,
            "missing_unit_dollars": sum(row.get("unit_dollars") is None for row in items),
            "notional_mismatch_records": mismatches,
        }
    return output


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            output_row = {}
            for key in fields:
                value = row.get(key)
                if value is None:
                    value = ""
                elif isinstance(value, (dict, list)):
                    value = canonical(value)
                output_row[key] = value
            writer.writerow(output_row)


def market_report_rows(markets: list[dict], limit_per_group: int = 6) -> list[dict]:
    groups = defaultdict(list)
    quality_rank = {"two_sided": 0, "one_sided": 1, "wide": 2, "zero_one_wide": 3,
                    "locked": 4, "missing": 5, "invalid": 6, "crossed": 7}
    for market in markets:
        if market["source"].lower() != "kalshi_demo":
            continue
        key = (market["league"] or market["category"] or "Other", market["market_kind"])
        groups[key].append(market)
    selected = []
    for key, items in groups.items():
        # Show usable prices first; locked rows are included only to make missing
        # coverage visible, never to imply a tradable quote.
        items.sort(key=lambda m: (quality_rank.get(m["quote_quality"], 9),
                                  -(m["open_interest"] or 0), m["ticker"]))
        selected.extend(items[:limit_per_group])
    selected.sort(key=lambda m: (m["league"] or m["category"] or "Other", m["market_kind"],
                                 quality_rank.get(m["quote_quality"], 9), m["ticker"]))
    return selected


def render_report(result: dict) -> str:
    generated = result["generated_at"]
    findings = result["findings"]
    performance = result["performance"]
    market = result["market"]
    lines = [
        "# Branch-local provenance, market & trade-integrity audit",
        "",
        f"_Session `{SESSION}` · generated {generated} · read-only audit_",
        "",
        "> **No orders were placed.** Stored `kalshi_demo` rows are snapshots, not a new live verification. "
        "Synthetic, paper, replay, and unverified records are excluded from verified-demo performance rankings.",
        "",
        "## Headline",
        "",
        "| Check | Result |",
        "|---|---:|",
        f"| Stored demo market snapshots | {market['stored_demo']} |",
        f"| Stored demo price ticks | {result['tick_count']} |",
        f"| Inputs changed/new during audit | {len(result.get('input_changes', {}).get('changed', []))} / {len(result.get('input_changes', {}).get('new', []))} |",
        f"| Wide/locked ticks excluded from slope fitting | {result['time_price'].get('wide_ticks_excluded_from_slopes', 0)} / {result['time_price'].get('locked_or_invalid_ticks_excluded', 0)} |",
        f"| Price/time series with >=2 usable observations | {result['time_price']['series_with_at_least_two']} |",
        f"| Maximum observations in one usable series | {result['time_price'].get('max_observations', 0)} |",
        f"| Series eligible for even descriptive slope inference (n>=30, span>=1h) | {result['time_price']['inference_ready_count']} |",
        f"| Unique trade-like records audited | {performance['unique_trade_records']} |",
        f"| Explicit verified demo fills | {performance['verified_demo_fills']} |",
        f"| Eligible settled verified-demo trades | {performance['eligible_verified_demo_settled']} |",
        f"| Critical findings | {findings['counts'].get('critical', 0)} |",
        f"| High findings | {findings['counts'].get('high', 0)} |",
        f"| Review findings | {findings['counts'].get('review', 0)} |",
        "",
        "**Verified-demo best-trade and event-type rankings are intentionally empty when the eligible count is zero.** "
        "Synthetic ROI is not a substitute for demo performance.",
        "",
        "## Provenance and database coverage",
        "",
        "| Database | Status | Tables / records | Ledger verification |",
        "|---|---|---|---|",
    ]
    for db in result["databases"]:
        tables = db.get("tables", {})
        table_text = ", ".join(f"{k}={v}" for k, v in sorted(tables.items())) or "—"
        ledger = db.get("ledger", {})
        lines.append(f"| `{db['path']}` | {db.get('status', 'missing')} | {table_text} | {ledger.get('status', '—')} "
                     f"({ledger.get('entries', ledger.get('rows', '—'))}) |")
    file_ledgers = [row for row in result["structured_files"] if row.get("ledger")]
    if file_ledgers:
        lines += [
            "",
            "### File-based hash-chain verification",
            "",
            "| File | Status | Entries | Algorithm / coverage / reason |",
            "|---|---|---:|---|",
        ]
        for row in file_ledgers:
            ledger = row["ledger"]
            coverage = ledger.get("coverage") or ledger.get("reason") or "—"
            if ledger.get("unhashed_fields"):
                coverage += "; unhashed: " + ", ".join(ledger["unhashed_fields"])
            lines.append(f"| `{row['file']}` | {ledger.get('status')} | {ledger.get('entries', '—')} | "
                         f"{ledger.get('algorithm') or '—'} — {coverage} |")
    input_changes = result.get("input_changes", {"changed": [], "new": []})
    lines += [
        "",
        "### Input snapshot integrity",
        "",
        f"Hashed inputs at audit start: **{len(result.get('input_manifest', {}))}**. "
        f"Changed/unavailable during the run: **{len(input_changes.get('changed', []))}**; "
        f"new during the run and excluded from this snapshot: **{len(input_changes.get('new', []))}**.",
        "",
    ]
    if input_changes.get("changed"):
        lines += ["| Changed input | Before status/hash | After status/hash |", "|---|---|---|"]
        for change in input_changes["changed"][:30]:
            before = change.get("before", {})
            after = change.get("after", {})
            lines.append(f"| `{change['path']}` | {before.get('status', '—')} / {str(before.get('sha256', '—'))[:12]} | "
                         f"{after.get('status', '—')} / {str(after.get('sha256', '—'))[:12]} |")
    if input_changes.get("new"):
        lines += ["", "New inputs excluded from this run: " + ", ".join(f"`{path}`" for path in input_changes["new"][:30])]
    lines += [
        "",
        "The audit does not treat a source string such as `kalshi_demo` as proof that a quote was fetched in this session. "
        "It preserves the source label and marks the snapshot accordingly.",
        "",
        "## Stored demo market coverage",
        "",
        "### By league",
        "",
        "| League | Markets | Valid non-locked quotes | Two-sided | 0/1 wide | With open interest |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in market["by_league"]:
        lines.append(f"| {row['league']} | {row['markets']} | {row['valid_quotes']} | {row['two_sided']} | "
                     f"{row['zero_one_wide']} | {row['open_interest_markets']} |")
    lines += [
        "",
        "### By category",
        "",
        "| Category | Markets | Valid non-locked quotes | Two-sided | 0/1 wide | With open interest |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in market["by_category"]:
        lines.append(f"| {row['category']} | {row['markets']} | {row['valid_quotes']} | {row['two_sided']} | "
                     f"{row['zero_one_wide']} | {row['open_interest_markets']} |")
    lines += [
        "",
        "### Requested category label coverage",
        "",
        "Counts below use exact stored category labels (including common sports aliases). `Other` is not guessed into a requested category; a zero means no exact label in this snapshot, not proof that no related market exists elsewhere.",
        "",
        "| Requested category | Exact-label markets | Interpretation |",
        "|---|---:|---|",
    ]
    for row in market["requested_categories"]:
        lines.append(f"| {row['category']} | {row['exact_label_markets']} | {row['interpretation']} |")
    lines += [
        "",
        "### Sports/full-game and prop snapshot (price USD; time in seconds)",
        "",
        "Kind inference is labelled `inferred` because the stored rows have no normalized market kind. "
        "`seconds_to_close` is close time minus retrieval time; epoch UTC is also shown. Zero/one and one-sided quotes are retained but flagged.",
        "",
        "| League | Kind | Ticker | Title | Bid | Ask | Mid | OI | Retrieved UTC | Seconds to close | Quote quality |",
        "|---|---|---|---|---:|---:|---:|---:|---|---:|---|",
    ]
    for row in result["market_report_rows"]:
        lines.append("| {league} | {kind} | `{ticker}` | {title} | {bid} | {ask} | {mid} | {oi} | {retrieved} | {seconds} | {quality} |".format(
            league=row["league"] or row["category"] or "Other", kind=row["market_kind"], ticker=row["ticker"],
            title=excerpt(row["title"], 75), bid=row["yes_bid"], ask=row["yes_ask"], mid=row["yes_mid"],
            oi=row["open_interest"], retrieved=row["retrieved_utc"], seconds=round(row["seconds_to_close"], 3)
            if row["seconds_to_close"] is not None else "", quality=row["quote_quality"]))
    lines += [
        "",
        "The companion markets CSV contains the normalized stored-demo rows used for this table. Synthetic rows are not presented as live markets.",
        "",
        "## Price × time",
        "",
        "Only stored `kalshi_demo` ticks are used. A slope is not called statistically established when there are fewer than 30 observations or less than one hour of span.",
        "",
        "| Ticker | n | Span (s) | First UTC | Last UTC | Δ price USD | Slope USD/hour | Pearson r | Slope z | Status |",
        "|---|---:|---:|---|---|---:|---:|---:|---:|---|",
    ]
    report_series = sorted(result["time_price"]["series"],
                           key=lambda row: (-abs(row.get("net_change") or 0), -row.get("n", 0),
                                            -(row.get("span_seconds") or 0), row["ticker"]))[:30]
    for row in report_series:
        lines.append("| `{ticker}` | {n} | {span} | {first} | {last} | {delta} | {slope} | {r} | {z} | {status} |".format(
            ticker=row["ticker"], n=row.get("n", 0), span=round(row.get("span_seconds") or 0, 3),
            first=row.get("first_utc") or "", last=row.get("last_utc") or "",
            delta=round(row["net_change"], 4) if row.get("net_change") is not None else "",
            slope=round(row["slope_usd_per_hour"], 6) if row.get("slope_usd_per_hour") is not None else "not estimable",
            r=round(row["pearson_r"], 4) if row.get("pearson_r") is not None else "n/a",
            z=round(row["slope_z"], 3) if row.get("slope_z") is not None else "n/a", status=row.get("status", "")))
    lines += [
        "",
        f"Detected stored-demo jumps of at least $0.10: **{len(result['time_price']['jumps'])}**; "
        f"only **{result['time_price'].get('reliable_jump_count', 0)}** have two slope-eligible endpoint quotes. "
        "These are price movements only; this audit does not attribute them to news without a verified article and timestamp. "
        "Wide-book transitions are flagged for raw-book review, not presented as reliable tradable jumps.",
        "",
        "| Ticker | From → to USD | Δ USD | Window seconds | Start UTC | End UTC | Quote quality | News attribution |",
        "|---|---:|---:|---:|---|---|---|---|",
    ]
    for row in result["time_price"]["jumps"][:30]:
        lines.append(f"| `{row['ticker']}` | {row['from_price']:.4f} → {row['to_price']:.4f} | {row['delta_usd']:+.4f} | "
                     f"{row['window_seconds']:.3f} | {row['start_utc']} | {row['end_utc']} | {row.get('quote_quality', '')} | "
                     f"{row['news_attribution']} |")
    if result.get("stored_price_moves"):
        lines += [
            "",
            "### Stored jump register (prior collector output; not independently re-fetched)",
            "",
            "| Ticker | From → to USD | Δ USD | Timestamp | News status |",
            "|---|---:|---:|---|---|",
        ]
        for row in result["stored_price_moves"]:
            lines.append(f"| `{row.get('ticker', '')}` | {row.get('from_price', '')} → {row.get('to_price', '')} | "
                         f"{row.get('move_usd', '')} | {iso_utc(row.get('ts')) or row.get('ts', '')} | {row.get('news_status', '')} |")
    lines += [
        "",
        "## Trade analysis & strategy research",
        "",
        "### Eligible verified-demo performance",
        "",
        "| Rank | Ticker | Event type | Side | Price USD | Contracts | PnL USD | ROI |",
        "|---:|---|---|---|---:|---:|---:|---:|",
    ]
    if performance["best_trades"]:
        for index, row in enumerate(performance["best_trades"], 1):
            stake = (row["contracts"] or 0) * (row["price_usd"] or 0)
            roi = row["pnl_usd"] / stake if stake else None
            lines.append(f"| {index} | `{row['ticker']}` | {row['event_type']} | {row['side']} | {row['price_usd']} | "
                         f"{row['contracts']} | {row['pnl_usd']} | {roi if roi is not None else 'n/a'} |")
    else:
        lines.append("| — | No eligible verified-demo settled trades | — | — | — | — | — | — |")
    lines += [
        "",
        "### Event-type ranking",
        "",
        "| Event type | Settled n | PnL USD | ROI |",
        "|---|---:|---:|---:|",
    ]
    if performance["event_type_ranking"]:
        for row in performance["event_type_ranking"]:
            lines.append(f"| {row['event_type']} | {row['settled']} | {row['pnl_usd']} | {row['roi'] if row['roi'] is not None else 'n/a'} |")
    else:
        lines.append("| No eligible event type | 0 | — | — |")
    lines += [
        "",
        "### Correlations (eligible verified-demo settled sample only)",
        "",
        "No synthetic/paper correlation is used as live performance evidence. Pearson r requires at least three eligible settled observations and non-zero variance; otherwise it is not estimable.",
        "",
        "| Relationship | n | Pearson r | Status |",
        "|---|---:|---:|---|",
    ]
    for row in performance["correlations"]:
        r = round(row["pearson_r"], 4) if row["pearson_r"] is not None else "n/a"
        lines.append(f"| {row['relationship']} | {row['n']} | {r} | {row['status']} |")
    lines += [
        "",
        "### Trade-class accounting (not performance)",
        "",
        "| Class | Unique records |",
        "|---|---:|",
    ]
    for key, value in sorted(performance["class_counts"].items()):
        lines.append(f"| {key} | {value} |")
    lines += [
        "",
        "The companion trade-audit CSV lists every parsed trade-like record, its class, entry/exit fields available in the source, and the exact reason it is excluded from verified-demo performance.",
        "",
        "## Validation gates and 1-unit sizing",
        "",
        "| Check | Result |",
        "|---|---:|",
        f"| Signal/gate consistency checks in primary DB | {result['primary_signal_gate_checks']} |",
        f"| Records above 1.0 unit (legacy review) | {sum(v['over_one_unit'] for v in result['units'].values())} |",
        f"| Replay-waiver allowed-trade findings | {sum(f['rule'] == 'REPLAY_WAIVER_ALLOWS_TRADE' for f in findings['rows'])} |",
        f"| Below-75%/hard-gate bypass findings | {sum(f['rule'] in {'TRADE_BELOW_75_PERCENT', 'HARD_GATE_VETO_BYPASSED', 'DB_GATE_VETO_BYPASS'} for f in findings['rows'])} |",
        f"| Gate-fraction mismatches | {sum(f['rule'] == 'GATE_FRACTION_MISMATCH' for f in findings['rows'])} |",
        f"| Size/notional mismatches | {sum(f['rule'] == 'SIZE_NOTIONAL_MISMATCH' for f in findings['rows'])} |",
        "",
        "### Sizing by provenance class",
        "",
        "Unit-dollar values are reported as stored; they are not silently harmonized. A class with multiple values or missing unit dollars is not comparable to another class without a frozen definition.",
        "",
        "| Class | Sized records | Min units | Max units | >1 unit | Unit-$ values | Non-positive | Notional mismatches |",
        "|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    for cls, row in sorted(result["units"].items()):
        lines.append(f"| {cls} | {row['n']} | {row['min']} | {row['max']} | {row['over_one_unit']} | "
                     f"{', '.join(str(v) for v in row['unit_dollars']) or 'not recorded'} | "
                     f"{row['non_positive_units']} | {len(row['notional_mismatch_records'])} |")
    lines += [
        "",
        "The v2 confidence ladder must be frozen before a new strategy is used: 1.0 / 0.5 / 0.25 / 0 units, with no order above 1.0 unit unless a separately pre-registered legacy strategy explicitly says otherwise. "
        "This audit flags rather than silently rewrites legacy records.",
        "",
        "## Findings for manual review",
        "",
        "| Severity | Rule | Count | Example location |",
        "|---|---|---:|---|",
    ]
    grouped = defaultdict(list)
    for row in findings["rows"]:
        grouped[(row["severity"], row["rule"])].append(row)
    for (severity, rule), rows in sorted(grouped.items(), key=lambda item: (item[0][0], item[0][1])):
        lines.append(f"| {severity} | `{rule}` | {len(rows)} | `{excerpt(rows[0]['location'], 100)}` |")
    lines += [
        "",
        "### Detailed high/critical evidence",
        "",
    ]
    detailed = [row for row in findings["rows"] if row["severity"] in {"critical", "high"}]
    if not detailed:
        lines.append("_No high or critical findings in the parsed artifacts._")
    for row in detailed[:120]:
        lines += [
            f"- **{row['severity'].upper()} · `{row['rule']}` · `{row['location']}`** — {row['summary']}",
            f"  - Evidence: {row['evidence'] or 'see source record'}",
            f"  - Action: {row['recommendation'] or 'Review the source and integration owner.'}",
        ]
    if len(detailed) > 120:
        lines.append(f"_… {len(detailed) - 120} additional high/critical findings are in the findings CSV._")
    lines += [
        "",
        "## Questions that would most improve performance",
        "",
        "1. How many verified demo fills, with official settlements, exist per strategy after duplicates are removed?",
        "2. Does estimator disagreement predict calibration error on held-out verified settlements?",
        "3. Which individual gate has positive out-of-sample lift after hard gates are enforced?",
        "4. Does the market-anchored blend beat model-only and market-only log-loss out of sample?",
        "5. Are rest, travel, and injury-minute adjustments calibrated against official game flows?",
        "6. Does joint parlay simulation with measured rho beat the naive product out of sample?",
        "7. Do verified news-linked jumps predict subsequent price reversion or continuation?",
        "8. What is the minimum settled sample size needed before changing the 75% threshold?",
        "9. Do actual demo fees and spreads match the fee model used in expected value?",
        "10. Can synthetic replay waivers be isolated completely from every live execution and ROI surface?",
        "",
        "## Limitations / flagged for review",
        "",
        "- This session performed a read-only local audit; it did not independently re-fetch Kalshi, ESPN, NBA, NCAA, NWS, or news sources. The input manifest records hashes; changed/new inputs are flagged and require a fresh run.",
        "- Stored source labels and order IDs are evidence of a prior record, not a fresh verification in this session.",
        "- JSON/CSV parsing covers structured artifacts; Markdown checks are heuristic and do not reconstruct every historical trade.",
        "- Hash-chain verification is reported only for formats implemented here. `unverified` is not a claim that a chain is intact; `verified_with_exclusions` means the listed envelope fields are outside the hash body.",
        "- Credential values are not included in audit outputs; sensitive-looking files and records are excluded from structured findings.",
        "- No real-money or demo order was sent, and no shared output was modified.",
        "",
        "## Integration recommendations",
        "",
        "1. Integration owner: publish separate `verified_demo`, `paper`, `synthetic_backtest`, and `synthetic_seed` surfaces.",
        "2. Integration owner: suppress synthetic/paper PnL from all-trades ROI and best-event rankings.",
        "3. Integration owner: make official provenance a non-waivable hard gate for live orders and settlements.",
        "4. Integration owner: reconcile unit caps and strategy versions before promoting any legacy backtest.",
        "5. Next research cycle: collect a longer, timestamped demo tick series before fitting price/time slopes or news causal claims.",
        "",
    ]
    return "\n".join(lines)


def artifact_files(root: Path, output_dir: Path | None = None) -> list[Path]:
    """Find read-only JSON/JSONL/CSV artifacts without entering VCS/env trees."""
    root = root.resolve()
    excluded_dirs = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache", ".mypy_cache"}
    output_dir = (output_dir or Path(__file__).resolve().parent).resolve()
    files: list[Path] = []
    for directory, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in excluded_dirs]
        for filename in filenames:
            path = Path(directory) / filename
            if path.suffix.lower() not in {".json", ".jsonl", ".csv"} or not path.is_file():
                continue
            if path.is_relative_to(output_dir) or sensitive_file(path) or any(
                SENSITIVE_KEY_RE.search(part) for part in path.parts
            ):
                continue
            try:
                if path.stat().st_size > 20 * 1024 * 1024:
                    continue
            except OSError:
                continue
            files.append(path)
    return sorted(files)


def run_audit(root: Path = ROOT, output_dir: Path | None = None) -> dict:
    root = root.resolve()
    output_dir = (output_dir or (Path(__file__).resolve().parent)).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    findings = Findings()
    trade_rows: list[dict] = []
    databases = []
    all_markets: list[dict] = []
    all_ticks: list[dict] = []
    all_price_moves: list[dict] = []
    primary_signal_checks = 0
    db_paths = [root / "data/savehumanity.db", root / "data/savehumanity.sqlite3"]
    structured_paths = artifact_files(root, output_dir)
    reports_dir = root / "reports"
    markdown_paths = sorted(reports_dir.glob("*.md")) if reports_dir.exists() else []
    input_paths = db_paths + structured_paths + markdown_paths
    input_before = snapshot_inputs(input_paths, root)
    for db_path in db_paths:
        db_result = audit_sqlite(db_path, findings, trade_rows)
        databases.append(db_result)
        all_markets.extend(db_result.get("markets", []))
        all_ticks.extend(db_result.get("price_ticks", []))
        all_price_moves.extend(db_result.get("price_moves", []))
        primary_signal_checks += db_result.get("signal_gate_checks", 0)
    structured = []
    for path in structured_paths:
        structured.append(audit_structured_file(path, findings, trade_rows, root))
    markdown = []
    for path in markdown_paths:
        markdown.append(audit_markdown(path, findings, root))
    input_after = snapshot_inputs(input_paths, root)
    current_structured_paths = artifact_files(root, output_dir)
    current_markdown_paths = sorted(reports_dir.glob("*.md")) if reports_dir.exists() else []
    current_keys = {input_key(path, root) for path in db_paths + current_structured_paths + current_markdown_paths}
    new_inputs = sorted(current_keys - set(input_before))
    changed_inputs = [
        {"path": key, "before": before, "after": input_after.get(key)}
        for key, before in input_before.items() if before != input_after.get(key)
    ]
    input_changes = {"changed": changed_inputs, "new": new_inputs}
    if changed_inputs:
        findings.add(
            "INPUT_CHANGED_DURING_AUDIT", "high", "input_snapshot",
            f"{len(changed_inputs)} input(s) changed or became unavailable during the audit.",
            canonical(changed_inputs),
            "Regenerate the audit from a stable snapshot; do not treat this run as a reproducible fixed-input result.",
        )
    if new_inputs:
        findings.add(
            "INPUT_ADDED_DURING_AUDIT", "high", "input_snapshot",
            f"{len(new_inputs)} new input(s) appeared during the audit and were not included in this run.",
            canonical(new_inputs),
            "Regenerate after the integration writer finishes to include the new inputs deliberately.",
        )
    unique_rows = dedupe_trade_rows(trade_rows)
    market = market_summary(all_markets)
    time_price = time_series_summary(all_ticks, all_markets)
    for jump in time_price["jumps"]:
        if not jump.get("slope_eligible"):
            findings.add(
                "WIDE_BOOK_JUMP_REQUIRES_VERIFICATION", "high", f"price_ticks:{jump['ticker']}",
                "A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.",
                canonical(jump),
                "Re-read the raw order book and news timeline before calling this a tradable price jump.",
            )
    performance = performance_summary(unique_rows)
    units = unit_summary(unique_rows)
    result = {
        "schema_version": "1.0",
        "session": SESSION,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "scope": "branch-local read-only audit; no orders; no shared-output writes",
        "input_manifest": input_before,
        "input_changes": input_changes,
        "databases": databases,
        "structured_files": structured,
        "markdown_files": markdown,
        "findings": {"counts": findings.counts(), "rows": findings.rows},
        "market": market,
        "tick_count": sum(str(t.get("source", "")).lower() == "kalshi_demo" for t in all_ticks),
        "stored_price_moves": all_price_moves,
        "time_price": time_price,
        "performance": performance,
        "units": units,
        "primary_signal_gate_checks": primary_signal_checks,
        "market_report_rows": market_report_rows(market["demo_markets"]),
    }
    # JSON is a machine-readable companion; full normalized market/tick rows are
    # deliberately not duplicated into it.  The markets CSV is the flat extract.
    json_result = dict(result)
    # Database summaries retain table counts and ledger status; full normalized
    # rows stay in the CSV/report path rather than being duplicated in JSON.
    json_result["databases"] = [
        {key: value for key, value in db.items()
         if key not in {"markets", "price_ticks", "price_moves"}}
        for db in result["databases"]
    ]
    json_result["market"] = {k: v for k, v in market.items() if k not in {"demo_markets", "synthetic_markets"}}
    json_result.pop("market_report_rows", None)
    json_result["time_price"] = {
        "series": time_price["series"][:100], "jumps": time_price["jumps"][:200],
        "demo_ticks": time_price["demo_ticks"],
        "wide_ticks_excluded_from_slopes": time_price["wide_ticks_excluded_from_slopes"],
        "locked_or_invalid_ticks_excluded": time_price["locked_or_invalid_ticks_excluded"],
        "inference_ready_count": time_price["inference_ready_count"],
        "series_with_at_least_two": time_price["series_with_at_least_two"],
        "series_with_three_plus": time_price["series_with_three_plus"],
        "series_with_span_one_hour": time_price["series_with_span_one_hour"],
        "max_observations": time_price["max_observations"],
        "reliable_jump_count": time_price["reliable_jump_count"],
    }
    results_path = output_dir / "2ce1e202_results__sh-00ac8dfae1c2.json"
    results_path.write_text(json.dumps(json_result, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    market_fields = ["ticker", "series_ticker", "title", "category", "league", "market_kind", "yes_bid", "yes_ask",
                     "yes_mid", "last_price", "open_interest", "volume", "close_time", "retrieved_utc",
                     "seconds_to_close", "source", "quote_quality"]
    write_csv(output_dir / "2ce1e202_markets__sh-677a2259b54e.csv", market["demo_markets"], market_fields)
    trade_fields = ["source_file", "record_path", "record_id", "event_id", "observed_at", "class", "decision", "ticker", "event_type", "strategy",
                    "side", "price_usd", "contracts", "units", "unit_dollars", "stake_usd", "notional_usd",
                    "declared_notional_usd", "calculated_notional_usd", "edge", "gate_pass_fraction",
                    "computed_gate_pass_fraction", "gate_integrity", "status", "outcome", "pnl_usd",
                    "verified_fill", "verified_official_settlement", "eligible_verified_demo", "exclusion_reason"]
    write_csv(output_dir / "2ce1e202_trade_audit__sh-38dc2b4d9007.csv", unique_rows, trade_fields)
    write_csv(output_dir / "2ce1e202_findings__sh-a3427adb7d22.csv", findings.rows,
              ["severity", "rule", "location", "summary", "evidence", "recommendation"])
    report_path = output_dir / "2ce1e202_report__sh-c61783bc80a1.md"
    report_path.write_text(render_report(result), encoding="utf-8")
    result["output_files"] = [str(p.relative_to(root)) if p.is_relative_to(root) else str(p) for p in (
        results_path, report_path, output_dir / "2ce1e202_markets__sh-677a2259b54e.csv",
        output_dir / "2ce1e202_trade_audit__sh-38dc2b4d9007.csv", output_dir / "2ce1e202_findings__sh-a3427adb7d22.csv")]
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (default: inferred from this file)")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent,
                        help="Branch-local output directory; never defaults to shared reports/data")
    args = parser.parse_args(argv)
    result = run_audit(args.root, args.output_dir)
    print(json.dumps({
        "session": result["session"], "generated_at": result["generated_at"],
        "findings": result["findings"]["counts"],
        "stored_demo_markets": result["market"]["stored_demo"],
        "unique_trade_records": result["performance"]["unique_trade_records"],
        "eligible_verified_demo_settled": result["performance"]["eligible_verified_demo_settled"],
        "output_files": result["output_files"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
