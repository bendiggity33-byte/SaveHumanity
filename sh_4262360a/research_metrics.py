"""Dependency-free research metrics for paper and archived-DEMO evaluations.

The functions in this module are deliberately independent of the walk-forward
engine so they can be reused on old JSON artifacts.  They do not fetch data,
place orders, or turn counterfactual rejections into trades.
"""
from __future__ import annotations

import math
import statistics
from collections import Counter, defaultdict
from typing import Any, Iterable


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def wilson_interval(wins: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    """Wilson score interval for a binomial proportion.

    ``(None, None)`` means no observations.  Unlike a normal approximation,
    this remains bounded and useful for small research samples.
    """
    if n <= 0 or wins < 0 or wins > n or not math.isfinite(z) or z < 0:
        return None, None
    p = wins / n
    denominator = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    half = (z / denominator) * math.sqrt(
        p * (1 - p) / n + z * z / (4 * n * n)
    )
    return max(0.0, centre - half), min(1.0, centre + half)


def _probability_outcome_pairs(
    rows: Iterable[dict[str, Any]], probability_key: str
) -> list[tuple[float, int]]:
    pairs: list[tuple[float, int]] = []
    for row in rows:
        probability = _number(row.get(probability_key))
        outcome = row.get("y")
        if probability is None or outcome not in (0, 1):
            continue
        if not 0.0 <= probability <= 1.0:
            continue
        pairs.append((probability, int(outcome)))
    return pairs


def probability_metrics(pairs: list[tuple[float, int]]) -> dict[str, Any]:
    """Brier, log-loss, accuracy, and a Wilson interval for classification.

    Invalid pairs are excluded and counted explicitly.  In particular, a
    missing outcome or probability is never converted into a zero-probability
    or zero-outcome observation.
    """
    clean: list[tuple[float, int]] = []
    invalid = 0
    for pair in pairs:
        try:
            raw_probability, raw_outcome = pair
        except (TypeError, ValueError):
            invalid += 1
            continue
        probability = _number(raw_probability)
        if (probability is None or raw_outcome not in (0, 1)
                or not 0.0 <= probability <= 1.0):
            invalid += 1
            continue
        clean.append((probability, int(raw_outcome)))
    if not clean:
        return {
            "n": 0, "invalid_pairs": invalid, "brier": None, "log_loss": None,
            "accuracy": None, "accuracy_ci95": [None, None], "mean_predicted": None,
            "mean_realised": None,
        }
    probabilities = [p for p, _ in clean]
    outcomes = [y for _, y in clean]
    epsilon = 1e-12
    losses = []
    for probability, outcome in clean:
        p = min(max(probability, epsilon), 1.0 - epsilon)
        losses.append(-(outcome * math.log(p) + (1 - outcome) * math.log(1 - p)))
    correct = [int((p >= 0.5) == bool(y)) for p, y in clean]
    low, high = wilson_interval(sum(correct), len(correct))
    return {
        "n": len(clean), "invalid_pairs": invalid,
        "brier": statistics.fmean((p - y) ** 2 for p, y in clean),
        "log_loss": statistics.fmean(losses),
        "accuracy": statistics.fmean(correct),
        "accuracy_ci95": [low, high],
        "mean_predicted": statistics.fmean(probabilities),
        "mean_realised": statistics.fmean(outcomes),
    }


def prediction_summary(history: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Post-run calibration diagnostics for all available prediction rows.

    Each row was predicted before its event.  Using the row's outcome here is
    a post-run evaluation, not permission to refit an earlier decision.  The
    caller must label this diagnostic separately from walk-forward calibration.
    """
    rows = list(history)
    keys = ("p_estimator_a", "p_estimator_b", "p_model", "p_market", "p_final")
    models = {
        key: probability_metrics(_probability_outcome_pairs(rows, key))
        for key in keys
    }
    by_class: dict[str, dict[str, Any]] = {}
    classes = sorted({str(row.get("calibration_class", row.get("evidence_class", "unknown")))
                      for row in rows})
    for evidence_class in classes:
        subset = [row for row in rows if str(
            row.get("calibration_class", row.get("evidence_class", "unknown"))
        ) == evidence_class]
        by_class[evidence_class] = {
            key: probability_metrics(_probability_outcome_pairs(subset, key))
            for key in keys
        }
    return {
        "n": len(rows),
        "models": models,
        "by_evidence_class": by_class,
        "basis": "post-run diagnostic over pre-event predictions; not used to refit current decisions",
    }


def trade_summary(
    records: Iterable[dict[str, Any]], bankroll_usd: float = 1000.0,
) -> dict[str, Any]:
    """Settled paper-trade performance; rejected counterfactuals are excluded.

    A row claiming a settled win/loss must carry finite numeric PnL and a
    positive finite stake.  Malformed settled rows are excluded and counted,
    never silently assigned zero PnL or zero cost.
    """
    rows = list(records)
    candidates = [
        row for row in rows
        if row.get("decision") == "BET" and row.get("outcome") in ("win", "loss")
    ]
    settled: list[dict[str, Any]] = []
    pnls: list[float] = []
    stakes: list[float] = []
    invalid = 0
    for row in candidates:
        pnl = _number(row.get("pnl_usd"))
        stake = _number(row.get("stake_usd"))
        if pnl is None or stake is None or stake <= 0:
            invalid += 1
            continue
        settled.append(row)
        pnls.append(pnl)
        stakes.append(stake)
    wins = sum(row["outcome"] == "win" for row in settled)
    losses = len(settled) - wins
    cost = math.fsum(stakes)
    pnl = math.fsum(pnls)
    equity = peak = drawdown = 0.0
    for value in pnls:
        equity += value
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
    gross_win = math.fsum(value for value in pnls if value > 0)
    gross_loss = -math.fsum(value for value in pnls if value < 0)
    if gross_loss == 0:
        gross_loss = 0.0
    low, high = wilson_interval(wins, len(settled))
    average_win = gross_win / wins if wins else None
    average_loss = gross_loss / losses if losses else None
    risk_reward = (average_win / average_loss
                   if average_win is not None and average_loss not in (None, 0) else None)
    evs = [_number(row.get("ev_per_contract")) for row in settled]
    evs = [value for value in evs if value is not None]
    entry_prices = [_number(row.get("price_usd")) for row in settled]
    entry_prices = [value for value in entry_prices if value is not None]
    valid_bankroll = _number(bankroll_usd)
    return {
        "n": len(settled), "wins": wins, "losses": losses,
        "has_settled_trades": bool(settled),
        "invalid_settled_records": invalid,
        "evaluated_records": len(rows),
        "win_rate": wins / len(settled) if settled else None,
        "win_rate_ci95": [low, high],
        "cost_basis_usd": cost, "pnl_usd": pnl,
        "roi_pct": pnl / cost * 100.0 if cost else None,
        "max_drawdown_usd": drawdown if settled else None,
        "max_drawdown_pct_of_bankroll": (
            drawdown / valid_bankroll * 100.0
            if settled and valid_bankroll is not None and valid_bankroll > 0 else None
        ),
        "profit_factor": gross_win / gross_loss if gross_loss else None,
        "gross_win_usd": gross_win, "gross_loss_usd": gross_loss,
        "average_win_usd": average_win, "average_loss_usd": average_loss,
        "risk_reward_ratio": risk_reward,
        "mean_ev_per_contract": statistics.fmean(evs) if evs else None,
        "mean_entry_price_usd": statistics.fmean(entry_prices) if entry_prices else None,
        "basis": "settled paper records only; rejected counterfactuals and malformed settled rows excluded",
    }


def _field_value(row: dict[str, Any], field: str) -> Any:
    value: Any = row
    for part in field.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def grouped_trade_summary(
    records: Iterable[dict[str, Any]], field: str, bankroll_usd: float = 1000.0,
) -> list[dict[str, Any]]:
    """Per-sport/event/market/execution paper metrics with small-sample flags.

    ``field`` may be a dotted path such as
    ``market_conditions.evidence_class``.  Groups with no settled trades are
    retained with explicit null metrics rather than being dropped.
    """
    rows = list(records)
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        value = _field_value(row, field) or "unknown"
        groups[str(value)].append(row)
    output = []
    for key in sorted(groups):
        metrics = trade_summary(groups[key], bankroll_usd=bankroll_usd)
        metrics.update({
            field: key,
            "evaluations": len(groups[key]),
            "reliable": metrics["n"] >= 5,
        })
        output.append(metrics)
    return sorted(output, key=lambda row: (
        row["roi_pct"] is None, -(row["roi_pct"] or 0.0), row[field]
    ))


def _distribution(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"n": 0, "mean": None, "median": None, "min": None, "max": None}
    return {
        "n": len(values), "mean": statistics.fmean(values),
        "median": statistics.median(values), "min": min(values), "max": max(values),
    }


def timing_summary(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Pre-event timing and quote-age diagnostics without inferring missing times."""
    rows = list(records)
    close_values = []
    quote_ages = []
    strictly_before_tip = 0
    published_before_tip = 0
    published_and_strict = 0
    for row in rows:
        close = _number(row.get("seconds_to_close_at_evaluation"))
        if close is not None and close >= 0:
            close_values.append(close)
        freshness = next((gate for gate in row.get("gates", [])
                          if gate.get("gate_name") == "FRESHNESS"), {})
        value = freshness.get("value")
        age = _number(value.get("quote_age_hours")) if isinstance(value, dict) else None
        if age is not None and age >= 0:
            quote_ages.append(age)
        if isinstance(value, dict) and value.get("strictly_before_tip") is True:
            strictly_before_tip += 1
        if row.get("published_before_tip") is True:
            published_before_tip += 1
        if (isinstance(value, dict) and value.get("strictly_before_tip") is True
                and row.get("published_before_tip") is True):
            published_and_strict += 1
    close_distribution = _distribution(close_values)
    quote_distribution = _distribution(quote_ages)
    return {
        "evaluations": len(rows),
        "seconds_to_close": close_distribution,
        "quote_age_hours": quote_distribution,
        "median_seconds_to_close": close_distribution["median"],
        "median_quote_age_hours": quote_distribution["median"],
        "strictly_before_tip": strictly_before_tip,
        "published_before_tip": published_before_tip,
        "strictly_before_tip_with_published_flag": published_and_strict,
        "basis": "stored pre-event timestamps and FRESHNESS quote age; missing values are not imputed",
    }


def gate_summary(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Gate pass/fail and positive-EV rejection diagnostics from stored rows."""
    rows = list(records)
    by_gate: dict[str, dict[str, Any]] = {}
    for row in rows:
        for gate in row.get("gates", []):
            name = str(gate.get("gate_name") or "unknown")
            bucket = by_gate.setdefault(name, {
                "gate": name, "evaluated": 0, "passed": 0, "failed": 0,
                "invalid": 0, "failed_positive_ev": 0,
            })
            bucket["evaluated"] += 1
            passed_value = gate.get("passed")
            if not isinstance(passed_value, bool):
                bucket["invalid"] += 1
            passed = passed_value is True
            bucket["passed"] += int(passed)
            bucket["failed"] += int(not passed)
            ev = _number(row.get("ev_per_contract"))
            if not passed and ev is not None and ev > 0:
                bucket["failed_positive_ev"] += 1
    for bucket in by_gate.values():
        bucket["pass_rate"] = bucket["passed"] / bucket["evaluated"] if bucket["evaluated"] else None
        bucket["failed_positive_ev_rate"] = (
            bucket["failed_positive_ev"] / bucket["failed"] if bucket["failed"] else None
        )
    return {
        "evaluations": len(rows),
        "by_gate": [by_gate[name] for name in sorted(by_gate)],
        "failed_gate_counts": dict(Counter(
            name for row in rows for name in row.get("failed_gates", [])
        )),
        "gate_count_distribution": dict(Counter(
            int(row.get("gates_total") or 0) for row in rows
        )),
        "basis": "stored gates; invalid/non-boolean states fail closed; no threshold was changed after inspecting outcomes",
    }
