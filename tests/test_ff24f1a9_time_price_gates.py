"""Session arena/ff24f1a9 (Issue #261): time-price + weather + gate ablation.

Synthetic in-memory DB only; never touches data/savehumanity.db.
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sh_ff24f1a9_ff24f1a9.analysis__shff24f1a9 import (  # noqa: E402
    apply_category_backfill, gate_ablation, is_tradable, ols_beta,
    plan_category_backfill, staking_audit, ticker_series_stats,
    weather_revision_study)
from savehumanity.config import Config, categorize_series  # noqa: E402


def _db():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE markets(ticker TEXT, series_ticker TEXT, category TEXT, title TEXT,
                         yes_bid REAL, yes_ask REAL, yes_mid REAL, close_time TEXT, retrieved_at REAL);
    CREATE TABLE price_ticks(ticker TEXT, ts REAL, seconds_to_close REAL,
                             yes_bid REAL, yes_ask REAL, yes_mid REAL);
    CREATE TABLE price_moves(move_usd REAL, news_status TEXT);
    CREATE TABLE weather_events(ticker TEXT, station TEXT, event_date TEXT,
                                threshold_value REAL, threshold_unit TEXT, source TEXT);
    CREATE TABLE weather_revisions(ticker TEXT, ts REAL, forecast_value REAL, source TEXT);
    CREATE TABLE weather_actuals(id INTEGER PRIMARY KEY);
    CREATE TABLE signals(id INTEGER PRIMARY KEY, ticker TEXT, game_id TEXT, strategy_id TEXT,
                         side TEXT, model_prob REAL, price_usd REAL, ev_per_contract REAL,
                         units REAL, decision TEXT);
    CREATE TABLE validation_gates(signal_id INTEGER, gate_name TEXT, passed INTEGER);
    CREATE TABLE trades(id INTEGER PRIMARY KEY, ticker TEXT, side TEXT, price_usd REAL,
                        units REAL, category TEXT, strategy_id TEXT, status TEXT,
                        outcome TEXT, pnl_usd REAL, contracts INTEGER);
    CREATE TABLE settlements(id INTEGER PRIMARY KEY);
    CREATE TABLE player_game_stats(id INTEGER PRIMARY KEY);
    """)
    return c


SPORTS = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
          "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]


def _signal(c, sid, decision, failed=("EDGE_EV",), strat="SH-STRAT-001-fullgame-dual-estimator-v2",
            ticker="T-1", price=0.40, units=0.25):
    c.execute("INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?)",
              (sid, ticker, "G1", strat, "yes", 0.55, price, 0.10, units, decision))
    for g in SPORTS:
        c.execute("INSERT INTO validation_gates VALUES (?,?,?)",
                  (sid, g, 0 if g in failed else 1))


def test_tradable_filter_rejects_placeholders():
    assert is_tradable(0.44, 0.48)
    assert not is_tradable(0.0, 1.0)
    assert not is_tradable(0.01, 1.0)
    assert not is_tradable(0.0, 0.0)
    assert not is_tradable(0.10, 0.90)   # spread too wide
    assert not is_tradable(None, 0.5)


def test_ticker_stats_and_volatility():
    ticks = [{"ts": 1000 + 60 * i, "yes_mid": 0.40 + 0.01 * i,
              "seconds_to_close": 7200 - 60 * i, "tradable": True} for i in range(10)]
    ticks.append({"ts": 999, "yes_mid": 0.5, "seconds_to_close": 7260, "tradable": False})
    s = ticker_series_stats(ticks)
    assert s["n_tradable"] == 10 and abs(s["tradable_share"] - 10 / 11) < 1e-3
    assert abs(s["net_move"] - 0.09) < 1e-9
    assert s["vol_per_sqrt_h"] is not None


def test_ols_beta_exact_line():
    beta, n, r = ols_beta([1, 2, 3, 4], [2, 4, 6, 8])
    assert beta == 2.0 and n == 4 and abs(r - 1.0) < 1e-9
    assert ols_beta([1, 1], [1, 2])[0] is None


def test_gate_ablation_funnel_and_hard_audit():
    c = _db()
    _signal(c, 1, "BET", failed=("EDGE_EV", "AGREEMENT"))          # 8/10 BET ok
    _signal(c, 2, "BET", failed=("PROVENANCE",))                    # HARD violation
    _signal(c, 3, "REJECT", failed=SPORTS[:3])                      # 7/10 reject
    _signal(c, 4, "REJECT", failed=("LIQUIDITY",), ticker="T-2")    # ≥8/10 but rejected downstream
    a = gate_ablation(c)
    assert a["signals_total"] == 4
    assert a["funnel_passed_count"][8] == 1 and a["funnel_passed_count"][7] == 1
    hv = a["hard_gate_violations_among_bets"]
    assert any(v["signal_id"] == 2 and v["hard_gate_failed"] == "provenance" for v in hv)
    near = a["sole_blocker_near_misses"]
    # signal 3 is 7/10: each of its 3 failed gates is a margin blocker
    assert near["would_pass_if_freshness_passed"] == 1
    assert near["ge8_rejected_single_failure_liquidity"] == 1


def test_staking_audit_marks_unsettled_and_caps_contracts():
    c = _db()
    _signal(c, 1, "BET", failed=("EDGE_EV", "AGREEMENT"), price=0.40, units=0.25)
    c.execute("INSERT INTO price_ticks VALUES ('T-1', 2000, 100, 0.44, 0.48, 0.46)")
    c.execute("INSERT INTO price_ticks VALUES ('T-1', 3000, 100, 0.0, 1.0, 0.5)")  # placeholder ignored
    a = staking_audit(c, unit_usd=10.0)
    assert a["settlements_in_db"] == 0 and a["n_bet_signals"] == 1
    row = a["rows"][0]
    assert row["hypothetical_contracts"] == 6          # floor(2.50 / 0.40)
    assert abs(row["mark_pnl_usd_unsettled"] - 6 * (0.46 - 0.40)) < 1e-9


def test_weather_seed_study_beta():
    c = _db()
    c.execute("INSERT INTO weather_events VALUES ('W-1','ST','2026-12-29',60,'F','SEED_SYNTHETIC')")
    for ts, f in [(1000, 58.0), (2000, 59.0), (3000, 61.0), (4000, 64.0)]:  # varied steps (constant step => beta undefined)
        c.execute("INSERT INTO weather_revisions VALUES ('W-1',?,?, 'SEED_SYNTHETIC')", (ts, f))
        c.execute("INSERT INTO price_ticks VALUES ('W-1',?,100,0.40,0.44,0.42)", (ts - 100,))
        c.execute("INSERT INTO price_ticks VALUES ('W-1',?,100,0.40,0.44,?)", (ts + 100, 0.42 + (f - 58) * 0.01))
    w = weather_revision_study(c)
    assert w["n_events"] == 1 and "SEED-ONLY" in w["verdict"]
    s = w["studies"][0]
    assert s["beta_per_unit_for_900s"] is not None and s["beta_per_unit_for_900s"] > 0


def test_category_fourth_wave_title_evidence():
    cfg = Config()
    assert categorize_series("KXUSDSGDAH-26DEC27", cfg) == "Finance (FX)"
    assert categorize_series("KXUSDINRAD-26DEC28", cfg) == "Finance (FX)"
    assert categorize_series("KXTEMPCHIHS-26DEC27", cfg) == "Weather"
    assert categorize_series("KXNORTHSTARSNOW-26DEC", cfg) == "Weather"
    assert categorize_series("KX2SONGMEXICO-26DEC", cfg) == "Culture"
    assert categorize_series("KXTRUEV-26DEC28", cfg) == "Commodities"
    assert categorize_series("KXQUICKSETTLE-X", cfg) == "Other"  # pinned by sh_6cc22927
    assert categorize_series("KXNBAGAME-26DEC28", cfg) == "NBA"  # no regression


def test_category_backfill_is_transactional_and_auditable():
    c = _db()
    c.execute("INSERT INTO markets VALUES ('KXUSDSGDAH-1','KXUSDSGDAH','Other',"
              "'Will USD/SGD be above 1.3008?',0.4,0.44,0.42,'2026-12-29T00:00:00Z',1.0)")
    c.execute("INSERT INTO markets VALUES ('NBA-1','KXNBAGAME','NBA','X wins',0.4,0.44,0.42,"
              "'2026-12-29T00:00:00Z',1.0)")
    plan, _ev = plan_category_backfill(c, Config())
    assert len(plan) == 1 and plan[0]["to"] == "Finance (FX)"
    out = apply_category_backfill(c, Config())
    assert out["updated"] == 1 and out["remaining_other"] == 0
    cat = c.execute("SELECT category FROM markets WHERE ticker='KXUSDSGDAH-1'").fetchone()[0]
    assert cat == "Finance (FX)"
