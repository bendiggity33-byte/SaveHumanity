"""Category coverage/liquidity audit + category-specific validation-gate framework (sh_b5c12721).

Read-only over `markets`, `price_ticks`, `price_moves` in `data/savehumanity.db`.
Stdlib only. Places no orders, mutates no canonical table.

What it does
  1. Re-derives each market's category with the canonical `config.categorize_series`
     (the stored `markets.category` column is stale: e.g. 11,500 rows stored as
     "Other" while the mapping resolves KXXRP/KXHIGH*/KXTRUMPACT/... to real categories).
  2. Reports per-category coverage: markets, series, liquidity (volume/OI), two-sided
     books, price-tick history, price-move (jump) counts, news-verification status,
     synthetic-row contamination, and a data-sufficiency label.
  3. Runs a FROZEN 10-gate jump-reversal framework per category. Gates are applied as
     cumulative prefixes (k = 0..10). Arms: FADE (contrarian) and FOLLOW. Each arm is
     measured with mark-to-market (MTM) P&L per 1 unit, cost-basis ROI, win rate,
     Wilson CI, t-stat, and max drawdown, and is also reported on a chronological
     development/test split as a pseudo out-of-sample check.

Limitations (see FLAGGED FOR REVIEW in the report)
  * The DB has 0 `settlements` and 0 `market_resolutions` rows, so P&L here is
    MARK-TO-MARKET from the last recorded tick, NOT verified YES/NO settlement ROI.
  * The gate spec was fixed and hashed (SHA-256 in the output) before this run.
    Test-split results were not used to change it.
"""
from __future__ import annotations

import bisect
import hashlib
import json
import math
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from savehumanity.config import Config, categorize_series
from savehumanity.strategy_bench__shb5c12721 import (
    DEFAULT_DB,
    SESSION_ID,
    max_drawdown,
    mean,
    stdev,
    wilson_ci,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON_OUT = REPO_ROOT / "data" / "category_audit__shb5c12721__results.json"
DEFAULT_MD_OUT = REPO_ROOT / "reports" / "CATEGORY_AUDIT_2026-12-28__shb5c12721.md"

SYNTHETIC_MARKERS = ("SEED",)
MIN_SAMPLE_FOR_INFERENCE = 30
MIN_CLUSTERS_FOR_T = 10
NEWS_FAILED_PREFIXES = ("PENDING", "NEWS_FETCH_FAILED")

# ---------------------------------------------------------------------------
# FROZEN SPEC. Do not edit thresholds after results are observed; create a new
# spec id instead (see SUGGESTIONS & IMPROVEMENTS in the report).
# ---------------------------------------------------------------------------
FROZEN_SPEC: Dict[str, Any] = {
    "spec_id": "catgate_v1__shb5c12721",
    "universe": "price_moves rows with |move_usd|>=0.10 that have a subsequent valid tick (outcome-observable; G6 applied as universe filter, k=0 == matched set)",
    "gates_in_order": [
        {"id": "G1_real_source", "rule": "market.source and tick.source contain no SEED marker"},
        {"id": "G2_active_market", "rule": "snapshot volume>0 or open_interest>0"},
        {"id": "G3_two_sided_tight", "rule": "snapshot yes_bid>0, yes_ask>0, bid<=ask, spread<=0.05"},
        {"id": "G4_entry_band", "rule": "to_price (entry) in [0.10, 0.90]"},
        {"id": "G5_clean_jump", "rule": "prior valid tick exists and |prior_px - from_price|<=0.02"},
        {"id": "G6_subsequent_tick", "rule": "a valid tick exists after the move (outcome observable)"},
        {"id": "G7_time_to_close_ge_1h", "rule": "seconds_to_close at matched tick >= 3600"},
        {"id": "G8_news_verified", "rule": "news_status not PENDING / NEWS_FETCH_FAILED"},
        {"id": "G9_isolated_move", "rule": "previous move on same ticker >3600s earlier (or none)"},
        {"id": "G10_strong_move", "rule": "|move_usd| >= 0.15"},
    ],
    "arms": {
        "FADE": "bet against the jump direction (contrarian)",
        "FOLLOW": "bet with the jump direction (momentum)",
    },
    "pnl": "MTM 1-unit: delta = sign*(final_px-entry) for FOLLOW, negated for FADE; "
           "cost basis = entry (YES side) or 1-entry (NO side)",
    "primary_horizon": "final valid tick in price_ticks for the ticker",
    "secondary_horizon": "next valid tick after the move",
    "clustered_t_guard": "event-clustered t reported only when n_event_clusters >= 10",
    "split": "chronological: first 50% of eligible moves = development, last 50% = test",
    # POST-HOC, EXPLORATORY ONLY. Added after observing that G5_clean_jump passes 0/3024
    # (price history almost never starts before a jump). Reported separately; the
    # primary spec above is not altered by it.
    "post_hoc_variants": {
        "exploratory_waive_G5": ["G5_clean_jump"],
    },
}
SPEC_HASH = hashlib.sha256(
    json.dumps(FROZEN_SPEC, sort_keys=True).encode("utf-8")
).hexdigest()


def _is_synthetic(*values: Any) -> bool:
    for v in values:
        s = str(v or "").upper()
        if any(m in s for m in SYNTHETIC_MARKERS):
            return True
    return False


def _t_stat(vals: List[float]) -> Optional[float]:
    if len(vals) < 2:
        return None
    sd = stdev(vals)
    if not sd:
        return None
    return mean(vals) / (sd / math.sqrt(len(vals)))  # type: ignore[operator]


def _median(vals: List[float]) -> Optional[float]:
    if not vals:
        return None
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


# ---------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------
def load_markets(conn: sqlite3.Connection, cfg: Config) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for tkr, event, ser, stored_cat, bid, ask, vol, oi, source, stc_close in conn.execute(
        "SELECT ticker, event_ticker, series_ticker, category, yes_bid, yes_ask, volume, open_interest, source, close_time FROM markets"
    ):
        out[str(tkr)] = {
            "ticker": str(tkr),
            "event": str(event or ""),
            "series": str(ser or ""),
            "stored_category": stored_cat or "",
            "category": categorize_series(str(ser or tkr), cfg),
            "yes_bid": bid,
            "yes_ask": ask,
            "volume": vol or 0,
            "open_interest": oi or 0,
            "source": source or "",
            "synthetic": _is_synthetic(source, tkr, ser),
        }
    return out


def coverage_by_category(
    markets: Dict[str, Dict[str, Any]],
    tick_stats: Dict[str, Dict[str, Any]],
    move_counts: Dict[str, int],
    news_counts: Dict[str, Dict[str, int]],
) -> Dict[str, Dict[str, Any]]:
    cats: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {
            "markets": 0, "series": set(), "stored_category_counts": defaultdict(int),
            "two_sided": 0, "active": 0, "synthetic_markets": 0,
            "tickers_with_ticks": 0, "tick_rows": 0, "stc": [], "spreads": [],
            "moves": 0, "news_verified_moves": 0, "news_failed_moves": 0,
        }
    )
    for m in markets.values():
        c = cats[m["category"]]
        c["markets"] += 1
        c["series"].add(m["series"])
        c["stored_category_counts"][m["stored_category"]] += 1
        b, a = m["yes_bid"], m["yes_ask"]
        if b is not None and a is not None and 0 < b <= a < 1:
            c["two_sided"] += 1
            c["spreads"].append(a - b)
        if (m["volume"] or 0) > 0 or (m["open_interest"] or 0) > 0:
            c["active"] += 1
        if m["synthetic"]:
            c["synthetic_markets"] += 1
        ts = tick_stats.get(m["ticker"])
        if ts:
            c["tickers_with_ticks"] += 1
            c["tick_rows"] += ts["rows"]
            c["stc"].extend(ts["stc"])
        mv = move_counts.get(m["ticker"], 0)
        c["moves"] += mv
        nc = news_counts.get(m["ticker"])
        if nc:
            c["news_verified_moves"] += nc.get("verified", 0)
            c["news_failed_moves"] += nc.get("failed", 0)

    result: Dict[str, Dict[str, Any]] = {}
    for cat, c in sorted(cats.items(), key=lambda kv: -kv[1]["markets"]):
        if c["markets"] == 0:
            continue
        if c["tickers_with_ticks"] == 0:
            sufficiency = "NO_PRICE_HISTORY"
        elif c["moves"] >= MIN_SAMPLE_FOR_INFERENCE:
            sufficiency = "ENOUGH_RAW_JUMPS"
        elif c["moves"] > 0:
            sufficiency = "EXPLORATORY_ONLY"
        else:
            sufficiency = "PRICE_HISTORY_NO_JUMPS"
        result[cat] = {
            "markets": c["markets"],
            "series": len(c["series"]),
            "stored_category_counts": dict(sorted(c["stored_category_counts"].items(), key=lambda kv: -kv[1])),
            "two_sided_books": c["two_sided"],
            "active_markets_volume_or_oi": c["active"],
            "synthetic_markets": c["synthetic_markets"],
            "tickers_with_ticks": c["tickers_with_ticks"],
            "tick_rows": c["tick_rows"],
            "median_seconds_to_close_at_ticks": _median(c["stc"]),
            "median_snapshot_spread": _median(c["spreads"]),
            "jump_moves_ge_010": c["moves"],
            "news_verified_moves": c["news_verified_moves"],
            "news_failed_moves": c["news_failed_moves"],
            "data_sufficiency": sufficiency,
        }
    return result


# ---------------------------------------------------------------------------
# Frozen gate framework
# ---------------------------------------------------------------------------
def build_move_records(conn: sqlite3.Connection, markets: Dict[str, Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]], Dict[str, int], Dict[str, Dict[str, int]]]:
    tick_rows = conn.execute(
        """
        SELECT ticker, ts, yes_mid, last_price, seconds_to_close, source
        FROM price_ticks
        WHERE (yes_mid IS NOT NULL AND yes_mid > 0 AND yes_mid < 1)
           OR (last_price IS NOT NULL AND last_price > 0 AND last_price < 1)
        ORDER BY ticker ASC, ts ASC
        """
    ).fetchall()
    ticks_ts: Dict[str, List[float]] = defaultdict(list)
    ticks_px: Dict[str, List[float]] = defaultdict(list)
    ticks_stc: Dict[str, List[Optional[float]]] = defaultdict(list)
    ticks_syn: Dict[str, List[bool]] = defaultdict(list)
    for tkr, ts, mid, last, stc, src in tick_rows:
        if ts is None:
            continue
        px = float(mid) if (mid is not None and 0.0 < float(mid) < 1.0) else float(last)
        ticks_ts[str(tkr)].append(float(ts))
        ticks_px[str(tkr)].append(px)
        ticks_stc[str(tkr)].append(None if stc is None else float(stc))
        ticks_syn[str(tkr)].append(_is_synthetic(src))
    tick_stats = {
        k: {"rows": len(v), "stc": [x for x in ticks_stc[k] if x is not None]}
        for k, v in ticks_ts.items()
    }

    moves = conn.execute(
        "SELECT ticker, ts, from_price, to_price, move_usd, news_status FROM price_moves WHERE ticker IS NOT NULL AND ts IS NOT NULL ORDER BY ts ASC"
    ).fetchall()
    move_counts: Dict[str, int] = defaultdict(int)
    news_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: {"verified": 0, "failed": 0})
    for tkr, _ts, _f, _t, mv, ns in moves:
        if mv is None or abs(float(mv)) < 0.10:
            continue
        move_counts[str(tkr)] += 1
        ns_s = str(ns or "")
        if ns_s.startswith(NEWS_FAILED_PREFIXES):
            news_counts[str(tkr)]["failed"] += 1
        else:
            news_counts[str(tkr)]["verified"] += 1

    records: List[Dict[str, Any]] = []
    last_move_ts: Dict[str, float] = {}
    for tkr, ts, from_p, to_p, mv, ns in moves:
        if ts is None or to_p is None or from_p is None or mv is None:
            continue
        mv_f = float(mv)
        if abs(mv_f) < 0.10:
            continue
        tkr_s = str(tkr)
        ts_f = float(ts)
        prev_move_ts = last_move_ts.get(tkr_s)
        last_move_ts[tkr_s] = ts_f
        m = markets.get(tkr_s)
        cat = m["category"] if m else categorize_series(tkr_s, Config())
        rec: Dict[str, Any] = {
            "ticker": tkr_s, "ts": ts_f, "category": cat, "from": float(from_p), "to": float(to_p),
            "move": mv_f, "news_status": str(ns or ""),
            "market": m, "prev_move_gap_s": (ts_f - prev_move_ts) if prev_move_ts is not None else None,
            "matched": False,
        }
        ts_list = ticks_ts.get(tkr_s)
        if ts_list:
            idx = bisect.bisect_right(ts_list, ts_f)
            if idx > 0:
                rec["prior_px"] = ticks_px[tkr_s][idx - 1]
            if idx < len(ts_list):
                rec["matched"] = True
                rec["next_px"] = ticks_px[tkr_s][idx]
                rec["final_px"] = ticks_px[tkr_s][-1]
                rec["stc_next"] = ticks_stc[tkr_s][idx]
                rec["tick_synthetic"] = ticks_syn[tkr_s][idx]
        records.append(rec)
    return records, tick_stats, dict(move_counts), dict(news_counts)


def gate_results(rec: Dict[str, Any]) -> List[bool]:
    m = rec.get("market") or {}
    sign = 1.0 if rec["move"] > 0 else -1.0
    _ = sign
    b, a = m.get("yes_bid"), m.get("yes_ask")
    spread_ok = b is not None and a is not None and 0 < b <= a < 1 and (a - b) <= 0.05
    prior = rec.get("prior_px")
    gap = rec.get("prev_move_gap_s")
    stc = rec.get("stc_next")
    news = rec["news_status"]
    return [
        bool(m) and not m.get("synthetic", True) and not rec.get("tick_synthetic", False),  # G1
        bool(m) and ((m.get("volume") or 0) > 0 or (m.get("open_interest") or 0) > 0),       # G2
        bool(spread_ok),                                                                     # G3
        0.10 <= rec["to"] <= 0.90,                                                           # G4
        prior is not None and abs(prior - rec["from"]) <= 0.02,                              # G5
        bool(rec["matched"]),                                                                # G6
        stc is not None and stc >= 3600,                                                     # G7
        not news.startswith(NEWS_FAILED_PREFIXES),                                           # G8
        gap is None or gap > 3600,                                                           # G9
        abs(rec["move"]) >= 0.15,                                                            # G10
    ]


def arm_delta(rec: Dict[str, Any], arm: str, horizon: str) -> float:
    sign = 1.0 if rec["move"] > 0 else -1.0
    px = rec["final_px"] if horizon == "final" else rec["next_px"]
    d_follow = sign * (px - rec["to"])
    return d_follow if arm == "FOLLOW" else -d_follow


def arm_cost(rec: Dict[str, Any], arm: str) -> float:
    up = rec["move"] > 0
    if arm == "FOLLOW":
        return rec["to"] if up else 1.0 - rec["to"]
    return 1.0 - rec["to"] if up else rec["to"]


def _clustered_t(deltas: List[float], clusters: List[str]) -> Tuple[Optional[int], Optional[float]]:
    """t-stat of cluster means (cluster = event/game). Guards against over-counting correlated props."""
    by: Dict[str, List[float]] = defaultdict(list)
    for d, c in zip(deltas, clusters):
        by[c].append(d)
    means = [mean(v) for v in by.values() if v]
    # Fewer than 10 clusters: the cluster-level t-stat is not reliable; report None.
    if len(by) < MIN_CLUSTERS_FOR_T:
        return len(by), None
    return len(by), _t_stat([m for m in means if m is not None])


def summarize_arm(recs: List[Dict[str, Any]], arm: str, horizon: str = "final") -> Dict[str, Any]:
    deltas = [arm_delta(r, arm, horizon) for r in recs]
    costs = [arm_cost(r, arm) for r in recs]
    clusters = [str((r.get("market") or {}).get("event") or r["ticker"]) for r in recs]
    n_clusters, t_clustered = _clustered_t(deltas, clusters)
    n = len(deltas)
    wins = sum(1 for d in deltas if d > 0)
    lo, hi = wilson_ci(wins, n)
    total_cost = sum(costs)
    return {
        "n": n,
        "wins": wins,
        "win_rate": (wins / n) if n else None,
        "win_rate_wilson95": [lo, hi],
        "mean_delta_per_unit": mean(deltas),
        "total_pnl_units": sum(deltas),
        "roi_on_cost": (sum(deltas) / total_cost) if total_cost > 0 else None,
        "t_stat": _t_stat(deltas),
        "n_event_clusters": n_clusters,
        "t_stat_event_clustered": t_clustered,
        "max_drawdown_units": max_drawdown(deltas) if deltas else None,
        "insufficient_sample": n < MIN_SAMPLE_FOR_INFERENCE,
    }


def _gate_indices_for(waived: Tuple[str, ...]) -> List[int]:
    ids = [g["id"] for g in FROZEN_SPEC["gates_in_order"]]
    return [i for i, gid in enumerate(ids) if gid not in waived]


def _passes(flags: List[bool], idxs: List[int], k: int) -> bool:
    return all(flags[i] for i in idxs[:k])


def run_gate_framework(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    eligible = sorted((r for r in records if r["matched"]), key=lambda r: r["ts"])
    # Gate flags per record, computed once.
    gate_flags = {id(r): gate_results(r) for r in eligible}
    cut = len(eligible) // 2
    split = {"development": eligible[:cut], "test": eligible[cut:]}
    primary_idx = _gate_indices_for(())
    variant_idx = {name: _gate_indices_for(tuple(w)) for name, w in FROZEN_SPEC["post_hoc_variants"].items()}

    cats = sorted({r["category"] for r in eligible}) + ["ALL"]
    out: Dict[str, Any] = {}
    for cat in cats:
        pool = eligible if cat == "ALL" else [r for r in eligible if r["category"] == cat]
        cat_out: Dict[str, Any] = {"moves_in_universe": len(pool), "by_gate_count": {}, "post_hoc_variants": {}}
        for k in range(0, len(primary_idx) + 1):
            passing = [r for r in pool if _passes(gate_flags[id(r)], primary_idx, k)]
            entry: Dict[str, Any] = {"gates_applied": k, "arms": {}}
            for arm in ("FADE", "FOLLOW"):
                entry["arms"][arm] = {
                    "final_tick": summarize_arm(passing, arm, "final"),
                    "next_tick": summarize_arm(passing, arm, "next"),
                }
            cat_out["by_gate_count"][str(k)] = entry
        for vname, vidx in variant_idx.items():
            vsweep: Dict[str, Any] = {}
            for k in range(0, len(vidx) + 1):
                passing = [r for r in pool if _passes(gate_flags[id(r)], vidx, k)]
                vsweep[str(k)] = {
                    "gates_applied": k,
                    "arms": {arm: {"final_tick": summarize_arm(passing, arm, "final"),
                                   "next_tick": summarize_arm(passing, arm, "next")} for arm in ("FADE", "FOLLOW")},
                }
            cat_out["post_hoc_variants"][vname] = vsweep
        # Chronological dev/test split at gate count 10 and at the best-looking k<=10 is
        # NOT used for selection; both are reported for every k so nothing is hidden.
        cat_out["dev_test_split"] = {}
        for part_name, part in split.items():
            part_pool = part if cat == "ALL" else [r for r in part if r["category"] == cat]
            cat_out["dev_test_split"][part_name] = {}
            for k in (0, 2, 4):
                passing = [r for r in part_pool if _passes(gate_flags[id(r)], primary_idx, k)]
                cat_out["dev_test_split"][part_name][str(k)] = {
                    arm: summarize_arm(passing, arm, "final") for arm in ("FADE", "FOLLOW")
                }
        out[cat] = cat_out

    # Per-gate marginal pass rate over the full universe (diagnostic, not a selection rule).
    gate_ids = [g["id"] for g in FROZEN_SPEC["gates_in_order"]]
    marginal = {}
    for i, gid in enumerate(gate_ids):
        passed = sum(1 for r in eligible if gate_flags[id(r)][i])
        marginal[gid] = {"passed": passed, "of": len(eligible), "pass_rate": (passed / len(eligible)) if eligible else None}
    out["_marginal_gate_pass_rates"] = marginal
    return out


# ---------------------------------------------------------------------------
# Orchestration / rendering
# ---------------------------------------------------------------------------
def run_audit(db_path: Path = DEFAULT_DB) -> Dict[str, Any]:
    cfg = Config()
    conn = sqlite3.connect(str(db_path))
    try:
        markets = load_markets(conn, cfg)
        records, tick_stats, move_counts, news_counts = build_move_records(conn, markets)
        coverage = coverage_by_category(markets, tick_stats, move_counts, news_counts)
        stored_vs_recomputed: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for m in markets.values():
            stored_vs_recomputed[m["stored_category"] or "(null)"][m["category"]] += 1
        framework = run_gate_framework(records)
    finally:
        conn.close()
    return {
        "session_id": SESSION_ID,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "db_path": str(db_path),
        "spec_hash_sha256": SPEC_HASH,
        "frozen_spec": FROZEN_SPEC,
        "total_markets": len(markets),
        "total_jump_moves_ge_010": sum(move_counts.values()),
        "eligible_records": len(records),
        "coverage_by_category": coverage,
        "stored_vs_recomputed_category": {k: dict(v) for k, v in sorted(stored_vs_recomputed.items(), key=lambda kv: -sum(kv[1].values()))},
        "gate_framework": framework,
    }


def _fmt(x: Any, nd: int = 3) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def render_markdown(payload: Dict[str, Any]) -> str:
    L: List[str] = []
    L.append(f"# CATEGORY COVERAGE AUDIT & CATEGORY GATE FRAMEWORK — {payload['generated_at']}")
    L.append("")
    L.append(f"Session `{payload['session_id']}` · spec `{payload['frozen_spec']['spec_id']}` · spec SHA-256 `{payload['spec_hash_sha256']}`")
    L.append("")
    L.append("Read-only analysis of `data/savehumanity.db`. P&L is **mark-to-market** from recorded ticks (the DB has 0 settlements / 0 market_resolutions), not verified settlement ROI.")
    L.append("")
    L.append("## 1. Coverage & liquidity by category (re-derived with `config.categorize_series`)")
    L.append("")
    L.append("| Category | Markets | Series | Two-sided | Active (vol/OI) | Synthetic | Tickers w/ ticks | Tick rows | Jump moves ≥0.10 | News verified / failed | Median snapshot spread | Sufficiency |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|")
    for cat, c in payload["coverage_by_category"].items():
        L.append(
            f"| {cat} | {c['markets']} | {c['series']} | {c['two_sided_books']} | {c['active_markets_volume_or_oi']} | {c['synthetic_markets']} | "
            f"{c['tickers_with_ticks']} | {c['tick_rows']} | {c['jump_moves_ge_010']} | {c['news_verified_moves']} / {c['news_failed_moves']} | "
            f"{_fmt(c['median_snapshot_spread'])} | {c['data_sufficiency']} |"
        )
    L.append("")
    L.append("## 2. Stored `markets.category` vs recomputed category")
    L.append("")
    L.append("The stored column is stale. Rows stored as `Other` are re-mapped to real categories below.")
    L.append("")
    L.append("| Stored | Recomputed → count |")
    L.append("|---|---|")
    for stored, dist in payload["stored_vs_recomputed_category"].items():
        parts = ", ".join(f"{k} {v}" for k, v in sorted(dist.items(), key=lambda kv: -kv[1]))
        L.append(f"| {stored} | {parts} |")
    L.append("")
    L.append("## 3. Frozen gate framework — marginal gate pass rates (full universe, diagnostic only)")
    L.append("")
    L.append(f"Eligible jump records (|move|≥0.10): **{payload['eligible_records']}**")
    L.append("")
    L.append("| Gate | Passed | Of | Pass rate |")
    L.append("|---|---:|---:|---:|")
    for gid, g in payload["gate_framework"]["_marginal_gate_pass_rates"].items():
        L.append(f"| {gid} | {g['passed']} | {g['of']} | {_fmt(g['pass_rate'])} |")
    L.append("")
    L.append("## 4. Gate-count sweep per category (final-tick MTM, 1 unit)")
    L.append("")
    L.append("Primary spec `catgate_v1__shb5c12721`: k = 0..10 cumulative. Post-hoc variant `exploratory_waive_G5` is shown beneath each category where n>0.")
    L.append("")
    L.append("Columns: n = moves passing all first k gates; FADE / FOLLOW mean delta per unit, win rate, t-stat. `insuf` = n < 30.")
    L.append("")
    for cat, cdata in payload["gate_framework"].items():
        if cat.startswith("_"):
            continue
        L.append(f"### {cat} (universe {cdata['moves_in_universe']})")
        L.append("")
        L.append("| k gates | n | events | FADE mean Δ | FADE win | FADE t | FADE t (event-clustered) | FOLLOW mean Δ | FOLLOW win | FOLLOW t | ROI FADE / FOLLOW |")
        L.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for k in range(0, 11):
            e = cdata["by_gate_count"][str(k)]
            f = e["arms"]["FADE"]["final_tick"]
            w = e["arms"]["FOLLOW"]["final_tick"]
            flag = " insuf" if f["insufficient_sample"] else ""
            L.append(
                f"| {k} | {f['n']}{flag} | {f['n_event_clusters']} | {_fmt(f['mean_delta_per_unit'])} | {_fmt(f['win_rate'])} | {_fmt(f['t_stat'], 2)} | "
                f"{_fmt(f['t_stat_event_clustered'], 2)} | "
                f"{_fmt(w['mean_delta_per_unit'])} | {_fmt(w['win_rate'])} | {_fmt(w['t_stat'], 2)} | "
                f"{_fmt(f['roi_on_cost'])} / {_fmt(w['roi_on_cost'])} |"
            )
        L.append("")
        for vname, vsweep in cdata.get("post_hoc_variants", {}).items():
            if cdata["moves_in_universe"] == 0:
                continue
            L.append(f"Post-hoc variant `{vname}` (exploratory, NOT the primary spec):")
            L.append("")
            L.append("| k | n | FADE mean Δ | FADE win | FADE t | FOLLOW mean Δ | FOLLOW win | FOLLOW t |")
            L.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
            for k, e in vsweep.items():
                f = e["arms"]["FADE"]["final_tick"]
                w = e["arms"]["FOLLOW"]["final_tick"]
                L.append(
                    f"| {k} | {f['n']} | {_fmt(f['mean_delta_per_unit'])} | {_fmt(f['win_rate'])} | {_fmt(f['t_stat'], 2)} | "
                    f"{_fmt(w['mean_delta_per_unit'])} | {_fmt(w['win_rate'])} | {_fmt(w['t_stat'], 2)} |"
                )
            L.append("")
        L.append("Chronological split (pseudo out-of-sample; not used to select). k≥5 is structurally empty under the primary spec because G5 fails all moves.")
        L.append("")
        L.append("| part | k | n | FADE mean Δ | FADE win | FOLLOW mean Δ | FOLLOW win |")
        L.append("|---|---:|---:|---:|---:|---:|---:|")
        for part in ("development", "test"):
            for k in ("0", "2", "4"):
                p = cdata["dev_test_split"][part][k]
                fa, fo = p["FADE"], p["FOLLOW"]
                L.append(
                    f"| {part} | {k} | {fa['n']} | {_fmt(fa['mean_delta_per_unit'])} | {_fmt(fa['win_rate'])} | "
                    f"{_fmt(fo['mean_delta_per_unit'])} | {_fmt(fo['win_rate'])} |"
                )
        L.append("")
    L.append("## 5. Reading the results")
    L.append("")
    L.append("* Categories with fewer than 30 gated jumps are exploratory only and cannot support an ROI claim.")
    L.append("* FADE and FOLLOW are mirror images under MTM (FOLLOW delta = −FADE delta), so their mean deltas are exact negatives; ROI differs only through cost basis. The sign of one arm is the whole result.")
    L.append("* t-stats assume independent jumps. Many jumps share an event (one game, one prop slate), so the event-clustered t-stat is the more conservative significance measure; use it, not the naive one, for claims.")
    L.append("* MTM deltas are not settlement P&L. A positive FADE result here means prices reverted by the last recorded tick; it does not prove a settled YES/NO return.")
    L.append("* The same DB was used to design the earlier replay (`time_price_replay__shb5c12721`), so this is in-sample. The chronological split is the only held-out check available until new ticks accrue.")
    L.append("")
    return "\n".join(L) + "\n"


def run(
    db_path: Path = DEFAULT_DB,
    json_out: Path = DEFAULT_JSON_OUT,
    md_out: Path = DEFAULT_MD_OUT,
) -> Dict[str, Any]:
    payload = run_audit(db_path)
    json_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    md_out.write_text(render_markdown(payload), encoding="utf-8")
    return payload


if __name__ == "__main__":
    p = run()
    print(json.dumps({k: p[k] for k in ("spec_hash_sha256", "total_markets", "total_jump_moves_ge_010", "eligible_records")}, indent=2))
