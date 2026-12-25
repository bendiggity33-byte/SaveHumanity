"""Tamper-evident hash-chained ledger + sealed-pick registry.

Every trade, rejection, settlement and sealed pick is appended as one JSONL
row. Each row carries prev_hash and its own hash = sha256(prev_hash || canonical
JSON). Editing or deleting any earlier row breaks verification of the chain
from that point on. Pick hashes are published (committed) BEFORE tip-off and
verified AFTER settlement, so results cannot be rewritten retroactively.
"""
import hashlib
import json
import os
import time

GENESIS = "0" * 64


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def entry_hash(prev_hash: str, entry: dict) -> str:
    return hashlib.sha256((prev_hash + canonical(entry)).encode("utf-8")).hexdigest()


class Ledger:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._prev = self._last_hash()

    def _last_hash(self) -> str:
        if not os.path.exists(self.path):
            return GENESIS
        last = GENESIS
        with open(self.path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    last = json.loads(line).get("hash", last)
                except Exception:
                    break
        return last

    def append(self, kind: str, payload: dict, ts: float | None = None) -> dict:
        entry = {
            "kind": kind,
            "ts": ts if ts is not None else time.time(),
            "payload": payload,
            "prev_hash": self._prev,
        }
        entry["hash"] = entry_hash(self._prev, entry)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(canonical(entry) + "\n")
        self._prev = entry["hash"]
        return entry

    def verify(self) -> tuple[bool, str]:
        if not os.path.exists(self.path):
            return True, "empty ledger"
        prev = GENESIS
        with open(self.path, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                try:
                    e = json.loads(line)
                except Exception as ex:
                    return False, f"line {i} unparsable: {ex}"
                if e.get("prev_hash") != prev:
                    return False, f"line {i} prev_hash mismatch (tamper/deletion)"
                body = {k: e[k] for k in ("kind", "ts", "payload", "prev_hash")}
                if entry_hash(prev, body) != e.get("hash"):
                    return False, f"line {i} hash mismatch (tamper)"
                prev = e["hash"]
        return True, f"chain intact, {i if 'i' in dir() else 0} entries checked"

    def entries(self, kind: str | None = None) -> list[dict]:
        out = []
        if not os.path.exists(self.path):
            return out
        with open(self.path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                e = json.loads(line)
                if kind is None or e.get("kind") == kind:
                    out.append(e)
        return out

    def has_client_order_id(self, cid: str) -> bool:
        return any((e.get("payload") or {}).get("client_order_id") == cid for e in self.entries("trade"))


def seal_pick(event_id: str, pick: dict, event_start_ts: float) -> dict:
    """Hash a pick and record it BEFORE the event starts (pre-registration)."""
    core = {"event_id": event_id, "pick": pick, "event_start_ts": event_start_ts}
    return {**core, "pick_hash": hashlib.sha256(canonical(core).encode()).hexdigest(),
            "sealed_at": time.time()}


def verify_seal(seal: dict, settled_pick: dict) -> bool:
    core = {"event_id": seal["event_id"], "pick": settled_pick, "event_start_ts": seal["event_start_ts"]}
    return hashlib.sha256(canonical(core).encode()).hexdigest() == seal.get("pick_hash") \
        and seal.get("sealed_at", 0) < seal.get("event_start_ts", 0)
