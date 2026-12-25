"""SQLite store: trades, ticks (price-time), games/finals, injuries, gates.

One row per game in `finals` (date, teams, final score, quarter scores).
Every placed demo trade stores: price, timestamp (s + ms), reasoning JSON,
gates JSON, idempotency key (duplicate prevention), outcome/ROI after settle.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS trades(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts REAL NOT NULL, ts_ms INTEGER NOT NULL,
  idempotency_key TEXT UNIQUE NOT NULL,
  client_order_id TEXT,
  ticker TEXT NOT NULL, event_type TEXT NOT NULL,
  sport TEXT, strategy TEXT NOT NULL,
  side TEXT NOT NULL, action TEXT NOT NULL DEFAULT 'buy',
  price_cents REAL NOT NULL, count REAL NOT NULL, units REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'placed',
  kalshi_order_id TEXT, response_json TEXT,
  reasoning TEXT NOT NULL, gates_json TEXT NOT NULL,
  model_prob REAL, market_prob REAL, edge REAL,
  estimator_a REAL, estimator_b REAL, disagreement REAL,
  outcome TEXT, pnl_cents REAL, roi REAL, settled_at REAL,
  exit_reasoning TEXT
);
CREATE TABLE IF NOT EXISTS ticks(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts REAL NOT NULL, ticker TEXT NOT NULL, series TEXT,
  yes_bid REAL, yes_ask REAL, yes_last REAL, no_bid REAL, no_ask REAL,
  volume REAL, source TEXT
);
CREATE INDEX IF NOT EXISTS idx_ticks_ticker_ts ON ticks(ticker, ts);
CREATE TABLE IF NOT EXISTS finals(
  game_id TEXT PRIMARY KEY, date TEXT NOT NULL,
  sport TEXT NOT NULL, home_team TEXT NOT NULL, away_team TEXT NOT NULL,
  home_score INTEGER, away_score INTEGER,
  quarters_json TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'final',
  source TEXT NOT NULL, fetched_at REAL NOT NULL, sha256 TEXT
);
CREATE TABLE IF NOT EXISTS injury_reports(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  team TEXT NOT NULL, report_ts REAL NOT NULL, source_url TEXT NOT NULL,
  stored_path TEXT, sha256 TEXT, text_sha256 TEXT,
  diff_json TEXT, fetched_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger(
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  ts REAL NOT NULL, kind TEXT NOT NULL, ref TEXT NOT NULL,
  payload_json TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS snapshots(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts REAL NOT NULL, kind TEXT NOT NULL, source_url TEXT,
  sha256 TEXT, path TEXT, note TEXT
);
"""


class Store:
    def __init__(self, db_path: Path | str):
        self.path = Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(self.path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        with self._lock:
            self.conn.executescript(SCHEMA)
            self.conn.commit()

    def close(self):
        with self._lock:
            self.conn.close()

    # -- trades -----------------------------------------------------------
    def trade_exists(self, idempotency_key: str) -> bool:
        r = self.conn.execute("SELECT 1 FROM trades WHERE idempotency_key=?",
                              (idempotency_key,)).fetchone()
        return r is not None

    def insert_trade(self, *, idempotency_key, client_order_id, ticker, event_type,
                     sport, strategy, side, action, price_cents, count, units,
                     status, kalshi_order_id, response, reasoning, gates,
                     model_prob=None, market_prob=None, edge=None,
                     estimator_a=None, estimator_b=None, disagreement=None) -> int:
        now = time.time()
        with self._lock:
            cur = self.conn.execute(
                """INSERT INTO trades(ts,ts_ms,idempotency_key,client_order_id,ticker,event_type,
                   sport,strategy,side,action,price_cents,count,units,status,kalshi_order_id,
                   response_json,reasoning,gates_json,model_prob,market_prob,edge,
                   estimator_a,estimator_b,disagreement)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (now, int(now * 1000), idempotency_key, client_order_id, ticker, event_type,
                 sport, strategy, side, action, price_cents, count, units, status,
                 kalshi_order_id, json.dumps(response or {})[:8000], reasoning,
                 json.dumps(gates), model_prob, market_prob, edge,
                 estimator_a, estimator_b, disagreement))
            self.conn.commit()
            return cur.lastrowid

    def settle_trade(self, trade_id: int, outcome: str, pnl_cents: float, roi: float,
                     exit_reasoning: str):
        with self._lock:
            self.conn.execute(
                "UPDATE trades SET outcome=?,pnl_cents=?,roi=?,settled_at=?,status='settled',exit_reasoning=? WHERE id=?",
                (outcome, pnl_cents, roi, time.time(), exit_reasoning, trade_id))
            self.conn.commit()

    def all_trades(self):
        return [dict(r) for r in self.conn.execute("SELECT * FROM trades ORDER BY id")]

    def open_trades(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM trades WHERE status IN ('placed','open','paper','approved_not_executed') ORDER BY id")]

    # -- ticks ------------------------------------------------------------
    def insert_tick(self, ticker, series=None, yes_bid=None, yes_ask=None, yes_last=None,
                    no_bid=None, no_ask=None, volume=None, source="rest-poll"):
        with self._lock:
            self.conn.execute(
                "INSERT INTO ticks(ts,ticker,series,yes_bid,yes_ask,yes_last,no_bid,no_ask,volume,source) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (time.time(), ticker, series, yes_bid, yes_ask, yes_last, no_bid, no_ask, volume, source))
            self.conn.commit()

    def ticks_for(self, ticker, limit=100000):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM ticks WHERE ticker=? ORDER BY ts LIMIT ?", (ticker, limit))]

    def sharp_moves(self, min_move=0.10):
        """Consecutive-tick |Δprice| >= $0.10 (10 cents) in yes_last."""
        out = []
        tickers = [r[0] for r in self.conn.execute("SELECT DISTINCT ticker FROM ticks")]
        for t in tickers:
            rows = self.ticks_for(t)
            for a, b in zip(rows, rows[1:]):
                if a["yes_last"] is None or b["yes_last"] is None:
                    continue
                d = b["yes_last"] - a["yes_last"]
                if abs(d) >= min_move:
                    out.append({"ticker": t, "from_ts": a["ts"], "to_ts": b["ts"],
                                "from_price": a["yes_last"], "to_price": b["yes_last"],
                                "move": d})
        return sorted(out, key=lambda x: -abs(x["move"]))

    # -- finals / injuries / snapshots ------------------------------------
    def upsert_final(self, *, game_id, date, sport, home_team, away_team, home_score,
                     away_score, quarters, source, sha256=None):
        with self._lock:
            self.conn.execute(
                """INSERT INTO finals(game_id,date,sport,home_team,away_team,home_score,
                   away_score,quarters_json,status,source,fetched_at,sha256)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(game_id) DO UPDATE SET date=excluded.date,
                   home_score=excluded.home_score,away_score=excluded.away_score,
                   quarters_json=excluded.quarters_json,status=excluded.status,
                   source=excluded.source,fetched_at=excluded.fetched_at,sha256=excluded.sha256""",
                (game_id, date, sport, home_team, away_team, home_score, away_score,
                 json.dumps(quarters), "final", source, time.time(), sha256))
            self.conn.commit()

    def finals(self, sport=None):
        q = "SELECT * FROM finals" + (" WHERE sport=?" if sport else "") + " ORDER BY date,game_id"
        return [dict(r) for r in self.conn.execute(q, (sport,) if sport else ())]

    def add_injury_report(self, *, team, report_ts, source_url, stored_path, sha256, text_sha256, diff):
        with self._lock:
            self.conn.execute(
                "INSERT INTO injury_reports(team,report_ts,source_url,stored_path,sha256,text_sha256,diff_json,fetched_at) VALUES(?,?,?,?,?,?,?,?)",
                (team, report_ts, source_url, stored_path, sha256, text_sha256,
                 json.dumps(diff), time.time()))
            self.conn.commit()

    def injury_reports(self, team=None):
        q = "SELECT * FROM injury_reports" + (" WHERE team=?" if team else "") + " ORDER BY report_ts"
        return [dict(r) for r in self.conn.execute(q, (team,) if team else ())]

    def add_snapshot(self, kind, source_url, data: bytes, note=""):
        digest = hashlib.sha256(data).hexdigest()
        with self._lock:
            self.conn.execute("INSERT INTO snapshots(ts,kind,source_url,sha256,path,note) VALUES(?,?,?,?,?,?)",
                              (time.time(), kind, source_url, digest, "", note))
            self.conn.commit()
        return digest

    # -- tamper-evident ledger --------------------------------------------
    def ledger_append(self, kind: str, ref: str, payload: dict) -> dict:
        with self._lock:
            row = self.conn.execute("SELECT hash FROM ledger ORDER BY seq DESC LIMIT 1").fetchone()
            prev = row[0] if row else "0" * 64
            ts = time.time()
            body = {"ts": ts, "kind": kind, "ref": ref, "payload": payload, "prev_hash": prev}
            h = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
            self.conn.execute(
                "INSERT INTO ledger(ts,kind,ref,payload_json,prev_hash,hash) VALUES(?,?,?,?,?,?)",
                (ts, kind, ref, json.dumps(payload, sort_keys=True), prev, h))
            self.conn.commit()
            return {"ts": ts, "kind": kind, "ref": ref, "payload": payload, "prev_hash": prev, "hash": h}

    def ledger_verify(self):
        rows = self.conn.execute("SELECT * FROM ledger ORDER BY seq").fetchall()
        prev = "0" * 64
        for r in rows:
            body = {"ts": r["ts"], "kind": r["kind"], "ref": r["ref"],
                    "payload": json.loads(r["payload_json"]), "prev_hash": r["prev_hash"]}
            h = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
            if h != r["hash"] or r["prev_hash"] != prev:
                return {"ok": False, "at_seq": r["seq"], "rows": len(rows)}
            prev = r["hash"]
        return {"ok": True, "rows": len(rows), "head": prev}

    def ledger_entries(self):
        return [dict(r) for r in self.conn.execute("SELECT * FROM ledger ORDER BY seq")]
