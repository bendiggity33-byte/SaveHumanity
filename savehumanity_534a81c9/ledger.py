"""Tamper-evident, hash-chained ledger + trade decision log.

Design:
  * Append-only JSONL. Each entry embeds ``prev_hash`` and its own ``hash``
    = sha256(prev_hash + canonical_json(entry-minus-hash)). Any edit,
    deletion or reordering breaks verification — this is the audit trail.
  * Picks are *published* (hash written) before tip-off/start and *settled*
    afterwards; ``verify()`` re-checks the whole chain and pairings.
  * Every evaluated opportunity is logged — accepted AND rejected, with the
    full gate reasoning — because rejections are training data.
  * Duplicate-order prevention: ``client_order_id`` is a deterministic UUIDv5
    derived from (strategy, ticker, side, price, sizing-input-hash). Before
    any order is sent we check the ledger; a repeat id means "already tried"
    and the order is NOT resent.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import time
import uuid
from decimal import Decimal, InvalidOperation
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .unique_names import unique_name

GENESIS = "0" * 64
LEDGER_NAME = "LEDGER.jsonl"


def _canonical(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


HARD_MAX_UNITS_PER_EVENT = 1.0


def _decimal(value: Any) -> Decimal | None:
    """Parse an API quantity without allowing NaN/Infinity to pass checks."""
    if value is None or isinstance(value, bool):
        return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return result if result.is_finite() else None


def is_synthetic_record(record: dict) -> bool:
    """Return true for fixture/sample records, including legacy ``(SYN)`` labels."""
    if record.get("synthetic") is True or record.get("is_synthetic") is True:
        return True
    if record.get("mode") == "sample":
        return True
    text = " ".join(str(record.get(k, "")) for k in
                    ("event_label", "ticker", "strategy_id", "source", "settlement_class"))
    upper = text.upper()
    return "(SYN)" in upper or "SYNTHETIC" in upper or "FIXTURE" in upper


def order_id_from_response(response: Any) -> str:
    """Extract an order id from either V2's flat or nested order response."""
    if not isinstance(response, dict):
        return ""
    containers = [response]
    for key in ("order", "order_response", "result"):
        if isinstance(response.get(key), dict):
            containers.append(response[key])
    for container in containers:
        for key in ("order_id", "id"):
            value = container.get(key)
            if value is not None and str(value).strip():
                return str(value).strip()
    return ""


def fill_evidence(response: Any, ordered_count: Any = None) -> dict:
    """Extract fill evidence from an order response.

    A resting order is not a fill.  ``fill_count`` is preferred; when absent,
    a positive difference between ordered and remaining quantity is used.  A
    list of fills is also accepted for APIs that return fill legs instead of
    an aggregate counter.  The result is deliberately explicit about whether
    the *whole* order filled, since the existing PnL calculation assumes a
    full position and partial fills must go to review rather than be guessed.
    """
    if not isinstance(response, dict):
        return {"verified": False, "full_fill": False, "filled_count": 0.0,
                "order_id": "", "reason": "no order response"}
    if response.get("dry_run") is True or response.get("error"):
        return {"verified": False, "full_fill": False, "filled_count": 0.0,
                "order_id": order_id_from_response(response),
                "reason": "dry-run/error response is not fill evidence"}
    containers = [response]
    for key in ("order", "order_response", "result"):
        if isinstance(response.get(key), dict):
            containers.append(response[key])
    if any(container.get("dry_run") is True or container.get("error") for container in containers):
        return {"verified": False, "full_fill": False, "filled_count": 0.0,
                "order_id": order_id_from_response(response),
                "reason": "dry-run/error response is not fill evidence"}
    order_id = order_id_from_response(response)
    ordered = _decimal(ordered_count)
    if ordered is None:
        for container in containers:
            ordered = _decimal(container.get("count", container.get("initial_count_fp")))
            if ordered is not None:
                break
    fill_value = None
    remaining_value = None
    order_status = ""
    for container in containers:
        if fill_value is None:
            fill_value = container.get("fill_count", container.get("fill_count_fp"))
        if remaining_value is None:
            remaining_value = container.get("remaining_count", container.get("remaining_count_fp"))
        if not order_status and container.get("status"):
            order_status = str(container["status"]).lower()
    filled = _decimal(fill_value)
    remaining = _decimal(remaining_value)
    # Fill legs corroborate (and can update) a stale aggregate from the
    # submission response.  Prefer the larger verified quantity, never infer
    # a fill from status alone.
    legs = []
    for container in containers:
        if isinstance(container.get("fills"), list):
            legs.extend(container["fills"])
    leg_total = Decimal("0")
    leg_found = False
    for leg in legs:
        if not isinstance(leg, dict):
            continue
        if order_id and leg.get("order_id") is not None \
                and str(leg["order_id"]) != order_id:
            continue
        quantity = _decimal(leg.get("count_fp", leg.get(
            "count", leg.get("quantity", leg.get("fill_count")))))
        if quantity is not None:
            leg_total += quantity
            leg_found = True
    used_legs = False
    if leg_found and (filled is None or leg_total > filled):
        filled = leg_total
        used_legs = True
    if used_legs and ordered is not None:
        remaining = max(Decimal("0"), ordered - filled)
    can_derive_from_remaining = leg_found or order_status in ("executed", "filled", "closed", "settled")
    if (filled is None and ordered is not None and remaining is not None
            and can_derive_from_remaining):
        filled = ordered - remaining
    if filled is None:
        filled = Decimal("0")
    if ordered is None:
        ordered = filled
    if remaining is None and ordered is not None:
        remaining = max(Decimal("0"), ordered - filled)
    tolerance = Decimal("0.000001")
    successful_statuses = {"executed", "filled", "closed", "settled"}
    status_ok = not order_status or order_status in successful_statuses
    full = bool(status_ok and order_id and filled > 0 and filled >= 0 and remaining >= 0
                and abs(filled - ordered) <= tolerance and remaining <= tolerance)
    if not order_id:
        reason = "missing verified order id"
    elif not status_ok:
        reason = f"order status {order_status!r} is not successful full-fill evidence"
    elif filled <= 0:
        reason = "order has zero fills"
    elif not full:
        reason = "partial fill; full-position PnL requires review"
    else:
        reason = "verified order id and full fill evidence"
    return {"verified": bool(status_ok and order_id and filled > 0), "full_fill": full,
            "order_id": order_id, "filled_count": float(filled),
            "remaining_count": float(remaining) if remaining is not None else None,
            "ordered_count": float(ordered) if ordered is not None else None,
            "reason": reason}


def has_verified_final_outcome(record: dict, fixture: bool = False) -> bool:
    """Return whether a record has a boolean outcome and explicit provenance.

    Realized outcomes require ``verified_final=true`` and a non-synthetic
    source.  Offline fixtures require the distinct ``fixture_only`` marker;
    they never qualify as realized outcomes.
    """
    if not isinstance(record.get("outcome_yes"), bool):
        return False
    evidence = record.get("outcome_evidence")
    if not isinstance(evidence, dict):
        return False
    source = str(evidence.get("source") or "").strip()
    if fixture:
        return evidence.get("verified_final") == "fixture_only" \
            and "SYNTHETIC" in source.upper()
    return evidence.get("verified_final") is True and bool(source) \
        and "SYNTHETIC" not in source.upper()


def is_realized_settlement(record: dict) -> bool:
    """Whether a merged record may contribute to realized performance.

    New pipeline records carry ``settlement_eligible`` and evidence.  Raw
    rows are conservative too: dry runs, synthetic rows, and SENT rows need
    an explicit eligibility/verified annotation; a response alone is not a
    matching ledger ORDER_ATTEMPT.  A settled PnL field also needs a boolean
    final outcome with provenance, not merely an order/fill annotation.
    """
    pnl = record.get("pnl")
    if not isinstance(pnl, dict) or not pnl.get("settled") or is_synthetic_record(record):
        return False
    if record.get("settlement_eligible") is False:
        return False
    if record.get("settlement_class") == "SYNTHETIC_FIXTURE":
        return False
    status = record.get("order_status")
    if status and status != "SENT":
        return False
    if record.get("settlement_eligible") is True:
        return has_verified_final_outcome(record)
    if status == "SENT":
        # Do not infer a matching ledger attempt from a bare response.  The
        # pipeline sets settlement_eligible only after checking ORDER_ATTEMPT.
        return False
    # A generic historical/test row with no order metadata is not made
    # realized merely by having a PnL field; callers should annotate it.
    return bool(record.get("settlement_verified") is True and has_verified_final_outcome(record))


class Ledger:
    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / LEDGER_NAME
        self.tip = GENESIS
        self.entries: list[dict] = []
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.entries.append(json.loads(line))
            if self.entries:
                self.tip = self.entries[-1]["hash"]

    # -- core append -------------------------------------------------------
    def append(self, entry_type: str, payload: dict[str, Any]) -> dict:
        entry = {
            "seq": len(self.entries),
            "ts": _now_iso(),
            "ts_s": int(time.time()),
            "type": entry_type,
            "payload": payload,
            "prev_hash": self.tip,
        }
        entry["hash"] = hashlib.sha256(
            (self.tip + _canonical(entry)).encode("utf-8")).hexdigest()
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(_canonical(entry) + "\n")
        self.entries.append(entry)
        self.tip = entry["hash"]
        return entry

    # -- verification ------------------------------------------------------
    def verify(self) -> dict:
        prev = GENESIS
        problems: list[str] = []
        for i, entry in enumerate(self.entries):
            body = {k: v for k, v in entry.items() if k != "hash"}
            expected = hashlib.sha256(
                (prev + _canonical(body)).encode("utf-8")).hexdigest()
            if entry.get("prev_hash") != prev:
                problems.append(f"seq {i}: prev_hash mismatch")
            if entry.get("hash") != expected:
                problems.append(f"seq {i}: hash mismatch (tamper-evident check failed)")
            prev = entry.get("hash", prev)
        published = {e["payload"].get("pick_id") for e in self.entries if e["type"] == "PICK_PUBLISHED"}
        settled = {e["payload"].get("pick_id") for e in self.entries if e["type"] == "PICK_SETTLED"}
        return {
            "ok": not problems,
            "entries": len(self.entries),
            "tip_hash": self.tip,
            "problems": problems,
            "picks_published": len(published),
            "picks_settled": len(settled),
            "unsettled_picks": sorted(p for p in published - settled if p),
        }

    # -- typed helpers -----------------------------------------------------
    def publish_pick(self, pick: dict[str, Any]) -> dict:
        """Hash-stamp a pick BEFORE the event starts (tamper-evident)."""
        pick = dict(pick)
        pick.setdefault("pick_id", hashlib.sha256(
            _canonical({k: pick[k] for k in sorted(pick)}).encode()).hexdigest()[:24])
        return self.append("PICK_PUBLISHED", pick)

    def settle_pick(self, pick_id: str, outcome: dict[str, Any], record: dict | None = None,
                    eligibility: dict | None = None, allow_synthetic: bool = False) -> dict:
        """Append a settlement only after re-auditing all required evidence.

        The immutable EVALUATION is authoritative; a caller-supplied record or
        eligibility dictionary cannot manufacture a settlement.  A later
        authenticated readback is used only when its full order/fill payload was
        persisted in an ORDER_VERIFICATION entry.  Synthetic fixtures require
        the explicit offline exception and can never be marked realized.
        """
        if not isinstance(outcome, dict):
            raise TypeError("settlement outcome must be a mapping")
        stored = next((e.get("payload") or {} for e in reversed(self.entries)
                       if e.get("type") == "EVALUATION"
                       and (e.get("payload") or {}).get("pick_id") == pick_id), None)
        if stored is None:
            raise ValueError("REFUSING settlement without a matching stored EVALUATION")
        if record is not None and record.get("pick_id") != pick_id:
            raise ValueError("REFUSING settlement with a mismatched evaluation record")

        verified_order = None
        for entry in reversed(self.entries):
            payload = entry.get("payload") or {}
            if (entry.get("type") == "ORDER_VERIFICATION"
                    and payload.get("pick_id") == pick_id
                    and payload.get("eligible") is True
                    and str(payload.get("source", "")).startswith("authenticated GET")
                    and isinstance(payload.get("verified_order"), dict)):
                verified_order = payload["verified_order"]
                break
        audit = self.settlement_eligibility(
            stored, verified_order=verified_order, allow_synthetic=allow_synthetic)
        if not audit.get("eligible"):
            raise ValueError("REFUSING settlement without verified order/fill eligibility: "
                             + str(audit.get("reason", "unknown reason")))

        fixture = audit.get("settlement_class") == "SYNTHETIC_FIXTURE"
        if not has_verified_final_outcome(outcome, fixture=fixture):
            if fixture:
                raise ValueError("REFUSING fixture settlement without explicit fixture provenance")
            raise ValueError("REFUSING realized settlement without verified final-outcome provenance")
        if outcome.get("settlement_eligible") is not True \
                or outcome.get("settlement_class") != audit.get("settlement_class"):
            raise ValueError("REFUSING settlement with inconsistent eligibility labels")
        pnl = outcome.get("pnl")
        if not isinstance(pnl, dict) or pnl.get("settled") is not True \
                or not isinstance(pnl.get("realized"), bool) or pnl.get("realized") is fixture:
            raise ValueError("REFUSING settlement with invalid or inconsistent PnL classification")
        # ``eligibility`` remains an accepted keyword for older internal
        # callers, but is deliberately not trusted as a substitute for the
        # ledger-backed audit above.
        _ = eligibility
        return self.append("PICK_SETTLED", {"pick_id": pick_id, **outcome})

    def log_evaluation(self, decision: dict[str, Any]) -> dict:
        return self.append("EVALUATION", decision)

    def log_order_attempt(self, attempt: dict[str, Any]) -> dict:
        return self.append("ORDER_ATTEMPT", attempt)

    def log_data_fetch(self, fetch: dict[str, Any]) -> dict:
        return self.append("DATA_FETCH", fetch)

    def log_finding(self, finding: dict[str, Any]) -> dict:
        return self.append("FINDING", finding)

    def seen_client_order_ids(self) -> set[str]:
        return {e["payload"].get("client_order_id")
                for e in self.entries if e["type"] == "ORDER_ATTEMPT"} - {None}

    def order_attempts(self, client_order_id: str | None = None,
                       ticker: str | None = None) -> list[dict]:
        """Return matching immutable order-attempt payloads, oldest first."""
        attempts = []
        for entry in self.entries:
            if entry.get("type") != "ORDER_ATTEMPT":
                continue
            payload = entry.get("payload") or {}
            if client_order_id is not None and payload.get("client_order_id") != client_order_id:
                continue
            if ticker is not None and payload.get("ticker") != ticker:
                continue
            attempts.append(payload)
        return attempts

    def settlement_eligibility(self, record: dict, verified_order: dict | None = None,
                               allow_synthetic: bool = False) -> dict:
        """Audit whether *record* can be settled as a realized trade.

        Realized settlement requires a matching SENT attempt, a non-empty
        verified order id, and full fill evidence.  Partial fills are left
        for manual review because this module's PnL formula assumes the full
        requested position.  ``allow_synthetic`` is reserved for the explicit
        offline fixture path; it never makes a fixture realized performance.
        """
        base = {"eligible": False, "settlement_class": "REALIZED",
                "reason": "", "order_id": "", "filled_count": 0.0}
        try:
            units = float(record.get("units") or 0.0)
        except (TypeError, ValueError):
            units = float("inf")
        if not math.isfinite(units) or units < 0 or units > HARD_MAX_UNITS_PER_EVENT + 1e-12:
            return {**base, "reason": "event units are invalid or exceed the hard 1.0 cap"}
        try:
            contracts = float(record.get("contracts") or 0.0)
        except (TypeError, ValueError):
            contracts = 0.0
        if record.get("decision") != "TRADE" or not math.isfinite(contracts) or contracts <= 0:
            return {**base, "reason": "not a positive-contract TRADE evaluation"}
        synthetic = is_synthetic_record(record)
        if synthetic and not allow_synthetic:
            return {**base, "settlement_class": "SYNTHETIC_FIXTURE",
                    "reason": "synthetic/fixture records are audit-only, not realized trades"}
        if synthetic and allow_synthetic:
            return {**base, "eligible": True, "settlement_class": "SYNTHETIC_FIXTURE",
                    "reason": "explicit offline fixture settlement; excluded from realized ROI",
                    "evidence": {"source": "offline_synthetic_fixture"}}
        status = record.get("order_status")
        if status is not None and status != "SENT":
            return {**base, "reason": f"order status {status!r} is not a successful non-dry-run SENT"}
        attempts = [a for a in self.order_attempts(record.get("client_order_id"), record.get("ticker"))
                    if a.get("status") == "SENT"]
        if not attempts:
            return {**base, "reason": "no matching successful SENT ORDER_ATTEMPT in ledger"}
        attempt_evidence = [fill_evidence(a.get("response"), record.get("contracts"))
                            for a in attempts]
        if verified_order is not None:
            current = fill_evidence(verified_order, record.get("contracts"))
            # An authenticated current readback supersedes stale submission
            # quantities.  If it explicitly identifies the order but has no
            # full fill, do not fall back to an older conflicting response.
            evidence = ([current] if current.get("full_fill") or current.get("order_id")
                        or current.get("filled_count", 0) > 0
                        else attempt_evidence + [current])
        else:
            evidence = attempt_evidence
            if (len(evidence) > 1 and any(item.get("full_fill") for item in evidence)
                    and any(not item.get("full_fill") for item in evidence)):
                return {**base, "reason": "conflicting fill evidence across SENT attempts",
                        "evidence": evidence}
        full = next((item for item in evidence if item.get("full_fill")), None)
        if full is None:
            partial = next((item for item in evidence if item.get("filled_count", 0) > 0), None)
            if partial is not None:
                return {**base, "reason": partial["reason"], "order_id": partial["order_id"],
                        "filled_count": partial["filled_count"], "evidence": partial}
            return {**base, "reason": "no verified full-fill evidence; order id/fill count required",
                    "evidence": evidence}
        return {**base, "eligible": True, "order_id": full["order_id"],
                "filled_count": full["filled_count"], "evidence": full,
                "client_order_id": record.get("client_order_id"),
                "reason": "matching SENT attempt + verified order id + full fill"}

    def evaluations(self) -> list[dict]:
        return [e["payload"] for e in self.entries if e["type"] == "EVALUATION"]


def deterministic_client_order_id(strategy_id: str, ticker: str, side: str,
                                  price_dollars: str, sizing_key: str) -> str:
    """UUIDv5 idempotency key — same intent ⇒ same id ⇒ deduped locally."""
    ns = uuid.UUID("9f1c6d2a-53e7-4f0a-b8d3-5a6c7e8f9012")
    return str(uuid.uuid5(ns, f"{strategy_id}|{ticker}|{side}|{price_dollars}|{sizing_key}"))


def write_trades_csv(evaluations: Iterable[dict], directory: Path) -> Path:
    """Flat CSV mirror of every evaluated/placed trade for spreadsheet review."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    out = directory / unique_name("data/TRADE_LOG.csv")
    rows = list(evaluations)
    fields = ["ts", "strategy_id", "event_label", "ticker", "decision", "side",
              "model_prob", "market_prob", "edge", "ev_per_contract",
              "units", "contracts", "price_dollars", "gate_pass_fraction",
              "reasoning_summary"]
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({
                **r,
                "reasoning_summary": "; ".join(r.get("gate_summary", []))[:500],
            })
    return out
