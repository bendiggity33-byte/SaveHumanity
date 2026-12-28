"""Deterministic, read-only paper replay for frozen Strategy Lab specs.

There is deliberately no order client in this module.  A position is a research
record only.  Settlement uses the resolution attached to the ticker after the
entry; all entry evidence and the spec hash are hashed before that outcome.
"""
from __future__ import annotations

import hashlib
import math
import statistics
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any, Iterable

from .data import Feature, Quote, Resolution, Signal, iso_utc, signals_for_resolution
from .specs import GATE_NAMES, HARD_GATES, StrategySpec, canonical_json, spec_sha256


GENESIS = "0" * 64


def _date_utc(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()


def _round(value: float | None, digits: int = 6) -> float | None:
    return None if value is None else round(float(value), digits)


def _mean(values: list[float]) -> float | None:
    return statistics.fmean(values) if values else None


def wilson_interval(wins: int, n: int, z: float = 1.959963984540054) -> list[float] | None:
    if n <= 0:
        return None
    p = wins / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [round(max(0.0, centre - radius), 6), round(min(1.0, centre + radius), 6)]


def _normal_ci(values: list[float]) -> list[float | None]:
    if not values:
        return [None, None]
    if len(values) == 1:
        return [values[0], values[0]]
    mean = statistics.fmean(values)
    sd = statistics.stdev(values)
    radius = 1.959963984540054 * sd / math.sqrt(len(values))
    return [mean - radius, mean + radius]


def _chain_append(chain: list[dict[str, Any]], kind: str, payload: dict[str, Any], ts: float) -> dict[str, Any]:
    previous = chain[-1]["entry_hash"] if chain else GENESIS
    payload_json = canonical_json(payload)
    entry_hash = hashlib.sha256(f"{previous}|{ts:.6f}|{kind}|{payload_json}".encode("utf-8")).hexdigest()
    entry = {
        "seq": len(chain) + 1,
        "ts": ts,
        "kind": kind,
        "payload": payload,
        "payload_json": payload_json,
        "prev_hash": previous,
        "entry_hash": entry_hash,
    }
    chain.append(entry)
    return entry


def verify_chain(chain: list[dict[str, Any]]) -> dict[str, Any]:
    previous = GENESIS
    for index, entry in enumerate(chain, 1):
        if entry.get("seq") != index or entry.get("prev_hash") != previous:
            return {"ok": False, "entries": len(chain), "first_bad_seq": index}
        if entry.get("payload_json") != canonical_json(entry.get("payload")):
            return {"ok": False, "entries": len(chain), "first_bad_seq": index}
        expected = hashlib.sha256(
            f"{previous}|{float(entry['ts']):.6f}|{entry['kind']}|{entry['payload_json']}".encode("utf-8")
        ).hexdigest()
        if entry.get("entry_hash") != expected:
            return {"ok": False, "entries": len(chain), "first_bad_seq": index}
        previous = entry["entry_hash"]
    return {"ok": True, "entries": len(chain), "first_bad_seq": None}


def _gate(name: str, passed: bool, value: Any, detail: str) -> dict[str, Any]:
    return {"gate_name": name, "passed": bool(passed), "value": value, "detail": detail}


def evaluate_gates(signal: Signal, spec: StrategySpec, resolution: Resolution,
                   portfolio: dict[str, Any]) -> dict[str, Any]:
    """Evaluate the selected gates; missing evidence fails closed.

    RISK_LIMITS is evaluated against the current paper portfolio, so replay is
    chronological and cannot use future entries to justify an earlier one.
    """
    t = spec.thresholds
    selected = set(spec.gate_names)
    results: list[dict[str, Any]] = []

    def add(name: str, passed: bool, value: Any, detail: str) -> None:
        if name in selected:
            results.append(_gate(name, passed, value, detail))

    timing_ok = math.isfinite(signal.ts) and signal.ts < resolution.detected_at
    add("ENTRY_TIMING", timing_ok,
        {"entry_ts": signal.ts, "resolution_observed_ts": resolution.detected_at},
        "entry timestamp must be strictly before the conservative resolution observation timestamp")
    verification = (resolution.raw or {}).get("verification") or {}
    verification_evidence = bool(
        resolution.verified
        and (verification.get("source_url") or (resolution.raw or {}).get("source_url"))
        and (verification.get("verified_at") or (resolution.raw or {}).get("settlement_ts"))
    )
    provenance_ok = (signal.source.startswith("kalshi_demo")
                     and resolution.source.startswith("kalshi_demo")
                     and verification_evidence
                     and "synthetic" not in signal.source.lower()
                     and not signal.ticker.upper().startswith("SEED"))
    add("PROVENANCE", provenance_ok,
        {"quote_source": signal.source, "resolution_source": resolution.source,
         "resolution_verification": resolution.verification_status},
        "both quote and resolution must be demo-sourced, non-synthetic, and verified")
    entry_low = float(t["min_entry_price_usd"])
    entry_high = float(t["max_entry_price_usd"])
    quote_ok = (0.0 < signal.yes_bid < signal.yes_ask <= 1.0
                and entry_low <= signal.entry_price <= entry_high
                and 0.0 < signal.mid < 1.0)
    add("QUOTE_VALID", quote_ok,
        {"bid": signal.yes_bid, "ask": signal.yes_ask, "entry": signal.entry_price,
         "allowed_entry": [entry_low, entry_high], "complement_assumed": signal.complement_assumed},
        "two-sided YES book and sane executable side price; NO uses the labelled complement assumption")

    cost = signal.contracts * signal.entry_price
    daily_key = _date_utc(signal.ts)
    projected_daily = float(portfolio["daily_units"].get(daily_key, 0.0)) + signal.units
    projected_open = float(portfolio["open_exposure_usd"]) + cost
    projected_series = float(portfolio["series_exposure_usd"].get(signal.series_ticker, 0.0)) + cost
    duplicate = signal.ticker in portfolio["open_tickers"]
    risk_ok = (not duplicate and signal.units > 0 and signal.contracts > 0
               and projected_daily <= float(t["max_daily_units"]) + 1e-9
               and projected_open <= float(t["max_open_exposure_usd"]) + 1e-9
               and projected_series <= float(t["max_series_exposure_usd"]) + 1e-9)
    add("RISK_LIMITS", risk_ok,
        {"duplicate_open_ticker": duplicate, "units": signal.units, "contracts": signal.contracts,
         "projected_daily_units": projected_daily, "projected_open_exposure_usd": projected_open,
         "projected_series_exposure_usd": projected_series,
         "limits": {"daily_units": t["max_daily_units"], "open_exposure_usd": t["max_open_exposure_usd"],
                    "series_exposure_usd": t["max_series_exposure_usd"]}},
        "one-unit cap, no duplicate open ticker, and daily/open/series exposure caps")

    sample_ok = (signal.history_quotes >= int(t["min_history_quotes"])
                 and signal.history_span_seconds >= float(t["min_history_seconds"]))
    add("SAMPLE_SIZE", sample_ok,
        {"prior_quotes": signal.history_quotes, "history_span_seconds": signal.history_span_seconds,
         "required_quotes": t["min_history_quotes"], "required_span_seconds": t["min_history_seconds"]},
        "established prior valid-quote history is required; missing history fails")
    liquidity_ok = (signal.spread <= float(t["max_spread_usd"]) + 1e-9
                    and signal.volume is not None and signal.volume > 0)
    add("LIQUIDITY", liquidity_ok,
        {"spread_usd": signal.spread, "volume": signal.volume, "max_spread_usd": t["max_spread_usd"]},
        "spread must be within the frozen limit and observed volume must be positive")
    min_move = float(t.get("min_move_usd", 0.05))
    move_ok = (min_move == 0.0 or (signal.long_delta is not None and abs(signal.long_delta) >= min_move))
    add("MOVE_SIZE", move_ok,
        {"long_delta": signal.long_delta, "min_move_usd": min_move},
        "absolute established long-lookback move must meet the frozen threshold")
    z_ok = (signal.short_z is not None and math.isfinite(signal.short_z)
            and abs(signal.short_z) <= float(t["max_move_z"])
            and signal.quote_gap_seconds is not None
            and signal.quote_gap_seconds <= float(t["max_quote_gap_seconds"]))
    add("MOVE_Z", z_ok,
        {"short_z": signal.short_z, "quote_gap_seconds": signal.quote_gap_seconds,
         "max_move_z": t["max_move_z"], "max_quote_gap_seconds": t["max_quote_gap_seconds"]},
        "short move must not be an extreme outlier and the quote must not be stale")
    agreement_ok = (signal.disagreement is not None
                    and signal.disagreement <= float(t["max_estimator_disagreement"]))
    add("AGREEMENT", agreement_ok,
        {"disagreement": signal.disagreement, "max_disagreement": t["max_estimator_disagreement"]},
        "two price-only estimators must agree within the frozen tolerance; missing long history fails")
    ev_ok = (signal.ev_per_contract >= float(t["min_ev_per_contract_usd"])
             and signal.model_market_gap <= float(t["max_model_market_gap"]))
    add("EXPECTED_VALUE", ev_ok,
        {"ev_per_contract": signal.ev_per_contract, "model_market_gap": signal.model_market_gap,
         "min_ev": t["min_ev_per_contract_usd"], "max_gap": t["max_model_market_gap"]},
        "net estimated EV and model/market gap must both be within frozen limits")

    by_name = {row["gate_name"]: row for row in results}
    passed = sum(1 for row in results if row["passed"])
    evaluated = len(results)
    fraction = passed / evaluated if evaluated else 0.0
    hard_ok = all(name in by_name and by_name[name]["passed"] for name in HARD_GATES)
    threshold_ok = fraction + 1e-12 >= float(spec.min_gate_fraction)
    eligible = hard_ok and threshold_ok
    return {
        "decision": "PAPER_ENTRY" if eligible else "REJECT",
        "eligible": eligible,
        "passed": passed,
        "evaluated": evaluated,
        "pass_fraction": fraction,
        "hard_ok": hard_ok,
        "threshold_met": threshold_ok,
        "failed_gates": sorted(row["gate_name"] for row in results if not row["passed"]),
        "missing_or_failed_hard_gates": sorted(name for name in HARD_GATES
                                                if name not in by_name or not by_name[name]["passed"]),
        "gates": results,
        "reason": (f"{passed}/{evaluated} selected gates passed ({fraction:.1%}); "
                   f"hard_ok={hard_ok}; threshold={spec.min_gate_fraction:.3f}; "
                   f"failed={sorted(row['gate_name'] for row in results if not row['passed']) or 'none'}"),
    }


def _new_portfolio() -> dict[str, Any]:
    return {
        "daily_units": defaultdict(float),
        "open_exposure_usd": 0.0,
        "series_exposure_usd": defaultdict(float),
        "open_tickers": set(),
        "open_positions": {},
    }


def _position_from_signal(signal: Signal, evaluation: dict[str, Any]) -> dict[str, Any]:
    cost = signal.contracts * signal.entry_price
    return {
        "position_id": f"{signal.spec_id}:{signal.signal_hash[:16]}",
        "strategy_id": signal.spec_id,
        "spec_sha256": signal.spec_sha256,
        "signal_hash": signal.signal_hash,
        "ticker": signal.ticker,
        "series_ticker": signal.series_ticker,
        "category": signal.category,
        "title": signal.title,
        "side": signal.side,
        "entry_ts": signal.ts,
        "entry_time_utc": iso_utc(signal.ts),
        "entry_price": signal.entry_price,
        "yes_bid": signal.yes_bid,
        "yes_ask": signal.yes_ask,
        "mid": signal.mid,
        "model_prob_yes": signal.model_prob_yes,
        "estimator_a_yes": signal.estimator_a_yes,
        "estimator_b_yes": signal.estimator_b_yes,
        "model_prob": signal.model_prob,
        "market_prob": signal.market_prob,
        "disagreement": signal.disagreement,
        "ev_per_contract": signal.ev_per_contract,
        "fee_per_contract": signal.fee_per_contract,
        "model_market_gap": signal.model_market_gap,
        "units": signal.units,
        "contracts": signal.contracts,
        "cost_basis_usd": cost,
        "short_delta": signal.short_delta,
        "long_delta": signal.long_delta,
        "short_z": signal.short_z,
        "history_quotes": signal.history_quotes,
        "history_span_seconds": signal.history_span_seconds,
        "quote_gap_seconds": signal.quote_gap_seconds,
        "spread": signal.spread,
        "volume": signal.volume,
        "source": signal.source,
        "complement_assumed": signal.complement_assumed,
        "entry_reason": evaluation["reason"],
        "gates": evaluation["gates"],
        "status": "open",
        "outcome": None,
        "resolution_result": None,
        "settled_at": None,
        "settled_time_utc": None,
        "pnl_usd": None,
        "gross_pnl_usd": None,
        "fee_usd": None,
        "roi": None,
        "exit_reason": None,
    }


def _settle(position: dict[str, Any], resolution: Resolution) -> dict[str, Any]:
    if not resolution.verified:
        raise ValueError(f"refusing to settle {position['ticker']} without verified resolution evidence")
    yes_won = resolution.result == "yes"
    won = (position["side"] == "yes" and yes_won) or (position["side"] == "no" and not yes_won)
    payout = 1.0 if won else 0.0
    entry = float(position["entry_price"])
    contracts = int(position["contracts"])
    fee_per_contract = float(position["fee_per_contract"])
    gross_per_contract = payout - entry
    net_per_contract = gross_per_contract - fee_per_contract
    position.update({
        "status": "settled",
        "outcome": "win" if won else "loss",
        "resolution_result": resolution.result,
        "settled_at": resolution.detected_at,
        "settled_time_utc": iso_utc(resolution.detected_at),
        "pnl_usd": round(contracts * net_per_contract, 6),
        "gross_pnl_usd": round(contracts * gross_per_contract, 6),
        "fee_usd": round(contracts * fee_per_contract, 6),
        "roi": round(net_per_contract / entry, 6) if entry else None,
        "exit_reason": f"hold-to-resolution paper settlement; result={resolution.result}; status={resolution.status}",
    })
    return position


def replay(spec: StrategySpec, signals_by_ticker: dict[str, list[Signal]],
           resolutions: dict[str, Resolution], *, scope: str = "full") -> dict[str, Any]:
    """Replay one spec on a selected set of resolved tickers.

    Resolution events sort before entries at the same timestamp.  A ticker can
    have only one open paper position; later candidates are rejected rather
    than silently stacking exposure.
    """
    portfolio = _new_portfolio()
    chain: list[dict[str, Any]] = []
    _chain_append(chain, "PREREGISTERED", {"spec": spec.payload(), "scope": scope}, 0.0)
    positions: list[dict[str, Any]] = []
    evaluations: list[dict[str, Any]] = []
    near_misses: list[dict[str, Any]] = []
    events: list[tuple[float, int, str, str, Any]] = []
    for ticker, resolution in resolutions.items():
        events.append((resolution.detected_at, 0, ticker, "resolution", resolution))
        for signal in signals_by_ticker.get(ticker, []):
            events.append((signal.ts, 1, ticker, "signal", signal))
    events.sort(key=lambda event: (
        event[0], event[1], event[2],
        -event[4].ev_per_contract if event[3] == "signal" else 0.0,
        event[4].entry_price if event[3] == "signal" else 0.0,
        event[4].side if event[3] == "signal" else "",
    ))

    for ts, _order, ticker, kind, payload in events:
        if kind == "resolution":
            position = portfolio["open_positions"].pop(ticker, None)
            if position is not None:
                _settle(position, payload)
                cost = float(position["cost_basis_usd"])
                portfolio["open_exposure_usd"] = max(0.0, portfolio["open_exposure_usd"] - cost)
                portfolio["series_exposure_usd"][position["series_ticker"]] = max(
                    0.0, portfolio["series_exposure_usd"][position["series_ticker"]] - cost)
                portfolio["open_tickers"].discard(ticker)
                # The position object was appended at entry and is mutated in
                # place here; appending again would double-count settlements.
                _chain_append(chain, "PAPER_SETTLEMENT", {
                    "position_id": position["position_id"], "signal_hash": position["signal_hash"],
                    "ticker": ticker, "outcome": position["outcome"], "pnl_usd": position["pnl_usd"],
                    "resolution_result": resolution.result, "resolution_status": resolution.status,
                }, ts)
            continue

        signal: Signal = payload
        evaluation = evaluate_gates(signal, spec, resolutions[ticker], portfolio)
        evaluation_record = {
            "strategy_id": spec.strategy_id,
            "ticker": ticker,
            "ts": ts,
            "side": signal.side,
            "entry_price": signal.entry_price,
            "ev_per_contract": signal.ev_per_contract,
            "decision": evaluation["decision"],
            "reason": evaluation["reason"],
            "failed_gates": evaluation["failed_gates"],
            "signal_hash": signal.signal_hash,
        }
        evaluations.append(evaluation_record)
        static_hard_ok = all(
            next(row for row in evaluation["gates"] if row["gate_name"] == name)["passed"]
            for name in ("ENTRY_TIMING", "PROVENANCE", "QUOTE_VALID")
            if any(row["gate_name"] == name for row in evaluation["gates"])
        )
        if evaluation["decision"] != "PAPER_ENTRY" and static_hard_ok:
            near_misses.append(evaluation_record)
        if evaluation["decision"] != "PAPER_ENTRY":
            continue
        position = _position_from_signal(signal, evaluation)
        portfolio["open_positions"][ticker] = position
        portfolio["open_tickers"].add(ticker)
        portfolio["open_exposure_usd"] += position["cost_basis_usd"]
        portfolio["series_exposure_usd"][signal.series_ticker] += position["cost_basis_usd"]
        portfolio["daily_units"][_date_utc(signal.ts)] += signal.units
        positions.append(position)
        _chain_append(chain, "PAPER_ENTRY", {
            "position_id": position["position_id"], "signal_hash": signal.signal_hash,
            "spec_sha256": signal.spec_sha256, "ticker": ticker, "side": signal.side,
            "entry_ts": signal.ts, "entry_price": signal.entry_price, "contracts": signal.contracts,
            "units": signal.units, "gates_passed": evaluation["passed"], "gates_evaluated": evaluation["evaluated"],
        }, ts)

    # Every input ticker has a resolution event, so normally none remain open.
    # Open rows were already appended at entry and remain explicitly marked open.
    positions.sort(key=lambda p: (p["entry_ts"], p["ticker"], p["side"], p["signal_hash"]))
    return {
        "scope": scope,
        "strategy_id": spec.strategy_id,
        "spec_sha256": spec_sha256(spec),
        "positions": positions,
        "evaluations": evaluations,
        "near_misses": near_misses,
        "ledger": chain,
        "ledger_verify": verify_chain(chain),
        "open_positions": len(portfolio["open_positions"]),
    }


def metrics(positions: Iterable[dict[str, Any]], *, bankroll_usd: float = 1000.0) -> dict[str, Any]:
    """Realized paper metrics; unsettled/open rows never enter ROI or win rate."""
    rows = list(positions)
    settled = [p for p in rows if p.get("status") == "settled" and p.get("outcome") in {"win", "loss"}]
    open_rows = [p for p in rows if p.get("status") != "settled"]
    n = len(settled)
    wins = sum(1 for p in settled if p["outcome"] == "win")
    losses = n - wins
    cost = sum(float(p["cost_basis_usd"]) for p in settled)
    pnl = sum(float(p["pnl_usd"]) for p in settled)
    per_contract = [float(p["pnl_usd"]) / max(1, int(p["contracts"])) for p in settled]
    model_ev = [float(p["ev_per_contract"]) for p in settled]
    positive = [float(p["pnl_usd"]) for p in settled if float(p["pnl_usd"]) > 0]
    negative = [float(p["pnl_usd"]) for p in settled if float(p["pnl_usd"]) < 0]
    win_rows = [float(p["pnl_usd"]) / max(1, int(p["contracts"])) for p in settled if p["outcome"] == "win"]
    loss_rows = [float(p["pnl_usd"]) / max(1, int(p["contracts"])) for p in settled if p["outcome"] == "loss"]

    equity = float(bankroll_usd)
    peak = equity
    max_drawdown_usd = 0.0
    max_drawdown_pct = 0.0
    curve: list[dict[str, Any]] = []
    for p in sorted(settled, key=lambda row: (row["settled_at"], row["position_id"])):
        equity += float(p["pnl_usd"])
        peak = max(peak, equity)
        drawdown = max(0.0, peak - equity)
        max_drawdown_usd = max(max_drawdown_usd, drawdown)
        max_drawdown_pct = max(max_drawdown_pct, drawdown / peak if peak > 0 else 0.0)
        curve.append({"settled_at": p["settled_at"], "position_id": p["position_id"], "equity_usd": equity})
    mean_per_contract = _mean(per_contract)
    ci = _normal_ci(per_contract)
    return {
        "positions": len(rows),
        "settled": n,
        "open": len(open_rows),
        "wins": wins,
        "losses": losses,
        "win_rate": wins / n if n else None,
        "win_rate_wilson95": wilson_interval(wins, n),
        "cost_basis_usd": round(cost, 6),
        "pnl_usd": round(pnl, 6),
        "cumulative_pnl_usd": round(pnl, 6),
        "roi_on_settled_cost": pnl / cost if cost > 0 else None,
        "final_equity_usd": round(equity, 6) if n else None,
        "max_drawdown_usd": round(max_drawdown_usd, 6),
        "max_drawdown_pct": round(max_drawdown_pct, 6),
        "mean_pnl_per_contract": mean_per_contract,
        "mean_pnl_per_contract_ci95_normal": ci,
        "mean_model_ev_per_contract": _mean(model_ev),
        "profit_factor": (sum(positive) / abs(sum(negative))) if negative else None,
        "profit_factor_unbounded": bool(positive and not negative),
        "risk_reward_mean_win_over_mean_loss": (
            _mean(win_rows) / abs(_mean(loss_rows)) if win_rows and loss_rows and _mean(loss_rows) else None),
        "complement_assumed_positions": sum(1 for p in settled if p.get("complement_assumed")),
        "yes_only_settled": sum(1 for p in settled if not p.get("complement_assumed")),
        "equity_curve": curve,
    }


def group_metrics(positions: Iterable[dict[str, Any]], key: str, *, bankroll_usd: float = 1000.0) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for position in positions:
        groups[str(position.get(key) or "Other")].append(position)
    output = []
    for name, rows in groups.items():
        result = metrics(rows, bankroll_usd=bankroll_usd)
        result.pop("equity_curve", None)
        output.append({key: name, **result})
    return sorted(output, key=lambda row: (row["roi_on_settled_cost"] is None,
                                           -(row["roi_on_settled_cost"] or 0.0), row[key]))


def bootstrap_metrics(positions: Iterable[dict[str, Any]], *, iterations: int = 1000,
                      seed: int = 20261228) -> dict[str, Any]:
    """Seeded position bootstrap for a simulation-based mean-PnL interval.

    This resamples already settled paper positions; it does not simulate a game
    or claim exchange execution.  The interval is descriptive, not a guarantee.
    """
    import random

    settled = [p for p in positions if p.get("status") == "settled" and p.get("outcome") in {"win", "loss"}]
    if not settled:
        return {"iterations": 0, "mean_pnl_per_contract_ci95": [None, None], "positive_mean_probability": None}
    rng = random.Random(seed)
    per_contract = [float(p["pnl_usd"]) / max(1, int(p["contracts"])) for p in settled]
    means: list[float] = []
    for _ in range(iterations):
        sample = [per_contract[rng.randrange(len(per_contract))] for _ in per_contract]
        means.append(statistics.fmean(sample))
    means.sort()
    low = means[int(0.025 * (len(means) - 1))]
    high = means[int(0.975 * (len(means) - 1))]
    return {
        "iterations": iterations,
        "mean_pnl_per_contract_ci95": [low, high],
        "positive_mean_probability": sum(1 for value in means if value > 0) / len(means),
        "seed": seed,
        "method": "position bootstrap of settled paper PnL/contract; descriptive only",
    }


def replay_with_bootstrap(spec: StrategySpec, signals_by_ticker: dict[str, list[Signal]],
                          resolutions: dict[str, Resolution], *, scope: str) -> dict[str, Any]:
    result = replay(spec, signals_by_ticker, resolutions, scope=scope)
    result["metrics"] = metrics(result["positions"], bankroll_usd=float(spec.thresholds["bankroll_usd"]))
    result["metrics"]["by_category"] = group_metrics(
        result["positions"], "category", bankroll_usd=float(spec.thresholds["bankroll_usd"]))
    result["metrics"]["by_side"] = group_metrics(
        result["positions"], "side", bankroll_usd=float(spec.thresholds["bankroll_usd"]))
    result["metrics"]["bootstrap"] = bootstrap_metrics(
        result["positions"], iterations=1000, seed=20261228)
    # A sensitivity view removes every implied-NO complement position.
    yes_only = [p for p in result["positions"] if not p.get("complement_assumed")]
    result["metrics"]["yes_only_sensitivity"] = metrics(
        yes_only, bankroll_usd=float(spec.thresholds["bankroll_usd"]))
    result["metrics"]["yes_only_sensitivity"].pop("equity_curve", None)
    return result
