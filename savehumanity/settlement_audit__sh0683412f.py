"""Settlement-consistency audit of verified resolutions (session sh0683412f).

READ-ONLY. Opens the SQLite database with ``mode=ro`` and never writes to it.
No network, no credentials, no orders. Pure standard library.

What it measures on ``market_resolutions`` (the verified YES/NO table):

1. Series families. Each series ticker is mapped to a family by explicit
   prefix rules. Families flagged ``demo_or_test`` contain markets whose
   titles are not real-world events (arithmetic such as "1+1 = 2",
   "KXDEMO*", "KXQUICKSETTLE", placeholder-name soccer matches). They are
   reported separately and should be excluded from any research universe.

2. Strike-ladder monotonicity (invariant). Within one series, one close time
   and one title template, the markets differ only by strike K.
   - "above K" (or "at or above K"): if K2 > K1 and YES at K2, then YES at K1.
   - "below K" (or "at or below K"): if K2 > K1 and YES at K1, then YES at K2.
   Any pair that breaks this implies a settlement-mapping or data error.

3. Timing invariant. settlement_ts must not be earlier than close_time.

4. Price coverage. For each settled ticker, whether ``price_ticks`` holds at
   least one priced observation strictly before close (seconds_to_close > 0,
   non-seed source). Without this, settled outcomes cannot be paired with
   pre-settlement prices, so no calibration or ROI test is possible.

5. Base rates by family with Wilson 95% intervals. Ladder rungs share one
   underlying event, so ``independent_groups`` (distinct series x close_time)
   is reported beside n as the effective sample size.

Heuristic labels (family and demo_or_test) are documented, not proven. They
are derived from ticker and title text only.
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SESSION = "sh0683412f"
SEED_SOURCES = ("seed_synthetic", "SEED_SYNTHETIC")

# Ordered rules: first match wins. (regex on series_ticker, family, demo_or_test)
FAMILY_RULES: List[Tuple[str, str, bool]] = [
    (r"^KXDEMO", "demo_fixture", True),
    (r"^KXQUICKSETTLE", "demo_fixture", True),
    (r"^KXESOCCERGAME", "demo_soccer_placeholder", True),
    # Titles such as "Baltimore (Pablo) wins": placeholder first names in parentheses.
    (r"^KXE[A-Z]*GAME$", "demo_placeholder_game", True),
    (r"^KXUSD[A-Z]{2,4}(AH|15M)$", "fx_opening_rate", False),
    (r"^KX(BTC|ETH|SOL|XRP|DOGE)", "crypto", False),
    (r"^KX(NBA|NFL|NHL|MLB|NCAA|WNBA|MLS)", "sports", False),
    (r"^KX(FED|CPI|GDP|U3|PCE|ECON|LFPR|UNEMP)", "economics", False),
    (r"^KX(INX|NASDAQ|SPX|DOW)", "equity_index", False),
    (r"^KX(WTI|GOLD|SILVER|NATGAS|PLATINUM|PALLADIUM|COPPER)", "commodities", False),
    (r"^KX(TEMP|HIGH|LOW|RAIN|SNOW|PRECIP|CDD|HDD)", "weather", False),
]

RE_THRESHOLD = re.compile(
    r"\b(at or above|above|at or below|below)\s+\$?(-?\d[\d,]*(?:\.\d+)?)",
    re.IGNORECASE,
)


def family_of(series_ticker: str) -> Tuple[str, bool]:
    s = series_ticker or ""
    for pattern, family, demo in FAMILY_RULES:
        if re.search(pattern, s):
            return family, demo
    return "other_unclassified", False


def parse_threshold(title: str) -> Optional[Tuple[str, float, str]]:
    """Return (direction, strike, template) or None.

    direction is 'above' (YES set is downward-closed in strike) or 'below'
    (YES set is upward-closed). template is the title with the strike removed,
    so markets with different wording are never compared.
    """
    if not title:
        return None
    m = RE_THRESHOLD.search(title)
    if not m:
        return None
    word = m.group(1).lower()
    direction = "above" if word.startswith("above") or word == "at or above" else "below"
    try:
        strike = float(m.group(2).replace(",", ""))
    except ValueError:
        return None
    template = title[: m.start(2)] + "{K}" + title[m.end(2):]
    return direction, strike, template


def wilson_interval(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def check_ladders(rows: List[dict]) -> Tuple[List[dict], int, int]:
    """Return (violations, ladders_checked, pairs_checked)."""
    groups: Dict[tuple, List[dict]] = defaultdict(list)
    for r in rows:
        parsed = parse_threshold(r["title"])
        if parsed is None:
            continue
        direction, strike, template = parsed
        groups[(r["series_ticker"], r["close_time"], direction, template)].append(
            {"ticker": r["ticker"], "strike": strike, "yes": r["result"] == "yes"}
        )
    violations: List[dict] = []
    ladders = 0
    pairs = 0
    for (series, close, direction, template), members in groups.items():
        if len(members) < 2:
            continue
        ladders += 1
        members.sort(key=lambda x: x["strike"])
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                lo, hi = members[i], members[j]
                if lo["strike"] == hi["strike"]:
                    continue
                pairs += 1
                if direction == "above":
                    # yes(hi) must imply yes(lo)
                    bad = hi["yes"] and not lo["yes"]
                else:
                    # yes(lo) must imply yes(hi)
                    bad = lo["yes"] and not hi["yes"]
                if bad:
                    violations.append({
                        "series": series, "close_time": close, "direction": direction,
                        "template": template,
                        "low_strike": lo["strike"], "low_ticker": lo["ticker"],
                        "low_yes": lo["yes"],
                        "high_strike": hi["strike"], "high_ticker": hi["ticker"],
                        "high_yes": hi["yes"],
                    })
    return violations, ladders, pairs


def run_audit(db_path: Path) -> dict:
    uri = f"file:{Path(db_path).as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        cur = con.cursor()
        rows = [
            dict(zip(["ticker", "series_ticker", "category", "title", "result",
                      "close_time", "settlement_ts"], r))
            for r in cur.execute(
                "SELECT ticker, series_ticker, category, title, result, close_time, "
                "settlement_ts FROM market_resolutions ORDER BY ticker"
            )
        ]
        # Price coverage: priced, pre-close, non-seed observations per ticker.
        priced_pre_close = set()
        any_tick = set()
        for ticker, sec, bid, ask, last, src in cur.execute(
            "SELECT ticker, seconds_to_close, yes_bid, yes_ask, last_price, source "
            "FROM price_ticks"
        ):
            if src in SEED_SOURCES:
                continue
            any_tick.add(ticker)
            has_px = (bid is not None and ask is not None and not (bid == 0 and ask == 0)) \
                or (last is not None and last > 0)
            if has_px and sec is not None and sec > 0:
                priced_pre_close.add(ticker)
    finally:
        con.close()

    result_values = Counter(r["result"] for r in rows)
    families: Dict[str, dict] = {}
    demo_tickers = []
    for r in rows:
        fam, demo = family_of(r["series_ticker"])
        r["family"], r["demo_or_test"] = fam, demo
        if demo:
            demo_tickers.append(r["ticker"])
        f = families.setdefault(fam, {"n": 0, "yes": 0, "demo_or_test": demo,
                                       "with_pre_close_price": 0, "series": Counter(),
                                       "groups": set()})
        f["n"] += 1
        f["groups"].add((r["series_ticker"], r["close_time"]))
        f["yes"] += int(r["result"] == "yes")
        f["with_pre_close_price"] += int(r["ticker"] in priced_pre_close)
        f["series"][r["series_ticker"]] += 1

    family_table = []
    for fam, f in sorted(families.items(), key=lambda kv: -kv[1]["n"]):
        lo, hi = wilson_interval(f["yes"], f["n"])
        family_table.append({
            "family": fam, "demo_or_test": f["demo_or_test"], "n": f["n"],
            "yes": f["yes"], "yes_rate": round(f["yes"] / f["n"], 4) if f["n"] else None,
            "wilson95": [round(lo, 4), round(hi, 4)],
            "with_pre_close_price": f["with_pre_close_price"],
            "independent_groups": len(f["groups"]),
            "top_series": f["series"].most_common(5),
        })

    violations, ladders, pairs = check_ladders(rows)

    timing_bad = []
    for r in rows:
        if r["close_time"] and r["settlement_ts"]:
            if r["settlement_ts"][:19] < r["close_time"][:19]:
                timing_bad.append(r["ticker"])

    n = len(rows)
    settled_with_px = sum(1 for r in rows if r["ticker"] in priced_pre_close)
    non_demo = [r for r in rows if not r["demo_or_test"]]
    non_demo_priced = sum(1 for r in non_demo if r["ticker"] in priced_pre_close)
    return {
        "session": SESSION,
        "db": str(db_path),
        "read_only": True,
        "totals": {
            "resolutions": n,
            "result_values": dict(result_values),
            "demo_or_test": len(demo_tickers),
            "non_demo_or_test": len(non_demo),
            "with_pre_close_price": settled_with_px,
            "non_demo_with_pre_close_price": non_demo_priced,
            "tickers_with_any_tick": len(any_tick & {r["ticker"] for r in rows}),
        },
        "families": family_table,
        "ladder_check": {
            "ladders_checked": ladders,
            "pairs_checked": pairs,
            "violations": len(violations),
            "violation_samples": violations[:25],
        },
        "timing_check": {"settlement_before_close": len(timing_bad),
                         "samples": timing_bad[:10]},
    }


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out", default="data/settlement_audit/settlement_consistency__sh0683412f.json")
    args = ap.parse_args(argv)
    report = run_audit(Path(args.db))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    t = report["totals"]
    print(f"resolutions={t['resolutions']} demo_or_test={t['demo_or_test']} "
          f"with_pre_close_price={t['with_pre_close_price']} "
          f"ladder_violations={report['ladder_check']['violations']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
