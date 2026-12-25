import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from savehumanity.arena_d6aa.config import assert_demo_url, Settings
from savehumanity.arena_d6aa.estimators import units_for_bet, blend_with_market_prior, expected_value
from savehumanity.arena_d6aa.feeds import haversine_miles, parse_injury_lines, diff_injury_reports, compute_rest_travel
from savehumanity.arena_d6aa.gates import evaluate_gates
from savehumanity.arena_d6aa.naming import windows_safe, unique_name, file_uid
from savehumanity.arena_d6aa.parlays import price_parlay, hit_correlation
from savehumanity.arena_d6aa.preregistration import preregister
from savehumanity.arena_d6aa.signing import ed25519_sign, ed25519_verify, ed25519_public_key
from savehumanity.arena_d6aa.simulation import PlayerInput, TeamInput, simulate_matchup
from savehumanity.arena_d6aa.store import Store
from datetime import date
import tempfile


def test_ed25519_rfc8032_vector():
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    pub = ed25519_public_key(seed)
    assert pub.hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    sig = ed25519_sign(seed, b"")
    assert ed25519_verify(pub, b"", sig)
    assert not ed25519_verify(pub, b"tampered", sig)


def test_demo_only_hosts():
    assert assert_demo_url("https://demo-api.kalshi.co").startswith("https://demo-api")
    for bad in ["https://api.elections.kalshi.com/trade-api/v2",
                "https://example.com/trade-api/v2",
                "wss://api.elections.kalshi.com/trade-api/ws/v2"]:
        try:
            assert_demo_url(bad)
            raise AssertionError(f"should reject {bad}")
        except ValueError:
            pass


def test_windows_safe_names():
    assert windows_safe(unique_name("My Report (final).md", "reports/x.md"))
    assert not windows_safe("bad:name?.md")
    assert not windows_safe("CON.txt")
    assert file_uid("a/b.py") != file_uid("a/c.py")
    assert len(unique_name("a" * 200 + ".md", "x.md")) < 120


def test_simulation_sanity_and_disagreement():
    home = TeamInput("H", "NBA", 120, 110, games_played=30, wins=22, losses=8)
    away = TeamInput("A", "NBA", 112, 112, games_played=30, wins=15, losses=15)
    r1 = simulate_matchup(home, away, n_sims=4000, game_id="g1")
    r2 = simulate_matchup(home, away, n_sims=4000, game_id="g1")
    assert r1.home_win_prob == r2.home_win_prob  # seeded reproducibility
    assert r1.home_win_prob > 0.55
    assert r1.disagreement == abs(r1.estimator_a_home_prob - r1.home_win_prob)
    assert r1.hca_margin > 0  # pinned HCA positive for above-50% home win rate
    assert abs(home.luck_z()) < 3


def test_player_prop_9of10():
    p = PlayerInput("P", "T", "NBA", "points",
                    season_values=[30] * 9 + [20] + [28] * 4, career_values=[25] * 10)
    assert p.cleared_9_of_10(24.5)
    assert p.prob_over(24.5) > 0.5


def test_gates_threshold_75pct():
    ev = {
        "sport": "NBA", "inputs_fetched_at_ts": 9999999999,
        "evaluated_at_ts": 9999999999 + 3600,
        "sources": [{"url": "https://official/x", "sha256": "abc", "official": True}],
        "estimator_a": 0.65, "estimator_b": 0.63, "model_prob": 0.64,
        "market_prob": 0.58, "final_prob": 0.61, "price_cents": 58,
        "spread_cents": 2, "has_orderbook": True, "calibrated": False,
        "home": {"games_played": 30, "luck_z": 0.4, "injury_status_list": []},
        "away": {"games_played": 30, "luck_z": -0.3, "injury_status_list": []},
        "rest_and_travel": {"computed_from_schedule": True},
    }
    out = evaluate_gates(ev)
    assert out["total"] == 10
    assert out["passed"] >= 8 and out["allowed"]


def test_units_and_ev():
    assert expected_value(0.6, 50) == 10.0
    s = units_for_bet(prob=0.7, price_cents=50, disagreement=0.02)
    assert 0.25 <= s["units"] <= 3.0
    s2 = units_for_bet(prob=0.4, price_cents=50, disagreement=0.02)
    assert s2["units"] == 0.0  # negative EV


def test_parlay_naive_vs_rho_printed():
    a = PlayerInput("A", "T", "NBA", "points", season_values=[30] * 12, career_values=[28] * 10)
    b = PlayerInput("B", "T", "NBA", "points", season_values=[10] * 12, career_values=[12] * 10)
    out = price_parlay([{"player": a, "line": 24.5, "prob": a.prob_over(24.5)},
                        {"player": b, "line": 5.5, "prob": b.prob_over(5.5)}])
    assert 0 < out["rho_adjusted_prob"] <= 1
    assert out["fair_price_cents_naive"] is not None
    assert out["rho_source"] in ("measured", "assumed-zero (insufficient co-hit history)")


def test_injury_diff_and_travel():
    old = parse_injury_lines("Smith, John - Out\nDoe, Jane - Probable")
    new = parse_injury_lines("Smith, John - Questionable\nDoe, Jane - Probable")
    d = diff_injury_reports(old, new)
    assert any(c["player"] == "smith, john" for c in d["changed"])
    assert 2300 < haversine_miles(40.75, -73.99, 34.04, -118.27) < 2600  # NY->LA ~2,450 mi


def test_store_ledger_tamper_evident_and_idempotency():
    with tempfile.TemporaryDirectory() as td:
        st = Store(Path(td) / "t.db")
        st.ledger_append("pick", "g1", {"prob": 0.6})
        st.ledger_append("pick", "g2", {"prob": 0.55})
        assert st.ledger_verify()["ok"]
        st.conn.execute("UPDATE ledger SET payload_json='{\"prob\": 0.99}' WHERE seq=1")
        st.conn.commit()
        assert not st.ledger_verify()["ok"]


def test_market_prior_calibration_path():
    hist = [{"model_prob": 0.9, "market_prob": 0.6, "outcome": 1}] * 25
    out = blend_with_market_prior(0.7, 0.6, hist)
    assert out["calibrated"] and out["weight_on_model"] > 0.5


def test_preregistration_frozen(tmp_path=None):
    import tempfile as tf
    with tf.TemporaryDirectory() as td:
        a = preregister("STRAT-WX-KXHIGH-001", dest_dir=Path(td))
        b = preregister("STRAT-WX-KXHIGH-001", dest_dir=Path(td))
        assert a["content_sha256"] == b["content_sha256"]


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("ALL TESTS PASSED")
