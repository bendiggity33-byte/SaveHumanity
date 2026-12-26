"""Canonical-gap regression tests, session arena/76c8e7e5 (Issue #88).

Covers the audit fixes:
  * injury game-flow detail in simulation output (minutes/production
    redistribution + win-prob trajectory)
  * subset parlay pricing (measured joint vs naive product, same sim)
  * OOS market-anchor calibration uses pre-market blended prob, not the
    already-blended signal prob (circularity fix)
  * Kalshi resolution sweep stores yes/no rows, skips result-less rows
  * category mapping: API category preferred, token heuristics
  * settlement stamp visible in trade report
"""
import json

from savehumanity.config import Config, categorize_series
from savehumanity.db import connect
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.kalshi_markets import ingest_resolutions, row_from_market
from savehumanity.simulation import simulate_game


def _players(team, star_ppg=25.0):
    return [
        {"player_id": f"{team}-star", "name": f"{team} Star", "team": team,
         "season_ppg": star_ppg, "season_sd": 6.0, "minutes_share": 0.34},
        {"player_id": f"{team}-two", "name": f"{team} Two", "team": team,
         "season_ppg": 15.0, "season_sd": 5.0, "minutes_share": 0.30},
        {"player_id": f"{team}-three", "name": f"{team} Three", "team": team,
         "season_ppg": 10.0, "season_sd": 4.0, "minutes_share": 0.20},
    ]


def _sim(**kw):
    rest = {"days_rest": 2, "back_to_back": False, "three_in_four": False}
    return simulate_game(
        league="NBA", home_players=_players("HOM"), away_players=_players("AWY"),
        home_base_ppg=112.0, away_base_ppg=110.0, exp_margin_a=3.0,
        injuries=kw.pop("injuries", {}), home_rest=rest, away_rest=rest,
        n_sims=kw.pop("n_sims", 400), seed=7,
        prop_lines=[{"player_id": "HOM-star", "line": 24.5, "side": "over"},
                    {"player_id": "AWY-two", "line": 14.5, "side": "over"}],
        parlay_leg_ids=["HOM-star", "AWY-two"], **kw)


def test_injury_flow_reports_minutes_production_and_trajectory():
    sim = _sim(injuries={"HOM-star": "OUT", "HOM-star": "OUT"})
    flow = sim["injury_flow"]
    star = next(p for p in flow["players"] if p["player_id"] == "HOM-star")
    assert star["status"] == "OUT"
    assert star["delta_expected_points"] < 0          # star loses production
    assert star["minutes_share_after"] == 0.0
    mate = next(p for p in flow["players"] if p["player_id"] == "HOM-two")
    assert mate["minutes_share_after"] > 0.30          # absorbs lost minutes
    assert flow["home_delta_points"] < 0               # team expected pts fall
    traj = {pt["point"]: pt for pt in flow["win_prob_trajectory"]}
    assert set(traj) == {"Q1", "half", "Q3", "final"}
    # home star OUT -> home win prob lower injured vs healthy at every point
    for pt in traj.values():
        assert pt["home_win_prob_injured"] < pt["home_win_prob_healthy"]
        assert pt["injury_swing"] > 0


def test_subset_parlay_priced_jointly_with_naive_beside_it():
    sim = _sim()
    sub = sim["parlay_subset"]
    assert sub is not None and sub["legs"] == 2
    expected_naive = sim["props"]["HOM-star"]["prob"] * sim["props"]["AWY-two"]["prob"]
    assert abs(sub["naive_prob"] - round(expected_naive, 6)) < 1e-6
    assert 0.0 <= sub["measured_prob"] <= 1.0
    # shared pace factor -> joint differs from naive (positive correlation here)
    assert sub["measured_prob"] != sub["naive_prob"]


def test_oos_evaluation_uses_blended_not_final_prob(tmp_path):
    """Circularity fix: model prob for the market-anchor weights must be
    simulations.blended_home_win (pre-market), never signals.model_prob
    (already market-blended). A signal row with a decoy prob must not leak in."""
    from savehumanity.pipeline import _oos_evaluation
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,"
                 "away_score,home_score,verified) VALUES('G1','NBA','2026-12-25','AWY','HOM',"
                 "'final',100,110,1)")
    conn.execute("INSERT INTO simulations(game_id,ts,blended_home_win,market_home_win,final_home_win) "
                 "VALUES('G1',0,0.90,0.50,0.70)")
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,model_prob,market_prob,decision) "
                 "VALUES(0,'G1','T1','S',0.70,0.50,'REJECT')")
    conn.commit()
    ev = _oos_evaluation(conn, Config())
    assert ev["n"] == 1
    import math
    # home won (y=1): logloss at p=0.90 (blended) is -ln(0.9), not -ln(0.70) (final)
    assert abs(ev["model_logloss"] - (-math.log(0.90))) < 1e-9


def test_resolution_sweep_stores_yes_no_and_skips_unsettled(tmp_path):
    markets = {
        "KXTEST-1": {"ticker": "KXTEST-1", "series_ticker": "KXTEST", "result": "yes",
                     "settlement_ts": "2026-12-25T20:00:00Z", "close_time": "2026-12-25T19:00:00Z",
                     "title": "Will it happen"},
        "KXTEST-2": {"ticker": "KXTEST-2", "series_ticker": "KXTEST", "result": "no",
                     "title": "Will it not"},
        "KXTEST-3": {"ticker": "KXTEST-3", "series_ticker": "KXTEST", "title": "Still open"},
    }
    client = KalshiClient(transport=MockKalshiTransport(markets=markets))
    conn = connect(tmp_path / "t.db")
    summary = {"errors": []}
    n = ingest_resolutions(conn, client, Config(), summary)
    assert n == 2
    rows = {r["ticker"]: r["result"] for r in conn.execute("SELECT * FROM market_resolutions")}
    assert rows == {"KXTEST-1": "yes", "KXTEST-2": "no"}
    # provisional -> final update overwrites rather than duplicating
    markets["KXTEST-3"]["result"] = "yes"
    assert ingest_resolutions(conn, client, Config(), summary) == 3
    assert conn.execute("SELECT COUNT(*) FROM market_resolutions").fetchone()[0] == 3


def test_category_from_api_payload_and_token_heuristics():
    cfg = Config()
    r = row_from_market({"ticker": "X1", "category": "Culture", "series_ticker": "KXZZZ"}, cfg)
    assert r["category"] == "Culture"                      # API value preferred
    assert categorize_series("KXBTC-25DEC31", cfg) == "Crypto"
    assert categorize_series("KXPERP-BTC", cfg) == "Perps (crypto/finance)"
    assert categorize_series("KXGOLD-26", cfg) == "Commodities"
    assert categorize_series("KXMENTION-X", cfg) == "Mentions"
    assert categorize_series("KXNBAGAME-26", cfg) == "NBA"


def test_trade_report_shows_settlement_stamp(tmp_path):
    from savehumanity.reports import _trade_report
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO trades(id,signal_id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "status,outcome,pnl_usd,settled_at,entry_reason) "
                 "VALUES(1,1,'T1','yes',10,0.50,0.5,'S','settled','win',5.0,1766704800,'gates 9/10')")
    conn.commit()
    text = _trade_report(conn, Config())
    assert "Settled (UTC stamp)" in text
    assert "2025-12-" in text  # 1766704800 = 2025-12-25 approx; stamp renders, not raw epoch


def test_parlay_report_prints_measured_and_naive_from_ledger(tmp_path):
    from savehumanity.ledger import append_entry
    from savehumanity.reports import _parlay_report
    conn = connect(tmp_path / "t.db")
    append_entry(conn, "parlay_candidate",
                 {"game_id": "G9", "legs": [{"player": "P One", "line": 24.5}],
                  "measured_prob": 0.61, "naive_prob": 0.58,
                  "rho_note": "joint prob from shared pace-factor simulation"})
    conn.commit()
    text = _parlay_report(conn, Config())
    assert "Measured joint P (rho-priced)" in text
    assert "0.61" in text and "0.58" in text
