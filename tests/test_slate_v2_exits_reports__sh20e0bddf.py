"""Session sh20e0bddf regressions: market-slate v2 independence + sigma fix,
exit penny/unfilled guards, report provenance/realized accounting,
dashboard sparkline, collector retry, weather actuals.

Evidence base (data/savehumanity.db @ 2026-12-26): 12 SH-STRAT-005 BET
signals, 11 of them failed AGREEMENT because v1 estimator B was the market
quote; trade 1 exited $0.02->$0.01 (-$1.25) while EV_now was +$0.250;
trade 2's SELL drew HTTP 403 against a still-resting order.
"""
import sqlite3
import time
import urllib.error

import pytest

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.strategies import (STRATEGY_ID_MARKET_SLATE,
                                    STRATEGY_ID_MARKET_SLATE_V2,
                                    default_strategies)


def _ratings(team, wins, gp, pf, pa):
    return {"team": team, "wins": wins, "games_played": gp,
            "points_for": pf, "points_against": pa}


# ---------------------------------------------------------------- sigma fix
def test_slate_margin_sigma_is_margin_sd_not_sd_sqrt2():
    from savehumanity.market_slate import simulate_margin_mc
    from savehumanity.estimators import MARGIN_SD
    home = _ratings("H", 60, 82, 9657, 8988)   # ~+8.2/game
    away = _ratings("A", 45, 82, 9502, 9517)   # ~-0.2/game
    sim = simulate_margin_mc(home, away, "NBA", n_sims=20000, seed=7)
    assert sim["sigma_margin"] == pytest.approx(MARGIN_SD["NBA"], abs=1e-9)
    # closed form must match the MC share (same sigma), within MC noise
    assert abs(sim["p_home_model"] - sim["p_home_closed_form"]) < 0.02
    # sharper than the old sd*sqrt(2) squash (which gave ~0.57 here)
    assert sim["p_home_model"] > 0.58


# ------------------------------------------------------- estimator B v2
def test_estimator_b_uses_wins_not_market():
    from savehumanity.market_slate import estimator_b_winpct
    home = _ratings("H", 60, 82, 9657, 8988)
    away = _ratings("A", 45, 82, 9502, 9517)
    b = estimator_b_winpct(home, away, exp_margin=4.2, league="NBA")
    assert b["method"] == "winpct_logistic_shrunk"
    # shrunk win% H=(60+2)/86=.721 A=(45+2)/86=.547 -> pB=.587
    assert b["p_team"] == pytest.approx(0.5 + 0.5 * (62 / 86 - 47 / 86), abs=1e-9)
    # symmetric swap
    b2 = estimator_b_winpct(away, home, exp_margin=-4.2, league="NBA")
    assert b2["p_team"] == pytest.approx(1 - b["p_team"], abs=1e-9)
    # missing record -> labelled fallback, never silent
    b3 = estimator_b_winpct({"team": "X"}, away, exp_margin=4.2, league="NBA")
    assert b3["method"] == "fat_tail_margin_fallback"


def test_v2_disagreement_is_model_uncertainty_not_edge():
    """On the ten traded 2026-12-26 matchups |pA-pB| was 0.004-0.052."""
    from savehumanity.market_slate import simulate_margin_mc, estimator_b_winpct
    cases = [(_ratings("BOS", 56, 82, 9418, 8787), _ratings("CLE", 50, 82, 9400, 9300)),
             (_ratings("OKC", 68, 82, 9800, 8800), _ratings("MIN", 49, 82, 9200, 9100))]
    for home, away in cases:
        sim = simulate_margin_mc(home, away, "NBA", n_sims=20000, seed=3)
        b = estimator_b_winpct(home, away, sim["expected_home_margin"], "NBA")
        d = abs(sim["p_home_model"] - b["p_team"])
        assert d <= 0.15  # AGREEMENT gate threshold: sane, not edge-driven


def test_v2_preregistered_and_v1_unchanged():
    # Merge reconciliation (sh20e0bddf × main SH-STRAT-006): STRATEGY_ID_MARKET_SLATE
    # now names 006 (frozen-not-emitting); v1 is STRATEGY_ID_SLATE_V1.
    from savehumanity.strategies import STRATEGY_ID_SLATE_V1
    specs = {s["strategy_id"]: s for s in default_strategies(Config())}
    assert STRATEGY_ID_SLATE_V1 in specs              # v1 frozen history kept
    assert STRATEGY_ID_MARKET_SLATE in specs          # 006 frozen-not-emitting
    assert STRATEGY_ID_MARKET_SLATE_V2 in specs
    assert specs[STRATEGY_ID_MARKET_SLATE_V2]["supersedes"] == STRATEGY_ID_SLATE_V1
    btxt = specs[STRATEGY_ID_MARKET_SLATE_V2]["signal"]
    assert "win-rate logistic" in btxt and "NOT an" in btxt
    etxt = specs[STRATEGY_ID_MARKET_SLATE_V2]["exits"]
    assert "penny-noise guard" in etxt and "Resting/unfilled" in etxt
    # 006 protections carried into the emitting 005-v2 spec at reconciliation
    assert "decided_market" in specs[STRATEGY_ID_MARKET_SLATE_V2]
    assert specs[STRATEGY_ID_MARKET_SLATE]["emitting"] is False


def test_freeze_all_accepts_v2_without_touching_v1(tmp_path):
    from savehumanity.strategies import freeze_all
    conn = connect(tmp_path / "t.db")
    out = freeze_all(conn, Config())
    ids = {o["strategy_id"] for o in out}
    assert STRATEGY_ID_MARKET_SLATE_V2 in ids and STRATEGY_ID_MARKET_SLATE in ids
    conn.close()


# ------------------------------------------------------------- exit guards
def test_penny_hard_stop_requires_absolute_adverse_move():
    from savehumanity.exits import evaluate_exit
    cfg = Config()
    # trade-1 replay: $0.02 -> $0.01 must NOT hard-stop (adverse $0.01 < $0.05)
    d = evaluate_exit(entry_price=0.02, current_price=0.01, model_prob_now=0.26, cfg=cfg)
    assert d["action"] == "HOLD" and "penny guard" in d["reason"]
    # a genuine halving with >= $0.05 adverse still hard-stops
    d2 = evaluate_exit(entry_price=0.40, current_price=0.20, model_prob_now=0.5, cfg=cfg)
    assert d2["action"] == "EXIT" and d2["rule"] == "HARD_STOP"
    # $0.10 -> $0.05: exactly 50% and exactly $0.05 adverse -> EXIT
    d3 = evaluate_exit(entry_price=0.10, current_price=0.05, model_prob_now=0.5, cfg=cfg)
    assert d3["action"] == "EXIT" and d3["rule"] == "HARD_STOP"
    # thesis invalidation still fires on penny contracts when EV collapses
    d4 = evaluate_exit(entry_price=0.02, current_price=0.01, model_prob_now=0.005, cfg=cfg)
    assert d4["action"] == "EXIT" and d4["rule"] == "THESIS_INVALIDATED"


def _seed_open_trade(conn, status="resting", price=0.39):
    conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,category,league,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"coid-{status}-{price}", "KXTEST-GAME-TEAM", "yes", 6, price, 0.25,
         STRATEGY_ID_MARKET_SLATE_V2, "NBA", "NBA", status, "test", time.time(),
         "order-123", "kalshi_demo"))
    conn.commit()


def test_resting_order_is_never_blindly_sold(tmp_path):
    from savehumanity.exits import apply_exit, evaluate_exit
    conn = connect(tmp_path / "t.db")
    _seed_open_trade(conn, status="resting", price=0.39)
    trade = conn.execute("SELECT * FROM trades").fetchone()

    class FakeClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"
        def place_order(self, **kw):
            raise AssertionError("SELL must not be attempted on a resting order")

    dec = evaluate_exit(entry_price=0.39, current_price=0.10, model_prob_now=0.5, cfg=Config())
    assert dec["action"] == "EXIT"
    out = apply_exit(conn, trade, dec, current_held_price=0.10, client=FakeClient(), mode="live")
    assert out["action"] == "EXIT_DEFERRED_UNFILLED"
    still = conn.execute("SELECT status FROM trades WHERE id=?", (trade["id"],)).fetchone()
    assert still[0] == "resting"  # left open for fill/settlement, not force-closed
    conn.close()


def test_order_status_refresh_promotes_executed(tmp_path):
    from savehumanity.exits import refresh_open_order_statuses
    conn = connect(tmp_path / "t.db")
    _seed_open_trade(conn, status="resting")

    class FakeClient:
        def get_orders(self, status="resting"):
            return {"orders": [{"order_id": "order-123", "status": "executed"}]}

    changed = refresh_open_order_statuses(conn, client=FakeClient(), mode="live")
    assert len(changed) == 1 and changed[0]["to"] == "executed"
    assert conn.execute("SELECT status FROM trades").fetchone()[0] == "executed"
    conn.close()


# ------------------------------------------------------------ report fixes
def _report_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO games(game_id,league,date,home_team,away_team,status,source,verified) "
                 "VALUES('G-SEED','NBA','2026-12-26','H','A','scheduled','SEED_SYNTHETIC',0)")
    conn.execute("INSERT INTO games(game_id,league,date,home_team,away_team,status,source,verified) "
                 "VALUES('MK-EVT','NBA','2026-12-26','H','A','scheduled','kalshi_demo_event_ticker',0)")
    # Settled row stores LEGACY GROSS pnl consistent with price/contracts:
    # (1-0.25)*10 = 7.50 — report layer restates it net of the taker fee.
    for tid, status, pnl, outcome in [(1, "closed", -1.25, None), (2, "settled", 7.50, "win")]:
        conn.execute(
            "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
            "strategy_id,category,league,status,entry_reason,placed_at,pnl_usd,outcome,source) "
            "VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"c{tid}", f"T{tid}", "yes", 10, 0.25, 0.25, STRATEGY_ID_MARKET_SLATE_V2,
             "NBA", "NBA", status, "r", time.time(), pnl, outcome, "kalshi_demo"))
    conn.commit()
    return conn


def test_report_header_mixed_provenance_not_synthetic(tmp_path):
    from savehumanity.reports import _header, _trade_stats, _category_ranking
    conn = _report_db(tmp_path)
    h = _header("T", conn)
    assert "MIXED" in h and "kalshi_demo`-sourced" in h
    assert "**DATA PROVENANCE: SYNTHETIC SEED**" not in h
    st = _trade_stats(conn)
    assert st["settled"] == 1 and st["exited"] == 1
    # NET (arena/0b42067a): settled 7.50-0.1313 fee + closed -1.25-0.1313 entry fee
    assert st["realized_pnl"] == pytest.approx(5.9874)
    rk = _category_ranking(conn)
    assert rk[0]["n"] == 2 and rk[0]["wins"] == 1 and rk[0]["exited"] == 1
    assert rk[0]["win_rate"] == pytest.approx(1.0)  # settled-only denominator
    conn.close()


def test_dashboard_sparkline_and_realized_summary(tmp_path):
    from savehumanity.dashboard import generate_dashboard, _sparkline_svg
    conn = _report_db(tmp_path)
    for i, p in enumerate([0.30, 0.35, 0.25, 0.40]):
        conn.execute("INSERT INTO price_ticks(ticker,ts,yes_mid,last_price,source) VALUES(?,?,?,?,?)",
                     ("T2", time.time() + i, p, p, "kalshi_demo"))
    conn.commit()
    svg = _sparkline_svg(conn, "T2")
    assert svg.startswith("<svg") and "polyline" in svg
    assert _sparkline_svg(conn, "NOPE") == "—"
    out = generate_dashboard(conn, Config(), tmp_path / "docs")
    html = (tmp_path / "docs" / "trades.html").read_text()
    assert "<svg" in html and "Realized (settled+exited): $5.99" in html  # NET of fees (arena/0b42067a)
    conn.close()


# -------------------------------------------------------- collectors retry
def test_fetch_retries_transient_but_not_4xx(monkeypatch):
    import savehumanity.collectors as C
    calls = {"n": 0}

    def flaky(req, timeout=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("timed out")
        class R:
            status = 200
            def read(self): return b'{"ok": true}'
            def __enter__(self): return self
            def __exit__(self, *a): return False
        return R()

    monkeypatch.setattr("time.sleep", lambda *_: None)
    monkeypatch.setattr(C.urllib.request, "urlopen", flaky)
    body, prov = C._fetch("https://example.test/x", attempts=3)
    assert body == b'{"ok": true}' and prov["attempts"] == 3 and prov["error"] is None

    def fourxx(req, timeout=None):
        calls["n"] += 1
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)

    monkeypatch.setattr(C.urllib.request, "urlopen", fourxx)
    body, prov = C._fetch("https://example.test/y", attempts=3)
    assert body is None and prov["attempts"] == 1  # 4xx: no pointless retry


# ------------------------------------------------------------------ weather
def test_weather_actual_resolution(tmp_path):
    from savehumanity.weather import record_actual, record_revision, evaluate_actual, event_study_all
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO weather_events(ticker,station,event_date,threshold_value,threshold_unit,source) "
                 "VALUES('KX-T','KDEN','2026-12-26',32,'F','nws')")
    record_revision(conn, "KX-T", 30.0, "nws")
    assert evaluate_actual(conn, "KX-T") is None  # no actual yet: never guesses
    record_actual(conn, "KX-T", 35.0, "nws:KDEN")
    ev = evaluate_actual(conn, "KX-T")
    assert ev["outcome_yes"] is True and ev["actual_value"] == 35.0 and ev["last_forecast"] == 30.0
    studies = event_study_all(conn)
    assert studies and studies[0]["ticker"] == "KX-T"
    conn.close()


# ------------------------------------------------------- tick compaction
def test_record_tick_dedupe_and_compaction(tmp_path):
    from savehumanity.price_tracker import record_tick, compact_duplicate_ticks
    conn = connect(tmp_path / "t.db")
    t0 = time.time()
    r1 = record_tick(conn, "TK", yes_bid=0.40, yes_ask=0.44, last_price=0.42, ts=t0)
    r2 = record_tick(conn, "TK", yes_bid=0.40, yes_ask=0.44, last_price=0.42, ts=t0 + 60)
    r3 = record_tick(conn, "TK", yes_bid=0.41, yes_ask=0.45, last_price=0.43, ts=t0 + 120)
    assert not r1.get("deduped") and r2.get("deduped") is True and not r3.get("deduped")
    conn.execute("INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,last_price,source) VALUES('TK',?,?,?,?,'x')",
                 (t0 + 180, 0.41, 0.45, 0.43))
    conn.commit()
    deleted = compact_duplicate_ticks(conn)
    assert deleted == 1  # the raw-inserted duplicate of r3
    assert conn.execute("SELECT COUNT(*) FROM price_ticks WHERE ticker='TK'").fetchone()[0] == 2
    conn.close()


def test_prune_old_ticks_keeps_newest_per_ticker(tmp_path):
    from savehumanity.price_tracker import prune_old_ticks
    conn = connect(tmp_path / "t.db")
    now = time.time()
    for i in range(5):  # all older than cutoff; keep newest 2
        conn.execute("INSERT INTO price_ticks(ticker,ts,yes_mid,source) VALUES('TK',?,?,?)",
                     (now - 40 * 86400 + i * 60, 0.5, "x"))
    conn.execute("INSERT INTO price_ticks(ticker,ts,yes_mid,source) VALUES('TK',?,?,?)", (now - 10, 0.6, "x"))
    conn.commit()
    deleted = prune_old_ticks(conn, max_age_hours=24 * 30, keep_per_ticker=2, now=now)
    assert deleted == 4  # 5 old - newest-old kept within top-2, plus young kept
    assert conn.execute("SELECT COUNT(*) FROM price_ticks WHERE ticker='TK'").fetchone()[0] == 2
    conn.close()
