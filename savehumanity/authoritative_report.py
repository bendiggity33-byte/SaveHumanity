"""Authoritative research dashboard — ONE reporting pipeline (2026-12-30).

Before this module the repo published at least five ROI surfaces
(``reports.py``, ``dashboard.py``, ``roi_rank.py``, ``signal_roi.py``,
``gate_tournament.py``) with different fee conventions, different
universes and — critically — one shared defect: the market-anchored
BLENDED probability was stored and reported as ``model_prob``, so
"model vs market" calibration partly compared the market to itself.

This module is the single authoritative pipeline. It reads the canonical
DB strictly read-only and emits one payload (JSON) + one markdown page
in which the three books are NEVER blended:

1. **Actual demo-account ROI** — ``source='kalshi_demo'`` trades only,
   settled/closed, NET of the published taker fee, with fill-evidence
   quality reported per row (see trade_accounting). Mock rows are a
   separate book and can never enter this number.
2. **Counterfactual signal ROI** — the ``signal_roi`` construction
   (1 contract at the recorded signal price, held to verified
   settlement, net fee) over ALL resolved signals, BET and REJECT
   alike. Hypothetical by construction and labelled as such.
3. **Backtest / model-implied** — ``gate_tournament`` model-implied
   expected ROI at frozen model probabilities. This ranks hypotheses;
   it is not profit and is printed under its own heading.

Plus the science the other surfaces omitted:

* independent-model-vs-market calibration (estimators A/B/C,
  independent pre-market blend, market, market-anchored blend scored
  against identical resolved outcomes; event-deduplicated;
  event-clustered bootstrap CIs; chronological walk-forward halves);
* a REALIZED gate tournament (required passes 1..10 of 10, plus the
  emitting decision, on identical resolved opportunities, with
  unique-event counts and clustered CIs) — the model-implied sweep
  alone cannot show whether a gate improves outcomes;
* per-category historical-data coverage classified from the actual DB
  (SUFFICIENT / MARGINAL / INSUFFICIENT / NO_USABLE_INPUTS) based on
  pre-close price ticks vs settlement timestamps — never fabricated;
* simulation validation status per league and the known gaps
  (margin distributions are not persisted; see LIMITATIONS);
* every accounting discrepancy trade_accounting.reconcile finds.

Empty evidence is reported as empty (n=0, verdict NO DATA). The
canonical DB currently has ZERO verified finals, so the
simulations-vs-finals block is honestly empty and unverified-final
scores, where shown, are quarantined in their own labelled block.

CLI:
    python -m savehumanity.authoritative_report \
        --db data/savehumanity.db \
        --out-md reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md \
        --out-json data/research/authoritative_latest.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import statistics
from datetime import datetime, timezone
from pathlib import Path

from .db import connect_readonly
from .research_stats import (cluster_bootstrap_ci, dedup_per_event,
                             paired_diff_cluster_ci, score_probabilities,
                             walk_forward_folds)
from .trade_accounting import classify_trade, realized_row_economics, reconcile

MODULE_VERSION = "authoritative-research-v1"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
OUT_MD = ROOT / "reports" / "AUTHORITATIVE_RESEARCH_DASHBOARD.md"
OUT_JSON = ROOT / "data" / "research" / "authoritative_latest.json"

TASK_CATEGORIES = (
    "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
    "NCAA Women's Basketball", "Weather", "Culture", "Politics",
    "Mentions", "Economics", "Crypto", "Finance", "Commodities",
    "Companies", "Esports", "NHL", "Soccer", "Other",
)
_CATEGORY_ALIASES = {"Elections": "Politics"}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _epoch_of_day_end(date_text: str | None) -> float | None:
    if not date_text:
        return None
    try:
        dt = datetime.strptime(str(date_text)[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return dt.timestamp() + 86400.0
    except (ValueError, TypeError):
        return None


def _iso_to_epoch(v) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v))
    except ValueError:
        pass
    try:
        dt = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _pct(v, digits=1) -> str:
    return "n/a" if v is None else f"{100.0 * float(v):+.{digits}f}%"


def _money(v) -> str:
    return "n/a" if v is None else f"${float(v):,.2f}"


def _num(v, digits=4) -> str:
    return "n/a" if v is None else f"{float(v):.{digits}f}"


# ---------------------------------------------------------------------------
# 1) Simulations vs market: independent estimators scored identically
# ---------------------------------------------------------------------------
def simulations_section(conn) -> dict:
    games = {}
    for g in conn.execute(
            "SELECT game_id, league, date, status, verified, home_score, away_score "
            "FROM games WHERE status='final' AND home_score IS NOT NULL AND away_score IS NOT NULL"):
        games[g["game_id"]] = dict(g)
    sims = []
    try:
        sims = [dict(r) for r in conn.execute("SELECT * FROM simulations ORDER BY ts")]
    except sqlite3.Error:
        sims = []
    records_all, excluded_late = [], 0
    for s in sims:
        g = games.get(s.get("game_id"))
        if g is None:
            continue
        # Leakage guard: a simulation stamped on/after the end of game
        # day could have seen the final. Exclude and count; never score.
        day_end = _epoch_of_day_end(g.get("date"))
        if day_end is not None and s.get("ts") is not None and float(s["ts"]) >= day_end:
            excluded_late += 1
            continue
        y = 1 if int(g["home_score"]) > int(g["away_score"]) else 0
        indep = s.get("independent_model_home_win")
        if indep is None:
            indep = s.get("blended_home_win")
        anchored = s.get("market_anchored_home_win")
        if anchored is None:
            anchored = s.get("final_home_win")
        records_all.append({
            "event_id": s["game_id"], "ts": float(s.get("ts") or 0.0),
            "league": g.get("league"), "verified_final": int(g.get("verified") or 0),
            "y": y,
            "estimator_a": s.get("estimator_a_home_win"),
            "estimator_b": s.get("estimator_b_home_win"),
            "estimator_c": s.get("estimator_c_home_win"),
            "independent_model": indep,
            "market": s.get("market_home_win"),
            "market_anchored": anchored,
            "n_sims": s.get("n_sims"),
        })
    prob_keys = ["estimator_a", "estimator_b", "estimator_c",
                 "independent_model", "market", "market_anchored"]

    def _block(records, label):
        deduped = dedup_per_event(records, event_key="event_id", ts_key="ts", keep="latest")
        scores = score_probabilities(deduped, prob_keys, outcome_key="y", event_key="event_id")
        diffs = {}
        # Paired independent-vs-market requires both columns present.
        paired = [r for r in deduped if r.get("independent_model") is not None and r.get("market") is not None]
        if paired:
            diffs["brier"] = paired_diff_cluster_ci(paired, "independent_model", "market", score="brier")
            diffs["logloss"] = paired_diff_cluster_ci(paired, "independent_model", "market", score="logloss")
        # Walk-forward halves on the deduped, chronological records.
        folds = walk_forward_folds(deduped, n_folds=2, ts_key="ts", event_key="event_id")
        wf = []
        for f in folds:
            wf.append({"fold": f["fold"], "n": f["n"],
                       "n_unique_events": f["n_unique_events"],
                       "ts_min": f["ts_min"], "ts_max": f["ts_max"],
                       "scores": score_probabilities(f["records"], prob_keys,
                                                     outcome_key="y", event_key="event_id")})
        by_league = {}
        for lg in sorted({str(r.get("league")) for r in deduped}):
            sub = [r for r in deduped if str(r.get("league")) == lg]
            by_league[lg] = {"n_games": len(sub),
                             "scores": score_probabilities(sub, prob_keys,
                                                           outcome_key="y", event_key="event_id")}
        return {"population": label, "n_simulations_raw": len(records),
                "n_unique_events": len({r["event_id"] for r in deduped}),
                "scores": scores, "independent_vs_market": diffs,
                "walk_forward_halves": wf, "by_league": by_league}

    verified = [r for r in records_all if r["verified_final"] == 1]
    unverified = [r for r in records_all if r["verified_final"] != 1]
    return {
        "excluded_simulations_on_or_after_game_day": excluded_late,
        "verified_finals": _block(verified, "VERIFIED finals only (headline population)"),
        "unverified_finals_exploratory": {
            **_block(unverified, "UNVERIFIED finals (exploratory only; never headline evidence)"),
            "warning": ("These finals carry verified=0 (e.g. Tier-B scoreboard). "
                        "Scores here are diagnostics, not out-of-sample evidence."),
        },
        "n_simulations_without_final_game": len(sims) - len(records_all) - excluded_late,
        "method": ("Latest pre-game-day simulation per game; every probability "
                   "column scored against the same resolved outcome; "
                   "independent_model is the pre-market A+B blend and "
                   "market_anchored is the market-blended final — reported "
                   "side by side, never substituted."),
        "simulation_gaps": [
            "Margin distributions (sim margin_mean/margin_sd) are not persisted "
            "in the simulations table, so score-distribution calibration "
            "cannot be audited from the DB; only win probabilities are stored.",
            "n_sims and disagreement are stored; batch-convergence diagnostics "
            "are computed at simulation time (simulation.mc_stderr_batch) but "
            "not persisted historically.",
        ],
    }


# ---------------------------------------------------------------------------
# 2) Actual demo-account book (net fees, fill evidence, drawdown)
# ---------------------------------------------------------------------------
def actual_demo_section(conn) -> dict:
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY COALESCE(settled_at, placed_at, 0), id")]
    recon = reconcile(conn)

    def _group(rows):
        econ_rows = []
        for t in rows:
            e = realized_row_economics(t)
            if e is None or t.get("pnl_usd") is None:
                continue
            econ_rows.append((t, e))
        if not econ_rows:
            return {"n_trades": 0, "n_unique_tickers": 0, "cost_incl_fees_usd": 0.0,
                    "gross_pnl_usd": 0.0, "fees_usd": 0.0, "net_pnl_usd": 0.0,
                    "roi_net": None, "win_rate": None, "max_drawdown_usd": 0.0,
                    "by_strategy": {}, "by_category": {}}
        cost = sum(e["cost_incl_fees_usd"] for _, e in econ_rows)
        gross = sum((e["gross_pnl_usd"] or 0.0) for _, e in econ_rows)
        fees = sum(e["fees_usd"] for _, e in econ_rows)
        net = sum(e["net_pnl_usd"] for _, e in econ_rows)
        wins = sum(1 for t, _ in econ_rows if t.get("outcome") == "win")
        # Drawdown on cumulative NET pnl in settlement order.
        cum = peak = worst = 0.0
        for _, e in econ_rows:
            cum += e["net_pnl_usd"]
            peak = max(peak, cum)
            worst = max(worst, peak - cum)

        def _split(keyfn):
            out = {}
            for t, e in econ_rows:
                k = str(keyfn(t) or "UNKNOWN")
                b = out.setdefault(k, {"n": 0, "net_pnl_usd": 0.0,
                                       "cost_incl_fees_usd": 0.0, "wins": 0})
                b["n"] += 1
                b["net_pnl_usd"] = round(b["net_pnl_usd"] + e["net_pnl_usd"], 4)
                b["cost_incl_fees_usd"] = round(b["cost_incl_fees_usd"] + e["cost_incl_fees_usd"], 4)
                b["wins"] += 1 if t.get("outcome") == "win" else 0
            for b in out.values():
                b["roi_net"] = round(b["net_pnl_usd"] / b["cost_incl_fees_usd"], 4) \
                    if b["cost_incl_fees_usd"] else None
                b["win_rate"] = round(b["wins"] / b["n"], 4) if b["n"] else None
            return dict(sorted(out.items(), key=lambda kv: -(kv[1]["net_pnl_usd"])))

        return {
            "n_trades": len(econ_rows),
            "n_unique_tickers": len({t.get("ticker") for t, _ in econ_rows}),
            "cost_incl_fees_usd": round(cost, 2),
            "gross_pnl_usd": round(gross, 2),
            "fees_usd": round(fees, 4),
            "net_pnl_usd": round(net, 2),
            "roi_net": round(net / cost, 4) if cost else None,
            "win_rate": round(wins / len(econ_rows), 4),
            "max_drawdown_usd": round(worst, 2),
            "confirmed_fill_trades": sum(1 for t, _ in econ_rows
                                         if classify_trade(t)["confirmed_fill"]),
            "order_id_only_trades": sum(1 for t, _ in econ_rows
                                        if classify_trade(t)["fill_evidence"] == "order_id_only"),
            "by_strategy": _split(lambda t: t.get("strategy_id")),
            "by_category": _split(lambda t: t.get("category")),
        }

    actual_rows = [t for t in trades
                   if classify_trade(t)["book"] == "actual_demo"
                   and not classify_trade(t)["is_synthetic"]
                   and t.get("status") in ("settled", "closed")]
    mock_rows = [t for t in trades
                 if classify_trade(t)["book"] == "mock"
                 and t.get("status") in ("settled", "closed")]
    open_rows = [t for t in trades if classify_trade(t)["lifecycle"]
                 in ("submitted", "accepted", "resting", "partially_filled", "filled")]
    return {
        "actual_demo": _group(actual_rows),
        "mock_book_NOT_actual": _group(mock_rows),
        "open_positions": {
            "n": len(open_rows),
            "confirmed_fill": sum(1 for t in open_rows if classify_trade(t)["confirmed_fill"]),
            "working_orders_no_fill_evidence": sum(
                1 for t in open_rows
                if classify_trade(t)["lifecycle"] in ("submitted", "accepted", "resting")),
            "exposure_usd_at_limit_price": round(sum(
                float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)
                for t in open_rows), 2),
        },
        "reconciliation": recon,
        "method": ("source='kalshi_demo' only; pnl NET of published taker fee "
                   "(legacy gross rows restated by recomputation, flagged in "
                   "reconciliation); cost basis includes fees; mock rows are "
                   "a separate book and never enter actual ROI."),
    }


# ---------------------------------------------------------------------------
# 3) Realized gate tournament on identical resolved opportunities
# ---------------------------------------------------------------------------
def gate_tournament_realized_section(signal_payload: dict) -> dict:
    rows = signal_payload.get("rankings", {}).get("signals_all", []) or []
    # signals_all carries 1-contract net pnl ('pnl_usd'), stake, gates, won.
    def _eval(sub, label):
        pnls = [float(r["pnl_usd"]) for r in sub]
        stakes = [float(r["stake_usd"]) for r in sub]
        stake = sum(stakes)
        pnl = sum(pnls)
        events = [{"event_id": str(r.get("game_id") or r.get("ticker"))} for r in sub]
        ci = cluster_bootstrap_ci(events, pnls, event_key="event_id") if sub else \
            {"n": 0, "n_clusters": 0, "mean": None, "ci_lo": None, "ci_hi": None, "n_boot": 0}
        # Walk-forward halves by signal time (unique events stay together
        # because folds are assigned per event in research_stats).
        recs = [{**r, "event_id": str(r.get("game_id") or r.get("ticker")),
                 "ts": float(r.get("signal_ts") or r.get("evidence_ts") or 0.0)} for r in sub]
        folds = walk_forward_folds(recs, n_folds=2, ts_key="ts", event_key="event_id")
        halves = []
        for f in folds:
            hp = sum(float(r["pnl_usd"]) for r in f["records"])
            hs = sum(float(r["stake_usd"]) for r in f["records"])
            halves.append({"fold": f["fold"], "n": f["n"],
                           "n_unique_events": f["n_unique_events"],
                           "pnl_usd": round(hp, 4), "stake_usd": round(hs, 4),
                           "roi": round(hp / hs, 4) if hs else None})
        oos_ok = len(halves) == 2 and all(h["n"] >= 10 for h in halves)
        return {"config": label, "n_signals": len(sub),
                "n_unique_events": len({e["event_id"] for e in events}),
                "stake_usd": round(stake, 4), "pnl_usd": round(pnl, 4),
                "roi": round(pnl / stake, 4) if stake else None,
                "win_rate": round(statistics.fmean([1.0 if r.get("won") else 0.0 for r in sub]), 4) if sub else None,
                "mean_pnl_cluster_ci": ci,
                "walk_forward_halves": halves,
                "oos_sufficient": bool(oos_ok),
                "verdict": ("OOS-EVALUABLE" if oos_ok else "INSUFFICIENT_OOS_SAMPLE")}

    configs = []
    for k in range(1, 11):
        sub = [r for r in rows if int(r.get("gates_passed") or 0) >= k]
        configs.append(_eval(sub, f"passes>={k}/10"))
    emitting = [r for r in rows if (r.get("decision") or "").upper() == "BET"]
    configs.append(_eval(emitting, "EMITTING decision=BET"))
    try:
        from .signal_roi import _price_band  # noqa: PLC2701 - same-package helper
        bands = {}
        for r in emitting:
            bands.setdefault(_price_band(float(r["price_usd"])), []).append(r)
        by_band = {k: _eval(v, f"BET price band {k}") for k, v in sorted(bands.items())}
    except Exception:
        by_band = {}
    return {
        "n_resolved_signals": len(rows),
        "book_label": "COUNTERFACTUAL signal ROI (1 contract, net fee) — NOT actual demo PnL",
        "configs_by_required_passes": configs,
        "emitting_by_price_band": by_band,
        "method": ("Identical resolved opportunities replayed at required-passes "
                   "1..10 of 10 (75% threshold = passes>=8 for 10-gate signals). "
                   "Ranking key: second-half (out-of-sample) realized ROI when "
                   "both halves have n>=10; otherwise INSUFFICIENT_OOS_SAMPLE and "
                   "no config is promoted. Event-clustered bootstrap CI on mean "
                   "per-signal PnL."),
    }


# ---------------------------------------------------------------------------
# 4) Historical-data coverage per task category (from the actual DB)
# ---------------------------------------------------------------------------
def coverage_section(conn) -> dict:
    resolutions = []
    try:
        resolutions = [dict(r) for r in conn.execute(
            "SELECT ticker, category, result, settlement_ts, close_time FROM market_resolutions")]
    except sqlite3.Error:
        resolutions = []
    markets = {}
    try:
        for m in conn.execute("SELECT ticker, category, yes_bid, yes_ask, retrieved_at FROM markets"):
            markets[m["ticker"]] = dict(m)
    except sqlite3.Error:
        markets = {}
    ticks_by_ticker: dict[str, list[float]] = {}
    try:
        for t in conn.execute("SELECT ticker, ts FROM price_ticks ORDER BY ts"):
            ticks_by_ticker.setdefault(t["ticker"], []).append(float(t["ts"]))
    except sqlite3.Error:
        ticks_by_ticker = {}
    for v in ticks_by_ticker.values():
        v.sort()

    cats: dict[str, dict] = {}
    def _cat(name):
        return cats.setdefault(name, {"category": name, "settled_markets": 0,
                                      "settled_with_preclose_tick": 0,
                                      "settled_with_usable_snapshot_quote": 0,
                                      "markets_rows": 0, "tickers_with_ticks": 0})
    for name in TASK_CATEGORIES:
        _cat(name)
    for m in markets.values():
        cname = _CATEGORY_ALIASES.get(str(m.get("category") or "Other"), str(m.get("category") or "Other"))
        _cat(cname)["markets_rows"] += 1
    for ticker in ticks_by_ticker:
        m = markets.get(ticker)
        if m is not None:
            cname = _CATEGORY_ALIASES.get(str(m.get("category") or "Other"), str(m.get("category") or "Other"))
            _cat(cname)["tickers_with_ticks"] += 1
    for r in resolutions:
        cname = _CATEGORY_ALIASES.get(str(r.get("category") or "Other"), str(r.get("category") or "Other"))
        c = _cat(cname)
        c["settled_markets"] += 1
        settle_ts = _iso_to_epoch(r.get("settlement_ts")) or _iso_to_epoch(r.get("close_time"))
        ticks = ticks_by_ticker.get(r["ticker"]) or []
        if ticks and settle_ts is not None and ticks[0] < settle_ts and any(t < settle_ts for t in ticks):
            c["settled_with_preclose_tick"] += 1
        m = markets.get(r["ticker"])
        if m is not None and m.get("yes_bid") is not None and m.get("yes_ask") is not None \
                and 0.0 < float(m["yes_bid"]) < float(m["yes_ask"]) < 1.0:
            c["settled_with_usable_snapshot_quote"] += 1
    out = []
    for name in TASK_CATEGORIES:
        c = cats.get(name) or _cat(name)
        pre = c["settled_with_preclose_tick"]
        if pre >= 100:
            cls = "SUFFICIENT"
        elif pre >= 30:
            cls = "MARGINAL"
        elif c["settled_markets"] == 0 and pre == 0:
            cls = "NO_USABLE_INPUTS"
        else:
            cls = "INSUFFICIENT"
        out.append({**c, "classification": cls,
                    "note": ("No DB category named Companies exists; no usable "
                             "historical inputs are claimed for it."
                             if name == "Companies" else "")})
    # Sports leagues also carry official-final coverage from games.
    league_games = {}
    try:
        for g in conn.execute("SELECT league, status, COUNT(*) n FROM games GROUP BY league, status"):
            league_games.setdefault(g["league"], {})[g["status"]] = int(g["n"])
    except sqlite3.Error:
        pass
    return {"categories": out, "league_games": league_games,
            "method": ("Pre-close evidence = a price_tick for the ticker strictly "
                       "before its settlement/close timestamp. Snapshot quotes "
                       "are current-state rows and are NOT historical evidence."),
            "network_note": ("This environment cannot reach the Kalshi demo API; "
                             "no new historical observations were collected in "
                             "this session and none are fabricated. Coverage "
                             "above is the exact state of the committed DB.")}


# ---------------------------------------------------------------------------
# Build / render
# ---------------------------------------------------------------------------
def build(db_path: str | Path = DEFAULT_DB,
          finals_db_path: str | Path | None = None) -> dict:
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"canonical DB not found: {db_path}")
    conn = connect_readonly(db_path)
    try:
        sims = simulations_section(conn)
        actual = actual_demo_section(conn)
        coverage = coverage_section(conn)
        # Counterfactual signal book via the frozen signal_roi pipeline
        # (same read-only connection; SELECT-only either way).
        from .signal_roi import build as _signal_roi_build
        # Mirror the pipeline's published signal_roi universe by default
        # (exchange resolutions); the ESPN finals DB is added only when a
        # caller explicitly supplies it, so the two surfaces cannot drift
        # apart silently on the same DB.
        _sources = ("resolutions", "finals") if finals_db_path else ("resolutions",)
        sig_payload = _signal_roi_build(conn=conn, sources=_sources,
                                        finals_db_path=finals_db_path)
        # Model-implied book (hypotheses only), guarded: read-only pass.
        try:
            from .gate_tournament import build_leaderboard
            from .config import Config as _Cfg
            lb = build_leaderboard(conn, _Cfg())
            model_implied = {
                "label": "MODEL-IMPLIED expected ROI at frozen probabilities — NOT realized profit",
                "n_signals": lb["n_signals"], "settled_trades": lb["settled_trades"],
                "emitting": lb["emitting"],
                "top5": [{k: r[k] for k in ("config", "n_bets", "model_implied_roi_pct",
                                            "model_implied_pnl_usd", "stable", "eligible")
                          if k in r} for r in lb["leaderboard"][:5]],
                "method": lb["method"],
            }
        except Exception as e:  # pragma: no cover - reported, never fatal
            model_implied = {"label": "MODEL-IMPLIED (unavailable)", "error": str(e)}
    finally:
        conn.close()

    gate_realized = gate_tournament_realized_section(sig_payload)
    counterfactual = {
        "label": "COUNTERFACTUAL 1-contract signal ROI, net fee, resolved signals only",
        "totals": sig_payload["totals"],
        "headline": sig_payload["headline"],
        "calibration": sig_payload["totals"].get("calibration"),
        "best_strategies": sig_payload["rankings"]["strategies"][:5],
        "worst_strategies": list(reversed(sig_payload["rankings"]["strategies"]))[:5],
        "by_gate_count": sig_payload["rankings"]["by_gate_count"],
        "by_category": sig_payload["rankings"]["by_category"],
        "by_price_band": sig_payload["rankings"]["by_price_band"],
        "gate_diagnostics": sig_payload["gate_diagnostics"],
        "reproduce": sig_payload["reproduce"],
    }
    return {
        "module": MODULE_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db": {"path": str(db_path), "sha256": _sha256_file(db_path), "opened": "read-only (mode=ro)"},
        "books_never_blended": ["actual_demo", "counterfactual_signal", "model_implied_backtest"],
        "independent_vs_market_simulations": sims,
        "actual_demo_account": actual,
        "counterfactual_signal_roi": counterfactual,
        "gate_tournament_realized": gate_realized,
        "model_implied_backtest": model_implied,
        "data_coverage": coverage,
        "signal_roi_fingerprint": sig_payload["reproduce"],
    }


def _scores_table(scores: dict) -> list[str]:
    lines = ["| Probability | n | unique events | Brier | Log-loss | Acc | ECE |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for key, b in scores.items():
        lines.append(f"| {key} | {b.get('n', 0)} | {b.get('n_unique_events', 'n/a')} | "
                     f"{_num(b.get('brier'))} | {_num(b.get('logloss'))} | "
                     f"{_num(b.get('accuracy'), 3)} | {_num(b.get('ece'))} |")
    return lines


def render_markdown(payload: dict) -> str:
    L = ["# AUTHORITATIVE RESEARCH DASHBOARD — SaveHumanity",
         "",
         f"_Generated {payload['generated_at']} UTC from `{payload['db']['path']}` "
         f"(sha256 `{payload['db']['sha256'][:16]}…`, opened read-only)._",
         "",
         "> **Three books, never blended.** (1) Actual demo-account ROI: "
         "confirmed Kalshi-demo trades only, net of the published taker fee. "
         "(2) Counterfactual signal ROI: hypothetical 1-contract signals held "
         "to settlement — NOT actual trading profit. (3) Model-implied "
         "backtest ROI: expected value at frozen model probabilities — NOT "
         "realized profit. Probability bases are likewise never blended: "
         "the **independent** (pre-market) probability is calibrated "
         "against the market; the **market-anchored** blend is reported "
         "under its own name.",
         ""]
    sims = payload["independent_vs_market_simulations"]
    for pop_key in ("verified_finals", "unverified_finals_exploratory"):
        pop = sims[pop_key]
        L += [f"## Independent model vs market — {pop['population']}", "",
              f"Simulations scored: {pop['n_simulations_raw']} raw → "
              f"{pop['n_unique_events']} unique events (latest pre-game per event). "
              f"Excluded as lookahead (on/after game day): "
              f"{sims['excluded_simulations_on_or_after_game_day']}.", ""]
        if pop_key == "unverified_finals_exploratory":
            L += [f"> ⚠️ {pop.get('warning', '')}", ""]
        if pop["n_unique_events"] == 0:
            L += ["**No games in this population — no score is claimed.**", ""]
        else:
            L += _scores_table(pop["scores"]) + [""]
            for score_name, d in (pop.get("independent_vs_market") or {}).items():
                L.append(f"- Independent − market {score_name}: mean diff "
                         f"{_num(d.get('mean_diff'))} (95% cluster CI "
                         f"[{_num(d.get('ci_lo'))}, {_num(d.get('ci_hi'))}], "
                         f"n={d.get('n')}, clusters={d.get('n_clusters')}); "
                         f"CI excludes zero: {d.get('a_better_ci_excludes_zero')}.")
            L.append("")
            for h in pop.get("walk_forward_halves", []):
                sc = h["scores"].get("independent_model") or {}
                mk = h["scores"].get("market") or {}
                L.append(f"- Walk-forward half {h['fold']}: n={h['n']} signals / "
                         f"{h['n_unique_events']} events; independent Brier "
                         f"{_num(sc.get('brier'))} vs market {_num(mk.get('brier'))}.")
            L.append("")
    actual = payload["actual_demo_account"]
    a = actual["actual_demo"]
    L += ["## Actual demo-account ROI (the only realized book)", "",
          f"- Realized demo trades (kalshi_demo, settled/closed): **{a['n_trades']}** "
          f"on {a['n_unique_tickers']} tickers; confirmed-fill evidence: "
          f"{a.get('confirmed_fill_trades', 0)}; order-id-only: {a.get('order_id_only_trades', 0)}.",
          f"- Cost incl. fees {_money(a['cost_incl_fees_usd'])}; gross "
          f"{_money(a['gross_pnl_usd'])}; fees {_money(a['fees_usd'])}; "
          f"**net {_money(a['net_pnl_usd'])} → ROI {_pct(a['roi_net'])}** "
          f"(win rate {_num(a['win_rate'], 3)}, max drawdown {_money(a['max_drawdown_usd'])}).",
          f"- Mock book (NOT actual): {actual['mock_book_NOT_actual']['n_trades']} realized "
          f"mock trades. Open positions: {actual['open_positions']['n']} "
          f"({actual['open_positions']['confirmed_fill']} confirmed fills, "
          f"{actual['open_positions']['working_orders_no_fill_evidence']} working orders "
          f"with no fill evidence).",
          f"- Reconciliation discrepancies: {len(actual['reconciliation']['discrepancies'])} "
          f"(summary: {json.dumps(actual['reconciliation']['summary'])}).", ""]
    if a.get("by_strategy"):
        L += ["| Strategy | n | Net $ | ROI | Win rate |", "|---|---:|---:|---:|---:|"]
        for k, b in list(a["by_strategy"].items())[:10]:
            L.append(f"| {k} | {b['n']} | {_money(b['net_pnl_usd'])} | {_pct(b['roi_net'])} | {_num(b['win_rate'], 3)} |")
        L.append("")
    cf = payload["counterfactual_signal_roi"]
    t = cf["totals"]
    cal = cf.get("calibration") or {}
    L += ["## Counterfactual signal ROI (hypothetical — not actual profit)", "",
          f"- Resolved signals: {t.get('resolved')} / {t.get('signals_total')} stored "
          f"({t.get('n_unique_events', 'n/a')} unique events); 1-contract net "
          f"{_money(t.get('pnl_usd'))} on {_money(t.get('staked_usd'))} staked → "
          f"ROI {_pct(t.get('roi'))} (p={t.get('p_value')}, clustered p={t.get('p_value_clustered')}).",
          f"- Calibration basis: **{cal.get('basis', 'n/a')}** "
          f"(independent n={cal.get('n_independent')}, legacy-unknown "
          f"n={cal.get('n_legacy_unknown')}, market-anchored excluded "
          f"n={cal.get('n_market_anchored_excluded')}); model Brier "
          f"{_num(cal.get('brier_model'))} vs market {_num(cal.get('brier_market'))} "
          f"(paired); model_beat_market={cal.get('model_beat_market')}.", "",
          "> Earlier pages described the blended (market-anchored) probability "
          "as the model prediction. That comparison was circular. This "
          "dashboard reports the independent probability only; see the "
          "checkpoint for the retraction detail.", ""]
    gt = payload["gate_tournament_realized"]
    L += ["## Realized gate tournament (counterfactual, identical opportunities)", "",
          f"_{gt['book_label']}. {gt['method']}_", "",
          "| Required passes | Signals | Unique events | Stake $ | Net $ | ROI | Half-1 ROI | Half-2 (OOS) ROI |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in gt["configs_by_required_passes"]:
        halves = c.get("walk_forward_halves") or []
        h1 = _pct(halves[0]["roi"]) if len(halves) > 0 else "n/a"
        h2 = _pct(halves[1]["roi"]) if len(halves) > 1 else "n/a"
        L.append(f"| {c['config']} | {c['n_signals']} | {c['n_unique_events']} | "
                 f"{_money(c['stake_usd'])} | {_money(c['pnl_usd'])} | {_pct(c['roi'])} | {h1} | {h2} |")
    L += ["", f"_{payload['model_implied_backtest'].get('label', '')} — see "
          "`gate_tournament` leaderboard for the full model-implied sweep; "
          "it ranks hypotheses and is never realized ROI._", ""]
    cov = payload["data_coverage"]
    L += ["## Historical-data coverage by category (exact DB state)", "",
          "| Category | Settled markets | With pre-close tick | Class |",
          "|---|---:|---:|:---:|"]
    for c in cov["categories"]:
        L.append(f"| {c['category']} | {c['settled_markets']} | "
                 f"{c['settled_with_preclose_tick']} | {c['classification']} |")
    L += ["", f"_{cov['network_note']}_", "",
          "## Known gaps", ""]
    for gtext in sims.get("simulation_gaps", []):
        L.append(f"- {gtext}")
    L.append(f"- {payload['actual_demo_account']['method']}")
    L.append("")
    return "\n".join(L)


def write_outputs(payload: dict, md_path: str | Path = OUT_MD,
                  json_path: str | Path = OUT_JSON) -> dict:
    md_path, json_path = Path(md_path), Path(json_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
                         encoding="utf-8")
    return {"md": str(md_path), "json": str(json_path),
            "sha256_md": _sha256_file(md_path), "sha256_json": _sha256_file(json_path)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Authoritative research dashboard (read-only)")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--finals-db", default=None)
    ap.add_argument("--out-md", default=str(OUT_MD))
    ap.add_argument("--out-json", default=str(OUT_JSON))
    args = ap.parse_args(argv)
    payload = build(args.db, finals_db_path=args.finals_db)
    out = write_outputs(payload, args.out_md, args.out_json)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
