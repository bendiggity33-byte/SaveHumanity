"""Tests for the simple reproducible ROI ranking (session sh591b5e34).

All expected values are hand-computed from the documented formula:
    fee = 0.07 * price * (1-price);  net_win = 1-price-fee;  net_loss = -price-fee
    ROI = total net / total cost staked
on a tiny synthetic DB (no network, no canonical DB involved).
"""
from __future__ import annotations

import copy
import sqlite3

import pytest

from savehumanity.roi_ranking import (
    compute_ranking,
    disagreement_bucket,
    ev_bucket,
    model_prob_bucket,
    payloads_match,
    price_bucket,
    rank_groups,
    render_html,
    render_markdown,
    score_per_contract,
    summarize_scored,
)

GATE_NAMES = ["freshness", "edge_ev", "agreement", "luck_band", "sample_mc",
              "injury_risk", "liquidity", "concentration", "edge_vs_market",
              "event_integrity"]


# --------------------------------------------------------------------------
# pure helpers
# --------------------------------------------------------------------------

def test_score_per_contract_hand_computed():
    win = score_per_contract(0.40, True)
    assert win["gross_pc"] == pytest.approx(0.60)
    assert win["fee_pc"] == pytest.approx(0.0168)          # 0.07*0.4*0.6
    assert win["net_pc"] == pytest.approx(0.5832)
    assert win["roi"] == pytest.approx(1.458)
    loss = score_per_contract(0.40, False)
    assert loss["net_pc"] == pytest.approx(-0.4168)
    assert loss["roi"] == pytest.approx(-1.042)            # loss slightly beyond -100% (fee)


def test_buckets_pin_boundaries():
    assert price_bucket(0.099) == "<$0.10"
    assert price_bucket(0.10) == "$0.10–$0.30"
    assert price_bucket(0.50) == ">=$0.50"
    assert price_bucket(None) == "unknown"
    assert ev_bucket(0.019) == "EV <$0.02/ct"
    assert ev_bucket(0.02) == "EV $0.02–$0.05/ct"
    assert ev_bucket(0.10) == "EV >=$0.10/ct"
    assert disagreement_bucket(0.03) == "disagreement <=0.03"
    assert disagreement_bucket(0.15) == "disagreement 0.08–0.15"
    assert disagreement_bucket(0.16) == "disagreement >0.15"
    assert disagreement_bucket(None) == "unknown"
    assert model_prob_bucket(0.39) == "model <40%"
    assert model_prob_bucket(0.40) == "model 40–50%"
    assert model_prob_bucket(0.60) == "model >=60%"


def _row(signal_id, game_id, price, win, grp="x"):
    r = {"signal_id": signal_id, "game_id": game_id, "ts": float(signal_id), "grp": grp,
         **score_per_contract(price, win)}
    return r


def test_group_status_tiers_use_distinct_games():
    ranked = summarize_scored([_row(i, f"G{i}", 0.5, True) for i in range(30)])
    assert ranked["status"] == "RANKED" and ranked["n_games"] == 30
    watch = summarize_scored([_row(i, f"G{i % 10}", 0.5, True) for i in range(30)])
    assert watch["status"] == "WATCH" and watch["n_games"] == 10   # games, not signals
    prov = summarize_scored([_row(i, f"G{i}", 0.5, True) for i in range(3)])
    assert prov["status"] == "PROVISIONAL"
    empty = summarize_scored([])
    assert empty["n_signals"] == 0 and empty["roi"] is None and empty["status"] == "PROVISIONAL"


def test_rank_groups_pure_roi_vs_evidence_first():
    fluke = [_row(1, "G0", 0.10, True, grp="fluke")]                       # huge ROI, 1 game
    watch_rows = ([_row(10 + i, f"W{i}", 0.5, True, grp="watch") for i in range(6)]
                  + [_row(20 + i, f"W{6 + i}", 0.5, False, grp="watch") for i in range(6)])
    groups = rank_groups(fluke + watch_rows, lambda r: r["grp"])
    by_label = {g["group"]: g for g in groups}
    assert by_label["fluke"]["rank_pure_roi"] == 1          # naive ROI order
    assert by_label["watch"]["rank_tiered"] == 1            # evidence-first order
    assert by_label["watch"]["status"] == "WATCH"
    assert by_label["fluke"]["status"] == "PROVISIONAL"


# --------------------------------------------------------------------------
# tiny synthetic DB integration
# --------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
  ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT, created_at REAL);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
  gate_name TEXT, passed INTEGER, value TEXT, detail TEXT);
CREATE TABLE markets (ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT,
  category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
  open_interest INTEGER, volume INTEGER, close_time TEXT, game_id TEXT, market_kind TEXT,
  side_team TEXT, line REAL, source TEXT, retrieved_at REAL, price_ranges TEXT);
CREATE TABLE simulations (id INTEGER PRIMARY KEY, game_id TEXT, ts REAL,
  estimator_a_home_win REAL, estimator_b_home_win REAL, disagreement REAL,
  blended_home_win REAL, market_home_win REAL, final_home_win REAL, n_sims INTEGER,
  inj_swing REAL, notes TEXT);
CREATE TABLE games (game_id TEXT PRIMARY KEY, date TEXT, away_team TEXT, home_team TEXT,
  away_score INTEGER, home_score INTEGER, status TEXT, source TEXT, verified INTEGER,
  retrieved_at REAL);
CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, category TEXT,
  title TEXT, result TEXT, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
  ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units INTEGER,
  strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,
  exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
  kalshi_order_id TEXT, source TEXT);
"""


def _insert_signal(conn, sid, ts, game, ticker, price, decision, model, ev, gates_passed):
    conn.execute(
        "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, ts, game, ticker, "STRAT-X", "yes", model, price, price, ev, 1, decision, "", ts))
    for i, name in enumerate(GATE_NAMES):
        conn.execute("INSERT INTO validation_gates (signal_id,gate_name,passed,value,detail)"
                     " VALUES (?,?,?,?,?)",
                     (sid, name, 1 if i < gates_passed else 0, "0.01", ""))


@pytest.fixture()
def tiny_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    for gid, team in (("G1", "AAA"), ("G2", "BBB"), ("G3", "CCC"), ("GSEED", "SEED")):
        conn.execute("INSERT INTO games VALUES (?,?,?,?,NULL,NULL,'scheduled',?,0,1)",
                     (gid, "2027-01-01", "AWAY", team,
                      "SEED_SYNTHETIC" if gid == "GSEED" else "kalshi_demo"))
        conn.execute("INSERT INTO simulations (game_id,ts,disagreement) VALUES (?,?,?)",
                     (gid, 1.0, 0.02))
    signals = [
        # id, ts, game, ticker, price, decision, model, ev, gates
        (1, 1000.0, "G1", "TAAA-A", 0.40, "BET", 0.55, 0.13, 9),      # wins
        (2, 1100.0, "G2", "TBBB-B", 0.50, "REJECT", 0.45, 0.00, 7),   # loses
        (3, 1200.0, "G1", "TAAA-A", 0.60, "REJECT", 0.70, 0.07, 8),   # wins, same ticker as #1
        (4, 1300.0, "GSEED", "KX-SEED-A", 0.50, "BET", 0.60, 0.08, 9),  # seed -> excluded
        (5, 1400.0, "G3", "TCCC-C", 0.30, "REJECT", 0.40, 0.05, 6),   # no resolution
    ]
    for s in signals:
        _insert_signal(conn, *s)
    for ticker, game, team in (("TAAA-A", "G1", "AAA"), ("TBBB-B", "G2", "BBB"),
                               ("TCCC-C", "G3", "CCC"), ("KX-SEED-A", "GSEED", "SEED")):
        conn.execute("INSERT INTO markets (ticker,yes_bid,yes_ask,yes_mid,last_price,side_team,game_id)"
                     " VALUES (?,?,?,?,?,?,?)", (ticker, 0.39, 0.41, 0.40, 0.40, team, game))
    for ticker, result in (("TAAA-A", "yes"), ("TBBB-B", "no"), ("KX-SEED-A", "yes")):
        conn.execute("INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
                     (ticker, "KXNBAGAME", "NBA", ticker, result,
                      "2000000000", "2000000000", "kalshi_demo", 1.0))
    trades = [
        (1, 1, "TAAA-A", "yes", 10, 0.40, "closed", 1.00),    # recorded exit +$1.00
        (2, 2, "TBBB-B", "yes", 4, 0.50, "executed", None),
        (3, 5, "TCCC-C", "yes", 5, 0.30, "executed", None),   # unresolved
    ]
    for tid, sig, ticker, side, ct, px, status, pnl in trades:
        conn.execute(
            "INSERT INTO trades (id,signal_id,ticker,side,contracts,price_usd,strategy_id,"
            "category,status,pnl_usd,placed_at,source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (tid, sig, ticker, side, ct, px, "STRAT-X", "NBA", status, pnl, 1000.0, "kalshi_demo"))
    conn.commit()
    yield conn
    conn.close()


def test_compute_ranking_on_tiny_db(tiny_conn):
    p = compute_ranking(tiny_conn)
    assert p["counts"]["signals_total"] == 5
    assert p["counts"]["settled"] == 3
    assert p["counts"]["seed_excluded"] == 1
    assert p["counts"]["unresolved_no_evidence"] == 1
    assert p["settled_distinct_games"] == 2
    # hand-computed: nets .5832 - .5175 + .3832 = .4489 on cost 1.50
    head = p["headline_1contract"]["all_settled_signals"]
    assert head["n_signals"] == 3 and head["wins"] == 2
    assert head["total_net_usd"] == pytest.approx(0.4489, abs=1e-4)
    assert head["roi"] == pytest.approx(0.2993, abs=1e-4)
    # individual ranking: net per contract descending
    assert [r["signal_id"] for r in p["signals_ranked"]] == [1, 3, 2]
    # dedup first-per-ticker drops signal 3 (same ticker as #1)
    dedup = p["headline_1contract"]["first_signal_per_ticker"]
    assert dedup["n_signals"] == 2
    assert dedup["total_net_usd"] == pytest.approx(0.0657, abs=1e-4)
    # BET group is signal 1 alone
    bet = p["headline_1contract"]["stored_BET_decision"]
    assert bet["n_signals"] == 1 and bet["roi"] == pytest.approx(1.458)
    # decision groups: pure ROI rank puts BET first
    dec = {g["group"]: g for g in p["groups"]["decision"]}
    assert dec["BET"]["rank_pure_roi"] == 1 and dec["REJECT"]["rank_pure_roi"] == 2
    # trades: recorded vs hold-to-settlement never blended
    rec = p["trades"]["recorded_settled"]
    assert rec["n"] == 1 and rec["total_pnl_usd"] == pytest.approx(1.00)
    assert rec["roi"] == pytest.approx(0.25)
    held = p["trades"]["hold_to_settlement_resolved"]
    assert held["n"] == 2
    # hold nets: +5.832 (10ct win @.40) and -2.07 (4ct loss @.50); cost 4+2=6
    assert held["total_net_usd"] == pytest.approx(3.762, abs=1e-3)
    assert held["total_cost_usd"] == pytest.approx(6.0)
    assert p["trades"]["ranked_by_hold_roi"][0]["trade_id"] == 1


def test_compute_ranking_fee_override(tiny_conn):
    p = compute_ranking(tiny_conn, fee_rate=0.0)
    head = p["headline_1contract"]["all_settled_signals"]
    # no fees: nets .60 - .50 + .40 = .50 on 1.50
    assert head["total_net_usd"] == pytest.approx(0.50)
    assert head["roi"] == pytest.approx(0.3333, abs=1e-4)


def test_reproducibility_and_match_logic(tiny_conn):
    a = compute_ranking(tiny_conn)
    b = compute_ranking(tiny_conn)
    assert a == b                                     # pure compute is deterministic
    ok, diffs = payloads_match(a, b)
    assert ok and diffs == []
    tampered = copy.deepcopy(a)
    tampered["headline_1contract"]["all_settled_signals"]["roi"] = 9.99
    ok, diffs = payloads_match(a, tampered)
    assert not ok and diffs == ["headline_1contract"]
    stamped = copy.deepcopy(a)
    stamped["generated_at"] = "2999-01-01T00:00:00Z"   # volatile provenance is ignored
    stamped["git_commit_at_run"] = "deadbeefcafe"
    ok, _ = payloads_match(stamped, a)
    assert ok


def test_render_markdown_and_html_escape(tiny_conn):
    p = compute_ranking(tiny_conn)
    md = render_markdown(p)
    assert "ROI = total net PnL after fees" in md
    assert "python -m savehumanity.roi_ranking --check" in md
    assert "+29.9%" in md                              # hand-computed headline ROI
    assert "TAAA-A" in md
    evil = copy.deepcopy(p)
    evil["signals_ranked"][0]["ticker"] = "<script>alert(1)</script>"
    page = render_html(evil)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
