"""Deterministic, offline research engine for the isolated demo-only pack.

Public functions return research records.  There is intentionally no function
that connects to Kalshi, places an order, or modifies a shared database.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass
from datetime import datetime, timezone
from statistics import NormalDist
from typing import Any, Iterable, Mapping, Sequence

from .provenance__sh_3ab10323_0b60f2715b7a55e5 import TIER_SYNTHETIC


class ResearchError(ValueError):
    """Input cannot produce a defensible research result."""


@dataclass(frozen=True)
class GateSpec:
    name: str
    threshold: float
    inclusive: bool = True


GATES: tuple[GateSpec, ...] = (
    GateSpec("source_official", 1.0),
    GateSpec("status_not_unknown", 1.0),
    GateSpec("line_not_crossed", 1.0),
    GateSpec("probability_not_extreme", 0.95),
    GateSpec("estimated_value_positive", 0.01),
    GateSpec("model_margin", 0.02),
    GateSpec("min_sample", 30),
    GateSpec("out_of_sample", 1.0),
    GateSpec("max_correlation", 0.35, inclusive=False),
    GateSpec("no_resolved_duplicate", 1.0),
)
# Eight passes is 80%, and therefore strictly exceeds the requested 75%.
REQUIRED_PASSES = 8
THRESHOLD = 0.75
HARD_GATE_NAMES = frozenset({
    "source_official", "status_not_unknown", "line_not_crossed",
    "out_of_sample", "no_resolved_duplicate",
})
MAX_CORRELATION = 0.35
MAX_CONFIDENCE = 1.0


def _finite(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        answer = float(value)
    except (TypeError, ValueError):
        return None
    return answer if math.isfinite(answer) else None


def _clamp(value: float) -> float:
    return min(0.999, max(0.001, value))


def normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))


def fair_probability(model_mean: float, line: float, model_std: float) -> float:
    """Return P(actual > line) for a continuous Gaussian score model.

    Player-prop lines should be whole/half points with no whole-number push;
    use :func:`legal_prop` before constructing a tradable leg.  A tie in a
    continuous model has probability zero.
    """
    values = (_finite(model_mean), _finite(line), _finite(model_std))
    if any(v is None for v in values) or values[2] <= 0:
        raise ResearchError("model mean and line must be finite and std must be positive")
    mean, line_value, std = values  # type: ignore[misc]
    return _clamp(normal_cdf((mean - line_value) / std))


def correlation(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    """Pearson correlation; insufficient or constant vectors return None."""
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    x = [_finite(v) for v in xs]
    y = [_finite(v) for v in ys]
    if any(v is None for v in x + y):
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)  # type: ignore[arg-type]
    xx = sum((v - mx) ** 2 for v in x)  # type: ignore[operator]
    yy = sum((v - my) ** 2 for v in y)  # type: ignore[operator]
    if xx == 0 or yy == 0:
        return None
    xy = sum((a - mx) * (b - my) for a, b in zip(x, y))  # type: ignore[operator]
    return max(-1.0, min(1.0, xy / math.sqrt(xx * yy)))


def time_to_seconds(value: Any) -> float | None:
    """Convert epoch seconds/milliseconds, ISO timestamps, or durations.

    Numeric values with magnitude >= 1e11 are interpreted as milliseconds.
    Invalid, Boolean, NaN, and infinite values return None.
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        result = float(value)
        if not math.isfinite(result):
            return None
        return result / 1000.0 if abs(result) >= 100_000_000_000 else result
    text = str(value).strip().lower()
    if not text:
        return None
    if text.endswith("ms"):
        try:
            answer = float(text[:-2]) / 1000.0
            return answer if math.isfinite(answer) else None
        except ValueError:
            return None
    if text.endswith("s"):
        try:
            answer = float(text[:-1])
            return answer if math.isfinite(answer) else None
        except ValueError:
            return None
    if text.endswith("z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except ValueError:
        pass
    try:
        answer = float(text)
    except ValueError:
        return None
    if not math.isfinite(answer):
        return None
    return answer / 1000.0 if abs(answer) >= 100_000_000_000 else answer


def _news_links(*samples: Mapping[str, Any]) -> list[str]:
    links: list[str] = []
    for sample in samples:
        for key in ("news_urls", "news_links", "news"):
            value = sample.get(key)
            if isinstance(value, str):
                # Accept JSON arrays as well as comma/space-separated URLs.
                if value.lstrip().startswith("["):
                    try:
                        value = json.loads(value)
                    except json.JSONDecodeError:
                        value = [value]
                else:
                    value = value.replace(",", " ").split()
            if isinstance(value, (list, tuple)):
                links.extend(str(item) for item in value if str(item).startswith("https://"))
    return sorted(set(links))


def jump_events(
    samples: Iterable[Mapping[str, Any]], *, minimum_jump: float = 0.10,
) -> list[dict]:
    """Find consecutive-tick USD jumps of at least ``minimum_jump``.

    Each sample requires an epoch ``time_seconds`` (or ISO equivalent) and a
    numeric ``price``.  Invalid samples are ignored; callers can count them
    separately.  News links are copied only when already present in the input;
    their existence is not represented as independent verification.
    """
    if not math.isfinite(minimum_jump) or minimum_jump <= 0:
        raise ResearchError("minimum_jump must be positive")
    ordered: list[tuple[float, float, Mapping[str, Any]]] = []
    for sample in samples:
        t = time_to_seconds(sample.get("time_seconds", sample.get("timestamp")))
        p = _finite(sample.get("price"))
        if t is None or p is None:
            continue
        ordered.append((t, p, sample))
    ordered.sort(key=lambda item: item[0])
    events: list[dict] = []
    for previous, current in zip(ordered, ordered[1:]):
        t0, p0, a = previous
        t1, p1, b = current
        delta = p1 - p0
        if abs(delta) + 1e-12 < minimum_jump or t1 <= t0:
            continue
        links = _news_links(a, b)
        events.append({
            "start_time_seconds": t0, "end_time_seconds": t1,
            "elapsed_seconds": t1 - t0, "start_price_usd": p0, "end_price_usd": p1,
            "jump_usd": delta, "direction": "up" if delta > 0 else "down",
            "news_links": links, "news_verified": False,
            "news_status": "STORED_UNVERIFIED" if links else "NO_STORED_NEWS_LINK",
            "review_required": True,
        })
    return events


def rho_adjust_probability(legs: Sequence[Mapping[str, Any]], rho: float = 0.0) -> dict:
    """Estimate naive and rho-adjusted joint over/under probabilities.

    Each leg contains ``mean``, ``line``, ``std`` and optional ``direction``
    (``over``/``yes`` or ``under``/``no``).  ``rho`` is the correlation of the
    underlying score variables.  Event variables are signed so same-direction
    legs have positive dependence and opposite-direction legs negative
    dependence.  Two legs use deterministic numerical integration; larger
    parlays use a fixed-seed Monte Carlo estimate.  This is a research estimator,
    not a market quote.
    """
    rho_value = _finite(rho)
    if not legs or rho_value is None or rho_value < 0 or rho_value >= 1:
        raise ResearchError("rho must be in [0, 1) and at least one leg is required")
    rho = rho_value
    probabilities: list[float] = []
    signs: list[int] = []
    for leg in legs:
        mean, line, std = (_finite(leg.get(k)) for k in ("mean", "line", "std"))
        if mean is None or line is None or std is None or std <= 0:
            raise ResearchError("every leg needs finite mean/line and positive std")
        p_over = fair_probability(mean, line, std)
        direction = str(leg.get("direction", "over")).lower()
        if direction not in ("over", "under", "yes", "no"):
            raise ResearchError("direction must be over/yes or under/no")
        is_over = direction in ("over", "yes")
        probabilities.append(p_over if is_over else 1.0 - p_over)
        # For an over event use Y=-Z; for an under event use Y=Z.  This
        # preserves the sign of the underlying score correlation.
        signs.append(-1 if is_over else 1)
    naive = math.prod(probabilities)
    if rho == 0 or len(probabilities) == 1:
        return {"naive_probability": naive, "rho_adjusted_probability": naive,
                "rho": rho, "method": "independent_product" if rho == 0 else "single_leg",
                "legs": probabilities, "event_variable_signs": signs, "estimate": True}
    thresholds = [NormalDist().inv_cdf(p) for p in probabilities]
    sqrt_rho = math.sqrt(rho)
    sqrt_residual = math.sqrt(1.0 - rho)
    if len(probabilities) == 2:
        # Integrate over the shared standard-normal factor.  The grid is wide
        # enough that the omitted normal tail is negligible at display precision.
        total = 0.0
        weight_total = 0.0
        steps = 2000
        for i in range(steps):
            z = -8.0 + 16.0 * (i + 0.5) / steps
            weight = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
            conditional = 1.0
            for threshold, sign in zip(thresholds, signs):
                conditional *= NormalDist().cdf(
                    (threshold - sqrt_rho * sign * z) / sqrt_residual
                )
            total += weight * conditional
            weight_total += weight
        adjusted = _clamp(total / weight_total) if weight_total else naive
        return {"naive_probability": naive, "rho_adjusted_probability": adjusted,
                "rho": rho, "method": "two_leg_signed_gaussian_copula_quadrature",
                "legs": probabilities, "event_variable_signs": signs, "estimate": True}
    rng = random.Random(20261228)
    successes = 0
    trials = 20000
    for _ in range(trials):
        z = rng.gauss(0.0, 1.0)
        # Draw every residual before evaluating any leg; short-circuiting all()
        # would make the random stream depend on earlier leg outcomes.
        residuals = [rng.gauss(0.0, 1.0) for _ in thresholds]
        if all(
            sqrt_rho * sign * z + sqrt_residual * residual <= threshold
            for sign, residual, threshold in zip(signs, residuals, thresholds)
        ):
            successes += 1
    adjusted = _clamp(successes / trials)
    return {"naive_probability": naive, "rho_adjusted_probability": adjusted,
            "rho": rho, "method": "seeded_signed_one_factor_monte_carlo", "trials": trials,
            "legs": probabilities, "event_variable_signs": signs, "estimate": True}


def legal_prop(side: str, line: float | int) -> str:
    """Return canonical over/under side with half-point line enforcement."""
    if isinstance(line, bool) or line is None:
        raise ResearchError("a numeric player-prop line is required")
    value = float(line)
    if not math.isfinite(value):
        raise ResearchError("prop line must be finite")
    if (value * 2) % 1 != 0:
        raise ResearchError("player-prop lines must be whole or half points")
    if (value * 2) % 2 == 0:
        raise ResearchError("player-prop lines must not end in a whole number (push risk)")
    normalized_side = str(side).lower()
    if normalized_side not in ("yes", "no", "over", "under"):
        raise ResearchError("side must be yes/no or over/under")
    normalized = "over" if normalized_side in ("yes", "over") else "under"
    return f"{normalized} {value:g}"


def settle_player_prop(actual: float, line: float, side: str) -> str:
    """Settle an over/under player prop; a whole-number push is 'push'."""
    normalized_side = str(side).lower()
    if normalized_side not in ("yes", "no", "over", "under"):
        raise ResearchError("side must be yes/no or over/under")
    actual_value, line_value = _finite(actual), _finite(line)
    if actual_value is None or line_value is None:
        raise ResearchError("actual and line must be finite")
    over = normalized_side in ("yes", "over")
    if actual_value == line_value:
        return "push"
    won = actual_value > line_value if over else actual_value < line_value
    return "won" if won else "lost"


def simulate_game(
    *, home_mean: float, away_mean: float, home_std: float = 12.0,
    away_std: float = 12.0, correlation_rho: float = 0.0,
    quarters: int = 4, seed: int = 20261228, n: int = 10000,
    league: str = "NBA",
) -> dict:
    """Monte Carlo full-game simulation with deterministic seed.

    Period scores are non-negative reflected-Gaussian draws.  Home and away
    period factors are correlated using the requested Pearson rho; independent
    period noise is added before scores are summed.  This is a synthetic model,
    never an official result or settlement input.
    """
    if n <= 0 or quarters <= 0 or min(home_std, away_std) <= 0:
        raise ResearchError("n, periods, and standard deviations must be positive")
    if not all(math.isfinite(v) for v in (home_mean, away_mean, correlation_rho)):
        raise ResearchError("means and correlation must be finite")
    if not -0.99 <= correlation_rho <= 0.99:
        raise ResearchError("correlation must be in [-0.99, 0.99]")
    rng = random.Random(seed)
    home_wins = away_wins = pushes = 0
    total_home = total_away = 0.0
    for _ in range(n):
        home_factor = rng.gauss(0.0, 1.0)
        away_factor = (correlation_rho * home_factor
                       + math.sqrt(1.0 - correlation_rho ** 2) * rng.gauss(0.0, 1.0))
        scores = []
        for mean, std, factor in (
            (home_mean, home_std, home_factor), (away_mean, away_std, away_factor)
        ):
            period_mean = mean / quarters
            period_std = std / math.sqrt(quarters)
            total = 0.0
            for _period in range(quarters):
                noise = rng.gauss(0.0, 1.0)
                # 0.5 team factor + sqrt(.75) period noise gives approximately
                # the requested full-game standard deviation before reflection.
                value = period_mean + period_std * (0.5 * factor + math.sqrt(0.75) * noise)
                if value < 0:
                    value = -value
                total += value
            scores.append(total)
        home, away = scores
        total_home += home
        total_away += away
        if home > away:
            home_wins += 1
        elif away > home:
            away_wins += 1
        else:
            pushes += 1
    return {
        "league": league, "model": "synthetic_reflected_gaussian_periods",
        "seed": seed, "trials": n, "periods": quarters,
        "home_win_probability": home_wins / n, "away_win_probability": away_wins / n,
        "tie_probability": pushes / n,
        "expected_home_score": total_home / n, "expected_away_score": total_away / n,
        "synthetic": True, "source_tier": TIER_SYNTHETIC,
        "note": "simulation only; not an official statistic or settlement input",
    }


def evaluate_gates(
    *, official: bool = True, status_known: bool = True, line_valid: bool = True,
    model_probability: float, market_probability: float, estimated_edge: float,
    model_margin: float | None = None, sample_size: int, out_of_sample: bool,
    max_correlation: float | None, duplicate_resolved: bool = False,
) -> dict:
    """Evaluate ten gates and return every failure and rejection reason.

    Eight passes are required (strictly above 75%), and provenance, known
    status, and legal-line hard gates must all pass.  Missing correlation or
    out-of-sample evidence fails closed.  Acceptance is research-only and
    always sizes at one standard unit; it is not an order.
    """
    p, m, edge = (_finite(v) for v in (model_probability, market_probability, estimated_edge))
    margin = _finite(model_margin) if model_margin is not None else (p - m if p is not None and m is not None else None)
    corr = _finite(max_correlation)
    sample_count = _finite(sample_size)
    if p is None or m is None or edge is None or margin is None:
        raise ResearchError("probabilities, edge, and margin must be finite")
    if sample_count is None or sample_count < 0 or sample_count != int(sample_count):
        raise ResearchError("sample_size must be a non-negative integer")
    if not 0 < p < 1 or not 0 < m < 1:
        raise ResearchError("probabilities must be strictly between zero and one")
    checks = [
        bool(official), bool(status_known), bool(line_valid),
        0.05 <= p <= 0.95 and 0.05 <= m <= 0.95,
        edge > 0.01, margin >= 0.02, sample_count >= 30,
        bool(out_of_sample), corr is not None and corr < MAX_CORRELATION,
        bool(duplicate_resolved),
    ]
    specs = [
        GateSpec("source_official", 1.0), GateSpec("status_not_unknown", 1.0),
        GateSpec("line_not_crossed", 1.0), GateSpec("probability_not_extreme", 0.95),
        GateSpec("estimated_value_positive", 0.01), GateSpec("model_margin", 0.02),
        GateSpec("min_sample", 30), GateSpec("out_of_sample", 1.0),
        GateSpec("max_correlation", MAX_CORRELATION, inclusive=False),
        GateSpec("no_resolved_duplicate", 1.0),
    ]
    values = [float(official), float(status_known), float(line_valid), p, edge,
              margin, sample_count, float(out_of_sample),
              corr if corr is not None else float("-inf"), float(duplicate_resolved)]
    failures = []
    for spec, passed, value in zip(specs, checks, values):
        if not passed:
            failures.append({
                "gate": spec.name, "value": None if value == float("-inf") else value,
                "threshold": spec.threshold,
                "reason": f"required {'>' if not spec.inclusive else '>='} {spec.threshold}; observed {value}",
                "hard_gate": spec.name in HARD_GATE_NAMES,
            })
    passed_count = sum(checks)
    hard_failures = [f for f in failures if f["hard_gate"]]
    accepted = passed_count >= REQUIRED_PASSES and not hard_failures
    return {
        "accepted": accepted, "gate_passes": passed_count, "gate_total": len(checks),
        "gate_pass_rate": passed_count / len(checks), "required_passes": REQUIRED_PASSES,
        "threshold": THRESHOLD, "hard_gates_passed": not hard_failures,
        "hard_gate_failures": hard_failures, "failures": failures,
        "confidence_units": MAX_CONFIDENCE if accepted else 0.0,
        "risk_basis": "one standardized unit; no fractional or Kelly order sizing in this pack",
        "decision": "CANDIDATE_RESEARCH_ONLY" if accepted else "REJECTED",
        "note": "acceptance is not an order; demo execution requires separate authorization and read-only account verification",
    }


def preregister_strategy(
    *, strategy_id: str, hypothesis: str, dataset_sha256: str,
    train_range: dict, test_range: dict, gates: Sequence[GateSpec] = GATES,
    created_at: str | None = None,
) -> dict:
    """Create a hash-frozen strategy pre-registration record.

    A real 64-character dataset digest is mandatory.  Changed thresholds require
    a new strategy ID; this function does not modify any stored registration.
    """
    if not strategy_id or not hypothesis:
        raise ResearchError("strategy ID and hypothesis are required")
    if not isinstance(dataset_sha256, str) or not all(c in "0123456789abcdefABCDEF" for c in dataset_sha256) or len(dataset_sha256) != 64:
        raise ResearchError("a real 64-character dataset SHA-256 is required")
    if set(dataset_sha256.lower()) == {"0"}:
        raise ResearchError("the all-zero dataset digest is not evidence")
    timestamp = created_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    payload = {
        "strategy_id": strategy_id, "hypothesis": hypothesis,
        "dataset_sha256": dataset_sha256.lower(), "train_range": train_range,
        "test_range": test_range, "gates": [g.__dict__ for g in gates],
        "required_passes": REQUIRED_PASSES, "threshold": THRESHOLD,
        "hard_gates": sorted(HARD_GATE_NAMES), "max_confidence_units": MAX_CONFIDENCE,
        "created_at": timestamp, "frozen": True,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["preregistration_sha256"] = hashlib.sha256(encoded).hexdigest()
    payload["tamper_evident"] = True
    return payload


def rank_strategies(trades: Sequence[Mapping[str, Any]]) -> list[dict]:
    """Rank settled research trades by count and ROI without hiding losses.

    Synthetic records should be filtered by the caller/audit before this
    function is used for performance rankings.
    """
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for trade in trades:
        groups.setdefault(str(trade.get("strategy_id", "UNASSIGNED")), []).append(trade)
    rows = []
    for strategy, items in groups.items():
        settled = [t for t in items if str(t.get("status", "")).lower() in {
            "won", "lost", "settled", "closed", "win", "loss"
        } and _finite(t.get("pnl_usd", t.get("pnl"))) is not None]
        pnl_values = [float(t.get("pnl_usd", t.get("pnl"))) for t in settled]
        pnl = sum(pnl_values)
        stake = sum(abs(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0))
                    for t in settled)
        rows.append({
            "strategy_id": strategy, "trades": len(items), "settled_trades": len(settled),
            "wins": sum(value > 0 for value in pnl_values),
            "losses": sum(value < 0 for value in pnl_values),
            "net_pnl_units": pnl, "net_pnl_usd": pnl,
            "roi_on_stake": pnl / stake if stake else None,
            "win_rate": sum(value > 0 for value in pnl_values) / len(settled) if settled else None,
        })
    return sorted(rows, key=lambda row: (-row["trades"], -row["net_pnl_usd"], row["strategy_id"]))


def correlation_summary(items: Sequence[Mapping[str, Any]]) -> list[dict]:
    """Pairwise correlations for numeric research series, with sample counts."""
    keys = sorted({key for item in items for key, value in item.items()
                   if _finite(value) is not None and key not in {"time_seconds"}})
    rows = []
    for i, left in enumerate(keys):
        for right in keys[i + 1:]:
            pairs = [(_finite(a.get(left)), _finite(a.get(right))) for a in items]
            pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
            value = correlation([x for x, _ in pairs], [y for _, y in pairs])
            rows.append({"series_a": left, "series_b": right, "samples": len(pairs),
                         "pearson_r": value,
                         "interpretation": "undefined" if value is None else
                         "exploratory only; pairwise complete observations"})
    return rows
