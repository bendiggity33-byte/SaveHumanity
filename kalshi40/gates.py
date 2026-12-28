"""Validation gates for the Kalshi 4.0 tournament.

Ten named gates, evaluated per candidate trade, each returning a verdict *and
the evidence that produced it*.  A gate never mutates a strategy; it only
answers pass/fail.  The strategy decides how many gates it requires.

Why exactly ten
---------------
Sessions 1.0–3.0 used three different rosters of ten gates and could never
compare them (see `savehumanity/gate_taxonomy.py`).  Kalshi 4.0 keeps the
number ten — because ten is what the existing reports and pre-registrations
are written against — but makes the roster explicit, ordered, and frozen:

====  ==================  ====================================================
#     gate                what it rejects
====  ==================  ====================================================
G01   LIQUIDITY           spreads wider than the fee can absorb
G02   PRICE_BAND          penny contracts (one tick = 50% move) and near-certs
G03   JUMP_SIZE           moves too small to be information
G04   JUMP_Z              moves that are small relative to that market's noise
G05   VOL_FILTER          markets currently exploding in volatility
G06   FLOW_CONFIRM        order flow that contradicts the signal
G07   STALENESS           stale quotes and markets that just appeared
G08   TIME_TO_CLOSE        known close time outside the allowed window
G09   CATEGORY_ALLOW      categories outside the strategy's frozen universe
G10   EXIT_AVAILABLE       candidates whose exit quote is missing/degenerate
====  ==================  ====================================================

G10 is structural (it exists so that "how many gates" includes the data
sufficiency check rather than hiding it), and G09 is a universe control.

Gate **order matters** for the ladder ablation: a strategy requiring k gates
uses G01..Gk in this order.  That ordering is frozen here, not per strategy,
so ablation results are comparable across strategies.
"""
from __future__ import annotations

from dataclasses import dataclass

from .events import Event

#: Canonical gate order. Never reorder — pre-registrations reference indices.
GATE_ORDER: tuple[str, ...] = (
    "LIQUIDITY",
    "PRICE_BAND",
    "JUMP_SIZE",
    "JUMP_Z",
    "VOL_FILTER",
    "FLOW_CONFIRM",
    "STALENESS",
    "TIME_TO_CLOSE",
    "CATEGORY_ALLOW",
    "EXIT_AVAILABLE",
)

GATE_INDEX = {name: i for i, name in enumerate(GATE_ORDER)}

# ---------------------------------------------------------------------------
# Per-family ladders
# ---------------------------------------------------------------------------
# A single global ladder is wrong: JUMP_SIZE/JUMP_Z are meaningless for a
# settlement or extreme-fade strategy, and requiring them forced those
# strategies to zero trades at k>=3 in the first Kalshi 4.0 dry run.  Each
# family therefore declares which gates are *applicable*, always in canonical
# order, and the ladder ablation sweeps k = 0..len(ladder) over that list.
# Strategies inside one family share the ladder, so their ablation curves stay
# directly comparable.
LADDER_JUMP: tuple[str, ...] = (
    "LIQUIDITY", "PRICE_BAND", "JUMP_SIZE", "JUMP_Z", "VOL_FILTER",
    "FLOW_CONFIRM", "STALENESS", "TIME_TO_CLOSE", "CATEGORY_ALLOW", "EXIT_AVAILABLE",
)
LADDER_FLOW: tuple[str, ...] = (
    "LIQUIDITY", "PRICE_BAND", "FLOW_CONFIRM", "VOL_FILTER", "STALENESS",
    "TIME_TO_CLOSE", "CATEGORY_ALLOW", "EXIT_AVAILABLE",
)
LADDER_EXTREME: tuple[str, ...] = (
    "LIQUIDITY", "PRICE_BAND", "VOL_FILTER", "STALENESS", "TIME_TO_CLOSE",
    "CATEGORY_ALLOW", "EXIT_AVAILABLE",
)
LADDER_SETTLE: tuple[str, ...] = (
    "LIQUIDITY", "PRICE_BAND", "STALENESS", "TIME_TO_CLOSE", "CATEGORY_ALLOW",
    "VOL_FILTER", "FLOW_CONFIRM", "EXIT_AVAILABLE",
)

LADDERS = {
    "jump": LADDER_JUMP,
    "flow": LADDER_FLOW,
    "extreme": LADDER_EXTREME,
    "settle": LADDER_SETTLE,
}


def prefix_mask(ladder: tuple[str, ...], required: int) -> int:
    """Bitmask of the first ``required`` gates of ``ladder``."""
    if required <= 0:
        return 0
    mask = 0
    for name in ladder[:required]:
        mask |= 1 << GATE_INDEX[name]
    return mask


def ladder_passes(mask: int, ladder: tuple[str, ...], required: int) -> bool:
    """True when every one of the first ``required`` ladder gates passed."""
    need = prefix_mask(ladder, required)
    return mask & need == need

#: Canonical one-line description per gate (used verbatim in reports).
GATE_DESCRIPTION = {
    "LIQUIDITY": "spread <= max_spread and >= min_prior_quotes of history",
    "PRICE_BAND": "held-side entry price inside [min_price, max_price]",
    "JUMP_SIZE": "|delta| >= min_jump_usd",
    "JUMP_Z": "|delta_z| >= min_delta_z",
    "VOL_FILTER": "prior volatility <= max_vol",
    "FLOW_CONFIRM": "signed trade-flow imbalance agrees with the traded side",
    "STALENESS": "quote age <= max_staleness_s and market age >= min_age_s",
    "TIME_TO_CLOSE": "time to close inside [min_s, max_s] (unknown => configurable)",
    "CATEGORY_ALLOW": "category is inside the strategy's frozen universe",
    "EXIT_AVAILABLE": "a measurable exit quote exists at the strategy horizon",
}


@dataclass(frozen=True, slots=True)
class GateConfig:
    """All gate thresholds in one immutable object (frozen per strategy)."""

    max_spread: float = 0.12
    min_prior_quotes: int = 10
    min_price: float = 0.05
    max_price: float = 0.95
    min_jump_usd: float = 0.05
    min_delta_z: float = 1.0
    max_vol: float = 0.20
    min_abs_flow: float = 0.20
    max_staleness_s: float = 900.0
    min_age_s: float = 600.0
    min_time_to_close_s: float = 0.0
    max_time_to_close_s: float = 1.0e12
    #: When a market carries no close time, TIME_TO_CLOSE cannot be evaluated.
    #: Fail-closed (False) rejects most of the universe for a *metadata* gap;
    #: fail-open (True) enforces the window only where it is knowable.  The
    #: default is fail-open, and the coverage is published in the data audit
    #: so a reader can see how often the gate was actually binding.
    ttc_unknown_passes: bool = True
    allowed_categories: tuple[str, ...] = ()   # empty => all categories

    def as_dict(self) -> dict:
        return {
            "max_spread": self.max_spread,
            "min_prior_quotes": self.min_prior_quotes,
            "min_price": self.min_price,
            "max_price": self.max_price,
            "min_jump_usd": self.min_jump_usd,
            "min_delta_z": self.min_delta_z,
            "max_vol": self.max_vol,
            "min_abs_flow": self.min_abs_flow,
            "max_staleness_s": self.max_staleness_s,
            "min_age_s": self.min_age_s,
            "min_time_to_close_s": self.min_time_to_close_s,
            "max_time_to_close_s": self.max_time_to_close_s,
            "ttc_unknown_passes": self.ttc_unknown_passes,
            "allowed_categories": list(self.allowed_categories),
        }


@dataclass(slots=True)
class GateResult:
    """One gate verdict with the numbers that produced it."""

    gate: str
    passed: bool
    value: str

    def as_dict(self) -> dict:
        return {"gate": self.gate, "passed": self.passed, "value": self.value}


def evaluate_gates(
    event: Event,
    *,
    side: str,
    held_entry_price: float,
    horizon: int,
    cfg: GateConfig,
    flow_side_ok: bool | None = None,
    settle_mode: bool = False,
) -> list[GateResult]:
    """Evaluate all ten gates for one candidate trade.

    ``held_entry_price`` is the price actually paid for the held side, so the
    price band and the exit check are evaluated on the same footing for YES
    and NO trades.
    """
    results: list[GateResult] = []

    # G01 LIQUIDITY
    ok = event.spread <= cfg.max_spread and event.n_prior >= cfg.min_prior_quotes
    results.append(GateResult("LIQUIDITY", ok,
                              f"spread={event.spread:.3f} n_prior={event.n_prior}"))

    # G02 PRICE_BAND (held-side price)
    ok = cfg.min_price <= held_entry_price <= cfg.max_price
    results.append(GateResult("PRICE_BAND", ok, f"held_entry={held_entry_price:.3f}"))

    # G03 JUMP_SIZE
    ok = event.jump_abs >= cfg.min_jump_usd
    results.append(GateResult("JUMP_SIZE", ok, f"|delta|={event.jump_abs:.3f}"))

    # G04 JUMP_Z
    ok = abs(event.delta_z) >= cfg.min_delta_z
    results.append(GateResult("JUMP_Z", ok, f"delta_z={event.delta_z:.2f}"))

    # G05 VOL_FILTER
    ok = event.vol_prior <= cfg.max_vol
    results.append(GateResult("VOL_FILTER", ok, f"vol={event.vol_prior:.3f}"))

    # G06 FLOW_CONFIRM — flow must agree with the side taken.  'yes' side
    # wants net buying; 'no' side wants net selling.
    if flow_side_ok is None:
        if side == "yes":
            flow_side_ok = event.flow_imbalance >= cfg.min_abs_flow
        else:
            flow_side_ok = event.flow_imbalance <= -cfg.min_abs_flow
    results.append(GateResult("FLOW_CONFIRM", bool(flow_side_ok),
                              f"flow={event.flow_imbalance:+.2f} side={side}"))

    # G07 STALENESS
    ok = event.staleness_s <= cfg.max_staleness_s and event.age_s >= cfg.min_age_s
    results.append(GateResult("STALENESS", ok,
                              f"age={event.age_s:.0f}s stale={event.staleness_s:.0f}s"))

    # G08 TIME_TO_CLOSE — unknown close time follows `ttc_unknown_passes`.
    ttc = event.time_to_close_s
    if ttc is None:
        ok = cfg.ttc_unknown_passes
        detail = "ttc=unknown (fail-open)"
    else:
        ok = cfg.min_time_to_close_s <= ttc <= cfg.max_time_to_close_s
        detail = f"ttc={ttc:.0f}s"
    results.append(GateResult("TIME_TO_CLOSE", ok, detail))

    # G09 CATEGORY_ALLOW
    ok = (not cfg.allowed_categories) or event.category in cfg.allowed_categories
    results.append(GateResult("CATEGORY_ALLOW", ok, f"category={event.category}"))

    # G10 EXIT_AVAILABLE — in horizon mode a quote must exist at the exit
    # horizon; in settlement mode a verified settled outcome must exist after
    # the decision time (never before: that would be lookahead).
    if settle_mode:
        ok = event.settle_known()
        detail = f"settle={event.settle_outcome}"
    else:
        exit_q = event.exit_quote(horizon)
        ok = exit_q is not None and exit_q.is_sane() and exit_q.has_liquidity()
        detail = f"horizon={horizon} exit={'yes' if exit_q else 'no'}"
    results.append(GateResult("EXIT_AVAILABLE", bool(ok), detail))
    return results


def evaluate_gate_mask(
    event: Event,
    *,
    side: str,
    held_entry_price: float,
    horizon: int,
    cfg: GateConfig,
    settle_mode: bool = False,
) -> int:
    """Fast path: the same ten verdicts as `evaluate_gates`, as a bitmask.

    Identical decision logic, no object allocation.  The tournament evaluates
    >1M candidates per run, so the fast path is the default and
    `evaluate_gates` is used only where per-gate evidence is published.
    """
    mask = 0
    if event.spread <= cfg.max_spread and event.n_prior >= cfg.min_prior_quotes:
        mask |= 1 << GATE_INDEX["LIQUIDITY"]
    if cfg.min_price <= held_entry_price <= cfg.max_price:
        mask |= 1 << GATE_INDEX["PRICE_BAND"]
    if event.jump_abs >= cfg.min_jump_usd:
        mask |= 1 << GATE_INDEX["JUMP_SIZE"]
    if abs(event.delta_z) >= cfg.min_delta_z:
        mask |= 1 << GATE_INDEX["JUMP_Z"]
    if event.vol_prior <= cfg.max_vol:
        mask |= 1 << GATE_INDEX["VOL_FILTER"]
    flow_ok = (event.flow_imbalance >= cfg.min_abs_flow if side == "yes"
               else event.flow_imbalance <= -cfg.min_abs_flow)
    if flow_ok:
        mask |= 1 << GATE_INDEX["FLOW_CONFIRM"]
    if event.staleness_s <= cfg.max_staleness_s and event.age_s >= cfg.min_age_s:
        mask |= 1 << GATE_INDEX["STALENESS"]
    ttc = event.time_to_close_s
    if ttc is None:
        ttc_ok = cfg.ttc_unknown_passes
    else:
        ttc_ok = cfg.min_time_to_close_s <= ttc <= cfg.max_time_to_close_s
    if ttc_ok:
        mask |= 1 << GATE_INDEX["TIME_TO_CLOSE"]
    if (not cfg.allowed_categories) or event.category in cfg.allowed_categories:
        mask |= 1 << GATE_INDEX["CATEGORY_ALLOW"]
    if settle_mode:
        exit_ok = event.settle_known()
    else:
        exit_q = event.exit_quote(horizon)
        exit_ok = exit_q is not None and exit_q.is_sane() and exit_q.has_liquidity()
    if exit_ok:
        mask |= 1 << GATE_INDEX["EXIT_AVAILABLE"]
    return mask


def gate_mask(results: list[GateResult]) -> int:
    """Bitmask of passed gates, bit i <-> GATE_ORDER[i]."""
    mask = 0
    for r in results:
        if r.passed:
            mask |= 1 << GATE_INDEX[r.gate]
    return mask


def mask_passes(mask: int, required: int) -> bool:
    """True when the first ``required`` gates (canonical order) all passed."""
    if required <= 0:
        return True
    return mask & ((1 << required) - 1) == (1 << required) - 1


def popcount(mask: int) -> int:
    return bin(mask).count("1")


def failed_gates(mask: int) -> list[str]:
    return [name for i, name in enumerate(GATE_ORDER) if not mask & (1 << i)]
