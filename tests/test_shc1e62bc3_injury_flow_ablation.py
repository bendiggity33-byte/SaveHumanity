"""Session sh-c1e62bc3: injury-flow simulation + gate ablation.

Deterministic (seeded). Covers the causal contrast (paired sims), the
in-game exit hazard (tail widening, never helps the injured team), the
counterfactual ablation verdicts incl. DESTROYING_EV detection, and the
overfitting guard (no verdict below MIN_N).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sh_c1e62bc3.injury_flow__shc1e62bc3 import simulate_game_flow, player_injury_attribution
from sh_c1e62bc3.gate_ablation__shc1e62bc3 import ablate, counterfactual_pnl


def _roster(team, star_ppg=30.0):
    return [
        {"player_id": f"{team}1", "team": team, "name": f"{team} Star", "season_ppg": star_ppg, "minutes_share": 0.30},
        {"player_id": f"{team}2", "team": team, "name": f"{team} Mid", "season_ppg": 15.0, "minutes_share": 0.25},
        {"player_id": f"{team}3", "team": team, "name": f"{team} Role", "season_ppg": 8.0, "minutes_share": 0.20},
    ]


def test_star_out_costs_points_and_win_prob():
    home, away = _roster("H"), _roster("A")
    res = simulate_game_flow(home, away, {"H1": "OUT"}, 110.0, 110.0, n_sims=2000, seed=7)
    assert res["pregame_points_cost_home"] > 0
    assert res["sim_win_prob_injured"] < res["sim_win_prob_healthy"]
    assert res["win_prob_swing_pp_pregame"] < 0
    # paired cost distribution is centred on the analytic cost, not noise
    assert abs(res["paired_points_cost_distribution"]["mean"] - res["pregame_points_cost_home"]) < 0.6


def test_no_injuries_no_swing_and_deterministic():
    home, away = _roster("H"), _roster("A")
    a = simulate_game_flow(home, away, {}, 110.0, 110.0, n_sims=800, seed=11)
    b = simulate_game_flow(home, away, {}, 110.0, 110.0, n_sims=800, seed=11)
    assert a == b
    assert a["pregame_points_cost_home"] == 0.0
    assert abs(a["win_prob_swing_pp_pregame"]) <= 1.5  # MC noise only
    # flow: equal teams + pinned HCA -> home lead prob starts near 0.5+eps
    # and converges up to the final win prob (not flat)
    traj = a["trajectory_healthy_lead_prob"]
    assert traj[0] < traj[-1] and traj[0] < a["sim_win_prob_healthy"]


def test_in_game_exit_hazard_widens_tail_and_never_helps():
    home, away = _roster("H"), _roster("A")
    base = simulate_game_flow(home, away, {}, 110.0, 110.0, n_sims=2000, seed=3)
    hz = simulate_game_flow(home, away, {}, 110.0, 110.0, n_sims=2000, seed=3,
                            in_game_exit_prob_per_period=0.10)
    assert hz["hazard_points_cost_distribution"]["mean"] > 0
    assert hz["hazard_points_cost_distribution"]["p90"] >= hz["paired_points_cost_distribution"]["p90"]


def test_attribution_ranks_star_first():
    rows = player_injury_attribution(_roster("H"), {"H1": "OUT", "H3": "QUESTIONABLE"})
    assert rows[0]["player"].endswith("Star") and rows[0]["status"] == "OUT"
    assert rows[0]["points_lost_net"] > rows[-1]["points_lost_net"] >= 0


def _rec(decision, gates, won, price=0.50, **kw):
    return {"decision": decision, "gates": gates, "won": won, "price_usd": price, **kw}


def test_counterfactual_pnl_signs_and_unsettled():
    assert counterfactual_pnl(_rec("BET", {}, True, 0.40)) > 0
    assert counterfactual_pnl(_rec("BET", {}, False, 0.40)) < 0
    assert counterfactual_pnl({"decision": "REJECT", "price_usd": 0.5}) is None


def test_ablation_detects_destroying_gate():
    recs = []
    for i in range(60):
        # Gx fails but the bet would have won 80% -> Gx is destroying EV
        recs.append(_rec("REJECT", {"Gx": False, "Gy": True}, won=(i % 5 != 0)))
        recs.append(_rec("BET", {"Gx": True, "Gy": True}, won=(i % 5 == 0)))
    res = ablate(recs)
    gx = next(g for g in res["gates"] if g["gate"] == "Gx")
    assert gx["verdict"] == "DESTROYING_EV"
    assert res["tuning_allowed"] is True


def test_ablation_insufficient_n_guard():
    recs = [_rec("REJECT", {"Gx": False}, won=True) for _ in range(3)]
    res = ablate(recs)
    assert res["gates"][0]["verdict"] == "INSUFFICIENT_N"
    assert res["tuning_allowed"] is False


def test_run_cycle_end_to_end_on_seed_db(tmp_path):
    from sh_c1e62bc3.run_cycle__shc1e62bc3 import _ro_connect, _load_records, _injury_flow_by_game
    db = tmp_path / "c.db"
    from savehumanity.pipeline import run_pipeline
    run_pipeline(mode="seed", db_path=db, artifact_root=tmp_path / "root")
    conn = _ro_connect(db)
    records = _load_records(conn)
    assert records and all(len(r["gates"]) == 10 for r in records)
    flows = _injury_flow_by_game(conn, n_sims=300, hazard=0.02)
    assert flows and all("trajectory_injured_lead_prob" in f for f in flows)
