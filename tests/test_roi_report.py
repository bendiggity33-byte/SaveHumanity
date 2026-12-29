"""Tests for savehumanity/roi_report.py (session arena/3107b37b-savehumanity).

Fixture DB/ledger are built in tmp_path; metric expectations are
hand-computed. The live-repo smoke test asserts internal consistency only,
so it does not break when Actions lands more settled data.
"""
import csv
import json
import sqlite3

import pytest

from savehumanity import roi_report as roi
from savehumanity.analysis import analyse_trades, records_from_ledger, trade_pnl


def _db(path, trades, resolutions=None):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT, side TEXT,
            contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
            league TEXT, status TEXT, pnl_usd REAL, placed_at REAL, settled_at REAL,
            source TEXT, outcome TEXT);
        CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
            gate_name TEXT, passed INTEGER);
        CREATE TABLE market_resolutions (ticker TEXT, result TEXT);
        """
    )
    for t in trades:
        conn.execute(
            "INSERT INTO trades (id, signal_id, ticker, side, contracts, price_usd, units,"
            " strategy_id, category, league, status, pnl_usd, placed_at, settled_at, source, outcome)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["id"], t.get("signal_id", t["id"]), t.get("ticker", f"T{t['id']}"),
             t.get("side", "yes"), t.get("contracts", 10), t.get("price", 0.5), 0.25,
             t.get("strategy", "S1"), t.get("category", "NBA"), "NBA",
             t.get("status", "closed"), t.get("pnl"), 0.0, float(t.get("settled_at", t["id"])),
             "kalshi_demo", t.get("outcome")),
        )
        for i in range(t.get("gates_total", 10)):
            conn.execute("INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
                         (t.get("signal_id", t["id"]), f"g{i}", 1 if i < t.get("gates_passed", 9) else 0))
    for ticker, result in (resolutions or {}).items():
        conn.execute("INSERT INTO market_resolutions VALUES (?,?)", (ticker, result))
    conn.commit()
    conn.close()
    return path


def _entry(kind, payload):
    return {"type": kind, "payload": payload}


def _pick(pid, ticker="TK1", strategy="LED1", side="yes", price=0.5, contracts=10,
          market_prob=None, decision="TRADE", outcome=None, stored_pnl=None,
          passed=8, total=10, family="NBA_FULL_GAME"):
    pick = {"pick_id": pid, "ticker": ticker, "strategy_id": strategy, "side": side,
            "price_dollars": price, "contracts": contracts, "decision": decision,
            "market_prob": price if market_prob is None else market_prob,
            "model_prob": 0.6, "event_label": "A @ B", "units": 1.0}
    ev = {"pick_id": pid, "ticker": ticker, "strategy_id": strategy, "side": side,
          "price_dollars": price, "contracts": contracts, "decision": decision,
          "market_prob": pick["market_prob"], "model_prob": 0.6,
          "event_family": family, "event_label": "A @ B",
          "ev_per_contract": 0.05, "edge": 0.1, "passed_gates": passed,
          "applicable_gates": total, "gate_pass_fraction": passed / total if total else 0,
          "estimator_disagreement": 0.05}
    entries = [_entry("PICK_PUBLISHED", pick), _entry("EVALUATION", ev)]
    if outcome is not None:
        calc = trade_pnl(decision, side, price, contracts, outcome)
        entries.append(_entry("PICK_SETTLED", {
            "pick_id": pid, "outcome_yes": outcome, "settled_at": "2026-12-26T00:00:00+00:00",
            "pnl": {"settled": True, "pnl_dollars": calc["pnl_dollars"] if stored_pnl is None else stored_pnl,
                    "roi": calc["roi"], "fees_estimate": calc.get("fees_estimate", 0)}}))
    return entries


def _ledger(path, entries):
    path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
    return path


def _payload(tmp_path, trades=(), resolutions=None, ledger_entries=()):
    db = _db(tmp_path / "t.db", list(trades), resolutions)
    led = _ledger(tmp_path / "LEDGER.jsonl", list(ledger_entries))
    payload, rows = roi.build_payload(db, led, "2026-12-29T00:00:00Z")
    return payload, rows, db, led


def test_demo_roi_matches_hand_arithmetic(tmp_path):
    trades = [{"id": 1, "pnl": -1.25, "contracts": 125, "price": 0.02},
              {"id": 2, "pnl": 0.66, "contracts": 6, "price": 0.39}]
    payload, _, _, _ = _payload(tmp_path, trades=trades)
    s = payload["books"]["demo_db"]["strategies"][0]
    assert s["n_settled"] == 2 and s["distinct_markets"] == 2
    assert s["total_pnl_usd"] == pytest.approx(-0.59)
    assert s["staked_usd"] == pytest.approx(4.84)
    assert s["roi"] == pytest.approx(-0.59 / 4.84, abs=1e-4)
    assert s["win_rate"] == 0.5 and s["status"] == "PROVISIONAL"


def test_ranked_needs_30_settled_on_30_distinct_markets(tmp_path):
    big = [{"id": i, "strategy": "BIG", "ticker": f"TB{i}", "pnl": 0.2, "contracts": 10, "price": 0.5}
           for i in range(1, 31)]
    dup = [{"id": 100 + i, "strategy": "DUP", "ticker": "TSAME", "pnl": 5.0, "contracts": 10, "price": 0.5}
           for i in range(30)]
    tiny = [{"id": 999, "strategy": "TINY", "ticker": "TT", "pnl": 500.0, "contracts": 10, "price": 0.1}]
    payload, _, _, _ = _payload(tmp_path, trades=big + dup + tiny)
    strats = payload["books"]["demo_db"]["strategies"]
    by_name = {s["name"]: s for s in strats}
    assert strats[0]["name"] == "BIG" and strats[0]["status"] == "RANKED"
    # provisional rows sort by ROI among themselves, always below RANKED
    assert [s["name"] for s in strats[1:]] == ["TINY", "DUP"]
    assert by_name["DUP"]["status"] == "PROVISIONAL" and by_name["DUP"]["distinct_markets"] == 1
    assert by_name["TINY"]["status"] == "PROVISIONAL"


def test_ledger_pnl_is_recomputed_and_mismatch_flagged(tmp_path):
    entries = (_pick("good", outcome=True)
               + _pick("bad", ticker="TK2", outcome=True, stored_pnl=999.0))
    payload, rows, _, _ = _payload(tmp_path, ledger_entries=entries)
    by_id = {r["id"]: r for r in rows}
    calc = trade_pnl("TRADE", "yes", 0.5, 10, True)
    assert by_id["good"]["pnl_usd"] == pytest.approx(calc["pnl_dollars"])
    assert by_id["good"]["counted"] is True
    assert by_id["bad"]["flags"] == ["stored_pnl_mismatch"]
    assert by_id["bad"]["pnl_usd"] == pytest.approx(calc["pnl_dollars"])  # not the stored 999
    assert payload["books"]["ledger"]["n_settled_counted"] == 1


def test_no_side_priced_at_yes_price_flag(tmp_path):
    entries = (_pick("no13", ticker="N1", side="no", price=0.13, market_prob=0.13, outcome=False)
               + _pick("no50", ticker="N2", side="no", price=0.5, market_prob=0.5, outcome=False)
               + _pick("yes13", ticker="Y1", side="yes", price=0.13, market_prob=0.13, outcome=True))
    _, rows, _, _ = _payload(tmp_path, ledger_entries=entries)
    by_id = {r["id"]: r for r in rows}
    assert "no_priced_at_yes_price" in by_id["no13"]["flags"]
    assert by_id["no50"]["flags"] == []   # $0.50 is convention-invariant
    assert by_id["yes13"]["flags"] == []


def test_settlement_conflict_with_exchange_resolution(tmp_path):
    entries = _pick("conf", ticker="KT", side="yes", price=0.4, outcome=False)
    _, rows, _, _ = _payload(tmp_path, resolutions={"KT": "yes"}, ledger_entries=entries)
    assert rows[0]["flags"] == ["settlement_conflict"]
    assert rows[0]["counted"] is False


def test_synthetic_excluded_and_counted_separately(tmp_path):
    entries = (_pick("syn", ticker="KXNBAGAME-SYN-X", outcome=True)
               + _pick("real", ticker="REAL1", outcome=True))
    payload, rows, _, _ = _payload(tmp_path, ledger_entries=entries)
    led = payload["books"]["ledger"]
    assert led["n_synthetic_settled"] == 1 and led["n_settled_real"] == 1
    assert led["n_settled_counted"] == 1
    rec = led["as_recorded_before_quarantine"][0]
    assert rec["n_settled"] == 1  # synthetic not in as-recorded real totals


def test_books_are_never_blended(tmp_path):
    trades = [{"id": 1, "strategy": "SAME", "pnl": 10.0, "contracts": 10, "price": 0.5}]
    entries = _pick("l1", strategy="SAME", outcome=True)
    payload, _, _, _ = _payload(tmp_path, trades=trades, ledger_entries=entries)
    demo_s = payload["books"]["demo_db"]["strategies"][0]
    led_s = payload["books"]["ledger"]["strategies"][0]
    assert demo_s["total_pnl_usd"] == 10.0 and demo_s["n_settled"] == 1
    assert led_s["n_settled"] == 1 and led_s["total_pnl_usd"] != demo_s["total_pnl_usd"]


def test_records_from_ledger_feeds_analyse_trades(tmp_path):
    led = _ledger(tmp_path / "L.jsonl", _pick("a", outcome=False) + _pick("b", ticker="TK9"))
    records = records_from_ledger(led)
    assert len(records) == 2
    a = analyse_trades(records)
    assert a["settled"] == 1 and a["total_evaluations"] == 2
    rec_a = next(r for r in records if r["pick_id"] == "a")
    assert rec_a["pnl"]["settled"] is True and rec_a["pnl_stored"] is not None


def test_run_writes_outputs_and_check_detects_tamper(tmp_path):
    db = _db(tmp_path / "t.db", [{"id": 1, "pnl": 1.0, "contracts": 10, "price": 0.5}])
    led = _ledger(tmp_path / "LEDGER.jsonl", _pick("a", outcome=True))
    out = tmp_path / "out"
    res = roi.run(db, led, out)
    assert res["check"] == "WROTE" and res["rows_csv"] == 2
    assert (out / "ROI_LEADERBOARD.md").exists()
    assert roi.run(db, led, out, check=True)["check"] == "OK"
    # deterministic apart from generated_at
    p1, _ = roi.build_payload(db, led, "T1")
    p2, _ = roi.build_payload(db, led, "T2")
    assert roi._strip_generated(p1) == roi._strip_generated(p2)
    # tamper -> FAIL
    jp = out / "roi_leaderboard.json"
    data = json.loads(jp.read_text())
    data["books"]["demo_db"]["strategies"][0]["roi"] = 9.99
    jp.write_text(json.dumps(data, indent=2, sort_keys=True))
    assert roi.run(db, led, out, check=True)["check"] == "FAIL"
    rows = list(csv.DictReader((out / "roi_trades.csv").open()))
    assert len(rows) == 2 and rows[0]["book"] in ("demo_db", "ledger")


def test_missing_inputs_render_empty_report(tmp_path):
    payload, rows = roi.build_payload(tmp_path / "nope.db", tmp_path / "nope.jsonl", "T")
    assert payload["books"]["demo_db"]["strategies"] == []
    assert payload["books"]["ledger"]["n_evaluations"] == 0 and rows == []
    md = roi.render_full_markdown(payload, rows)
    assert "No strategy is RANKED yet" in md


def test_live_repo_smoke_consistency():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    db, led = root / "data" / "savehumanity.db", root / "data" / "LEDGER.jsonl"
    if not db.exists() or not led.exists():
        pytest.skip("live repo inputs not present")
    payload, rows = roi.build_payload(db, led, "T")
    led_block = payload["books"]["ledger"]
    ledger_rows = [r for r in rows if r["book"] == "ledger"]
    excluded_rows = [r for r in ledger_rows if r["flags"]]
    assert led_block["n_settled_counted"] + len(excluded_rows) == len(ledger_rows)
    assert led_block["n_settled_real"] + led_block["n_synthetic_settled"] == len(ledger_rows)
    for r in rows:
        if r["counted"] and r["stake_usd"] > 0:
            assert abs(r["roi"] - r["pnl_usd"] / r["stake_usd"]) < 0.01
    md = roi.render_full_markdown(payload, rows)
    assert "ROI = total profit/loss" in md and "How to reproduce" in md
