"""SQLite store. Schema is versioned; one row per game in results; every
price tick carries (ticker, timestamp, seconds_to_close) so the time-price
relationship can be studied directly. Stdlib sqlite3 only."""
from __future__ import annotations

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
  news_status TEXT, notes TEXT,
  quote_quality TEXT DEFAULT 'ok');
CREATE TABLE IF NOT EXISTS simulations (
  id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL,
  estimator_a_home_win REAL, estimator_b_home_win REAL,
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
CLOSED_TRADE_STATUSES: tuple[str, ...] = ("closed", "settled", "cancelled", "rejected", "expired")

#: A trade is PERFORMANCE-RESOLVED once realized PnL exists on the row.
#:
#: There are exactly two ways a position stops being open:
#:   1. ``settled`` — expiry value from a VERIFIED official final
#:      (settlement.settle_ready_trades; also writes a ``settlements`` row), or
#:   2. ``closed``  — the pre-registered exit ladder fired
#:      (exits.apply_exit: HARD_STOP / STOP_LOSS / THESIS_INVALIDATED /
#:      TAKE_PROFIT), which realizes PnL WITHOUT an expiry settlement.
#:
#: Analytics used to filter ``status='settled'``, so every exit-closed
#: position (real money, real ROI) silently disappeared from PnL, ROI, win
#: rate, category/strategy rankings, correlations and calibration. Verified
#: 2026-12-26 on the committed DB: trades #1 (-$1.25, HARD_STOP) and #2
#: (+$0.66, THESIS_INVALIDATED) were both invisible, so the dashboard read
#: "Settled: 0 · PnL $0.00" while a net +$0.59 of realized PnL existed.
#: Every performance query must therefore key off ``pnl_usd IS NOT NULL``
#: (:func:`resolved_sql`) and treat ``outcome`` as the win/loss label.
RESOLVED_PNL_PREDICATE = "pnl_usd IS NOT NULL"


def open_status_sql(column: str = "status") -> str:
    """``status IN (?,?,...)`` for :data:`OPEN_TRADE_STATUSES`."""
    return f"{column} IN ({','.join('?' * len(OPEN_TRADE_STATUSES))})"


def resolved_sql(alias: str = "") -> str:
    """SQL predicate for performance-resolved trades (settled OR exit-closed)."""
    return f"{alias + '.' if alias else ''}pnl_usd IS NOT NULL"


#: Markers that identify synthetic/fictional data in a source label or ticker.
#: Issue #108: fictional seed-slate picks (event_label contains "(SYN)") were
#: counted in realized P&L / ROI / win rate. The canonical SQLite path has no
#: synthetic trade rows today (all 10 are kalshi_demo), but a seed-mode run with
#: a mock transport can create them, so the guard is enforced in the query layer
#: rather than assumed.
SYNTHETIC_MARKERS: tuple[str, ...] = ("SEED", "SYN")


def synthetic_sql(alias: str = "") -> str:
    """SQL predicate: row looks synthetic by source label or ticker."""
    a = f"{alias}." if alias else ""
    clauses = [f"UPPER(COALESCE({a}source,'')) LIKE '%{m}%'" for m in SYNTHETIC_MARKERS]
    clauses += [f"UPPER(COALESCE({a}ticker,'')) LIKE '%-{m}-%'" for m in SYNTHETIC_MARKERS]
    return "(" + " OR ".join(clauses) + ")"


def real_performance_sql(alias: str = "") -> str:
    """Resolved AND non-synthetic: the only rows allowed to feed performance."""
    return f"{resolved_sql(alias)} AND NOT {synthetic_sql(alias)}"


def is_synthetic_row(row) -> bool:
    """Python twin of :func:`synthetic_sql` for row dicts."""
    fields = " ".join(str(row.get(k) or "") for k in ("source", "ticker")).upper()
    if any(m in fields for m in SYNTHETIC_MARKERS):
        return True
    return any(f"-{m}-" in fields for m in SYNTHETIC_MARKERS)


def outcome_from_pnl(pnl) -> str | None:
    """Win/loss label implied by realized PnL. ``None`` when unresolved."""
    if pnl is None:
        return None
    try:
        value = float(pnl)
    except (TypeError, ValueError):
        return None
    if value > 0:
        return "win"
    if value < 0:
        return "loss"
    return "push"


def resolution_kind(status: str | None) -> str:
    """Human label for *why* a row is resolved (audit/report wording)."""
    return {"settled": "expiry (verified final)",
            "closed": "exit rule"}.get((status or "").lower(), status or "unknown")


def backfill_outcomes(conn) -> dict:
    """Fill ``outcome`` on resolved trades whose label is NULL.

    Idempotent repair for rows written before ``exits.apply_exit`` labelled
    exits (and for any future path that realizes PnL without a label). It only
    ever *adds* the label implied by the row's own realized PnL; it never
    rewrites an existing outcome and never invents PnL.
    """
    fixed, skipped = [], []
    for row in conn.execute(
            f"SELECT id, status, pnl_usd, outcome FROM trades WHERE {RESOLVED_PNL_PREDICATE} "
            "AND (outcome IS NULL OR outcome='')").fetchall():
        label = outcome_from_pnl(row["pnl_usd"])
        if label is None:
            skipped.append(row["id"])
            continue
        conn.execute("UPDATE trades SET outcome=? WHERE id=?", (label, row["id"]))
        fixed.append({"trade_id": row["id"], "status": row["status"],
                      "pnl_usd": row["pnl_usd"], "outcome": label})
    if fixed:
        conn.commit()
    return {"labelled": fixed, "skipped": skipped}


#: Additive column migrations for stores created by an older SCHEMA_VERSION.
#: ``CREATE TABLE IF NOT EXISTS`` never adds a column to an existing table, so
#: new nullable columns must be appended explicitly (additive only — never a
#: destructive rewrite of audit evidence).
COLUMN_MIGRATIONS: dict[str, dict[str, str]] = {
    "price_moves": {"quote_quality": "TEXT DEFAULT 'ok'"},
}


def ensure_columns(conn) -> list[str]:
    """Append any missing additive columns. Returns ``table.column`` added."""
    added = []
    for table, columns in COLUMN_MIGRATIONS.items():
        existing = {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if not existing:
            continue
        for column, decl in columns.items():
            if column in existing:
                continue
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
            added.append(f"{table}.{column}")
    if added:
        conn.commit()
    return added


def backfill_price_move_quality(conn) -> int:
    """Label pre-fix sharp-move rows whose quote was not a real two-sided book.

    Two artifact classes existed before the 2026-12-26 fix:
      * ``stale_reference_no_quote`` — the reference was an empty book that the
        old recorder stored as mid 0.00 (0 -> price), or a 1.00/0.00 level.
      * ``empty_book_artifact``      — the *target* tick was an empty book the
        old recorder stored as mid 0.50 (bid 0 / ask 1.00), which is why 1,448
        stored "moves" land exactly on $0.50.

    Classification is data-driven where the source tick still exists (joined on
    ticker+ts and requiring a two-sided book), so a genuine 50c print is kept.
    Rows stay in the DB as audit evidence and are only labelled.
    """
    changed = 0
    cur = conn.execute(
        "UPDATE price_moves SET quote_quality='stale_reference_no_quote' "
        "WHERE (from_price IS NULL OR from_price <= 0 OR from_price >= 1) "
        "AND COALESCE(quote_quality,'ok')='ok'")
    changed += cur.rowcount or 0
    # Target-tick check: the tick that produced to_price must have been a real
    # two-sided quote. Only rows we can positively disambiguate are relabelled.
    bad = conn.execute(
        "SELECT m.id FROM price_moves m JOIN price_ticks t "
        "  ON t.ticker = m.ticker AND ABS(t.ts - m.ts) < 1e-6 "
        "WHERE COALESCE(m.quote_quality,'ok')='ok' "
        "  AND (t.yes_bid IS NULL OR t.yes_ask IS NULL OR t.yes_bid <= 0 "
        "       OR t.yes_ask >= 1 OR t.yes_bid > t.yes_ask)").fetchall()
    for row in bad:
        conn.execute("UPDATE price_moves SET quote_quality='empty_book_artifact' WHERE id=?",
                     (row["id"],))
        changed += 1
    if changed:
        conn.commit()
    return changed


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('schema_version',?)",
                 (str(SCHEMA_VERSION),))
    conn.commit()
    ensure_columns(conn)
    # Self-healing label repair: a resolved trade (realized PnL present) must
    # always carry its win/loss label, otherwise every downstream performance
    # surface has to guess. Cheap when there is nothing to fix.
    backfill_outcomes(conn)
    backfill_price_move_quality(conn)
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
