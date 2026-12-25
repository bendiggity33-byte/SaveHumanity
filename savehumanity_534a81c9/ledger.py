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
import time
import uuid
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

    def settle_pick(self, pick_id: str, outcome: dict[str, Any]) -> dict:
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
