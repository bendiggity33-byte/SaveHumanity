"""Validation gates: the decision engine that authorises a position.

Every strategy must declare a *list of gates*. A gate is a named, pure predicate
over an :class:`Opportunity`. ``GateResult`` records pass/fail plus the measured
value so the reasoning is auditable in the report.

Rules enforced by :func:`evaluate`:

* a strategy places a trade only when at least ``pass_fraction`` of its gates
  pass (default 0.75) and **no hard gate** fails;
* ``MIN_GATES`` gates are required to even be considered (we aim for 10);
* hard gates (``hard=True``) are vetoes - they can never be outvoted;
* every evaluation is logged, including rejected opportunities, so the report
  can show *why* a position was skipped.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Iterable

MIN_GATES = 10          # project requirement: up to ten gates per event
PASS_FRACTION = 0.75    # user brief: allow up to 75% of gates passed to place a trade
HARD_VETO = True


@dataclass
class Opportunity:
    """A candidate position, populated by the strategy/estimator layer."""

    event_ticker: str
    market_ticker: str
    event_title: str = ""
    market_title: str = ""
    market_category: str = ""
    side: str = "YES"               # YES or NO
    prob_yes: float = 0.5            # model probability
    price_yes: float = 0.5           # current market price (0-1)
    units: float = 1.0               # standardised bet size in units
    cost_usd: float = 1.0            # USD at risk for a 1-unit bet
    edge: float = 0.0
    estimator_disagreement: float = 0.0
    stats: dict = field(default_factory=dict)
    notes: dict = field(default_factory=dict)

    @property
    def prob_taken(self) -> float:
        return self.prob_yes if self.side == "YES" else 1.0 - self.prob_yes

    @property
    def market_taken(self) -> float:
        return self.price_yes if self.side == "YES" else 1.0 - self.price_yes

    @property
    def expected_value(self) -> float:
        """EV per 1 unit staked at ``units``."""
        p = self.prob_taken
        c = self.market_taken
        if c <= 0:
            return 0.0
        return (p * (1.0 - c) - (1.0 - p) * c) * self.units

    @property
    def required_prob(self) -> float:
        c = self.market_taken
        return c / (1.0 - c + c) if c < 1 else 1.0


@dataclass
class GateResult:
    name: str
    passed: bool
    value: float
    threshold: float
    detail: str = ""
    hard: bool = False

    def as_row(self) -> dict:
        return {
            "gate": self.name,
            "passed": self.passed,
            "value": round(self.value, 6),
            "threshold": round(self.threshold, 6),
            "detail": self.detail,
            "hard": self.hard,
        }


Gate = Callable[[Opportunity], tuple[float, float, str]]
"""Returns ``(value, threshold, detail)``; ``passed = value >= threshold``."""


# --------------------------------------------------------------------------
# Gate constructors (pure functions of the Opportunity)
# --------------------------------------------------------------------------
def edge_gate(threshold: float = 0.05) -> Gate:
    def _g(o: Opportunity):
        return o.edge, threshold, f"model edge {o.edge:.4f} vs {threshold}"
    _g.name = "edge"
    return _g


def ev_gate(threshold: float = 0.04) -> Gate:
    def _g(o: Opportunity):
        return o.expected_value, threshold, f"EV/unit {o.expected_value:.4f}"
    _g.name = "ev"
    return _g


def disagreement_gate(max_disagreement: float = 0.20) -> Gate:
    def _g(o: Opportunity):
        return 1.0 - o.estimator_disagreement, 1.0 - max_disagreement, (
            f"estimator agreement {1 - o.estimator_disagreement:.3f}"
        )
    _g.name = "estimator_agreement"
    return _g


def liquidity_gate(max_spread: float = 0.05) -> Gate:
    """Pass only when a two-sided quote exists with spread <= ``max_spread``.

    Value is ``1 - spread`` and the threshold is ``1 - max_spread`` so the gate
    is ``value >= threshold``. A missing bid or ask counts as spread 1.0 (fail).
    """
    def _g(o: Opportunity):
        bid = o.stats.get("best_bid", 0.0)
        ask = o.stats.get("best_ask", 0.0)
        spread = (ask - bid) if (ask and bid) else 1.0
        return 1.0 - min(1.0, spread), 1.0 - max_spread, (
            f"spread {spread:.3f} (max {max_spread}), best bid/ask {bid:.2f}/{ask:.2f}"
        )
    _g.name = "liquidity"
    return _g


def price_gate(min_price: float = 0.10, max_price: float = 0.90) -> Gate:
    def _g(o: Opportunity):
        m = o.market_taken
        in_band = 1.0 if min_price <= m <= max_price else 0.0
        return in_band, 1.0, f"market price {m:.3f} outside {min_price}-{max_price}"
    _g.name = "price_band"
    return _g


def uncertainty_gate(max_sigma: float = 0.18) -> Gate:
    """Probability-scale uncertainty (sd of the win probability), NOT margin points.

    Missing sigma fails (no estimate => no evidence of low uncertainty).
    Value = 1 - sigma/max_sigma (unclamped), threshold 0 => pass iff sigma <= max_sigma.
    """
    def _g(o: Opportunity):
        sigma = o.stats.get("sigma")
        if sigma is None:
            return -1.0, 0.0, "sigma missing (no probability-scale uncertainty)"
        # unclamped: sigma above max gives a negative value, which fails
        return 1.0 - sigma / max_sigma, 0.0, f"prob sd {sigma:.4f} (max {max_sigma})"
    _g.name = "uncertainty"
    return _g


def rest_gate(min_rest: float = 0.5) -> Gate:
    def _g(o: Opportunity):
        rest = o.stats.get("rest_factor")
        if rest is None:
            return 0.0, min_rest, "rest factor missing (no official schedule for this game)"
        return rest, min_rest, f"rest factor {rest:.3f}"
    _g.name = "rest"
    return _g


def home_gate(min_home: float = 0.5) -> Gate:
    def _g(o: Opportunity):
        home = o.stats.get("home_factor")
        if home is None:
            return 0.0, min_home, "home factor missing (no measured home-win rate)"
        return home, min_home, f"home factor {home:.3f}"
    _g.name = "home"
    return _g


def sample_size_gate(min_n: int = 30) -> Gate:
    def _g(o: Opportunity):
        n = o.stats.get("sample_n", 0) or 0
        return min(1.0, n / float(min_n)), 0.5, f"sample n={n}"
    _g.name = "sample_size"
    return _g


def confidence_gate(min_confidence: float = 0.55) -> Gate:
    def _g(o: Opportunity):
        conf = o.stats.get("confidence", 0.0)
        return conf, min_confidence, f"confidence {conf:.3f}"
    _g.name = "confidence"
    return _g


def concentration_gate(max_units: float = 1.0) -> Gate:
    def _g(o: Opportunity):
        return min(1.0, o.units / max_units), 0.5, f"units {o.units}"
    _g.name = "concentration"
    return _g


def zscore_gate(max_abs_z: float = 2.0) -> Gate:
    """Refuse to lean on a team outside the noise band: pass iff |luck z| <= max_abs_z.

    Missing z fails. Value = 1 - |z|/max_abs_z (unclamped), threshold 0.
    """
    def _g(o: Opportunity):
        z = o.stats.get("luck_zscore")
        if z is None:
            return -1.0, 0.0, "luck z missing (no team record for this market)"
        # unclamped: |z| beyond the band gives a negative value, which fails
        return 1.0 - abs(z) / max_abs_z, 0.0, f"luck z {z:.3f} (band +/-{max_abs_z})"
    _g.name = "luck_zscore"
    return _g


def time_value_gate(min_seconds: float = 60.0) -> Gate:
    """Pass iff there is a resolution horizon of at least ``min_seconds``. Missing fails."""
    def _g(o: Opportunity):
        secs = o.stats.get("seconds_to_resolve", None)
        if secs is None:
            return 0.0, 1.0, "resolution horizon missing (no close time)"
        return 1.0 if secs >= min_seconds else 0.0, 1.0, f"{secs:.0f}s to resolve"
    _g.name = "time_value"
    return _g


def correlation_gate(max_abs_rho: float = 0.70) -> Gate:
    def _g(o: Opportunity):
        rho = o.stats.get("rho", 0.0)
        return 1.0 - min(1.0, abs(rho) / max_abs_rho), 0.5, f"rho {rho:.3f}"
    _g.name = "correlation"
    return _g


# --------------------------------------------------------------------------
# Default gate kit - ten gates per event
# --------------------------------------------------------------------------
def default_gate_kit() -> list[tuple[str, Gate, bool]]:
    """Ten named gates for a sports market; the third element is ``hard`` (veto).

    v3 change (2026-12-25): ``confidence`` (duplicates estimator agreement) was
    replaced by ``time_value`` (24/7 horizon), and ``home`` was replaced by
    ``luck_zscore`` (the brief's noise-band refusal). Home advantage now enters
    the model as a measured parameter, not as a gate.
    """
    return [
        ("edge", edge_gate(0.05), True),
        ("ev", ev_gate(0.04), True),
        ("estimator_agreement", disagreement_gate(0.20), True),
        ("liquidity", liquidity_gate(0.05), True),
        ("price_band", price_gate(0.10, 0.90), False),
        ("uncertainty", uncertainty_gate(0.18), False),
        ("rest", rest_gate(0.50), False),
        ("luck_zscore", zscore_gate(2.0), False),
        ("sample_size", sample_size_gate(30), False),
        ("time_value", time_value_gate(60.0), False),
    ]


def evaluate(
    opp: Opportunity,
    gates: list[tuple[str, Gate, bool]] | None = None,
    pass_fraction: float = PASS_FRACTION,
) -> dict:
    """Evaluate every gate and decide whether a position may be taken."""
    kit = gates or default_gate_kit()
    results: list[GateResult] = []
    for name, gate, hard in kit:
        value, threshold, detail = gate(opp)
        results.append(
            GateResult(
                name=name,
                passed=bool(value >= threshold),
                value=float(value),
                threshold=float(threshold),
                detail=detail,
                hard=bool(hard),
            )
        )

    hard_fail = [r.name for r in results if r.hard and not r.passed]
    passed = [r for r in results if r.passed]
    n = len(results)
    ratio = (len(passed) / n) if n else 0.0

    allowed = bool(n >= MIN_GATES) and not hard_fail and ratio >= pass_fraction
    if n < MIN_GATES:
        reason = f"only {n} gates supplied; {MIN_GATES} required"
    elif hard_fail:
        reason = f"hard gate(s) failed: {', '.join(hard_fail)}"
    elif ratio < pass_fraction:
        reason = (
            f"{len(passed)}/{n} gates passed ({ratio:.0%}) < required "
            f"{pass_fraction:.0%}"
        )
    else:
        reason = (
            f"{len(passed)}/{n} gates passed ({ratio:.0%}) >= {pass_fraction:.0%} "
            "and no hard-gate veto"
        )

    decision = {
        "allowed": allowed,
        "gate_results": [r.as_row() for r in results],
        "gates_passed": len(passed),
        "gates_total": n,
        "pass_fraction": ratio,
        "required_fraction": pass_fraction,
        "hard_failures": hard_fail,
        "reason": reason,
        "ev": round(opp.expected_value, 6),
    }
    return decision


def describe_gate_kit(kit) -> list[dict]:
    return [
        {"gate": name, "hard": hard, "description": (fn.__doc__ or name).strip()}
        for name, fn, hard in kit
    ]
