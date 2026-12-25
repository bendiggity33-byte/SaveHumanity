"""Tamper-evident ledger: hash-chained, append-only.

Each record's hash = SHA256(prev_hash || canonical_json(record)).
Pick hashes are published BEFORE tip (pre-registration) and verified
AFTER settlement from official finals. Settlement stamps (timestamp +
source) are kept visible on every settled record.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Optional

GENESIS_HASH = "0" * 64


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def record_hash(prev_hash: str, record: dict) -> str:
    return hashlib.sha256((prev_hash + canonical(record)).encode()).hexdigest()


def load_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    text = path.read_text().strip()
    if not text:
        return []
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def append_record(path: Path, record: dict) -> dict:
    """Append one record to the hash chain. Returns the sealed record."""
    chain = load_ledger(path)
    prev = chain[-1]["hash"] if chain else GENESIS_HASH
    sealed = dict(record)
    sealed["prev_hash"] = prev
    sealed["hash"] = record_hash(prev, record)
    sealed["sealed_at"] = time.time()
    with path.open("a") as f:
        f.write(canonical(sealed) + "\n")
    return sealed


def verify_chain(path: Path) -> dict:
    """Verify the full chain. Returns {ok, checked, broken_at}."""
    chain = load_ledger(path)
    prev = GENESIS_HASH
    for i, entry in enumerate(chain):
        body = {k: v for k, v in entry.items() if k not in ("hash", "prev_hash", "sealed_at")}
        if entry.get("prev_hash") != prev:
            return {"ok": False, "checked": i, "broken_at": i, "reason": "prev_hash mismatch"}
        if entry.get("hash") != record_hash(prev, body):
            return {"ok": False, "checked": i, "broken_at": i, "reason": "hash mismatch"}
        prev = entry["hash"]
    return {"ok": True, "checked": len(chain), "broken_at": None, "reason": "chain intact"}


def publish_pick_hash(path: Path, pick: dict) -> dict:
    """Publish a pick hash BEFORE tip (pre-registration step)."""
    pick = dict(pick)
    pick["type"] = "pick_hash"
    pick["published_before_tip"] = True
    pick["published_at"] = time.time()
    return append_record(path, pick)


def settle_record(
    path: Path,
    pick_hash: str,
    *,
    outcome: str,
    official_source: str,
    final_score: str,
    pnl_usd: float,
) -> dict:
    """Settle a sealed pick from official finals. Keeps a visible stamp."""
    record = {
        "type": "settlement",
        "pick_hash": pick_hash,
        "outcome": outcome,  # "yes" | "no"
        "official_source": official_source,
        "final_score": final_score,
        "pnl_usd": pnl_usd,
        "settled_at": time.time(),
        "settlement_stamp": f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} via {official_source}",
    }
    return append_record(path, record)


def fingerprints(path: Path) -> set[str]:
    """All order fingerprints already in the ledger (duplicate prevention)."""
    out = set()
    for entry in load_ledger(path):
        if entry.get("fingerprint"):
            out.add(entry["fingerprint"])
    return out
