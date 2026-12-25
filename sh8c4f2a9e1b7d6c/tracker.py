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


def extract_market_rows(api_json: dict) -> list[tuple[str, float]]:
    """Pure parser for Kalshi market-listing responses -> [(ticker, cents)].
    Handles both cents fields (yes_ask) and newer *_dollars fields."""
    rows = []
    markets = api_json.get("markets", []) if isinstance(api_json, dict) else []
    for m in markets:
        ticker = m.get("ticker")
        if not ticker:
            continue
        cents = None
        for field in ("yes_ask_dollars", "yes_bid_dollars", "last_price_dollars"):
            if isinstance(m.get(field), (int, float)):
                cents = m[field] * 100
                break
        if cents is None:
            for field in ("yes_ask", "yes_bid", "last_price"):
                v = m.get(field)
                if isinstance(v, (int, float)):
                    cents = v if v > 1 else v * 100
                    break
        if cents is not None:
            rows.append((ticker, cents))
    return rows


def evaluate_exit_review(trades: list[dict], series: dict[str, list[dict]],
                         jump_cents: float = 10.0) -> list[dict]:
    """Pre-registered v1 exit rule is settle-at-resolution (no discretionary
    early exit). This surfaces INFORMAL flags only: when the tracked price
    has moved >= $0.10 against the backed side since entry, log an
    exit-review with reasoning for the next pre-registration cycle.
    It never auto-exits a position."""
    reviews = []
    for t in trades:
        if t.get("outcome") is not None:
            continue
        rows = [r for r in series.get(t["ticker"], []) if r.get("price_cents") is not None]
        if not rows:
            continue
        latest = rows[-1]["price_cents"] / 100.0
        entry = t["price"]
        # perspective of the backed side: YES price vs entry YES-equivalent
        side_latest = latest if t.get("side", "yes") == "yes" else 1.0 - latest
        move_cents = (side_latest - entry) * 100
        if move_cents <= -jump_cents:
            reviews.append({
                "ticker": t["ticker"], "side": t.get("side", "yes"),
                "entry_price": entry, "latest_backed_price": round(side_latest, 4),
                "move_cents": round(move_cents, 2),
                "flag": "EXIT-REVIEW (against) — price fell >=10c against backed side since entry",
                "reasoning": ("v1 pre-registration holds to settlement; flag logged for ablation/next "
                              "pre-registration. Investigate cause via jump candidate links before acting."),
            })
        elif move_cents >= jump_cents:
            reviews.append({
                "ticker": t["ticker"], "side": t.get("side", "yes"),
                "entry_price": entry, "latest_backed_price": round(side_latest, 4),
                "move_cents": round(move_cents, 2),
                "flag": "PROFIT-LOCK REVIEW (for) — price rose >=10c in favour since entry",
                "reasoning": ("v1 holds to settlement; flagged so the next pre-registration can test a "
                              "profit-lock exit rule out-of-sample instead of improvising one."),
            })
    return reviews


def _pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return round(num / den, 3) if den else None


def time_price_relationship(series: dict[str, list[dict]]) -> list[dict]:
    """Time-vs-price structure per ticker (futures/forex/contracts/perps alike):
    corr(price, epoch) = drift toward/away from resolution; lag-1 autocorr of
    changes ≈ 0 => random-walk-like, <0 => mean-reverting microstructure;
    realised vol per sqrt(hour) from change dispersion. Grouped by ticker
    prefix (e.g. KXNBGAME, KXBTCD, KXHIGHNY) for category comparison."""
    out = []
    for ticker, rows in sorted(series.items()):
        pts = [(r["epoch_seconds"], r["price_cents"]) for r in rows if r.get("price_cents") is not None]
        if len(pts) < 4:
            continue
        ts = [p[0] for p in pts]; xs = [p[1] for p in pts]
        changes = [b - a for a, b in zip(xs, xs[1:])]
        span_h = max((ts[-1] - ts[0]) / 3600.0, 1e-9)
        mean_ch = sum(changes) / len(changes)
        var = sum((c - mean_ch) ** 2 for c in changes) / max(len(changes) - 1, 1)
        vol_per_sqrt_hour = round((var ** 0.5) * (len(changes) / span_h) ** 0.5 * 100 / 100, 3)
        out.append({
            "ticker": ticker,
            "group": ticker.split("-")[0],
            "n": len(pts),
            "span_hours": round(span_h, 3),
            "corr_price_vs_time": _pearson(ts, xs),
            "lag1_autocorr_changes": _pearson(changes[:-1], changes[1:]) if len(changes) >= 4 else None,
            "realized_vol_cents_per_sqrt_hour": vol_per_sqrt_hour,
            "structure": ("drift" if (_pearson(ts, xs) or 0) > 0.5 else
                          "mean-reverting" if (_pearson(changes[:-1], changes[1:]) or 0) < -0.3 else
                          "random-walk-like"),
        })
    return out
