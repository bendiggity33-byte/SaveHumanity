"""Weather-market research: forecasts vs actuals vs contract prices.

Kalshi weather contracts (e.g. daily high/low temperature brackets for a
city) settle on observed conditions at a named station. This module links,
per market:
  * the NWS forecast issued before the event (and each revision),
  * the eventual observed actual (settlement source / NWS observations),
  * the contract price path over time (from the price tracker).

Research questions it supports (see the weather report):
  1. Do prices react to forecast *revisions*, or only to the first forecast?
  2. How large is the forecast-error distribution vs the market-implied one?
  3. Do prices jump on unexpected weather events (actuals outside forecast
     range), and do they revert?
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ForecastPoint:
    issued_at: str
    valid_from: str
    temperature_f: float | None = None
    precip_probability: float | None = None  # 0..1
    source_url: str = ""
    provider: str = "NWS api.weather.gov"


def forecast_revision_series(forecasts_by_issue: list[list[ForecastPoint]],
                             target_valid_from: str) -> list[dict]:
    """Temperature forecasts for one valid time across successive issues."""
    rows = []
    for issue in forecasts_by_issue:
        issued = issue[0].issued_at if issue else ""
        for fp in issue:
            if fp.valid_from == target_valid_from:
                rows.append({"issued_at": issued, "temperature_f": fp.temperature_f,
                             "precip_probability": fp.precip_probability,
                             "source_url": fp.source_url})
    return sorted(rows, key=lambda r: r["issued_at"])


def revision_deltas(revisions: list[dict]) -> list[dict]:
    out = []
    for i in range(1, len(revisions)):
        prev, cur = revisions[i - 1], revisions[i]
        if prev["temperature_f"] is None or cur["temperature_f"] is None:
            continue
        out.append({"from_issued": prev["issued_at"], "to_issued": cur["issued_at"],
                    "delta_f": cur["temperature_f"] - prev["temperature_f"]})
    return out


def forecast_error(forecast_f: float, actual_f: float) -> float:
    return actual_f - forecast_f


def market_reaction_study(revisions: list[dict], price_series: list[dict]) -> dict:
    """Align forecast revisions with price changes (nearest tick after issue).

    price_series rows: {ts (ISO), price, ts_s}. Returns per-revision price
    moves so the report can state — with data — whether the market moved on
    revisions, stayed put, or moved the wrong way.
    """
    from datetime import datetime

    def to_ts(iso: str) -> int:
        return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())

    ticks = sorted(price_series, key=lambda t: t["ts_s"])
    rows = []
    for rev in revision_deltas(revisions):
        t_issue = to_ts(rev["to_issued"])
        before = [t for t in ticks if t["ts_s"] <= t_issue]
        after = [t for t in ticks if t["ts_s"] > t_issue]
        if before and after:
            rows.append({**rev,
                         "price_before": before[-1]["price"],
                         "price_after_next_tick": after[0]["price"],
                         "price_delta_after_revision": round(
                             after[0]["price"] - before[-1]["price"], 4),
                         "seconds_to_next_tick": after[0]["ts_s"] - t_issue})
    return {"revisions_with_prices": rows,
            "n_revisions": len(rows),
            "mean_abs_price_move_after_revision": (
                round(sum(abs(r["price_delta_after_revision"]) for r in rows) / len(rows), 4)
                if rows else None),
            "note": "Correlation with contract bracket direction must be signed per-contract "
                    "(a warmer revision helps 'above' brackets, hurts 'below')."}


def nws_periods_to_forecast_points(payload: dict[str, Any], issued_at: str) -> list[ForecastPoint]:
    """Convert an NWS forecast payload into ForecastPoint rows."""
    periods = (payload.get("properties") or {}).get("periods") or []
    out = []
    for p in periods:
        temp = p.get("temperature")
        # NWS hourly uses temperature + probabilityOfPrecipitation.value (0-100)
        precip = p.get("probabilityOfPrecipitation") or {}
        pv = precip.get("value") if isinstance(precip, dict) else None
        out.append(ForecastPoint(
            issued_at=issued_at,
            valid_from=p.get("startTime") or "",
            temperature_f=float(temp) if isinstance(temp, (int, float)) else None,
            precip_probability=(pv / 100.0 if isinstance(pv, (int, float)) else None),
            source_url=p.get("startTime", "") and "https://api.weather.gov (forecast gridpoint)",
            provider="NWS api.weather.gov"))
    return out


CITY_STATIONS_NOTE = (
    "Kalshi weather contracts name a specific settlement station/source in their "
    "rules (read rules_primary on the market before trading). This module stores "
    "the NWS point forecast for the city coordinates the operator configures; "
    "matching the exact settlement station is gate G02 provenance work, listed "
    "under Flagged for Review until each series' rules are read and recorded."
)
