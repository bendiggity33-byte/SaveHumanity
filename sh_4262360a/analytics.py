"""Descriptive, per-ticker price-time and weather event studies.

No function infers causation or attaches a news URL unless the input row
already supplied one.  Forecasts and actuals are matched only when the
forecast revision was available at the actual timestamp.
"""
from __future__ import annotations

import math
import statistics
from typing import Any, Iterable

from .walkforward import parse_ts


def _price(row: dict[str, Any]) -> float | None:
    value = row.get("price_usd", row.get("price"))
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def _ticker(row: dict[str, Any]) -> str:
    return str(row.get("ticker") or "UNSPECIFIED")


def _regression(xs: list[float], ys: list[float]) -> tuple[float | None, float | None]:
    if len(xs) < 2 or len(xs) != len(ys):
        return None, None
    xbar, ybar = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - xbar) ** 2 for x in xs)
    syy = sum((y - ybar) ** 2 for y in ys)
    sxy = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    beta = sxy / sxx if sxx > 0 else None
    correlation = sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None
    return beta, correlation


def _price_series(points: list[dict[str, Any]], threshold_usd: float) -> dict[str, Any]:
    points = sorted(points, key=lambda p: p["ts"])
    xs = [p["ts"] for p in points]
    ys = [p["price"] for p in points]
    slope, correlation = _regression(xs, ys)
    moves = []
    for previous, current in zip(points, points[1:]):
        delta = current["price"] - previous["price"]
        if abs(delta) + 1e-12 < threshold_usd:
            continue
        news_urls = list(dict.fromkeys(
            list(previous["row"].get("news_urls") or [])
            + list(current["row"].get("news_urls") or [])
        ))
        moves.append({
            "ticker": current["row"].get("ticker"), "from_price": previous["price"],
            "to_price": current["price"], "delta_usd": delta,
            "from_ts": previous["ts"], "to_ts": current["ts"],
            "seconds_between": current["ts"] - previous["ts"],
            "news_urls": news_urls,
            "news_status": "provided_with_tick" if news_urls else "not_attributed",
        })
    return {
        "n": len(points), "status": "ok" if len(points) >= 2 else "insufficient_observations",
        "first_ts": xs[0] if xs else None, "last_ts": xs[-1] if xs else None,
        "first_price": ys[0] if ys else None, "last_price": ys[-1] if ys else None,
        "slope_usd_per_second": slope, "correlation_time_price": correlation,
        "sharp_moves": moves,
    }


def time_price_summary(ticks: Iterable[dict[str, Any]], threshold_usd: float = 0.10) -> dict[str, Any]:
    """Summarize each ticker independently; never join moves across tickers."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in ticks:
        ts, price = parse_ts(row.get("ts")), _price(row)
        if ts is not None and price is not None:
            grouped.setdefault(_ticker(row), []).append({"ts": ts, "price": price, "row": row})
    series = []
    all_moves = []
    for ticker in sorted(grouped):
        result = _price_series(grouped[ticker], threshold_usd)
        result["ticker"] = ticker
        series.append(result)
        all_moves.extend(result["sharp_moves"])
    total = sum(item["n"] for item in series)
    if not series:
        return {"n": 0, "status": "insufficient_observations", "sharp_moves": [], "series": []}
    # Preserve the original single-ticker fields for callers and reports.
    primary = series[0] if len(series) == 1 else {}
    return {
        "n": total, "status": "ok" if total >= 2 else "insufficient_observations",
        "first_ts": primary.get("first_ts"), "last_ts": primary.get("last_ts"),
        "first_price": primary.get("first_price"), "last_price": primary.get("last_price"),
        "slope_usd_per_second": primary.get("slope_usd_per_second"),
        "correlation_time_price": primary.get("correlation_time_price"),
        "sharp_moves": all_moves, "series": series,
    }


def weather_event_study(revisions: Iterable[dict[str, Any]],
                        ticks: Iterable[dict[str, Any]],
                        actuals: Iterable[dict[str, Any]] | None = None,
                        window_seconds: float = 900.0) -> dict[str, Any]:
    """Measure prior-forecast revisions against subsequent same-ticker prices.

    A revision event uses the latest tick at/before the revision and the first
    tick in the following window.  Delta forecasts are computed per ticker.
    Actuals use only the latest revision at or before the actual timestamp.
    """
    revs = []
    for row in revisions:
        ts = parse_ts(row.get("ts"))
        try:
            forecast = float(row.get("forecast_value"))
        except (TypeError, ValueError):
            continue
        if ts is not None and math.isfinite(forecast):
            revs.append((ts, _ticker(row), forecast, row))
    revs.sort(key=lambda item: (item[0], item[1]))

    normalized_ticks = []
    for row in ticks:
        ts, price = parse_ts(row.get("ts")), _price(row)
        if ts is not None and price is not None:
            normalized_ticks.append({"ts": ts, "price": price, "ticker": _ticker(row), "row": row})

    events = []
    previous_forecast: dict[str, float] = {}
    for ts, ticker, forecast, revision in revs:
        ticker_ticks = [p for p in normalized_ticks if p["ticker"] == ticker]
        before = [p for p in ticker_ticks if p["ts"] <= ts]
        after = [p for p in ticker_ticks if ts < p["ts"] <= ts + window_seconds]
        prior = previous_forecast.get(ticker)
        event = {
            "ticker": revision.get("ticker"), "ts": ts, "forecast_value": forecast,
            "delta_forecast": forecast - prior if prior is not None else None,
            "source": revision.get("source"), "revision_id": revision.get("revision_id"),
        }
        if before and after:
            event.update({
                "price_before": before[-1]["price"], "price_after": after[0]["price"],
                "delta_price": after[0]["price"] - before[-1]["price"],
                "response_seconds": after[0]["ts"] - ts,
            })
        events.append(event)
        previous_forecast[ticker] = forecast

    paired = [e for e in events if e.get("delta_forecast") is not None and e.get("delta_price") is not None]
    beta, correlation = _regression(
        [float(e["delta_forecast"]) for e in paired],
        [float(e["delta_price"]) for e in paired],
    )
    by_ticker = []
    for ticker in sorted({_ticker(e) for e in paired}):
        rows = [e for e in paired if _ticker(e) == ticker]
        ticker_beta, ticker_correlation = _regression(
            [float(e["delta_forecast"]) for e in rows],
            [float(e["delta_price"]) for e in rows],
        )
        by_ticker.append({"ticker": ticker, "n": len(rows), "beta": ticker_beta,
                          "correlation": ticker_correlation})

    actual_comparisons = []
    normalized_actuals = []
    for row in actuals or []:
        ts = parse_ts(row.get("ts"))
        if ts is not None:
            normalized_actuals.append((ts, row))
    normalized_actuals.sort(key=lambda item: item[0])
    for actual_ts, row in normalized_actuals:
        ticker = _ticker(row)
        candidates = [e for e in events if _ticker(e) == ticker and e["ts"] <= actual_ts]
        nearest = max(candidates, key=lambda e: e["ts"]) if candidates else None
        try:
            actual_value = float(row.get("actual_value"))
            if not math.isfinite(actual_value):
                actual_value = None
        except (TypeError, ValueError):
            actual_value = None
        comparison = {
            "ticker": row.get("ticker"), "actual_ts": actual_ts,
            "actual_value": actual_value, "source": row.get("source"),
            "status": "prior_forecast_available" if nearest is not None else "no_prior_forecast_revision",
            "forecast_ts": nearest["ts"] if nearest is not None else None,
            "forecast_value": nearest["forecast_value"] if nearest is not None else None,
            "absolute_error": (abs(actual_value - float(nearest["forecast_value"]))
                               if nearest is not None and actual_value is not None else None),
        }
        actual_comparisons.append(comparison)

    return {
        "n_revisions": len(events), "n_paired_events": len(paired),
        "beta_price_per_forecast_unit": beta, "correlation": correlation,
        "events": events, "by_ticker": by_ticker,
        "actual_comparisons": actual_comparisons,
        "latest_actual_vs_forecast": actual_comparisons[-1] if actual_comparisons else None,
        "interpretation": "descriptive only; no causal/news attribution without verified evidence",
    }
