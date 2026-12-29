"""Prospective review-only evaluation and targeted demo outcome tracking.

Public read endpoint only. The canonical SQLite store is opened read-only;
only a separate versioned research checkpoint and report are written.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import time

from .kalshi_fees__sh22b68fa5 import taker_fee_usd
from .price_tracker import is_live_book
from .validation import EXECUTION_PROFILE_GATES, canonical_gate_key

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "strategies_prereg/PREREG_prospective_replay__sh5424acfa.json"
ARCHIVE = ROOT / "data/prospective_replay__sh5424acfa.json"
REPORT = ROOT / "reports/TRADE_ANALYSIS_PROSPECTIVE__sh5424acfa.md"
READ_URL = "https://external-api-read.demo.kalshi.co/trade-api/v2/markets/"
TICKER = re.compile(r"[A-Z0-9_-]{1,128}\Z")
GATE_ROSTERS = {frozenset(keys) for keys in EXECUTION_PROFILE_GATES.values()}


def epoch(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.timestamp() if dt.tzinfo is not None else None
    except (ValueError, AttributeError, OverflowError):
        return None


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_state(path, spec_hash):
    if not path.exists():
        return {"spec_sha256": spec_hash, "predictions": {}, "outcomes": {}, "attempts": {}}
    state = json.loads(path.read_text(encoding="utf-8"))
    if state["spec_sha256"] != spec_hash:
        raise ValueError("Frozen preregistration changed; use a new study and checkpoint")
    return state


def point_in_time_book(conn, ticker, signal_ts, max_age):
    """Only a poll-hashed observation. A still-current row may be unchanged
    and legitimately absent from the change-point tick table."""
    return conn.execute("""SELECT q.id,q.ts,q.yes_bid,q.yes_ask,i.source_url,i.payload_sha256
                            FROM (
                                SELECT id,ts,yes_bid,yes_ask FROM price_ticks
                                WHERE ticker=? AND source='kalshi_demo' AND ts BETWEEN ? AND ?
                                UNION ALL
                                SELECT NULL,retrieved_at,yes_bid,yes_ask FROM markets
                                WHERE ticker=? AND source='kalshi_demo' AND retrieved_at BETWEEN ? AND ?
                            ) q JOIN ingestions i ON i.retrieved_at=q.ts
                            WHERE i.source='kalshi_demo' AND i.kind='kalshi_demo_markets'
                              AND length(i.payload_sha256)=64
                            ORDER BY q.ts DESC,q.id DESC,i.id DESC LIMIT 1""",
                        (ticker, signal_ts - max_age, signal_ts,
                         ticker, signal_ts - max_age, signal_ts)).fetchone()


def capture(conn, state, spec, as_of):
    """Archive one earliest eligible signal per event (all variants get same universe)."""
    diag = Counter()
    start = epoch(spec["development_start"])
    end = epoch(spec["holdout_end"])
    sql = """SELECT s.id,s.ts,s.model_prob,s.side,s.strategy_id,s.decision,s.ticker,
                     m.event_ticker,m.category,m.league,m.close_time
              FROM signals s JOIN markets m USING(ticker) JOIN games g ON g.game_id=s.game_id
              WHERE s.ts>=? AND s.ts<=? AND s.ts<? AND m.source='kalshi_demo'
                AND m.market_kind='moneyline' AND g.source IS NOT NULL AND g.source!='SEED_SYNTHETIC'
              ORDER BY s.ts,s.id"""
    for s in conn.execute(sql, (max(start, as_of - spec["max_signal_age_at_capture_s"]), as_of, end)):
        event = s["event_ticker"]
        if not (event and TICKER.fullmatch(event) and TICKER.fullmatch(s["ticker"])):
            diag["invalid_event_or_ticker"] += 1
            continue
        if event in state["predictions"]:
            diag["event_already_captured"] += 1
            continue
        close = epoch(s["close_time"])
        if close is None or not s["ts"] <= as_of < close or close - s["ts"] < spec["min_seconds_before_close"]:
            diag["not_preclose"] += 1
            continue
        p, side = s["model_prob"], (s["side"] or "").lower()
        if p is None or not 0 <= p <= 1 or side not in ("yes", "no"):
            diag["invalid_forecast"] += 1
            continue
        gates = {}
        for name, passed in conn.execute("SELECT gate_name,passed FROM validation_gates WHERE signal_id=?", (s["id"],)):
            key = canonical_gate_key(name)
            if key != "rest_travel":
                # If two aliases disagree, record a failure, not a pass.
                gates[key] = gates.get(key, True) and passed == 1
        if frozenset(gates) not in GATE_ROSTERS or not gates.get("provenance"):
            diag["incomplete_or_unverified_gates"] += 1
            continue
        tick = point_in_time_book(conn, s["ticker"], s["ts"], spec["max_quote_age_s"])
        if not tick or not is_live_book(tick["yes_bid"], tick["yes_ask"]):
            diag["missing_pre_signal_book"] += 1
            continue
        state["predictions"][event] = {**dict(s), "captured_at": as_of, "close_epoch": close,
                                       "gate_results": gates, "book": dict(tick)}
        diag["captured"] += 1
    return dict(diag)


def targets(conn, state, as_of):
    """Prioritize archived predictions and outstanding demo positions, then diagnostics."""
    out = {p["ticker"]: (0, p["close_epoch"]) for p in state["predictions"].values()}
    sql = """SELECT DISTINCT m.ticker,m.close_time,1 FROM trades t JOIN markets m USING(ticker)
              WHERE t.source='kalshi_demo' AND m.source='kalshi_demo'
                AND t.status IN ('resting','open','accepted','matched','executed','filled')
              UNION
              SELECT DISTINCT m.ticker,m.close_time,2 FROM signals s JOIN markets m USING(ticker)
              JOIN games g ON g.game_id=s.game_id WHERE m.source='kalshi_demo' AND g.source!='SEED_SYNTHETIC'"""
    for ticker, close_time, priority in conn.execute(sql):
        close = epoch(close_time)
        if close is not None:
            out.setdefault(ticker, (priority, close))
    return sorted((ticker for ticker, (_, close) in out.items()
                   if close <= as_of and TICKER.fullmatch(ticker) and ticker not in state["outcomes"]),
                  key=lambda k: (out[k][0], state["attempts"].get(k, {}).get("ts", 0), out[k][1], k))


def fetch_outcome(request_get, ticker, known_at=None):
    if not TICKER.fullmatch(ticker):
        raise ValueError("Invalid demo ticker")
    url = READ_URL + ticker
    res = request_get(url, timeout=(3, 5), allow_redirects=False)
    if res.status_code != 200:
        return f"http_{res.status_code}", None
    market = res.json().get("market")
    if not isinstance(market, dict) or market.get("ticker") != ticker:
        return "ticker_mismatch", None
    if market.get("status") not in ("settled", "finalized") or market.get("result") not in ("yes", "no"):
        return "not_binary_final", None
    ts = time.time() if known_at is None else known_at
    close, settled = epoch(market.get("close_time")), epoch(market.get("settlement_ts"))
    if close is None or settled is None or not close <= settled <= ts:
        return "invalid_outcome_time", None
    return "ok", {"ticker": ticker, "result": market["result"], "close_epoch": close,
                  "settled_at": settled, "retrieved_at": ts, "source_url": url,
                  "verification": "demo_exchange_binary_final", "payload_sha256": digest(res.content)}


def collect(conn, state, request_get, limit, wall_s=100):
    from requests import RequestException

    counts = Counter()
    deadline = time.monotonic() + wall_s
    for ticker in targets(conn, state, time.time())[:limit]:
        if time.monotonic() >= deadline:
            counts["budget_stop"] += 1
            break
        try:
            status, outcome = fetch_outcome(request_get, ticker)
        except (RequestException, ValueError, AttributeError):
            status, outcome = "transport_or_schema_error", None
        counts[status] += 1
        if outcome is not None:
            state["outcomes"][ticker] = outcome
            state["attempts"].pop(ticker, None)
        else:
            state["attempts"][ticker] = {"ts": time.time(), "status": status}
        if status in {"http_410", "http_429", "http_401", "http_403", "transport_or_schema_error"}:
            break  # host-wide block or unavailable transport: don't hammer it
        time.sleep(0.13)
    return dict(counts)


def score(rows, state, spec, as_of):
    """Separate model fit, completed-case counterfactual returns, and missingness."""
    picks = []
    for r in rows:
        book = r["book"]
        bid, ask = Decimal(str(book["yes_bid"])), Decimal(str(book["yes_ask"]))
        yes = r["side"] == "yes"
        entry = ask if yes else 1 - bid
        cash = entry + taker_fee_usd(entry, 1)
        midpoint = float((bid + ask) / 2)
        outcome = state["outcomes"].get(r["ticker"])
        won, settled = None, None
        if (outcome and outcome["retrieved_at"] <= as_of
                and r["captured_at"] < outcome["close_epoch"]
                and outcome["close_epoch"] - r["ts"] >= spec["min_seconds_before_close"]):
            won = (outcome["result"] == r["side"])
            settled = outcome["settled_at"]
        picks.append({"row": r, "cash": cash, "p": r["model_prob"],
                      "market": midpoint if yes else 1 - midpoint,
                      "won": won, "settled": settled})
    complete = [r for r in picks if r["won"] is not None]

    def calibration(key):
        if not complete:
            return None
        probs = [min(1 - 1e-9, max(1e-9, p[key] if p["won"] else 1 - p[key])) for p in complete]
        return {"brier": sum((p[key] - p["won"]) ** 2 for p in complete) / len(complete),
                "log_loss": -sum(map(math.log, probs)) / len(complete),
                "accuracy": sum((p[key] >= .5) == p["won"] for p in complete) / len(complete)}

    variants = []
    for k in spec["gate_counts"]:
        for floor in spec["net_ev_floors_usd"]:
            eligible = [p for p in picks if sum(p["row"]["gate_results"].values()) >= k
                        and Decimal(str(p["p"])) - p["cash"] >= Decimal(str(floor))]
            realized = sorted((p for p in eligible if p["settled"] is not None), key=lambda p: p["settled"])
            cash = sum(p["cash"] for p in realized)
            wins = sum(p["won"] for p in realized)
            pnl = wins - cash
            by_time = defaultdict(Decimal)
            for p in realized:
                by_time[p["settled"]] += int(p["won"]) - p["cash"]
            running = peak = drawdown = Decimal(0)
            for value in by_time.values():
                running += value
                peak = max(peak, running)
                drawdown = max(drawdown, peak - running)
            variants.append({"gates": k, "net_ev_usd": floor, "eligible": len(eligible),
                             "scored": len(realized), "unresolved": len(eligible) - len(realized),
                             "net_pnl_usd": float(pnl) if realized else None,
                             "net_roi_pct": float(100 * pnl / cash) if cash else None,
                             "win_rate": wins / len(realized) if realized else None,
                             "drawdown_usd": float(drawdown) if realized else None,
                             "mean_ev_usd": (sum(p["p"] - float(p["cash"]) for p in eligible)
                                             / len(eligible)) if eligible else None})
    return {"archived": len(rows), "scored": len(complete), "model": calibration("p"),
            "market": calibration("market"), "variants": variants}


def baseline_coverage(conn, state, spec):
    """Retrospective data-quality audit only; no ranking or payout inference."""
    found = state["outcomes"]
    counts = Counter({"legacy_signals": 0, "legacy_signals_with_final": 0,
                      "legacy_signal_close_revised": 0, "legacy_signal_not_preclose": 0,
                      "legacy_preclose_with_auditable_book": 0, "local_demo_orders": 0})
    events = set()
    sql = """SELECT s.ts,s.ticker,m.event_ticker,m.close_time FROM signals s
              JOIN markets m USING(ticker) JOIN games g ON g.game_id=s.game_id
              WHERE s.ts<? AND m.source='kalshi_demo' AND g.source!='SEED_SYNTHETIC'"""
    for row in conn.execute(sql, (epoch(spec["development_start"]),)):
        counts["legacy_signals"] += 1
        outcome = found.get(row["ticker"])
        if outcome is None:
            continue
        counts["legacy_signals_with_final"] += 1
        if row["event_ticker"]:
            events.add(row["event_ticker"])
        if epoch(row["close_time"]) != outcome["close_epoch"]:
            counts["legacy_signal_close_revised"] += 1
        if row["ts"] >= outcome["close_epoch"]:
            counts["legacy_signal_not_preclose"] += 1
            continue
        book = point_in_time_book(conn, row["ticker"], row["ts"], spec["max_quote_age_s"])
        if book and is_live_book(book["yes_bid"], book["yes_ask"]):
            counts["legacy_preclose_with_auditable_book"] += 1
    counts["legacy_events_with_final"] = len(events)
    for ticker, status in conn.execute("SELECT ticker,status FROM trades WHERE source='kalshi_demo'"):
        counts["local_demo_orders"] += 1
        if ticker in found:
            counts[f"local_{status}_with_market_final"] += 1
    return dict(sorted(counts.items()))


def render(spec, state, sha, as_of, diag, collected, baseline=None):
    all_rows = list(state["predictions"].values())
    split = epoch(spec["holdout_start"])
    lines = ["# TRADE ANALYSIS & STRATEGY RESEARCH — prospective moneyline replay", "",
             f"Observed at **{iso(as_of)} UTC** · frozen protocol SHA-256 `{sha}`.", "",
             "No orders or fills. This tracks hypothetical one-contract taker entries; the fee is modeled. "
             "No statistical or performance claim is supported by an empty or incomplete cohort.", "",
             f"Capture counts this run: `{json.dumps(diag, sort_keys=True)}`.",
             f"Public resolution probe this run: `{json.dumps(collected, sort_keys=True)}`.",
             f"Verified targeted binary outcomes (including diagnostics): **{len(state['outcomes'])}**.",
             f"Additional open outcome lookups tracked: **{len(state['attempts'])}**.", "",
             "## Retrospective coverage audit", "",
             "Market finals do not verify account fills or realized P/L. Legacy rows are outside the frozen study.", "",
             *[f"- {key.replace('_', ' ')}: **{value}**" for key, value in (baseline or {}).items()], ""]
    for label, cohort in (("Development", [r for r in all_rows if r["ts"] < split]),
                          ("Holdout", [r for r in all_rows if r["ts"] >= split])):
        lines.extend([f"## {label}", ""])
        if label == "Holdout" and as_of < epoch(spec["holdout_report_not_before"]):
            lines.extend([f"Scoring withheld until `{spec['holdout_report_not_before']}`. Archived events: {len(cohort)}.", ""])
            continue
        d = score(cohort, state, spec, as_of)
        lines.extend([f"{d['scored']} matching outcomes / {d['archived']} archived events.", "",
                      f"Model calibration: `{json.dumps(d['model'])}`. Market midpoint calibration: `{json.dumps(d['market'])}`.", "",
                      "| Gate passes ≥ | Net EV floor | Eligible | Scored | Unresolved | Mean model EV | Net P/L | Net ROI % | Win rate % | Settled drawdown |",
                      "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for v in d["variants"]:
            def fmt(x):
                return f"{x:.2f}" if x is not None else "—"
            primary = (v["gates"] == spec["primary_config"]["gates"] and
                       v["net_ev_usd"] == spec["primary_config"]["net_ev_usd"])
            k = f"**{v['gates']}**" if primary else v["gates"]
            wr = v["win_rate"]
            lines.append(f"| {k} | {v['net_ev_usd']:.2f} | {v['eligible']} | {v['scored']} | {v['unresolved']} | "
                         f"{fmt(v['mean_ev_usd'])} | {fmt(v['net_pnl_usd'])} | {fmt(v['net_roi_pct'])} | {fmt(100 * wr if wr is not None else None)} | {fmt(v['drawdown_usd'])} |")
        if cohort:
            lines.extend(["", "### Primary configuration by league", ""])
            for league in sorted({r["league"] or "Unknown" for r in cohort}):
                group = [r for r in cohort if (r["league"] or "Unknown") == league]
                result = score(group, state, spec, as_of)
                v = next(v for v in result["variants"] if all(v[k] == spec["primary_config"][k]
                                                            for k in ("gates", "net_ev_usd")))
                roi = v["net_roi_pct"]
                lines.append(f"- {league}: {result['archived']} archived; {v['scored']}/{v['eligible']} "
                             f"primary picks scored; net ROI {f'{roi:.2f}%' if roi is not None else 'not available'}.")
        lines.append("")
    return "\n".join(lines)


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "data/savehumanity.db")
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--report", type=Path, default=REPORT)
    parser.add_argument("--public-probe-limit", type=int, choices=range(61), metavar="0..60", default=0)
    args = parser.parse_args()
    source = args.db.resolve()
    if len({source, args.archive.resolve(), args.report.resolve(), SPEC.resolve()}) != 4:
        parser.error("DB, preregistration, archive and report must be separate files")
    raw = SPEC.read_bytes()
    sha, spec = digest(raw), json.loads(raw)
    state = load_state(args.archive, sha)
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as conn:
        conn.row_factory = sqlite3.Row
        diag = capture(conn, state, spec, time.time())
        collected = {}
        if args.public_probe_limit:
            import requests
            with requests.Session() as session:
                session.trust_env = False  # no .netrc credentials or implicit proxy
                collected = collect(conn, state, session.get, args.public_probe_limit)
        baseline = baseline_coverage(conn, state, spec)
    report = render(spec, state, sha, time.time(), diag, collected, baseline)
    write_atomic(args.archive, json.dumps(state, sort_keys=True, indent=2, allow_nan=False) + "\n")
    def substantive_lines(text):
        return [line for line in text.splitlines() if not line.startswith(
            ("Observed at ", "Capture counts this run:", "Public resolution probe this run:"))]

    # Keep history useful: do not commit a new report just to update its clock.
    if not args.report.exists() or substantive_lines(report) != substantive_lines(args.report.read_text(encoding="utf-8")):
        write_atomic(args.report, report)
    print(json.dumps({"capture": diag, "public_probe": collected, "verified_outcomes": len(state["outcomes"])}, sort_keys=True))


if __name__ == "__main__":
    main()
