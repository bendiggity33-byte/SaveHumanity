# SH-UID:unique_id('sh8c4f2a9e1b7d6c/ledger.py')
"""Tamper-evident ledger + frozen strategy pre-registrations.

- Every published pick is hashed (SHA-256) and chained to the previous
  entry BEFORE tip-off; the hash is what the dashboard publishes.
- After settlement from verified official finals, `verify_chain`
  proves nothing was edited retrospectively.
- A strategy may not bet until its pre-registration (signal, thresholds,
  universe, exact settlement rule) is frozen and its hash anchored here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .core import log_loss, utcnow

GENESIS = "0" * 64


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def hash_entry(prev_hash: str, payload: dict) -> str:
    return hashlib.sha256((prev_hash + canonical(payload)).encode("utf-8")).hexdigest()


@dataclass
class Ledger:
    path: Path
    entries: list[dict] = field(default_factory=list)

    def __post_init__(self):
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.entries.append(json.loads(line))

    @property
    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else GENESIS

    def append(self, kind: str, payload: dict, ts: datetime | None = None) -> dict:
        entry = {
            "seq": len(self.entries),
            "ts": (ts or utcnow()).isoformat(),
            "kind": kind,
            "payload": payload,
            "prev_hash": self.head,
        }
        entry["hash"] = hash_entry(self.head, entry)  # hash covers prev_hash too
        self.entries.append(entry)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(canonical(entry) + "\n")
        return entry

    def verify_chain(self) -> tuple[bool, str]:
        prev = GENESIS
        for e in self.entries:
            if e["prev_hash"] != prev:
                return False, f"seq {e['seq']}: prev_hash mismatch (TAMPERED)"
            expect = hash_entry(prev, {k: e[k] for k in ("seq", "ts", "kind", "payload", "prev_hash")})
            if expect != e["hash"]:
                return False, f"seq {e['seq']}: hash mismatch (TAMPERED)"
            prev = e["hash"]
        return True, f"chain intact: {len(self.entries)} entries, head {prev[:12]}..."

    # --- pre-registration -------------------------------------------------
    def freeze_preregistration(self, strategy_id: str, spec: dict) -> dict:
        spec_hash = hashlib.sha256(canonical(spec).encode()).hexdigest()
        existing = self.preregistration(strategy_id)
        if existing:
            if existing["payload"]["spec_hash"] == spec_hash:
                return existing
            raise ValueError(
                f"strategy {strategy_id} already pre-registered with a different spec; "
                f"a new strategy_id is required (no silent threshold edits)")
        return self.append("PREREGISTRATION", {
            "strategy_id": strategy_id, "spec": spec, "spec_hash": spec_hash,
            "frozen_at": utcnow().isoformat(),
        })

    def preregistration(self, strategy_id: str) -> dict | None:
        for e in self.entries:
            if e["kind"] == "PREREGISTRATION" and e["payload"]["strategy_id"] == strategy_id:
                return e
        return None

    def require_preregistered(self, strategy_id: str) -> dict:
        pre = self.preregistration(strategy_id)
        if pre is None:
            raise PermissionError(
                f"strategy {strategy_id} has no frozen pre-registration — betting refused")
        return pre

    # --- picks & settlement ----------------------------------------------
    def publish_pick(self, strategy_id: str, pick: dict) -> dict:
        """Hash-anchored pick, published before tip. Returns ledger entry;
        the dashboard publishes entry['hash'] verbatim."""
        self.require_preregistered(strategy_id)
        return self.append("PICK_PUBLISHED", {"strategy_id": strategy_id, **pick})

    def settle_pick(self, pick_hash: str, outcome: int, official_ref: str) -> dict:
        return self.append("SETTLEMENT", {
            "pick_hash": pick_hash, "outcome_yes": outcome,
            "official_source": official_ref, "settled_at": utcnow().isoformat(),
        })

    def settled_picks(self) -> dict[str, int]:
        out = {}
        for e in self.entries:
            if e["kind"] == "SETTLEMENT":
                out[e["payload"]["pick_hash"]] = e["payload"]["outcome_yes"]
        return out


def calibration_weights(settled: list[tuple[float, float, int]]) -> dict:
    """Out-of-sample log-loss per estimator -> blend & market-prior weights.
    `settled` rows: (p_a, p_b, outcome). Provisional until n>=30."""
    n = len(settled)
    if n == 0:
        return {"n": 0, "estimator_weights": (0.5, 0.5), "market_weight": 0.30,
                "note": "provisional: no settled picks yet"}
    la = sum(log_loss(pa, y) for pa, _, y in settled) / n
    lb = sum(log_loss(pb, y) for _, pb, y in settled) / n
    wa = (1 / max(la, 1e-9)) / (1 / max(la, 1e-9) + 1 / max(lb, 1e-9))
    return {
        "n": n,
        "logloss_a": round(la, 4), "logloss_b": round(lb, 4),
        "estimator_weights": (round(wa, 3), round(1 - wa, 3)) if n >= 30 else (0.5, 0.5),
        "market_weight": 0.30 if n < 30 else 0.30,  # widened once closing-line log-loss is measured
        "note": "measured log-loss weights active" if n >= 30 else "provisional 50/50 until n>=30 settled picks",
    }
