"""Time↔price relationship analysis over stored ticks.

For each ticker: correlation of price with time-to-expiry (when expiry is
known), realised volatility per sqrt(hour), drift/hour buckets by
hours-to-expiry, and the largest absolute moves with timestamps — the
input to sharp-move cause hunting and to testing whether edge decays or
grows as expiry approaches (a core question for futures/forex/perp-style
contracts and event markets alike).
"""
from __future__ import annotations

import math

from ..stats_math import pearson, pstdev


def analyze_series(ticks: list[dict], *, expiry_epoch_s: int | None = None) -> dict:
    rows = sorted(ticks, key=lambda t: t["ts_epoch_s"])
    if len(rows) < 2:
        return {"n": len(rows), "note": "insufficient ticks"}
    prices = [float(r["price_usd"]) for r in rows]
    times = [r["ts_epoch_s"] for r in rows]
    rets = [prices[i + 1] - prices[i] for i in range(len(prices) - 1)]
    span_h = (times[-1] - times[0]) / 3600.0
    out = {
        "n": len(rows), "span_hours": round(span_h, 3),
        "first_price": prices[0], "last_price": prices[-1],
        "drift_usd_per_hour": round((prices[-1] - prices[0]) / span_h, 6) if span_h > 0 else None,
        "realized_vol_usd_per_sqrt_hour": round(pstdev(rets) / math.sqrt(span_h / max(len(rets), 1)), 6) if span_h > 0 and len(rets) > 1 else None,
        "max_abs_move_usd": round(max(abs(x) for x in rets), 4) if rets else None,
        "corr_price_vs_time": round(pearson(prices, [t / 3600.0 for t in times]), 4),
    }
    if expiry_epoch_s:
        tte_h = [(expiry_epoch_s - t) / 3600.0 for t in times]
        out["corr_price_vs_hours_to_expiry"] = round(pearson(prices, tte_h), 4)
        buckets: dict[str, list[float]] = {}
        for r, h in zip(rows, tte_h):
            if h < 0:
                continue
            label = "<1h" if h < 1 else "1-6h" if h < 6 else "6-24h" if h < 24 else "1-7d" if h < 168 else ">7d"
            buckets.setdefault(label, []).append(float(r["price_usd"]))
        out["mean_price_by_hours_to_expiry"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(buckets.items())}
        out["ticks_by_bucket"] = {k: len(v) for k, v in sorted(buckets.items())}
    return out


def build_timeprice_report(ticks_by_ticker: dict[str, list[dict]],
                           expiry_by_ticker: dict[str, int | None] | None = None,
                           *, generated_at: str, data_label: str) -> str:
    expiry_by_ticker = expiry_by_ticker or {}
    lines = ["# TIME ↔ PRICE ANALYSIS", "",
             f"_Generated {generated_at} UTC · {data_label}_", "",
             "| Ticker | Ticks | Span h | First $ | Last $ | Drift $/h | Vol $/√h | corr(price,time) | corr(price,hrs-to-expiry) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for ticker in sorted(ticks_by_ticker):
        a = analyze_series(ticks_by_ticker[ticker], expiry_epoch_s=expiry_by_ticker.get(ticker))
        if a.get("n", 0) < 2:
            lines.append(f"| `{ticker}` | {a.get('n',0)} | — | — | — | — | — | — | — |")
            continue
        lines.append(f"| `{ticker}` | {a['n']} | {a['span_hours']} | {a['first_price']:.4f} | {a['last_price']:.4f} "
                     f"| {a['drift_usd_per_hour']} | {a['realized_vol_usd_per_sqrt_hour']} | {a['corr_price_vs_time']} "
                     f"| {a.get('corr_price_vs_hours_to_expiry','—')} |")
    lines.append("")
    lines.append("Descriptive statistics over stored ticks (USD, epoch seconds). "
                 "Correlations near expiry mixes information arrival with mechanical convergence — interpret with the bucket means in the JSON export.")
    lines.append("")
    return "\n".join(lines)
