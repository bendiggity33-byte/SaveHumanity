"""Session 9d9fab98 (issue #296): slate-simulation persistence (#277
remainder) + read-only settlement/exposure audit.

No network, no credentials. The audit tests build a minimal synthetic DB
with the exact column names the canonical schema uses; the persistence
integration test drives the real ``evaluate_market_slate`` path on a tmp
canonical DB (future-dated event, so the past-date guard cannot flake).
"""
import hashlib
import json
import sqlite3
import time
from datetime import datetime, timezone

import pytest

from savehumanity import db as dbmod
from savehumanity import market_slate as ms
from savehumanity.config import Config
from savehumanity.kalshi4_9d9fab98 import (audit_db, event_key_of_ticker,
                                           main as audit_main,
                                           parse_ticker_event_date,
                                           render_markdown)
from savehumanity.market_slate import build_market_slate, evaluate_market_slate
from savehumanity.sports_data import record_ingestion, upsert_team_abbreviations

NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)
NOW_TS = NOW.timestamp()


# --------------------------------------------------------------------------
# ticker parsing
# --------------------------------------------------------------------------
def test_parse_ticker_event_date():
    from datetime import date
    assert parse_ticker_event_date("KXNBAGAME-26DEC29MIADAL-MIA") == date(2026, 12, 29)
    assert parse_ticker_event_date("KXNFLGAME-27JAN04BUF-DEN") == date(2027, 1, 4)
    # a bare -YYMMMDD segment also parses (e.g. index expiries)
    assert parse_ticker_event_date("KXNASDAQ100U-26DEC29") == date(2026, 12, 29)
    assert parse_ticker_event_date("KXNBAGAME-26DEC32XXX-YYY") is None  # Dec 32 invalid
    assert parse_ticker_event_date(None) is None
    assert parse_ticker_event_date("") is None


def test_event_key_of_ticker():
    assert event_key_of_ticker("KXNBAGAME-26DEC29MIADAL-MIA") == "KXNBAGAME-26DEC29MIADAL"
    assert event_key_of_ticker("NOHYPHEN") is None
    assert event_key_of_ticker(None) is None


# --------------------------------------------------------------------------
# synthetic audit DB
# --------------------------------------------------------------------------
def _synthetic_db(path):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE trades(id INTEGER PRIMARY KEY, ticker TEXT, side TEXT,
          status TEXT, contracts INTEGER, price_usd REAL, units REAL,
          strategy_id TEXT, league TEXT, category TEXT, placed_at REAL,
          pnl_usd REAL, kalshi_order_id TEXT, client_order_id TEXT);
        CREATE TABLE markets(ticker TEXT, game_id TEXT, close_time TEXT,
          series_ticker TEXT, category TEXT);
        CREATE TABLE games(game_id TEXT, status TEXT);
        CREATE TABLE market_resolutions(ticker TEXT, result TEXT, series_ticker TEXT);
        CREATE TABLE settlements(id INTEGER);
        CREATE TABLE simulations(game_id TEXT, estimator_a_home_win REAL,
          estimator_b_home_win REAL, n_sims INTEGER, disagreement REAL,
          final_home_win REAL);
        """)
    placed = NOW_TS - 2 * 86400
    trades = [
        # id, ticker, side, status, contracts, price, units, pnl
        (1, "KXNBAGAME-26DEC26PHXDAL-PHX", "yes", "executed", 10, 0.40, 0.5, None),
        (2, "KXNBAGAME-26DEC26PHXDAL-PHX", "yes", "resting", 5, 0.40, 0.25, None),
        (3, "KXNBAGAME-26DEC26PHXDAL-DAL", "no", "executed", 4, 0.55, 0.25, None),
        (4, "KXNBAGAME-26DEC31LACCLE-LAC", "yes", "executed", 8, 0.25, 1.0, None),
        (5, "KXNFLGAME-26DEC27BUFDEN-BUF", "yes", "closed", 6, 0.30, 0.5, -1.2),
    ]
    for tid, ticker, side, status, contracts, price, units, pnl in trades:
        conn.execute(
            "INSERT INTO trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (tid, ticker, side, status, contracts, price, units, "S1", "NBA",
             "NBA", placed, pnl, f"oid-{tid}", f"coid-{tid}"))
    conn.execute("INSERT INTO market_resolutions VALUES(?,?,?)",
                 ("KXNBAGAME-26DEC31LACCLE-LAC", "yes", "KXNBAGAME"))
    conn.execute("INSERT INTO market_resolutions VALUES(?,?,?)",
                 ("KXUSDZAR15M-26DEC280200-30", "yes", "KXUSDZAR15M"))
    conn.execute("INSERT INTO markets VALUES(?,?,?,?,?)",
                 ("KXNBAGAME-26DEC26PHXDAL-PHX", "MK-KXNBAGAME-26DEC26PHXDAL",
                  "2026-12-27T01:00:00Z", "KXNBAGAME", "NBA"))
    conn.execute("INSERT INTO markets VALUES(?,?,?,?,?)",
                 ("KXNBAGAME-26DEC31LACCLE-LAC", "MK-KXNBAGAME-26DEC31LACCLE",
                  "2027-01-01T01:00:00Z", "KXNBAGAME", "Other"))
    conn.execute("INSERT INTO markets VALUES(?,?,?,?,?)",
                 ("KXFOO-1", None, None, "KXFOO", None))
    conn.execute("INSERT INTO games VALUES(?,?)",
                 ("MK-KXNBAGAME-26DEC26PHXDAL", "final"))
    conn.execute("INSERT INTO games VALUES(?,?)",
                 ("MK-KXNBAGAME-26DEC31LACCLE", "scheduled"))
    conn.execute("INSERT INTO games VALUES(?,?)", ("G1", "final"))
    conn.execute("INSERT INTO games VALUES(?,?)", ("G2", "scheduled"))
    conn.execute("INSERT INTO games VALUES(?,?)", ("G3", "scheduled"))
    # G1: two identical payloads + one distinct; G2: one; G3: none
    for vals in [("G1", 0.6, 0.5, 20000, 0.1, 0.55),
                 ("G1", 0.6, 0.5, 20000, 0.1, 0.55),
                 ("G1", 0.7, 0.5, 20000, 0.2, 0.6),
                 ("G2", 0.4, 0.45, 20000, 0.05, 0.42)]:
        conn.execute("INSERT INTO simulations VALUES(?,?,?,?,?,?)", vals)
    conn.commit()
    conn.close()
    return path


@pytest.fixture
def audit_payload(tmp_path):
    db = _synthetic_db(tmp_path / "audit.db")
    return db, audit_db(db, now=NOW)


def test_audit_flags_overdue_duplicate_and_opposing(audit_payload):
    _, payload = audit_payload
    by_id = {t["id"]: t for t in payload["trades"]}
    assert "EVENT_DATE_PAST_STILL_OPEN" in by_id[1]["flags"]
    assert "EXECUTED_WITHOUT_RESOLUTION" in by_id[1]["flags"]
    assert "DUPLICATE_OPEN_TICKER_SIDE" in by_id[1]["flags"]
    assert "DUPLICATE_OPEN_TICKER_SIDE" in by_id[2]["flags"]
    assert "SAME_EVENT_MULTI_LEG_OPEN" in by_id[3]["flags"]
    # future event: not overdue; and it HAS a resolution row
    assert "EVENT_DATE_PAST_STILL_OPEN" not in by_id[4]["flags"]
    assert by_id[4]["settleable_from_resolution"] is True
    assert by_id[4]["resolution_result"] == "yes"
    # games-final join via markets.game_id (kept distinct from resolution)
    assert by_id[1]["final_in_games_table"] is True
    assert by_id[1]["settleable_from_resolution"] is False


def test_audit_headline_and_simulations(audit_payload):
    _, payload = audit_payload
    h = payload["headline"]
    assert h["trades_total"] == 5
    assert h["settled_with_pnl"] == 1
    assert h["settled_pnl_usd"] == pytest.approx(-1.2)
    assert h["open_trades"] == 4
    assert h["open_exposure_usd"] == pytest.approx(10 * 0.4 + 5 * 0.4 + 4 * 0.55 + 8 * 0.25)
    assert h["overdue_open_trades"] == 3
    assert h["open_settleable_from_resolution"] == 1
    assert h["resolutions_for_traded_tickers"] == 1
    s = payload["simulations"]
    assert (s["rows"], s["distinct_payloads"], s["duplicate_rows"]) == (4, 3, 1)
    assert s["games_total"] == 5 and s["games_without_simulations"] == 3
    assert payload["markets_coverage"]["rows"] == 3
    assert payload["markets_coverage"]["other_or_null_share"] == pytest.approx(2 / 3, abs=1e-3)
    assert any("INSUFFICIENT SAMPLE" in v for v in payload["verdicts"])


def test_audit_is_read_only_and_markdown_renders(tmp_path):
    db = _synthetic_db(tmp_path / "ro.db")
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    payload = audit_db(db, now=NOW)
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before
    assert payload["db"]["sha256"] == before
    md = render_markdown(payload)
    assert "KXNBAGAME-26DEC26PHXDAL-PHX" in md
    assert "EVENT_DATE_PAST_STILL_OPEN" in md
    assert "INSUFFICIENT SAMPLE" in md


def test_audit_cli_writes_outputs(tmp_path):
    db = _synthetic_db(tmp_path / "cli.db")
    out = tmp_path / "out"
    rc = audit_main(["--db", str(db), "--out-dir", str(out),
                     "--now", "2026-12-29T12:00:00Z"])
    assert rc == 0
    j = json.loads((out / "data" / "kalshi4_9d9fab98__settlement_audit.json").read_text())
    assert j["headline"]["trades_total"] == 5
    assert (out / "reports" / "KALSHI4_9d9fab98__SETTLEMENT_EXPOSURE_AUDIT.md").exists()


# --------------------------------------------------------------------------
# slate simulation persistence (#277 remainder)
# --------------------------------------------------------------------------
def test_persist_slate_simulation_insert_then_duplicate(tmp_path):
    conn = dbmod.connect(tmp_path / "sim.db")
    summary: dict = {}
    kw = dict(game_id="MK-TEST", ticker="KXNBAGAME-26DEC31AAA-BBB",
              p_a=0.62, p_b=0.51, p_model=0.565, p_market_team=0.48,
              p_final=0.52, disagreement=0.11, n_sims=20000,
              est_b_method="winpct_logistic_shrunk",
              expected_margin=3.1, mc_stderr=0.0035)
    assert ms.persist_slate_simulation(conn, summary, **kw) == "inserted"
    assert ms.persist_slate_simulation(conn, summary, **kw) == "duplicate"
    conn.commit()
    rows = conn.execute("SELECT game_id, estimator_a_home_win, final_home_win, notes"
                        " FROM simulations").fetchall()
    assert len(rows) == 1 and rows[0]["game_id"] == "MK-TEST"
    notes = json.loads(rows[0]["notes"])
    assert notes["source"] == "market_slate" and notes["session"] == "sh9d9fab98"
    assert summary["slate_simulations_persisted"] == 1
    assert summary["duplicate_simulations_skipped"] == 1
    # a genuinely different projection must insert, not be deduped away
    kw2 = {**kw, "p_final": 0.60}
    assert ms.persist_slate_simulation(conn, summary, **kw2) == "inserted"
    conn.commit()
    assert conn.execute("SELECT COUNT(*) c FROM simulations").fetchone()["c"] == 2
    conn.close()


def _future_event(series, a, b, days=3):
    import datetime as dt
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
              "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    d = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days)
    return f"{series}-{d:%y}{months[d.month - 1]}{d:%d}{a}{b}"


def test_evaluate_market_slate_persists_simulations_idempotently(tmp_path):
    """End-to-end #277 pin: the slate path that produced all canonical demo
    trades must now write simulations rows, and a deterministic rerun must
    not duplicate them."""
    conn = dbmod.connect(tmp_path / "slate.db")
    cfg = Config()
    cfg.n_simulations = 4000
    cfg.min_simulations = 2000
    cfg.max_mc_stderr = 0.02
    cfg.bankroll_usd = 1000.0

    ts = time.time()
    record_ingestion(conn, "kalshi_demo",
                     "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                     b'{"markets": []}', "kalshi_demo_markets", 2, "demo batch",
                     retrieved_at=ts)
    ratings = record_ingestion(
        conn, "site.api.espn.com",
        "https://site.api.espn.com/apis/v2/sports/football/nfl/standings",
        b'{"children": []}', "espn_standings_fallback", 2, "Tier-B fallback",
        retrieved_at=ts)
    for team, pf, pa in (("Buffalo Bills", 27.4, 21.0), ("Denver Broncos", 22.1, 24.8)):
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,wins,losses,"
            "points_for,points_against,source,retrieved_at,payload_sha256) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("NFL", team, "2026", 15, int(pf), int(pa), pf * 15, pa * 15,
             "site.api.espn.com (Tier B fallback)", ts, ratings["sha256"]))
    conn.commit()
    # MIN_CODES_FOR_SLATE refuses a half-populated map (same fixture shape
    # as tests/test_market_slate_signals__sh685652bf.py)
    codes = {"BUF": "Buffalo Bills", "DEN": "Denver Broncos", "KC": "Kansas City Chiefs",
             "PHI": "Philadelphia Eagles", "SF": "San Francisco 49ers",
             "DAL": "Dallas Cowboys", "GB": "Green Bay Packers",
             "CHI": "Chicago Bears", "DET": "Detroit Lions", "SEA": "Seattle Seahawks",
             "MIA": "Miami Dolphins", "NYJ": "New York Jets"}
    upsert_team_abbreviations(conn, codes, "NFL",
                              "site.api.espn.com (Tier B fallback)", ts)
    ev = _future_event("KXNFLGAME", "BUF", "DEN")
    for ticker, title, bid, ask in ((f"{ev}-BUF", "Buffalo wins", 0.76, 0.78),
                                    (f"{ev}-DEN", "Denver wins", 0.22, 0.24)):
        conn.execute(
            "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,"
            "league,yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,"
            "close_time,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ticker, ev, "KXNFLGAME", title, "NFL", bid, ask, (bid + ask) / 2,
             ask, 64501, 1000, "2099-12-27T21:30:00Z", "kalshi_demo", ts))
    conn.commit()

    assert build_market_slate(conn, cfg)["created"] == 1
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True}
    evaluate_market_slate(conn, cfg, kalshi_client=None, mode="live", summary=summary)

    rows = conn.execute("SELECT game_id, notes FROM simulations").fetchall()
    assert rows, "slate evaluation must persist at least one simulation (#277)"
    assert all(r["game_id"] == f"MK-{ev}" for r in rows)
    assert all(json.loads(r["notes"])["source"] == "market_slate" for r in rows)
    assert summary.get("slate_simulations_persisted", 0) >= 1

    n_after_first = len(rows)
    summary2 = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
                "kalshi_authenticated": True}
    evaluate_market_slate(conn, cfg, kalshi_client=None, mode="live", summary=summary2)
    n_after_second = conn.execute("SELECT COUNT(*) c FROM simulations").fetchone()["c"]
    assert n_after_second == n_after_first, "deterministic rerun must not duplicate sims"
    assert summary2.get("duplicate_simulations_skipped", 0) >= 1
    conn.close()
