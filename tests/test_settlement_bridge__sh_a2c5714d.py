"""Tests for the finals-feed settlement bridge (session sh_a2c5714d, #262).

Root-cause context: canonical games held zero verified finals while the
ESPN finals feed carried quarter-consistent finals under disjoint ids,
so canonical settlement could never fire for Kalshi-linked trades.
"""
import sqlite3

import pytest

from savehumanity.db import connect
from savehumanity.settlement_bridge__sh_a2c5714d import (
    apply_bridge,
    audit_open_trades,
    match_final,
    normalize_team,
    parse_finals_csv,
)

HEADER = ("game_id,league,date,home_team,home_abbr,away_team,away_abbr,"
          "home_score,away_score,home_period_scores,away_period_scores,venue,"
          "verified_official_final,source,settled_stamp\n")


def _write_finals(tmp_path, rows):
    p = tmp_path / "finals.csv"
    p.write_text(HEADER + "".join(rows))
    return p


def _row(gid="401", league="NBA", date="2026-12-26T01:00Z",
         home="Dallas Mavericks", hab="DAL", away="Phoenix Suns", aab="PHX",
         hs=117, as_=109, hq="30|30|30|27", aq="27|27|27|28", verified="true"):
    return (f"{gid},{league},{date},{home},{hab},{away},{aab},{hs},{as_},"
            f"{hq},{aq},Test Arena,{verified},ESPN scoreboard,2026-12-28T00:00:00+00:00\n")


def _game(**kw):
    g = {"game_id": "MK-KXNBAGAME-26DEC26PHXDAL", "league": "NBA", "date": "2026-12-26",
         "home_team": "Dallas Mavericks", "away_team": "Phoenix Suns",
         "status": "scheduled", "verified": 0, "source": "kalshi_demo_event_ticker",
         "away_score": None, "home_score": None,
         "q1_away": None, "q2_away": None, "q3_away": None, "q4_away": None,
         "q1_home": None, "q2_home": None, "q3_home": None, "q4_home": None,
         "tip_time": None, "retrieved_at": 0}
    g.update(kw)
    return g


def _seed_db(tmp_path, *, trade_status="resting", side="yes", price=0.36, contracts=6):
    db = connect(tmp_path / "t.db")
    g = _game()
    db.execute(
        "INSERT INTO games(game_id,league,date,tip_time,away_team,home_team,status,"
        "away_score,home_score,q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,"
        "q3_home,q4_home,source,verified,retrieved_at) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (g["game_id"], g["league"], g["date"], g["tip_time"], g["away_team"],
         g["home_team"], g["status"], g["away_score"], g["home_score"],
         g["q1_away"], g["q2_away"], g["q3_away"], g["q4_away"],
         g["q1_home"], g["q2_home"], g["q3_home"], g["q4_home"], g["source"],
         g["verified"], g["retrieved_at"]))
    db.execute(
        "INSERT INTO markets(ticker,event_ticker,title,category,league,yes_ask,"
        "game_id,market_kind,side_team,source) VALUES (?,?,?,?,?,?,?,?,?,?)",
        ("KXTEST-PHX", "KXTEST", "Phoenix Suns win", "NBA", "NBA", price,
         g["game_id"], "moneyline", "Phoenix Suns", "kalshi_demo"))
    db.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,status,source,kalshi_order_id,placed_at) "
        "VALUES (NULL,?,'KXTEST-PHX',?,?,?,?, 'kalshi_demo','ord-1',1798000000.0)",
        ("sh-test-1", side, contracts, price, trade_status))
    db.commit()
    return db


# ---------------------------------------------------------------- parsing

def test_parse_valid_row_quarter_sums():
    import tempfile, pathlib
    with tempfile.TemporaryDirectory() as d:
        p = _write_finals(pathlib.Path(d), [_row()])
        out = parse_finals_csv(p)
    assert len(out["valid"]) == 1 and out["rejected"] == []
    v = out["valid"][0]
    assert v["home_score"] == 117 and v["away_periods"] == [27, 27, 27, 28]


def test_parse_rejects_quarter_mismatch(tmp_path):
    p = _write_finals(tmp_path, [_row(hq="30|30|30|28")])  # sums 118 != 117
    out = parse_finals_csv(p)
    assert out["valid"] == [] and "quarter sum mismatch" in out["rejected"][0]["reason"]


def test_parse_rejects_unverified(tmp_path):
    p = _write_finals(tmp_path, [_row(verified="false")])
    out = parse_finals_csv(p)
    assert out["valid"] == [] and "not true" in out["rejected"][0]["reason"]


def test_parse_overtime_five_periods(tmp_path):
    # 5-period OT game: generic sum check must still verify.
    p = _write_finals(tmp_path, [_row(hq="30|30|30|20|10", hs=120,
                                      aq="27|27|27|29|8", as_=118)])
    out = parse_finals_csv(p)
    assert len(out["valid"]) == 1
    assert out["valid"][0]["home_periods"] == [30, 30, 30, 20, 10]


# ---------------------------------------------------------------- matching

def test_normalize_team_la_fold():
    assert normalize_team("LA Clippers") == normalize_team("Los Angeles Clippers")
    assert normalize_team("Los Angeles Lakers.") == "los angeles lakers"


def test_match_same_day():
    finals = [{"feed_game_id": "1", "league": "NBA", "date_utc": "2026-12-26",
               "tip_iso": "2026-12-26T20:00Z", "home_team": "Dallas Mavericks",
               "away_team": "Phoenix Suns", "home_abbr": "DAL", "away_abbr": "PHX",
               "home_score": 117, "away_score": 109, "home_periods": [30, 30, 30, 27],
               "away_periods": [27, 27, 27, 28], "venue": "", "source": "ESPN"}]
    m = match_final(_game(), finals)
    assert m["status"] == "matched" and m["final"]["date_delta_days"] == 0


def test_match_next_day_utc_tip():
    # US evening tip 2026-12-26 ET = 2026-12-27 UTC in the feed.
    finals = [{"feed_game_id": "1", "league": "NBA", "date_utc": "2026-12-27",
               "tip_iso": "2026-12-27T01:00Z", "home_team": "Dallas Mavericks",
               "away_team": "Phoenix Suns", "home_abbr": "DAL", "away_abbr": "PHX",
               "home_score": 117, "away_score": 109, "home_periods": [30, 30, 30, 27],
               "away_periods": [27, 27, 27, 28], "venue": "", "source": "ESPN"}]
    m = match_final(_game(), finals)
    assert m["status"] == "matched" and m["final"]["date_delta_days"] == 1


def test_match_ambiguous_refused():
    base = {"feed_game_id": "1", "league": "NBA", "date_utc": "2026-12-26",
            "tip_iso": "", "home_team": "Dallas Mavericks", "away_team": "Phoenix Suns",
            "home_abbr": "DAL", "away_abbr": "PHX", "home_score": 1, "away_score": 0,
            "home_periods": [1], "away_periods": [0], "venue": "", "source": "ESPN"}
    finals = [base, {**base, "feed_game_id": "2", "date_utc": "2026-12-27"}]
    m = match_final(_game(), finals)
    assert m["status"] == "ambiguous"


def test_match_league_incompatible_awaiting():
    finals = [{"feed_game_id": "1", "league": "NFL", "date_utc": "2026-12-26",
               "tip_iso": "", "home_team": "Dallas Mavericks", "away_team": "Phoenix Suns",
               "home_abbr": "DAL", "away_abbr": "PHX", "home_score": 1, "away_score": 0,
               "home_periods": [1], "away_periods": [0], "venue": "", "source": "ESPN"}]
    assert match_final(_game(), finals)["status"] == "awaiting_final"


# ------------------------------------------------------------------- audit

def test_audit_settleable_loss_and_no_mutation(tmp_path):
    db = _seed_db(tmp_path)
    finals = parse_finals_csv(_write_finals(tmp_path, [_row()]))["valid"]
    verdicts = audit_open_trades(db, finals)
    assert len(verdicts) == 1
    v = verdicts[0]
    assert v["verdict"] == "settleable_now" and v["outcome"] == "loss"
    assert v["would_be_pnl_usd"] == pytest.approx(-0.36 * 6)
    # dry-run must not mutate
    assert db.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 0
    assert db.execute("SELECT status FROM trades").fetchone()[0] == "resting"
    db.close()


def test_audit_awaiting_when_no_final(tmp_path):
    db = _seed_db(tmp_path)
    verdicts = audit_open_trades(db, [])
    assert verdicts[0]["verdict"] == "awaiting_final"
    db.close()


# ------------------------------------------------------------------- apply

def test_apply_bridge_settles_via_canonical_path(tmp_path):
    db = _seed_db(tmp_path)
    finals = parse_finals_csv(_write_finals(tmp_path, [_row()]))["valid"]
    result = apply_bridge(db, finals, now_ts=1799000000.0)
    assert len(result["games_updated"]) == 1
    assert len(result["settled"]) == 1 and result["settled"][0]["outcome"] == "loss"
    g = db.execute("SELECT status, verified, home_score, away_score FROM games").fetchone()
    assert g["status"] == "final" and g["verified"] == 1
    assert (g["home_score"], g["away_score"]) == (117, 109)
    t = db.execute("SELECT status, outcome, pnl_usd FROM trades").fetchone()
    assert t["status"] == "settled" and t["outcome"] == "loss"
    assert t["pnl_usd"] == pytest.approx(-2.16)
    assert db.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 1
    # ledger chain written by canonical settler must verify
    from savehumanity.ledger import verify_chain
    assert verify_chain(db)["ok"] is True
    db.close()


def test_apply_bridge_idempotent(tmp_path):
    db = _seed_db(tmp_path)
    finals = parse_finals_csv(_write_finals(tmp_path, [_row()]))["valid"]
    apply_bridge(db, finals, now_ts=1799000000.0)
    again = apply_bridge(db, finals, now_ts=1799000100.0)
    assert again["games_updated"] == [] and again["settled"] == []
    assert db.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 1
    db.close()


def test_apply_bridge_win_pays(tmp_path):
    # Phoenix (away) wins 120-110 in feed -> YES PHX wins.
    db = _seed_db(tmp_path)
    finals = parse_finals_csv(_write_finals(
        tmp_path, [_row(hs=110, hq="28|28|27|27", as_=120, aq="30|30|30|30")]))["valid"]
    result = apply_bridge(db, finals, now_ts=1799000000.0)
    assert result["settled"][0]["outcome"] == "win"
    assert result["settled"][0]["pnl_usd"] == pytest.approx(round((1 - 0.36) * 6, 2))
    db.close()
