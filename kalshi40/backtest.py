"""Event-driven backtester and the strategy tournament.

Pipeline
--------
1. `evaluate_strategy` walks the **shared** event universe once, asks the
   strategy for a side, prices entry and exit through the shared execution
   model, evaluates all ten gates (as a bitmask, for speed) and stores a
   `Trial`.
2. `apply_ladder` selects trials by gate count *k* — the gate-count ablation.
3. `walk_forward` splits trials by decision time into in-sample / out-of-sample.
4. `null_controls` asks whether the strategy beat (a) random direction on the
   same trades and (b) the same trade count drawn at random from its own
   eligible pool.  A strategy that cannot beat both is not an edge; it is a
   base-rate artefact.
5. `tournament` runs every strategy on the same events and returns ranked
   results with per-strategy ablations.

Everything is deterministic: the same archive and roster produce identical
numbers on every run.
"""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field

from . import deflated as DFL
from . import metrics as M
from .events import Event
from .execution import (
    DEFAULT_FEE_RATE,
    DEFAULT_MAKER_FEE_RATE,
    Quote,
    entry_price,
    exit_price,
    maker_entry_price,
    maker_exit_fill,
    maker_exit_price,
    maker_fill,
    round_trip_pnl,
    settlement_pnl,
)
from .gates import (LADDER_JUMP, GateConfig, evaluate_gate_mask, ladder_passes,
                    popcount, prefix_mask)
from .strategies import EXIT_HORIZON, EXIT_SETTLE, EXIT_STAGED, Strategy, decide

#: Horizons the staged-exit rule may use, in evaluation order.
STAGED_HORIZONS: tuple[int, ...] = (5, 20, 60)


@dataclass(slots=True)
class Trial:
    """One priced candidate trade (gate verdicts included)."""

    event_id: str
    ticker: str
    category: str
    ts: float
    side: str
    entry: float
    exit: float
    pnl: float
    cost: float
    fee: float
    mask: int
    hold_s: float | None
    exit_reason: str
    settle_outcome: str | None = None
    #: Book at decision time and at exit, kept so the opposite side can be
    #: priced *exactly* by the direction null model (no mirror approximation).
    yes_bid: float = 0.0
    yes_ask: float = 0.0
    exit_yes_bid: float = 0.0
    exit_yes_ask: float = 0.0

    def as_row(self) -> dict:
        return {
            "event_id": self.event_id,
            "ticker": self.ticker,
            "category": self.category,
            "ts": self.ts,
            "side": self.side,
            "entry": self.entry,
            "exit": self.exit,
            "pnl": self.pnl,
            "cost": self.cost,
            "fee": self.fee,
            "hold_s": self.hold_s,
            "exit_reason": self.exit_reason,
            "gates_passed": popcount(self.mask),
            "gates_mask": self.mask,
            "settle_outcome": self.settle_outcome,
        }


def _exit_book(event: Event, strategy: Strategy, reason: str,
               exit_px: float, side: str) -> tuple[float, float]:
    """The YES book at the moment of exit (settlement => terminal book)."""
    if reason == "settlement":
        payoff = 1.0 if event.settle_outcome == "yes" else 0.0
        return payoff, payoff
    if reason.startswith("staged_h"):
        horizon = int(reason.split("_h")[1].split("_")[0])
        quote = event.exit_quote(horizon)
    else:
        quote = event.exit_quote(strategy.horizon)
    if quote is None:
        # no book: invert the realised exit price for this side as a fallback
        return (exit_px, exit_px) if side == "yes" else (1.0 - exit_px, 1.0 - exit_px)
    return quote.yes_bid, quote.yes_ask


def _round_trip(side: str, entry: float, exit_: float,
                entry_fee_rate: float, exit_fee_rate: float) -> dict:
    """Round trip where the entry and exit legs may carry different fee rates."""
    from .execution import effective_fee_per_contract

    gross = exit_ - entry
    fees = (effective_fee_per_contract(entry, entry_fee_rate)
            + effective_fee_per_contract(exit_, exit_fee_rate))
    net = gross - fees
    return {
        "contracts": 1.0,
        "entry_price": entry,
        "exit_price": exit_,
        "gross_usd": round(gross, 4),
        "fees_usd": round(fees, 4),
        "net_usd": round(net, 4),
        "net_per_contract": round(net, 6),
        "cost_basis_usd": round(entry, 4),
    }


def _staged_exit(
    event: Event, side: str, entry: float, take_profit: float, slippage: float,
    *, maker: bool = False, maker_min_volume_through: float = 0.0,
) -> tuple[Quote, float, str] | None:
    """First horizon whose held-side value clears take-profit, else the last.

    Only quotes that actually exist in the event are used, so a take-profit
    can never be credited at a price the archive does not contain.
    """
    last: tuple[Quote, float, str] | None = None
    for h in STAGED_HORIZONS:
        quote = event.exit_quote(h)
        if quote is None:
            continue
        if maker:
            posted = maker_exit_price(side, quote)
            filled, value = maker_exit_fill(side, posted, quote,
                                            event.exit_prints.get(h, ()),
                                            min_volume_through=maker_min_volume_through)
            if not filled:
                continue
        else:
            value = exit_price(side, quote, slippage)
        if value is None:
            continue
        reason = f"staged_h{h}"
        if value - entry >= take_profit - 1e-9:
            return quote, value, reason + "_take_profit"
        last = (quote, value, reason + "_timeout")
    return last


def evaluate_strategy(
    strategy: Strategy,
    events: list[Event],
    *,
    fee_rate: float = DEFAULT_FEE_RATE,
    maker_fee_rate: float = DEFAULT_MAKER_FEE_RATE,
    maker_adverse_selection_usd: float = 0.0,
    maker_min_volume_through: float = 0.0,
    slippage: float = 0.0,
) -> list[Trial]:
    """Price every candidate the strategy has an opinion on.

    Two execution modes are supported and both are honest:

    * ``taker`` (default) — cross the spread, pay the taker fee on both legs.
    * ``maker`` — post passively at the bid and require a *print at or through
      the posted price* before the position exists.  Fee is
      ``DEFAULT_MAKER_FEE_RATE`` (0.0, flagged VERIFY).  Strategies with
      ``exit_mode == "maker"`` symmetrically rest the exit at the far side
      and require a print into it; otherwise the exit is taken as a taker.

    ``maker_min_volume_through`` (S-40-04) additionally requires cumulative
    traded volume at/through each posted price to reach a queue-ahead size
    before a passive fill is credited. Unlike the adverse-selection penalty
    (applied to the fill price only, D-40-14), a queue gate legitimately
    changes *which* trades exist — that selection is the model's content,
    and its scenarios are not trade-for-trade comparable with the base case.
    """
    trials: list[Trial] = []
    settle_mode = strategy.exit_rule == EXIT_SETTLE
    maker = strategy.execution_mode == "maker"
    maker_exit = strategy.exit_mode == "maker"
    entry_fee_rate = maker_fee_rate if maker else fee_rate
    exit_fee_rate = maker_fee_rate if maker_exit else fee_rate
    for event in events:
        side = decide(strategy, event)
        if side is None:
            continue
        quote = event.quote()
        if maker:
            posted = maker_entry_price(side, quote)
            filled, entry = maker_fill(side, posted, quote, event.prints_after,
                                       min_volume_through=maker_min_volume_through)
            if not filled or entry is None:
                continue

        else:
            entry = entry_price(side, quote, slippage)
        if entry is None or entry <= 0.0 or entry >= 1.0:
            continue
        # The gate decision must be identical in every stress scenario, so the
        # penalty is applied to the *fill* only, never to the price the gates
        # see. Otherwise stressing the model silently changes which trades it
        # takes and the scenarios stop being comparable.
        entry_fill = entry
        if maker and maker_adverse_selection_usd:
            entry_fill = round(min(1.0, entry + maker_adverse_selection_usd), 4)

        if settle_mode:
            if not event.settle_known():
                continue
            pnl_row = settlement_pnl(
                side=side, entry=entry_fill, outcome=event.settle_outcome or "",
                contracts=1.0, fee_rate=entry_fee_rate,
            )
            exit_px = pnl_row["exit_price"]
            hold = (event.settle_ts - event.ts) if event.settle_ts else None
            reason = "settlement"
            settle_outcome = event.settle_outcome
        elif strategy.exit_rule == EXIT_STAGED:
            result = _staged_exit(event, side, entry, strategy.take_profit_usd,
                                  slippage, maker=maker_exit,
                                  maker_min_volume_through=maker_min_volume_through)
            if result is None:
                continue
            _quote, exit_px, reason = result
            pnl_row = _round_trip(side, entry_fill, exit_px, entry_fee_rate, exit_fee_rate)
            horizon_used = int(reason.split("_h")[1].split("_")[0])
            hold = event.hold_seconds(horizon_used)
            settle_outcome = None
        else:
            quote_exit = event.exit_quote(strategy.horizon)
            if quote_exit is None:
                continue
            if maker_exit:
                posted_exit = maker_exit_price(side, quote_exit)
                filled, exit_px = maker_exit_fill(
                    side, posted_exit, quote_exit,
                    event.exit_prints.get(strategy.horizon, ()),
                    min_volume_through=maker_min_volume_through,
                )
                if not filled or exit_px is None:
                    continue  # resting ask never traded into: no exit, no trial
                # exit leg pays its own adverse selection
                exit_px = round(max(0.0, exit_px - maker_adverse_selection_usd), 4)
            else:
                exit_px = exit_price(side, quote_exit, slippage)
                if exit_px is None:
                    continue
            pnl_row = _round_trip(side, entry_fill, exit_px, entry_fee_rate, exit_fee_rate)
            hold = event.hold_seconds(strategy.horizon)
            reason = f"horizon_h{strategy.horizon}"
            settle_outcome = None

        exit_bid, exit_ask = _exit_book(event, strategy, reason, exit_px, side)
        mask = evaluate_gate_mask(
            event,
            side=side,
            held_entry_price=entry,
            horizon=strategy.horizon,
            cfg=strategy.gate_cfg,
            settle_mode=settle_mode,
        )
        trials.append(
            Trial(
                event_id=event.event_id,
                ticker=event.ticker,
                category=event.category,
                ts=event.ts,
                side=side,
                entry=entry,
                exit=float(exit_px),
                pnl=float(pnl_row["net_per_contract"]),
                cost=entry_fill,
                fee=float(pnl_row["fees_usd"]),
                mask=mask,
                hold_s=hold,
                exit_reason=reason,
                settle_outcome=settle_outcome,
                yes_bid=event.yes_bid,
                yes_ask=event.yes_ask,
                exit_yes_bid=exit_bid,
                exit_yes_ask=exit_ask,
            )
        )
    return trials


def apply_ladder(
    trials: list[Trial],
    required: int,
    ladder: tuple[str, ...] = LADDER_JUMP,
    *,
    min_pass_ratio: float = 1.0,
) -> list[Trial]:
    """Keep trials satisfying the first ``required`` gates of ``ladder``.

    ``min_pass_ratio < 1`` switches from "all required gates" to "at least
    this fraction of *all ten* gates", which is the 8-of-10 rule used by the
    earlier pipelines.  Both semantics are supported so their results can be
    compared directly.
    """
    if required <= 0 and min_pass_ratio >= 1.0:
        return list(trials)
    if min_pass_ratio < 1.0:
        need = int(round(10 * min_pass_ratio))
        return [t for t in trials if popcount(t.mask) >= need]
    need = prefix_mask(ladder, required)
    return [t for t in trials if t.mask & need == need]


def rows(trials: list[Trial]) -> list[dict]:
    return [t.as_row() for t in trials]


def summary(trials: list[Trial], *, n_boot: int = M.DEFAULT_BOOTSTRAP) -> M.Summary:
    return M.summarize(rows(trials), n_boot=n_boot)


# ---------------------------------------------------------------------------
# gate-count ablation & leave-one-out
# ---------------------------------------------------------------------------
def gate_ladder_ablation(
    trials: list[Trial],
    *,
    ladder: tuple[str, ...] = LADDER_JUMP,
    max_gates: int | None = None,
    n_boot: int = 600,
) -> list[dict]:
    """ROI at every gate count 0..len(ladder) on one fixed set of trials."""
    out = []
    limit = len(ladder) if max_gates is None else min(max_gates, len(ladder))
    for k in range(0, limit + 1):
        subset = apply_ladder(trials, k, ladder)
        s = summary(subset, n_boot=n_boot)
        out.append({
            "gates_required": k,
            "n_trades": s.n_trades,
            "roi": s.roi,
            "net_per_trade": s.net_per_trade,
            "win_rate": s.win_rate,
            "total_net_usd": s.total_net_usd,
            "p_value": s.p_value,
            "max_drawdown_usd": s.max_drawdown_usd,
        })
    return out


def leave_one_out(
    trials: list[Trial],
    *,
    ladder: tuple[str, ...] = LADDER_JUMP,
    n_boot: int = 600,
) -> list[dict]:
    """Drop one gate at a time from the *full* ladder selection.

    A gate whose removal *improves* ROI is a gate that destroys value — the
    single most actionable output of an ablation.  Each row requires every
    other ladder gate to pass, so the rows are directly comparable to the
    all-gates baseline in the same output.
    """
    from .gates import GATE_INDEX

    full = len(ladder)
    need_all = prefix_mask(ladder, full)
    base = summary(apply_ladder(trials, full, ladder), n_boot=n_boot)
    out = []
    for name in ladder:
        need = need_all & ~(1 << GATE_INDEX[name])
        keep = [t for t in trials if t.mask & need == need]
        s = summary(keep, n_boot=n_boot)
        out.append({
            "dropped_gate": name,
            "n_trades": s.n_trades,
            "roi": s.roi,
            "delta_roi_vs_all_gates": round(s.roi - base.roi, 4),
            "net_per_trade": s.net_per_trade,
            "total_net_usd": s.total_net_usd,
        })
    out.sort(key=lambda r: -r["delta_roi_vs_all_gates"])
    return out


# ---------------------------------------------------------------------------
# maker execution stress test
# ---------------------------------------------------------------------------
#: Scenarios a passive (maker) result must survive before it may be called an
#: edge.  The base case assumes a zero maker fee and no adverse selection —
#: both are assumptions, not measurements, which is exactly why the stress
#: cases exist.
MAKER_STRESS_SCENARIOS: tuple[tuple[str, dict], ...] = (
    ("base_zero_cost", {}),
    ("maker_fee_at_taker_rate", {"maker_fee_rate": DEFAULT_FEE_RATE}),
    ("adverse_1_tick_per_leg", {"maker_adverse_selection_usd": 0.01}),
    ("adverse_2_ticks_per_leg", {"maker_adverse_selection_usd": 0.02}),
    ("adverse_1_tick_plus_fee",
     {"maker_adverse_selection_usd": 0.01, "maker_fee_rate": DEFAULT_FEE_RATE}),
    # Queue-position scenarios (S-40-04): a passive fill needs cumulative
    # volume at/through the posted price to clear an assumed queue ahead.
    # Sizes span the archive's print-size distribution (median print 9
    # contracts, p90 ~86) — chosen from sizes, never from outcomes. These
    # change the traded set by construction, unlike the price-penalty rows.
    ("queue_25_contracts", {"maker_min_volume_through": 25.0}),
    ("queue_100_contracts", {"maker_min_volume_through": 100.0}),
    ("queue_400_contracts", {"maker_min_volume_through": 400.0}),
    ("queue_100_plus_1tick_adverse",
     {"maker_min_volume_through": 100.0, "maker_adverse_selection_usd": 0.01}),
)

#: The three stress dimensions a passive result must survive *each* of before
#: it may be called an edge: the fee, one tick of adverse selection, and a
#: realistic queue ahead. Surviving any single dimension is not enough.
CANONICAL_MAKER_STRESS_SCENARIOS: tuple[str, ...] = (
    "maker_fee_at_taker_rate",
    "adverse_1_tick_per_leg",
    "queue_100_contracts",
)


def maker_stress(
    strategy: Strategy,
    events: list[Event],
    *,
    scenarios=MAKER_STRESS_SCENARIOS,
    n_boot: int = 300,
) -> list[dict]:
    """ROI of the same passive strategy under increasingly pessimistic fills."""
    out = []
    for name, kwargs in scenarios:
        trials = evaluate_strategy(strategy, events, **kwargs)
        selected = apply_ladder(trials, strategy.gates_required, strategy.ladder)
        s = summary(selected, n_boot=n_boot)
        out.append({
            "scenario": name,
            "n_trades": s.n_trades,
            "roi": s.roi,
            "net_per_trade": s.net_per_trade,
            "win_rate": s.win_rate,
            "avg_win_usd": s.avg_win_usd,
            "avg_loss_usd": s.avg_loss_usd,
            "total_net_usd": s.total_net_usd,
            "p_value": s.p_value,
        })
    return out


# ---------------------------------------------------------------------------
# walk-forward
# ---------------------------------------------------------------------------
def walk_forward(
    trials: list[Trial], *, train_frac: float = 0.6, n_boot: int = 600
) -> dict:
    """Time-ordered in-sample / out-of-sample split (no shuffling, ever)."""
    ordered = sorted(trials, key=lambda t: t.ts)
    cut = int(len(ordered) * train_frac)
    train, test = ordered[:cut], ordered[cut:]
    s_train = summary(train, n_boot=n_boot)
    s_test = summary(test, n_boot=n_boot)
    return {
        "split_frac": train_frac,
        "cut_ts": ordered[cut].ts if cut < len(ordered) else None,
        "in_sample": s_train.as_dict(),
        "out_of_sample": s_test.as_dict(),
        "roi_decay": round(s_train.roi - s_test.roi, 4),
        "consistent_sign": (s_train.roi > 0) == (s_test.roi > 0),
    }


# ---------------------------------------------------------------------------
# null controls
# ---------------------------------------------------------------------------
def null_controls(
    trials: list[Trial],
    eligible_pool: list[dict],
    *,
    draws: int = 300,
    seed: int = 20261228,
) -> dict:
    """Two null models that any claimed edge must beat.

    ``direction_null`` keeps the exact trades but randomises the side, which
    isolates *directional* skill from the market's base rate.

    ``selection_null`` keeps the trade count and the direction rule but draws
    events at random from the strategy's own eligible pool, which isolates
    *which* events the gates chose.
    """
    if not trials:
        return {"direction_null": None, "selection_null": None}
    actual = summary(trials)
    rng = random.Random(seed)

    # --- direction null ---------------------------------------------------
    # The opposite side is priced from the *same* book pair, so the only
    # difference between the two trades is which side of the spread is crossed.
    fores = [entry_price("yes", Quote(ts=t.ts, yes_bid=t.yes_bid, yes_ask=t.yes_ask))
             for t in trials]
    nors = [entry_price("no", Quote(ts=t.ts, yes_bid=t.yes_bid, yes_ask=t.yes_ask))
            for t in trials]
    f_exit = [exit_price("yes", Quote(ts=0, yes_bid=t.exit_yes_bid, yes_ask=t.exit_yes_ask))
              for t in trials]
    n_exit = [exit_price("no", Quote(ts=0, yes_bid=t.exit_yes_bid, yes_ask=t.exit_yes_ask))
              for t in trials]
    mirror_pnl = []
    for i, t in enumerate(trials):
        if nors[i] is None or n_exit[i] is None:
            mirror_pnl.append(t.pnl)
            continue
        if t.exit_reason == "settlement":
            row = settlement_pnl(side="no" if t.side == "yes" else "yes",
                                 entry=nors[i] if t.side == "yes" else fores[i],
                                 outcome=t.settle_outcome or "")
        else:
            row = _round_trip("no" if t.side == "yes" else "yes",
                              nors[i] if t.side == "yes" else fores[i],
                              n_exit[i] if t.side == "yes" else f_exit[i],
                              DEFAULT_FEE_RATE, DEFAULT_FEE_RATE)
        mirror_pnl.append(row["net_per_contract"])
    dir_means: list[float] = []
    for _ in range(draws):
        total = 0.0
        for i, t in enumerate(trials):
            total += t.pnl if rng.random() < 0.5 else mirror_pnl[i]
        dir_means.append(total / len(trials))
    dir_means.sort()
    beat = sum(1 for m in dir_means if m >= actual.net_per_trade) / len(dir_means)

    # --- selection null ---------------------------------------------------
    n = len(trials)
    pool = eligible_pool
    sel_means: list[float] = []
    if pool and n <= len(pool):
        for _ in range(draws):
            sample = rng.sample(pool, n)
            sel_means.append(sum(r["pnl"] for r in sample) / n)
        sel_means.sort()
        sel_beat = sum(1 for m in sel_means if m >= actual.net_per_trade) / len(sel_means)
        selection = {
            "eligible_pool": len(pool),
            "null_mean": round(sum(sel_means) / len(sel_means), 6),
            "null_p95": round(sel_means[int(0.95 * (len(sel_means) - 1))], 6),
            "actual": actual.net_per_trade,
            "p_value": round(sel_beat, 4),
        }
    else:
        selection = None

    return {
        "direction_null": {
            "null_mean": round(sum(dir_means) / len(dir_means), 6),
            "null_p95": round(dir_means[int(0.95 * (len(dir_means) - 1))], 6),
            "actual": actual.net_per_trade,
            "p_value": round(beat, 4),
        },
        "selection_null": selection,
    }


# ---------------------------------------------------------------------------
# tournament
# ---------------------------------------------------------------------------
def eligible_pool(
    strategy: Strategy, events: list[Event], *, fee_rate: float = DEFAULT_FEE_RATE
) -> list[dict]:
    """All priced candidates with *no* gate applied — the selection null pool."""
    return rows(evaluate_strategy(strategy, events, fee_rate=fee_rate))


def strategy_fingerprint(trials: list[Trial]) -> str:
    """Stable hash of the exact event set a strategy traded."""
    h = hashlib.sha256()
    for t in sorted(trials, key=lambda x: x.event_id):
        h.update(f"{t.event_id}|{t.side}|{t.entry:.4f}|{t.exit:.4f}".encode())
    return h.hexdigest()[:16]


def run_strategy(
    strategy: Strategy,
    events: list[Event],
    *,
    fee_rate: float = DEFAULT_FEE_RATE,
    slippage: float = 0.0,
    n_boot: int = M.DEFAULT_BOOTSTRAP,
    include_ablations: bool = True,
    null_draws: int = 200,
) -> dict:
    """Full evaluation for one strategy, including the null controls."""
    pool = evaluate_strategy(strategy, events, fee_rate=fee_rate, slippage=slippage)
    selected = apply_ladder(pool, strategy.gates_required, strategy.ladder)
    s = summary(selected, n_boot=n_boot)
    # Exact refused-opportunity accounting: the priced pool minus the selected
    # trades.  Derived by set difference on event ids, never by subtracting
    # aggregate ROI — that approximation mispriced the first report draft.
    selected_ids = {t.event_id for t in selected}
    refused = [t for t in pool if t.event_id not in selected_ids]
    refused_summary = summary(refused, n_boot=min(n_boot, 400))

    # Event-level return moments for the deflated Sharpe (S-40-03). Settlement
    # strategies aggregate per ticker (decision points of one market are one
    # observation, D-40-06); horizon strategies per event.
    group_by_ticker = strategy.exit_rule == EXIT_SETTLE
    event_moments = DFL.moments(
        DFL.event_level_pnls(selected, group_by_ticker=group_by_ticker))

    result = {
        "strategy": strategy.as_dict(),
        "key": strategy.key,
        "metrics": s.as_dict(),
        "event_return_moments": event_moments,
        "refused_metrics": refused_summary.as_dict(),
        "eligible_candidates": len(pool),
        "fingerprint": strategy_fingerprint(selected),
        "by_category": M.by_category(rows(selected)),
        "equity_curve": M.equity_curve(rows(selected)),
        "walk_forward": walk_forward(selected, n_boot=min(n_boot, 600)),
        "null_controls": null_controls(
            selected, rows(pool), draws=null_draws
        ),
    }
    if strategy.execution_mode == "maker" or strategy.exit_mode == "maker":
        result["maker_stress"] = maker_stress(strategy, events, n_boot=min(n_boot, 400))

    if include_ablations:
        result["gate_ladder"] = gate_ladder_ablation(pool, ladder=strategy.ladder, n_boot=400)
        result["leave_one_out"] = leave_one_out(pool, ladder=strategy.ladder, n_boot=400)
    return result


def tournament(
    roster: list[Strategy],
    events: list[Event],
    *,
    fee_rate: float = DEFAULT_FEE_RATE,
    slippage: float = 0.0,
    n_boot: int = M.DEFAULT_BOOTSTRAP,
    include_ablations: bool = True,
    null_draws: int = 200,
) -> dict:
    """Run every strategy on the identical event universe."""
    results = []
    for strategy in roster:
        results.append(
            run_strategy(
                strategy, events, fee_rate=fee_rate, slippage=slippage,
                n_boot=n_boot, include_ablations=include_ablations, null_draws=null_draws,
            )
        )
    results.sort(key=lambda r: (-r["metrics"]["roi"], r["metrics"]["p_value"]))
    # First-pass deflated Sharpe over this roster's ladder configurations.
    # The CLI re-attaches with the full search count (roster + sweeps) before
    # recording, which is the number the report quotes.
    dsr_summary = DFL.attach_deflated_sharpe(
        results, n_trials=sum(len(s.ladder) + 1 for s in roster))
    return {
        "events": len(events),
        "fee_rate": fee_rate,
        "slippage": slippage,
        "results": results,
        "deflated_sharpe": dsr_summary,
    }


# ---------------------------------------------------------------------------
# overlap diagnostics
# ---------------------------------------------------------------------------
def overlap_matrix(
    strategy_trials: dict[str, list[Trial]], limit: int = 12
) -> list[dict]:
    """Jaccard overlap of the traded event sets — proves identical-event runs."""
    keys = sorted(strategy_trials, key=lambda k: -len(strategy_trials[k]))[:limit]
    sets = {k: {t.event_id for t in strategy_trials[k]} for k in keys}
    out = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            inter = len(sets[a] & sets[b])
            union = len(sets[a] | sets[b])
            out.append({
                "a": a, "b": b,
                "shared_events": inter,
                "jaccard": round(inter / union, 4) if union else 0.0,
            })
    return sorted(out, key=lambda r: -r["jaccard"])


def dumps(obj) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, default=str)
