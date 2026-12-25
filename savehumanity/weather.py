# file-uid: a0da346ae9f3832b (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Weather-market research: how forecasts, revisions and actuals move prices.

Verified Kalshi structure (docs + market rules, checked 2026-12-25):
daily high/low temperature series per city (KXHIGHNY, KXHIGHCHI, ...),
event per city-day, strikes per bracket/threshold. Each market names an NWS
climate-report station code (e.g. CLINYC Central Park — NOT LaGuardia) while
settlement is determined according to The Weather Company (weather.com/kalshi).
Treat NWS CLI as cross-check, not settlement truth. Always read the live
market rules text for the exact station/source before trading a weather market.

Analysis helpers compare forecast revision series vs contract price series:
correlation of (forecast change -> price change), surprise = actual - final
forecast at settlement, and revision timing vs price velocity.
"""
from __future__ import annotations

from .utils import pearson

# Verified series -> station mapping (standard set; confirm in live rules).
WEATHER_SERIES = {
    "KXHIGHNY": {"city": "New York City", "station": "CLINYC (Central Park)", "kind": "daily_high_F"},
    "KXHIGHCHI": {"city": "Chicago", "station": "CLIMDW (Midway)", "kind": "daily_high_F"},
    "KXHIGHLAX": {"city": "Los Angeles", "station": "CLILAX (LAX)", "kind": "daily_high_F"},
    "KXHIGHAUS": {"city": "Austin", "station": "CLIAUS (Bergstrom)", "kind": "daily_high_F"},
    "KXHIGHDEN": {"city": "Denver", "station": "CLIDEN (Denver Intl)", "kind": "daily_high_F"},
    "KXHIGHPHIL": {"city": "Philadelphia", "station": "CLIPHL (Philadelphia Intl)", "kind": "daily_high_F"},
    "KXHIGHMIA": {"city": "Miami", "station": "CLIMIA (verify in rules)", "kind": "daily_high_F"},
    "KXHIGHSEA": {"city": "Seattle", "station": "CLISEA (verify in rules)", "kind": "daily_high_F"},
    "KXHIGHSFO": {"city": "San Francisco", "station": "verify in rules", "kind": "daily_high_F"},
    "KXHIGHDAL": {"city": "Dallas", "station": "verify in rules", "kind": "daily_high_F"},
    "KXHIGHPHX": {"city": "Phoenix", "station": "verify in rules", "kind": "daily_high_F"},
    "KXHIGHHOU": {"city": "Houston", "station": "verify in rules", "kind": "daily_high_F"},
}


def revision_price_analysis(forecast_revisions: list[dict], price_ticks: list[dict]) -> dict:
    """forecast_revisions: {ts_epoch, forecast_high_F}; price_ticks: {ts_epoch_sec, price_usd}
    Aligns each revision with the next price tick and correlates changes."""
    if len(forecast_revisions) < 3 or len(price_ticks) < 3:
        return {"n_revisions": len(forecast_revisions), "n_ticks": len(price_ticks),
                "status": "INSUFFICIENT_DATA",
                "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission."}
    ticks = sorted(price_ticks, key=lambda t: t.get("ts_epoch_sec", t.get("ts_epoch", 0)))
    pairs = []
    for i in range(1, len(forecast_revisions)):
        rt = forecast_revisions[i]["ts_epoch"]
        df = forecast_revisions[i]["forecast_high_F"] - forecast_revisions[i - 1]["forecast_high_F"]
        after = [t for t in ticks if t.get("ts_epoch_sec", t.get("ts_epoch", 0)) >= rt]
        before = [t for t in ticks if t.get("ts_epoch_sec", t.get("ts_epoch", 0)) < rt]
        if after and before:
            dp = after[0]["price_usd"] - before[-1]["price_usd"]
            pairs.append((df, dp))
    if len(pairs) < 3:
        return {"status": "INSUFFICIENT_ALIGNED_PAIRS", "pairs": len(pairs)}
    corr = pearson([a for a, _ in pairs], [b for _, b in pairs])
    # degrees-F per cent implied: regression slope dp/df
    mx = sum(a for a, _ in pairs) / len(pairs)
    my = sum(b for _, b in pairs) / len(pairs)
    den = sum((a - mx) ** 2 for a, _ in pairs)
    slope = sum((a - mx) * (b - my) for a, b in pairs) / den if den else 0.0
    return {
        "status": "OK", "aligned_revision_pairs": len(pairs),
        "correlation_forecast_change_vs_price_change": round(corr, 4),
        "price_change_usd_per_1F_revision": round(slope, 4),
        "interpretation": ("Forecast revisions transmit to price (positive corr)." if corr > 0.3 else
                           "Weak/no transmission detected in this window — check tick alignment/staleness."),
        "pairs": [{"forecast_change_F": df, "price_change_usd": round(dp, 4)} for df, dp in pairs],
    }


def settlement_surprise(forecast_high_F: float, actual_high_F: float, settled_yes: bool,
                        strike_F: float | None = None) -> dict:
    surprise = actual_high_F - forecast_high_F
    out = {"forecast_high_F": forecast_high_F, "actual_high_F": actual_high_F,
           "surprise_F": surprise, "settled_yes": settled_yes}
    if strike_F is not None:
        out["strike_F"] = strike_F
        out["forecast_correct_on_strike"] = (forecast_high_F > strike_F) == settled_yes
        out["surprise_flipped_outcome"] = (surprise != 0 and
                                           ((forecast_high_F > strike_F) != (actual_high_F > strike_F)))
    out["lesson"] = ("Surprise flipped the strike outcome: forecast error, not price inefficiency, "
                     "drove the result." if out.get("surprise_flipped_outcome") else
                     "Outcome matched the final forecast direction.")
    return out
