"""Tests for savehumanity/roi_ranking.py (ROI-RANKING-v1).

Three layers:
  1. hand-checked maths on tiny synthetic inputs (no DB needed);
  2. an end-to-end run on a synthetic SQLite DB with known answers;
  3. reproducibility of the committed run (self-consistency always; exact
     re-computation only when the canonical DB still has the committed hash).
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from savehumanity import roi_ranking as rr

REPO = Path(__file__).resolve().parents[1]
SPEC = REPO / "strategies_prereg" / "ROI-RANKING-v1.json"
COMMITTED_JSON = REPO / "data" / "roi_ranking" / "roi_ranking.json"
COMMITTED_REPORT = REPO / "reports" / "ROI_RANKING.md"
CANONICAL_DB = REPO / "data" / "savehumanity.db"
CANONICAL_FINALS = REPO / "data" / "savehumanity.sqlite3"

GATES = ["PROVENANCE", "RISK_LIMITS", "EDGE_EV", "EDGE_VS_MARKET", "AGREEMENT",
         "SAMPLE_MC", "LIQUIDITY", "EVENT_INTEGRITY", "CONCENTRATION", "FRESHNESS"]

DDL = """
CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
  ev_per_contract REAL, units INTEGER, decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, gate_name TEXT,
  passed INTEGER NOT NULL, value TEXT, detail TEXT, UNIQUE(signal_id, gate_name));
CREATE TABLE simulations (id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL, disagreement REAL);
CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
  category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
  open_interest INTEGER, volume INTEGER, close_time TEXT, game_id TEXT, market_kind TEXT,
  side_team TEXT, line REAL, source TEXT, retrieved_at REAL, price_ranges TEXT);
CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
  result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT, source TEXT DEFAULT 'kalshi_demo',
  retrieved_at REAL);
CREATE TABLE games (game_id TEXT PRIMARY KEY, league TEXT NOT NULL, date TEXT NOT NULL, tip_time TEXT,
  away_team TEXT NOT NULL, home_team TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'scheduled',
  away_score INTEGER, home_score INTEGER, q1_away INTEGER, q2_away INTEGER, q3_away INTEGER,
  q4_away INTEGER, q1_home INTEGER, q2_home INTEGER, q3_home INTEGER, q4_home INTEGER,
  source TEXT, verified INTEGER DEFAULT 0, retrieved_at REAL);
CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, client_order_id TEXT UNIQUE,
  ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units INTEGER, strategy_id TEXT,
  category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT, placed_at REAL,
  settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
"""

T0 = 1798000000.0  # signal time (2026-12-21), after every resolution below except the look-ahead case


def _iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _make_db(path: Path, *, signals=None, resolutions=None, games=None, seed_game=False) -> Path:
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    for sig in signals or []:
        cur = conn.execute(
            "INSERT INTO signals (ts, game_id, ticker, strategy_id, side, model_prob, market_prob, "
            "price_usd, ev_per_contract, units, decision, decision_reason, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sig["ts"], sig["game_id"], sig["ticker"], sig.get("strategy", "SH-TEST-v1"), "yes",
             sig.get("model_prob", 0.55), sig.get("market_prob", sig["price"]), sig["price"],
             sig.get("ev", 0.05), 0, sig.get("decision", "REJECT"), "test", sig["ts"]))
        sid = cur.lastrowid
        for g in GATES:
            conn.execute("INSERT INTO validation_gates (signal_id, gate_name, passed, value, detail) "
                         "VALUES (?,?,?,?,?)", (sid, g, 1 if g in sig.get("passed", GATES) else 0,
                                                None, None))
        if sig.get("disagreement") is not None:
            conn.execute("INSERT INTO simulations (game_id, ts, disagreement) VALUES (?,?,?)",
                         (sig["game_id"], sig["ts"] - 60, sig["disagreement"]))
    for tkr, result, settle_ts in resolutions or []:
        conn.execute("INSERT INTO market_resolutions (ticker, series_ticker, category, title, result, "
                     "close_time, settlement_ts, source, retrieved_at) VALUES (?,?,?,?,?,?,?,?,?)",
                     (tkr, tkr.split("-")[0], "NBA", tkr, result, _iso(settle_ts), _iso(settle_ts),
                      "kalshi_demo", settle_ts))
    for gid in games or []:
        conn.execute("INSERT INTO games (game_id, league, date, away_team, home_team, status, source, verified) "
                     "VALUES (?,?,?,?,?,?,?,?)", (gid, "NBA", "2026-12-21", "Away", "Home", "scheduled",
                                                  "kalshi_demo_event_ticker", 0))
    conn.commit()
    conn.close()
    return path


def _fixture_db(tmp_path: Path) -> Path:
    """Known answers (see assertions in the tests below).

    G1: two legs. A at 0.40 (BET, wins), B at 0.55 (REJECT, loses), and a repeat of A at 0.41 (wins).
    G2: look-ahead trap: the resolution is stamped BEFORE the signal, so it must not be scored.
    G3: no resolution yet -> unsettled.
    G4: seed fixture (ticker contains -SEED-) -> excluded everywhere.
    """
    sigs = [
        {"ts": T0, "game_id": "G1", "ticker": "KXT-G1-A", "price": 0.40, "decision": "BET",
         "passed": GATES[:8], "disagreement": 0.02, "ev": 0.06},
        {"ts": T0 + 10, "game_id": "G1", "ticker": "KXT-G1-B", "price": 0.55, "decision": "REJECT",
         "passed": GATES[:6], "disagreement": 0.12, "ev": -0.02},
        {"ts": T0 + 20, "game_id": "G2", "ticker": "KXT-G2-A", "price": 0.50, "decision": "REJECT"},
        {"ts": T0 + 30, "game_id": "G3", "ticker": "KXT-G3-A", "price": 0.30, "decision": "REJECT"},
        {"ts": T0 + 40, "game_id": "G4", "ticker": "KXNRA-SEED-X-X", "price": 0.45, "decision": "BET"},
        {"ts": T0 + 50, "game_id": "G1", "ticker": "KXT-G1-A", "price": 0.41, "decision": "BET",
         "passed": GATES[:8], "disagreement": 0.02, "ev": 0.06},
    ]
    res = [
        ("KXT-G1-A", "yes", T0 + 3600),
        ("KXT-G1-B", "no", T0 + 3600),
        ("KXT-G2-A", "yes", T0 - 3600),  # look-ahead: settles before the signal
        ("KXNRA-SEED-X-X", "yes", T0 + 3600),
    ]
    return _make_db(tmp_path / "fixture.db", signals=sigs, resolutions=res,
                    games=["G1", "G2", "G3"])


def _spec_copy(tmp_path: Path, mutate=None) -> Path:
    raw = json.loads(SPEC.read_text())
    if mutate:
        mutate(raw)
    p = tmp_path / "spec.json"
    p.write_text(json.dumps(raw, indent=2))
    (tmp_path / "spec.json.sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + "\n")
    return p


# ---------------------------------------------------------------------------
# 1. maths on tiny inputs
# ---------------------------------------------------------------------------

def test_flat_pnl_win_and_loss_match_hand_calculation():
    win = rr.flat_pnl(True, 0.40, 0.07)
    assert win["gross_pc"] == pytest.approx(0.60)
    assert win["fee_pc"] == pytest.approx(0.07 * 0.40 * 0.60)
    assert win["net_pc"] == pytest.approx(0.60 - 0.0168)
    assert win["signal_roi"] == pytest.approx((0.60 - 0.0168) / 0.40)
    loss = rr.flat_pnl(False, 0.40, 0.07)
    assert loss["gross_pc"] == pytest.approx(-0.40)
    assert loss["net_pc"] == pytest.approx(-0.4168)
    assert loss["signal_roi"] == pytest.approx(-1.042)


def test_band_is_half_open_and_handles_missing():
    edges, labels = [0.0, 0.03, 0.10], ["EV<0", "0<=EV<0.03", "0.03<=EV<0.10", "EV>=0.10"]
    assert rr.band(-0.01, edges, labels) == "EV<0"
    assert rr.band(0.0, edges, labels) == "0<=EV<0.03"
    assert rr.band(0.03, edges, labels) == "0.03<=EV<0.10"
    assert rr.band(0.10, edges, labels) == "EV>=0.10"
    assert rr.band(None, edges, labels) == "missing"


def test_cluster_bootstrap_is_deterministic_and_brackets_point_estimate():
    import random
    rng = random.Random(7)
    rows = []
    for i in range(60):  # 12 games, 5 signals each, genuinely varying outcomes
        price = round(rng.uniform(0.2, 0.8), 2)
        win = rng.random() < 0.45
        rows.append({"cluster": f"g{i % 12}", "price_usd": price,
                     "net_pc": (1 - price if win else -price) - 0.07 * price * (1 - price)})
    a = rr.cluster_bootstrap_ci(rows, resamples=800, seed_label="t|x", level=0.95)
    b = rr.cluster_bootstrap_ci(rows, resamples=800, seed_label="t|x", level=0.95)
    assert a == b
    assert a[0] < a[1]  # non-degenerate interval
    point = sum(r["net_pc"] for r in rows) / sum(r["price_usd"] for r in rows)
    assert a[0] <= point <= a[1]


def test_cluster_bootstrap_needs_two_clusters():
    rows = [{"cluster": "g", "net_pc": 0.1, "price_usd": 0.5}] * 3
    assert rr.cluster_bootstrap_ci(rows, resamples=50, seed_label="s", level=0.95) == (None, None)


def test_spec_sidecar_is_verified(tmp_path):
    spec, sha = rr.load_spec(SPEC)
    assert spec["spec_id"] == "ROI-RANKING-v1"
    assert sha == (SPEC.with_suffix(".json.sha256")).read_text().split()[0]
    bad = _spec_copy(tmp_path)
    bad.write_text(bad.read_text().replace('"fee_rate": 0.07', '"fee_rate": 0.05'))
    with pytest.raises(ValueError, match="hash mismatch"):
        rr.load_spec(bad)


# ---------------------------------------------------------------------------
# 2. end-to-end on the synthetic DB with known answers
# ---------------------------------------------------------------------------

def test_end_to_end_known_answers(tmp_path):
    db = _fixture_db(tmp_path)
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    payload = rr.compute_payload(db, SPEC, finals_db_path=None)
    after = hashlib.sha256(db.read_bytes()).hexdigest()
    assert before == after, "ROI ranking must open the DB read-only"

    c = payload["counts"]
    assert c["signals_total"] == 6
    assert c["seed_excluded"] == 1
    assert c["non_seed_signals"] == 5
    assert c["settled"] == 3
    assert c["by_settlement_status"]["lookahead"] == 1
    assert c["by_settlement_status"]["unresolved_no_evidence"] == 1

    # pooled: A@0.40 win, B@0.55 loss, A@0.41 win (flat 1 contract each, fee 7% p(1-p))
    net = (0.60 - 0.07 * 0.40 * 0.60) + (-0.55 - 0.07 * 0.55 * 0.45) + (0.59 - 0.07 * 0.41 * 0.59)
    cost = 0.40 + 0.55 + 0.41
    assert payload["pooled"]["n_settled"] == 3
    assert payload["pooled"]["net_pnl_per_contract"] == pytest.approx(net, abs=1e-4)  # payload rounds to 4dp
    assert payload["pooled"]["roi"] == pytest.approx(net / cost, abs=1e-4)
    assert payload["pooled"]["wins"] == 2
    assert payload["pooled"]["status"] == "PROVISIONAL"  # 3 signals, 2 games: below the minimums
    assert payload["pooled"]["verdict"] == "PROVISIONAL"

    # decision family: BET = the two A signals, REJECT = the B signal
    dec = {g["group"]: g for g in next(f for f in payload["families"] if f["family"] == "decision")["groups"]}
    assert dec["BET"]["n_settled"] == 2 and dec["BET"]["wins"] == 2
    assert dec["REJECT"]["n_settled"] == 1 and dec["REJECT"]["wins"] == 0

    # event structure: G1 has two legs, one winner, and locks a profit at recorded prices
    g1 = next(g for g in payload["event_structure"]["games"] if g["game_id"] == "G1")
    assert g1["legs"] == 2 and g1["settled_legs"] == 2 and g1["winning_legs"] == 1
    assert g1["sum_leg_prices"] == pytest.approx(0.95)
    assert g1["fees"] == pytest.approx(0.07 * 0.40 * 0.60 + 0.07 * 0.55 * 0.45, abs=1e-4)
    assert g1["locked_profit_at_recorded_prices"] is True
    assert g1["net_one_contract_per_leg"] == pytest.approx(1 - 0.95 - g1["fees"], abs=1e-4)
    assert payload["event_structure"]["summary"]["duplicate_signals_same_ticker"] == 1

    # sensitivity: earliest settled signal per ticker -> A (first) and B
    sens = payload["sensitivity"]["first_signal_per_ticker"]
    assert sens["n_settled"] == 2

    # seed fixture never appears in any family or in the leaderboard
    for fam in payload["families"]:
        for g in fam["groups"]:
            assert "SEED" not in str(g["group"])
    seed_rows = [r for r in payload["signals"] if r["settlement_status"] == "seed_excluded"]
    assert [r["ticker"] for r in seed_rows] == ["KXNRA-SEED-X-X"]
    assert all(not r["scored"] for r in seed_rows)


def test_outputs_write_report_json_csv_and_check_detects_stale(tmp_path):
    db = _fixture_db(tmp_path)
    payload = rr.compute_payload(db, SPEC, finals_db_path=None)
    data_dir, report = tmp_path / "data", tmp_path / "ROI.md"
    res = rr.write_outputs(payload, report_path=report, data_dir=data_dir, command="test")

    # JSON carries the hash of its own payload, and the markdown shows the same hash
    doc = json.loads((data_dir / rr.JSON_NAME).read_text())
    body = {k: v for k, v in doc.items() if k not in ("result_sha256", "meta")}
    assert rr.result_sha256(body) == doc["result_sha256"] == res["result_sha256"]
    assert doc["result_sha256"] in report.read_text()

    # CSV: one row per signal, scored flag and 0/1 win encoding
    rows = list(csv.DictReader((data_dir / rr.CSV_NAME).open()))
    assert len(rows) == 6
    assert set(rows[0].keys()) == set(rr.CSV_COLUMNS)
    won = [r for r in rows if r["settlement_status"] == "settled" and r["win"] == "1"]
    assert len(won) == 2

    # same DB -> exact reproduction
    fresh = rr.compute_payload(db, SPEC, finals_db_path=None)
    code, msg = rr.check_committed(fresh, data_dir)
    assert code == 0, msg

    # DB changes -> STALE (exit 3), not "not reproducible"
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO signals (ts, game_id, ticker, strategy_id, side, model_prob, market_prob, "
                 "price_usd, ev_per_contract, units, decision, decision_reason, created_at) "
                 "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (T0 + 99, "G9", "KXT-G9-A", "SH-TEST-v1", "yes", 0.5, 0.5, 0.5, 0.0, 0, "REJECT", "x", T0))
    conn.commit()
    conn.close()
    changed = rr.compute_payload(db, SPEC, finals_db_path=None)
    code, msg = rr.check_committed(changed, data_dir)
    assert code == 3 and "STALE" in msg


def test_tampered_committed_json_is_not_reproducible(tmp_path):
    db = _fixture_db(tmp_path)
    payload = rr.compute_payload(db, SPEC, finals_db_path=None)
    data_dir = tmp_path / "data"
    rr.write_outputs(payload, report_path=tmp_path / "R.md", data_dir=data_dir, command="test")
    path = data_dir / rr.JSON_NAME
    doc = json.loads(path.read_text())
    doc["pooled"]["roi"] = 0.99
    path.write_text(json.dumps(doc))
    code, msg = rr.check_committed(payload, data_dir)
    assert code == 1 and "internally inconsistent" in msg


def test_empty_db_renders_without_error(tmp_path):
    db = _make_db(tmp_path / "empty.db")
    payload = rr.compute_payload(db, SPEC, finals_db_path=None)
    assert payload["counts"]["settled"] == 0
    assert payload["pooled"]["verdict"] == "NO_SETTLED"
    md = rr.render_markdown(payload, meta={"generated_at_utc": "t", "python": "x", "git_commit": None},
                            result_hash="0" * 64)
    assert "No signal has a verified settlement yet" in md
    assert rr.render_csv(payload).splitlines()[0].startswith("signal_id,")


def test_main_cli_writes_and_checks(tmp_path, capsys):
    db = _fixture_db(tmp_path)
    args = ["--db", str(db), "--spec", str(SPEC), "--finals-db", str(tmp_path / "none.sqlite3"),
            "--report", str(tmp_path / "R.md"), "--data-dir", str(tmp_path / "d"), "--quiet"]
    assert rr.main(args) == 0
    assert (tmp_path / "R.md").exists() and (tmp_path / "d" / rr.JSON_NAME).exists()
    assert rr.main(["--db", str(db), "--spec", str(SPEC), "--finals-db", str(tmp_path / "none.sqlite3"),
                    "--data-dir", str(tmp_path / "d"), "--check"]) == 0
    assert rr.main(["--db", str(db), "--spec", str(SPEC), "--data-dir", str(tmp_path / "missing"),
                    "--check"]) == 2


# ---------------------------------------------------------------------------
# 3. the committed run
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not COMMITTED_JSON.exists(), reason="no committed ROI run yet")
def test_committed_run_is_internally_consistent():
    doc = json.loads(COMMITTED_JSON.read_text())
    body = {k: v for k, v in doc.items() if k not in ("result_sha256", "meta")}
    assert rr.result_sha256(body) == doc["result_sha256"]
    assert doc["spec_sha256"] == SPEC.with_suffix(".json.sha256").read_text().split()[0]
    assert doc["result_sha256"] in COMMITTED_REPORT.read_text()


@pytest.mark.skipif(not COMMITTED_JSON.exists() or not CANONICAL_DB.exists(),
                    reason="committed run or canonical DB missing")
def test_committed_run_reproduces_exactly_when_db_unchanged(tmp_path):
    doc = json.loads(COMMITTED_JSON.read_text())
    if hashlib.sha256(CANONICAL_DB.read_bytes()).hexdigest() != doc["db_sha256"]:
        pytest.skip("canonical DB changed since the committed run; re-run `python -m savehumanity.roi_ranking`")
    payload = rr.compute_payload(CANONICAL_DB, SPEC, CANONICAL_FINALS)
    code, msg = rr.check_committed(payload, COMMITTED_JSON.parent)
    assert code == 0, msg
