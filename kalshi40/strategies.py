"""The strategy roster.

Each strategy is a **pure decision rule**: given an event, it returns the side
to buy (``'yes'``/``'no'``) or ``None`` for "no opinion".  Nothing else — the
backtester owns pricing, gating and accounting, so two strategies that say the
same side on the same event must produce the same PnL.

Strategies are grouped into families so the leaderboard can answer
family-level questions ("does order flow beat price momentum at all?") rather
than only ranking individual parameter sets.

A strategy spec is *frozen*: id, version, signal, parameters, horizon, exit
rule, gate thresholds and required gate count are hashed into a
pre-registration before the backtest runs (see `prereg.py`).  Changing any of
them creates a new version, never a silent mutation.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from .events import Event
from .gates import (LADDER_EXTREME, LADDER_FLOW, LADDER_JUMP, LADDER_SETTLE,
                    GateConfig)

#: Exit styles understood by the backtester.
EXIT_HORIZON = "horizon"          # close after exactly `horizon` quote updates
EXIT_SETTLE = "settle"            # hold to verified settlement
EXIT_STAGED = "staged_take"       # take profit at the first horizon that pays


@dataclass(frozen=True, slots=True)
class Strategy:
    """A frozen, hashable trading rule."""

    sid: str
    family: str
    hypothesis: str
    signal: str
    params: tuple = ()            # hashable params for the signal
    horizon: int = 5
    exit_rule: str = EXIT_HORIZON
    take_profit_usd: float = 0.10
    gate_cfg: GateConfig = field(default_factory=GateConfig)
    #: Gates that actually apply to this strategy's family, canonical order.
    ladder: tuple[str, ...] = LADDER_JUMP
    #: How many of the ladder's gates must pass (the k in "k gates").
    gates_required: int = 0
    version: str = "1.1.0"
    description: str = ""
    #: 'taker' crosses the spread (default, conservative).  'maker' posts
    #: passively and is only filled when the tape proves it.
    execution_mode: str = "taker"
    #: 'taker' exits by crossing back (default).  'maker' rests at the far side
    #: and is only credited when a print trades into it.
    exit_mode: str = "taker"

    # ---- identity -------------------------------------------------------
    @property
    def key(self) -> str:
        return f"{self.sid}@{self.version}"

    def as_dict(self) -> dict:
        return {
            "sid": self.sid,
            "version": self.version,
            "family": self.family,
            "hypothesis": self.hypothesis,
            "signal": self.signal,
            "params": list(self.params),
            "horizon": self.horizon,
            "exit_rule": self.exit_rule,
            "take_profit_usd": self.take_profit_usd,
            "gates_required": self.gates_required,
            "ladder": list(self.ladder),
            "gate_cfg": self.gate_cfg.as_dict(),
            "description": self.description,
            "execution_mode": self.execution_mode,
            "exit_mode": self.exit_mode,
        }

    def with_overrides(self, **kwargs) -> "Strategy":
        return replace(self, **kwargs)


# ---------------------------------------------------------------------------
# signal implementations — pure functions of the event
# ---------------------------------------------------------------------------
def _jump_side(event: Event) -> str | None:
    if event.delta_usd > 0:
        return "yes"
    if event.delta_usd < 0:
        return "no"
    return None


def _opposite(side: str | None) -> str | None:
    if side == "yes":
        return "no"
    if side == "no":
        return "yes"
    return None


def signal_side(name: str, params: tuple, event: Event) -> str | None:
    """Dispatch a named signal to a side for one event."""
    if name == "jump_continuation":
        (min_jump,) = params
        return _jump_side(event) if event.jump_abs >= min_jump else None

    if name == "jump_reversion":
        (min_jump,) = params
        return _opposite(_jump_side(event)) if event.jump_abs >= min_jump else None

    if name == "zscore_continuation":
        (min_z,) = params
        if abs(event.delta_z) < min_z:
            return None
        return _jump_side(event)

    if name == "zscore_reversion":
        (min_z,) = params
        if abs(event.delta_z) < min_z:
            return None
        return _opposite(_jump_side(event))

    if name == "flow_follow":
        (min_flow,) = params
        if event.flow_imbalance >= min_flow:
            return "yes"
        if event.flow_imbalance <= -min_flow:
            return "no"
        return None

    if name == "flow_fade":
        (min_flow,) = params
        return _opposite(signal_side("flow_follow", params, event))

    if name == "extreme_fade":
        hi, lo = params
        if event.mid >= hi:
            return "no"
        if event.mid <= lo:
            return "yes"
        return None

    if name == "extreme_trend":
        return _opposite(signal_side("extreme_fade", params, event))

    if name == "favorite_settle":
        lo, hi = params
        return "yes" if lo <= event.mid <= hi else None

    if name == "longshot_settle":
        (lo,) = params
        return "yes" if event.mid <= lo else None

    if name == "underdog_settle":
        (hi,) = params
        return "no" if event.mid <= hi else None

    if name == "always_yes":
        return "yes"

    if name == "always_no":
        return "no"

    if name == "random_side":
        (seed,) = params
        # Deterministic per event: same event always yields the same side, so
        # the null control is reproducible across runs.
        rng = random.Random(f"{seed}:{event.event_id}")
        return "yes" if rng.random() < 0.5 else "no"

    raise ValueError(f"unknown signal {name!r}")


def decide(strategy: Strategy, event: Event) -> str | None:
    return signal_side(strategy.signal, strategy.params, event)


# ---------------------------------------------------------------------------
# shared gate configurations (each strategy keeps its own copy)
# ---------------------------------------------------------------------------
def _gate(**overrides) -> GateConfig:
    return replace(GateConfig(), **overrides)


SPORTS = ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball",
          "NHL", "Baseball", "Intl Basketball", "Intl Hockey", "Soccer", "Tennis")
FAST = ("Crypto", "Weather", "Economics", "Finance", "Commodities", "Elections/Politics",
        "Politics", "Culture", "Mentions", "Tech/Science", "Other")


def build_roster() -> list[Strategy]:
    """The frozen competing roster. Order is presentation-only."""
    roster: list[Strategy] = []

    # --- family: price momentum vs reversion (the mirror-pair audit) -----
    roster.append(Strategy(
        sid="K40-MOM-JUMP-H5", family="momentum",
        hypothesis="A sharp Kalshi price move keeps going in the same direction over the next 5 quotes.",
        signal="jump_continuation", params=(0.05,), horizon=5,
        gate_cfg=_gate(), gates_required=0,
        description="Buy the direction of a >=5c move, exit 5 quote updates later.",
    ))
    roster.append(Strategy(
        sid="K40-REV-JUMP-H5", family="reversion",
        hypothesis="A sharp Kalshi price move over-shoots and partially reverts over the next 5 quotes.",
        signal="jump_reversion", params=(0.05,), horizon=5,
        gate_cfg=_gate(), gates_required=0,
        description="Fade a >=5c move, exit 5 quote updates later (exact mirror of K40-MOM-JUMP-H5).",
    ))
    roster.append(Strategy(
        sid="K40-MOM-JUMP-H20", family="momentum",
        hypothesis="Move continuation persists over a longer window (20 quotes).",
        signal="jump_continuation", params=(0.05,), horizon=20,
        gate_cfg=_gate(), gates_required=0,
        description="Buy the direction of a >=5c move, exit 20 quote updates later.",
    ))
    roster.append(Strategy(
        sid="K40-REV-JUMP-H20", family="reversion",
        hypothesis="Over-shoot correction is larger with more time (20 quotes).",
        signal="jump_reversion", params=(0.05,), horizon=20,
        gate_cfg=_gate(), gates_required=0,
        description="Fade a >=5c move, exit 20 quote updates later (exact mirror of K40-MOM-JUMP-H20).",
    ))

    # --- family: statistical significance of the move --------------------
    roster.append(Strategy(
        sid="K40-MOM-Z2-H5", family="momentum",
        hypothesis="Only moves that are large relative to the market's own noise continue.",
        signal="zscore_continuation", params=(2.0,), horizon=5,
        gate_cfg=_gate(min_delta_z=2.0), gates_required=2,
        description="Momentum restricted to |delta_z| >= 2, gated by liquidity and price band.",
    ))
    roster.append(Strategy(
        sid="K40-REV-Z2-H5", family="reversion",
        hypothesis="Only abnormal (z >= 2) moves revert; noisy small moves do not.",
        signal="zscore_reversion", params=(2.0,), horizon=5,
        gate_cfg=_gate(min_delta_z=2.0), gates_required=2,
        description="Reversion restricted to |delta_z| >= 2, gated by liquidity and price band.",
    ))

    # --- family: order flow ---------------------------------------------
    roster.append(Strategy(
        sid="K40-FLOW-FOLLOW-H5", family="order_flow",
        hypothesis="Aggressive trade flow predicts the next few quote updates better than past price.",
        signal="flow_follow", params=(0.30,), horizon=5,
        gate_cfg=_gate(min_abs_flow=0.30), ladder=LADDER_FLOW, gates_required=1,
        description="Follow signed print imbalance >= 0.30, exit 5 quote updates later.",
    ))
    roster.append(Strategy(
        sid="K40-FLOW-FADE-H5", family="order_flow",
        hypothesis="Aggressive flow is absorbed by resting liquidity and reverses.",
        signal="flow_fade", params=(0.30,), horizon=5,
        gate_cfg=_gate(min_abs_flow=0.30), ladder=LADDER_FLOW, gates_required=1,
        description="Fade signed print imbalance >= 0.30, exit 5 quote updates later.",
    ))
    roster.append(Strategy(
        sid="K40-FLOW-FOLLOW-H20", family="order_flow",
        hypothesis="Flow information decays slowly enough to pay over 20 quotes.",
        signal="flow_follow", params=(0.30,), horizon=20,
        gate_cfg=_gate(min_abs_flow=0.30), ladder=LADDER_FLOW, gates_required=1,
        description="Follow signed print imbalance >= 0.30, exit 20 quote updates later.",
    ))

    # --- family: price extremes ------------------------------------------
    roster.append(Strategy(
        sid="K40-EXTREME-FADE-H20", family="reversion",
        hypothesis="Quotes pinned at >=0.85 or <=0.15 are over-confident and mean-revert.",
        signal="extreme_fade", params=(0.85, 0.15), horizon=20,
        gate_cfg=_gate(min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_EXTREME, gates_required=2,
        description="Sell >=0.85 / buy <=0.15, exit 20 quotes later, liquidity+band gates.",
    ))
    roster.append(Strategy(
        sid="K40-EXTREME-TREND-H20", family="momentum",
        hypothesis="Extreme quotes are informative: the market is right and keeps going.",
        signal="extreme_trend", params=(0.85, 0.15), horizon=20,
        gate_cfg=_gate(min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_EXTREME, gates_required=2,
        description="Buy >=0.85 / sell <=0.15, exit 20 quotes later (mirror of EXTREME-FADE).",
    ))

    # --- family: settlement ----------------------------------------------
    roster.append(Strategy(
        sid="K40-SETTLE-FAV", family="settlement",
        hypothesis="Contracts priced 0.60-0.85 before resolution win more often than the price implies.",
        signal="favorite_settle", params=(0.60, 0.85), horizon=0, exit_rule=EXIT_SETTLE,
        gate_cfg=_gate(min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_SETTLE, gates_required=3,
        description="Buy YES favorites in [0.60,0.85] and hold to verified settlement.",
    ))
    roster.append(Strategy(
        sid="K40-SETTLE-LONGSHOT", family="settlement",
        hypothesis="Longshots priced <=0.10 are systematically over-priced (favourite-longshot bias).",
        signal="longshot_settle", params=(0.10,), horizon=0, exit_rule=EXIT_SETTLE,
        gate_cfg=_gate(min_price=0.01, min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_SETTLE, gates_required=3,
        description="Buy YES longshots <=0.10 and hold to settlement; the null 'buy NO' is the control.",
    ))
    roster.append(Strategy(
        sid="K40-SETTLE-NOFAV", family="settlement",
        hypothesis="Selling cheap YES (buying NO on <=0.15) is the profitable side of the same bias.",
        signal="underdog_settle", params=(0.15,), horizon=0, exit_rule=EXIT_SETTLE,
        gate_cfg=_gate(min_price=0.01, min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_SETTLE, gates_required=3,
        description="Buy NO when YES <= 0.15 and hold to verified settlement.",
    ))

    # --- family: staged exits --------------------------------------------
    roster.append(Strategy(
        sid="K40-MOM-STAGED-H5", family="momentum",
        hypothesis="Momentum plus a 10c take-profit beats a fixed-horizon exit.",
        signal="jump_continuation", params=(0.05,), horizon=5,
        exit_rule=EXIT_STAGED, take_profit_usd=0.10,
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=3,
        description="Momentum entry, take profit at +10c within 5/20/60 quotes.",
    ))
    roster.append(Strategy(
        sid="K40-REV-STAGED-H5", family="reversion",
        hypothesis="Reversion plus a 10c take-profit beats a fixed-horizon exit.",
        signal="jump_reversion", params=(0.05,), horizon=5,
        exit_rule=EXIT_STAGED, take_profit_usd=0.10,
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=3,
        description="Reversion entry, take profit at +10c within 5/20/60 quotes.",
    ))

    # --- family: maker execution (S-40-01) --------------------------------
    # These are the same signals as their taker twins, evaluated under the
    # passive-fill execution model.  Comparing a maker strategy with its taker
    # twin isolates the cost of crossing the spread, which the first run showed
    # to be the dominant term.
    roster.append(Strategy(
        sid="K40-MAKER-REV-H5", family="maker",
        hypothesis="Reversion survives once the entry no longer pays the spread.",
        signal="jump_reversion", params=(0.05,), horizon=5, execution_mode="maker",
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=2,
        description="Post at the bid after a >=5c move (reversion), exit 5 quotes later as taker.",
    ))
    roster.append(Strategy(
        sid="K40-MAKER-MOM-H5", family="maker",
        hypothesis="Momentum survives once the entry no longer pays the spread.",
        signal="jump_continuation", params=(0.05,), horizon=5, execution_mode="maker",
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=2,
        description="Post at the bid after a >=5c move (momentum), exit 5 quotes later as taker.",
    ))
    roster.append(Strategy(
        sid="K40-MAKER-FLOW-H5", family="maker",
        hypothesis="Order flow plus a free entry is the cheapest available edge.",
        signal="flow_follow", params=(0.30,), horizon=5, execution_mode="maker",
        gate_cfg=_gate(min_abs_flow=0.30), ladder=LADDER_FLOW, gates_required=1,
        description="Post at the bid with the flow, exit 5 quotes later as taker.",
    ))
    roster.append(Strategy(
        sid="K40-MAKER-EXTREME-H20", family="maker",
        hypothesis="Extreme quotes revert, and the edge only exists without a spread cost.",
        signal="extreme_fade", params=(0.85, 0.15), horizon=20, execution_mode="maker",
        gate_cfg=_gate(min_jump_usd=0.0, min_delta_z=0.0), ladder=LADDER_EXTREME,
        gates_required=2,
        description="Post at the bid against >=0.85/<=0.15 quotes, exit 20 quotes later.",
    ))

    # --- family: full maker round trips (S-40-01 part 2) ------------------
    roster.append(Strategy(
        sid="K40-MAKER2-FLOW-H5", family="maker",
        hypothesis="With both legs passive, the flow signal is the only cost left.",
        signal="flow_follow", params=(0.30,), horizon=5,
        execution_mode="maker", exit_mode="maker",
        gate_cfg=_gate(min_abs_flow=0.30), ladder=LADDER_FLOW, gates_required=1,
        description="Post both entry and exit; each leg must be proven by a print.",
    ))
    roster.append(Strategy(
        sid="K40-MAKER2-MOM-H5", family="maker",
        hypothesis="Momentum pays when neither leg crosses the spread.",
        signal="jump_continuation", params=(0.05,), horizon=5,
        execution_mode="maker", exit_mode="maker",
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=2,
        description="Passive momentum entry and exit, both proven by prints.",
    ))
    roster.append(Strategy(
        sid="K40-MAKER2-REV-H5", family="maker",
        hypothesis="Reversion pays when neither leg crosses the spread.",
        signal="jump_reversion", params=(0.05,), horizon=5,
        execution_mode="maker", exit_mode="maker",
        gate_cfg=_gate(), ladder=LADDER_JUMP, gates_required=2,
        description="Passive reversion entry and exit, both proven by prints.",
    ))

    # --- family: controls (null models, never 'traded') -------------------
    roster.append(Strategy(
        sid="K40-NULL-RANDOM-H5", family="control",
        hypothesis="Baseline: random side on the same events. Any real edge must beat this.",
        signal="random_side", params=(20261228,), horizon=5,
        gate_cfg=_gate(), gates_required=0,
        description="Deterministic pseudo-random side per event; the direction null model.",
    ))
    roster.append(Strategy(
        sid="K40-NULL-ALWAYS-YES-H5", family="control",
        hypothesis="Baseline: always buy YES. Measures the YES base rate in this universe.",
        signal="always_yes", params=(), horizon=5,
        gate_cfg=_gate(), gates_required=0,
        description="Buy YES on every event, exit 5 quotes later.",
    ))
    roster.append(Strategy(
        sid="K40-NULL-ALWAYS-NO-H5", family="control",
        hypothesis="Baseline: always buy NO. Measures the NO base rate in this universe.",
        signal="always_no", params=(), horizon=5,
        gate_cfg=_gate(), gates_required=0,
        description="Buy NO on every event, exit 5 quotes later.",
    ))
    return roster


ROSTER_BY_SID = {s.sid: s for s in build_roster()}
