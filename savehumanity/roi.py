"""ROI engine — verified settlements in, ranked ROI out. One deterministic pipeline.

UID: sh-d59ba290-roi-v1
Spec: roi-v1 (frozen; see docs/ROI_METHOD.md)

WHY THIS MODULE EXISTS
----------------------
The repository has accumulated many one-off ROI numbers in many reports, each
computed with slightly different filters, different denominators, and different
levels of lookahead. That makes them impossible to compare and impossible to
reproduce. This module replaces that with ONE pipeline:

    build   → freeze the verified dataset  (data/roi/roi_dataset_v1.json)
    rank    → compute metrics + rank        (reports/roi/*.csv, reports/ROI_SIMPLE.md)
    verify  → rebuild from the DB and prove the frozen dataset is unchanged

Everything is stdlib-only, read-only against the canonical DB, and
byte-for-byte deterministic: the same DB + the same archive always produce the
same ``dataset_sha256`` and the same numbers, on any machine, in any session.

THE ONLY BET DEFINITION (do not add a second one)
-------------------------------------------------
A "bet" is one contract bought at a *known, executable* price and held to
settlement:

    payout   = $1.00 if the side we bought is the settled winner, else $0.00
    entry    = the ask for a YES buy, (1 - bid) for a NO buy
               (mid is a flagged fallback only when no firm quote exists)
    fee      = FEE_RATE * entry * (1 - entry)          [repo standard, 7%]
    pnl      = payout - entry - fee
    roi      = pnl / (entry + fee)

Three tiers of evidence are computed and never blended:

    signals   model-driven signals from ``signals`` joined to verified
              ``market_resolutions`` (the project's actual hypothesis)
    markets   every resolved market that has a pre-close price, used for a
              MODEL-FREE gate ladder and rule-based strategy ranking
    demo      trades actually placed on the Kalshi DEMO book

RANKING DISCIPLINE (this is the part that stops us fooling ourselves)
--------------------------------------------------------------------
* Rank by the **5th-percentile bootstrap lower bound of ROI**, never by raw
  ROI. A 2-bet +300% fluke has a wide interval and a deeply negative lower
  bound, so it cannot outrank a 40-bet +6% result.
* ``RANKED`` requires n >= 30 settled bets. 10..29 is ``PROVISIONAL``.
  Below 10 the row is ``INSUFFICIENT`` and is never used for a decision.
* Benjamini-Hochberg q-values within each tier flag multiple-testing risk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sqlite3
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

# --------------------------------------------------------------------------
# Frozen constants. Changing any of these changes the spec → bump ROI_SPEC_VERSION.
# --------------------------------------------------------------------------
ROI_SPEC_VERSION = "roi-v1.5"
FEE_RATE = 0.07                  # repo standard Kalshi fee model, per contract
MIN_RANKED_N = 30                # settled bets required before a row is RANKED
MIN_PROVISIONAL_N = 10           # below this a row is INSUFFICIENT
BOOTSTRAP_N = 2000               # resamples for the ROI confidence interval
BOOTSTRAP_CI = 0.90              # two-sided; ranking uses the 5th percentile
PERMUTATION_N = 2000             # outcome-shuffle null for the market tier
SEED = 20261229                  # global deterministic seed
MIN_WALK_FORWARD_N = 5           # bets required in EACH half before a holdout verdict

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"
TIME_PRICE_ARCHIVE = ROOT / "data" / "sh8b3f2a9c_8753329b_time_price.jsonl"

# Timestamped, self-contained settlement captures that live in the repo but were never
# ingested into ``market_resolutions``. They are treated as a *supplementary* verified
# source: the canonical DB always wins, a capture may only fill a gap, and any
# disagreement is reported as a conflict rather than silently resolved. Without this the
# engine silently ignored settled games whose resolutions only exist in these files.
SUPPLEMENTARY_RESOLUTION_CAPTURES: tuple[Path, ...] = (
    ROOT / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl",
)
DATASET_PATH = ROOT / "data" / "roi" / "roi_dataset_v1.json"
HISTORY_PATH = ROOT / "data" / "roi" / "roi_history.jsonl"
OUT_DIR = ROOT / "reports" / "roi"

HARD_GATES: tuple[str, ...] = ("PROVENANCE", "RISK_LIMITS")

# Market-tier validation gates, applied cumulatively in this order (index = level).
MARKET_GATES: tuple[tuple[str, str], ...] = (
    ("RESOLVED", "the market has a verified yes/no settlement"),
    ("FIRM_QUOTE", "0 < bid < ask <= 1 at the entry observation"),
    ("FRESH_120M", "entry observation is within 120 minutes of close"),
    ("DENSE_10", "at least 10 pre-close ticks were captured"),
    ("MID_BAND", "0.05 <= midpoint <= 0.95 (not a decided/dead market)"),
    ("ONE_PER_EVENT", "one market per event, so both sides are never double-counted"),
)


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def _utc_stamp(ts: float | None) -> str | None:
    if ts is None:
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(ts)))


def _close_ts(text: str | None) -> float | None:
    """Parse a Kalshi ISO close_time into epoch seconds (UTC). No tz surprises."""
    if not text:
        return None
    import calendar
    import datetime as dt

    raw = text.strip().replace("Z", "").split("+")[0]
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return float(calendar.timegm(dt.datetime.strptime(raw, fmt).timetuple()))
        except ValueError:
            continue
    return None


def canonical_hash(obj: Any) -> str:
    """Stable SHA-256 over a JSON-serialisable object (sorted keys, tight separators)."""
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _seed_for(*parts: str) -> int:
    """Deterministic per-bucket RNG seed, so bootstraps never drift between runs."""
    digest = hashlib.sha256(("|".join(parts)).encode("utf-8")).hexdigest()
    return SEED ^ int(digest[:12], 16)


def _connect() -> sqlite3.Connection:
    """Open the canonical DB strictly read-only. This module never writes to it."""
    if not DB_PATH.exists():
        raise SystemExit(f"canonical DB missing: {DB_PATH}")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _f(value: Any) -> float | None:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    if out != out or out in (float("inf"), float("-inf")):
        return None
    return out


# --------------------------------------------------------------------------
# bet construction — the single settlement definition used everywhere
# --------------------------------------------------------------------------
def make_bet(*, entry: float, won: bool, ts: float | None, price_basis: str,
             **extra: Any) -> dict:
    """One contract, held to settlement. Fee charged on the entry price."""
    entry = min(max(float(entry), 0.0), 1.0)
    fee = FEE_RATE * entry * (1.0 - entry)
    payout = 1.0 if won else 0.0
    pnl = payout - entry - fee
    return {
        "entry": round(entry, 6),
        "fee": round(fee, 6),
        "payout": payout,
        "pnl": round(pnl, 6),
        "cost": round(entry + fee, 6),   # capital at risk, fee included
        "won": bool(won),
        "ts": ts,
        "price_basis": price_basis,
        **extra,
    }


# --------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------
def _bootstrap_ci(bets: Sequence[dict], seed: int) -> tuple[float | None, float | None]:
    n = len(bets)
    if n < 3:
        return None, None
    rng = random.Random(seed)
    pnls = [b["pnl"] for b in bets]
    costs = [b["cost"] for b in bets]
    out: list[float] = []
    for _ in range(BOOTSTRAP_N):
        p = 0.0
        c = 0.0
        for _ in range(n):
            i = rng.randrange(n)
            p += pnls[i]
            c += costs[i]
        if c > 0:
            out.append(100.0 * p / c)
    if not out:
        return None, None
    out.sort()
    lo = (1.0 - BOOTSTRAP_CI) / 2.0
    return (round(out[int(lo * (len(out) - 1))], 2),
            round(out[int((1.0 - lo) * (len(out) - 1))], 2))


def _max_drawdown(bets: Sequence[dict]) -> float:
    """Worst peak-to-trough on the settled-PnL equity curve, in dollars."""
    ordered = sorted(bets, key=lambda b: (b["ts"] if b["ts"] is not None else 0.0))
    cum = 0.0
    peak = 0.0
    worst = 0.0
    for b in ordered:
        cum += b["pnl"]
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def _two_sided_p(t_stat: float) -> float:
    """Normal-approximation two-sided p-value (documented; exact at n>=30)."""
    if t_stat != t_stat:
        return 1.0
    return round(math.erfc(abs(t_stat) / math.sqrt(2.0)), 6)


def compute_metrics(bets: Sequence[dict], *, seed_key: str) -> dict:
    """Full metric block for one set of bets. Pure function of the bet list."""
    n = len(bets)
    empty = {
        "n": 0, "wins": 0, "win_rate": None, "cost_usd": 0.0, "gross_cost_usd": 0.0,
        "pnl_usd": 0.0, "gross_pnl_usd": 0.0, "roi_pct": None, "gross_roi_pct": None,
        "roi_lcb_pct": None, "roi_ucb_pct": None, "ev_usd": None, "stdev_usd": None,
        "t_stat": None, "p_value": None, "q_value": None, "max_dd_usd": 0.0,
        "profit_factor": None, "avg_entry": None, "status": "INSUFFICIENT",
    }
    if n == 0:
        return empty

    pnls = [b["pnl"] for b in bets]
    costs = [b["cost"] for b in bets]
    wins = sum(1 for b in bets if b["won"])
    cost = sum(costs)
    gross_cost = sum(b["entry"] for b in bets)
    pnl = sum(pnls)
    gross_pnl = sum(b["payout"] - b["entry"] for b in bets)
    sd = statistics.stdev(pnls) if n > 1 else 0.0
    mean = pnl / n
    t_stat = (mean / (sd / math.sqrt(n))) if sd > 0 and n > 1 else None
    lo, hi = _bootstrap_ci(bets, _seed_for(seed_key))
    gains = sum(p for p in pnls if p > 0)
    losses = -sum(p for p in pnls if p < 0)
    if losses > 0:
        pf = round(gains / losses, 3)
    else:
        pf = 999.0 if gains > 0 else None
    status = ("RANKED" if n >= MIN_RANKED_N
              else "PROVISIONAL" if n >= MIN_PROVISIONAL_N else "INSUFFICIENT")
    return {
        "n": n,
        "wins": wins,
        "win_rate": round(100.0 * wins / n, 2),
        "cost_usd": round(cost, 4),
        "gross_cost_usd": round(gross_cost, 4),
        "pnl_usd": round(pnl, 4),
        "gross_pnl_usd": round(gross_pnl, 4),
        "roi_pct": round(100.0 * pnl / cost, 2) if cost > 0 else None,
        "gross_roi_pct": round(100.0 * gross_pnl / gross_cost, 2) if gross_cost > 0 else None,
        "roi_lcb_pct": lo,
        "roi_ucb_pct": hi,
        "ev_usd": round(mean, 4),
        "stdev_usd": round(sd, 4),
        "t_stat": round(t_stat, 3) if t_stat is not None else None,
        "p_value": _two_sided_p(t_stat) if t_stat is not None else None,
        "q_value": None,
        "max_dd_usd": _max_drawdown(bets),
        "profit_factor": pf,
        "avg_entry": round(gross_cost / n, 4),
        "status": status,
    }


def permutation_p(bets: Sequence[dict], *, seed_key: str) -> float | None:
    """One-sided p-value from shuffling settled outcomes across the same costs.

    Answers: "could this ROI have come from luck alone?" The cost vector is held
    fixed (that is what was actually paid); only the win/lose labels are shuffled.
    """
    n = len(bets)
    if n < 5:
        return None
    observed = sum(b["pnl"] for b in bets) / sum(b["cost"] for b in bets)
    labels = [1.0 if b["won"] else 0.0 for b in bets]
    costs = [b["cost"] for b in bets]
    fees = [b["fee"] for b in bets]
    total_cost = sum(costs)
    rng = random.Random(_seed_for("perm", seed_key))
    hits = 0
    for _ in range(PERMUTATION_N):
        rng.shuffle(labels)
        pnl = sum(lab - c - f for lab, c, f in zip(labels, costs, fees))
        if pnl / total_cost >= observed:
            hits += 1
    return round((hits + 1) / (PERMUTATION_N + 1), 4)


def benjamini_hochberg(rows: list[dict], key: str = "p_value") -> None:
    """Attach BH q-values in place across the rows that carry a p-value."""
    scored = [(i, r[key]) for i, r in enumerate(rows) if r.get(key) is not None]
    m = len(scored)
    if m == 0:
        return
    scored.sort(key=lambda t: t[1])
    prev = 1.0
    for rank, (idx, p) in enumerate(reversed(scored), start=1):
        q = min(prev, p * m / (m - rank + 1))
        prev = q
        rows[idx]["q_value"] = round(q, 6)


# --------------------------------------------------------------------------
# data loading
# --------------------------------------------------------------------------
def _resolutions(conn: sqlite3.Connection) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in conn.execute(
        "SELECT ticker, result, close_time, category, series_ticker, title, source,"
        "       retrieved_at FROM market_resolutions"
    ):
        result = (row["result"] or "").strip().lower()
        if result not in ("yes", "no"):
            continue
        out[row["ticker"]] = {
            "result": result,
            "close_ts": _close_ts(row["close_time"]),
            "close_time": row["close_time"],
            "category": row["category"],
            "series": row["series_ticker"],
            "title": row["title"],
            "source": row["source"],
            "retrieved_at": row["retrieved_at"],
        }
    return out


def load_supplementary_resolutions(paths: Sequence[Path] | None = None
                                   ) -> tuple[dict[str, dict], list[dict], dict]:
    """Read timestamped ``finalized`` captures.

    Returns ``(resolutions, conflicts, counts)``. The caller merges these *under* the
    canonical DB — a capture can never override a stored settlement, only fill a hole.
    """
    paths = tuple(paths if paths is not None else SUPPLEMENTARY_RESOLUTION_CAPTURES)
    found: dict[str, dict] = {}
    conflicts: list[dict] = []
    counts: dict[str, int] = {}
    for path in paths:
        if not path.exists():
            continue
        n = 0
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line or "{" not in line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                result = str(rec.get("result") or rec.get("resolved_yes_no") or "").strip().lower()
                ticker = rec.get("ticker")
                status = str(rec.get("status") or "finalized").strip().lower()
                if not ticker or result not in ("yes", "no") or status != "finalized":
                    continue
                n += 1
                if ticker in found and found[ticker]["result"] != result:
                    conflicts.append({"ticker": ticker, "path": path.name,
                                      "kept": found[ticker]["result"], "discarded": result,
                                      "reason": "two captures disagree"})
                    continue
                found.setdefault(ticker, {
                    "result": result,
                    "close_ts": _close_ts(rec.get("close_time")),
                    "close_time": rec.get("close_time"),
                    "category": rec.get("category"),
                    "series": ticker.split("-")[0],
                    "title": rec.get("title"),
                    "source": f"capture:{path.name}",
                    "retrieved_at": _f(rec.get("detected_at")),
                })
        counts[path.name] = n
    return found, conflicts, counts


def _settlement_context(conn: sqlite3.Connection, res: dict[str, dict]) -> dict:
    """Resolver indexes, reusing the frozen pre-registered replay context.

    ``resolve_signal`` / ``build_settlement_index`` come from
    ``settlement_replay__sh5b82e809`` — the repository's frozen, pre-registered
    settlement rules. Reusing them means this engine and the replay cannot drift
    apart on what "settled" means, and it inherits their **lookahead guard**: if the
    settlement evidence predates the signal, the signal is excluded, not scored.
    """
    from .settlement_replay__sh5b82e809 import build_settlement_index

    finals = DB_PATH.with_name("savehumanity.sqlite3")
    ctx = build_settlement_index(conn, finals if finals.exists() else None)
    # Our resolutions dict is richer than the raw table (it also carries supplementary
    # captures), so it replaces the resolver's view while keeping games/markets/finals.
    merged: dict[str, dict] = {}
    for ticker, record in res.items():
        merged[ticker] = {
            "ticker": ticker,
            "result": record["result"],
            "settlement_ts": None,
            "close_time": record.get("close_time") or record.get("close_ts"),
            "category": record.get("category"),
        }
    ctx["resolutions"] = merged
    return ctx


def load_signals(conn: sqlite3.Connection, res: dict[str, dict],
                 ctx: dict | None = None) -> tuple[list[dict], dict]:
    """Model signals that the frozen resolver settles. One settlement definition only."""
    from .settlement_replay__sh5b82e809 import resolve_signal

    ctx = ctx if ctx is not None else _settlement_context(conn, res)
    gates: dict[int, dict[str, bool]] = defaultdict(dict)
    for row in conn.execute("SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates[row["signal_id"]][row["gate_name"]] = bool(row["passed"])

    rows: list[dict] = []
    skipped: dict[str, int] = defaultdict(int)
    for row in conn.execute(
        "SELECT id, ts, game_id, ticker, strategy_id, side, model_prob, market_prob,"
        "       price_usd, ev_per_contract, units, decision FROM signals ORDER BY id"
    ):
        ticker = row["ticker"]
        signal = {"id": row["id"], "ts": row["ts"], "game_id": row["game_id"],
                  "ticker": ticker, "side": row["side"]}
        status, detail = resolve_signal(signal, ctx)
        if status != "settled":
            skipped[status] += 1
            continue
        price = _f(row["price_usd"])
        if price is None or not (0.0 < price < 1.0):
            skipped["bad_price"] += 1
            continue
        side = (row["side"] or "yes").strip().lower()
        if side not in ("yes", "no"):
            skipped["bad_side"] += 1
            continue
        resolution = res.get(ticker, {})
        gate_map = gates.get(row["id"], {})
        failed = sorted(name for name, ok in gate_map.items() if not ok)
        passed = sum(1 for ok in gate_map.values() if ok)
        entry = price if side == "yes" else 1.0 - price
        rows.append({
            "signal_id": row["id"],
            "ts": _f(row["ts"]),
            "game_id": row["game_id"],
            "ticker": ticker,
            "event": "-".join(ticker.split("-")[:-1]),
            "strategy": row["strategy_id"],
            "side": side,
            "model_prob": _f(row["model_prob"]),
            "market_prob": _f(row["market_prob"]),
            "price_yes": round(price, 6),
            "entry": round(entry, 6),
            "price_basis": "signal_price",
            "ev_per_contract": _f(row["ev_per_contract"]),
            "units": _f(row["units"]) or 0.0,
            "decision": row["decision"],
            "won": bool(detail.get("win")),
            "settle_source": detail.get("source"),
            "evidence_ts": detail.get("evidence_ts"),
            "gates_passed": passed,
            "gates_total": len(gate_map),
            "gates_failed": ";".join(failed),
            "gate_map": {k: int(v) for k, v in sorted(gate_map.items())},
            "result": (resolution.get("result")
                       or ("yes" if detail.get("win") else "no")),
            "close_ts": resolution.get("close_ts"),
            "category": resolution.get("category") or "unknown",
            "series": resolution.get("series"),
            "resolution_source": resolution.get("source") or detail.get("source"),
        })
    return rows, dict(skipped)


def _price_observations(conn: sqlite3.Connection, res: dict[str, dict],
                        archive_path: Path | None = None) -> dict[str, list]:
    """All pre-close observations for resolved tickers: (ts, bid, ask, mid)."""
    obs: dict[str, list[tuple]] = defaultdict(list)
    for row in conn.execute(
        "SELECT ticker, ts, yes_bid, yes_ask, yes_mid, last_price FROM price_ticks"
    ):
        ticker = row["ticker"]
        if ticker not in res:
            continue
        bid, ask = _f(row["yes_bid"]), _f(row["yes_ask"])
        mid = _f(row["yes_mid"])
        if mid is None:
            mid = _f(row["last_price"])
        if mid is None and bid is not None and ask is not None and 0.0 < bid < ask <= 1.0:
            mid = (bid + ask) / 2.0
        ts = _f(row["ts"])
        if ts is None or mid is None:
            continue
        obs[ticker].append((ts, bid, ask, mid))

    archive = archive_path if archive_path is not None else TIME_PRICE_ARCHIVE
    if archive is not None and archive.exists():
        with archive.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line or '"ticker"' not in line:
                    continue
                try:
                    tick = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = tick.get("ticker")
                if ticker not in res:
                    continue
                ts = _f(tick.get("ts"))
                if ts is None:
                    continue
                bid, ask = _f(tick.get("yes_bid")), _f(tick.get("yes_ask"))
                mid = _f(tick.get("price_usd"))
                if mid is None and bid is not None and ask is not None and 0.0 < bid < ask <= 1.0:
                    mid = (bid + ask) / 2.0
                if mid is None:
                    continue
                obs[ticker].append((ts, bid, ask, mid))
    return obs


def load_market_panel(conn: sqlite3.Connection, res: dict[str, dict],
                      archive_path: Path | None = None) -> tuple[list[dict], dict]:
    """Every resolved market with at least one observation before its close."""
    obs = _price_observations(conn, res, archive_path)
    # A supplementary settlement capture may carry no close_time; the markets table
    # does. Use it rather than dropping a market that has both a price and an outcome.
    market_close: dict[str, float | None] = {}
    try:
        for row in conn.execute(
                "SELECT ticker, close_time FROM markets WHERE close_time IS NOT NULL"):
            if row["ticker"] in obs and row["ticker"] not in market_close:
                market_close[row["ticker"]] = _close_ts(row["close_time"])
    except sqlite3.OperationalError:   # very old DB without a markets table
        market_close = {}
    rows: list[dict] = []
    skipped = defaultdict(int)
    for ticker, series in obs.items():
        resolution = res[ticker]
        close_ts = resolution["close_ts"] or market_close.get(ticker)
        if close_ts is None:
            skipped["no_close_time"] += 1
            continue
        pre = sorted({(round(ts, 3), bid, ask, round(mid, 6))
                      for ts, bid, ask, mid in series if ts <= close_ts},
                     key=lambda o: o[0])
        if not pre:
            skipped["no_pre_close_price"] += 1
            continue
        last_ts, last_bid, last_ask, last_mid = pre[-1]
        first_ts, _, _, first_mid = pre[0]
        mids = [p[3] for p in pre]
        rows.append({
            "ticker": ticker,
            "event": "-".join(ticker.split("-")[:-1]),
            "team": ticker.split("-")[-1],
            "series": resolution["series"],
            "category": resolution["category"] or "unknown",
            "result": resolution["result"],
            "close_ts": close_ts,
            "n_ticks": len(pre),
            "first_ts": first_ts,
            "first_mid": round(first_mid, 6),
            "last_ts": last_ts,
            "last_mid": round(last_mid, 6),
            "last_bid": last_bid,
            "last_ask": last_ask,
            "lead_min": round((close_ts - last_ts) / 60.0, 2),
            "span_min": round((last_ts - first_ts) / 60.0, 2),
            "min_mid": round(min(mids), 6),
            "max_mid": round(max(mids), 6),
            "move": round(last_mid - first_mid, 6),
            "resolution_source": "direct",
        })
    return rows, dict(skipped)


def load_demo_trades(conn: sqlite3.Connection) -> list[dict]:
    rows: list[dict] = []
    for row in conn.execute(
        "SELECT id, ticker, side, contracts, price_usd, units, strategy_id, category,"
        "       league, status, pnl_usd, placed_at, settled_at, outcome, entry_reason,"
        "       exit_reason, source FROM trades ORDER BY id"
    ):
        if (row["source"] or "") != "kalshi_demo":
            continue
        rows.append({
            "trade_id": row["id"],
            "ticker": row["ticker"],
            "side": (row["side"] or "yes").lower(),
            "contracts": _f(row["contracts"]),
            "price_yes": _f(row["price_usd"]),
            "units": _f(row["units"]),
            "strategy": row["strategy_id"],
            "category": row["category"],
            "status": row["status"],
            "pnl_usd": _f(row["pnl_usd"]),
            "placed_at": _f(row["placed_at"]),
            "settled_at": _f(row["settled_at"]),
            "outcome": row["outcome"],
            "entry_reason": row["entry_reason"],
            "exit_reason": row["exit_reason"],
        })
    return rows


# --------------------------------------------------------------------------
# dataset build
# --------------------------------------------------------------------------
def _backfill_categories(conn: sqlite3.Connection, *groups: list[dict]) -> None:
    """Fill a missing category from the markets table, then from the repo's verified
    series→category map (``config.categorize_series``). Never invents a label: the
    fallback maps a *series prefix* that already has a documented mapping, and anything
    still unknown stays ``Other`` exactly as the ingest path would leave it.
    """
    try:
        from .config import Config, categorize_series
        cfg = Config()
    except Exception:  # pragma: no cover - config is always importable in-tree
        return
    known: dict[str, str] = {}
    for row in conn.execute("SELECT ticker, category FROM markets WHERE category IS NOT NULL"):
        known.setdefault(row["ticker"], row["category"])
    for group in groups:
        for row in group:
            category = row.get("category")
            if category and category != "unknown":
                continue
            ticker = row.get("ticker") or ""
            row["category"] = known.get(ticker) or categorize_series(ticker, cfg)


def build_dataset(conn: sqlite3.Connection | None = None,
                  archive_path: Path | None = None,
                  capture_paths: Sequence[Path] | None = None) -> dict:
    """Freeze the verified dataset. Deterministic: same inputs → same hash."""
    own = conn is None
    conn = conn or _connect()
    try:
        res = _resolutions(conn)
        extra, conflicts, capture_counts = load_supplementary_resolutions(capture_paths)
        from_db = len(res)
        for ticker, record in extra.items():
            if ticker in res:
                if res[ticker]["result"] != record["result"]:
                    conflicts.append({"ticker": ticker, "path": record["source"],
                                      "kept": res[ticker]["result"],
                                      "discarded": record["result"],
                                      "reason": "capture disagrees with canonical DB"})
                continue
            res[ticker] = record
        signals, sig_skipped = load_signals(conn, res)
        markets, mkt_skipped = load_market_panel(conn, res, archive_path)
        _backfill_categories(conn, signals, markets)
        trades = load_demo_trades(conn)
    finally:
        if own:
            conn.close()

    core = {"signals": signals, "markets": markets, "trades": trades}
    dataset = {
        "spec": ROI_SPEC_VERSION,
        "fee_rate": FEE_RATE,
        "hard_gates": list(HARD_GATES),
        "market_gates": [{"level": i, "name": n, "rule": r}
                         for i, (n, r) in enumerate(MARKET_GATES, start=1)],
        "counts": {
            "signals_settled": len(signals),
            "signals_bet": sum(1 for s in signals if s["decision"] == "BET"),
            "markets_resolved_with_price": len(markets),
            "markets_by_category": dict(sorted(
                {c: sum(1 for m in markets if m["category"] == c)
                 for c in sorted({str(m["category"]) for m in markets})}.items())),
            "demo_trades": len(trades),
            "settlements_from_captures": len(res) - from_db,
            "resolution_conflicts": len(conflicts),
        },
        "skipped": {"signals": sig_skipped, "markets": mkt_skipped},
        "sources": {
            "canonical_db": str(DB_PATH.relative_to(ROOT)),
            "time_price_archive": (str(TIME_PRICE_ARCHIVE.relative_to(ROOT))
                                   if TIME_PRICE_ARCHIVE.exists() else None),
            "archive_sha256": (hashlib.sha256(TIME_PRICE_ARCHIVE.read_bytes()).hexdigest()
                               if TIME_PRICE_ARCHIVE.exists() else None),
        },
        "resolution_provenance": {
            "canonical_db_tickers": from_db,
            "supplemental_capture_tickers": len(res) - from_db,
            "capture_records": capture_counts,
            "conflicts": conflicts,
        },
        "dataset_sha256": canonical_hash(core),
        **core,
    }
    return dataset


def as_of_stamp(dataset: dict) -> str:
    """Latest piece of evidence in the dataset, used as the file's provenance stamp.

    Deliberately derived from the data instead of the wall clock: a wall-clock stamp made the
    frozen file differ on every rebuild, which turns every scheduled run into a no-op commit and
    makes "did the data change?" unanswerable from a diff. This stamp only moves when the evidence
    does.
    """
    # Latest *observed* evidence, never a scheduled close: a market that closes in the future
    # would otherwise make the stamp claim the dataset knows about the future.
    stamps = [row.get("ts") for row in dataset.get("signals", [])]
    stamps += [row.get("last_ts") or row.get("first_ts") for row in dataset.get("markets", [])]
    stamps = [float(x) for x in stamps if x]
    return _utc_stamp(max(stamps)) if stamps else "unknown"


def write_dataset(dataset: dict, path: Path = DATASET_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {k: v for k, v in dataset.items()}
    # Not part of the hash (see canonical_hash) but fully determined by the data, so the file is
    # byte-identical across rebuilds of the same database.
    payload["as_of_utc"] = as_of_stamp(dataset)
    payload.pop("built_utc", None)
    path.write_text(json.dumps(payload, indent=1, sort_keys=True, default=str) + "\n",
                    encoding="utf-8")
    path.with_suffix(".sha256").write_text(
        f"{dataset['dataset_sha256']}  {path.name}\n", encoding="utf-8")
    return path


def read_dataset(path: Path = DATASET_PATH) -> dict:
    if not path.exists():
        raise SystemExit(f"frozen dataset missing: {path}\nRun:  python -m savehumanity.roi build")
    return json.loads(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# bet projection for the signal tier
# --------------------------------------------------------------------------
def signal_bets(signals: Iterable[dict], *, where: Callable[[dict], bool] | None = None) -> list[dict]:
    out = []
    for row in signals:
        if where is not None and not where(row):
            continue
        won = row["won"] if "won" in row else (row["side"] == row["result"])
        out.append(make_bet(
            entry=row["entry"],
            won=won,
            ts=row["ts"],
            price_basis=row["price_basis"],
            key=f"s{row['signal_id']}",
            label=row["ticker"],
            side=row["side"],
            strategy=row["strategy"],
            category=row["category"],
            decision=row["decision"],
            model_prob=row["model_prob"],
            market_prob=row["market_prob"],
            ev_per_contract=row["ev_per_contract"],
            gates_passed=row["gates_passed"],
        ))
    return out


# --------------------------------------------------------------------------
# market tier: gates, rule strategies, bets
# --------------------------------------------------------------------------
def _gate_pass(row: dict, level: int) -> bool:
    """Cumulative gate check: row must satisfy gates 1..level."""
    for idx in range(level):
        name = MARKET_GATES[idx][0]
        if name == "RESOLVED":
            if row["result"] not in ("yes", "no"):
                return False
        elif name == "FIRM_QUOTE":
            bid, ask = row["last_bid"], row["last_ask"]
            if bid is None or ask is None or not (0.0 < bid < ask <= 1.0):
                return False
        elif name == "FRESH_120M":
            if row["lead_min"] is None or row["lead_min"] > 120:
                return False
        elif name == "DENSE_10":
            if row["n_ticks"] < 10:
                return False
        elif name == "MID_BAND":
            if not (0.05 <= row["last_mid"] <= 0.95):
                return False
        elif name == "ONE_PER_EVENT":
            pass  # handled by the caller (needs the whole slice)
        else:  # pragma: no cover - guard against a spec/table mismatch
            raise ValueError(f"unknown gate {name}")
    return True


def apply_gates(rows: Sequence[dict], level: int) -> list[dict]:
    """Apply gates 1..level cumulatively and return the surviving rows."""
    kept = [r for r in rows if _gate_pass(r, level)]
    if level >= 1 and any(MARKET_GATES[i][0] == "ONE_PER_EVENT" for i in range(level)):
        seen: dict[str, dict] = {}
        for row in sorted(kept, key=lambda r: r["ticker"]):
            seen.setdefault(row["event"], row)
        kept = list(seen.values())
    return kept


def market_entry(row: dict, side: str) -> tuple[float, str] | None:
    """Executable entry price for one contract on ``side``. Ask for YES, 1-bid for NO."""
    bid, ask, mid = row["last_bid"], row["last_ask"], row["last_mid"]
    firm = bid is not None and ask is not None and 0.0 < bid < ask <= 1.0
    if side == "yes":
        if firm:
            return ask, "ask"
        return mid, "mid_fallback"
    if firm:
        return 1.0 - bid, "1_minus_bid"
    return 1.0 - mid, "mid_fallback"


# Rule strategies for the market tier. Each returns the side to buy, or None.
MARKET_RULES: tuple[tuple[str, Callable[[dict], str | None]], ...] = (
    ("BUY_YES_ALL", lambda r: "yes"),
    ("BUY_NO_ALL", lambda r: "no"),
    ("FAVOURITE_YES", lambda r: "yes" if r["last_mid"] >= 0.60 else None),
    ("FAVOURITE_NO", lambda r: "no" if r["last_mid"] <= 0.40 else None),
    ("LONGSHOT_YES", lambda r: "yes" if r["last_mid"] <= 0.20 else None),
    ("FADE_LONGSHOT_NO", lambda r: "no" if r["last_mid"] <= 0.20 else None),
    ("MOMENTUM_YES", lambda r: "yes" if r["move"] >= 0.05 else None),
    ("MOMENTUM_NO", lambda r: "no" if r["move"] <= -0.05 else None),
    ("FADE_MOVE_YES", lambda r: "yes" if r["move"] <= -0.10 else None),
    ("FADE_MOVE_NO", lambda r: "no" if r["move"] >= 0.10 else None),
    ("LATE_SURGE_YES", lambda r: "yes" if r["lead_min"] <= 60 and r["move"] >= 0.02 else None),
)


def market_bets(rows: Sequence[dict], rule: Callable[[dict], str | None], *,
                basis_mode: str = "executable", allow_zero: bool = False) -> list[dict]:
    """Project market rows into bets.

    ``basis_mode='executable'`` prices a YES buy at the ask and a NO buy at 1−bid —
    what you would actually pay. ``basis_mode='mid'`` is a deliberately wrong,
    mid-price "fantasy" fill kept only as a diagnostic: it is the single most common
    way a backtest invents an edge that does not exist.
    """
    out = []
    for row in rows:
        side = rule(row)
        if side is None:
            continue
        if basis_mode in ("mid", "legacy"):
            entry = row["last_mid"] if side == "yes" else 1.0 - row["last_mid"]
            basis = "mid_price_fantasy" if basis_mode == "mid" else "mid_zero_allowed"
        else:
            priced = market_entry(row, side)
            if priced is None:
                continue
            entry, basis = priced
        if allow_zero and basis_mode == "legacy":
            if not (0.0 <= entry < 1.0):
                continue
        elif not (0.0 < entry < 1.0):
            continue
        out.append(make_bet(
            entry=entry,
            won=(side == row["result"]),
            ts=row["last_ts"],
            price_basis=basis,
            key=row["ticker"],
            label=row["ticker"],
            side=side,
            category=row["category"],
            strategy=row["ticker"].split("-")[0],
            mid=row["last_mid"],
        ))
    return out


# --------------------------------------------------------------------------
# ranking
# --------------------------------------------------------------------------
def rank_rows(rows: list[dict], *, tier: str) -> list[dict]:
    """Attach BH q-values, an ordinal rank, and a one-line verdict."""
    benjamini_hochberg(rows, "p_value")
    eligible = [r for r in rows if r["n"] > 0]
    eligible.sort(key=lambda r: (
        0 if r["status"] == "RANKED" else 1,
        -(r["roi_lcb_pct"] if r["roi_lcb_pct"] is not None else -999.0),
        -(r["roi_pct"] if r["roi_pct"] is not None else -999.0),
        -r["n"], r["strategy"], r.get("gates", 0),
    ))
    for i, row in enumerate(eligible, start=1):
        row["rank"] = i
        row["tier"] = tier
        row["verdict"] = verdict(row)
    return eligible


def verdict(row: dict) -> str:
    """Plain-language label a reader can act on without knowing any statistics."""
    n = row["n"]
    roi = row["roi_pct"]
    lo = row["roi_lcb_pct"]
    if n < MIN_PROVISIONAL_N:
        return f"Too few bets to judge ({n})"
    if n < MIN_RANKED_N:
        return f"Promising but unproven ({n} bets, n<{MIN_RANKED_N})"
    if lo is not None and lo > 0 and (row.get("q_value") or 1.0) < 0.10:
        return "Profitable and statistically credible"
    if lo is not None and lo > 0:
        return "Profitable, not yet significant after multiple-testing"
    if roi is not None and roi > 0:
        return "Positive but indistinguishable from luck"
    return "Losing"


# --------------------------------------------------------------------------
# bucket builders
# --------------------------------------------------------------------------
def _bucket(name: str, **meta: Any) -> dict:
    return {"strategy": name, **meta}


def signal_buckets(signals: Sequence[dict]) -> list[dict]:
    """Every comparison the directive asks for, computed on the settled signal set."""
    out: list[dict] = []

    def add(name: str, where: Callable[[dict], bool] | None, **meta: Any):
        bets = signal_bets(signals, where=where)
        row = _bucket(name, **meta)
        row["_bets"] = bets
        out.append(row)

    add("ALL_SIGNALS", None, family="everything")
    for decision in ("BET", "REJECT"):
        add(f"DECISION_{decision}", lambda r, d=decision: r["decision"] == d, family="decision")

    for strategy in sorted({s["strategy"] for s in signals}):
        add(f"STRATEGY_{strategy}", lambda r, s=strategy: r["strategy"] == s, family="strategy")

    totals = {s["gates_total"] for s in signals}
    for total in sorted(totals):
        for k in range(max(0, total - 4), total + 1):
            add(f"GATES_GE_{k}of{total}",
                lambda r, k=k, t=total: r["gates_total"] == t and r["gates_passed"] >= k,
                family="gate_count", gates=k)

    gate_names = sorted({g for s in signals for g in s["gate_map"]})
    for gate in gate_names:
        add(f"GATE_PASS_{gate}", lambda r, g=gate: bool(r["gate_map"].get(g)), family="gate_ablation")
        add(f"GATE_FAIL_{gate}", lambda r, g=gate: not bool(r["gate_map"].get(g)),
            family="gate_ablation")

    for floor in (0.0, 0.03, 0.05, 0.10):
        add(f"EV_GE_{floor:.2f}",
            lambda r, f=floor: (r["ev_per_contract"] or -9) >= f, family="ev_floor")
    add("EV_NEGATIVE", lambda r: (r["ev_per_contract"] or 0) < 0, family="ev_floor")

    for lo, hi in ((0.0, 0.20), (0.20, 0.50), (0.50, 0.80), (0.80, 1.0)):
        add(f"PRICE_{lo:.2f}_{hi:.2f}",
            lambda r, lo=lo, hi=hi: lo < (r["entry"] or 0) <= hi, family="price_band")

    for floor in (0.0, 0.05, 0.10):
        add(f"EDGE_GE_{floor:.2f}",
            lambda r, f=floor: (r["model_prob"] is not None and r["market_prob"] is not None
                                and (r["model_prob"] - r["market_prob"]) >= f),
            family="model_edge")

    for category in sorted({s["category"] for s in signals if s["category"]}):
        add(f"CATEGORY_{category}", lambda r, c=category: r["category"] == c, family="category")

    return out


def market_buckets(markets: Sequence[dict]) -> list[dict]:
    """Rule strategies × cumulative gate level — the gate-count grid."""
    out: list[dict] = []
    for level in range(0, len(MARKET_GATES) + 1):
        slice_rows = apply_gates(markets, level)
        gate_label = "G0_none" if level == 0 else f"G{level}_" + "+".join(
            g for g, _ in MARKET_GATES[:level])
        for name, rule in MARKET_RULES:
            bets = market_bets(slice_rows, rule)
            row = _bucket(name, family="market_rule", gates=level, gate_label=gate_label,
                          universe=len(slice_rows))
            row["_bets"] = bets
            out.append(row)
        # Buy-everything baseline per gate level (equal contract each side).
        bets = [b for b in market_bets(slice_rows, lambda r: "yes")] + \
               [b for b in market_bets(slice_rows, lambda r: "no")]
        row = _bucket("BUY_BOTH_SIDES", family="market_rule", gates=level,
                      gate_label=gate_label, universe=len(slice_rows))
        row["_bets"] = bets
        out.append(row)
    return out


def demo_buckets(trades: Sequence[dict]) -> list[dict]:
    """Only realised demo outcomes count; resting orders are exposure, not results."""
    out: list[dict] = []
    realised = [t for t in trades if (t["status"] or "") in ("closed", "settled")
                and t["pnl_usd"] is not None]

    def add(name: str, rows: Sequence[dict]):
        bets = []
        for t in rows:
            price = t["price_yes"]
            if price is None:
                continue
            side = t["side"]
            entry = price if side == "yes" else 1.0 - price
            contracts = t["contracts"] or 0.0
            if contracts <= 0:
                continue
            # Realised PnL is recorded by the book; convert to a per-contract bet so
            # it is comparable with the other tiers, and keep the book number too.
            pnl_total = t["pnl_usd"]
            per_contract = pnl_total / contracts
            fee = FEE_RATE * entry * (1 - entry)
            payout = 1.0 if (per_contract + entry + fee) > 0.5 else 0.0
            bets.append(make_bet(entry=entry, won=bool(payout),
                                 ts=t["settled_at"] or t["placed_at"],
                                 price_basis="book_realised",
                                 key=f"t{t['trade_id']}", label=t["ticker"],
                                 side=side, strategy=t["strategy"],
                                 category=t["category"]))
        row = _bucket(name, family="demo")
        row["_bets"] = bets
        out.append(row)

    add("DEMO_ALL_REALISED", realised)
    for strategy in sorted({t["strategy"] for t in realised if t["strategy"]}):
        add(f"DEMO_{strategy}", [t for t in realised if t["strategy"] == strategy])
    return out


# --------------------------------------------------------------------------
# the whole ranking pass
# --------------------------------------------------------------------------
FAMILY_PRIORITY = {
    "everything": 0, "decision": 1, "category": 2, "strategy": 3, "market_rule": 0,
    "gate_count": 4, "ev_floor": 5, "model_edge": 6, "price_band": 7,
    "gate_ablation": 8, "demo": 0,
}


def bet_signature(bets: Sequence[dict]) -> str:
    """Identity of a *bet set*, not of its name. Two buckets with the same bets are
    the same experiment and must not be counted twice in a multiple-testing family."""
    return canonical_hash(sorted(
        f"{b.get('key', b.get('ticker', '?'))}|{b.get('side', '')}|{b['entry']}" for b in bets))


def dedupe_buckets(buckets: list[dict], tier: str) -> list[dict]:
    """Collapse buckets that contain exactly the same bets, keeping the most legible name.

    Without this the scoreboard fills with ten spellings of the same 51 bets, which is
    both confusing to read and wrong for Benjamini-Hochberg (it inflates the number of
    hypotheses tested).
    """
    groups: dict[str, list[dict]] = {}
    for bucket in buckets:
        groups.setdefault(bet_signature(bucket["_bets"]), []).append(bucket)
    kept: list[dict] = []
    for members in groups.values():
        if tier == "market":
            members.sort(key=lambda b: (b.get("gates", 0), b["strategy"]))
        else:
            members.sort(key=lambda b: (FAMILY_PRIORITY.get(b.get("family"), 99), b["strategy"]))
        primary = dict(members[0])
        aliases = [f"{m['strategy']}" + (f"@g{m['gates']}" if m.get("gates") not in (None, "") else "")
                   for m in members[1:]]
        primary["aliases"] = aliases
        primary["same_as"] = len(aliases)
        kept.append(primary)
    return kept


def compute_rankings(dataset: dict, *, with_permutation: bool = True) -> dict:
    """Turn the frozen dataset into the three ranked tiers. No I/O beyond the dataset."""
    signals = dataset["signals"]
    markets = dataset["markets"]
    trades = dataset["trades"]

    def finish(buckets: list[dict], tier: str) -> list[dict]:
        rows = []
        for b in dedupe_buckets(buckets, tier):
            key = f"{tier}|{b['strategy']}|{b.get('gates', '')}"
            metrics = compute_metrics(b["_bets"], seed_key=key)
            row = {k: v for k, v in b.items() if k != "_bets"}
            row.update(metrics)
            if with_permutation and tier == "market" and metrics["n"] >= 5:
                row["perm_p"] = permutation_p(b["_bets"], seed_key=key)
            rows.append(row)
        return rank_rows(rows, tier=tier)

    signal_rows = finish(signal_buckets(signals), "signal")
    market_rows = finish(market_buckets(markets), "market")
    demo_rows = finish(demo_buckets(trades), "demo")

    # Gate ladder: the executable-price result next to the mid-price fantasy, so the
    # cost of pretending you can trade at the touch is visible in one table.
    ladder: list[dict] = []
    for level in range(0, len(MARKET_GATES) + 1):
        slice_rows = apply_gates(markets, level)
        for name in ("BUY_YES_ALL", "BUY_NO_ALL", "BUY_BOTH_SIDES"):
            rule = dict(MARKET_RULES).get(name)
            if rule is None:
                bets = (market_bets(slice_rows, lambda r: "yes") +
                        market_bets(slice_rows, lambda r: "no"))
                mid_bets = (market_bets(slice_rows, lambda r: "yes", basis_mode="mid") +
                            market_bets(slice_rows, lambda r: "no", basis_mode="mid"))
            else:
                bets = market_bets(slice_rows, rule)
                mid_bets = market_bets(slice_rows, rule, basis_mode="mid")
            m = compute_metrics(bets, seed_key=f"ladder|{name}|{level}")
            m_mid = compute_metrics(mid_bets, seed_key=f"ladder-mid|{name}|{level}")
            ladder.append({
                "gates": level,
                "gate_label": "none" if level == 0 else "+".join(g for g, _ in MARKET_GATES[:level]),
                "strategy": name,
                "universe": len(slice_rows),
                "roi_mid_pct": m_mid["roi_pct"],
                "n_mid": m_mid["n"],
                **m,
            })

    return {
        "spec": ROI_SPEC_VERSION,
        "dataset_sha256": dataset["dataset_sha256"],
        "signals": signal_rows,
        "markets": market_rows,
        "demo": demo_rows,
        "gate_ladder": ladder,
        "calibration": calibration_table(signals),
        "gate_ablation": gate_ablation_table(signals),
        "walk_forward": walk_forward_table(signals),
        "power": {
            "signal": power_requirements(signal_bets(signals)),
            "bet": power_requirements(signal_bets(signals, where=lambda r: r["decision"] == "BET")),
        },
        "category_panel": category_panel(markets),
        "pricing_autopsy": pricing_autopsy(markets),
        "counts": dataset["counts"],
    }


def category_panel(markets: Sequence[dict], level: int = 2) -> list[dict]:
    """Per-category cost of trading with no model at all, at the firm-quote gate level.

    This is the honest yardstick a category model has to beat: buy both sides of every
    resolved market in the category at executable prices and hold to settlement. A model
    that cannot beat a negative number is not adding anything.
    """
    rows: list[dict] = []
    sliced = apply_gates(markets, level)
    for category in sorted({m["category"] for m in sliced if m["category"]}):
        part = [m for m in sliced if m["category"] == category]
        bets = (market_bets(part, lambda r: "yes") + market_bets(part, lambda r: "no"))
        metrics = compute_metrics(bets, seed_key=f"category|{category}")
        row = {"category": category, "strategy": f"CATEGORY_MARKET_{category}",
               "gates": level, "markets": len(part), **metrics}
        row["verdict"] = verdict(row)
        rows.append(row)
    return rows


PRICING_MODES: tuple[tuple[str, str, str, bool], ...] = (
    ("legacy", "Mid price, $0.00 allowed",
     "how an un-gated backtest measures it", True),
    ("mid", "Mid price, price must be above $0.00",
     "removes impossible fills, still ignores the spread", False),
    ("executable", "Executable ask (YES) / 1-bid (NO)",
     "what you would actually have paid", False),
)


def pricing_autopsy(markets: Sequence[dict]) -> list[dict]:
    """The same rule priced three ways — the clearest possible demonstration that
    most 'edge' in this project's history was a pricing assumption, not a signal."""
    rows = []
    for mode, label, note, allow_zero in PRICING_MODES:
        bets = market_bets(markets, lambda r: "yes", basis_mode=mode, allow_zero=allow_zero)
        metrics = compute_metrics(bets, seed_key=f"autopsy|{mode}")
        zero_priced = sum(1 for b in bets if b["entry"] == 0.0)
        rows.append({"mode": mode, "label": label, "note": note,
                     "zero_priced": zero_priced, **metrics})
    return rows


WALK_FORWARD_CANDIDATES: tuple[tuple[str, Callable[[dict], bool]], ...] = (
    ("ALL", lambda r: True),
    ("DECISION_BET", lambda r: r["decision"] == "BET"),
    ("DECISION_REJECT", lambda r: r["decision"] == "REJECT"),
    ("GATES_GE_8", lambda r: r["gates_passed"] >= 8),
    ("GATES_GE_9", lambda r: r["gates_passed"] >= 9),
    ("GATES_EQ_10", lambda r: r["gates_passed"] >= r["gates_total"]),
    ("EV_GE_0.03", lambda r: (r["ev_per_contract"] or -9) >= 0.03),
    ("EV_GE_0.05", lambda r: (r["ev_per_contract"] or -9) >= 0.05),
    ("EDGE_GE_0.05", lambda r: (r["model_prob"] is not None and r["market_prob"] is not None
                                and (r["model_prob"] - r["market_prob"]) >= 0.05)),
    ("GATE_PASS_EDGE_EV", lambda r: bool(r["gate_map"].get("EDGE_EV"))),
    ("GATE_FAIL_EDGE_EV", lambda r: not bool(r["gate_map"].get("EDGE_EV"))),
)


def walk_forward_table(signals: Sequence[dict]) -> list[dict]:
    """Chronological holdout: does a group that looks good early still work late?

    The median settled-signal timestamp splits the sample in two. A candidate is only
    ``CONSISTENT`` when both halves hold at least ``MIN_WALK_FORWARD_N`` bets and both
    are profitable. This is the cheapest defence against overfitting available on a
    small sample, and it is the reason a single positive half is never quoted as a
    result.
    """
    ordered = sorted(signals, key=lambda r: (r.get("ts") or 0.0))
    if len(ordered) < 4:
        return []
    mid = len(ordered) // 2
    halves = (ordered[:mid], ordered[mid:])
    out = []
    for name, rule in WALK_FORWARD_CANDIDATES:
        early = [s for s in halves[0] if rule(s)]
        late = [s for s in halves[1] if rule(s)]
        e_m = compute_metrics(signal_bets(early), seed_key=f"wf|{name}|early")
        l_m = compute_metrics(signal_bets(late), seed_key=f"wf|{name}|late")
        enough = (e_m["n"] >= MIN_WALK_FORWARD_N and l_m["n"] >= MIN_WALK_FORWARD_N)
        both_positive = ((e_m["roi_pct"] or 0) > 0 and (l_m["roi_pct"] or 0) > 0)
        if not enough:
            flag = "INCONCLUSIVE"
        elif both_positive:
            flag = "CONSISTENT"
        elif (e_m["roi_pct"] or 0) > 0 and (l_m["roi_pct"] or 0) <= 0:
            flag = "EARLY_ONLY"
        else:
            flag = "INCONSISTENT"
        out.append({
            "candidate": name,
            "early_n": e_m["n"], "early_roi_pct": e_m["roi_pct"],
            "late_n": l_m["n"], "late_roi_pct": l_m["roi_pct"],
            "flag": flag,
        })
    out.sort(key=lambda r: -(r["late_roi_pct"] if r["late_roi_pct"] is not None else -999))
    return out


Z_ONE_SIDED_05 = 1.6449     # 95% confidence, one-sided
Z_POWER_80 = 0.8416         # 80% power
POWER_TARGETS = (0.05, 0.10, 0.20, 0.30)


def power_requirements(bets: Sequence[dict], targets: Sequence[float] = POWER_TARGETS) -> dict:
    """How many settled bets are needed before an edge of size X is detectable?

    Uses the textbook one-sample test on per-bet PnL (dollars): an edge of ``roi``
    is the mean PnL ``roi × cost``. Required n = ((z_α + z_power) · sd ÷ mean PnL)².
    This is a planning number, not a claim: it says how large the evidence base has
    to be, given the volatility this dataset actually shows.
    """
    pnls = [b["pnl"] for b in bets]
    costs = [b["cost"] for b in bets]
    n = len(pnls)
    if n < 3 or not any(costs):
        return {"n": n, "sd_usd": None, "mean_cost_usd": None,
                "mde_roi_pct": None, "required_n": []}
    mean_pnl = sum(pnls) / n
    var = sum((x - mean_pnl) ** 2 for x in pnls) / (n - 1)
    sd = var ** 0.5
    mean_cost = sum(costs) / n
    mult = Z_ONE_SIDED_05 + Z_POWER_80
    mde_usd = mult * sd / (n ** 0.5)
    rows = []
    for t in targets:
        per_bet = t * mean_cost
        need = ((mult * sd / per_bet) ** 2) if per_bet > 0 else None
        rows.append({
            "target_roi_pct": round(100 * t, 2),
            "required_n": (int(-(-need // 1)) if need else None),
            "have": n,
            "short_by": (max(0, int(-(-need // 1)) - n) if need else None),
        })
    return {
        "n": n,
        "sd_usd": round(sd, 6),
        "mean_cost_usd": round(mean_cost, 6),
        "mde_roi_pct": round(100 * mde_usd / mean_cost, 2) if mean_cost else None,
        "observed_roi_pct": round(100 * mean_pnl / mean_cost, 2) if mean_cost else None,
        "required_n": rows,
    }


def gate_ablation_table(signals: Sequence[dict]) -> list[dict]:
    """Pass-vs-fail ROI for each of the ten model gates, computed directly.

    Built outside the dedupe pass on purpose: two gates can select the identical bet set
    (e.g. EDGE_EV and an EV floor), and collapsing them would hide the comparison this
    table exists to make.
    """
    names = sorted({g for s in signals for g in s["gate_map"]})
    out = []
    for gate in names:
        passed = [s for s in signals if s["gate_map"].get(gate)]
        failed = [s for s in signals if gate in s["gate_map"] and not s["gate_map"][gate]]
        p_m = compute_metrics(signal_bets(passed), seed_key=f"ablation|{gate}|pass")
        f_m = compute_metrics(signal_bets(failed), seed_key=f"ablation|{gate}|fail")
        spread = ((p_m["roi_pct"] or 0.0) - (f_m["roi_pct"] or 0.0)
                  if p_m["n"] and f_m["n"] else None)
        out.append({
            "gate": gate,
            "pass_n": p_m["n"], "pass_roi_pct": p_m["roi_pct"],
            "fail_n": f_m["n"], "fail_roi_pct": f_m["roi_pct"],
            "spread_pct": round(spread, 2) if spread is not None else None,
            "contrast": p_m["n"] > 0 and f_m["n"] > 0,
            "pass_pnl_usd": p_m["pnl_usd"], "fail_pnl_usd": f_m["pnl_usd"],
        })
    out.sort(key=lambda r: -(r["spread_pct"] if r["spread_pct"] is not None else -999))
    return out


def calibration_table(signals: Sequence[dict]) -> list[dict]:
    """Predicted probability vs realised win rate — plus the Brier score.

    Brier = mean((p − outcome)²). 0.00 is perfect, 0.25 is a coin flip. It is the one
    number that answers "were the model's probabilities any good?", independent of price.
    """
    rows = [s for s in signals if s.get("model_prob") is not None]
    if not rows:
        return []
    bands = ((0.0, 0.40), (0.40, 0.55), (0.55, 0.70), (0.70, 1.01))
    out = []
    for lo, hi in bands:
        part = [s for s in rows if lo <= s["model_prob"] < hi]
        if not part:
            continue
        wins = sum(1 for s in part if s["side"] == s["result"])
        predicted = statistics.fmean(s["model_prob"] if s["side"] == "yes"
                                     else 1.0 - s["model_prob"] for s in part)
        out.append({
            "band": f"{lo:.2f}–{min(hi, 1.0):.2f}",
            "n": len(part),
            "mean_predicted_pct": round(100.0 * predicted, 2),
            "actual_win_pct": round(100.0 * wins / len(part), 2),
            "gap_pct": round(100.0 * (wins / len(part) - predicted), 2),
        })
    brier = statistics.fmean(
        (float(s["model_prob"]) - (1.0 if s["side"] == s["result"] else 0.0)) ** 2
        for s in rows)
    out.append({"band": "ALL", "n": len(rows), "brier": round(brier, 4),
                "mean_predicted_pct": round(100.0 * statistics.fmean(
                    s["model_prob"] for s in rows), 2),
                "actual_win_pct": round(100.0 * sum(1 for s in rows if s["side"] == s["result"])
                                        / len(rows), 2)})
    return out


# --------------------------------------------------------------------------
# CSV helpers shared with the reporter
# --------------------------------------------------------------------------
LEADERBOARD_COLUMNS = (
    "tier", "rank", "strategy", "gates", "status", "n", "wins", "win_rate",
    "roi_pct", "roi_lcb_pct", "roi_ucb_pct", "pnl_usd", "cost_usd", "ev_usd",
    "t_stat", "p_value", "q_value", "perm_p", "max_dd_usd", "profit_factor",
    "avg_entry", "verdict",
)


def to_csv(rows: Sequence[dict], columns: Sequence[str] = LEADERBOARD_COLUMNS) -> str:
    lines = [",".join(columns)]
    for row in rows:
        cells = []
        for col in columns:
            value = row.get(col)
            if value is None:
                cells.append("")
            elif isinstance(value, float):
                cells.append(f"{value:.4f}")
            elif isinstance(value, bool):
                cells.append("1" if value else "0")
            else:
                text = str(value).replace(",", ";")
                cells.append(f'"{text}"' if (";" in text or " " in text) else text)
        lines.append(",".join(cells))
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def _cmd_build(args: argparse.Namespace) -> int:
    dataset = build_dataset()
    path = write_dataset(dataset, Path(args.out) if args.out else DATASET_PATH)
    print(f"dataset   {path}")
    print(f"sha256    {dataset['dataset_sha256']}")
    print(f"counts    {json.dumps(dataset['counts'], sort_keys=True)}")
    print(f"skipped   {json.dumps(dataset['skipped'], sort_keys=True)}")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    frozen = read_dataset(Path(args.out) if args.out else DATASET_PATH)
    live = build_dataset()
    if live["dataset_sha256"] == frozen["dataset_sha256"]:
        print(f"OK  dataset matches the frozen snapshot ({live['dataset_sha256']})")
        return 0
    print("DRIFT  the canonical DB/archive no longer reproduce the frozen dataset.")
    print(f"  frozen {frozen['dataset_sha256']}")
    print(f"  live   {live['dataset_sha256']}")
    print("  Re-freeze deliberately with `build`, and record why in SESSION_LOG.")
    return 1


def _cmd_rank(args: argparse.Namespace) -> int:
    from . import roi_report

    dataset = read_dataset(Path(args.out) if args.out else DATASET_PATH)
    if args.permutation is not None:
        rankings = compute_rankings(dataset, with_permutation=args.permutation)
    else:
        rankings = compute_rankings(dataset)
    written = roi_report.render_all(rankings, dataset, out_dir=Path(args.reports) if args.reports else OUT_DIR)
    for path in written:
        print(f"wrote {path}")
    return 0


def _cmd_all(args: argparse.Namespace) -> int:
    rc = _cmd_build(args)
    if rc:
        return rc
    return _cmd_rank(args)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m savehumanity.roi",
        description="Reproducible ROI analysis: verified settlements -> ranked ROI board.")
    parser.add_argument("--out", default=None, help="alternate dataset path")
    parser.add_argument("--reports", default=None, help="alternate report directory")
    parser.add_argument("--permutation", dest="permutation", action="store_true",
                        default=None, help="force the outcome-shuffle null test on")
    parser.add_argument("--no-permutation", dest="permutation", action="store_false",
                        help="skip the outcome-shuffle null test (faster)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func, help_text in (
        ("build", _cmd_build, "freeze the verified dataset + SHA-256"),
        ("rank", _cmd_rank, "compute metrics and write the ROI board"),
        ("verify", _cmd_verify, "prove the frozen dataset still reproduces"),
        ("all", _cmd_all, "build + rank in one pass (the normal command)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(func=func)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
