"""Simulation reproducibility (session arena/454d39a0, Priority 4).

Identical inputs must give identical outputs, independent of process state.
Two child interpreters run with DIFFERENT PYTHONHASHSEED values (this catches
set/dict-order nondeterminism that a same-process check cannot). Offline only.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_CHILD = r'''
import hashlib, json, sys
from savehumanity.simulation import simulate_game
def squad(prefix, ppg):
    return [{"player_id": f"{prefix}{i}", "name": f"{prefix} Player {i}", "minutes": 240.0 / 10,
             "ppg": ppg / 10, "team": prefix} for i in range(10)]
seed = int(sys.argv[1])
r = simulate_game(league="NBA", home_players=squad("H", 112), away_players=squad("A", 108),
                  home_base_ppg=112.0, away_base_ppg=108.0, exp_margin_a=4.0, injuries={},
                  home_rest={"days_rest": 2, "back_to_back": False, "three_in_four": False},
                  away_rest={"days_rest": 2, "back_to_back": False, "three_in_four": False},
                  n_sims=3000, seed=seed,
                  prop_lines=[{"player_id": "H0", "line": 28.5, "side": "over"}])
print(json.dumps(r, sort_keys=True, default=str))
'''


def _run(seed: int, hashseed: str) -> str:
    env = dict(os.environ, PYTHONHASHSEED=hashseed, PYTHONPATH=str(ROOT))
    out = subprocess.run([sys.executable, "-c", _CHILD, str(seed)], cwd=str(ROOT), env=env,
                         capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stderr[-2000:]
    return out.stdout.strip()


def test_same_seed_identical_output_across_processes():
    a = _run(7, "1")
    b = _run(7, "987654")
    assert hashlib.sha256(a.encode()).hexdigest() == hashlib.sha256(b.encode()).hexdigest()
    assert json.loads(a)["estimator_b_home_win"] is not None


def test_different_seed_changes_output():
    """Sanity: the seed is actually used (otherwise the check above is vacuous)."""
    assert _run(7, "1") != _run(8, "1")
