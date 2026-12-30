"""Priority 4 (session arena/d141beb3): simulation reproducibility.

The same inputs and seed must give bit-identical output in SEPARATE Python
processes. Python randomizes str hashing per process, so any set/dict-order
dependence in the RNG path shows up only across processes; these tests run
the simulator under different PYTHONHASHSEED values and compare the JSON.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

_SCRIPT = r"""
import json, sys
from savehumanity.simulation import simulate_game
home = [{"player_id": f"H{i}", "name": f"H{i}", "team": "HOM", "season_ppg": 10.0 + i,
         "minutes_share": 0.16} for i in range(6)]
away = [{"player_id": f"A{i}", "name": f"A{i}", "team": "AWY", "season_ppg": 9.0 + i,
         "minutes_share": 0.16} for i in range(6)]
out = simulate_game(league="NBA", home_players=home, away_players=away, home_base_ppg=112.0,
                    away_base_ppg=108.0, exp_margin_a=2.5, injuries={}, home_rest={}, away_rest={},
                    n_sims=4000, seed=20261225,
                    prop_lines=[{"player_id": "H0", "line": 10.5, "side": "over"}])
print(json.dumps(out, sort_keys=True, default=str))
"""


def _run(hashseed: str) -> str:
    env = dict(os.environ, PYTHONHASHSEED=hashseed, PYTHONPATH=str(ROOT))
    res = subprocess.run([sys.executable, "-c", _SCRIPT], cwd=str(ROOT), env=env,
                         capture_output=True, text=True, timeout=300)
    assert res.returncode == 0, res.stderr[-2000:]
    return res.stdout.strip()


@pytest.mark.parametrize("hashseed", ["1", "424242"])
def test_same_inputs_and_seed_give_identical_output_across_processes(hashseed):
    baseline = _run("0")
    assert _run(hashseed) == baseline, "simulation depends on per-process hash order"


def test_output_is_valid_probability_and_stable_within_process():
    a, b = json.loads(_run("7")), json.loads(_run("7"))
    assert a == b
    wins = {k: v for k, v in a.items() if k.endswith("_home_win")}
    assert {"estimator_b_sim_home_win", "estimator_a_home_win"} <= set(wins)
    assert all(0.0 <= float(v) <= 1.0 for v in wins.values()), wins
