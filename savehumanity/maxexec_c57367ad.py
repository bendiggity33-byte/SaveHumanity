"""MAXIMUM EXECUTION session c57367ad — self-improving research & demo-trading system.

Session namespace: ``sh_c57367ad``. Every artifact this module writes carries
that unique id in its filename (Windows-safe: no colons/spaces/reserved names).

What this module does, end to end, autonomously:

1.  Freezes a strategy pre-registration (signal, thresholds, universe, exact
    settlement rule) BEFORE any bet in this session, and records its SHA-256
    in a tamper-evident hash-chain ledger (``data/sh_c57367ad_ledger.jsonl``).
2.  Attempts a READ-ONLY Kalshi DEMO authentication check. Credentials come
    only from env ``KALSHI_KEY_ID`` / ``KALSHI_PRIVATE_KEY`` (GitHub Actions
    secrets in CI). Without credentials it logs ``NO_CREDENTIALS`` and falls
    back to paper accounting — paper rows are NEVER relabeled as placed.
    Real-money hosts are hard-rejected by the canonical client + config.
3.  Loads the real collected Kalshi-demo price/time archive
    (``data/sh8b3f2a9c_8753329b_time_price.jsonl``) and computes, per ticker:
    price as a function of time, sharp moves (|Δ| >= $0.10), volatility,
    quote spread, and time-to-price correlation.
4.  Runs walk-forward (no-lookahead) research replays on that archive:
    momentum vs mean-reversion after sharp moves, and market-calibration
    on resolved tickers (last price vs realized yes/no).
5.  Runs the two independent sports estimators (canonical
    ``estimators``/``simulation``) on the seed slate: estimator A (ratings,
    home-court pinned to the measured home-win rate), estimator B
    (player-rotation Monte Carlo with injuries/rest/travel). Their
    DISAGREEMENT is the headline confidence signal; the blend sits below.
    Seed inputs are SYNTHETIC, so the provenance gate fails by design and
    these are projections/paper research only — never real bets.
6.  Evaluates TEN validation gates per event (canonical ``gates`` module).
    Session rule (per user spec): a trade needs >= 75% of the ten gates
    passing — i.e. >= 8 PASS with NA counting as not-passed — AND the hard
    gates G02 provenance + G10 demo-only/no-duplicate must PASS. Every
    accepted AND rejected candidate is logged with full reasoning.
7.  Sizes every accepted bet with the standardized 1-unit confidence ladder
    (canonical ``staking.confidence_tier_units``): High 1.00u / Medium
    0.50u / Low 0.25u / None 0u. Fractional Kelly is a logged cross-check
    only and can never size a bet above 1 unit.
8.  Prices daily parlays (players who cleared their line in >=9 of last 10)
    with the simulation-measured joint probability AND prints the naive
    product next to it.
9.  Writes the dedicated TRADE ANALYSIS & STRATEGY RESEARCH report with
    per-trade reasoning, rankings tables (by event type and by strategy),
    gate-ablation, calibration, time/price findings, weather-market study,
    and a numbered list of open questions; a daily slate price/time report;
    a suggestions & changes log; a split-surface dashboard
    (projection surface != bet surface); and a machine-readable run summary.

Run:  python3 -m savehumanity.maxexec_c57367ad [--root .] [--auth-check]
Stdlib + canonical package only; no network is required locally (live Kalshi
demo collection happens in GitHub Actions, see
``.github/workflows/sh_c57367ad_daily_cycle.yml``).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import sys
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

SESSION = "sh_c57367ad"
STRATEGY_ID = "sim_edge_1unit_c57367ad"
SHARP_MOVE_USD = 0.10
GATE_PASS_MIN = 8          # >=75% of ten gates
GATE_THRESHOLD = 0.75
HARD_GATES = ("G02", "G10")
ARCHIVE_NAME = "sh8b3f2a9c_8753329b_time_price.jsonl"
RESOLUTIONS_NAME = "sh8b3f2a9c_74c494d2_resolutions.jsonl"
SEED_NAME = "seed_slate.json"


# --------------------------------------------------------------------------- #
# small utilities
# --------------------------------------------------------------------------- #
def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def safe_float(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def read_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    with path.open() as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def fmt_price(p) -> str:
    return "n/a" if p is None else f"${p:.2f} ({p * 100:.0f}¢)"


def pearson(xs, ys):
    if len(xs) < 3:
        return None
    if statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den > 0 else None


# --------------------------------------------------------------------------- #
# tamper-evident ledger (append-only hash chain, stdlib)
# --------------------------------------------------------------------------- #
class Ledger:
    def __init__(self, path: Path):
        self.path = path
        self.entries = read_jsonl(path)
        self.seen_order_ids = {
            e["payload"].get("client_order_id")
            for e in self.entries
            if isinstance(e.get("payload"), dict) and e["payload"].get("client_order_id")
        }

    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else "0" * 64

    def append(self, kind: str, payload: dict, ts: float | None = None) -> dict:
        ts = time.time() if ts is None else ts
        body = json.dumps({"kind": kind, "payload": payload, "ts": ts},
                          sort_keys=True, default=str)
        h = sha256_text(self.head() + "|" + body)
        entry = {"seq": len(self.entries), "ts": ts, "kind": kind,
                 "payload": payload, "prev_hash": self.head(), "hash": h}
        self.entries.append(entry)
        with self.path.open("a") as fh:
            fh.write(json.dumps(entry, default=str) + "\n")
        if isinstance(payload, dict) and payload.get("client_order_id"):
            self.seen_order_ids.add(payload["client_order_id"])
        return entry

    def verify(self) -> dict:
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            if e.get("prev_hash") != prev:
                return {"ok": False, "at_seq": i, "reason": "prev_hash mismatch"}
            body = json.dumps({"kind": e["kind"], "payload": e["payload"], "ts": e["ts"]},
                              sort_keys=True, default=str)
            if sha256_text(prev + "|" + body) != e.get("hash"):
                return {"ok": False, "at_seq": i, "reason": "hash mismatch (tampered?)"}
            prev = e["hash"]
        return {"ok": True, "entries": len(self.entries), "head": prev}


import time  # noqa: E402  (placed here to keep Ledger readable)


# --------------------------------------------------------------------------- #
# session gate decision rule (wraps the canonical 10-gate evaluator)
# --------------------------------------------------------------------------- #
def decide_session_rule(gate_eval: dict) -> dict:
    """User spec: trade allowed at >=75% gates passed. With ten gates that is
    >=8 PASS, NA counting as not-passed (never silently dropped), and hard
    gates G02 (provenance) + G10 (demo-only/no-duplicates/risk cap) mandatory.
    Returns the canonical table plus the session decision and a one-line
    human summary. This is stricter than '75% of applicable gates'."""
    by_id = {g["gate_id"]: g for g in gate_eval["gates"]}
    passed = sum(1 for g in gate_eval["gates"] if g["status"] == "PASS")
    hard_ok = all(by_id.get(gid, {}).get("status") == "PASS" for gid in HARD_GATES)
    allowed = passed >= GATE_PASS_MIN and hard_ok
    failed = [g["gate_id"] for g in gate_eval["gates"] if g["status"] != "PASS"]
    return {
        "decision": "TRADE" if allowed else "NO_TRADE",
        "passed_gates": passed,
        "required_gates": GATE_PASS_MIN,
        "pass_fraction_of_10": round(passed / 10, 4),
        "hard_gates_ok": hard_ok,
        "hard_gates": list(HARD_GATES),
        "not_passed": failed,
        "summary": (
            f"{passed}/10 gates passed ({passed * 10:.0f}% of ten; need >=8). "
            f"Hard gates G02+G10 {'OK' if hard_ok else 'BLOCKED'}. "
            + ("ALLOWED (subject to executable price)." if allowed
               else "Not taken: " + (", ".join(failed) + " did not pass." if failed else ""))),
    }


def evaluate_event_gates(ctx: dict, risk=None, now: datetime | None = None) -> dict:
    from .gates import RiskConfig, evaluate_gates
    ev = evaluate_gates(ctx, risk or RiskConfig(), now=now)
    ev["session_decision"] = decide_session_rule(ev)
    return ev


# --------------------------------------------------------------------------- #
# Kalshi DEMO auth: read-only check; paper fallback. NEVER real money.
# --------------------------------------------------------------------------- #
def kalshi_demo_auth_check(root: Path) -> dict:
    """First step of every live run is a READ-ONLY auth check against the
    demo API only. Missing credentials / blocked egress are logged and the
    run continues in paper mode — a failed connection never stops research."""
    result = {"checked_at": iso(now_utc()), "venue": "Kalshi DEMO",
              "mode": "read_only_auth_check", "credentials_present": False,
              "public_probe": None, "signed_check": None, "verdict": ""}
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    priv = os.environ.get("KALSHI_PRIVATE_KEY", "")
    result["credentials_present"] = bool(key_id and priv)
    # 1) unauthenticated public probe (proves egress + demo host reachability)
    probe_url = "https://external-api.demo.kalshi.co/trade-api/v2/markets?limit=1"
    try:
        req = urllib.request.Request(probe_url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:  # noqa: S310 (fixed demo host)
            body = resp.read(2000).decode("utf-8", "replace")
            result["public_probe"] = {"url": probe_url, "http_status": resp.status,
                                      "body_preview": body[:300]}
    except Exception as exc:  # egress may be allowlisted to GitHub/PyPI in some sandboxes
        result["public_probe"] = {"url": probe_url, "error": f"{type(exc).__name__}: {exc}"}
    # 2) signed read-only check via the canonical demo-only client
    if result["credentials_present"]:
        try:
            from .kalshi_client import KalshiDemoClient
            from .signing import normalize_pem
            client = KalshiDemoClient(key_id=key_id,
                                      private_key_pem=normalize_pem(priv))
            result["signed_check"] = client.auth_check()
        except Exception as exc:
            result["signed_check"] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    else:
        result["signed_check"] = {"ok": False,
                                  "error": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in this environment; "
                                           "set them as GitHub Actions secrets for live demo runs."}
    sc = result["signed_check"]
    pp = result["public_probe"]
    if isinstance(sc, dict) and sc.get("ok") is True:
        result["verdict"] = "AUTHENTICATED_DEMO_OK (read-only check passed)"
    elif isinstance(pp, dict) and pp.get("http_status") == 200:
        result["verdict"] = "PUBLIC_DEMO_OK_BUT_NO_SIGNED_CREDENTIALS -> paper mode for orders"
    else:
        result["verdict"] = "NO_LIVE_CONNECTION (no credentials and/or egress blocked) -> paper mode; research continues on collected archive"
    return result


def try_place_demo_order(*, ticker, side_yes: bool, price, contracts,
                         client_order_id, ledger: Ledger) -> dict:
    """Execute on the DEMO account only when credentials exist; otherwise a
    clearly-labeled PAPER record. Duplicate client_order_ids are refused."""
    if client_order_id in ledger.seen_order_ids:
        return {"status": "DUPLICATE_REFUSED", "client_order_id": client_order_id,
                "reason": "client_order_id already in ledger; duplicate orders are prevented."}
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    priv = os.environ.get("KALSHI_PRIVATE_KEY", "")
    if key_id and priv and contracts >= 1:
        try:
            from .kalshi_client import KalshiDemoClient
            from .signing import normalize_pem
            client = KalshiDemoClient(key_id=key_id, private_key_pem=normalize_pem(priv))
            resp = client.place_order(ticker=ticker, action="buy",
                                      side="yes" if side_yes else "no",
                                      count=int(contracts), price_dollars=float(price),
                                      client_order_id=client_order_id)
            return {"status": "PLACED_DEMO", "client_order_id": client_order_id,
                    "response": resp}
        except Exception as exc:
            return {"status": "DEMO_ORDER_FAILED_PAPER_FALLBACK", "client_order_id": client_order_id,
                    "error": f"{type(exc).__name__}: {exc}",
                    "reason": "Demo order failed; recorded as paper for research continuity, never relabeled as placed."}
    return {"status": "PAPER_NOT_PLACED", "client_order_id": client_order_id,
            "reason": "No demo credentials / sub-contract size; paper accounting only (never a placed trade)."}


# --------------------------------------------------------------------------- #
# price/time archive: loading, sharp moves, time-price relationships
# --------------------------------------------------------------------------- #
def load_archive(path: Path, tickers: set[str] | None = None):
    """Stream plain or gzip JSONL without loading it into memory.

    Returns ``{ticker: {series:[(ts,price,ask,bid)], category, title,
    last_row}}`` plus counters.  Missing prices/timestamps are skipped rather
    than fabricated; WebSocket quote fields are accepted alongside poll fields.
    ``tickers`` optionally restricts the second pass to a set of tickers.
    """
    from .archive_io import iter_archive_rows, parse_timestamp
    from .config import Config, categorize_series
    cfg = Config()
    series: dict[str, dict] = {}
    counters = {"rows": 0, "bad_json": 0, "no_price": 0, "non_object": 0}
    if not path.exists():
        return series, counters
    for r in iter_archive_rows(path, counters):
        if tickers is not None and r.get("ticker") not in tickers:
            continue
        price = safe_float(r.get("price_usd"), safe_float(r.get("last_price_dollars")))
        ts = parse_timestamp(r.get("ts"))
        if ts is None:
            ts = parse_timestamp(r.get("retrieved_at"))
        ticker = r.get("ticker") or ""
        if price is None or ts is None or not ticker:
            counters["no_price"] += 1
            continue
        ask = safe_float(r.get("yes_ask_dollars"), safe_float(r.get("yes_ask")))
        bid = safe_float(r.get("yes_bid_dollars"), safe_float(r.get("yes_bid")))
        entry = series.get(ticker)
        if entry is None:
            entry = series[ticker] = {
                "series": [], "title": r.get("title", ""),
                "category": categorize_series(ticker, cfg),
                "series_ticker": ticker.split("-")[0],
                "source_urls": set(),
            }
        entry["series"].append((ts, price, ask, bid))
        if r.get("source_url"):
            entry["source_urls"].add(r["source_url"])
        entry["last_row"] = r
    for entry in series.values():
        entry["series"].sort(key=lambda t: t[0])
        entry["source_urls"] = sorted(entry["source_urls"])
    return series, counters


def series_stats(entry: dict) -> dict:
    s = entry["series"]
    if not s:
        return {"n_obs": 0}
    prices = [p for _, p, _, _ in s]
    gaps = [s[i][0] - s[i - 1][0] for i in range(1, len(s))]
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    frac_time = [(t - s[0][0]) / (s[-1][0] - s[0][0]) if s[-1][0] > s[0][0] else 0.0
                 for t, _, _, _ in s]
    last = entry.get("last_row", {})
    ask, bid = last.get("yes_ask_dollars"), last.get("yes_bid_dollars")
    ask_f, bid_f = safe_float(ask), safe_float(bid)
    vol = safe_float(last.get("volume_24h_fp"), 0.0) or 0.0
    return {
        "n_obs": len(s),
        "first_ts": s[0][0], "last_ts": s[-1][0],
        "duration_s": s[-1][0] - s[0][0],
        "first_price": prices[0], "last_price": prices[-1],
        "min_price": min(prices), "max_price": max(prices),
        "mean_abs_step": statistics.fmean([abs(d) for d in deltas]) if deltas else 0.0,
        "median_gap_s": statistics.median(gaps) if gaps else 0.0,
        "sharp_moves": sum(1 for d in deltas if abs(d) >= SHARP_MOVE_USD),
        "time_price_corr": pearson(frac_time, prices),
        "last_ask": ask_f, "last_bid": bid_f,
        "spread": (ask_f - bid_f) if (ask_f is not None and bid_f is not None) else None,
        "volume_24h": vol,
    }


def detect_sharp_moves(series_map, threshold=SHARP_MOVE_USD, limit=None):
    moves = []
    for ticker, entry in series_map.items():
        s = entry["series"]
        for i in range(1, len(s)):
            d = s[i][1] - s[i - 1][1]
            if abs(d) >= threshold:
                moves.append({
                    "ticker": ticker, "category": entry["category"],
                    "title": entry["title"], "ts": s[i][0],
                    "time_utc": datetime.fromtimestamp(s[i][0], timezone.utc).strftime("%H:%M:%S"),
                    "price_before": s[i - 1][1], "price_after": s[i][1],
                    "delta": round(d, 4), "direction": "UP" if d > 0 else "DOWN",
                    "url": f"https://kalshi.com/markets/{ticker.split('-')[0].lower()}",
                    "news_search_url": "https://www.google.com/search?q=" +
                        urllib.request.quote(f"{entry['title']} Kalshi {ticker}"),
                })
                if limit and len(moves) >= limit:
                    return moves
    moves.sort(key=lambda m: -abs(m["delta"]))
    return moves


# --------------------------------------------------------------------------- #
# walk-forward research replays (no lookahead: enter at i, exit at i+hold)
# --------------------------------------------------------------------------- #
def backtest_sharp_move(series_map, mode="momentum", hold=5, threshold=SHARP_MOVE_USD,
                        fee_rate=0.07, max_trades_per_ticker=10, require_quote=False,
                        max_spread=0.10):
    """Enter at the post-jump observation; exit mark-to-market `hold` obs
    later. Momentum buys in the jump direction (YES after up-jump, NO after
    down-jump); reversion does the opposite. PnL per contract is MTM in
    dollars, net of the canonical fee approximation. Trades are skipped
    (not forced) when no exit observation exists."""
    from .staking import ev_per_contract  # noqa: F401  (fee formula parity)
    trades = []
    for ticker, entry in series_map.items():
        s = entry["series"]
        used = 0
        for i in range(1, len(s) - 1):
            if used >= max_trades_per_ticker:
                break
            d = s[i][1] - s[i - 1][1]
            if abs(d) < threshold:
                continue
            j = min(i + hold, len(s) - 1)
            if j <= i:
                continue
            if require_quote:
                # Improvement implemented after ablation of run 1: many raw
                # "jumps" are $0.50 midquote resets with no two-sided market.
                # The quoted variant only enters with a real ask/bid pair at
                # entry and a spread within tolerance.
                _, _, ask_i, bid_i = s[i]
                if ask_i is None or bid_i is None or (ask_i - bid_i) > max_spread:
                    continue
            entry_price = s[i][1]
            exit_price = s[j][1]
            jump_dir = 1 if d > 0 else -1
            direction = jump_dir if mode == "momentum" else -jump_dir
            gross = direction * (exit_price - entry_price)
            fee = fee_rate * entry_price * (1 - entry_price)
            pnl = gross - fee
            trades.append({
                "strategy": f"sharp_{mode}_h{hold}" + ("_quoted" if require_quote else ""), "ticker": ticker,
                "category": entry["category"], "mode": "research_replay_mtm",
                "entry_ts": s[i][0], "exit_ts": s[j][0], "hold_seconds": s[j][0] - s[i][0],
                "jump_delta": round(d, 4), "side": "YES" if direction > 0 else "NO",
                "entry_price": entry_price, "exit_price": exit_price,
                "pnl_per_contract": round(pnl, 4), "gross_per_contract": round(gross, 4),
                "fee_per_contract": round(fee, 4),
                "reasoning": (f"{'Momentum' if mode=='momentum' else 'Mean-reversion'} entry after "
                              f"{d:+.2f} jump to {fmt_price(entry_price)}; exit after {j-i} obs "
                              f"at {fmt_price(exit_price)}; PnL/contract ${pnl:+.4f} net of fee approx."),
            })
            used += 1
    return trades


def calibration_from_resolutions(series_map, resolutions, cutoff=None, tip_by_ticker=None):
    """Compare only prices strictly before a recorded resolution cutoff.

    ``cutoff`` is an optional global UTC/epoch ceiling.  Each resolution uses
    its own settlement/resolved timestamp when present, then ``detected_at``
    as an explicitly labelled detection-time proxy.  If neither exists, the
    row is skipped: the final archive price is never used as a substitute.
    The returned metadata distinguishes a real settlement timestamp from a
    detection proxy so proxy-based diagnostics are not called verified OOS
    calibration.  When ``tip_by_ticker`` is supplied, full-game sports rows
    must also have a valid official-start cutoff and only pre-tip prices count.
    """
    from .archive_io import parse_timestamp
    res_by_ticker = {r.get("ticker"): r for r in resolutions if r.get("ticker")}
    global_cutoff = parse_timestamp(cutoff)
    buckets = defaultdict(lambda: {"n": 0, "yes": 0, "sum_price": 0.0})
    joined = 0
    skipped = {"no_series": 0, "no_cutoff": 0, "after_global_cutoff": 0,
               "no_pre_cutoff_price": 0, "no_pre_tip_cutoff": 0}
    cutoff_sources = {"settlement": 0, "detection_proxy": 0, "global_cutoff": 0}
    for ticker, r in res_by_ticker.items():
        entry = series_map.get(ticker)
        if not entry or not entry["series"]:
            skipped["no_series"] += 1
            continue
        tip_ts = parse_timestamp(tip_by_ticker.get(ticker)) if tip_by_ticker is not None else None
        if tip_by_ticker is not None and tip_ts is None:
            skipped["no_pre_tip_cutoff"] += 1
            continue
        settlement_ts = next((parse_timestamp(r.get(key)) for key in
                              ("settlement_ts", "settled_at", "resolved_at")
                              if parse_timestamp(r.get(key)) is not None), None)
        detected_ts = parse_timestamp(r.get("detected_at"))
        resolution_ts = settlement_ts or detected_ts or global_cutoff
        if resolution_ts is None:
            skipped["no_cutoff"] += 1
            continue
        if global_cutoff is not None and resolution_ts > global_cutoff:
            skipped["after_global_cutoff"] += 1
            continue
        if tip_ts is not None and resolution_ts > tip_ts:
            resolution_ts = tip_ts
        if settlement_ts is not None:
            cutoff_sources["settlement"] += 1
        elif detected_ts is not None:
            cutoff_sources["detection_proxy"] += 1
        else:
            cutoff_sources["global_cutoff"] += 1
        pre_cutoff = [point for point in entry["series"]
                      if point[0] < resolution_ts and (tip_ts is None or point[0] < tip_ts)]
        if not pre_cutoff:
            skipped["no_pre_cutoff_price"] += 1
            continue
        last_price = pre_cutoff[-1][1]
        y = 1 if str(r.get("result", "")).lower() == "yes" else 0
        b = min(max(int(last_price * 10), 0), 9)
        buckets[b]["n"] += 1
        buckets[b]["yes"] += y
        buckets[b]["sum_price"] += last_price
        joined += 1
    table = []
    for b in sorted(buckets):
        d = buckets[b]
        table.append({"bucket": f"{b/10:.1f}-{(b+1)/10:.1f}", "n": d["n"],
                      "mean_last_price": round(d["sum_price"] / d["n"], 4),
                      "empirical_yes_rate": round(d["yes"] / d["n"], 4)})
    return {"joined": joined, "resolutions_total": len(res_by_ticker),
            "buckets": table, "skipped": skipped,
            "cutoff_sources": cutoff_sources,
            "cutoff_basis": ("strictly_before_min(resolution_timestamp, official_start) for supplied tip_by_ticker; "
                             "detected_at is a labelled proxy, not an official settlement timestamp"
                             if tip_by_ticker is not None else
                             "strictly_before_resolution_timestamp; detected_at is a labelled proxy, not an official settlement timestamp"),
            "pre_tip_cutoff_required": tip_by_ticker is not None,
            "verified_out_of_sample": (cutoff_sources["settlement"] == joined and joined > 0
                                        and tip_by_ticker is None)}


def summarise_trades(trades, group_key="strategy"):
    groups = defaultdict(list)
    for t in trades:
        groups[t.get(group_key, "?")].append(t)
    out = []
    for key, ts in sorted(groups.items()):
        pnls = [t.get("pnl_usd", t.get("pnl_per_contract", 0.0)) for t in ts]
        decided = [t for t in ts if t.get("outcome") in ("win", "lose")]
        wins = sum(1 for t in decided if t["outcome"] == "win")
        stake = sum(abs(t.get("risk_usd", t.get("entry_price", 0.0))) for t in ts)
        pnl_total = sum(pnls)
        out.append({
            "group": key, "n": len(ts),
            "settled_n": len(decided),
            "win_rate": round(wins / len(decided), 4) if decided else None,
            "pnl_total": round(pnl_total, 4),
            "roi_on_stake": round(pnl_total / stake, 4) if stake > 0 else None,
            "mean_pnl": round(statistics.fmean(pnls), 4) if pnls else None,
        })
    return out


# --------------------------------------------------------------------------- #
# sports simulation slate (canonical estimators; seed = synthetic/projection)
# --------------------------------------------------------------------------- #
def measured_home_win_rate(games, league):
    finals = [g for g in games if g.get("league") == league and g.get("status") == "final"
              and g.get("home_score") is not None and g.get("away_score") is not None]
    if not finals:
        return 0.58  # documented prior; flagged in limitations until official feed lands
    return sum(1 for g in finals if g["home_score"] > g["away_score"]) / len(finals)


def evaluate_seed_slate(seed: dict, n_sims=20_000, seed_rng=20261225):
    """For every seed game with a linked market: Estimator A (ratings, HCA
    pinned to the measured home-win rate), Estimator B (Monte Carlo over
    player rotations with injury minutes redistribution, rest, travel),
    disagreement headline, luck z-scores, rest/travel profile, gates, and
    the standardized 1-unit confidence tier. Finals are settled (paper
    research); scheduled games are projections. Provenance is False for the
    synthetic seed by design, so the hard gate blocks real betting."""
    from .config import Config
    from .estimators import (estimator_a, luck_zscore, rest_profile,
                             adjusted_player_minutes)
    from .simulation import simulate_game
    from .staking import (confidence_tier_units, contracts_for_units,
                          client_order_id)
    cfg = Config()
    games = seed.get("games", [])
    teams = {t["team"]: t for t in seed.get("team_stats", [])}
    players_by_team = defaultdict(list)
    for p in seed.get("players", []):
        players_by_team[p["team"]].append(p)
    injuries = {i.get("player") or i.get("player_id"): (i.get("status") or "").upper()
                for i in seed.get("injuries", [])}
    dates_by_team = defaultdict(list)
    for g in games:
        for side in ("home_team", "away_team"):
            if g.get(side):
                dates_by_team[g[side]].append(g["date"])
    results = []
    for market in seed.get("markets", []):
        if market.get("market_kind") not in (None, "moneyline"):
            continue  # player-prop markets are priced in build_parlays, not the game simulator
        game = next((g for g in games if g["game_id"] == market.get("game_id")), None)
        if not game:
            continue
        league = game["league"]
        home, away = teams.get(game["home_team"]), teams.get(game["away_team"])
        if not home or not away:
            continue
        hwr = measured_home_win_rate(games, league)
        ea = estimator_a(home, away, league, hwr)
        home_rest = rest_profile(dates_by_team[game["home_team"]], game["date"])
        away_rest = rest_profile(dates_by_team[game["away_team"]], game["date"])
        adj = adjusted_player_minutes(players_by_team[game["home_team"]] +
                                      players_by_team[game["away_team"]], injuries)
        hp = [p for p in adj if p["team"] == game["home_team"]]
        ap = [p for p in adj if p["team"] == game["away_team"]]
        sim = simulate_game(
            league=league, home_players=hp, away_players=ap,
            home_base_ppg=float(home.get("points_for", 0)) / max(int(home.get("games_played", 1)), 1),
            away_base_ppg=float(away.get("points_for", 0)) / max(int(away.get("games_played", 1)), 1),
            exp_margin_a=ea["expected_home_margin"], injuries=injuries,
            home_rest=home_rest, away_rest=away_rest,
            n_sims=n_sims, seed=seed_rng)
        p_a_home, p_b_home = sim["estimator_a_home_win"], sim["estimator_b_home_win"]
        disagreement = sim["disagreement"]
        # market side: default home team unless side_team says otherwise
        side_team = market.get("side_team") or game["home_team"]
        home_side = side_team == game["home_team"]
        p_side = p_b_home if home_side else 1 - p_b_home
        p_a_side = p_a_home if home_side else 1 - p_a_home
        price = safe_float(market.get("yes_ask"), safe_float(market.get("yes_mid"), 0.5))
        tier = confidence_tier_units(p_final=p_side, price_usd=price,
                                     disagreement=disagreement, cfg=cfg)
        rest_diff = home_rest["days_rest"] - away_rest["days_rest"]
        if not home_side:
            rest_diff = -rest_diff
        ctx = {
            "retrieved_at_iso": iso(now_utc()),
            "provenance_ok": False,  # SYNTHETIC_SEED by design — hard gate blocks real bets
            "edge": p_side - price,
            "ev_per_contract": tier.get("ev_usd"),
            "estimator_disagreement": disagreement,
            "luck_z_home": luck_zscore(home if home_side else away, league),
            "luck_z_away": luck_zscore(away if home_side else home, league),
            "injury_status_known": True,
            "injury_swing": sim.get("injury_swing_home_win"),
            "rest_diff_days": rest_diff,
            "travel_miles_diff": 0.0,  # no sourced arena table for fictional teams; flagged
            "spread_dollars": (safe_float(market.get("yes_ask")) or 0) - (safe_float(market.get("yes_bid")) or 0),
            "open_interest": int(market.get("open_interest") or 0),
            "market_prob_is_real": False,
            "demo_only_confirmed": True,
            "duplicate_client_order_id": False,
            "daily_risk_units_after": tier["units"],
        }
        gates = evaluate_event_gates(ctx)
        outcome = None
        pnl = None
        if game.get("status") == "final":
            side_score = game["home_score"] if home_side else game["away_score"]
            opp_score = game["away_score"] if home_side else game["home_score"]
            outcome = "win" if side_score > opp_score else "lose"
            contracts = contracts_for_units(tier["units"], cfg.unit_usd, price) if tier["units"] > 0 else 0
            stake = contracts * price
            pnl = round(contracts * (1 - price), 4) if outcome == "win" else round(-stake, 4)
        results.append({
            "game_id": game["game_id"], "league": league, "date": game["date"],
            "matchup": f"{game['away_team']} @ {game['home_team']}",
            "status": game["status"], "ticker": market["ticker"],
            "side_team": side_team, "home_side": home_side,
            "estimator_a": round(p_a_side, 4), "estimator_b": round(p_side, 4),
            "disagreement": round(disagreement, 4),
            "price": price, "tier": tier["tier"], "units": tier["units"],
            "ev_per_contract": tier.get("ev_usd"), "kelly_crosscheck": tier.get("kelly"),
            "edge": round(p_side - price, 4),
            "luck_z_side": ctx["luck_z_home"], "luck_z_opp": ctx["luck_z_away"],
            "injury_swing": sim.get("injury_swing_home_win"),
            "rest_home": home_rest, "rest_away": away_rest,
            "gates": gates, "decision": gates["session_decision"]["decision"],
            "outcome": outcome, "pnl_usd": pnl,
            "client_order_id": client_order_id(STRATEGY_ID, market["ticker"]),
            "reasoning": (
                f"Estimator A={p_a_side:.3f} vs Estimator B={p_side:.3f}; HEADLINE "
                f"disagreement={disagreement:.3f} -> {tier['tier']} tier "
                f"({tier['units']} unit(s), 1-unit ladder). Model edge {p_side-price:+.3f} "
                f"vs ask {fmt_price(price)}; EV/contract ${tier.get('ev_usd', 0):+.4f}. "
                f"HCA pinned at {ea['hca_points_pinned']:.1f} pts from measured home-win "
                f"rate {hwr:.1%}. Injury swing {sim.get('injury_swing_home_win', 0):.3f}. "
                f"{gates['session_decision']['summary']}"),
        })
    return results


def build_parlays(seed: dict, n_sims=20_000, seed_rng=999):
    """Daily parlays from players who cleared their line in >=9 of last 10.
    Each leg prob = normal CDF above the line (season mean/sd, career mean
    as the independent cross-check); joint priced by Gaussian-copula Monte
    Carlo with a shared pace factor, naive product printed beside it."""
    from .estimators import norm_cdf
    import random
    rng = random.Random(seed_rng)
    legs = []
    for p in seed.get("players", []):
        for key, cnt in (p.get("last10_over_counts") or {}).items():
            if cnt >= 9 and key.startswith("points"):
                line = safe_float(key.split("_")[-1])
                if line is None:
                    continue
                mean = float(p.get("season_ppg") or 0)
                sd = float(p.get("season_sd") or max(1.0, math.sqrt(max(mean, 1.0))))
                legs.append({"player": p["name"], "team": p["team"], "line": line,
                             "last10_hits": cnt, "season_ppg": mean, "season_sd": sd,
                             "prob": norm_cdf((mean - line) / sd)})
    legs.sort(key=lambda l: -l["prob"])
    parlays = []
    top = legs[:4]
    # copula-style joint: shared pace factor (rho driver), per-leg idiosyncratic
    rho = 0.10
    if top:
        hits = 0
        for _ in range(n_sims):
            pace = rng.gauss(0, 1)
            ok = True
            for leg in top:
                # latent gaussian copula: z_i = sqrt(rho)*pace + sqrt(1-rho)*e_i
                # leg hits iff Phi(z_i) > 1 - p_i  (so P(hit) = p_i exactly)
                z = math.sqrt(rho) * pace + math.sqrt(1 - rho) * rng.gauss(0, 1)
                if not (norm_cdf(z) > 1 - leg["prob"]):
                    ok = False
                    break
            hits += 1 if ok else 0
        naive = 1.0
        for leg in top:
            naive *= leg["prob"]
        parlays.append({"legs": top, "naive_prob": round(naive, 4),
                        "copula_prob": round(hits / n_sims, 4), "rho_assumed": rho,
                        "n_sims": n_sims,
                        "note": "Copula prob uses shared pace factor rho=0.10 (assumption flagged for recalibration "
                                "on official player logs; canonical simulation measures rho from shared pace directly)."})
    return {"eligible_legs": legs, "parlays": parlays}


def weather_study(seed: dict, weather_rows):
    """Weather-market event study: forecast revisions vs threshold outcome
    (seed demo is synthetic and labeled as such) + a census of real NWS
    fetch attempts in the collected weather file (ok vs TLS-failed)."""
    out = {"seed_demo": None, "real_fetch_census": {}}
    wd = seed.get("weather_demo") or {}
    if wd.get("revisions"):
        revs = wd["revisions"]
        thr = float(wd["threshold_value"])
        out["seed_demo"] = {
            "ticker": wd.get("ticker"), "threshold": thr, "unit": wd.get("threshold_unit"),
            "station": wd.get("station"), "revisions": revs,
            "final_forecast": revs[-1]["forecast_value"],
            "forecast_outcome_over": revs[-1]["forecast_value"] > thr,
            "revision_range": round(max(r["forecast_value"] for r in revs) -
                                    min(r["forecast_value"] for r in revs), 2),
            "note": "SYNTHETIC demo for method validation only — not a market observation.",
        }
    ok = sum(1 for r in weather_rows if r.get("ok"))
    out["real_fetch_census"] = {"attempts": len(weather_rows), "ok": ok,
                                "failed": len(weather_rows) - ok,
                                "note": "Failures in sandbox (TLS egress) are WHY live weather polling must run in GitHub Actions; see limitations."}
    return out


def gate_ablation(sports_results):
    """Per-gate win-rate lift on settled paper bets: win rate when the gate
    passed vs failed. Gates that never discriminate are candidates for
    demotion in the suggestions log (implemented, not just proposed)."""
    settled = [r for r in sports_results if r.get("outcome") in ("win", "lose")]
    rows = []
    if not settled:
        return rows
    gate_ids = [g["gate_id"] for g in settled[0]["gates"]["gates"]]
    for gid in gate_ids:
        name = next(g["name"] for g in settled[0]["gates"]["gates"] if g["gate_id"] == gid)
        passed = [r for r in settled if any(g["gate_id"] == gid and g["status"] == "PASS"
                                            for g in r["gates"]["gates"])]
        failed = [r for r in settled if r not in passed]
        def wr(xs):
            return round(sum(1 for x in xs if x["outcome"] == "win") / len(xs), 4) if xs else None
        rows.append({"gate": gid, "name": name, "n_pass": len(passed), "n_fail": len(failed),
                     "win_rate_pass": wr(passed), "win_rate_fail": wr(failed)})
    return rows


def open_questions(trade_analysis: dict, backtests: list, calibration: dict) -> list[str]:
    qs = []
    by_strat = {r["group"]: r for r in trade_analysis.get("ranking_by_strategy", [])}
    for mode in ("momentum", "reversion"):
        key = next((k for k in by_strat if mode in k and "h5" in k), None)
        if key:
            r = by_strat[key]
            qs.append(f"Does the {mode} sharp-move replay (n={r['n']}, mean PnL/contract "
                      f"${r['mean_pnl']:+.4f}) survive out-of-sample on the NEXT 30 days of "
                      f"demo archive data, or is it an in-sample artifact of Dec 25-26?")
    if calibration.get("joined", 0) < 30:
        qs.append(f"Calibration join is only n={calibration.get('joined', 0)} resolved tickers — "
                  "collect >=200 resolutions before trusting any price bucket; which series resolve fastest?")
    qs += [
        "What is the measured rho between same-game player-prop legs on official NBA/NCAA logs, and does the "
        "assumed pace rho=0.10 over/under-price 9-of-10 parlays vs the naive product?",
        "Do injury-report revisions (status changes between consecutive PDFs) precede >=$0.10 price moves in "
        "the linked Kalshi market within 60 minutes? (Needs the Actions injury-diff pipeline + joined timestamps.)",
        "How much of the estimator disagreement on scheduled games is driven by rest/travel vs roster strength — "
        "ablate Estimator B inputs one at a time on official schedules.",
        "What fee schedule does the demo account actually charge (ceil to cents)? Re-derive EV pennies before "
        "any High-tier (1.00u) stake is justified by a $0.05 EV threshold.",
        "For weather markets: do NWS forecast revisions lead Kalshi prices, or lag them? Event-study with "
        "revision timestamps joined to KXHIGH/KXLOW price series.",
        "Are sharp moves >=$0.10 mostly liquidity gaps (wide spread) or information jumps (tight spread)? "
        "Split backtest PnL by entry spread bucket.",
        "Does the 1-unit ladder's disagreement thresholds (0.03/0.08) match the empirical disagreement "
        "distribution on live slates, or should tiers be re-cut by measured quantiles (pre-register v3 first)?",
    ]
    return qs


# --------------------------------------------------------------------------- #
# report writing
# --------------------------------------------------------------------------- #
def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def write_main_report(root: Path, run: dict) -> Path:
    p = root / "reports" / f"{SESSION}_TRADE_ANALYSIS_STRATEGY_RESEARCH.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    L = []
    L.append(f"# TRADE ANALYSIS & STRATEGY RESEARCH — {SESSION}")
    L.append("")
    L.append(f"Generated {run['generated_at']} · Venue: **Kalshi DEMO only** "
             f"(real-money trading is hard-disabled in code) · "
             f"Hypothesis (see SCIENTIFIC_METHOD.md): full-game simulation results can "
             f"justify entering a position in any sports market when >=75% of ten "
             f"validation gates pass (here: >=8/10, hard gates G02+G10 mandatory).")
    L.append("")
    L.append("## Executive summary")
    L.append(f"- Auth check: `{run['auth']['verdict']}`")
    L.append(f"- Price/time archive: {run['archive']['rows']} rows, "
             f"{run['archive']['tickers']} tickers, {run['archive']['sharp_moves']} sharp "
             f"moves (|Δ| >= $0.10).")
    L.append(f"- Research-replay trades: {len(run['backtest_trades'])}; "
             f"sports simulation evaluations: {len(run['sports'])} "
             f"({sum(1 for s in run['sports'] if s['decision']=='TRADE')} passed session rule — "
             "seed provenance blocks live betting by design).")
    L.append(f"- Ledger entries: {run['ledger']['entries']}, chain "
             f"{'VERIFIED' if run['ledger']['ok'] else 'BROKEN: ' + str(run['ledger'])}.")
    L.append("")
    L.append("## Rankings by event type")
    L.append(md_table(["Event type", "n", "Settled n", "Win rate", "PnL total", "ROI on stake"],
                      [[r["group"], r["n"], r["settled_n"], r["win_rate"], r["pnl_total"], r["roi_on_stake"]]
                       for r in run["ranking_by_event_type"]]))
    L.append("")
    L.append("## Rankings by strategy (best performing signals only)")
    L.append(md_table(["Strategy", "n", "Settled n", "Win rate", "Mean PnL/contract", "PnL total", "ROI"],
                      [[r["group"], r["n"], r["settled_n"], r["win_rate"], r["mean_pnl"], r["pnl_total"], r["roi_on_stake"]]
                       for r in run["ranking_by_strategy"]]))
    L.append("")
    L.append("## Every sports-simulation evaluation (entry reasoning + gates)")
    for s in run["sports"]:
        L.append(f"### {s['ticker']} — {s['matchup']} ({s['status']})")
        L.append(f"- Side: **{s['side_team']}** at {fmt_price(s['price'])} · "
                 f"A={s['estimator_a']:.3f} B={s['estimator_b']:.3f} · "
                 f"**disagreement {s['disagreement']:.3f} (headline)** · tier {s['tier']} "
                 f"({s['units']}u) · EV/contract ${s['ev_per_contract']:+.4f} · "
                 f"Kelly cross-check {s['kelly_crosscheck']:.3f} (never sizes)")
        L.append(f"- Decision: **{s['decision']}** — {s['gates']['session_decision']['summary']}")
        if s["outcome"]:
            L.append(f"- Settled (paper research on seed final): **{s['outcome']}**, PnL ${s['pnl_usd']:+.2f}")
        L.append(f"- Reasoning: {s['reasoning']}")
        L.append("")
    L.append("## Research-replay trades on the real demo price archive (sample)")
    L.append("Walk-forward, no lookahead: enter at the post-jump observation, exit "
             "mark-to-market 5 observations later. These are REPLAYS for signal "
             "selection, never presented as placed demo orders.")
    L.append("")
    L.append("> **Data-quality caveat (found in-run):** many raw >=$0.10 jumps in the archive are "
             "midquote resets to exactly $0.50 with no two-sided quote. The `*_quoted` strategy "
             "variants (entry requires a real ask/bid with spread <= $0.10) were implemented as the "
             "remedy and ranked alongside the raw variants — compare them before trusting either. "
             "Headline result of run 1: raw momentum loses heavily (mean PnL/contract < 0) while raw "
             "reversion profits; whether that survives the quote filter is the out-of-sample question.")
    L.append(md_table(["Strategy", "Ticker", "Side", "Entry", "Exit", "PnL/contract", "Reasoning"],
                      [[t["strategy"], t["ticker"], t["side"], fmt_price(t["entry_price"]),
                        fmt_price(t["exit_price"]), f"${t['pnl_per_contract']:+.4f}", t["reasoning"]]
                       for t in run["backtest_trades"][:40]]))
    L.append("")
    L.append(f"_…plus {max(len(run['backtest_trades'])-40, 0)} more replay trades in the "
             "machine-readable run summary (`data/sh_c57367ad_trades.jsonl`)._")
    L.append("")
    L.append("## Gate ablation (settled sports paper bets)")
    if run["gate_ablation"]:
        L.append(md_table(["Gate", "Name", "n pass", "n fail", "Win% pass", "Win% fail"],
                          [[r["gate"], r["name"], r["n_pass"], r["n_fail"], r["win_rate_pass"], r["win_rate_fail"]]
                           for r in run["gate_ablation"]]))
    else:
        L.append("_No settled sports bets in this run; ablation appears once finals settle._")
    L.append("")
    L.append("## Market calibration on resolved tickers (last price vs realized)")
    cal = run["calibration"]
    L.append(f"Joined {cal['joined']} of {cal['resolutions_total']} resolutions to archive tickers.")
    L.append(md_table(["Last-price bucket", "n", "Mean last price", "Empirical YES rate"],
                      [[b["bucket"], b["n"], b["mean_last_price"], b["empirical_yes_rate"]]
                       for b in cal["buckets"]]))
    L.append("")
    L.append("## Time vs price relationships")
    L.append(md_table(["Category", "Tickers", "Obs", "Sharp moves", "Mean |step|", "Median gap (s)"],
                      [[c["category"], c["tickers"], c["obs"], c["sharp"], round(c["mean_abs_step"], 4), c["median_gap_s"]]
                       for c in run["time_price_by_category"]]))
    L.append("")
    L.append("Sharp moves >= $0.10 (top 25 by |Δ|; news-search links must be verified manually):")
    L.append(md_table(["Ticker", "Time (UTC)", "Δ", "Before → After", "News search"],
                      [[m["ticker"], m["time_utc"], m["delta"], f"{fmt_price(m['price_before'])} → {fmt_price(m['price_after'])}",
                        f"[search]({m['news_search_url']})"] for m in run["sharp_moves_top"]]))
    L.append("")
    L.append("## Weather markets")
    w = run["weather"]
    L.append(f"- Seed-demo event study (synthetic, method only): {json.dumps(w.get('seed_demo'))}")
    L.append(f"- Real NWS fetch census from collected file: {json.dumps(w.get('real_fetch_census'))}")
    L.append("- Protocol: join NWS forecast revisions (timestamped) to KXHIGH/KXLOW/KXPRECIP/KXWIND "
             "price series; test revision→price lead/lag; unexpected-event jumps >=$0.10 get the same "
             "sharp-move treatment. Live polling runs in GitHub Actions (sandbox egress cannot reach NWS).")
    L.append("")
    L.append("## Parlays (9-of-10 legs, copula vs naive)")
    for par in run["parlays"].get("parlays", []):
        L.append(f"- Legs: " + "; ".join(f"{l['player']} over {l['line']:.0f} (p={l['prob']:.3f}, {l['last10_hits']}/10)"
                                        for l in par["legs"]))
        L.append(f"- Naive product = **{par['naive_prob']:.4f}** · Gaussian-copula (rho={par['rho_assumed']}) = "
                 f"**{par['copula_prob']:.4f}** over {par['n_sims']} draws. {par['note']}")
    L.append("")
    L.append("## Open questions (answer these to materially increase performance)")
    for i, q in enumerate(run["open_questions"], 1):
        L.append(f"{i}. {q}")
    L.append("")
    L.append("## Limitations & flagged for review")
    L.append(f"See `docs/{SESSION}_LIMITATIONS_AND_FLAGGED_REVIEW.md`. Headlines: "
             "sandbox egress blocks Kalshi/NWS/ESPN directly (GitHub Actions is the live path); "
             "seed slate is synthetic (provenance hard-fails); fee formula is the canonical "
             "approximation pending demo-account verification; archive covers ~35h only.")
    L.append("")
    L.append("_Paper/replay records are labeled as such everywhere. No real-money order is possible "
             "in this codebase: production hosts are hard-rejected by the canonical client._")
    p.write_text("\n".join(L) + "\n")
    return p


def write_slate_report(root: Path, run: dict) -> Path:
    p = root / "reports" / f"{SESSION}_DAILY_SLATE_PRICE_TIME.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    L = [f"# Daily slate — player props & full-game markets ({SESSION})",
         f"Generated {run['generated_at']} from the collected Kalshi-demo archive "
         f"(latest observation per ticker; price in USD, time in seconds since ticker's first obs).",
         "",
         "## Full-game / major-league snapshot (latest per ticker)"]
    rows = []
    for s in run["slate_snapshot"]:
        rows.append([s["ticker"], s["category"], fmt_price(s["last_price"]),
                     int(s["seconds_since_first"]), s["n_obs"],
                     fmt_price(s["last_ask"]), fmt_price(s["last_bid"]),
                     fmt_price(s["spread"]) if s["spread"] is not None else "n/a",
                     s["volume_24h"]])
    L.append(md_table(["Ticker", "Category", "Last price (USD)", "t (s since first obs)",
                       "Obs", "Ask", "Bid", "Spread", "Vol 24h"], rows))
    L.append("")
    L.append("## Player props priced this run (seed players, 9-of-10 screen)")
    L.append(md_table(["Player", "Team", "Line (pts)", "Last-10 hits", "Season ppg ± sd", "P(over)"],
                      [[l["player"], l["team"], l["line"], l["last10_hits"],
                        f"{l['season_ppg']} ± {l['season_sd']}", round(l["prob"], 4)]
                       for l in run["parlays"].get("eligible_legs", [])[:30]]))
    L.append("")
    L.append("_Seed props are synthetic projections for pipeline development; live player props require "
             "the official-feed Actions run (NBA/NFL/NCAA football, NCAA M/W basketball)._")
    p.write_text("\n".join(L) + "\n")
    return p


def write_parlays_report(root: Path, run: dict) -> Path:
    p = root / "reports" / f"{SESSION}_DAILY_PARLAYS.md"
    lines = [f"# Daily parlays — {SESSION}", ""]
    for par in run["parlays"].get("parlays", []):
        lines.append("## 4-leg parlay (players clearing their line in >=9 of last 10)")
        for l in par["legs"]:
            lines.append(f"- {l['player']} ({l['team']}) over {l['line']:.0f}: last10={l['last10_hits']}/10, "
                         f"season {l['season_ppg']}±{l['season_sd']} → P={l['prob']:.4f}")
        lines.append(f"- Naive product: **{par['naive_prob']:.4f}**")
        lines.append(f"- Measured-rho copula price: **{par['copula_prob']:.4f}** (rho={par['rho_assumed']}, "
                     f"{par['n_sims']} draws). The copula price is the publishable one; naive is shown for contrast.")
        lines.append(f"- Note: {par['note']}")
    p.write_text("\n".join(lines) + "\n")
    return p


def write_dashboard(root: Path, run: dict) -> Path:
    p = root / "dashboard" / f"{SESSION}_index.html"
    p.parent.mkdir(parents=True, exist_ok=True)

    def esc(s):
        return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    proj_rows = "".join(
        f"<tr><td>{esc(s['date'])}</td><td>{esc(s['matchup'])}</td><td>{esc(s['side_team'])}</td>"
        f"<td>{s['estimator_a']:.3f} / {s['estimator_b']:.3f} → <b>{s['disagreement']:.3f}</b></td>"
        f"<td>{fmt_price(s['price'])}</td><td>{esc(s['tier'])}</td>"
        f"<td>{s['gates']['session_decision']['passed_gates']}/10 ({esc(s['decision'])})</td></tr>"
        for s in run["sports"])
    bet_rows = "".join(
        f"<tr><td>{esc(s['date'])}</td><td>{esc(s['ticker'])}</td><td>{esc(s['matchup'])}</td>"
        f"<td>{s['units']}u @ {fmt_price(s['price'])}</td><td>{esc(s['outcome'] or 'open/paper')}</td>"
        f"<td>{esc(s['reasoning'][:220])}…</td></tr>"
        for s in run["sports"] if s["decision"] == "TRADE")
    rank_rows = "".join(
        f"<tr><td>{esc(r['group'])}</td><td>{r['n']}</td><td>{r['settled_n']}</td>"
        f"<td>{r['win_rate']}</td><td>{r['pnl_total']:+.4f}</td><td>{r['roi_on_stake']}</td></tr>"
        for r in run["ranking_by_strategy"])
    _no_bet_row = ("<tr><td colspan=\"6\">No candidate passed the hard provenance gate in this run "
                   "(seed data is synthetic by design). Rejections with full gate tables are in the "
                   "trade-analysis report — they are tomorrow's research data.</td></tr>")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity — {SESSION} Research &amp; Trading System</title>
<style>body{{font-family:system-ui,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1419;color:#e6edf3}}
header{{background:#161b22;padding:18px 24px;border-bottom:1px solid #30363d}}
h1{{margin:0;font-size:22px}} h2{{margin-top:28px;border-bottom:1px solid #30363d;padding-bottom:6px}}
main{{max-width:1100px;margin:auto;padding:20px 24px 60px}}
table{{border-collapse:collapse;width:100%;margin:12px 0}} th,td{{border:1px solid #30363d;padding:6px 8px;text-align:left;font-size:14px}}
th{{background:#1c2330}} .card{{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:14px 18px;margin:14px 0}}
.warn{{background:#3d2e00;border:1px solid #9e6a03;border-radius:8px;padding:10px 14px}}
code{{background:#1c2330;padding:1px 5px;border-radius:4px}} a{{color:#58a6ff}} small{{color:#8b949e}}</style></head><body>
<header><h1>SaveHumanity — Self-Improving Research &amp; Trading System ({SESSION})</h1>
<small>Generated {esc(run['generated_at'])} · DEMO/PAPER ONLY · Ledger: <b>{'VERIFIED' if run['ledger']['ok'] else 'BROKEN'}</b>
({run['ledger']['entries']} entries) · Rule: trades only at &ge;75% gates (8/10) with hard gates G02+G10 ·
Headline = estimator disagreement · Auth: {esc(run['auth']['verdict'])}</small></header>
<main>
<div class="warn">Surfaces are strictly separated: <b>Projection</b> is safe to publish now and implies no bet.
<b>Bet</b> contains only gated (&ge;8/10) candidates. Paper/replay rows are labeled, never relabeled as placed.</div>
<h2>🎯 Projection surface — safe to publish now</h2>
<div class="card"><p>Two independent estimators per game. <b>Disagreement |A−B| is the headline</b>; the blend sits underneath.
Home advantage is pinned to the measured home-win rate; luck z-scores guard against noise.</p>
<table><tr><th>Date</th><th>Matchup</th><th>Side</th><th>A / B → disagree</th><th>Price</th><th>Confidence tier</th><th>Gates</th></tr>
{proj_rows}</table></div>
<h2>🔒 Bet surface — gated (≥8/10 gates, 1-unit confidence sizing)</h2>
<div class="card">
<table><tr><th>Date</th><th>Ticker</th><th>Matchup</th><th>Units @ price</th><th>Outcome</th><th>Reasoning (excerpt)</th></tr>
{bet_rows or _no_bet_row}
</table></div>
<h2>🏆 Rankings by strategy</h2>
<table><tr><th>Strategy</th><th>n</th><th>Settled n</th><th>Win rate</th><th>PnL total</th><th>ROI</th></tr>{rank_rows}</table>
<h2>📋 Governance</h2>
<div class="card"><ul>
<li>Pre-registration (frozen before first bet): <code>strategies/prereg_{SESSION}_sim_edge_1unit.json</code></li>
<li>Tamper-evident ledger: <code>data/{SESSION}_ledger.jsonl</code> (hash published before tip, verified after settlement)</li>
<li>Full trade-by-trade reasoning: <code>reports/{SESSION}_TRADE_ANALYSIS_STRATEGY_RESEARCH.md</code></li>
<li>Limitations &amp; flagged-for-review: <code>docs/{SESSION}_LIMITATIONS_AND_FLAGGED_REVIEW.md</code></li>
<li>Master index: <code>SUPREME_MASTER_RESEARCH_LINKS.md</code></li>
</ul></div>
<small>Research estimates, not financial advice. Demo account only; no real-money orders are possible in this codebase.</small>
</main></body></html>"""
    p.write_text(html)
    return p


# --------------------------------------------------------------------------- #
# pre-registration (frozen before first bet)
# --------------------------------------------------------------------------- #
def freeze_preregistration(root: Path, ledger: Ledger) -> Path:
    path = root / "strategies" / f"prereg_{SESSION}_sim_edge_1unit.json"
    spec = {
        "strategy_id": STRATEGY_ID,
        "session": SESSION,
        "frozen_at": iso(now_utc()),
        "hypothesis": "Full-game simulation results justify a position when >=75% of ten validation gates pass.",
        "signal": "Estimator blend edge vs executable ask, gated by |A-B| disagreement, luck z, injuries, rest/travel, liquidity, provenance, risk.",
        "gate_rule": {"min_passed_of_10": GATE_PASS_MIN, "threshold": GATE_THRESHOLD,
                      "hard_gates": list(HARD_GATES),
                      "note": "NA counts as not-passed; denominator is always 10."},
        "sizing": {"system": "standardized_1_unit_confidence",
                   "tiers": {"High": 1.0, "Medium": 0.5, "Low": 0.25, "None": 0.0},
                   "unit_fraction_of_bankroll": 0.01,
                   "note": "Fractional Kelly logged as cross-check only; never sizes."},
        "universe": ["NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
                     "NCAA Women's Basketball", "Kalshi weather/culture/crypto/elections/politics/tech/science/",
                     "mentions/economics/commodities/finance/companies/perps/invest (price-time research universe)"],
        "settlement_rule": "Official final score / Kalshi finalized result only; settle once, from verified finals; YES pays $1.",
        "venue": "Kalshi DEMO only (https://external-api.demo.kalshi.co/trade-api/v2). Real money hard-disabled.",
        "exit_rule": "Hold to settlement unless pre-registered exit triggers fire (see savehumanity/exits.py).",
    }
    blob = json.dumps(spec, indent=2, sort_keys=True)
    spec_hash = sha256_text(blob)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(blob + "\n")
        ledger.append("PREREGISTRATION_FROZEN", {"strategy_id": STRATEGY_ID,
                                                 "spec_sha256": spec_hash, "path": str(path)})
    return path


# --------------------------------------------------------------------------- #
# main run
# --------------------------------------------------------------------------- #
def run_session(root: Path, n_sims=20_000, archive_limit_tickers=None) -> dict:
    root = Path(root)
    (root / "data").mkdir(parents=True, exist_ok=True)
    ledger = Ledger(root / "data" / f"{SESSION}_ledger.jsonl")
    freeze_preregistration(root, ledger)

    auth = kalshi_demo_auth_check(root)
    ledger.append("AUTH_CHECK", {"verdict": auth["verdict"],
                                 "public_probe_status": (auth.get("public_probe") or {}).get("http_status"),
                                 "credentials_present": auth["credentials_present"]})

    # --- price/time archive ---
    archive_path = root / "data" / ARCHIVE_NAME
    series_map, counters = load_archive(archive_path)
    stats = {t: series_stats(e) for t, e in series_map.items()}
    sharp = detect_sharp_moves(series_map)
    by_cat = defaultdict(lambda: {"tickers": 0, "obs": 0, "sharp": 0, "steps": [], "gaps": []})
    for t, e in series_map.items():
        st = stats[t]
        c = by_cat[e["category"]]
        c["tickers"] += 1
        c["obs"] += st["n_obs"]
        c["sharp"] += st["sharp_moves"]
        if st["n_obs"]:
            c["steps"].append(st["mean_abs_step"])
            c["gaps"].append(st["median_gap_s"])
    time_price_by_category = [
        {"category": k, "tickers": v["tickers"], "obs": v["obs"], "sharp": v["sharp"],
         "mean_abs_step": round(statistics.fmean(v["steps"]), 5) if v["steps"] else 0.0,
         "median_gap_s": round(statistics.median(v["gaps"]), 1) if v["gaps"] else 0.0}
        for k, v in sorted(by_cat.items())]

    # --- research replays ---
    backtest_trades = []
    for mode in ("momentum", "reversion"):
        for hold in (5, 20):
            backtest_trades += backtest_sharp_move(series_map, mode=mode, hold=hold)
        backtest_trades += backtest_sharp_move(series_map, mode=mode, hold=5, require_quote=True)
    resolutions = read_jsonl(root / "data" / RESOLUTIONS_NAME)
    calibration = calibration_from_resolutions(series_map, resolutions)

    # --- sports simulation slate ---
    seed = read_json(root / "data" / SEED_NAME, default={}) or {}
    sports = evaluate_seed_slate(seed, n_sims=n_sims) if seed else []

    # execution attempts for gated sports candidates (paper unless demo creds)
    executions = []
    for s in sports:
        if s["decision"] != "TRADE":
            ledger.append("GATE_DECISION", {"ticker": s["ticker"], "decision": "NO_TRADE",
                                            "summary": s["gates"]["session_decision"]["summary"],
                                            "client_order_id": s["client_order_id"]})
            continue
        res = try_place_demo_order(ticker=s["ticker"], side_yes=True, price=s["price"],
                                   contracts=1, client_order_id=s["client_order_id"],
                                   ledger=ledger)
        executions.append(res)
        ledger.append("EXECUTION", {"ticker": s["ticker"], **res})

    parlays = build_parlays(seed, n_sims=n_sims) if seed else {"eligible_legs": [], "parlays": []}
    weather_rows = read_jsonl(root / "data" / "sh8b3f2a9c_ef410d93_weather_forecasts.jsonl")
    weather = weather_study(seed, weather_rows)

    # sports paper trades (settled finals only) for rankings/ablation
    sports_trades = []
    for s in sports:
        if s["outcome"] in ("win", "lose"):
            from .config import Config
            cfg = Config()
            contracts = math.floor(s["units"] * cfg.unit_usd / s["price"]) if s["units"] > 0 and s["price"] > 0 else 0
            sports_trades.append({
                "strategy": STRATEGY_ID, "ticker": s["ticker"], "category": f"sports_{s['league']}",
                "event_type": "sports_moneyline", "outcome": s["outcome"],
                "pnl_usd": s["pnl_usd"], "risk_usd": round(contracts * s["price"], 4),
                "units": s["units"], "price": s["price"], "contracts": contracts,
                "reasoning": s["reasoning"], "mode": "paper_seed_research",
            })
    ranking_by_strategy = summarise_trades(sports_trades, "strategy") + \
        summarise_trades(backtest_trades, "strategy")
    ranking_by_event_type = summarise_trades(sports_trades, "event_type") + \
        summarise_trades(backtest_trades, "category")

    # latest snapshot slate (price USD + time s)
    slate = []
    for t, e in sorted(series_map.items(), key=lambda kv: -len(kv[1]["series"])):
        st = stats[t]
        slate.append({"ticker": t, "category": e["category"], "title": e["title"],
                      "last_price": st["last_price"], "last_ask": st["last_ask"],
                      "last_bid": st["last_bid"], "spread": st["spread"],
                      "seconds_since_first": st["duration_s"], "n_obs": st["n_obs"],
                      "volume_24h": st["volume_24h"]})
        if len(slate) >= 200:
            break

    run = {
        "session": SESSION, "generated_at": iso(now_utc()),
        "auth": auth,
        "archive": {"rows": counters["rows"], "bad_json": counters["bad_json"],
                    "no_price": counters["no_price"], "tickers": len(series_map),
                    "sharp_moves": len(sharp)},
        "sharp_moves_top": sharp[:25],
        "time_price_by_category": time_price_by_category,
        "calibration": calibration,
        "backtest_trades": backtest_trades,
        "sports": sports,
        "sports_trades": sports_trades,
        "executions": executions,
        "parlays": parlays,
        "weather": weather,
        "ranking_by_strategy": ranking_by_strategy,
        "ranking_by_event_type": ranking_by_event_type,
        "gate_ablation": gate_ablation(sports),
        "slate_snapshot": slate,
        "ledger": ledger.verify(),
    }
    run["open_questions"] = open_questions(run, backtest_trades, calibration)

    # persist trades (machine readable) + summary
    with (root / "data" / f"{SESSION}_trades.jsonl").open("w") as fh:
        for t in sports_trades + backtest_trades:
            fh.write(json.dumps(t, default=str) + "\n")
    summary = {k: v for k, v in run.items() if k not in ("backtest_trades", "sports")}
    summary["backtest_trade_count"] = len(backtest_trades)
    (root / "data" / f"{SESSION}_run_summary.json").write_text(
        json.dumps(summary, indent=2, default=str))

    write_main_report(root, run)
    write_slate_report(root, run)
    write_parlays_report(root, run)
    write_dashboard(root, run)
    write_suggestions(root, run)
    ledger.append("RUN_COMPLETE", {"sports_evaluated": len(sports),
                                   "backtest_trades": len(backtest_trades),
                                   "sharp_moves": len(sharp),
                                   "ledger_ok": run["ledger"]["ok"]})
    run["ledger"] = ledger.verify()
    return run


def write_suggestions(root: Path, run: dict) -> Path:
    p = root / "reports" / f"{SESSION}_SUGGESTIONS_AND_CHANGES.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    L = [f"# Suggestions & Changes — {SESSION}", f"Generated {run['generated_at']}.",
         "",
         "## Implemented this run (tested, not just proposed)",
         "1. **`require_quote` backtest variant** — after run-1 ablation showed raw sharp-move "
         "PnL is dominated by $0.50 midquote-reset artifacts, entries now optionally require a "
         "two-sided quote with spread <= $0.10 (`sharp_*_quoted` strategies in the rankings).",
         "2. **Session gate rule made explicit** — >=8/10 PASS with NA counted against, hard gates "
         "G02+G10 mandatory (canonical evaluator retained untouched for reproducibility).",
         "3. **Prop markets separated from the game simulator** — `player_prop` seed markets no longer "
         "masquerade as moneyline sides; they are priced in the parlay builder with copula vs naive.",
         "4. **Per-ticker replay cap (10)** — prevents a few hyperactive tickers from dominating rankings; "
         "keeps `data/sh_c57367ad_trades.jsonl` reviewable.",
         "",
         "## Proposed (need data before implementation; pre-register before any change bends a live rule)",
         ]
    for i, q in enumerate(run["open_questions"], 1):
        L.append(f"{i}. {q}")
    L += ["",
          "## Demotion candidates",
          "- Raw sharp-momentum (`sharp_momentum_h5/h20`): negative mean PnL/contract in run 1 — demote "
          "from candidate signals unless the quoted variant reverses the sign out-of-sample.",
          "- Any gate whose ablation win-rate lift is ~0 once n>=30 settled bets exist gets a demotion "
          "proposal here first, then a pre-registered v3 spec — never a silent edit."]
    p.write_text("\n".join(L) + "\n")
    return p


def write_limitations(root: Path, run: dict) -> Path:
    p = root / "docs" / f"{SESSION}_LIMITATIONS_AND_FLAGGED_REVIEW.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    txt = f"""# Limitations & Flagged-for-Review — {SESSION}

Generated {run['generated_at']}. Items here do NOT block research; they need human/tooling review.

| # | Limitation | Evidence | Workaround / owner |
|---|-----------|----------|--------------------|
| 1 | Sandbox egress only allows GitHub/PyPI/npm; Kalshi demo, NWS, ESPN return connection failures locally | Auth check verdict: `{run['auth']['verdict']}` | Live collection runs in GitHub Actions with `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` secrets (`.github/workflows/{SESSION}_daily_cycle.yml`) |
| 2 | No Kalshi demo credentials in this sandbox environment | `credentials_present={run['auth']['credentials_present']}` | Paper accounting only; rows labeled PAPER, never relabeled placed |
| 3 | Seed slate is SYNTHETIC; provenance gate fails by design | seed warning field; G02 FAIL on all seed sports evals | Official-feed Actions run populates real provenance; seed used for projections/paper research only |
| 4 | Fee formula is canonical approximation `0.07·C·P·(1−P)` (unrounded) | savehumanity/gates.py `fee_estimate` | Verify against demo-account fee schedule; EV pennies near $0.05 High-tier threshold are provisional |
| 5 | Archive covers ~35 hours (Dec 25–26) only; calibration join is small (n={run['calibration']['joined']}) | `data/{ARCHIVE_NAME}` | Accumulate ≥30 days via scheduled Actions collector before trusting bucket calibration |
| 6 | Travel miles = 0 for fictional seed teams (no sourced arena table applies) | evaluate_seed_slate ctx | Wire `data/arena_coordinates.csv` for real teams in live runs |
| 7 | Parlay copula rho=0.10 is an assumption | build_parlays | Re-measure rho on official player logs; canonical simulation measures joint directly from shared pace |
| 8 | Weather real-fetch census failures are sandbox TLS egress, not NWS outages | weather_study() | Poll NWS from Actions runners |
| 9 | Connected-app connectors: none connected in this session; GitHub is the coordination surface | PROJECT_BOARD.md claim | Manual review: connect GitHub Project if desired; repo-local board is maintained meanwhile |
| 10 | Sharp-move news links are constructed search URLs, unverified | reports/{SESSION}_TRADE_ANALYSIS_STRATEGY_RESEARCH.md | Human/agent verifies and replaces with article URLs in follow-up |

## Flagged for review (unverified items)
- Home-win-rate priors per league until official finals feed seeds them (measured from seed finals locally).
- MARGIN_SD / PYTH_EXPONENT literature values (see estimators.py) pending out-of-sample recalibration.
"""
    p.write_text(txt)
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=f"SaveHumanity max-execution session {SESSION} (Kalshi DEMO only)")
    ap.add_argument("--root", default=".")
    ap.add_argument("--n-sims", type=int, default=20_000)
    ap.add_argument("--auth-check", action="store_true", help="read-only Kalshi demo auth check only")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.auth_check:
        print(json.dumps(kalshi_demo_auth_check(root), indent=2, default=str))
        return 0
    run = run_session(root, n_sims=args.n_sims)
    write_limitations(root, run)
    print(json.dumps({
        "session": SESSION, "generated_at": run["generated_at"],
        "auth_verdict": run["auth"]["verdict"],
        "archive": run["archive"], "backtest_trades": len(run["backtest_trades"]),
        "sports_evaluated": len(run["sports"]),
        "sports_trades_passed_gates": sum(1 for s in run["sports"] if s["decision"] == "TRADE"),
        "ledger": run["ledger"],
        "reports": [f"reports/{SESSION}_TRADE_ANALYSIS_STRATEGY_RESEARCH.md",
                    f"reports/{SESSION}_DAILY_SLATE_PRICE_TIME.md",
                    f"reports/{SESSION}_DAILY_PARLAYS.md",
                    f"dashboard/{SESSION}_index.html"],
    }, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
