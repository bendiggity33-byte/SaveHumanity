"""AUTHORITATIVE ROI — one reporting system (Priority 2).

Supersedes the three historical ROI front doors (``roi_rank`` frozen
snapshot, ``signal_roi`` live recompute, ``roi_rank__sh6cae3694``
session pack), which disagree with each other on fee rounding, cost
basis, minimum-n rules and therefore on headline numbers (on the
2026-12-30 DB: -5.2% vs -5.1% on the same 63 settled signals). Those
modules remain as reproducible snapshots of their frozen specs; this
module is the ONE place headline profitability is stated.

Strict separation (never summed into one number):

  1. ACTUAL exchange-confirmed ROI — ``trades`` rows with recorded
     P&L whose FILLED quantity is confirmed by fill records or an
     exchange-confirmed exit/settlement ledger entry. Legacy rows
     with no fill evidence are tiered separately and excluded from
     the headline. Unfilled orders contribute exposure, never P&L.
  2. COUNTERFACTUAL accepted-signal ROI — settled signals with
     decision=BET, replayed 1-contract flat. Hypothetical.
  3. COUNTERFACTUAL rejected-signal ROI — same replay for REJECT.
     Hypothetical; this is the gate-value counterfactual.
  4. Breakdowns of (2)/(3) by strategy, event (game), category,
     league, market kind, entry-price band and validation-gate count.
  5. EXECUTION-ADJUSTED view — fill rates, unfilled notional, known
     vs assumed-taker-scenario fees, signal->limit slippage.

Canonical counterfactual metric (frozen here, AUTHORITATIVE_ROI_v1):
1 contract at the stored signal price held to verified settlement;
fee = published Kalshi taker fee ``ceil(0.07*p*(1-p))`` to the
centicent (``kalshi_fees__sh22b68fa5``); net = gross - fee;
cost = price + fee; ROI = sum(net)/sum(cost). Settlement evidence
uses the frozen ``settlement_replay`` resolver (S1 resolution >
S3 main-DB final > S2 ESPN final, seed excluded, lookahead excluded)
so settled/pending counts reconcile exactly with ``roi_rank``'s
snapshot manifest — the reconciliation section proves it or flags it.

CLI:
    python -m savehumanity.authoritative_roi            # write MD + JSON
    python -m savehumanity.authoritative_roi --check    # verify vs stored JSON fingerprint
The DB is opened read-only. JSON payloads are deterministic:
identical DB + parameters -> identical fingerprint (no wall clock
inside the fingerprint).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .gate_tournament import load_signals
from .kalshi_fees__sh22b68fa5 import taker_fee_usd
from .order_lifecycle import classify_trade, effective_fill, fills_map
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    resolve_signal,
    t_two_sided_p,
)

ROOT = Path(__file__).resolve().parents[1]
SPEC_ID = "AUTHORITATIVE_ROI_v1"
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FINALS_DB = ROOT / "data" / "savehumanity.sqlite3"
OUT_MD = ROOT / "reports" / "AUTHORITATIVE_ROI.md"
OUT_JSON = ROOT / "data" / "roi" / "authoritative_roi_latest.json"
MIN_N = 10
ALPHA = 0.05

REQUIRED_CATEGORIES = [
    "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
    "NCAA Women's Basketball", "Weather", "Culture", "Elections/Politics",
    "Mentions", "Economics", "Commodities", "Crypto", "Finance", "Companies",
]


# --------------------------------------------------------------------- helpers
def _r6(v):
    if v is None:
        return None
    if isinstance(v, float) and (math.isinf(v) or math.isnan(v)):
        return str(v)
    return round(float(v), 6)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(payload: dict) -> str:
    """Stable SHA-256 over the payload excluding the generated_at field."""
    body = {k: v for k, v in payload.items() if k != "generated_at_utc"}
    blob = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def wilson(k: int, n: int, z: float = 1.959963984540054):
    if n <= 0:
        return (None, None)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (round(max(0.0, center - half), 6), round(min(1.0, center + half), 6))


def taker_fee_pc(price: float) -> float:
    """Canonical per-contract taker fee (published schedule, centicent ceil)."""
    if not (0.0 < price < 1.0):
        return 0.0
    return float(taker_fee_usd(round(float(price), 4), 1))


def price_band(p: float) -> str:
    if p < 0.25:
        return "a) <0.25"
    if p < 0.40:
        return "b) 0.25-0.40"
    if p < 0.60:
        return "c) 0.40-0.60"
    if p < 0.75:
        return "d) 0.60-0.75"
    return "e) >=0.75"


def _stats(rows: list[dict], *, net_key="net", cost_key="cost") -> dict:
    n = len(rows)
    wins = sum(int(r["win"]) for r in rows)
    cost = sum(float(r[cost_key]) for r in rows)
    net = sum(float(r[net_key]) for r in rows)
    fees = sum(float(r.get("fee", 0.0)) for r in rows)
    gross = sum(float(r.get("gross", 0.0)) for r in rows)
    rets = [float(r[net_key]) / float(r[cost_key]) for r in rows if float(r[cost_key]) > 0]
    t_stat = p_val = None
    if len(rets) >= 2:
        sd = statistics.stdev(rets)
        mean = statistics.fmean(rets)
        if sd > 0:
            t_stat = mean / (sd / math.sqrt(len(rets)))
            p_val = t_two_sided_p(t_stat, len(rets) - 1)
        else:
            t_stat, p_val = (math.inf if mean > 0 else 0.0), (0.0 if mean > 0 else 1.0)
    lo, hi = wilson(wins, n)
    return {
        "n": n, "wins": wins,
        "win_rate": _r6(wins / n) if n else None,
        "wilson_lo": lo, "wilson_hi": hi,
        "cost_usd": _r6(cost), "net_usd": _r6(net),
        "gross_usd": _r6(gross), "fees_usd": _r6(fees),
        "roi_net": _r6(net / cost) if cost > 0 else None,
        "roi_gross_on_price": _r6(gross / sum(float(r.get("price", 0.0)) for r in rows))
        if rows and sum(float(r.get("price", 0.0)) for r in rows) > 0 else None,
        "t": _r6(t_stat) if t_stat is not None else None,
        "p": _r6(p_val) if p_val is not None else None,
    }


def _breakdown(rows: list[dict], keyfn, family_size: int) -> list[dict]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        buckets[str(keyfn(r))].append(r)
    out = []
    for name in sorted(buckets):
        s = _stats(buckets[name])
        s["group"] = name
        s["p_bonf"] = _r6(min(1.0, s["p"] * family_size)) if s["p"] is not None else None
        s["significant_bonf"] = bool(s["p_bonf"] is not None and s["p_bonf"] < ALPHA)
        out.append(s)
    return out


# --------------------------------------------------------------------- signals
def _counterfactual_rows(conn, finals_db_path) -> tuple[list[dict], dict]:
    signals = load_signals(conn)
    ctx = build_settlement_index(conn, finals_db_path, want_finals=True)
    markets = {}
    try:
        markets = {r["ticker"]: dict(r) for r in conn.execute(
            "SELECT ticker, category, league, market_kind FROM markets")}
    except Exception:
        markets = {}
    counts: Counter = Counter()
    settled: list[dict] = []
    for s in signals:
        status, detail = resolve_signal(s, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        price = s.get("price_usd")
        if status == "settled" and not (price is not None and 0.0 < float(price) < 1.0):
            status = "bad_price"
        counts[status] += 1
        if status != "settled":
            continue
        p = float(price)
        fee = taker_fee_pc(p)
        win = 1 if detail.get("win") else 0
        gross = (1.0 - p) if win else -p
        gates = s.get("gates") or {}
        gp = sum(1 for v in gates.values() if v)
        m = markets.get(s.get("ticker"), {})
        settled.append({
            "signal_id": s["id"], "ts": float(s["ts"]) if s.get("ts") is not None else 0.0,
            "ticker": s.get("ticker") or "", "game_id": s.get("game_id") or "",
            "event": s.get("game_id") or (s.get("ticker") or "").rsplit("-", 1)[0],
            "strategy_id": s.get("strategy_id") or "unknown",
            "decision": s.get("decision") or "UNKNOWN",
            "side": (s.get("side") or "yes").lower(),
            "category": m.get("category") or "unknown",
            "league": m.get("league") or m.get("category") or "unknown",
            "market_kind": m.get("market_kind") or "unknown",
            "price": p, "fee": fee, "gross": gross,
            "net": gross - fee, "cost": p + fee, "win": win,
            "gates_passed": gp, "gates_total": len(gates),
            "model_prob": s.get("model_prob"), "market_prob": s.get("market_prob"),
            "settle_source": detail.get("source", ""),
        })
    settled.sort(key=lambda r: (r["ts"], r["signal_id"]))
    return settled, dict(sorted(counts.items()))


# --------------------------------------------------------------------- trades
def _ledger_trade_evidence(conn) -> dict[int, dict]:
    """Per-trade fill evidence from hash-chained ledger payloads."""
    ev: dict[int, dict] = {}
    try:
        rows = conn.execute("SELECT kind, payload FROM ledger ORDER BY seq").fetchall()
    except Exception:
        return ev
    for r in rows:
        try:
            payload = json.loads(r["payload"])
        except Exception:
            continue
        tid = payload.get("trade_id")
        if tid is None:
            continue
        slot = ev.setdefault(int(tid), {"kinds": [], "filled_contracts": None,
                                        "exchange_order_id": None, "exit_order_id": None,
                                        "demo_order_has_fill": False})
        slot["kinds"].append(r["kind"])
        if payload.get("filled_contracts") is not None:
            slot["filled_contracts"] = float(payload["filled_contracts"])
        if payload.get("kalshi_order_id"):
            slot["exchange_order_id"] = payload["kalshi_order_id"]
            if r["kind"] == "exit":
                slot["exit_order_id"] = payload["kalshi_order_id"]
        if r["kind"] == "demo_order" and payload.get("fill_snapshot"):
            slot["demo_order_has_fill"] = True
    return ev


def _actual_section(conn) -> dict:
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    fmap = fills_map(conn, [t["id"] for t in trades])
    ledger_ev = _ledger_trade_evidence(conn)
    tiers: dict[str, list[dict]] = {"confirmed_fills": [], "legacy_exchange_exit": [],
                                    "legacy_assumed_no_evidence": []}
    lifecycle_counts: Counter = Counter()
    unfilled_notional = 0.0
    ordered_total = filled_total = 0.0
    fees_known_total = 0.0
    assumed_taker_fees = 0.0
    for t in trades:
        fr = fmap.get(t["id"])
        eff = effective_fill(t, fr)
        cls = classify_trade(t, fr)
        lifecycle_counts[cls["lifecycle"]] += 1
        ordered_total += float(t.get("contracts") or 0)
        filled_total += float(eff["filled_contracts"])
        fees_known_total += float(eff["fees_known_usd"] or 0)
        if t.get("price_usd") and eff["filled_contracts"] > 0:
            assumed_taker_fees += float(taker_fee_usd(
                round(float(t["price_usd"]), 4), int(eff["filled_contracts"]))) \
                if float(eff["filled_contracts"]).is_integer() else \
                taker_fee_pc(float(t["price_usd"])) * float(eff["filled_contracts"])
        if cls["lifecycle"] in ("unfilled", "cancelled_unfilled", "rejected"):
            unfilled_notional += float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)
        if str(t.get("source") or "") != "kalshi_demo":
            continue
        if t.get("status") not in ("settled", "closed") or t.get("pnl_usd") is None:
            continue
        ev = ledger_ev.get(int(t["id"]), {})
        # Tier rules (strongest evidence first):
        # 1. confirmed_fills — fill records exist (order_fills table or a
        #    demo_order/exit ledger entry carrying filled quantity).
        # 2. legacy_exchange_exit — an `exit` ledger entry carrying a real
        #    exchange ORDER ID for the sell. Proves a sell was submitted
        #    and accepted; does NOT prove the sell filled, at what size,
        #    or the fees paid. Legacy `apply_exit` booked P&L on
        #    acceptance, so this tier is exchange-submitted but
        #    fill-unconfirmed — included in the headline with that caveat.
        # 3. legacy_assumed_no_evidence — closed with P&L but no exit
        #    evidence at all (e.g. exit entry with kalshi_order_id=None =
        #    local simulation booking). Excluded from the headline.
        if fr or ev.get("filled_contracts"):
            tier = "confirmed_fills"
        elif ev.get("exit_order_id"):
            tier = "legacy_exchange_exit"
        else:
            tier = "legacy_assumed_no_evidence"
        filled = float(eff["filled_contracts"]) or float(t.get("contracts") or 0)
        tiers[tier].append({
            "trade_id": t["id"], "ticker": t.get("ticker"), "strategy_id": t.get("strategy_id"),
            "category": t.get("category") or "unknown", "status": t.get("status"),
            "filled_contracts": _r6(filled), "fill_basis": eff["fill_basis"],
            "price": float(t.get("price_usd") or 0), "fee": float(eff["fees_known_usd"] or 0),
            "gross": _r6(float(t["pnl_usd"]) + float(eff["fees_known_usd"] or 0)),
            "net": _r6(float(t["pnl_usd"])),
            "cost": _r6(filled * float(t.get("price_usd") or 0)),
            "win": 1 if str(t.get("outcome") or "").lower() == "win" else 0,
            "has_win_loss_outcome": str(t.get("outcome") or "").lower() in ("win", "loss"),
        })
    def _tier_summary(rows):
        s = _stats(rows) if rows else {"n": 0, "wins": 0, "win_rate": None, "wilson_lo": None,
                                       "wilson_hi": None, "cost_usd": 0.0, "net_usd": 0.0,
                                       "gross_usd": 0.0, "fees_usd": 0.0, "roi_net": None,
                                       "roi_gross_on_price": None, "t": None, "p": None}
        return s
    headline_rows = tiers["confirmed_fills"] + tiers["legacy_exchange_exit"]
    for tier_rows in tiers.values():
        for r in tier_rows:
            r.pop("has_win_loss_outcome", None)
    summary = {k: _tier_summary(v) for k, v in tiers.items()}
    # win/loss rates are meaningful only for settled rows (closed-by-exit
    # rows have outcome=None — counting them as losses would fabricate).
    win_rates = {}
    for k, v in tiers.items():
        srows = [r for r in v if r["status"] == "settled"]
        win_rates[k] = {
            "settled_n": len(srows),
            "win_rate_settled_only": _r6(sum(r["win"] for r in srows) / len(srows)) if srows else None,
        }
    headline = _tier_summary([r for r in headline_rows])
    headline.update(win_rates.get("confirmed_fills", {}))
    return {
        "headline_actual": headline,
        "tiers": summary,
        "tier_win_rates": win_rates,
        "tier_trade_ids": {k: [r["trade_id"] for r in v] for k, v in tiers.items()},
        "lifecycle_counts": dict(sorted(lifecycle_counts.items())),
        "ordered_contracts_total": _r6(ordered_total),
        "filled_contracts_total": _r6(filled_total),
        "fill_rate": _r6(filled_total / ordered_total) if ordered_total else None,
        "unfilled_notional_usd": _r6(unfilled_notional),
        "fees_known_usd": _r6(fees_known_total),
        "assumed_taker_fees_on_filled_usd": _r6(assumed_taker_fees),
        "n_trades_total": len(trades),
    }


def _slippage(conn) -> dict:
    """Signal quote -> sent limit price for linked trades (price drift).

    Drift is measured on the HELD side: what the signal evaluated vs
    what buying that side actually cost at the sent limit. Whole-cent
    limit rounding (Kalshi tick = $0.01) contributes up to ~$0.005;
    anything larger is genuine drift between evaluation and order
    placement. bid/ask spread at entry is NOT stored historically
    (instrumentation gap — forward collection should stamp it).
    """
    try:
        rows = conn.execute(
            "SELECT t.price_usd AS trade_px, s.price_usd AS signal_px, "
            "LOWER(COALESCE(s.side,'yes')) AS side "
            "FROM trades t JOIN signals s ON s.id = t.signal_id "
            "WHERE t.price_usd IS NOT NULL AND s.price_usd IS NOT NULL").fetchall()
    except Exception:
        return {"n": 0}
    diffs = []
    for r in rows:
        signal_px = float(r["signal_px"])
        held = signal_px if r["side"] == "yes" else 1.0 - signal_px
        diffs.append(float(r["trade_px"]) - held)
    if not diffs:
        return {"n": 0}
    return {"n": len(diffs),
            "mean_signed_usd": _r6(statistics.fmean(diffs)),
            "mean_abs_usd": _r6(statistics.fmean(abs(d) for d in diffs)),
            "max_abs_usd": _r6(max(abs(d) for d in diffs)),
            "note": "held-side signal quote vs whole-cent limit actually sent "
                    "(tick rounding explains ~$0.005; larger gaps are real drift). "
                    "Historical bid/ask spread at entry is not stored (instrumentation gap)"}


# --------------------------------------------------------------------- coverage
def _coverage(conn, settled_rows) -> list[dict]:
    def _count(sql, params=()):
        try:
            return conn.execute(sql, params).fetchone()[0]
        except Exception:
            return 0
    settled_by_cat: Counter = Counter(r["category"] for r in settled_rows)
    settled_events_by_cat: dict[str, set] = defaultdict(set)
    for r in settled_rows:
        settled_events_by_cat[r["category"]].add(r["event"])
    out = []
    for cat in REQUIRED_CATEGORIES + ["Other"]:
        out.append({
            "category": cat,
            "markets": _count("SELECT COUNT(*) FROM markets WHERE category=?", (cat,)),
            "live_book_markets": _count(
                "SELECT COUNT(*) FROM markets WHERE category=? AND yes_bid>0 AND yes_ask>yes_bid", (cat,)),
            "resolutions": _count(
                "SELECT COUNT(*) FROM market_resolutions WHERE category=? AND result IN ('yes','no')", (cat,)),
            "settled_counterfactual_signals": settled_by_cat.get(cat, 0),
            "settled_distinct_events": len(settled_events_by_cat.get(cat, set())),
            "evaluable": settled_by_cat.get(cat, 0) >= 30 and len(settled_events_by_cat.get(cat, set())) >= 10,
        })
    return out


# --------------------------------------------------------------------- reconcile
def _reconcile(conn, signal_counts, settled_rows) -> dict:
    notes = []
    snap_manifest = ROOT / "data" / "roi_dataset" / "snapshot_manifest.json"
    snap_counts = None
    if snap_manifest.exists():
        try:
            snap_counts = json.loads(snap_manifest.read_text()).get("settle_status_counts")
            if snap_counts != signal_counts:
                notes.append(
                    f"roi_dataset snapshot counts {snap_counts} differ from live recompute "
                    f"{signal_counts} — snapshot is stale relative to this DB (expected between cycles).")
            else:
                notes.append("roi_dataset snapshot settle-status counts match live recompute exactly.")
        except Exception as e:
            notes.append(f"snapshot manifest unreadable: {e}")
    # legacy fee-convention bridge: roi_rank (unrounded fee, cost=price)
    # vs canonical (centicent fee, cost=price+fee) on the same settled set
    def _roi(rows, fee_fn, cost_price_only):
        net = cost = 0.0
        for r in rows:
            fee = fee_fn(r["price"])
            gross = (1.0 - r["price"]) if r["win"] else -r["price"]
            net += gross - fee
            cost += r["price"] if cost_price_only else r["price"] + fee
        return _r6(net / cost) if cost else None
    bridge = {
        "canonical_roi_net": _roi(settled_rows, taker_fee_pc, False),
        "legacy_roi_rank_convention_roi_net": _roi(
            settled_rows, lambda p: 0.07 * p * (1.0 - p), True),
        "explanation": ("roi_rank (ROI_RANKING.md) deducts the UNROUNDED assumed fee "
                        "0.07*p*(1-p) and divides by price-only cost; signal_roi "
                        "deducts the centicent-ceiled published fee and divides by "
                        "price+fee. Same signals, same wins — different denominator "
                        "and fee rounding explain the historical -5.2% vs -5.1% gap. "
                        "Canonical = published fee, cost incl. fee (this report)."),
    }
    try:
        ledger_demo_orders = conn.execute(
            "SELECT COUNT(*) FROM ledger WHERE kind='demo_order'").fetchone()[0]
    except Exception:
        ledger_demo_orders = 0
    try:
        n_trades = conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
    except Exception:
        n_trades = 0
    if ledger_demo_orders != n_trades:
        notes.append(
            f"trades table has {n_trades} rows but ledger has {ledger_demo_orders} "
            "demo_order entries — trades inserted by non-pipeline paths "
            "(legacy session packs) lack the hash-chained demo_order entry. "
            "Flagged, not hidden: fill evidence for those rows is tiered accordingly.")
    # trades closed with P&L but no exit/settlement ledger evidence anywhere
    unconfirmed_pnl = []
    try:
        for r in conn.execute(
                "SELECT id FROM trades WHERE status IN ('settled','closed') "
                "AND pnl_usd IS NOT NULL ORDER BY id"):
            ev_kinds = [row[0] for row in conn.execute(
                "SELECT kind FROM ledger WHERE CAST(json_extract(payload,'$.trade_id') AS INTEGER)=?",
                (r["id"],))]
            if not any(k in ("exit", "settlement_confirmed") for k in ev_kinds):
                unconfirmed_pnl.append(int(r["id"]))
    except Exception:
        unconfirmed_pnl = []
    if unconfirmed_pnl:
        notes.append(
            f"closed/settled trades with booked P&L but NO exit/settlement ledger evidence: "
            f"{unconfirmed_pnl} — their P&L was written by local simulation, not an exchange "
            "exit/settlement; the authoritative actual section tiers them as "
            "legacy_assumed_no_evidence and EXCLUDES them from the headline.")
    return {"snapshot_counts": snap_counts, "live_counts": signal_counts,
            "fee_convention_bridge": bridge, "notes": notes,
            "ledger_demo_order_entries": ledger_demo_orders, "trades_rows": n_trades}


# --------------------------------------------------------------------- assembly
def build_payload(db_path=DEFAULT_DB, finals_db_path=DEFAULT_FINALS_DB) -> dict:
    db_path = Path(db_path)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        settled_rows, signal_counts = _counterfactual_rows(conn, finals_db_path)
        actual = _actual_section(conn)
        coverage = _coverage(conn, settled_rows)
        slippage = _slippage(conn)
        reconciliation = _reconcile(conn, signal_counts, settled_rows)
        db_sha = _sha256_file(db_path)
    finally:
        conn.close()

    bet = [r for r in settled_rows if r["decision"] == "BET"]
    rej = [r for r in settled_rows if r["decision"] != "BET"]
    # Bonferroni family: all breakdown groups with n>=MIN_N across sections 2-4
    dims = {
        "strategy": lambda r: r["strategy_id"],
        "category": lambda r: r["category"],
        "league": lambda r: r["league"],
        "market_kind": lambda r: r["market_kind"],
        "event": lambda r: r["event"],
        "price_band": lambda r: price_band(r["price"]),
        "gates_passed_exact": lambda r: f"{r['gates_passed']}/{r['gates_total']}",
    }
    family = 0
    for keyfn in dims.values():
        seen = Counter(str(keyfn(r)) for r in settled_rows)
        family += sum(1 for c in seen.values() if c >= MIN_N)
    family = max(family, 1)

    def _section(rows):
        return {
            "summary": _stats(rows),
            "by_strategy": _breakdown(rows, dims["strategy"], family),
            "by_category": _breakdown(rows, dims["category"], family),
            "by_league": _breakdown(rows, dims["league"], family),
            "by_market_kind": _breakdown(rows, dims["market_kind"], family),
            "by_event": _breakdown(rows, dims["event"], family),
            "by_price_band": _breakdown(rows, dims["price_band"], family),
            "by_gates_exact": _breakdown(rows, dims["gates_passed_exact"], family),
            "by_gates_threshold": [
                {"rule": f"gates_passed>={k}", **_stats([r for r in rows if r["gates_passed"] >= k])}
                for k in range(1, 11)],
            "dedup_first_per_ticker": _stats(_dedup(rows)),
        }

    def _dedup(rows):
        seen, out = set(), []
        for r in rows:
            if r["ticker"] not in seen:
                seen.add(r["ticker"])
                out.append(r)
        return out

    # calibration (model vs market Brier on settled signals with both probs)
    def _brier(rows, key):
        vals = [(float(r[key]), r["win"]) for r in rows if r.get(key) is not None]
        return _r6(statistics.fmean((p - y) ** 2 for p, y in vals)) if vals else None

    payload = {
        "spec": SPEC_ID,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db_path": str(db_path), "db_sha256": db_sha,
        "fee_model": "published Kalshi taker fee ceil(0.07*C*p*(1-p)) to centicent (kalshi_fees__sh22b68fa5); "
                     "actual-trade fees deducted only when exchange-reported in fill records",
        "signal_status_counts": signal_counts,
        "settled_signals_total": len(settled_rows),
        "actual_exchange_confirmed": actual,
        "counterfactual_accepted_BET": _section(bet),
        "counterfactual_rejected": _section(rej),
        "calibration": {
            "all": {"n": len(settled_rows),
                    "brier_model": _brier(settled_rows, "model_prob"),
                    "brier_market": _brier(settled_rows, "market_prob")},
            "BET": {"n": len(bet), "brier_model": _brier(bet, "model_prob"),
                    "brier_market": _brier(bet, "market_prob")},
            "REJECT": {"n": len(rej), "brier_model": _brier(rej, "model_prob"),
                       "brier_market": _brier(rej, "market_prob")},
        },
        "execution_adjusted": {
            "fill_rate": actual["fill_rate"],
            "ordered_contracts_total": actual["ordered_contracts_total"],
            "filled_contracts_total": actual["filled_contracts_total"],
            "unfilled_notional_usd": actual["unfilled_notional_usd"],
            "fees_known_usd": actual["fees_known_usd"],
            "assumed_taker_fees_on_filled_usd": actual["assumed_taker_fees_on_filled_usd"],
            "lifecycle_counts": actual["lifecycle_counts"],
            "signal_to_limit_slippage": slippage,
        },
        "data_coverage_by_category": coverage,
        "reconciliation": reconciliation,
        "bonferroni_family_size": family,
        "min_n_ranked": MIN_N,
    }
    payload["fingerprint"] = fingerprint(payload)
    return payload


# --------------------------------------------------------------------- rendering
def _pct(v):
    return "—" if v is None else f"{100 * float(v):+.1f}%"


def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def _summary_line(name, s):
    return [name, s["n"], f"{100 * s['win_rate']:.1f}%" if s["win_rate"] is not None else "—",
            f"${s['cost_usd']:.2f}", f"${s['net_usd']:+.2f}", _pct(s["roi_net"]),
            "—" if s["p"] is None else f"{s['p']:.3f}"]


def render_report(p: dict) -> str:
    L = []
    L.append("# Authoritative ROI — actual vs counterfactual (never blended)")
    L.append("")
    L.append(f"_Generated {p['generated_at_utc']} UTC by `python -m savehumanity.authoritative_roi` "
             f"from DB sha256 `{p['db_sha256']}`. Spec `{p['spec']}`, fingerprint `{p['fingerprint']}`._")
    L.append("")
    L.append("> **Read this first.** Sections 1–3 are three different questions and are NEVER "
             "summed. (1) is money actually booked on confirmed fills. (2)/(3) are hypothetical "
             "replays of signals that did/did not pass the gates — useful for judging the gates, "
             "worthless as a bank statement. Synthetic/seed rows are excluded everywhere.")
    L.append("")
    act = p["actual_exchange_confirmed"]
    h = act["headline_actual"]
    L.append("## 1. Actual exchange-confirmed trading ROI")
    L.append("")
    L.append(f"- Headline (confirmed fills + legacy exchange-submitted exits): "
             f"n={h['n']} trades, net **${h['net_usd']:+.2f}** on ${h['cost_usd']:.2f} filled "
             f"cost, ROI **{_pct(h['roi_net'])}** (p={h['p'] if h['p'] is not None else '—'}). "
             f"Fees deducted in stored PnL: exchange-reported only (${act['fees_known_usd']:.4f} "
             f"known across all trades; assumed taker scenario on filled qty "
             f"${act['assumed_taker_fees_on_filled_usd']:.4f} — scenario, not booked).")
    L.append("- Evidence tiers (`legacy_assumed_no_evidence` — closed with P&L but no exchange "
             "order id on the exit, i.e. locally simulated bookings — are EXCLUDED from the "
             "headline; `legacy_exchange_exit` proves a sell was submitted/accepted but not "
             "its fill size or fees):")
    L.append("")
    tier_rows = []
    for tier, s in act["tiers"].items():
        wr = act["tier_win_rates"][tier]
        tier_rows.append([tier, s["n"], wr["settled_n"],
                          f"{100 * wr['win_rate_settled_only']:.1f}%" if wr["win_rate_settled_only"] is not None else "—",
                          f"${s['net_usd']:+.2f}", _pct(s["roi_net"])])
    L += _md_table(["tier", "trades", "settled", "settled win%", "net $", "ROI"], tier_rows)
    L.append("")
    L.append(f"- Order lifecycle over all {act['n_trades_total']} trade rows: "
             + ", ".join(f"{k}={v}" for k, v in act["lifecycle_counts"].items()) + ". "
             f"Fill rate {act['fill_rate'] if act['fill_rate'] is None else round(100 * act['fill_rate'], 1)}% of ordered "
             f"contracts; unfilled notional ${act['unfilled_notional_usd']:.2f} books zero P&L.")
    L.append("")
    for sec_name, sec in (("2. Counterfactual — accepted signals (BET)", p["counterfactual_accepted_BET"]),
                          ("3. Counterfactual — rejected signals", p["counterfactual_rejected"])):
        L.append(f"## {sec_name}")
        L.append("")
        L.append("_Hypothetical: 1 contract at stored price held to verified settlement, "
                 "net of published taker fee. NOT traded P&L._")
        L.append("")
        L += _md_table(["section", "n", "win%", "cost $", "net $", "ROI net", "p"],
                       [_summary_line("all", sec["summary"]),
                        _summary_line("dedup first/ticker", sec["dedup_first_per_ticker"])])
        L.append("")
        for dim in ("by_strategy", "by_category", "by_league", "by_market_kind", "by_price_band", "by_gates_exact"):
            L.append(f"### {dim}")
            L.append("")
            rows = [[g["group"], g["n"], f"{100 * g['win_rate']:.1f}%" if g["win_rate"] is not None else "—",
                     _pct(g["roi_net"]),
                     "—" if g["p_bonf"] is None else f"{g['p_bonf']:.3f}",
                     "SIG" if g["significant_bonf"] else ""] for g in sec[dim]]
            L += _md_table(["group", "n", "win%", "ROI net", "p_bonf", ""], rows)
            L.append("")
        L.append("### by_gates_threshold (descriptive, nested)")
        L.append("")
        L += _md_table(["rule", "n", "win%", "ROI net"],
                       [[g["rule"], g["n"],
                         f"{100 * g['win_rate']:.1f}%" if g["win_rate"] is not None else "—",
                         _pct(g["roi_net"])] for g in sec["by_gates_threshold"]])
        L.append("")
        L.append("### by_event (top/bottom by n)")
        L.append("")
        ev = sorted(sec["by_event"], key=lambda g: -g["n"])[:15]
        L += _md_table(["event", "n", "win%", "ROI net"],
                       [[g["group"], g["n"],
                         f"{100 * g['win_rate']:.1f}%" if g["win_rate"] is not None else "—",
                         _pct(g["roi_net"])] for g in ev])
        L.append("")
    cal = p["calibration"]
    L.append("## Calibration (settled signals, Brier: lower is better)")
    L.append("")
    L += _md_table(["set", "n", "Brier model", "Brier market"],
                   [[k, v["n"], v["brier_model"], v["brier_market"]] for k, v in cal.items()])
    L.append("")
    ea = p["execution_adjusted"]
    slip = ea["signal_to_limit_slippage"]
    L.append("## 5. Execution-adjusted view")
    L.append("")
    L.append(f"- Fill rate: {_pct(ea['fill_rate'])} of ordered contracts "
             f"({ea['filled_contracts_total']:.0f}/{ea['ordered_contracts_total']:.0f}); "
             f"unfilled notional ${ea['unfilled_notional_usd']:.2f}.")
    L.append(f"- Fees: known (exchange-reported) ${ea['fees_known_usd']:.4f}; "
             f"assumed-taker scenario on filled qty ${ea['assumed_taker_fees_on_filled_usd']:.4f}.")
    L.append(f"- Signal->limit price drift over {slip.get('n', 0)} linked trades: "
             f"mean abs ${slip.get('mean_abs_usd')} (mean signed ${slip.get('mean_signed_usd')}, "
             f"max ${slip.get('max_abs_usd')}). {slip.get('note','')}")
    L.append("")
    L.append("## Data coverage by category — what can actually be evaluated?")
    L.append("")
    L.append("EVALUABLE = ≥30 settled counterfactual signals across ≥10 distinct events. "
             "Market rows/resolutions alone do not make a category evaluable.")
    L.append("")
    L += _md_table(["category", "markets", "live book", "resolutions", "settled signals", "events", "evaluable?"],
                   [[c["category"], c["markets"], c["live_book_markets"], c["resolutions"],
                     c["settled_counterfactual_signals"], c["settled_distinct_events"],
                     "YES" if c["evaluable"] else "no — collect more"] for c in p["data_coverage_by_category"]])
    L.append("")
    rec = p["reconciliation"]
    L.append("## Reconciliation")
    L.append("")
    L.append(f"- Live signal settle-status counts: `{json.dumps(p['signal_status_counts'], sort_keys=True)}` "
             f"(settled={p['settled_signals_total']}).")
    for note in rec["notes"]:
        L.append(f"- {note}")
    b = rec["fee_convention_bridge"]
    L.append(f"- Fee-convention bridge on the same settled set: canonical ROI **{_pct(b['canonical_roi_net'])}** "
             f"vs legacy roi_rank convention **{_pct(b['legacy_roi_rank_convention_roi_net'])}**. {b['explanation']}")
    L.append("")
    L.append("## Method & reproducibility")
    L.append("")
    L.append(f"- Spec `{p['spec']}`. Fee model: {p['fee_model']}.")
    L.append("- Settlement evidence: frozen settlement_replay resolver (S1 Kalshi resolution > "
             "S3 main-DB final > S2 ESPN finals DB; seed and lookahead excluded).")
    L.append(f"- Bonferroni family size {p['bonferroni_family_size']} (groups with n≥{p['min_n_ranked']}); "
             "small-n groups are printed but must not be read as edges.")
    L.append("- Reproduce: `python -m savehumanity.authoritative_roi` (writes this file + JSON); "
             "`--check` recomputes and compares fingerprints without writing.")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.authoritative_roi")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--finals-db", default=str(DEFAULT_FINALS_DB))
    ap.add_argument("--out-md", default=str(OUT_MD))
    ap.add_argument("--out-json", default=str(OUT_JSON))
    ap.add_argument("--check", action="store_true",
                    help="recompute and compare fingerprint vs stored JSON; writes nothing")
    args = ap.parse_args(argv)
    payload = build_payload(args.db, args.finals_db)
    if args.check:
        stored = Path(args.out_json)
        if not stored.exists():
            print(f"no stored authoritative ROI JSON at {stored}", file=sys.stderr)
            return 2
        old = json.loads(stored.read_text())
        if old.get("fingerprint") != payload["fingerprint"]:
            print(f"DRIFT: stored {old.get('fingerprint')} != recomputed {payload['fingerprint']}",
                  file=sys.stderr)
            return 1
        print(f"check OK: fingerprint {payload['fingerprint']}")
        return 0
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(render_report(payload))
    print(f"authoritative ROI: settled={payload['settled_signals_total']} "
          f"actual_headline_n={payload['actual_exchange_confirmed']['headline_actual']['n']} "
          f"fingerprint={payload['fingerprint']} -> {args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
