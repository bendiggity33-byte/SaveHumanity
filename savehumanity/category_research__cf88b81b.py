"""Non-sports category research layer (issue #302, session arena/cf88b81b).

Implements the frozen spec ``strategies_prereg/PREREG_cf88b81b_category_calibration.json``.
Constants and hypotheses here must match that file; if they ever diverge, the
prereg file wins and this module is wrong.

What it does
------------
* ``db_category_stats``: READ-ONLY (sqlite ``mode=ro``) per-category coverage of the
  stored durable store: markets, price ticks, two-sided share, spread, mid jumps
  (>= $0.10 between consecutive live quotes), >= $0.10 move alerts with their
  news-link status, and exchange-verified resolutions.
* ``calibration_report``: pre-registered calibration on settled executable entries
  (the #280 ``entries`` file, read by path). Brier vs naive 0.5, reliability bins with
  Wilson CIs, longshot band, horizon ordering, two-sided share. Each hypothesis gets
  an explicit status: SUPPORTED / FALSIFIED / INSUFFICIENT_N / NO_DATA.
* ``eligibility``: the single rule from the prereg. A category is
  ELIGIBLE_FOR_STRATEGY_TEST only when it is not in the documented runner geo-block
  list, has enough usable entries, and has enough two-sided books. Everything else is
  RESEARCH_ONLY with the failing reason recorded.

What it does NOT do
-------------------
* No credentials, no network, no order or portfolio code. It never writes to the DB.
* It does not place, price, or evaluate trades. It produces evidence only.
* All PnL / returns are gross of fees (fee schedule not verified here).

CLI:
    python -m savehumanity.category_research__cf88b81b \
        --db data/savehumanity.db \
        [--settled-dir <dir with entries__sh04453c81.jsonl.gz and settled_markets__sh04453c81.jsonl.gz>] \
        [--settled-source-commit <git sha of the settled-history branch>] \
        [--out-json data/category_research/category_research__cf88b81b.json] \
        [--out-md reports/CATEGORY_RESEARCH__cf88b81b.md]
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import random
import sqlite3
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

PREREG_ID = "PREREG_cf88b81b_category_calibration"
PREREG_BY_FRAME = {
    "v1_listing_capped_1M_volume_sorted": "PREREG_cf88b81b_category_calibration",
    "v2_series_frame": "PREREG_cf88b81b_category_calibration_v2_series_frame",
}
MIN_N = 100
MIN_TWO_SIDED_SHARE = 0.25
MIN_N_LONGSHOT = 30
MIN_N_BIN = 10
HORIZONS = (15, 60, 1440)
PRIMARY_HORIZON = 60
N_BINS = 10
WILSON_Z = 1.959964
NAIVE = 0.5
BOOTSTRAP_RESAMPLES = 2000
BOOTSTRAP_SEED = 20261229
LONGSHOT_BAND = (0.03, 0.15)
JUMP_USD = 0.10
N_FOR_PLUS_MINUS_005 = 385  # ceil(1.96^2 * 0.25 / 0.05^2)

DEFAULT_OUT_JSON = os.path.join("data", "category_research", "category_research__cf88b81b.json")
DEFAULT_OUT_MD = os.path.join("reports", "CATEGORY_RESEARCH__cf88b81b.md")
DEFAULT_DB = os.path.join("data", "savehumanity.db")

# --- category normalisation ------------------------------------------------
# DB and Kalshi labels differ. Map every observed label to one canonical label so
# the same market class is not split across two rows.
CANONICAL = {
    "weather": "Climate and Weather",
    "climate and weather": "Climate and Weather",
    "finance": "Financials",
    "financials": "Financials",
    "tech/science": "Science and Technology",
    "tech and science": "Science and Technology",
    "science and technology": "Science and Technology",
    "crypto": "Crypto",
    "economics": "Economics",
    "commodities": "Commodities",
    "companies": "Companies",
    "politics": "Politics",
    "elections": "Elections",
    "culture": "Culture",
    "entertainment": "Entertainment",
    "mentions": "Mentions",
    "perps/futures": "Perps/Futures",
    "other": "Other (unclassified)",
    "unknown": "Unknown",
}

# Sports-family and combo labels are OUT OF SCOPE for this non-sports layer.
OUT_OF_SCOPE_SPORTS = {
    "nba", "nfl", "nhl", "ncaa football", "ncaa men's basketball", "ncaa women's basketball",
    "intl basketball", "intl hockey", "soccer", "tennis", "baseball", "cricket", "esports",
    "sports", "multivariate (mve)",
}

# Test/fixture labels are not market categories. Added after the first run (hygiene
# only: these labels had 0 usable entries, so no hypothesis outcome changes).
NON_MARKET_TEST_LABELS = {"test", "harrison-test", "test_category"}
TIGHT_SPREAD_USD = 0.10  # SENSITIVITY ONLY (non-binding): not part of the frozen rule

# Documented Kalshi 403 geo-block categories on the Actions runner (issue #110,
# reports/LIMITATIONS.md rows 62-64). "Entertainment" is NOT in that message but is
# treated as UNVERIFIED (conservative) because Kalshi may label Culture as Entertainment.
DOCUMENTED_RUNNER_BLOCK = {
    "Sports", "Elections", "Politics", "Culture", "Science and Technology", "Mentions",
}
UNVERIFIED_BLOCK_STATUS = {"Entertainment"}


def canonical_category(raw: str | None) -> str:
    low = (raw or "").strip().lower()
    if not low:
        return "Unknown"
    if low in OUT_OF_SCOPE_SPORTS or low in NON_MARKET_TEST_LABELS:
        return "OUT_OF_SCOPE"
    return CANONICAL.get(low, (raw or "").strip())


def runner_block_status(canonical: str) -> str:
    if canonical in DOCUMENTED_RUNNER_BLOCK:
        return "documented_runner_block"
    if canonical in UNVERIFIED_BLOCK_STATUS:
        return "unverified_conservative"
    return "not_documented"


# --- pure statistics -------------------------------------------------------
def is_two_sided(bid, ask) -> bool:
    """Same rule as the #87 price-integrity fix: a real two-sided book only."""
    try:
        b, a = float(bid), float(ask)
    except (TypeError, ValueError):
        return False
    return 0.0 < b <= a < 1.0


def mid_of(bid, ask) -> float:
    return (float(bid) + float(ask)) / 2.0


def wilson_ci(k: int, n: int, z: float = WILSON_Z) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def brier(preds, ys) -> float:
    return sum((p - y) ** 2 for p, y in zip(preds, ys)) / len(ys)


def bootstrap_mean_ci(values, resamples: int = BOOTSTRAP_RESAMPLES, seed: int = BOOTSTRAP_SEED,
                      z: float = WILSON_Z):
    """Percentile-free normal-approx CI is avoided; use empirical percentiles."""
    n = len(values)
    if n == 0:
        return (None, None, None)
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        s = 0.0
        for _ in range(n):
            s += values[rng.randrange(n)]
        means.append(s / n)
    means.sort()
    lo = means[int(0.025 * resamples)]
    hi = means[min(resamples - 1, int(0.975 * resamples))]
    return (sum(values) / n, lo, hi)


def cluster_bootstrap_mean_ci(cluster_sums: dict, resamples: int = BOOTSTRAP_RESAMPLES,
                              seed: int = BOOTSTRAP_SEED):
    """Cluster bootstrap: resample EVENTS (clusters), not rows.

    cluster_sums: {cluster_id: (sum_of_values, count)}. Rows in the same event are
    not independent (one settlement date, one underlying), so a row-level bootstrap
    overstates precision. Returns (mean, lo, hi) or (None, None, None).
    """
    keys = list(cluster_sums.keys())
    k = len(keys)
    total_n = sum(cluster_sums[c][1] for c in keys)
    if k == 0 or total_n == 0:
        return (None, None, None)
    total_s = sum(cluster_sums[c][0] for c in keys)
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        s_, n_ = 0.0, 0
        for _j in range(k):
            c = keys[rng.randrange(k)]
            s_ += cluster_sums[c][0]
            n_ += cluster_sums[c][1]
        means.append(s_ / n_ if n_ else float("nan"))
    means = [m for m in means if m == m]
    means.sort()
    lo = means[int(0.025 * len(means))] if means else None
    hi = means[min(len(means) - 1, int(0.975 * len(means)))] if means else None
    return (total_s / total_n, lo, hi)


def reliability_bins(mids, ys, n_bins: int = N_BINS):
    edges = [i / n_bins for i in range(n_bins + 1)]
    buckets = defaultdict(list)
    for p, y in zip(mids, ys):
        idx = min(n_bins - 1, int(p * n_bins))
        buckets[idx].append((p, y))
    out = []
    for i in range(n_bins):
        pts = buckets.get(i, [])
        n = len(pts)
        if n == 0:
            out.append({"bin": f"[{edges[i]:.1f},{edges[i+1]:.1f})", "n": 0})
            continue
        mean_mid = sum(p for p, _ in pts) / n
        k = sum(y for _, y in pts)
        lo, hi = wilson_ci(k, n)
        out.append({
            "bin": f"[{edges[i]:.1f},{edges[i+1]:.1f})",
            "n": n,
            "mean_mid": round(mean_mid, 4),
            "yes_rate": round(k / n, 4),
            "wilson95": [round(lo, 4), round(hi, 4)],
            "mean_mid_inside_wilson": bool(lo <= mean_mid <= hi),
        })
    return out


def hypothesis_c1(mids, ys) -> dict:
    n = len(ys)
    if n < MIN_N:
        return {"id": "H-C1", "status": "INSUFFICIENT_N", "n": n, "required_n": MIN_N}
    diffs = [((p - y) ** 2) - ((NAIVE - y) ** 2) for p, y in zip(mids, ys)]
    mean_d, lo, hi = bootstrap_mean_ci(diffs)
    status = "EVALUATED_SUPPORTED" if (mean_d < 0 and hi < 0) else "EVALUATED_FALSIFIED"
    return {
        "id": "H-C1", "status": status, "n": n,
        "brier_mid": round(brier(mids, ys), 5),
        "brier_naive": round(brier([NAIVE] * n, ys), 5),
        "diff_brier_mid_minus_naive": round(mean_d, 5),
        "diff_ci95": [round(lo, 5), round(hi, 5)],
    }


def hypothesis_c2(mids, ys) -> dict:
    n = len(ys)
    if n < MIN_N:
        return {"id": "H-C2", "status": "INSUFFICIENT_N", "n": n, "required_n": MIN_N}
    gap = abs(statistics.fmean(mids) - statistics.fmean(ys))
    bins = reliability_bins(mids, ys)
    bad_bins = [b["bin"] for b in bins if b.get("n", 0) >= MIN_N_BIN and not b["mean_mid_inside_wilson"]]
    ok = gap <= 0.05 and not bad_bins
    return {
        "id": "H-C2", "status": "EVALUATED_SUPPORTED" if ok else "EVALUATED_FALSIFIED",
        "n": n, "calibration_gap": round(gap, 4), "bins_failing_wilson": bad_bins, "bins": bins,
    }


def hypothesis_c3(by_horizon: dict) -> dict:
    """by_horizon: {h: {ticker: (mid, y)}}. Compare on the common ticker set."""
    common = set.intersection(*(set(by_horizon.get(h, {}).keys()) for h in HORIZONS)) if all(
        by_horizon.get(h) for h in HORIZONS) else set()
    n = len(common)
    if n < MIN_N:
        return {"id": "H-C3", "status": "INSUFFICIENT_N", "n_common": n, "required_n": MIN_N}
    briers = {}
    for h in HORIZONS:
        ps = [by_horizon[h][t][0] for t in common]
        ys = [by_horizon[h][t][1] for t in common]
        briers[h] = round(brier(ps, ys), 5)
    ok = briers[15] < briers[60] < briers[1440]
    return {"id": "H-C3", "status": "EVALUATED_SUPPORTED" if ok else "EVALUATED_FALSIFIED",
            "n_common": n, "brier_by_horizon": briers}


def hypothesis_c5(mids, ys) -> dict:
    band = [(p, y) for p, y in zip(mids, ys) if LONGSHOT_BAND[0] <= p <= LONGSHOT_BAND[1]]
    n = len(band)
    if n < MIN_N_LONGSHOT:
        return {"id": "H-C5", "status": "INSUFFICIENT_N", "n_band": n, "required_n": MIN_N_LONGSHOT}
    diffs = [y - p for p, y in band]  # yes-rate minus mid (per-row)
    mean_d, lo, hi = bootstrap_mean_ci(diffs)
    # Falsified if CI includes 0 or is positive (prereg).
    ok = hi < 0
    return {"id": "H-C5", "status": "EVALUATED_SUPPORTED" if ok else "EVALUATED_FALSIFIED",
            "n_band": n, "yes_minus_mid": round(mean_d, 4), "ci95": [round(lo, 4), round(hi, 4)]}


def eligibility(canonical: str, n_ok60: int, two_sided_share: float | None) -> dict:
    block = runner_block_status(canonical)
    reasons = []
    if block != "not_documented":
        reasons.append(f"runner_block={block}")
    if n_ok60 < MIN_N:
        reasons.append(f"n_ok_60m={n_ok60}<{MIN_N}")
    if two_sided_share is None or two_sided_share < MIN_TWO_SIDED_SHARE:
        reasons.append(f"two_sided_share={two_sided_share}<{MIN_TWO_SIDED_SHARE}")
    status = "ELIGIBLE_FOR_STRATEGY_TEST" if not reasons else "RESEARCH_ONLY"
    return {"status": status, "reasons": reasons, "runner_block": block}


# --- read-only DB side -----------------------------------------------------
def _ro_connect(db_path: str) -> sqlite3.Connection:
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def db_category_stats(db_path: str) -> dict:
    conn = _ro_connect(db_path)
    try:
        markets = conn.execute(
            "select ticker, category, source from markets").fetchall()
        synthetic = {t for t, _c, src in markets if (src or "").lower() == "seed_synthetic"}
        cat_of = {t: canonical_category(c) for t, c, src in markets if t not in synthetic}
        per = defaultdict(lambda: {
            "markets": 0, "tickers_with_ticks": set(), "ticks": 0, "two_sided_ticks": 0,
            "spreads": [], "ttc": [], "jumps": 0, "moves_ge_010": 0, "news": Counter(),
            "resolutions": Counter(), "tickers_resolved": set(),
        })
        for _t, c in cat_of.items():
            per[c]["markets"] += 1
        tight_ticks = Counter()  # sensitivity only
        # ticks, ordered per ticker so mid jumps are between consecutive live quotes
        last_mid: dict[str, float] = {}
        for ticker, ts, ttc, bid, ask in conn.execute(
                "select ticker, ts, seconds_to_close, yes_bid, yes_ask from price_ticks "
                "order by ticker, ts"):
            if ticker in synthetic:
                continue
            c = cat_of.get(ticker, "Unknown")
            b = per[c]
            b["ticks"] += 1
            b["tickers_with_ticks"].add(ticker)
            if is_two_sided(bid, ask):
                b["two_sided_ticks"] += 1
                m = mid_of(bid, ask)
                b["spreads"].append(float(ask) - float(bid))
                if float(ask) - float(bid) <= TIGHT_SPREAD_USD + 1e-12:
                    tight_ticks[c] += 1
                if ttc is not None:
                    b["ttc"].append(float(ttc))
                prev = last_mid.get(ticker)
                if prev is not None and abs(m - prev) >= JUMP_USD - 1e-12:
                    b["jumps"] += 1
                last_mid[ticker] = m
        for ticker, mv, status in conn.execute(
                "select ticker, move_usd, news_status from price_moves"):
            if ticker in synthetic:
                continue
            c = cat_of.get(ticker, "Unknown")
            if mv is not None and abs(float(mv)) >= JUMP_USD - 1e-12:
                per[c]["moves_ge_010"] += 1
                per[c]["news"][(status or "").split(":")[0] or "UNKNOWN"] += 1
        for ticker, result, cat in conn.execute(
                "select ticker, result, category from market_resolutions"):
            if ticker in synthetic:
                continue
            c = canonical_category(cat)
            per[c]["tickers_resolved"].add(ticker)
            per[c]["resolutions"][(result or "").lower() or "unknown"] += 1
    finally:
        conn.close()

    out = {}
    for c, b in per.items():
        if c == "OUT_OF_SCOPE":
            continue
        sp = b["spreads"]
        out[c] = {
            "markets": b["markets"],
            "tickers_with_ticks": len(b["tickers_with_ticks"]),
            "ticks": b["ticks"],
            "two_sided_ticks": b["two_sided_ticks"],
            "two_sided_tick_share": round(b["two_sided_ticks"] / b["ticks"], 4) if b["ticks"] else None,
            "tight_two_sided_tick_share_sensitivity": (
                round(tight_ticks.get(c, 0) / b["ticks"], 4) if b["ticks"] else None),
            "median_spread_usd": round(statistics.median(sp), 4) if sp else None,
            "median_seconds_to_close_two_sided": round(statistics.median(b["ttc"]), 1) if b["ttc"] else None,
            "mid_jumps_ge_010": b["jumps"],
            "price_moves_ge_010": b["moves_ge_010"],
            "news_status_of_moves": dict(b["news"]),
            "resolved_tickers": len(b["tickers_resolved"]),
            "resolutions": dict(b["resolutions"]),
        }
    return out


# --- settled-entries side (read by path) -----------------------------------
def _read_gz_jsonl(path: str) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_settled(settled_dir: str, entries_name: str = "entries__sh04453c81.jsonl.gz",
                 markets_name: str = "settled_markets__sh04453c81.jsonl.gz"):
    entries_path = os.path.join(settled_dir, entries_name)
    markets_path = os.path.join(settled_dir, markets_name)
    entries = _read_gz_jsonl(entries_path)
    markets = _read_gz_jsonl(markets_path) if os.path.exists(markets_path) else []
    inputs = {
        "entries": {"path": entries_path, "sha256": _sha256(entries_path), "rows": len(entries)},
    }
    if markets:
        inputs["settled_markets"] = {"path": markets_path, "sha256": _sha256(markets_path), "rows": len(markets)}
    return entries, markets, inputs


def settled_calibration(entries: list[dict], markets: list[dict]) -> dict:
    """Returns per-category calibration + per-hypothesis status."""
    # Settled-market universe per canonical category (coverage denominator).
    settled_per_cat = Counter()
    for m in markets:
        settled_per_cat[canonical_category(m.get("category"))] += 1

    rows_by_cat = defaultdict(lambda: defaultdict(list))  # cat -> horizon -> rows
    not_two_sided = Counter()
    no_candle = Counter()
    rule_violations = Counter()
    event_of = {}
    for m in markets:
        if m.get("ticker"):
            event_of[m["ticker"]] = m.get("event_ticker") or ""
    sports_excluded = 0
    for e in entries:
        cat = canonical_category(e.get("category"))
        if cat == "OUT_OF_SCOPE":
            sports_excluded += 1  # sports family is out of scope for this layer
            continue
        h = e.get("horizon_min")
        status = e.get("status")
        if status == "excluded":
            reason = e.get("reason") or "unspecified"
            if reason == "not_two_sided_at_entry":
                not_two_sided[(cat, h)] += 1
            elif reason == "no_candle_before_horizon":
                no_candle[(cat, h)] += 1
            continue
        if status != "ok":
            continue
        entry = e.get("entry") or {}
        bid, ask = entry.get("yes_bid"), entry.get("yes_ask")
        if not is_two_sided(bid, ask):
            rule_violations[(cat, h)] += 1  # must never happen; surfaced if it does
            continue
        result = (e.get("result") or "").lower()
        if result not in ("yes", "no"):
            continue
        rows_by_cat[cat][h].append((e.get("ticker"), mid_of(bid, ask), 1 if result == "yes" else 0,
                                    float(ask) - float(bid), entry.get("candle_volume")))

    categories = sorted((set(rows_by_cat) | {c for c, _ in not_two_sided} | {c for c, _ in no_candle}
                         | set(settled_per_cat)) - {"OUT_OF_SCOPE"})
    report = {"_out_of_scope_entries_excluded": sports_excluded}
    for cat in categories:
        by_h = rows_by_cat.get(cat, {})
        primary = by_h.get(PRIMARY_HORIZON, [])
        mids = [r[1] for r in primary]
        ys = [r[2] for r in primary]
        n60 = len(primary)
        nts = not_two_sided.get((cat, PRIMARY_HORIZON), 0)
        ncd = no_candle.get((cat, PRIMARY_HORIZON), 0)
        denom = n60 + nts
        share = (n60 / denom) if denom else None
        # map horizon -> {ticker: (mid,y)} for H-C3
        by_horizon = {h: {r[0]: (r[1], r[2]) for r in by_h.get(h, [])} for h in HORIZONS}
        hyps = {
            "H-C1": hypothesis_c1(mids, ys),
            "H-C2": hypothesis_c2(mids, ys),
            "H-C3": hypothesis_c3(by_horizon),
            "H-C4": {
                "id": "H-C4",
                "status": ("NO_DATA" if denom == 0 else
                           ("EVALUATED_SUPPORTED" if share >= MIN_TWO_SIDED_SHARE else "EVALUATED_FALSIFIED")),
                "two_sided_share_60m": round(share, 4) if share is not None else None,
                "n_two_sided_60m": n60, "n_not_two_sided_60m": nts, "n_no_candle_60m": ncd,
            },
            "H-C5": hypothesis_c5(mids, ys),
        }
        tight60 = sum(1 for r in primary if r[3] <= TIGHT_SPREAD_USD + 1e-12)
        diag = _diagnostics(primary, event_of)
        report[cat] = {
            "settled_markets_listed": settled_per_cat.get(cat, 0),
            "usable_60m_spread_le_010_sensitivity": tight60,
            "diagnostics_non_binding": diag,
            "tight_share_60m_sensitivity": round(tight60 / n60, 4) if n60 else None,
            "entries_usable_by_horizon": {str(h): len(by_h.get(h, [])) for h in HORIZONS},
            "entries_not_two_sided_60m": nts,
            "entries_no_candle_60m": ncd,
            "rule_violations_60m": rule_violations.get((cat, PRIMARY_HORIZON), 0),
            "yes_rate_60m": round(sum(ys) / n60, 4) if n60 else None,
            "mean_mid_60m": round(statistics.fmean(mids), 4) if n60 else None,
            "additional_n_for_pm005": max(0, N_FOR_PLUS_MINUS_005 - n60),
            "hypotheses": hyps,
        }
    return report


def _cluster_of(ticker: str, event_of: dict) -> str:
    return event_of.get(ticker) or (ticker or "").rsplit("-", 1)[0]


def _diagnostics(primary_rows: list, event_of: dict) -> dict:
    """Non-binding checks on the 60m usable rows. They do NOT change any frozen verdict.

    * n_clusters: distinct events among usable rows (effective sample for dependence).
    * zero_volume_share: entries whose entry candle had no traded volume (thin quote).
    * H-C1 / H-C5 re-estimated with a CLUSTER bootstrap (resample events).
    * H-C5 band restricted to candles with traded volume > 0 (sensitivity).
    """
    n = len(primary_rows)
    if n == 0:
        return {"n": 0}
    clusters = {}
    for t, _mid, _y, _spr, _cv in primary_rows:
        clusters.setdefault(_cluster_of(t, event_of), []).append(_mid)
    zero_vol = sum(1 for r in primary_rows if not r[4])
    # H-C1 cluster bootstrap on per-row Brier difference vs naive 0.5
    c1 = defaultdict(lambda: [0.0, 0])
    for t, mid, y, _spr, _cv in primary_rows:
        c = _cluster_of(t, event_of)
        c1[c][0] += ((mid - y) ** 2) - ((NAIVE - y) ** 2)
        c1[c][1] += 1
    c1_mean, c1_lo, c1_hi = cluster_bootstrap_mean_ci({k: tuple(v) for k, v in c1.items()})
    # H-C5 cluster bootstrap on the longshot band
    c5 = defaultdict(lambda: [0.0, 0])
    band_nonzero = []
    for t, mid, y, _spr, cv in primary_rows:
        if LONGSHOT_BAND[0] <= mid <= LONGSHOT_BAND[1]:
            c = _cluster_of(t, event_of)
            c5[c][0] += (y - mid)
            c5[c][1] += 1
            if cv:
                band_nonzero.append((t, mid, y))
    c5_mean, c5_lo, c5_hi = cluster_bootstrap_mean_ci({k: tuple(v) for k, v in c5.items()})
    band_clusters_nz = {}
    for t, mid, y in band_nonzero:
        c = _cluster_of(t, event_of)
        band_clusters_nz.setdefault(c, [0.0, 0])
        band_clusters_nz[c][0] += (y - mid)
        band_clusters_nz[c][1] += 1
    nz_mean, nz_lo, nz_hi = cluster_bootstrap_mean_ci({k: tuple(v) for k, v in band_clusters_nz.items()})

    def _r(x, nd=4):
        return None if x is None else round(x, nd)
    return {
        "n": n,
        "n_clusters": len(clusters),
        "largest_cluster_share": round(max(len(v) for v in clusters.values()) / n, 4),
        "zero_volume_share": round(zero_vol / n, 4),
        "H-C1_cluster_diff_brier": [_r(c1_mean, 5), _r(c1_lo, 5), _r(c1_hi, 5)],
        "H-C5_band_n": sum(v[1] for v in c5.values()),
        "H-C5_band_clusters": len(c5),
        "H-C5_cluster_yes_minus_mid": [_r(c5_mean), _r(c5_lo), _r(c5_hi)],
        "H-C5_band_nonzero_volume_n": len(band_nonzero),
        "H-C5_band_nonzero_volume_cluster_yes_minus_mid": [_r(nz_mean), _r(nz_lo), _r(nz_hi)],
    }


def build_report(db_stats: dict, cal: dict, inputs: dict, settled_source_commit: str | None,
                 generated_at: str | None = None) -> dict:
    # union of categories seen in either source (metadata keys start with "_")
    sports_excluded = cal.pop("_out_of_scope_entries_excluded", 0)
    cats = sorted((set(db_stats) | set(cal) | {"Unknown"}) - {"OUT_OF_SCOPE"})
    rows = {}
    for c in cats:
        d = db_stats.get(c, {})
        k = cal.get(c, {})
        n60 = (k.get("entries_usable_by_horizon") or {}).get(str(PRIMARY_HORIZON), 0)
        share = (k.get("hypotheses") or {}).get("H-C4", {}).get("two_sided_share_60m")
        elig = eligibility(c, n60, share)
        rows[c] = {
            "canonical": c,
            "db": d,
            "calibration": k,
            "eligibility": elig,
        }
    return {
        "prereg_id": PREREG_ID,
        "generated_at_utc": generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "constants": {"MIN_N": MIN_N, "MIN_TWO_SIDED_SHARE": MIN_TWO_SIDED_SHARE,
                      "primary_horizon_min": PRIMARY_HORIZON, "horizons_min": list(HORIZONS),
                      "bootstrap_resamples": BOOTSTRAP_RESAMPLES, "bootstrap_seed": BOOTSTRAP_SEED},
        "inputs": {**inputs, "settled_source_commit": settled_source_commit},
        "out_of_scope_entries_excluded": sports_excluded,
        "categories": rows,
    }


def _fmt(v, nd=4):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def render_markdown(rep: dict) -> str:
    L = []
    L.append("# Non-sports category research — auto tables (cf88b81b)")
    L.append("")
    L.append(f"- Prereg: `{rep.get('prereg_id', PREREG_ID)}` (frozen before this run; see `strategies_prereg/`)")
    L.append(f"- Generated (UTC): `{rep['generated_at_utc']}`")
    inp = rep["inputs"]
    L.append(f"- Stored DB: `{inp.get('db', {}).get('path', 'n/a')}` sha256 `{inp.get('db', {}).get('sha256', 'n/a')}`")
    if "entries" in inp:
        L.append(f"- Settled entries: rows {inp['entries']['rows']} sha256 `{inp['entries']['sha256']}`")
    if "settled_markets" in inp:
        L.append(f"- Settled markets: rows {inp['settled_markets']['rows']} sha256 `{inp['settled_markets']['sha256']}`")
    L.append(f"- Settled source commit: `{inp.get('settled_source_commit') or 'not supplied'}`")
    L.append(f"- Settled sampling frame: `{inp.get('settled_frame', 'n/a')}`")
    L.append("- All PnL / returns are gross of fees. Demo venue. No orders placed by this analysis.")
    L.append("")
    L.append("## 1. Coverage and tradability by category (DB + settled entries)")
    L.append("")
    L.append("| Category | Runner block | Markets (DB) | Tickers w/ ticks | Two-sided tick share | Tight (<=$0.10) share, sensitivity | Median spread $ | Mid jumps >= $0.10 | Moves >= $0.10 | Resolved (DB) | Settled listed (frame) | Usable entries 60m | Two-sided share 60m | Tight share 60m, sensitivity | Status |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    order = sorted(rep["categories"].items(), key=lambda kv: -((kv[1]["db"].get("markets") or 0)
                                                              + (kv[1]["calibration"].get("settled_markets_listed") or 0)))
    for c, r in order:
        d, k, e = r["db"], r["calibration"], r["eligibility"]
        n60 = (k.get("entries_usable_by_horizon") or {}).get("60", 0)
        share = (k.get("hypotheses") or {}).get("H-C4", {}).get("two_sided_share_60m")
        L.append("| {c} | {b} | {m} | {tw} | {ts} | {tt} | {sp} | {j} | {mv} | {rr} | {sl} | {n60} | {sh} | {tsh} | {st} |".format(
            c=c, b=e["runner_block"], m=_fmt(d.get("markets", 0), 0), tw=_fmt(d.get("tickers_with_ticks", 0), 0),
            ts=_fmt(d.get("two_sided_tick_share")), tt=_fmt(d.get("tight_two_sided_tick_share_sensitivity")),
            sp=_fmt(d.get("median_spread_usd")),
            j=_fmt(d.get("mid_jumps_ge_010", 0), 0), mv=_fmt(d.get("price_moves_ge_010", 0), 0),
            rr=_fmt(d.get("resolved_tickers", 0), 0), sl=_fmt(k.get("settled_markets_listed", 0), 0),
            n60=_fmt(n60, 0), sh=_fmt(share), tsh=_fmt(k.get("tight_share_60m_sensitivity")), st=e["status"]))
    L.append("")
    L.append("## 2. Pre-registered hypotheses by category")
    L.append("")
    L.append("| Category | n (60m) | H-C1 Brier mid vs 0.5 | H-C2 gap / bins failing | H-C3 Brier 15/60/1440 | H-C4 two-sided share | H-C5 longshot yes-minus-mid |")
    L.append("|---|---:|---|---|---|---|---|")
    for c, r in order:
        k = r["calibration"]
        if not k:
            L.append(f"| {c} | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |")
            continue
        h = k["hypotheses"]
        h1 = h["H-C1"]
        h1s = (f"{h1['status']} (diff {h1.get('diff_brier_mid_minus_naive')}, CI {h1.get('diff_ci95')})"
               if "diff_brier_mid_minus_naive" in h1 else f"{h1['status']} (n={h1.get('n')}, need {h1.get('required_n')})")
        h2 = h["H-C2"]
        h2s = (f"{h2['status']} (gap {h2.get('calibration_gap')}, failing {len(h2.get('bins_failing_wilson', []))})"
               if "calibration_gap" in h2 else f"{h2['status']} (n={h2.get('n')})")
        h3 = h["H-C3"]
        h3s = (f"{h3['status']} {h3.get('brier_by_horizon')}" if "brier_by_horizon" in h3
               else f"{h3['status']} (n_common={h3.get('n_common')})")
        h4 = h["H-C4"]
        h4s = f"{h4['status']} ({h4.get('two_sided_share_60m')})"
        h5 = h["H-C5"]
        h5s = (f"{h5['status']} (n_band {h5.get('n_band')}, {h5.get('yes_minus_mid')} CI {h5.get('ci95')})"
               if "yes_minus_mid" in h5 else f"{h5['status']} (n_band={h5.get('n_band')})")
        L.append(f"| {c} | {k['entries_usable_by_horizon'].get('60', 0)} | {h1s} | {h2s} | {h3s} | {h4s} | {h5s} |")
    L.append("")
    L.append("## 3. Eligibility (prereg rule)")
    L.append("")
    L.append("| Category | Status | Reasons |")
    L.append("|---|---|---|")
    for c, r in order:
        e = r["eligibility"]
        L.append(f"| {c} | {e['status']} | {'; '.join(e['reasons']) or 'all criteria met'} |")
    L.append("")
    L.append("## 4. Non-binding diagnostics (do NOT change any frozen verdict above)")
    L.append("")
    L.append("| Category | n 60m | Clusters (events) | Largest cluster share | Zero-volume entry share | H-C1 diff Brier, cluster bootstrap | H-C5 band n / clusters | H-C5 yes-minus-mid, cluster bootstrap | H-C5 band, traded-volume only |")
    L.append("|---|---:|---:|---:|---:|---|---|---|---|")
    for c, r in order:
        dg = (r["calibration"] or {}).get("diagnostics_non_binding") or {}
        if not dg.get("n"):
            continue
        L.append("| {c} | {n} | {nc} | {lcs} | {zv} | {h1} | {b}/{bc} | {h5} | {h5nz} |".format(
            c=c, n=dg["n"], nc=dg["n_clusters"], lcs=_fmt(dg["largest_cluster_share"]),
            zv=_fmt(dg["zero_volume_share"]), h1=dg["H-C1_cluster_diff_brier"],
            b=dg["H-C5_band_n"], bc=dg["H-C5_band_clusters"], h5=dg["H-C5_cluster_yes_minus_mid"],
            h5nz=dg["H-C5_band_nonzero_volume_cluster_yes_minus_mid"]))
    L.append("")
    L.append("## 5. News-link status of >= $0.10 moves (DB)")
    L.append("")
    L.append("| Category | Moves >= $0.10 | News status counts |")
    L.append("|---|---:|---|")
    for c, r in order:
        d = r["db"]
        if d.get("price_moves_ge_010"):
            L.append(f"| {c} | {d['price_moves_ge_010']} | {json.dumps(d.get('news_status_of_moves', {}))} |")
    L.append("")
    L.append("Generated by `python -m savehumanity.category_research__cf88b81b`. Narrative and lessons are in `reports/CATEGORY_RESEARCH_ANALYSIS__cf88b81b.md`.")
    return "\n".join(L) + "\n"


def run(db_path: str, settled_dir: str | None, settled_source_commit: str | None,
        out_json: str, out_md: str, generated_at: str | None = None,
        entries_name: str = "entries__sh04453c81.jsonl.gz",
        markets_name: str = "settled_markets__sh04453c81.jsonl.gz",
        frame_label: str = "v1_listing_capped_1M_volume_sorted") -> dict:
    inputs = {"db": {"path": db_path, "sha256": _sha256(db_path)}, "settled_frame": frame_label}
    db_stats = db_category_stats(db_path)
    if settled_dir:
        entries, markets, settled_inputs = load_settled(settled_dir, entries_name, markets_name)
        inputs.update(settled_inputs)
        cal = settled_calibration(entries, markets)
    else:
        cal = {}
    rep = build_report(db_stats, cal, inputs, settled_source_commit, generated_at)
    rep["prereg_id"] = PREREG_BY_FRAME.get(frame_label, PREREG_ID)
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, sort_keys=True)
    os.makedirs(os.path.dirname(out_md) or ".", exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(render_markdown(rep))
    return rep


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--settled-dir", default=None)
    ap.add_argument("--settled-source-commit", default=None)
    ap.add_argument("--out-json", default=DEFAULT_OUT_JSON)
    ap.add_argument("--out-md", default=DEFAULT_OUT_MD)
    ap.add_argument("--entries-name", default="entries__sh04453c81.jsonl.gz")
    ap.add_argument("--markets-name", default="settled_markets__sh04453c81.jsonl.gz")
    ap.add_argument("--frame-label", default="v1_listing_capped_1M_volume_sorted")
    args = ap.parse_args(argv)
    rep = run(args.db, args.settled_dir, args.settled_source_commit, args.out_json, args.out_md,
              entries_name=args.entries_name, markets_name=args.markets_name, frame_label=args.frame_label)
    print(json.dumps({"categories": len(rep["categories"]),
                      "eligible": [c for c, r in rep["categories"].items()
                                   if r["eligibility"]["status"] == "ELIGIBLE_FOR_STRATEGY_TEST"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
