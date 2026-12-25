"""Tamper-evident hash-chain ledger.
Each published pick is hashed (sha256 of canonical JSON + previous hash) and
the hash is published BEFORE tip-off. After settlement the chain is verified
and a settlement stamp is written. Any edited historical row breaks the chain.
"""
from __future__ import annotations
import hashlib, json

def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)

def entry_hash(prev_hash: str, payload: dict) -> str:
    return hashlib.sha256((prev_hash + canonical(payload)).encode()).hexdigest()

class Ledger:
    def __init__(self):
        self.entries: list[dict] = []
        self._prev = "0"*64
    def append(self, payload: dict) -> dict:
        h = entry_hash(self._prev, payload)
        e = {**payload, "_prev_hash": self._prev, "_hash": h}
        self.entries.append(e); self._prev = h
        return e
    def verify(self) -> dict:
        prev = "0"*64
        for i, e in enumerate(self.entries):
            payload = {k: v for k, v in e.items() if not k.startswith("_")}
            expect = entry_hash(prev, payload)
            if expect != e.get("_hash") or e.get("_prev_hash") != prev:
                return {"ok": False, "broken_at_index": i, "expected": expect, "found": e.get("_hash")}
            prev = e["_hash"]
        return {"ok": True, "entries": len(self.entries), "tip_hash": prev}
    def published_hashes(self) -> list[dict]:
        return [{"pick_id": e.get("pick_id"), "hash": e.get("_hash"),
                 "published_at_utc": e.get("published_at_utc"), "event_start_utc": e.get("event_start_utc")} for e in self.entries]
