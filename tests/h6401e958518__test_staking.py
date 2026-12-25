"""Tests for the 1-unit confidence staking system."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from h3ddd1ed648b__config import KELLY_CAP, MAX_UNITS_PER_EVENT, MIN_REWARD_RISK, UNIT_FRACTION_OF_BANKROLL
from ha7ce56db0e4__staking import confidence_units, kelly_fraction, size_position

KW = dict(bankroll=1000.0, market_price=0.50, disagreement=0.02, expected_value=0.06)


def test_unit_is_one_percent_of_bankroll():
    assert UNIT_FRACTION_OF_BANKROLL == 0.01
    s = size_position(model_prob=0.60, **KW)
    assert s["unit_size"] == 10.0
    assert s["units"] <= MAX_UNITS_PER_EVENT


def test_confidence_tiers():
    assert confidence_units(0.02, 0.06) == 1.0
    assert confidence_units(0.06, 0.03) == 0.5
    assert confidence_units(0.2, 0.0) == 0.25


def test_kelly_is_capped():
    assert kelly_fraction(0.99, 5.0) > KELLY_CAP
    s = size_position(model_prob=0.99, **KW)
    assert s["kelly_capped"] <= KELLY_CAP


def test_reward_risk_reported_and_geometry():
    s = size_position(model_prob=0.60, **KW)
    expected = (1.0 - 0.50) / 0.50
    assert abs(s["reward_risk"] - expected) < 0.08
    assert s["contracts"] >= 1
    assert s["stake_usd"] == round(s["contracts"] * 0.50, 2)


def test_min_reward_risk_constant():
    assert MIN_REWARD_RISK == 1.0
