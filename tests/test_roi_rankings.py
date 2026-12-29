"""Tests for savehumanity/roi.py — simple reproducible ROI rankings.

Pure-math tests use hand-computed values; the integration test builds a
minimal temp DB (signals/gates/resolutions/trades) and checks the whole
pipeline end to end, including --verify-only tamper detection.
"""
import csv
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi
from savehumanity.config import Config

GATE_NAMES = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
              "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]


def _sig(**kw):
    base = {"id": 1, "ts": 1000.0, "game_id": "G1", "ticker": "T-A", "side": "yes",
            "strategy_id": "S1", "model_prob": 0.65, "market_prob": 0.52,
            "price_usd": 0.50, "decision": "BET", "disagreement": 0.01,
            "gates": {n.lower(): True for n in GATE_NAMES}, "win": True,
            "source": "S1_kalshi_resolution", "evidence_ts": 2000.0}
    base.update(kw)
    return base


# --- pure math ---------------------------------------------------------------

def test_one_contract_pnl_hand_computed():
    win = roi.one_contract_pnl(True, 0.50, 0.07)
    assert win["cost_usd"] == pytest.approx(0.50)
    assert win["net_pnl_usd"] == pytest.approx(0.5 - 0.07 * 0.25)
    lose = roi.one_contract_pnl(False, 0.50, 0.07)
    assert lose["net_pnl_usd"] == pytest.approx(-0.5 - 0.07 * 0.25)
    assert lose["gross_pnl_usd"] == pytest.approx(-0.50)


def test_bands_boundaries():
    assert roi.price_band(0.29) == "< $0.30"
    assert roi.price_band(0.30) == "$0.30-$0.49"
    assert roi.price_band(0.70) == ">= $0.70"
    assert roi.edge_band(-0.001).startswith("edge < 0")
    assert roi.edge_band(0.05) == "edge 0.05-0.14"
    assert roi.edge_band(0.15) == "edge >= 0.15"


def test_wilson_interval_bounds_and_empty():
    lo, hi = roi.wilson_interval(50, 100)
    assert lo < 0.5 < hi
    assert roi.wilson_interval(0, 0) == (None, None)
    lo0, hi0 = roi.wilson_interval(0, 10)
    assert lo0 == 0.0 and hi0 < 0.4


def test_dedup_keeps_first_per_ticker_side():
    rows = [_sig(id=5), _sig(id=2), _sig(id=9, side="no")]
    out = roi.dedup_signals(rows)
    assert [r["id"] for r in out] == [2, 9] or {r["id"] for r in out} == {2, 9}


def test_enrich_signal_tiers_and_roi():
    cfg = Config()
    hi = roi.enrich_signal(_sig(), cfg)
    assert hi["tier"] == "High" and hi["ladder_contracts"] == 20
    assert hi["one_roi_pct"] == pytest.approx(100 * (0.5 - 0.0175) / 0.5, abs=0.01)
    none = roi.enrich_signal(_sig(model_prob=0.40), cfg)
    assert none["tier"] == "None" and none["ladder_contracts"] == 0
    assert none["model_implied_ladder_pnl_usd"] is None


def test_summarize_group_hand_computed():
    cfg = Config()
    rows = [roi.enrich_signal(_sig(id=1, win=True), cfg),
            roi.enrich_signal(_sig(id=2, ticker="T-B", win=False), cfg)]
    m = roi.summarize_group(rows)
    assert m["n_signals"] == 2 and m["wins"] == 1
    assert m["win_rate"] == pytest.approx(0.5)
    # net: +0.4825 and -0.5175 => -0.035 on $1.00 cost
    assert m["net_usd"] == pytest.approx(-0.035, abs=1e-4)
    assert m["roi_pct"] == pytest.approx(-3.5, abs=0.01)
    assert m["status"] == "PROVISIONAL"  # only 1 distinct game


def test_ranked_sorts_above_provisional_regardless_of_roi():
    def grp(roipct, games):
        return {"n_signals": 40, "n_games": games, "wins": 20, "win_rate": 0.5,
                "win_rate_ci95": [0.4, 0.6], "net_usd": 1.0, "gross_usd": 1.0,
                "cost_usd": 10.0, "roi_pct": roipct, "ev_per_signal_usd": 0.02,
                "ladder_n_bets": 0, "ladder_net_usd": None, "ladder_cost_usd": None,
                "ladder_roi_pct": None, "model_implied_ladder_pnl_usd": None,
                "max_drawdown_usd": 1.0, "t_stat": 0.1, "p_value": 0.9,
                "status": "RANKED" if games >= roi.MIN_RANKED_GAMES else "PROVISIONAL"}
    ranked = roi.rank_groups({"steady": grp(-1.0, 35), "lucky": grp(900.0, 2)})
    assert [r["label"] for r in ranked] == ["steady", "lucky"]
    assert ranked[0]["rank"] == 1


def test_rank_signals_orders_by_roi_then_net():
    cfg = Config()
    rows = [roi.enrich_signal(_sig(id=1, price_usd=0.50, win=False), cfg),
            roi.enrich_signal(_sig(id=2, price_usd=0.25, win=True, model_prob=0.60), cfg)]
    out = roi.rank_signals(rows)
    assert [r["signal_id"] for r in out] == [2, 1]
    assert out[0]["roi_rank"] == 1 and out[0]["one_roi_pct"] > 200


def test_payload_hash_ignores_timestamp_and_paths():
    p = {"a": 1, "generated_at": "2099-01-01T00:00:00Z", "db_path": "x.db"}
    h1 = roi.payload_sha256(p)
    p2 = {**p, "generated_at": "2000-01-01T00:00:00Z", "db_path": "y.db"}
    assert roi.payload_sha256(p2) == h1
    assert roi.payload_sha256({**p, "a": 2}) != h1


# --- integration: minimal temp DB -------------------------------------------

def _build_db(tmp_path) -> Path:
    path = tmp_path / "mini.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
            strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
            price_usd REAL, ev_per_contract REAL, units REAL, decision TEXT);
        CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
            gate_name TEXT, passed INTEGER, value TEXT);
        CREATE TABLE markets (ticker TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
            last_price REAL, side_team TEXT, game_id TEXT, category TEXT);
        CREATE TABLE simulations (game_id TEXT, ts REAL, disagreement REAL);
        CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, category TEXT,
            title TEXT, result TEXT, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
        CREATE TABLE games (game_id TEXT, date TEXT, away_team TEXT, home_team TEXT,
            away_score INTEGER, home_score INTEGER, status TEXT, source TEXT,
            verified INTEGER, retrieved_at REAL);
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT, side TEXT,
            contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
            league TEXT, status TEXT, pnl_usd REAL, placed_at REAL, settled_at REAL, source TEXT);
        """
    )
    sigs = [
        # id, ts, game, ticker, model, market, price, decision, gates_passed, result
        (1, 1000.0, "G1", "T-A", 0.65, 0.52, 0.50, "BET", 9, "yes"),
        (2, 1100.0, "G1", "T-A", 0.60, 0.55, 0.55, "REJECT", 8, "yes"),   # dup of 1
        (3, 1200.0, "G2", "T-B", 0.40, 0.50, 0.50, "REJECT", 6, "no"),
    ]
    for sid, ts, gid, tk, mp, kp, px, dec, gp, _res in sigs:
        conn.execute("INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                     (sid, ts, gid, tk, "S1", "yes", mp, kp, px, 0.0, 0.0, dec))
        for i, gname in enumerate(GATE_NAMES):
            conn.execute("INSERT INTO validation_gates (signal_id, gate_name, passed, value)"
                         " VALUES (?,?,?,?)",
                         (sid, gname, 1 if i < gp else 0, "0.01" if gname == "AGREEMENT" else ""))
        conn.execute("INSERT INTO simulations VALUES (?,?,?)", (gid, ts - 1, 0.01))
        conn.execute("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?)",
                     (tk, px - 0.02, px + 0.02, px, px, "Home", gid, "NBA"))
        conn.execute("INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
                     (tk, "KXTEST", "NBA", tk, _res, "2026-01-01T00:00:00Z",
                      2000.0 + sid, "kalshi_demo", 3000.0))
    conn.execute("INSERT INTO trades VALUES (1,1,'T-A','yes',20,0.5,1.0,'S1','NBA','NBA',"
                 "'closed',-1.25,1000.0,1500.0,'kalshi_demo')")
    conn.commit(); conn.close()
    return path


def test_integration_run_verify_and_tamper(tmp_path):
    db = _build_db(tmp_path)
    missing_finals = tmp_path / "no_finals.db"
    md, js, csvp, htmlp = (tmp_path / "ROI.md", tmp_path / "roi.json",
                           tmp_path / "roi.csv", tmp_path / "ROI.html")
    summary = roi.run(db, missing_finals, md, htmlp, js, csvp)
    assert summary["settled_deduped"] == 2          # dup signal 2 dropped
    assert summary["distinct_games"] == 2
    # Book B: signal 1, High tier, 20 @ $0.50, win -> net 20*(0.5-0.0175)=9.65
    payload = json.loads(js.read_text())
    assert payload["books"]["B_bet_signals_held_to_settlement_ladder"]["total_net_pnl_usd"] == pytest.approx(9.65)
    # Book C headline: (+0.4825) + (-0.5175) = -0.035 on $1.00
    assert payload["books"]["C_all_settled_signals_one_contract_deduped"]["roi_pct"] == pytest.approx(-3.5, abs=0.01)
    # Book A recorded: matches leaderboard math on the same trade
    assert payload["books"]["A_recorded_demo_exits"]["total_pnl_usd"] == pytest.approx(-1.25)
    with csvp.open() as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 2 and rows[0]["ticker"] == "T-A"  # winner ranked first
    assert md.exists() and htmlp.exists()
    assert "no signal type is proven profitable" in md.read_text()
    assert roi.verify(js, db, missing_finals) is True
    # tamper: change a number in the stored JSON -> hash must no longer match
    tampered = json.loads(js.read_text())
    tampered["books"]["C_all_settled_signals_one_contract_deduped"]["roi_pct"] = 999.0
    js.write_text(json.dumps(tampered))
    assert roi.verify(js, db, missing_finals) is False
    assert roi.main(["--db", str(db), "--finals-db", str(missing_finals),
                     "--out-json", str(js), "--verify-only"]) == 1


def test_empty_settled_universe_renders(tmp_path):
    db = _build_db(tmp_path)
    conn = sqlite3.connect(db)
    conn.execute("DELETE FROM market_resolutions"); conn.commit(); conn.close()
    payload = roi.build_payload(db, tmp_path / "nope.db")
    assert payload["inputs"]["settled_deduped"] == 0
    md = roi.render_markdown(payload)
    assert "no settled signals yet" in md
    assert "PROVISIONAL" in md


def test_live_canonical_db_smoke_read_only(tmp_path):
    db = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
    if not db.exists():
        pytest.skip("canonical DB not present")
    before = (db.stat().st_mtime_ns, db.stat().st_size)
    summary = roi.run(db, Path(__file__).resolve().parents[1] / "data" / "savehumanity.sqlite3",
                      tmp_path / "r.md", tmp_path / "r.html", tmp_path / "r.json", tmp_path / "r.csv")
    assert after_ok(before, db)
    assert summary["settled_deduped"] >= 0
    assert roi.verify(tmp_path / "r.json", db,
                      Path(__file__).resolve().parents[1] / "data" / "savehumanity.sqlite3")


def after_ok(before, db):
    return (db.stat().st_mtime_ns, db.stat().st_size) == before


# --- README top-of-repo tables (follow-up: tables at the beginning of repo) --

README_TEMPLATE = (
    "# Title\n\nIntro.\n\n"
    f"{roi.README_BEGIN} (generated by savehumanity/roi.py — do not hand-edit) -->\n"
    f"stale placeholder\n{roi.README_END} -->\n\n## Rest of README\n")


def test_readme_tables_splice_idempotent_and_current(tmp_path):
    db = _build_db(tmp_path)
    payload = roi.build_payload(db, tmp_path / "no_finals.db")
    snippet = roi.render_readme_tables(payload)
    assert "## ROI at a glance" in snippet
    assert "The 4 ROI books" in snippet
    assert "Best settled signals by ROI" in snippet
    assert "T-A" in snippet  # winner ranked in top-8 table
    once = roi.splice_readme(README_TEMPLATE, snippet)
    twice = roi.splice_readme(once, snippet)
    assert once == twice                      # idempotent: no drifting arrows
    assert "stale placeholder" not in once
    assert once.startswith("# Title") and "## Rest of README" in once
    readme = tmp_path / "README.md"
    readme.write_text(README_TEMPLATE)
    assert roi.update_readme(readme, payload) is True
    assert roi.update_readme(readme, payload) is False   # second run: no change
    assert roi.readme_is_current(readme, payload) is True
    readme.write_text(readme.read_text().replace("-5.5%", "-55.5%")
                      if "-5.5%" in readme.read_text()
                      else readme.read_text().replace("ROI at a glance", "ROI at a glancf"))
    assert roi.readme_is_current(readme, payload) is False


def test_readme_splice_requires_markers():
    with pytest.raises(ValueError):
        roi.splice_readme("# No markers here\n", "snippet")


def test_cli_update_readme_then_verify(tmp_path):
    db = _build_db(tmp_path)
    readme = tmp_path / "README.md"
    readme.write_text(README_TEMPLATE)
    common = ["--db", str(db), "--finals-db", str(tmp_path / "nope.db"),
              "--out-md", str(tmp_path / "r.md"), "--out-html", str(tmp_path / "r.html"),
              "--out-json", str(tmp_path / "r.json"), "--out-csv", str(tmp_path / "r.csv")]
    assert roi.main(common + ["--update-readme", str(readme)]) == 0
    assert "ROI at a glance" in readme.read_text()
    assert roi.main(common + ["--verify-only", "--update-readme", str(readme)]) == 0
    readme.write_text(readme.read_text().replace("ROI at a glance", "ROI altered"))
    assert roi.main(common + ["--verify-only", "--update-readme", str(readme)]) == 1
