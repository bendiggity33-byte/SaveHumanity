"""Session sh0c8e5cc2 (Kalshi 4.0): realized-settlement analysis regressions.

The headline regression is test_net_per_contract_* : v1-v3 of
kalshi40_0c8e5cc2 inverted NO-side PnL (treated `won` as YES-won in the NO
branch), sign-flipping every NO-side backtest figure. These tests pin the
side-aware semantics against hand-computed values AND the primary-source
fee module (kalshi_fees__sh22b68fa5, #274).
"""
from __future__ import annotations

import json
import sqlite3

import pytest

from savehumanity.kalshi40_0c8e5cc2 import (
    _calibration_buckets,
    _config_qualifies,
    _pt_bet,
    _strict_mid,
    _truncate_settled,
    fee_per_contract,
    freeze_preregistration_v4,
    link_games_to_finals,
    load_union_resolutions,
    net_per_contract,
    settle_trades,
)
from savehumanity.kalshi_fees__sh22b68fa5 import net_binary_pnl


# --------------------------------------------------------------------------
# THE sign regression: all four (side x outcome) combinations
# --------------------------------------------------------------------------

def test_net_per_contract_no_side_win_is_positive():
    # Buy NO at 0.36; YES loses -> NO wins -> +(1-0.36) - fee.
    expected = 0.64 - fee_per_contract(0.36)
    assert net_per_contract(0.36, "no", True) == pytest.approx(expected)
    assert net_per_contract(0.36, "no", True) > 0


def test_net_per_contract_no_side_loss_is_negative():
    # Buy NO at 0.36; YES wins -> NO loses -> -0.36 - fee.
    expected = -0.36 - fee_per_contract(0.36)
    assert net_per_contract(0.36, "no", False) == pytest.approx(expected)


def test_net_per_contract_all_four_combos_match_binary_pnl_gross():
    for price in (0.15, 0.35, 0.55, 0.85):
        for side in ("yes", "no"):
            for won_side in (True, False):
                gross_expected = (1.0 - price) if won_side else -price
                got = net_per_contract(price, side, won_side) + fee_per_contract(price)
                assert got == pytest.approx(gross_expected), (price, side, won_side)


def test_net_per_contract_matches_primary_source_fee_module():
    # Order-level: 10 contracts; per-contract unrounded fee vs order fee
    # (centicent-rounded) must agree within rounding (< 1 cent total).
    calc = net_binary_pnl(entry_price="0.36", contracts=10, won=True)
    per_contract = net_per_contract(0.36, "no", True) * 10
    assert float(calc["net_pnl_usd"]) == pytest.approx(per_contract, abs=0.01)


def test_pt_bet_no_side_sign():
    tick = {"bid": 0.64, "ask": 0.66, "mid": 0.65}
    win_no = _pt_bet(tick, "no", won_yes=False)   # YES lost -> NO wins
    lose_no = _pt_bet(tick, "no", won_yes=True)   # YES won -> NO loses
    assert win_no["won"] is True and win_no["net"] > 0
    assert lose_no["won"] is False and lose_no["net"] < 0
    win_yes = _pt_bet(tick, "yes", won_yes=True)
    assert win_yes["net"] > 0


# --------------------------------------------------------------------------
# strict mid / settlement truncation (v2+ measurement fixes)
# --------------------------------------------------------------------------

def test_strict_mid_rejects_dead_book_placeholders():
    assert _strict_mid(0.0, 1.0, 1.0, "ticker") is None      # both-legs-1.0 filler
    assert _strict_mid(0.2, 1.0, 1.0, None) is None          # REST snapshot filler
    assert _strict_mid(0.0, 0.0, 0.0, "trade") is None
    assert _strict_mid(0.40, 0.44, 0.44, "ticker") == pytest.approx(0.42)
    assert _strict_mid(0.0, 1.0, 0.99, "trade") == pytest.approx(0.99)
    assert _strict_mid(None, None, 0.50, None) == pytest.approx(0.50)


def test_truncate_settled_drops_placeholder_tail():
    ticks = [
        {"ts": 1.0, "mid": 0.50, "last": 0.50},
        {"ts": 2.0, "mid": 0.90, "last": 0.90},
        {"ts": 3.0, "mid": None, "last": 1.0},   # settled placeholder
        {"ts": 4.0, "mid": None, "last": 1.0},
    ]
    kept = _truncate_settled(ticks)
    assert [t["ts"] for t in kept] == [1.0, 2.0]


# --------------------------------------------------------------------------
# union resolutions
# --------------------------------------------------------------------------

def _make_db(tmp_path) -> str:
    path = tmp_path / "t.db"
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT,"
                 " category TEXT, title TEXT, result TEXT, close_time TEXT,"
                 " settlement_ts TEXT, source TEXT, retrieved_at REAL)")
    conn.execute("INSERT INTO market_resolutions VALUES ('AAA-1','AAA','Crypto','t','yes',"
                 "'2026-12-26T00:00:00Z','2026-12-26T00:01:00Z','kalshi_demo',0)")
    conn.execute("INSERT INTO market_resolutions VALUES ('BBB-1','BBB','Crypto','t','no',"
                 "'2026-12-26T00:00:00Z','2026-12-26T00:01:00Z','kalshi_demo',0)")
    conn.commit(); conn.close()
    return str(path)


def test_union_resolutions_disjoint_merge_and_conflict(tmp_path):
    db = _make_db(tmp_path)
    (tmp_path / "data").mkdir()
    arch = tmp_path / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
    arch.write_text("\n".join([
        json.dumps({"ticker": "BBB-1", "result": "no",          # overlap, agrees
                    "detected_at": "2026-12-26T01:00:00+00:00", "title": "t"}),
        json.dumps({"ticker": "CCC-1", "result": "yes",          # archive-only
                    "detected_at": "2026-12-26T01:00:00+00:00", "title": "t"}),
        json.dumps({"ticker": "AAA-1", "result": "no",           # overlap, CONFLICTS
                    "detected_at": "2026-12-26T01:00:00+00:00", "title": "t"}),
    ]))
    out = load_union_resolutions(db, tmp_path)
    assert out["union_rows"] == 3
    assert out["resolutions"]["AAA-1"]["result"] == "yes"   # DB wins on conflict
    assert len(out["conflicts"]) == 1 and out["conflicts"][0]["ticker"] == "AAA-1"
    assert out["resolutions"]["CCC-1"]["anchor_kind"] == "archive_detected_at"


# --------------------------------------------------------------------------
# realized settlement classes
# --------------------------------------------------------------------------

def test_settle_trades_classes(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "s.db")
    conn.execute("INSERT INTO markets(ticker,event_ticker,side_team) VALUES "
                 "('G1-A','G1','Alpha'),('G1-B','G1','Beta'),('G2-A','G2','Gamma')")
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,strategy_id) "
                 "VALUES ('G1-A','yes',10,0.40,'executed','S1')")   # wins
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,strategy_id) "
                 "VALUES ('G1-B','yes',10,0.60,'executed','S1')")   # loses
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,strategy_id,pnl_usd,exit_reason) "
                 "VALUES ('G2-A','yes',4,0.50,'closed','S1',0.40,'HARD_STOP now=$0.60')")
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,strategy_id) "
                 "VALUES ('G1-A','yes',5,0.40,'resting','S2')")      # unfilled: excluded
    conn.commit()
    resolutions = {
        "G1-A": {"result": "yes", "source": "kalshi_demo", "anchor_ts": None,
                 "anchor_kind": "db_close_time"},
        "G1-B": {"result": "no", "source": "kalshi_demo", "anchor_ts": None,
                 "anchor_kind": "db_close_time"},
    }
    out = settle_trades(conn, resolutions, {})
    by_id = {t["trade_id"]: t for t in out["trades"]}
    assert by_id[1]["hold_net_usd"] == pytest.approx(10 * 0.6 - float(
        net_binary_pnl(entry_price="0.40", contracts=10, won=True)["fees_usd"]), abs=1e-3)
    assert by_id[2]["won"] is False and by_id[2]["hold_net_usd"] < 0
    assert by_id[3]["realized_net_fee_adj_usd"] is not None
    assert by_id[3]["realized_net_fee_adj_usd"] < 0.40        # fees deducted
    assert "resting_unfilled_excluded" in by_id[4]["realized_class"]
    assert out["n_realized"] == 3                              # resting excluded


# --------------------------------------------------------------------------
# duplicate-event guard (cycle fix)
# --------------------------------------------------------------------------

def test_has_open_event_position_blocks_sibling_leg(tmp_path):
    from savehumanity.db import connect
    from savehumanity.cycle__sh9531e0ea import has_open_event_position
    conn = connect(tmp_path / "d.db")
    conn.execute("INSERT INTO markets(ticker,event_ticker,side_team) VALUES "
                 "('EV-A','EV','Alpha'),('EV-B','EV','Beta')")
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status) "
                 "VALUES ('EV-A','yes',5,0.40,'executed')")
    conn.commit()
    assert has_open_event_position(conn, "EV-B") is True   # sibling leg blocked
    assert has_open_event_position(conn, "EV-A") is True   # same ticker blocked
    conn.execute("UPDATE trades SET status='closed'")
    conn.commit()
    assert has_open_event_position(conn, "EV-B") is False  # closed frees the event


# --------------------------------------------------------------------------
# ESPN pair linkage (+/-2d demo shift tier)
# --------------------------------------------------------------------------

def test_link_games_pair_pm2d_tier(tmp_path):
    from savehumanity.db import connect
    conn = connect(tmp_path / "l.db")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team) VALUES "
                 "('MK-G1','NBA','2026-12-26','Phoenix Suns','Dallas Mavericks'),"
                 "('MK-G2','NBA','2026-12-25','Philadelphia 76ers','Los Angeles Lakers')")
    conn.commit()
    finals = [
        {"date": "2026-12-27", "home_team": "Dallas Mavericks",
         "away_team": "Phoenix Suns", "home_score": 117, "away_score": 109,
         "home_win": 1, "league": "NBA", "file": "f.json", "sha256": "x"},
        {"date": "2026-12-25", "home_team": "Los Angeles Lakers",
         "away_team": "Philadelphia 76ers", "home_score": 104, "away_score": 126,
         "home_win": 0, "league": "NBA", "file": "f.json", "sha256": "x"},
        {"date": "2026-12-26", "home_team": "Los Angeles Lakers",
         "away_team": "Philadelphia 76ers", "home_score": 110, "away_score": 90,
         "home_win": 1, "league": "NBA", "file": "f.json", "sha256": "x"},
    ]
    linked = link_games_to_finals(conn, finals)
    assert linked["MK-G1"]["link_kind"] == "pair_pm2d_demo_shift"
    assert linked["MK-G2"]["link_kind"] == "exact_date_pair"  # exact wins over +/-2d


# --------------------------------------------------------------------------
# calibration + gate qualification + prereg freeze
# --------------------------------------------------------------------------

def test_calibration_buckets_math():
    cal = _calibration_buckets([(0.9, 1), (0.9, 0), (0.1, 0), (0.1, 1)])
    assert cal["n"] == 4
    assert cal["brier"] == pytest.approx((0.01 + 0.81 + 0.01 + 0.81) / 4)
    assert cal["ece"] == pytest.approx(0.4)   # |0.9-0.5|*0.5 + |0.1-0.5|*0.5


def test_config_qualifies_gate_counts():
    gates = {f"g{i}": i < 7 for i in range(10)}
    gates.update({"provenance": True, "risk_limits": True})
    sig = {"gates": gates, "model_prob": 0.6, "price_usd": 0.4, "disagreement": 0.05}
    base = {"required_passes": 8, "hard_gates": ("provenance", "risk_limits"),
            "min_ev_usd": 0.01, "max_disagreement": 0.15, "min_entry_price_usd": 0.10}
    assert _config_qualifies(sig, {**base, "required_passes": 7}) is True
    assert _config_qualifies(sig, {**base, "required_passes": 10}) is False  # only 9 of 12 rows pass
    assert _config_qualifies(sig, {**base, "hard_gates": ("provenance", "agreement")}) is False


def test_freeze_preregistration_v4_idempotent_and_tamperproof(tmp_path):
    first = freeze_preregistration_v4(tmp_path)
    assert first["already_frozen"] is False
    second = freeze_preregistration_v4(tmp_path)
    assert second["already_frozen"] is True and second["sha256"] == first["sha256"]
    from pathlib import Path as _P
    path = _P(first["path"])
    path.write_text(path.read_text() + "\n# tampered")
    with pytest.raises(RuntimeError):
        freeze_preregistration_v4(tmp_path)
