"""Simple, reproducible ROI rankings — one command, plain English.

Session sh1beb199b ("Kalshi github 4.0"): the user asked to turn the ROI
analysis into something *simple to understand*, *reproducible*, and that
*ranks the best signals by ROI*. Before this module the answer was scattered
across three tools that look contradictory:

* ``leaderboard.py`` (recorded demo-account exits):  n=2 trades,  ROI -12.2%
* ``settlement_replay__sh5b82e809.py`` (BET signals held to settlement,
  ladder stakes):                                      n=10 bets,  ROI +9.0%, p=0.83
* ``gate_tournament.py`` (model-implied EV):          a hypothesis, not money

All three can be "right" at once because they measure different books.
This module puts them side by side, labels each in plain words, and adds
the missing piece: every settled signal ranked by ROI, plus group rankings
(by strategy, gates passed, entry price, model edge, decision, tier,
category) so a human can see *which kinds* of signals made/lost money.

Definitions (the whole method, frozen in code below)
----------------------------------------------------
* **Settlement**: Kalshi's own ``market_resolutions.result`` first, then
  main-DB finals, then ESPN finals in the legacy DB — exactly the frozen
  ``settlement_replay`` v2 resolver (``resolve_signal``). Seed/synthetic
  signals are excluded. A signal whose settlement predates it (lookahead)
  is excluded. Nothing here writes to the DB (opened read-only).
* **Headline ROI (per signal / group)**: buy **1 contract** at the signal's
  recorded price. Win -> +$1.00, lose -> $0, minus an *assumed* fee of
  ``0.07 * price * (1-price)`` per contract (the project's frozen fee
  assumption; gross is always shown next to net).
  ``ROI% = 100 * net_pnl / total_cost`` where cost = sum of entry prices.
  One contract for everyone is the apples-to-apples basis: staking choices
  cannot hide a bad signal subset or flatter a good one.
* **Dedup**: the pipeline re-emits the same ticker+side in later cycles.
  Headline groups count each (ticker, side) once — the *first* signal —
  because 51 settled signals are really 27 ticker/sides from 14 games.
  Counting repeats would triple-count the same game.
* **Ladder ROI** (secondary, BET book only): the real 1-unit confidence
  ladder replayed through ``staking.order_plan`` — identical math to the
  frozen settlement replay, so its +$2.13 / +9.0% line reconciles exactly.
* **RANKED vs PROVISIONAL**: a group is RANKED only with >= 30 *distinct
  settled games* (not signals, not trades). Below that it is PROVISIONAL
  and always sorts below every RANKED group, however pretty its ROI is.
* **Significance**: one-sample t-test on per-signal returns
  (``settlement_replay.t_two_sided_p``), plus a Wilson interval on the
  win rate. With 14 games nothing here is significant, and the report
  says so in the first box instead of burying it.

Reproduce (offline, no keys, no network, read-only)::

    python -m savehumanity.roi
    python -m savehumanity.roi --verify-only     # recompute + compare hashes

Outputs: ``reports/ROI_RANKINGS.md`` (+ ``.html``), ``data/roi_rankings.json``
(machine-readable, carries ``payload_sha256``), ``data/roi_signals.csv``
(one ranked row per deduped settled signal). The JSON records the DB and
finals-DB SHA-256, row counts, fee/unit assumptions and the exact command,
so anyone with the same DB files gets byte-identical numbers (timestamps
aside, which are excluded from the hash).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import sqlite3
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

from .config import Config, categorize_series
from .gate_tournament import load_signals
from .settlement_replay__sh5b82e809 import (
    _to_epoch,
    build_settlement_index,
    fee_per_contract,
    max_drawdown,
    resolve_signal,
    stake_bet,
    summarize_bets,
    t_two_sided_p,
)
from .staking import confidence_tier_units, ev_per_contract

MIN_RANKED_GAMES = 30  # distinct settled games before any group is RANKED
FEE_LABEL = "ASSUMED fee = 0.07 * price*(1-price) per contract (project frozen assumption)"
SOURCES = ("resolutions", "finals")  # frozen replay-v2 source priority S1>S3>S2


# ---------------------------------------------------------------------------
# small pure helpers (unit-tested)
# ---------------------------------------------------------------------------

def _r(v, nd=4):
    return None if v is None else round(float(v), nd)


def gates_passed_count(sig: dict) -> int:
    return sum(1 for v in (sig.get("gates") or {}).values() if v)


def price_band(price: float) -> str:
    p = float(price)
    if p < 0.30:
        return "< $0.30"
    if p < 0.50:
        return "$0.30-$0.49"
    if p < 0.70:
        return "$0.50-$0.69"
    return ">= $0.70"


def edge_band(edge: float) -> str:
    e = float(edge)
    if e < 0:
        return "edge < 0 (model below price)"
    if e < 0.05:
        return "edge 0.00-0.04"
    if e < 0.15:
        return "edge 0.05-0.14"
    return "edge >= 0.15"


def wilson_interval(wins: int, n: int, z: float = 1.96):
    """95% Wilson score interval for a win rate; (None, None) when n == 0."""
    if n <= 0:
        return None, None
    p = wins / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return _r(max(0.0, centre - half)), _r(min(1.0, centre + half))


def dedup_signals(rows: list[dict]) -> list[dict]:
    """First signal per (ticker, side) — later re-emissions are repeats."""
    seen: dict[tuple, dict] = {}
    for r in sorted(rows, key=lambda x: x.get("id") or 0):
        seen.setdefault((r.get("ticker") or "", str(r.get("side") or "yes").lower()), r)
    return list(seen.values())


def one_contract_pnl(win: bool, price: float, fee_rate: float) -> dict:
    """PnL of exactly 1 contract bought at `price` (the headline basis)."""
    payoff = 1.0 if win else 0.0
    fee = fee_per_contract(float(price), fee_rate)
    return {"cost_usd": _r(price), "gross_pnl_usd": _r(payoff - float(price)),
            "fee_usd": _r(fee), "net_pnl_usd": _r(payoff - float(price) - fee)}


def enrich_signal(sig: dict, cfg: Config) -> dict:
    """Attach ROI fields to one settled signal (1-contract + ladder + model)."""
    price = float(sig["price_usd"])
    model = float(sig["model_prob"]) if sig.get("model_prob") is not None else None
    win = bool(sig["win"])
    pc = one_contract_pnl(win, price, cfg.fee_rate)
    edge = (model - price) if model is not None else None
    ev = ev_per_contract(model, price, cfg.fee_rate) if model is not None else None
    tier = confidence_tier_units(
        p_final=model if model is not None else price, price_usd=price,
        disagreement=float(sig.get("disagreement") or 0.5), ev_usd=ev, cfg=cfg)
    bet = stake_bet(sig, win, cfg)
    model_implied = None
    if bet is not None and model is not None:
        model_implied = _r(bet["contracts"] * ev_per_contract(
            model, bet["price"], cfg.fee_rate))
    return {
        "signal_id": sig.get("id"), "ticker": sig.get("ticker"),
        "game_id": sig.get("game_id"), "strategy_id": sig.get("strategy_id"),
        "category": sig.get("category") or "UNKNOWN", "side": sig.get("side"),
        "decision": sig.get("decision"), "win": win,
        "price_usd": _r(price), "model_prob": _r(model),
        "market_prob": _r(sig.get("market_prob")), "edge": _r(edge),
        "ev_per_contract_usd": _r(ev), "disagreement": _r(sig.get("disagreement")),
        "gates_passed": gates_passed_count(sig),
        "gates_total": len(sig.get("gates") or {}),
        "tier": tier["tier"], "units": _r(tier["units"], 2),
        "price_band": price_band(price), "edge_band": edge_band(edge) if edge is not None else "unknown",
        "settlement_source": sig.get("source"),
        "evidence_ts": _r(sig.get("evidence_ts")),
        "ts": _r(sig.get("ts")),
        **{f"one_{k}": v for k, v in pc.items()},
        "one_roi_pct": _r(100 * pc["net_pnl_usd"] / pc["cost_usd"], 2) if pc["cost_usd"] > 0 else None,
        "ladder_contracts": bet["contracts"] if bet else 0,
        "ladder_cost_usd": bet["cost_usd"] if bet else 0.0,
        "ladder_net_usd": bet["net_pnl_usd"] if bet else 0.0,
        "ladder_tier": bet["tier"] if bet else None,
        "model_implied_ladder_pnl_usd": model_implied,
    }


def summarize_group(rows: list[dict]) -> dict:
    """Headline (1-contract) + ladder + model-implied metrics for one group."""
    n = len(rows)
    wins = sum(1 for r in rows if r["win"])
    net1 = round(sum(r["one_net_pnl_usd"] for r in rows), 4)
    gross1 = round(sum(r["one_gross_pnl_usd"] for r in rows), 4)
    cost1 = round(sum(r["one_cost_usd"] for r in rows), 4)
    ladder_net = round(sum(r.get("ladder_net_usd") or 0.0 for r in rows), 4)
    ladder_cost = round(sum(r.get("ladder_cost_usd") or 0.0 for r in rows), 4)
    ladder_n = sum(1 for r in rows if (r.get("ladder_contracts") or 0) > 0)
    ordered = sorted(rows, key=lambda r: (r.get("evidence_ts") or 0, r.get("signal_id") or 0))
    rets = [r["one_net_pnl_usd"] / r["one_cost_usd"] for r in rows if r["one_cost_usd"] > 0]
    t_stat = p_val = None
    if len(rets) >= 2:
        sd = statistics.stdev(rets)
        if sd > 0:
            t_stat = _r(statistics.fmean(rets) / (sd / math.sqrt(len(rets))))
            p_val = _r(t_two_sided_p(t_stat, len(rets) - 1), 6)
    lo, hi = wilson_interval(wins, n)
    n_games = len({r.get("game_id") for r in rows})
    return {
        "n_signals": n, "n_games": n_games, "wins": wins,
        "win_rate": _r(wins / n) if n else None,
        "win_rate_ci95": [lo, hi],
        "net_usd": net1 if n else None, "gross_usd": gross1 if n else None,
        "cost_usd": cost1 if n else None,
        "roi_pct": _r(100 * net1 / cost1, 2) if n and cost1 > 0 else None,
        "ev_per_signal_usd": _r(net1 / n) if n else None,
        "ladder_n_bets": ladder_n, "ladder_net_usd": ladder_net if ladder_n else None,
        "ladder_cost_usd": ladder_cost if ladder_n else None,
        "ladder_roi_pct": _r(100 * ladder_net / ladder_cost, 2) if ladder_n and ladder_cost > 0 else None,
        "model_implied_ladder_pnl_usd": _r(sum(r.get("model_implied_ladder_pnl_usd") or 0.0
                                               for r in rows)) if ladder_n else None,
        "max_drawdown_usd": max_drawdown([r["one_net_pnl_usd"] for r in ordered]) if n else None,
        "t_stat": t_stat, "p_value": p_val,
        "status": "RANKED" if n_games >= MIN_RANKED_GAMES else "PROVISIONAL",
    }


def rank_groups(groups: dict[str, dict]) -> list[dict]:
    """RANKED groups first (any ROI), then ROI desc, net desc, label asc."""
    rows = [{"label": k, **v} for k, v in groups.items()]

    def key(r):
        return (0 if r["status"] == "RANKED" else 1,
                -(r["roi_pct"] if r["roi_pct"] is not None else float("-inf")),
                -(r["net_usd"] or 0.0), r["label"])

    rows.sort(key=key)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def _group_by(rows: list[dict], keyfn) -> dict[str, dict]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        buckets[str(keyfn(r))].append(r)
    return {k: summarize_group(v) for k, v in sorted(buckets.items())}


def rank_signals(rows: list[dict]) -> list[dict]:
    """Individual deduped signals ranked by 1-contract ROI% (ties: net, id)."""
    ordered = sorted(rows, key=lambda r: (-(r["one_roi_pct"] if r["one_roi_pct"] is not None
                                            else float("-inf")),
                                          -(r["one_net_pnl_usd"] or 0.0), r["signal_id"] or 0))
    return [{**r, "roi_rank": i} for i, r in enumerate(ordered, 1)]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def payload_sha256(payload: dict) -> str:
    """Hash of the payload excluding volatile fields (timestamp, paths).

    This is the reproducibility fingerprint: same DB files + same code +
    same assumptions => same hash, on any machine.
    """
    volatile = {"generated_at", "payload_sha256", "db_path", "finals_db_path",
                "out_md", "out_json", "out_csv", "out_html", "command"}
    canon = {k: v for k, v in payload.items() if k not in volatile}
    return hashlib.sha256(
        json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


# ---------------------------------------------------------------------------
# DB-bound build (read-only)
# ---------------------------------------------------------------------------

def build_payload(db_path, finals_db_path=None, cfg: Config | None = None) -> dict:
    cfg = cfg or Config()
    db_path, finals_db_path = Path(db_path), Path(finals_db_path) if finals_db_path else None
    db_sha = _sha256_file(db_path) if db_path.exists() else None
    finals_sha = (_sha256_file(finals_db_path)
                  if finals_db_path and finals_db_path.exists() else None)

    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        ctx = build_settlement_index(conn, finals_db_path, want_finals=True)
        n_resolutions = conn.execute("SELECT COUNT(*) FROM market_resolutions").fetchone()[0]
        n_markets = conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0]
        # Recorded demo book (Book A) — reuse leaderboard math so the two
        # reports can never disagree about recorded exits.
        from . import leaderboard as lb
        trades = lb.load_trades(conn)
        recorded_overall = lb.metrics_for(trades)
        recorded_by_strategy = {r["strategy_id"]: r for r in lb.build_leaderboard(trades)["strategies"]}
    finally:
        conn.close()

    counts: Counter = Counter()
    settled_raw = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=SOURCES, seed_exclude=True)
        if status == "settled" and not (sig.get("price_usd") is not None
                                        and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] += 1
        if status != "settled":
            continue
        item = dict(sig)
        item.update(detail)
        res = ctx["resolutions"].get(sig.get("ticker") or "", {})
        item["category"] = (res.get("category")
                            or categorize_series(sig.get("ticker") or "", cfg))
        settled_raw.append(item)

    enriched_all = [enrich_signal(s, cfg) for s in settled_raw]
    deduped = rank_signals([enrich_signal(s, cfg) for s in dedup_signals(settled_raw)])
    # attach categories (mode of source rows) without changing rank order
    cat_by_key = {(r["ticker"], str(r["side"]).lower()): r["category"] for r in enriched_all}
    deduped = [{**r, "category": cat_by_key.get((r["ticker"], str(r["side"]).lower()), r["category"])}
               for r in deduped]

    bet_rows_raw = [s for s in settled_raw if s.get("decision") == "BET"]
    median_ts = (statistics.median([float(s["ts"]) for s in settled_raw if s.get("ts") is not None])
                 if settled_raw else None)
    settle_ts_by_id = {s["id"]: float(s["evidence_ts"]) for s in settled_raw
                       if s.get("evidence_ts") is not None}
    ladder_bets, skipped = [], 0
    for s in bet_rows_raw:
        b = stake_bet(s, bool(s["win"]), cfg)
        if b is None:
            skipped += 1
        else:
            ladder_bets.append(b)
    bet_book = summarize_bets(ladder_bets, median_ts, settle_ts_by_id)
    bet_book["skipped_no_contracts"] = skipped

    all_book = summarize_group(deduped)
    model_implied_all = _r(sum(r.get("model_implied_ladder_pnl_usd") or 0.0 for r in deduped))

    groups = {
        "by_strategy": rank_groups(_group_by(deduped, lambda r: r["strategy_id"] or "UNKNOWN")),
        "by_gates_passed": rank_groups(_group_by(
            deduped, lambda r: f"{r['gates_passed']}/{r['gates_total'] or 10}")),
        "by_decision": rank_groups(_group_by(deduped, lambda r: r["decision"] or "UNKNOWN")),
        "by_entry_price": rank_groups(_group_by(deduped, lambda r: r["price_band"])),
        "by_model_edge": rank_groups(_group_by(deduped, lambda r: r["edge_band"])),
        "by_staking_tier": rank_groups(_group_by(deduped, lambda r: r["tier"])),
        "by_category": rank_groups(_group_by(deduped, lambda r: r["category"])),
    }

    best_group = None
    for name in ("by_strategy", "by_gates_passed", "by_decision"):
        ranked = [g for g in groups[name] if g["roi_pct"] is not None]
        if ranked:
            best_group = {"dimension": name, **ranked[0]}
            break

    payload = {
        "kind": "savehumanity-roi-rankings",
        "version": 1,
        "min_ranked_games": MIN_RANKED_GAMES,
        "fee_assumption": {"fee_rate": cfg.fee_rate, "label": FEE_LABEL},
        "staking_assumption": {"bankroll_usd": cfg.bankroll_usd,
                               "unit_usd": cfg.unit_usd,
                               "unit_fraction": cfg.unit_fraction},
        "settlement_sources_priority": ["S1_kalshi_resolution", "S3_main_db_final",
                                        "S2_espn_finals_sqlite"],
        "inputs": {
            "db_sha256": db_sha, "finals_db_sha256": finals_sha,
            "signals_total": len(signals),
            "settlement_counts": dict(sorted(counts.items())),
            "settled_signals_all": len(settled_raw),
            "settled_deduped": len(deduped),
            "distinct_settled_games": len({s.get("game_id") for s in settled_raw}),
            "distinct_settled_tickers": len({s.get("ticker") for s in settled_raw}),
            "market_resolutions_rows": n_resolutions, "markets_rows": n_markets,
            "demo_trades_rows": len(trades),
        },
        "books": {
            "A_recorded_demo_exits": recorded_overall,
            "A_recorded_by_strategy": recorded_by_strategy,
            "B_bet_signals_held_to_settlement_ladder": bet_book,
            "C_all_settled_signals_one_contract_deduped": all_book,
        },
        "model_implied_ladder_pnl_usd": model_implied_all,
        "groups": groups,
        "best_looking_group": best_group,
        "signals_ranked": deduped,
    }
    payload["payload_sha256"] = payload_sha256(payload)
    return payload


def verdict_lines(p: dict) -> list[str]:
    """Plain-English verdict, generated from the numbers (never hand-edited)."""
    inp, books = p["inputs"], p["books"]
    b_book, c_book = books["B_bet_signals_held_to_settlement_ladder"], books["C_all_settled_signals_one_contract_deduped"]
    a_book = books["A_recorded_demo_exits"]
    lines = [
        f"- **Settled evidence so far: {inp['settled_signals_all']} signals, deduped to "
        f"{inp['settled_deduped']}, spanning {inp['distinct_settled_games']} distinct games.** "
        f"A group needs >= {p['min_ranked_games']} distinct games to be RANKED — "
        f"currently **no group is RANKED**, so every ranking below is PROVISIONAL.",
    ]
    if b_book["n_bets"]:
        lines.append(
            f"- **Bets actually emitted (Book B):** {b_book['n_bets']} settled bets, "
            f"net ${b_book['total_net_pnl_usd']:+.2f} on ${b_book['total_cost_usd']:.2f} staked "
            f"(ROI {_fmt_pct(b_book['roi_on_cost_net_pct'])}), p={b_book['p_value']} — "
            f"{'statistically significant' if (b_book['p_value'] or 1) < 0.05 else '**not statistically significant**'} "
            f"at this sample size. Treat it as noise until more games settle.")
    if c_book["n_signals"]:
        wr = "n/a" if c_book["win_rate"] is None else f"{c_book['win_rate']*100:.1f}%"
        lines.append(
            f"- **Every settled signal, 1 contract each (Book C, headline ROI):** "
            f"{c_book['n_signals']} deduped signals, win rate {wr}, "
            f"net ${c_book['net_usd']:+.2f} on ${c_book['cost_usd']:.2f} (ROI {_fmt_pct(c_book['roi_pct'])}), "
            f"p={c_book['p_value']}.")
    lines.append(
        f"- **Recorded demo-account exits (Book A):** {a_book['n_settled']} closed trade(s), "
        f"net ${a_book['total_pnl_usd']:+.2f}" if a_book["total_pnl_usd"] is not None
        else f"- **Recorded demo-account exits (Book A):** {a_book['n_settled']} closed trade(s).")
    if p.get("model_implied_ladder_pnl_usd") is not None and c_book.get("ladder_net_usd") is not None:
        lines.append(
            f"- **Promised vs delivered:** the model-implied EV of the deduped settled "
            f"signals was ${p['model_implied_ladder_pnl_usd']:+.2f} at ladder stakes; "
            f"holding them to settlement delivered ${c_book['ladder_net_usd']:+.2f}. "
            f"The gap is the calibration error to fix — it is not profit.")
    if p.get("best_looking_group"):
        g = p["best_looking_group"]
        positive = (g["roi_pct"] or 0) > 0
        lead = ("Best-looking slice (PROVISIONAL, do not promote)" if positive
                else "Least-bad slice (still negative — nothing to promote)")
        lines.append(
            f"- **{lead}:** {g['label']} by "
            f"{g['dimension'].replace('by_', '')} — ROI {_fmt_pct(g['roi_pct'])} on "
            f"{g['n_games']} games. Small slices swing wildly; wait for >= "
            f"{p['min_ranked_games']} distinct games and a significant p-value.")
    lines.append("- **Bottom line: no signal type is proven profitable yet.** "
                 "Keep collecting settlements; re-run this report as games accumulate.")
    return lines


def _fmt_pct(v):
    return "n/a" if v is None else f"{v:+.1f}%"


def _fmt_money(v):
    return "—" if v is None else f"${v:+.2f}"


def _fmt_cost(v):
    return "—" if v is None else f"${v:.2f}"


def _group_table(title: str, rows: list[dict]) -> list[str]:
    L = [f"### {title}", "",
         "| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |",
         "|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    for g in rows:
        ci = g.get("win_rate_ci95") or [None, None]
        wr = "—" if g["win_rate"] is None else f"{g['win_rate']*100:.0f}% ({ci[0]},{ci[1]})"
        L.append(f"| {g['rank']} | {g['label']} | {g['status']} | {g['n_games']} | {g['n_signals']} | "
                 f"{wr} | {_fmt_money(g['net_usd'])} | {_fmt_cost(g['cost_usd'])} | {_fmt_pct(g['roi_pct'])} | "
                 f"{_fmt_money(g['ev_per_signal_usd'])} | {_fmt_pct(g['ladder_roi_pct'])} | "
                 f"{g['p_value'] if g['p_value'] is not None else '—'} |")
    if not rows:
        L.append("| — | no settled signals in this slice | — | 0 | 0 | — | — | — | — | — | — | — |")
    return L + [""]


def render_markdown(p: dict) -> str:
    inp, books = p["inputs"], p["books"]
    a, b, c = (books["A_recorded_demo_exits"],
               books["B_bet_signals_held_to_settlement_ladder"],
               books["C_all_settled_signals_one_contract_deduped"])
    L = [
        "# ROI RANKINGS — best signals by ROI (simple edition)",
        "",
        f"_Generated {p.get('generated_at','?')} by `savehumanity/roi.py` · "
        f"payload SHA-256 `{p['payload_sha256'][:16]}…` · DB SHA-256 "
        f"`{(inp.get('db_sha256') or '?')[:16]}…` · Kalshi DEMO only; "
        f"{p['fee_assumption']['label']}._",
        "",
        "## 1. Answer in 30 seconds",
        "",
        *verdict_lines(p),
        "",
        "## 2. The four numbers that must not be mixed up",
        "",
        "They look contradictory because they are **different books**. "
        "Only B and C use verified settlements; A is what the demo account "
        "actually recorded (early exits); D is the model's promise.",
        "",
        "| Book | Plain-English meaning | n | Net $ | Cost $ | ROI | Significant? |",
        "|---|---|---:|---:|---:|---:|---|",
        f"| A. Recorded demo exits | Closed trades in the demo account (exits before settlement) "
        f"| {a['n_settled']} | {_fmt_money(a['total_pnl_usd'])} | {_fmt_cost(a['staked_usd'])} | "
        f"{_fmt_pct(a['roi']*100 if a['roi'] is not None else None)} | n/a (recorded) |",
        f"| B. BET signals held to settlement | Signals the system actually bet, replayed "
        f"at real ladder stakes to $1/$0 settlement | {b['n_bets']} | {_fmt_money(b['total_net_pnl_usd'])} | "
        f"{_fmt_money(b['total_cost_usd'])} | {_fmt_pct(b['roi_on_cost_net_pct'])} | "
        f"{'yes' if (b['p_value'] or 1) < 0.05 else 'no'} (p={b['p_value']}) |",
        f"| C. Every settled signal (1 contract) | Headline basis: each deduped settled "
        f"signal bought for exactly 1 contract | {c['n_signals']} | {_fmt_money(c['net_usd'])} | "
        f"{_fmt_cost(c['cost_usd'])} | {_fmt_pct(c['roi_pct'])} | "
        f"{'yes' if (c['p_value'] or 1) < 0.05 else 'no'} (p={c['p_value']}) |",
        f"| D. Model-implied (promised) | What the model's own EV said the deduped "
        f"settled signals were worth at ladder stakes — a hypothesis, not cash | "
        f"{c.get('ladder_n_bets', 0)} ladder bets | {_fmt_money(p.get('model_implied_ladder_pnl_usd'))} | "
        f"{_fmt_cost(c.get('ladder_cost_usd'))} | n/a | n/a |",
        "",
        "**ROI, in one line:** `ROI% = 100 × net profit ÷ total cost`, after the "
        "assumed fee above. Win = $1.00 per contract, lose = $0. "
        "Resting/open trades are exposure, never counted as results.",
        "",
        "## 3. Rankings — which kinds of signals made money?",
        "",
        f"Sorted by ROI within each dimension. RANKED requires >= "
        f"{p['min_ranked_games']} distinct games (signals repeat across cycles and "
        f"both legs of a game are emitted, so games — not signals — are the honest "
        f"sample size). Currently {inp['distinct_settled_games']} settled games: "
        f"**everything is PROVISIONAL**.",
        "",
    ]
    titles = {
        "by_strategy": "By strategy",
        "by_gates_passed": "By validation gates passed (more gates = supposedly safer)",
        "by_decision": "By decision (did the BET filter help? BET vs REJECT)",
        "by_entry_price": "By entry price",
        "by_model_edge": "By model edge (model probability minus price paid)",
        "by_staking_tier": "By staking tier (confidence ladder)",
        "by_category": "By category",
    }
    for key, title in titles.items():
        L += _group_table(title, p["groups"].get(key, []))
    L += [
        "## 4. Every settled signal, ranked by ROI (deduped)",
        "",
        "One row per deduped settled signal, best ROI first. A single signal's ROI "
        "is mostly the luck of its entry price (buy at $0.27 and win = +250% "
        "before fees) — use section 3 to judge skill, this table to audit cases. "
        "Full machine-readable table: `data/roi_signals.csv`.",
        "",
        "| ROI rank | Ticker | Side | Result | Price $ | Model p | Edge | Gates | Tier | Decision | Net $ (1 ctr) | ROI% |",
        "|---:|---|---|---|---:|---:|---:|---|---|---|---:|---:|",
    ]
    for r in p["signals_ranked"]:
        L.append(f"| {r['roi_rank']} | {r['ticker']} | {r['side']} | "
                 f"{'WIN' if r['win'] else 'lose'} | {r['price_usd']:.2f} | "
                 f"{r['model_prob'] if r['model_prob'] is not None else '—'} | "
                 f"{r['edge']:+.3f} | {r['gates_passed']}/{r['gates_total'] or 10} | {r['tier']} | "
                 f"{r['decision']} | {_fmt_money(r['one_net_pnl_usd'])} | {_fmt_pct(r['one_roi_pct'])} |")
    if not p["signals_ranked"]:
        L.append("| — | no settled signals yet | — | — | — | — | — | — | — | — | — | — |")
    L += [
        "",
        "## 5. Reproduce this exactly",
        "",
        "Offline, no keys, no network. The DB is opened read-only; nothing is traded.",
        "",
        "```bash",
        "python -m savehumanity.roi            # regenerate MD/HTML/JSON/CSV",
        "python -m savehumanity.roi --verify-only   # recompute & compare payload SHA-256",
        "python -m pytest tests/test_roi_rankings.py -q",
        "```",
        "",
        "| Input | SHA-256 (prefix) | Rows used |",
        "|---|---|---:|",
        f"| canonical DB (`data/savehumanity.db`) | `{(inp.get('db_sha256') or 'missing')[:16]}…` "
        f"| {inp['signals_total']} signals, {inp['market_resolutions_rows']} resolutions, "
        f"{inp['markets_rows']} markets, {inp['demo_trades_rows']} demo trades |",
        f"| finals DB (`data/savehumanity.sqlite3`) | `{(inp.get('finals_db_sha256') or 'missing')[:16]}…` "
        f"| S2 settlement source (lowest priority) |",
        f"| settlement counts | settled(all)={inp['settled_signals_all']}, "
        f"deduped={inp['settled_deduped']}, games={inp['distinct_settled_games']}, "
        f"tickers={inp['distinct_settled_tickers']} "
        f"| by-status: {inp['settlement_counts']} |",
        f"| assumptions | fee_rate={p['fee_assumption']['fee_rate']}, "
        f"bankroll=${p['staking_assumption']['bankroll_usd']:.2f}, "
        f"1 unit=${p['staking_assumption']['unit_usd']:.2f} | payload SHA-256 "
        f"`{p['payload_sha256']}` |",
        "",
        "Same DB files + same code => same payload SHA-256. If a settlement "
        "lands tomorrow the hash changes — that is the point: the report is "
        "tied to an exact, auditable input snapshot.",
        "",
        "## 6. Honest caveats",
        "",
        "- Small n: with a handful of games, ROI rankings are mostly noise. "
        "PROVISIONAL slices must not be promoted, retired, or sized up.",
        "- The fee is an *assumption* (labelled wherever used); gross ROI is "
        "in the JSON/CSV next to net. Losing slices can show ROI below -100% "
        "because the assumed fee is charged on top of the lost stake.",
        "- Model-implied EV (Book D) routinely overstates edge if the model "
        "is miscalibrated — the D-vs-C gap, not D alone, is the diagnostic.",
        "- Deep dives: `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (frozen "
        "144-config grid), `reports/STRATEGY_LEADERBOARD.md` (recorded book), "
        "`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` (per-trade reasoning).",
        "",
    ]
    return "\n".join(L)


def render_html(p: dict) -> str:
    md_tables = render_markdown(p)
    # Minimal standalone page: reuse the verdict + book table text via escaped
    # markdown source is unkind to readers, so build a simple styled page
    # from the same payload (no external assets, works offline / on Pages).
    def tbl(rows, cols):
        head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
        body = ""
        for r in rows:
            body += "<tr>" + "".join(f"<td>{html.escape(str(r.get(c, '')))}</td>"
                                     for c in cols) + "</tr>"
        return f"<table><tr>{head}</tr>{body}</table>"

    verdict = "".join(
        f"<li>{html.escape((v[2:] if v.startswith('- ') else v).replace('**', ''))}</li>"
        for v in verdict_lines(p))
    sig_rows = [{**r, "result": "WIN" if r["win"] else "lose",
                 "net": f"{r['one_net_pnl_usd']:+.2f}",
                 "roi": _fmt_pct(r["one_roi_pct"])} for r in p["signals_ranked"]]
    strat_rows = [{**g, "roi": _fmt_pct(g["roi_pct"]), "net": _fmt_money(g["net_usd"])}
                  for g in p["groups"].get("by_strategy", [])]
    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        "<title>ROI Rankings — best signals by ROI</title><style>"
        "body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:1000px;padding:0 1rem}"
        "table{border-collapse:collapse;margin:1rem 0}td,th{border:1px solid #ccc;padding:.3rem .5rem}"
        ".box{background:#eef6ff;border:1px solid #bcd;padding:1rem}</style></head><body>"
        "<h1>ROI Rankings — best signals by ROI</h1>"
        f"<p>Generated {html.escape(str(p.get('generated_at','?')))} · payload SHA-256 "
        f"<code>{html.escape(p['payload_sha256'][:16])}…</code> · Kalshi DEMO only</p>"
        f"<div class='box'><h2>Answer in 30 seconds</h2><ul>{verdict}</ul></div>"
        "<h2>By strategy (PROVISIONAL unless >=30 distinct games)</h2>"
        + tbl(strat_rows, ["rank", "label", "status", "n_games", "n_signals", "net", "roi"])
        + "<h2>Every settled signal, ranked by ROI</h2>"
        + tbl(sig_rows, ["roi_rank", "ticker", "side", "result", "price_usd",
                         "model_prob", "gates_passed", "tier", "decision", "net", "roi"])
        + "<p>Reproduce: <code>python -m savehumanity.roi</code> · "
          "Verify: <code>python -m savehumanity.roi --verify-only</code></p>"
          "</body></html>\n")


# ---------------------------------------------------------------------------
# README top-of-repo tables (session sh1beb199b, follow-up: "organize and
# provide easy clear to read tables at the beginning of the repository")
# ---------------------------------------------------------------------------

README_BEGIN = "<!-- ROI-TABLES:BEGIN"
README_END = "<!-- ROI-TABLES:END"


def _mini_group_table(title: str, rows: list[dict]) -> list[str]:
    L = [f"**{title}**", "",
         "| # | Slice | Games | Signals | Net $ | ROI% | p | Status |",
         "|---:|---|---:|---:|---:|---:|---:|---|"]
    for g in rows:
        L.append(f"| {g['rank']} | {g['label']} | {g['n_games']} | {g['n_signals']} | "
                 f"{_fmt_money(g['net_usd'])} | {_fmt_pct(g['roi_pct'])} | "
                 f"{g['p_value'] if g['p_value'] is not None else '—'} | {g['status']} |")
    if not rows:
        L.append("| — | no settled signals yet | 0 | 0 | — | — | — | — |")
    return L + [""]


def render_readme_tables(p: dict) -> str:
    """Compact ROI tables for the TOP of README.md (no timestamp inside, so
    regeneration is byte-stable whenever the payload is unchanged)."""
    inp, books = p["inputs"], p["books"]
    a, b, c = (books["A_recorded_demo_exits"],
               books["B_bet_signals_held_to_settlement_ladder"],
               books["C_all_settled_signals_one_contract_deduped"])
    verdict = verdict_lines(p)
    keep = [verdict[0]] + [v for v in verdict if v.startswith("- **Promised")] + [verdict[-1]]
    L = [
        "## ROI at a glance — best signals by ROI",
        "",
        "_Auto-generated by `savehumanity/roi.py` from the canonical DB "
        f"(payload SHA-256 `{p['payload_sha256'][:16]}…`). Do not hand-edit "
        "between the ROI-TABLES markers — refresh with "
        "`python -m savehumanity.roi --update-readme`. Full report: "
        "[`reports/ROI_RANKINGS.md`](reports/ROI_RANKINGS.md) · "
        "all signals: [`data/roi_signals.csv`](data/roi_signals.csv)._",
        "",
        *keep,
        "",
        "### The 4 ROI books (never mix them up)",
        "",
        "| Book | Meaning | n | Net $ | Cost $ | ROI | Significant? |",
        "|---|---|---:|---:|---:|---:|---|",
        f"| A. Recorded demo exits | Closed demo trades (early exits) | {a['n_settled']} | "
        f"{_fmt_money(a['total_pnl_usd'])} | {_fmt_cost(a['staked_usd'])} | "
        f"{_fmt_pct(a['roi']*100 if a['roi'] is not None else None)} | n/a |",
        f"| B. BETs held to settlement | Emitted bets replayed at ladder stakes to $1/$0 | "
        f"{b['n_bets']} | {_fmt_money(b['total_net_pnl_usd'])} | {_fmt_cost(b['total_cost_usd'])} | "
        f"{_fmt_pct(b['roi_on_cost_net_pct'])} | {'yes' if (b['p_value'] or 1) < 0.05 else 'no'} |",
        f"| C. All settled signals (1 contract) | Headline: 1 contract per deduped signal | "
        f"{c['n_signals']} | {_fmt_money(c['net_usd'])} | {_fmt_cost(c['cost_usd'])} | "
        f"{_fmt_pct(c['roi_pct'])} | {'yes' if (c['p_value'] or 1) < 0.05 else 'no'} |",
        f"| D. Model-implied (promised) | Model EV at ladder stakes — hypothesis, not cash | "
        f"{c.get('ladder_n_bets', 0)} bets | {_fmt_money(p.get('model_implied_ladder_pnl_usd'))} | "
        f"{_fmt_cost(c.get('ladder_cost_usd'))} | n/a | n/a |",
        "",
        f"ROI = 100 × net ÷ cost, after the assumed fee "
        f"({p['fee_assumption']['fee_rate']}·p·(1−p)/contract). "
        f"Evidence: {inp['settled_signals_all']} settled signals → "
        f"{inp['settled_deduped']} deduped → {inp['distinct_settled_games']} distinct games "
        f"(RANKED needs ≥{p['min_ranked_games']} games).",
        "",
    ]
    L += _mini_group_table("By strategy", p["groups"].get("by_strategy", []))
    L += _mini_group_table("By validation gates passed",
                           p["groups"].get("by_gates_passed", []))
    L += _mini_group_table("By decision (did the BET filter help?)",
                           p["groups"].get("by_decision", []))
    L += ["### Best settled signals by ROI (top 8 of "
          f"{len(p['signals_ranked'])} deduped; a single signal's ROI is mostly "
          "entry-price luck — judge skill from the tables above)", "",
          "| # | Ticker | Result | Price $ | Edge | Gates | ROI% |",
          "|---:|---|---|---:|---:|---|---:|"]
    for r in p["signals_ranked"][:8]:
        L.append(f"| {r['roi_rank']} | {r['ticker']} | {'WIN' if r['win'] else 'lose'} | "
                 f"{r['price_usd']:.2f} | {r['edge']:+.3f} | {r['gates_passed']}/10 | "
                 f"{_fmt_pct(r['one_roi_pct'])} |")
    if not p["signals_ranked"]:
        L.append("| — | no settled signals yet | — | — | — | — | — |")
    L += ["",
          "**Reproduce (30 seconds, offline):** `python -m savehumanity.roi` "
          "regenerates everything · `python -m savehumanity.roi --verify-only` "
          "checks the hash · `python -m savehumanity.roi --update-readme` "
          "refreshes these tables. Net $ in tables C/group tables = 1 contract "
          "per signal after the assumed fee (gross + ladder detail in the full report).",
          ""]
    return "\n".join(L)


def splice_readme(text: str, snippet: str) -> str:
    """Replace the marked block in README text; ValueError if markers absent.

    Idempotent by construction: the regex consumes the whole old block
    (both comment markers including their closing `-->`, whatever note
    text sat inside them), so re-running never accumulates stray arrows.
    """
    import re
    pat = re.escape(README_BEGIN) + r".*?" + re.escape(README_END) + r"(?:\s*-->)+"
    block = (f"{README_BEGIN} (generated by savehumanity/roi.py — do not hand-edit) -->\n"
             f"{snippet}\n{README_END} -->")
    new, n = re.subn(pat, lambda m: block, text, count=1, flags=re.DOTALL)
    if n == 0:
        raise ValueError("ROI-TABLES markers not found — insert them at the "
                         "top of README.md first (see session log sh1beb199b)")
    return new


def update_readme(path, payload: dict) -> bool:
    """Splice fresh tables into `path`. Returns True if the file changed."""
    path = Path(path)
    old = path.read_text(encoding="utf-8")
    new = splice_readme(old, render_readme_tables(payload))
    if new == old:
        return False
    path.write_text(new, encoding="utf-8")
    return True


def readme_is_current(path, payload: dict) -> bool:
    path = Path(path)
    if not path.exists():
        return False
    try:
        return splice_readme(path.read_text(encoding="utf-8"),
                             render_readme_tables(payload)) == \
            path.read_text(encoding="utf-8")
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# IO / CLI
# ---------------------------------------------------------------------------

CSV_FIELDS = ["roi_rank", "signal_id", "ticker", "game_id", "strategy_id", "category",
              "side", "decision", "win", "price_usd", "model_prob", "market_prob",
              "edge", "ev_per_contract_usd", "disagreement", "gates_passed",
              "gates_total", "tier", "units", "one_cost_usd", "one_net_pnl_usd",
              "one_roi_pct", "ladder_contracts", "ladder_cost_usd", "ladder_net_usd",
              "model_implied_ladder_pnl_usd", "settlement_source", "evidence_ts"]


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def run(db_path="data/savehumanity.db", finals_db_path="data/savehumanity.sqlite3",
        out_md="reports/ROI_RANKINGS.md", out_html="reports/ROI_RANKINGS.html",
        out_json="data/roi_rankings.json", out_csv="data/roi_signals.csv",
        cfg: Config | None = None, readme_path=None) -> dict:
    """Build payload, stamp it, write artifacts (+ README tables if asked)."""
    payload = build_payload(db_path, finals_db_path, cfg=cfg)
    payload["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # payload_sha256 was computed over the volatile-free canonical form, so
    # stamping generated_at afterwards cannot change the fingerprint.
    for path, text in ((Path(out_md), render_markdown(payload)),
                       (Path(out_html), render_html(payload))):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(payload, indent=2, sort_keys=True,
                                         default=str), encoding="utf-8")
    write_csv(payload["signals_ranked"], Path(out_csv))
    readme_updated = update_readme(readme_path, payload) if readme_path else False
    return {"payload_sha256": payload["payload_sha256"],
            "settled_deduped": payload["inputs"]["settled_deduped"],
            "distinct_games": payload["inputs"]["distinct_settled_games"],
            "bet_book_net_usd": payload["books"]["B_bet_signals_held_to_settlement_ladder"]["total_net_pnl_usd"],
            "headline_roi_pct": payload["books"]["C_all_settled_signals_one_contract_deduped"]["roi_pct"],
            "readme_updated": readme_updated}


def verify(json_path, db_path="data/savehumanity.db",
           finals_db_path="data/savehumanity.sqlite3", cfg: Config | None = None,
           readme_path=None) -> bool:
    """True iff stored payload hash matches its contents, a rebuild, and
    (when `readme_path` is given) the README top tables are current."""
    stored = json.loads(Path(json_path).read_text(encoding="utf-8"))
    if payload_sha256(stored) != stored.get("payload_sha256"):
        return False
    fresh = build_payload(db_path, finals_db_path, cfg=cfg)
    if fresh.get("payload_sha256") != stored.get("payload_sha256"):
        return False
    return readme_is_current(readme_path, fresh) if readme_path else True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals-db", default="data/savehumanity.sqlite3")
    ap.add_argument("--out-md", default="reports/ROI_RANKINGS.md")
    ap.add_argument("--out-html", default="reports/ROI_RANKINGS.html")
    ap.add_argument("--out-json", default="data/roi_rankings.json")
    ap.add_argument("--out-csv", default="data/roi_signals.csv")
    ap.add_argument("--verify-only", action="store_true",
                    help="recompute and compare payload SHA-256; write nothing")
    ap.add_argument("--update-readme", nargs="?", const="README.md", default=None,
                    metavar="PATH",
                    help="also splice the ROI tables at the top of PATH "
                         "(default README.md); with --verify-only, check they are current")
    args = ap.parse_args(argv)
    if args.verify_only:
        ok = verify(args.out_json, args.db, args.finals_db,
                    readme_path=args.update_readme)
        print(json.dumps({"verify": "MATCH" if ok else "MISMATCH",
                          "payload": args.out_json}, indent=2))
        return 0 if ok else 1
    summary = run(args.db, args.finals_db, args.out_md, args.out_html,
                  args.out_json, args.out_csv, readme_path=args.update_readme)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
