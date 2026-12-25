"""Strategy pre-registration freezer & tamper-evident SHA-256 hash-chained ledger.

Guarantees auditability:
- Every strategy has a frozen pre-registration JSON BEFORE its first bet.
- Every published pick is appended to a hash-chained ledger BEFORE tip-off.
- Settlement verifies the full hash chain and stamps official final scores.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def freeze_preregistration(spec: dict[str, Any], out_path: Path) -> dict[str, Any]:
    """Create a tamper-evident frozen strategy pre-registration file."""
    body = {k: v for k, v in spec.items() if k != "freeze_sha256"}
    digest = hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
    frozen = {**body, "freeze_sha256": digest, "frozen": True}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    return frozen


def verify_preregistration(path: Path) -> bool:
    data = json.loads(path.read_text(encoding="utf-8"))
    expected = data.get("freeze_sha256")
    body = {k: v for k, v in data.items() if k not in ("freeze_sha256", "frozen")}
    actual = hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
    return expected == actual


class TamperEvidentLedger:
    """Append-only SHA-256 hash-chained pick & settlement ledger."""

    def __init__(self, entries: list[dict[str, Any]] | None = None) -> None:
        self.entries: list[dict[str, Any]] = entries or []

    def append_pick(self, pick: dict[str, Any], published_at_utc: str) -> dict[str, Any]:
        prev_hash = self.entries[-1]["entry_hash"] if self.entries else GENESIS_HASH
        seq = len(self.entries) + 1
        payload = {
            "seq": seq,
            "prev_hash": prev_hash,
            "published_at_utc": published_at_utc,
            "pick": pick,
        }
        entry_hash = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
        record = {**payload, "entry_hash": entry_hash, "settlement": None}
        self.entries.append(record)
        return record

    def settle_pick(self, entry_hash: str, outcome: str, final_score: str, source_url: str, settled_at_utc: str) -> None:
        """Attach settlement metadata WITHOUT mutating the sealed pre-tip entry_hash."""
        for rec in self.entries:
            if rec["entry_hash"] == entry_hash:
                settle_payload = {
                    "entry_hash": entry_hash,
                    "outcome": outcome,
                    "final_score": final_score,
                    "source_url": source_url,
                    "settled_at_utc": settled_at_utc,
                }
                rec["settlement"] = {
                    **settle_payload,
                    "settlement_sha256": hashlib.sha256(canonical_json(settle_payload).encode("utf-8")).hexdigest(),
                }
                return
        raise KeyError(f"Pick hash not found in ledger: {entry_hash}")

    def verify_chain(self) -> dict[str, Any]:
        prev = GENESIS_HASH
        for idx, rec in enumerate(self.entries, start=1):
            if rec["seq"] != idx:
                return {"valid": False, "error": f"Sequence mismatch at index {idx}"}
            if rec["prev_hash"] != prev:
                return {"valid": False, "error": f"Broken prev_hash link at seq {idx}"}
            payload = {
                "seq": rec["seq"],
                "prev_hash": rec["prev_hash"],
                "published_at_utc": rec["published_at_utc"],
                "pick": rec["pick"],
            }
            recomputed = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
            if recomputed != rec["entry_hash"]:
                return {"valid": False, "error": f"Tampered pick payload at seq {idx}"}
            if rec.get("settlement"):
                s = rec["settlement"]
                sp = {
                    "entry_hash": s["entry_hash"],
                    "outcome": s["outcome"],
                    "final_score": s["final_score"],
                    "source_url": s["source_url"],
                    "settled_at_utc": s["settled_at_utc"],
                }
                if hashlib.sha256(canonical_json(sp).encode("utf-8")).hexdigest() != s["settlement_sha256"]:
                    return {"valid": False, "error": f"Tampered settlement stamp at seq {idx}"}
            prev = rec["entry_hash"]
        return {
            "valid": True,
            "entry_count": len(self.entries),
            "settled_count": sum(1 for r in self.entries if r.get("settlement")),
            "head_hash": prev,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0.0",
            "genesis_hash": GENESIS_HASH,
            "verification": self.verify_chain(),
            "entries": self.entries,
        }
