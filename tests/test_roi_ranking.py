"""Tests for savehumanity.roi_ranking (ROI ranking, reproducibility, read-only access).

Synthetic DB cases pin the arithmetic by hand so the ranking cannot silently drift.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_ranking as rr

REPO = Path(__file__).resolve().parents[1]
REAL_DB = REPO / "data" / "savehumanity.db"

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
  side TEXT, model_prob REAL, market_prob REAL, price_usd REAL, ev_per_contract REAL, decision TEXT);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT,
  passed INTEGER, value REAL, detail TEXT);
CREATE TABLE markets (ticker TEXT, yes_bid REAL, yes_ask REAL, retrieved_at REAL);
CREATE TABLE market_resolutions (ticker TEXT, result TEXT);
CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT, strategy_id TEXT,
  status TEXT, pnl_usd REAL, contracts INTEGER, price_usd REAL, source TEXT);
"""

S = "SH-TEST-A"


def _make_db(path: Path) -> Path:
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    # T1: REJECT at 0.40 first, then BET at 0.30 later. Resolves YES.
    con.execute("INSERT INTO signals VALUES (1,100,'G1','KXX-T1-A',?, 'yes',0.50,0.40,0.40,0.02,'REJECT')", (S,))
    con.execute("INSERT INTO signals VALUES (2,200,'G1','KXX-T1-A',?, 'yes',0.60,0.30,0.30,0.10,'BET')", (S,))
    # T2: placeholder quote (bid 0 / ask 1) BET at 0.10. Resolves NO. Excluded from ranked set.
    con.execute("INSERT INTO signals VALUES (3,300,'G2','KXX-T2-A',?, 'yes',0.30,0.10,0.10,0.15,'BET')", (S,))
    # T3: no resolution yet -> unsettled.
    con.execute("INSERT INTO signals VALUES (4,400,'G3','KXX-T3-A',?, 'yes',0.55,0.45,0.45,0.05,'BET')", (S,))
    # T4: conflicting resolutions -> unsettled.
    con.execute("INSERT INTO signals VALUES (5,500,'G4','KXX-T4-A',?, 'yes',0.55,0.45,0.45,0.05,'BET')", (S,))
    # gates: signal 2 passes 9 of 10, signal 1 passes 8 of 10, signal 3 passes 10 of 10
    for sid, passed in [(1, 8), (2, 9), (3, 10)]:
        for g in range(10):
            con.execute("INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
                        (sid, f"G{g}", 1 if g < passed else 0))
    con.execute("INSERT INTO markets VALUES ('KXX-T1-A',0.29,0.31,1)")
    con.execute("INSERT INTO markets VALUES ('KXX-T2-A',0,1,1)")
    con.execute("INSERT INTO markets VALUES ('KXX-T3-A',0.44,0.46,1)")
    con.execute("INSERT INTO markets VALUES ('KXX-T4-A',0.44,0.46,1)")
    con.execute("INSERT INTO market_resolutions VALUES ('KXX-T1-A','yes')")
    con.execute("INSERT INTO market_resolutions VALUES ('KXX-T2-A','no')")
    con.execute("INSERT INTO market_resolutions VALUES ('KXX-T4-A','yes')")
    con.execute("INSERT INTO market_resolutions VALUES ('KXX-T4-A','no')")
    con.execute("INSERT INTO trades VALUES (1,2,'KXX-T1-A',?, 'closed', 0.70, 1, 0.30, 'kalshi_demo')", (S,))
    con.execute("INSERT INTO trades VALUES (2,4,'KXX-T3-A',?, 'resting', NULL, 1, 0.45, 'kalshi_demo')", (S,))
    con.commit()
    con.close()
    return path


@pytest.fixture()
def db(tmp_path):
    return _make_db(tmp_path / "t.db")


def _loaded(db_path, fee=0.07):
    conn = rr.open_readonly(db_path)
    try:
        return rr.load_outcomes(conn, fee)
    finally:
        conn.close()


def _cohort(result, strat, rule):
    for c in result["cohorts"]:
        if c["strategy_id"] == strat and c["rule_id"] == rule:
            return c
    raise AssertionError((strat, rule))


def test_event_key_strips_last_dash_segment():
    assert rr.event_key("KXNBAGAME-26DEC25PHILAL-LAL") == "KXNBAGAME-26DEC25PHILAL"
    assert rr.event_key("NODASH") == "NODASH"


def test_outcome_rows_settlement_and_flags(db):
    loaded = _loaded(db)
    rows = {r["signal_id"]: r for r in loaded["rows"]}
    assert len(rows) == 5
    # signal 1 (REJECT at .40) resolves YES -> gross pnl .60
    assert rows[1]["settled"] and rows[1]["pnl_gross_per_contract"] == pytest.approx(0.60)
    assert rows[1]["gates_passed"] == 8 and rows[1]["gates_total"] == 10
    # signal 2 (BET at .30) resolves YES -> gross pnl .70; net = .70 - .07*.3*.7
    assert rows[2]["pnl_gross_per_contract"] == pytest.approx(0.70)
    assert rows[2]["pnl_net_assumed_fee_per_contract"] == pytest.approx(0.70 - 0.07 * 0.3 * 0.7)
    # signal 3 placeholder, resolves NO at .10 -> pnl -0.10, flagged
    assert rows[3]["placeholder_quote"] is True and rows[3]["pnl_gross_per_contract"] == pytest.approx(-0.10)
    # unsettled / conflicting
    assert rows[4]["settled"] is False and rows[4]["kalshi_result"] is None
    assert rows[5]["settled"] is False and rows[5]["kalshi_result"] is None
    assert loaded["counters"]["conflicting_resolutions"] == 1
    assert loaded["counters"]["unsettled_signals"] == 2  # rows 4 and 5 only
    assert loaded["counters"]["unique_strategy_market_pairs"] == 4


def test_first_trigger_keeps_later_bet_after_earlier_reject(db):
    """Regression: first-row-of-any-kind dedupe used to drop signal 2 (the BET)."""
    res = rr.run(db, db.parent / "out", db.parent / "r.md", write=False)
    bet = _cohort(res, S, "R1_stored_BET")
    # R1 only sees signal 2 for T1 (signal 1 is REJECT) -> one clean settled entry at .30, pnl .70
    assert bet["n_settled"] == 1
    assert bet["pnl_usd"] == pytest.approx(0.70)
    assert bet["cost_usd"] == pytest.approx(0.30)
    assert bet["roi"] == pytest.approx(0.70 / 0.30)
    assert bet["n_placeholder_excluded"] == 1  # signal 3 placeholder BET
    # R0 (all scanned) keeps the first row of T1 (REJECT at .40) -> pnl .60
    scanned = _cohort(res, S, "R0_all_scanned")
    assert scanned["n_settled"] == 1 and scanned["pnl_usd"] == pytest.approx(0.60)


def test_ranked_universe_excludes_placeholders_but_reports_them(db):
    res = rr.run(db, db.parent / "out", db.parent / "r.md", write=False)
    r1 = _cohort(res, S, "R1_stored_BET")
    assert r1["n_settled"] == 1
    # including the placeholder: pnl .70 - .10 = .60 on cost .40
    assert r1["roi_incl_placeholder"] == pytest.approx(0.60 / 0.40)


def test_small_samples_are_provisional_and_ranked_last(db):
    res = rr.run(db, db.parent / "out", db.parent / "r.md", write=False)
    ranked = [c for c in res["cohorts"] if c["ranked_group"]]
    assert all(c["status"] == "PROVISIONAL" for c in ranked)  # n_events << 30
    # reference rows never sit above ranked rows
    first_ref = next(i for i, c in enumerate(res["cohorts"]) if not c["ranked_group"])
    assert all(c["ranked_group"] for c in res["cohorts"][:first_ref])


def test_bootstrap_ci_brackets_point_estimate():
    rows = []
    for i, (price, won) in enumerate([(0.5, 1), (0.5, 0), (0.25, 1), (0.25, 0), (0.3, 1), (0.6, 1)]):
        payout = 1.0 if won else 0.0
        rows.append({"signal_id": i, "ts": float(i), "strategy_id": "x", "ticker": f"T-{i}", "event_key": f"E{i}",
                     "side": "yes", "decision": "BET", "gates_passed": 10, "gates_total": 10,
                     "price_usd": price, "model_prob_yes": 0.5, "market_prob": price, "ev_stored": 0.0,
                     "placeholder_quote": False, "kalshi_result": "yes" if won else "no", "settled": True,
                     "won": won, "payout": payout, "pnl_gross_per_contract": payout - price,
                     "pnl_net_assumed_fee_per_contract": payout - price})
    m = rr.cohort_metrics(rows, ci_iters=2000, seed=7, ci_level=0.95, fee_rate=0.07)
    assert m["roi_ci_low"] <= m["roi"] <= m["roi_ci_high"]
    # deterministic: same seed -> same interval
    m2 = rr.cohort_metrics(rows, ci_iters=2000, seed=7, ci_level=0.95, fee_rate=0.07)
    assert (m["roi_ci_low"], m["roi_ci_high"]) == (m2["roi_ci_low"], m2["roi_ci_high"])


def test_cohort_metrics_hand_example():
    rows = []
    for i, (price, won) in enumerate([(0.5, 1), (0.5, 0), (0.25, 1), (0.25, 0)]):
        payout = 1.0 if won else 0.0
        rows.append({"signal_id": i, "ts": float(i), "strategy_id": "x", "ticker": f"T-{i}", "event_key": f"E{i}",
                     "side": "yes", "decision": "BET", "gates_passed": 10, "gates_total": 10,
                     "price_usd": price, "model_prob_yes": 0.5, "market_prob": price, "ev_stored": 0.0,
                     "placeholder_quote": False, "kalshi_result": "yes" if won else "no", "settled": True,
                     "won": won, "payout": payout, "pnl_gross_per_contract": payout - price,
                     "pnl_net_assumed_fee_per_contract": payout - price})
    m = rr.cohort_metrics(rows, ci_iters=0, seed=1, ci_level=0.95, fee_rate=0.07)
    # pnl = .5 - .5 + .75 - .25 = .5 ; cost = 1.5 ; roi = 1/3
    assert m["pnl_usd"] == pytest.approx(0.5)
    assert m["cost_usd"] == pytest.approx(1.5)
    assert m["roi"] == pytest.approx(1 / 3)
    assert m["wins"] == 2 and m["win_rate"] == pytest.approx(0.5)
    # cumulative pnl in time order: .5, 0, .75, .5 -> peak .5 then drop to 0 => dd .5
    assert m["max_drawdown_usd"] == pytest.approx(0.5)
    assert m["n_events"] == 4


def test_results_are_deterministic_across_runs(db, tmp_path):
    a = rr.run(db, tmp_path / "a", tmp_path / "a.md", write=True)
    b = rr.run(db, tmp_path / "b", tmp_path / "b.md", write=True)
    assert a["results_digest"] == b["results_digest"]
    assert a["inputs"]["input_digest"] == b["inputs"]["input_digest"]
    assert (tmp_path / "a" / "roi_ranking.csv").read_text() == (tmp_path / "b" / "roi_ranking.csv").read_text()


def test_db_is_not_modified(db):
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    rr.run(db, db.parent / "out", db.parent / "r.md", write=True)
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before


def test_check_passes_then_detects_tampering(db, tmp_path):
    out = tmp_path / "out"
    rr.run(db, out, tmp_path / "r.md", write=True)
    ok, msg = rr.check(db, out)
    assert ok, msg
    data = json.loads((out / "roi_ranking.json").read_text())
    data["results_digest"] = "0" * 64
    (out / "roi_ranking.json").write_text(json.dumps(data))
    ok, msg = rr.check(db, out)
    assert not ok and "results_digest differs" in msg


def test_report_contains_plain_language_sections(db, tmp_path):
    rr.run(db, tmp_path / "out", tmp_path / "r.md", write=True)
    md = (tmp_path / "r.md").read_text()
    for needle in ("## 1. The short version", "## 3. Ranked cohorts", "## 7. Reproduce it",
                   "python -m savehumanity.roi_ranking", "Demo / research only"):
        assert needle in md


def test_real_db_smoke_if_present(tmp_path):
    if not REAL_DB.exists():
        pytest.skip("canonical DB not present")
    res = rr.run(REAL_DB, tmp_path / "out", tmp_path / "r.md", write=False)
    assert res["inputs"]["input_row_count"] > 0
    assert len(res["cohorts"]) == (len({r["strategy_id"] for r in res["cohorts"] if r["ranked_group"]}) * len(rr.RULES)
                                   + len(rr.RULES))
    assert res["realized_demo_book"]["closed_with_pnl"] >= 0
