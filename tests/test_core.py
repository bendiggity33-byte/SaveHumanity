# file-uid: 645f4009c5abaf0d (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Offline deterministic tests. No network, no Kalshi keys, no official data.

Live/Kalshi behaviour is verified against mock transports; official-source
adapters are verified for provenance/validation logic, and live fetching is
exercised in GitHub Actions where egress + secrets exist.
"""
import json
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from savehumanity import backtest as bt
from savehumanity import ed25519_sign, estimators, gates as gates_mod
from savehumanity import ledger as ledger_mod
from savehumanity import parlay as parlay_mod
from savehumanity import preregistration, sizing, sports_data
from savehumanity import tracker as tracker_mod
from savehumanity import weather as weather_mod
from savehumanity.journal import TradeJournal
from savehumanity.kalshi_client import (KalshiDemoClient, KalshiError, KalshiSigner,
                                        deterministic_client_order_id, assert_demo_base)
from savehumanity.simulation import (InjuryImpact, TeamInput, simulate_game,
                                     simulate_player_prop, injury_swing, win_probability_at_point)


# ---------------- Ed25519 / Kalshi signing ----------------
def test_ed25519_rfc8032_vector1():
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    pk = ed25519_sign.public_key_from_seed(seed)
    assert pk.hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    sig = ed25519_sign.sign(seed, b"")
    assert sig.hex() == ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb88215"
                         "90a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    assert ed25519_sign.verify(pk, b"", sig)
    assert not ed25519_sign.verify(pk, b"tampered", sig)


def test_ed25519_pem_seed_extraction():
    pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (Encoding, PrivateFormat, NoEncryption)
    key = Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    pem = key.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()).decode()
    seed = ed25519_sign.seed_from_pem(pem)
    assert seed == bytes(range(32))


def test_kalshi_signature_strips_query():
    seed = bytes(range(32))
    signer = KalshiSigner(key_id="test-key", seed=seed)
    h1 = signer.headers("GET", "/trade-api/v2/portfolio/balance", timestamp_ms="1700000000000")
    h2 = signer.headers("GET", "/trade-api/v2/portfolio/balance?limit=5", timestamp_ms="1700000000000")
    assert h1["KALSHI-ACCESS-SIGNATURE"] == h2["KALSHI-ACCESS-SIGNATURE"]  # query stripped before signing
    assert h1["KALSHI-ACCESS-KEY"] == "test-key"


def test_kalshi_demo_only_guard():
    with pytest.raises(KalshiError):
        assert_demo_base("https://external-api.kalshi.com/trade-api/v2")
    with pytest.raises(KalshiError):
        KalshiDemoClient(signer=None, base_url="https://api.elections.kalshi.com/trade-api/v2")


def test_kalshi_mock_transport_auth_and_order():
    seen = {}

    def transport(method, url, headers, body):
        seen[method] = (url, headers, json.loads(body) if body else None)
        if method == "GET":
            return 200, {"balance": 100000}
        return 200, {"order": {"order_id": "ord-1", "status": "resting"}}

    client = KalshiDemoClient(signer=KalshiSigner("k", bytes(range(32))), transport=transport)
    assert client.auth_check()["balance"] == 100000
    assert "demo.kalshi.co" in seen["GET"][0]
    assert seen["GET"][1]["KALSHI-ACCESS-SIGNATURE"]
    coid = deterministic_client_order_id("decisivehash", "KXTEST", "bid")
    assert coid == deterministic_client_order_id("decisivehash", "KXTEST", "bid")  # deterministic -> idempotent
    resp = client.place_order_v2("KXTEST-26JAN01-T50", True, 0.55, 10, coid)
    assert resp["order"]["order_id"] == "ord-1"
    body = seen["POST"][2]
    assert body["side"] == "bid" and body["price"] == "0.5500" and body["count"] == "10.00"
    assert body["client_order_id"] == coid and body["time_in_force"]


# ---------------- Gates & sizing ----------------
def _ctx(**over):
    base = {"edge": 0.08, "min_edge": 0.04, "disagreement": 0.05, "max_disagreement": 0.12,
            "sample_size": 30, "min_sample": 15, "inputs_fresh": True, "provenance_ok": True,
            "spread_usd": 0.03, "max_spread": 0.06, "volume": 1000, "min_volume": 50,
            "injury_uncertainty": 0.1, "max_injury_uncertainty": 0.35,
            "oos_logloss_strategy": 0.60, "oos_logloss_market": 0.65,
            "luck_z_home": 0.5, "luck_z_away": -0.4, "luck_z_max": 2.0,
            "rest_disadvantage_pts": 0.0, "max_rest_disadvantage": 2.5,
            "exposure_fraction": 0.01, "max_exposure": 0.04,
            "minutes_since_line_move": 120, "stale_minutes": 30,
            "preregistration_ok": True, "duplicate_order": False, "demo_only": True}
    base.update(over)
    return base


def test_gates_all_pass_and_75pct_rule():
    ev = gates_mod.evaluate_gates(_ctx())
    assert ev["gates_passed"] == 10 and ev["decision_allowed"]
    # knock out 2 gates -> 8/10 = 80% still allowed
    ev2 = gates_mod.evaluate_gates(_ctx(edge=0.01, disagreement=0.5))
    assert ev2["gates_passed"] == 8 and ev2["decision_allowed"]
    # knock out 3 -> 7/10 = 70% not allowed
    ev3 = gates_mod.evaluate_gates(_ctx(edge=0.01, disagreement=0.5, sample_size=2))
    assert ev3["gates_passed"] == 7 and not ev3["decision_allowed"]


def test_gates_hard_fail_blocks_even_at_90pct():
    ev = gates_mod.evaluate_gates(_ctx(provenance_ok=False))
    assert ev["gates_passed"] >= 8 and ev["hard_failures"] and not ev["decision_allowed"]


def test_sizing_units_cap_and_zero_edge():
    s = sizing.size_bet(p_model=0.75, price_usd=0.5, bankroll_usd=1000, disagreement=0.02, sample_size=50)
    assert s["units"] == 3.0 and s["unit_usd"] == 10.0 and s["contracts"] > 0
    z = sizing.size_bet(p_model=0.4, price_usd=0.5, bankroll_usd=1000, disagreement=0.02, sample_size=50)
    assert z["units"] == 0.0 and z["contracts"] == 0
    contested = sizing.size_bet(p_model=0.7, price_usd=0.5, bankroll_usd=1000, disagreement=0.3, sample_size=50)
    assert contested["confidence_tier"] == "CONTESTED"
    assert contested["units"] <= s["units"]


# ---------------- Ledger & pre-registration ----------------
def test_ledger_tamper_evident(tmp_path):
    led = ledger_mod.Ledger(tmp_path / "l.jsonl")
    e = led.publish_pick({"a": 1}, tip_iso="2026-12-26T00:00:00Z")
    assert led.verify_pick(e["payload"]["pick_hash"])
    led.settle_pick(e["payload"]["pick_hash"], "YES", "https://example.invalid/final")
    assert led.verify()[0]
    # tamper with history
    lines = (tmp_path / "l.jsonl").read_text().splitlines()
    bad = json.loads(lines[0]); bad["payload"]["pick"] = {"a": 999}
    (tmp_path / "l.jsonl").write_text("\n".join([json.dumps(bad)] + lines[1:]) + "\n")
    ok, msg = led.verify()
    assert not ok and "modified" in msg


def test_preregistration_idempotent_and_immutable(tmp_path):
    strat = {"strategy_id": "S1", "version": 1, "hypothesis": "h", "signal": "s",
             "thresholds": {}, "universe": [], "settlement_rule": "r",
             "validation_gates": [], "sizing_rule": "u"}
    p1 = preregistration.freeze(strat, tmp_path)
    p2 = preregistration.freeze(strat, tmp_path)
    assert p1 == p2 and len(list(tmp_path.glob("*.json"))) == 1
    changed = {**strat, "hypothesis": "different"}
    with pytest.raises(RuntimeError):
        preregistration.freeze(changed, tmp_path)


# ---------------- Estimators & simulation ----------------
def test_estimators_disagreement_headline():
    home = TeamInput("H", 118, 110, pace=100, games_played=30)
    away = TeamInput("A", 116, 112, pace=100, games_played=30)
    cmp_ = estimators.compare(home, away, home_edge_points=2.8, league="NBA")
    assert "headline_disagreement" in cmp_ and "blended_home_wp" in cmp_
    assert cmp_["headline_disagreement"] == abs(cmp_["estimator_A_home_wp"] - cmp_["estimator_B_home_wp"])
    bw = estimators.blend_with_market(0.6, 0.5, logloss_model=0.7, logloss_market=0.5)
    assert bw["weight_on_market"] > 0.5  # market has lower log-loss -> more weight


def test_simulation_reproducible_and_injury_swing():
    home = TeamInput("H", 118, 110, pace=100, games_played=30,
                     injuries=[InjuryImpact("Star", "Available", 0.28, 0.28)])
    away = TeamInput("A", 116, 112, pace=100, games_played=30)
    r1 = simulate_game(home, away, home_edge_points=2.8, seed=42, n_sims=2000)
    r2 = simulate_game(home, away, home_edge_points=2.8, seed=42, n_sims=2000)
    assert r1["home_win_prob"] == r2["home_win_prob"]
    swing = injury_swing(home, away, home_edge_points=2.8, player_team="home", player_name="Star", n_sims=2000)
    assert swing["swing_points_home_wp"] < -0.01  # star out hurts home WP


def test_prop_9of10_and_in_game_wp():
    player = {"name": "P", "season_avg": 25, "season_minutes": 34, "minutes": 34,
              "last10_values": [30, 26, 28, 29, 25, 31, 27, 26, 30, 28]}
    res = simulate_player_prop(player, line=24.5, n_sims=1000)
    assert res["cleared_9_of_last_10"] and res["prob_over"] > 0.55
    assert win_probability_at_point(10, 48, 0.6) > win_probability_at_point(-10, 48, 0.6)
    assert win_probability_at_point(0, 0.5, 0.6) > 0.5


# ---------------- Parlay / backtest / tracker / weather ----------------
def test_parlay_rho_vs_naive():
    legs = [{"player": "A", "line": 20, "prob_over": 0.6, "rho_with_others": 0.5},
            {"player": "B", "line": 10, "prob_over": 0.6, "rho_with_others": 0.5}]
    out = parlay_mod.price_parlay(legs, n_sims=20000)
    assert out["naive_independence_prob"] == pytest.approx(0.36, abs=1e-6)
    assert out["copula_measured_rho_prob"] > out["naive_independence_prob"]  # positive rho lifts joint prob
    assert out["fair_price_usd_naive"] is not None  # price always printed, never withheld


def test_backtest_rest_luck_home_rate():
    rp = bt.rest_profile(["2026-12-21", "2026-12-22", "2026-12-23"], "2026-12-23")
    assert rp["back_to_back"] and rp["three_in_four"]
    games = [{"home": "H", "away": "A", "home_win_prob": 0.5, "home_win": i % 2 == 0} for i in range(20)]
    games += [{"home": "H", "away": "B", "home_win_prob": 0.8, "home_win": True} for _ in range(20)]
    lz = bt.luck_z_scores(games)
    assert lz["H"]["actual_wins"] > lz["H"]["expected_wins"]
    rows = [{"league": "NBA", "home_score": 110, "away_score": 100} for _ in range(60)] + \
           [{"league": "NBA", "home_score": 100, "away_score": 110} for _ in range(40)]
    hr = bt.measured_home_win_rate(rows, "NBA")
    assert hr["home_win_rate"] == 0.6 and hr["implied_home_edge_points"] > 0


def _tick(t, p):
    return {"ticker": "T", "ts_epoch_sec": t, "ts_iso": f"2026-12-25T00:{int(t//60):02d}:00Z", "price_usd": p}


def test_tracker_jump_detection_and_news_links():
    ticks = [_tick(0, 0.50), _tick(60, 0.52), _tick(120, 0.63), _tick(180, 0.62)]  # +0.11 jump
    jumps = tracker_mod.detect_jumps(ticks)
    assert len(jumps) == 1 and jumps[0]["change_usd"] > 0.10
    assert "news.google.com" in jumps[0]["news_links"]["google_news"]
    assert tracker_mod.detect_jumps([_tick(0, 0.5)]) == []


def test_weather_revision_analysis():
    revs = [{"ts_epoch": 100, "forecast_high_F": 50}, {"ts_epoch": 200, "forecast_high_F": 52},
            {"ts_epoch": 300, "forecast_high_F": 56}, {"ts_epoch": 400, "forecast_high_F": 57}]
    ticks = [{"ts_epoch_sec": 150, "price_usd": 0.40}, {"ts_epoch_sec": 250, "price_usd": 0.46},
             {"ts_epoch_sec": 350, "price_usd": 0.58}, {"ts_epoch_sec": 450, "price_usd": 0.61}]
    out = weather_mod.revision_price_analysis(revs, ticks)
    assert out["status"] == "OK" and out["correlation_forecast_change_vs_price_change"] > 0.9
    s = weather_mod.settlement_surprise(56, 53, False, strike_F=55)
    assert s["surprise_flipped_outcome"] is True


# ---------------- Journal & sports data ----------------
def test_journal_duplicate_order_impossible(tmp_path):
    j = TradeJournal(tmp_path / "j.sqlite3")
    assert j.record_order("coid-1", 1, "T", "bid", True, 0.5, 10, "PAPER")
    assert not j.record_order("coid-1", 1, "T", "bid", True, 0.5, 10, "PAPER")  # duplicate refused
    assert j.record_settlement("E1", "YES", "src")
    assert not j.record_settlement("E1", "NO", "src")  # first verified settlement wins
    j.close()


def test_official_final_validation_and_injury_diff():
    good = {"date": "2026-12-25", "home_team": "H", "away_team": "A", "home_score": 110, "away_score": 100,
            "home_quarter_scores": [30, 25, 30, 25], "away_quarter_scores": [25, 25, 25, 25], "status": "FINAL"}
    ok, _ = sports_data.validate_official_final(good)
    assert ok
    bad = {**good, "home_quarter_scores": [30, 25, 30, 20]}
    ok2, problems = sports_data.validate_official_final(bad)
    assert not ok2 and problems
    diff = sports_data.diff_injury_reports({"P": "Questionable"}, {"P": "Out", "Q": "Probable"})
    assert {d["player"] for d in diff} == {"P", "Q"}


# ---------------- Pipeline end-to-end (mock demo execution) ----------------
def test_pipeline_e2e_mock_demo_and_surfaces(tmp_path, monkeypatch):
    from savehumanity import pipeline as pl

    monkeypatch.setattr(pl, "DB_PATH", tmp_path / "j.sqlite3")
    monkeypatch.setattr(pl, "LEDGER_PATH", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(pl, "PREREG_DIR", tmp_path / "prereg")
    monkeypatch.setattr(pl, "SITE_DIR", tmp_path / "site")
    monkeypatch.setattr(pl, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(pl, "ROOT", tmp_path)
    (tmp_path / "docs").mkdir(parents=True, exist_ok=True)

    slate, prov = sports_data.bundled_fixture(pl.FIXTURE)
    prov = {**prov, "source_class": "OFFICIAL"}  # simulate verified official inputs in Actions

    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        if method == "POST":
            return 200, {"order": {"order_id": "mock-1", "status": "resting"}}
        return 200, {"balance": 100000}

    client = KalshiDemoClient(signer=KalshiSigner("k", bytes(range(32))), transport=transport)
    res = pl.run_pipeline(slate=slate, provenance=prov, execute_demo=True, client=client, rebuild=True)
    posts = [c for c in calls if c[0] == "POST"]
    assert posts, "gate-passed trades must reach the (mock) demo exchange"
    j = TradeJournal(tmp_path / "j.sqlite3")
    modes = {r["mode"] for r in j.conn.execute("SELECT mode, COUNT(*) c FROM orders GROUP BY mode")}
    assert "DEMO_API" in modes
    j.close()
    assert (tmp_path / "site" / "index.html").exists()          # projection surface
    assert (tmp_path / "site" / "bet.html").exists()            # bet surface
    assert res["ledger_valid"]
    assert "disagreement" in (tmp_path / "site" / "index.html").read_text().lower()
    # sample provenance => bet surface empty (no live bets claimed on sample data)
    res2 = pl.run_pipeline(slate=slate, provenance=sports_data.bundled_fixture(pl.FIXTURE)[1],
                           execute_demo=True, client=client, rebuild=True)
    assert res2["bets_surface_live"] is False
