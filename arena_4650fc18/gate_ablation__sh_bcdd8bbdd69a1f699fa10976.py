"""Paper-only, chronological gate-ablation research for SaveHumanity.

The module is intentionally independent of the trading client and of the
canonical SQLite writer.  It can read a JSON/JSONL record set or open the
canonical database read-only.  It never places, cancels, or modifies an order.

Evidence model
--------------
``outcome_verified`` means a yes/no outcome is supported by an official final
(or an explicitly verified result feed).  ``settled_pick`` additionally means
that an actual position was settled.  A counterfactual selection of a rejected
signal can be scored against a verified outcome, but is labelled as paper
research and is never counted as an actual settled pick.

Policy model
------------
The baseline is the frozen ten-gate policy: ten distinct gates, at least 75%
passed, and all hard gates passed.  A single-gate ablation *drops* one
non-hard gate and requires the remaining nine distinct gates.  PROVENANCE and
RISK_LIMITS cannot be ablated.  No threshold is fitted on a test fold and no
recommendation is automatically applied.  A new frozen pre-registration is
required before any executable variant could be used.

The decision log-loss is a counterfactual calibration metric: for each
verified record, use the model probability when the policy selects it and the
market probability otherwise.  It is not presented as realised trading PnL.
Actual/counterfactual trade PnL is reported separately with coverage and
sample-size caveats.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

BASE_STRATEGY_ID = "SH-SIM-GATE-v1"
HARD_GATES = frozenset({"PROVENANCE", "RISK_LIMITS"})
DEFAULT_MIN_SETTLED = 100
DEFAULT_MIN_TRAIN = 50
DEFAULT_FOLD_SIZE = 25
DEFAULT_GATE_COUNT = 10
DEFAULT_FEE_RATE = 0.07
EPSILON = 1e-12


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def sha256_value(value: Any) -> str:
    return hashlib.sha256(_json_bytes(value)).hexdigest()


def _float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in {"1", "true", "yes", "y", "pass", "passed", "settled", "verified"}


def _timestamp(value: Any) -> float | None:
    number = _float(value)
    if number is not None:
        return number
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    except (TypeError, ValueError):
        return None


def _outcome_yes(value: Any) -> bool | None:
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"yes", "true", "1", "win", "won"}:
        return True
    if text in {"no", "false", "0", "loss", "lost"}:
        return False
    return None


def _side_outcome_to_yes(outcome_side: bool | None, side: str) -> bool | None:
    if outcome_side is None:
        return None
    return bool(outcome_side) if side == "yes" else not bool(outcome_side)


def _normalise_gates(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if isinstance(raw, dict):
        raw = [{"gate_name": key, "passed": value} for key, value in raw.items()]
    if not isinstance(raw, (list, tuple)):
        return []
    result = []
    for item in raw:
        if isinstance(item, str):
            result.append({"gate_name": item, "passed": False})
            continue
        if not isinstance(item, dict):
            continue
        name = item.get("gate_name") or item.get("name") or item.get("gate_id")
        if name is None:
            continue
        passed = item.get("passed")
        if passed is None:
            status = str(item.get("status") or "").upper()
            passed = status in {"PASS", "PASSED", "TRUE", "1"}
        result.append({"gate_name": str(name), "passed": _bool(passed),
                       "value": item.get("value"), "detail": item.get("detail") or item.get("reasoning")})
    return result


def prepare_record(record: dict[str, Any], index: int = 0, *, unit_usd: float = 10.0,
                   fee_rate: float = DEFAULT_FEE_RATE) -> dict[str, Any]:
    """Normalise one input row without changing the caller's dictionary.

    Probability fields are probabilities of the recorded ``side`` (YES or NO),
    not automatically home probabilities.  This avoids the common NO-side
    inversion bug.  Missing sides are labelled as assumed YES and surfaced in
    the audit metadata rather than silently treated as verified semantics.
    """
    if not isinstance(record, dict):
        raise TypeError(f"record {index} must be an object")
    out = dict(record)
    out["record_id"] = str(record.get("record_id") or record.get("signal_id")
                           or record.get("trade_id") or record.get("id") or f"row-{index}")
    out["ts"] = _timestamp(record.get("ts") if "ts" in record else record.get("timestamp")
                           if "timestamp" in record else record.get("placed_at"))
    side = str(record.get("side") or "yes").strip().lower()
    out["side"] = side if side in {"yes", "no"} else "yes"
    out["side_assumed"] = side not in {"yes", "no"} or "side" not in record
    out["gates"] = _normalise_gates(record.get("gates") if "gates" in record else record.get("validation_gates"))
    out["model_prob"] = _float(record.get("model_prob", record.get("p_model")))
    out["market_prob"] = _float(record.get("market_prob", record.get("p_market")))
    out["price_usd"] = _float(record.get("price_usd", record.get("price_dollars")))
    out["invalid_probability_fields"] = []
    for field in ("model_prob", "market_prob", "price_usd"):
        value = out[field]
        if value is not None and not 0.0 <= value <= 1.0:
            out["invalid_probability_fields"].append(field)
            out[field] = None
    out["contracts"] = _float(record.get("contracts"))
    out["units"] = _float(record.get("units"))
    out["strategy_id"] = str(record.get("strategy_id") or BASE_STRATEGY_ID)
    out["event_type"] = str(record.get("event_type") or record.get("category") or record.get("event_family") or "Other")
    out["source"] = str(record.get("source") or record.get("data_source") or "unknown")
    out["decision"] = str(record.get("decision") or record.get("source_decision") or "")
    out["decision_reason"] = str(record.get("decision_reason") or record.get("reason") or "")
    out["trade_id"] = record.get("trade_id")
    out["status"] = str(record.get("status") or record.get("trade_status") or "").lower()

    explicit_outcome = record.get("outcome_yes") if "outcome_yes" in record else None
    if explicit_outcome is None and "outcome_side" in record:
        explicit_outcome = _side_outcome_to_yes(_outcome_yes(record.get("outcome_side")), out["side"])
    if explicit_outcome is None and "won" in record:
        explicit_outcome = _side_outcome_to_yes(_outcome_yes(record.get("won")), out["side"])
    if explicit_outcome is None and "outcome" in record:
        raw_outcome = record.get("outcome")
        text = str(raw_outcome).strip().lower() if raw_outcome is not None else ""
        if text in {"win", "won", "loss", "lost"}:
            explicit_outcome = _side_outcome_to_yes(text in {"win", "won"}, out["side"])
        elif text in {"push", "void", "cancelled", "canceled"}:
            explicit_outcome = None
        else:
            explicit_outcome = _outcome_yes(raw_outcome)
    out["outcome_yes"] = _outcome_yes(explicit_outcome)

    status_settled = out["status"] == "settled"
    verified_final = _bool(record.get("verified") or record.get("verified_final")
                           or record.get("game_verified"))
    explicit_settled = record.get("settled_pick", record.get("verified_settled"))
    out["settled_pick"] = (_bool(explicit_settled) if explicit_settled is not None
                           else bool(status_settled and verified_final and out["outcome_yes"] is not None))
    out["outcome_verified"] = _bool(record.get("outcome_verified")) or bool(
        out["outcome_yes"] is not None and (out["settled_pick"] or verified_final))
    out["verified_settled"] = out["settled_pick"]  # backwards-compatible alias
    out["is_pick"] = _bool(record.get("is_pick")) if "is_pick" in record else bool(
        out["trade_id"] is not None or status_settled or out["decision"].upper() in {"BET", "TRADE"})
    out["provenance_ok"] = _bool(record.get("provenance_ok")) or any(
        g["gate_name"] == "PROVENANCE" and g["passed"] for g in out["gates"])
    out["unit_usd"] = float(unit_usd)
    out["fee_rate"] = float(fee_rate)
    out["contracts_source"] = "recorded"
    if out["contracts"] is None or out["contracts"] <= 0:
        if out["units"] is not None and out["units"] > 0 and out["price_usd"] and out["price_usd"] > 0:
            out["contracts"] = float(math.floor(out["units"] * out["unit_usd"] / out["price_usd"]))
            out["contracts_source"] = "standardized_1_unit_ladder"
        else:
            # A one-contract counterfactual makes rejected-signal research
            # possible, but is explicitly not an execution size.
            out["contracts"] = 1.0 if out["price_usd"] and 0 < out["price_usd"] < 1 else 0.0
            out["contracts_source"] = "one_contract_counterfactual"
    return out


def prepare_records(records: Iterable[dict[str, Any]], *, unit_usd: float = 10.0,
                    fee_rate: float = DEFAULT_FEE_RATE) -> list[dict[str, Any]]:
    return [prepare_record(r, i, unit_usd=unit_usd, fee_rate=fee_rate) for i, r in enumerate(records)]


def policy_decision(record: dict[str, Any], *, min_gate_fraction: float = 0.75,
                    hard_gates: frozenset[str] = HARD_GATES, ablate: str | None = None,
                    expected_gate_count: int = DEFAULT_GATE_COUNT) -> dict[str, Any]:
    """Evaluate the frozen policy or one explicitly named non-hard ablation."""
    if ablate is not None and ablate in hard_gates:
        raise ValueError(f"hard gate {ablate!r} cannot be ablated")
    gates = record.get("gates") if isinstance(record, dict) else []
    gates = _normalise_gates(gates)
    names = [g["gate_name"] for g in gates]
    unique_names = set(names)
    if ablate is not None:
        unique_names.discard(ablate)
    expected = expected_gate_count - (1 if ablate is not None else 0)
    # Check duplicates before converting to a dictionary.  An ablation is
    # valid only when the original row had the full distinct gate set and the
    # requested gate was actually present to drop.
    complete = (len(gates) == len(names) and len(names) == len(set(names))
                and len(unique_names) == expected
                and (ablate is None or ablate in names))
    by_name = {g["gate_name"]: g for g in gates}
    evaluated = [g for g in gates if g["gate_name"] in unique_names]
    passed = sum(1 for g in evaluated if g["passed"])
    fraction = passed / len(evaluated) if evaluated else 0.0
    hard_ok = all(name in by_name and by_name[name]["passed"] and name in unique_names for name in hard_gates)
    threshold_ok = complete and fraction >= min_gate_fraction
    decision = "BET" if threshold_ok and hard_ok else "REJECT"
    failed = sorted(g["gate_name"] for g in evaluated if not g["passed"])
    missing_hard = sorted(name for name in hard_gates if name not in by_name or not by_name[name]["passed"])
    return {
        "decision": decision,
        "n_pass": passed,
        "n_evaluated": len(evaluated),
        "fraction": fraction,
        "complete": complete,
        "hard_ok": hard_ok,
        "threshold_met": threshold_ok,
        "failed_gates": failed,
        "missing_or_failed_hard_gates": missing_hard,
        "ablated_gate": ablate,
        "reason": (f"{decision}: {passed}/{len(evaluated)} gates passed ({fraction:.1%}); "
                   f"complete={complete}; hard_ok={hard_ok}; failed={failed or 'none'}; "
                   f"ablated={ablate or 'none'}"),
    }


def _side_probability(probability: float | None, side: str) -> float | None:
    # Input probabilities are already side probabilities.  Keep this helper
    # explicit so future adapters cannot accidentally invert NO-side rows.
    return probability if probability is not None and 0.0 <= probability <= 1.0 else None


def log_loss(probability: float, outcome: bool | int) -> float:
    p = min(1.0 - EPSILON, max(EPSILON, float(probability)))
    y = 1.0 if outcome else 0.0
    return -(y * math.log(p) + (1.0 - y) * math.log(1.0 - p))


def brier(probability: float, outcome: bool | int) -> float:
    return (float(probability) - (1.0 if outcome else 0.0)) ** 2


def _mean(values: Sequence[float]) -> float | None:
    return statistics.fmean(values) if values else None


def wilson_interval(wins: int, n: int, z: float = 1.959963984540054) -> list[float] | None:
    if n <= 0:
        return None
    p = wins / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [round(max(0.0, centre - radius), 6), round(min(1.0, centre + radius), 6)]


def resolve_pnl(record: dict[str, Any], outcome_side: bool) -> dict[str, Any]:
    """Return recorded or transparently estimated paper PnL for one position."""
    price = _float(record.get("price_usd"))
    contracts = _float(record.get("contracts"))
    # Recorded PnL is settlement evidence only for an actual settled pick.
    # An early exit can carry a preliminary PnL while lacking a verified
    # outcome; never recycle that number as a settled research result.
    recorded = _float(record.get("pnl_usd")) if record.get("settled_pick") else None
    if recorded is not None:
        return {"pnl_usd": recorded, "stake_usd": (price or 0.0) * (contracts or 0.0),
                "pnl_source": "recorded_verified_pnl", "fees_usd": None}
    if price is None or contracts is None or not (0 < price < 1) or contracts <= 0:
        return {"pnl_usd": None, "stake_usd": None, "pnl_source": "unavailable", "fees_usd": None}
    stake = price * contracts
    gross = contracts * (1 - price) if outcome_side else -contracts * price
    fees = float(record.get("fee_rate") or DEFAULT_FEE_RATE) * contracts * price * (1 - price)
    return {"pnl_usd": gross - fees, "stake_usd": stake,
            "pnl_source": "counterfactual_formula_approx_fees", "fees_usd": fees}


def evaluate_policy(records: Sequence[dict[str, Any]], *, policy: str = "baseline",
                    ablate: str | None = None, min_gate_fraction: float = 0.75,
                    hard_gates: frozenset[str] = HARD_GATES,
                    fold_id: str | None = None) -> list[dict[str, Any]]:
    """Evaluate decisions and retain a row-level audit for every input record."""
    audit = []
    for record in records:
        decision = policy_decision(record, min_gate_fraction=min_gate_fraction,
                                   hard_gates=hard_gates, ablate=ablate)
        selected = decision["decision"] == "BET"
        side = record["side"]
        outcome_yes = record.get("outcome_yes")
        outcome_side = (bool(outcome_yes) if side == "yes" else not bool(outcome_yes)) \
            if outcome_yes is not None else None
        model_p = _side_probability(record.get("model_prob"), side)
        market_p = _side_probability(record.get("market_prob"), side)
        if market_p is None and record.get("price_usd") is not None:
            market_p = _side_probability(record["price_usd"], side)
        pnl = resolve_pnl(record, outcome_side) if outcome_side is not None else {
            "pnl_usd": None, "stake_usd": None, "pnl_source": "unsettled", "fees_usd": None}
        audit.append({
            "policy": policy,
            "fold_id": fold_id,
            "record_id": record["record_id"],
            "ts": record.get("ts"),
            "strategy_id": record.get("strategy_id"),
            "event_type": record.get("event_type"),
            "side": side,
            "selected": selected,
            "decision": decision,
            "outcome_yes": outcome_yes,
            "outcome_side": outcome_side,
            "outcome_verified": bool(record.get("outcome_verified")),
            "settled_pick": bool(record.get("settled_pick")),
            "is_pick": bool(record.get("is_pick")),
            "counterfactual": bool(selected and record.get("outcome_verified") and not record.get("settled_pick")),
            "model_prob": model_p,
            "market_prob": market_p,
            "price_usd": record.get("price_usd"),
            "contracts": record.get("contracts"),
            "contracts_source": record.get("contracts_source"),
            "pnl_usd": pnl["pnl_usd"],
            "stake_usd": pnl["stake_usd"],
            "pnl_source": pnl["pnl_source"],
            "fees_usd": pnl["fees_usd"],
            "gate_pass_fraction": decision["fraction"],
            "source": record.get("source"),
        })
    return audit


def _trade_metrics(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    settled = [r for r in rows if r.get("outcome_verified") and r.get("outcome_side") is not None
               and r.get("pnl_usd") is not None and r.get("stake_usd") is not None]
    pnl_values = [float(r["pnl_usd"]) for r in settled]
    stakes = [float(r["stake_usd"]) for r in settled]
    wins = sum(1 for r in settled if bool(r["outcome_side"]))
    positive = sum(1 for value in pnl_values if value > 0)
    stake = sum(stakes)
    pnl = sum(pnl_values)
    return {
        "n_selected": sum(1 for r in rows if r.get("selected")),
        "n_paper_settled": len(settled),
        "n_actual_settled_picks": sum(1 for r in settled if r.get("settled_pick")),
        "n_counterfactual": sum(1 for r in settled if r.get("counterfactual")),
        "pnl_usd": round(pnl, 8),
        "stake_usd": round(stake, 8),
        "roi": round(pnl / stake, 8) if stake > 0 else None,
        "outcome_win_rate": round(wins / len(settled), 8) if settled else None,
        "positive_pnl_rate": round(positive / len(settled), 8) if settled else None,
        "win_rate_wilson95": wilson_interval(wins, len(settled)),
    }


def aggregate_audit(audit: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate one policy without averaging away fold/sample size."""
    rows = list(audit)
    decision_rows = []
    market_rows = []
    model_rows = []
    for row in rows:
        if not row.get("outcome_verified") or row.get("outcome_side") is None:
            continue
        outcome = row["outcome_side"]
        market = row.get("market_prob")
        model = row.get("model_prob")
        if market is not None:
            market_rows.append(log_loss(market, outcome))
            model_rows.append(log_loss(model, outcome)) if model is not None else None
        # No-trade records use the market benchmark; selected records use the
        # model.  This makes the metric comparable across different ablations.
        chosen = model if row.get("selected") else market
        if chosen is not None:
            decision_rows.append(log_loss(chosen, outcome))
    selected_rows = [r for r in rows if r.get("selected")]
    selected_decision_rows = []
    selected_market_rows = []
    selected_brier = []
    market_brier = []
    for row in selected_rows:
        if not row.get("outcome_verified") or row.get("outcome_side") is None:
            continue
        outcome = row["outcome_side"]
        if row.get("model_prob") is not None:
            selected_decision_rows.append(log_loss(row["model_prob"], outcome))
            selected_brier.append(brier(row["model_prob"], outcome))
        if row.get("market_prob") is not None:
            selected_market_rows.append(log_loss(row["market_prob"], outcome))
            market_brier.append(brier(row["market_prob"], outcome))
    all_market_brier = [brier(r["market_prob"], r["outcome_side"]) for r in rows
                        if r.get("outcome_verified") and r.get("outcome_side") is not None
                        and r.get("market_prob") is not None]
    all_model_brier = [brier(r["model_prob"], r["outcome_side"]) for r in rows
                       if r.get("outcome_verified") and r.get("outcome_side") is not None
                       and r.get("model_prob") is not None]
    metrics = {
        "policy": rows[0]["policy"] if rows else None,
        "n_records": len(rows),
        "n_verified_outcomes": sum(1 for r in rows if r.get("outcome_verified") and r.get("outcome_side") is not None),
        "n_decision_logloss": len(decision_rows),
        "decision_log_loss": _mean(decision_rows),
        "market_log_loss_all_records": _mean(market_rows),
        "model_log_loss_all_records": _mean(model_rows),
        "model_brier_all_records": _mean(all_model_brier),
        "market_brier_all_records": _mean(all_market_brier),
        "selected_model_log_loss": _mean(selected_decision_rows),
        "selected_market_log_loss": _mean(selected_market_rows),
        "selected_model_brier": _mean(selected_brier),
        "selected_market_brier": _mean(market_brier),
        "mean_gate_pass_fraction": _mean([float(r["gate_pass_fraction"]) for r in rows]),
    }
    metrics.update(_trade_metrics(rows))
    # Round only presentation fields; calculations above retain full precision.
    for key in ("decision_log_loss", "market_log_loss_all_records", "model_log_loss_all_records",
                "model_brier_all_records", "market_brier_all_records", "selected_model_log_loss",
                "selected_market_log_loss", "selected_model_brier", "selected_market_brier",
                "mean_gate_pass_fraction"):
        if metrics[key] is not None:
            metrics[key] = round(metrics[key], 8)
    by_event = {}
    by_strategy = {}
    for key, destination in (("event_type", by_event), ("strategy_id", by_strategy)):
        groups: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            groups.setdefault(str(row.get(key) or "Other"), []).append(row)
        for name, group in groups.items():
            destination[name] = _trade_metrics(group)
    metrics["by_event_type"] = by_event
    metrics["by_strategy"] = by_strategy
    return metrics


def chronological_folds(records: Sequence[dict[str, Any]], *, min_train: int = DEFAULT_MIN_TRAIN,
                        fold_size: int = DEFAULT_FOLD_SIZE) -> list[dict[str, Any]]:
    """Return expanding-window folds; test rows are strictly after train rows."""
    if min_train < 1 or fold_size < 1:
        raise ValueError("min_train and fold_size must be positive")
    # Rows without a trustworthy timestamp cannot establish chronological
    # ordering.  Keep them in descriptive diagnostics, but never in a fold.
    timestamped = [r for r in records if r.get("ts") is not None]
    ordered = sorted(timestamped, key=lambda r: (float(r["ts"]), str(r.get("record_id"))))
    folds = []
    for start in range(min_train, len(ordered), fold_size):
        test = ordered[start:start + fold_size]
        if not test:
            continue
        train = ordered[:start]
        folds.append({
            "fold_id": f"fold-{len(folds) + 1:03d}",
            "train": train,
            "test": test,
            "train_n": len(train),
            "test_n": len(test),
            "train_end_ts": train[-1].get("ts") if train else None,
            "test_start_ts": test[0].get("ts"),
            "test_end_ts": test[-1].get("ts"),
        })
    return folds


def gate_diagnostics(records: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Descriptive pass/fail outcome statistics for every observed gate."""
    names = sorted({g["gate_name"] for r in records for g in r.get("gates", [])})
    output = []
    for name in names:
        groups = {"PASS": [], "FAIL": []}
        for record in records:
            if not record.get("outcome_verified") or record.get("outcome_yes") is None:
                continue
            for gate in record.get("gates", []):
                if gate["gate_name"] == name:
                    groups["PASS" if gate["passed"] else "FAIL"].append(record)
                    break
        entry: dict[str, Any] = {"gate_name": name, "hard_gate": name in HARD_GATES}
        for label, group in groups.items():
            outcomes = [bool(r["outcome_yes"]) if r["side"] == "yes" else not bool(r["outcome_yes"])
                        for r in group]
            model_ll = [log_loss(r["model_prob"], outcome) for r, outcome in zip(group, outcomes)
                        if r.get("model_prob") is not None]
            market_ll = [log_loss(r["market_prob"] if r.get("market_prob") is not None else r.get("price_usd"), outcome)
                         for r, outcome in zip(group, outcomes)
                         if (r.get("market_prob") if r.get("market_prob") is not None else r.get("price_usd")) is not None]
            entry[label.lower()] = {
                "n": len(group),
                "outcome_win_rate": round(statistics.fmean(outcomes), 8) if outcomes else None,
                "model_log_loss": round(statistics.fmean(model_ll), 8) if model_ll else None,
                "market_log_loss": round(statistics.fmean(market_ll), 8) if market_ll else None,
            }
        entry["pass_minus_fail_model_log_loss"] = (
            round(entry["pass"]["model_log_loss"] - entry["fail"]["model_log_loss"], 8)
            if entry["pass"]["model_log_loss"] is not None and entry["fail"]["model_log_loss"] is not None else None)
        output.append(entry)
    return output


def _delta(numeric_a: float | None, numeric_b: float | None) -> float | None:
    if numeric_a is None or numeric_b is None:
        return None
    return round(numeric_a - numeric_b, 8)


def _input_summary(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    synthetic = [r for r in records if "synthetic" in str(r.get("source", "")).lower()
                 or "seed" in str(r.get("source", "")).lower()]
    return {
        "records": len(records),
        "verified_outcomes": sum(1 for r in records if r.get("outcome_verified") and r.get("outcome_yes") is not None),
        "settled_picks": sum(1 for r in records if r.get("settled_pick") and r.get("outcome_yes") is not None),
        "picks": sum(1 for r in records if r.get("is_pick")),
        "provenance_ok": sum(1 for r in records if r.get("provenance_ok")),
        "synthetic_or_seed_records": len(synthetic),
        "missing_timestamps": sum(1 for r in records if r.get("ts") is None),
        "trade_records": sum(1 for r in records if r.get("trade_id") is not None),
        "closed_or_early_exit_without_verified_outcome": sum(
            1 for r in records if r.get("status") in {"closed", "settled"}
            and not r.get("outcome_verified")),
        "recorded_pnl_without_settled_pick": sum(
            1 for r in records if _float(r.get("pnl_usd")) is not None and not r.get("settled_pick")),
        "input_sha256": sha256_value(records),
    }


def _decision_audit(records: Sequence[dict[str, Any]], gate_names: Sequence[str]) -> list[dict[str, Any]]:
    result = []
    for record in records:
        variants = {}
        for gate in gate_names:
            decision = policy_decision(record, ablate=gate)
            variants[gate] = {"decision": decision["decision"], "reason": decision["reason"]}
        result.append({
            "record_id": record["record_id"], "ts": record.get("ts"),
            "strategy_id": record.get("strategy_id"), "event_type": record.get("event_type"),
            "source_decision": record.get("decision"), "source_reason": record.get("decision_reason"),
            "baseline": policy_decision(record), "variants": variants,
            "outcome_yes": record.get("outcome_yes"), "outcome_verified": record.get("outcome_verified"),
            "settled_pick": record.get("settled_pick"), "source": record.get("source"),
            "gates": record.get("gates", []),
        })
    return result


def make_preregistration(records: Sequence[dict[str, Any]], gate_names: Sequence[str], *,
                         frozen_at: str | None = None) -> dict[str, Any]:
    """Create a research-only frozen spec; this is not an executable strategy."""
    frozen_at = frozen_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    spec = {
        "strategy_id": "SH-STRAT-006-gate-ablation-paper-v1",
        "base_strategy_id": BASE_STRATEGY_ID,
        "status": "RESEARCH_ONLY_NOT_EXECUTABLE",
        "paper_only": True,
        "live_execution": False,
        "frozen_at_utc": frozen_at,
        "hypothesis": "Dropping one non-hard validation gate changes out-of-sample decision log-loss and paper ROI without weakening provenance or risk controls.",
        "universe": sorted({str(r.get("event_type") or "Other") for r in records}),
        "signal": "Chronological walk-forward evaluation of the frozen ten-gate policy and single-gate drop variants.",
        "thresholds": {"baseline_gate_count": DEFAULT_GATE_COUNT, "baseline_min_pass_fraction": 0.75,
                       "ablation_gate_count": DEFAULT_GATE_COUNT - 1, "hard_gates": sorted(HARD_GATES),
                       "ablatable_gates": sorted(gate_names)},
        "settlement_rule_exact": "Official verified yes/no outcome only; synthetic fixtures never settle a live claim; no orders are placed.",
        "input_sha256": sha256_value(records),
        "amendment_rule": "Any executable threshold change requires a new strategy_id and a newly frozen pre-registration.",
    }
    spec["payload_sha256"] = sha256_value(spec)
    return spec


def run_ablation(records: Iterable[dict[str, Any]], *, min_settled: int = DEFAULT_MIN_SETTLED,
                 min_train: int = DEFAULT_MIN_TRAIN, fold_size: int = DEFAULT_FOLD_SIZE,
                 unit_usd: float = 10.0, fee_rate: float = DEFAULT_FEE_RATE,
                 source: str = "memory", frozen_at: str | None = None) -> dict[str, Any]:
    """Run the complete paper-only ablation and return JSON-serialisable evidence."""
    raw_records = [dict(r) for r in records]
    prepared = prepare_records(raw_records, unit_usd=unit_usd, fee_rate=fee_rate)
    summary = _input_summary(prepared)
    gate_names = sorted({g["gate_name"] for r in prepared for g in r.get("gates", [])} - set(HARD_GATES))
    result: dict[str, Any] = {
        "status": "INSUFFICIENT_SAMPLE",
        "paper_only": True,
        "live_execution": False,
        "base_strategy_id": BASE_STRATEGY_ID,
        "source": source,
        "generated_at_utc": frozen_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "input": summary,
        "requirements": {"min_settled_picks": min_settled, "min_train": min_train, "fold_size": fold_size},
        "hard_gates_non_ablatable": sorted(HARD_GATES),
        "gate_diagnostics": gate_diagnostics(prepared),
        "recommendations": [],
        "preregistration": make_preregistration(prepared, gate_names, frozen_at=frozen_at),
        "limitations": [
            "No orders or shared database writes are performed.",
            "Counterfactual selections are not actual trades and use approximate fees unless recorded PnL is supplied.",
            "Descriptive gate statistics are not evidence for changing a frozen strategy.",
        ],
    }
    if summary["settled_picks"] < min_settled:
        result["reason"] = (f"Only {summary['settled_picks']} actual settled picks with verified outcomes; "
                            f"{min_settled} required before ablation conclusions or threshold proposals.")
        result["decision_audit"] = _decision_audit(prepared, gate_names)
        return result

    folds = chronological_folds(prepared, min_train=min_train, fold_size=fold_size)
    if not folds:
        result["reason"] = (f"Enough settled picks exist, but {len(prepared)} timestamped records do not form "
                            f"a walk-forward fold with min_train={min_train} and fold_size={fold_size}.")
        result["decision_audit"] = _decision_audit(prepared, gate_names)
        return result

    policies = [("baseline", None)] + [(f"ablate:{gate}", gate) for gate in gate_names]
    audits: dict[str, list[dict[str, Any]]] = {name: [] for name, _ in policies}
    fold_summaries = []
    test_records = []
    for fold in folds:
        test_records.extend(fold["test"])
        fold_entry = {key: fold[key] for key in ("fold_id", "train_n", "test_n", "train_end_ts",
                                                   "test_start_ts", "test_end_ts")}
        fold_entry["policies"] = {}
        for policy, ablate in policies:
            fold_audit = evaluate_policy(fold["test"], policy=policy, ablate=ablate, fold_id=fold["fold_id"])
            audits[policy].extend(fold_audit)
            fold_entry["policies"][policy] = aggregate_audit(fold_audit)
        fold_summaries.append(fold_entry)

    overall = {policy: aggregate_audit(audits[policy]) for policy, _ in policies}
    baseline = overall["baseline"]
    comparisons = []
    for gate in gate_names:
        variant = overall[f"ablate:{gate}"]
        comparisons.append({
            "gate_name": gate,
            "hard_gate": False,
            "delta_decision_log_loss": _delta(variant["decision_log_loss"], baseline["decision_log_loss"]),
            "delta_selected_model_log_loss": _delta(variant["selected_model_log_loss"], baseline["selected_model_log_loss"]),
            "delta_pnl_usd": _delta(variant["pnl_usd"], baseline["pnl_usd"]),
            "delta_roi": _delta(variant["roi"], baseline["roi"]),
            "delta_n_paper_settled": variant["n_paper_settled"] - baseline["n_paper_settled"],
            "variant": variant,
        })
    comparisons.sort(key=lambda row: (row["delta_decision_log_loss"] is None,
                                      row["delta_decision_log_loss"] if row["delta_decision_log_loss"] is not None else 0.0))
    recommendations = []
    if len(folds) >= 2:
        for row in comparisons:
            delta = row["delta_decision_log_loss"]
            if delta is not None and delta < -0.01 and row["variant"]["n_paper_settled"] >= min_settled:
                recommendations.append({
                    "status": "PROPOSED_REVIEW_ONLY",
                    "gate_name": row["gate_name"],
                    "evidence": f"Decision log-loss delta {delta:+.6f} vs frozen baseline on held-out folds.",
                    "required_action": "Create and freeze a new strategy_id pre-registration; do not edit the baseline.",
                    "auto_applied": False,
                })
    result.update({
        "status": "COMPLETED_PAPER_ONLY",
        "reason": "Chronological held-out folds completed; no executable change was made.",
        "folds": fold_summaries,
        "baseline": baseline,
        "ablations": comparisons,
        "recommendations": recommendations,
        "decision_audit": _decision_audit(prepared, gate_names),
        "preregistration": make_preregistration(prepared, gate_names, frozen_at=frozen_at),
        "questions": [
            "Which individual gate has the largest held-out decision log-loss effect after accounting for selection coverage?",
            "Does the effect persist across sports, event types, and time folds rather than one lucky fold?",
            "Are counterfactual PnL differences larger than fee, spread, and sample-size uncertainty?",
            "What new pre-registration and minimum sample would be required before any variant could execute?",
        ],
    })
    return result


def load_records(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSON array/object or JSONL file without executing any content."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    value = json.loads(text)
    if isinstance(value, dict):
        value = value.get("records", value.get("signals", value.get("trades", [])))
    if not isinstance(value, list):
        raise ValueError("JSON input must be an array or contain a records/signals/trades array")
    return value


def _derive_official_outcome(row: dict[str, Any], conn: sqlite3.Connection) -> bool | None:
    """Conservatively derive a YES outcome from verified canonical finals.

    Only moneyline/total kinds with explicit side semantics are handled.  Player
    props require a separate verified box-score lookup and are deliberately
    left for a future adapter rather than guessed here.
    """
    if row.get("game_status") != "final" or not _bool(row.get("game_verified")):
        return None
    home_score, away_score = row.get("home_score"), row.get("away_score")
    if home_score is None or away_score is None:
        return None
    kind = str(row.get("market_kind") or "").lower()
    side_team = row.get("side_team")
    if kind in {"moneyline", "game", ""}:
        home, away = row.get("home_team"), row.get("away_team")
        if side_team not in {home, away}:
            return None
        home_won = float(home_score) > float(away_score)
        backed_home = side_team == home
        return (backed_home and home_won) or ((not backed_home) and not home_won)
    if kind == "total" and side_team in {"over", "under"} and row.get("line") is not None:
        total = float(home_score) + float(away_score)
        if total == float(row["line"]):
            return None
        return total > float(row["line"]) if side_team == "over" else total < float(row["line"])
    return None


def records_from_sqlite(db_path: str | Path) -> list[dict[str, Any]]:
    """Read canonical signals/gates/trades through a read-only SQLite URI."""
    path = Path(db_path).resolve()
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        gate_rows = conn.execute("SELECT signal_id,gate_name,passed,value,detail FROM validation_gates").fetchall()
        gates_by_signal: dict[int, list[dict[str, Any]]] = {}
        for gate in gate_rows:
            gates_by_signal.setdefault(gate["signal_id"], []).append(dict(gate))
        query = """
            SELECT s.id AS signal_id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side,
                   s.model_prob, s.market_prob, s.price_usd, s.ev_per_contract, s.units,
                   s.decision, s.decision_reason,
                   t.id AS trade_id, t.status AS trade_status, t.outcome AS trade_outcome,
                   t.pnl_usd, t.contracts, t.placed_at, t.settled_at,
                   g.status AS game_status, g.verified AS game_verified, g.home_score, g.away_score,
                   g.home_team, g.away_team, g.source AS game_source,
                   m.category, m.market_kind, m.side_team, m.line
            FROM signals s
            LEFT JOIN trades t ON t.signal_id=s.id
            LEFT JOIN games g ON g.game_id=s.game_id
            LEFT JOIN markets m ON m.ticker=s.ticker
            ORDER BY s.ts, s.id, t.id
        """
        records = []
        for raw in conn.execute(query):
            row = dict(raw)
            signal_id = row["signal_id"]
            side = str(row.get("side") or "yes").lower()
            outcome_yes = None
            if row.get("trade_outcome") is not None:
                text = str(row["trade_outcome"]).lower()
                if text in {"win", "won", "loss", "lost"}:
                    outcome_side = text in {"win", "won"}
                    outcome_yes = outcome_side if side == "yes" else not outcome_side
                else:
                    outcome_yes = _outcome_yes(row["trade_outcome"])
            if outcome_yes is None:
                outcome_yes = _derive_official_outcome(row, conn)
            actual_settled = bool(row.get("trade_id") is not None and row.get("trade_status") == "settled"
                                  and _bool(row.get("game_verified")) and row.get("game_status") == "final"
                                  and outcome_yes is not None)
            outcome_verified = bool(outcome_yes is not None and _bool(row.get("game_verified"))
                                    and row.get("game_status") == "final")
            source = row.get("game_source") or ("kalshi_demo" if row.get("trade_id") is not None else "canonical_sqlite")
            records.append({
                "record_id": f"signal-{signal_id}-trade-{row.get('trade_id') or 'none'}",
                "signal_id": signal_id, "trade_id": row.get("trade_id"), "ts": row.get("ts") or row.get("placed_at"),
                "game_id": row.get("game_id"), "ticker": row.get("ticker"), "strategy_id": row.get("strategy_id"),
                "side": side, "model_prob": row.get("model_prob"), "market_prob": row.get("market_prob"),
                "price_usd": row.get("price_usd"), "contracts": row.get("contracts"), "units": row.get("units"),
                "decision": row.get("decision"), "decision_reason": row.get("decision_reason"),
                "status": row.get("trade_status"), "outcome_yes": outcome_yes,
                "outcome_verified": outcome_verified, "settled_pick": actual_settled,
                "is_pick": row.get("trade_id") is not None or str(row.get("decision") or "").upper() in {"BET", "TRADE"},
                "verified": _bool(row.get("game_verified")), "provenance_ok": _bool(row.get("game_verified")),
                "event_type": row.get("category") or "Other", "source": source,
                # Preserve the raw value for the data-quality audit.  The
                # PnL resolver uses it as settlement evidence only when
                # settled_pick is true.
                "pnl_usd": row.get("pnl_usd"),
                "gates": gates_by_signal.get(signal_id, []),
            })
        return records
    finally:
        conn.close()


def render_markdown(result: dict[str, Any]) -> str:
    """Render a reviewable report with explicit insufficient-data labeling."""
    input_summary = result["input"]
    lines = [
        "# GATE ABLATION & WALK-FORWARD RESEARCH — PAPER ONLY",
        "",
        f"**Status: {result['status']}**  ",
        f"Source: `{result['source']}`  ",
        f"Generated: {result['generated_at_utc']}  ",
        f"Input SHA-256: `{input_summary['input_sha256']}`",
        "",
        "> **No orders were placed and no shared database was modified.** This report is research evidence, not a live trading signal.",
        "",
        "## Evidence inventory",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| Input records | {input_summary['records']} |",
        f"| Verified outcomes | {input_summary['verified_outcomes']} |",
        f"| Actual settled picks with verified outcomes | {input_summary['settled_picks']} |",
        f"| Records marked as picks | {input_summary['picks']} |",
        f"| Provenance-approved records | {input_summary['provenance_ok']} |",
        f"| Synthetic/seed-labelled records | {input_summary['synthetic_or_seed_records']} |",
        f"| Missing timestamps | {input_summary['missing_timestamps']} |",
        f"| Records linked to a trade | {input_summary.get('trade_records', 0)} |",
        f"| Closed/early-exit rows without a verified outcome | {input_summary.get('closed_or_early_exit_without_verified_outcome', 0)} |",
        f"| Recorded PnL without an actual settled pick | {input_summary.get('recorded_pnl_without_settled_pick', 0)} |",
        "",
        f"**Reason:** {result.get('reason', '—')}",
        "",
        "## Method and safety boundaries",
        "",
        "- Baseline: exactly ten distinct gates, at least 75% passed, and PROVENANCE + RISK_LIMITS passed.",
        "- Each ablation drops one non-hard gate and requires the remaining nine gates; hard gates cannot be removed.",
        "- Expanding-window folds are chronological. Test rows are never in their own training set.",
        "- Decision log-loss uses model probability for selected records and market probability for non-selected records; it is a counterfactual calibration metric, not realised PnL.",
        "- Paper PnL is separate from actual settled-pick PnL and uses approximate fees when no recorded PnL exists.",
        "- No threshold is auto-applied. Any executable change requires a new frozen strategy ID and pre-registration.",
        "",
    ]
    if result["status"] == "INSUFFICIENT_SAMPLE":
        lines += [
            "## Result",
            "",
            "**Insufficient evidence for a gate-ablation conclusion.** Descriptive diagnostics below are informational only; no trade or event-type ranking is promoted and no threshold is changed.",
            "",
        ]
    else:
        baseline = result["baseline"]
        lines += [
            "## Frozen baseline — held-out aggregate",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Records | {baseline['n_records']} |",
            f"| Verified outcomes | {baseline['n_verified_outcomes']} |",
            f"| Selected paper positions | {baseline['n_selected']} |",
            f"| Paper settled positions | {baseline['n_paper_settled']} |",
            f"| Actual settled picks in selected set | {baseline['n_actual_settled_picks']} |",
            f"| Counterfactual positions | {baseline['n_counterfactual']} |",
            f"| Decision log-loss | {baseline['decision_log_loss']} |",
            f"| Market log-loss (all records) | {baseline['market_log_loss_all_records']} |",
            f"| Paper PnL USD | {baseline['pnl_usd']} |",
            f"| Paper ROI | {baseline['roi']} |",
            f"| Outcome win rate | {baseline['outcome_win_rate']} |",
            "",
            "## Single-gate ablations (negative decision-log-loss delta is favorable)",
            "",
            "| Gate dropped | Δ decision log-loss | Δ paper PnL USD | Δ ROI | Paper settled n | Interpretation |",
            "|---|---:|---:|---:|---:|---|",
        ]
        for row in result["ablations"]:
            delta = row["delta_decision_log_loss"]
            interpretation = "insufficient comparable data" if delta is None else ("improves counterfactual calibration" if delta < 0 else "worsens counterfactual calibration")
            lines.append(f"| {row['gate_name']} | {delta if delta is not None else '—'} | {row['delta_pnl_usd'] if row['delta_pnl_usd'] is not None else '—'} | {row['delta_roi'] if row['delta_roi'] is not None else '—'} | {row['variant']['n_paper_settled']} | {interpretation} |")
        lines += ["", "## Walk-forward folds", "", "| Fold | Train n | Test n | Train end | Test start | Baseline decision LL |", "|---|---:|---:|---|---|---:|"]
        for fold in result["folds"]:
            lines.append(f"| {fold['fold_id']} | {fold['train_n']} | {fold['test_n']} | {fold['train_end_ts']} | {fold['test_start_ts']} | {fold['policies']['baseline']['decision_log_loss']} |")
        lines += ["", "## Review proposals (not applied)", ""]
        if result["recommendations"]:
            for recommendation in result["recommendations"]:
                lines.append(f"- **{recommendation['gate_name']}**: {recommendation['evidence']} {recommendation['required_action']}")
        else:
            lines.append("- No proposal met the pre-registered review rule. This is not a recommendation to keep every gate; collect more held-out evidence.")
        lines += ["", "## Questions for the next research cycle", ""]
        lines += [f"{i}. {question}" for i, question in enumerate(result.get("questions", []), 1)]
        lines.append("")
    lines += [
        "## Descriptive gate diagnostics (not a tuning result)",
        "",
        "| Gate | Hard? | Pass n | Pass win rate | Fail n | Fail win rate | Pass−fail model LL |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for gate in result.get("gate_diagnostics", []):
        lines.append(f"| {gate['gate_name']} | {gate['hard_gate']} | {gate['pass']['n']} | {gate['pass']['outcome_win_rate']} | {gate['fail']['n']} | {gate['fail']['outcome_win_rate']} | {gate['pass_minus_fail_model_log_loss']} |")
    lines += [
        "",
        "## Flagged for review / limitations",
        "",
    ]
    lines += [f"- {item}" for item in result.get("limitations", [])]
    lines += [
        "- The repository's duplicate gate taxonomies must be reconciled before comparing G01…G10 labels with the canonical FRESHNESS…RISK_LIMITS names.",
        "- A closed early exit with PnL but no verified outcome is not a settled pick.",
        "- Synthetic fixtures are regression tests only and are never included in a live performance claim.",
        "",
        "## Questions to answer before performance can improve",
        "",
        "1. Obtain at least 100 actual settled picks with official verified outcomes, separated by strategy and event type.",
        "2. Reconcile gate taxonomies and preserve the exact gate evidence used at decision time.",
        "3. Measure fee and spread at executable fills, then repeat the same chronological folds.",
        "4. Require effects to replicate across at least two folds before proposing a new frozen strategy ID.",
        "",
    ]
    return "\n".join(lines)


def _content_name(logical: str, payload: bytes, extension: str) -> str:
    digest = hashlib.sha256(payload).hexdigest()[:24]
    return f"{logical}__sh-{digest}.{extension}"


def write_report(result: dict[str, Any], output_dir: str | Path) -> dict[str, str]:
    """Write content-addressed JSON, Markdown, and research-only spec files."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_payload = _json_bytes(result) + b"\n"
    markdown_payload = render_markdown(result).encode("utf-8")
    spec = result.get("preregistration")
    if spec is None:
        spec = make_preregistration([], [], frozen_at=result.get("generated_at_utc"))
    spec_payload = _json_bytes(spec) + b"\n"
    paths = {
        "json": output_dir / _content_name("gate_ablation_result", json_payload, "json"),
        "markdown": output_dir / _content_name("gate_ablation_report", markdown_payload, "md"),
        "preregistration": output_dir / _content_name("gate_ablation_preregistration", spec_payload, "json"),
    }
    paths["json"].write_bytes(json_payload)
    paths["markdown"].write_bytes(markdown_payload)
    paths["preregistration"].write_bytes(spec_payload)
    return {key: str(value) for key, value in paths.items()}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--input", help="JSON or JSONL records; mutually exclusive with --db")
    parser.add_argument("--db", help="canonical SQLite database, opened read-only")
    parser.add_argument("--output-dir", default="research/arena-4650fc18-gate-ablation")
    parser.add_argument("--min-settled", type=int, default=DEFAULT_MIN_SETTLED)
    parser.add_argument("--min-train", type=int, default=DEFAULT_MIN_TRAIN)
    parser.add_argument("--fold-size", type=int, default=DEFAULT_FOLD_SIZE)
    parser.add_argument("--unit-usd", type=float, default=10.0)
    parser.add_argument("--fee-rate", type=float, default=DEFAULT_FEE_RATE)
    args = parser.parse_args(argv)
    if bool(args.input) == bool(args.db):
        parser.error("choose exactly one of --input or --db")
    if args.db:
        records = records_from_sqlite(args.db)
        # Keep shareable artifacts repo-relative whenever the caller supplied
        # a relative path; never embed a sandbox-specific absolute path.
        source = f"sqlite:{Path(args.db).as_posix()}"
    else:
        records = load_records(args.input)
        source = f"file:{Path(args.input).as_posix()}"
    result = run_ablation(records, min_settled=args.min_settled, min_train=args.min_train,
                          fold_size=args.fold_size, unit_usd=args.unit_usd,
                          fee_rate=args.fee_rate, source=source)
    paths = write_report(result, args.output_dir)
    print(json.dumps({"status": result["status"], "reason": result.get("reason"),
                      "input": result["input"], "files": paths}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
