"""Weather markets: forecast vs actual, forecast revisions vs price moves."""
from __future__ import annotations
import math

def analyze_weather(forecasts: list[dict], actuals: dict | None = None) -> dict:
    """forecasts: {event_ticker, issued_at_utc, forecast_high_f, market_price_usd}
    actuals: {event_ticker: actual_high_f}"""
    actuals = actuals or {}
    by = {}
    for f in forecasts: by.setdefault(f["event_ticker"], []).append(f)
    out = []
    for ev, fs in by.items():
        fs = sorted(fs, key=lambda x: x["issued_at_utc"])
        revs = []
        for a, b in zip(fs, fs[1:]):
            revs.append({"from": a["issued_at_utc"], "to": b["issued_at_utc"],
                         "forecast_revision_f": round(float(b["forecast_high_f"])-float(a["forecast_high_f"]),2),
                         "price_move_usd": round(float(b["market_price_usd"])-float(a["market_price_usd"]),4)})
        # correlation revision magnitude vs price move
        xs = [abs(r["forecast_revision_f"]) for r in revs]; ys = [abs(r["price_move_usd"]) for r in revs]
        corr = 0.0
        if len(xs) >= 3:
            mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
            cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
            vx = sum((x-mx)**2 for x in xs); vy = sum((y-my)**2 for y in ys)
            corr = cov/math.sqrt(vx*vy) if vx and vy else 0.0
        actual = actuals.get(ev)
        final_fc = float(fs[-1]["forecast_high_f"]) if fs else None
        out.append({"event_ticker": ev, "revisions": revs,
                    "corr_|revision|_vs_|price_move|": round(corr,4),
                    "final_forecast_f": final_fc, "actual_f": actual,
                    "forecast_error_f": round(actual-final_fc,2) if (actual is not None and final_fc is not None) else None,
                    "lesson": "Compare final forecast error to settlement band; large revisions with no price move = lagged market; price move with no revision = look for non-forecast news (flag, verify URL)."})
    return {"events": out}
