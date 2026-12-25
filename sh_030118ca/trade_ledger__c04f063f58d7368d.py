#!/usr/bin/env python3
"""sh_030118ca trade ledger — append-only, hash-chained, duplicate-preventing.

Entry records bind trade details (event, market, side, price, stake, reasoning,
gates) at order time; settlement is appended as a separate chained record. The
hash chain over ALL entries makes edits/rewrites detectable via `audit()`.
Duplicate orders (same event+market+side+price, 30s bucket) are refused.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def trade_id(event_id: str, market: str, side: str, price: float) -> str:
    key = f"{event_id}|{market}|{side}|{price:.4f}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def dedupe_key(event_id: str, market: str, side: str, price: float,
               bucket_seconds: int = 30) -> str:
    return f"{event_id}|{market}|{side}|{price:.4f}|bucket={bucket_seconds}"


def _chain_hash(prev: Optional[str], record: Dict) -> str:
    payload = json.dumps(record, sort_keys=True, default=str)
    return hashlib.sha256(f"{prev or 'GENESIS'}|{payload}".encode("utf-8")).hexdigest()


class TradeLedger:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._dedupe_seen: Dict[str, str] = {}
        self._prev_hash: Optional[str] = None
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        with open(self.path, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
        for ln in lines:
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError:
                continue
            key = rec.get("dedupe_key")
            if rec.get("type") == "entry" and key:
                self._dedupe_seen[key] = rec.get("trade_id", "")
        if lines:
            try:
                self._prev_hash = json.loads(lines[-1]).get("chain_hash")
            except json.JSONDecodeError:
                self._prev_hash = None

    def entry_exists(self, event_id: str, market: str, side: str, price: float) -> bool:
        tid = trade_id(event_id, market, side, price)
        key = dedupe_key(event_id, market, side, price)
        return (key in self._dedupe_seen) or (tid in self._dedupe_seen.values())

    def record(self, record: Dict) -> Dict:
        """Append an entry record. Returns {accepted, record|reason}."""
        price = float(record.get("price", 0.0))
        key = record.get("dedupe_key") or dedupe_key(
            record.get("event_id", "?"), record.get("market", "?"),
            record.get("side", "?"), price, record.get("bucket_seconds", 30))
        tid = record.get("trade_id") or trade_id(
            record.get("event_id", "?"), record.get("market", "?"),
            record.get("side", "?"), price)
        if key in self._dedupe_seen or tid in self._dedupe_seen.values():
            return {"accepted": False, "reason": "duplicate_trade_rejected",
                    "record": {"trade_id": tid, "dedupe_key": key}}
        now = now_utc_iso()
        rec = {
            "type": "entry",
            "trade_id": tid,
            "event_id": record.get("event_id"),
            "event_type": record.get("event_type"),
            "market": record.get("market"),
            "side": record.get("side"),
            "price": price,
            "stake": float(record.get("stake", 0.0)),
            "units": float(record.get("units", 1.0)),
            "timestamp_utc": record.get("timestamp_utc") or now,
            "reasoning": record.get("reasoning", ""),
            "gate_outcome": record.get("gate_outcome", {}),
            "status": "open",
            "legs_parlay": record.get("legs_parlay", []),
            "correlations": record.get("correlations", {}),
            "sources": record.get("sources", []),
            "dedupe_key": key,
        }
        rec["chain_hash"] = _chain_hash(self._prev_hash, rec)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True, default=str) + "\n")
        self._dedupe_seen[key] = tid
        self._prev_hash = rec["chain_hash"]
        return {"accepted": True, "record": rec}

    def settle(self, trade_id_: str, outcome: str, payout: float, roi: float,
               timestamp: Optional[str] = None) -> Dict:
        """Append a settlement entry for an open trade."""
        entry = self._find_entry(trade_id_)
        if entry is None:
            return {"accepted": False, "reason": "trade_not_found"}
        if any(r.get("type") == "settlement" and r.get("trade_id") == trade_id_
               for r in self.load_all()):
            return {"accepted": False, "reason": "already_settled"}
        now = now_utc_iso()
        rec = {
            "type": "settlement",
            "trade_id": trade_id_,
            "event_id": entry.get("event_id"),
            "event_type": entry.get("event_type"),
            "market": entry.get("market"),
            "side": entry.get("side"),
            "timestamp_utc": timestamp or now,
            "outcome": outcome,
            "payout": float(payout),
            "roi": float(roi),
            "entry_stake": entry.get("stake"),
            "entry_price": entry.get("price"),
        }
        rec["chain_hash"] = _chain_hash(self._prev_hash, rec)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True, default=str) + "\n")
        self._prev_hash = rec["chain_hash"]
        return {"accepted": True, "record": rec}

    def _find_entry(self, trade_id_: str) -> Optional[Dict]:
        for rec in self.load_all():
            if rec.get("type") == "entry" and rec.get("trade_id") == trade_id_:
                return rec
        return None

    def load_all(self) -> List[Dict]:
        if not self.path.exists():
            return []
        out = []
        with open(self.path, "r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                try:
                    out.append(json.loads(ln))
                except json.JSONDecodeError:
                    continue
        return out

    def settled_map(self) -> Dict[str, Dict]:
        return {r["trade_id"]: r for r in self.load_all()
                if r.get("type") == "settlement"}

    def entries_view(self) -> List[Dict]:
        settled = self.settled_map()
        view = []
        for rec in self.load_all():
            if rec.get("type") != "entry":
                continue
            entry = dict(rec)
            s = settled.get(rec.get("trade_id"))
            entry["status"] = "settled" if s else "open"
            if s:
                entry["outcome"] = s.get("outcome")
                entry["payout"] = s.get("payout")
                entry["roi"] = s.get("roi")
                entry["settlement_timestamp_utc"] = s.get("timestamp_utc")
            view.append(entry)
        return view

    def audit(self) -> Dict:
        records = self.load_all()
        prev = None
        problems: List[str] = []
        for idx, rec in enumerate(records):
            expected = _chain_hash(prev, {k: v for k, v in rec.items()
                                          if k != "chain_hash"})
            if rec.get("chain_hash") != expected:
                problems.append(f"entry {idx}: chain hash mismatch")
            prev = rec.get("chain_hash")
        # dedupe check on entry records
        dup_keys: Dict[str, int] = {}
        for rec in records:
            if rec.get("type") == "entry":
                k = rec.get("dedupe_key")
                if k:
                    dup_keys[k] = dup_keys.get(k, 0) + 1
        for k, c in dup_keys.items():
            if c > 1:
                problems.append(f"duplicate dedupe key with {c} entries: {k}")
        return {"entries": len(records), "entries_count": sum(1 for r in records if r.get("type") == "entry"),
                "settlements_count": sum(1 for r in records if r.get("type") == "settlement"),
                "chain_ok": not problems,
                "problems": problems}
