"""DEFECT #314 regression: the configured MC count must always clear SAMPLE_MC.

Background
----------
Gate SAMPLE_MC (``savehumanity/validation.py``) passes only when BOTH

    n_sims >= Config.min_simulations   (10,000)
    mc_stderr <= Config.max_mc_stderr  (0.005)

The scheduled canonical and live workflows exported ``SH_N_SIMULATIONS=6000``
while the offline backtests ran 20,000. Every live signal therefore lost a gate
point for no model reason: the live policy silently became ">= 8 of 9" instead
of ">= 8 of 10", and gate-count ablations mixed incompatible sample sizes
(0/50 SAMPLE_MC pass at n=6000 vs 193/193 at n=20000 in the stored DB).

6,000 also breaches the stderr term on its own, because
``sqrt(p(1-p)/6000) > 0.005`` for every ``0.184 < p < 0.816`` -- i.e. for most
real games. These tests pin both the static workflow invariant and the
fail-closed config guard so the defect cannot come back through either door.
"""
from __future__ import annotations

import math
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity.config import Config                      # noqa: E402
from savehumanity.validation import evaluate_market_gates   # noqa: E402

WORKFLOWS = ROOT / ".github" / "workflows"


# ---------------------------------------------------------------------------
# 1. Static invariant: no workflow may configure a sub-floor simulation count
# ---------------------------------------------------------------------------
# Every way a workflow can hand a sim count to the pipeline. Kept as explicit
# patterns rather than one loose regex so a new workflow that reintroduces a
# hardcoded 6000 is caught by name.
SIM_COUNT_PATTERNS = (
    re.compile(r"SH_N_SIMULATIONS\s*:\s*[\"']?(\d+)[\"']?"),
    re.compile(r"--n-sims\s+(\d+)"),
    re.compile(r"--sims\s+(\d+)"),
    re.compile(r"SIMS\s*=\s*\"?\$\{SIMS:-(\d+)\}\"?"),
)


def _workflow_sim_counts() -> list[tuple[str, str, int]]:
    """(path, matched source line, count) for every sim count in workflows."""
    found = []
    for path in sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:                                   # pragma: no cover
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if line.lstrip().startswith("#"):
                continue                                  # commented-out config
            for pattern in SIM_COUNT_PATTERNS:
                for m in pattern.finditer(line):
                    found.append((f"{path.name}:{line_no}", line.strip(), int(m.group(1))))
    return found


def test_workflows_declare_at_least_one_sim_count():
    """Guard the guard: the patterns must actually match the real workflows."""
    assert _workflow_sim_counts(), "no sim counts found -- pattern drift, re-check SIM_COUNT_PATTERNS"


@pytest.mark.parametrize("label,line,count", _workflow_sim_counts())
def test_every_workflow_sim_count_meets_the_gate_floor(label, line, count):
    floor = Config().min_simulations
    assert count >= floor, (
        f"{label} configures {count} simulations, below the SAMPLE_MC floor of "
        f"{floor}; gate SAMPLE_MC could never pass. Source line: {line!r}"
    )


# ---------------------------------------------------------------------------
# 2. Config must be fail-closed on a sub-floor override
# ---------------------------------------------------------------------------
def test_config_default_is_self_consistent():
    cfg = Config()
    assert cfg.n_simulations >= cfg.min_simulations
    cfg.assert_sims_meet_gate_floor()          # must not raise


def test_from_env_accepts_the_default_and_above(monkeypatch):
    monkeypatch.setenv("SH_N_SIMULATIONS", "20000")
    assert Config.from_env().n_simulations == 20000


def test_from_env_rejects_a_sub_floor_count(monkeypatch):
    """The exact value that broke every live cycle (6000 < 10,000)."""
    monkeypatch.setenv("SH_N_SIMULATIONS", "6000")
    with pytest.raises(ValueError) as exc:
        Config.from_env()
    msg = str(exc.value)
    assert "6000" in msg and "SAMPLE_MC" in msg and "10000" in msg
    # The message must tell the operator what to do, not just what broke.
    assert "SH_N_SIMULATIONS" in msg


def test_from_env_rejects_boundary_and_garbage(monkeypatch):
    monkeypatch.setenv("SH_N_SIMULATIONS", "9999")     # one below the floor
    with pytest.raises(ValueError):
        Config.from_env()
    monkeypatch.setenv("SH_N_SIMULATIONS", "0")
    with pytest.raises(ValueError):
        Config.from_env()


def test_guard_is_only_reached_through_from_env():
    """Direct construction stays usable for fast offline/replay experiments.

    Tests and replay harnesses pass ``n_sims`` straight to the simulator or the
    gate evaluator; the guard must not make those impossible.
    """
    cfg = Config(n_simulations=500)
    assert cfg.n_simulations == 500
    with pytest.raises(ValueError):
        cfg.assert_sims_meet_gate_floor()


# ---------------------------------------------------------------------------
# 3. The gate itself: 6,000 fails, 20,000 passes, across the probability range
# ---------------------------------------------------------------------------
def _sample_mc(n_sims: int, p: float) -> bool:
    """Evaluate SAMPLE_MC for a game with blended win probability ``p``."""
    cfg = Config(n_simulations=n_sims)
    stderr = math.sqrt(max(p * (1.0 - p), 0.0) / n_sims) if n_sims else 1.0
    gates = evaluate_market_gates(
        cfg=cfg, market_age_hours=0.5, ratings_age_hours=0.5,
        provenance_ok=True, provenance_reasons=[],
        edge_prob=0.05, ev_usd=0.05, disagreement=0.01,
        n_sims=n_sims, mc_stderr=stderr,
        spreads_usd=[0.02], open_interests=[500],
        event_integrity=(True, "ok"),
        exposure_after_fraction=0.05, units_planned=1.0, units_used_today=0,
        duplicate_open_order=False, entry_price_usd=0.50,
    )
    sample = [g for g in gates if g["gate_name"] == "SAMPLE_MC"]
    assert len(sample) == 1, f"expected exactly one SAMPLE_MC gate, got {len(sample)}"
    return bool(sample[0]["passed"])


def test_subfloor_count_fails_sample_mc_even_when_stderr_would_pass():
    """A near-certain game has tiny stderr, so only the n_sims term bites.

    This is the purest form of the defect: at n=6000 the stderr check passes
    comfortably yet SAMPLE_MC still fails, purely on the count.
    """
    p = 0.99
    assert math.sqrt(p * (1 - p) / 6000) <= Config().max_mc_stderr   # stderr OK
    assert not _sample_mc(6000, p)                                   # ...but gate fails


def test_subfloor_count_also_breaches_the_stderr_term_in_the_body():
    """For most real games 6,000 fails on BOTH terms, not just the count."""
    p = 0.5
    assert math.sqrt(p * (1 - p) / 6000) > Config().max_mc_stderr
    assert not _sample_mc(6000, p)


@pytest.mark.parametrize("p", [0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95])
def test_canonical_count_passes_sample_mc_across_the_probability_range(p):
    assert _sample_mc(Config().n_simulations, p)


def test_stderr_boundary_matches_the_documented_6000_limit():
    """Pin the defect report's own arithmetic: p <= 0.184 or p >= 0.816."""
    def se(n, p):
        return math.sqrt(p * (1 - p) / n)

    assert se(6000, 0.10) <= 0.005
    assert se(6000, 0.50) > 0.005
    # Solve p(1-p) = 0.005^2 * 6000 exactly and check the documented bound.
    c = 0.005 ** 2 * 6000
    lo = (1 - math.sqrt(1 - 4 * c)) / 2
    assert lo == pytest.approx(0.184, abs=0.002)
    assert se(6000, lo) == pytest.approx(0.005, abs=1e-6)


# ---------------------------------------------------------------------------
# 4. Runtime cost: raising the count must not threaten the 25-minute timeout
# ---------------------------------------------------------------------------
def test_canonical_sim_count_is_affordable():
    """20,000 sims must stay in the noise of a network-bound cycle.

    The defect was never about cost -- it was about a floor. This test keeps it
    that way: if the simulator ever regresses to something that makes the
    correct count unaffordable, that is a real regression worth seeing.
    """
    import time

    from savehumanity.simulation import simulate_game

    rest = {"back_to_back": False, "days_rest": 2}
    home = [{"player_id": "h1", "name": "H", "team": "H",
             "points_per_game": 22.0, "usage_rate": 0.28, "minutes_per_game": 34.0}]
    away = [{"player_id": "a1", "name": "A", "team": "A",
             "points_per_game": 20.0, "usage_rate": 0.26, "minutes_per_game": 33.0}]

    def timed(n):
        t0 = time.perf_counter()
        simulate_game(league="NBA", home_players=home, away_players=away,
                      home_base_ppg=112.0, away_base_ppg=110.0, exp_margin_a=2.0,
                      injuries={}, home_rest=rest, away_rest=rest,
                      n_sims=n, seed=1)
        return time.perf_counter() - t0

    t20k = timed(Config().n_simulations)
    # Measured ~0.07s on the dev machine; 5s is a generous ceiling that still
    # leaves the whole 25-minute workflow timeout untouched even at 100 games.
    assert t20k < 5.0, f"20,000 sims took {t20k:.2f}s -- re-check before keeping this count"


def test_raising_the_count_does_not_change_the_model():
    """The fix must be a sample-size fix only: same seed -> same estimate.

    If the extra simulations moved the blended probability materially, then the
    live signals and the backtest signals would not be comparable and raising
    the count would be a strategy change rather than a bug fix.
    """
    from savehumanity.simulation import simulate_game

    rest = {"back_to_back": False, "days_rest": 2}
    home = [{"player_id": "h1", "name": "H", "team": "H",
             "points_per_game": 22.0, "usage_rate": 0.28, "minutes_per_game": 34.0}]
    away = [{"player_id": "a1", "name": "A", "team": "A",
             "points_per_game": 20.0, "usage_rate": 0.26, "minutes_per_game": 33.0}]

    def prob(n):
        return simulate_game(league="NBA", home_players=home, away_players=away,
                             home_base_ppg=112.0, away_base_ppg=110.0, exp_margin_a=2.0,
                             injuries={}, home_rest=rest, away_rest=rest,
                             n_sims=n, seed=20261225)["estimator_b_home_win"]

    p6k, p20k = prob(6000), prob(20000)
    # estimator_b_home_win = 0.5 * analytic + 0.5 * simulated, and only the
    # simulated half moves with n_sims, so the bound below is conservative.
    assert abs(p6k - p20k) <= 2 * math.sqrt(0.25 / 6000)   # within 2 MC stderr
    assert math.sqrt(p20k * (1 - p20k) / 20000) <= Config().max_mc_stderr
