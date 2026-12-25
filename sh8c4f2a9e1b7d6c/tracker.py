# SH-UID:unique_id('sh8c4f2a9e1b7d6c/tracker.py')
"""24/7 price-as-a-function-of-time tracking (REST polling here; the
demo WebSocket path is documented in kalshi.py and run by Actions).

- Appends (epoch_seconds, ticker, price) rows — time in SECONDS is a
  first-class column alongside price in USD/cents.
- Flags sharp jumps >= $0.10 (configurable) either direction and
  attaches candidate-cause news search links (labelled unverified).
- Tracks each event until Kalshi resolution (result yes/no) and records
  how it resolved.
"""
from __future__ import annotations

import json
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path


def append_price_row(path: Path, ticker: str, price_cents: float | None,
                     source: str, ts: datetime | None = None) -> dict:
    row = {
        "epoch_seconds": int((ts or datetime.now(timezone.utc)).timestamp()),
        "iso": (ts or datetime.now(timezone.utc)).isoformat(),
        "ticker": ticker,
        "price_cents": price_cents,
        "price_usd": (None if price_cents is None else price_cents / 100),
        "source": source,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")
    return row


def load_series(path: Path) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            out.setdefault(r["ticker"], []).append(r)
    for v in out.values():
        v.sort(key=lambda r: r["epoch_seconds"])
    return out


def detect_jumps(series: dict[str, list[dict]], threshold_cents: float = 10.0) -> list[dict]:
    """|Δprice| >= $0.10 between consecutive polls -> candidate-cause links."""
    jumps = []
    for ticker, rows in series.items():
        for prev, cur in zip(rows, rows[1:]):
            if prev["price_cents"] is None or cur["price_cents"] is None:
                continue
            delta = cur["price_cents"] - prev["price_cents"]
            if abs(delta) >= threshold_cents:
                day = (cur.get('iso') or '')[:10] or datetime.fromtimestamp(cur['epoch_seconds'], timezone.utc).date().isoformat()
                q = urllib.parse.quote(f"{ticker} {day} news")
                jumps.append({
                    "ticker": ticker,
                    "from_epoch": prev["epoch_seconds"], "to_epoch": cur["epoch_seconds"],
                    "from_cents": prev["price_cents"], "to_cents": cur["price_cents"],
                    "delta_cents": delta,
                    "candidate_cause_search": f"https://news.google.com/search?q={q}",
                    "candidate_cause_search_alt": f"https://www.google.com/search?q={q}&tbm=nws",
                    "note": "UNVERIFIED candidate cause — open the link and confirm "
                            "a timestamped news event preceded the jump before citing it",
                })
    return jumps


def summarize_series(series: dict[str, list[dict]]) -> list[dict]:
    out = []
    for ticker, rows in sorted(series.items()):
        prices = [r["price_cents"] for r in rows if r["price_cents"] is not None]
        if not prices:
            continue
        out.append({
            "ticker": ticker, "observations": len(rows),
            "first_epoch": rows[0]["epoch_seconds"], "last_epoch": rows[-1]["epoch_seconds"],
            "span_seconds": rows[-1]["epoch_seconds"] - rows[0]["epoch_seconds"],
            "first_cents": prices[0], "last_cents": prices[-1],
            "min_cents": min(prices), "max_cents": max(prices),
        })
    return out


def resolution_lines(resolutions: list[dict]) -> list[str]:
    return [f"{r['ticker']}: resolved **{r['result']}** at {r['resolved_at']} "
            f"(official source: {r['source']})" for r in resolutions]
