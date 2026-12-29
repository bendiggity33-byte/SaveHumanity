"""Tamper-evident, hash-chained ledger (logical: ledger.py).

Every published pick / trade / settlement is appended as one JSON line:
  record = {seq, ts, kind, payload}
  hash   = sha256(prev_hash || canonical_json(record))
The chain is published (committed) BEFORE tip-off and verified AFTER
settlement with `verify_chain()`. Any edit, deletion or reordering breaks
the chain. Genesis prev_hash is 64 zeroes.
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64

def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def record_hash(prev_hash: str, record: dict) -> str:
    return hashlib.sha256((prev_hash + _canon(record)).encode("utf-8")).hexdigest()

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

class Ledger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._head = GENESIS
        self._count = 0
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    break
                self._head = rec.get("hash", self._head)
                self._count = rec.get("seq", self._count) + 1

    @property
    def head_hash(self) -> str:
        return self._head

    def append(self, kind: str, payload: dict) -> dict:
        body = {"seq": self._count, "ts": now_iso(), "kind": kind, "payload": payload}
        rec = dict(body)
        rec["prev_hash"] = self._head
        rec["hash"] = record_hash(self._head, body)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(_canon(rec) + "\n")
        self._head = rec["hash"]; self._count += 1
        return rec

    def publish_pick_hash(self, pick: dict) -> str:
        """Hash a pick before tip-off; returns the hash to publish/commit."""
        return record_hash(self._head, {"kind": "pick_pre_tip", "payload": pick,
                                         "seq": self._count, "ts": pick.get("published_at", now_iso())})

def verify_chain(path: Path) -> dict:
    """Recompute the whole chain. Returns {ok, n, head, first_bad_seq}."""
    path = Path(path)
    if not path.exists():
        return {"ok": False, "n": 0, "head": GENESIS, "first_bad_seq": None, "error": "missing"}
    prev, n = GENESIS, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            return {"ok": False, "n": n, "head": prev, "first_bad_seq": n, "error": "bad json"}
        body = {k: rec[k] for k in ("seq", "ts", "kind", "payload") if k in rec}
        expect = record_hash(prev, body)
        if rec.get("prev_hash") != prev or rec.get("hash") != expect or rec.get("seq") != n:
            return {"ok": False, "n": n, "head": prev, "first_bad_seq": n, "error": "hash mismatch"}
        prev = rec["hash"]; n += 1
    return {"ok": True, "n": n, "head": prev, "first_bad_seq": None}

def verify_pick(ledger_path: Path, pick_hash: str, pick: dict) -> bool:
    """True if a pre-tip pick hash resolves to an identical pick in the ledger."""
    path = Path(ledger_path)
    if not path.exists():
        return False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        body = {k: rec[k] for k in ("seq", "ts", "kind", "payload") if k in rec}
        if record_hash(rec.get("prev_hash", GENESIS), body) == pick_hash:
            return rec.get("payload") == pick
    return False
