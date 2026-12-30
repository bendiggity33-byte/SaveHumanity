"""Offline temporal backtests and daily 9-of-10 parlay research.

No function in this module places an order.  Event outcomes are used only after
all gates have been evaluated, and synthetic/unverified actuals cannot settle a
research record.
"""
from __future__ import annotations

import hashlib
import math
from typing import Any, Mapping, Sequence

from .research_engine__sh_3ab10323_3e98617b33e49c53 import (
    ResearchError, correlation_summary, evaluate_gates, fair_probability,
    legal_prop, rho_adjust_probability, settle_player_prop, time_to_seconds,
)


class BacktestError(ValueError):
    """A backtest input is incomplete or temporally invalid."""


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _event_time(record: Mapping[str, Any]) -> float:
    value = record.get("time_seconds", record.get("ts", record.get("timestamp", record.get("date"))))
    result = time_to_seconds(value)
    if result is None:
        raise BacktestError(f"event {record.get('event_id', '?')} has no valid timestamp")
    return result


def temporal_split(records: Sequence[Mapping[str, Any]], train_end: Any) -> dict:
    """Split at a frozen timestamp with no train/test overlap.

    Train is ``time < train_end`` and test is ``time >= train_end``.  Both
    partitions must be nonempty; records are sorted deterministically by time
    and original position.
    """
    end = time_to_seconds(train_end)
    if end is None:
        raise BacktestError("train_end must be a valid epoch/ISO timestamp")
    indexed = list(enumerate(records))
    indexed.sort(key=lambda pair: (_event_time(pair[1]), pair[0]))
    train = [record for _, record in indexed if _event_time(record) < end]
    test = [record for _, record in indexed if _event_time(record) >= end]
    if not train or not test:
        raise BacktestError("temporal split requires nonempty train and test partitions")
    return {
        "train": train, "test": test, "train_end_seconds": end,
        "train_count": len(train), "test_count": len(test),
        "train_range": {"start": _event_time(train[0]), "end": _event_time(train[-1])},
        "test_range": {"start": _event_time(test[0]), "end": _event_time(test[-1])},
        "overlap": False,
    }


def _direction(record: Mapping[str, Any]) -> str:
    value = str(record.get("direction", record.get("side", "over"))).lower()
    if value in ("yes", "over"):
        return "over"
    if value in ("no", "under"):
        return "under"
    raise BacktestError("side/direction must be yes/no or over/under")


def _side_probability(record: Mapping[str, Any]) -> tuple[float, float, float]:
    mean, line, std = (_number(record.get(key)) for key in ("mean", "line", "std"))
    if mean is None or line is None or std is None or std <= 0:
        raise BacktestError("each event needs finite mean/line and positive std")
    over_probability = fair_probability(mean, line, std)
    direction = _direction(record)
    side_probability = over_probability if direction == "over" else 1.0 - over_probability
    # ``market_probability`` is the selected side's probability.  Raw Kalshi
    # ``price_usd``/``market_price`` fields are YES-term prices, so convert them
    # for UNDER/NO unless the caller explicitly says they are side-priced.
    market_probability = _number(record.get("market_probability"))
    if market_probability is None:
        market_probability = _number(record.get("market_prob"))
    if market_probability is None:
        yes_price = _number(record.get("price_usd", record.get("market_price")))
        if yes_price is not None:
            if not 0 < yes_price < 1:
                raise BacktestError("YES-term market price must be strictly between zero and one")
            market_probability = (yes_price if direction == "over" or record.get("market_price_is_side")
                                  else 1.0 - yes_price)
    if market_probability is None or not 0 < market_probability < 1:
        raise BacktestError("market probability/price must be strictly between zero and one")
    return side_probability, market_probability, side_probability - market_probability


def _aggregate(events: Sequence[Mapping[str, Any]]) -> dict:
    settled = [e for e in events if e.get("settled") and e.get("pnl_usd") is not None]
    accepted = [e for e in events if e.get("accepted")]
    pnl = sum(float(e["pnl_usd"]) for e in settled)
    stake = sum(float(e["market_probability"]) * float(e.get("units") or 0) for e in settled)
    return {
        "events": len(events), "accepted_candidates": len(accepted),
        "rejected_candidates": len(events) - len(accepted),
        "settled_verified": len(settled),
        "wins": sum(float(e["pnl_usd"]) > 0 for e in settled),
        "losses": sum(float(e["pnl_usd"]) < 0 for e in settled),
        "pushes": sum(e.get("outcome") == "push" for e in settled),
        "net_pnl_usd": pnl, "stake_usd": stake,
        "roi": pnl / stake if stake else None,
        "note": "Only accepted, officially verified outcomes enter performance aggregates.",
    }


def backtest_strategy(
    records: Sequence[Mapping[str, Any]],
    *,
    train_end: Any,
    strategy_id: str,
    preregistration_sha256: str,
) -> dict:
    """Evaluate frozen research events on temporal train/test partitions.

    Required event fields are ``mean``, ``line``, ``std``, ``market_probability``
    (selected-side probability) or a YES-term ``price_usd``/``market_price``,
    ``side``/``direction``, ``actual``, ``verified_actual``, and explicitly
    supplied evidence flags.  YES-term prices are converted for UNDER/NO.
    ``official``, ``status_known``,
    ``line_valid``, ``correlation``, and ``duplicate_resolved`` default to
    fail-closed values unless supplied by the event.  The caller is responsible
    for freezing model parameters before each event; this function never fits
    on test outcomes or changes thresholds.

    A candidate receives exactly one standardized unit.  It is marked
    ``executed=False``; PnL is a hypothetical research calculation only.
    """
    if not strategy_id or not isinstance(preregistration_sha256, str) or len(preregistration_sha256) != 64:
        raise BacktestError("strategy ID and a 64-character frozen registration hash are required")
    if any(c not in "0123456789abcdefABCDEF" for c in preregistration_sha256) or set(preregistration_sha256.lower()) == {"0"}:
        raise BacktestError("preregistration_sha256 must be a nonzero hexadecimal hash")
    split = temporal_split(records, train_end)
    events: list[dict] = []
    # Prior sample count is computed from timestamps, never from future rows.
    all_times = sorted(_event_time(record) for record in records)
    import bisect
    for partition in ("train", "test"):
        for record in split[partition]:
            event_id = str(record.get("event_id", record.get("game_id", len(events))))
            timestamp = _event_time(record)
            prior = bisect.bisect_left(all_times, timestamp)
            side_probability, market_probability, edge = _side_probability(record)
            direction = _direction(record)
            line_value = _number(record.get("line"))
            try:
                legal_prop(direction, line_value)
                line_is_legal = True
            except (ResearchError, TypeError, ValueError):
                line_is_legal = False
            # The actual is intentionally read only after all gates have been
            # evaluated; it cannot influence acceptance or sizing.
            gates = evaluate_gates(
                official=bool(record.get("official", False)),
                status_known=bool(record.get("status_known", False)),
                line_valid=bool(record.get("line_valid", False)) and line_is_legal,
                model_probability=side_probability,
                market_probability=market_probability,
                estimated_edge=edge,
                model_margin=edge,
                sample_size=prior,
                out_of_sample=bool(record.get("out_of_sample", partition == "test")),
                max_correlation=record.get("correlation", record.get("max_correlation")),
                duplicate_resolved=bool(record.get("duplicate_resolved", False)),
            )
            actual = _number(record.get("actual"))
            verified_actual = bool(record.get("verified_actual")) and actual is not None
            accepted = gates["accepted"]
            outcome = "not_evaluated"
            pnl = None
            settled = False
            if accepted and verified_actual:
                # legal_prop rejects whole-number push lines for tradable legs.
                legal_prop(direction, line_value)
                outcome = settle_player_prop(actual, line_value, direction)
                settled = True
                if outcome == "push":
                    pnl = 0.0
                else:
                    won = outcome == "won"
                    pnl = (1.0 - market_probability) if won else -market_probability
            elif accepted:
                outcome = "UNVERIFIED_ACTUAL"
            event = {
                "event_id": event_id, "strategy_id": strategy_id,
                "partition": partition, "timestamp_seconds": timestamp,
                "side": direction, "mean": _number(record.get("mean")),
                "line": _number(record.get("line")), "std": _number(record.get("std")),
                "model_probability": side_probability, "market_probability": market_probability,
                "estimated_edge": edge, "actual": actual,
                "verified_actual": verified_actual, "gates": gates,
                "accepted": accepted, "units": 1 if accepted else 0,
                "confidence_units": gates["confidence_units"], "executed": False,
                "outcome": outcome, "settled": settled, "pnl_usd": pnl,
                "entry_reason": (
                    "accepted frozen research candidate; no order executed"
                    if accepted else "rejected: " + "; ".join(f["gate"] for f in gates["failures"])
                ),
                "exit_reason": (
                    f"hypothetical settlement={outcome}; verified_actual={verified_actual}"
                    if accepted else "no position; rejection reason preserved"
                ),
                "review_required": not verified_actual or not gates["hard_gates_passed"],
            }
            events.append(event)
    # Numeric correlations are exploratory and pairwise complete only.
    numeric_events = [{key: event.get(key) for key in (
        "model_probability", "market_probability", "estimated_edge", "units", "pnl_usd"
    )} for event in events]
    return {
        "strategy_id": strategy_id, "preregistration_sha256": preregistration_sha256.lower(),
        "dataset_sha256": dataset_digest(records), "frozen": True, "temporal_split": {
            key: value for key, value in split.items() if key not in ("train", "test")
        },
        "events": events,
        "summary": {
            "all": _aggregate(events),
            "train": _aggregate([e for e in events if e["partition"] == "train"]),
            "test": _aggregate([e for e in events if e["partition"] == "test"]),
        },
        "correlations": correlation_summary(numeric_events),
        "safety": {"orders_executed": 0, "threshold_changes": 0,
                   "note": "hypothetical research PnL only; one unit maximum"},
    }


def daily_9_of_10_parlay(
    legs: Sequence[Mapping[str, Any]], *, rho: float, date: str,
) -> dict:
    """Select nine of exactly ten pre-event player-prop legs and price jointly.

    Selection is deterministic and uses only pre-event model confidence (or an
    explicitly supplied ``rank_score``).  It never uses actual outcomes.  All
    lines must be legal half-point lines; rho must be supplied by a frozen
    pre-registration rather than tuned on the day's results.
    """
    if len(legs) != 10:
        raise BacktestError("daily 9-of-10 parlay requires exactly ten legs")
    if not date or not isinstance(date, str):
        raise BacktestError("a daily date is required")
    identifiers = [str(leg.get("leg_id", leg.get("player_id", ""))) for leg in legs]
    if any(not value for value in identifiers) or len(set(identifiers)) != 10:
        raise BacktestError("every leg needs a unique leg_id or player_id")
    enriched = []
    for index, leg in enumerate(legs):
        direction = _direction(leg)
        line = _number(leg.get("line"))
        if line is None:
            raise BacktestError("every leg needs a numeric line")
        legal_prop(direction, line)
        mean, std = _number(leg.get("mean")), _number(leg.get("std"))
        if mean is None or std is None or std <= 0:
            raise BacktestError("every leg needs finite mean and positive std")
        probability = fair_probability(mean, line, std)
        confidence = max(probability, 1.0 - probability)
        rank_score = _number(leg.get("rank_score"))
        enriched.append({"leg": dict(leg), "index": index, "identifier": identifiers[index],
                         "direction": direction, "confidence": confidence,
                         "rank_score": rank_score if rank_score is not None else confidence})
    ranked = sorted(enriched, key=lambda item: (-item["rank_score"], item["identifier"], item["index"]))
    selected = ranked[:9]
    excluded = ranked[9]
    selected_legs = []
    for item in selected:
        leg = dict(item["leg"])
        leg["direction"] = item["direction"]
        selected_legs.append(leg)
    pricing = rho_adjust_probability(selected_legs, rho=rho)
    return {
        "date": date, "selection": "top 9 of 10 by pre-event rank_score/confidence; deterministic tie-break",
        "selected_leg_ids": [item["identifier"] for item in selected],
        "excluded_leg": {"leg_id": excluded["identifier"], "rank_score": excluded["rank_score"]},
        "legs": selected_legs, "pricing": pricing,
        "model_fair_price_usd": pricing["rho_adjusted_probability"],
        "research_only": True, "orders_executed": 0,
        "limitations": ["Gaussian copula estimate is not a Kalshi quote and does not include pushes/fees/liquidity."],
    }


def dataset_digest(records: Sequence[Mapping[str, Any]]) -> str:
    """Hash canonical event records for a frozen backtest dataset."""
    import json
    payload = json.dumps(list(records), sort_keys=True, separators=(",", ":"), default=str).encode()
    return hashlib.sha256(payload).hexdigest()
