"""SQLite store: price ticks (time in seconds + USD), idempotent orders,
gate reports, official results, injury snapshots, sharp-move events.

SQLite is stdlib and the file lives under data/ so GitHub Actions can
commit it back as the system of record between scheduled runs.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path))
        self.db.row_factory = sqlite3.Row
        self._schema()

    def _schema(self) -> None:
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS ticks(
              ticker TEXT, ts_epoch_s INTEGER, ts_iso TEXT, price_usd REAL,
              yes_bid REAL, yes_ask REAL, source TEXT, PRIMARY KEY(ticker, ts_epoch_s, source));
            CREATE TABLE IF NOT EXISTS orders_idem(
              client_order_id TEXT PRIMARY KEY, ticker TEXT, side TEXT, price REAL,
              count_contracts REAL, status TEXT, response_json TEXT, created_iso TEXT);
            CREATE TABLE IF NOT EXISTS gate_reports(
              candidate_id TEXT PRIMARY KEY, strategy_id TEXT, pass_fraction REAL,
              allows_trade INTEGER, report_json TEXT, created_iso TEXT);
            CREATE TABLE IF NOT EXISTS results(
              game_id TEXT PRIMARY KEY, league TEXT, date_iso TEXT, home_team TEXT,
              away_team TEXT, home_score INTEGER, away_score INTEGER,
              home_periods TEXT, away_periods TEXT, verified INTEGER, provenance_json TEXT);
            CREATE TABLE IF NOT EXISTS injury_snapshots(
              id INTEGER PRIMARY KEY AUTOINCREMENT, game_date TEXT, revision_iso TEXT,
              retrieved_iso TEXT, source_url TEXT, sha256 TEXT UNIQUE, entries_json TEXT);
            CREATE TABLE IF NOT EXISTS sharp_moves(
              id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts_epoch_s INTEGER,
              window_s INTEGER, move_usd REAL, from_price REAL, to_price REAL, news_search_url TEXT);
            CREATE TABLE IF NOT EXISTS findings(
              id INTEGER PRIMARY KEY AUTOINCREMENT, ts_iso TEXT, kind TEXT, detail TEXT);
            """
        )
        self.db.commit()

    # -- ticks ------------------------------------------------------------
    def add_tick(self, ticker: str, ts_epoch_s: int, ts_iso: str, price_usd: float,
                 yes_bid=None, yes_ask=None, source: str = "kalshi") -> bool:
        cur = self.db.execute(
            "INSERT OR IGNORE INTO ticks VALUES (?,?,?,?,?,?,?)",
            (ticker, int(ts_epoch_s), ts_iso, float(price_usd), yes_bid, yes_ask, source))
        self.db.commit()
        return cur.rowcount > 0

    def ticks(self, ticker: str, limit: int = 100000) -> list[dict]:
        rows = self.db.execute(
            "SELECT * FROM ticks WHERE ticker=? ORDER BY ts_epoch_s LIMIT ?", (ticker, limit)).fetchall()
        return [dict(r) for r in rows]

    # -- order idempotency (duplicate-order prevention) -------------------
    def order_seen(self, client_order_id: str) -> dict | None:
        r = self.db.execute("SELECT * FROM orders_idem WHERE client_order_id=?",
                            (client_order_id,)).fetchone()
        return dict(r) if r else None

    def record_order(self, client_order_id: str, ticker: str, side: str, price: float,
                     count: float, status: str, response_json: str, created_iso: str) -> None:
        self.db.execute("INSERT OR IGNORE INTO orders_idem VALUES (?,?,?,?,?,?,?,?)",
                        (client_order_id, ticker, side, price, count, status, response_json, created_iso))
        self.db.commit()

    # -- gate reports ------------------------------------------------------
    def save_gate_report(self, report: dict, allows: bool, created_iso: str) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO gate_reports VALUES (?,?,?,?,?,?)",
            (report["candidate_id"], report["strategy_id"], report["pass_fraction"],
             1 if allows else 0, json.dumps(report), created_iso))
        self.db.commit()

    def gate_reports(self) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM gate_reports ORDER BY created_iso")]

    # -- official results (one row per game; verified finals only) --------
    def upsert_result(self, row: dict) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (row["game_id"], row["league"], row["date_iso"], row["home_team"], row["away_team"],
             row["home_score"], row["away_score"], json.dumps(row.get("home_periods", [])),
             json.dumps(row.get("away_periods", [])), 1 if row.get("verified") else 0,
             json.dumps(row.get("provenance", {}))))
        self.db.commit()

    def result(self, game_id: str) -> dict | None:
        r = self.db.execute("SELECT * FROM results WHERE game_id=?", (game_id,)).fetchone()
        return dict(r) if r else None

    # -- injuries ------------------------------------------------------------
    def add_injury_snapshot(self, game_date: str, revision_iso: str, retrieved_iso: str,
                            source_url: str, sha256: str, entries: list[dict]) -> bool:
        cur = self.db.execute("INSERT OR IGNORE INTO injury_snapshots(game_date,revision_iso,"
                              "retrieved_iso,source_url,sha256,entries_json) VALUES (?,?,?,?,?,?)",
                              (game_date, revision_iso, retrieved_iso, source_url, sha256,
                               json.dumps(entries)))
        self.db.commit()
        return cur.rowcount > 0

    def injury_snapshots(self, limit: int = 50) -> list[dict]:
        rows = self.db.execute("SELECT * FROM injury_snapshots ORDER BY revision_iso DESC LIMIT ?",
                               (limit,)).fetchall()
        return [dict(r) for r in rows]

    # -- sharp moves / findings ----------------------------------------------
    def add_sharp_move(self, ticker: str, ts_epoch_s: int, window_s: int, move: float,
                       frm: float, to: float, news_url: str) -> None:
        self.db.execute("INSERT INTO sharp_moves(ticker,ts_epoch_s,window_s,move_usd,from_price,"
                        "to_price,news_search_url) VALUES (?,?,?,?,?,?,?)",
                        (ticker, ts_epoch_s, window_s, move, frm, to, news_url))
        self.db.commit()

    def sharp_moves(self) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM sharp_moves ORDER BY ts_epoch_s DESC")]

    def log_finding(self, ts_iso: str, kind: str, detail: str) -> None:
        self.db.execute("INSERT INTO findings(ts_iso,kind,detail) VALUES (?,?,?)", (ts_iso, kind, detail))
        self.db.commit()

    def findings(self) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM findings ORDER BY ts_iso")]

    def close(self) -> None:
        self.db.close()
