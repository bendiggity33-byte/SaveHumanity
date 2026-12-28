#!/usr/bin/env python3
"""Read-only Time×Price, Weather, Validation-Gate & Ledger Audit (sh_6ba32357).

Reads existing verified workspace archives without mutating canonical tables.
Writes:
  - data/sh_6ba32357__study_results.json
  - reports/sh_6ba32357__TIME_PRICE_WEATHER_RESEARCH.md
"""
from __future__ import annotations

import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"
RESOLUTIONS_PATH = ROOT / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
WEATHER_OBS_PATH = ROOT / "data" / "sh8b3f2a9c_510c1949_weather_observations.jsonl"
WEATHER_FCST_PATH = ROOT / "data" / "sh8b3f2a9c_ef410d93_weather_forecasts.jsonl"
OUT_JSON = ROOT / "data" / "sh_6ba32357__study_results.json"
OUT_MD = ROOT / "reports" / "sh_6ba32357__TIME_PRICE_WEATHER_RESEARCH.md"


def _connect_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def _mean(vals: list[float]) -> float | None:
    return round(sum(vals) / len(vals), 4) if vals else None


def _stdev(vals: list[float]) -> float | None:
    if len(vals) < 2:
        return None
    m = sum(vals) / len(vals)
    return round(math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1)), 4)


def verify_ledger_chain(con: sqlite3.Connection) -> dict[str, Any]:
    rows = con.execute(
        "SELECT seq, ts, kind, payload, prev_hash, entry_hash FROM ledger ORDER BY seq ASC"
    ).fetchall()
    chain_links_ok = 0
    chain_links_broken = 0
    prev = None
    for seq, ts, kind, payload, prev_hash, entry_hash in rows:
        if prev is not None:
            if prev_hash == prev:
                chain_links_ok += 1
            else:
                chain_links_broken += 1
        prev = entry_hash
    return {
        "total_entries": len(rows),
        "chain_links_checked": chain_links_ok + chain_links_broken,
        "chain_links_ok": chain_links_ok,
        "chain_links_broken": chain_links_broken,
        "first_seq": rows[0][0] if rows else None,
        "last_seq": rows[-1][0] if rows else None,
        "last_hash": rows[-1][5] if rows else None,
    }


def analyze_db(db_path: Path = DB_PATH) -> dict[str, Any]:
    con = _connect_ro(db_path)
    con.row_factory = sqlite3.Row
    try:
        tables = [
            r[0]
            for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence' ORDER BY name"
            )
        ]
        table_counts = {
            t: con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables
        }

        # Markets by category
        cat_rows = con.execute(
            """
            SELECT COALESCE(category, 'unknown') AS cat,
                   COUNT(*) AS n,
                   AVG(CASE WHEN yes_ask IS NOT NULL AND yes_bid IS NOT NULL THEN yes_ask - yes_bid END) AS avg_spread,
                   SUM(COALESCE(volume, 0)) AS total_vol,
                   SUM(COALESCE(open_interest, 0)) AS total_oi
            FROM markets
            GROUP BY cat
            ORDER BY n DESC
            """
        ).fetchall()
        markets_by_category = [
            {
                "category": r["cat"],
                "count": r["n"],
                "avg_spread_usd": round(r["avg_spread"], 4) if r["avg_spread"] is not None else None,
                "total_volume": int(r["total_vol"] or 0),
                "total_open_interest": int(r["total_oi"] or 0),
            }
            for r in cat_rows
        ]

        # Price ticks: bucketed by seconds_to_close
        buckets = [
            ("<=1h (0-3600s)", 0, 3600),
            ("1h-6h", 3601, 21600),
            ("6h-24h", 21601, 86400),
            ("1d-7d", 86401, 604800),
            (">7d", 604801, 10**12),
        ]
        tick_curve = []
        for label, lo, hi in buckets:
            r = con.execute(
                """
                SELECT COUNT(*) AS n,
                       AVG(COALESCE(yes_mid, last_price)) AS avg_p,
                       AVG(CASE WHEN yes_ask IS NOT NULL AND yes_bid IS NOT NULL THEN yes_ask - yes_bid END) AS avg_spread
                FROM price_ticks
                WHERE seconds_to_close BETWEEN ? AND ?
                """,
                (lo, hi),
            ).fetchone()
            tick_curve.append(
                {
                    "bucket": label,
                    "ticks": r["n"],
                    "avg_price_usd": round(r["avg_p"], 4) if r["avg_p"] is not None else None,
                    "avg_spread_usd": round(r["avg_spread"], 4) if r["avg_spread"] is not None else None,
                }
            )

        # Price moves (>= $0.10 jumps)
        moves = con.execute(
            "SELECT ticker, ts, from_price, to_price, move_usd, news_status, news_urls FROM price_moves"
        ).fetchall()
        up_moves = [float(r["move_usd"]) for r in moves if r["move_usd"] is not None and float(r["move_usd"]) > 0]
        down_moves = [float(r["move_usd"]) for r in moves if r["move_usd"] is not None and float(r["move_usd"]) < 0]
        abs_moves = [abs(float(r["move_usd"])) for r in moves if r["move_usd"] is not None]
        news_status_counts = dict(Counter(r["news_status"] or "unspecified" for r in moves))
        top_moves = sorted(
            [
                {
                    "ticker": r["ticker"],
                    "ts": r["ts"],
                    "from_price": r["from_price"],
                    "to_price": r["to_price"],
                    "move_usd": r["move_usd"],
                    "news_status": r["news_status"],
                }
                for r in moves
                if r["move_usd"] is not None
            ],
            key=lambda x: abs(float(x["move_usd"])),
            reverse=True,
        )[:10]

        # Validation gates
        gate_rows = con.execute(
            """
            SELECT gate_name,
                   COUNT(*) AS total,
                   SUM(CASE WHEN passed THEN 1 ELSE 0 END) AS passed_n
            FROM validation_gates
            GROUP BY gate_name
            ORDER BY (CAST(SUM(CASE WHEN passed THEN 1 ELSE 0 END) AS REAL) / COUNT(*)) DESC, gate_name ASC
            """
        ).fetchall()
        gate_stats = [
            {
                "gate_name": r["gate_name"],
                "total": r["total"],
                "passed": r["passed_n"],
                "pass_rate": round(r["passed_n"] / r["total"], 4) if r["total"] else 0.0,
            }
            for r in gate_rows
        ]

        # Signals by decision
        sig_decisions = dict(
            con.execute(
                "SELECT COALESCE(decision, 'unknown'), COUNT(*) FROM signals GROUP BY decision"
            ).fetchall()
        )

        # Simulations disagreement
        sim_rows = con.execute(
            "SELECT estimator_a_home_win, estimator_b_home_win, disagreement, blended_home_win, market_home_win FROM simulations"
        ).fetchall()
        disagreements = [float(r["disagreement"]) for r in sim_rows if r["disagreement"] is not None]

        # Trades summary
        trade_rows = con.execute(
            "SELECT status, category, COUNT(*) AS n, SUM(COALESCE(units, 0)) AS units FROM trades GROUP BY status, category"
        ).fetchall()
        trades_summary = [
            {
                "status": r["status"],
                "category": r["category"],
                "count": r["n"],
                "total_units": round(float(r["units"] or 0), 3),
            }
            for r in trade_rows
        ]

        # Ledger integrity
        ledger_audit = verify_ledger_chain(con)

        # Weather tables
        weather_events_n = table_counts.get("weather_events", 0)
        weather_revisions_n = table_counts.get("weather_revisions", 0)
        weather_actuals_n = table_counts.get("weather_actuals", 0)

        return {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "table_counts": table_counts,
            "markets_by_category": markets_by_category,
            "price_ticks_curve": tick_curve,
            "price_moves": {
                "total": len(moves),
                "up_count": len(up_moves),
                "down_count": len(down_moves),
                "mean_abs_move_usd": _mean(abs_moves),
                "max_abs_move_usd": round(max(abs_moves), 4) if abs_moves else None,
                "news_status_counts": news_status_counts,
                "top_10_moves": top_moves,
            },
            "validation_gates": gate_stats,
            "signal_decisions": sig_decisions,
            "simulations": {
                "count": len(sim_rows),
                "mean_disagreement": _mean(disagreements),
                "stdev_disagreement": _stdev(disagreements),
                "max_disagreement": round(max(disagreements), 4) if disagreements else None,
            },
            "trades_summary": trades_summary,
            "ledger_audit": ledger_audit,
            "db_weather": {
                "weather_events": weather_events_n,
                "weather_revisions": weather_revisions_n,
                "weather_actuals": weather_actuals_n,
            },
        }
    finally:
        con.close()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def analyze_resolutions(path: Path = RESOLUTIONS_PATH) -> dict[str, Any]:
    rows = _read_jsonl(path)
    result_counts = Counter(str(r.get("result") or r.get("resolved_yes_no") or "unknown").lower() for r in rows)
    series_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for r in rows:
        ticker = str(r.get("ticker", ""))
        prefix = ticker.split("-")[0] if "-" in ticker else ticker or "UNKNOWN"
        res = str(r.get("result") or r.get("resolved_yes_no") or "unknown").lower()
        series_counts[prefix][res] += 1
    top_series = [
        {"series": k, "total": sum(v.values()), "yes": v.get("yes", 0), "no": v.get("no", 0)}
        for k, v in sorted(series_counts.items(), key=lambda kv: sum(kv[1].values()), reverse=True)[:15]
    ]
    return {
        "total_resolutions": len(rows),
        "result_counts": dict(result_counts),
        "top_series": top_series,
    }


def analyze_weather_archives(
    obs_path: Path = WEATHER_OBS_PATH, fcst_path: Path = WEATHER_FCST_PATH
) -> dict[str, Any]:
    obs = _read_jsonl(obs_path)
    fcst = _read_jsonl(fcst_path)
    obs_ok = sum(1 for r in obs if r.get("ok") is True)
    fcst_ok = sum(1 for r in fcst if r.get("ok") is True)
    obs_stations = Counter(r.get("station") or "unknown" for r in obs)
    fcst_cities = Counter(r.get("city") or "unknown" for r in fcst)
    return {
        "observations": {
            "total": len(obs),
            "ok_true": obs_ok,
            "ok_false": len(obs) - obs_ok,
            "stations": dict(obs_stations),
        },
        "forecasts": {
            "total": len(fcst),
            "ok_true": fcst_ok,
            "ok_false": len(fcst) - fcst_ok,
            "cities": dict(fcst_cities),
        },
    }


def render_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Time×Price Microstructure, Weather Forecast Study & Ledger Audit (`sh_6ba32357`)",
        "",
        f"- **Generated (UTC):** `{data['generated_at_utc']}`",
        "- **Session / Branch:** `arena/6ba32357-savehumanity`",
        "- **Claim Issue:** [#208](https://github.com/bendiggity33-byte/SaveHumanity/issues/208)",
        "- **Data mode:** Strictly read-only against verified workspace archives (`data/savehumanity.db`, `data/sh8b3f2a9c_*.jsonl`).",
        "",
        "## 1. Canonical Database Snapshot",
        "",
        f"- **Markets:** {data['table_counts'].get('markets', 0):,}",
        f"- **Price Ticks:** {data['table_counts'].get('price_ticks', 0):,}",
        f"- **Price Moves (≥$0.10):** {data['table_counts'].get('price_moves', 0):,}",
        f"- **Signals / Validation Gate Rows:** {data['table_counts'].get('signals', 0):,} / {data['table_counts'].get('validation_gates', 0):,}",
        f"- **Simulations:** {data['table_counts'].get('simulations', 0):,}",
        f"- **Trades (demo):** {data['table_counts'].get('trades', 0):,}",
        f"- **Ledger Entries:** {data['ledger_audit']['total_entries']:,} "
        f"(`chain_links_ok={data['ledger_audit']['chain_links_ok']}`, "
        f"`chain_links_broken={data['ledger_audit']['chain_links_broken']}`)",
        "",
        "## 2. Markets Ranked by Volume & Count (by Category)",
        "",
        "| Category | Markets | Avg Spread (USD) | Total Volume | Open Interest |",
        "|---|---:|---:|---:|---:|",
    ]
    for c in data["markets_by_category"]:
        sp = f"{c['avg_spread_usd']:.4f}" if c["avg_spread_usd"] is not None else "n/a"
        lines.append(
            f"| {c['category']} | {c['count']:,} | {sp} | {c['total_volume']:,} | {c['total_open_interest']:,} |"
        )

    lines += [
        "",
        "## 3. Price-USD vs Seconds-to-Close Curve",
        "",
        "| Time-to-Close Bucket | Ticks | Avg Price (USD) | Avg Spread (USD) |",
        "|---|---:|---:|---:|",
    ]
    for b in data["price_ticks_curve"]:
        ap = f"{b['avg_price_usd']:.4f}" if b["avg_price_usd"] is not None else "n/a"
        sp = f"{b['avg_spread_usd']:.4f}" if b["avg_spread_usd"] is not None else "n/a"
        lines.append(f"| {b['bucket']} | {b['ticks']:,} | {ap} | {sp} |")

    pm = data["price_moves"]
    lines += [
        "",
        "## 4. Sharp Price Jumps (≥$0.10 in Either Direction)",
        "",
        f"- **Total jumps:** {pm['total']:,} (`up={pm['up_count']:,}`, `down={pm['down_count']:,}`)",
        f"- **Mean |move|:** ${pm['mean_abs_move_usd']} | **Max |move|:** ${pm['max_abs_move_usd']}",
        f"- **News-link status breakdown:** `{json.dumps(pm['news_status_counts'])}`",
        "",
        "| Ticker | Timestamp | From (USD) | To (USD) | Move (USD) | News Status |",
        "|---|---|---:|---:|---:|---|",
    ]
    for m in pm["top_10_moves"]:
        lines.append(
            f"| `{m['ticker']}` | {m['ts']} | {m['from_price']} | {m['to_price']} | {m['move_usd']} | {m['news_status'] or 'n/a'} |"
        )

    lines += [
        "",
        "## 5. Validation Gate Pass Rates (10-Gate Architecture)",
        "",
        "| Gate | Passed | Total | Pass Rate |",
        "|---|---:|---:|---:|",
    ]
    for g in data["validation_gates"]:
        lines.append(
            f"| `{g['gate_name']}` | {g['passed']:,} | {g['total']:,} | {g['pass_rate']*100:.1f}% |"
        )

    lines += [
        "",
        f"- **Signal decisions:** `{json.dumps(data['signal_decisions'])}`",
        "",
        "## 6. Two-Estimator Disagreement Summary",
        "",
        f"- **Simulations:** {data['simulations']['count']}",
        f"- **Mean |A − B| disagreement:** {data['simulations']['mean_disagreement']}",
        f"- **Std dev disagreement:** {data['simulations']['stdev_disagreement']}",
        f"- **Max disagreement:** {data['simulations']['max_disagreement']}",
        "",
        "## 7. Kalshi Resolutions Archive (`sh8b3f2a9c_74c494d2_resolutions.jsonl`)",
        "",
        f"- **Total resolved markets:** {data['resolutions']['total_resolutions']:,}",
        f"- **Result counts:** `{json.dumps(data['resolutions']['result_counts'])}`",
        "",
        "| Series Prefix | Total | YES | NO |",
        "|---|---:|---:|---:|",
    ]
    for s in data["resolutions"]["top_series"]:
        lines.append(f"| `{s['series']}` | {s['total']} | {s['yes']} | {s['no']} |")

    wa = data["weather_archives"]
    lines += [
        "",
        "## 8. Weather Forecast vs Observation Archive Audit",
        "",
        f"- **DB weather rows:** `events={data['db_weather']['weather_events']}`, "
        f"`revisions={data['db_weather']['weather_revisions']}`, "
        f"`actuals={data['db_weather']['weather_actuals']}`",
        f"- **Observations JSONL:** total={wa['observations']['total']}, ok={wa['observations']['ok_true']}, failed={wa['observations']['ok_false']}",
        f"- **Forecasts JSONL:** total={wa['forecasts']['total']}, ok={wa['forecasts']['ok_true']}, failed={wa['forecasts']['ok_false']}",
        "",
        "## 9. High-Priority Questions to Increase Performance",
        "",
        "1. Which of the 10 validation gates drives the largest out-of-sample Brier-score improvement when ablated individually?",
        "2. For sharp ≥$0.10 jumps, what fraction occur in the final 3,600 seconds before close vs earlier, and which news sources arrive fastest?",
        "3. How does Kalshi weather forecast-revision magnitude correlate with contract price moves once `weather_actuals` are populated by GitHub Actions?",
        "4. At what Estimator A vs B disagreement threshold does 1-unit standardized betting maximize risk-adjusted ROI?",
        "5. Do short-duration crypto contracts (`KXDOGE15M`, etc.) exhibit systematic YES/NO resolution bias near close?",
        "",
        "## 10. Flagged for Review / Limitations",
        "",
        "- Sandbox direct TLS to `api.weather.gov` and live Kalshi hosts is blocked; `ok=false` forecast rows reflect sandbox transport limits rather than missing NWS data. Scheduled GitHub Actions runs remain the canonical collector.",
        "- `weather_actuals`, `settlements`, and `market_resolutions` in `data/savehumanity.db` currently have 0 rows; resolution analysis above uses the separately collected `data/sh8b3f2a9c_74c494d2_resolutions.jsonl` archive.",
        "- This study made zero live or demo POST orders.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    payload = analyze_db(DB_PATH)
    payload["resolutions"] = analyze_resolutions(RESOLUTIONS_PATH)
    payload["weather_archives"] = analyze_weather_archives(WEATHER_OBS_PATH, WEATHER_FCST_PATH)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")

    sha = hashlib.sha256(OUT_JSON.read_bytes()).hexdigest()[:16]
    print(f"Wrote {OUT_JSON} (sha256:{sha})")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
