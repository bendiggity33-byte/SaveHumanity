"""Deep-analysis engine tests on a minimal fixture DB (session sh_6cc22927)."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sh_6cc22927"))

from deep_analysis__sh6cc22927 import analyze, pearson, render_html, render_markdown


def _fixture_db(path):
    con = sqlite3.connect(path)
    con.executescript("""
    CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INT, gate_name TEXT, passed INT, value TEXT, detail TEXT);
    CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
        side TEXT, model_prob REAL, market_prob REAL, price_usd REAL, ev_per_contract REAL,
        units REAL, decision TEXT, decision_reason TEXT, created_at REAL);
    CREATE TABLE simulations (id INTEGER PRIMARY KEY, game_id TEXT, ts REAL, estimator_a_home_win REAL,
        estimator_b_home_win REAL, disagreement REAL, blended_home_win REAL, market_home_win REAL,
        final_home_win REAL, n_sims INT, inj_swing REAL, notes TEXT);
    CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INT, client_order_id TEXT, ticker TEXT,
        side TEXT, contracts INT, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
        league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT, placed_at REAL,
        settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT, source TEXT);
    CREATE TABLE settlements (id INTEGER PRIMARY KEY, trade_id INT, game_id TEXT, settled_at REAL,
        verified_source TEXT, outcome TEXT, pnl_usd REAL);
    CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
        yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    CREATE TABLE price_moves (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, from_price REAL,
        to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT, notes TEXT);
    CREATE TABLE weather_revisions (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, forecast_value REAL, source TEXT, payload_sha256 TEXT);
    CREATE TABLE weather_events (id INTEGER PRIMARY KEY, ticker TEXT, station TEXT, event_date TEXT, threshold_value REAL, threshold_unit TEXT, source TEXT);
    CREATE TABLE markets (ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT, category TEXT);
    CREATE TABLE portfolio_snapshots (id INTEGER PRIMARY KEY, ts REAL, bankroll_usd REAL, open_exposure_usd REAL, note TEXT);
    CREATE TABLE games (game_id TEXT, source TEXT);
    """)
    gates = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
             "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]
    for sid, dec, units in ((1, "BET", 0.25), (2, "REJECT", 0.0)):
        for i, g in enumerate(gates):
            passed = 0 if g == "RISK_LIMITS" and dec == "REJECT" else 1
            value = "units=0.0 used_today=0 dup=False execution_ready=True" if not passed else "ok"
            con.execute("INSERT INTO validation_gates VALUES (?,?,?,?,?,?)", (sid * 20 + i, sid, g, passed, value, ""))
    con.execute("INSERT INTO games VALUES ('G1','stats.nba.com')")
    con.execute("INSERT INTO signals VALUES (1,0,'G1','T1','SH-STRAT-005','yes',0.6,0.4,0.39,0.08,0.25,'BET','ok',0)")
    con.execute("INSERT INTO signals VALUES (2,0,'G1','T2','SH-STRAT-005','yes',0.55,0.5,0.49,0.001,0.0,'REJECT','no',0)")
    con.execute("INSERT INTO simulations VALUES (1,'G1',0,0.6,0.58,0.02,0.59,0.4,NULL,20000,0,NULL)")
    con.execute("INSERT INTO trades VALUES (1,1,'coid1','T1','yes',10,0.39,0.25,'SH-STRAT-005','NBA','NBA',"
                "'closed','gates 9/10; disagreement=0.02 EV=$0.08','TAKE_PROFIT x',0,1,'yes',2.0,'o1','kalshi_demo')")
    con.execute("INSERT INTO trades VALUES (2,2,'coid2','T2','yes',100,0.02,0.25,'SH-STRAT-005','NBA','NBA',"
                "'closed','gates 9/10; disagreement=0.52 EV=$0.24','HARD_STOP x',0,1,NULL,-1.0,'o2','kalshi_demo')")
    for i in range(6):
        con.execute("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?,?)",
                    (i + 1, "T1", 1000.0 + i * 100, 100000.0 - i * 1000, 0.38, 0.40, 0.39 + i * 0.01, 0.39, "kalshi_demo"))
    con.execute("INSERT INTO price_moves VALUES (1,'T1',0,0.40,0.99,0.59,'','none','')")
    con.execute("INSERT INTO price_moves VALUES (2,'T1',0,0.40,0.55,0.15,'https://example.com/n','found','')")
    con.execute("INSERT INTO weather_revisions VALUES (1,'KXHIGH-SEED-DEMO',0,58.5,'SEED_SYNTHETIC',NULL)")
    con.execute("INSERT INTO markets VALUES ('M1','E1','KXDCSNOWM','Snow in Washington DC · January 2027 · Above 8 inches','Other')")
    con.execute("INSERT INTO markets VALUES ('M2','E2','KXNBAGAME','Lakers wins','NBA')")
    con.commit(); con.close()
    return str(path)


def test_pearson_basics():
    assert pearson([1, 2, 3, 4], [2, 4, 6, 8]) == 1.0
    assert pearson([1, 2, 3, 4], [8, 6, 4, 2]) == -1.0
    assert pearson([1, 1, 1], [1, 2, 3]) is None
    assert pearson([1, 2], [1, 2]) is None


def test_analyze_fixture(tmp_path):
    db = _fixture_db(tmp_path / "fix.db")
    p = analyze(db)
    assert p["trade_totals"]["n_trades"] == 2
    assert p["trade_totals"]["closed_roi"] == round(1.0 / (10 * 0.39 + 100 * 0.02), 4)
    # incident-trade flags: penny entry + huge disagreement
    flagged = [t for t in p["trades"] if t["flags"]]
    assert len(flagged) == 1 and flagged[0]["id"] == 2
    assert p["price_jumps_ge_010"]["n_moves_ge_010"] == 2
    assert p["price_jumps_ge_010"]["with_news_urls"] == 1
    assert p["price_jumps_ge_010"]["settlement_like_share"] == 0.5
    assert p["weather_study"]["status"] == "insufficient_data"
    assert p["category_counts_reclassified"]["Weather"] == 1
    rates = {g["gate_key"]: g["pass_rate"] for g in p["gate_pass_rates"]}
    assert rates["risk_limits"] == 0.5
    md = render_markdown(p)
    assert "TRADE ANALYSIS" in md and "Trade #1" in md and "Questions that most increase" in md
    assert "| category |" in md  # ranking table present
    page = render_html(p)
    assert "Projection surface" in page and "Bet surface" in page


def test_analyze_missing_tables_degrades(tmp_path):
    db = tmp_path / "empty.db"
    sqlite3.connect(db).close()
    p = analyze(str(db))
    assert p["tables"] == [] and "trades" not in p
    assert "Flagged for Review" in render_markdown(p)
