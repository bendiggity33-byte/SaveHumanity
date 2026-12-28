"""CLI: build the ff24f1a9 research report from the canonical DB (read-only).

Usage:
  python sh_ff24f1a9_ff24f1a9/run_research__shff24f1a9.py [--db data/savehumanity.db]
      [--out reports/SESSION_2026-12-28__shff24f1a9__TIME_PRICE_GATES_SLATE.md]
      [--backfill-categories]   # one-transaction category UPDATE + audit JSON

No network. No orders. DEMO research only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sh_ff24f1a9_ff24f1a9.analysis__shff24f1a9 import (  # noqa: E402
    apply_category_backfill, full_payload, iso, parse_iso)


def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) if x is not None else "—" for x in r) + " |")
    return "\n".join(out)


def render(p, live):
    tp, w, abl, stk, slate, rank = (p["time_price"], p["weather"], p["gate_ablation"],
                                    p["staking"], p["slate"], p["rankings"])
    L = [f"# TIME-PRICE / WEATHER / GATE-ABLATION / SLATE — session arena/ff24f1a9 (Issue #261)",
         "",
         f"_Generated {datetime.now(timezone.utc).isoformat()} from `data/savehumanity.db` (read-only). "
         "Labels: SETTLED = verified outcome · MARK = last tradable tick, unsettled · "
         "SEED = synthetic provenance · LIVE-SNAPSHOT = public Kalshi demo GET._",
         "",
         "## 1. Time × price (price_ticks)",
         f"- Ticks: {tp['ticks_total']:,} total, {tp['ticks_tradable']:,} tradable "
         f"({tp['tradable_share_overall']:.1%}); tickers {tp['tickers_total']:,}, "
         f"with ≥5 tradable ticks {tp['tickers_rich_tradable']:,}.",
         f"- Window: {tp['window']['first_ts']} .. {tp['window']['last_ts']}.",
         f"- price_moves flagged: {tp['price_moves']['total']:,}, of which ≥$0.10: "
         f"{tp['price_moves']['ge_0.10']:,}; news lookup NO_NEWS_FOUND: {tp['price_moves']['no_news_found']:,}.",
         "- **Finding:** most stored 'jumps' ride placeholder quotes (0/1, 0.01/1). "
         "Tradable filtering (0<bid≤ask<1, spread≤$0.20) is mandatory before any "
         "jump/news attribution — see Category table `tickers_with_ge_0.10_step`.",
         "",
         _md_table(["Category", "Rich tickers", "Median tradable share", "Median vol $/√h",
                    "Median lag-1 autocorr(Δmid)", "Tickers w/ ≥$0.10 step"],
                   [[k, v["tickers"], v["median_tradable_share"], v["median_vol_per_sqrt_h"],
                     v["median_autocorr"], v["tickers_with_ge_0.10_step"]]
                    for k, v in tp["by_category"].items()]),
         "",
         "### Convergence by seconds-to-close (tradable ticks only)",
         _md_table(["Bucket (s to close)", "n", "Mean |mid−0.5|", "Mean |Δtick|"],
                   [[c["bucket_s_to_close"], c["n"], c["mean_abs_mid_minus_0.5"], c["mean_abs_step"]]
                    for c in tp["convergence"]]),
         "",
         "### Highest realized volatility (tradable, ≥5 ticks)",
         _md_table(["Ticker", "Cat", "Vol $/√h", "n trad", "Span s", "Net move", "Max step", "Autocorr"],
                   [[t["ticker"], t["category"], t["vol_per_sqrt_h"], t["n_tradable"], t["span_s"],
                     t["net_move"], t["max_abs_step"], t["autocorr_lag1_dmid"]]
                    for t in tp["top_volatility"]]),
         "",
         "## 2. Weather forecast revisions → price",
         f"- weather_events={w['n_events']}, weather_actuals={w['n_actuals']}, "
         f"Weather markets in DB={w['weather_markets_in_db']}.",
         f"- **Verdict:** {w['verdict']}",
         _md_table(["Ticker", "Sources", "Revisions", "β/°F 15m", "n", "corr", "β/°F 1h", "n", "corr"],
                   [[s["ticker"], ",".join(s["sources"]), s["n_revisions"],
                     s.get("beta_per_unit_for_900s"), s.get("n_900s"), s.get("corr_900s"),
                     s.get("beta_per_unit_for_3600s"), s.get("n_3600s"), s.get("corr_3600s")]
                    for s in w["studies"]]),
         "- Attention (spec): weather is a first-class strategy family in the brief, "
         "but canonical ingestion today stores only the SEED generator. "
         "Live NWS forecast revisions + station actuals from the Actions runner "
         "are the blocking build (flagged in LIMITATIONS).",
         "",
         "## 3. Validation-gate ablation (rule: BET iff ≥8/10 incl. hard gates)",
         f"- Signals: {abl['signals_total']}. Funnel (gates passed → signals): "
         + ", ".join(f"{k}/10:{v}" for k, v in sorted(abl["funnel_passed_count"].items(), key=lambda kv: int(kv[0]))),
         f"- Always-hard violations among BETs (PROVENANCE/RISK_LIMITS/below-8-of-10): "
         f"**{len(abl['always_hard_violations'])}**"
         + (str(abl["always_hard_violations"][:5]) if abl["always_hard_violations"] else " ✓ none"),
         f"- Post-incident slate-hard AGREEMENT flags (legal when placed Dec-26, hard today): "
         f"{len(abl['post_hoc_slate_agreement_flags'])} signals — the fix that trade #1 (disagreement 0.52) motivated; "
         "kept as audit history, not counted as live violations.",
         f"- Gate failure counts: {abl['gate_failure_counts']}",
         f"- Sole-blocker near misses (would pass 8/10 if that one gate passed): {abl['sole_blocker_near_misses']}",
         _md_table(["Strategy", "Signals", "BETs", "Passed-count hist"],
                   [[k, v["n"], v["bets"], v["passed_hist"]] for k, v in abl["per_strategy"].items()]),
         f"- {abl['interpretation']}",
         "",
         "## 4. Standardized 1-unit confidence staking — signal audit (MARK, unsettled)",
         f"- 1 unit = ${stk['unit_usd']:.2f} (1% of $1,000 bankroll). BET signals: {stk['n_bet_signals']}. "
         f"**Settlements in DB: {stk['settlements_in_db']}** — {stk['disclaimer']}",
         _md_table(["Signal", "Ticker", "Units", "Entry $", "Last tradable mid", "Mark PnL $ (unsettled)", "Placed?"],
                   [[r["signal_id"], r["ticker"], r["tier_units"], r["entry_price"], r["mark_last_mid"],
                     r["mark_pnl_usd_unsettled"], r["placed_trade_id"] or "—"] for r in stk["rows"]]),
         "",
         "## 5. Best / worst trades & event types (SETTLED+exited only rank)",
         f"- Trades total {rank['trades_total']}, with realized PnL {rank['realized_n']}.",
         _md_table(["#", "Ticker", "Cat", "Contracts", "Entry $", "Status", "Outcome", "PnL $"],
                   [[t["id"], t["ticker"], t["category"], t["contracts"], t["price_usd"],
                     t["status"], t["outcome"] or "—", t["pnl_usd"]] for t in rank["ranked_realized"]]),
         _md_table(["Event type", "Trades", "Realized n", "PnL $", "Reliable (n≥5)?"],
                   [[k, v["trades"], v["realized"], v["pnl"], v["reliable_n_ge_5"]]
                    for k, v in sorted(rank["by_category"].items(), key=lambda kv: -kv[1]["pnl"])]),
         "",
         "## 6. Daily slate 2026-12-28 → 2026-12-30 (price USD + seconds-to-close at ingest)",
         f"- Markets in window: {slate['n_markets']} (full-game '…wins': {slate['n_full_game']}, "
         f"tradable-quote full-game: {slate['n_full_game_tradable']}, prop-like: {slate['n_prop_like']}). "
         f"By category: {slate['by_category']}.",
         f"- player_game_stats rows: **{slate['player_game_stats_rows']}** → {slate['note_9of10']}",
         "",
         "Tradable full-game markets (first 60):",
         _md_table(["Ticker", "Title", "Bid $", "Ask $", "Mid $", "Spread $", "s-to-close @ingest", "Close (UTC)"],
                   [[r["ticker"], r["title"], r["yes_bid"], r["yes_ask"], r["yes_mid"], r["spread_usd"],
                     r["seconds_to_close_at_ingest"], r["close_time"]]
                    for r in slate["full_game_tradable"][:60]]),
         "",
         "Placeholder-quote full-game sample (excluded from tradable stats — 0/1 quotes):",
         _md_table(["Ticker", "Title", "Bid $", "Ask $", "Close (UTC)"],
                   [[r["ticker"], r["title"], r["yes_bid"], r["yes_ask"], r["close_time"]]
                    for r in slate["full_game_placeholder_sample"]]),
         "",
         "Prop-like sample (first 15; full prop economics need game logs — see §7 Q6):",
         _md_table(["Ticker", "Title", "Bid $", "Ask $", "s-to-close @ingest"],
                   [[r["ticker"], r["title"], r["yes_bid"], r["yes_ask"], r["seconds_to_close_at_ingest"]]
                    for r in slate["props_sample"][:15]]),
         "",
         "### LIVE-SNAPSHOT (public Kalshi demo GET, approx 2026-12-28T06:33Z — no orders)",
         _md_table(["Ticker", "Title", "Yes bid $", "Yes ask $", "Last $", "Close (UTC)", "s-to-close @fetch"],
                   [[m["ticker"], m["title"], m["yes_bid_dollars"], m["yes_ask_dollars"],
                     m["last_price_dollars"], m["close_time"],
                     round((parse_iso(m["close_time"]) - parse_iso(live["retrieved_at_utc_approx"])).total_seconds())]
                    for m in live["markets"]]) if live else "_(snapshot file missing)_",
         "",
         "## 7. Open questions (ranked by expected performance gain)",
         ]
    for i, q in enumerate(p["open_questions"], 1):
        L += [f"{i}. **{q['q']}**", f"   - Test: {q['test']}"]
    L += ["",
          "## 8. Category backfill plan (stored category vs current categorizer)",
          f"- Rows to update: {p['category_backfill_plan']['rows_to_update']}. "
          f"By series→target: {p['category_backfill_plan']['by_series']}",
          "- Evidence titles are stored in the session artifacts JSON; every mapping "
          "was title-verified in DB before coding (see config.py fourth-wave comment).",
          "",
          "_Method note: this session changed no gate thresholds, no staking tiers, "
          "and placed no orders. Ablation/counterfactuals are diagnostics for a "
          "future pre-registered strategy version._"]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data/savehumanity.db"))
    ap.add_argument("--out", default=str(ROOT / "reports/SESSION_2026-12-28__shff24f1a9__TIME_PRICE_GATES_SLATE.md"))
    ap.add_argument("--backfill-categories", action="store_true")
    args = ap.parse_args(argv)
    sys.path.insert(0, str(ROOT))

    audit = None
    if args.backfill_categories:
        from savehumanity.config import Config
        before = hashlib.sha256(Path(args.db).read_bytes()).hexdigest()
        conn = sqlite3.connect(args.db)
        try:
            audit = apply_category_backfill(conn, Config())
        finally:
            conn.close()
        audit["db_sha256_before"] = before
        audit["db_sha256_after"] = hashlib.sha256(Path(args.db).read_bytes()).hexdigest()
        audit["by_series"] = {f"{a}|{b}->{c}": n for (a, b, c), n in audit["by_series"].items()}
        apath = ROOT / "sh_ff24f1a9_ff24f1a9/category_backfill_audit__shff24f1a9.json"
        apath.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
        print(f"backfill audit -> {apath}: updated={audit['updated']} remaining_other={audit['remaining_other']}")

    payload = full_payload(args.db)
    live_path = Path(__file__).with_name("live_snapshot_2026-12-28__shff24f1a9.json")
    live = json.loads(live_path.read_text()) if live_path.exists() else None
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(payload, live))
    art = Path(__file__).with_name("artifacts__shff24f1a9.json")
    art.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
    print(f"report -> {out}")
    print(f"artifacts -> {art} (payload keys: {sorted(payload)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
