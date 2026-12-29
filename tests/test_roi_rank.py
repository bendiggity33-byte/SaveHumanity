"""Tests for savehumanity.roi_rank (ROI ranking, reproducible export/rank/check)."""
from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_rank as rr
from savehumanity.config import Config

FEE = Config().fee_rate


# --------------------------------------------------------------------------
# pure helpers
# --------------------------------------------------------------------------

def test_fee_is_assumed_formula():
    assert rr.fee_per_contract(0.5, FEE) == pytest.approx(0.07 * 0.25)


def test_wilson_ci_known_value():
    lo, hi = rr.wilson_ci(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-3)
    assert hi == pytest.approx(0.7634, abs=1e-3)
    assert rr.wilson_ci(0, 0) == (None, None)


@pytest.mark.parametrize("p,band", [(0.1, "a) <0.25"), (0.3, "b) 0.25-0.40"),
                                     (0.5, "c) 0.40-0.60"), (0.7, "d) 0.60-0.75"),
                                     (0.9, "e) >=0.75")])
def test_price_bands(p, band):
    assert rr.price_band(p) == band


def test_edge_ev_disagreement_bands():
    assert rr.edge_band(-0.01) == "a) <0"
    assert rr.edge_band(0.12) == "d) >=0.10"
    assert rr.ev_band(0.05) == "d) >=0.05"
    assert rr.ev_band(None) == "unknown"
    assert rr.disagreement_band(0.02).startswith("a)")
    assert rr.disagreement_band(0.2).startswith("d)")


def _row(win, price, **kw):
    fee = rr.fee_per_contract(price, FEE)
    base = {"signal_id": kw.pop("sid", 1), "ts": kw.pop("ts", 1.0), "ticker": kw.pop("ticker", "T"),
            "strategy_id": "S", "decision": "REJECT", "side": "yes", "league": "NBA",
            "market_kind": "moneyline", "price": price, "win": win,
            "net": win - price - fee, "cost": price, "ret": (win - price - fee) / price,
            "fee": fee, "model_net": None, "model_p": None, "market_p": None,
            "ev": None, "dis": None, "gates_passed": 5, "gates_total": 10}
    base.update(kw)
    return base


def test_summarize_hand_computed():
    rows = [_row(1, 0.5, sid=1, ts=1), _row(0, 0.5, sid=2, ts=2)]
    s = rr.summarize(rows, family_size=1)
    assert s["n"] == 2 and s["wins"] == 1
    assert s["cost"] == pytest.approx(1.0)
    # win: 1-0.5-0.0175 ; loss: -0.5-0.0175  => net -0.035
    assert s["net"] == pytest.approx(-0.035)
    assert s["roi"] == pytest.approx(-0.035)
    assert s["max_dd"] >= 0.5175 - 1e-9


def test_dedupe_identical_sets_counted_once():
    a = _row(1, 0.4, sid=1)
    b = _row(0, 0.6, sid=2)
    groups = [("x", "g1", [a, b]), ("y", "g2", [a, b]), ("z", "g3", [a])]
    deduped = rr.dedupe_groups(groups)
    assert deduped[0][3] is None
    assert deduped[1][3] == "x: g1"      # duplicate points at its primary label
    assert deduped[2][3] is None


# --------------------------------------------------------------------------
# DB -> snapshot -> rank -> check round trip on a synthetic demo DB
# --------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
  side TEXT, model_prob REAL, market_prob REAL, price_usd REAL, ev_per_contract REAL, units REAL,
  decision TEXT, decision_reason TEXT, created_at TEXT);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT,
  passed INTEGER, value REAL, detail TEXT);
CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
  category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
  open_interest REAL, volume REAL, close_time TEXT, game_id TEXT, market_kind TEXT, side_team TEXT,
  line REAL, source TEXT, retrieved_at TEXT, price_ranges TEXT);
CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, category TEXT, title TEXT,
  result TEXT, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at TEXT);
CREATE TABLE games (game_id TEXT PRIMARY KEY, league TEXT, date TEXT, tip_time TEXT, away_team TEXT,
  home_team TEXT, status TEXT, away_score INT, home_score INT, source TEXT, verified INT,
  retrieved_at TEXT);
"""


def _make_db(path: Path) -> Path:
    c = sqlite3.connect(path)
    c.executescript(SCHEMA)
    # market T-YES settles YES, T-NO settles NO; SEED market must be excluded
    for t, lg in (("KX-A-YES", "NBA"), ("KX-B-NO", "NFL"), ("KX-SEED-X", "NBA")):
        c.execute("INSERT INTO markets(ticker, league, category, market_kind, side_team, game_id)"
                  " VALUES (?,?,?,?,?,?)", (t, lg, lg, "moneyline", "A", "G" + t))
    c.execute("INSERT INTO market_resolutions VALUES ('KX-A-YES',NULL,'NBA',NULL,'yes',NULL,"
              "'2026-12-20T00:00:00Z',NULL,NULL)")
    c.execute("INSERT INTO market_resolutions VALUES ('KX-B-NO',NULL,'NFL',NULL,'no',NULL,"
              "'2026-12-20T00:00:00Z',NULL,NULL)")
    # signal timestamps are before settlement (no lookahead)
    sigs = [
        # id, ts, ticker, strategy, side, model, market, price, ev, decision, gates(pass,total)
        (1, 1.7e9, "KX-A-YES", "S-v1", "yes", 0.70, 0.45, 0.45, 0.20, "BET", 9),
        (2, 1.7e9 + 10, "KX-A-YES", "S-v1", "no", 0.30, 0.55, 0.45, -0.10, "REJECT", 6),
        (3, 1.7e9 + 20, "KX-B-NO", "S-v1", "no", 0.60, 0.40, 0.40, 0.15, "BET", 8),
        (4, 1.7e9 + 30, "KX-B-NO", "S-v1", "yes", 0.55, 0.50, 0.50, 0.02, "REJECT", 7),
        (5, 1.7e9 + 40, "KX-SEED-X", "S-v1", "yes", 0.9, 0.4, 0.4, 0.4, "BET", 10),
        (6, 1.7e9 + 50, "KX-UNKNOWN", "S-v2", "yes", 0.6, 0.5, 0.5, 0.1, "BET", 8),
    ]
    for sid, ts, tk, strat, side, mp, mk, px, ev, dec, gp in sigs:
        c.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                  "price_usd,ev_per_contract,units,decision) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                  (sid, ts, "G" + tk, tk, strat, side, mp, mk, px, ev, 1.0, dec))
        for i in range(10):
            c.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                      "VALUES (?,?,?,?,?)", (sid, f"GATE_{i}", 1 if i < gp else 0, None, ""))
    c.commit()
    c.close()
    return path


def test_export_rank_check_roundtrip(tmp_path):
    db = _make_db(tmp_path / "demo.db")
    out = tmp_path / "dataset"
    # finals db deliberately absent: S1 (Kalshi resolution) is the only source here
    manifest = rr.export_snapshot(db, out, finals_db_path=tmp_path / "none.sqlite3")
    assert manifest["snapshot_rows"] == 6
    assert manifest["settle_status_counts"] == {"seed_excluded": 1, "settled": 4,
                                                "unresolved_no_game_link": 1}
    # settled rows: sig1 BET yes on YES -> win; sig2 no on YES -> loss;
    # sig3 BET no on NO -> win; sig4 yes on NO -> loss
    with open(out / "signals_snapshot.csv") as fh:
        by_id = {int(r["signal_id"]): r for r in csv.DictReader(fh)}
    assert [by_id[i]["win"] for i in (1, 2, 3, 4)] == ["1", "0", "1", "0"]
    rows = rr.load_snapshot(out / "signals_snapshot.csv")
    assert [r["signal_id"] for r in rows] == [1, 2, 3, 4]

    report = tmp_path / "ROI.md"
    assert rr.run_rank(out, report) == 0
    assert "Settled, non-seed signals in the snapshot" in report.read_text()
    assert (out / "ranking.csv").exists() and (out / "ranking_manifest.json").exists()
    # re-running --check on the same snapshot must match and must not write
    before = sorted(p.name for p in out.iterdir())
    assert rr.run_rank(out, report, check=True) == 0
    assert sorted(p.name for p in out.iterdir()) == before


def test_check_detects_drift(tmp_path):
    db = _make_db(tmp_path / "demo.db")
    out = tmp_path / "dataset"
    rr.export_snapshot(db, out, finals_db_path=tmp_path / "none.sqlite3")
    rr.run_rank(out, tmp_path / "ROI.md")
    man = json.loads((out / "ranking_manifest.json").read_text())
    man["ranking_csv_sha256"] = "0" * 64
    (out / "ranking_manifest.json").write_text(json.dumps(man))
    assert rr.run_rank(out, tmp_path / "ROI.md", check=True) == 5


def test_snapshot_tamper_is_refused(tmp_path):
    db = _make_db(tmp_path / "demo.db")
    out = tmp_path / "dataset"
    rr.export_snapshot(db, out, finals_db_path=tmp_path / "none.sqlite3")
    snap = out / "signals_snapshot.csv"
    snap.write_text(snap.read_text().replace(",1,", ",0,", 1))
    assert rr.run_rank(out, tmp_path / "ROI.md") == 3


def test_repo_committed_snapshot_is_self_consistent():
    """The committed snapshot must verify against its own manifest (no DB needed)."""
    root = Path(__file__).resolve().parents[1]
    d = root / "data" / "roi_dataset"
    if not (d / "snapshot_manifest.json").exists():
        pytest.skip("no committed snapshot")
    manifest = json.loads((d / "snapshot_manifest.json").read_text())
    assert rr._sha256_file(d / "signals_snapshot.csv") == manifest["snapshot_sha256"]
    assert rr.run_rank(d, root / "reports" / "ROI_RANKING.md", check=True) == 0
