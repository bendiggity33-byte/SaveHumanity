"""Daily slate report: today's markets/props with price USD + time in seconds.

Joins the latest stored tick per ticker with market metadata and emits a
simple, scannable Markdown table:
  ticker | title | category | yes bid/ask USD | last price USD |
  latest tick (epoch s) | tick age s | ticks stored | drift USD/hour
Empty store -> honest empty-state report (no invented prices), labelled.
"""
from __future__ import annotations

from ..timeutil import epoch_s, now_iso, now_utc
from .track import time_price_relationship


def build_daily_slate_report(*, markets: list[dict], ticks_by_ticker: dict[str, list[dict]],
                             generated_at: str | None = None, data_label: str) -> str:
    gen = generated_at or now_iso()
    now_s = epoch_s(now_utc())
    lines = [
        "# DAILY SLATE — markets, price (USD) and time (epoch seconds)",
        "",
        f"_Generated {gen} UTC · {data_label}_",
        "",
        "| Ticker | Market | Category | Yes bid $ | Yes ask $ | Last $ | Latest tick (epoch s) | Tick age (s) | Ticks | Drift $/h |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    rows = 0
    for m in sorted(markets, key=lambda x: x.get("ticker", "")):
        ticker = m.get("ticker", "")
        ticks = sorted(ticks_by_ticker.get(ticker, []), key=lambda t: t["ts_epoch_s"])
        if ticks:
            last_tick = ticks[-1]
            rel = time_price_relationship(ticks)
            drift = rel.get("drift_usd_per_hour")
            lines.append(
                f"| `{ticker}` | {m.get('title','')[:60]} | {m.get('category','')} "
                f"| {m.get('yes_bid')} | {m.get('yes_ask')} | {last_tick['price_usd']:.4f} "
                f"| {last_tick['ts_epoch_s']} | {now_s - last_tick['ts_epoch_s']} | {len(ticks)} "
                f"| {drift if drift is None else round(drift,4)} |"
            )
        else:
            lines.append(
                f"| `{ticker}` | {m.get('title','')[:60]} | {m.get('category','')} "
                f"| {m.get('yes_bid')} | {m.get('yes_ask')} | — | — | — | 0 | — |"
            )
        rows += 1
    if rows == 0:
        lines.append("| — | _(no markets collected yet — run track-once / live-slate)_ | | | | | | | | |")
    lines.append("")
    lines.append("Prices are USD (0–1 contracts); times are Unix epoch seconds. "
                 "Drift is (last−first)/hours over stored ticks for that ticker.")
    lines.append("")
    return "\n".join(lines)
