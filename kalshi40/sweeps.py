"""Parameter sweeps — the second axis of the gate experiment.

The gate-count ladder answers *"how many* gates?".  This module answers
*"which thresholds?"* for the three knobs that matter most on a binary book:

* **max_spread** — the cost of crossing. If a strategy only works below some
  spread, that is a liquidity requirement, not an edge.
* **min_jump** — the size of the move being traded.
* **horizon** — how long the position is held.

Every sweep re-prices the *same* strategy on the *same* event universe with a
single parameter changed, so the rows are directly comparable.  Each row is
one more configuration tested, which is why the caller must fold these counts
into the multiple-comparisons correction (`leaderboard.record_run(n_tests=)`).
"""
from __future__ import annotations

from dataclasses import replace

from .backtest import evaluate_strategy, summary, walk_forward
from .events import Event
from .strategies import Strategy


def _row(strategy: Strategy, trials: list, label: str, value) -> dict:
    s = summary(trials, n_boot=400)
    walk = walk_forward(trials, n_boot=300)
    return {
        label: value,
        "n_trades": s.n_trades,
        "roi": s.roi,
        "net_per_trade": s.net_per_trade,
        "win_rate": s.win_rate,
        "total_net_usd": s.total_net_usd,
        "p_value": s.p_value,
        "out_of_sample_roi": walk["out_of_sample"]["roi"],
        "max_drawdown_usd": s.max_drawdown_usd,
        "consistent_sign": walk["consistent_sign"],
    }


def _trials(strategy: Strategy, events: list[Event]) -> list:
    """Priced trials after the strategy's own pre-registered gate count."""
    from .backtest import apply_ladder

    trials = evaluate_strategy(strategy, events)
    return apply_ladder(trials, strategy.gates_required, strategy.ladder)


def spread_sweep(
    strategy: Strategy,
    events: list[Event],
    spreads: tuple[float, ...] = (0.01, 0.02, 0.03, 0.05, 0.08, 0.12),
) -> list[dict]:
    """ROI as a function of the maximum spread the strategy will accept."""
    rows = []
    for spread in spreads:
        variant = strategy.with_overrides(gate_cfg=replace(strategy.gate_cfg, max_spread=spread))
        rows.append(_row(variant, _trials(variant, events), "max_spread", spread))
    return rows


def jump_sweep(
    strategy: Strategy,
    events: list[Event],
    jumps: tuple[float, ...] = (0.02, 0.05, 0.10, 0.15, 0.25, 0.40),
) -> list[dict]:
    """ROI as a function of the minimum move required to trade."""
    rows = []
    for jump in jumps:
        params = (jump,) if strategy.params else ()
        variant = strategy.with_overrides(
            params=params,
            gate_cfg=replace(strategy.gate_cfg, min_jump_usd=jump),
        )
        rows.append(_row(variant, _trials(variant, events), "min_jump_usd", jump))
    return rows


def horizon_sweep(
    strategy: Strategy,
    events: list[Event],
    horizons: tuple[int, ...] = (5, 20, 60),
) -> list[dict]:
    """ROI as a function of holding horizon (quote observations)."""
    rows = []
    for horizon in horizons:
        variant = strategy.with_overrides(horizon=horizon)
        rows.append(_row(variant, _trials(variant, events), "horizon_quotes", horizon))
    return rows


#: Signals whose behaviour depends on the size of the move being traded.  A
#: flow or settlement strategy has no jump threshold to sweep, and reporting a
#: flat line for it would waste a row and a multiple-comparisons slot.
JUMP_DEPENDENT = (
    "jump_continuation", "jump_reversion",
    "zscore_continuation", "zscore_reversion",
)


def run_all(strategy: Strategy, events: list[Event]) -> dict:
    """Sweeps that are meaningful for this strategy (used for the report)."""
    out = {
        "sid": strategy.sid,
        "max_spread": spread_sweep(strategy, events),
        "horizon_quotes": horizon_sweep(strategy, events),
    }
    if strategy.signal in JUMP_DEPENDENT:
        out["min_jump_usd"] = jump_sweep(strategy, events)
    return out


def n_configurations(strategy: Strategy) -> int:
    """How many configurations a `run_all` actually tests (for p-value correction)."""
    total = len((0.01, 0.02, 0.03, 0.05, 0.08, 0.12)) + len((5, 20, 60))
    if strategy.signal in JUMP_DEPENDENT:
        total += len((0.02, 0.05, 0.10, 0.15, 0.25, 0.40))
    return total + len(strategy.ladder) + 1
