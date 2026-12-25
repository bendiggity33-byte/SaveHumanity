# file-uid: 0a3b57223d0a315c (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Tamper-evident ledger: append-only hash chain over published picks.

Each pick is hashed and appended BEFORE the event starts (publish-before-tip).
The chain binds every entry to all previous entries, so editing, deleting or
reordering history breaks verification. After settlement the sealed pick can
be checked against its pre-tip hash — the hash cannot match a retroactively
edited pick. Verification is independent: it only needs the ledger file.
"""
from __future__ import annotations

import json
from pathlib import Path

from .utils import canonical_json, now_iso, sha256_hex

GENESIS = "0" * 64


class Ledger:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read(self) -> list[dict]:
        if not self.path.exists():
            return []
        lines = [ln for ln in self.path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        return [json.loads(ln) for ln in lines]

    @staticmethod
    def entry_hash(seq: int, ts: str, kind: str, payload: dict, prev_hash: str) -> str:
        return sha256_hex(canonical_json(
            {"seq": seq, "ts": ts, "kind": kind, "payload": payload, "prev_hash": prev_hash}))

    def append(self, kind: str, payload: dict, ts: str | None = None) -> dict:
        entries = self._read()
        # Refuse to extend a broken chain — surface tampering immediately.
        ok, _ = self.verify_entries(entries)
        if not ok:
            raise RuntimeError(f"Ledger at {self.path} does not verify; refusing to append")
        seq = len(entries)
        prev = entries[-1]["hash"] if entries else GENESIS
        ts = ts or now_iso()
        h = self.entry_hash(seq, ts, kind, payload, prev)
        entry = {"seq": seq, "ts": ts, "kind": kind, "payload": payload,
                 "prev_hash": prev, "hash": h}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True) + "\n")
        return entry

    def publish_pick(self, pick: dict, tip_iso: str) -> dict:
        """Publish a pick hash before tip. ``pick`` is the full decision payload."""
        return self.append("PICK_PUBLISHED", {
            "pick": pick, "pick_hash": sha256_hex(canonical_json(pick)),
            "tip_iso": tip_iso,
        })

    def settle_pick(self, pick_hash: str, resolution: str, source_url: str) -> dict:
        return self.append("PICK_SETTLED", {
            "pick_hash": pick_hash, "resolution": resolution, "source_url": source_url,
            "verified_against_pick_hash": self.verify_pick(pick_hash),
        })

    def verify_pick(self, pick_hash: str) -> bool:
        return any(e.get("kind") == "PICK_PUBLISHED"
                   and e.get("payload", {}).get("pick_hash") == pick_hash
                   for e in self._read())

    @staticmethod
    def verify_entries(entries: list[dict]) -> tuple[bool, str]:
        prev = GENESIS
        for i, e in enumerate(entries):
            if e.get("seq") != i:
                return False, f"seq gap at index {i}"
            if e.get("prev_hash") != prev:
                return False, f"prev_hash mismatch at seq {i}"
            expect = Ledger.entry_hash(e["seq"], e["ts"], e["kind"], e["payload"], e["prev_hash"])
            if expect != e.get("hash"):
                return False, f"hash mismatch at seq {i} (content modified after sealing)"
            prev = e["hash"]
        return True, f"chain intact: {len(entries)} entries"

    def verify(self) -> tuple[bool, str]:
        return self.verify_entries(self._read())
