"""Calibration study: does the market price match the realised outcome?

This is the evidence layer that should drive strategy design, rather than the
other way round.  For every resolved market we compare the price a trader
would actually pay (the executable ask) with the frequency of that outcome
across all decision points in the same price bucket.

Three questions
---------------
1. **Calibration** — of contracts quoted at 0.30, what fraction actually
   resolved YES?  A well-calibrated market has `realised ≈ price`.
2. **Favourite–longshot bias** — do cheap contracts resolve YES *less* often
   than their price implies (and expensive ones more often)?  If yes, buying
   NO on longshots and YES on favourites has positive expectancy.
3. **Time dependence** — does the calibration error grow as resolution
   approaches?  A market that becomes *more* accurate near settlement rewards
   late entry; one that becomes noisier rewards early entry.

Statistics: Wilson score intervals (correct for proportions near 0/1 and
small n), plus a Brier score for the price as a probability forecast.
Decision points are treated as independent observations *within* a bucket,
which overstates precision when many come from one market — so every bucket
also reports the number of distinct markets it draws from.
"""
from __future__ import annotations

import math
from collections import defaultdict

from .events import Event

#: Price buckets (YES ask) used for the calibration table.
PRICE_BUCKETS: tuple[tuple[float, float, str], ...] = (
    (0.00, 0.05, "0.00-0.05"),
    (0.05, 0.10, "0.05-0.10"),
    (0.10, 0.20, "0.10-0.20"),
    (0.20, 0.35, "0.20-0.35"),
    (0.35, 0.50, "0.35-0.50"),
    (0.50, 0.65, "0.50-0.65"),
    (0.65, 0.80, "0.65-0.80"),
    (0.80, 0.90, "0.80-0.90"),
    (0.90, 0.95, "0.90-0.95"),
    (0.95, 1.01, "0.95-1.00"),
)

#: Time-to-resolution buckets in seconds (None => unknown close time).
TIME_BUCKETS: tuple[tuple[float | None, float | None, str], ...] = (
    (None, None, "unknown"),
    (0.0, 3600.0, "<1h"),
    (3600.0, 21600.0, "1-6h"),
    (21600.0, 86400.0, "6-24h"),
    (86400.0, 1.0e12, ">24h"),
)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        return 0.0, 0.0
    phat = successes / n
    denom = 1.0 + z * z / n
    centre = (phat + z * z / (2 * n)) / denom
    margin = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return max(0.0, round(centre - margin, 4)), min(1.0, round(centre + margin, 4))


def _bucket_for(price: float) -> str:
    for lo, hi, label in PRICE_BUCKETS:
        if lo <= price < hi:
            return label
    return "0.95-1.00"


def _time_bucket(seconds: float | None) -> str:
    if seconds is None:
        return "unknown"
    for lo, hi, label in TIME_BUCKETS:
        if lo is None or hi is None:
            continue
        if lo <= seconds < hi:
            return label
    return ">24h"


def calibration_table(events: list[Event]) -> list[dict]:
    """Realised YES frequency vs executable YES ask, by price bucket."""
    groups: dict[str, list[Event]] = defaultdict(list)
    for event in events:
        if not event.settle_known():
            continue
        groups[_bucket_for(event.yes_ask)].append(event)

    rows = []
    for _lo, _hi, label in PRICE_BUCKETS:
        bucket = groups.get(label, [])
        if not bucket:
            continue
        n = len(bucket)
        wins = sum(1 for e in bucket if e.settle_outcome == "yes")
        realised = wins / n
        mean_ask = sum(e.yes_ask for e in bucket) / n
        mean_bid = sum(e.yes_bid for e in bucket) / n
        lo, hi = wilson_interval(wins, n)
        rows.append({
            "bucket": label,
            "n": n,
            "markets": len({e.ticker for e in bucket}),
            "mean_yes_ask": round(mean_ask, 4),
            "mean_yes_bid": round(mean_bid, 4),
            "realised_yes_rate": round(realised, 4),
            "wilson_low": lo,
            "wilson_high": hi,
            # expectancy per contract of the two executable actions:
            #   buy YES at the ask, or buy NO at (1 - bid)
            "ev_buy_yes": round(realised - mean_ask, 4),
            "ev_buy_no": round((mean_bid) - (1 - realised), 4),
            "calibration_error": round(realised - (mean_ask + mean_bid) / 2.0, 4),
        })
    return rows


def event_level_points(events: list[Event]) -> list[Event]:
    """One observation per *event*, not per decision point.

    Complementary markets (``...-LAL`` / ``...-PHI``) resolve in opposite
    directions, and twelve decisions on one market are not twelve independent
    facts.  Both inflate apparent significance.  This collapses the sample to
    one decision per two-sided event — the earliest available — which is the
    unit that is actually independent (defect D-40-06).
    """
    by_event: dict[str, list[Event]] = defaultdict(list)
    for event in events:
        if not event.settle_known():
            continue
        by_event[event.ticker.rsplit("-", 1)[0]].append(event)
    points: list[Event] = []
    for _event_ticker, group in by_event.items():
        group.sort(key=lambda e: e.ts)
        # keep the earliest decision of the event; ties broken deterministically
        points.append(group[0])
    return points


def event_level_calibration(events: list[Event]) -> list[dict]:
    """Calibration with n = number of independent events (cluster-aware CIs)."""
    points = event_level_points(events)
    groups: dict[str, list[Event]] = defaultdict(list)
    for event in points:
        groups[_bucket_for(event.yes_ask)].append(event)
    rows = []
    for _lo, _hi, label in PRICE_BUCKETS:
        bucket = groups.get(label, [])
        if not bucket:
            continue
        n = len(bucket)
        wins = sum(1 for e in bucket if e.settle_outcome == "yes")
        realised = wins / n
        mean_ask = sum(e.yes_ask for e in bucket) / n
        lo, hi = wilson_interval(wins, n)
        rows.append({
            "bucket": label,
            "n_events": n,
            "mean_yes_ask": round(mean_ask, 4),
            "realised_yes_rate": round(realised, 4),
            "wilson_low": lo,
            "wilson_high": hi,
            "ev_buy_yes": round(realised - mean_ask, 4),
            "within_noise": lo <= mean_ask <= hi,
        })
    return rows


def design_effect(events: list[Event]) -> dict:
    """How much the clustered sample overstates precision."""
    points = event_level_points(events)
    decisions = [e for e in events if e.settle_known()]
    n_dec = len(decisions)
    n_events = len(points)
    return {
        "decisions": n_dec,
        "events": n_events,
        "avg_decisions_per_event": round(n_dec / n_events, 2) if n_events else 0.0,
        "inflation_factor": round(n_dec / n_events, 2) if n_events else 0.0,
        "note": ("A binomial test on decisions overstates precision by roughly the "
                 "square root of this factor; every headline settlement number in "
                 "the report is quoted per event."),
    }


def calibration_by_time(events: list[Event]) -> list[dict]:
    """Same table sliced by time to resolution (does accuracy improve late?)."""
    groups: dict[str, list[Event]] = defaultdict(list)
    for event in events:
        if not event.settle_known():
            continue
        groups[_time_bucket(event.time_to_close_s)].append(event)
    rows = []
    for _lo, _hi, label in TIME_BUCKETS:
        bucket = groups.get(label, [])
        if not bucket:
            continue
        n = len(bucket)
        wins = sum(1 for e in bucket if e.settle_outcome == "yes")
        mean_ask = sum(e.yes_ask for e in bucket) / n
        rows.append({
            "bucket": label,
            "n": n,
            "markets": len({e.ticker for e in bucket}),
            "mean_yes_ask": round(mean_ask, 4),
            "realised_yes_rate": round(wins / n, 4),
            "abs_calibration_error": round(abs(wins / n - mean_ask), 4),
            "ev_buy_yes": round(wins / n - mean_ask, 4),
        })
    return rows


def brier_score(events: list[Event], use_mid: bool = True) -> dict:
    """Brier score of the quote as a probability forecast (lower is better)."""
    rows = [e for e in events if e.settle_known()]
    if not rows:
        return {"n": 0}
    total = 0.0
    base_total = 0.0
    base_rate = sum(1 for e in rows if e.settle_outcome == "yes") / len(rows)
    for e in rows:
        price = e.mid if use_mid else e.yes_ask
        outcome = 1.0 if e.settle_outcome == "yes" else 0.0
        total += (price - outcome) ** 2
        base_total += (base_rate - outcome) ** 2
    n = len(rows)
    brier = total / n
    base_brier = base_total / n
    return {
        "n": n,
        "brier": round(brier, 5),
        "brier_base_rate": round(base_brier, 5),
        "brier_skill_score": round(1 - brier / base_brier, 4) if base_brier > 0 else None,
        "market_base_rate": round(base_rate, 4),
    }


def bias_summary(rows: list[dict], min_events: int = 20) -> dict:
    """Numeric verdict on the favourite–longshot question — event-level only.

    ``rows`` must be the event-level table: with clustered decisions the
    decision-level table would happily declare an edge that the independent
    sample cannot support.  A verdict is only issued when each side of the
    price spectrum has at least ``min_events`` independent events.
    """
    if not rows:
        return {"verdict": "no data"}
    cheap = [r for r in rows if r["mean_yes_ask"] <= 0.20]
    rich = [r for r in rows if r["mean_yes_ask"] >= 0.80]
    cheap_n = sum(r.get("n_events", r.get("n", 0)) for r in cheap)
    rich_n = sum(r.get("n_events", r.get("n", 0)) for r in rich)
    def _wavg(rows_in, key):
        denom = sum(r.get("n_events", r.get("n", 0)) for r in rows_in)
        if not denom:
            return None
        return sum(r[key] * r.get("n_events", r.get("n", 0)) for r in rows_in) / denom

    cheap_realised = _wavg(cheap, "realised_yes_rate")
    cheap_price = _wavg(cheap, "mean_yes_ask")
    rich_realised = _wavg(rich, "realised_yes_rate")
    rich_price = _wavg(rich, "mean_yes_ask")
    longshot_edge = round(cheap_realised - cheap_price, 4) if cheap_n else None
    favourite_edge = round(rich_realised - rich_price, 4) if rich_n else None
    verdict = "inconclusive"
    if cheap_n < min_events or rich_n < min_events:
        verdict = f"insufficient independent events (cheap n={cheap_n}, rich n={rich_n}, need {min_events})"
    elif longshot_edge is not None and longshot_edge < -0.02:
        verdict = "longshots over-priced (buy NO)"
    elif favourite_edge is not None and favourite_edge > 0.02:
        verdict = "favourites under-priced (buy YES)"
    return {
        "cheap_yes_n": cheap_n,
        "rich_yes_n_events": rich_n,
        "cheap_mean_ask": round(cheap_price, 4) if cheap_price is not None else None,
        "cheap_realised": round(cheap_realised, 4) if cheap_realised is not None else None,
        "longshot_ev_buy_yes": longshot_edge,
        "rich_yes_n": rich_n,
        "rich_mean_ask": round(rich_price, 4) if rich_price is not None else None,
        "rich_realised": round(rich_realised, 4) if rich_realised is not None else None,
        "favourite_ev_buy_yes": favourite_edge,
        "verdict": verdict,
    }


def study(events: list[Event]) -> dict:
    rows = calibration_table(events)
    return {
        "price_buckets": rows,
        "event_level_buckets": event_level_calibration(events),
        "design_effect": design_effect(events),
        "by_time_to_close": calibration_by_time(events),
        "brier": brier_score(events),
        "bias": bias_summary(event_level_calibration(events)),
        "n_decisions": sum(r["n"] for r in rows),
        "n_markets": len({e.ticker for e in events if e.settle_known()}),
    }
