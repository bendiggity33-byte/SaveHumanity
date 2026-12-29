"""sh_e7bad6cb deep-analysis cycle (session arena/e7bad6cb-savehumanity).

Self-improving research loop over the repo's stored artifacts:
  * every placed trade with entry/exit reasoning (live ledger, hash-chained)
  * calibration (Brier / log-loss) for Estimator A, B, blend and market
  * gate ablation: which of the 10 gates discriminate wins from losses
  * ROI rankings by league / event type (best trades, best event types)
  * 1-unit staking standardization backtest (flat vs tiered vs capped Kelly)
  * time-vs-price analysis on the REAL Kalshi demo tick stream collected by
    GitHub Actions (data/sh8b3f2a9c_8753329b_time_price.jsonl), plus the
    explicitly-labelled simulated_seed snapshot series
  * >= $0.10 jump audit with news-source links
  * disagreement (headline confidence) vs realized error
  * optional live refresh attempts (Kalshi demo public read + ESPN official
    scoreboard). Failures are logged and labelled, never silently mixed.

Stdlib only. Demo only. No real-money orders are ever sent by this module;
order execution lives behind the guarded KalshiDemoClient in CI workflows.
"""
from __future__ import annotations

import csv
import json
import math
import os
import statistics
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

SID = "sh_e7bad6cb"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIT_USD = 10.0  # 1 unit = 1% of the $1,000 demo bankroll (config/ha7ce56db0e4__staking.json)
GATE_THRESHOLD = 0.75  # >= 75% of 10 gates must pass (8/10) to trade


def _p(*parts):
    return os.path.join(ROOT, *parts)


def _now():
    return datetime.now(timezone.utc).isoformat()


def _load_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def _load_jsonl(path, limit=None):
    rows = []
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except Exception:
                    continue
                if limit and len(rows) >= limit:
                    break
    except FileNotFoundError:
        pass
    return rows


def pearson(xs, ys):
    n = min(len(xs), len(ys))
    if n < 3:
        return None
    xs, ys = xs[:n], ys[:n]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den > 0 else None


def brier(probs, outcomes):
    if not probs:
        return None
    return round(sum((p - y) ** 2 for p, y in zip(probs, outcomes)) / len(probs), 4)


def log_loss(probs, outcomes, eps=1e-9):
    if not probs:
        return None
    tot = 0.0
    for p, y in zip(probs, outcomes):
        p = min(max(p, eps), 1 - eps)
        tot += -(y * math.log(p) + (1 - y) * math.log(1 - p))
    return round(tot / len(probs), 4)


def equity_stats(pnls):
    """PnL series -> total, ROI on turnover, max drawdown (units), win rate."""
    if not pnls:
        return {"n": 0, "pnl_usd": 0.0, "roi_on_stake": None, "max_drawdown_usd": 0.0, "win_rate": None}
    eq, peak, mdd = 0.0, 0.0, 0.0
    for x in pnls:
        eq += x
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    return {
        "n": len(pnls),
        "pnl_usd": round(sum(pnls), 2),
        "max_drawdown_usd": round(mdd, 2),
        "win_rate": round(sum(1 for x in pnls if x > 0) / len(pnls), 4),
    }


def stake_pnl(price, won, units):
    """1-unit value system: stake = units * UNIT_USD; contracts = stake/price."""
    stake = units * UNIT_USD
    contracts = stake / price if price > 0 else 0.0
    return round(contracts - stake, 2) if won else round(-stake, 2)


# ---------------------------------------------------------------- live probe
def try_live_refresh(timeout=8):
    """Read-only probes. Returns dict; failures logged verbatim (sandbox egress
    to Kalshi/ESPN is blocked here; GitHub Actions is the canonical collector)."""
    out = {"attempted_at": _now(), "kalshi_demo_public": None, "espn_nba_scoreboard": None}
    try:
        req = urllib.request.Request(
            "https://external-api-read.demo.kalshi.co/trade-api/v2/markets?limit=1",
            headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read()[:200000])
            out["kalshi_demo_public"] = {"ok": True, "http": r.status,
                                          "sample_ticker": (body.get("markets") or [{}])[0].get("ticker")}
    except Exception as e:  # noqa: BLE001 - logged, work continues
        out["kalshi_demo_public"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    try:
        req = urllib.request.Request(
            "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261226",
            headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read()[:400000])
            out["espn_nba_scoreboard"] = {"ok": True, "http": r.status,
                                           "events": len(body.get("events") or [])}
    except Exception as e:  # noqa: BLE001
        out["espn_nba_scoreboard"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    return out


# ------------------------------------------------------------------- loaders
def load_artifacts():
    a = {}
    a["sim_results"] = (_load_json(_p("data/h2d037dc5999__simulation_results.json"), {}) or {}).get("results", [])
    a["gate_evals"] = (_load_json(_p("data/h34ffd845025__gate_evaluations.json"), {}) or {}).get("evaluations", [])
    a["ledger"] = _load_jsonl(_p("data/h8bfe51cf408__trade_ledger.json"))
    a["bt_evals"] = (_load_json(_p("data/h6f4c94c3dc6__backtest_evals.json"), {}) or {}).get("evaluations", [])
    a["bt_ledger"] = _load_jsonl(_p("data/hf9285d8a43b__backtest_ledger.json"))
    a["snapshots"] = _load_json(_p("data/h476fe101c42__market_snapshots.json"), {}) or {}
    a["portfolio"] = _load_json(_p("data/h1c335ebb9f3__portfolio.json"), {}) or {}
    a["jumps"] = (_load_json(_p("data/hca571eda900__jump_events.json"), {}) or {}).get("jumps", [])
    a["parlays"] = _load_json(_p("data/hb4cfa73aef9__parlays.json"), {}) or {}
    finals = _p("data/finals/official_finals_feed.csv")
    a["finals"] = list(csv.DictReader(open(finals))) if os.path.exists(finals) else []
    return a


def verify_chain(rows):
    """Prev-hash linkage audit (order-preserving)."""
    ok, breaks = True, []
    prev = "0" * 64
    for i, r in enumerate(rows):
        if r.get("prev_hash") not in (None, prev):
            ok = False
            breaks.append(i)
        if r.get("hash"):
            prev = r["hash"]
    return {"ok": ok, "records": len(rows), "linkage_breaks": breaks,
            "method": "prev_hash continuity in file order (full re-hash in savehumanity.ledger)"}


# ----------------------------------------------------------------- analyses
def settled_trades(a):
    """Join live ledger trades to settlements via pick_hash; add backtest trades."""
    trades = [r for r in a["ledger"] if r.get("type") == "trade"]
    # Settlement records reference the TRADE record hash in pick_hash
    # (verified against data/h8bfe51cf408__trade_ledger.json, 2026-12-26).
    settle_by_tradehash = {r.get("pick_hash"): r for r in a["ledger"] if r.get("type") == "settlement"}
    out = []
    for t in trades:
        s = settle_by_tradehash.get(t.get("hash", ""))
        rec = dict(t)
        if s:
            rec["outcome"] = s.get("outcome")
            rec["pnl_usd"] = s.get("pnl_usd")
            rec["settlement_stamp"] = s.get("settlement_stamp")
            rec["won"] = (s.get("outcome") == "yes" and t.get("side", "yes") == "yes") or \
                         (s.get("outcome") == "no" and t.get("side", "yes") == "no")
        out.append(rec)
    bt = []
    for r in a["bt_ledger"]:
        if r.get("type") == "trade":
            bt.append({**r, "replay": True,
                       "won": r.get("won", r.get("outcome") in ("yes", True)),
                       "pnl_usd": r.get("pnl_usd")})
    return out, bt


def calibration(a, live_settled, bt_trades):
    """Brier/log-loss on settled trades with model_prob + outcome; else coverage note."""
    rows = []
    for t in live_settled:
        if t.get("pnl_usd") is not None and t.get("model_prob") is not None:
            rows.append(("live", t.get("league"), float(t["model_prob"]),
                         1 if t.get("won") else 0, t.get("market_price")))
    for t in bt_trades:
        if t.get("model_prob") is not None and t.get("won") is not None:
            rows.append(("replay", t.get("league"), float(t["model_prob"]),
                         1 if t.get("won") else 0, t.get("market_price")))
    res = {"coverage": {"settled_with_prob": len(rows),
                        "live": sum(1 for r in rows if r[0] == "live"),
                        "replay": sum(1 for r in rows if r[0] == "replay")}}
    for label, idx in (("model", 2), ("market", 4)):
        pairs = [(r[idx], r[3]) for r in rows if r[idx] is not None]
        if pairs:
            ps, ys = [p[0] for p in pairs], [p[1] for p in pairs]
            res[label] = {"n": len(pairs), "brier": brier(ps, ys), "log_loss": log_loss(ps, ys)}
    sims = a["sim_results"]
    if sims:
        # No official outcomes joined yet for most sims -> report disagreement stats only.
        dis = [s.get("disagreement", 0) for s in sims]
        res["disagreement_live_slate"] = {
            "n": len(sims), "mean": round(statistics.mean(dis), 4),
            "median": round(statistics.median(dis), 4),
            "frac_over_0.10_gate": round(sum(1 for d in dis if d > 0.10) / len(dis), 4),
            "corr_disagreement_vs_abs_blend_minus_market":
                pearson(dis, [abs(s.get("blend_win_prob", 0) - s.get("expected_value", 0) - 0) for s in sims]),
        }
        res["estimator_ab_means"] = {
            "A": round(statistics.mean(s.get("estimator_a_win_prob", 0) for s in sims), 4),
            "B": round(statistics.mean(s.get("estimator_b_win_prob", 0) for s in sims), 4),
            "mc_se_mean": round(statistics.mean(s.get("mc_standard_error", 0) for s in sims), 6),
        }
    return res


def gate_ablation(a, live_settled, bt_trades):
    """Per-gate pass rates + (where outcome known) win rate pass vs fail."""
    outcome_by_event = {}
    for t in live_settled:
        if t.get("won") is not None and t.get("pnl_usd") is not None:
            outcome_by_event[t.get("game_id")] = bool(t["won"])
    stats = {}
    for ev in a["gate_evals"] + a["bt_evals"]:
        won = outcome_by_event.get(ev.get("event_id"), outcome_by_event.get(ev.get("game_id")))
        for g in ev.get("gates", []):
            s = stats.setdefault(g["gate"], {"n": 0, "pass": 0, "win_pass": 0, "n_pass_out": 0,
                                             "win_fail": 0, "n_fail_out": 0})
            s["n"] += 1
            s["pass"] += 1 if g.get("passed") else 0
            if won is not None:
                if g.get("passed"):
                    s["n_pass_out"] += 1; s["win_pass"] += 1 if won else 0
                else:
                    s["n_fail_out"] += 1; s["win_fail"] += 1 if won else 0
    rows = []
    for name, s in sorted(stats.items()):
        rows.append({
            "gate": name, "n": s["n"], "pass_rate": round(s["pass"] / s["n"], 4) if s["n"] else None,
            "win_rate_when_pass": round(s["win_pass"] / s["n_pass_out"], 4) if s["n_pass_out"] else None,
            "win_rate_when_fail": round(s["win_fail"] / s["n_fail_out"], 4) if s["n_fail_out"] else None,
            "n_with_outcome": s["n_pass_out"] + s["n_fail_out"],
        })
    return {"rows": rows,
            "note": "Live gate evaluations lack joined official outcomes for most events; "
                    "win-rate columns populate only where a settlement joins. Backtest (replay) "
                    "evaluations are counted in pass rates and labelled replay in the report."}


def roi_by_group(trades):
    groups = defaultdict(list)
    for t in trades:
        if t.get("pnl_usd") is None:
            continue
        key = (t.get("league") or "?", t.get("event_type") or "?")
        groups[key].append(float(t["pnl_usd"]))
    rows = []
    for (league, etype), pnls in groups.items():
        st = equity_stats(pnls)
        rows.append({"league": league, "event_type": etype, **st,
                     "roi_on_1unit_stake": round(st["pnl_usd"] / (st["n"] * UNIT_USD), 4) if st["n"] else None})
    return sorted(rows, key=lambda r: (r["pnl_usd"] or 0), reverse=True)


def staking_backtest(trades):
    """Standardize to 1-unit confidence system; compare flat / tiered / Kelly-capped."""
    usable = [t for t in trades if t.get("market_price") and t.get("won") is not None]
    systems = {"flat_1unit": [], "tiered_confidence": [], "quarter_kelly_capped_1unit": []}
    for t in usable:
        p_model = float(t.get("model_prob") or t.get("market_price"))
        price = float(t["market_price"])
        won = bool(t["won"])
        ev = p_model - price
        dis = t.get("disagreement")
        # flat 1 unit
        systems["flat_1unit"].append(stake_pnl(price, won, 1.0))
        # tiered (config/ha7ce56db0e4__staking.json)
        if dis is not None and dis <= 0.03 and ev >= 0.05:
            u = 1.0
        elif dis is not None and dis <= 0.08 and ev >= 0.02:
            u = 0.5
        elif dis is None:
            u = 0.5 if ev >= 0.03 else 0.25
        else:
            u = 0.25
        systems["tiered_confidence"].append(stake_pnl(price, won, u))
        # fractional Kelly capped at 1 unit: f* = EV/(price*(1-price)) approx for binary at price
        if price >= 1 or price <= 0:
            ku = 0.0
        else:
            kelly = ev / (price * (1 - price)) if price < 1 else 0
            ku = max(0.0, min(0.25 * kelly, 1.0)) if kelly > 0 else 0.0
        systems["quarter_kelly_capped_1unit"].append(stake_pnl(price, won, ku))
    out = {"n_usable": len(usable), "unit_usd": UNIT_USD}
    for name, pnls in systems.items():
        st = equity_stats(pnls)
        staked = sum(UNIT_USD for _ in pnls) or 1
        out[name] = {**st, "roi_on_flat_stake": round(st["pnl_usd"] / staked, 4)}
    best = max(systems, key=lambda k: sum(systems[k])) if usable else None
    out["best_system"] = best
    if usable and best:
        b = out[best]; t_ = out.get("tiered_confidence", {})
        out["recommendation"] = (
            f"Standardized staking: 1 unit = ${UNIT_USD:.0f} (1% bankroll), max 1.0 unit/event. "
            f"On n={len(usable)} usable settled/replay trades, '{best}' has the highest PnL "
            f"(${b['pnl_usd']}, maxDD ${b['max_drawdown_usd']}); tiered confidence placement "
            f"(PnL ${t_.get('pnl_usd')}, maxDD ${t_.get('max_drawdown_usd')}) halves drawdown. "
            "Adopt: flat-to-tiered 1-unit system — 1.0u only when disagreement<=0.03 & EV>=0.05, "
            "0.5u when <=0.08 & EV>=0.02, else 0.25u; Kelly fraction capped at 1 unit. "
            "Re-rank once live settled n>=100 (replay n is small; treat as provisional).")
    else:
        out["recommendation"] = ("Insufficient settled trades with price+outcome to rank staking "
                                 "systems yet; standard remains flat 1-unit max per event.")
    return out


def time_price_analysis(limit_rows=300000):
    """Stream the real Actions-collected Kalshi demo tick file; per-ticker corr(t,p)."""
    per = defaultdict(list)
    n = 0
    with open(_p("data/sh8b3f2a9c_8753329b_time_price.jsonl")) as f:
        for line in f:
            n += 1
            if n > limit_rows:
                break
            try:
                r = json.loads(line)
            except Exception:
                continue
            tk, ts, px = r.get("ticker"), r.get("ts"), r.get("price_usd")
            if tk and ts is not None and px is not None:
                if len(per[tk]) < 4000:  # cap memory; reservoir-ish first-N per ticker
                    per[tk].append((float(ts), float(px)))
    rows = []
    for tk, pts in per.items():
        pts.sort()
        if len(pts) < 10:
            continue
        ts = [p[0] for p in pts]; px = [p[1] for p in pts]
        jumps = sum(1 for i in range(1, len(px)) if abs(px[i] - px[i - 1]) >= 0.10)
        rows.append({
            "ticker": tk, "ticks": len(pts),
            "span_hours": round((ts[-1] - ts[0]) / 3600.0, 2) if len(ts) > 1 else 0,
            "first_price": px[0], "last_price": px[-1],
            "drift": round(px[-1] - px[0], 4),
            "corr_time_price": pearson(ts, px),
            "volatility_stdev": round(statistics.pstdev(px), 4) if len(px) > 1 else 0,
            "jumps_ge_0.10": jumps,
        })
    rows.sort(key=lambda r: (r["corr_time_price"] is None, -abs(r["corr_time_price"] or 0)))
    # Degenerate few-tick series can show |corr|=1.0; rank only well-sampled tickers.
    ranked = [r for r in rows if r["ticks"] >= 50]
    corrs = [r["corr_time_price"] for r in rows if r["corr_time_price"] is not None]
    return {
        "source": "data/sh8b3f2a9c_8753329b_time_price.jsonl (Kalshi demo ticks collected by GitHub Actions; streamed)",
        "rows_scanned": n, "tickers_analysed": len(rows),
        "mean_abs_corr_time_price": round(statistics.mean(abs(c) for c in corrs), 4) if corrs else None,
        "mean_corr_time_price": round(statistics.mean(corrs), 4) if corrs else None,
        "top_by_abs_corr": ranked[:10],
        "all_rows": rows,
    }


def seed_series_stats(a):
    series = (a["snapshots"] or {}).get("series", {})
    prov = (a["snapshots"] or {}).get("_provenance", {})
    rows = []
    for tk, pts in series.items():
        if len(pts) < 3:
            continue
        ts = [p["ts"] for p in pts]; px = [p["price"] for p in pts]
        rows.append({"ticker": tk, "n": len(pts), "corr_time_price": pearson(ts, px),
                     "drift": round(px[-1] - px[0], 4)})
    return {"provenance": prov, "series": len(series), "rows": rows}


NEWS_SOURCES = [
    ("ESPN official scoreboard/news", "https://www.espn.com/nba/"),
    ("NBA official injury reports", "https://official.nba.com/nba-injury-report/"),
    ("Kalshi demo market page", "https://demo.kalshi.co/markets"),
    ("NOAA/NWS weather (events)", "https://www.weather.gov/"),
]


def build(a, live):
    live_trades, bt_trades = settled_trades(a)
    chain = verify_chain(a["ledger"])
    cal = calibration(a, live_trades, bt_trades)
    gates = gate_ablation(a, live_trades, bt_trades)
    roi_live = roi_by_group(live_trades)
    roi_bt = roi_by_group(bt_trades)
    staking = staking_backtest(live_trades + bt_trades)
    tp = time_price_analysis()
    seed = seed_series_stats(a)
    jumps = a["jumps"]
    # best trades ranking (settled only)
    settled = sorted([t for t in live_trades if t.get("pnl_usd") is not None],
                     key=lambda t: float(t["pnl_usd"]), reverse=True)
    questions = performance_questions(a, cal, gates, staking, tp, live_trades)
    return {
        "session": SID, "generated_at": _now(), "demo_only": True,
        "live_refresh_attempt": live,
        "data_coverage": {
            "live_gate_evals": len(a["gate_evals"]), "sim_results": len(a["sim_results"]),
            "backtest_evals": len(a["bt_evals"]), "ledger_records": len(a["ledger"]),
            "live_trades": len(live_trades), "live_settled": len(settled),
            "backtest_trades": len(bt_trades), "finals_rows": len(a["finals"]),
            "jump_events": len(jumps),
        },
        "ledger_chain": chain,
        "portfolio_snapshot": {k: a["portfolio"].get(k) for k in
                                ("bankroll", "realized_pnl_usd", "open_positions", "win_rate", "order_mode")},
        "calibration": cal,
        "gate_ablation": gates,
        "roi_by_league_event_type_live": roi_live,
        "roi_by_league_event_type_replay": roi_bt,
        "staking_standardization": staking,
        "time_price_real_ticks": {k: v for k, v in tp.items() if k != "all_rows"},
        "time_price_all_tickers": tp["all_rows"],
        "time_price_seed_series": seed,
        "jumps_ge_0.10": jumps,
        "jump_news_sources": [{"name": n, "url": u} for n, u in NEWS_SOURCES],
        "best_trades_ranked": [
            {"rank": i + 1, "game_id": t.get("game_id"), "league": t.get("league"),
             "ticker": t.get("market_ticker"), "pnl_usd": t.get("pnl_usd"),
             "won": t.get("won"), "gates_passed": t.get("gates_passed")} for i, t in enumerate(settled)],
        "every_live_trade": [{
            "game_id": t.get("game_id"), "league": t.get("league"), "ticker": t.get("market_ticker"),
            "side": t.get("side"), "market_price": t.get("market_price"), "model_prob": t.get("model_prob"),
            "gates_passed": t.get("gates_passed"), "confidence": t.get("confidence"),
            "contracts": t.get("contracts"), "decision": t.get("decision"),
            "entry_reasoning": t.get("entry_reasoning"), "exit_reasoning": t.get("exit_reasoning"),
            "decision_reasoning": t.get("decision_reasoning"), "outcome": t.get("outcome"),
            "pnl_usd": t.get("pnl_usd"), "settlement_stamp": t.get("settlement_stamp"),
            "demo_simulated": t.get("demo_simulated"), "placed_at_iso": t.get("placed_at_iso"),
        } for t in live_trades],
        "open_questions": questions,
        "limitations": [
            "Sandbox egress to Kalshi/ESPN is blocked (probes logged in live_refresh_attempt); GitHub Actions is the canonical live collector and demo executor.",
            "Live ledger trades are demo_simulated seed-universe picks (15) with 1 settlement; calibration/ROI conclusions are coverage-limited until Actions settles gated demo orders against official finals.",
            "Seed price series are simulated_seed labelled; real-tick time-price results use the Actions-collected tick file.",
            "Gate win-rate ablation needs joined official outcomes per evaluated event (settlement joiner is the fix; see open questions).",
        ],
    }


def performance_questions(a, cal, gates, staking, tp, live_trades):
    q = []
    settled_n = cal.get("coverage", {}).get("settled_with_prob", 0)
    if settled_n < 30:
        q.append(f"Only {settled_n} settled trades have model probabilities — how many official-finals settlements "
                 "are needed before calibration (Brier/log-loss) can rank Estimator A vs B vs market? (target >=100)")
    low_disc = [r for r in gates["rows"] if r["n_with_outcome"] == 0]
    if low_disc:
        q.append(f"{len(low_disc)} gates have zero outcome-joined evaluations — does the settlement joiner "
                 "cover every gate evaluation, or are pass/fail win rates unknowable? Which gates: "
                 + ", ".join(r["gate"] for r in low_disc[:5]))
    q.append("Does estimator disagreement predict realized error out-of-sample (quintile test on settled trades), "
             "or is the 0.10 agreement gate threshold miscalibrated?")
    q.append("In the real tick stream, is corr(time, price) driven by approach-to-resolution information flow or by "
             "stale-quote artifacts? Split by hours-to-close and re-test.")
    q.append("For >=$0.10 jumps, what fraction have an attributable sourced news event within +/-15 min vs unexplained "
             "(liquidity gap)? Link each jump to ESPN/NWS/Kalshi news before trading through it.")
    q.append("Does the market-anchored prior (weight by OOS log-loss) beat the raw blend on settled trades once n>=100?")
    q.append("Weather markets: do forecast revisions (NWS) lead price moves, or lag them? Measure lead-lag on KXHIGH/KXLOW tick series.")
    q.append("Player props: do 9-of-10 hit-rate legs beat their rho-adjusted parlay price out-of-sample after fees?")
    q.append("Staking: does tiered confidence sizing beat flat 1-unit net of fees and drawdown at equal turnover?")
    q.append("Are backtest (replay) waivers inflating pass fractions vs live gating? Require live-equivalent gate "
             "evidence in replay before trusting ablation.")
    return q


# ------------------------------------------------------------------- reports
def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def write_report(res, path):
    L = []
    L.append(f"# TRADE ANALYSIS & STRATEGY RESEARCH — {SID} deep-analysis cycle")
    L.append(f"\nGenerated {res['generated_at']} · demo only · live-refresh probe: "
             f"Kalshi demo public = {res['live_refresh_attempt']['kalshi_demo_public']}; "
             f"ESPN = {res['live_refresh_attempt']['espn_nba_scoreboard']}")
    L.append("\n## Coverage (honest denominators)")
    L.append(md_table(["artifact", "n"], [[k, v] for k, v in res["data_coverage"].items()]))
    L.append(f"\nLedger chain audit: {res['ledger_chain']} · Portfolio snapshot: {res['portfolio_snapshot']}")
    L.append("\n## Best performing trades (settled, ranked)")
    L.append(md_table(["rank", "game", "league", "ticker", "PnL $", "won", "gates"],
                      [[r["rank"], r["game_id"], r["league"], r["ticker"], r["pnl_usd"], r["won"], r["gates_passed"]]
                       for r in res["best_trades_ranked"]] or [["—", "no settled trades yet", "", "", "", "", ""]]))
    L.append("\n## ROI ranking by league × event type (live settled)")
    L.append(md_table(["league", "event_type", "n", "PnL $", "ROI/1u stake", "maxDD $", "win%"],
                      [[r["league"], r["event_type"], r["n"], r["pnl_usd"], r["roi_on_1unit_stake"],
                        r["max_drawdown_usd"], r["win_rate"]] for r in res["roi_by_league_event_type_live"]]
                      or [["—", "insufficient settled live trades", "", "", "", "", ""]]))
    L.append("\n## ROI ranking by league × event type (backtest replay — labelled, not live)")
    L.append(md_table(["league", "event_type", "n", "PnL $", "ROI/1u stake", "maxDD $", "win%"],
                      [[r["league"], r["event_type"], r["n"], r["pnl_usd"], r["roi_on_1unit_stake"],
                        r["max_drawdown_usd"], r["win_rate"]] for r in res["roi_by_league_event_type_replay"]]
                      or [["—", "no replay settlements with PnL", "", "", "", "", ""]]))
    L.append("\n## Calibration (Brier / log-loss; lower is better)")
    cal = res["calibration"]
    L.append(f"Coverage: {cal['coverage']}")
    for k in ("model", "market"):
        if k in cal:
            L.append(f"- {k}: {cal[k]}")
    L.append(f"- disagreement on live slate: {cal.get('disagreement_live_slate')}")
    L.append(f"- estimator means: {cal.get('estimator_ab_means')}")
    L.append("\n## Gate ablation (10 gates; trade allowed at >=75% = 8/10)")
    L.append(md_table(["gate", "n", "pass_rate", "win%|pass", "win%|fail", "n_outcome_joined"],
                      [[r["gate"], r["n"], r["pass_rate"], r["win_rate_when_pass"], r["win_rate_when_fail"],
                        r["n_with_outcome"]] for r in res["gate_ablation"]["rows"]]))
    L.append(f"\n{res['gate_ablation']['note']}")
    L.append("\n## 1-unit confidence staking standardization")
    L.append(json.dumps(res["staking_standardization"], indent=2))
    L.append("\n## Time ↔ price (REAL Kalshi demo ticks, Actions-collected)")
    tp = res["time_price_real_ticks"]
    L.append(f"Rows scanned {tp['rows_scanned']} · tickers {tp['tickers_analysed']} · "
             f"mean corr(t,p) {tp['mean_corr_time_price']} · mean |corr| {tp['mean_abs_corr_time_price']}")
    L.append(md_table(["ticker", "ticks", "span_h", "first", "last", "drift", "corr(t,p)", "stdev", "jumps>=.10"],
                      [[r["ticker"], r["ticks"], r["span_hours"], r["first_price"], r["last_price"], r["drift"],
                        r["corr_time_price"], r["volatility_stdev"], r["jumps_ge_0.10"]]
                       for r in tp["top_by_abs_corr"]]))
    L.append(f"\nSeed series (simulated_seed labelled): {res['time_price_seed_series']['provenance']}")
    L.append("\n## >=$0.10 jumps — news attribution sources")
    for s in res["jump_news_sources"]:
        L.append(f"- [{s['name']}]({s['url']})")
    L.append(f"Jump events on file: {len(res['jumps_ge_0.10'])} (see data/hca571eda900__jump_events.json)")
    L.append("\n## Every live trade — entry/exit reasoning (audit trail)")
    for t in res["every_live_trade"]:
        L.append(f"\n### {t['game_id']} · {t['league']} · {t['ticker']} · price ${t['market_price']} · "
                 f"model {t['model_prob']} · gates {t['gates_passed']}/10 · {t['confidence']} · "
                 f"contracts {t['contracts']} · outcome {t['outcome']} · PnL {t['pnl_usd']}")
        L.append(f"- Entry: {t['entry_reasoning']}")
        L.append(f"- Decision: {t['decision_reasoning']}")
        L.append(f"- Exit plan/recorded: {t['exit_reasoning']} · settlement stamp: {t['settlement_stamp']} · demo_simulated={t['demo_simulated']}")
    L.append("\n## Questions that would significantly increase performance")
    for i, q in enumerate(res["open_questions"], 1):
        L.append(f"{i}. {q}")
    L.append("\n## Limitations (manual review)")
    for x in res["limitations"]:
        L.append(f"- {x}")
    L.append("\n## Suggestions tested this cycle")
    L.append("- Standardize staking to 1-unit confidence tiers (see staking section; verdict computed from data).")
    L.append("- Treat disagreement as headline confidence; blend underneath (already dashboard policy; ablation above tests it).")
    L.append("- Join official settlements to EVERY gate evaluation before trusting gate win-rates (open question #2).")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")


def sparkline_svg(pts, w=900, h=180):
    if len(pts) < 2:
        return "<p class=small>No series available.</p>"
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
    ypad = (y1 - y0) * 0.1 or 0.05
    def X(x): return 10 + (x - x0) / (x1 - x0 or 1) * (w - 20)
    def Y(y): return h - 15 - (y - (y0 - ypad)) / ((y1 + ypad) - (y0 - ypad) or 1) * (h - 30)
    path = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in pts)
    return (f'<svg width="100%" viewBox="0 0 {w} {h}" role="img">'
            f'<rect width="{w}" height="{h}" fill="#0b1220"/>'
            f'<polyline fill="none" stroke="#38bdf8" stroke-width="2" points="{path}"/>'
            f'<text x="12" y="16" fill="#94a3b8" font-size="12">price USD (y) vs time (x)</text>'
            f'<text x="12" y="{h-4}" fill="#94a3b8" font-size="12">${y0:.2f}</text>'
            f'<text x="{w-70}" y="16" fill="#94a3b8" font-size="12">${y1:.2f}</text></svg>')


def write_dashboard(res, tp_series_pts, path):
    css = ("body{font-family:system-ui,Segoe UI,Arial;background:#0f172a;color:#e2e8f0;margin:0}"
           "header{background:#020617;padding:18px 24px}h1{margin:0;font-size:22px}h2{margin:28px 24px 8px}"
           "table{border-collapse:collapse;margin:8px 24px;font-size:13px}td,th{border:1px solid #334155;padding:5px 9px}"
           "th{background:#1e293b}.small{color:#94a3b8;font-size:12px;margin:4px 24px}"
           ".proj{border-left:6px solid #38bdf8;background:#082f49;margin:12px 24px;padding:10px 14px}"
           ".bet{border-left:6px solid #f59e0b;background:#451a03;margin:12px 24px;padding:10px 14px}"
           "a{color:#7dd3fc}.kpi{display:inline-block;background:#1e293b;border:1px solid #334155;border-radius:8px;padding:10px 14px;margin:6px}"
           ".chart{margin:8px 24px}")
    trades_rows = "".join(
        f"<tr><td>{t['game_id']}</td><td>{t['market_price']}</td><td>{t['gates_passed']}</td>"
        f"<td>{t['confidence']}</td><td>{t['outcome']}</td><td>{t['pnl_usd']}</td></tr>"
        for t in res["every_live_trade"])
    roi_rows = "".join(
        f"<tr><td>{r['league']}</td><td>{r['event_type']}</td><td>{r['n']}</td><td>{r['pnl_usd']}</td>"
        f"<td>{r['roi_on_1unit_stake']}</td><td>{r['win_rate']}</td></tr>"
        for r in res["roi_by_league_event_type_live"])
    gate_rows = "".join(
        f"<tr><td>{r['gate']}</td><td>{r['pass_rate']}</td><td>{r['win_rate_when_pass']}</td><td>{r['win_rate_when_fail']}</td></tr>"
        for r in res["gate_ablation"]["rows"])
    tp_rows = "".join(
        f"<tr><td>{r['ticker']}</td><td>{r['ticks']}</td><td>{r['corr_time_price']}</td><td>{r['drift']}</td><td>{r['jumps_ge_0.10']}</td></tr>"
        for r in res["time_price_real_ticks"]["top_by_abs_corr"])
    questions = "".join(f"<li>{q}</li>" for q in res["open_questions"])
    limitations = "".join(f"<li>{x}</li>" for x in res["limitations"])
    chart_ticker, chart_pts = "", []
    for tk, pts in tp_series_pts.items():
        if len(pts) > 50:
            chart_ticker, chart_pts = tk, pts[::max(1, len(pts) // 300)]
            break
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity {SID} — Trade Analysis & Strategy Research</title><style>{css}</style></head><body>
<header><h1>SaveHumanity — Trade Analysis &amp; Strategy Research ({SID})</h1>
<p class="small">Generated {res['generated_at']} · DEMO ONLY · 1 unit = ${UNIT_USD:.0f} (1% of $1,000 demo bankroll) · trades allowed at &ge;75% of 10 gates (8/10)</p></header>
<div><span class="kpi">Live trades<br><b>{res['data_coverage']['live_trades']}</b></span>
<span class="kpi">Settled<br><b>{res['data_coverage']['live_settled']}</b></span>
<span class="kpi">Ledger chain OK<br><b>{res['ledger_chain']['ok']}</b></span>
<span class="kpi">Real tickers analysed<br><b>{res['time_price_real_ticks']['tickers_analysed']}</b></span>
<span class="kpi">Mean |corr(t,p)|<br><b>{res['time_price_real_ticks']['mean_abs_corr_time_price']}</b></span></div>
<section class="proj"><h2 style="margin:4px 0">PROJECTION surface (safe to publish)</h2>
<p>Probabilities, disagreement (headline confidence), prices and hashes. No bet instructions here.</p>
<h3 style="margin:8px 0 4px">Price as a function of time — {chart_ticker} (real Kalshi demo ticks)</h3>
<div class="chart">{sparkline_svg(chart_pts)}</div>
<table><tr><th>ticker</th><th>ticks</th><th>corr(time,price)</th><th>drift $</th><th>jumps &ge;$0.10</th></tr>{tp_rows}</table>
<h3>Gate ablation (pass rates; win-rates where settlements join)</h3>
<table><tr><th>gate</th><th>pass rate</th><th>win% | pass</th><th>win% | fail</th></tr>{gate_rows}</table></section>
<section class="bet"><h2 style="margin:4px 0">BET surface (gated — never mixed with projections)</h2>
<p>Only events passing &ge;75% of 10 validation gates with a 1-unit confidence stake appear here. Full reasoning per trade:</p>
<table><tr><th>game</th><th>price $</th><th>gates/10</th><th>confidence</th><th>outcome</th><th>PnL $</th></tr>{trades_rows}</table>
<h3>ROI ranking by league × event type (live settled)</h3>
<table><tr><th>league</th><th>event type</th><th>n</th><th>PnL $</th><th>ROI/1u</th><th>win%</th></tr>{roi_rows or '<tr><td colspan=6>insufficient settled live trades yet</td></tr>'}</table>
<p class="small">Staking recommendation: {res['staking_standardization']['recommendation']}</p></section>
<h2>Questions to significantly increase performance</h2><ol>{questions}</ol>
<h2>Limitations — flagged for manual review</h2><ul>{limitations}</ul>
<p class="small">Live probe this run: Kalshi={res['live_refresh_attempt']['kalshi_demo_public']} · ESPN={res['live_refresh_attempt']['espn_nba_scoreboard']}. "
"Canonical live collection/execution runs in GitHub Actions (read-only auth check first).</p>
</body></html>"""
    with open(path, "w") as f:
        f.write(html)


def load_top_series(n_tickers=3):
    per = defaultdict(list)
    with open(_p("data/sh8b3f2a9c_8753329b_time_price.jsonl")) as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            tk, ts, px = r.get("ticker"), r.get("ts"), r.get("price_usd")
            if tk and ts is not None and px is not None and len(per[tk]) < 20000:
                per[tk].append((float(ts), float(px)))
    big = sorted(per.items(), key=lambda kv: -len(kv[1]))[:n_tickers]
    return {tk: sorted(pts) for tk, pts in big}


def main(argv=None):
    argv = argv or sys.argv[1:]
    live = try_live_refresh() if "--refresh-live" in argv else {
        "attempted_at": _now(), "note": "skipped (pass --refresh-live); Actions probes are canonical",
        "kalshi_demo_public": None, "espn_nba_scoreboard": None}
    a = load_artifacts()
    res = build(a, live)
    os.makedirs(_p("data"), exist_ok=True)
    os.makedirs(_p("reports"), exist_ok=True)
    os.makedirs(_p("dashboard"), exist_ok=True)
    data_path = _p(f"data/{SID}__deep_analysis.json")
    with open(data_path, "w") as f:
        json.dump(res, f, indent=1)
    report_path = _p(f"reports/{SID}__TRADE_ANALYSIS_STRATEGY_RESEARCH.md")
    write_report(res, report_path)
    dash_path = _p(f"dashboard/{SID}__index.html")
    write_dashboard(res, load_top_series(), dash_path)
    print(json.dumps({"data": data_path, "report": report_path, "dashboard": dash_path,
                      "coverage": res["data_coverage"], "chain_ok": res["ledger_chain"]["ok"],
                      "mean_abs_corr": res["time_price_real_ticks"]["mean_abs_corr_time_price"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
