"""Live two-sided cross-asset time x price microstructure analysis engine.

Strictly separates live two-sided order books (0 < yes_bid <= yes_ask < 1)
from dead/empty books (bid=0/ask=0, bid=0/ask=1) across all 573,413 price_ticks
in data/savehumanity.db (read-only mode).
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _median(xs: list[float]) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    return s[mid] if n % 2 == 1 else 0.5 * (s[mid - 1] + s[mid])


def _quantile(xs: list[float], q: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    idx = max(0, min(len(s) - 1, int(round(q * (len(s) - 1)))))
    return s[idx]


def _pearson(xs: list[float], ys: list[float]) -> tuple[float | None, int]:
    n = min(len(xs), len(ys))
    if n < 5:
        return None, n
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    dx = sum((xs[i] - mx) ** 2 for i in range(n))
    dy = sum((ys[i] - my) ** 2 for i in range(n))
    if dx <= 1e-15 or dy <= 1e-15:
        return None, n
    return num / math.sqrt(dx * dy), n


def _ols_slope(xs: list[float], ys: list[float]) -> dict[str, Any]:
    n = min(len(xs), len(ys))
    if n < 5:
        return {"n": n, "slope": None, "intercept": None, "r": None, "r2": None}
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    sxx = sum((xs[i] - mx) ** 2 for i in range(n))
    if sxx <= 1e-15:
        return {"n": n, "slope": None, "intercept": None, "r": None, "r2": None}
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    slope = sxy / sxx
    intercept = my - slope * mx
    r, _ = _pearson(xs[:n], ys[:n])
    return {
        "n": n,
        "slope": round(slope, 6),
        "intercept": round(intercept, 6),
        "r": round(r, 4) if r is not None else None,
        "r2": round(r * r, 4) if r is not None else None,
    }


def _stc_bucket(stc: float | None) -> str:
    if stc is None:
        return "unknown"
    if stc < 0:
        return "past_close"
    if stc < 3600:
        return "<1h"
    if stc < 21600:
        return "1h-6h"
    if stc < 86400:
        return "6h-24h"
    if stc < 172800:
        return "24h-48h"
    if stc < 432000:
        return "2d-5d"
    return ">5d"


BUCKET_ORDER = ["past_close", "<1h", "1h-6h", "6h-24h", "24h-48h", "2d-5d", ">5d", "unknown"]


def classify_series_domain(series: str) -> str:
    s = series.upper()
    if s.startswith(("KXRAIN", "KXHIGH", "KXLOW", "KXSNOW", "KXTEMP", "KXWIND")):
        return "Weather"
    if s.startswith(("KXDIESEL", "KXAAAGAS", "KXGOLD", "KXSILVER", "KXOIL", "KXWTI", "KXNGAS")):
        return "Commodities"
    if s.startswith(("KXBTC", "KXETH", "KXSOL", "KXDOGE", "KXCRYPTO", "KXXRP")):
        return "Crypto"
    if s.startswith(("KXAPR", "KXTRUMPNOM", "KXACTBLUE", "KXELECT", "KXSEN", "KXGOV", "KXPRES")):
        return "Politics/Elections"
    if s.startswith(("KXTRUTHSOCIAL", "KXTRUMPPHOTO", "KXMENTION")):
        return "Mentions/Culture"
    if s.startswith(("KXSUEZ", "KXCPI", "KXFED", "KXGDP", "KXUNEMP", "KXJOBS")):
        return "Economics/Logistics"
    if s.startswith("KXNBA"):
        return "NBA"
    if s.startswith("KXNFL"):
        return "NFL"
    if s.startswith("KXNCAAF"):
        return "NCAA Football"
    if s.startswith("KXNCAAM"):
        return "NCAA MBB"
    if s.startswith("KXNCAAW"):
        return "NCAA WBB"
    if s.startswith(("KXQUICKSETTLE",)):
        return "QuickSettle/Test"
    return "Other Sports/Global"


def run_microstructure_analysis(repo_root: Path) -> dict[str, Any]:
    db_path = repo_root / "data" / "savehumanity.db"
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    # 1. Overall book health audit across ALL 573k ticks
    health_row = dict(
        conn.execute(
            """
            SELECT COUNT(*) AS total_ticks,
                   COUNT(DISTINCT ticker) AS distinct_tickers,
                   SUM(CASE WHEN yes_bid > 0 AND yes_ask > 0 AND yes_ask < 1 AND yes_bid <= yes_ask THEN 1 ELSE 0 END) AS live_two_sided,
                   SUM(CASE WHEN (yes_bid IS NULL OR yes_bid <= 0) AND (yes_ask IS NULL OR yes_ask <= 0) THEN 1 ELSE 0 END) AS dead_bid0_ask0,
                   SUM(CASE WHEN (yes_bid IS NULL OR yes_bid <= 0) AND yes_ask >= 1 THEN 1 ELSE 0 END) AS dead_bid0_ask1,
                   SUM(CASE WHEN yes_bid > 0 AND yes_ask >= 1 THEN 1 ELSE 0 END) AS one_sided_bid_only,
                   SUM(CASE WHEN (yes_bid IS NULL OR yes_bid <= 0) AND yes_ask > 0 AND yes_ask < 1 THEN 1 ELSE 0 END) AS one_sided_ask_only,
                   MIN(ts) AS min_ts,
                   MAX(ts) AS max_ts
            FROM price_ticks
            """
        ).fetchone()
    )
    total_t = health_row["total_ticks"] or 1
    health_row["live_two_sided_pct"] = round(100.0 * health_row["live_two_sided"] / total_t, 2)
    health_row["dead_bid0_ask0_pct"] = round(100.0 * health_row["dead_bid0_ask0"] / total_t, 2)
    health_row["dead_bid0_ask1_pct"] = round(100.0 * health_row["dead_bid0_ask1"] / total_t, 2)
    health_row["min_ts_utc"] = dt.datetime.fromtimestamp(health_row["min_ts"], tz=dt.timezone.utc).isoformat()
    health_row["max_ts_utc"] = dt.datetime.fromtimestamp(health_row["max_ts"], tz=dt.timezone.utc).isoformat()
    health_row["span_hours"] = round((health_row["max_ts"] - health_row["min_ts"]) / 3600.0, 2)

    # 2. Audit price_moves table (dead-book artifacts vs interior)
    pm_audit_rows = conn.execute(
        """
        SELECT
            CASE WHEN from_price <= 0 OR to_price <= 0 OR from_price >= 1 OR to_price >= 1 THEN 'artifact_boundary_0_or_1'
                 WHEN abs(from_price - 0.5) < 1e-6 THEN 'from_0.50_possible_empty_book'
                 ELSE 'interior_quote_to_quote' END AS bucket,
            COUNT(*) AS count,
            ROUND(AVG(abs(move_usd)), 4) AS avg_abs_move
        FROM price_moves
        GROUP BY bucket
        """
    ).fetchall()
    price_moves_audit = [dict(r) for r in pm_audit_rows]
    pm_total = sum(r["count"] for r in price_moves_audit)

    # 3. Load ALL live two-sided ticks (fast: ~23k rows!)
    live_rows = conn.execute(
        """
        SELECT t.ticker, t.ts, t.seconds_to_close, t.yes_bid, t.yes_ask, t.yes_mid, t.last_price,
               m.event_ticker, m.series_ticker, m.category, m.title, m.volume, m.open_interest
        FROM price_ticks t
        LEFT JOIN markets m ON m.ticker = t.ticker
        WHERE t.yes_bid > 0 AND t.yes_ask > 0 AND t.yes_ask < 1 AND t.yes_bid <= t.yes_ask
        ORDER BY t.ticker, t.ts
        """
    ).fetchall()

    by_ticker: dict[str, list[dict[str, Any]]] = defaultdict(list)
    spreads_by_bucket: dict[str, list[float]] = defaultdict(list)
    vol_by_bucket: dict[str, list[float]] = defaultdict(list)
    log_stc_pts: list[float] = []
    spread_pts: list[float] = []
    series_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"ticks": 0, "tickers": set(), "spreads": [], "mids": [], "abs_dps": [], "volumes": [], "sample_title": ""}
    )
    domain_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"ticks": 0, "tickers": set(), "spreads": [], "series": set()}
    )

    # Track real live-book consecutive moves & post-move returns (reversion vs momentum)
    real_jumps_05: list[dict[str, Any]] = []
    real_jumps_10: list[dict[str, Any]] = []
    move_next_pairs_05: list[tuple[float, float]] = []
    move_next_pairs_10: list[tuple[float, float]] = []
    all_consecutive_dps: list[tuple[float, float]] = []

    for row in live_rows:
        r = dict(row)
        tkr = r["ticker"]
        series = r["series_ticker"] or tkr.split("-", 1)[0]
        spread = r["yes_ask"] - r["yes_bid"]
        mid = 0.5 * (r["yes_bid"] + r["yes_ask"])
        r["computed_mid"] = mid
        r["spread"] = spread
        r["series"] = series
        by_ticker[tkr].append(r)

        b = _stc_bucket(r["seconds_to_close"])
        spreads_by_bucket[b].append(spread)
        if r["seconds_to_close"] is not None and r["seconds_to_close"] > 60:
            log_stc_pts.append(math.log10(r["seconds_to_close"]))
            spread_pts.append(spread)

        ss = series_stats[series]
        ss["ticks"] += 1
        ss["tickers"].add(tkr)
        ss["spreads"].append(spread)
        ss["mids"].append(mid)
        if r["volume"] is not None:
            ss["volumes"].append(float(r["volume"]))
        if not ss["sample_title"] and r["title"]:
            ss["sample_title"] = str(r["title"])[:90]

        dom = classify_series_domain(series)
        ds = domain_stats[dom]
        ds["ticks"] += 1
        ds["tickers"].add(tkr)
        ds["spreads"].append(spread)
        ds["series"].add(series)

    # Compute per-ticker tick-to-tick returns, volatility, true jumps, and reversion stats
    for tkr, ticks in by_ticker.items():
        if len(ticks) < 2:
            continue
        series = ticks[0]["series"]
        deltas: list[tuple[int, float, float, float]] = []  # (idx, dt_s, dp, mid_to)
        for i in range(1, len(ticks)):
            dt_s = ticks[i]["ts"] - ticks[i - 1]["ts"]
            dp = ticks[i]["computed_mid"] - ticks[i - 1]["computed_mid"]
            deltas.append((i, dt_s, dp, ticks[i]["computed_mid"]))
            series_stats[series]["abs_dps"].append(abs(dp))
            if dt_s > 30:  # ignore duplicate burst ticks
                b = _stc_bucket(ticks[i]["seconds_to_close"])
                # Scale to per-hour abs change proxy (bounded dt >= 60s)
                eff_hr = max(dt_s, 60.0) / 3600.0
                if eff_hr <= 6.0:
                    vol_by_bucket[b].append(abs(dp) / math.sqrt(eff_hr))

        for k in range(len(deltas)):
            idx, dt_s, dp, mid_to = deltas[k]
            if k + 1 < len(deltas):
                next_dp = deltas[k + 1][2]
                if abs(dp) >= 0.01:
                    all_consecutive_dps.append((dp, next_dp))
                if abs(dp) >= 0.05:
                    move_next_pairs_05.append((dp, next_dp))
                if abs(dp) >= 0.10:
                    move_next_pairs_10.append((dp, next_dp))
            if abs(dp) >= 0.05:
                rec = {
                    "ticker": tkr,
                    "series": series,
                    "domain": classify_series_domain(series),
                    "title": ticks[idx]["title"] or "",
                    "ts_utc": dt.datetime.fromtimestamp(ticks[idx]["ts"], tz=dt.timezone.utc).isoformat(),
                    "dt_sec": round(dt_s, 1),
                    "seconds_to_close": round(ticks[idx]["seconds_to_close"], 0) if ticks[idx]["seconds_to_close"] is not None else None,
                    "from_bid_ask": f"{ticks[idx-1]['yes_bid']:.2f}/{ticks[idx-1]['yes_ask']:.2f}",
                    "to_bid_ask": f"{ticks[idx]['yes_bid']:.2f}/{ticks[idx]['yes_ask']:.2f}",
                    "from_mid": round(ticks[idx - 1]["computed_mid"], 4),
                    "to_mid": round(mid_to, 4),
                    "move_usd": round(dp, 4),
                    "abs_move_usd": round(abs(dp), 4),
                    "next_move_usd": round(deltas[k + 1][2], 4) if k + 1 < len(deltas) else None,
                    "spread_after": round(ticks[idx]["spread"], 4),
                }
                real_jumps_05.append(rec)
                if abs(dp) >= 0.10:
                    real_jumps_10.append(rec)

    real_jumps_10.sort(key=lambda x: x["abs_move_usd"], reverse=True)

    # Reversion / momentum summary
    def _reversion_stats(pairs: list[tuple[float, float]]) -> dict[str, Any]:
        if not pairs:
            return {"n": 0, "reversion_rate": None, "avg_next_signed_ratio": None, "lag1_corr": None, "t_stat": None}
        rev = sum(1 for dp, ndp in pairs if dp * ndp < -1e-9)
        cont = sum(1 for dp, ndp in pairs if dp * ndp > 1e-9)
        ratios = [ndp / dp for dp, ndp in pairs if abs(dp) > 1e-9]
        r, _ = _pearson([p[0] for p in pairs], [p[1] for p in pairs])
        # Simple mean reversion t-stat on ratios
        m_rat = _mean(ratios)
        if len(ratios) >= 2:
            var = sum((x - m_rat) ** 2 for x in ratios) / (len(ratios) - 1)
            se = math.sqrt(var / len(ratios)) if var > 0 else 0.0
            t_stat = m_rat / se if se > 0 else None
        else:
            t_stat = None
        return {
            "n": len(pairs),
            "reversion_count": rev,
            "continuation_count": cont,
            "flat_count": len(pairs) - rev - cont,
            "reversion_rate_of_nonzero": round(rev / (rev + cont), 4) if (rev + cont) > 0 else None,
            "mean_next_over_move": round(m_rat, 4),
            "lag1_corr": round(r, 4) if r is not None else None,
            "t_stat": round(t_stat, 3) if t_stat is not None else None,
        }

    # 3b. Spread-stratified mean-reversion vs momentum robustness test
    # Controls for wide-spread bid-ask bounce / quote-pulling artifacts!
    spread_stratified_reversion: list[dict[str, Any]] = []
    for lbl, max_spr in (
        ("ALL live 2-sided", 1.0),
        ("Tight <= $0.10", 0.10),
        ("Tight <= $0.05", 0.05),
        ("Ultra-tight <= $0.02", 0.02),
    ):
        for thresh in (0.02, 0.05, 0.10):
            sp_pairs: list[tuple[float, float]] = []
            for tkr, ticks in by_ticker.items():
                for i in range(1, len(ticks) - 1):
                    if (
                        ticks[i - 1]["spread"] <= max_spr
                        and ticks[i]["spread"] <= max_spr
                        and ticks[i + 1]["spread"] <= max_spr
                    ):
                        dp = ticks[i]["computed_mid"] - ticks[i - 1]["computed_mid"]
                        ndp = ticks[i + 1]["computed_mid"] - ticks[i]["computed_mid"]
                        if abs(dp) >= thresh:
                            sp_pairs.append((dp, ndp))
            stats = _reversion_stats(sp_pairs)
            spread_stratified_reversion.append(
                {
                    "spread_regime": lbl,
                    "max_spread_usd": max_spr,
                    "move_threshold_usd": thresh,
                    **stats,
                }
            )

    # 4. Cross-market same-event correlation (e.g., KXNBAGAME vs KXNBASPREAD vs KXNBATOTAL)
    event_series_changes: dict[str, dict[str, list[tuple[int, float]]]] = defaultdict(lambda: defaultdict(list))
    for tkr, ticks in by_ticker.items():
        ev = ticks[0]["event_ticker"] or ""
        if not ev:
            continue
        ser = ticks[0]["series"]
        if ser not in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNFLGAME"):
            continue
        # Extract shared date+matchup key (e.g., 26DEC26PHXDAL)
        parts = ev.split("-")
        if len(parts) < 2:
            continue
        game_key = parts[1]
        for i in range(1, len(ticks)):
            # 15-minute bucket timestamp
            tb = int(ticks[i]["ts"] // 900)
            dp = ticks[i]["computed_mid"] - ticks[i - 1]["computed_mid"]
            event_series_changes[game_key][ser].append((tb, dp))

    pair_samples: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for gkey, smap in event_series_changes.items():
        # Average dp per series per 15-min bucket
        bmap: dict[str, dict[int, float]] = {}
        for ser, pts in smap.items():
            tmp: dict[int, list[float]] = defaultdict(list)
            for tb, dp in pts:
                tmp[tb].append(dp)
            bmap[ser] = {tb: _mean(vs) for tb, vs in tmp.items()}
        for s1, s2 in (("KXNBAGAME", "KXNBASPREAD"), ("KXNBAGAME", "KXNBATOTAL"), ("KXNBASPREAD", "KXNBATOTAL")):
            if s1 in bmap and s2 in bmap:
                common = sorted(set(bmap[s1]) & set(bmap[s2]))
                for tb in common:
                    pair_samples[f"{s1}__vs__{s2}"].append((bmap[s1][tb], bmap[s2][tb]))

    # Also compute within-game opposing-side consistency (should be rho ~ -1.0!)
    opp_side_corrs: list[tuple[float, float]] = []
    game_sides: dict[str, list[list[dict[str, Any]]]] = defaultdict(list)
    for tkr, ticks in by_ticker.items():
        if tkr.startswith("KXNBAGAME-") and len(ticks) >= 5:
            ev = tkr.rsplit("-", 1)[0]
            game_sides[ev].append(ticks)
    for ev, side_lists in game_sides.items():
        if len(side_lists) == 2:
            m0 = {int(x["ts"] // 900): x["computed_mid"] for x in side_lists[0]}
            m1 = {int(x["ts"] // 900): x["computed_mid"] for x in side_lists[1]}
            common = sorted(set(m0) & set(m1))
            for i in range(1, len(common)):
                d0 = m0[common[i]] - m0[common[i - 1]]
                d1 = m1[common[i]] - m1[common[i - 1]]
                opp_side_corrs.append((d0, d1))

    cross_market_corrs: dict[str, Any] = {}
    for pname, pts in pair_samples.items():
        r, n = _pearson([x[0] for x in pts], [x[1] for x in pts])
        cross_market_corrs[pname] = {"n_buckets": n, "pearson_r": round(r, 4) if r is not None else None}
    opp_r, opp_n = _pearson([x[0] for x in opp_side_corrs], [x[1] for x in opp_side_corrs])
    cross_market_corrs["KXNBAGAME_opposing_sides_sanity"] = {
        "n_buckets": opp_n,
        "pearson_r": round(opp_r, 4) if opp_r is not None else None,
        "expected": "~ -1.00 (no-arbitrage complement check)",
    }

    # 5. Format time-to-close curves
    time_price_curve = []
    for b in BUCKET_ORDER:
        sps = spreads_by_bucket.get(b, [])
        vs = vol_by_bucket.get(b, [])
        if not sps and not vs:
            continue
        time_price_curve.append(
            {
                "stc_bucket": b,
                "tick_count": len(sps),
                "mean_spread_usd": round(_mean(sps), 4),
                "median_spread_usd": round(_median(sps), 4),
                "p90_spread_usd": round(_quantile(sps, 0.9), 4),
                "vol_sample_count": len(vs),
                "mean_hourly_abs_vol_usd": round(_mean(vs), 4),
                "median_hourly_abs_vol_usd": round(_median(vs), 4),
            }
        )

    # 6. Top series table (sorted by live ticks)
    series_table = []
    for ser, st in series_stats.items():
        series_table.append(
            {
                "series": ser,
                "domain": classify_series_domain(ser),
                "live_ticks": st["ticks"],
                "live_tickers": len(st["tickers"]),
                "mean_spread_usd": round(_mean(st["spreads"]), 4),
                "median_spread_usd": round(_median(st["spreads"]), 4),
                "mean_mid_usd": round(_mean(st["mids"]), 4),
                "mean_abs_dp": round(_mean(st["abs_dps"]), 5),
                "max_volume": round(max(st["volumes"]), 2) if st["volumes"] else 0.0,
                "sample_title": st["sample_title"],
            }
        )
    series_table.sort(key=lambda x: x["live_ticks"], reverse=True)

    # 7. Domain summary table
    domain_table = []
    for dom, st in domain_stats.items():
        domain_table.append(
            {
                "domain": dom,
                "series_count": len(st["series"]),
                "live_tickers": len(st["tickers"]),
                "live_ticks": st["ticks"],
                "mean_spread_usd": round(_mean(st["spreads"]), 4),
                "series_list": sorted(st["series"])[:10],
            }
        )
    domain_table.sort(key=lambda x: x["live_ticks"], reverse=True)

    # 8. Finalized resolutions audit (from sh8b3f2a9c_74c494d2_resolutions.jsonl)
    res_path = repo_root / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
    res_summary: dict[str, Any] = {"count": 0, "by_result": {}, "by_series": {}, "brier_final_price": None}
    if res_path.exists():
        res_rows = [json.loads(l) for l in res_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        by_res = Counter(r.get("resolved_yes_no") or r.get("result") for r in res_rows)
        by_ser = Counter(str(r.get("ticker", "")).split("-", 1)[0] for r in res_rows)
        briers = []
        for r in res_rows:
            p = r.get("price_usd")
            y = 1.0 if (r.get("resolved_yes_no") or r.get("result")) == "yes" else 0.0
            if isinstance(p, (int, float)) and 0.0 <= p <= 1.0:
                briers.append((p - y) ** 2)
        res_summary = {
            "count": len(res_rows),
            "by_result": dict(by_res),
            "by_series": dict(by_ser.most_common(12)),
            "brier_final_price": round(_mean(briers), 4) if briers else None,
            "note": "Final poll price is post-settlement (near 0/1) — pre-close Brier requires matching historical ticks before close_time.",
        }

    # 9. Official finals feed audit (data/finals/official_finals_feed.csv)
    finals_path = repo_root / "data" / "finals" / "official_finals_feed.csv"
    finals_rows: list[dict[str, Any]] = []
    if finals_path.exists():
        with finals_path.open("r", encoding="utf-8") as f:
            finals_rows = list(csv.DictReader(f))
    finals_by_league = Counter(r.get("league", "?") for r in finals_rows)
    home_wins = sum(1 for r in finals_rows if float(r["home_score"]) > float(r["away_score"]))
    away_wins = sum(1 for r in finals_rows if float(r["away_score"]) > float(r["home_score"]))

    conn.close()

    return {
        "book_health": health_row,
        "price_moves_table_audit": {
            "total_rows": pm_total,
            "breakdown": price_moves_audit,
        },
        "spread_vs_log10_stc_regression": _ols_slope(log_stc_pts, spread_pts),
        "time_price_curve": time_price_curve,
        "reversion_analysis": {
            "all_moves_ge_01": _reversion_stats(all_consecutive_dps),
            "true_live_moves_ge_05": _reversion_stats(move_next_pairs_05),
            "true_live_moves_ge_10": _reversion_stats(move_next_pairs_10),
        },
        "spread_stratified_reversion": spread_stratified_reversion,
        "true_live_jumps_ge_05_count": len(real_jumps_05),
        "true_live_jumps_ge_10_count": len(real_jumps_10),
        "true_live_jumps_ge_10_top25": real_jumps_10[:25],
        "cross_market_correlations": cross_market_corrs,
        "domain_summary": domain_table,
        "series_summary_top30": series_table[:30],
        "non_sports_live_series": [
            s for s in series_table
            if s["domain"] in ("Weather", "Commodities", "Crypto", "Politics/Elections", "Mentions/Culture", "Economics/Logistics")
        ],
        "resolutions_summary": res_summary,
        "official_finals_summary": {
            "count": len(finals_rows),
            "by_league": dict(finals_by_league),
            "home_wins": home_wins,
            "away_wins": away_wins,
            "measured_home_win_rate": round(home_wins / (home_wins + away_wins), 4) if (home_wins + away_wins) else None,
            "recent_sample": finals_rows[-10:],
        },
    }
