"""Deep, read-only analysis over the canonical SQLite store.

Session arena/3907b619 (2026-12-26). Everything here only READS the database
(opened ``mode=ro``) and returns plain dicts plus a rendered markdown report:

1. Gate ablation — which gates block, which block positive-EV signals, the
   near-miss cohort (one gate short / hard-gate-only failures), and reason
   attribution traps (RISK_LIMITS failing because the 1-unit ladder planned
   0 units on negative-EV signals; LIQUIDITY failing on float-rounded spreads).
2. Rankings — settled trades per event type / strategy with Wilson 95%
   intervals on win rate, plus signal-level EV rankings (usable before any
   trade settles). Small-n rows are flagged, never silently trusted.
3. Calibration — predicted-vs-realised bins, log-loss/Brier once outcomes
   exist; honestly reports "insufficient data" while settled n is tiny.
4. Time x price — from price_ticks: per-action buckets by seconds-to-close
   (mean |mid change|, >=$0.10 jump rate, mean spread), and convergence of
   signaled tickers' mids toward model probability (first vs last tick).
5. Category coverage — stored category vs what categorize_series() would
   assign today (quantifies the "Other" backlog a mapping fix resolves).
6. Data-driven open questions — each with the exact test that answers it.

CLI:  python -m savehumanity.deep_analysis [--db PATH] [--md-out PATH]
        [--json-out PATH]
Defaults write reports/SESSION_2026-12-26__sh3907b619__DEEP_ANALYSIS.md and
data/deep_analysis__sh3907b619__payload.json under the repo root.
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
import time
from pathlib import Path

from .config import Config, categorize_series
from .db import is_synthetic_row  # issue #108 guard: SYN/SEED never feeds P&L
from .db import rows as _rows  # reused SQL->dict helper (read-only use)

ROOT = Path(__file__).resolve().parent.parent
SESSION_TAG = "sh3907b619"

#: Seconds-to-close buckets for the time-price study (label, max_seconds).
TIME_BUCKETS: tuple[tuple[str, float], ...] = (
    ("<1h", 3600.0),
    ("1h-6h", 21600.0),
    ("6h-24h", 86400.0),
    ("1d-7d", 604800.0),
    (">7d", math.inf),
)


def connect_ro(db_path: str | Path) -> sqlite3.Connection:
    """Open the store strictly read-only: analysis can never mutate evidence."""
    uri = f"file:{Path(db_path).as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def wilson_interval(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion (robust at small n)."""
    if n <= 0:
        return (0.0, 1.0)
    p = wins / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = (z / den) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, centre - half), min(1.0, centre + half))


def _bucket_label(seconds_to_close: float | None) -> str:
    if seconds_to_close is None:
        return "unknown"
    for label, hi in TIME_BUCKETS:
        if seconds_to_close < hi:
            return label
    return ">7d"


# ---------------------------------------------------------------------------
# 1. Gate ablation
# ---------------------------------------------------------------------------
def gate_profile(conn) -> dict:
    """Per-gate failure counts, positive-EV failure share, attribution notes."""
    per_gate: dict[str, dict] = {}
    signal_passes: dict[int, int] = {}
    signal_failed: dict[int, list[str]] = {}
    signal_ev: dict[int, float | None] = {}
    signal_strategy: dict[int, str] = {}
    for s in _rows(conn, "SELECT id, strategy_id, ev_per_contract FROM signals"):
        signal_ev[s["id"]] = s["ev_per_contract"]
        signal_strategy[s["id"]] = s["strategy_id"] or "?"
    for g in _rows(conn, "SELECT signal_id, gate_name, passed, value FROM validation_gates"):
        sid, name = g["signal_id"], g["gate_name"]
        bucket = per_gate.setdefault(name, {"gate": name, "evaluated": 0, "failed": 0,
                                            "failed_positive_ev": 0, "failed_zero_units": 0,
                                            "failed_float_threshold": 0})
        bucket["evaluated"] += 1
        if g["passed"]:
            signal_passes[sid] = signal_passes.get(sid, 0) + 1
        else:
            bucket["failed"] += 1
            signal_failed.setdefault(sid, []).append(name)
            ev = signal_ev.get(sid)
            if ev is not None and ev > 0:
                bucket["failed_positive_ev"] += 1
            value = g["value"] or ""
            # RISK_LIMITS value format: "units=0.0 used_today=... dup=... "
            if name == "RISK_LIMITS" and value.startswith("units=0"):
                bucket["failed_zero_units"] += 1
            # LIQUIDITY float artifact: true 6c spread stored as 0.06000000000000005
            if name == "LIQUIDITY" and "0.06000000000000005" in value:
                bucket["failed_float_threshold"] += 1
    total_signals = len(signal_ev)
    gates = sorted(per_gate.values(), key=lambda b: -b["failed"])
    for b in gates:
        b["fail_rate"] = round(b["failed"] / b["evaluated"], 4) if b["evaluated"] else 0.0
    # Near-miss cohort: REJECTs that passed >=7 gates (i.e. within one gate of
    # the 8/10 bar at the 75% rule) — tomorrow's strategy-research cohort.
    near_miss = []
    for s in _rows(conn, "SELECT id, ticker, strategy_id, decision, ev_per_contract, "
                         "price_usd FROM signals ORDER BY id"):
        passes = signal_passes.get(s["id"], 0)
        if s["decision"] == "REJECT" and passes >= 7:
            near_miss.append({
                "signal_id": s["id"], "ticker": s["ticker"],
                "strategy_id": s["strategy_id"], "passes": passes,
                "failed_gates": sorted(signal_failed.get(s["id"], [])),
                "ev_per_contract": s["ev_per_contract"], "price_usd": s["price_usd"],
            })
    rl = per_gate.get("RISK_LIMITS", {})
    return {
        "total_signals": total_signals,
        "gates": gates,
        "near_miss_count": len(near_miss),
        "near_miss": near_miss,
        "attribution_notes": [
            f"RISK_LIMITS failed {rl.get('failed', 0)} time(s), of which "
            f"{rl.get('failed_zero_units', 0)} had units=0 planned (the 1-unit "
            "ladder prices no stake when EV is below its first tier, and the "
            "gate requires units_planned > 0). "
            f"{rl.get('failed_positive_ev', 0)} of those still showed positive raw "
            "EV (sub-tier EVs, mostly repeated seed rows). The same root cause "
            "therefore often fails both EDGE_EV and the hard RISK_LIMITS gate: "
            "correct REJECT, double-counted reason. Any semantics change needs "
            "a new pre-registration (see Questions).",
            "LIQUIDITY 'float threshold' failures are cent spreads computed as "
            "ask-bid floats (0.06000000000000005 > 0.06). Fixed 2026-12-26 with a "
            "1e-9 epsilon in validation.evaluate_gates/evaluate_market_gates; "
            "historical rows keep the old verdicts as audit evidence.",
        ],
    }


# ---------------------------------------------------------------------------
# 2. Rankings (settled trades with CIs + signal-level EV)
# ---------------------------------------------------------------------------
def _ranked_buckets(conn, key_sql: str) -> list[dict]:
    agg: dict[str, dict] = {}
    for t in _rows(conn, f"SELECT {key_sql} AS k, status, outcome, pnl_usd, "
                         "contracts, price_usd, source, ticker FROM trades"):
        b = agg.setdefault(t["k"] or "Other", {"key": t["k"] or "Other", "n": 0,
                                                "settled": 0, "wins": 0, "pnl": 0.0,
                                                "cost": 0.0})
        b["n"] += 1
        # Resolved = realized PnL on the row: an expiry settlement from a
        # verified final OR a pre-registered exit rule. Filtering status
        # =='settled' alone hid every exit-closed position from rankings.
        if t["pnl_usd"] is not None and not is_synthetic_row(t):
            b["settled"] += 1
            b["pnl"] += t["pnl_usd"] or 0.0
            b["cost"] += (t["contracts"] or 0) * (t["price_usd"] or 0)
            if t["outcome"] == "win" or (t["outcome"] is None and (t["pnl_usd"] or 0) > 0):
                b["wins"] += 1
    out = []
    for b in agg.values():
        lo, hi = wilson_interval(b["wins"], b["settled"])
        out.append({**b,
                    "win_rate": round(b["wins"] / b["settled"], 4) if b["settled"] else None,
                    "win_rate_ci95": [round(lo, 4), round(hi, 4)],
                    "roi_pct": round(b["pnl"] / b["cost"] * 100, 2) if b["cost"] else None,
                    "reliable": "yes" if b["settled"] >= 5 else "NO - small n, do not trust"})
    return sorted(out, key=lambda x: (x["roi_pct"] is None, -(x["roi_pct"] or 0.0)))


def signal_strategies(conn) -> list[dict]:
    out = []
    for s in _rows(conn, "SELECT strategy_id, COUNT(*) n, "
                         "SUM(decision='BET') bets, AVG(ev_per_contract) mean_ev, "
                         "AVG(model_prob) mean_model_p, AVG(price_usd) mean_price "
                         "FROM signals GROUP BY strategy_id ORDER BY mean_ev DESC"):
        out.append({"strategy_id": s["strategy_id"], "signals": s["n"],
                    "bets": int(s["bets"] or 0),
                    "bet_rate": round((s["bets"] or 0) / s["n"], 4) if s["n"] else 0.0,
                    "mean_ev_per_contract": round(s["mean_ev"], 4) if s["mean_ev"] is not None else None,
                    "mean_model_p": round(s["mean_model_p"], 4) if s["mean_model_p"] is not None else None,
                    "mean_price_usd": round(s["mean_price"], 4) if s["mean_price"] is not None else None})
    return out


# ---------------------------------------------------------------------------
# 3. Calibration
# ---------------------------------------------------------------------------
def calibration(conn) -> dict:
    """Predicted (side prob) vs realised win for RESOLVED trades joined to signals.

    Resolved covers expiry settlements *and* pre-registered exits (both realize
    PnL and therefore carry a win/loss label). An exit does not settle the
    underlying event, so this measures "did the position make money", which is
    what the staking ladder actually optimises.
    """
    pairs = []
    for t in _rows(conn, "SELECT s.model_prob, s.side, t.outcome, t.pnl_usd FROM trades t "
                         "JOIN signals s ON s.id = t.signal_id "
                         "WHERE t.pnl_usd IS NOT NULL AND t.pnl_usd <> 0 "
                         "AND s.model_prob IS NOT NULL "
                         "AND NOT (UPPER(COALESCE(t.source,'')) LIKE '%SEED%' "
                         "OR UPPER(COALESCE(t.source,'')) LIKE '%SYN%' "
                         "OR UPPER(COALESCE(t.ticker,'')) LIKE '%-SYN-%')"):
        won = t["outcome"] == "win" if t["outcome"] else (t["pnl_usd"] or 0) > 0
        pairs.append((t["model_prob"], 1 if won else 0))
    if not pairs:
        return {"n": 0, "status": "INSUFFICIENT_DATA",
                "note": "No settled trades with linked model probabilities yet; "
                        "bins/log-loss activate automatically once settlement "
                        "from verified finals produces outcomes."}
    eps = 1e-12
    ll = -statistics.fmean(math.log(min(max(p, eps), 1 - eps)) if y else
                           math.log(min(max(1 - p, eps), 1 - eps)) for p, y in pairs)
    brier = statistics.fmean((p - y) ** 2 for p, y in pairs)
    bins = []
    for i in range(10):
        lo, hi = i / 10, (i + 1) / 10
        cell = [(p, y) for p, y in pairs if lo <= p < hi or (i == 9 and p == 1.0)]
        bins.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(cell),
                     "mean_predicted": round(statistics.fmean(p for p, _ in cell), 4) if cell else None,
                     "realised_rate": round(statistics.fmean(y for _, y in cell), 4) if cell else None})
    return {"n": len(pairs), "status": "OK", "log_loss": round(ll, 4),
            "brier": round(brier, 4), "bins": bins,
            "mean_predicted": round(statistics.fmean(p for p, _ in pairs), 4),
            "mean_realised": round(statistics.fmean(y for _, y in pairs), 4)}


# ---------------------------------------------------------------------------
# 4. Time x price
# ---------------------------------------------------------------------------
def time_price(conn) -> dict:
    """One streaming pass over price_ticks grouped by ticker/time.

    For consecutive ticks of the same ticker: |delta mid| and >=$0.10 jump
    flag, bucketed by the later tick's seconds_to_close. Also convergence:
    for each signaled ticker, |mid - model_p_side| at first vs last tick.
    """
    buckets = {label: {"label": label, "pairs": 0, "abs_delta_sum": 0.0,
                       "jumps_ge_10c": 0, "spread_sum": 0.0, "spread_n": 0}
               for label, _ in TIME_BUCKETS}
    buckets["unknown"] = {"label": "unknown", "pairs": 0, "abs_delta_sum": 0.0,
                          "jumps_ge_10c": 0, "spread_sum": 0.0, "spread_n": 0}
    n_ticks = 0
    prev_ticker, prev_mid = None, None
    first_mid: dict[str, float] = {}
    last_mid: dict[str, float] = {}
    tickers_seen: set[str] = set()
    cur = conn.execute("SELECT ticker, yes_mid, yes_bid, yes_ask, seconds_to_close "
                       "FROM price_ticks ORDER BY ticker, ts")
    unquoted_ticks = 0
    for ticker, mid, bid, ask, stc in cur:
        n_ticks += 1
        tickers_seen.add(ticker)
        # A 0.00 / 1.00 "mid" is the absence of a two-sided quote (empty book),
        # not a price level. Counting it produced fake -100% "moves" and
        # inflated |Δmid|, jump rates and spreads (401,778 of 573,413 ticks in
        # the 2026-12-26 snapshot were empty-book zeros).
        quoted = mid is not None and 0.0 < mid < 1.0
        if not quoted:
            unquoted_ticks += 1
            prev_ticker, prev_mid = ticker, None
            continue
        first_mid.setdefault(ticker, mid)
        last_mid[ticker] = mid
        if bid is not None and ask is not None and 0.0 < float(bid) <= float(ask) < 1.0:
            b = buckets[_bucket_label(stc)]
            b["spread_sum"] += abs(ask - bid)
            b["spread_n"] += 1
        if ticker == prev_ticker and mid is not None and prev_mid is not None:
            b = buckets[_bucket_label(stc)]
            delta = abs(mid - prev_mid)
            b["pairs"] += 1
            b["abs_delta_sum"] += delta
            if delta >= 0.10:
                b["jumps_ge_10c"] += 1
        prev_ticker, prev_mid = ticker, mid
    bucket_rows = []
    for label, _ in TIME_BUCKETS + (("unknown", 0.0),):
        b = buckets[label]
        bucket_rows.append({
            "bucket": label, "pairs": b["pairs"],
            "mean_abs_delta_usd": round(b["abs_delta_sum"] / b["pairs"], 4) if b["pairs"] else None,
            "jump_rate_ge_10c": round(b["jumps_ge_10c"] / b["pairs"], 4) if b["pairs"] else None,
            "jumps": b["jumps_ge_10c"],
            "mean_spread_usd": round(b["spread_sum"] / b["spread_n"], 4) if b["spread_n"] else None,
        })
    # Convergence for signaled tickers (side-adjusted target probability).
    convergence = []
    for s in _rows(conn, "SELECT DISTINCT ticker, side, model_prob FROM signals "
                         "WHERE model_prob IS NOT NULL"):
        t = s["ticker"]
        if t not in first_mid:
            continue
        p_yes = s["model_prob"] if (s["side"] or "yes") == "yes" else 1 - s["model_prob"]
        convergence.append({
            "ticker": t, "model_p_yes": round(p_yes, 4),
            "abs_gap_first": round(abs(first_mid[t] - p_yes), 4),
            "abs_gap_last": round(abs(last_mid[t] - p_yes), 4),
        })
    conv_summary = None
    if convergence:
        conv_summary = {
            "n_tickers": len(convergence),
            "mean_abs_gap_first": round(statistics.fmean(c["abs_gap_first"] for c in convergence), 4),
            "mean_abs_gap_last": round(statistics.fmean(c["abs_gap_last"] for c in convergence), 4),
        }
    return {"ticks": n_ticks, "tickers": len(tickers_seen),
            "quoted_ticks": n_ticks - unquoted_ticks, "unquoted_ticks": unquoted_ticks,
            "unquoted_pct": round(unquoted_ticks / n_ticks * 100, 2) if n_ticks else None,
            "buckets": bucket_rows,
            "convergence_summary": conv_summary, "convergence": convergence[:50]}


# ---------------------------------------------------------------------------
# 5. Category coverage
# ---------------------------------------------------------------------------
def category_coverage(conn, cfg: Config) -> dict:
    stored: dict[str, int] = {}
    remapped: dict[str, int] = {}
    remaining_other: dict[str, int] = {}
    for m in _rows(conn, "SELECT ticker, series_ticker, category FROM markets "
                         "WHERE source='kalshi_demo'"):
        stored[m["category"] or "Other"] = stored.get(m["category"] or "Other", 0) + 1
        new = categorize_series(m["series_ticker"] or m["ticker"], cfg)
        remapped[new] = remapped.get(new, 0) + 1
        if new == "Other":
            key = (m["series_ticker"] or m["ticker"] or "?").split("-")[0]
            remaining_other[key] = remaining_other.get(key, 0) + 1
    total = sum(stored.values())
    return {
        "total_demo_markets": total,
        "stored_other": stored.get("Other", 0),
        "stored_other_pct": round(stored.get("Other", 0) / total * 100, 2) if total else 0.0,
        "remapped_other": remapped.get("Other", 0),
        "remapped_other_pct": round(remapped.get("Other", 0) / total * 100, 2) if total else 0.0,
        "stored_categories": dict(sorted(stored.items(), key=lambda kv: -kv[1])),
        "remapped_categories": dict(sorted(remapped.items(), key=lambda kv: -kv[1])),
        "remaining_other_prefixes_top": [
            {"series_prefix": k, "markets": v}
            for k, v in sorted(remaining_other.items(), key=lambda kv: -kv[1])[:25]],
        "note": "Stored rows self-heal on the next ingest (upsert refreshes "
                "category); no historical rewrite is performed by this analysis.",
    }


# ---------------------------------------------------------------------------
# 6. Data-driven questions
# ---------------------------------------------------------------------------
def open_questions(payload: dict) -> list[dict]:
    qs: list[dict] = []
    gates = {g["gate"]: g for g in payload["gate_profile"]["gates"]}
    def add(q, how):
        qs.append({"question": q, "how_to_test": how})
    rl = gates.get("RISK_LIMITS", {})
    if rl.get("failed_zero_units"):
        add(f"RISK_LIMITS failed {rl['failed_zero_units']} time(s) solely because the 1-unit ladder planned 0 units "
            "(EV below the first priced tier). Should a 0-unit plan pass RISK_LIMITS (no risk taken) while EDGE_EV still rejects, "
            "changing pass fractions without changing any decision?",
            "Pre-register a -v3 semantics change, replay the stored signals through both semantics, and compare "
            "decision-by-decision: outcomes must be identical on BET/REJECT, only reason attribution may differ. "
            "Requires owner/agents sign-off - never edit a frozen spec in place.")
    liq = gates.get("LIQUIDITY", {})
    if liq.get("failed_float_threshold"):
        add(f"LIQUIDITY failed {liq['failed_float_threshold']} time(s) on the 0.06000000000000005 float artifact "
            "(fixed 2026-12-26, 1e-9 epsilon). Did any live-mode signal lose a BET to this? Re-score stored "
            "signal contexts at the corrected threshold and diff decisions; expect moves only on seed rows "
            "(PROVENANCE still blocks those) - confirm, then close.",
            "Offline replay of validation_gates value strings is lossy; definitive check is the per-signal "
            "stored spread in gate value text plus decision_reason timestamps around the fix deploy.")
    settled = payload["calibration"].get("n", 0)
    add(f"Calibration has n={settled} resolved outcomes (expiry settlement + pre-registered exits). Once n>=30 "
        "per strategy, which estimator (A, B, blend, market) has the lowest log-loss - and does the "
        "market-anchored prior still earn its weight?",
        "calibration() bins + per-strategy log-loss on newly resolved trades only (never re-fit on betted data). "
        "Promote blend-weight changes only on held-out games.")
    add("Exit ladder vs hold-to-expiry: does realizing on the pre-registered exit rules beat running every "
        "position to its verified final?",
        "Replay each exit-closed trade's entry against its final settlement value (settlement._side_won on the "
        "verified final). The counterfactual needs no new data, only the finals feed; report the delta in PnL "
        "per exit rule so a rule can be dropped only on measured evidence.")
    add("Does estimator disagreement predict calibration error (the headline-confidence hypothesis)?",
        "Regress |model_p - outcome| on simulations.disagreement over settled games; if |r| is weak, re-weight "
        "the 1-unit staking ladder tiers instead of the gate limit.")
    add("Near-miss cohort: do 7/10 positive-EV rejects (one soft gate short) win at their model rate? "
        f"Current cohort size: {payload['gate_profile']['near_miss_count']}.",
        "Settle the cohort counterfactually from verified finals (no orders placed); compare realised win rate "
        "and EV vs the BET cohort. A cohort that wins at model rate indicts the blocking gate, not the model.")
    tp = payload["time_price"]
    add("Do >=$0.10 jumps cluster near close (seconds_to_close->0) or around news/revision timestamps?",
        "jump_rate_ge_10c by TIME_BUCKETS above + join price_moves news_status: persistent news-backed jumps "
        "vs reverting noise jumps separate tradable drift (SH-STRAT-004 pattern) from illiquidity spikes.")
    add("Has the categorical 'Other' backlog cleared after the 2026-12-26 mapping extension on the next live "
        f"ingest (stored Other was {payload['category_coverage']['stored_other_pct']}% of demo markets)?",
        "Re-run category_coverage() after one live cycle: stored_other_pct should converge to remapped_other_pct; "
        "any gap = series prefixes still unmapped - extend config from title evidence only.")
    open_n = payload["trades_overview"].get("open") if "trades_overview" in payload else None
    add("Open demo positions: does settlement fire from verified official finals for market-slate tickers that "
        "have no verified games row, or is a Kalshi resolution poll (market_resolutions) needed?",
        "Trace each open ticker: games linkage -> settlement.settle_ready_trades inputs. Log the exact missing "
        "link per ticker in LIMITATIONS; unresolved positions block every calibration claim above.")
    add("Sub-5c entries: is a minimum executable-price floor needed? A 1-cent move at a $0.02 ask is a 50% PnL "
        "swing and these quotes are usually stale or one-sided.",
        "Bucket resolved trades by entry price (<$0.05, $0.05-0.20, $0.20-0.50, >$0.50) and compare ROI and "
        "realised slippage. If the cheap bucket is negative on n>=10, add the floor as a NEW frozen v3 gate "
        "value - never edit the live threshold.")
    return qs


def build_payload(db_path: str | Path, cfg: Config | None = None) -> dict:
    cfg = cfg or Config.from_env()
    conn = connect_ro(db_path)
    try:
        payload = {
            "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "session": "arena/3907b619-savehumanity",
            "db_path": Path(db_path).as_posix(),
            "gate_profile": gate_profile(conn),
            "event_type_ranking_settled": _ranked_buckets(conn, "category"),
            "strategy_ranking_settled": _ranked_buckets(conn, "strategy_id"),
            "signal_strategies": signal_strategies(conn),
            "calibration": calibration(conn),
            "time_price": time_price(conn),
            "category_coverage": category_coverage(conn, cfg),
        }
    finally:
        conn.close()
    payload["open_questions"] = open_questions(payload)
    return payload


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def _md_table(headers, data_rows) -> str:
    if not data_rows:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in data_rows]
    return "\n".join(out) + "\n"


def render_markdown(payload: dict) -> str:
    gp, cov, tp, cal = (payload["gate_profile"], payload["category_coverage"],
                        payload["time_price"], payload["calibration"])
    L = [f"# DEEP ANALYSIS - gate ablation, rankings, calibration, time x price\n",
         f"_Generated {payload['generated_at_utc']} UTC by session "
         f"`{payload['session']}` (read-only over `{payload['db_path']}`). "
         "Kalshi DEMO only; no orders placed by this analysis._\n"]
    L.append("## Executive summary\n")
    settled_trades = sum(b["settled"] for b in payload["event_type_ranking_settled"])
    L.append(f"- Signals evaluated: **{gp['total_signals']}**; near-miss rejects (>=7/10 gates): "
             f"**{gp['near_miss_count']}**.\n")
    L.append(f"- Settled trades available for ROI/calibration: **{settled_trades}** "
             f"(calibration status: `{cal['status']}`). Rankings below label small-n rows explicitly.\n")
    L.append(f"- Demo markets categorised 'Other': **{cov['stored_other_pct']}% stored** -> "
             f"**{cov['remapped_other_pct']}%** under the extended prefix mapping.\n")
    L.append(f"- Price ticks analysed: **{tp['ticks']:,}** across {tp['tickers']:,} tickers.\n")
    conv = tp.get("convergence_summary")
    if conv:
        L.append(f"- Signaled-ticker convergence: mean |mid - model| {conv['mean_abs_gap_first']} "
                 f"(first tick) -> {conv['mean_abs_gap_last']} (last tick), n={conv['n_tickers']} tickers.\n")
    L.append("\n## 1. Gate ablation (every rejection has a reason - this makes them usable)\n")
    L.append(_md_table(
        ["Gate", "Evaluated", "Failed", "Fail %", "Failed on +EV signals", "Failed units=0", "Failed float-threshold"],
        [[g["gate"], g["evaluated"], g["failed"], round(g["fail_rate"] * 100, 1),
          g["failed_positive_ev"], g["failed_zero_units"], g["failed_float_threshold"]]
         for g in gp["gates"]]))
    for note in gp["attribution_notes"]:
        L.append(f"- {note}\n")
    L.append("\n### Near-miss cohort (REJECT with >=7/10 gates - research cohort, not trades)\n")
    L.append(_md_table(["Signal", "Ticker", "Strategy", "Passes", "EV/ctr $", "Price $", "Failed gates"],
                       [[n["signal_id"], n["ticker"], n["strategy_id"], f"{n['passes']}/10",
                         n["ev_per_contract"], n["price_usd"], ", ".join(n["failed_gates"]) or "none"]
                        for n in gp["near_miss"][:60]]) if gp["near_miss"] else "No near-miss signals.\n")
    L.append("\n## 2. Rankings\n")
    L.append("### Best/worst event types by settled-trade ROI (Wilson 95% CI on win rate)\n")
    L.append(_md_table(["Event type", "Trades", "Settled", "Wins", "Win rate", "Win-rate 95% CI",
                        "PnL $", "ROI %", "Reliable?"],
                       [[b["key"], b["n"], b["settled"], b["wins"],
                         b["win_rate"] if b["win_rate"] is not None else "n/a",
                         f"{b['win_rate_ci95'][0]:.3f}-{b['win_rate_ci95'][1]:.3f}",
                         round(b["pnl"], 2),
                         b["roi_pct"] if b["roi_pct"] is not None else "n/a", b["reliable"]]
                        for b in payload["event_type_ranking_settled"]]))
    L.append("\n### Strategies by settled ROI\n")
    L.append(_md_table(["Strategy", "Trades", "Settled", "Win rate", "Win-rate 95% CI", "PnL $", "ROI %", "Reliable?"],
                       [[b["key"], b["n"], b["settled"],
                         b["win_rate"] if b["win_rate"] is not None else "n/a",
                         f"{b['win_rate_ci95'][0]:.3f}-{b['win_rate_ci95'][1]:.3f}",
                         round(b["pnl"], 2),
                         b["roi_pct"] if b["roi_pct"] is not None else "n/a", b["reliable"]]
                        for b in payload["strategy_ranking_settled"]]))
    L.append("\n### Strategies by signal-level EV (pre-settlement signal quality - NOT performance)\n")
    L.append(_md_table(["Strategy", "Signals", "BETs", "BET rate", "Mean EV/ctr $", "Mean model p", "Mean price $"],
                       [[s["strategy_id"], s["signals"], s["bets"], s["bet_rate"],
                         s["mean_ev_per_contract"], s["mean_model_p"], s["mean_price_usd"]]
                        for s in payload["signal_strategies"]]))
    L.append("\n## 3. Calibration (predicted vs realised)\n")
    if cal["status"] == "OK":
        L.append(f"- n={cal['n']}, log-loss={cal['log_loss']}, Brier={cal['brier']}, "
                 f"mean predicted={cal['mean_predicted']} vs realised={cal['mean_realised']}.\n")
        L.append(_md_table(["Bin", "n", "Mean predicted", "Realised rate"],
                           [[b["bin"], b["n"], b["mean_predicted"], b["realised_rate"]] for b in cal["bins"]]))
    else:
        L.append(f"- **{cal['status']}**: {cal['note']}\n")
    L.append("\n## 4. Time x price (price as a function of seconds-to-close)\n")
    L.append(_md_table(["Seconds-to-close bucket", "Tick pairs", "Mean |delta mid| $",
                        "Jump rate >=$0.10", "Jumps", "Mean spread $"],
                       [[b["bucket"], b["pairs"], b["mean_abs_delta_usd"],
                         b["jump_rate_ge_10c"], b["jumps"], b["mean_spread_usd"]]
                        for b in tp["buckets"]]))
    if tp["convergence"]:
        L.append("\n### Signaled tickers: |mid - model p(yes)| first vs last tick (convergence check)\n")
        L.append(_md_table(["Ticker", "Model p(yes)", "|gap| first", "|gap| last"],
                           [[c["ticker"], c["model_p_yes"], c["abs_gap_first"], c["abs_gap_last"]]
                            for c in tp["convergence"]]))
    L.append("\n## 5. Category coverage (Kalshi demo universe)\n")
    L.append(f"- Stored: {cov['stored_other']} 'Other' of {cov['total_demo_markets']} "
             f"({cov['stored_other_pct']}%). Under the extended mapping: {cov['remapped_other']} "
             f"({cov['remapped_other_pct']}%). {cov['note']}\n")
    L.append(_md_table(["Category (remapped)", "Markets"],
                       [[k, v] for k, v in cov["remapped_categories"].items()]))
    if cov["remaining_other_prefixes_top"]:
        L.append("\nLargest prefixes still 'Other' (extend only from title evidence):\n")
        L.append(_md_table(["Series prefix", "Markets"],
                           [[r["series_prefix"], r["markets"]] for r in cov["remaining_other_prefixes_top"]]))
    L.append("\n## 6. Open questions - answering these most increases performance\n")
    for i, q in enumerate(payload["open_questions"], 1):
        L.append(f"{i}. **{q['question']}**\n   - How to test: {q['how_to_test']}\n")
    L.append("\n## Method & limits\n")
    L.append("- Read-only snapshot analysis; DB opened `mode=ro`, nothing was written back.\n"
             "- Gate rows are historical verdicts (pre-epsilon-fix rows stay as audit evidence).\n"
             "- Signal-level EV rankings measure model-vs-price disagreement at decision time, "
             "not realised performance; only settled rows support ROI claims.\n"
             "- Time-price buckets use consecutive recorded ticks per ticker; poll cadence "
             "(Actions */15 + live cycles) bounds temporal resolution - see LIMITATIONS.\n"
             "- Seed-mode signals repeat identically on every seed run, inflating repeated "
             "near-miss rows (synthetic tickers are labelled SEED in the tables).\n"
             "- Recorded ticks include unpriced strike rows (empty/zero books), concentrated "
             "in far seconds-to-close buckets: their spreads/jumps partly measure book "
             "emptiness, not tradable price action - filter bid>0 and ask<1 for execution studies.\n")
    return "".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read-only deep analysis (gate ablation, rankings, calibration, time x price).")
    ap.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    ap.add_argument("--md-out", default=str(ROOT / "reports" / f"SESSION_2026-12-26__{SESSION_TAG}__DEEP_ANALYSIS.md"))
    ap.add_argument("--json-out", default=str(ROOT / "data" / f"deep_analysis__{SESSION_TAG}__payload.json"))
    args = ap.parse_args(argv)
    payload = build_payload(args.db)
    Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.md_out).write_text(render_markdown(payload), encoding="utf-8")
    Path(args.json_out).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"md": args.md_out, "json": args.json_out,
                      "signals": payload["gate_profile"]["total_signals"],
                      "near_miss": payload["gate_profile"]["near_miss_count"],
                      "ticks": payload["time_price"]["ticks"],
                      "stored_other_pct": payload["category_coverage"]["stored_other_pct"],
                      "remapped_other_pct": payload["category_coverage"]["remapped_other_pct"]},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
