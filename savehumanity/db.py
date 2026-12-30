"""SQLite store. Schema is versioned; one row per game in results; every
price tick carries (ticker, timestamp, seconds_to_close) so the time-price
relationship can be studied directly. Stdlib sqlite3 only."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS ingestions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT NOT NULL, source_url TEXT,
  retrieved_at REAL NOT NULL, payload_sha256 TEXT, kind TEXT NOT NULL,
  record_count INTEGER DEFAULT 0, notes TEXT);
CREATE TABLE IF NOT EXISTS games (
  game_id TEXT PRIMARY KEY, league TEXT NOT NULL, date TEXT NOT NULL,
  tip_time TEXT, away_team TEXT NOT NULL, home_team TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'scheduled',
  away_score INTEGER, home_score INTEGER,
  q1_away INTEGER, q2_away INTEGER, q3_away INTEGER, q4_away INTEGER,
  q1_home INTEGER, q2_home INTEGER, q3_home INTEGER, q4_home INTEGER,
  source TEXT, verified INTEGER DEFAULT 0, retrieved_at REAL);
CREATE TABLE IF NOT EXISTS team_stats (
  id INTEGER PRIMARY KEY AUTOINCREMENT, league TEXT, team TEXT,
  season TEXT, games_played INTEGER, wins INTEGER, losses INTEGER,
  points_for REAL, points_against REAL,
  opp_points_for REAL, opp_points_against REAL,
  pace REAL, off_rating REAL, def_rating REAL, net_rating REAL,
  source TEXT, retrieved_at REAL, payload_sha256 TEXT,
  UNIQUE(league, team, season));
CREATE TABLE IF NOT EXISTS team_abbreviations (
  league TEXT NOT NULL, abbrev TEXT NOT NULL, team_name TEXT NOT NULL,
  source TEXT, retrieved_at REAL,
  PRIMARY KEY(league, abbrev));
CREATE TABLE IF NOT EXISTS injuries (
  id INTEGER PRIMARY KEY AUTOINCREMENT, league TEXT, team TEXT, player TEXT,
  status TEXT, reason TEXT, report_time TEXT, retrieved_at REAL,
  payload_sha256 TEXT, source_url TEXT);
CREATE TABLE IF NOT EXISTS injury_diffs (
  id INTEGER PRIMARY KEY AUTOINCREMENT, player TEXT, team TEXT,
  from_status TEXT, to_status TEXT, detected_at REAL, revision_time TEXT);
CREATE TABLE IF NOT EXISTS players (
  player_id TEXT PRIMARY KEY, league TEXT, team TEXT, name TEXT,
  position TEXT, season_ppg REAL, season_sd REAL, career_ppg REAL,
  minutes_share REAL, last10_over_counts TEXT,
  source TEXT, retrieved_at REAL);
CREATE TABLE IF NOT EXISTS markets (
  ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT,
  title TEXT, category TEXT, league TEXT,
  yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
  open_interest INTEGER, volume INTEGER, close_time TEXT,
  game_id TEXT, market_kind TEXT, side_team TEXT, line REAL,
  source TEXT, retrieved_at REAL);
CREATE TABLE IF NOT EXISTS price_ticks (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, ts REAL NOT NULL,
  seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
  source TEXT);
CREATE INDEX IF NOT EXISTS idx_ticks_ticker_ts ON price_ticks(ticker, ts);
CREATE TABLE IF NOT EXISTS price_moves (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL,
  from_price REAL, to_price REAL, move_usd REAL, news_urls TEXT,
  news_status TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS simulations (
  id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL,
  estimator_a_home_win REAL, estimator_b_home_win REAL, estimator_c_home_win REAL,
  disagreement REAL, blended_home_win REAL, market_home_win REAL,
  final_home_win REAL, n_sims INTEGER, inj_swing REAL, notes TEXT);
CREATE TABLE IF NOT EXISTS signals (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
  price_usd REAL, ev_per_contract REAL, units INTEGER,
  decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
CREATE TABLE IF NOT EXISTS validation_gates (
  id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, gate_name TEXT,
  passed INTEGER NOT NULL, value TEXT, detail TEXT,
  UNIQUE(signal_id, gate_name));
CREATE TABLE IF NOT EXISTS trades (
  id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, client_order_id TEXT UNIQUE,
  ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units INTEGER,
  strategy_id TEXT, category TEXT, league TEXT,
  status TEXT, entry_reason TEXT, exit_reason TEXT,
  placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
  kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
CREATE TABLE IF NOT EXISTS ledger (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, kind TEXT NOT NULL,
  payload TEXT NOT NULL, prev_hash TEXT NOT NULL, entry_hash TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS preregistrations (
  strategy_id TEXT PRIMARY KEY, frozen_at REAL, payload TEXT, payload_sha256 TEXT);
CREATE TABLE IF NOT EXISTS settlements (
  id INTEGER PRIMARY KEY AUTOINCREMENT, trade_id INTEGER, game_id TEXT,
  settled_at REAL, verified_source TEXT, outcome TEXT, pnl_usd REAL);
CREATE TABLE IF NOT EXISTS portfolio_snapshots (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, bankroll_usd REAL,
  open_exposure_usd REAL, note TEXT);
CREATE TABLE IF NOT EXISTS limitations_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, area TEXT, issue TEXT,
  impact TEXT, workaround TEXT, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS research_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, topic TEXT, finding TEXT, source_url TEXT);
CREATE TABLE IF NOT EXISTS weather_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, station TEXT, event_date TEXT,
  threshold_value REAL, threshold_unit TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS weather_revisions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL, forecast_value REAL,
  source TEXT, payload_sha256 TEXT);
CREATE TABLE IF NOT EXISTS weather_actuals (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL, actual_value REAL, source TEXT);
CREATE TABLE IF NOT EXISTS suggestions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, title TEXT, rationale TEXT,
  status TEXT DEFAULT 'proposed', experiment_result TEXT);
CREATE TABLE IF NOT EXISTS player_game_stats (
  game_id TEXT NOT NULL, player_id TEXT NOT NULL, team TEXT, points REAL,
  source TEXT, verified INTEGER DEFAULT 0, retrieved_at REAL,
  PRIMARY KEY (game_id, player_id));
CREATE TABLE IF NOT EXISTS market_resolutions (
  ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
  result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
  source TEXT DEFAULT 'kalshi_demo', retrieved_at REAL);
CREATE INDEX IF NOT EXISTS idx_resolutions_result ON market_resolutions(result);
CREATE TABLE IF NOT EXISTS order_fills (
  fill_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, ticker TEXT, side TEXT NOT NULL,
  action TEXT, count REAL NOT NULL, price_usd REAL NOT NULL, yes_price_usd REAL,
  no_price_usd REAL, fee_usd REAL,
  is_taker INTEGER, created_time TEXT, source TEXT NOT NULL, source_sha256 TEXT,
  retrieved_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_order_fills_order ON order_fills(order_id);
"""

#: Explicit probability provenance on every signal (session arena/c1b7be9a,
#: audit Priority 1). ``model_prob`` remains the legacy MARKET-ANCHORED blend;
#: the independent quantities are stored here so they are never parsed out of
#: free text. NULL on legacy rows (prob_schema IS NULL).
SIGNAL_PROBABILITY_COLUMNS: tuple[tuple[str, str], ...] = (
    ("p_estimator_a", "REAL"),
    ("p_estimator_b", "REAL"),
    ("p_indep_model", "REAL"),        # mean(A, B): the independent model output
    ("p_market_implied", "REAL"),     # 1 - opposite-leg ask at signal time
    ("p_blend_market_anchored", "REAL"),  # == model_prob on v2 rows (documented as a blend)
    ("prob_schema", "TEXT"),          # 'v2_independent' on rows written with the columns
    ("prob_observed_at", "REAL"),     # epoch of the quote + estimator inputs
)

#: Columns added by session arena/c1b7be9a (order accounting). Additive only;
#: NULL means "not yet reconciled against exchange fills".
TRADE_ACCOUNTING_COLUMNS: tuple[tuple[str, str], ...] = (
    ("filled_contracts", "REAL"),
    ("avg_fill_price_usd", "REAL"),
    ("fees_usd", "REAL"),
    ("net_pnl_usd", "REAL"),
    ("fill_source", "TEXT"),
    ("pnl_basis", "TEXT"),
    ("lifecycle_state", "TEXT"),
    ("fills_checked_at", "REAL"),
    ("exit_order_id", "TEXT"),
    ("exit_filled_contracts", "REAL"),
    ("avg_exit_price_usd", "REAL"),
    ("exit_fees_usd", "REAL"),
    ("exit_fill_source", "TEXT"),
)



#: Order statuses that still represent a LIVE position.
#:
#: Kalshi's REST order object reports ``pending``/``accepted``/``open``/
#: ``matched``/``executed`` before it is filled, and the local recorder writes
#: ``placed_local``/``placed`` when no exchange answer exists. The exit engine,
#: the settler and the exposure query originally enumerated only
#: ``('open','resting','filled')``, so a position the demo exchange answered
#: with ``accepted`` was invisible to every downstream step: never exited,
#: never settled, and excluded from open exposure (i.e. the risk limit under-
#: counted it). Verified 2026-12-25 by replaying a gated slate trade through
#: settlement. Keep this list in sync with kalshi_client order responses.
OPEN_TRADE_STATUSES: tuple[str, ...] = (
    "pending", "accepted", "open", "resting", "matched", "executed",
    "filled", "placed", "placed_local",
)
CLOSED_TRADE_STATUSES: tuple[str, ...] = ("closed", "settled", "cancelled", "rejected", "expired")


def open_status_sql(column: str = "status") -> str:
    """``status IN (?,?,...)`` for :data:`OPEN_TRADE_STATUSES`."""
    return f"{column} IN ({','.join('?' * len(OPEN_TRADE_STATUSES))})"


def _migrate(conn) -> None:
    """Idempotent column migrations for DBs created by older schemas."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(markets)")}
    if cols and "price_ranges" not in cols:
        conn.execute("ALTER TABLE markets ADD COLUMN price_ranges TEXT")
    sim_cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    if sim_cols and "estimator_c_home_win" not in sim_cols:
        conn.execute("ALTER TABLE simulations ADD COLUMN estimator_c_home_win REAL")
    fill_cols = {r[1] for r in conn.execute("PRAGMA table_info(order_fills)")}
    if fill_cols:
        for name in ("yes_price_usd", "no_price_usd"):
            if name not in fill_cols:
                conn.execute(f"ALTER TABLE order_fills ADD COLUMN {name} REAL")
        # Backfill both quotes from the stored side price (binary complement is exact).
        conn.execute("UPDATE order_fills SET yes_price_usd = CASE WHEN side='yes' THEN price_usd "
                     "ELSE 1.0 - price_usd END WHERE yes_price_usd IS NULL")
        conn.execute("UPDATE order_fills SET no_price_usd = CASE WHEN side='no' THEN price_usd "
                     "ELSE 1.0 - price_usd END WHERE no_price_usd IS NULL")
    sig_cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    if sig_cols:
        for name, typ in SIGNAL_PROBABILITY_COLUMNS:
            if name not in sig_cols:
                conn.execute(f"ALTER TABLE signals ADD COLUMN {name} {typ}")
    trade_cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    if trade_cols:
        for name, typ in TRADE_ACCOUNTING_COLUMNS:
            if name not in trade_cols:
                conn.execute(f"ALTER TABLE trades ADD COLUMN {name} {typ}")
    # At most one settlement row per trade (prevents double-counted P&L).
    if conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='settlements'").fetchone():
        settle_cols = {r[1] for r in conn.execute("PRAGMA table_info(settlements)")}
        for name, typ in (("net_pnl_usd", "REAL"), ("fees_usd", "REAL"), ("pnl_basis", "TEXT"),
                          ("filled_contracts", "REAL"), ("avg_price_usd", "REAL")):
            if name not in settle_cols:
                conn.execute(f"ALTER TABLE settlements ADD COLUMN {name} {typ}")
        dup = conn.execute("SELECT trade_id FROM settlements WHERE trade_id IS NOT NULL "
                           "GROUP BY trade_id HAVING COUNT(*)>1 LIMIT 1").fetchone()
        if dup is None:
            conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_settlements_trade "
                         "ON settlements(trade_id) WHERE trade_id IS NOT NULL")


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _migrate(conn)
    conn.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('schema_version',?)",
                 (str(SCHEMA_VERSION),))
    conn.commit()
    return conn


def now() -> float:
    return time.time()


def log_limitation(conn, area: str, issue: str, impact: str, workaround: str, status="open") -> int:
    cur = conn.execute(
        "INSERT INTO limitations_log(ts,area,issue,impact,workaround,status) VALUES(?,?,?,?,?,?)",
        (now(), area, issue, impact, workaround, status))
    conn.commit()
    return cur.lastrowid


def log_research(conn, topic: str, finding: str, source_url: str = "") -> int:
    cur = conn.execute("INSERT INTO research_log(ts,topic,finding,source_url) VALUES(?,?,?,?)",
                       (now(), topic, finding, source_url))
    conn.commit()
    return cur.lastrowid


def rows(conn, sql: str, params=()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def dumps(obj) -> str:
    return json.dumps(obj, sort_keys=True, default=str)


def connect_readonly(db_path: str | Path) -> sqlite3.Connection:
    """Open the store STRICTLY read-only (``mode=ro``).

    Research, audit and reporting passes must never mutate the tamper-evident
    ledger or the price-time series, so they open the DB read-only. Centralising
    the open here (a) guarantees the ``uri=True`` + ``?mode=ro`` spelling is
    correct everywhere, (b) enforces a short ``busy_timeout`` so a concurrent
    writer (e.g. an overlapping CI job, the documented push-race issue) makes
    the read wait instead of raising ``SQLITE_BUSY`` instantly, and (c) raises a
    clear error when the file is missing instead of silently creating an empty
    database.

    A read-only connection refuses INSERT/UPDATE/DELETE/DDL at the SQLite layer,
    so even a bug in caller code cannot corrupt evidence. Prefer this over an
    ad-hoc ``sqlite3.connect(f"file:{...}?mode=ro", uri=True)`` so the spelling,
    busy_timeout and missing-file guard stay consistent.
    """
    path = Path(db_path)
    if not path.exists():
        raise FileNotFoundError(
            f"read-only DB open refused: {path} does not exist "
            f"(research passes must point at a real, committed DB)"
        )
    # ``as_uri()`` percent-encodes characters (spaces, ``?``, ``#``) that would
    # otherwise corrupt the SQLite URI query string.
    uri = f"{path.expanduser().resolve().as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA busy_timeout=5000")
    except sqlite3.OperationalError:
        # read-only handles reject PRAGMA writes on some builds; ignore.
        pass
    return conn


def sha256_bytes(data: bytes) -> str:
    """SHA-256 hex digest of raw bytes (e.g. file contents or serialised JSON)."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    """SHA-256 hex digest of a file, streamed in 1 MiB chunks (memory-safe).

    Used for content-addressed artefact fingerprints so a large DB or report
    hashes identically regardless of machine memory.
    """
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_obj(obj) -> str:
    """SHA-256 of a deterministic JSON serialisation of ``obj`` (see :func:`dumps`).

    Convenience for content-addressing dict/row payloads: the same logical
    object always hashes to the same digest across runs and machines.
    """
    return sha256_bytes(dumps(obj).encode("utf-8"))
