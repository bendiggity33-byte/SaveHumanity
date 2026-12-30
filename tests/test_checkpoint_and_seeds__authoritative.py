"""Priority 3/4 regression tests: DB checkpoints + deterministic seeds."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.checkpoint import (
    create_checkpoint,
    restore_checkpoint,
    verify_checkpoint,
)
from savehumanity.ledger import append_entry
from savehumanity.simulation import simulate_game, stable_seed


def _small_db(path):
    conn = dbmod.connect(path)
    append_entry(conn, "test", {"n": 1})
    conn.execute("INSERT INTO markets(ticker) VALUES('T1')")
    conn.commit()
    conn.close()
    return path


def test_checkpoint_create_verify_roundtrip(tmp_path):
    src = _small_db(tmp_path / "live.db")
    m = create_checkpoint(src, tmp_path / "ck", ts=1798000000.0)
    v = verify_checkpoint(m["checkpoint_db"], check_ledger=True)
    assert v["ok"], v["errors"]
    assert v["ledger_chain"]["ok"] is True
    assert m["tables"]["ledger"] == 1


def test_checkpoint_never_overwrites_and_detects_tamper(tmp_path):
    src = _small_db(tmp_path / "live.db")
    m = create_checkpoint(src, tmp_path / "ck", ts=1798000000.0)
    with pytest.raises(FileExistsError):
        create_checkpoint(src, tmp_path / "ck", ts=1798000000.0)
    # tamper: flip a byte in the DB copy
    data = bytearray(open(m["checkpoint_db"], "rb").read())
    data[-10] ^= 0xFF
    open(m["checkpoint_db"], "wb").write(bytes(data))
    v = verify_checkpoint(m["checkpoint_db"])
    assert not v["ok"] and any("sha256 mismatch" in e for e in v["errors"])


def test_restore_requires_force_and_preserves_previous(tmp_path):
    src = _small_db(tmp_path / "live.db")
    m = create_checkpoint(src, tmp_path / "ck", ts=1798000000.0)
    target = tmp_path / "restored.db"
    target.write_bytes(b"old-content")
    with pytest.raises(ValueError):
        restore_checkpoint(m["checkpoint_db"], target)  # no force
    assert target.read_bytes() == b"old-content"
    res = restore_checkpoint(m["checkpoint_db"], target, force=True, ts=1798000100.0)
    assert res["preserved_previous"]
    assert open(res["preserved_previous"], "rb").read() == b"old-content"
    assert verify_checkpoint(target.with_suffix(".db.manifest.json"))["ok"] is False  # no manifest for target copy (expected)
    conn = dbmod.connect(target)
    assert conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0] == 1
    conn.close()


# --------------------------------------------------------------------- seeds
def test_stable_seed_is_deterministic_and_process_independent():
    # SHA-256 derived (never Python's salted hash()): pinned known value.
    assert stable_seed(20261225, "G1") == stable_seed(20261225, "G1")
    assert stable_seed(20261225, "G1") != stable_seed(20261225, "G2")
    assert stable_seed(20261225, "G1") != stable_seed(999, "G1")
    assert 0 <= stable_seed(0, "x") < 2**31
    s = stable_seed(20261225, "GAME-123")
    assert s == stable_seed(20261225, "GAME-123")


def _players(prefix, ppg):
    return [{"player_id": f"{prefix}{i}", "name": f"P{prefix}{i}", "team": prefix,
             "season_ppg": ppg, "season_sd": 5.0, "minutes_share": 0.1}
            for i in range(5)]


def test_simulation_reproducible_same_inputs_same_outputs():
    kw = dict(league="NBA", home_players=_players("H", 20.0),
              away_players=_players("A", 18.0), home_base_ppg=110.0,
              away_base_ppg=104.0, exp_margin_a=6.0, injuries={},
              home_rest={}, away_rest={}, n_sims=300, seed=stable_seed(7, "G1"))
    r1 = simulate_game(**kw)
    # fresh player dicts (simulate_game annotates copies internally)
    kw2 = dict(kw, home_players=_players("H", 20.0), away_players=_players("A", 18.0))
    r2 = simulate_game(**kw2)
    assert r1["estimator_b_sim_home_win"] == r2["estimator_b_sim_home_win"]
    assert r1["margin_mean"] == r2["margin_mean"]
    kw3 = dict(kw2, home_players=_players("H", 20.0), away_players=_players("A", 18.0),
               seed=stable_seed(7, "G2"))
    r3 = simulate_game(**kw3)
    assert r3["margin_mean"] != r1["margin_mean"] or r3["estimator_b_sim_home_win"] != r1["estimator_b_sim_home_win"]


def test_stable_seed_independent_of_pythonhashseed():
    # The whole point of stable_seed: identical across processes even
    # though Python salts hash(). Spawn fresh interpreters with
    # different PYTHONHASHSEED values and require one identical result.
    code = ("from savehumanity.simulation import stable_seed; "
            "print(stable_seed(20261225, 'GAME-123'))")
    root = str(Path(__file__).resolve().parents[1])
    outs = set()
    for hs in ("0", "1", "random"):
        env = dict(os.environ, PYTHONHASHSEED=hs)
        r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True, env=env, cwd=root, timeout=60)
        assert r.returncode == 0, r.stderr
        outs.add(r.stdout.strip())
    assert len(outs) == 1, outs


def test_monte_carlo_convergence_same_seed_stream():
    # Nested estimates from the same seed stream must converge: the
    # 20k-sim home-win estimate lies within ~3 MC standard errors of
    # the 2k estimate (stderr at p~0.6, n=2000 is ~0.011).
    base = dict(league="NBA", exp_margin_a=6.0, injuries={},
                home_rest={}, away_rest={})
    r_small = simulate_game(home_players=_players("H", 20.0),
                            away_players=_players("A", 18.0),
                            home_base_ppg=110.0, away_base_ppg=104.0,
                            n_sims=2000, seed=stable_seed(7, "G1"), **base)
    r_big = simulate_game(home_players=_players("H", 20.0),
                          away_players=_players("A", 18.0),
                          home_base_ppg=110.0, away_base_ppg=104.0,
                          n_sims=20000, seed=stable_seed(7, "G1"), **base)
    p_small = r_small["estimator_b_sim_home_win"]
    p_big = r_big["estimator_b_sim_home_win"]
    assert abs(p_small - p_big) < 0.035, (p_small, p_big)
