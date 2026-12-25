"""ledger — tamper-evident, hash-chained trade/pick ledger.

Chain rule: hash_n = sha256( hash_{n-1} + canonical(payload_n) )
Every pick is SEALED (appended with status=sealed, with its full reasoning and
gate results) before the event starts, then SETTLED from verified official
results; a final VERIFY pass recomputes the chain and flags any break.

Record types:
  prereg  — strategy pre-registration freeze (content hash)
  pick    — sealed pre-event pick: signal, both estimators, sim result, all
            gate results, sizing rationale, intended order
  order   — order placed on the demo exchange (fill or rejection)
  settle  — settlement: official result, source, realized PnL, hash check
  note    — audit notes (rejections with concerns, environment switches)
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Callable, Dict, List, Optional

from . import uids
from .model_core import canonical, sha256_hex

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
LEDGER_DIR = os.path.join(PKG_DIR, "data", "generated", "ledger")


class Ledger:
    def __init__(self, ledger_dir: str = LEDGER_DIR, name_tag: str = "trade-ledger"):
        self.dir = ledger_dir
        os.makedirs(self.dir, exist_ok=True)
        self.path = os.path.join(self.dir, uids.unique_name(name_tag, ".jsonl", kind="ledger"))

    # ------------------------------------------------------------- appending
    def append(self, rec_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        prev = self.head_hash()
        record = {
            "seq": self.length() + 1,
            "t_s": int(time.time()),
            "type": rec_type,
            "payload": payload,
            "prev_hash": prev,
        }
        record["hash"] = sha256_hex(prev + canonical(payload))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")
        return record

    def seal_pick(self, pick: Dict[str, Any]) -> Dict[str, Any]:
        """Seal a pick before the event starts. The pick dict must carry
        ticker, side, price, reasoning, gates, estimators, sizing."""
        required = ("ticker", "side", "price_c", "reasoning", "gate_results",
                    "p_power", "p_market_anchored", "sizing")
        missing = [k for k in required if k not in pick]
        if missing:
            raise ValueError(f"pick missing fields: {missing}")
        payload = {**pick, "status": "sealed", "sealed_at_s": int(time.time())}
        return self.append("pick", payload)

    def record_order(self, order: Dict[str, Any]) -> Dict[str, Any]:
        return self.append("order", {**order, "recorded_at_s": int(time.time())})

    def settle(self, ticker: str, result: str, source: str,
               realized_pnl_c: Optional[int] = None,
               verification: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = {"ticker": ticker, "result": result, "source": source,
                   "realized_pnl_c": realized_pnl_c,
                   "verification": verification or {},
                   "settled_at_s": int(time.time())}
        return self.append("settle", payload)

    def note(self, text: str, **fields: Any) -> Dict[str, Any]:
        return self.append("note", {"text": text, **fields})

    # -------------------------------------------------------------- reading
    def head_hash(self) -> str:
        last = self.last_record()
        return (last or {}).get("hash", "0" * 64)

    def length(self) -> int:
        return len(self.read_all())

    def last_record(self) -> Optional[Dict[str, Any]]:
        recs = self.read_all()
        return recs[-1] if recs else None

    def read_all(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.path):
            return []
        out = []
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    out.append(json.loads(line))
        return out

    def picks(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        out = [r for r in self.read_all() if r["type"] == "pick"]
        if status:
            out = [r for r in out if r["payload"].get("status") == status]
        return out

    def settlements(self) -> List[Dict[str, Any]]:
        return [r for r in self.read_all() if r["type"] == "settle"]

    def orders(self) -> List[Dict[str, Any]]:
        return [r for r in self.read_all() if r["type"] == "order"]

    # ----------------------------------------------------------- tamper check
    def verify_chain(self) -> Dict[str, Any]:
        recs = self.read_all()
        breaks = []
        prev = "0" * 64
        for r in recs:
            expect = sha256_hex(prev + canonical(r["payload"]))
            if r.get("prev_hash") != prev or r.get("hash") != expect:
                breaks.append({"seq": r.get("seq"), "stored_hash": r.get("hash"),
                               "expected_hash": expect})
            prev = r.get("hash", expect)
        # sealed-before-start check: EVERY pick with a known close time must
        # have been sealed before that close (pre-tip publication rule)
        sealed_first_violations = []
        for p in self.picks():
            close = p["payload"].get("market_close_s")
            if close and p["t_s"] > int(close):
                sealed_first_violations.append({"ticker": p["payload"]["ticker"],
                                                "sealed_at": p["t_s"], "close_s": close})
        return {"records": len(recs), "chain_ok": not breaks, "breaks": breaks,
                "sealed_before_close_violations": sealed_first_violations,
                "tamper_free": not breaks and not sealed_first_violations,
                "head_hash": prev,
                "verified_at_s": int(time.time())}

    # ---------------------------------------------------------------- output
    def export_state(self) -> Dict[str, Any]:
        recs = self.read_all()
        return {"path": self.path, "records": len(recs),
                "types": {t: sum(1 for r in recs if r["type"] == t)
                          for t in {r["type"] for r in recs}},
                "head_hash": self.head_hash()}


def settlement_stamp(verify_result: Dict[str, Any]) -> str:
    """Visible settlement stamp for reports/dashboard."""
    ok = verify_result.get("tamper_free", False)
    return ("SETTLEMENT STAMP: ledger verified tamper-free, head "
            f"{str(verify_result.get('head_hash'))[:16]}... at "
            f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(verify_result.get('verified_at_s', 0)))}"
            if ok else "SETTLEMENT STAMP: TAMPER DETECTED — see breaks")
