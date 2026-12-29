"""Canonical ROI ranking — the ONE simple, reproducible answer to
"which signals / gate configurations make money, ranked by ROI?"

Session arena/e521ce73-savehumanity ("Kalshi github 4.0"). Before this module
the repo carried several overlapping ROI numbers that were easy to confuse:

1. **Model-implied ("expected") ROI** — gate_tournament leaderboard
   (``data/strategy_leaderboard__sh4b843912.json``): expected profit if the
   frozen model probabilities were exactly right. A *prediction*, computed
   before any outcome. Top value there: +107.61%.
2. **Realized ROI** — settlement_replay__sh5b82e809: money actually made/
   lost when settled signals are replayed through the real 1-unit staking
   ladder at real resolutions. The *only* ground truth. Top distinct book:
   +22.67% on n=9 bets, p=0.65 — not significant.
3. **Recorded demo-trade PnL** — the ``trades`` table: what the demo book
   booked on early exits (2 closed trades, -$0.59). A different thing again
   (exits, not hold-to-settlement).

This module recomputes (2) directly from the canonical DB in one pass and
ranks, in plain language:

* every distinct settled signal (one row per ticker+side, earliest first)
  by realized ROI — plus its ex-ante EV rank, so predictive vs descriptive
  ranking is visible side by side;
* the frozen 144-config gate grid, **deduplicated by bet-set fingerprint**
  (144 configs collapse to a handful of distinct books — ranking all 144
  would be ranking the same bets 16-104 times);
* breakdowns by strategy, category, gate-pass count, entry-price bucket and
  EV sign — all from the same settled pool, all with n and confidence flags.

Definitions (frozen here, used everywhere in the outputs):
  ROI%            = 100 * total_net_pnl / total_cost   (fees ASSUMED at
                    Config.fee_rate on price*(1-price), as in the replay)
  net $/contract  = stake-free 1-contract net (win ? 1-price : -price) - fee
  EV/contract     = model_prob - price - fee  (ex-ante, before outcome)
Fees are an assumption, labeled ASSUMED; gross is always shown next to net.

Nothing writes to the DB (read-only connection). Reproduce with::

    python -m savehumanity.roi_ranking                # rebuild all outputs
    python -m savehumanity.roi_ranking --check        # verify stored outputs

``--check`` recomputes from the DB and diffs every number against
``data/roi_ranking.json`` (timestamps excluded); exit 1 on any drift.
Bootstrap CIs use a fixed seed (42) so reruns are byte-stable.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sqlite3
import statistics
import time
from pathlib import Path

from .config import Config
from .gate_tournament import load_signals, signal_qualifies
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    frozen_grid,
    resolve_signal,
    stake_bet,
    summarize_bets,
)

VERSION = "roi-ranking-v1"
BOOTSTRAP_N = 2000
BOOTSTRAP_SEED = 42
MIN_RANKABLE_N = 20          # settled bets before a book can be called RANKABLE
SOURCES = ("resolutions", "finals")   # S1 > S3 > S2, frozen in replay spec v2


# ---------------------------------------------------------------------------
# small pure helpers (unit-tested)
# ---------------------------------------------------------------------------

def roi_pct(net: float, cost: float) -> float | None:
    return round(100.0 * net / cost, 2) if cost and cost > 0 else None


def wilson_ci(wins: int, n: int, z: float = 1.959964) -> tuple[float | None, float | None]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        return None, None
    p = wins / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def bootstrap_roi_ci(bets: list[dict], n_boot: int = BOOTSTRAP_N,
                     seed: int = BOOTSTRAP_SEED) -> list[float | None]:
    """Deterministic bootstrap 95% CI for ROI% (resample bets w/ replacement)."""
    rows = [(b["net_pnl_usd"], b["cost_usd"]) for b in bets if b.get("cost_usd", 0) > 0]
    if len(rows) < 2:
        return [None, None]
    rng = random.Random(seed)
    vals = []
    for _ in range(n_boot):
        net = cost = 0.0
        for _i in range(len(rows)):
            dn, dc = rows[rng.randrange(len(rows))]
            net += dn
            cost += dc
        if cost > 0:
            vals.append(100.0 * net / cost)
    if not vals:
        return [None, None]
    vals.sort()
    return [round(vals[int(0.025 * (len(vals) - 1))], 2),
            round(vals[int(0.975 * (len(vals) - 1))], 2)]


def bet_fingerprint(bets: list[dict]) -> tuple:
    """Identity of a book = the sorted signal ids it bets. Configs sharing a
    fingerprint make identical bets and MUST be ranked once, not per config."""
    return tuple(sorted(b["signal_id"] for b in bets))


def price_bucket(px: float) -> str:
    if px < 0.10:
        return "<$0.10"
    if px < 0.30:
        return "$0.10-$0.29"
    if px < 0.50:
        return "$0.30-$0.49"
    if px < 0.70:
        return "$0.50-$0.69"
    return "$0.70+"


def dedup_signals(rows: list[dict]) -> list[dict]:
    """One row per (ticker, side): the EARLIEST signal (lowest id). Later
    re-emissions of the same bet are duplicates, kept only in the CSV audit."""
    seen: dict[tuple, dict] = {}
    for r in sorted(rows, key=lambda x: x["id"]):
        seen.setdefault((r["ticker"], r["side"]), r)
    return sorted(seen.values(), key=lambda x: x["id"])


def _group_stats(rows: list[dict], key_fn) -> list[dict]:
    """Realized stats for a group of settled signal rows (1-contract basis,
    stake-free, so groups are comparable regardless of ladder sizing)."""
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(str(key_fn(r)), []).append(r)
    out = []
    for k in sorted(groups):
        part = groups[k]
        wins = sum(1 for r in part if r["win"])
        net_pc = [r["net_pc_1contract"] for r in part]
        cost1 = sum(r["price_usd"] for r in part)
        net1 = sum(net_pc)
        lo, hi = wilson_ci(wins, len(part))
        n_games = len({r.get("game_id") for r in part})
        out.append({
            "group": k, "n": len(part), "wins": wins,
            "n_distinct_games": n_games,
            "win_rate": round(wins / len(part), 4) if part else None,
            "win_rate_ci95": [lo, hi],
            "net_pnl_1contract_usd": round(net1, 2),
            "roi_1contract_pct": roi_pct(net1, cost1),
            "mean_net_pc": round(statistics.fmean(net_pc), 4) if part else None,
            "mean_ev_pc": round(statistics.fmean(r["ev_pc"] for r in part), 4) if part else None,
            # Signals repeat across cycles and both legs of a game are emitted,
            # so raw signal n overstates evidence: require games too.
            "reliable": "YES" if (len(part) >= MIN_RANKABLE_N and n_games >= 10)
                        else "NO - small n, do not trust",
        })
    return out


def category_coverage(db_path: str | Path, settled: list[dict]) -> list[dict]:
    """Evidence frontier per market category: how much market/resolution
    data exists vs how many signals/trades/settlements the strategies have
    actually produced there. Categories with markets+resolutions but zero
    signals are the expansion frontier (no model coverage yet, so no ROI
    claim is possible there). Read-only."""
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    try:
        def _counts(sql):
            return {str(k): int(v) for k, v in conn.execute(sql)}
        markets = _counts("SELECT COALESCE(category,'UNKNOWN'), COUNT(*) FROM markets GROUP BY 1")
        resolutions = _counts(
            "SELECT COALESCE(category,'UNKNOWN'), COUNT(*) FROM market_resolutions GROUP BY 1")
        signals = _counts(
            "SELECT COALESCE(m.category,'UNMATCHED'), COUNT(*) FROM signals s "
            "LEFT JOIN markets m ON m.ticker = s.ticker "
            "WHERE s.ticker NOT LIKE '%SEED%' GROUP BY 1")
        pending = _counts(
            "SELECT COALESCE(m.category,'UNMATCHED'), COUNT(DISTINCT s.ticker) "
            "FROM signals s LEFT JOIN markets m ON m.ticker = s.ticker "
            "LEFT JOIN market_resolutions r ON r.ticker = s.ticker "
            "WHERE s.ticker NOT LIKE '%SEED%' AND r.ticker IS NULL GROUP BY 1")
        trades = _counts(
            "SELECT COALESCE(category,'UNKNOWN'), COUNT(*) FROM trades GROUP BY 1")
    finally:
        conn.close()
    settled_by_cat: dict[str, int] = {}
    for r in settled:
        settled_by_cat[r["category"]] = settled_by_cat.get(r["category"], 0) + 1
    cats = sorted(set(markets) | set(resolutions) | set(signals)
                  | set(settled_by_cat) | set(trades))
    return [{
        "category": c,
        "markets": markets.get(c, 0),
        "resolutions": resolutions.get(c, 0),
        "signals_nonseed": signals.get(c, 0),
        "settled_signals": settled_by_cat.get(c, 0),
        "pending_distinct_tickers": pending.get(c, 0),
        "trades": trades.get(c, 0),
    } for c in cats]


# ---------------------------------------------------------------------------
# core computation (DB-bound)
# ---------------------------------------------------------------------------

def load_settled(db_path: str | Path, base: Config | None = None) -> dict:
    """Load signals, resolve settlements (S1>S3>S2), enrich each settled
    signal with stake-free and ladder-stake realized numbers. Read-only."""
    base = base or Config()
    db_path = Path(db_path)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        root = Path(__file__).resolve().parents[1]
        finals_db = root / "data/savehumanity.sqlite3"
        ctx = build_settlement_index(
            conn, finals_db if finals_db.exists() else None, want_finals=True)
        cats = {}
        for r in conn.execute("SELECT ticker, category, league FROM markets"):
            cats[r["ticker"]] = (r["category"], r["league"])
    finally:
        conn.close()

    counts: dict[str, int] = {"signals_total": len(signals)}
    settled: list[dict] = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=SOURCES, seed_exclude=True)
        counts[status] = counts.get(status, 0) + 1
        if status != "settled":
            continue
        if not (sig.get("price_usd") is not None and 0.0 < float(sig["price_usd"]) < 1.0):
            counts["bad_price"] = counts.get("bad_price", 0) + 1
            continue
        px = float(sig["price_usd"])
        win = bool(detail["win"])
        fee = fee_per_contract(px, base.fee_rate)
        gross_pc = (1.0 if win else 0.0) - px
        category, league = cats.get(sig["ticker"], (None, None))
        gates = sig.get("gates") or {}
        row = dict(sig)
        row.update({
            "win": win, "source": detail.get("source"),
            "evidence_ts": detail.get("evidence_ts"),
            "category": category or league or "UNKNOWN",
            "league": league,
            "gates_passed": sum(1 for v in gates.values() if v),
            "gates_total": len(gates),
            "fee_pc": round(fee, 6),
            "gross_pc_1contract": round(gross_pc, 6),
            "net_pc_1contract": round(gross_pc - fee, 6),
            "ev_pc": round(float(sig["ev_per_contract"]), 6)
                     if sig.get("ev_per_contract") is not None else None,
            "price_bucket": price_bucket(px),
        })
        settled.append(row)
    return {"settled": settled, "counts": counts, "db_path": str(db_path)}


def rank_signals(settled: list[dict], base: Config | None = None) -> dict:
    """Rank distinct (ticker, side) signals by realized ROI.

    Primary basis = stake-free 1-contract ROI (net $/contract ÷ entry price)
    so EVERY distinct settled signal is ranked on the same footing. The
    ladder-stake columns (what the real 1-unit system would have risked)
    are shown alongside; they are None for signals below the first priced
    tier, which receive no stake. For stakeable signals the two ROIs differ
    only through whole-cent limit rounding, a built-in sanity check.
    """
    base = base or Config()
    dedup = dedup_signals(settled)
    # ex-ante EV rank (before outcomes): highest EV first
    by_ev = sorted(dedup, key=lambda r: (-(r["ev_pc"] or -9), r["id"]))
    ev_rank = {r["id"]: i + 1 for i, r in enumerate(by_ev)}

    rows = []
    for r in dedup:
        bet = stake_bet(r, r["win"], base)  # None when ladder tiers price 0 units
        rows.append({
            "signal_id": r["id"], "ticker": r["ticker"], "side": r["side"],
            "game_id": r.get("game_id"), "strategy_id": r["strategy_id"],
            "category": r["category"], "ts": r["ts"],
            "model_prob": round(float(r["model_prob"]), 4),
            "price_usd": r["price_usd"],
            "ev_per_contract": r["ev_pc"],
            "ev_rank_exante": ev_rank[r["id"]],
            "gates_passed": f"{r['gates_passed']}/{r['gates_total']}",
            "outcome": "WIN" if r["win"] else "LOSS",
            "win": r["win"], "source": r["source"],
            # ladder-stake columns (None = below first priced tier, no stake)
            "units": bet["units"] if bet else None,
            "tier": bet["tier"] if bet else None,
            "contracts": bet["contracts"] if bet else None,
            "cost_usd": bet["cost_usd"] if bet else None,
            "gross_pnl_usd": bet["gross_pnl_usd"] if bet else None,
            "fee_usd": bet["fee_usd"] if bet else None,
            "net_pnl_usd": bet["net_pnl_usd"] if bet else None,
            "net_pc_ladder": bet["net_pc"] if bet else None,
            "net_pc_1contract": r["net_pc_1contract"],
            "roi_pct": roi_pct(bet["net_pnl_usd"], bet["cost_usd"]) if bet else None,
            "roi_1contract_pct": roi_pct(r["net_pc_1contract"], r["price_usd"]),
            "stored_decision": r.get("decision"),
        })
    # Primary signal ranking: stake-free 1-contract ROI so EVERY distinct
    # settled signal is ranked (ladder ROI exists only for stakeable signals).
    rows.sort(key=lambda x: (-(x["roi_1contract_pct"] if x["roi_1contract_pct"] is not None else -1e9),
                             -x["net_pc_1contract"], x["signal_id"]))
    for i, row in enumerate(rows, 1):
        row["realized_roi_rank"] = i
    return {"rows": rows, "n_settled_signals": len(settled),
            "n_distinct_signals": len(dedup)}


def rank_configs(settled: list[dict], base: Config | None = None) -> dict:
    """Frozen 144-config grid on settled signals, deduplicated by bet-set.

    Returns distinct books only (one row per fingerprint), each listing how
    many of the 144 configs collapse into it. Ranking key mirrors the frozen
    replay: STABLE first, then net PnL. ROI% is reported but a book is only
    RANKABLE with >= MIN_RANKABLE_N settled bets.
    """
    base = base or Config()
    ts_all = sorted(float(s["ts"]) for s in settled if s.get("ts") is not None)
    median_ts = statistics.median(ts_all) if ts_all else None
    settle_ts = {s["id"]: s.get("evidence_ts") for s in settled}
    alpha = 0.05 / 144

    books: dict[tuple, dict] = {}
    n_configs = 0
    for cfg in frozen_grid():
        n_configs += 1
        rows = [s for s in settled if signal_qualifies(s, cfg)]
        bets = [b for b in (stake_bet(r, r["win"], base) for r in rows) if b]
        fp = bet_fingerprint(bets)
        if fp in books:
            books[fp]["configs"].append(cfg.name)
            continue
        summ = summarize_bets(bets, median_ts, settle_ts)
        summ.update({
            "config": cfg.name, "description": cfg.describe(),
            "required_passes": cfg.required_passes,
            "hard_gates": list(cfg.hard_gates),
            "min_ev_usd": cfg.min_ev_usd,
            "max_disagreement": cfg.max_disagreement,
            "min_entry_price_usd": cfg.min_entry_price_usd,
            "configs": [cfg.name],
            "signal_ids": list(fp),
            "roi_ci95_bootstrap_pct": bootstrap_roi_ci(bets),
            "significant_bonferroni": bool(
                summ["p_value"] is not None and summ["p_value"] < alpha),
        })
        books[fp] = summ

    distinct = []
    for summ in books.values():
        n = summ["n_bets"]
        summ["n_configs_merged"] = len(summ["configs"])
        summ["representative_configs"] = summ.pop("configs")[:3]
        summ["tier"] = ("RANKABLE" if n >= MIN_RANKABLE_N and summ["stable"]
                        and summ["significant_bonferroni"]
                        else "PROVISIONAL - do not promote")
        distinct.append(summ)
    distinct.sort(key=lambda r: (0 if r["stable"] else 1,
                                 -(r["total_net_pnl_usd"] or 0.0),
                                 -(r["n_bets"] or 0)))
    for i, r in enumerate(distinct, 1):
        r["distinct_book_rank"] = i
    return {"books": distinct, "n_configs_tested": n_configs,
            "n_distinct_books": len(distinct), "bonferroni_alpha": alpha}


def build_payload(db_path: str | Path, base: Config | None = None) -> dict:
    base = base or Config()
    loaded = load_settled(db_path, base)
    settled = loaded["settled"]
    sig = rank_signals(settled, base)
    cfg = rank_configs(settled, base)

    # stored-BET baseline (what the live system actually emitted), ladder stakes
    ts_all = sorted(float(s["ts"]) for s in settled if s.get("ts") is not None)
    median_ts = statistics.median(ts_all) if ts_all else None
    settle_ts = {s["id"]: s.get("evidence_ts") for s in settled}
    stored_bets = [b for b in (stake_bet(r, r["win"], base) for r in settled
                               if r.get("decision") == "BET") if b]
    stored = summarize_bets(stored_bets, median_ts, settle_ts)
    stored["roi_ci95_bootstrap_pct"] = bootstrap_roi_ci(stored_bets)

    # recorded demo trades (booked exits) — kept separate, never blended
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        trows = [dict(r) for r in conn.execute(
            "SELECT status, pnl_usd, contracts, price_usd FROM trades")]
    finally:
        conn.close()
    closed = [t for t in trows if (t["status"] or "").lower() in ("closed", "settled")
              and t["pnl_usd"] is not None]
    rec_cost = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0) for t in closed)
    rec_pnl = sum(float(t["pnl_usd"]) for t in closed)
    recorded = {"n_closed": len(closed), "n_trades_total": len(trows),
                "cost_usd": round(rec_cost, 2), "pnl_usd": round(rec_pnl, 2),
                "roi_pct": roi_pct(rec_pnl, rec_cost)}

    # calibration (settled signals): Brier model vs market
    def _brier(key):
        vals = [(float(r[key]) - (1.0 if r["win"] else 0.0)) ** 2
                for r in settled if r.get(key) is not None]
        return round(statistics.fmean(vals), 4) if vals else None
    calibration = {"n": len(settled), "brier_model": _brier("model_prob"),
                   "brier_market": _brier("market_prob")}

    breakdowns = {
        "by_strategy": _group_stats(settled, lambda r: r["strategy_id"]),
        "by_category": _group_stats(settled, lambda r: r["category"]),
        "by_gates_passed": _group_stats(settled, lambda r: str(r["gates_passed"])),
        "by_price_bucket": _group_stats(settled, lambda r: r["price_bucket"]),
        "by_ev_sign": _group_stats(
            settled, lambda r: "EV>0" if (r["ev_pc"] or 0) > 0 else "EV<=0"),
        "by_stored_decision": _group_stats(settled, lambda r: r.get("decision") or "?"),
    }

    best = cfg["books"][0] if cfg["books"] else None
    any_sig = any(b["significant_bonferroni"] for b in cfg["books"])
    any_stable = any(b["stable"] for b in cfg["books"])
    verdict = {
        "proven_profitable": bool(any_sig and any_stable),
        "n_bonferroni_significant_books": sum(
            1 for b in cfg["books"] if b["significant_bonferroni"]),
        "n_stable_books": sum(1 for b in cfg["books"] if b["stable"]),
        "best_book": ({"config": best["config"], "n_bets": best["n_bets"],
                       "net_pnl_usd": best["total_net_pnl_usd"],
                       "roi_pct": best["roi_on_cost_net_pct"],
                       "p_value": best["p_value"]} if best else None),
        "stored_bet_roi_pct": stored.get("roi_on_cost_net_pct"),
        "one_line": (
            "No gate configuration is proven profitable yet: "
            f"{cfg['n_configs_tested']} configs tested collapse to "
            f"{cfg['n_distinct_books']} distinct books on {len(settled)} settled signals "
            f"({len({s.get('game_id') for s in settled})} games); "
            f"0 books are Bonferroni-significant and {sum(1 for b in cfg['books'] if b['stable'])} "
            "are stable across both time halves. Treat every ROI below as a "
            "hypothesis to test out-of-sample, not a discovered edge."
            if not (any_sig and any_stable) else
            "At least one book is Bonferroni-significant AND stable — see RANKABLE rows."
        ),
    }

    h = hashlib.sha256()
    with open(db_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return {
        "version": VERSION,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "db_path": str(db_path), "db_sha256": h.hexdigest(),
        "fee_rate_assumed": base.fee_rate,
        "sources": list(SOURCES),
        "counts": loaded["counts"],
        "n_settled_signals": len(settled),
        "n_distinct_games": len({s.get("game_id") for s in settled}),
        "n_distinct_tickers": len({s.get("ticker") for s in settled}),
        "definitions": {
            "roi_pct": "100 * total_net_pnl_usd / total_cost_usd (after ASSUMED fees)",
            "expected_ev": "model_prob - price - fee_per_contract, BEFORE outcome (a prediction, not ROI)",
            "recorded_trade_roi": "booked demo-trade exit PnL only; never blended with realized ROI",
        },
        "verdict": verdict,
        "stored_bet_baseline": stored,
        "recorded_demo_trades": recorded,
        "calibration": calibration,
        "category_coverage": category_coverage(db_path, settled),
        "signal_ranking": sig["rows"],
        "config_books": cfg["books"],
        "n_configs_tested": cfg["n_configs_tested"],
        "n_distinct_books": cfg["n_distinct_books"],
        "bonferroni_alpha": cfg["bonferroni_alpha"],
        "breakdowns": breakdowns,
    }


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def _pct(v, nd=2):
    return "n/a" if v is None else f"{v:+.{nd}f}%"


def _money(v):
    return "n/a" if v is None else f"${v:+.2f}"


def render_markdown(p: dict) -> str:
    v = p["verdict"]
    L = [
        "# ROI Ranking — best signals & gate configs, ranked by realized ROI",
        "",
        f"_Generated {p['generated_at']} by `savehumanity/roi_ranking.py` ({p['version']}) · "
        f"DB `{p['db_path']}` sha256 `{p['db_sha256'][:16]}…` · fees ASSUMED "
        f"({p['fee_rate_assumed']} × price×(1−price)/contract). Demo money only._",
        "",
        "## Answer in 30 seconds",
        "",
        f"- {v['one_line']}",
        f"- Settled evidence: **{p['n_settled_signals']} signals** across "
        f"**{p['n_distinct_games']} games / {p['n_distinct_tickers']} tickers** "
        f"(signals repeat across cycles and both legs of a game are emitted, so the "
        f"effective sample is the game count, not the signal count).",
    ]
    sb = p["stored_bet_baseline"]
    L.append(f"- What the live system actually bet (stored BETs, ladder stakes): "
             f"n={sb['n_bets']}, net {_money(sb['total_net_pnl_usd'])} on "
             f"${sb['total_cost_usd']:.2f} cost = **{_pct(sb['roi_on_cost_net_pct'])}**, "
             f"p={sb['p_value']} (not significant).")
    if v["best_book"]:
        b = v["best_book"]
        L.append(f"- Best distinct gate book: `{b['config']}` — n={b['n_bets']}, "
                 f"net {_money(b['net_pnl_usd'])}, ROI **{_pct(b['roi_pct'])}**, p={b['p_value']}.")
    L += ["",
          "## The 3 ROI numbers people kept confusing — do not blend them",
          "",
          "| Number | What it means | When known | Current value |",
          "|---|---|---|---|",
          f"| **Expected EV** (model-implied) | Profit *if the model probabilities are exactly right* | Before the game | see `ev_per_contract` in §1 |",
          f"| **Realized ROI** (this report) | Money actually won/lost at settlement, ladder stakes, after ASSUMED fees | After settlement | stored-BET {_pct(sb['roi_on_cost_net_pct'])}; best book {_pct(v['best_book']['roi_pct']) if v['best_book'] else 'n/a'} |",
          f"| **Recorded trade ROI** | Booked PnL on demo trades closed by early exits | At exit | {_pct(p['recorded_demo_trades']['roi_pct'])} on {p['recorded_demo_trades']['n_closed']} closed trades |",
          "",
          "> Ranking by Expected EV is a *prediction* ranking. Ranking by Realized ROI is "
          "*descriptive* (it uses outcomes). §1 shows both ranks side by side so you can "
          "see whether the model's favourite signals actually won.",
          "",
          "## 1. Best signals by realized ROI (distinct ticker+side, earliest signal)",
          "",
          "Every distinct settled signal, ranked by stake-free 1-contract ROI "
          "(net $/contract ÷ entry price), so all signals share one footing. "
          "`Ladder net $ / ROI` shows what the real 1-unit system would have made "
          "(`—` = below first priced tier, no stake). `EV rank` is the ex-ante rank "
          "(1 = model liked it most before the game). Cheap longshots dominate ROI% "
          "mechanically — a $0.29 winner shows +200%+ even though the same model edge "
          "at $0.60 shows far less. Losses show below −100% because the fee is charged "
          "on top of the stake. Read net $ and n too.",
          "",
          "| ROI rank | Signal | Ticker (side) | Entry $ | Model p | EV $/contract (EV rank) | Gates | Outcome | Net $/contract (1c) | 1-contract ROI | Ladder net $ | Ladder ROI |",
          "|---:|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|",
          ]
    for r in p["signal_ranking"]:
        lad_net = "—" if r["net_pnl_usd"] is None else f"{r['net_pnl_usd']:+.2f}"
        lad_roi = "—" if r["roi_pct"] is None else _pct(r["roi_pct"])
        L.append(
            f"| {r['realized_roi_rank']} | {r['signal_id']} | `{r['ticker']}` ({r['side']}) "
            f"| {r['price_usd']:.2f} | {r['model_prob']:.3f} "
            f"| {r['ev_per_contract']:+.3f} (#{r['ev_rank_exante']}) | {r['gates_passed']} "
            f"| {r['outcome']} | {r['net_pc_1contract']:+.3f} | {_pct(r['roi_1contract_pct'])} "
            f"| {lad_net} | {lad_roi} |")
    top_ev = sorted(p["signal_ranking"], key=lambda r: r["ev_rank_exante"])[:10]
    L += ["", "### What the model liked most BEFORE each game (top 10 by EV) — and what happened",
          "",
          "| EV rank | Signal | Entry $ | Model p | EV $/contract | Outcome | Realized ROI (1c) |",
          "|---:|---|---:|---:|---:|---|---:|"]
    for r in top_ev:
        L.append(f"| {r['ev_rank_exante']} | {r['signal_id']} (`{r['ticker']}`) "
                 f"| {r['price_usd']:.2f} | {r['model_prob']:.3f} | {r['ev_per_contract']:+.3f} "
                 f"| {r['outcome']} | {_pct(r['roi_1contract_pct'])} |")
    L += ["",
          "## 2. Best gate configurations (distinct books only)",
          "",
          f"{p['n_configs_tested']} frozen configs were replayed; identical bet sets are "
          f"merged into **{p['n_distinct_books']} distinct books**. Ranking all 144 would "
          "rank the same bets repeatedly. Books are ordered by the frozen rule "
          "(STABLE across both time halves first, then highest net $) — ROI is shown "
          "per book, and a book with fewer bets can show a higher ROI% on less money "
          "(see book 2). Bonferroni α = "
          f"{p['bonferroni_alpha']:.6f} (0.05 ÷ {p['n_configs_tested']}).",
          "",
          "| Book rank | Representative config | #configs merged | Bets (signal ids) | Win% | Net $ | Cost $ | ROI | ROI 95% CI (bootstrap) | p | Stable both halves? | Verdict |",
          "|---:|---|---:|---|---:|---:|---:|---:|---|---:|:--:|---|"]
    for b in p["config_books"]:
        ci = b["roi_ci95_bootstrap_pct"]
        ci_s = "n/a" if ci[0] is None else f"[{ci[0]:+.1f}%, {ci[1]:+.1f}%]"
        L.append(
            f"| {b['distinct_book_rank']} | `{b['config']}` | {b['n_configs_merged']} "
            f"| {b['n_bets']} ({', '.join(map(str, b['signal_ids']))}) "
            f"| {(100*b['win_rate'] if b['win_rate'] is not None else 0):.1f} "
            f"| {b['total_net_pnl_usd']:+.2f} | {b['total_cost_usd']:.2f} "
            f"| {_pct(b['roi_on_cost_net_pct'])} | {ci_s} | {b['p_value']} "
            f"| {'YES' if b['stable'] else 'no'} | {b['tier']} |")
    L += ["", "## 3. Breakdowns (same settled pool, 1-contract basis)", ""]
    titles = {"by_strategy": "By strategy", "by_category": "By category",
              "by_gates_passed": "By validation gates passed",
              "by_price_bucket": "By entry-price bucket",
              "by_ev_sign": "By ex-ante EV sign (did the model's edge filter winners?)",
              "by_stored_decision": "By stored decision (BET vs REJECT, counterfactual)"}
    for key, title in titles.items():
        L += [f"### {title}", "",
              "| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |",
              "|---|---:|---:|---:|---|---:|---:|---:|---|"]
        for g in p["breakdowns"][key]:
            lo, hi = g["win_rate_ci95"]
            ci_s = "n/a" if lo is None else f"[{lo:.2f}, {hi:.2f}]"
            L.append(f"| {g['group']} | {g['n']} | {g['n_distinct_games']} | {g['wins']} | "
                     f"{(100*g['win_rate'] if g['win_rate'] is not None else 0):.1f}% {ci_s} "
                     f"| {g['net_pnl_1contract_usd']:+.2f} | {_pct(g['roi_1contract_pct'])} "
                     f"| {g['mean_ev_pc']:+.4f} | {g['reliable']} |")
        L.append("")
    L += ["### Category coverage — where ROI evidence exists, and where it doesn't yet", "",
          "Markets/resolutions are what Kalshi demo data exists; signals/settled are "
          "what our strategies have actually produced and settled there. ROI claims "
          "are only possible where settled_signals > 0. Pending tickers are signals "
          "awaiting a resolution/final (they enter this ranking automatically once "
          "settled — re-run the command in §5).", "",
          "| Category | Markets | Resolutions | Signals (non-seed) | Settled signals | Pending tickers | Trades |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for c in p["category_coverage"]:
        L.append(f"| {c['category']} | {c['markets']} | {c['resolutions']} "
                 f"| {c['signals_nonseed']} | {c['settled_signals']} "
                 f"| {c['pending_distinct_tickers']} | {c['trades']} |")
    L.append("")
    cal = p["calibration"]
    L += ["## 4. Calibration (settled signals)", "",
          f"- Brier score model={cal['brier_model']} vs market={cal['brier_market']} "
          f"(n={cal['n']}; lower is better).",
          "",
          "## 5. How to reproduce (exact commands)",
          "",
          "```bash",
          "pip install -r requirements.txt",
          "python -m savehumanity.roi_ranking            # rebuild report + JSON + CSVs",
          "python -m savehumanity.roi_ranking --check    # verify stored numbers (exit 1 on drift)",
          "python -m pytest tests/test_roi_ranking.py -q # unit + integration tests",
          "```",
          "",
          "- Inputs: canonical DB `data/savehumanity.db` (opened read-only), frozen "
          "144-config grid + staking ladder + settlement resolver reused from "
          "`settlement_replay__sh5b82e809` (spec v2, S1>S3>S2).",
          "- Outputs: this file, `data/roi_ranking.json` (full payload), "
          "`data/roi_signals.csv` (every distinct settled signal), "
          "`data/roi_configs.csv` (distinct books).",
          "- Determinism: bootstrap seed fixed at 42; `--check` ignores only the "
          "`generated_at` timestamp.",
          "",
          "## 6. Honest caveats",
          "",
          "- Effective n is games/tickers, not signals: re-emitted signals and both "
          "legs of a game duplicate the same outcome.",
          "- Realized-ROI ranking is ex-post/descriptive. A top-ranked signal is not "
          "evidence the model can pick winners live; the ex-ante EV rank (§1) is the "
          "predictive claim, and its track record is the outcome column next to it.",
          "- Fees use the project's ASSUMED rate; verify against the current Kalshi "
          "fee schedule before trusting net $ to the cent.",
          "- No book is promotable until it is Bonferroni-significant, stable in both "
          "time halves, and confirmed out-of-sample on future demo settlements.",
          ""]
    return "\n".join(L)


def write_outputs(payload: dict, out_md: Path, out_json: Path,
                  signals_csv: Path, configs_csv: Path) -> None:
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_markdown(payload), encoding="utf-8")
    out_json.write_text(json.dumps(payload, indent=1, sort_keys=True, default=str),
                        encoding="utf-8")
    fields = ["realized_roi_rank", "signal_id", "ticker", "side", "game_id",
              "strategy_id", "category", "model_prob", "price_usd",
              "ev_per_contract", "ev_rank_exante", "gates_passed", "outcome",
              "units", "tier", "contracts", "cost_usd", "gross_pnl_usd",
              "fee_usd", "net_pnl_usd", "roi_pct", "roi_1contract_pct",
              "stored_decision", "source"]
    with signals_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(payload["signal_ranking"])
    cfields = ["distinct_book_rank", "config", "n_configs_merged", "n_bets",
               "signal_ids", "win_rate", "total_gross_pnl_usd", "total_fee_usd",
               "total_net_pnl_usd", "total_cost_usd", "roi_on_cost_net_pct",
               "max_drawdown_usd", "t_stat", "p_value", "stable",
               "significant_bonferroni", "tier"]
    with configs_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cfields, extrasaction="ignore")
        w.writeheader()
        for b in payload["config_books"]:
            row = dict(b)
            row["signal_ids"] = ";".join(map(str, b["signal_ids"]))
            w.writerow(row)


def _diff(a, b, path=""):
    diffs = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k == "generated_at":
                continue
            diffs += _diff(a.get(k), b.get(k), f"{path}.{k}" if path else k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append(f"{path}: len {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diffs += _diff(x, y, f"{path}[{i}]")
    elif a != b:
        diffs.append(f"{path}: {a!r} != {b!r}")
    return diffs


def check_outputs(db_path: Path, stored_json: Path) -> int:
    if not stored_json.exists():
        print(f"MISSING stored payload: {stored_json} (run without --check first)")
        return 1
    fresh = build_payload(db_path)
    stored = json.loads(stored_json.read_text(encoding="utf-8"))
    diffs = _diff(stored, fresh)
    if diffs:
        print(f"DRIFT ({len(diffs)} differences, first 20):")
        for d in diffs[:20]:
            print(" ", d)
        return 1
    print(f"OK: stored {stored_json} matches recomputation from {db_path} "
          f"(db sha256 {fresh['db_sha256'][:16]}…, settled={fresh['n_settled_signals']}, "
          f"distinct books={fresh['n_distinct_books']})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default="reports/ROI_RANKING.md")
    ap.add_argument("--out-json", default="data/roi_ranking.json")
    ap.add_argument("--signals-csv", default="data/roi_signals.csv")
    ap.add_argument("--configs-csv", default="data/roi_configs.csv")
    ap.add_argument("--check", action="store_true",
                    help="recompute and diff against --out-json; exit 1 on drift")
    args = ap.parse_args(argv)
    if args.check:
        return check_outputs(Path(args.db), Path(args.out_json))
    payload = build_payload(Path(args.db))
    write_outputs(payload, Path(args.out_md), Path(args.out_json),
                  Path(args.signals_csv), Path(args.configs_csv))
    print(json.dumps({
        "n_settled_signals": payload["n_settled_signals"],
        "n_distinct_games": payload["n_distinct_games"],
        "n_distinct_books": payload["n_distinct_books"],
        "stored_bet_roi_pct": payload["stored_bet_baseline"]["roi_on_cost_net_pct"],
        "best_book": payload["verdict"]["best_book"],
        "out_md": args.out_md, "out_json": args.out_json,
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
