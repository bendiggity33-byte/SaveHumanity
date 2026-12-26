"""Shared read-only helpers for the sh8b476043 pack (stdlib only)."""
from __future__ import annotations

import math
import sqlite3
import statistics
from datetime import datetime, timezone
from pathlib import Path

SESSION = "arena/8b476043-savehumanity"
TAG = "sh8b476043"
HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
GATE_THRESHOLD = 0.75
FEE_RATE = 0.07


def connect_ro(db_path):
    uri = f"file:{Path(db_path).resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def rows(conn, sql, params=()):
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def parse_ts(value):
    """ISO-8601 (Kalshi 'Z' strings) -> epoch seconds, else None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def fmt_ts(epoch):
    if epoch is None:
        return "—"
    return datetime.fromtimestamp(float(epoch), timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def is_valid_book(bid, ask):
    """A two-sided, quotable book. Kalshi demo ingest stores many 0/0 and
    0/1 books; their 'mid' (0.0 or 0.505) is not a price anyone quoted."""
    if bid is None or ask is None:
        return False
    try:
        b, a = float(bid), float(ask)
    except (TypeError, ValueError):
        return False
    return 0.0 < b < 1.0 and 0.0 < a < 1.0 and a >= b


def wilson_interval(wins, n, z=1.96):
    if n <= 0:
        return (0.0, 1.0)
    p = wins / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = (z / den) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4))


def pearson(xs, ys):
    pts = [(float(x), float(y)) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pts) < 3:
        return None
    xs_v = [p[0] for p in pts]
    ys_v = [p[1] for p in pts]
    if statistics.pstdev(xs_v) == 0 or statistics.pstdev(ys_v) == 0:
        return None
    mx, my = statistics.fmean(xs_v), statistics.fmean(ys_v)
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs_v) * sum((y - my) ** 2 for y in ys_v))
    return round(num / den, 4) if den else None


def _ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs, ys):
    pts = [(float(x), float(y)) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pts) < 3:
        return None
    return pearson(_ranks([p[0] for p in pts]), _ranks([p[1] for p in pts]))


def ev_recomputed(model_p, price, fee_rate=FEE_RATE):
    """EV/contract after the house fee assumption: p - c - r*c*(1-c)."""
    if model_p is None or price is None:
        return None
    p, c = float(model_p), float(price)
    return round(p - c - fee_rate * c * (1 - c), 6)


# Seconds-to-close buckets (label, upper bound exclusive).
TIME_BUCKETS = (
    ("<0 (past close)", 0.0),
    ("<1h", 3600.0),
    ("1h-6h", 21600.0),
    ("6h-24h", 86400.0),
    ("1d-7d", 604800.0),
    (">7d", math.inf),
)


def bucket_label(seconds_to_close):
    if seconds_to_close is None:
        return "unknown"
    for label, hi in TIME_BUCKETS:
        if seconds_to_close < hi:
            return label
    return ">7d"


def md_table(headers, data_rows):
    if not data_rows:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in data_rows:
        cells = [str(x).replace("|", "\\|").replace("\n", " ") for x in r]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def money(v, digits=2):
    return "—" if v is None else f"${float(v):,.{digits}f}"
