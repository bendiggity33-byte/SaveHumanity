"""SIGNAL ROI RANKING — one page, one command, ranked by ROI.

Session ``arena/214a4f89-savehumanity`` ("Kalshi github 4.0").

**Relationship to ``savehumanity/signal_roi.py``** (landed on main by session
sh2d33ae93 while this one was in review): that module is an *export → rank*
pipeline over a frozen CSV snapshot with Bonferroni correction and a walk-forward
check. This module is the *reader* end — one plain-English page, a 20-line brief,
per-row tracing (``--explain``), a CSV of the same table, published input/result
fingerprints with a ``--verify`` CI gate, a dashboard page and pipeline wiring.
Both share the same resolver and the same 1-contract idea; where they differ, it
is stated on the page:

* fee — this module uses the published Kalshi schedule with cent-cent round-up
  (``kalshi_fees__sh22b68fa5``); ``roi_rank`` uses ``Config.fee_rate * p * (1-p)``;
* multiple comparisons — this module uses Benjamini-Hochberg q-values per table
  with a 30-signal ranking bar; ``roi_rank`` uses Bonferroni with n>=10;
* this module never writes a CSV snapshot that the ranking is then computed
  from, so verification is a direct recompute from the DB.

Neither module edits a frozen pre-registration. Keep them labelled rather than
merged: a second opinion on the same data is only useful while it stays
independent.

The standing directive asks for three things this module is built to answer:

1. **Simple to understand.** One markdown page whose first sentence answers
   "where did the money come from?" in plain English, followed by small
   ranked tables. No jargon without a definition on the same page.
2. **Reproducible.** Every number is a pure function of the canonical SQLite
   DB plus this module. The payload carries an ``input_fingerprint`` (the
   exact rows consumed) and a ``result_fingerprint`` (the numbers produced),
   and ``--verify`` recomputes both and tells you MATCH or MISMATCH. Nothing
   is random, nothing is clock-dependent inside the fingerprints, and the DB
   is opened ``mode=ro`` so the analysis can never change what it measures.
3. **Rank the best signals by ROI.** Individual signals, strategies, gate
   counts, the BET/REJECT filter, categories, price bands and single gates are
   each ranked by the same, one-line metric.

The metric (deliberately the simplest possible bet):

    1 contract at the recorded signal price, held to verified settlement,
    net of the published Kalshi taker fee.

* Win  -> PnL per contract = (1 - price) - fee
* Lose -> PnL per contract = (0 - price) - fee
* ROI  = total PnL / total staked, where stake = price + fee

Why 1 contract instead of the live staking ladder? Because it makes every
signal comparable across strategies (the ladder sizes trades by bankroll and
tier, which would silently weight the ranking by stake rather than by edge)
and because it is auditable by hand from the published table.

Outcome resolution is NOT re-implemented here. It reuses the frozen resolver
in :mod:`savehumanity.settlement_replay__sh5b82e809` (priority S1 Kalshi
exchange resolution > S3 main-DB verified final > S2 ESPN finals DB, with the
lookahead guard), so this ranking and the settlement replay can never
disagree about whether a signal settled.

Honesty rules encoded here (they are the reason the page is trustworthy):

* A signal counts toward ROI only with a verified outcome. Unresolved signals
  are reported as a PENDING QUEUE, never as zero PnL.
* Synthetic fixtures (``-SEED-`` tickers) are excluded by rule and counted
  separately — they are fictional and can never settle.
* Signals whose resolution evidence predates the signal (lookahead) are
  excluded, not scored.
* Groups with n < 30 are labelled DIRECTIONAL and sorted below every RANKED
  group, so one lucky trade can never top the board.
* Every ROI is shown next to its n, its win-rate confidence interval and a
  two-sided p-value. A big ROI on n=4 is printed as NO EVIDENCE.

CLI::

    python3 -m savehumanity.signal_roi                    # write report + JSON
    python3 -m savehumanity.signal_roi --verify           # reproduce & compare
    python3 -m savehumanity.signal_roi --print            # markdown to stdout
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .gate_tournament import load_signals
from .event_stats import (BOOTSTRAP_RESAMPLES, clustered_roi, event_key_from_ticker,
                          first_per_market, one_position_per_event, score_paired)
from .probability_audit import independent_model_prob
from .kalshi_fees__sh22b68fa5 import taker_fee_usd
from .settlement_replay__sh5b82e809 import (
    _to_epoch as to_epoch,  # noqa: N812  (single ISO/epoch parser, shared on purpose)
    build_settlement_index,
    resolve_signal,
)

MODULE_VERSION = "signal-roi-v1"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FINALS_DB = ROOT / "data" / "savehumanity.sqlite3"
OUT_JSON = ROOT / "data" / "roi" / "signal_roi_latest.json"
OUT_MD = ROOT / "reports" / "SIGNAL_ROI_RANKING.md"
OUT_BRIEF = ROOT / "reports" / "ROI_BOTTOM_LINE.md"
HISTORY = ROOT / "data" / "roi" / "signal_roi_history.jsonl"

MIN_N_DIRECTIONAL = 10   # below this a group is NO EVIDENCE
MIN_N_RANKED = 30        # at/above this a group may be RANKED (if significant)
Z95 = 1.959963984540054

#: Resolution sources, in the frozen priority order used by the replay.
DEFAULT_SOURCES: tuple[str, ...] = ("resolutions", "finals")

BUCKET_RESOLVED = "RESOLVED"
BUCKET_PENDING = "PENDING"
BUCKET_SYNTHETIC = "EXCLUDED_SYNTHETIC"
BUCKET_LOOKAHEAD = "EXCLUDED_LOOKAHEAD"
BUCKET_BAD = "EXCLUDED_BAD_DATA"


# ---------------------------------------------------------------------------
# small numeric helpers (all deterministic, stdlib only)
# ---------------------------------------------------------------------------
def utc_stamp(ts: float | None = None) -> str:
    return time_stamp(time.time() if ts is None else ts)


def time_stamp(ts: float) -> str:
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(obj) -> str:
    """Stable SHA-256 over a JSON-able object (sorted keys, floats pinned)."""
    def norm(o):
        if isinstance(o, float):
            return round(o, 12)
        if isinstance(o, dict):
            return {str(k): norm(v) for k, v in sorted(o.items(), key=lambda kv: str(kv[0]))}
        if isinstance(o, (list, tuple)):
            return [norm(v) for v in o]
        return o
    blob = json.dumps(norm(obj), sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def fee_per_contract(price: float) -> float:
    """Published Kalshi taker fee for one contract at ``price``, in dollars."""
    fee = float(taker_fee_usd(round(float(price), 4), 1))
    return round(fee, 6)


def net_contract_pnl(price: float, won: bool) -> tuple[float, float]:
    """(net PnL, fee) for one contract bought at ``price`` and held to settlement."""
    fee = fee_per_contract(price)
    gross = (1.0 - price) if won else -price
    return round(gross - fee, 6), fee


def wilson(k: int, n: int, z: float = Z95) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def two_sided_p(t_stat: float | None) -> float | None:
    """Normal-approximation two-sided p-value (n>=30 is the ranking bar)."""
    if t_stat is None:
        return None
    return round(math.erfc(abs(t_stat) / math.sqrt(2.0)), 6)


def bh_adjust(pvalues: list[float | None]) -> list[float | None]:
    """Benjamini-Hochberg adjusted p-values (q-values), order preserving.

    The page shows ~10 tables. At p<0.05 across 30 rows you would expect roughly
    one false positive by construction, so an unadjusted p-value cannot be the
    significance claim. BH controls the expected proportion of false discoveries
    among rows called significant, which is the right question here
    ("of the rows we call real, how many are noise?"). Rows with no p-value
    (n<2) are held out of ``m`` and stay ``None``.
    """
    idx = [i for i, p in enumerate(pvalues) if p is not None]
    m = len(idx)
    out: list[float | None] = [None] * len(pvalues)
    if m == 0:
        return out
    ordered = sorted(idx, key=lambda i: (pvalues[i], i))
    prev = 1.0
    for rank in range(m, 0, -1):
        i = ordered[rank - 1]
        q = float(pvalues[i]) * m / rank
        prev = min(prev, q, 1.0)
        out[i] = round(prev, 6)
    return out


def _apply_fdr(rows: list[dict]) -> list[dict]:
    """Attach q_value / significant_fdr and re-derive the verdict on q."""
    qs = bh_adjust([r.get("p_value") for r in rows])
    for r, q in zip(rows, qs):
        r["q_value"] = q
        r["significant_fdr"] = bool(q is not None and q < 0.05)
        r["verdict"] = verdict(r.get("unique_events", r["n"]), r["roi"], r.get("p_value"), q)
    return rows


def max_drawdown(pnls_in_order: Iterable[float]) -> float:
    peak = cum = worst = 0.0
    for p in pnls_in_order:
        cum += p
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 6)


def verdict(n: int, roi: float | None, p: float | None,
            q: float | None = None) -> str:
    """Plain-English confidence label. This is the column humans should read.

    When a BH-adjusted q-value is available it decides significance, otherwise the
    raw p-value does. Multiple-comparison control matters here because the page
    prints ~10 tables of the same underlying sample.
    """
    if n == 0:
        return "NO DATA"
    if n < MIN_N_DIRECTIONAL:
        return "NO EVIDENCE"
    significant = (q if q is not None else p) is not None and \
        (q if q is not None else p) < 0.05
    if n < MIN_N_RANKED:
        if significant and roi is not None and roi > 0:
            return "DIRECTIONAL (small n, positive)"
        if significant and roi is not None and roi < 0:
            return "DIRECTIONAL (small n, negative)"
        return "DIRECTIONAL (small n)"
    if significant and roi is not None and roi > 0:
        return "RANKED (profitable, significant)" if n < 100 else "STRONG (profitable, significant)"
    if significant and roi is not None and roi < 0:
        return "RANKED (losing, significant)"
    return "RANKED (not significant)"


def _event_of(r: dict) -> str:
    """Event key: explicit event_ticker, else the market ticker minus its last segment."""
    return r.get("event_ticker") or event_key_from_ticker(r.get("ticker"))


def stats(rows: list[dict]) -> dict:
    """The one metric block used by every table on the page.

    Session arena/e1d5d193 (finding F5): signals on the same game are NOT
    independent. ``n`` keeps counting signals (for transparency), but every
    verdict, p-value and tier threshold now uses UNIQUE EVENTS:

    * ``p_value`` / ``t_stat`` — t-test on per-event net PnL (event-clustered);
    * ``roi_ci95_event_bootstrap`` — percentile bootstrap over whole events;
    * ``naive_p_value`` / ``naive_t_stat`` — the old signal-level test, shown only
      so the inflation it caused is visible.
    """
    n = len(rows)
    if n == 0:
        return {"n": 0, "wins": 0, "losses": 0, "win_rate": None, "win_rate_ci": [None, None],
                "staked_usd": None, "pnl_usd": None, "roi": None, "ev_per_contract": None,
                "avg_entry_price": None, "t_stat": None, "p_value": None,
                "naive_t_stat": None, "naive_p_value": None,
                "unique_events": 0, "unique_markets": 0, "signals_per_event": None,
                "roi_ci95_event_bootstrap": [None, None],
                "max_drawdown_usd": None, "profit_factor": None, "verdict": "NO DATA"}
    pnls = [r["pnl_usd"] for r in rows]
    stakes = [r["stake_usd"] for r in rows]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    total_pnl = round(sum(pnls), 6)
    total_stake = round(sum(stakes), 6)
    mean = total_pnl / n
    clus = clustered_roi(rows, key=_event_of, resamples=BOOTSTRAP_RESAMPLES)
    n_events = clus["unique_events"]
    t_stat = clus["t_stat"]
    p_val = clus["p_value"]
    roi = (total_pnl / total_stake) if total_stake > 0 else None
    ordered = sorted(rows, key=lambda r: (r.get("evidence_ts") or 0.0, r["id"]))
    gross_profit = sum(wins)
    gross_loss = abs(sum(losses))
    lo, hi = wilson(len(wins), n)
    return {
        "n": n,
        "unique_events": n_events,
        "unique_markets": len({r.get("ticker") for r in rows}),
        "signals_per_event": round(n / n_events, 2) if n_events else None,
        "roi_ci95_event_bootstrap": clus["roi_ci95"],
        "naive_t_stat": _naive_t(pnls),
        "naive_p_value": _naive_p(pnls),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round(len(wins) / n, 4),
        "win_rate_ci": [lo, hi],
        "staked_usd": total_stake,
        "pnl_usd": total_pnl,
        "roi": round(roi, 4) if roi is not None else None,
        "ev_per_contract": round(mean, 6),
        "avg_entry_price": round(sum(float(r["price_usd"]) for r in rows) / n, 4),
        "t_stat": round(t_stat, 3) if t_stat is not None else None,
        "p_value": p_val,
        "max_drawdown_usd": max_drawdown(r["pnl_usd"] for r in ordered),
        "profit_factor": round(gross_profit / gross_loss, 3) if gross_loss > 0 else None,
        "verdict": verdict(n_events, roi, p_val),
    }


def _naive_t(pnls: list[float]) -> float | None:
    n = len(pnls)
    if n < 2:
        return None
    m = sum(pnls) / n
    sd = math.sqrt(sum((p - m) ** 2 for p in pnls) / (n - 1))
    return round(m / (sd / math.sqrt(n)), 3) if sd > 0 else None


def _naive_p(pnls: list[float]) -> float | None:
    from .event_stats import t_two_sided_p
    return t_two_sided_p(_naive_t(pnls), len(pnls) - 1) if len(pnls) >= 2 else None


def category_readiness(conn) -> list[dict]:
    """Can a category even be researched yet? Count what the DB can support.

    A category-level ROI study needs, per settled market: the verified result
    **and** a usable quote captured **before** the result existed. Without the
    second half you are not backtesting, you are reading the answer off the
    price. This function counts both halves honestly so the "expand to weather /
    economics / crypto / culture" question is answered with evidence.
    """
    rows = conn.execute(
        "SELECT r.category AS category, r.ticker AS ticker, r.result AS result, "
        "r.settlement_ts AS settlement_ts, m.yes_bid AS yes_bid, m.yes_ask AS yes_ask, "
        "m.retrieved_at AS retrieved_at "
        "FROM market_resolutions r LEFT JOIN markets m ON m.ticker = r.ticker").fetchall()
    out: dict[str, dict] = {}
    for r in rows:
        cat = r["category"] or "Other"
        c = out.setdefault(cat, {"category": cat, "settled_markets": 0,
                                 "with_market_row": 0, "with_usable_quote": 0,
                                 "with_pre_close_quote": 0})
        c["settled_markets"] += 1
        if r["yes_ask"] is None and r["yes_bid"] is None:
            continue
        c["with_market_row"] += 1
        bid, ask = r["yes_bid"], r["yes_ask"]
        usable = (bid is not None and ask is not None
                  and 0.0 < float(bid) < float(ask) < 1.0)
        if usable:
            c["with_usable_quote"] += 1
            settle = to_epoch(r["settlement_ts"])
            retrieved = r["retrieved_at"]
            if settle is not None and retrieved is not None and float(retrieved) < settle:
                c["with_pre_close_quote"] += 1
    for c in out.values():
        n = c["settled_markets"]
        c["usable_quote_pct"] = round(100.0 * c["with_usable_quote"] / n, 1) if n else 0.0
        if c["with_pre_close_quote"] >= 100:
            c["research_ready"] = "yes"
        elif c["with_pre_close_quote"] >= 30:
            c["research_ready"] = "marginal (n<100)"
        elif c["with_usable_quote"] >= 30:
            c["research_ready"] = "quotes exist but not pre-close"
        else:
            c["research_ready"] = "needs price history"
    return sorted(out.values(), key=lambda c: (-c["settled_markets"], c["category"]))


def _independent_block(rows: list[dict]) -> dict:
    """Probability-independence block (session arena/e1d5d193, F1).

    Scores ONLY signals that carry an independent raw model probability (stored
    or reconstructed from the audit text), one observation per market, outcome
    expressed on the YES side, with event-clustered bootstrap intervals. The
    market-anchored ``model_prob`` never enters this block.
    """
    pool = []
    for r in rows:
        raw, basis = independent_model_prob(r)
        if raw is None or r.get("market_prob") is None or r.get("won") is None:
            continue
        side = str(r.get("side") or "yes").strip().lower()
        won = bool(r["won"])
        y = int(won) if side == "yes" else int(not won)
        pool.append({"ticker": r.get("ticker"), "ts": float(r.get("ts") or 0.0), "id": r.get("id") or 0,
                     "ev": _event_of(r), "raw": raw, "market": float(r["market_prob"]),
                     "y": y, "basis": basis})
    pool = first_per_market(pool, order_key="ts", market_key="ticker")
    out = {"n_markets": len(pool), "unique_events": len({p["ev"] for p in pool}),
           "stored": sum(1 for p in pool if p["basis"] == "stored"),
           "reconstructed": sum(1 for p in pool if p["basis"] == "reconstructed"),
           "brier_model": None, "brier_market": None, "logloss_model": None,
           "logloss_market": None, "brier_diff_ci95": [None, None],
           "model_beat_market": None}
    if not pool:
        return out
    res = score_paired(pool, "raw", "market", "y", key=lambda r: r["ev"],
                       resamples=BOOTSTRAP_RESAMPLES)
    out.update({"brier_model": res["brier_a"], "brier_market": res["brier_b"],
                "logloss_model": res["logloss_a"], "logloss_market": res["logloss_b"],
                "brier_diff_a_minus_b": res["brier_diff_a_minus_b"],
                "brier_diff_ci95": res["brier_diff_ci95"],
                "model_beat_market": (res["brier_diff_ci95"][1] is not None
                                      and res["brier_diff_ci95"][1] < 0)})
    return out


def calibration(rows: list[dict]) -> dict:
    """Did the model beat the price? Model vs market vs what actually happened.

    IMPORTANT (session arena/e1d5d193): the top-level ``*_model`` fields score
    ``model_prob``, which is the MARKET-ANCHORED blend, so they measure the
    deployed product, not an independent forecast. The independent test lives
    in ``independent`` and is the only input allowed to claim model skill.

    ``edge_vs_market`` is the realized win rate minus the mean market-implied
    probability at signal time. Positive means the disagreement with the price
    was right, but it is still product-level, not independence evidence.
    """
    independent = _independent_block(rows)
    usable = [r for r in rows if r.get("model_prob") is not None and r.get("won") is not None]
    if not usable:
        return {"n": 0, "mean_model_prob": None, "mean_market_prob": None,
                "realized_win_rate": None, "brier_model": None, "brier_market": None,
                "logloss_model": None, "logloss_market": None, "edge_vs_market": None,
                "model_beat_market": None,
                "model_prob_basis": "market-anchored blend (NOT an independent prediction)",
                "independent": independent}
    ys = [1.0 if r["won"] else 0.0 for r in usable]
    mp = [min(0.999, max(0.001, float(r["market_prob"]))) if r.get("market_prob") is not None
          else None for r in usable]
    paired = [(float(r["model_prob"]), m, y) for r, m, y in zip(usable, mp, ys)
              if m is not None]
    n = len(usable)
    mean_model = sum(float(r["model_prob"]) for r in usable) / n
    realized = sum(ys) / n
    brier_model = sum((float(r["model_prob"]) - y) ** 2 for r, y in zip(usable, ys)) / n
    ll_model = -sum(y * math.log(min(0.999, max(0.001, float(r["model_prob"]))))
                    + (1 - y) * math.log(1 - min(0.999, max(0.001, float(r["model_prob"]))))
                    for r, y in zip(usable, ys)) / n
    out = {"n": n, "mean_model_prob": round(mean_model, 4),
           "mean_market_prob": None, "realized_win_rate": round(realized, 4),
           "brier_model": round(brier_model, 4), "brier_market": None,
           "logloss_model": round(ll_model, 4), "logloss_market": None,
           "edge_vs_market": None, "model_beat_market": None,
           "model_prob_basis": "market-anchored blend (NOT an independent prediction)",
           "independent": independent}
    if not paired:
        return out
    k = len(paired)
    mean_market = sum(p[1] for p in paired) / k
    brier_market = sum((p[1] - p[2]) ** 2 for p in paired) / k
    ll_market = -sum(p[2] * math.log(p[1]) + (1 - p[2]) * math.log(1 - p[1])
                     for p in paired) / k
    out.update({
        "mean_market_prob": round(mean_market, 4),
        "brier_market": round(brier_market, 4),
        "logloss_market": round(ll_market, 4),
        "edge_vs_market": round(realized - mean_market, 4),
        "model_beat_market": bool(brier_model < brier_market and ll_model < ll_market),
    })
    return out


# ---------------------------------------------------------------------------
# universe: signals -> resolved / pending / excluded
# ---------------------------------------------------------------------------
def load_universe(conn) -> list[dict]:
    """Every stored signal with canonical gates, category and league."""
    sigs = load_signals(conn)
    market_meta = {}
    for r in conn.execute("SELECT ticker, category, series_ticker, close_time FROM markets"):
        market_meta[r["ticker"]] = {"category": r["category"],
                                    "series_ticker": r["series_ticker"],
                                    "close_time": r["close_time"]}
    game_league = {}
    for r in conn.execute("SELECT game_id, league, source FROM games"):
        game_league[r["game_id"]] = {"league": r["league"], "game_source": r["source"]}
    # load_signals() selects a fixed column list that omits the audit text and the
    # independent-probability columns. Merge them in by id so the independence block
    # (raw_model_prob / estimator_a / estimator_b / decision_reason) can see them.
    extra = {}
    try:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
        want = [c for c in ("decision_reason", "raw_model_prob", "estimator_a_prob",
                            "estimator_b_prob", "market_anchor_weight") if c in cols]
        if want:
            for r in conn.execute(f"SELECT id, {', '.join(want)} FROM signals"):
                extra[r[0]] = {c: r[i + 1] for i, c in enumerate(want)}
    except sqlite3.Error:
        extra = {}
    out = []
    for s in sigs:
        s = {**s, **extra.get(s.get("id"), {})}
        meta = market_meta.get(s.get("ticker"), {})
        game = game_league.get(s.get("game_id"), {})
        gates = s.get("gates") or {}
        row = dict(s)
        row.update({
            "category": meta.get("category") or game.get("league") or "UNKNOWN",
            "series_ticker": meta.get("series_ticker"),
            "close_time": meta.get("close_time"),
            "league": game.get("league"),
            "gates_passed": sum(1 for v in gates.values() if v),
            "gates_total": len(gates),
            "failed_gates": sorted(k for k, v in gates.items() if not v),
        })
        out.append(row)
    return out


def classify(signals: list[dict], ctx: dict,
             sources: tuple[str, ...] = DEFAULT_SOURCES) -> list[dict]:
    """Attach a bucket, settle status and net PnL to every signal."""
    out = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=sources, seed_exclude=True)
        row = dict(sig)
        row["resolve_status"] = status
        row["resolution_source"] = detail.get("source")
        row["evidence_ts"] = to_epoch(detail.get("evidence_ts"))
        if status == "settled":
            price = sig.get("price_usd")
            if price is None or not (0.0 < float(price) < 1.0):
                row["bucket"] = BUCKET_BAD
                row["exclusion_reason"] = f"unusable entry price {price!r}"
            else:
                price = round(float(price), 4)
                won = bool(detail.get("win"))
                pnl, fee = net_contract_pnl(price, won)
                row.update({
                    "bucket": BUCKET_RESOLVED,
                    "price_usd": price,
                    "won": won,
                    "fee_usd": fee,
                    "stake_usd": round(price + fee, 6),
                    "pnl_usd": pnl,
                })
        elif status == "seed_excluded":
            row["bucket"] = BUCKET_SYNTHETIC
            row["exclusion_reason"] = "synthetic fixture ticker (-SEED-); never settles"
        elif status == "lookahead":
            row["bucket"] = BUCKET_LOOKAHEAD
            row["exclusion_reason"] = "resolution evidence predates the signal"
        elif status in ("bad_price", "bad_result"):
            row["bucket"] = BUCKET_BAD
            row["exclusion_reason"] = status
        else:
            row["bucket"] = BUCKET_PENDING
            row["exclusion_reason"] = status  # unresolved_* — event not settled yet
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# grouping / ranking
# ---------------------------------------------------------------------------
def _group(rows: list[dict], key) -> list[dict]:
    buckets: dict[str, list[dict]] = {}
    for r in rows:
        buckets.setdefault(str(key(r)), []).append(r)
    return [{"group": k, **stats(v)} for k, v in buckets.items()]


def _ranked(rows: list[dict]) -> list[dict]:
    """Ranked groups first (by ROI desc), then directional ones, then no-evidence."""
    def sort_key(r):
        n = r["n"]
        tier = 0 if n >= MIN_N_RANKED else (1 if n >= MIN_N_DIRECTIONAL else 2)
        roi = r["roi"] if r["roi"] is not None else float("-inf")
        return (tier, -roi, -n, r["group"])
    out = _apply_fdr(sorted(rows, key=sort_key))
    for i, r in enumerate(out, 1):
        r["rank"] = i
        r["rankable"] = r["n"] >= MIN_N_RANKED
    return out


def _price_band(price: float) -> str:
    if price < 0.10:
        return "a. <$0.10 (longshot)"
    if price < 0.30:
        return "b. $0.10-0.30"
    if price < 0.50:
        return "c. $0.30-0.50"
    if price < 0.70:
        return "d. $0.50-0.70"
    if price < 0.90:
        return "e. $0.70-0.90"
    return "f. >=$0.90 (heavy favourite)"


def gate_diagnostics(resolved: list[dict]) -> list[dict]:
    """Pass-vs-fail ROI for each canonical gate (does this gate discriminate?)."""
    keys = sorted({k for r in resolved for k in (r.get("gates") or {})})
    out = []
    for k in keys:
        passed = [r for r in resolved if (r.get("gates") or {}).get(k) is True]
        failed = [r for r in resolved if (r.get("gates") or {}).get(k) is False]
        sp, sf = stats(passed), stats(failed)
        edge = None
        if sp["roi"] is not None and sf["roi"] is not None:
            edge = round(sp["roi"] - sf["roi"], 4)
        if sf["n"] == 0:
            note = "never failed on resolved signals — untested by this sample"
        elif sp["n"] == 0:
            note = "never passed on resolved signals — veto-only"
        elif edge is None:
            note = "not enough data on one side"
        elif edge > 0.10:
            note = "helpful: passing it predicts better ROI"
        elif edge < -0.10:
            note = "counter-productive: passing it predicts worse ROI"
        else:
            note = "indistinguishable: adds no measurable information"
        out.append({
            "gate": k,
            "passed": sp, "failed": sf,
            "roi_edge_when_passed": edge,
            "n_passed": sp["n"], "n_failed": sf["n"],
            "note": note,
        })
    out.sort(key=lambda r: (r["roi_edge_when_passed"] is None,
                            -(r["roi_edge_when_passed"] or 0.0), r["gate"]))
    return out


def _fmt_p(p) -> str:
    """Format a p-value; None means not computable (fewer than 2 events)."""
    return "n/a (fewer than 2 games)" if p is None else f"{p:.2g}"


def _headline(totals: dict, strategies: list[dict]) -> str:
    if totals["resolved"] == 0:
        bits = ["No stored signal has a verified outcome yet, so no ROI can be ranked."]
        if totals["pending"]:
            bits.append(f"{totals['pending']} signal(s) are waiting on events that have not "
                        "settled and will be scored automatically once they do.")
        if totals["excluded_synthetic"]:
            bits.append(f"{totals['excluded_synthetic']} signal(s) are synthetic fixtures "
                        "(fictional teams/prices) and can never settle, so they are excluded "
                        "rather than counted as zero.")
        return " ".join(bits)
    best = next((s for s in strategies if s["rankable"] and (s["roi"] or 0) > 0), None)
    roi = totals["roi"]
    word = "made" if (total_pnl := totals["pnl_usd"] or 0) >= 0 else "lost"
    parts = [
        f"Across {totals['resolved']} signals with a verified outcome "
        f"({totals.get('unique_events', '?')} unique games; signals repeat within a game), "
        f"one contract each held to settlement {word} **${abs(total_pnl):.2f}** on "
        f"**${totals['staked_usd']:.2f}** staked — ROI **{roi * 100:+.1f}%** "
        f"(win rate {totals['win_rate'] * 100:.1f}%; game-clustered p={_fmt_p(totals['p_value'])}, "
        f"naive signal-level p={_fmt_p(totals['naive_p_value'])})."
    ]
    if best:
        parts.append(f"Best rankable strategy: `{best['group']}` at ROI "
                     f"{best['roi'] * 100:+.1f}% on n={best['n']}.")
    else:
        parts.append("No strategy has both ≥30 settled signals and a positive, statistically "
                     "significant ROI — so there is no defensible \"best strategy\" yet, only "
                     "directional hints ranked below.")
    if totals["pending"]:
        parts.append(f"{totals['pending']} more signal(s) are pending settlement and will "
                     "enter this ranking automatically.")
    return " ".join(parts)


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------
def build(db_path: str | Path = DEFAULT_DB,
          finals_db_path: str | Path | None = DEFAULT_FINALS_DB,
          sources: tuple[str, ...] = DEFAULT_SOURCES,
          top_signals: int = 15,
          conn: sqlite3.Connection | None = None) -> dict:
    """Compute the ROI payload.

    ``conn`` lets the dashboard reuse its already-open connection instead of
    opening a second one. Every query in this module is a SELECT, so passing a
    read-write connection does not weaken the read-only guarantee; when no
    connection is supplied (the CLI path) the DB is opened ``mode=ro``.
    """
    db_sha: str | None = None
    owned = None
    if conn is None:
        db_path = Path(db_path)
        if not db_path.exists():
            raise FileNotFoundError(f"canonical DB not found: {db_path}")
        owned = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        owned.row_factory = sqlite3.Row
        db_sha = sha256_file(db_path)
        conn = owned
    else:
        db_path = Path("<open connection>")
    try:
        signals = load_universe(conn)
        use_finals = "finals" in sources and finals_db_path and Path(finals_db_path).exists()
        ctx = build_settlement_index(conn, Path(finals_db_path) if use_finals else None,
                                     want_finals=bool(use_finals))
        effective_sources = ("resolutions", "finals") if use_finals else ("resolutions",)
        rows = classify(signals, ctx, sources=effective_sources)
        market_counts = {
            "markets": conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0],
            "market_resolutions": conn.execute(
                "SELECT COUNT(*) FROM market_resolutions").fetchone()[0],
            "price_ticks": conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0],
        }
        readiness = category_readiness(conn)
        resolutions_by_category = {
            (r["category"] or "Other"): r["n"] for r in conn.execute(
                "SELECT category, COUNT(*) n FROM market_resolutions GROUP BY category")}
    finally:
        if owned is not None:
            owned.close()

    resolved = [r for r in rows if r["bucket"] == BUCKET_RESOLVED]
    pending = [r for r in rows if r["bucket"] == BUCKET_PENDING]
    synthetic = [r for r in rows if r["bucket"] == BUCKET_SYNTHETIC]
    lookahead = [r for r in rows if r["bucket"] == BUCKET_LOOKAHEAD]
    bad = [r for r in rows if r["bucket"] == BUCKET_BAD]

    totals = stats(resolved)
    calib = calibration(resolved)
    totals["calibration"] = calib
    totals["signals_total"] = len(rows)
    totals["resolved"] = len(resolved)
    totals["pending"] = len(pending)
    totals["excluded_synthetic"] = len(synthetic)
    totals["excluded_lookahead"] = len(lookahead)
    totals["excluded_bad_data"] = len(bad)

    strategies = _ranked(_group(resolved, lambda r: r.get("strategy_id") or "UNKNOWN"))
    by_gate_count = _ranked(_group(
        resolved, lambda r: f"{r['gates_passed']}/{r['gates_total'] or 10}"))
    by_decision = _ranked(_group(resolved, lambda r: r.get("decision") or "UNKNOWN"))
    by_category = _ranked(_group(resolved, lambda r: r.get("category") or "UNKNOWN"))
    by_price_band = _apply_fdr(sorted(
        _group(resolved, lambda r: _price_band(float(r["price_usd"]))),
        key=lambda r: r["group"]))
    by_side = _ranked(_group(resolved, lambda r: (r.get("side") or "yes").lower()))
    by_source = _ranked(_group(resolved, lambda r: r.get("resolution_source") or "UNKNOWN"))
    by_strategy_gate = _ranked(_group(
        resolved,
        lambda r: f"{r.get('strategy_id') or 'UNKNOWN'} | "
                  f"{r['gates_passed']}/{r['gates_total'] or 10}"))

    for r in resolved:  # per-signal ROI = net PnL / (price + fee), one contract
        r["signal_roi"] = round(r["pnl_usd"] / r["stake_usd"], 6) if r["stake_usd"] else 0.0
    sig_by_cat: dict[str, dict] = {}
    for r in rows:
        cat = r.get("category") or "UNKNOWN"
        c = sig_by_cat.setdefault(cat, {"category": cat, "signals": 0, "resolved": 0,
                                        "pending": 0, "excluded": 0})
        c["signals"] += 1
        if r["bucket"] == BUCKET_RESOLVED:
            c["resolved"] += 1
        elif r["bucket"] == BUCKET_PENDING:
            c["pending"] += 1
        else:
            c["excluded"] += 1
    category_coverage = []
    for cat in sorted(set(resolutions_by_category) | set(sig_by_cat)):
        sig = sig_by_cat.get(cat, {"signals": 0, "resolved": 0, "pending": 0, "excluded": 0})
        category_coverage.append({
            "category": cat,
            "settled_markets_in_db": resolutions_by_category.get(cat, 0),
            "signals": sig["signals"],
            "resolved": sig["resolved"],
            "pending": sig["pending"],
            "excluded": sig["excluded"],
            "coverage_gap": ("no signals" if sig["signals"] == 0 else
                             ("scored" if sig["resolved"] > 0 else
                              ("pending only" if sig["pending"] > 0 else "excluded only"))),
        })
    category_coverage.sort(key=lambda c: (-c["settled_markets_in_db"], c["category"]))
    # One-position-per-event counterfactuals (session arena/e1d5d193). A real book
    # holds one position per game; the signal table holds both sides of many games.
    totals["one_position_per_event"] = {
        rule: clustered_roi(one_position_per_event(resolved, rule=rule, key=_event_of),
                            key=_event_of, resamples=BOOTSTRAP_RESAMPLES)
        for rule in ("first", "max_edge")}
    totals["resolved_pct_of_eligible"] = round(
        100.0 * len(resolved) / max(1, len(resolved) + len(pending)), 2)
    totals["category_coverage"] = category_coverage

    ranked_signals = sorted(resolved, key=lambda r: (-r["signal_roi"], r["id"]))
    signal_rows = [{
        "signal_id": r["id"], "ticker": r.get("ticker"), "strategy_id": r.get("strategy_id"),
        "category": r.get("category"), "side": r.get("side"),
        "decision": r.get("decision"), "gates_passed": r["gates_passed"],
        "gates_total": r["gates_total"], "price_usd": r["price_usd"],
        "fee_usd": r["fee_usd"], "won": r["won"], "pnl_usd": r["pnl_usd"],
        "stake_usd": r["stake_usd"],
        "roi": round(r["pnl_usd"] / r["stake_usd"], 4) if r["stake_usd"] else None,
        "model_prob": r.get("model_prob"), "market_prob": r.get("market_prob"),
        "evidence_ts": r.get("evidence_ts"), "resolution_source": r.get("resolution_source"),
        "signal_ts": r.get("ts"),
    } for r in ranked_signals]

    queue_map: dict[str, dict] = {}
    for r in pending:
        cat = r.get("category") or "UNKNOWN"
        q = queue_map.setdefault(cat, {"group": cat, "n": 0, "next_close_time": None,
                                       "earliest_signal_ts": None})
        q["n"] += 1
        close = r.get("close_time")
        if close and (q["next_close_time"] is None or close < q["next_close_time"]):
            q["next_close_time"] = close
        ts = r.get("ts")
        if ts is not None and (q["earliest_signal_ts"] is None
                               or ts < q["earliest_signal_ts"]):
            q["earliest_signal_ts"] = ts
    queue = sorted(queue_map.values(), key=lambda q: (-q["n"], q["group"]))
    exclusion_breakdown = {}
    for r in synthetic + lookahead + bad:
        key = r.get("exclusion_reason") or "unknown"
        exclusion_breakdown[key] = exclusion_breakdown.get(key, 0) + 1
    pending_reasons = {}
    for r in pending:
        key = r.get("exclusion_reason") or "unknown"
        pending_reasons[key] = pending_reasons.get(key, 0) + 1

    input_fp = fingerprint({
        "module": MODULE_VERSION,
        "sources": list(effective_sources),
        "signals": [{"id": r["id"], "bucket": r["bucket"],
                     "resolve_status": r.get("resolve_status"),
                     "price_usd": r.get("price_usd") if r["bucket"] == BUCKET_RESOLVED else None,
                     "won": r.get("won") if r["bucket"] == BUCKET_RESOLVED else None,
                     "resolution_source": r.get("resolution_source"),
                     "evidence_ts": r.get("evidence_ts")}
                    for r in sorted(rows, key=lambda r: r["id"])],
    })
    result_fp = fingerprint({
        "totals": {k: totals[k] for k in ("n", "wins", "losses", "staked_usd", "pnl_usd",
                                          "roi", "ev_per_contract", "t_stat", "p_value",
                                          "max_drawdown_usd", "win_rate")},
        "strategies": [{k: s[k] for k in ("group", "n", "roi", "pnl_usd", "verdict")}
                       for s in strategies],
        "by_gate_count": [{k: s[k] for k in ("group", "n", "roi", "pnl_usd")}
                          for s in by_gate_count],
        "by_decision": [{k: s[k] for k in ("group", "n", "roi", "pnl_usd")}
                        for s in by_decision],
        "signals": [[r["signal_id"], r["pnl_usd"], r["price_usd"]] for r in signal_rows],
        "calibration": calib,
        "gate_edges": [[g["gate"], g["roi_edge_when_passed"]] for g in gate_diagnostics(resolved)],
        "fdr": [[r["group"], r.get("q_value")] for r in
                strategies + by_gate_count + by_decision + by_category],
    })

    payload = {
        "module": MODULE_VERSION,
        "generated_at": utc_stamp(),
        "db": {
            "path": str(db_path),
            "sha256": db_sha,
            "counts": market_counts,
            "opened": "read-only (mode=ro)" if db_sha else
                      "caller-supplied connection (SELECT-only)",
        },
        "finals_db_used": str(finals_db_path) if use_finals else None,
        "resolution_sources": list(effective_sources),
        "method": {
            "metric": "1 contract at the recorded signal price, held to verified "
                      "settlement, net of the published Kalshi taker fee",
            "stake_usd": "price + taker fee per contract",
            "roi": "total net PnL / total stake",
            "significance": "two-sided normal p-value on the per-signal net PnL mean, "
                            "plus Benjamini-Hochberg q-values within each table",
            "min_n_ranked": MIN_N_RANKED,
            "min_n_directional": MIN_N_DIRECTIONAL,
            "resolver": "settlement_replay sh5b82e809 (S1 Kalshi resolution > S3 "
                        "main-DB verified final > S2 ESPN finals DB, lookahead-guarded)",
        },
        "reproduce": {
            "command": "python3 -m savehumanity.signal_roi --verify",
            "input_fingerprint": input_fp,
            "result_fingerprint": result_fp,
        },
        "totals": totals,
        "headline": _headline(totals, strategies),
        "rankings": {
            "strategies": strategies,
            "by_gate_count": by_gate_count,
            "by_decision": by_decision,
            "by_category": by_category,
            "by_price_band": by_price_band,
            "by_side": by_side,
            "by_resolution_source": by_source,
            "by_strategy_and_gate_count": by_strategy_gate,
            "signals": signal_rows[:top_signals],
            "signals_worst": signal_rows[-top_signals:][::-1] if signal_rows else [],
            "signals_all": signal_rows,
        },
        "gate_diagnostics": gate_diagnostics(resolved),
        "category_coverage": category_coverage,
        "category_readiness": readiness,
        "pending_queue": queue,
        "pending_reasons": pending_reasons,
        "exclusions": exclusion_breakdown,
    }
    payload["recommendations"] = recommendations(payload)
    return payload


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------
def _pct(v) -> str:
    return "—" if v is None else f"{v * 100:+.1f}%"


def _money(v) -> str:
    """Signed money for P&L-style values."""
    return "—" if v is None else f"${v:+.2f}"


def _usd(v) -> str:
    """Unsigned money for stake/notional-style values."""
    return "—" if v is None else f"${v:,.2f}"


def _num(v, digits=3) -> str:
    return "—" if v is None else f"{v:.{digits}g}"


def _table(headers: list[str], data: list[list]) -> list[str]:
    if not data:
        return ["_No rows._", ""]
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in data]
    out.append("")
    return out


def _group_table(rows: list[dict], label: str, show_rank: bool = True) -> list[str]:
    data = []
    for r in rows:
        lo, hi = r["win_rate_ci"]
        row = []
        if show_rank:
            row.append(r.get("rank", "—"))
        row += [
            f"`{r['group']}`", r["n"], f"{r['wins']}/{r['losses']}",
            f"{r['win_rate'] * 100:.1f}%" if r["win_rate"] is not None else "—",
            f"[{lo * 100:.0f}–{hi * 100:.0f}%]" if lo is not None else "—",
            _money(r["pnl_usd"]), _usd(r["staked_usd"]), _pct(r["roi"]),
            _num(r["p_value"]), _num(r.get("q_value")), r["verdict"],
        ]
        data.append(row)
    headers = (["Rank"] if show_rank else []) + [
        label, "Signals", "W/L", "Win rate", "95% CI", "Net P&L",
        "Staked", "ROI", "p", "q (FDR)", "Verdict"]
    return _table(headers, data)


def recommendations(payload: dict) -> list[dict]:
    """Rule-based, evidence-carrying next experiments.

    Every rule fires only when the sample can support it, states the numbers it
    read, and is explicitly PROPOSED: no frozen pre-registration, threshold or
    staking rule is changed by this function. It writes nothing anywhere.
    """
    t = payload["totals"]
    recs: list[dict] = []

    def add(rule: str, finding: str, proposal: str, strength: str) -> None:
        recs.append({"rule": rule, "finding": finding, "proposal": proposal,
                     "evidence_strength": strength, "status": "PROPOSED (nothing changed)"})

    resolved = t["resolved"]
    if resolved == 0:
        add("no_data", "No signal has a verified outcome yet.",
            "Prioritise resolution coverage (backfill workflow) before any threshold work.",
            "n/a")
        return recs

    if t["pending"] >= resolved:
        add("sample_is_the_constraint",
            f"{t['pending']} signals are pending versus {resolved} resolved; "
            f"coverage is {t['resolved_pct_of_eligible']}% of the scoreable universe.",
            "Run the resolution backfill on a schedule (it is read-only) and do not tune "
            "thresholds until resolved n at least doubles — tuning at this n is overfitting.",
            "structural")

    calib = t.get("calibration") or {}
    ind = calib.get("independent") or {}
    if (ind.get("model_beat_market") and (t["roi"] is not None and t["roi"] < 0)
            and (ind.get("unique_events") or 0) >= 30):
        add("edge_eaten_by_cost",
            f"The INDEPENDENT model beats the market on Brier ({ind['brier_model']:.4f} vs "
            f"{ind['brier_market']:.4f}; 95% CI of the difference excludes 0) across "
            f"{ind['unique_events']} unique events, yet net ROI is {t['roi'] * 100:+.1f}%.",
            "Test an entry rule that pays no more than the model's fair value (limit below "
            "the ask) instead of crossing the spread; measure with the same 1-contract "
            "metric before changing any pre-registration.",
            "strong" if resolved >= 30 else "directional")

    for g in payload["gate_diagnostics"]:
        if (g["roi_edge_when_passed"] is not None and g["roi_edge_when_passed"] <= -0.10
                and g["n_passed"] >= 10 and g["n_failed"] >= 10):
            add("counterproductive_gate",
                f"`{g['gate']}` passed {g['n_passed']}× at ROI "
                f"{g['passed']['roi'] * 100:+.1f}% and failed {g['n_failed']}× at ROI "
                f"{g['failed']['roi'] * 100:+.1f}% (edge "
                f"{g['roi_edge_when_passed'] * 100:+.1f} pts).",
                f"Pre-register a variant that gates `{g['gate']}` differently (or drops it) "
                "as a NEW strategy id — research only, never by editing the frozen spec.",
                "directional" if resolved < 100 else "strong")
        if (g["roi_edge_when_passed"] is not None and g["roi_edge_when_passed"] >= 0.10
                and g["n_passed"] >= 10):
            add("effective_gate",
                f"`{g['gate']}` shows a {g['roi_edge_when_passed'] * 100:+.1f} pt ROI edge "
                f"across {g['n_passed']} passes / {g['n_failed']} fails.",
                f"Keep `{g['gate']}` as a hard requirement and re-measure at n>=100; if the "
                "edge survives, tighten its threshold under a new strategy id.",
                "directional" if resolved < 100 else "strong")
        if g["n_failed"] == 0 and g["n_passed"] >= 10:
            add("untested_gate",
                f"`{g['gate']}` passed on every resolved signal, so its ROI contribution is "
                "unmeasured.",
                "Log the gate's raw value alongside its pass/fail so a future run can test "
                "the threshold, rather than assuming it protects anything.",
                "structural")

    readiness = payload.get("category_readiness") or []
    ready = [c for c in readiness if c["with_pre_close_quote"] >= 100]
    if readiness and not ready:
        best = max(readiness, key=lambda c: c["with_pre_close_quote"])
        add("price_history_prerequisite",
            f"No category has 100+ settled markets with a pre-close quote; the best is "
            f"`{best['category']}` with {best['with_pre_close_quote']} of "
            f"{best['settled_markets']} settled markets "
            f"({best['usable_quote_pct']:.1f}% usable).",
            "Before adding signals to weather/economics/crypto/culture, fix the prerequisite: "
            "snapshot a two-sided quote at a fixed horizon before close for those series and "
            "store it with its timestamp. Without that, any category ROI number is lookahead.",
            "structural")

    bet = next((r for r in payload["rankings"]["by_decision"] if r["group"] == "BET"), None)
    rej = next((r for r in payload["rankings"]["by_decision"] if r["group"] == "REJECT"), None)
    if bet and rej and bet["roi"] is not None and rej["roi"] is not None:
        delta = bet["roi"] - rej["roi"]
        if delta > 0.10 and bet["n"] >= 10:
            add("filter_adds_value",
                f"BET ROI {bet['roi'] * 100:+.1f}% (n={bet['n']}) versus REJECT "
                f"{rej['roi'] * 100:+.1f}% (n={rej['n']}) — a {delta * 100:+.1f} pt gap.",
                "Keep the current gate floor; the filter is separating outcomes. Re-run a "
                "paired test (same events, both arms) before claiming significance.",
                "directional")
        elif delta < -0.10 and rej["n"] >= 10:
            add("filter_inverted",
                f"BET ROI {bet['roi'] * 100:+.1f}% is BELOW REJECT {rej['roi'] * 100:+.1f}%; "
                "the filter is selecting worse outcomes on this sample.",
                "Treat this as a P0 research question: audit which gate admits the losing "
                "BETs before placing further demo orders under this strategy id.",
                "directional")

    for band in payload["rankings"]["by_price_band"]:
        if (band["roi"] is not None and band["roi"] <= -0.30 and band["n"] >= 10):
            add("price_floor_candidate",
                f"Entries in `{band['group']}` returned ROI {band['roi'] * 100:+.1f}% over "
                f"n={band['n']}.",
                "Pre-register a minimum entry price (e.g. $0.10) as a separate strategy "
                "variant and compare on the same events; do not edit the live spec.",
                "directional")

    if not recs:
        add("no_actionable_signal",
            f"With {resolved} resolved signals no rule crossed its evidence bar.",
            "Keep collecting; re-run this ranking after the next settlement batch.",
            "n/a")
    return recs


def trend_vs_previous(payload: dict, history_path: str | Path | None = None) -> dict | None:
    """Compare this run with the most recent *different* published snapshot."""
    hist = _read_history(Path(history_path) if history_path is not None else None)
    prev = None
    for h in reversed(hist):
        if h.get("result_fingerprint") != payload["reproduce"]["result_fingerprint"]:
            prev = h
            break
    if prev is None:
        return None
    cur = payload["totals"]
    return {
        "previous_generated_at": prev.get("generated_at"),
        "resolved_delta": (cur["resolved"] or 0) - (prev.get("resolved") or 0),
        "pnl_delta_usd": round((cur["pnl_usd"] or 0.0) - (prev.get("pnl_usd") or 0.0), 4),
        "roi_previous": prev.get("roi"),
        "roi_current": cur["roi"],
        "win_rate_previous": prev.get("win_rate"),
    }


def render_markdown(payload: dict, trend: dict | None = None) -> str:
    t = payload["totals"]
    lines: list[str] = []
    lines += [
        "# SIGNAL ROI RANKING — the simple version",
        "",
        f"**Bottom line.** {payload['headline']}",
        "",
        f"_Generated {payload['generated_at']} by `savehumanity/signal_roi.py` "
        f"({payload['module']}). Inputs: `{payload['db']['path']}` "
        f"SHA-256 `{(payload['db']['sha256'] or 'n/a')[:16]}…`, "
        f"opened **{payload['db']['opened']}**. "
        f"Result fingerprint `{payload['reproduce']['result_fingerprint'][:16]}…`._",
        "",
        "## 1. How to read this in 60 seconds",
        "",
        "| Term | What it means on this page |",
        "|---|---|",
        "| **Signal** | One stored model recommendation: a ticker, a side, a price, a model "
        "probability, and the 10 validation-gate results. |",
        "| **ROI** | Net P&L ÷ money staked, for **one contract at the recorded price, held "
        "to verified settlement, net of the published taker fee**. Same rule for every row, "
        "so rows are comparable. |",
        "| **n** | Resolved signals in the row. `n` is never hidden and never guessed. |",
        "| **p** | Two-sided p-value. p<0.05 means the result is unlikely to be pure luck "
        "*if* the sample is the only evidence. |",
        "| **q (FDR)** | The same p-value after Benjamini-Hochberg correction within its own "
        "table. This is the one that survives the number of tables on the page, so it is what "
        "the verdict uses. |",
        "| **Verdict** | Plain-English label. `NO EVIDENCE` = too few resolved signals to "
        "say anything. `DIRECTIONAL` = hint only. `RANKED` = ≥30 resolved signals. |",
        "| **PENDING** | The event has not settled yet. These are a queue, not a zero. |",
        "",
        "One-line intuition: **a win pays `1 − price`, a loss costs `price`, and the fee is "
        "`0.07 × price × (1 − price)` per contract.** Everything below is that arithmetic, "
        "grouped different ways.",
        "",
        "## 2. The book, in one row",
        "",
    ]
    lines += _table(
        ["Resolved signals", "W / L", "Win rate", "Net P&L", "Staked", "ROI", "p",
         "Max drawdown", "Verdict"],
        [[t["resolved"], f"{t['wins']}/{t['losses']}",
          f"{t['win_rate'] * 100:.1f}%" if t["win_rate"] is not None else "—",
          _money(t["pnl_usd"]), _usd(t["staked_usd"]), _pct(t["roi"]),
          _num(t["p_value"]), _usd(t["max_drawdown_usd"]), t["verdict"]]])

    lines += [
        f"Universe: **{t['signals_total']} stored signals** → **{t['resolved']} resolved** "
        f"(scored), **{t['pending']} pending** (waiting on events), "
        f"**{t['excluded_synthetic']} excluded as synthetic fixtures**, "
        f"**{t['excluded_lookahead']} excluded for lookahead**, "
        f"**{t['excluded_bad_data']} excluded for bad data**.",
        "",
    ]
    c = t.get("calibration") or {}
    if c.get("n"):
        lines += [
            "### 2.1 Did the model beat the price?",
            "",
            "_The model's probability and the market's probability, both scored against what "
            "actually happened. `Edge vs market` = realized win rate minus mean market-implied "
            "probability; positive means the disagreement with the price was right._",
            "",
        ]
        lines += _table(
            ["Resolved n", "Mean model prob", "Mean market prob", "Realized win rate",
             "Edge vs market", "Brier model", "Brier market", "Log-loss model",
             "Log-loss market", "Blend beat market? (product, not independent)"],
            [[c["n"],
              f"{c['mean_model_prob'] * 100:.1f}%" if c["mean_model_prob"] is not None else "—",
              f"{c['mean_market_prob'] * 100:.1f}%" if c["mean_market_prob"] is not None else "—",
              f"{c['realized_win_rate'] * 100:.1f}%" if c["realized_win_rate"] is not None else "—",
              f"{c['edge_vs_market'] * 100:+.1f} pts" if c["edge_vs_market"] is not None else "—",
              f"{c['brier_model']:.4f}", f"{c['brier_market']:.4f}",
              f"{c['logloss_model']:.4f}", f"{c['logloss_market']:.4f}",
              "YES" if c.get("model_beat_market") else
              ("NO" if c.get("model_beat_market") is not None else "—")]])
    opp = t.get("one_position_per_event") or {}
    if opp:
        lines += [
            "### 2.2 One position per game (counterfactual, not realized trading)",
            "",
            "_The table above counts every signal, including both sides of the same game. "
            "A book holds at most one position per game, so these rows keep ONE signal per "
            "event, chosen without looking at the outcome: `first` = earliest signal; "
            "`max_edge` = largest ex-ante `model_prob − price` at signal time._",
            "",
        ]
        labels = {"first": "first signal per game", "max_edge": "largest ex-ante edge per game"}
        lines += _table(
            ["Policy", "Unique games", "Net PnL (1 contract)", "ROI", "ROI 95% CI (game bootstrap)",
             "p (game t-test)"],
            [[labels[k], v["unique_events"], _money(v["pnl_usd"]), _pct(v["roi"]),
              (f"[{_pct(v['roi_ci95'][0])}, {_pct(v['roi_ci95'][1])}]" if v["roi_ci95"][0] is not None else "—"),
              _num(v["p_value"], 4) if v["p_value"] is not None else "—"]
             for k, v in opp.items()])
    lines += [
        "> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.",
        "",
        "## 3. Strategies ranked by ROI",
        "",
        "_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._",
        "",
    ]
    lines += _group_table(payload["rankings"]["strategies"], "Strategy")

    lines += ["## 4. Do the validation gates help? (ROI by gates passed)", "",
              "_If gates work, ROI should rise with the number passed. This table is the "
              "test._", ""]
    lines += _group_table(payload["rankings"]["by_gate_count"], "Gates passed")

    lines += ["## 5. Did the trade/no-trade filter make the right calls?", "",
              "_`BET` rows are signals the system acted on; `REJECT` rows are the ones it "
              "declined. Comparing their hypothetical ROI shows whether the filter added "
              "value._", ""]
    lines += _group_table(payload["rankings"]["by_decision"], "Decision")

    lines += ["## 6. By category", ""]
    lines += _group_table(payload["rankings"]["by_category"], "Category")

    lines += ["## 7. Where the edge lives: ROI by entry price", "",
              "_Cheap contracts are lottery tickets: a winner returns many multiples, a "
              "loser costs the whole stake. This splits ROI by what was paid._", ""]
    lines += _group_table(payload["rankings"]["by_price_band"], "Entry price band",
                          show_rank=False)

    lines += ["## 8. Side and resolution source", "",
              "_Side sanity check, plus which resolver produced each outcome (S1 exchange "
              "resolution vs S3/S2 finals). If ROI depended on the source, that would be a "
              "red flag._", ""]
    lines += ["### 8a. Held side", ""]
    lines += _group_table(payload["rankings"]["by_side"], "Side")
    lines += ["### 8b. Resolution source", ""]
    lines += _group_table(payload["rankings"]["by_resolution_source"], "Source")

    lines += ["## 9. Best individual signals by ROI", "",
              "_Highest return per dollar staked. Note the bias: cheap winning longshots "
              "always top this table, so read §2 (P&L) alongside it._", ""]
    sig_rows = [[f"#{s['signal_id']}", f"`{s['ticker']}`", f"`{s['strategy_id']}`",
                 s["gates_passed"], f"${s['price_usd']:.2f}",
                 "WIN" if s["won"] else "LOSS", _money(s["pnl_usd"]), _pct(s["roi"])]
                for s in payload["rankings"]["signals"]]
    lines += _table(["Signal", "Ticker", "Strategy", "Gates", "Entry", "Outcome",
                     "Net P&L", "ROI"], sig_rows)

    lines += ["## 10. Worst individual signals by ROI", ""]
    sig_rows = [[f"#{s['signal_id']}", f"`{s['ticker']}`", f"`{s['strategy_id']}`",
                 s["gates_passed"], f"${s['price_usd']:.2f}",
                 "WIN" if s["won"] else "LOSS", _money(s["pnl_usd"]), _pct(s["roi"])]
                for s in payload["rankings"]["signals_worst"]]
    lines += _table(["Signal", "Ticker", "Strategy", "Gates", "Entry", "Outcome",
                     "Net P&L", "ROI"], sig_rows)

    lines += ["## 11. Which single gates discriminate?", "",
              "_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near "
              "zero is not adding information and is a candidate for redesign._", ""]
    gate_rows = []
    for g in payload["gate_diagnostics"]:
        gate_rows.append([f"`{g['gate']}`", g["n_passed"],
                          _pct(g["passed"]["roi"]), g["n_failed"],
                          _pct(g["failed"]["roi"]), _pct(g["roi_edge_when_passed"]),
                          g.get("note", "")])
    lines += _table(["Gate", "Passed n", "ROI when passed", "Failed n",
                     "ROI when failed", "ROI edge", "What the sample says"],
                    gate_rows)

    lines += ["## 12. Waiting in the queue (pending settlement)", "",
              "_These will enter the ranking automatically once their events resolve. "
              "Nothing here is scored as zero._", ""]
    lines += _table(["Category", "Pending signals", "Next close (UTC)"],
                    [[f"`{q['group']}`", q["n"], q.get("next_close_time") or "—"]
                     for q in payload["pending_queue"]])
    if payload["pending_reasons"]:
        lines += ["Pending reasons: " + ", ".join(
            f"`{k}` × {v}" for k, v in sorted(payload["pending_reasons"].items())), ""]

    lines += ["## 13. What is excluded, and why", ""]
    lines += _table(["Exclusion reason", "Signals"],
                    [[f"`{k}`", v] for k, v in sorted(payload["exclusions"].items())])
    lines += [
        "### 13.0 Where signalled markets exist vs where settled markets exist",
        "",
        "_`Settled markets in DB` counts exchange resolutions the system has ingested, "
        "whatever the category. A category with many settled markets but zero signals is "
        "where research could expand next; a category with signals but zero resolved ones "
        "is simply waiting on events._",
        "",
    ]
    lines += _table(
        ["Category", "Settled markets in DB", "Stored signals", "Resolved", "Pending",
         "Excluded", "State"],
        [[f"`{c['category']}`", c["settled_markets_in_db"], c["signals"], c["resolved"],
          c["pending"], c["excluded"], c["coverage_gap"]]
         for c in payload["category_coverage"]])
    lines += [
        "### 13.2 Can another category be researched *yet*?",
        "",
        "_A category ROI study needs two things per settled market: the verified result **and** "
        "a usable quote captured **before** that result existed. Without the second half you "
        "are reading the answer off the price, not backtesting. `Pre-close quotes` counts "
        "markets where both halves are present — that is the real research threshold._",
        "",
    ]
    lines += _table(
        ["Category", "Settled markets", "With a market row", "Usable quote",
         "Pre-close quote", "Usable %", "Research ready?"],
        [[f"`{c['category']}`", c["settled_markets"], c["with_market_row"],
          c["with_usable_quote"], c["with_pre_close_quote"],
          f"{c['usable_quote_pct']:.1f}%", c["research_ready"]]
         for c in payload["category_readiness"]])

    if trend:
        lines += [
            "## 13.1 Change since the previous snapshot",
            "",
            f"_Previous snapshot {trend['previous_generated_at']}._",
            "",
        ]
        lines += _table(
            ["Metric", "Previous", "Now", "Change"],
            [["Resolved signals", (t["resolved"] or 0) - trend["resolved_delta"],
              t["resolved"], f"{trend['resolved_delta']:+d}"],
             ["Net P&L", _money((t["pnl_usd"] or 0.0) - trend["pnl_delta_usd"]),
              _money(t["pnl_usd"]), _money(trend["pnl_delta_usd"])],
             ["ROI", _pct(trend["roi_previous"]), _pct(t["roi"]),
              _pct(None if (t["roi"] is None or trend["roi_previous"] is None)
                   else t["roi"] - trend["roi_previous"])],
             ["Win rate",
              f"{trend['win_rate_previous'] * 100:.1f}%"
              if trend["win_rate_previous"] is not None else "—",
              f"{t['win_rate'] * 100:.1f}%" if t["win_rate"] is not None else "—",
              "—"]])

    lines += [
        "## 14. Reproduce these exact numbers",
        "",
        "```bash",
        "python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints",
        "python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV",
        "python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic",
        "```",
        "",
        "Every number below can be re-derived by hand from `data/roi/"
        "signal_roi_latest.csv` with the formula in §1 and the fee table.",
        "",
        f"- Input fingerprint: `{payload['reproduce']['input_fingerprint']}`",
        f"- Result fingerprint: `{payload['reproduce']['result_fingerprint']}`",
        f"- DB SHA-256: `{payload['db']['sha256'] or 'not available (in-process connection)'}`",
        f"- Resolution sources in force: `{', '.join(payload['resolution_sources'])}`",
        "- The analysis opens the DB **read-only**, uses no network, and has no random "
        "component, so the same signals always yield the same fingerprints.",
        "- `--verify` compares the two **fingerprints** (pass/fail). The DB file hash is "
        "reported too but is informational: the canonical DB gains price ticks and ledger "
        "rows between runs, so its bytes change while the ranked signals do not.",
        "",
        "## 15. Known limits of this page",
        "",
        "- Outcomes come from the frozen resolver, so a signal settles here exactly when it "
        "settles there. Disagreement between the two would be a bug, not a nuance.",
        "- 1-contract sizing answers \"is there edge?\", not \"what would the bankroll have "
        "done?\" The staking-ladder answer lives in `reports/STRATEGY_LEADERBOARD.md`.",
        "- Fees use the published taker schedule; maker fills would be cheaper, so net ROI "
        "here is conservative for resting orders.",
        "- ≥30 resolved signals is a low bar for significance. Treat `RANKED` as \"worth "
        "another look\", never as a green light to scale.",
        "- Unpaired comparisons (BET vs REJECT) are indicative only; a paired test is on the "
        "next-session list.",
        "",
        "## 16. What this sample implies — next experiments (auto-generated)",
        "",
        "_Each row states the numbers it read and is **PROPOSED only**: no frozen "
        "pre-registration, threshold or staking rule is changed by this page. Unsuccessful "
        "experiments belong in `SUGGESTIONS_AND_CHANGES.md` with their result._",
        "",
    ]
    rec_rows = [[i, f"`{r['rule']}`", r["finding"], r["proposal"], r["evidence_strength"]]
                for i, r in enumerate(payload.get("recommendations") or [], 1)]
    lines += _table(["#", "Rule", "What the data says", "Proposed next step", "Evidence"],
                    rec_rows)
    return "\n".join(lines)


def explain(payload: dict, signal_id: int) -> str:
    """Trace one signal end to end — every number on the page, by hand.

    This is the "simple to understand" contract taken to a single row: given the
    signal id printed in the report, the reader gets the price paid, the fee, the
    stake, the outcome and its resolver evidence, the gate results, and the
    aggregate line the row feeds into.
    """
    rows = payload["rankings"].get("signals_all") or []
    row = next((r for r in rows if r["signal_id"] == signal_id), None)
    if row is None:
        buckets = {}
        return (f"Signal #{signal_id} has no verified outcome in this run, so it has no ROI.\n"
                f"Universe: {payload['totals']['signals_total']} signals, "
                f"{payload['totals']['resolved']} resolved, "
                f"{payload['totals']['pending']} pending, "
                f"{payload['totals']['excluded_synthetic']} synthetic, "
                f"{payload['totals']['excluded_lookahead']} lookahead, "
                f"{payload['totals']['excluded_bad_data']} bad data.\n"
                "Pending signals enter the ranking automatically once they settle.")
    gates = row.get("gates_passed"), row.get("gates_total")
    price, fee, stake = row["price_usd"], row["fee_usd"], row["stake_usd"]
    lines = [
        f"# Signal #{signal_id} — {row['ticker']}",
        "",
        f"_{payload['module']} · resolution source `{row.get('resolution_source')}` · "
        f"evidence {time_stamp(row['evidence_ts']) if row.get('evidence_ts') else 'n/a'} · "
        f"signal {time_stamp(row['signal_ts']) if row.get('signal_ts') else 'n/a'}_",
        "",
        "## The arithmetic",
        "",
        "| Step | Value |",
        "|---|---|",
        f"| Side held | `{row['side']}` |",
        f"| Price paid per contract | ${price:.4f} |",
        f"| Taker fee per contract | ${fee:.6f} |",
        f"| Stake (price + fee) | ${stake:.6f} |",
        f"| Outcome | {'WIN' if row['won'] else 'LOSS'} |",
        f"| Net P&L per contract | ${row['pnl_usd']:+.6f} |",
        f"| ROI on stake | {row['roi'] * 100:+.2f}% |",
        f"| Calculation | {'(1 - ' + format(price, '.4f') + ') - ' + format(fee, '.6f') if row['won'] else '-(' + format(price, '.4f') + ') - ' + format(fee, '.6f')} |",
        "",
        "## The signal",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Strategy | `{row['strategy_id']}` |",
        f"| Category | `{row['category']}` |",
        f"| Decision at the time | `{row['decision']}` |",
        f"| Gates passed | {gates[0]}/{gates[1] or 10} |",
        f"| Model probability | {row['model_prob'] if row['model_prob'] is not None else '—'} |",
        f"| Market probability | {row['market_prob'] if row['market_prob'] is not None else '—'} |",
        "",
        "## The aggregates this row feeds",
        "",
        "| Table | Row | n | ROI | q (FDR) | Verdict |",
        "|---|---|---|---|---|---|",
    ]
    band = _price_band(float(price))
    membership = [
        ("strategies", row["strategy_id"]),
        ("by_gate_count", f"{gates[0]}/{gates[1] or 10}"),
        ("by_decision", row["decision"]),
        ("by_category", row["category"]),
        ("by_price_band", band),
        ("by_side", (row["side"] or "yes").lower()),
    ]
    for table, key in membership:
        for agg in payload["rankings"].get(table, []):
            if agg["group"] == key:
                lines.append(f"| `{table}` | `{key}` | {agg['n']} | {_pct(agg['roi'])} | "
                             f"{_num(agg.get('q_value'))} | {agg['verdict']} |")
                break
    lines += [
        "",
        "## Reproduce",
        "",
        "```bash",
        f"python3 -m savehumanity.signal_roi --explain {signal_id}",
        "python3 -m savehumanity.signal_roi --verify",
        "```",
        "",
        f"Input fingerprint `{payload['reproduce']['input_fingerprint']}` · "
        f"result fingerprint `{payload['reproduce']['result_fingerprint']}`",
        "",
    ]
    return "\n".join(lines)


CSV_COLUMNS = ("signal_id", "ticker", "strategy_id", "category", "side", "decision",
               "gates_passed", "gates_total", "model_prob", "market_prob", "price_usd",
               "fee_usd", "stake_usd", "won", "pnl_usd", "roi", "resolution_source",
               "evidence_ts", "signal_ts")


def write_csv(payload: dict, path: str | Path) -> dict:
    """Every resolved signal as CSV — the same numbers, openable in a spreadsheet."""
    import csv as _csv
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = payload["rankings"].get("signals_all") or []
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = _csv.DictWriter(fh, fieldnames=list(CSV_COLUMNS), extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in CSV_COLUMNS})
    return {"csv": str(path), "rows": len(rows),
            "result_fingerprint": payload["reproduce"]["result_fingerprint"]}


def render_brief(payload: dict) -> str:
    """The 20-line version: the answer, the top rows, one next step, one command.

    Written for someone who will not read a 15-section report. Every number here
    is identical to the full page — this is a projection of the same payload, not
    a second analysis.
    """
    t = payload["totals"]
    lines = [
        "# ROI — bottom line",
        "",
        payload["headline"],
        "",
        "| Resolved | Pending | Excluded (synth/lookahead/bad) | Net P&L | Staked | ROI | p | Verdict |",
        "|---|---|---|---|---|---|---|---|",
        f"| {t['resolved']} | {t['pending']} | {t['excluded_synthetic']}/"
        f"{t['excluded_lookahead']}/{t['excluded_bad_data']} | {_money(t['pnl_usd'])} | "
        f"{_usd(t['staked_usd'])} | {_pct(t['roi'])} | {_num(t['p_value'])} | "
        f"{t['verdict']} |",
        "",
        "## Strategies by ROI",
        "",
    ]
    strat = payload["rankings"]["strategies"][:5]
    if strat:
        lines += ["| # | Strategy | n | ROI | Verdict |", "|---|---|---|---|---|"]
        lines += [f"| {r['rank']} | `{r['group']}` | {r['n']} | {_pct(r['roi'])} | {r['verdict']} |"
                  for r in strat]
    else:
        lines.append("_No strategy has a verified outcome yet._")
    lines += ["", "## Best individual signals (per-dollar ROI)", "",
              "| Signal | Ticker | Entry | Outcome | Net P&L | ROI |",
              "|---|---|---|---|---|---|"]
    sigs = payload["rankings"]["signals"][:5]
    if sigs:
        lines += [f"| #{r['signal_id']} | `{r['ticker']}` | ${r['price_usd']:.2f} | "
                  f"{'WIN' if r['won'] else 'LOSS'} | {_money(r['pnl_usd'])} | {_pct(r['roi'])} |"
                  for r in sigs]
    else:
        lines.append("| — | _no resolved signals_ | — | — | — | — |")
    lines += ["", "## The single most important next step", ""]
    recs = payload.get("recommendations") or []
    if recs:
        lines.append(f"**{recs[0]['rule']}** — {recs[0]['finding']}  \n"
                     f"_Proposed:_ {recs[0]['proposal']} ({recs[0]['evidence_strength']}, "
                     "nothing changed)")
    lines += [
        "",
        "## Verify it yourself",
        "",
        "```bash",
        "python3 -m savehumanity.signal_roi --verify        # RECOMPUTES and compares",
        "python3 -m savehumanity.signal_roi --explain <id>  # trace one row by hand",
        "```",
        "",
        f"_Full method, every table and the exclusions: `reports/SIGNAL_ROI_RANKING.md`. "
        f"Result fingerprint `{payload['reproduce']['result_fingerprint'][:16]}…`. "
        f"Rule: 1 contract at the recorded price, held to verified settlement, net of the "
        f"published taker fee._",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# persistence + verify
# ---------------------------------------------------------------------------
def _read_history(path: Path | None = None) -> list[dict]:
    path = Path(path) if path is not None else HISTORY
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def append_history(payload: dict, path: Path | None = None) -> bool:
    """Append a compact snapshot; an unchanged result fingerprint never appends twice."""
    path = Path(path) if path is not None else HISTORY
    path.parent.mkdir(parents=True, exist_ok=True)
    seen = {h.get("result_fingerprint") for h in _read_history(path)}
    fp = payload["reproduce"]["result_fingerprint"]
    if fp in seen:
        return False
    t = payload["totals"]
    entry = {
        "generated_at": payload["generated_at"],
        "input_fingerprint": payload["reproduce"]["input_fingerprint"],
        "result_fingerprint": fp,
        "db_sha256": payload["db"]["sha256"],
        "resolved": t["resolved"], "pending": t["pending"],
        "pnl_usd": t["pnl_usd"], "staked_usd": t["staked_usd"], "roi": t["roi"],
        "win_rate": t["win_rate"], "p_value": t["p_value"],
        "strategies": [{"group": s["group"], "n": s["n"], "roi": s["roi"],
                        "verdict": s["verdict"]}
                       for s in payload["rankings"]["strategies"]],
    }
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    return True


def write_outputs(payload: dict, json_path: str | Path = OUT_JSON,
                  md_path: str | Path = OUT_MD,
                  history_path: str | Path | None = None,
                  brief_path: str | Path | None = None) -> dict:
    json_path, md_path = Path(json_path), Path(md_path)
    # History lives next to the payload unless told otherwise. This keeps a test
    # or a dry run that writes to a temp directory from appending to the repo's
    # real snapshot log (a pollution bug caught in this session's own test run).
    history = (Path(history_path) if history_path is not None
               else json_path.parent / "signal_roi_history.jsonl")
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    trend = trend_vs_previous(payload, history)
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(payload, trend), encoding="utf-8")
    # brief_path defaults to None on purpose: a caller that passes only json/md
    # (tests, the pipeline) must never have fixture numbers written into
    # reports/ROI_BOTTOM_LINE.md in the repo. Same trap as history_path.
    brief = None
    if brief_path is not None:
        bp = Path(brief_path)
        bp.parent.mkdir(parents=True, exist_ok=True)
        bp.write_text(render_brief(payload), encoding="utf-8")
        brief = str(bp)
    appended = append_history(payload, history)
    return {"json": str(json_path), "markdown": str(md_path), "brief": brief,
            "history_appended": appended}


def verify(json_path: str | Path = OUT_JSON,
           db_path: str | Path = DEFAULT_DB,
           finals_db_path: str | Path | None = DEFAULT_FINALS_DB) -> dict:
    """Recompute from the DB and compare with the published payload.

    The pass/fail contract is the two *fingerprints*: the exact signal rows
    consumed (``input``) and the exact numbers produced (``result``). Those are
    the claim "these numbers follow from this data".

    ``db_sha256`` is reported but is NOT part of ``ok``. The canonical DB gains a
    price tick every poll cycle and a ledger row every run, so its file hash
    legitimately changes while the signals and their outcomes do not. Gating on
    it would make verification fail for reasons that have nothing to do with the
    ranking — a false negative that would train everyone to ignore the check.
    """
    json_path = Path(json_path)
    if not json_path.exists():
        return {"ok": False, "reason": f"published payload missing: {json_path}"}
    published = json.loads(json_path.read_text())
    fresh = build(db_path, finals_db_path,
                  sources=tuple(published.get("resolution_sources") or DEFAULT_SOURCES))
    fingerprints = {
        "input_fingerprint": (published["reproduce"]["input_fingerprint"],
                              fresh["reproduce"]["input_fingerprint"]),
        "result_fingerprint": (published["reproduce"]["result_fingerprint"],
                               fresh["reproduce"]["result_fingerprint"]),
    }
    db_check = (published["db"]["sha256"], fresh["db"]["sha256"])
    return {
        "ok": all(a == b for a, b in fingerprints.values()),
        "checks": {k: {"published": a, "recomputed": b, "match": a == b}
                   for k, (a, b) in fingerprints.items()},
        "db_sha256": {
            "published": db_check[0],
            "recomputed": db_check[1],
            "match": db_check[0] == db_check[1],
            "note": ("informational: the DB gains ticks/ledger rows between runs; "
                     "the fingerprints above are the pass/fail contract"),
        },
        "published_generated_at": published.get("generated_at"),
        "module": MODULE_VERSION,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Rank signals by ROI — simple, reproducible, one command.")
    ap.add_argument("--db", default=str(DEFAULT_DB), help="canonical SQLite DB")
    ap.add_argument("--finals-db", default=str(DEFAULT_FINALS_DB),
                    help="optional finals DB (ESPN) for the S2 resolver")
    ap.add_argument("--json", default=str(OUT_JSON), help="payload output path")
    ap.add_argument("--md", default=str(OUT_MD), help="markdown report output path")
    ap.add_argument("--history", default=None,
                    help="snapshot log path (default: alongside --json)")
    ap.add_argument("--brief", default=None,
                    help="20-line bottom-line page (default: next to --md; "
                         "'' to skip)")
    ap.add_argument("--top", type=int, default=15, help="individual signals per table")
    ap.add_argument("--no-finals", action="store_true",
                    help="recompute with exchange resolutions only (S1)")
    ap.add_argument("--verify", action="store_true",
                    help="recompute and compare against the published payload")
    ap.add_argument("--print", dest="print_md", action="store_true",
                    help="print the markdown instead of writing files")
    ap.add_argument("--explain", type=int, metavar="SIGNAL_ID", default=None,
                    help="trace one signal's arithmetic, gates and aggregates")
    ap.add_argument("--csv", default=None,
                    help="CSV path for the resolved-signal table "
                         "(default: alongside --json)")
    args = ap.parse_args(argv)

    if args.verify:
        result = verify(args.json, args.db, None if args.no_finals else args.finals_db)
        print(json.dumps(result, indent=2, sort_keys=True))
        if not result["ok"]:
            print("REPRODUCTION MISMATCH", file=sys.stderr)
            return 1
        print("REPRODUCTION MATCH")
        return 0

    payload = build(args.db, None if args.no_finals else args.finals_db,
                    sources=("resolutions",) if args.no_finals else DEFAULT_SOURCES,
                    top_signals=args.top)
    if args.explain is not None:
        print(explain(payload, args.explain))
        return 0
    if args.print_md:
        print(render_markdown(payload, trend_vs_previous(payload)))
        return 0
    # The brief must follow whichever directory the report went to: a caller who
    # redirects --md into a temp dir (tests, experiments) must not have the
    # published page in the repo rewritten with their numbers.
    if args.brief is None:
        brief_path = Path(args.md).parent / "ROI_BOTTOM_LINE.md"
    else:
        brief_path = Path(args.brief) if args.brief else None
    written = write_outputs(payload, args.json, args.md, args.history, brief_path)
    # The spreadsheet view ships by default next to the payload: same rows, same
    # fingerprints, openable without a Python install.
    csv_path = args.csv if args.csv else str(Path(args.json).with_suffix(".csv"))
    written.update(write_csv(payload, csv_path))
    t = payload["totals"]
    print(f"{payload['headline']}")
    print(f"resolved={t['resolved']} pending={t['pending']} "
          f"roi={t['roi']} p={t['p_value']} -> {written['markdown']}")
    print(f"result_fingerprint={payload['reproduce']['result_fingerprint']}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
