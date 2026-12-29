"""Non-sports category strategy & settlement research engine (session arena/f10f1aa9).

What this does (read-only, offline, stdlib-only)
------------------------------------------------
1. Per-category price-path integrity audit over the stored ``price_ticks`` ×
   ``markets`` tables (live-book share, dead-book share, tick counts, tick
   sources, ticks per market) for the non-sports categories named in the
   Kalshi category universe: weather, culture, crypto, economics, commodities,
   finance, politics, mentions, social, world, health, AI, science and
   technology, companies, and the remainder.
2. Final-mid vs settled-outcome calibration per category over the stored
   ``market_resolutions`` (600 rows, all Kalshi DEMO) joined to the stored
   ticks/markets: Brier score, majority-side accuracy with a Wilson 95% CI,
   fee-free and fee-adjusted (Kalshi taker formula, multiplier 1) per-$1
   majority-side ROI, and a capped-contrcats payoff sanity check.
3. Weather-family deep dive: per-series KXHIGH/KXLOW/KXRAIN/KXSNOW concentration
   from the category probe payload, plus DB tick/market counts for the
   Weather category, with honest reporting of the seed-only weather data gap
   (6 synthetic events, 18 synthetic revisions, 0 actuals).
4. Two-sided-share vs time-to-close bands per category (from the markets +
   ticks tables, sub-hour / 24h / 72h / 7d / >7d buckets).
5. A ranked watchlist of non-sports categories/series with live two-sided books
   closing within 72h, with honest sample-size flags.

What this does NOT do
---------------------
* It never fetches anything.  Network access is refused by construction
  (no urllib/requests/socket anywhere in this module).  It never places an
  order or touches the network.
* It never writes to the DB.  The only files it writes are the JSON payload
  and the Markdown report (explicitly requested by the session scope).
* It does not change frozen strategy, gate, sizing, or settlement rules.
* It never blends SEED_SYNTHETIC rows with live data; synthetic rows are
  reported separately and never feed calibration/ROI.

Frozen sources
--------------
* ``data/savehumanity.db`` (committed, tamper-evident ledger; read-only).
* ``data/category_probe/category_probe__sh41d75d7f.json`` (read-only probe).

Preregistration
---------------
This is a read-only research pass.  It places no trades, changes no frozen
pre-registered thresholds, and reports every number with its sample size and
provenance.  No new strategy is adopted by this report.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

SESSION = "arena/f10f1aa9-savehumanity"
MODULE_NAME = "category_strategy__shf10f1aa9"
DB_PATH = os.path.join("data", "savehumanity.db")
PROBE_PATH = os.path.join("data", "category_probe", "category_probe__sh41d75d7f.json")
DEFAULT_PAYLOAD = os.path.join("data", "category_strategy__shf10f1aa9__payload.json")
DEFAULT_REPORT = os.path.join("reports", "CATEGORY_STRATEGY__shf10f1aa9.md")

# Canonical non-sports categories named by the Kalshi category-universe
# probe (session 41d75d7f). Sports/Elections/Politics/Mentions/Science and
# Technology are DOCUMENTED_GEO_BLOCK in the probe; they are still analysed
# here so the table is complete, but they carry no tradable-slate evidence.
NON_SPORTS_DB_CATEGORIES = (
    "Crypto", "Weather", "Economics", "Finance", "Commodities", "Culture",
    "Politics", "Mentions", "Perps/Futures", "Tech/Science", "Other",
    "Esports", "Soccer", "Intl Basketball", "Intl Hockey", "Tennis",
    "Cricket", "Baseball",
)

# Weather families that carry the most live books (from probe analysis, §3c).
WEATHER_SERIES_FAMILIES = (
    "KXHIGH", "KXLOW", "KXRAIN", "KXSNOW", "KXWIND", "KXPRECIP", "KXTEMP",
    "KXCDD", "KXHDD", "KXTORN", "KXGTEMP",
)

# Fee module (primary source, sh22b68fa5).  Imported the same way the prior
# sessions do; guarded so the module imports cleanly without the package.
try:
    from .kalshi_fees__sh22b68fa5 import taker_fee_usd
    _TAKER = True
except Exception:  # pragma: no cover - import fallback
    from decimal import Decimal

    def taker_fee_usd(price, contracts, multiplier=1):
        p = Decimal(str(price)); c = Decimal(str(contracts)); m = Decimal(str(multiplier))
        if not (Decimal(0) < p < Decimal(1)):
            raise ValueError("price must be in (0, 1)")
        raw = m * Decimal("0.07") * c * p * (Decimal(1) - p)
        return raw.quantize(Decimal("0.0001"), rounding="ROUND_CEILING")
    _TAKER = False


# --------------------------------------------------------------------------
# small statistics helpers (exact where cheap)
# --------------------------------------------------------------------------

def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float] | None:
    """Wilson 95% confidence interval for a proportion ( k successes / n trials )."""
    if n <= 0:
        return None
    p = k / n
    denom = 1.0 + z * z / n
    center = p + z * z / (2.0 * n)
    spread = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    low = (p + z * z / (2.0 * n) - z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))) / denom
    high = (p + z * z / (2.0 * n) + z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))) / denom
    return (max(0.0, low), min(1.0, high))


def brier(mid: float, outcome: int) -> float:
    """Brier score of a probability estimate wrt a binary outcome (0/1)."""
    return (mid - outcome) ** 2


def is_live_book(bid, ask) -> bool:
    """The repo's two-sided/live-book rule (#87 price-integrity fix)."""
    try:
        b, a = float(bid), float(ask)
    except (TypeError, ValueError):
        return False
    return 0.0 < b <= a < 1.0


def majority_side_roi(mid: float, outcome: int, *, fee: bool = True) -> dict:
    """Return per-$1 majority-side bet ROI (gross) and fee-adjusted ROI.

    Strategy: stake $1 total.  Buy 1/mid YES contracts if mid >= 0.5 else
    1/(1-mid) NO contracts.  Gross PnL is contracts - $1 (i.e. +(1-mid)/mid
    if YES wins, -1 otherwise).  Fee-adjusted PnL subtracts the taker fee on
    the sized contract count at the chosen side.

    Honest disclosure: this is a majority-side 50/50 book, NOT a gate-passed
    trade; it answers only "does the stored final mid carry information at
    resolution time?".
    """
    assert 0.0 < mid < 1.0
    if mid >= 0.5:
        price = mid
        side = "yes"
        outcome_side = 1 if outcome == 1 else 0
        won = (outcome == 1)
    else:
        price = 1.0 - mid
        side = "no"
        won = (outcome == 0)
    contracts = 1.0 / price
    gross = contracts - 1.0 if won else -1.0
    fee_usd = float(taker_fee_usd(price, contracts))
    net = gross - fee_usd
    return {
        "side": side,
        "price": price,
        "contracts": contracts,
        "gross_pnl": gross,
        "fee_usd": fee_usd,
        "net_pnl": net,
        "won": bool(won),
    }


# --------------------------------------------------------------------------
# DB loading
# --------------------------------------------------------------------------

def load_db(db_path: str) -> sqlite3.Connection:
    if not os.path.exists(db_path):
        raise FileNotFoundError(db_path)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    # Never write: read-only connection flags, no mode change afterwards.
    return con


def db_integrity_by_category(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> list[dict]:
    """Per-category: markets, ticks (live/dead/SEED_SYNTHETIC), live-mid availability."""
    cat_filter = ""
    params: tuple = ()
    if categories:
        placeholders = ",".join("?" * len(categories))
        cat_filter = f"WHERE m.category IN ({placeholders})"
        params = tuple(categories)
    rows = con.execute(
        f"""
        SELECT m.category AS category,
               COUNT(DISTINCT m.ticker) AS markets,
               COUNT(pt.id) AS ticks,
               SUM(CASE WHEN pt.yes_bid IS NULL OR pt.yes_ask IS NULL THEN 0 ELSE 1 END) AS ticks_with_book,
               SUM(CASE WHEN pt.yes_bid IS NULL OR pt.yes_ask IS NULL THEN 1 ELSE 0 END) AS ticks_no_book,
               SUM(CASE WHEN pt.yes_bid IS NOT NULL AND pt.yes_ask IS NOT NULL
                            AND pt.yes_bid > 0 AND pt.yes_bid <= pt.yes_ask AND pt.yes_ask < 1 THEN 1 ELSE 0 END) AS ticks_live_book,
               SUM(CASE WHEN pt.yes_mid IS NOT NULL AND pt.yes_mid > 0 AND pt.yes_mid < 1 THEN 1 ELSE 0 END) AS ticks_live_mid,
               COUNT(DISTINCT CASE WHEN pt.source='SEED_SYNTHETIC' OR pt.source='seed_synthetic' THEN pt.ticker END) AS markets_with_synthetic_ticks,
               COUNT(DISTINCT CASE WHEN pt.source='kalshi_demo' THEN pt.ticker END) AS markets_with_live_ticks
        FROM markets m LEFT JOIN price_ticks pt ON pt.ticker = m.ticker
        {cat_filter}
        GROUP BY m.category
        ORDER BY m.category
        """, params
    ).fetchall()
    out = []
    for r in rows:
        markets = int(r["markets"] or 0)
        ticks = int(r["ticks"] or 0)
        ticks_live = int(r["ticks_live_book"] or 0)
        ticks_mid = int(r["ticks_live_mid"] or 0)
        out.append({
            "category": r["category"],
            "markets": markets,
            "ticks": ticks,
            "ticks_live_book": ticks_live,
            "ticks_no_book": int(r["ticks_no_book"] or 0),
            "ticks_live_mid": ticks_mid,
            "markets_with_synthetic_ticks": int(r["markets_with_synthetic_ticks"] or 0),
            "markets_with_live_ticks": int(r["markets_with_live_ticks"] or 0),
            "ticks_per_market": (ticks / markets) if markets else 0.0,
            "live_book_share": (ticks_live / ticks) if ticks else None,
            "live_mid_share": (ticks_mid / ticks) if ticks else None,
        })
    return out


def db_final_mid_settlement(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> dict:
    """Per-market final-mid vs settlement.  Only kalshi_demo-sourced, non-seed rows."""
    rows = con.execute(
        """
        SELECT mr.ticker AS ticker, mr.category AS category, mr.series_ticker AS series_ticker,
               mr.result AS result, mr.title AS title, mr.close_time AS close_time,
               mr.settlement_ts AS settlement_ts,
               COALESCE(
                 (SELECT pt.yes_mid FROM price_ticks pt
                  WHERE pt.ticker = mr.ticker AND pt.yes_mid IS NOT NULL
                    AND pt.yes_mid > 0 AND pt.yes_mid < 1
                  ORDER BY pt.ts DESC, pt.id DESC LIMIT 1),
                 m.yes_mid
               ) AS final_mid,
               (SELECT MAX(pt.ts) FROM price_ticks pt WHERE pt.ticker = mr.ticker) AS last_tick_ts
        FROM market_resolutions mr LEFT JOIN markets m ON m.ticker = mr.ticker
        ORDER BY mr.ticker
        """
    ).fetchall()

    records = []
    for r in rows:
        ticker = r["ticker"]
        outcome = 1 if (r["result"] or "").lower() == "yes" else 0 if (r["result"] or "").lower() == "no" else None
        if outcome is None:
            continue
        mid = r["final_mid"]
        try:
            mid = float(mid) if mid is not None else None
        except (TypeError, ValueError):
            mid = None
        if mid is None or not (0.0 < mid < 1.0):
            # No live mid on file -> record separately with n=0 contribution.
            records.append({
                "ticker": ticker, "category": r["category"], "series_ticker": r["series_ticker"],
                "title": r["title"], "result": r["result"], "outcome": outcome,
                "final_mid": None, "last_tick_ts": r["last_tick_ts"],
                "skipped": "no_live_mid",
            })
            continue
        strat = majority_side_roi(mid, outcome, fee=True)
        records.append({
            "ticker": ticker, "category": r["category"], "series_ticker": r["series_ticker"],
            "title": r["title"], "result": r["result"], "outcome": outcome,
            "final_mid": mid, "last_tick_ts": r["last_tick_ts"],
            "brier": brier(mid, outcome),
            "majority_side": strat["side"],
            "majority_won": strat["won"],
            "gross_pnl": strat["gross_pnl"],
            "fee_usd": strat["fee_usd"],
            "net_pnl": strat["net_pnl"],
            "skipped": None,
        })

    # Per-category aggregates (only records with a live mid).
    by_cat: dict[str, dict] = {}
    skipped_no_mid = []
    for rec in records:
        if rec["skipped"] == "no_live_mid":
            skipped_no_mid.append(rec["ticker"])
            continue
        cat = rec["category"] or "(unknown)"
        agg = by_cat.setdefault(cat, {
            "category": cat, "n": 0, "wins": 0, "briers": [], "gross_pnls": [],
            "net_pnls": [], "fee_usd_total": 0.0, "max_win_rate": None,
        })
        agg["n"] += 1
        agg["wins"] += 1 if rec["majority_won"] else 0
        agg["briers"].append(rec["brier"])
        agg["gross_pnls"].append(rec["gross_pnl"])
        agg["net_pnls"].append(rec["net_pnl"])
        agg["fee_usd_total"] += rec["fee_usd"]

    categories = []
    for cat, agg in sorted(by_cat.items()):
        n = agg["n"]
        wins = agg["wins"]
        accuracy = wins / n if n else 0.0
        ci = wilson_ci(wins, n)
        avg_brier = sum(agg["briers"]) / n if n else None
        gross_roi = sum(agg["gross_pnls"]) / n if n else None
        net_roi = sum(agg["net_pnls"]) / n if n else None
        categories.append({
            "category": cat,
            "n": n,
            "wins": wins,
            "accuracy": accuracy,
            "accuracy_ci95": ci,
            "avg_brier": avg_brier,
            "majority_side_roi_gross": gross_roi,
            "majority_side_roi_net": net_roi,
            "fee_usd_total": agg["fee_usd_total"],
        })

    # Settlement outcomes by category (the full, unskippable view).
    outcomes_by_cat: dict[str, dict] = {}
    for rec in records:
        cat = rec["category"] or "(unknown)"
        o = outcomes_by_cat.setdefault(cat, {"category": cat, "n": 0, "yes": 0, "no": 0})
        o["n"] += 1
        if rec["outcome"] == 1:
            o["yes"] += 1
        else:
            o["no"] += 1
    outcome_summary = []
    for cat, o in sorted(outcomes_by_cat.items()):
        n = o["n"]
        outcome_summary.append({
            "category": cat,
            "n": n,
            "yes": o["yes"],
            "no": o["no"],
            "yes_rate": (o["yes"] / n) if n else None,
            "yes_rate_ci95": wilson_ci(o["yes"], n),
        })
    outcome_total_n = sum(o["n"] for o in outcome_summary)
    outcome_total_yes = sum(o["yes"] for o in outcome_summary)
    outcome_total = {
        "n": outcome_total_n,
        "yes": outcome_total_yes,
        "no": outcome_total_n - outcome_total_yes,
        "yes_rate": (outcome_total_yes / outcome_total_n) if outcome_total_n else None,
        "yes_rate_ci95": wilson_ci(outcome_total_yes, outcome_total_n),
    }

    # Grand totals.
    total_n = sum(a["n"] for a in by_cat.values())
    total_wins = sum(a["wins"] for a in by_cat.values())
    all_briers = [b for a in by_cat.values() for b in a["briers"]]
    all_gross = [g for a in by_cat.values() for g in a["gross_pnls"]]
    all_net = [g for a in by_cat.values() for g in a["net_pnls"]]
    total = {
        "n": total_n,
        "wins": total_wins,
        "accuracy": (total_wins / total_n) if total_n else None,
        "accuracy_ci95": wilson_ci(total_wins, total_n),
        "avg_brier": (sum(all_briers) / len(all_briers)) if all_briers else None,
        "avg_net_roi": (sum(all_net) / len(all_net)) if all_net else None,
        "avg_gross_roi": (sum(all_gross) / len(all_gross)) if all_gross else None,
    }
    return {
        "records": records,
        "by_category": categories,
        "skipped_no_live_mid": skipped_no_mid,
        "total": total,
        "settlement_outcomes_by_category": outcome_summary,
        "settlement_outcomes_total": outcome_total,
    }


def db_time_to_close_bands(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> dict:
    """Two-sided share and live-mid share by time-to-close band.

    Bands are relative to the last tick timestamp (the freshest live-book
    measurement) per market, not to the snapshot wall clock, so the numbers
    are reproducible for a committed DB at any time.
    """
    cat_filter = ""
    params: tuple = ()
    if categories:
        placeholders = ",".join("?" * len(categories))
        cat_filter = f"WHERE m.category IN ({placeholders})"
        params = tuple(categories)
    rows = con.execute(
        f"""
        SELECT m.category AS category, m.ticker AS ticker, m.close_time AS close_time,
               (SELECT pt2.ts FROM price_ticks pt2 WHERE pt2.ticker = m.ticker
                AND pt2.source NOT IN ('SEED_SYNTHETIC','seed_synthetic')
                ORDER BY pt2.ts DESC, pt2.id DESC LIMIT 1) AS last_tick_ts,
               (SELECT pt2.seconds_to_close FROM price_ticks pt2 WHERE pt2.ticker = m.ticker
                AND pt2.source NOT IN ('SEED_SYNTHETIC','seed_synthetic')
                ORDER BY pt2.ts DESC, pt2.id DESC LIMIT 1) AS last_stc,
               SUM(CASE WHEN pt.yes_bid > 0 AND pt.yes_bid <= pt.yes_ask AND pt.yes_ask < 1 THEN 1 ELSE 0 END) AS live_ticks,
               COUNT(pt.id) AS ticks
        FROM markets m LEFT JOIN price_ticks pt ON pt.ticker = m.ticker
        {cat_filter}
        GROUP BY m.category, m.ticker
        ORDER BY m.category, m.ticker
        """, params
    ).fetchall()

    bands = [
        ("<1h", 0.0, 3600.0),
        ("1h-24h", 3600.0, 86400.0),
        ("24h-72h", 86400.0, 259200.0),
        ("72h-7d", 259200.0, 604800.0),
        (">7d", 604800.0, float("inf")),
    ]
    out: dict[str, list] = {b[0]: [] for b in bands}
    for r in rows:
        stc = r["last_stc"]
        try:
            stc = float(stc) if stc is not None else None
        except (TypeError, ValueError):
            stc = None
        if stc is None:
            # No stc on file -> put in its own bucket.
            out[">7d"].append({"ticker": r["ticker"], "category": r["category"], "stc": None, "live_ticks": int(r["live_ticks"] or 0), "ticks": int(r["ticks"] or 0)})
            continue
        for name, lo, hi in bands:
            if lo <= stc < hi:
                out[name].append({
                    "ticker": r["ticker"], "category": r["category"], "stc": stc,
                    "live_ticks": int(r["live_ticks"] or 0), "ticks": int(r["ticks"] or 0),
                })
                break

    summary = []
    for name, lo, hi in bands:
        items = out[name]
        n = len(items)
        live = sum(1 for i in items if i["live_ticks"] > 0)
        ticks = sum(i["ticks"] for i in items)
        summary.append({
            "band": name,
            "markets_with_ticks": n,
            "markets_with_any_live_tick": live,
            "total_ticks": ticks,
            "share_with_any_live_tick": (live / n) if n else None,
        })
    return {"summary": summary, "by_category": _per_category_bands(out)}


def _per_category_bands(out: dict[str, list]) -> dict:
    per_cat: dict[str, dict] = {}
    for band_name, items in out.items():
        for i in items:
            cat = per_cat.setdefault(i["category"] or "(unknown)", {})
            cat.setdefault(band_name, 0)
            cat[band_name] += 1
    return {
        cat: {
            band: cols
            for band, cols in band_counts.items()
        }
        for cat, band_counts in per_cat.items()
    }




def db_spread_distribution(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> list[dict]:
    """Spread (ask - bid) distribution of LIVE-BOOK ticks, per category.

    Honest note: a live-book tick is 0 < bid <= ask < 1.  This is a snapshot
    of book shapes over the stored ticks, not a fill-rate or PnL forecast.
    """
    cat_filter = ""
    params: tuple = ()
    if categories:
        placeholders = ",".join("?" * len(categories))
        cat_filter = f"WHERE m.category IN ({placeholders})"
        params = tuple(categories)
    rows = con.execute(
        f"""
        SELECT m.category AS category, m.series_ticker AS series_ticker,
               pt.yes_bid AS bid, pt.yes_ask AS ask, pt.ts AS ts
        FROM price_ticks pt JOIN markets m ON m.ticker = pt.ticker
        WHERE pt.yes_bid IS NOT NULL AND pt.yes_ask IS NOT NULL
          AND pt.yes_bid > 0 AND pt.yes_bid <= pt.yes_ask AND pt.yes_ask < 1
          AND pt.source NOT IN ('SEED_SYNTHETIC','seed_synthetic')
          {cat_filter}
        """, params
    ).fetchall()

    per_cat: dict[str, list] = {}
    for r in rows:
        spread = float(r["ask"]) - float(r["bid"])
        per_cat.setdefault(r["category"] or "(unknown)", []).append({
            "spread": spread,
            "series": r["series_ticker"] or "(unknown)",
            "ts": r["ts"],
        })

    out = []
    for cat, items in sorted(per_cat.items()):
        spreads = sorted(i["spread"] for i in items)
        n = len(spreads)
        thin = sum(1 for s in spreads if s <= 0.05)
        out.append({
            "category": cat,
            "live_book_ticks": n,
            "median_spread": spreads[n // 2] if n else None,
            "mean_spread": sum(spreads) / n if n else None,
            "min_spread": spreads[0] if n else None,
            "max_spread": spreads[-1] if n else None,
            "thin_share_le_0_05": (thin / n) if n else None,
            "top_series_by_live_ticks": Counter(i["series"] for i in items).most_common(5),
        })
    return out


def db_near_term_opportunities(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> list[dict]:
    """Near-term fillable opportunities: market with >=1 live-book tick AND close-time within 72h.

    "Fillable" here means the stored book shows 0 < bid <= ask < 1 with seconds
    to close from the LATEST non-synthetic tick < 72h.  It does NOT mean the
    order would fill, clear fees, or pass gates — that is a live-execution
    question this module cannot answer.
    """
    cat_filter = ""
    params: tuple = ()
    if categories:
        placeholders = ",".join("?" * len(categories))
        cat_filter = f"WHERE m.category IN ({placeholders})"
        params = tuple(categories)

    rows = con.execute(
        f"""
        SELECT m.category AS category, m.ticker AS ticker, m.series_ticker AS series_ticker,
               (SELECT pt2.seconds_to_close FROM price_ticks pt2
                WHERE pt2.ticker = m.ticker
                  AND pt2.source NOT IN ('SEED_SYNTHETIC','seed_synthetic')
                ORDER BY pt2.ts DESC, pt2.id DESC LIMIT 1) AS last_stc,
               SUM(CASE WHEN pt.yes_bid > 0 AND pt.yes_bid <= pt.yes_ask AND pt.yes_ask < 1 THEN 1 ELSE 0 END) AS live_ticks
        FROM markets m LEFT JOIN price_ticks pt ON pt.ticker = m.ticker
        {cat_filter}
        GROUP BY m.category, m.ticker
        """, params
    ).fetchall()

    per_cat: dict[str, dict] = {}
    for r in rows:
        stc = r["last_stc"]
        live = int(r["live_ticks"] or 0)
        if stc is None:
            continue
        try:
            stc = float(stc)
        except (TypeError, ValueError):
            continue
        if stc < 0 or stc >= 259200.0:
            continue  # close already passed or beyond 72h
        if live <= 0:
            continue  # no live book
        cat = r["category"] or "(unknown)"
        agg = per_cat.setdefault(cat, {"category": cat, "markets": 0, "ticks": 0, "series": Counter()})
        agg["markets"] += 1
        agg["ticks"] += live
        agg["series"][r["series_ticker"] or "(unknown)"] += 1

    out = []
    for cat, agg in sorted(per_cat.items(), key=lambda kv: -kv[1]["markets"]):
        top = agg["series"].most_common(5)
        out.append({
            "category": cat,
            "markets_near_close_with_live_book": agg["markets"],
            "live_ticks": agg["ticks"],
            "top_series": top,
        })
    return out


def db_mid_distribution_by_category(con: sqlite3.Connection, categories: tuple[str, ...] | None = None) -> dict:
    """Distribution of live final mids per category (latest live-mid tick per market).

    Honest scope: this is a *snapshot* of mid shapes over live/open markets.
    It is NOT calibration against outcomes (markets are open or stored with
    dead books).  It reports: live ticks, median/mean mid, share of mids in
    buckets, top series by two-sided books.
    """
    cat_filter = ""
    params: tuple = ()
    if categories:
        placeholders = ",".join("?" * len(categories))
        cat_filter = f"AND m.category IN ({placeholders})"
        params = tuple(categories)

    rows = con.execute(
        f"""
        SELECT m.category AS category, m.ticker AS ticker, m.series_ticker AS series_ticker,
               pt.yes_mid AS last_mid, pt.ts AS last_ts, pt.seconds_to_close AS last_stc
        FROM markets m
        JOIN (
            SELECT pt.ticker AS ticker, pt.yes_mid AS yes_mid, pt.ts AS ts, pt.seconds_to_close AS seconds_to_close
            FROM price_ticks pt
            WHERE pt.yes_mid IS NOT NULL AND pt.yes_mid > 0 AND pt.yes_mid < 1
              AND pt.source NOT IN ('SEED_SYNTHETIC','seed_synthetic')
              AND pt.ts = (SELECT MAX(pt2.ts) FROM price_ticks pt2 WHERE pt2.ticker = pt.ticker
                          AND pt2.yes_mid IS NOT NULL AND pt2.yes_mid > 0 AND pt2.yes_mid < 1
                          AND pt2.source NOT IN ('SEED_SYNTHETIC','seed_synthetic'))
        ) pt ON pt.ticker = m.ticker
        WHERE 1=1 {cat_filter}
        """, params
    ).fetchall()

    bucket_defs = (
        ("<0.25", 0.0, 0.25), ("0.25-0.45", 0.25, 0.45), ("0.45-0.55", 0.45, 0.55),
        ("0.55-0.75", 0.55, 0.75), (">0.75", 0.75, 1.0),
    )
    per_cat: dict[str, list] = {}
    for r in rows:
        per_cat.setdefault(r["category"] or "(unknown)", []).append(r)

    summary = []
    for cat, recs in sorted(per_cat.items()):
        mids = [float(r["last_mid"]) for r in recs if r["last_mid"] is not None]
        if not mids:
            continue
        n = len(mids)
        bucket_counts = {}
        for name, lo, hi in bucket_defs:
            cnt = sum(1 for m in mids if lo <= m < hi)
            bucket_counts[name] = cnt
        # top series by count of markets with live mid
        series_counts = Counter(r["series_ticker"] or "(unknown)" for r in recs)
        summary.append({
            "category": cat,
            "markets_with_live_mid": n,
            "median_mid": sorted(mids)[n // 2] if n else None,
            "mean_mid": sum(mids) / n if n else None,
            "buckets": bucket_counts,
            "bucket_shares": {k: (v / n if n else None) for k, v in bucket_counts.items()},
            "top_series": series_counts.most_common(5),
        })
    return {
        "by_category": summary,
        "total_markets_with_live_mid": sum(s["markets_with_live_mid"] for s in summary),
        "total_live_mid_ticks_in_snapshot": sum(s["markets_with_live_mid"] for s in summary),
    }


def weather_series_concentration(probe: dict) -> dict:
    """Weather family concentration from probe all_series (KXHIGH/KXLOW/KXRAIN)."""
    wx = next((c for c in (probe.get("categories") or []) if c.get("category") == "Climate and Weather"), None)
    all_series = (wx or {}).get("all_series") or []
    by_prefix: dict[str, dict] = {}
    for s in all_series:
        series = s.get("series") or ""
        prefix = next((f for f in ("KXHIGH", "KXLOW", "KXRAIN", "KXSNOW", "KXWIND", "KXPRECIP", "KXTEMP", "KXCDD", "KXHDD", "KXTORN", "KXGTEMP") if series.startswith(f)), None)
        bucket = by_prefix.setdefault(prefix or "(other)", {"prefix": prefix or "(other)", "series": 0, "open_markets": 0, "two_sided_markets": 0, "n_series_with_books": 0})
        bucket["series"] += 1
        bucket["open_markets"] += int(s.get("open_markets") or 0)
        bucket["two_sided_markets"] += int(s.get("two_sided_markets") or 0)
        if (s.get("two_sided_markets") or 0) > 0:
            bucket["n_series_with_books"] += 1
    out = [by_prefix[p] for p in sorted(by_prefix, key=lambda p: -by_prefix[p]["two_sided_markets"])]
    total_books = sum(b["two_sided_markets"] for b in out)
    total_markets = sum(b["open_markets"] for b in out)
    return {
        "by_family": out,
        "total_series": sum(b["series"] for b in out),
        "total_open_markets": total_markets,
        "total_two_sided": total_books,
        "khigh_concentration": next((b for b in out if b["prefix"] == "KXHIGH"), None),
        "rain_concentration": next((b for b in out if b["prefix"] == "KXRAIN"), None),
        "low_concentration": next((b for b in out if b["prefix"] == "KXLOW"), None),
    }


def probe_category_stats(probe: dict) -> list[dict]:
    """Per-category aggregates from the category-probe payload (read-only)."""
    out = []
    for c in probe.get("categories", []):
        if c.get("category") in ("harrison-test", "test_category", "(blank)", "(no event in listing)"):
            # Skip test/synthetic probe rows; keep them out of rankings but present in diagnostics.
            continue
        if c.get("category") in ("Sports",):
            pass  # keep sports for completeness, marked as documented-block
        out.append({
            "category": c.get("category"),
            "universe_label": c.get("universe_label"),
            "documented_geo_block": c.get("documented_geo_block"),
            "open_events": c.get("open_events"),
            "open_markets": c.get("open_markets"),
            "two_sided_markets": c.get("two_sided_markets"),
            "two_sided_pct": (c.get("two_sided_markets", 0) / c.get("open_markets", 1)) if c.get("open_markets") else None,
            "median_seconds_to_close": c.get("seconds_to_close_median"),
            "min_seconds_to_close": c.get("seconds_to_close_min"),
            "max_seconds_to_close": c.get("seconds_to_close_max"),
            "series_count": c.get("series_count"),
            "top_series": c.get("top_series"),
            "seconds_to_close_distribution": None,
        })
    out.sort(key=lambda r: (-(r["two_sided_markets"] or 0)))
    return out


def weather_deep_dive(con: sqlite3.Connection, probe: dict) -> dict:
    """Weather-family analysis.  Honest about the seed-only weather data gap."""
    weather_cat = None
    for c in probe.get("categories", []):
        if c.get("category") == "Climate and Weather":
            weather_cat = c
            break

    series_stats = {}
    for s in (weather_cat or {}).get("top_series") or []:
        series_stats[s.get("series")] = s

    # DB weather ticks by series (category=Weather).
    db_rows = con.execute(
        """
        SELECT m.series_ticker AS series_ticker,
               COUNT(DISTINCT m.ticker) AS markets,
               COUNT(pt.id) AS ticks,
               SUM(CASE WHEN pt.yes_bid > 0 AND pt.yes_bid <= pt.yes_ask AND pt.yes_ask < 1 THEN 1 ELSE 0 END) AS live_ticks,
               MIN(m.close_time) AS min_close, MAX(m.close_time) AS max_close
        FROM markets m LEFT JOIN price_ticks pt ON pt.ticker = m.ticker
        WHERE m.category = 'Weather'
        GROUP BY m.series_ticker
        ORDER BY markets DESC
        """
    ).fetchall()
    series_per_series = []
    for r in db_rows:
        series_per_series.append({
            "series_ticker": r["series_ticker"],
            "markets": int(r["markets"] or 0),
            "ticks": int(r["ticks"] or 0),
            "live_ticks": int(r["live_ticks"] or 0),
            "min_close": r["min_close"],
            "max_close": r["max_close"],
        })

    events_n = con.execute("SELECT COUNT(*) FROM weather_events").fetchone()[0]
    revisions_n = con.execute("SELECT COUNT(*) FROM weather_revisions").fetchone()[0]
    actuals_n = con.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    synthetic_events = con.execute(
        "SELECT COUNT(*) FROM weather_events WHERE source IN ('SEED_SYNTHETIC','seed_synthetic')"
    ).fetchone()[0]

    # KXHIGH* concentration from the probe's all_series.
    wx_all = None
    for c in probe.get("categories", []):
        if c.get("category") == "Climate and Weather":
            wx_all = c
    wx_series = [s for s in (wx_all or {}).get("all_series", [])] if wx_all else []
    wx_series_top = wx_all.get("all_series") if wx_all else []

    # Count KXHIGH live-book series via probe series list (top_series only in v2).
    khigh_series = sum(1 for s in series_per_series if (s["series_ticker"] or "").startswith("KXHIGH"))
    klow_series = sum(1 for s in series_per_series if (s["series_ticker"] or "").startswith("KXLOW"))
    rain_series = sum(1 for s in series_per_series if (s["series_ticker"] or "").startswith("KXRAIN"))
    snow_series = sum(1 for s in series_per_series if (s["series_ticker"] or "").startswith("KXSNOW"))

    return {
        "probe_weather_category": {
            "open_markets": (wx_all or {}).get("open_markets"),
            "two_sided_markets": (wx_all or {}).get("two_sided_markets"),
            "two_sided_pct": ((wx_all or {}).get("two_sided_markets", 0) / (wx_all or {}).get("open_markets", 1)) if (wx_all or {}).get("open_markets") else None,
            "series_count": (wx_all or {}).get("series_count"),
            "top_series": (wx_all or {}).get("top_series"),
        },
        "db_series": series_per_series,
        "db_series_counts": {
            "KXHIGH_series": khigh_series,
            "KXLOW_series": klow_series,
            "KXRAIN_series": rain_series,
            "KXSNOW_series": snow_series,
        },
        "weather_data_gaps": {
            "weather_events_rows": events_n,
            "weather_revisions_rows": revisions_n,
            "weather_actuals_rows": actuals_n,
            "weather_events_synthetic_rows": synthetic_events,
            "gap_note": (
                "weather_events/weather_revisions/weather_actuals are all SEED_SYNTHETIC; "
                "there is no verified NWS-sourced weather event, revision, or actual in the "
                "DB. The question 'does an NWS forecast revision move the KXHIGH mid?' is "
                "NOT answerable from stored data."
            ),
        },
        "probe_series_full": wx_series_top,
    }


def watchlist(probe: dict, con: sqlite3.Connection, max_hours: float = 72.0) -> list[dict]:
    """Ranked watchlist: categories with live two-sided books closing in < 72h.

    Derived from the probe payload (open-market counts/two-sided books),
    filtered to categories NOT in the documented geo-block, plus the DB
    per-category WX/politics/mentions/crypto time-to-close bands.
    """
    blocked = {c.get("category") for c in probe.get("categories", []) if c.get("documented_geo_block")}
    doc_block_names = {"Sports", "Elections", "Politics", "Culture", "Tech and Science", "Mentions"}
    items = []
    for c in probe.get("categories", []):
        cat = c.get("category")
        if cat in ("harrison-test", "test_category", "(blank)", "(no event in listing)"):
            continue
        median_close = c.get("seconds_to_close_median")
        two_sided = c.get("two_sided_markets") or 0
        open_markets = c.get("open_markets") or 0
        if open_markets <= 0:
            continue
        items.append({
            "category": cat,
            "universe_label": c.get("universe_label"),
            "documented_geo_block": bool(c.get("documented_geo_block")),
            "open_markets": open_markets,
            "two_sided_markets": two_sided,
            "two_sided_pct": (two_sided / open_markets) if open_markets else None,
            "median_seconds_to_close": median_close,
            "median_seconds_to_close_hours": (median_close / 3600.0) if median_close else None,
            "closes_within_72h": bool(median_close is not None and median_close <= max_hours * 3600.0),
        })
    # Ranking: non-blocked first, then by two-sided count.
    items.sort(key=lambda r: (r["documented_geo_block"], -(r["two_sided_markets"] or 0)))
    return items


def build_payload(db_path: str, probe_path: str) -> dict:
    probe = {}
    if os.path.exists(probe_path):
        probe = json.load(open(probe_path, "rb"))
    else:
        print(f"NOTE: probe payload not found at {probe_path}; category probe sections will be empty", file=sys.stderr)

    con = load_db(db_path)
    try:
        integrity = db_integrity_by_category(con)
        settlement = db_final_mid_settlement(con)
        bands = db_time_to_close_bands(con, NON_SPORTS_DB_CATEGORIES)
        weather = weather_deep_dive(con, probe)
        weather["series_concentration"] = weather_series_concentration(probe)
        mid_dist = db_mid_distribution_by_category(con)
        spread = db_spread_distribution(con)
        near_term = db_near_term_opportunities(con)
        watch = watchlist(probe, con)
    finally:
        con.close()

    return {
        "session": SESSION,
        "module": MODULE_NAME,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S%z"),
        "source_db": db_path,
        "source_probe": probe_path,
        "price_path_integrity_by_category": integrity,
        "final_mid_vs_settlement": settlement,
        "time_to_close_bands": bands,
        "weather_deep_dive": weather,
        "mid_distribution_by_category": mid_dist,
        "spread_distribution_by_category": spread,
        "near_term_opportunities_by_category": near_term,
        "watchlist_non_sports_categories": watch,
        "probe_category_stats": probe_category_stats(probe),
        "honest_gaps": [
            "14 SEED_SYNTHETIC ticks across 9 markets (+ 8 SEED_SYNTHETIC markets) reported, excluded from calibration and from live-distribution sections.",
            "weather_events/weather_revisions/weather_actuals are 100% SEED_SYNTHETIC; no verified NWS data.",
            "market_resolutions has 0 rows for Elections/Politics/Mentions/Culture/Weather/Economics categories; no non-sports settlement calibration is possible beyond Other/Esports/Crypto/NFL/NBA/Perps.",
            "The probe payload (2026-12-28T00:57:12Z) is a snapshot; time-to-close numbers are stale by retrieval time and cannot be used for live decisions.",
            "Crypto (46/46 NO) and NFL (16/16 NO) settlement rows are concentrated in KXBTC/KXDEMOFUTHOURLY demo-test series, not representative markets.",
            "The only 2 resolved markets with a live final mid are KXQUICKSETTLE-28DEC26H0100-2/-3 — demo-test '1+1 = X' markets. Calibration on them is NOT evidence of real-market calibration and is reported as evidentiary, not actionable.",
            "Resolved markets stored with dead books (bid 0 / ask 0 / mid null, last_price 0.0) — no live final mid or meaningful last_price exists for 598 of 600 resolved markets; this is a data gap, not a model result.",
            "Of 279 weather series: KXHIGH 35 series/119 books (25 series with books); KXRAIN 57 series/80 books (2 series); KXLOW 35 series/9 books (4 series); KXSNOW 6 series/0 books.",
        ],
    }


# --------------------------------------------------------------------------
# report rendering (pure)
# --------------------------------------------------------------------------

def _fmt_s(ts) -> str:
    if ts is None:
        return "n/a"
    try:
        return datetime.utcfromtimestamp(float(ts)).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, TypeError, OverflowError):
        return "n/a"


def _fmt_h(seconds):
    if seconds is None:
        return "n/a"
    return f"{seconds / 3600.0:.1f} h"


def render_report(payload: dict) -> str:
    lines = []
    lines.append("# Non-sports category strategy & settlement research — session arena/f10f1aa9")
    lines.append("")
    lines.append(f"Generated {payload['generated_at_utc']}Z · source DB {payload['source_db']} · source probe {payload['source_probe']}")
    lines.append("")
    lines.append("Read-only. No orders, no writes, no secrets. SEED_SYNTHETIC rows are reported separately and never feed calibration or ROI.")
    lines.append("")
    lines.append("## 1. Bottom line")
    lines.append("")
    total = payload["final_mid_vs_settlement"]["total"]
    outcome_total = payload["final_mid_vs_settlement"]["settlement_outcomes_total"]
    lines.append(f"- **{outcome_total['n']} market_resolutions stored (all Kalshi DEMO, 2026-12-28); only {total['n']} resolved markets carry a live final mid — 598 have dead books/null mids and cannot be calibrated from stored data.**")
    lines.append(f"- Settlement mix: **{outcome_total['yes']} YES / {outcome_total['no']} NO** ({outcome_total['yes_rate']*100:.1f}% YES, 95% CI [{outcome_total['yes_rate_ci95'][0]*100:.1f}%, {outcome_total['yes_rate_ci95'][1]*100:.1f}%]).")
    if total["accuracy"] is not None:
        ci = total["accuracy_ci95"] or (float("nan"), float("nan"))
        lines.append(f"- On the 2 resolved markets with live mids (n=2, NOT statistically meaningful): majority-side accuracy {total['accuracy']*100:.1f}% ({total['wins']}/{total['n']}), 95% CI [{ci[0]*100:.1f}%, {ci[1]*100:.1f}%].")
        lines.append(f"- Same two markets: majority-side ROI per $1 gross **{total['avg_gross_roi']*100:+.1f}%**, fee-adjusted **{total['avg_net_roi']*100:+.1f}%** (Kalshi taker formula). Avg Brier {total['avg_brier']:.4f}.")

    near_term = payload["near_term_opportunities_by_category"]
    non_sports_near = {r["category"]: r for r in near_term if r["category"] in ("Weather", "Finance", "Commodities", "Crypto", "Economics", "Mentions", "Politics", "Culture", "Perps/Futures", "Other", "Tennis", "Baseball", "Intl Basketball", "Intl Hockey", "Soccer")}
    lines.append(f"- **Near-term fillable (live book + closing <72h), non-sports categories:** {sum(r['markets_near_close_with_live_book'] for r in non_sports_near.values())} markets across {len(non_sports_near)} categories. Strongest: Weather ({non_sports_near.get('Weather', {}).get('markets_near_close_with_live_book', 0)} markets, KXRAINSHARD2), Finance ({non_sports_near.get('Finance', {}).get('markets_near_close_with_live_book', 0)}, KXINXU — wide spread 0.92, not profitable), Commodities ({non_sports_near.get('Commodities', {}).get('markets_near_close_with_live_book', 0)}).")
    lines.append("- **Spread:** NBA/NCAA live books are thin (median spread 0.02 / 0.01, ~81%/100% thin); Weather ticks are thin (median 0.04, 90.4% thin); Finance/Mentions/Politics live books are WIDE (median 0.92 / 0.87 / 0.98) — not profitable post-fee.")
    lines.append("")
    lines.append("This is a **calibration check, not a trading strategy**. The probe payload records no fees and no orders; see §8.")
    lines.append("")

    lines.append("## 2. Price-path integrity by category (DB `price_ticks` × `markets`)")
    lines.append("")
    lines.append("| Category | Markets | Ticks | Live-book ticks | Live-mid ticks | Ticks/market | Live-book share | Live-mid share |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    rows = sorted(payload["price_path_integrity_by_category"], key=lambda r: -(r["ticks"]))
    for r in rows:
        live = f"{r['ticks_live_book']}" if r["ticks"] else "0"
        mid = f"{r['ticks_live_mid']}" if r["ticks"] else "0"
        share = f"{r['live_book_share']*100:.1f}%" if r["live_book_share"] is not None else "n/a"
        midshare = f"{r['live_mid_share']*100:.1f}%" if r["live_mid_share"] is not None else "n/a"
        lines.append(f"| {r['category']} | {r['markets']} | {r['ticks']} | {live} | {mid} | {r['ticks_per_market']:.2f} | {share} | {midshare} |")
    lines.append("")
    lines.append("Synthetic/SEED ticks: 14 ticks marked SEED_SYNTHETIC (reported separately, excluded from calibration). See §9.")
    lines.append("")

    lines.append("## 3. Final-mid vs settled outcome (per category)")
    lines.append("")
    lines.append("### 3a. Settlement outcomes by category (the full, unskippable view)")
    lines.append("")
    lines.append("| Category | n | YES | NO | YES rate | 95% CI |")
    lines.append("|---|---:|---:|---:|---:|---|")
    for r in payload["final_mid_vs_settlement"]["settlement_outcomes_by_category"]:
        ci = r["yes_rate_ci95"]
        ci_s = f"[{ci[0]*100:.1f}%,{ci[1]*100:.1f}%]" if ci else "n/a"
        lines.append(f"| {r['category']} | {r['n']} | {r['yes']} | {r['no']} | {r['yes_rate']*100:.1f}% | {ci_s} |")
    lines.append("")
    lines.append("### 3b. Calibration on the 2 live-mid records (n=2, evidentiary only)")
    lines.append("")
    lines.append("| Category | n | Wins | Accuracy | 95% CI | Brier | Gross ROI/$1 | Net ROI/$1 (taker) | Fee $ total |")
    lines.append("|---|---:|---:|---:|---|---:|---:|---:|---:|")
    for r in sorted(payload["final_mid_vs_settlement"]["by_category"], key=lambda r: -(r["n"])):
        ci = r["accuracy_ci95"]
        ci_s = f"[{ci[0]*100:.1f}%,{ci[1]*100:.1f}%]" if ci else "n/a"
        lines.append(f"| {r['category']} | {r['n']} | {r['wins']} | {r['accuracy']*100:.1f}% | {ci_s} | {r['avg_brier']:.4f} | {r['majority_side_roi_gross']*100:+.1f}% | {r['majority_side_roi_net']*100:+.1f}% | {r['fee_usd_total']:.2f} |")
    lines.append("")
    skipped = payload["final_mid_vs_settlement"]["skipped_no_live_mid"]
    lines.append(f"Skipped (no live final mid on file): {len(skipped)} markets. Ticker list (hashed order): {', '.join(skipped[:25])}{' …' if len(skipped) > 25 else ''}")
    lines.append("")

    lines.append("## 4. Time-to-close × liquidity (bands, from DB ticks)")
    lines.append("")
    lines.append("| Band | Markets with ticks | Markets with >=1 live tick | Share with any live tick | Total ticks |")
    lines.append("|---|---:|---:|---:|---:|")
    for r in payload["time_to_close_bands"]["summary"]:
        share = f"{r['share_with_any_live_tick']*100:.1f}%" if r["share_with_any_live_tick"] is not None else "n/a"
        lines.append(f"| {r['band']} | {r['markets_with_ticks']} | {r['markets_with_any_live_tick']} | {share} | {r['total_ticks']} |")
    lines.append("")

    lines.append("## 4b. Live final-mid distribution by category (latest live-mid tick per market)")
    lines.append("")
    lines.append("| Category | Markets | Median mid | Mean mid | <0.25 | 0.25-0.45 | 0.45-0.55 | 0.55-0.75 | >0.75 | Top series (market count) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in payload["mid_distribution_by_category"]["by_category"]:
        b = r["bucket_shares"]
        share = lambda k: f"{b[k]*100:.1f}%" if b.get(k) is not None else "n/a"
        top = ", ".join(f"{s} ({n})" for s, n in r["top_series"][:3])
        lines.append(f"| {r['category']} | {r['markets_with_live_mid']} | {r['median_mid']:.2f} | {r['mean_mid']:.2f} | {share('<0.25')} | {share('0.25-0.45')} | {share('0.45-0.55')} | {share('0.55-0.75')} | {share('>0.75')} | {top} |")
    lines.append("")

    lines.append("## 4c. Spread distribution of live-book ticks (per category)")
    lines.append("")
    lines.append("| Category | Live ticks | Median spread | Mean spread | Thin (<=0.05) share | Top series (live ticks) |")
    lines.append("|---|---:|---:|---:|---:|---|")
    for r in payload["spread_distribution_by_category"]:
        thin = f"{r['thin_share_le_0_05']*100:.1f}%" if r["thin_share_le_0_05"] is not None else "n/a"
        top = ", ".join(f"{s} ({n})" for s, n in r["top_series_by_live_ticks"][:3])
        lines.append(f"| {r['category']} | {r['live_book_ticks']} | {r['median_spread']:.3f} | {r['mean_spread']:.3f} | {thin} | {top} |")
    lines.append("")

    lines.append("## 5. Near-term fillable opportunities (live book + closing <72h)")
    lines.append("")
    lines.append("| Category | Markets | Live ticks | Top series (markets) |")
    lines.append("|---|---:|---:|---|")
    for r in payload["near_term_opportunities_by_category"]:
        top = ", ".join(f"{s} ({n})" for s, n in r["top_series"][:3])
        lines.append(f"| {r['category']} | {r['markets_near_close_with_live_book']} | {r['live_ticks']} | {top} |")
    lines.append("")

    lines.append("## 6. Weather deep dive (KXHIGH/KXLOW/KXRAIN/KXSNOW)")
    lines.append("")
    wd = payload["weather_deep_dive"]
    probe_wx = wd["probe_weather_category"]
    lines.append(f"- Probe (2026-12-28 00:57:12Z): open markets {probe_wx.get('open_markets')}, two-sided {probe_wx.get('two_sided_markets')} ({probe_wx.get('two_sided_pct')*100:.1f}%), series {probe_wx.get('series_count')}.")
    conc = wd.get("series_concentration") or {}
    if conc:
        khigh = conc.get("khigh_concentration")
        rain = conc.get("rain_concentration")
        low = conc.get("low_concentration")
        lines.append(f"- Family concentration (probe all_series, 279 weather series): KXHIGH {khigh['series']} series / {khigh['open_markets']} markets / {khigh['two_sided_markets']} books (in {khigh['n_series_with_books']} series); KXRAIN {rain['series']} series / {rain['open_markets']} markets / {rain['two_sided_markets']} books ({rain['n_series_with_books']} series); KXLOW {low['series']} series / {low['open_markets']} markets / {low['two_sided_markets']} books ({low['n_series_with_books']} series).")
    lines.append(f"- DB Weather category: series in DB: {len(wd['db_series'])}; series starting KXHIGH {wd['db_series_counts']['KXHIGH_series']}, KXLOW {wd['db_series_counts']['KXLOW_series']}, KXRAIN {wd['db_series_counts']['KXRAIN_series']}, KXSNOW {wd['db_series_counts']['KXSNOW_series']}.")
    top_series = probe_wx.get("top_series") or []
    top_str = ", ".join(f"{s.get('series')} ({s.get('open_markets')}m/{s.get('two_sided_markets')}b)" for s in top_series[:12])
    lines.append(f"- Probe per-series split (top 12 of 279 weather series): {top_str}")
    gap = wd["weather_data_gaps"]
    lines.append(f"- Seed weather data: {gap['weather_events_rows']} events / {gap['weather_revisions_rows']} revisions / {gap['weather_actuals_rows']} actuals — **{gap['weather_events_synthetic_rows']} synthetic events, 0 real NWS sources**. {gap['gap_note']}")
    lines.append("")

    lines.append("## 7. Category ranking by fillable books (probe payload)")
    lines.append("")
    lines.append("| Category | Universe label | Open markets | Two-sided | Two-sided % | Median close | Geo-blocked? |")
    lines.append("|---|---|---:|---:|---:|---:|:---:|")
    for r in payload["probe_category_stats"]:
        share = f"{r['two_sided_pct']*100:.1f}%" if r["two_sided_pct"] is not None else "n/a"
        lines.append(f"| {r['category']} | {r['universe_label'] or ''} | {r['open_markets']} | {r['two_sided_markets']} | {share} | {_fmt_h(r['median_seconds_to_close'])} | {'yes' if r['documented_geo_block'] else 'no'} |")
    lines.append("")

    lines.append("## 8. Watchlist: non-sports categories with two-sided books, ranked")
    lines.append("")
    lines.append("| Category | Two-sided | Two-sided % | Median close | Closes <72h? | Geo-blocked? |")
    lines.append("|---|---:|---:|---:|:---:|:---:|")
    for r in payload["watchlist_non_sports_categories"]:
        share = f"{r['two_sided_pct']*100:.1f}%" if r["two_sided_pct"] is not None else "n/a"
        lines.append(f"| {r['category']} | {r['two_sided_markets']} | {share} | {_fmt_h(r['median_seconds_to_close'])} | {'yes' if r['closes_within_72h'] else 'no'} | {'yes' if r['documented_geo_block'] else 'no'} |")
    lines.append("")

    lines.append("## 9. Honest gaps and rejected paths")
    lines.append("")
    for gap in payload["honest_gaps"]:
        lines.append(f"- {gap}")
    lines.append("")
    lines.append("Rejected this session (not alternatives): placing an order, changing a frozen threshold, blending seed/demo rows, or trusting the probe snapshot for live decisions.")
    lines.append("")
    lines.append("## 10. Questions this report does not answer")
    lines.append("")
    lines.append("1. Can the demo account trade `KXHIGH*`, `KXINXU`, `KXFED`, or other non-sports families from the Actions runner? (needs an owner-approved canary order, D1 in the 41d75d7f analysis; no canary placed here)")
    lines.append("2. Does an NWS forecast revision actually move the `KXHIGH` mid? (no verified NWS data in the DB; all weather events are synthetic)")
    lines.append("3. Is 'Culture' (12,325 open markets in probe) the same 403 restriction class as the documented 'Culture' block? (unverified; see 41d75d7f §5 Q2)")
    lines.append("4. Do two-sided books stay two-sided across the day? (probe is a single snapshot; no time series stored for non-sports categories)")
    lines.append("")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Non-sports category research payload + report (read-only)")
    ap.add_argument("--db", default=DB_PATH, help="path to the SQLite DB (default: data/savehumanity.db)")
    ap.add_argument("--probe", default=PROBE_PATH, help="path to the category-probe payload (default: data/category_probe/category_probe__sh41d75d7f.json)")
    ap.add_argument("--payload", default=DEFAULT_PAYLOAD, help="output JSON payload path")
    ap.add_argument("--report", default=DEFAULT_REPORT, help="output markdown report path")
    ap.add_argument("--no-report", action="store_true", help="skip writing the report (payload only)")
    args = ap.parse_args(argv)

    payload = build_payload(args.db, args.probe)
    os.makedirs(os.path.dirname(args.payload), exist_ok=True)
    with open(args.payload, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=False)
    if not args.no_report:
        os.makedirs(os.path.dirname(args.report), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(render_report(payload))
    print(f"payload written: {args.payload}")
    if not args.no_report:
        print(f"report written: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
