import time
import pytest
from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.settlement import settle_ready_trades
from savehumanity.price_tracker import detect_moves, record_tick
from savehumanity.strategies import (calibration_table, default_strategies,
                                     evaluate_predictions, freeze_all)
from savehumanity.weather import revision_event_study, threshold_prob, record_revision


def _game(conn, gid, status="final", verified=1, hs=110, as_=100):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,"
                 "q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,source,verified) "
                 "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (gid, "NBA", "2026-12-20", "Away", "Home", status, as_, hs,
                  25, 25, 25, 25, 28, 27, 28, 27, "official_test", verified))
    conn.execute("INSERT INTO markets(ticker,game_id,market_kind,side_team,source) VALUES(?,?,?,?,?)",
                 (f"MK-{gid}", gid, "moneyline", "Home", "test"))
    conn.commit()


def _trade(conn, gid, side="yes"):
    # A settled position must have a SENT order (Kalshi order id) — issue #109.
    cur = conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,status,source,"
                       "kalshi_order_id) VALUES(?,?,?,?,?,?,?,?,?)",
                       (f"c-{gid}-{side}", f"MK-{gid}", side, 10, 0.50, 1, "filled", "test", f"KOID-{gid}-{side}"))
    conn.commit()
    return cur.lastrowid


def test_settles_only_verified_finals(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _game(conn, "G1")                    # verified final, home won
    _game(conn, "G2", verified=0)        # unverified -> must NOT settle
    _game(conn, "G3", status="scheduled", hs=None, as_=None)
    t1, t2, t3 = _trade(conn, "G1"), _trade(conn, "G2"), _trade(conn, "G3")
    settled = settle_ready_trades(conn)
    assert [s["trade_id"] for s in settled] == [t1]
    row = conn.execute("SELECT outcome,pnl_usd FROM trades WHERE id=?", (t1,)).fetchone()
    # 10*(1-.5) gross, net of the published taker entry fee (2026-12-30 accounting).
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    assert row["outcome"] == "win" and row["pnl_usd"] == pytest.approx(round(5.0 - float(taker_fee_usd(0.5, 10)), 2))
    row2 = conn.execute("SELECT status FROM trades WHERE id=?", (t2,)).fetchone()
    assert row2["status"] == "filled"  # confirmed-but-unverified: never settles


def test_no_side_loss_settles_negative(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _game(conn, "G1", hs=90, as_=110)  # away won; yes=home loses
    t = _trade(conn, "G1")
    settle_ready_trades(conn)
    row = conn.execute("SELECT outcome,pnl_usd FROM trades WHERE id=?", (t,)).fetchone()
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    assert row["outcome"] == "loss" and row["pnl_usd"] == pytest.approx(round(-5.0 - float(taker_fee_usd(0.5, 10)), 2))


def test_preregistrations_freeze(tmp_path):
    """Every registered strategy must be frozen with a content hash, and the
    frozen set must equal the registry (no silent additions/removals).

    Updated (session sh685652bf) from `len(out) == 4`: the registry gained
    SH-STRAT-005-market-slate-neutral-fullgame-v1, a NEW id for the
    market-derived slate. Per the freeze rule nothing existing was edited in
    place — SH-STRAT-001..004 keep their original specs.
    """
    conn = dbmod.connect(tmp_path / "t.db")
    out = freeze_all(conn, Config())
    assert all(len(o["sha256"]) == 64 for o in out)
    assert {o["strategy_id"] for o in out} == {s["strategy_id"] for s in default_strategies(Config())}
    assert {"SH-STRAT-001-fullgame-dual-estimator-v2", "SH-STRAT-002-player-prop-edge-z-v2",
            "SH-STRAT-003-parlay-rho-9of10-v2",
            "SH-STRAT-004-weather-revision-drift-v2"} <= {o["strategy_id"] for o in out}
    # re-freezing an unchanged spec is a no-op; changing it must raise
    assert freeze_all(conn, Config())
    mutated = dict(default_strategies(Config())[0])
    mutated["thresholds"] = dict(mutated["thresholds"], min_ev_usd=99.0)
    conn2 = conn
    import pytest as _pt
    from savehumanity.ledger import freeze_preregistration
    with _pt.raises(ValueError):
        freeze_preregistration(conn2, mutated["strategy_id"], mutated)


def test_oos_evaluation_and_calibration():
    preds = [{"p_model": 0.8, "p_market": 0.6, "y": 1},
             {"p_model": 0.7, "p_market": 0.55, "y": 1},
             {"p_model": 0.3, "p_market": 0.45, "y": 0},
             {"p_model": 0.2, "p_market": 0.4, "y": 0}]
    ev = evaluate_predictions(preds)
    assert ev["n"] == 4 and ev["model_beats_market_logloss"] is True
    cal = calibration_table(preds)
    assert cal and any(c["bin"] == "0.8-1.0" and c["observed"] == 1.0 for c in cal)
    assert evaluate_predictions([])["n"] == 0


def test_threshold_prob_monotonic():
    assert threshold_prob(65, 60, 5) > threshold_prob(61, 60, 5) > 0.5
    assert threshold_prob(55, 60, 5) < 0.5
    assert threshold_prob(65, 60, 5, above=False) < 0.5


def test_revision_event_study_beta(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    t0 = time.time() - 100000
    levels = [0.30, 0.34, 0.42, 0.52]  # mid-price level after each revision; increments .04/.08/.10 vs forecasts 3/6/9
    for i, (dt, f) in enumerate([(0, 50.0), (3600, 53.0), (7200, 59.0), (10800, 68.0)]):
        pre = levels[i - 1] if i > 0 else levels[0] - 0.04
        record_tick(conn, "WX", yes_bid=pre - 0.02, yes_ask=pre + 0.02,
                    ts=t0 + dt - 60, source="test")
        record_tick(conn, "WX", yes_bid=levels[i] - 0.02, yes_ask=levels[i] + 0.02,
                    ts=t0 + dt + 120, source="test")
        record_revision(conn, "WX", f, "test", ts=t0 + dt)
    study = revision_event_study(conn, "WX", window_s=900)
    assert study["n_events"] >= 2
    assert study["beta_price_per_forecast_unit"] is not None
    assert study["beta_price_per_forecast_unit"] > 0  # warmer forecast -> higher price here


def test_price_move_detection_threshold(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    now = time.time()
    record_tick(conn, "MV", yes_bid=0.40, yes_ask=0.44, ts=now - 7200, source="test")
    record_tick(conn, "MV", yes_bid=0.55, yes_ask=0.59, ts=now, source="test")
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600,
                         news_fetcher=lambda t: ["https://example.com/news/" + t])
    assert len(moves) == 1 and moves[0]["move_usd"] >= 0.10
    assert moves[0]["news_status"] == "LINKED"
    # small move does not flag
    conn.execute("DELETE FROM price_moves"); conn.execute("DELETE FROM price_ticks WHERE ticker='MV'")
    record_tick(conn, "MV2", yes_bid=0.50, yes_ask=0.54, ts=now - 7200, source="test")
    record_tick(conn, "MV2", yes_bid=0.53, yes_ask=0.57, ts=now, source="test")
    assert detect_moves(conn, threshold_usd=0.10, lookback_s=3600) == []
