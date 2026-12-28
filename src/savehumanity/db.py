"""SQLite store. One row per verified final game; every price tick with epoch seconds."""
from __future__ import annotations
import json, sqlite3, time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY, started_epoch REAL, mode TEXT, meta TEXT);
CREATE TABLE IF NOT EXISTS price_ticks(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, ticker TEXT,
  series_ticker TEXT, category TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT, title TEXT);
CREATE TABLE IF NOT EXISTS games(game_id TEXT PRIMARY KEY, league TEXT, date TEXT, home_team TEXT, away_team TEXT,
  home_score INT, away_score INT, q1_home INT, q2_home INT, q3_home INT, q4_home INT,
  q1_away INT, q2_away INT, q3_away INT, q4_away INT, status TEXT, verified INT DEFAULT 0, source TEXT, fetched_epoch REAL);
CREATE TABLE IF NOT EXISTS team_stats(league TEXT, team TEXT, season TEXT, off_rtg REAL, def_rtg REAL, pace REAL,
  wins INT, losses INT, home_win_rate REAL, source TEXT, fetched_epoch REAL, PRIMARY KEY(league,team,season,source));
CREATE TABLE IF NOT EXISTS injuries(id INTEGER PRIMARY KEY AUTOINCREMENT, fetched_epoch REAL, report_epoch REAL,
  league TEXT, game_id TEXT, player TEXT, team TEXT, status TEXT, reason TEXT, pdf_path TEXT, pdf_sha256 TEXT, source_url TEXT);
CREATE TABLE IF NOT EXISTS player_game_log(league TEXT, player TEXT, team TEXT, game_date TEXT, minutes REAL,
  pts REAL, reb REAL, ast REAL, source TEXT, fetched_epoch REAL);
CREATE TABLE IF NOT EXISTS forecasts(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, city TEXT, series_ticker TEXT,
  forecast_high_f REAL, source TEXT, raw TEXT);
CREATE TABLE IF NOT EXISTS picks(pick_id TEXT PRIMARY KEY, sealed_epoch REAL, tip_epoch REAL, league TEXT, event_key TEXT,
  market_ticker TEXT, side TEXT, model_prob REAL, market_prob REAL, prob_a REAL, prob_b REAL, disagreement REAL,
  ev REAL, stake_units REAL, strategy_id TEXT, payload TEXT, payload_sha256 TEXT, prev_hash TEXT, chain_hash TEXT, surface TEXT);
CREATE TABLE IF NOT EXISTS gate_results(id INTEGER PRIMARY KEY AUTOINCREMENT, pick_id TEXT, run_id TEXT, ts_epoch REAL,
  gate_id TEXT, passed INT, detail TEXT, value REAL);
CREATE TABLE IF NOT EXISTS trades(trade_id TEXT PRIMARY KEY, pick_id TEXT, ts_epoch REAL, ticker TEXT, side TEXT,
  contracts INT, price_cents INT, stake_units REAL, mode TEXT, order_id TEXT, client_order_id TEXT,
  entry_reason TEXT, exit_reason TEXT, status TEXT, raw TEXT);
CREATE TABLE IF NOT EXISTS settlements(trade_id TEXT, pick_id TEXT, settled_epoch REAL, result_yes INT,
  won INT, pnl_dollars REAL, source TEXT);
CREATE TABLE IF NOT EXISTS jump_flags(id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts_epoch REAL,
  prev_mid REAL, mid REAL, delta REAL, news_search_url TEXT, headline TEXT);
CREATE TABLE IF NOT EXISTS preregistrations(strategy_id TEXT PRIMARY KEY, frozen_epoch REAL, payload TEXT, digest TEXT);
CREATE TABLE IF NOT EXISTS portfolio_snapshots(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, balance_cents REAL, positions TEXT, fills TEXT, orders TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS closing_lines(pick_id TEXT PRIMARY KEY, ticker TEXT, tip_epoch REAL, closing_mid REAL, tick_ts_epoch REAL, n_ticks INTEGER);
CREATE TABLE IF NOT EXISTS injury_diffs(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, player TEXT, team TEXT, from_status TEXT, to_status TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS suggestions(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, title TEXT, rationale TEXT,
  test_result TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS limitations_log(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_epoch REAL, area TEXT, detail TEXT, workaround TEXT);
"""

def connect(path: str | Path) -> sqlite3.Connection:
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(p)); c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    cols = [r["name"] for r in c.execute("PRAGMA table_info(price_ticks)").fetchall()]
    if "title" not in cols:
        c.execute("ALTER TABLE price_ticks ADD COLUMN title TEXT"); c.commit()
    return c

def log_limitation(c: sqlite3.Connection, area: str, detail: str, workaround: str = ""):
    c.execute("INSERT INTO limitations_log(ts_epoch,area,detail,workaround) VALUES(?,?,?,?)",
              (time.time(), area, detail, workaround)); c.commit()

def jdump(x) -> str: return json.dumps(x, sort_keys=True, default=str)
