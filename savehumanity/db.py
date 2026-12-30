"""SQLite store. Schema is versioned; one row per game in results; every
price tick carries (ticker, timestamp, seconds_to_close) so the time-price
relationship can be studied directly. Stdlib sqlite3 only."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path

SCHEMA_VERSION = 2  # v2 (2026-12-30): merged PR #420 + #421 schema.
# Additive & nullable columns only; legacy rows keep NULL where their
# basis is unknowable (never backfilled with a guessed value).
# v2 columns: probability-basis on simulations/signals; fill/fee evidence
# on trades/settlements (from both PR #420 and PR #421).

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
  final_home_win REAL, n_sims INTEGER, inj_swing REAL, notes TEXT,
  independent_model_home_win REAL, market_anchored_home_win REAL);
CREATE TABLE IF NOT EXISTS signals (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
  price_usd REAL, ev_per_contract REAL, units INTEGER,
  decision TEXT NOT NULL, decision_reason TEXT, created_at REAL,
  independent_model_prob REAL, estimator_a_prob REAL, estimator_b_prob REAL,
  estimator_c_prob REAL, market_anchored_prob REAL, probability_basis TEXT);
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
  kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo',
  filled_contracts REAL, avg_fill_price_usd REAL, entry_fee_usd REAL,
  gross_pnl_usd REAL, fees_usd REAL, fill_evidence TEXT);
CREATE TABLE IF NOT EXISTS ledger (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, kind TEXT NOT NULL,
  payload TEXT NOT NULL, prev_hash TEXT NOT NULL, entry_hash TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS preregistrations (
  strategy_id TEXT PRIMARY KEY, frozen_at REAL, payload TEXT, payload_sha256 TEXT);
CREATE TABLE IF NOT EXISTS settlements (
  id INTEGER PRIMARY KEY AUTOINCREMENT, trade_id INTEGER, game_id TEXT,
  settled_at REAL, verified_source TEXT, outcome TEXT, pnl_usd REAL,
  gross_pnl_usd REAL, fees_usd REAL);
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
"""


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
#: 'canceled' (US spelling, written by exits.refresh_open_order_statuses
#: historically) is the same terminal state as 'cancelled'; both are closed.
CLOSED_TRADE_STATUSES: tuple[str, ...] = ("closed", "settled", "cancelled", "canceled", "rejected", "expired")


def open_status_sql(column: str = "status") -> str:
    """``status IN (?,?,...)`` for :data:`OPEN_TRADE_STATUSES`."""
    return f"{column} IN ({','.join('?' * len(OPEN_TRADE_STATUSES))})"


# v2 additive columns (merged PR #420 + #421, 2026-12-30): (table, column, type)
_V2_COLUMNS = (
    ("simulations", "independent_model_home_win", "REAL"),
    ("simulations", "market_anchored_home_win", "REAL"),
    ("signals", "independent_model_prob", "REAL"),
    ("signals", "estimator_a_prob", "REAL"),
    ("signals", "estimator_b_prob", "REAL"),
    ("signals", "estimator_c_prob", "REAL"),
    ("signals", "market_anchored_prob", "REAL"),
    ("signals", "probability_basis", "TEXT"),
    ("trades", "filled_contracts", "REAL"),
    ("trades", "avg_fill_price_usd", "REAL"),
    ("trades", "entry_fee_usd", "REAL"),
    ("trades", "gross_pnl_usd", "REAL"),
    ("trades", "fees_usd", "REAL"),
    ("trades", "fill_evidence", "TEXT"),
    ("settlements", "gross_pnl_usd", "REAL"),
    ("settlements", "fees_usd", "REAL"),
)


def _migrate(conn) -> None:
    """Idempotent column migrations for DBs created by older schemas.

    Merges PR #420 (order-lifecycle fill columns) and PR #421 (probability
    basis + fee-net accounting) into one additive, nullable migration.
    Legacy rows keep NULL where their basis is unknowable — never
    backfilled with a guessed value.
    """
    cols = {r[1] for r in conn.execute("PRAGMA table_info(markets)")}
    if cols and "price_ranges" not in cols:
        conn.execute("ALTER TABLE markets ADD COLUMN price_ranges TEXT")
    sim_cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    if sim_cols and "estimator_c_home_win" not in sim_cols:
        conn.execute("ALTER TABLE simulations ADD COLUMN estimator_c_home_win REAL")
    # v2 additive columns from both PRs.
    for table, column, ctype in _V2_COLUMNS:
        tcols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        if tcols and column not in tcols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ctype}")
    # simulations v2 alias backfill: pipeline.py has always written
    # blended_home_win = pre-market A+B blend and final_home_win = the
    # market-anchored blend, so these aliases are honest.
    if sim_cols:
        conn.execute(
            "UPDATE simulations SET independent_model_home_win=blended_home_win "
            "WHERE independent_model_home_win IS NULL AND blended_home_win IS NOT NULL")
        conn.execute(
            "UPDATE simulations SET market_anchored_home_win=final_home_win "
            "WHERE market_anchored_home_win IS NULL AND final_home_win IS NOT NULL")
    # Duplicate-settlement guard (PR #420): at most one settlements row
    # per trade. ONLY created when the existing data has no duplicates —
    # a dirty DB keeps working (the atomic claim in the settlers still
    # prevents new dupes) and the limitation is logged for cleanup.
    try:
        dupes = conn.execute(
            "SELECT COUNT(*) FROM (SELECT trade_id FROM settlements "
            "WHERE trade_id IS NOT NULL GROUP BY trade_id HAVING COUNT(*) > 1)"
        ).fetchone()[0]
    except Exception:
        dupes = 0
    if not dupes:
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_settlements_trade_unique "
            "ON settlements(trade_id) WHERE trade_id IS NOT NULL")
    else:
        try:
            conn.execute(
                "INSERT INTO limitations_log(ts,area,issue,impact,workaround,status) "
                "VALUES(?,?,?,?,?,?)",
                (time.time(), "settlement",
                 f"{dupes} trade_id(s) have duplicate settlements rows; "
                 "unique index NOT created",
                 "SUM(settlements.pnl_usd) can double-count until cleaned",
                 "dedupe settlements by trade_id keeping the first row, then restart",
                 "open"))
        except Exception:
            pass


def checkpoint_db(db_path: str | Path, dest_path: str | Path) -> dict:
    """Write a verified point-in-time backup of a SaveHumanity DB.

    Priority-3 recovery primitive: scheduled writers commit the live DB
    back to git, so an operator checkpoint (before a settle run, a schema
    migration, or a workflow change) must be a consistent copy, not a raw
    file copy taken mid-transaction. Uses SQLite's online backup API into a
    fresh file, then verifies the copy: row counts of the core tables must
    match the source, and the hash-chained ledger must verify in the copy.
    Returns paths/hashes/counts; raises on any mismatch (a checkpoint that
    cannot be verified is not a checkpoint)."""
    src = Path(db_path)
    dst = Path(dest_path)
    if not src.exists():
        raise FileNotFoundError(f"checkpoint source missing: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.resolve() == src.resolve():
        raise ValueError("checkpoint destination must differ from the source DB")
    src_conn = sqlite3.connect(str(src))
    try:
        dst_conn = sqlite3.connect(str(dst))
        try:
            src_conn.backup(dst_conn)
        finally:
            dst_conn.close()
    finally:
        src_conn.close()
    # Verify the copy against the source, table by table.
    def _counts(path):
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            out = {}
            for tbl in ("trades", "signals", "settlements", "ledger"):
                try:
                    out[tbl] = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
                except sqlite3.Error:
                    out[tbl] = None
            return out
        finally:
            c.close()
    expected, actual = _counts(src), _counts(dst)
    mismatched = {k: (expected.get(k), actual.get(k)) for k in expected
                  if expected.get(k) != actual.get(k)}
    if mismatched:
        raise RuntimeError(f"checkpoint verification failed (row counts): {mismatched}")
    chain = {"ok": True, "entries": actual.get("ledger") or 0}
    if actual.get("ledger"):
        from .ledger import verify_chain
        c = sqlite3.connect(f"file:{dst}?mode=ro", uri=True)
        c.row_factory = sqlite3.Row
        try:
            chain = verify_chain(c)
        finally:
            c.close()
        if not chain["ok"]:
            raise RuntimeError(f"checkpoint ledger chain broken: {chain}")
    return {"source": str(src), "checkpoint": str(dst),
            "source_sha256": sha256_file(src), "checkpoint_sha256": sha256_file(dst),
            "row_counts": actual, "ledger_verify": chain}


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Open a read-write connection with concurrency-safe settings.

    busy_timeout=30s — a concurrent writer makes the connection WAIT
    instead of raising SQLITE_BUSY instantly (the documented push-race
    issue made reads fail when a scheduled writer held the lock).
    Default isolation level is preserved for backward compatibility;
    new multi-statement write paths should use :func:`immediate_tx`.
    """
    conn = sqlite3.connect(str(db_path), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    conn.executescript(SCHEMA)
    _migrate(conn)
    conn.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('schema_version',?)",
                 (str(SCHEMA_VERSION),))
    conn.commit()
    return conn


from contextlib import contextmanager  # noqa: E402  (kept near connect for discoverability)


@contextmanager
def immediate_tx(conn: sqlite3.Connection):
    """Explicit write transaction with BEGIN IMMEDIATE (opt-in for new code).

    Acquires the SQLite write lock UPFRONT (not at first write), so two
    concurrent writers cannot both read-then-write and deadlock on lock
    upgrade. All statements inside the block run in one atomic transaction;
    any exception rolls back.

    NOTE: requires a connection opened with ``isolation_level=None``
    (autocommit). For connections opened by :func:`connect` (default
    isolation), use the existing ``conn.commit()`` pattern or open a
    dedicated autocommit connection via :func:`connect_autocommit`.

    Usage::

        conn = connect_autocommit(db_path)
        with immediate_tx(conn):
            conn.execute("UPDATE trades SET status='settled' WHERE id=?", (tid,))
            conn.execute("INSERT INTO settlements(...) VALUES(...)")
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except Exception:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


def connect_autocommit(db_path: str | Path) -> sqlite3.Connection:
    """Open an autocommit connection for use with :func:`immediate_tx`.

    Use this for new multi-statement write paths that need BEGIN IMMEDIATE
    semantics. Existing code using :func:`connect` keeps its default
    isolation level and explicit ``conn.commit()`` calls.
    """
    conn = sqlite3.connect(str(db_path), isolation_level=None, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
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
