"""Small, dependency-free statistics used by the isolated research audit.

The functions in this module are deliberately conservative.  They do not fetch
anything, do not execute orders, and return ``None`` rather than inventing a
correlation when a series is too short or has no variance.
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
import re
from statistics import fmean
from typing import Iterable, Mapping, Any


Number = float | int


def finite_float(value: Any) -> float | None:
    """Return a finite float, or ``None`` for missing/invalid values."""
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def parse_timestamp(value: Any) -> float | None:
    """Parse Unix seconds/milliseconds or an ISO-8601 timestamp.

    Naive ISO values are interpreted as UTC, which is the project convention.
    ``None`` is returned for invalid values instead of silently using the
    current time (which would make an audit non-reproducible).
    """
    numeric = finite_float(value)
    if numeric is not None and not isinstance(value, str):
        if abs(numeric) > 1e14:
            numeric /= 1_000_000
        elif abs(numeric) > 1e11:
            numeric /= 1_000
        return numeric
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            numeric = float(text)
        except ValueError:
            numeric = None
        if numeric is not None:
            if abs(numeric) > 1e14:
                numeric /= 1_000_000
            elif abs(numeric) > 1e11:
                numeric /= 1_000
            return numeric
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    return None


def pearson(xs: Iterable[Number], ys: Iterable[Number]) -> float | None:
    """Pearson correlation, with an explicit insufficient-data result."""
    x = [finite_float(v) for v in xs]
    y = [finite_float(v) for v in ys]
    if len(x) != len(y) or len(x) < 3 or any(v is None for v in x + y):
        return None
    x = [float(v) for v in x]  # type: ignore[arg-type]
    y = [float(v) for v in y]  # type: ignore[arg-type]
    mx, my = fmean(x), fmean(y)
    numerator = sum((a - mx) * (b - my) for a, b in zip(x, y))
    denominator = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    if denominator == 0:
        return None
    return numerator / denominator


def linear_regression(xs: Iterable[Number], ys: Iterable[Number]) -> dict | None:
    """Return slope, intercept and R² for ``y = slope*x + intercept``."""
    x = [finite_float(v) for v in xs]
    y = [finite_float(v) for v in ys]
    if len(x) != len(y) or len(x) < 3 or any(v is None for v in x + y):
        return None
    x = [float(v) for v in x]  # type: ignore[arg-type]
    y = [float(v) for v in y]  # type: ignore[arg-type]
    mx, my = fmean(x), fmean(y)
    ssx = sum((a - mx) ** 2 for a in x)
    if ssx == 0:
        return None
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / ssx
    intercept = my - slope * mx
    ssy = sum((b - my) ** 2 for b in y)
    ss_res = sum((b - (slope * a + intercept)) ** 2 for a, b in zip(x, y))
    r2 = 1.0 - ss_res / ssy if ssy > 0 else None
    return {"n": len(x), "slope": slope, "intercept": intercept, "r2": r2}


def wilson_interval(wins: int, n: int, z: float = 1.959963984540054) -> tuple[float, float] | None:
    """Wilson 95% interval for a binomial win rate.

    This is a descriptive uncertainty interval, not proof that a strategy is
    profitable.  It is returned only when there is at least one observation.
    """
    if n <= 0 or wins < 0 or wins > n:
        return None
    p = wins / n
    z2 = z * z
    denominator = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def _first_number(row: Mapping[str, Any], keys: Iterable[str]) -> float | None:
    for key in keys:
        value = finite_float(row.get(key))
        if value is not None:
            return value
    return None


def _first_text(row: Mapping[str, Any], keys: Iterable[str]) -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def _tick_price(row: Mapping[str, Any]) -> float | None:
    price = _first_number(row, (
        "price_usd", "price", "last_price", "yes_mid", "mid_usd",
        "last_price_usd", "last_price_dollars", "yes_mid_dollars",
    ))
    if price is not None and 0 <= price <= 1:
        return price
    cents = _first_number(row, ("price_cents", "yes_mid_cents", "last_price_cents"))
    if cents is not None and 0 <= cents <= 100:
        return cents / 100.0
    bid = _first_number(row, ("yes_bid", "yes_bid_usd", "yes_bid_dollars", "bid"))
    ask = _first_number(row, ("yes_ask", "yes_ask_usd", "yes_ask_dollars", "ask"))
    if bid is not None and ask is not None and 0 <= bid <= 1 and 0 <= ask <= 1:
        return (bid + ask) / 2.0
    return None


def _tick_time(row: Mapping[str, Any]) -> float | None:
    for key in ("ts", "timestamp", "timestamp_utc", "retrieved_at", "created_at",
                "market_updated_time", "created_time"):
        value = row.get(key)
        if value is not None:
            parsed = parse_timestamp(value)
            if parsed is not None:
                return parsed
    return None


def _synthetic_tick(row: Mapping[str, Any]) -> bool:
    text = " ".join(str(row.get(k, "")) for k in ("source", "ticker", "mode", "status")).upper()
    return bool(re.search(r"(?:^|[^A-Z0-9])(?:SYN|SYNTH|SYNTHETIC|SEED|FIXTURE|MOCK)(?:[^A-Z0-9]|$)", text))


def normalize_tick(row: Mapping[str, Any]) -> dict | None:
    """Normalize the several price-tick schemas present in parallel trees."""
    if not isinstance(row, Mapping):
        return None
    ticker = _first_text(row, ("ticker", "market_ticker", "series_ticker"))
    ts = _tick_time(row)
    price = _tick_price(row)
    if not ticker or ts is None or price is None:
        return None
    close = parse_timestamp(row.get("close_time"))
    seconds_to_close = _first_number(row, ("seconds_to_close", "seconds_to_close_s"))
    if seconds_to_close is None and close is not None:
        seconds_to_close = close - ts
    return {
        "ticker": ticker,
        "ts": ts,
        "price": price,
        "seconds_to_close": seconds_to_close,
        "source": _first_text(row, ("source", "retrieved_via", "provider")) or "unknown",
        "synthetic": _synthetic_tick(row),
    }


def summarize_price_ticks(ticks: Iterable[Mapping[str, Any]], *, min_ticks: int = 5,
                          jump_threshold: float = 0.10,
                          include_synthetic: bool = False) -> dict:
    """Summarize price as a function of time without mixing data provenance.

    Each ``(ticker, source)`` pair is analyzed independently.  A ticker with
    multiple sources is explicitly listed as mixed-source; its series are not
    silently concatenated.  Synthetic ticks are excluded by default.
    """
    groups: dict[tuple[str, str], list[dict]] = {}
    total = 0
    excluded_synthetic = 0
    for raw in ticks:
        tick = normalize_tick(raw)
        if tick is None:
            continue
        total += 1
        if tick["synthetic"] and not include_synthetic:
            excluded_synthetic += 1
            continue
        groups.setdefault((tick["ticker"], tick["source"]), []).append(tick)

    series = []
    for (ticker, source), rows in sorted(groups.items()):
        rows.sort(key=lambda r: r["ts"])
        times = [r["ts"] for r in rows]
        prices = [r["price"] for r in rows]
        elapsed = [t - times[0] for t in times]
        regression = linear_regression(elapsed, prices)
        corr_time = pearson(elapsed, prices)
        close_values = [r["seconds_to_close"] for r in rows]
        corr_close = None
        if all(v is not None for v in close_values):
            corr_close = pearson(close_values, prices)
        moves = [b - a for a, b in zip(prices, prices[1:])]
        jumps = [move for move in moves if abs(move) >= jump_threshold]
        duplicate_timestamps = len(times) - len(set(times))
        item = {
            "ticker": ticker,
            "source": source,
            "n": len(rows),
            "sufficient_sample": len(rows) >= min_ticks,
            "start_ts": times[0],
            "end_ts": times[-1],
            "duration_seconds": times[-1] - times[0],
            "first_price": prices[0],
            "last_price": prices[-1],
            "min_price": min(prices),
            "max_price": max(prices),
            "price_change": prices[-1] - prices[0],
            "correlation_elapsed_price": corr_time,
            "correlation_seconds_to_close_price": corr_close,
            "slope_usd_per_second": regression["slope"] if regression else None,
            "slope_usd_per_hour": regression["slope"] * 3600 if regression else None,
            "r2": regression["r2"] if regression else None,
            "jump_threshold_usd": jump_threshold,
            "jump_count": len(jumps),
            "max_absolute_jump": max((abs(move) for move in moves), default=0.0),
            "duplicate_timestamp_count": duplicate_timestamps,
        }
        series.append(item)

    by_ticker: dict[str, set[str]] = {}
    for ticker, source in groups:
        by_ticker.setdefault(ticker, set()).add(source)
    mixed = sorted(ticker for ticker, sources in by_ticker.items() if len(sources) > 1)
    return {
        "series": series,
        "series_count": len(series),
        "total_ticks": total,
        "analyzed_ticks": sum(item["n"] for item in series),
        "excluded_synthetic_ticks": excluded_synthetic,
        "mixed_source_tickers": mixed,
        "min_ticks": min_ticks,
        "note": "Correlation is descriptive, not causal; series with fewer than min_ticks are not ranked.",
    }


def _nearest_tick_after(rows: list[dict], ts: float, before: float | None = None) -> dict | None:
    candidates = [r for r in rows if r["ts"] >= ts and (before is None or r["ts"] < before)]
    return min(candidates, key=lambda r: r["ts"]) if candidates else None


def weather_event_study(revisions: Iterable[Mapping[str, Any]],
                        ticks: Iterable[Mapping[str, Any]],
                        actuals: Iterable[Mapping[str, Any]] = (), *,
                        include_synthetic: bool = False) -> dict:
    """Describe forecast-revision/price relationships for weather markets.

    This is an event study, not a claim of causation.  A revision pair is used
    only when both endpoints have a subsequent observed price tick.  Actual
    weather errors are matched to the most recent prior forecast revision.
    """
    rev_by_ticker: dict[str, list[dict]] = {}
    for raw in revisions:
        if not isinstance(raw, Mapping):
            continue
        ticker = _first_text(raw, ("ticker", "market_ticker"))
        ts = _tick_time(raw)
        forecast = _first_number(raw, ("forecast_value", "forecast", "value"))
        source = _first_text(raw, ("source", "provider")) or "unknown"
        synthetic = _synthetic_tick(raw)
        if not ticker or ts is None or forecast is None or (synthetic and not include_synthetic):
            continue
        rev_by_ticker.setdefault(ticker, []).append({
            "ts": ts, "forecast": forecast, "source": source,
        })
    tick_by_ticker: dict[str, list[dict]] = {}
    for raw in ticks:
        tick = normalize_tick(raw)
        if tick is None or (tick["synthetic"] and not include_synthetic):
            continue
        tick_by_ticker.setdefault(tick["ticker"], []).append(tick)
    for rows in tick_by_ticker.values():
        rows.sort(key=lambda r: r["ts"])

    actual_by_ticker: dict[str, list[dict]] = {}
    for raw in actuals:
        if not isinstance(raw, Mapping):
            continue
        ticker = _first_text(raw, ("ticker", "market_ticker"))
        ts = _tick_time(raw)
        actual = _first_number(raw, ("actual_value", "actual", "value"))
        synthetic = _synthetic_tick(raw)
        if ticker and ts is not None and actual is not None and (not synthetic or include_synthetic):
            actual_by_ticker.setdefault(ticker, []).append({"ts": ts, "actual": actual})

    output = []
    # Tick-only markets are not weather events.  Restrict the study to
    # tickers with at least one usable revision or actual observation.
    for ticker in sorted(set(rev_by_ticker) | set(actual_by_ticker)):
        revs = sorted(rev_by_ticker.get(ticker, []), key=lambda r: r["ts"])
        price_rows = tick_by_ticker.get(ticker, [])
        pairs = []
        for previous, current in zip(revs, revs[1:]):
            before_tick = _nearest_tick_after(price_rows, previous["ts"], current["ts"])
            after_tick = _nearest_tick_after(price_rows, current["ts"])
            if before_tick is None or after_tick is None:
                continue
            pairs.append({
                "forecast_delta": current["forecast"] - previous["forecast"],
                "price_delta": after_tick["price"] - before_tick["price"],
                "revision_lag_seconds": after_tick["ts"] - current["ts"],
            })
        actual_errors = []
        for actual in sorted(actual_by_ticker.get(ticker, []), key=lambda r: r["ts"]):
            prior = [r for r in revs if r["ts"] <= actual["ts"]]
            if prior:
                actual_errors.append(actual["actual"] - prior[-1]["forecast"])
        forecasts = [p["forecast_delta"] for p in pairs]
        price_deltas = [p["price_delta"] for p in pairs]
        regression = linear_regression(forecasts, price_deltas)
        output.append({
            "ticker": ticker,
            "revision_count": len(revs),
            "paired_revision_count": len(pairs),
            "forecast_price_correlation": pearson(forecasts, price_deltas),
            "price_delta_per_forecast_unit": regression["slope"] if regression else None,
            "mean_revision_lag_seconds": fmean([p["revision_lag_seconds"] for p in pairs]) if pairs else None,
            "actual_error_count": len(actual_errors),
            "mean_actual_minus_forecast": fmean(actual_errors) if actual_errors else None,
            "note": "Descriptive event study; no causal or out-of-sample claim.",
        })
    return {"series": output, "series_count": len(output)}
