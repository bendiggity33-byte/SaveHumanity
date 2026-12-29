"""Category research cycle: coverage audit, projections, walk-forward
backtest, gate-configuration sweep (session sh_dc830b0c, 2026-12-29).

Directive coverage: weather, culture, elections/politics, mentions, crypto,
economics, finance, commodities, companies, tech/science — each with its own
estimator family (``category_models``), frozen strategy id, and independent
performance measurement. Sports categories stay with market_slate/simulation.

Honesty rules enforced here:
* This runner is RESEARCH-ONLY: gates are evaluated with
  ``execution_ready=False``, so RISK_LIMITS fails by construction and no
  signal emitted here can become a BET or an order. A separate
  *counterfactual* column (execution-ready hypothetical) is reported for the
  gate-configuration sweep and labelled model-implied, never realized ROI.
* Realized ROI comes only from settled demo trades (``leaderboard`` /
  ``gate_tournament``). Category projections have no settlements joined yet:
  stored ``market_resolutions`` overlap ``price_ticks`` for only a handful of
  tickers, so a price-entry backtest on resolutions would be lookahead. That
  gap is measured and flagged, not papered over.
* The walk-forward test uses stored ticks only: fit on the first half of each
  ticker's series, predict the terminal observed price, score MAE against
  persistence and window-mean baselines. Terminal price is not settlement.

CLI:
    python -m savehumanity.category_research --db data/savehumanity.db \
        --out-md reports/CATEGORY_RESEARCH__sh-dc830b0c.md \
        --out-json data/category_research__sh-dc830b0c.json [--no-emit]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import time
from collections import defaultdict
from pathlib import Path

from .category_models import (CATEGORY_STRATEGIES, base_rate_estimate,
                              estimate_ev, poll_estimate,
                              price_dynamics_estimate, weather_estimate)
from .config import Config
from .price_tracker import is_live_book, live_book_mid, usable_yes_price
from .staking import confidence_tier_units
from .validation import decision_from_gates, evaluate_market_gates, market_provenance
from .weather import parse_weather_title

SPORT_CATEGORIES = {"NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
                    "NCAA Women's Basketball", "NHL", "Soccer", "Esports",
                    "Baseball", "Tennis", "Cricket", "Intl Basketball",
                    "Intl Hockey"}


def _age_h(ts: float | None, now_ts: float) -> float:
    if ts is None:
        return float("inf")
    age = (now_ts - float(ts)) / 3600.0
    return age if math.isfinite(age) and age >= 0 else float("inf")


def coverage_audit(conn, now_ts: float) -> dict:
    """Per-category market/tick/resolution coverage from the canonical DB."""
    cats: dict[str, dict] = {}
    tick_counts = {r[0]: r[1] for r in conn.execute(
        "SELECT ticker, COUNT(*) FROM price_ticks GROUP BY ticker")}
    res_by_cat: dict[str, dict] = defaultdict(lambda: {"n": 0, "yes": 0, "with_ticks": 0})
    for row in conn.execute("SELECT ticker, category, result FROM market_resolutions"):
        c = res_by_cat[row["category"] or "Other"]
        c["n"] += 1
        c["yes"] += 1 if row["result"] == "yes" else 0
        c["with_ticks"] += 1 if row["ticker"] in tick_counts else 0
    for row in conn.execute(
            "SELECT ticker, category, yes_bid, yes_ask, open_interest, close_time "
            "FROM markets"):
        cat = row["category"] or "Other"
        c = cats.setdefault(cat, {"category": cat, "n_markets": 0, "live_book": 0,
                                  "dead_book": 0, "n_with_ticks": 0, "ticks": 0,
                                  "open_interest_sum": 0})
        c["n_markets"] += 1
        if is_live_book(row["yes_bid"], row["yes_ask"]):
            c["live_book"] += 1
        else:
            c["dead_book"] += 1
        n_ticks = tick_counts.get(row["ticker"], 0)
        c["ticks"] += n_ticks
        c["n_with_ticks"] += 1 if n_ticks else 0
        c["open_interest_sum"] += int(row["open_interest"] or 0)
    for cat, c in cats.items():
        r = res_by_cat.get(cat, {"n": 0, "yes": 0, "with_ticks": 0})
        c["resolutions"] = r["n"]
        c["resolution_yes_rate"] = round(r["yes"] / r["n"], 4) if r["n"] else None
        c["resolutions_with_ticks"] = r["with_ticks"]
        c["live_fraction"] = round(c["live_book"] / c["n_markets"], 4) if c["n_markets"] else 0.0
    return dict(sorted(cats.items(), key=lambda kv: -kv[1]["n_markets"]))


def _tick_series(conn, ticker: str) -> list[tuple[float, float]]:
    rows = conn.execute(
        "SELECT ts, yes_bid, yes_ask, yes_mid, last_price FROM price_ticks "
        "WHERE ticker=? ORDER BY ts", (ticker,)).fetchall()
    out = []
    for r in rows:
        px, _src = usable_yes_price(r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"])
        if px is not None:
            out.append((float(r["ts"]), float(px)))
    return out


def _parse_close(close_time: str | None) -> float | None:
    if not close_time:
        return None
    try:
        from datetime import datetime, timezone
        dt = datetime.fromisoformat(str(close_time).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError):
        return None


def _series_resolution_counts(conn) -> tuple[dict, dict]:
    by_series: dict[str, tuple[int, int]] = {}
    by_cat: dict[str, tuple[int, int]] = {}
    for row in conn.execute("SELECT series_ticker, category, result FROM market_resolutions"):
        s = by_series.get(row["series_ticker"], (0, 0))
        by_series[row["series_ticker"]] = (s[0] + (1 if row["result"] == "yes" else 0), s[1] + 1)
        c = by_cat.get(row["category"], (0, 0))
        by_cat[row["category"]] = (c[0] + (1 if row["result"] == "yes" else 0), c[1] + 1)
    return by_series, by_cat


_POLL_TITLE_HINTS = ("approval", "approve", "election", "will win", "president")


def build_projections(conn, cfg: Config, now_ts: float, *, limit_markets: int | None = None) -> dict:
    """Score every live-book category market that has usable model inputs.

    Returns projections (with gates), per-family counts, and skip reasons.
    Deterministic order (ticker) so reruns are comparable.
    """
    by_series, by_cat = _series_resolution_counts(conn)
    forecasts: dict[str, dict] = {}
    for row in conn.execute(
            "SELECT ticker, forecast_value, source, ts FROM weather_revisions ORDER BY ts"):
        forecasts[row["ticker"]] = {"value": float(row["forecast_value"]),
                                    "source": row["source"], "ts": float(row["ts"])}
    open_cost = conn.execute(
        "SELECT COALESCE(SUM(contracts*price_usd),0) FROM trades "
        "WHERE source='kalshi_demo' AND status NOT IN ('closed','settled')").fetchone()[0]
    if limit_markets:
        markets = conn.execute(
            "SELECT * FROM markets ORDER BY category, ticker LIMIT ?",
            (limit_markets,)).fetchall()
    else:
        markets = conn.execute(
            "SELECT * FROM markets ORDER BY category, ticker").fetchall()
    projections, skip = [], defaultdict(int)
    for m in markets:
        market = dict(m)
        cat = market.get("category") or "Other"
        if cat not in CATEGORY_STRATEGIES:
            skip["sport_or_unmapped_category"] += 1
            continue
        family, strategy_id = CATEGORY_STRATEGIES[cat]
        if not is_live_book(market.get("yes_bid"), market.get("yes_ask")):
            skip["dead_book"] += 1
            continue
        ask = market.get("yes_ask")
        if ask is None or not (0.0 < float(ask) < 1.0):
            skip["no_executable_ask"] += 1
            continue
        close_ts = _parse_close(market.get("close_time"))
        ticks = _tick_series(conn, market["ticker"]) if family == "price_dyn" else []
        est = None
        input_age_h = float("inf")
        if family == "weather":
            parsed = parse_weather_title(market.get("title"))
            fc = forecasts.get(market["ticker"])
            if parsed is None:
                skip["weather_title_unparsed"] += 1
                continue
            if fc is None:
                skip["weather_no_forecast_revision"] += 1
                continue
            lead_days = 0.0
            if close_ts:
                lead_days = max(0.0, (close_ts - now_ts) / 86400.0)
            est = weather_estimate(
                fc["value"], threshold=parsed["threshold"],
                threshold_hi=parsed["threshold_hi"], direction=parsed["direction"],
                lead_days=lead_days, forecast_source=fc["source"],
                forecast_ts=fc["ts"], cfg=cfg)
            input_age_h = _age_h(fc["ts"], now_ts)
        elif family == "price_dyn":
            # Research projections allow >=12 ticks; the frozen emitting
            # threshold is 20 (prereg SH-CAT-005/006/007), enforced below by
            # overriding cf_decision and flagging evidence.
            est = price_dynamics_estimate(ticks, close_ts=close_ts, now_ts=now_ts,
                                          min_ticks=12, cfg=cfg)
            if est is not None and est.get("p_final") is not None:
                est["evidence"]["below_prereg_min_ticks_20"] = int(est["evidence"].get("n_ticks_used", 0)) < 20
            if ticks:
                input_age_h = _age_h(ticks[-1][0], now_ts)
        elif family == "poll":
            title = (market.get("title") or "").lower()
            if not any(h in title for h in _POLL_TITLE_HINTS):
                skip["poll_no_poll_input"] += 1
                continue
            # No poll feed is stored yet: record the gap, never invent a poll.
            skip["poll_no_poll_input"] += 1
            continue
        elif family == "base_rate":
            s_yes, s_n = by_series.get(market.get("series_ticker"), (0, 0))
            c_yes, c_n = by_cat.get(cat, (0, 0))
            est = base_rate_estimate(s_yes, s_n, c_yes, c_n, cfg=cfg)
            latest_res = conn.execute(
                "SELECT MAX(retrieved_at) FROM market_resolutions WHERE category=?",
                (cat,)).fetchone()[0]
            input_age_h = _age_h(latest_res, now_ts)
        if est is None or est["p_final"] is None:
            skip[f"{family}_no_estimate"] += 1
            continue
        p_final = float(est["p_final"])
        dis = est["disagreement"]
        ev = estimate_ev(p_final, float(ask), cfg)
        prov_ok, prov_reasons = market_provenance(conn, market)
        tier = confidence_tier_units(
            p_final=p_final, price_usd=float(ask),
            disagreement=float(dis) if dis is not None else 0.5,
            ev_usd=ev if ev is not None else 0.0, cfg=cfg)
        planned_cost = tier["units"] * cfg.unit_usd
        exposure_after = (float(open_cost or 0.0) + planned_cost) / max(cfg.bankroll_usd, 1.0)
        common = dict(
            cfg=cfg,
            market_age_hours=_age_h(market.get("retrieved_at"), now_ts),
            ratings_age_hours=input_age_h,
            provenance_ok=prov_ok, provenance_reasons=prov_reasons,
            edge_prob=p_final - float(ask),
            ev_usd=float(ev) if ev is not None else -1.0,
            disagreement=float(dis) if dis is not None else 1.0,
            n_sims=est["n_sims"],
            mc_stderr=float(est["mc_stderr"]) if est["mc_stderr"] is not None else 1.0,
            spreads_usd=[(float(ask) - float(market["yes_bid"]))
                         if market.get("yes_bid") is not None else None],
            open_interests=[market.get("open_interest")],
            event_integrity=(False, "single-leg category contract; two-leg market-slate integrity N/A (flagged for owner profile decision)"),
            exposure_after_fraction=exposure_after,
            units_planned=float(tier["units"]),
            units_used_today=0,
            duplicate_open_order=False,
            demo_only=True,
            entry_price_usd=float(ask),
        )
        gates = evaluate_market_gates(execution_ready=False, **common)
        dec = decision_from_gates(gates, cfg, hard_gates=cfg.market_hard_gates)
        gates_cf = evaluate_market_gates(execution_ready=True, **common)
        dec_cf = decision_from_gates(gates_cf, cfg, hard_gates=cfg.market_hard_gates)
        if est["evidence"].get("below_prereg_min_ticks_20"):
            dec_cf = {**dec_cf, "decision": "REJECT",
                      "reason": dec_cf["reason"] + "; below frozen prereg min_ticks=20 (research projection only)"}
        projections.append({
            "ticker": market["ticker"], "category": cat, "family": family,
            "strategy_id": strategy_id, "title": market.get("title"),
            "p_a": est["p_a"], "p_b": est["p_b"], "p_final": p_final,
            "disagreement": dis, "ask": float(ask),
            "mid": live_book_mid(market.get("yes_bid"), market.get("yes_ask")),
            "ev_per_contract": ev, "planned_units_cf": tier["units"],
            "tier_cf": tier["tier"], "evidence": est["evidence"],
            "gates_passed": dec["n_pass"], "decision": dec["decision"],
            "decision_reason": dec["reason"],
            "cf_gates_passed": dec_cf["n_pass"], "cf_decision": dec_cf["decision"],
            "failed_gates": [g["gate_name"] for g in gates if not g["passed"]],
            "gates": gates,
            "close_time": market.get("close_time"),
            "open_interest": market.get("open_interest"),
        })
    return {"projections": projections, "skip_reasons": dict(skip)}


def walk_forward_price_backtest(conn, cfg: Config, *, min_ticks: int = 16) -> dict:
    """Fit price-dynamics on tick first halves; predict terminal price.

    Outcome = last observed usable price (NOT settlement). Baselines:
    persistence (last first-half price) and first-half window mean.
    """
    tickers = [r[0] for r in conn.execute(
        "SELECT ticker FROM price_ticks GROUP BY ticker HAVING COUNT(*)>=? ORDER BY ticker",
        (min_ticks,))]
    cat_of = {r[0]: (r[1] or "Other") for r in conn.execute("SELECT ticker, category FROM markets")}
    per_cat: dict[str, dict] = defaultdict(lambda: {
        "n": 0, "mae_persist": [], "mae_mean": [], "mae_blend": [], "mae_a": [], "mae_b": []})
    rows_out = []
    for ticker in tickers:
        series = _tick_series(conn, ticker)
        if len(series) < min_ticks:
            continue
        mid = len(series) // 2
        train, final_px = series[:mid], series[-1][1]
        last_train_ts = train[-1][0]
        close_ts = series[-1][0] + 1.0  # predict to end of observed window
        est = price_dynamics_estimate(train, close_ts=close_ts, now_ts=last_train_ts,
                                      min_ticks=8, cfg=cfg)
        if est["p_final"] is None:
            continue
        cat = cat_of.get(ticker, "Other")
        agg = per_cat[cat]
        agg["n"] += 1
        agg["mae_persist"].append(abs(train[-1][1] - final_px))
        agg["mae_mean"].append(abs(statistics.fmean([p for _, p in train]) - final_px))
        agg["mae_blend"].append(abs(float(est["p_final"]) - final_px))
        if est["p_a"] is not None:
            agg["mae_a"].append(abs(float(est["p_a"]) - final_px))
        if est["p_b"] is not None:
            agg["mae_b"].append(abs(float(est["p_b"]) - final_px))
        rows_out.append({"ticker": ticker, "category": cat, "n_train": mid,
                         "final_price": final_px, "p_a": est["p_a"], "p_b": est["p_b"],
                         "p_final": est["p_final"]})
    summary = {}
    for cat, agg in per_cat.items():
        def mean(xs):
            return round(statistics.fmean(xs), 4) if xs else None
        summary[cat] = {"n_tickers": agg["n"], "mae_persistence": mean(agg["mae_persist"]),
                        "mae_window_mean": mean(agg["mae_mean"]), "mae_blend": mean(agg["mae_blend"]),
                        "mae_drift_a": mean(agg["mae_a"]), "mae_meanrev_b": mean(agg["mae_b"])}
    return {"per_category": summary, "rows": rows_out}


def gate_sweep(projections: list[dict]) -> dict:
    """Counterfactual gate-count sweep on category projections (model-implied)."""
    out = {}
    for required in range(5, 11):
        qual = [p for p in projections
                if p["cf_gates_passed"] >= required and p["cf_decision"] == "BET"]
        evs = [p["ev_per_contract"] for p in qual if p["ev_per_contract"] is not None]
        out[f">={required}/10"] = {
            "n_qualifying_cf": len(qual),
            "mean_model_implied_ev": round(statistics.fmean(evs), 4) if evs else None,
            "total_model_implied_ev_per_contract": round(sum(evs), 4) if evs else None,
            "by_category": dict(sorted(_count_by(qual, "category").items())),
        }
    by_cat: dict[str, dict] = {}
    for cat in sorted({p["category"] for p in projections}):
        sub = [p for p in projections if p["category"] == cat]
        by_cat[cat] = {
            "n_projections": len(sub),
            "n_bet_cf": sum(1 for p in sub if p["cf_decision"] == "BET"),
            "mean_gates_passed": round(statistics.fmean([p["gates_passed"] for p in sub]), 2),
            "mean_ev": round(statistics.fmean(
                [p["ev_per_contract"] for p in sub if p["ev_per_contract"] is not None]), 4)
            if any(p["ev_per_contract"] is not None for p in sub) else None,
            "top_failed_gates": _top_failed(sub),
        }
    return {"required_passes": out, "by_category": by_cat}


def _count_by(rows, key):
    counts = defaultdict(int)
    for r in rows:
        counts[r[key]] += 1
    return counts


def _top_failed(projections):
    counts = defaultdict(int)
    for p in projections:
        for g in p["failed_gates"]:
            counts[g] += 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1])[:5])


def emit_signals(conn, cfg: Config, projections: list[dict], now_ts: float) -> dict:
    """Persist projections as REJECT signals + gate rows (research book).

    Deduped: at most one signal per (strategy, ticker) per hour. Never
    creates trades and never flips decision to BET (execution_ready=False).
    """
    inserted = skipped = 0
    for p in projections:
        exists = conn.execute(
            "SELECT 1 FROM signals WHERE strategy_id=? AND ticker=? AND ts>? LIMIT 1",
            (p["strategy_id"], p["ticker"], now_ts - 3600.0)).fetchone()
        if exists:
            skipped += 1
            continue
        # Stored gate rows are exactly the research-mode rows from projection
        # build (execution_ready=False), so signals/validation_gates/audit agree.
        gates = p["gates"]
        dec = decision_from_gates(gates, cfg, hard_gates=cfg.market_hard_gates)
        reason = (f"CAT-RESEARCH {dec['reason']}; family={p['family']} pA={p['p_a']} "
                  f"pB={p['p_b']} cf_decision={p['cf_decision']} "
                  f"cf_gates={p['cf_gates_passed']}/10 (counterfactual, execution-ready hypothetical; "
                  f"model-implied EV only, no realized ROI)")
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
            "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (now_ts, f"CAT:{p['ticker']}", p["ticker"], p["strategy_id"], "yes",
             p["p_final"], p["mid"], p["ask"], p["ev_per_contract"], 0,
             dec["decision"], reason, now_ts))
        sid = cur.lastrowid
        for g in gates:
            conn.execute(
                "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                "VALUES(?,?,?,?,?)",
                (sid, g["gate_name"], 1 if g["passed"] else 0, str(g["value"]), g["detail"]))
        inserted += 1
    conn.commit()
    return {"inserted": inserted, "skipped_dedup": skipped}


def render_report(payload: dict) -> str:
    L = []
    L.append("# CATEGORY RESEARCH — weather / culture / politics / mentions / crypto / economics / finance\n")
    L.append(f"_Generated {payload['generated_at']} by `savehumanity/category_research.py` "
             f"(session sh_dc830b0c) · DB `{payload['db']}` · DEMO research only, no orders._\n")
    L.append("> **Research-only runner.** Gates evaluated with `execution_ready=False`: every emitted "
             "signal is REJECT/projection by construction. `cf_*` columns are an execution-ready "
             "*hypothetical* for gate-configuration research; EV there is model-implied at frozen "
             "probabilities, **not realized ROI**.\n")
    L.append("## 1. Coverage audit (stored demo DB)\n")
    L.append("| Category | Markets | Live book | Live frac | Tickers w/ ticks | Ticks | Resolutions | Res. YES rate | Res. w/ ticks |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for cat, c in payload["coverage"].items():
        L.append(f"| {cat} | {c['n_markets']} | {c['live_book']} | {c['live_fraction']:.0%} | "
                 f"{c['n_with_ticks']} | {c['ticks']} | {c['resolutions']} | "
                 f"{c['resolution_yes_rate'] if c['resolution_yes_rate'] is not None else '—'} | "
                 f"{c['resolutions_with_ticks']} |")
    L.append("\nDead-book share is the headline finding for most non-sports categories: a 0/100¢ book "
             "has no executable edge and fails LIQUIDITY by design.\n")
    L.append("## 2. Category projections (live-book markets with model inputs)\n")
    L.append(f"Projections emitted: **{len(payload['projections'])}** · skip reasons: "
             + ", ".join(f"{k}={v}" for k, v in sorted(payload["skip_reasons"].items())) + "\n")
    L.append("| Category | Strategy | Family | n | CF BETs | Mean gates | Mean model EV | Top failed gates |")
    L.append("|---|---|---|---:|---:|---:|---:|---|")
    for cat, s in payload["gate_sweep"]["by_category"].items():
        fam = next((p["family"] for p in payload["projections"] if p["category"] == cat), "—")
        strat = next((p["strategy_id"] for p in payload["projections"] if p["category"] == cat), "—")
        top = ", ".join(f"{k}:{v}" for k, v in s["top_failed_gates"].items()) or "—"
        L.append(f"| {cat} | `{strat}` | {fam} | {s['n_projections']} | {s['n_bet_cf']} | "
                 f"{s['mean_gates_passed']} | {s['mean_ev']} | {top} |")
    L.append("\n## 3. Gate-count sweep (counterfactual, model-implied EV — not realized ROI)\n")
    L.append("| Required | Qualifying (CF BET) | Mean EV/contract | Sum EV/contract | By category |")
    L.append("|---|---:|---:|---:|---|")
    for k, v in payload["gate_sweep"]["required_passes"].items():
        byc = ", ".join(f"{a}:{b}" for a, b in v["by_category"].items()) or "—"
        L.append(f"| {k} | {v['n_qualifying_cf']} | {v['mean_model_implied_ev']} | "
                 f"{v['total_model_implied_ev_per_contract']} | {byc} |")
    L.append("\nRealized ROI by gate count lives in `reports/STRATEGY_LEADERBOARD.md` (settled demo "
             "trades only) and the tournament in `reports/STRATEGY_LEADERBOARD__sh4b843912.md`.\n")
    L.append("## 4. Walk-forward price-dynamics backtest (ticks; terminal price, not settlement)\n")
    L.append("| Category | Tickers | MAE persistence | MAE window-mean | MAE blend | MAE drift (A) | MAE mean-rev (B) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for cat, s in sorted(payload["price_backtest"]["per_category"].items()):
        L.append(f"| {cat} | {s['n_tickers']} | {s['mae_persistence']} | {s['mae_window_mean']} | "
                 f"{s['mae_blend']} | {s['mae_drift_a']} | {s['mae_meanrev_b']} |")
    if not payload["price_backtest"]["per_category"]:
        L.append("| _(no ticker with ≥16 usable ticks)_ | | | | | | |")
    L.append("\nBlend beats persistence only if its MAE is lower in most categories; otherwise the "
             "price-dynamics family stays research-only (see SUGGESTIONS_AND_CHANGES).\n")
    L.append("## 5. Resolutions gap (flagged)\n")
    tot_res = sum(c["resolutions"] for c in payload["coverage"].values())
    tot_res_ticks = sum(c["resolutions_with_ticks"] for c in payload["coverage"].values())
    L.append(f"- Stored resolutions: **{tot_res}**; with any price ticks: **{tot_res_ticks}**. "
             "A settlement-joined price-entry backtest is therefore not yet estimable without "
             "lookahead; the live collector must accumulate ticks *before* resolution and the "
             "weekly workflow preserves them.\n"
             "- Weather actuals stored: see `WEATHER_RESEARCH.md` (seed-only until live NWS/Open-Meteo "
             "refresh runs in Actions).\n"
             "- Poll family: no poll-results feed is stored yet, so politics projections remain "
             "un-emitted (counted as `poll_no_poll_input`) rather than invented.\n")
    L.append("## 6. Top projections by model-implied EV (research only)\n")
    L.append("| Ticker | Category | p_final | Ask | EV/contract | Gates (research) | CF gates/decision |")
    L.append("|---|---|---:|---:|---:|---:|---|")
    top = sorted(payload["projections"],
                 key=lambda p: -(p["ev_per_contract"] if p["ev_per_contract"] is not None else -9))[:25]
    for p in top:
        L.append(f"| `{p['ticker']}` | {p['category']} | {p['p_final']:.3f} | {p['ask']:.2f} | "
                 f"{p['ev_per_contract'] if p['ev_per_contract'] is None else round(p['ev_per_contract'],4)} | "
                 f"{p['gates_passed']}/10 | {p['cf_gates_passed']}/10 {p['cf_decision']} |")
    return "\n".join(L) + "\n"


def run(db_path: str, emit: bool = True, out_md: str | None = None,
        out_json: str | None = None, now_ts: float | None = None) -> dict:
    from .db import connect
    cfg = Config()
    now_ts = float(now_ts if now_ts is not None else time.time())
    conn = connect(db_path)
    coverage = coverage_audit(conn, now_ts)
    built = build_projections(conn, cfg, now_ts)
    projections = built["projections"]
    backtest = walk_forward_price_backtest(conn, cfg)
    sweep = gate_sweep(projections)
    emit_info = emit_signals(conn, cfg, projections, now_ts) if emit else {"inserted": 0, "skipped_dedup": 0, "disabled": True}
    payload = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts)),
        "db": str(db_path), "coverage": coverage,
        "skip_reasons": built["skip_reasons"],
        "n_projections": len(projections),
        "projections": [{k: v for k, v in p.items()} for p in projections],
        "gate_sweep": sweep, "price_backtest": backtest, "emit": emit_info,
        "note": "Research-only: execution_ready=False for emitted signals; cf_* is counterfactual.",
    }
    if out_json:
        Path(out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(out_json).write_text(json.dumps(payload, indent=1, default=str), encoding="utf-8")
    if out_md:
        Path(out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(out_md).write_text(render_report(payload), encoding="utf-8")
    return payload


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Category research cycle (research-only, demo data)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default="reports/CATEGORY_RESEARCH__sh-dc830b0c.md")
    ap.add_argument("--out-json", default="data/category_research__sh-dc830b0c.json")
    ap.add_argument("--no-emit", action="store_true", help="do not persist projections as signals")
    args = ap.parse_args(argv)
    payload = run(args.db, emit=not args.no_emit, out_md=args.out_md, out_json=args.out_json)
    print(f"projections={payload['n_projections']} emit={payload['emit']} "
          f"skip={payload['skip_reasons']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
