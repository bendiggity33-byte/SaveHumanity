"""Authoritative report: three books never blended, independence proved,
honest empty populations (arena/0b42067a, Priorities 1+8).

Seeding uses the REAL v2 schema (signals.price_usd/ts/ticker,
market_resolutions.settlement_ts, trades.outcome/source/price_usd) and
the real payload keys (actual_demo_account, verified_finals.scores,
counterfactual totals/calibration).
"""
import pytest

from savehumanity.authoritative_report import build, render_markdown
from savehumanity import db as dbmod

TS_SIG = 1_700_000_000.0          # 2023-11-14T22:13:20Z
SETTLE = "2023-11-20T00:00:00Z"   # strictly after every signal ts


def _seeded_db(tmp_path):
    path = str(tmp_path / "auth.db")
    conn = dbmod.connect(path)
    # dbmod.connect() already runs SCHEMA + migration
    # One verified final game with a pre-game simulation whose model
    # probabilities differ from the market's.
    conn.execute("INSERT INTO games (game_id, league, date, away_team,"
                 " home_team, status, away_score, home_score, verified)"
                 " VALUES ('G1','NBA','2026-01-01','A','H','final',100,110,1)")
    conn.execute("INSERT INTO simulations (game_id, ts,"
                 " estimator_a_home_win, estimator_b_home_win,"
                 " estimator_c_home_win, blended_home_win, market_home_win,"
                 " final_home_win, n_sims, independent_model_home_win,"
                 " market_anchored_home_win)"
                 " VALUES ('G1',1767052800.0,0.72,0.68,0.55,0.70,0.55,0.63,"
                 " 1000,0.70,0.63)")
    rows = [
        # (ticker, game_id, independent, basis, price, market_prob)
        ("TK1", "G1", 0.70, "independent_simulation", 0.55, 0.55),
        ("TK1", "G1", None, None, 0.50, 0.50),                    # legacy
        ("TK2", "G2", None, "market_anchored_blend", 0.60, 0.60),
        ("TK3", "G3", 0.65, "independent_simulation", 0.60, 0.60),
    ]
    for ticker, gid, indep, basis, price, mkt in rows:
        conn.execute(
            "INSERT INTO signals (ts, game_id, ticker, strategy_id, side,"
            " model_prob, market_prob, price_usd, decision,"
            " independent_model_prob, probability_basis, created_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (TS_SIG, gid, ticker, "S", "yes",
             indep if indep is not None else mkt, mkt, price, "BET",
             indep, basis, TS_SIG))
    for ticker in ("TK1", "TK2", "TK3"):
        conn.execute("INSERT INTO market_resolutions (ticker, result,"
                     " settlement_ts) VALUES (?, 'yes', ?)", (ticker, SETTLE))
    # One actual demo trade, legacy GROSS PnL stored (win, 10 @ 0.50).
    conn.execute("INSERT INTO trades (ticker, side, contracts, price_usd,"
                 " status, outcome, pnl_usd, kalshi_order_id,"
                 " client_order_id, source)"
                 " VALUES ('TK1','yes',10,0.50,'settled','win',5.0,'K1',"
                 " 'co-1','kalshi_demo')")
    conn.commit()
    conn.close()
    return path


def test_books_are_never_blended_and_net_not_gross(tmp_path):
    payload = build(_seeded_db(tmp_path))
    actual = payload["actual_demo_account"]["actual_demo"]
    assert actual["n_trades"] == 1
    # Stored gross 5.0 is restated NET of the 0.175 taker fee.
    assert actual["fees_usd"] == pytest.approx(0.175, abs=1e-9)
    assert actual["net_pnl_usd"] == pytest.approx(4.825, abs=0.011)
    assert actual["cost_incl_fees_usd"] == pytest.approx(5.175, abs=0.011)
    assert actual["order_id_only_trades"] == 1
    assert actual["confirmed_fill_trades"] == 0
    cf = payload["counterfactual_signal_roi"]
    assert cf["totals"]["n"] == 4
    assert cf["totals"]["n_unique_events"] == 3  # G1 appears twice
    text = render_markdown(payload)
    assert "Actual demo-account ROI (the only realized book)" in text
    assert "Counterfactual signal ROI (hypothetical" in text
    assert "legacy" in text.lower()


def test_independence_proved_in_calibration_and_simulations(tmp_path):
    payload = build(_seeded_db(tmp_path))
    cal = payload["counterfactual_signal_roi"]["calibration"]
    assert cal["basis"] == "independent"
    assert cal["n_independent"] == 2
    assert cal["n_legacy_unknown"] == 1
    assert cal["n_market_anchored_excluded"] == 1
    assert cal["brier_model"] is not None
    sims = payload["independent_vs_market_simulations"]["verified_finals"]
    assert sims["n_unique_events"] == 1
    indep = sims["scores"]["independent_model"]
    assert indep["n"] == 1
    assert indep["brier"] == pytest.approx(0.09)  # (0.70 - 1)^2


def test_empty_database_is_honest_not_crashy(tmp_path):
    path = str(tmp_path / "empty.db")
    conn = dbmod.connect(path)
    # dbmod.connect() already runs SCHEMA + migration
    conn.close()
    payload = build(path)
    assert payload["actual_demo_account"]["actual_demo"]["n_trades"] == 0
    assert payload["independent_vs_market_simulations"][
        "verified_finals"]["n_unique_events"] == 0
    text = render_markdown(payload)
    assert "NO_USABLE_INPUTS" in text
    assert "no score is claimed" in text.lower()
