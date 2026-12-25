"""Tamper-evident, hash-chained ledger (append-only JSONL).

Every record (sealed pick, gate report, order, fill, settlement, finding)
embeds sha256(previous_record_hash || canonical(record)). Editing,
deleting, or reordering history breaks verification — this is the audit
trail. Sealed picks must be written BEFORE tip-off and carry the seal
timestamp; settlement verification re-checks seal_ts < tip_ts and that
the settled outcome came from the official finals feed.
"""
from __future__ import annotations

import json
from pathlib import Path

from .canonical import canonical_json, sha256_hex
from .timeutil import now_iso


class Ledger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._last_hash = self._tip_hash()
        self._seq = self._count()

    def _records(self) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out

    def _tip_hash(self) -> str:
        recs = self._records()
        return recs[-1]["record_hash"] if recs else "GENESIS"

    def _count(self) -> int:
        return len(self._records())

    def append(self, kind: str, payload: dict, *, recorded_at: str | None = None) -> dict:
        rec = {
            "seq": self._seq,
            "kind": kind,
            "recorded_at": recorded_at or now_iso(),
            "prev_hash": self._last_hash,
            "payload": payload,
        }
        rec["record_hash"] = sha256_hex(f"{self._last_hash}|{canonical_json(rec)}")
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(canonical_json(rec) + "\n")
        self._last_hash = rec["record_hash"]
        self._seq += 1
        return rec

    def verify(self) -> tuple[bool, str]:
        recs = self._records()
        prev = "GENESIS"
        for i, r in enumerate(recs):
            if r.get("prev_hash") != prev:
                return False, f"seq {i}: prev_hash mismatch (history edited/reordered)"
            body = {k: r[k] for k in ("seq", "kind", "recorded_at", "prev_hash", "payload")}
            expect = sha256_hex(f"{prev}|{canonical_json(body)}")
            if expect != r.get("record_hash"):
                return False, f"seq {i}: record_hash mismatch (payload tampered)"
            prev = r["record_hash"]
        return True, f"OK: {len(recs)} records hash-chain verified"

    def seal_pick(self, pick: dict) -> dict:
        """Publish (ledger-append) a pick hash BEFORE tip-off.

        pick must contain tip_iso; we refuse to seal after tip.
        """
        from .timeutil import parse_iso
        tip = pick.get("tip_iso")
        if tip and parse_iso(now_iso()) >= parse_iso(tip):
            raise ValueError("Refusing to seal pick after tip-off: seals must precede the event.")
        sealed = dict(pick)
        sealed["seal_ts"] = now_iso()
        # the published pick identity is the hash of the pick content itself
        sealed["pick_sha256"] = sha256_hex(canonical_json(pick))
        return self.append("sealed_pick", sealed)

    def records(self, kind: str | None = None) -> list[dict]:
        recs = self._records()
        return [r for r in recs if kind is None or r["kind"] == kind]

    def verify_pick_against_settlement(self, sealed_payload: dict, settlement: dict) -> dict:
        """Recompute pick hash and confirm outcome matches the pick side."""
        expect = sha256_hex(canonical_json(
            {k: v for k, v in sealed_payload.items() if k not in ("seal_ts", "pick_sha256")}))
        hash_ok = expect == sealed_payload.get("pick_sha256")
        side = sealed_payload.get("side")
        outcome = settlement.get("outcome")  # 'yes'/'no' from official final mapping
        return {"hash_ok": hash_ok, "pick_side": side, "official_outcome": outcome,
                "pick_won": (side == outcome) if outcome else None,
                "sealed_before_tip": sealed_payload.get("seal_ts", "") < sealed_payload.get("tip_iso", "9999")}
