"""Tamper-evident trade ledger + SQLite analytics store.

Design (matches the project requirements):

* every published pick is written to ``data/db/ledger.jsonl`` as a sealed,
  chained record: ``prev_hash`` links to the previous record, ``record_hash``
  covers the payload, so any edit breaks the chain;
* the hash is *published before* the bet is placed (``state == published``) and
  verified after settlement (``state == settled``);
* an identical mirror lives in SQLite for querying / reporting.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "data" / "db"
LEDGER_PATH = DB_DIR / "ledger.jsonl"
DB_PATH = DB_DIR / "savehumanity.db"


def sha256_json(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def chain_hash(prev: str, payload_hash: str) -> str:
    """Record hash = SHA-256(prev_record_hash + payload_hash)."""
    return hashlib.sha256((prev + payload_hash).encode()).hexdigest()


SCHEMA = """
CREATE TABLE IF NOT EXISTS trades (
    seq            INTEGER PRIMARY KEY AUTOINCREMENT,
    record_hash    TEXT UNIQUE NOT NULL,
    prev_hash      TEXT,
    state          TEXT NOT NULL,
    pick_hash      TEXT,
    event_ticker   TEXT,
    event_title    TEXT,
    market_ticker  TEXT,
    market_title   TEXT,
    side           TEXT,
    outcome_label  TEXT,
    units          REAL,
    count          INTEGER,
    entry_price    REAL,
    exit_price     REAL,
    entry_ts       REAL,
    exit_ts        REAL,
    reasoning      TEXT,
    gates_passed   TEXT,
    gates_total    INTEGER,
    gates_passed_n INTEGER,
    strategy       TEXT,
    settle_rule    TEXT,
    pnl            REAL,
    roi            REAL,
    metadata       TEXT
);
CREATE TABLE IF NOT EXISTS price_points (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ts           REAL NOT NULL,
    event_ticker TEXT,
    market_ticker TEXT,
    price_yes    REAL,
    price_no     REAL,
    note         TEXT
);
CREATE TABLE IF NOT EXISTS price_jumps (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ts           REAL,
    event_ticker TEXT,
    market_ticker TEXT,
    price_yes    REAL,
    move         REAL,
    news_url     TEXT,
    headline     TEXT
);
CREATE TABLE IF NOT EXISTS events (
    event_ticker TEXT PRIMARY KEY,
    title        TEXT,
    category     TEXT,
    close_time   REAL,
    status       TEXT,
    settled_value TEXT,
    settled_ts   REAL
);
CREATE TABLE IF NOT EXISTS chains (
    key TEXT PRIMARY KEY, value TEXT
);
"""


@dataclass
class TradeRecord:
    event_ticker: str
    market_ticker: str
    side: str
    outcome_label: str
    units: float
    count: int
    entry_price: float
    strategy: str
    reasoning: str
    gates_passed: int
    gates_total: int
    settle_rule: str
    event_title: str = ""
    market_title: str = ""
    exit_price: float | None = None
    entry_ts: float | None = None
    exit_ts: float | None = None
    pnl: float | None = None
    roi: float | None = None
    state: str = "published"
    metadata: dict[str, Any] = None  # type: ignore[assignment]


class Ledger:
    """Append-only, hash-chained ledger backed by JSONL + SQLite."""

    def __init__(self, ledger_path: Path = LEDGER_PATH, db_path: Path = DB_PATH):
        self.ledger_path = Path(ledger_path)
        self.db_path = Path(db_path)
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    # -- chain -------------------------------------------------------------
    def _tail_hash(self) -> str:
        """The record_hash of the last sealed record (the chain head)."""
        if not self.ledger_path.exists():
            return "GENESIS"
        last = None
        with self.ledger_path.open() as fh:
            for line in fh:
                line = line.strip()
                if line:
                    last = line
        if not last:
            return "GENESIS"
        return json.loads(last).get("record_hash", "GENESIS")

    def seal(self, rec: TradeRecord) -> tuple[str, str]:
        """Hash + append a pick record. Returns ``(record_hash, payload_hash)``."""
        payload = asdict(rec)
        payload.setdefault("metadata", {})
        payload.setdefault("entry_ts", time.time())
        payload_hash = sha256_json(payload)
        prev = self._tail_hash()
        record_hash = chain_hash(prev, payload_hash)
        record = {
            "seq": self._next_seq(),
            "prev_hash": prev,
            "record_hash": record_hash,
            "payload_hash": payload_hash,
            "payload": payload,
            "sealed_at": time.time(),
        }
        with self.ledger_path.open("a") as fh:
            fh.write(json.dumps(record, sort_keys=True) + "\n")
        self._upsert(payload, record_hash, prev)
        return record_hash, payload_hash

    def _next_seq(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT seq FROM trades ORDER BY seq DESC LIMIT 1").fetchone()
            return (row[0] + 1) if row else 1

    def _upsert(self, payload: dict, record_hash: str, prev: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT OR REPLACE INTO trades (
                       record_hash, prev_hash, state, pick_hash, event_ticker,
                       event_title, market_ticker, market_title, side,
                       outcome_label, units, count, entry_price, exit_price,
                       entry_ts, exit_ts, reasoning, gates_passed, gates_total,
                       gates_passed_n, strategy, settle_rule, pnl, roi, metadata
                   ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    record_hash, prev, payload.get("state", "published"),
                    payload.get("pick_hash"), payload.get("event_ticker"),
                    payload.get("event_title"), payload.get("market_ticker"),
                    payload.get("market_title"), payload.get("side"),
                    payload.get("outcome_label"), payload.get("units"),
                    payload.get("count"), payload.get("entry_price"),
                    payload.get("exit_price"), payload.get("entry_ts"),
                    payload.get("exit_ts"), payload.get("reasoning"),
                    payload.get("gates_passed"), payload.get("gates_total"),
                    payload.get("gates_passed"), payload.get("strategy"),
                    payload.get("settle_rule"), payload.get("pnl"),
                    payload.get("roi"), json.dumps(payload.get("metadata", {})),
                ),
            )
            conn.commit()

    # -- settlement --------------------------------------------------------
    def settle(
        self,
        record_hash: str,
        exit_price: float,
        outcome: str,
        pnl: float,
        exit_ts: float | None = None,
    ) -> bool:
        """Mark a sealed pick as settled and verify the hash chain still holds."""
        ok = self.verify()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT seq, exit_price FROM trades WHERE record_hash=?",
                (record_hash,),
            ).fetchone()
            if not row:
                return False
            seq = row[0]
            cost = 1.0  # 1-unit standard bet
            roi = (pnl / cost) if cost else 0.0
            conn.execute(
                """UPDATE trades SET state='settled', exit_price=?, exit_ts=?,
                       pnl=?, roi=?, outcome_label=? WHERE seq=?""",
                (exit_price, exit_ts or time.time(), pnl, roi, outcome, seq),
            )
            conn.commit()
        return ok

    # -- verification ------------------------------------------------------
    def verify(self) -> bool:
        """Recompute the hash chain from GENESIS; True if every link holds."""
        if not self.ledger_path.exists():
            return True
        prev = "GENESIS"
        n = 0
        with self.ledger_path.open() as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                if rec["prev_hash"] != prev:
                    return False
                expected = chain_hash(prev, rec["payload_hash"])
                if expected != rec["record_hash"]:
                    return False
                if sha256_json(rec["payload"]) != rec["payload_hash"]:
                    return False
                prev = rec["record_hash"]
                n += 1
        return True

    def integrity_report(self) -> dict:
        if not self.ledger_path.exists():
            return {"records": 0, "valid": True}
        recs = [json.loads(l) for l in self.ledger_path.read_text().splitlines() if l.strip()]
        bad = []
        prev = "GENESIS"
        for rec in recs:
            if rec["prev_hash"] != prev:
                bad.append(rec.get("seq"))
                continue
            if chain_hash(prev, rec["payload_hash"]) != rec["record_hash"]:
                bad.append(rec.get("seq"))
                continue
            if sha256_json(rec["payload"]) != rec["payload_hash"]:
                bad.append(rec.get("seq"))
            prev = rec["record_hash"]
        return {"records": len(recs), "valid": not bad, "broken_at": bad}

    # -- price series ------------------------------------------------------
    def record_price(
        self,
        event_ticker: str,
        market_ticker: str,
        price_yes: float,
        ts: float | None = None,
        note: str = "",
    ) -> None:
        price_no = round(1.0 - float(price_yes), 4)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO price_points
                   (ts, event_ticker, market_ticker, price_yes, price_no, note)
                   VALUES (?,?,?,?,?,?)""",
                (ts or time.time(), event_ticker, market_ticker, price_yes, price_no, note),
            )
            conn.commit()

    def record_jump(
        self, event_ticker: str, market_ticker: str, price_yes: float,
        move: float, news_url: str = "", headline: str = "", ts: float | None = None,
    ) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO price_jumps
                   (ts, event_ticker, market_ticker, price_yes, move, news_url, headline)
                   VALUES (?,?,?,?,?,?,?)""",
                (ts or time.time(), event_ticker, market_ticker, price_yes, move, news_url, headline),
            )
            conn.commit()

    def record_event(self, **fields) -> None:
        fields.setdefault("status", "open")
        cols = ", ".join(fields)
        qs = ", ".join("?" for _ in fields)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                f"INSERT OR REPLACE INTO events ({cols}) VALUES ({qs})",
                tuple(fields.values()),
            )
            conn.commit()

    def queries(self) -> dict:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            return {
                "trades": [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY seq")],
                "price_points": [dict(r) for r in conn.execute(
                    "SELECT * FROM price_points ORDER BY ts")],
                "price_jumps": [dict(r) for r in conn.execute(
                    "SELECT * FROM price_jumps ORDER BY ts DESC")],
                "events": [dict(r) for r in conn.execute("SELECT * FROM events")],
            }


def ensure_ledger() -> Ledger:
    return Ledger()
