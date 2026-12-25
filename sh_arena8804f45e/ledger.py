"""Pre-registration + tamper-evident hash-chained ledger.

1. A pre-registration file is frozen per strategy BEFORE its first bet
   (signal, thresholds, universe, exact settlement rule).
2. Every published pick is hashed; the hash is written to the hash-chain
   (each block contains prev_hash) and published (committed) BEFORE tip.
3. After settlement the ledger re-verifies the whole chain and confirms the
   pick hash matches; settlement stamps are appended, never edited.

Java-free, dependency-free. JSONL + a head anchor file.
"""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from pathlib import Path

def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def canonical(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()

def sha(obj) -> str:
    return hashlib.sha256(canonical(obj) if isinstance(obj, dict) else str(obj).encode()).hexdigest()

# ------------------------------------------------------- pre-registration ---
PREREG_REQUIRED = ["strategy_id", "signal", "thresholds", "universe", "settlement_rule"]

def freeze_preregistration(strategy_id: str, signal: str, thresholds: dict,
                           universe: list[str], settlement_rule: str,
                           out_dir: str | Path = "data/sh-arena8804f45e-preregistration") -> Path:
    doc = {"strategy_id": strategy_id, "signal": signal, "thresholds": thresholds,
           "universe": universe, "settlement_rule": settlement_rule,
           "frozen_at": now_iso(), "locked": True,
           "notice": "Frozen before first bet. Any change requires a NEW strategy_id."}
    missing = [k for k in PREREG_REQUIRED if not doc.get(k)]
    if missing:
        raise ValueError(f"pre-registration incomplete: {missing}")
    d = Path(out_dir); d.mkdir(parents=True, exist_ok=True)
    from .naming import slugify
    p = d / f"prereg__{slugify(strategy_id)}.json"     # stable, one per strategy
    if p.exists():
        return p                       # frozen: first write wins, never overwritten
    doc["content_hash"] = sha(doc)     # content hash lives *inside* the document
    p.write_text(json.dumps(doc, indent=2, sort_keys=True))
    return p

def preregistration_ok(strategy_id: str, dir_: str | Path = "data/sh-arena8804f45e-preregistration") -> bool:
    from .naming import slugify
    d = Path(dir_)
    if not d.exists(): return False
    return (d / f"prereg__{slugify(strategy_id)}.json").exists()

# ----------------------------------------------------------------- ledger ---
GENESIS = "0" * 64

@dataclass
class Block:
    seq: int
    kind: str                 # pick | settlement | adjustment | manifest
    payload: dict
    prev_hash: str
    hash: str = ""
    at: str = ""

@dataclass
class Ledger:
    path: Path
    blocks: list[Block] = field(default_factory=list)

    @classmethod
    def open(cls, path: str | Path = "data/sh-arena8804f45e-ledger.jsonl") -> "Ledger":
        p = Path(path)
        led = cls(p)
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    led.blocks.append(Block(**d))
        return led

    @property
    def head(self) -> str:
        return self.blocks[-1].hash if self.blocks else GENESIS

    def append(self, kind: str, payload: dict) -> Block:
        b = Block(seq=len(self.blocks), kind=kind, payload=payload,
                  prev_hash=self.head, at=now_iso())
        b.hash = sha({"seq": b.seq, "kind": b.kind, "payload": b.payload,
                      "prev_hash": b.prev_hash, "at": b.at})
        self.blocks.append(b)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        which_write = hashlib.sha256  # noqa: F841 (clarity)
        with self.path.open("a") as f:
            f.write(json.dumps(asdict(b), sort_keys=True) + "\n")
        self._write_anchor()
        return b

    def _write_anchor(self):
        anchor = self.path.with_suffix(".head.json")
        anchor.write_text(json.dumps({"head": self.head, "length": len(self.blocks),
                                      "at": now_iso()}, indent=2))

    def verify(self) -> dict:
        prev = GENESIS
        bad = []
        for b in self.blocks:
            expect = sha({"seq": b.seq, "kind": b.kind, "payload": b.payload,
                          "prev_hash": b.prev_hash, "at": b.at})
            if b.prev_hash != prev or b.hash != expect:
                bad.append(b.seq)
            prev = b.hash
        return {"ok": not bad, "length": len(self.blocks), "head": self.head,
                "broken_seq": bad}

    def publish_pick(self, pick: dict) -> dict:
        h = sha(pick)
        b = self.append("pick", {**pick, "pick_hash": h})
        return {"pick_hash": h, "block": b.hash, "seq": b.seq, "published_at": b.at}

    # --- trade journal -----------------------------------------------------
    def append_trade(self, record: dict) -> Block:
        """Append the full trade record (reasoning included) to the journal."""
        return self.append("trade", record)

    def pick_keys(self) -> set[str]:
        """Pick keys already published — used to block duplicate positions."""
        keys = set()
        for b in self.blocks:
            if b.kind == "pick":
                k = b.payload.get("pick_key")
                if k:
                    keys.add(k)
        return keys

    def trades(self) -> list[dict]:
        """All-time trade journal with settlements applied (never rewritten)."""
        rows = [dict(b.payload) for b in self.blocks if b.kind == "trade"]
        settled = {b.payload.get("pick_hash"): b.payload
                   for b in self.blocks if b.kind == "settlement"}
        for t in rows:
            s_ = settled.get(t.get("pick_hash"))
            if s_:
                t["result"] = s_["result"]
                t["pnl_units"] = s_.get("pnl_units", t.get("pnl_units", 0.0))
                t["settlement_stamp"] = s_.get("settlement_stamp")
                t["settled_at"] = s_.get("settled_at")
        return rows

    def settle(self, pick_hash: str, result: str, final: dict,
               pnl_units: float = 0.0) -> dict:
        if result not in ("win", "loss"):
            raise ValueError("settlement result must be 'win' or 'loss'")
        if not isinstance(final, dict) or not final:
            raise ValueError("settlement requires the verified final")
        if not final.get("verified", False):
            raise ValueError("refusing to settle from an unverified final "
                            "(set final['verified']=True only after checking the "
                            "official result)")
        payload = {"pick_hash": pick_hash, "result": result, "final": final,
                   "pnl_units": round(float(pnl_units), 4),
                   "settled_at": now_iso(), "settlement_stamp": sha(
                       {"pick_hash": pick_hash, "result": result, "final": final})}
        b = self.append("settlement", payload)
        return {"settlement_stamp": payload["settlement_stamp"], "block": b.hash,
                "verified_chain": self.verify()["ok"]}

def verify_pick_hash(pick: dict, published_hash: str) -> bool:
    return sha(pick) == published_hash
