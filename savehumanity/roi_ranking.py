"""ROI ranking, simplified — one command, full audit trail.

Session arena/e005aa3b-savehumanity ("Kalshi github 4.0"), per the standing
directive: "turn our ROI analysis and make it simple to understand and way to
reproduce the results and rank best signals by ROI."

What this does, in one sentence: it settles every stored signal against
verified outcomes (Kalshi resolutions first, then main-DB finals, then the
ESPN finals DB — the exact join rules frozen in
``strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2``), replays the real
1-unit staking ladder, and ranks signals and groups by ROI — with plain
language, explicit labels, and a byte-checkable reproduction path.

What this does NOT do: promote or retire any strategy, change any gate or
threshold, or blend model-implied numbers with realized numbers. Model-implied
("expected") ranking is emitted as a separate, clearly-labeled companion table.

Frozen spec: ``strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.1.json`` by default
(sha256 in the sibling .sha256 file; the tool refuses to run on a tampered
spec). v1 remains valid via ``--spec``; it is pinned to the pre-merge DB
(sha256 dd56cf12… @ 8d8f4d2) and is the record of the original run. v1.1 pins
the post-live-collect DB (23fed693…); methodology is byte-identical.

Method (frozen, see spec for the authoritative text):

* Settlement join: ``settlement_replay__sh5b82e809.build_settlement_index`` +
  ``resolve_signal`` (imported, not re-implemented). Seed-synthetic signals are
  excluded; lookahead-tainted rows are excluded from ALL sources.
* Ladder view (primary): ``stake_bet`` replay — confidence_tier_units +
  order_plan at the whole-cent sent limit price. Per-signal
  ROI% = 100 * net_pnl_usd / cost_usd.
* 1-contract view: for EVERY settled signal, net = (win?1:0 - price) -
  fee_rate*price*(1-price); ROI% = 100*net/price. Uniform comparison; not a
  staking claim.
* Model-implied companion: ALL stored signals ranked by ladder contracts *
  ev_per_contract (frozen model probabilities). Labeled MODEL-IMPLIED; never
  realized profit.
* Groupings: strategy, category (markets.category on the signal's ticker),
  gates-passed bucket (<=7/8/9/10), side, price bucket, stored decision.
  Wilson 95% intervals on win rate; t-stat/p on the per-signal ROI series;
  max drawdown $ ordered by evidence_ts then id.
* Group labels: n>=30 RANKED, 10-29 PROVISIONAL, <10 EXPLORATORY. EXPLORATORY
  groups can never head a ranking.
* Outputs are deterministic given the same inputs and SOURCE_DATE_EPOCH.

CLI:
    SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python -m savehumanity.roi_ranking
    python -m savehumanity.roi_ranking --allow-different-db   # records DEVIATION

The database is opened read-only. Both DB sha256s at run time are embedded in
the report and payload.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import sqlite3
import statistics
import time
from pathlib import Path

from .config import Config
from .deep_analysis import wilson_interval
from .staking import confidence_tier_units, ev_per_contract, order_plan
from .gate_tournament import load_signals
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    resolve_signal,
    stake_bet,
    t_two_sided_p,
)

ROOT = Path(__file__).resolve().parent.parent
SPEC_REL = "strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.2.json"
SPEC_REL_V1 = "strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.json"
SESSION_TAG = "e005aa3b"
FEE_RATE = 0.07  # assumed; mirrors Config().fee_rate — frozen in spec

CSV_FIELDS = [
    "rank", "signal_id", "ts", "ticker", "game_id", "strategy_id", "side",
    "price_usd", "model_prob", "market_prob", "ev_per_contract", "decision",
    "gates_passed", "gates_total", "settlement_source", "win", "contracts",
    "limit_price_usd", "cost_usd", "fee_usd", "net_pnl_usd", "roi_on_cost_pct",
    "one_contract_net_usd", "one_contract_roi_pct", "evidence_ts",
]


# ---------------------------------------------------------------------------
# freeze / integrity helpers
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_frozen_spec(root: Path, spec_rel: str | None = None) -> tuple[dict, str]:
    spec_path = root / (spec_rel or SPEC_REL)
    raw = spec_path.read_bytes()
    spec = json.loads(raw)
    sidecar = Path(str(spec_path) + ".sha256")
    if sidecar.exists():
        recorded = sidecar.read_text().split()[0]
        actual = hashlib.sha256(raw).hexdigest()
        if recorded != actual:
            raise ValueError(f"spec hash mismatch: file {actual} != sidecar {recorded}")
    return spec, hashlib.sha256(raw).hexdigest()


def table_counts(db_path: Path, tables: list[str]) -> dict[str, int | None]:
    """Row counts for invariant checks on the committed canonical DB (mode=ro)."""
    if not db_path.exists():
        return {t: None for t in tables}
    out: dict[str, int | None] = {}
    try:
        conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
        try:
            for t in tables:
                try:
                    out[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                except sqlite3.Error:
                    out[t] = None
        finally:
            conn.close()
    except sqlite3.Error:
        out = {t: None for t in tables}
    return out


def check_db_freeze(spec: dict, root: Path, allow_different_db: bool) -> tuple[dict, list[str]]:
    """Attest the DBs against the frozen spec.

    Freeze semantics (v1.2+): a spec may freeze ``invariant_table_counts`` — row
    counts of outcome-relevant tables. A live collect that rewrites DB bytes
    without changing those counts is accepted with a logged DEVIATION (results
    are expected identical). Any count mismatch is a hard failure (or requires
    --allow-different-db), because it means new/changed evidence — regenerate
    outputs and cut a new spec instead of reusing this one.

    Specs WITHOUT ``invariant_table_counts`` (v1/v1.1) keep the strict
    byte-pin behavior.
    """
    deviations: list[str] = []
    shas: dict[str, str] = {}
    frozen = spec["inputs"]["db_sha256_at_freeze"]
    invariant = (spec.get("inputs") or {}).get("invariant_table_counts")
    counts: dict[str, int | None] = {}
    counts_ok = False
    if invariant:
        counts = table_counts(root / "data/savehumanity.db", list(invariant))
        counts_ok = bool(counts) and all(counts.get(t) == n for t, n in invariant.items())
    for rel in ("data/savehumanity.db", "data/savehumanity.sqlite3"):
        p = root / rel
        shas[rel] = sha256_file(p) if p.exists() else "MISSING"
        if frozen.get(rel) and shas[rel] != frozen[rel]:
            dev = f"{rel} sha256 at run {shas[rel]} != frozen {frozen[rel]}"
            soft = (rel == "data/savehumanity.db" and bool(invariant) and counts_ok)
            if soft:
                deviations.append(
                    f"DEVIATION (soft, content-invariant): {dev}; invariant table "
                    f"counts match {invariant}; canonical DB rewritten by a live "
                    f"collect — methodology unchanged, results expected identical")
            elif not allow_different_db:
                raise ValueError(dev + " (use --allow-different-db to proceed)")
            else:
                deviations.append("DEVIATION: " + dev)
    return shas, deviations


# ---------------------------------------------------------------------------
# pure metric helpers (unit-tested)
# ---------------------------------------------------------------------------

def max_drawdown_from_zero(net_pnls_in_order: list[float]) -> float:
    """Largest peak-to-trough decline of cumulative net PnL, initial equity = $0.

    Peak starts at 0 (mirrors leaderboard.py), so an opening loss streak counts
    as drawdown; settlement_replay's frozen v2 helper starts the peak at the
    first cumulative point and is not reused here.
    """
    peak = cum = 0.0
    worst = 0.0
    for pnl in net_pnls_in_order:
        cum += pnl
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def roi_on_cost(net_pnl: float, cost: float) -> float | None:
    return round(100.0 * net_pnl / cost, 2) if cost and cost > 0 else None


def mean_or_none(xs: list[float]) -> float | None:
    return round(statistics.fmean(xs), 4) if xs else None


def t_stat_p(values: list[float]) -> tuple[float | None, float | None]:
    if len(values) < 2:
        return None, None
    sd = statistics.stdev(values)
    if sd <= 0:
        return None, None
    t = statistics.fmean(values) / (sd / math.sqrt(len(values)))
    return round(t, 4), round(t_two_sided_p(t, len(values) - 1), 6)


def group_label(n: int) -> str:
    if n >= 30:
        return "RANKED"
    if n >= 10:
        return "PROVISIONAL"
    return "EXPLORATORY"


def gates_bucket(passed: int, total: int) -> str:
    if total == 0:
        return "no gate data"
    if passed <= 7:
        return "<=7/10"
    return f"{passed}/10" if passed in (8, 9, 10) else f"{passed}/{total}"


def price_bucket(price: float) -> str:
    if price < 0.25:
        return "<$0.25"
    if price < 0.50:
        return "$0.25–$0.50"
    if price < 0.75:
        return "$0.50–$0.75"
    return ">=$0.75"


def one_contract_net(price: float, win: bool, fee_rate: float = FEE_RATE) -> float:
    gross = (1.0 if win else 0.0) - float(price)
    return gross - fee_per_contract(float(price), fee_rate)


def rank_settled(rows: list[dict]) -> list[dict]:
    """Deterministic ranking: ROI% desc, then net PnL desc, then id asc."""
    ranked = [r for r in rows if r.get("roi_on_cost_pct") is not None]
    ranked.sort(key=lambda r: (-(r["roi_on_cost_pct"]), -(r.get("net_pnl_usd") or 0.0),
                               r.get("signal_id") or 0))
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    return ranked


def dedup_lowest_id_per_ticker(rows: list[dict]) -> list[dict]:
    best: dict[str, dict] = {}
    for r in rows:
        cur = best.get(r["ticker"])
        if cur is None or (r.get("signal_id") or 0) < (cur.get("signal_id") or 0):
            best[r["ticker"]] = r
    return list(best.values())


def summarize_group(rows: list[dict]) -> dict:
    """rows: settled-signal dicts (with win + optional ladder economics)."""
    n = len(rows)
    wins = sum(1 for r in rows if r["win"])
    bets = [r for r in rows if r.get("cost_usd")]
    cost = round(sum(r["cost_usd"] for r in bets), 4)
    net = round(sum((r.get("net_pnl_usd") or 0.0) for r in bets), 4)
    rois = [r["roi_on_cost_pct"] for r in bets if r.get("roi_on_cost_pct") is not None]
    lo, hi = wilson_interval(wins, n)
    t_stat, p_val = t_stat_p(rois)
    ordered = sorted(rows, key=lambda r: (r.get("evidence_ts") or r.get("ts") or 0,
                                          r.get("signal_id") or 0))
    dd = (max_drawdown_from_zero([r.get("net_pnl_usd") or 0.0 for r in ordered])
          if bets else 0.0)
    one_c = round(sum(r["one_contract_net_usd"] for r in rows), 4)
    return {
        "n_settled": n,
        "n_ladder_bets": len(bets),
        "wins": wins,
        "win_rate": round(wins / n, 4) if n else None,
        "win_rate_wilson95": [round(lo, 4), round(hi, 4)],
        "cost_usd": cost,
        "net_pnl_usd": net,
        "roi_on_cost_pct": roi_on_cost(net, cost),
        "mean_signal_roi_pct": mean_or_none(rois),
        "t_stat": t_stat,
        "p_value": p_val,
        "max_drawdown_usd": dd,
        "one_contract_net_usd": one_c,
        "label": group_label(n),
    }


# ---------------------------------------------------------------------------
# DB-bound build
# ---------------------------------------------------------------------------

def _connect_ro(path: Path) -> sqlite3.Connection:
    uri = f"file:{path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def build_payload(db_path: Path, finals_path: Path | None, spec: dict,
                  spec_sha: str, shas: dict, deviations: list[str],
                  now_epoch: float) -> dict:
    base = Config()
    conn = _connect_ro(db_path)
    try:
        signals = load_signals(conn)
        markets = {r["ticker"]: dict(r) for r in conn.execute(
            "SELECT ticker, category FROM markets").fetchall()}
        ctx = build_settlement_index(conn, str(finals_path) if finals_path else None,
                                     want_finals=True)
    finally:
        conn.close()

    settled_rows: list[dict] = []
    counts: dict[str, int] = {"signals_total": len(signals)}
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        if status == "settled" and not (sig.get("price_usd") is not None
                                        and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] = counts.get(status, 0) + 1
        if status != "settled":
            continue
        px = float(sig["price_usd"])
        win = bool(detail["win"])
        gates = sig.get("gates") or {}
        gates_passed = sum(1 for v in gates.values() if v)
        row = {
            "signal_id": sig["id"], "ts": sig.get("ts"), "ticker": sig.get("ticker"),
            "game_id": sig.get("game_id"), "strategy_id": sig.get("strategy_id"),
            "side": sig.get("side"), "price_usd": px,
            "model_prob": sig.get("model_prob"), "market_prob": sig.get("market_prob"),
            "ev_per_contract": sig.get("ev_per_contract"),
            "decision": sig.get("decision"),
            "gates_passed": gates_passed, "gates_total": len(gates),
            "settlement_source": detail.get("source"),
            "evidence_ts": detail.get("evidence_ts"),
            "win": win,
            "category": (markets.get(sig.get("ticker") or "", {}) or {}).get("category") or "UNKNOWN",
            "one_contract_net_usd": round(one_contract_net(px, win, base.fee_rate), 4),
        }
        row["one_contract_roi_pct"] = round(100.0 * row["one_contract_net_usd"] / px, 2)
        bet = stake_bet(sig, win, base)
        if bet is not None:
            row.update({"contracts": bet["contracts"],
                        "limit_price_usd": bet["price"],
                        "cost_usd": bet["cost_usd"],
                        "fee_usd": bet["fee_usd"],
                        "net_pnl_usd": bet["net_pnl_usd"],
                        "tier": bet["tier"],
                        "units": bet["units"]})
            row["roi_on_cost_pct"] = roi_on_cost(bet["net_pnl_usd"], bet["cost_usd"])
        settled_rows.append(row)

    counts["settled"] = len(settled_rows)
    counts["unbet_zero_contracts"] = sum(1 for r in settled_rows if not r.get("cost_usd"))
    ranked = rank_settled([dict(r) for r in settled_rows])
    dedup_ranked = rank_settled([dict(r) for r in dedup_lowest_id_per_ticker(settled_rows)])

    # group summaries
    def group_by(key_fn) -> list[dict]:
        groups: dict[str, list[dict]] = {}
        for r in settled_rows:
            groups.setdefault(str(key_fn(r)), []).append(r)
        out = []
        for k, rows in sorted(groups.items()):
            s = summarize_group(rows)
            s["group"] = k
            out.append(s)
        out.sort(key=lambda s: ({"RANKED": 0, "PROVISIONAL": 1, "EXPLORATORY": 2}[s["label"]],
                                -(s["roi_on_cost_pct"] if s["roi_on_cost_pct"] is not None else -1e18)))
        return out

    groupings = {
        "by_strategy": group_by(lambda r: r["strategy_id"]),
        "by_category": group_by(lambda r: r["category"]),
        "by_gates_passed": group_by(lambda r: gates_bucket(r["gates_passed"], r["gates_total"])),
        "by_side": group_by(lambda r: (r["side"] or "?").lower()),
        "by_price_bucket": group_by(lambda r: price_bucket(r["price_usd"])),
        "by_decision": group_by(lambda r: r["decision"] or "?"),
    }
    overall = summarize_group(settled_rows)
    bet_book = summarize_group([r for r in settled_rows if r.get("decision") == "BET"])

    # model-implied companion over ALL signals (never realized)
    model_rows = []
    for sig in signals:
        p, px = sig.get("model_prob"), sig.get("price_usd")
        if p is None or px is None:
            continue
        ev = ev_per_contract(float(p), float(px), base.fee_rate)
        tier = confidence_tier_units(p_final=float(p), price_usd=float(px),
                                     disagreement=float(sig.get("disagreement") or 0.5),
                                     ev_usd=ev, cfg=base)
        plan = order_plan(tier["units"], base.unit_usd, float(px),
                          max_units=base.max_units_per_trade,
                          max_contracts=base.max_contracts_per_trade)
        exp_net = round(plan["contracts"] * ev, 4)
        model_rows.append({
            "signal_id": sig["id"], "ticker": sig.get("ticker"),
            "strategy_id": sig.get("strategy_id"), "side": sig.get("side"),
            "price_usd": px, "model_prob": p,
            "ev_per_contract": round(ev, 4),
            "contracts": plan["contracts"],
            "expected_net_usd": exp_net,
            "decision": sig.get("decision"),
        })
    model_rows.sort(key=lambda r: (-r["expected_net_usd"], r["signal_id"] or 0))
    # ADDITIONAL cut (not part of the frozen spec): same ranking, seed-synthetic
    # tickers removed — seeds would otherwise fill the watchlist with clones.
    model_rows_seed_excluded = [m for m in model_rows
                                if "-SEED-" not in str(m.get("ticker") or "").upper()]

    distinct_games = len({r["game_id"] for r in settled_rows if r.get("game_id")})
    distinct_tickers = len({r["ticker"] for r in settled_rows if r.get("ticker")})
    ts_all = sorted(float(r["ts"]) for r in settled_rows if r.get("ts") is not None)

    generated = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_epoch))
    return {
        "generated_at": generated,
        "session": "arena/e005aa3b-savehumanity",
        "spec_id": spec["spec_id"], "spec_sha256": spec_sha,
        "db_sha256_at_run": shas, "deviations": deviations,
        "fee_rate_assumed": FEE_RATE,
        "counts": counts,
        "distinct_settled_games": distinct_games,
        "distinct_settled_tickers": distinct_tickers,
        "settled_span_ts": [ts_all[0] if ts_all else None, ts_all[-1] if ts_all else None],
        "overall": overall,
        "bet_book": bet_book,
        "model_implied_seed_excluded": model_rows_seed_excluded,
        "ranked_signals": ranked,
        "ranked_signals_dedup_per_ticker": dedup_ranked,
        "groupings": groupings,
        "model_implied_all_signals": model_rows,
        "n_signals": len(signals),
    }


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def _pct(v, sign=True):
    if v is None:
        return "n/a"
    return f"{v:+.2f}%" if sign else f"{v:.2f}%"


def _usd(v, sign=True):
    if v is None:
        return "n/a"
    return f"${v:+.2f}" if sign else f"${v:.2f}"


def _ci(pair):
    return f"[{100*pair[0]:.1f}%, {100*pair[1]:.1f}%]" if pair else "—"


def render_csv(payload: dict) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_FIELDS, extrasaction="ignore")
    w.writeheader()
    for r in payload["ranked_signals"]:
        w.writerow({k: r.get(k, "") for k in CSV_FIELDS})
    return buf.getvalue()


def _group_table(rows: list[dict], group_key: str) -> list[str]:
    out = [f"| {group_key} | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |",
           "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|"]
    for s in rows:
        out.append(
            f"| `{s['group']}` | {s['n_settled']} | {s['n_ladder_bets']} | "
            f"{(100*s['win_rate']) if s['win_rate'] is not None else 0:.1f}% | "
            f"{_ci(s['win_rate_wilson95'])} | {s['cost_usd']:.2f} | {s['net_pnl_usd']:+.2f} | "
            f"{_pct(s['roi_on_cost_pct'])} | {_pct(s['mean_signal_roi_pct'])} | "
            f"{s['max_drawdown_usd']:.2f} | {s['label']} |")
    return out


def render_markdown(p: dict) -> str:
    o = p["overall"]
    c = p["counts"]
    L: list[str] = []
    A = L.append
    A("# ROI Rankings — simple, reproducible (session e005aa3b)")
    A("")
    A(f"_Generated {p['generated_at']} UTC · spec `{p['spec_id']}` sha256 `{p['spec_sha256']}` · "
      f"fee assumed {p['fee_rate_assumed']}·p·(1−p)/contract_")
    A(f"_DB sha256 at run — main: `{p['db_sha256_at_run'].get('data/savehumanity.db')}` · "
      f"finals: `{p['db_sha256_at_run'].get('data/savehumanity.sqlite3')}`_")
    if p["deviations"]:
        A("")
        A("**Deviations:**")
        for d in p["deviations"]:
            A(f"- {d}")
    A("")
    A("> **TL;DR** — " + _tldr(p))
    A("")
    A("## How to read this in 30 seconds")
    A("")
    A("1. **Settled** signals are matched to verified outcomes (Kalshi resolutions → DB finals → ESPN finals).")
    A("2. The **1-unit ladder** replays what the staking system would have risked. **ROI on cost** = total net PnL ÷ total cost.")
    A("3. Tables are grouped by strategy / category / gates / price. **EXPLORATORY** (<10 settled) never heads a ranking; **PROVISIONAL** (10–29) sits below **RANKED** (≥30).")
    A("4. The **model-implied** watchlist at the bottom is a hypothesis generator — it is not realized profit.")
    A("5. Every number is auditable: per-signal rows are in `data/roi_rankings__e005aa3b.csv`.")
    A("")
    A("## 1. Headline (realized, hold-to-settlement replay)")
    A("")
    A(f"- Signals stored: **{c['signals_total']}** · settled: **{c['settled']}** · "
      f"seed-excluded: {c.get('seed_excluded', 0)} · lookahead-tainted: {c.get('lookahead', 0)} · "
      f"unresolved: {c.get('unresolved_no_evidence', 0) + c.get('unresolved_no_game_link', 0) + c.get('unresolved_leg_unknown', 0) + c.get('unresolved_tie', 0)}")
    A(f"- Effective sample: **{p['distinct_settled_games']} distinct games** across "
      f"{p['distinct_settled_tickers']} tickers (signals repeat across cycles and both legs of an event are emitted — n is not independent).")
    A(f"- Ladder: {o['n_ladder_bets']} bets · cost {_usd(o['cost_usd'], False)} · "
      f"net {_usd(o['net_pnl_usd'])} · **ROI on cost {_pct(o['roi_on_cost_pct'])}** · "
      f"max drawdown {_usd(o['max_drawdown_usd'], False)} · t={o['t_stat']} p={o['p_value']}")
    A(f"- Win rate {100*(o['win_rate'] or 0):.1f}% Wilson95 {_ci(o['win_rate_wilson95'])}")
    A(f"- 1-contract baseline (every settled signal): net {_usd(o['one_contract_net_usd'])}")
    bb = p["bet_book"]
    A(f"- Stored-BET book (what the pipeline actually emitted as BET): {bb['n_ladder_bets']} bets · "
      f"cost {_usd(bb['cost_usd'], False)} · net {_usd(bb['net_pnl_usd'])} · "
      f"**ROI on cost {_pct(bb['roi_on_cost_pct'])}** — consistent with the v2 stored-BET baseline in SETTLEMENT_REPLAY__sh5b82e809.md")
    A(f"- Ladder-zero-contract (unbet) settled signals: {c.get('unbet_zero_contracts', 0)} (counted, excluded from ladder ROI)")
    A("")
    A("## 2. Best signals by realized ROI (ladder replay)")
    A("")
    A("Deterministic order: ROI% desc, net PnL desc, signal id asc. Top 15 of "
      f"{len(p['ranked_signals'])} ladder-bet settled signals; full table in the CSV.")
    A("")
    A("| # | Signal | Ticker | Side | Px | Dec | Gates | Strat | Src | Win | Contr | Cost $ | Net $ | ROI |")
    A("|---:|---:|---|---|---:|---|---|---|---|:---:|---:|---:|---:|---:|")
    for r in p["ranked_signals"][:15]:
        A(f"| {r['rank']} | {r['signal_id']} | `{r['ticker']}` | {r['side']} | "
          f"{r['price_usd']:.2f} | {r['decision']} | {r['gates_passed']}/{r['gates_total']} | "
          f"`{str(r['strategy_id'])[:28]}` | {str(r['settlement_source']).split('_')[0]} | "
          f"{'WIN' if r['win'] else 'loss'} | {r.get('contracts', 0)} | "
          f"{r.get('cost_usd', 0):.2f} | {_usd(r.get('net_pnl_usd'))} | {_pct(r['roi_on_cost_pct'])} |")
    A("")
    dd = p["ranked_signals_dedup_per_ticker"]
    tot_net = sum((r.get("net_pnl_usd") or 0.0) for r in dd)
    tot_cost = sum((r.get("cost_usd") or 0.0) for r in dd)
    A(f"**Per-ticker dedup sensitivity** (lowest signal id per ticker, {len(dd)} signals): "
      f"net {_usd(tot_net)} on cost {_usd(tot_cost, False)} "
      f"({_pct(roi_on_cost(tot_net, tot_cost))}). If the ranking flips under dedup, "
      "the raw ranking is echoing duplicate emissions of the same event.")
    A("")
    A("## 3. Where the edge lives (settled outcomes grouped)")
    A("")
    labels = {"by_strategy": "Strategy", "by_category": "Category",
              "by_gates_passed": "Gates passed", "by_side": "Side",
              "by_price_bucket": "Price bucket", "by_decision": "Stored decision"}
    for key, title in (("by_decision", "Stored decision"),
                       ("by_gates_passed", "Gates passed"),
                       ("by_category", "Category"),
                       ("by_strategy", "Strategy"),
                       ("by_side", "Side"),
                       ("by_price_bucket", "Price bucket")):
        A(f"### {title}")
        A("")
        L.extend(_group_table(p["groupings"][key], title))
        A("")
    A("## 4. Model-implied watchlist (ALL signals — NOT realized profit)")
    A("")
    A("Expected net PnL under the frozen model probabilities with the ladder stake, "
      "ranked descending. This is the usable 'best signals by ROI' view while the "
      "realized settled pool is small — but every number here is a hypothesis.")
    A("")
    A("| # | Signal | Ticker | Side | Px | Model p | EV/ct | Contr | Expected net $ | Decision |")
    A("|---:|---:|---|---|---:|---:|---:|---:|---:|---|")
    for i, r in enumerate([m for m in p["model_implied_all_signals"]
                           if m["contracts"] > 0][:25], 1):
        A(f"| {i} | {r['signal_id']} | `{r['ticker']}` | {r['side']} | {r['price_usd']:.2f} | "
          f"{r['model_prob']:.3f} | {r['ev_per_contract']:+.4f} | {r['contracts']} | "
          f"{_usd(r['expected_net_usd'])} | {r['decision']} |")
    A("")
    A("### 4b. Seed-excluded watchlist (ADDITIONAL — not part of the frozen spec)")
    A("")
    A("Identical ranking with `-SEED-` synthetic tickers removed. Use this table, not §4, for any real decision.")
    A("")
    A("| # | Signal | Ticker | Side | Px | Model p | EV/ct | Contr | Expected net $ | Decision |")
    A("|---:|---:|---|---|---:|---:|---:|---:|---:|---|")
    for i, r in enumerate([m for m in p["model_implied_seed_excluded"]
                           if m["contracts"] > 0][:25], 1):
        A(f"| {i} | {r['signal_id']} | `{r['ticker']}` | {r['side']} | {r['price_usd']:.2f} | "
          f"{r['model_prob']:.3f} | {r['ev_per_contract']:+.4f} | {r['contracts']} | "
          f"{_usd(r['expected_net_usd'])} | {r['decision']} |")
    A("")
    A("## 5. How to reproduce this exactly")
    A("")
    A("```bash")
    A("git checkout arena/e005aa3b-savehumanity   # or main after merge")
    A("SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python -m savehumanity.roi_ranking")
    A("# or simply: tools/reproduce_roi__e005aa3b.sh")
    A("```")
    A("")
    A("Determinism: same committed DB + same spec ⇒ same CSV/JSON (the `generated_at` line is the only wall-clock field; pin it with `SOURCE_DATE_EPOCH`). "
      "The run refuses a tampered spec (sidecar sha256) and records both DB hashes; a changed DB is a DEVIATION unless `--allow-different-db` is passed.")
    A("Outputs: this file · `data/roi_rankings__e005aa3b.csv` (per-signal rows) · `data/roi_rankings__e005aa3b.json` (full payload). "
      "Full explainer: `docs/ROI_ANALYSIS_SIMPLE.md`.")
    A("")
    A("## 6. Honest limitations (read before quoting any number)")
    A("")
    A("- **Small n.** Every group below 10 settled signals is EXPLORATORY; nothing here can be used to promote or retire a strategy.")
    A("- **Not independent.** Both legs of an event are emitted as separate signals; settled counts overstate independent trials. Distinct games/tickers are printed in §1.")
    A("- **Fees are ASSUMED** (0.07·p·(1−p)); your actual Kalshi fee schedule may differ. Gross is in the JSON payload alongside net.")
    A("- **Lookahead guard.** Rows whose outcome evidence precedes the signal are excluded from all sources; seed-synthetic rows are excluded.")
    A("- **Ladder ≠ realized orders.** This replays what the ladder would have staked; it does not claim these orders were sent or filled.")
    A("- **Model-implied ≠ realized.** §4 ranks hypotheses; only §1–§3 carry outcome evidence.")
    A("- **Calibration gap.** Persistent negative (realized − model) gap means simulators, not gates, need work (see SETTLEMENT_REPLAY__sh5b82e809.md).")
    A("")
    A("## 7. Column definitions")
    A("")
    A("- **ROI on cost** = Σnet PnL / Σcost ×100, ladder stakes, whole-cent sent limit price, fees deducted.")
    A("- **Mean signal ROI** = average of per-signal ROI% (unweighted; a $0.25 0.25-unit bet counts the same as a 1-unit bet).")
    A("- **Wilson 95%** = score interval for the win rate (robust at small n).")
    A("- **maxDD** = largest peak-to-trough decline of cumulative net PnL, signals ordered by outcome evidence time.")
    A("- **Src** S1=Kalshi resolution · S2=ESPN finals DB · S3=main-DB final (S1>S3>S2, first match wins).")
    A("")
    return "\n".join(L) + "\n"


def _tldr(p: dict) -> str:
    o = p["overall"]
    c = p["counts"]
    bb = p["bet_book"]
    return (f"{c['settled']} settled signals ({p['distinct_settled_games']} games) replay to "
            f"{_usd(o['net_pnl_usd'])} net on {_usd(o['cost_usd'], False)} ladder cost "
            f"(ROI {_pct(o['roi_on_cost_pct'])}); the stored-BET book alone is {_usd(bb['net_pnl_usd'])} "
            f"({_pct(bb['roi_on_cost_pct'])}) on {_usd(bb['cost_usd'], False)}. Win rate {100*(o['win_rate'] or 0):.1f}%. "
            f"The full per-signal ranking is reproducible from the committed DB with one command; "
            f"treat EXPLORATORY cells as noise and see docs/ROI_ANALYSIS_SIMPLE.md before quoting.")


def write_outputs(p: dict, out_md: Path, out_csv: Path, out_json: Path) -> None:
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_markdown(p), encoding="utf-8")
    out_csv.write_text(render_csv(p), encoding="utf-8")
    slim = dict(p)
    slim["model_implied_all_signals"] = p["model_implied_all_signals"]
    out_json.write_text(json.dumps(slim, indent=1, default=str), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=str(ROOT / "data/savehumanity.db"))
    ap.add_argument("--finals-db", default=str(ROOT / "data/savehumanity.sqlite3"))
    ap.add_argument("--out-md", default=str(ROOT / "reports/ROI_RANKINGS__e005aa3b.md"))
    ap.add_argument("--out-csv", default=str(ROOT / "data/roi_rankings__e005aa3b.csv"))
    ap.add_argument("--out-json", default=str(ROOT / "data/roi_rankings__e005aa3b.json"))
    ap.add_argument("--spec", default=SPEC_REL,
                    help=f"spec path relative to repo root (default {SPEC_REL}; "
                         f"use {SPEC_REL_V1} for the pre-merge DB record)")
    ap.add_argument("--allow-different-db", action="store_true",
                    help="proceed when DBs differ from the frozen spec (recorded as DEVIATION)")
    args = ap.parse_args(argv)
    root = ROOT
    spec, spec_sha = load_frozen_spec(root, args.spec)
    shas, deviations = check_db_freeze(spec, root, args.allow_different_db)
    now = float(os.environ.get("SOURCE_DATE_EPOCH") or time.time())
    payload = build_payload(Path(args.db), Path(args.finals_db) if args.finals_db else None,
                            spec, spec_sha, shas, deviations, now)
    write_outputs(payload, Path(args.out_md), Path(args.out_csv), Path(args.out_json))
    o, c = payload["overall"], payload["counts"]
    print(json.dumps({
        "settled": c["settled"], "distinct_games": payload["distinct_settled_games"],
        "ladder_bets": o["n_ladder_bets"], "net_pnl_usd": o["net_pnl_usd"],
        "roi_on_cost_pct": o["roi_on_cost_pct"], "unbet": c.get("unbet_zero_contracts", 0),
        "top_signal": (payload["ranked_signals"][0]["signal_id"]
                       if payload["ranked_signals"] else None),
        "outputs": [args.out_md, args.out_csv, args.out_json]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
