"""Session sh73ffd36c: backtest tournament correctness tests.

Covers the properties the headline results depend on:
  * NO LEAKAGE: a game's prediction is identical whether or not later
    games exist / change (walk-forward purity).
  * ROI accounting on known bet outcomes (decimal odds, fee formula).
  * Gate logic incl. hard gates and the universal price precondition.
  * Pre-registration: hash stable; changed specs refused.
  * Loaders parse minimal synthetic fixtures (pinnacle CSV shape).
"""
import csv
import json
import math

import pytest

from savehumanity.backtest_tournament import (
    american_to_decimal, base_gates, build_predictions, devig,
    evaluate_specs, preregister, strategy_specs, _metrics,
)


def _synthetic_games(n=240, league="NBA"):
    """Deterministic synthetic season: strong team beats weak most days."""
    teams = [f"Team{i:02d}" for i in range(12)]
    strength = {t: (i - 5.5) * 3.0 for i, t in enumerate(teams)}
    games = []
    for i in range(n):
        home, away = teams[i % 12], teams[(i * 5 + 3) % 12]
        if home == away:
            away = teams[(i + 1) % 12]
        margin = strength[home] - strength[away] + 3.0  # home edge +6
        hs = 110 + round(margin / 2) + (i % 5)
        as_ = 110 - round(margin / 2) + ((i * 2) % 3)
        if hs == as_:
            hs += 1
        games.append({
            "date": f"2025-{(i // 28) + 1:02d}-{(i % 28) + 1:02d}", "league": league,
            "season": "2025-26", "home": home, "away": away,
            "y": 1 if hs > as_ else 0, "home_score": float(hs), "away_score": float(as_),
            "open_dec_home": 1.8, "open_dec_away": 2.1,
            "close_dec_home": 1.75, "close_dec_away": 2.2,
            "open_prob_home": 0.55, "close_prob_home": 0.57,
            "source": "pinnacle_historical_odds",
        })
    return games


def test_walk_forward_no_leakage():
    games = _synthetic_games()
    rows_full = build_predictions(games)["NBA"]["games"]
    # Corrupt every game AFTER the first test game: earlier predictions must not move.
    mutated = [dict(g) for g in games]
    cut = int(len(games) * 0.4)
    for g in mutated[cut + 1:]:
        g["home_score"], g["away_score"] = g["away_score"], g["home_score"]
        g["y"] = 1 - g["y"]
    rows_mut = build_predictions(mutated)["NBA"]["games"]
    assert len(rows_full) == len(rows_mut)
    first_full, first_mut = rows_full[0], rows_mut[0]
    assert first_full["p_blend"] == pytest.approx(first_mut["p_blend"], abs=1e-9)
    assert first_full["p_elo_model"] == pytest.approx(first_mut["p_elo_model"], abs=1e-9)
    assert first_full["exp_margin"] == pytest.approx(first_mut["exp_margin"], abs=1e-9)


def test_predictions_are_probabilities_and_market_uptight():
    rows = build_predictions(_synthetic_games())["NBA"]["games"]
    assert rows
    for r in rows:
        for k in ("p_elo_model", "p_diff_model", "p_blend", "p_margin"):
            assert 0.0 < r[k] < 1.0
    # Strong synthetic teams exist: accuracy should beat coin flip materially.
    acc = sum(1 for r in rows if (r["p_blend"] >= 0.5) == (r["y"] == 1)) / len(rows)
    assert acc > 0.55


def test_roi_accounting_known_bets():
    spec = {"id": "t", "estimator": "blend", "entry": "open",
            "min_edge": 0.0, "gate_threshold": 0.0}
    # 2 wins at dec 2.0 (p=0.5, fee/unit = 0.07*0.5=0.035), 1 loss.
    bets = [("2025-01-01", "NBA", 1.0, 1.0 - 0.035, True),
            ("2025-01-02", "NBA", 1.0, 1.0 - 0.035, True),
            ("2025-01-03", "NBA", -1.0, -1.0 - 0.035, False)]
    m = _metrics(spec, bets, seed=1)
    assert m["n_bets"] == 3
    assert m["win_rate"] == pytest.approx(2 / 3)
    assert m["roi_gross"] == pytest.approx(1 / 3)
    assert m["roi_fee_adj"] == pytest.approx((0.965 + 0.965 - 1.035) / 3)
    assert m["max_dd_units"] < 0  # curve 0.965 -> 1.93 -> 0.895: dd measured from peak


def test_devig_and_american_conversion():
    h, a = devig(0.55, 0.50)
    assert h + a == pytest.approx(1.0) and h > 0.52
    assert american_to_decimal(-200) == pytest.approx(1.5)
    assert american_to_decimal(150) == pytest.approx(2.5)
    assert american_to_decimal(0) is None


def _row(league="NBA", source="pinnacle_historical_odds", p_blend=0.6):
    return {"league": league, "source": source, "p_elo_model": 0.58,
            "p_diff_model": 0.62, "p_blend": p_blend, "luck_z": 0.5,
            "feats": {"home_games": 10, "days_since_home": 2.0, "days_since_away": 3.0,
                      "luck_mean_home": 1.0}}


def test_gates_hard_and_risk_limits():
    g = base_gates(_row(), p_side=0.6, price_side=0.5, market_p_side=0.5,
                   ev_contract=0.05, day_units_so_far=0.0)
    assert g["PROVENANCE"] and g["RISK_LIMITS"] and g["EDGE_EV"] and g["AGREEMENT"]
    # Price outside [0.10, 0.90] fails RISK_LIMITS (hard gate).
    g2 = base_gates(_row(), p_side=0.97, price_side=0.97, market_p_side=0.97,
                    ev_contract=0.0, day_units_so_far=0.0)
    assert not g2["RISK_LIMITS"] and not g2["EDGE_EV"]
    # Model-market gap > 0.20 also fails RISK_LIMITS even at valid price.
    g3 = base_gates(_row(), p_side=0.85, price_side=0.5, market_p_side=0.5,
                    ev_contract=0.3, day_units_so_far=0.0)
    assert not g3["RISK_LIMITS"]
    # Unknown source fails PROVENANCE.
    g4 = base_gates(_row(source="mystery"), 0.6, 0.5, 0.5, 0.05, 0.0)
    assert not g4["PROVENANCE"]
    # Minor league fails LIQUIDITY.
    g5 = base_gates(_row(league="Some Minor League"), 0.6, 0.5, 0.5, 0.05, 0.0)
    assert not g5["LIQUIDITY"]


def test_universal_price_precondition_blocks_extreme_prices():
    rows = build_predictions(_synthetic_games())["NBA"]["games"]
    for r in rows:  # make every model prob extreme vs a 2% price: edge huge
        r["p_blend"] = r["p_elo_model"] = r["p_diff_model"] = 0.99
        r["open_dec_home"], r["open_dec_away"] = 50.0, 1.02  # raw prices 0.02 / 0.98
        r["open_prob_home"] = 0.02
    spec = {"id": "x", "estimator": "blend", "entry": "open",
            "min_edge": 0.0, "gate_threshold": 0.0}
    res = evaluate_specs({"NBA": {"games": rows}}, [spec])
    assert res[0]["n_bets"] == 0  # prices 0.02/0.98 are artifacts: never bet


def test_preregistration_freeze_and_tamper_refusal(tmp_path):
    specs = strategy_specs()
    p = tmp_path / "prereg.json"
    h1 = preregister(specs, p)
    h2 = preregister(specs, p)
    assert h1 == h2 and len(h1) == 64
    data = json.loads(p.read_text())
    assert data["spec_sha256"] == h1 and len(data["specs"]) == len(specs)
    tampered = [dict(s) for s in specs]
    tampered[0]["min_edge"] = 0.99
    with pytest.raises(RuntimeError, match="pre-registration mismatch"):
        preregister(tampered, p)


def test_strategy_specs_cover_gate_grid():
    specs = strategy_specs()
    thrs = sorted({s["gate_threshold"] for s in specs if "baseline" not in s})
    assert thrs == [0.0, 0.6, 0.75, 0.8, 0.9, 1.0]
    ests = {s["estimator"] for s in specs}
    assert {"blend", "elo", "diff", "blend_shrunk_open", "market_open"} <= ests
    assert len(specs) >= 190  # 192 grid + 3 baselines = 195 at freeze time


def test_pinnacle_loader_skips_three_way(tmp_path):
    leagues = tmp_path / "pinnacle_historical_odds" / "leagues"
    leagues.mkdir(parents=True)
    fields = ["match_id", "sport", "league", "season", "date", "start_time_utc",
              "home", "away", "home_score", "away_score", "result", "open_home",
              "open_draw", "open_away", "close_home", "close_draw", "close_away",
              "open_prob_home", "close_prob_home", "close_prob_draw",
              "close_prob_away", "margin_pct", "prob_move_pts", "favorite", "favorite_won"]
    with open(leagues / "nba.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerow({"match_id": "1", "league": "NBA", "season": "2024-25", "date": "2024-10-22",
                    "home": "A", "away": "B", "home_score": 110, "away_score": 100,
                    "result": "home", "open_home": 1.8, "open_away": 2.1,
                    "close_home": 1.7, "close_away": 2.3, "open_prob_home": 0.54,
                    "close_prob_home": 0.57})
        w.writerow({"match_id": "2", "league": "Premier League", "season": "2024-25",
                    "date": "2024-10-22", "home": "C", "away": "D", "home_score": 2,
                    "away_score": 1, "result": "home", "open_home": 2.0, "open_draw": 3.4,
                    "open_away": 3.8, "close_home": 1.9, "close_draw": 3.5, "close_away": 4.0})
    from savehumanity.backtest_tournament import load_pinnacle
    games, cov = load_pinnacle(tmp_path)
    assert cov["skipped_3way"] == 1 and len(games) == 1 and games[0]["y"] == 1
    assert math.isclose(games[0]["close_dec_home"], 1.7)
