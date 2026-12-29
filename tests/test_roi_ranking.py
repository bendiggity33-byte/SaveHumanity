"""Hand-computed checks for savehumanity/roi_ranking.py (session db85f8f9).

Every expected number below is computed by hand from the fixture, not from
the module under test. Fee assumption: 0.07 * C * P * (1-P), unrounded.
"""
import json
import sqlite3

import pytest

from savehumanity import roi_ranking as rr


def _db(tmp_path, trades, resolutions, signals, gates=None):
    path = tmp_path / "t.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT, side TEXT,
            contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
            league TEXT, status TEXT, pnl_usd REAL, placed_at REAL, settled_at REAL, source TEXT);
        CREATE TABLE signals (id INTEGER PRIMARY KEY, ticker TEXT, strategy_id TEXT, side TEXT,
            model_prob REAL, market_prob REAL, price_usd REAL, ev_per_contract REAL,
            units REAL, decision TEXT, game_id TEXT);
        CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
            gate_name TEXT, passed INTEGER);
        CREATE TABLE market_resolutions (ticker TEXT, result TEXT, settlement_ts TEXT,
            source TEXT, close_time TEXT);
        """
    )
    for t in trades:
        conn.execute(
            "INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["id"], t.get("signal_id", t["id"]), t["ticker"], t.get("side", "yes"),
             t.get("contracts", 10), t.get("price", 0.5), 0.25, t.get("strategy", "S1"),
             "NBA", "NBA", t.get("status", "executed"), t.get("pnl"), 1000.0 + t["id"],
             t.get("settled_at", 2000.0 + t["id"]), "kalshi_demo"),
        )
    for s in signals:
        conn.execute(
            "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (s["id"], s["ticker"], s.get("strategy", "S1"), s.get("side", "yes"),
             s.get("p", 0.6), s.get("mp", 0.5), s.get("price", 0.5), s.get("ev", 0.08),
             1, s.get("decision", "BET"), "g"),
        )
    for sig, passed, total in (gates or []):
        for i in range(total):
            conn.execute("INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
                         (sig, f"g{i}", 1 if i < passed else 0))
    for ticker, result in resolutions.items():
        conn.execute("INSERT INTO market_resolutions VALUES (?,?,?,?,?)",
                     (ticker, result, "2026-12-26T00:00:00Z", "kalshi_demo", "2026-12-26T00:00:00Z"))
    conn.commit()
    conn.close()
    return path


def _payload(path):
    payload, _sha = rr.compute(path)
    return payload


def fixture_db(tmp_path):
    trades = [
        # 1: exited at a loss (recorded pnl); holding would have lost the stake
        {"id": 1, "ticker": "T1", "contracts": 10, "price": 0.5, "status": "closed", "pnl": -1.0},
        # 2: the textbook winner: 8 @ .29, YES wins -> gross +5.68, fee .1153, net +5.5647
        {"id": 2, "ticker": "T2", "contracts": 8, "price": 0.29},
        # 3: loser held to settlement: 10 @ .25, YES loses -> -2.50 gross, fee .13125
        {"id": 3, "ticker": "T3", "contracts": 10, "price": 0.25},
        # 4: NO side wins: 10 @ .40, result no -> gross +6.00, fee .168, net +5.832
        {"id": 4, "ticker": "T4", "side": "no", "contracts": 10, "price": 0.4},
        # 5: filled but unresolved -> exposure only
        {"id": 5, "ticker": "T5", "contracts": 5, "price": 0.5},
        # 6: resting with a resolution -> still NOT realized (may never have filled)
        {"id": 6, "ticker": "T6", "contracts": 5, "price": 0.5, "status": "resting"},
    ]
    resolutions = {"T1": "no", "T2": "yes", "T3": "no", "T4": "no", "T6": "yes"}
    signals = [
        {"id": 2, "ticker": "T2", "price": 0.29, "ev": 0.12},          # claim +41.4%
        {"id": 22, "ticker": "T2", "price": 0.29, "ev": 0.50},         # dup BET, later -> ignored
        {"id": 7, "ticker": "SEED-X-PROP", "price": 0.5, "ev": 0.4},   # synthetic BET -> excluded
        {"id": 8, "ticker": "T3", "price": 0.25, "ev": 0.10,
         "decision": "REJECT"},                                        # REJECT -> not in claimed ranking
    ]
    return _db(tmp_path, trades, resolutions, signals, gates=[(2, 9, 10), (1, 9, 10)])


def test_fee_and_hold_arithmetic_hand_computed():
    assert rr.fee_estimate(0.29, 8) == pytest.approx(0.1153, abs=1e-4)
    assert rr.hold_gross("yes", 8, 0.29, "yes") == pytest.approx(5.68)
    assert rr.hold_gross("yes", 8, 0.29, "no") == pytest.approx(-2.32)
    assert rr.hold_gross("no", 10, 0.4, "no") == pytest.approx(6.0)
    assert rr.hold_gross("no", 10, 0.4, "yes") == pytest.approx(-4.0)
    assert rr.fee_estimate(0.0, 10) == 0.0


def test_realized_ranking_and_bases(tmp_path):
    p = _payload(fixture_db(tmp_path))
    rows = {r["trade_id"]: r for r in p["trade_rows"]}
    # trade 2: net 5.68 - .11534 = 5.5647 on stake 2.32 -> +239.9%
    assert rows[2]["realized_pnl_usd"] == pytest.approx(5.5647, abs=1e-3)
    assert rows[2]["realized_roi"] == pytest.approx(5.5647 / 2.32, abs=1e-3)
    assert rows[2]["realized_basis"] == "held to settlement"
    assert rows[2]["gates"] == "9/10"
    # trade 4 (NO winner): 6.00 - .168 = 5.832 on 4.00 -> +145.8%
    assert rows[4]["realized_pnl_usd"] == pytest.approx(5.832, abs=1e-3)
    assert rows[4]["realized_roi"] == pytest.approx(5.832 / 4.0, abs=1e-3)
    # trade 1: recorded exit basis, NOT hold (-5.00 gross would have been worse)
    assert rows[1]["realized_pnl_usd"] == pytest.approx(-1.0)
    assert rows[1]["realized_roi"] == pytest.approx(-0.2)
    assert rows[1]["hold_gross_usd"] == pytest.approx(-5.0)
    # trade 3 loser held: -2.50 - .13125 = -2.63125
    assert rows[3]["realized_pnl_usd"] == pytest.approx(-2.63125, abs=1e-4)
    # unresolved executed + resting are never realized
    assert rows[5]["realized_pnl_usd"] is None
    assert rows[6]["realized_pnl_usd"] is None
    # ranking by realized ROI desc: 2 (+239.9%) > 4 (+145.8%) > 1 (-20%) > 3 (-105.25%)
    assert [r["trade_id"] for r in p["ranked_trades"]] == [2, 4, 1, 3]
    assert [r["roi_rank"] for r in p["ranked_trades"]] == [1, 2, 3, 4]


def test_strategy_rollup_hand_computed(tmp_path):
    p = _payload(fixture_db(tmp_path))
    ov = p["overall_realized"]
    pnl = 5.56466 - 2.63125 + 5.832 - 1.0     # trades 2,3,4 net + trade 1 recorded
    stake = 2.32 + 2.50 + 4.00 + 5.00
    assert ov["n_realized"] == 4 and ov["wins"] == 2 and ov["losses"] == 2
    assert ov["pnl_usd"] == pytest.approx(pnl, abs=1e-3)
    assert ov["stake_usd"] == pytest.approx(stake, abs=1e-3)
    assert ov["roi"] == pytest.approx(pnl / stake, abs=1e-3)
    assert ov["status"] == "PROVISIONAL"      # n=4 < 30
    assert p["exposure"]["executed_open_n"] == 1
    assert p["exposure"]["executed_open_stake_usd"] == pytest.approx(2.5)
    assert p["exposure"]["resting_n"] == 1
    assert p["exposure"]["resting_contingent_stake_usd"] == pytest.approx(2.5)


def test_exits_vs_holding(tmp_path):
    p = _payload(fixture_db(tmp_path))
    exits = {r["trade_id"]: r for r in p["exits_vs_holding"]}
    assert set(exits) == {1}
    # hold net for trade 1: -5.00 - fee(0.07*10*.5*.5=.175) = -5.175
    assert exits[1]["hold_net_usd"] == pytest.approx(-5.175, abs=1e-4)
    assert exits[1]["recorded_pnl_usd"] == pytest.approx(-1.0)


def test_claimed_ranking_dedupes_and_excludes_synthetic(tmp_path):
    p = _payload(fixture_db(tmp_path))
    claimed = p["claimed_signals"]
    assert p["claimed_meta"] == {"n_bet_total": 3, "n_bet_synthetic_excluded": 1, "n_deduped": 1}
    assert claimed[0]["signal_id"] == 2                      # earliest BET kept, dup id 22 dropped
    assert claimed[0]["claimed_roi"] == pytest.approx(0.12 / 0.29, abs=1e-4)
    # 1-contract realized: win -> (1-.29) - fee(.07*1*.29*.71=.014413) = .695587
    assert claimed[0]["realized_1ctr_net_usd"] == pytest.approx(0.6956, abs=1e-3)
    assert claimed[0]["realized_1ctr_roi"] == pytest.approx(0.6956 / 0.29, abs=1e-3)


def test_run_writes_artifacts_and_check_detects_tamper(tmp_path):
    db = fixture_db(tmp_path)
    md, js, cs = tmp_path / "r.md", tmp_path / "r.json", tmp_path / "r.csv"
    res = rr.run(db, md, js, cs)
    assert res["n_trades"] == 6 and res["n_realized"] == 4
    text = md.read_text()
    assert "Best signals by realized ROI" in text and "How to reproduce" in text
    assert "#2" in text
    ok, msg = rr.check(db, js)
    assert ok, msg
    # tamper: change a number in the committed JSON -> payload hash must drift
    data = json.loads(js.read_text())
    data["overall_realized"]["roi"] = 9.99
    js.write_text(json.dumps(data))
    ok2, msg2 = rr.check(db, js)
    assert not ok2 and "payload_sha256 drift" in msg2
    # csv has one header + 6 trade rows
    lines = cs.read_text().strip().splitlines()
    assert len(lines) == 7 and lines[0].startswith("trade_id")


def test_db_opened_read_only_and_empty_db(tmp_path):
    db = fixture_db(tmp_path)
    before = db.stat().st_mtime_ns
    rr.run(db, tmp_path / "r.md", tmp_path / "r.json", tmp_path / "r.csv")
    assert db.stat().st_mtime_ns == before

    sub = tmp_path / "e"
    sub.mkdir()
    empty = _db(sub, [], {}, [])
    p = _payload(empty)
    assert p["overall_realized"]["n_realized"] == 0
    assert p["ranked_trades"] == [] and p["strategies"] == []
    md = rr.render_markdown(p, generated_at="x", db_sha="0" * 64, db_name="t.db")
    assert "no realized trades" not in md.lower() or "No realized trades yet" in md


def test_live_canonical_db_runs_read_only(tmp_path):
    from pathlib import Path
    db = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
    if not db.exists():
        pytest.skip("canonical DB not present")
    before = db.stat().st_mtime_ns
    res = rr.run(db, tmp_path / "r.md", tmp_path / "r.json", tmp_path / "r.csv")
    assert res["n_trades"] >= 0
    assert db.stat().st_mtime_ns == before
    ok, msg = rr.check(db, tmp_path / "r.json")
    assert ok, msg
