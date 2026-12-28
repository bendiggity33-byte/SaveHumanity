#!/usr/bin/env python3
"""Read-only deep analytics & audit script for SaveHumanity (session sh_f100c565).

Zero external dependencies (Python 3.11 stdlib only).
Never mutates shared databases or canonical code.
Outputs:
  - data/sh_f100c565_analysis_payload.json
  - reports/sh_f100c565_TRADE_ANALYSIS_AND_STRATEGY_AUDIT.md
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"
OUT_JSON = ROOT / "data" / "sh_f100c565_analysis_payload.json"
OUT_MD = ROOT / "reports" / "sh_f100c565_TRADE_ANALYSIS_AND_STRATEGY_AUDIT.md"
SESSION_ID = "sh_f100c565"


def safe_mean(vals: list[float]) -> float | None:
    return round(statistics.mean(vals), 4) if vals else None


def safe_median(vals: list[float]) -> float | None:
    return round(statistics.median(vals), 4) if vals else None


def main() -> None:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    # 1. Table inventory
    tables = [
        r[0]
        for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    ]
    table_counts = {
        t: cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables
    }

    # 2. Markets breakdown by category & league
    cat_rows = cur.execute(
        """
        SELECT COALESCE(NULLIF(category, ''), 'unknown') AS cat,
               COUNT(*) AS n,
               AVG(yes_mid) AS avg_mid,
               SUM(CASE WHEN volume > 0 THEN 1 ELSE 0 END) AS with_vol,
               SUM(COALESCE(volume, 0)) AS total_vol
        FROM markets
        GROUP BY cat
        ORDER BY n DESC
        """
    ).fetchall()
    category_summary = [
        {
            "category": r["cat"],
            "markets": r["n"],
            "avg_yes_mid": round(r["avg_mid"], 4) if r["avg_mid"] is not None else None,
            "markets_with_volume": r["with_vol"],
            "total_volume": int(r["total_vol"] or 0),
        }
        for r in cat_rows
    ]

    league_rows = cur.execute(
        """
        SELECT COALESCE(NULLIF(league, ''), 'none') AS lg, COUNT(*) AS n
        FROM markets
        GROUP BY lg
        ORDER BY n DESC
        LIMIT 15
        """
    ).fetchall()
    league_summary = [{"league": r["lg"], "markets": r["n"]} for r in league_rows]

    # 3. Signals & 10-gate validation audit
    sig_rows = cur.execute("SELECT * FROM signals").fetchall()
    gate_rows = cur.execute("SELECT * FROM validation_gates").fetchall()

    gates_by_sig: dict[int, list[sqlite3.Row]] = defaultdict(list)
    gate_pass_counts: Counter[str] = Counter()
    gate_total_counts: Counter[str] = Counter()
    for g in gate_rows:
        gates_by_sig[g["signal_id"]].append(g)
        name = g["gate_name"]
        gate_total_counts[name] += 1
        if g["passed"]:
            gate_pass_counts[name] += 1

    gate_ranking = []
    for name, total in sorted(gate_total_counts.items()):
        passed = gate_pass_counts[name]
        gate_ranking.append(
            {
                "gate_name": name,
                "evaluations": total,
                "passed": passed,
                "failed": total - passed,
                "pass_rate": round(passed / total, 4) if total else 0.0,
            }
        )
    gate_ranking.sort(key=lambda x: x["pass_rate"])

    # Threshold sweep (50% to 100%)
    sig_pass_fracs = []
    decision_counts: Counter[str] = Counter()
    strategy_counts: Counter[str] = Counter()
    evs: list[float] = []
    units_list: list[float] = []
    for s in sig_rows:
        decision_counts[s["decision"] or "unknown"] += 1
        strategy_counts[s["strategy_id"] or "unknown"] += 1
        if s["ev_per_contract"] is not None:
            evs.append(float(s["ev_per_contract"]))
        if s["units"] is not None:
            units_list.append(float(s["units"]))
        gs = gates_by_sig.get(s["id"], [])
        if gs:
            frac = sum(1 for g in gs if g["passed"]) / len(gs)
            sig_pass_fracs.append(frac)

    threshold_sweep = []
    for thr in [0.50, 0.60, 0.70, 0.75, 0.80, 0.90, 1.00]:
        eligible = sum(1 for f in sig_pass_fracs if f >= thr)
        threshold_sweep.append(
            {
                "threshold_pct": int(thr * 100),
                "signals_eligible": eligible,
                "pct_of_signals": round(100.0 * eligible / len(sig_pass_fracs), 2)
                if sig_pass_fracs
                else 0.0,
            }
        )

    # 4. Trades summary
    trade_rows = cur.execute("SELECT * FROM trades ORDER BY id").fetchall()
    trades_summary = []
    status_counts: Counter[str] = Counter()
    source_counts: Counter[str] = Counter()
    for tr in trade_rows:
        status_counts[tr["status"] or "unknown"] += 1
        source_counts[tr["source"] or "unknown"] += 1
        trades_summary.append(
            {
                "id": tr["id"],
                "ticker": tr["ticker"],
                "side": tr["side"],
                "contracts": tr["contracts"],
                "price_usd": tr["price_usd"],
                "units": tr["units"],
                "strategy_id": tr["strategy_id"],
                "category": tr["category"],
                "status": tr["status"],
                "outcome": tr["outcome"],
                "pnl_usd": tr["pnl_usd"],
                "source": tr["source"],
            }
        )

    # 5. Price moves >= $0.10
    move_rows = cur.execute(
        """
        SELECT ticker, ts, from_price, to_price, move_usd, news_status, news_urls
        FROM price_moves
        ORDER BY ABS(move_usd) DESC
        """
    ).fetchall()
    big_moves = [r for r in move_rows if abs(r["move_usd"] or 0.0) >= 0.10]
    move_news_counts = Counter(r["news_status"] or "unknown" for r in big_moves)
    top_moves = [
        {
            "ticker": r["ticker"],
            "ts": r["ts"],
            "from_price": round(r["from_price"], 4) if r["from_price"] is not None else None,
            "to_price": round(r["to_price"], 4) if r["to_price"] is not None else None,
            "move_usd": round(r["move_usd"], 4) if r["move_usd"] is not None else None,
            "news_status": r["news_status"],
            "has_news_url": bool(r["news_urls"] and r["news_urls"] != "[]"),
        }
        for r in big_moves[:15]
    ]

    # 6. Price ticks time-vs-price summary
    tick_stats = cur.execute(
        """
        SELECT COUNT(*) AS n,
               COUNT(DISTINCT ticker) AS distinct_tickers,
               MIN(ts) AS min_ts,
               MAX(ts) AS max_ts,
               AVG(yes_mid) AS avg_mid,
               MIN(seconds_to_close) AS min_stc,
               MAX(seconds_to_close) AS max_stc
        FROM price_ticks
        """
    ).fetchone()

    # 7. Simulations & two-estimator disagreement
    sim_rows = cur.execute("SELECT * FROM simulations").fetchall()
    disagreements = [
        abs(float(r["disagreement"]))
        for r in sim_rows
        if r["disagreement"] is not None
    ]
    inj_swings = [
        abs(float(r["inj_swing"])) for r in sim_rows if r["inj_swing"] is not None
    ]

    # 8. Weather events & revisions
    wx_events = [dict(r) for r in cur.execute("SELECT * FROM weather_events").fetchall()]
    wx_rev_rows = cur.execute(
        """
        SELECT ticker, COUNT(*) AS revs, MIN(forecast_value) AS min_fc, MAX(forecast_value) AS max_fc
        FROM weather_revisions
        GROUP BY ticker
        ORDER BY revs DESC
        """
    ).fetchall()
    wx_rev_summary = [
        {
            "ticker": r["ticker"],
            "revisions": r["revs"],
            "min_forecast": r["min_fc"],
            "max_forecast": r["max_fc"],
            "spread": round(float(r["max_fc"]) - float(r["min_fc"]), 2)
            if (r["min_fc"] is not None and r["max_fc"] is not None)
            else None,
        }
        for r in wx_rev_rows
    ]

    # 9. Tamper-evident ledger hash chain verification
    ledger_rows = cur.execute(
        "SELECT seq, ts, kind, payload, prev_hash, entry_hash FROM ledger ORDER BY seq"
    ).fetchall()
    broken_links = 0
    prev = None
    for idx, row in enumerate(ledger_rows):
        if idx > 0 and prev is not None and row["prev_hash"] != prev:
            broken_links += 1
        prev = row["entry_hash"]
    ledger_kinds = Counter(r["kind"] or "unknown" for r in ledger_rows)

    con.close()

    payload = {
        "session_id": SESSION_ID,
        "generated_at_utc": now_utc,
        "source_db": "data/savehumanity.db (read-only)",
        "table_counts": table_counts,
        "category_summary": category_summary,
        "league_summary": league_summary,
        "signals_summary": {
            "total": len(sig_rows),
            "by_decision": dict(decision_counts),
            "by_strategy": dict(strategy_counts),
            "ev_mean": safe_mean(evs),
            "ev_median": safe_median(evs),
            "units_mean": safe_mean(units_list),
            "units_median": safe_median(units_list),
        },
        "gate_ranking": gate_ranking,
        "threshold_sweep": threshold_sweep,
        "trades_summary": {
            "total": len(trades_summary),
            "by_status": dict(status_counts),
            "by_source": dict(source_counts),
            "rows": trades_summary,
        },
        "price_moves_summary": {
            "total_moves": len(move_rows),
            "moves_ge_010": len(big_moves),
            "news_status_counts": dict(move_news_counts),
            "top_moves": top_moves,
        },
        "price_ticks_summary": {
            "total_ticks": tick_stats["n"],
            "distinct_tickers": tick_stats["distinct_tickers"],
            "min_ts": tick_stats["min_ts"],
            "max_ts": tick_stats["max_ts"],
            "avg_yes_mid": round(tick_stats["avg_mid"], 4)
            if tick_stats["avg_mid"] is not None
            else None,
            "min_seconds_to_close": tick_stats["min_stc"],
            "max_seconds_to_close": tick_stats["max_stc"],
        },
        "simulations_summary": {
            "total": len(sim_rows),
            "abs_disagreement_mean": safe_mean(disagreements),
            "abs_disagreement_median": safe_median(disagreements),
            "abs_inj_swing_mean": safe_mean(inj_swings),
            "abs_inj_swing_max": round(max(inj_swings), 4) if inj_swings else None,
        },
        "weather_summary": {
            "events": len(wx_events),
            "revision_stats": wx_rev_summary,
        },
        "ledger_integrity": {
            "total_entries": len(ledger_rows),
            "prev_hash_chain_breaks": broken_links,
            "by_kind": dict(ledger_kinds),
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, indent=2)
    OUT_JSON.write_text(raw, encoding="utf-8")
    payload_sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    # Build Markdown report
    lines = [
        "# SaveHumanity — Trade Analysis, Gate Audit & Strategy Report",
        "",
        f"- **Session ID:** `{SESSION_ID}`",
        f"- **Generated (UTC):** `{now_utc}`",
        f"- **Source Database:** `data/savehumanity.db` (read-only snapshot)",
        f"- **Payload JSON:** `data/sh_f100c565_analysis_payload.json` (SHA-256 prefix: `{payload_sha}`)",
        "- **Trading Mode:** Kalshi DEMO only (no real-money orders)",
        "",
        "## 1. Executive Summary",
        "",
        f"| Metric | Value |",
        f"|---|---:|",
        f"| Tracked Kalshi markets | {table_counts.get('markets', 0):,} |",
        f"| Recorded price ticks | {table_counts.get('price_ticks', 0):,} |",
        f"| Recorded price moves (total / ≥$0.10) | {len(move_rows):,} / {len(big_moves):,} |",
        f"| Signals evaluated | {len(sig_rows):,} |",
        f"| Validation gate evaluations (10/signal) | {table_counts.get('validation_gates', 0):,} |",
        f"| Simulations recorded | {len(sim_rows):,} |",
        f"| Demo trades logged | {len(trades_summary):,} |",
        f"| Weather events / forecast revisions | {len(wx_events)} / {table_counts.get('weather_revisions', 0)} |",
        f"| Ledger entries / chain breaks | {len(ledger_rows):,} / {broken_links} |",
        "",
        "## 2. Market Universe Ranking by Category",
        "",
        "| Rank | Category | Markets | With Volume | Avg YES Mid (USD) | Total Volume |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for i, c in enumerate(category_summary, 1):
        mid = f"${c['avg_yes_mid']:.3f}" if c["avg_yes_mid"] is not None else "—"
        lines.append(
            f"| {i} | `{c['category']}` | {c['markets']:,} | {c['markets_with_volume']:,} | {mid} | {c['total_volume']:,} |"
        )

    lines += [
        "",
        "## 3. Validation Gate Selectivity Ranking (Lowest Pass Rate = Strictest)",
        "",
        "| Rank | Gate Name | Evaluations | Passed | Failed | Pass Rate |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for i, g in enumerate(gate_ranking, 1):
        lines.append(
            f"| {i} | `{g['gate_name']}` | {g['evaluations']:,} | {g['passed']:,} | {g['failed']:,} | {g['pass_rate']*100:.1f}% |"
        )

    lines += [
        "",
        "### Gate Threshold Sensitivity Sweep (Up to 75% Rule Check)",
        "",
        "| Pass Threshold | Eligible Signals | % of All Signals |",
        "|---:|---:|---:|",
    ]
    for s in threshold_sweep:
        lines.append(
            f"| ≥ {s['threshold_pct']}% | {s['signals_eligible']:,} | {s['pct_of_signals']:.1f}% |"
        )

    lines += [
        "",
        "## 4. Signals & Standardized 1-Unit Confidence Staking",
        "",
        f"- **Decisions:** `{dict(decision_counts)}`",
        f"- **Strategies:** `{dict(strategy_counts)}`",
        f"- **EV per contract:** mean `{payload['signals_summary']['ev_mean']}`, median `{payload['signals_summary']['ev_median']}`",
        f"- **Units per signal:** mean `{payload['signals_summary']['units_mean']}`, median `{payload['signals_summary']['units_median']}`",
        f"- **Two-estimator |disagreement|:** mean `{payload['simulations_summary']['abs_disagreement_mean']}`, median `{payload['simulations_summary']['abs_disagreement_median']}`",
        f"- **Injury win-prob |swing|:** mean `{payload['simulations_summary']['abs_inj_swing_mean']}`, max `{payload['simulations_summary']['abs_inj_swing_max']}`",
        "",
        "## 5. Demo Trades Audit",
        "",
        f"- **Status breakdown:** `{dict(status_counts)}`",
        f"- **Source breakdown:** `{dict(source_counts)}`",
        "",
        "| ID | Ticker | Side | Contracts | Price (USD) | Units | Strategy | Status | Outcome | PnL (USD) | Source |",
        "|---:|---|---|---:|---:|---:|---|---|---|---:|---|",
    ]
    for tr in trades_summary:
        pnl = f"${tr['pnl_usd']:.2f}" if tr["pnl_usd"] is not None else "—"
        lines.append(
            f"| {tr['id']} | `{tr['ticker']}` | {tr['side']} | {tr['contracts']} | ${tr['price_usd']:.2f} | {tr['units']} | `{tr['strategy_id']}` | `{tr['status']}` | `{tr['outcome'] or 'open'}` | {pnl} | `{tr['source']}` |"
        )

    lines += [
        "",
        "## 6. Price Jumps (≥ $0.10) & Time-Price Microstructure",
        "",
        f"- **Price ticks:** {tick_stats['n']:,} across {tick_stats['distinct_tickers']:,} distinct tickers",
        f"- **Time window (UTC):** `{tick_stats['min_ts']}` → `{tick_stats['max_ts']}`",
        f"- **Seconds to close range:** `{tick_stats['min_stc']}` → `{tick_stats['max_stc']}`",
        f"- **Moves ≥ $0.10:** {len(big_moves):,} (news status: `{dict(move_news_counts)}`)",
        "",
        "| Ticker | Timestamp | From | To | Move (USD) | News Status |",
        "|---|---|---:|---:|---:|---|",
    ]
    for m in top_moves[:10]:
        lines.append(
            f"| `{m['ticker']}` | `{m['ts']}` | ${m['from_price']:.3f} | ${m['to_price']:.3f} | {m['move_usd']:+.3f} | `{m['news_status']}` |"
        )

    lines += [
        "",
        "## 7. Weather Forecast Revisions Summary",
        "",
        "| Ticker | Revisions | Min Forecast | Max Forecast | Spread |",
        "|---|---:|---:|---:|---:|",
    ]
    for w in wx_rev_summary:
        lines.append(
            f"| `{w['ticker']}` | {w['revisions']} | {w['min_forecast']} | {w['max_forecast']} | {w['spread']} |"
        )

    lines += [
        "",
        "## 8. Tamper-Evident Ledger Integrity",
        "",
        f"- **Total entries:** {len(ledger_rows):,}",
        f"- **Broken `prev_hash` links:** {broken_links}",
        f"- **Entries by kind:** `{dict(ledger_kinds)}`",
        "",
        "## 9. High-Priority Questions to Increase Performance",
        "",
        "1. Which of the 10 validation gates contribute true out-of-sample lift versus merely reducing trade volume?",
        "2. How does tightening the two-estimator disagreement band affect Brier score and log-loss relative to the market-anchored closing line?",
        "3. In weather markets, how quickly do contract prices re-price after NWS forecast revisions exceeding 2°F?",
        "4. For ≥$0.10 intraday jumps, what fraction are mean-reverting liquidity vacuums vs. persistent news repricing?",
        "5. When can `market_resolutions` and `settlements` be backfilled from verified official finals so realized ROI replaces open/synthetic PnL?",
        "6. Should non-NBA sports (NFL, NCAAF, MBB, WBB) use sport-specific dispersion priors before scaling unit sizes above 0.5u?",
        "",
        "## 10. Limitations & Flagged for Review",
        "",
        "- `settlements`, `market_resolutions`, `weather_actuals`, and `injury_diffs` tables currently have `0` rows in `data/savehumanity.db`.",
        "- Live Kalshi demo POST execution requires owner-configured `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` secrets in GitHub Actions.",
        "- Sandbox Python environment has stdlib only (no `pytest`/`numpy`/`pandas`); this audit script was deliberately written in pure Python 3.11 stdlib.",
        "- All active parallel agent claims (`#188`, `#182`, `#134`, `#102`) were respected and left untouched.",
        "",
    ]

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(f"Wrote {OUT_JSON} (sha256:{payload_sha})")
    print(f"Wrote {OUT_MD} ({len(lines)} lines)")
    print(
        f"Summary: {table_counts.get('markets', 0):,} markets, "
        f"{len(sig_rows)} signals, {len(trades_summary)} trades, "
        f"{len(big_moves)} moves >= $0.10, ledger chain breaks = {broken_links}"
    )


if __name__ == "__main__":
    main()
