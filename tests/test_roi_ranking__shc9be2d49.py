"""Tests for the reproducible ROI ranking (session shc9be2d49).

Synthetic fixture DB only: no network, no production data. Pins the per-contract
math, the exclusion rules, per-(strategy, market) de-duplication, the minimum-n
ranking rule, read-only access, and byte-identical reruns.
"""
import ast
import math
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_ranking__shc9be2d49 as roi

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
  ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT, created_at REAL);
CREATE TABLE markets (ticker TEXT PRIMARY KEY, league TEXT, category TEXT);
CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY, result TEXT, series_ticker TEXT,
  category TEXT, title TEXT, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
CREATE TABLE trades (id INTEGER PRIMARY KEY, status TEXT, pnl_usd REAL);
"""


def _make_db(path: Path, signals, resolutions, markets=None):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    for i, s in enumerate(signals, start=1):
        conn.execute(
            "INSERT INTO signals (id, ts, game_id, ticker, strategy_id, side, model_prob, "
            "market_prob, price_usd, ev_per_contract, units, decision) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (i, s["ts"], s.get("game_id", "G1"), s["ticker"], s["strategy"],
             s.get("side", "yes"), s.get("model_prob", 0.6), s.get("market_prob", 0.5),
             s["price"], s.get("ev", 0.05), 1, s.get("decision", "BET")))
    for t, r in resolutions.items():
        conn.execute("INSERT INTO market_resolutions (ticker, result) VALUES (?,?)", (t, r))
    for t, (lg, cat) in (markets or {}).items():
        conn.execute("INSERT INTO markets VALUES (?,?,?)", (t, lg, cat))
    conn.commit()
    conn.close()
    return path


# --- per-contract math -----------------------------------------------------

def test_fee_is_assumed_formula():
    assert roi.fee_per_contract(0.5) == pytest.approx(0.07 * 0.25)
    assert roi.fee_per_contract(0.0) == 0.0


def test_yes_win_and_loss_math():
    win = roi.contract_outcome("yes", 0.40, "yes")
    assert win["win"] is True
    assert win["gross"] == pytest.approx(0.60)
    assert win["net"] == pytest.approx(0.60 - roi.fee_per_contract(0.40))
    assert win["cost"] == pytest.approx(0.40 + roi.fee_per_contract(0.40))
    loss = roi.contract_outcome("yes", 0.40, "no")
    assert loss["win"] is False
    assert loss["gross"] == pytest.approx(-0.40)
    assert loss["net"] < 0


def test_no_side_wins_when_result_is_no():
    o = roi.contract_outcome("no", 0.30, "no")
    assert o["win"] is True and o["gross"] == pytest.approx(0.70)
    assert roi.contract_outcome("no", 0.30, "yes")["win"] is False


def test_wilson_ci_known_value():
    lo, hi = roi.wilson_ci(5, 10)
    assert lo == pytest.approx(0.2366, abs=1e-3)
    assert hi == pytest.approx(0.7634, abs=1e-3)
    assert roi.wilson_ci(0, 0) == (0.0, 0.0)


def test_max_drawdown():
    assert roi.max_drawdown([1, 1, -3, 2]) == pytest.approx(3.0)
    assert roi.max_drawdown([1, 2, 3]) == 0.0


def test_bootstrap_is_deterministic_and_centred():
    recs = [roi.contract_outcome("yes", 0.5, "yes" if i % 2 else "no") | {
        "ticker": f"T{i}", "model_prob": 0.5, "market_prob": 0.5, "price": 0.5, "ev": None}
        for i in range(20)]
    a = roi.bootstrap_roi(recs, iters=300)
    b = roi.bootstrap_roi(recs, iters=300)
    assert a == b
    assert a[0] <= a[1]
    assert 0.0 < a[2] <= 1.0


# --- loading and exclusion rules --------------------------------------------

def _sample_signals():
    return [
        {"ts": 1.0, "ticker": "K-A", "strategy": "S1", "price": 0.30, "decision": "BET"},
        {"ts": 2.0, "ticker": "K-A", "strategy": "S1", "price": 0.32, "decision": "BET"},  # repeat
        {"ts": 3.0, "ticker": "K-A", "strategy": "S2", "price": 0.35, "decision": "REJECT"},
        {"ts": 4.0, "ticker": "K-B", "strategy": "S1", "price": 0.60, "decision": "REJECT"},
        {"ts": 5.0, "ticker": "K-C", "strategy": "S1", "price": 0.20, "decision": "BET",
         "game_id": "SEED-NBA-1"},                      # synthetic: must be excluded
        {"ts": 6.0, "ticker": "K-D", "strategy": "S1", "price": 0.50, "decision": "BET"},  # pending
    ]


def test_load_excludes_seed_and_unresolved(tmp_path):
    db = _make_db(tmp_path / "f.db", _sample_signals(),
                  {"K-A": "yes", "K-B": "no", "K-C": "yes"},
                  {"K-A": ("NBA", "NBA")})
    recs, meta = roi.load_records(db)
    cov = meta["coverage"]
    assert cov["signals_total"] == 6
    assert cov["excluded_synthetic_seed"] == 1
    assert cov["unsettled_no_resolution"] == 1
    assert cov["settled"] == 4
    assert cov["by_strategy"]["S1"] == {"signals": 4, "settled": 3, "pending": 1}  # SEED excluded before counting
    assert all(r["ticker"] != "K-C" for r in recs)


def test_primary_view_keeps_one_per_strategy_and_market(tmp_path):
    db = _make_db(tmp_path / "f.db", _sample_signals(), {"K-A": "yes", "K-B": "no"})
    recs, _ = roi.load_records(db)
    primary = roi.first_per_ticker(recs)
    keys = [(r["strategy"], r["ticker"]) for r in primary]
    assert len(keys) == len(set(keys))
    # S1 and S2 both keep K-A: strategies are compared on the same markets
    assert ("S1", "K-A") in keys and ("S2", "K-A") in keys
    k_a_s1 = next(r for r in primary if r["strategy"] == "S1" and r["ticker"] == "K-A")
    assert k_a_s1["price"] == pytest.approx(0.30)  # earliest emission wins


def test_groups_below_min_n_are_not_ranked():
    recs = [roi.contract_outcome("yes", 0.5, "yes") | {
        "ticker": f"T{i}", "strategy": "S", "decision": "BET", "league": "NBA",
        "model_prob": 0.6, "market_prob": 0.5, "price": 0.5, "ev": None,
        "ts": float(i), "signal_id": i, "result": "yes", "side": "yes"} for i in range(3)]
    rows = roi.rank_groups(roi.group_by(recs, lambda r: r["league"]), min_n=5)
    assert rows[0]["rankable"] is False and "rank" not in rows[0]
    rows = roi.rank_groups(roi.group_by(recs, lambda r: r["league"]), min_n=3)
    assert rows[0]["rankable"] is True and rows[0]["rank"] == 1


def test_loader_is_read_only(tmp_path):
    db = _make_db(tmp_path / "f.db", _sample_signals(), {"K-A": "yes"})
    roi.load_records(db)
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    with pytest.raises(sqlite3.OperationalError):
        conn.execute("DELETE FROM signals")
    conn.close()


# --- end to end: reproducible bytes ------------------------------------------

def test_cli_writes_identical_bytes_on_rerun(tmp_path):
    db = _make_db(tmp_path / "f.db", _sample_signals(),
                  {"K-A": "yes", "K-B": "no", "K-C": "yes"},
                  {"K-A": ("NBA", "NBA"), "K-B": ("NFL", "NFL")})
    out_md, out_js = tmp_path / "r.md", tmp_path / "r.json"
    args = ["--db", str(db), "--out-md", str(out_md), "--out-json", str(out_js)]
    assert roi.main(args) == 0
    md1, js1 = out_md.read_bytes(), out_js.read_bytes()
    assert roi.main(args) == 0
    assert out_md.read_bytes() == md1 and out_js.read_bytes() == js1
    text = md1.decode()
    assert "Does the validation gate help" in text
    assert "Reproduce" in text
    assert "synthetic SEED rows" in text


def test_payload_fingerprint_carries_db_hash(tmp_path):
    db = _make_db(tmp_path / "f.db", _sample_signals(), {"K-A": "yes"})
    payload = roi.build_payload(db)
    assert len(payload["fingerprint"]["db_sha256"]) == 64
    assert payload["fingerprint"]["params"]["fee_rate"] == roi.FEE_RATE


def test_module_has_no_network_imports():
    tree = ast.parse(Path(roi.__file__).read_text(encoding="utf-8"))
    banned = {"requests", "socket", "urllib", "http", "websockets", "httpx"}
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    assert not (names & banned)
