# file-uid: f756718d72d2cfa9 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Trade journal (SQLite): every considered, accepted and rejected trade.

One row per *decision* (including rejections with full gate reasoning) and one
row per *order* with a UNIQUE client_order_id, which makes duplicate order
submission structurally impossible at the journal layer as well as at Kalshi
(deterministic client_order_id in kalshi_client.py).
"""
from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path

from .utils import canonical_json, now_iso, sha256_hex

SCHEMA = """
CREATE TABLE IF NOT EXISTS decisions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  event_key TEXT NOT NULL,
  strategy_id TEXT NOT NULL,
  league TEXT, category TEXT, market_ticker TEXT,
  selection TEXT, model_prob REAL, market_price_usd REAL,
  edge REAL, ev_per_contract REAL,
  gate_results_json TEXT NOT NULL,
  gate_pass_fraction REAL, gates_passed INTEGER, gates_total INTEGER,
  hard_fail TEXT,
  decision TEXT NOT NULL,          -- PLACED_DEMO | PLACED_PAPER | REJECTED | CONSIDERED_NO_TRADE
  units REAL, contracts REAL, unit_usd REAL,
  reasoning TEXT NOT NULL,
  decision_hash TEXT NOT NULL,
  provenance_json TEXT
);
CREATE TABLE IF NOT EXISTS orders (
  client_order_id TEXT PRIMARY KEY,
  decision_id INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  ticker TEXT NOT NULL, side TEXT NOT NULL, outcome_yes INTEGER NOT NULL,
  price_usd REAL NOT NULL, count REAL NOT NULL,
  mode TEXT NOT NULL,              -- DEMO_API | PAPER | MOCK
  exchange_order_id TEXT, status TEXT NOT NULL DEFAULT 'submitted',
  response_json TEXT
);
CREATE TABLE IF NOT EXISTS price_ticks (
  ticker TEXT NOT NULL, ts_iso TEXT NOT NULL, ts_epoch_sec REAL NOT NULL,
  price_usd REAL, yes_bid REAL, yes_ask REAL, volume REAL,
  source TEXT
);
CREATE INDEX IF NOT EXISTS idx_ticks_ticker_ts ON price_ticks(ticker, ts_epoch_sec);
CREATE TABLE IF NOT EXISTS settlements (
  event_key TEXT PRIMARY KEY,
  settled_at TEXT NOT NULL, resolution TEXT NOT NULL,   -- YES | NO
  source_url TEXT, payload_json TEXT
);
CREATE TABLE IF NOT EXISTS outcomes (
  decision_id INTEGER PRIMARY KEY,
  outcome TEXT NOT NULL,           -- WIN | LOSS | VOID
  settled_at TEXT NOT NULL,
  pnl_usd REAL, basis TEXT
);
"""


class TradeJournal:
    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    # -- decisions ---------------------------------------------------------
    def record_decision(self, *, event_key, strategy_id, league, category, market_ticker,
                        selection, model_prob, market_price_usd, edge, ev_per_contract,
                        gate_results, hard_fail, decision, units, contracts, unit_usd,
                        reasoning, provenance=None) -> int:
        passed = sum(1 for g in gate_results if g.get("status") == "PASS")
        total = len(gate_results)
        frac = passed / total if total else 0.0
        payload = {
            "event_key": event_key, "strategy_id": strategy_id, "ticker": market_ticker,
            "selection": selection, "model_prob": model_prob, "price": market_price_usd,
            "decision": decision, "units": units, "contracts": contracts,
            "gates": passed, "total": total, "created_at": now_iso(),
        }
        dh = sha256_hex(canonical_json(payload))
        if str(decision).startswith("PLACED"):
            # Prevent duplicate open positions: the same (event, selection,
            # strategy) re-decided in a later cycle must not mint a second
            # PLACED row (would double-count exposure and double-settle PnL).
            # Non-PLACED considerations always record (audit trail). Once the
            # open position has an outcome, a fresh PLACED may record again.
            with self._lock:
                row = self.conn.execute(
                    """SELECT d.id FROM decisions d
                       WHERE d.event_key=? AND COALESCE(d.selection,'')=COALESCE(?,'')
                         AND d.strategy_id=? AND d.decision LIKE 'PLACED%'
                         AND NOT EXISTS (SELECT 1 FROM outcomes o WHERE o.decision_id=d.id)
                       ORDER BY d.id LIMIT 1""",
                    (event_key, selection, strategy_id)).fetchone()
                if row is not None:
                    return row["id"] if hasattr(row, "keys") else row[0]
        with self._lock:
            cur = self.conn.execute(
                """INSERT INTO decisions (created_at,event_key,strategy_id,league,category,
                   market_ticker,selection,model_prob,market_price_usd,edge,ev_per_contract,
                   gate_results_json,gate_pass_fraction,gates_passed,gates_total,hard_fail,
                   decision,units,contracts,unit_usd,reasoning,decision_hash,provenance_json)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (now_iso(), event_key, strategy_id, league, category, market_ticker,
                 selection, model_prob, market_price_usd, edge, ev_per_contract,
                 json.dumps(gate_results), frac, passed, total, hard_fail,
                 decision, units, contracts, unit_usd, reasoning, dh,
                 json.dumps(provenance or {})),
            )
            self.conn.commit()
            return cur.lastrowid

    def decision_hash(self, decision_id: int) -> str:
        row = self.conn.execute("SELECT decision_hash FROM decisions WHERE id=?",
                                (decision_id,)).fetchone()
        return row["decision_hash"] if row else ""

    # -- orders (duplicate-proof) -------------------------------------------
    def record_order(self, client_order_id, decision_id, ticker, side, outcome_yes,
                     price_usd, count, mode, exchange_order_id=None, status="submitted",
                     response=None) -> bool:
        """Return False (and insert nothing) if client_order_id already exists."""
        with self._lock:
            cur = self.conn.execute(
                """INSERT OR IGNORE INTO orders (client_order_id,decision_id,created_at,ticker,
                   side,outcome_yes,price_usd,count,mode,exchange_order_id,status,response_json)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (client_order_id, decision_id, now_iso(), ticker, side,
                 1 if outcome_yes else 0, price_usd, count, mode,
                 exchange_order_id, status, json.dumps(response or {})),
            )
            self.conn.commit()
            return cur.rowcount == 1

    def order_exists(self, client_order_id: str) -> bool:
        return self.conn.execute(
            "SELECT 1 FROM orders WHERE client_order_id=?", (client_order_id,)).fetchone() is not None

    def update_order(self, client_order_id, status=None, exchange_order_id=None, response=None):
        fields, vals = [], []
        if status is not None:
            fields.append("status=?"); vals.append(status)
        if exchange_order_id is not None:
            fields.append("exchange_order_id=?"); vals.append(exchange_order_id)
        if response is not None:
            fields.append("response_json=?"); vals.append(json.dumps(response))
        if fields:
            with self._lock:
                self.conn.execute(
                    f"UPDATE orders SET {','.join(fields)} WHERE client_order_id=?",
                    (*vals, client_order_id))
                self.conn.commit()

    # -- price/time ticks -----------------------------------------------------
    def record_tick(self, ticker, price_usd, yes_bid=None, yes_ask=None, volume=None,
                    ts_epoch_sec=None, source="kalshi-demo-rest"):
        import time
        with self._lock:
            self.conn.execute(
                "INSERT INTO price_ticks (ticker,ts_iso,ts_epoch_sec,price_usd,yes_bid,yes_ask,volume,source) VALUES (?,?,?,?,?,?,?,?)",
                (ticker, now_iso(), ts_epoch_sec if ts_epoch_sec is not None else time.time(),
                 price_usd, yes_bid, yes_ask, volume, source))
            self.conn.commit()

    def ticks(self, ticker: str) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM price_ticks WHERE ticker=? ORDER BY ts_epoch_sec", (ticker,)).fetchall()
        return [dict(r) for r in rows]

    # -- settlement / outcomes --------------------------------------------------
    def record_settlement(self, event_key, resolution, source_url, payload=None) -> bool:
        """Settle only after final verification; first verified settlement wins."""
        with self._lock:
            cur = self.conn.execute(
                "INSERT OR IGNORE INTO settlements (event_key,settled_at,resolution,source_url,payload_json) VALUES (?,?,?,?,?)",
                (event_key, now_iso(), resolution, source_url, json.dumps(payload or {})))
            self.conn.commit()
            return cur.rowcount == 1

    def record_outcome(self, decision_id, outcome, pnl_usd, basis) -> bool:
        with self._lock:
            cur = self.conn.execute(
                "INSERT OR IGNORE INTO outcomes (decision_id,outcome,settled_at,pnl_usd,basis) VALUES (?,?,?,?,?)",
                (decision_id, outcome, now_iso(), pnl_usd, basis))
            self.conn.commit()
            return cur.rowcount == 1

    # -- queries ------------------------------------------------------------------
    def all_decisions(self) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM decisions ORDER BY id").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["gate_results"] = json.loads(d.pop("gate_results_json") or "[]")
            d["provenance"] = json.loads(d.pop("provenance_json") or "{}")
            out.append(d)
        return out

    def settled_trades(self) -> list[dict]:
        rows = self.conn.execute(
            """SELECT d.*, o.outcome_pick AS pick, oc.outcome, oc.pnl_usd, oc.basis, oc.settled_at AS outcome_at
               FROM decisions d JOIN outcomes oc ON oc.decision_id=d.id
               LEFT JOIN orders o ON o.decision_id=d.id ORDER BY d.id""").fetchall() \
            if False else self.conn.execute(
            """SELECT d.*, oc.outcome, oc.pnl_usd, oc.basis, oc.settled_at AS outcome_at,
                      o.price_usd AS order_price, o.count AS order_count, o.mode
               FROM decisions d JOIN outcomes oc ON oc.decision_id=d.id
               LEFT JOIN orders o ON o.decision_id=d.id ORDER BY d.id""").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["gate_results"] = json.loads(d.pop("gate_results_json") or "[]")
            out.append(d)
        return out

    def summary(self) -> dict:
        dec = self.conn.execute("SELECT decision, COUNT(*) c FROM decisions GROUP BY decision").fetchall()
        outc = self.conn.execute(
            "SELECT outcome, COUNT(*) c, COALESCE(SUM(pnl_usd),0) s FROM outcomes GROUP BY outcome").fetchall()
        ticks = self.conn.execute("SELECT COUNT(*) c, COUNT(DISTINCT ticker) t FROM price_ticks").fetchone()
        return {
            "decisions_by_type": {r["decision"]: r["c"] for r in dec},
            "outcomes": {r["outcome"]: {"n": r["c"], "pnl_usd": round(r["s"], 4)} for r in outc},
            "price_ticks": ticks["c"], "tickers_tracked": ticks["t"],
        }
