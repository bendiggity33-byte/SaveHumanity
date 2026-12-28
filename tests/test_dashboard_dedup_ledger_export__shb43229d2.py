"""Session arena/b43229d2 (claim #195): defect #188 dashboard dedup +
incident #182 text-ledger export.

#188 mechanism (verified in data/savehumanity.db): every pipeline cycle
appends one simulations row per game; the DB held 4 seed games x 13 rows.
The dashboard took ORDER BY id DESC LIMIT 30, so the headline table
repeated the same games once per cycle. Fix: latest row per game / per
signal key only, with all-history totals still printed honestly.
"""
import json

import pytest

from savehumanity.config import Config
from savehumanity.dashboard import _latest_per, generate_dashboard
from savehumanity.db import connect
from savehumanity.ledger import append_entry, export_ledger_jsonl, verify_chain


def _seed_sim(conn, game_id, ts, a=0.6, b=0.55):
    conn.execute(
        "INSERT INTO simulations(game_id, ts, estimator_a_home_win, estimator_b_home_win,"
        " disagreement, blended_home_win, market_home_win, final_home_win, n_sims)"
        " VALUES (?,?,?,?,?,?,?,?,?)",
        (game_id, ts, a, b, abs(a - b), (a + b) / 2, 0.5, (a + b) / 2, 10000))
    conn.commit()


def test_latest_per_keeps_first_seen_per_key():
    rows_desc = [{"k": "G1", "v": 3}, {"k": "G1", "v": 2}, {"k": "G2", "v": 1}, {"k": "G1", "v": 0}]
    out = _latest_per(rows_desc, lambda r: r["k"], 30)
    assert [(r["k"], r["v"]) for r in out] == [("G1", 3), ("G2", 1)]


def test_dashboard_headline_shows_each_game_once(tmp_path):
    conn = connect(tmp_path / "t.db")
    # 13 cycles of the same 4 games, like the live DB behind issue #188.
    for cycle in range(13):
        for g in ("SEED-A", "SEED-B", "SEED-C", "SEED-D"):
            _seed_sim(conn, g, 1000.0 + cycle)
    out_dir = tmp_path / "docs"
    generate_dashboard(conn, Config(), out_dir)
    index = (out_dir / "index.html").read_text()
    for g in ("SEED-A", "SEED-B", "SEED-C", "SEED-D"):
        assert index.count(g) == 1, f"{g} repeated in headline table"
    # honest all-history totals remain visible
    assert "simulations (all history): 52" in index
    assert "latest per game shown: 4" in index


def test_dashboard_projections_latest_signal_per_key(tmp_path):
    conn = connect(tmp_path / "t.db")
    for i in range(3):
        conn.execute(
            "INSERT INTO signals(ts, game_id, ticker, strategy_id, side, model_prob,"
            " price_usd, decision, decision_reason) VALUES (?,?,?,?,?,?,?,?,?)",
            (2000.0 + i, "G1", "KXTEST-1", "S1", "yes", 0.5 + i * 0.1, 0.5,
             "REJECT", f"cycle {i}"))
    conn.commit()
    out_dir = tmp_path / "docs"
    generate_dashboard(conn, Config(), out_dir)
    proj = (out_dir / "projections.html").read_text()
    assert proj.count("KXTEST-1") == 1
    assert "cycle 2" in proj  # newest reasoning wins


def test_ledger_text_export_roundtrip_and_chain_guard(tmp_path):
    conn = connect(tmp_path / "t.db")
    append_entry(conn, "pick", {"ticker": "KXTEST-1", "pick_sha256": "a" * 64})
    append_entry(conn, "settlement", {"ticker": "KXTEST-1", "pnl_usd": 1.5})
    dest = tmp_path / "ledger_export.jsonl"
    exp = export_ledger_jsonl(conn, dest)
    assert exp["entries"] == 2
    lines = [json.loads(x) for x in dest.read_text().splitlines()]
    assert [x["kind"] for x in lines] == ["pick", "settlement"]
    assert lines[1]["prev_hash"] == lines[0]["entry_hash"]
    # tamper: export must refuse a broken chain rather than bless it
    conn.execute("UPDATE ledger SET payload='{\"tampered\": true}' WHERE seq=1")
    conn.commit()
    assert not verify_chain(conn)["ok"]
    with pytest.raises(ValueError):
        export_ledger_jsonl(conn, tmp_path / "bad.jsonl")
