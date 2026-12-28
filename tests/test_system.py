import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.simulation import TeamInput, estimate_matchup, gaussian_copula_joint, naive_product, pinned_home_advantage_pts
from savehumanity.strategy import evaluate_gates, gates_allow_trade, stake_units, ev_per_contract, default_strategies
from savehumanity.db import connect
from savehumanity.ledger import seal_pick, verify_chain
from savehumanity.config import Settings
from savehumanity.pipeline import run_cycle, seed_synthetic
import tempfile

def test_pinned_home_advantage():
    assert pinned_home_advantage_pts(0.58, 12) > 0
    assert pinned_home_advantage_pts(0.5, 12) == 0.0

def test_two_estimators_disagreement_headline():
    h = TeamInput("H", 118, 106, 100, 50, 20); a = TeamInput("A", 108, 114, 100, 30, 40)
    e = estimate_matchup(h, a, margin_sd=12, league_home_win_rate=0.58)
    assert 0 < e.p_home_a < 1 and 0 < e.p_home_b < 1
    assert abs(e.disagreement - abs(e.p_home_a - e.p_home_b)) < 1e-9
    assert e.blend_p_home == 0.5*(e.p_home_a+e.p_home_b)

def test_copula_vs_naive():
    ps = [0.6, 0.6, 0.6]
    assert abs(naive_product(ps) - 0.216) < 1e-9
    assert abs(gaussian_copula_joint(ps, 0.0, n=4000) - 0.216) < 0.03
    assert gaussian_copula_joint(ps, 0.5) > naive_product(ps)

def test_staking_cap_one_unit():
    assert stake_units(0.0, 0.20, 0.10) <= 1.0
    assert stake_units(0.0, 0.01, 0.10) == 0.0
    assert ev_per_contract(0.6, 40) == 0.6-0.4

def base_ctx(**kw):
    ctx = {"stats_source_ok":True,"schedule_source_ok":True,"data_age_hours":10,"edge":0.08,"ev_per_unit":0.08,
           "disagreement":0.05,"model_oos_logloss":0.6,"market_oos_logloss":0.62,"luck_z_home":0.5,"luck_z_away":0.1,
           "side_is_home":True,"injury_fresh":True,"injury_known":True,"liquidity_usable":True,"seconds_to_tip":7200,
           "min_seconds_to_tip":300,"demo_only":True,"duplicate":False,"open_units":1,"max_open_units":10,
           "sealed":True,"preregistered_ok":True}
    ctx.update(kw); return ctx

def test_ten_gates_and_75pct():
    g = evaluate_gates(base_ctx()); assert len(g) == 10
    ok, frac, _ = gates_allow_trade(g, 0.75); assert ok and frac == 1.0
    g2 = evaluate_gates(base_ctx(edge=0.0, ev_per_unit=-1, disagreement=0.5))  # 7/10 = 70% < 75%
    ok2, frac2, _ = gates_allow_trade(g2, 0.75); assert not ok2 and abs(frac2-0.7) < 1e-9
    g3 = evaluate_gates(base_ctx(demo_only=False))  # hard gate fails even at 9/10
    ok3, _, _ = gates_allow_trade(g3, 0.75); assert not ok3

def test_preregistration_digest_stable():
    assert default_strategies()[0].digest() == default_strategies()[0].digest()
    assert len(default_strategies()) >= 4

def test_ledger_tamper_evident(tmp_path=None):
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    for i in range(3):
        seal_pick(c, {"event_key":f"E{i}","model_prob":0.5+i*0.1,"sealed_epoch":1000+i,"tip_epoch":2000+i})
    assert verify_chain(c)["ok"]
    c.execute("UPDATE picks SET model_prob=0.99 WHERE pick_id=(SELECT pick_id FROM picks LIMIT 1)"); c.commit()
    # payload unchanged so chain still verifies payload hash; tamper payload directly:
    c.execute("UPDATE picks SET payload='{\"x\":1}' WHERE rowid=1"); c.commit()
    assert not verify_chain(c)["ok"]

def test_end_to_end_synthetic_cycle():
    d = Path(tempfile.mkdtemp())
    s = Settings(db_path=d/"t.sqlite3")
    summ = run_cycle(s, mode="synthetic")
    assert summ["picks"], "expected sealed picks"
    assert summ["ledger_verify"]["ok"]
    assert "backtest_oos" in summ and summ["backtest_oos"]["n"] >= 10
    # every pick sealed before its tip check is internal; gate results recorded
    c = connect(s.db_path)
    assert c.execute("SELECT COUNT(*) n FROM gate_results").fetchone()["n"] >= 10*len(summ["picks"])
    assert c.execute("SELECT COUNT(*) n FROM preregistrations").fetchone()["n"] >= 4

def test_paper_trade_and_settlement_path():
    """Verify execution plumbing: all-pass gates -> PAPER trade (no ticker/keys) -> settle from verified final.
    This proves the path; it does NOT claim a Kalshi demo fill."""
    import time as _t
    from savehumanity.pipeline import _execute, settle_trades, ensure_preregistrations
    from savehumanity.ledger import seal_pick as _seal
    d = Path(tempfile.mkdtemp()); s = Settings(db_path=d/"t.sqlite3")
    c = connect(s.db_path); ensure_preregistrations(c)
    seed_synthetic(c, s.seed)
    g = c.execute("SELECT * FROM games WHERE verified=1 LIMIT 1").fetchone()
    pick = {"league":"NBA","event_key":f"NBA|{g['away_team']}@{g['home_team']}|{g['game_id']}","side":"yes",
            "model_prob":0.7,"market_prob":0.5,"prob_a":0.68,"prob_b":0.72,"disagreement":0.04,"ev":0.2,
            "stake_units":0.5,"strategy_id":"SH-FULLGAME-EDGE","tip_epoch":_t.time()+3600,"surface":"bet",
            "backed_team":g["home_team"]}
    sealed = _seal(c, pick)
    gates = evaluate_gates(base_ctx()); ok, frac, _ = gates_allow_trade(gates, 0.75); assert ok
    tr = _execute(c, None, pick, sealed, s, False, "test entry reasoning")
    assert tr and tr["mode"] == "paper" and tr["contracts"] > 0
    # duplicate execution must be skipped
    tr2 = _execute(c, None, pick, sealed, s, False, "dup")
    assert tr2["status"] == "duplicate-skipped"
    res = settle_trades(c); assert res["settled"] == 1
    srow = c.execute("SELECT won, pnl_dollars FROM settlements").fetchone()
    home_won = g["home_score"] > g["away_score"]
    assert srow["won"] == (1 if home_won else 0)

def test_v2_order_body_conversion():
    from savehumanity.kalshi_client import build_v2_order_body
    b = build_v2_order_body("T1", "yes", 10, 56, "cid1")
    assert b["side"] == "bid" and b["price"] == "0.5600" and b["count"] == "10.00" and b["time_in_force"] and b["client_order_id"] == "cid1"
    n = build_v2_order_body("T1", "no", 10, 40, "cid2")  # buy NO 40c = ask YES @ 0.6000
    assert n["side"] == "ask" and n["price"] == "0.6000"

def test_injury_parser_and_diff():
    from savehumanity.data_feeds import parse_injury_pdf_text, store_injury_batch
    text = "Smith, John, Boston Celtics, Ankle, Out\nDoe, Jane, Miami Heat, Knee, Questionable\n"
    rows = parse_injury_pdf_text(text)
    assert len(rows) == 2 and rows[0]["status"] == "Out"
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    ch1 = store_injury_batch(c, rows, "a.pdf", "sha1", "url")
    rows2 = [dict(rows[0], status="Probable"), rows[1]]
    # second batch must have a distinct fetched_epoch > first for prev-batch diff;
    # store_injury_batch uses time.time() — force separation by direct epoch bump if same second
    import time as _t
    c.execute("UPDATE injuries SET fetched_epoch=fetched_epoch-10"); c.commit()
    ch2 = store_injury_batch(c, rows2, "b.pdf", "sha2", "url")
    assert any(ch["player"] == "Smith" and ch["to"] == "Probable" for ch in ch2)
    assert c.execute("SELECT COUNT(*) n FROM injury_diffs").fetchone()["n"] >= 1

def test_self_review_suggestion():
    from savehumanity.analysis import suggest_improvements
    import time as _t
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    for i in range(12):
        pid = f"p{i}"; won = 1 if i < 6 else 0
        c.execute("INSERT INTO picks(pick_id,sealed_epoch,payload,payload_sha256,prev_hash,chain_hash) VALUES(?,?,?,?,?,?)",
                  (pid, _t.time(), "{}", "h", "p", "c"+str(i)))
        c.execute("INSERT INTO settlements VALUES(?,?,?,?,?,?,?)", (f"t{i}", pid, _t.time(), won, won, 1.0 if won else -1.0, "test"))
        # G02 fails on all winners, never on losers -> false-reject suspect
        c.execute("INSERT INTO gate_results(pick_id,run_id,ts_epoch,gate_id,passed,detail,value) VALUES(?,?,?,?,?,?,?)",
                  (pid, "r", _t.time(), "G02", 1 if not won else 0, "x", 0))
    c.commit()
    out = suggest_improvements(c, min_settled=10)
    assert any(o["gate"] == "G02" for o in out)
    assert c.execute("SELECT COUNT(*) n FROM suggestions WHERE title LIKE '%G02%'").fetchone()["n"] == 1
    assert suggest_improvements(c, min_settled=10)  # idempotent-ish: still reports, no duplicate rows
    assert c.execute("SELECT COUNT(*) n FROM suggestions WHERE title LIKE '%G02%'").fetchone()["n"] == 1

def test_ws_parser():
    from savehumanity.ws_tracker import parse_ticker_message
    t = parse_ticker_message({"msg": {"market_ticker": "KXTEST-1", "yes_price_dollars": "0.5600"}})
    assert t["ticker"] == "KXTEST-1" and abs(t["yes_mid_usd"] - 0.56) < 1e-9
    t2 = parse_ticker_message({"market_ticker": "KXTEST-2", "yes_price": 61})  # legacy cents
    assert abs(t2["yes_mid_usd"] - 0.61) < 1e-9
    assert parse_ticker_message({"type": "subscribed"}) is None

def test_portfolio_sync_stub():
    from savehumanity.pipeline import sync_portfolio
    import time as _t
    class Stub:
        configured = True
        def get_balance(self): return {"balance": 100000}, {"error": None}
        def get_positions(self): return {"positions": []}, {"error": None}
        def list_fills(self): return {"fills": [{}, {}]}, {"error": None}
        def list_orders(self): return {"orders": []}, {"error": None}
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    res = sync_portfolio(c, Stub())
    assert res["ok"] and res["balance_cents"] == 100000 and res["n_fills"] == 2
    assert c.execute("SELECT COUNT(*) n FROM portfolio_snapshots").fetchone()["n"] == 1

def test_exit_review_flags_edge_gone():
    from savehumanity.pipeline import review_exits
    from savehumanity.ledger import seal_pick as _seal
    import time as _t
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    base = {"event_key": "NBA|A@H|g1", "side": "yes", "strategy_id": "S", "surface": "bet", "tip_epoch": _t.time()+9999}
    s1 = _seal(c, {**base, "model_prob": 0.7, "market_prob": 0.5, "sealed_epoch": 1000})
    c.execute("INSERT INTO trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              ("tr1", s1["pick_id"], 1001, "EV", "yes", 10, 50, 0.5, "paper", "", "coid1", "entry", "", "paper", "{}"))
    c.commit()
    _seal(c, {**base, "model_prob": 0.4, "market_prob": 0.6, "sealed_epoch": 2000})
    flagged = review_exits(c)
    assert len(flagged) == 1 and "EXIT REVIEW" in flagged[0]["note"]

def test_walkforward_no_leakage():
    from savehumanity.analysis import walkforward_oos
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    seed_synthetic(c, 20261225)  # 60 verified synthetic finals, chronological
    wf = walkforward_oos(c, "NBA")
    assert wf["source"] == "walkforward-prior-games-only"
    assert wf["n_scored"] >= 10
    for k in ("ll_a", "ll_b", "ll_blend", "brier_blend"):
        assert wf[k] is not None and 0 < wf[k] < 2
    assert wf["calibration_blend"]  # bins present
    # leakage probe: corrupting a FUTURE game's score must not change earlier predictions.
    wf2 = walkforward_oos(c, "NBA")
    last = c.execute("SELECT game_id FROM games WHERE verified=1 ORDER BY date DESC, game_id DESC LIMIT 1").fetchone()["game_id"]
    c.execute("UPDATE games SET home_score=home_score+50 WHERE game_id=?", (last,)); c.commit()
    wf3 = walkforward_oos(c, "NBA")
    a = [s for s in wf2["scored"]]; b = [s for s in wf3["scored"]]
    # first scored rows (same sample size window) must be identical — future change cannot alter past preds
    assert a[:3] == b[:3]

def test_prop_walkforward_and_gamelog_parser():
    from savehumanity.analysis import prop_walkforward
    from savehumanity.data_feeds import parse_espn_gamelog
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    seed_synthetic(c, 20261225)  # 12 games/player -> 2 scored per player at min_prior=10
    pw = prop_walkforward(c, "NBA")
    assert pw["n_scored"] >= 10 and pw["ll_over_model"] is not None
    fix = {"events": {"1": {"gameDate": "2026-12-01", "competitions": [{"competitors": [
        {"athlete": {"displayName": "Jane Star"}, "statistics": [{"name": "PTS", "value": 24}, {"name": "MIN", "value": 33}, {"name": "REB", "value": 7}, {"name": "AST", "value": 5}]}]}]}}}
    rows = parse_espn_gamelog(fix, "Jane Star", "Boston Celtics")
    assert len(rows) == 1 and rows[0]["pts"] == 24 and rows[0]["reb"] == 7
    assert parse_espn_gamelog({}, "X", "Y") == []

def test_injury_adj_zero_without_data():
    from savehumanity.pipeline import _injury_adj_for_team
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    adj, outs = _injury_adj_for_team(c, "Boston Celtics")
    assert adj == 0.0 and outs == []

def test_time_price_and_exit_body():
    from savehumanity.analysis import lin_slope, autocorr_lag1, time_price_study
    xs = list(range(10)); ys = [0.5 + 0.01*i for i in xs]
    assert abs(lin_slope(xs, ys) - 0.01) < 1e-9 and autocorr_lag1(ys) > 0.9
    from savehumanity.kalshi_client import build_v2_exit_body
    e1 = build_v2_exit_body("T", "yes", 60, 5, "c1")   # exit long YES @60 -> ask 0.6000
    assert e1["side"] == "ask" and e1["price"] == "0.6000" and e1["time_in_force"] == "immediate_or_cancel"
    e2 = build_v2_exit_body("T", "no", 40, 5, "c2")    # exit long NO @40 -> bid YES @0.6000
    assert e2["side"] == "bid" and e2["price"] == "0.6000"

def test_gated_exit_paper_path():
    from savehumanity.pipeline import place_gated_exit
    from savehumanity.config import Settings as _S
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    res = place_gated_exit(c, None, {"trade_id": "x1", "ticker": "TK", "side": "yes", "contracts": 3, "price_cents": 50},
                           base_ctx(), _S(db_path=Path(tempfile.mkdtemp())/"t.sqlite3"))
    assert res["allow"] and res["status"] == "paper-exit-approved-not-sent"
    res2 = place_gated_exit(c, None, {"trade_id": "x1", "ticker": "TK", "side": "yes", "contracts": 3, "price_cents": 50},
                            base_ctx(demo_only=False), _S(db_path=Path(tempfile.mkdtemp())/"t.sqlite3"))
    assert not res2["allow"]  # hard gate blocks exits too

def test_standings_store():
    from savehumanity.data_feeds import store_standings_stats
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    n = store_standings_stats(c, "NFL", [{"team": "Kansas City Chiefs", "wins": 9, "losses": 2, "home_win_rate": 0.6, "points_for": 27.1, "points_against": 20.4}], "espn")
    assert n == 1
    r = c.execute("SELECT off_rtg, def_rtg FROM team_stats WHERE team='Kansas City Chiefs'").fetchone()
    assert abs(r["off_rtg"] - 27.1) < 1e-9

def test_kelly_and_staking_study():
    from savehumanity.strategy import kelly_fraction, kelly_units
    assert kelly_fraction(0.4, 50) == 0.0
    assert abs(kelly_fraction(0.6, 50) - 0.2) < 1e-9
    assert kelly_units(0.99, 5) <= 1.0 and kelly_units(0.4, 50) == 0.0
    from savehumanity.analysis import staking_study
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    seed_synthetic(c, 20261225)
    sk = staking_study(c, "NBA")
    assert "synthetic" in sk["market"]
    for pol in sk["policies"].values():
        if pol.get("n"): assert pol["units_staked"] >= pol["n"]*0.2 - 1e-6
    assert sk["policies"]["flat_1u"].get("n", 0) >= 0  # may be 0 on thin seed; structure must exist

def test_resolved_events():
    from savehumanity.analysis import resolved_events_report
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    seed_synthetic(c, 20261225)
    rr = resolved_events_report(c)
    assert rr["verified_finals"] == 60 and rr["open_games"] == 0

def test_kalshi_fee_formula():
    from savehumanity.strategy import fee_per_contract_usd, ev_per_contract, break_even_prob
    assert abs(fee_per_contract_usd(50) - 0.0175) < 1e-9
    assert abs(fee_per_contract_usd(10) - 0.0063) < 1e-9
    assert abs(fee_per_contract_usd(99) - 0.0007) < 1e-9  # 0.07*0.99*0.01=0.000693 -> ceil centicent 0.0007
    assert abs(fee_per_contract_usd(50, taker=False, multiplier=1.0) - 0.0044) < 1e-9
    assert abs(ev_per_contract(0.6, 40, include_fees=True) - (0.6-0.4-fee_per_contract_usd(40))) < 1e-12
    assert abs(break_even_prob(40, fee_per_contract_usd(40)) - (0.4 + fee_per_contract_usd(40))) < 1e-12
    assert ev_per_contract(0.6, 40) == 0.6-0.4  # fee-free legacy default preserved

def test_parse_market_fields_live_schema():
    from savehumanity.pipeline import parse_market_fields
    # shape verified from main-lineage live sample (2026-12-26): dollar strings, no mid field
    m = {"ticker": "KXTEST", "yes_bid_dollars": "0.5400", "yes_ask_dollars": "0.5600", "last_price_dollars": "0.5500"}
    bid, ask, mid, last = parse_market_fields(m)
    assert bid == 0.54 and ask == 0.56 and abs(mid - 0.55) < 1e-9 and last == 0.55
    m2 = {"ticker": "KXTEST2", "last_price_dollars": "0.4200"}
    assert parse_market_fields(m2)[2] == 0.42

def test_gate_sensitivity_monotonic():
    from savehumanity.analysis import gate_sensitivity
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    seed_synthetic(c, 20261225)
    gs = gate_sensitivity(c, "NBA")
    g = gs["grid"]
    for d in (0.08, 0.12, 0.20):
        ns = [g[f"edge>={e},dis<={d}"]["n"] for e in (0.02, 0.03, 0.05, 0.08)]
        assert ns == sorted(ns, reverse=True)  # tightening edge cannot add signals

def test_market_matcher():
    from savehumanity.matching import match_market
    cands = [
        {"ticker": "KXNBAGAME-26DEC25BOSNYK-BOS", "title": "yes Boston,yes New York", "series_ticker": "KXNBAGAME", "yes_mid": 0.62},
        {"ticker": "KXNBAGAME-26DEC25BOSNYK-NYK", "title": "yes Boston,yes New York", "series_ticker": "KXNBAGAME", "yes_mid": 0.40},
        {"ticker": "KXOTHER-1", "title": "yes Chicago,yes Miami", "series_ticker": "KXOTHER", "yes_mid": 0.5},
    ]
    m = match_market(cands, "NBA", "Boston Celtics", "New York Knicks")
    assert m and m["ticker"].endswith("-BOS") and abs(m["p_home"] - 0.62) < 1e-9
    m2 = match_market(cands[1:], "NBA", "Boston Celtics", "New York Knicks")  # only away leg available
    assert m2 and abs(m2["p_home"] - 0.60) < 1e-9  # 1 - 0.40
    assert match_market(cands, "NBA", "Denver Nuggets", "Phoenix Suns") is None

def test_price_ticks_title_column_migration():
    d = Path(tempfile.mkdtemp())/"old.sqlite3"
    import sqlite3 as _sq
    cc = _sq.connect(str(d)); cc.execute("CREATE TABLE price_ticks(id INTEGER PRIMARY KEY, ticker TEXT)"); cc.commit(); cc.close()
    c = connect(d)
    cols = [r["name"] for r in c.execute("PRAGMA table_info(price_ticks)").fetchall()]
    assert "title" in cols

def test_prop_matcher_and_settlement():
    from savehumanity.matching import match_prop
    cands = [{"ticker": "KXNBAPTS-1", "title": "LeBron James over 25.5 points", "yes_mid": 0.55},
             {"ticker": "KXOTHER-2", "title": "Someone Else points", "yes_mid": 0.5}]
    m = match_prop(cands, "LeBron James")
    assert m and m["ticker"] == "KXNBAPTS-1" and abs(m["yes_mid"] - 0.55) < 1e-9
    assert match_prop(cands, "Absent Player") is None
    # settlement: seal PROP pick, add next-day gamelog, settle
    import time as _t
    from savehumanity.pipeline import settle_trades
    from savehumanity.ledger import seal_pick as _seal
    c = connect(Path(tempfile.mkdtemp())/"t.sqlite3")
    sealed = _seal(c, {"event_key": "PROP|Jane Star|20.5", "side": "yes", "player": "Jane Star", "line": 20.5,
                       "sealed_epoch": _t.time(), "tip_epoch": _t.time()+3600, "strategy_id": "SH-PROP-9OF10", "surface": "bet"})
    c.execute("INSERT INTO trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              ("tprop", sealed["pick_id"], _t.time(), "KXPROP", "yes", 10, 50, 0.5, "paper", "", "coidp", "entry", "", "paper", "{}"))
    import datetime as _dt
    tomorrow = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=1)).date().isoformat()
    c.execute("INSERT INTO player_game_log(league,player,team,game_date,minutes,pts,reb,ast,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?)",
              ("NBA", "Jane Star", "Boston Celtics", tomorrow, 33, 27, 5, 4, "test", _t.time()))
    c.commit()
    res = settle_trades(c)
    assert res["settled"] == 1
    srow = c.execute("SELECT won, pnl_dollars FROM settlements WHERE trade_id='tprop'").fetchone()
    assert srow["won"] == 1 and srow["pnl_dollars"] > 0  # 27 > 20.5 over wins, net of fee

def test_weather_bucket_and_cycle():
    from savehumanity.weather import parse_bucket, bucket_prob
    s1 = parse_bucket("Will the high be 75-79°F?")
    assert s1["kind"] == "range" and abs(bucket_prob(s1, 77.0) - 0.5) < 0.25
    s2 = parse_bucket("80 degrees or higher")
    assert s2["kind"] == "ge" and bucket_prob(s2, 85.0) > 0.9
    s3 = parse_bucket("below 70°F")
    assert s3["kind"] == "lt" and bucket_prob(s3, 60.0) > 0.99
    assert parse_bucket("Will it rain?") is None
    # cycle: forecast 77F + market bucket 75-79 priced 0.20 -> large edge -> sealed pick + gates
    import time as _t
    from savehumanity.pipeline import _weather_cycle, ensure_preregistrations
    from savehumanity.config import Settings as _S
    d = Path(tempfile.mkdtemp()); c = connect(d/"t.sqlite3")
    prereg = ensure_preregistrations(c)
    c.execute("INSERT INTO forecasts(ts_epoch,city,series_ticker,forecast_high_f,source,raw) VALUES(?,?,?,?,?,?)",
              (_t.time(), "New York", "KXHIGHNY", 77.0, "test", "{}"))
    c.execute("INSERT INTO price_ticks(ts_epoch,ticker,series_ticker,category,yes_bid,yes_ask,yes_mid,last_price,source,title) VALUES(?,?,?,?,?,?,?,?,?,?)",
              (_t.time(), "KXHIGHNY-26DEC26-T77", "KXHIGHNY", "Weather", 0.19, 0.21, 0.20, 0.20, "test", "Will the high be 75-79°F?"))
    c.commit()
    out = _weather_cycle(c, _S(db_path=d/"t.sqlite3"), "run-test", None, False, prereg)
    assert out["sealed_picks"], out
    sp = out["sealed_picks"][0]
    assert sp["ticker"] == "KXHIGHNY-26DEC26-T77" and sp["edge"] > 0.04
    assert c.execute("SELECT COUNT(*) n FROM gate_results WHERE pick_id=?", (sp["pick_id"],)).fetchone()["n"] == 10
