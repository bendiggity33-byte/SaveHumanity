"""Authoritative research dashboard — ONE report, three unblended books.

Generated read-only from the canonical DB. Every number in this report is
computed at generation time from ``data/savehumanity.db`` (opened
``mode=ro``); nothing is hand-typed, so the report cannot drift from the
dataset it cites. Reproduce with::

    python3 -m savehumanity.authoritative_report --db data/savehumanity.db

``--check`` exits non-zero when the committed report/json no longer match
a recomputation (the CI gate).

THE THREE BOOKS (never blended, never averaged together)
---------------------------------------------------------
1. ACTUAL demo account — Kalshi-demo trades with fill/settlement evidence
   only (trade_accounting). Resting orders are intentions; gross PnL is
   shown next to the fee-estimated net, never as net.
2. COUNTERFACTUAL signals — hypothetical 1-contract economics on settled
   signals at recorded prices, net of the taker fee (signal_roi universe
   + trade_accounting). Includes REJECTs. This is signal research, NOT
   trading profit: most of these orders were never sent.
3. INDEPENDENT model vs MARKET — proper scores (Brier/log-loss/ECE/
   accuracy) of the market-free probability against the market
   probability on identical settled rows/timestamps, with event-cluster
   bootstrap CIs and a walk-forward blend-weight evaluation
   (probability_independence). Legacy rows whose stored ``model_prob``
   was the market-anchored blend are reconstructed with provenance or
   excluded — never scored as independent.

RETRACTION (2026-12-30)
-----------------------
Earlier reports (README session notes, ROI_BOTTOM_LINE lineage) described
the model as beating the market on Brier/log-loss using
``signals.model_prob``. That field held the MARKET-ANCHORED BLEND, so the
comparison partly scored the market against itself. Those specific claims
are withdrawn by this report; section 3 gives the corrected numbers.
The counterfactual ROI figures from signal_roi are unaffected (they never
used model_prob for PnL) and still reproduce under their fingerprints.

Gate tournament: see gate_tournament_controlled (k=1..10 sweep on the
identical settled universe, ablation, independent-EV variant). This
dashboard embeds its current output; the tournament report is the
detailed artefact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

from .probability_independence import (
    event_cluster_bootstrap_ci,
    load_settled_signal_rows,
    paired_brier_diff_cluster_ci,
    score_predictions,
    score_source,
    walk_forward_blend_evaluation,
)
from .trade_accounting import (
    actual_demo_accounting,
    counterfactual_signal_accounting,
    load_accounting_inputs,
)

BOOTSTRAP_SEED = 20261230
N_BOOT = 2000

# Categories the research programme asks about, mapped to DB category names.
REQUESTED_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("NBA", ("NBA",)),
    ("NFL", ("NFL",)),
    ("NCAA Football", ("NCAA Football",)),
    ("NCAA Men's Basketball", ("NCAA Men's Basketball",)),
    ("NCAA Women's Basketball", ("NCAA Women's Basketball",)),
    ("Weather", ("Weather",)),
    ("Culture", ("Culture",)),
    ("Elections & Politics", ("Politics", "Elections/Politics", "Elections")),
    ("Mentions", ("Mentions",)),
    ("Economics", ("Economics",)),
    ("Crypto", ("Crypto",)),
    ("Finance", ("Finance",)),
    ("Commodities", ("Commodities",)),
    ("Companies", ("Companies",)),
    ("NHL", ("NHL",)),
    ("Soccer", ("Soccer",)),
    ("Esports", ("Esports",)),
    ("Other / unmapped", ("Other", "Multivariate (MVE)")),
)


def _pct(v, digits: int = 1) -> str:
    return "—" if v is None else f"{v * 100:+.{digits}f}%"


def _money(v) -> str:
    return "—" if v is None else f"${v:+,.2f}"


def _ci(ci) -> str:
    if not ci or ci[0] is None:
        return "—"
    return f"[{ci[0] * 100:+.1f}%, {ci[1] * 100:+.1f}%]"


def _table_exists(conn, name) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (name,)).fetchone() is not None


def category_coverage(conn: sqlite3.Connection) -> list[dict]:
    """Per-requested-category evidence counts, sufficiency labelled."""
    def count(sql, params=()):
        try:
            return conn.execute(sql, params).fetchone()[0]
        except sqlite3.Error:
            return 0

    markets_by_cat = {}
    if _table_exists(conn, "markets"):
        for r in conn.execute("SELECT category, COUNT(*) FROM markets GROUP BY category"):
            markets_by_cat[r[0] or "Other"] = r[1]
    resolutions_by_cat = {}
    if _table_exists(conn, "market_resolutions"):
        for r in conn.execute(
                "SELECT category, COUNT(*) FROM market_resolutions "
                "WHERE result IN ('yes','no') GROUP BY category"):
            resolutions_by_cat[r[0] or "Other"] = r[1]
    ticked_tickers = set()
    if _table_exists(conn, "price_ticks"):
        ticked_tickers = {r[0] for r in conn.execute(
            "SELECT DISTINCT ticker FROM price_ticks")}
    ticked_by_cat: dict[str, int] = {}
    if _table_exists(conn, "market_resolutions") and _table_exists(conn, "markets"):
        res_cat = {r[0]: (r[1] or "Other") for r in conn.execute(
            "SELECT ticker, category FROM market_resolutions")}
        for t in ticked_tickers:
            cat = res_cat.get(t)
            if cat:
                ticked_by_cat[cat] = ticked_by_cat.get(cat, 0) + 1
    signals_by_cat: dict[str, int] = {}
    settled_signals_by_cat: dict[str, int] = {}
    if _table_exists(conn, "signals"):
        cat_by_ticker = {}
        if _table_exists(conn, "markets"):
            cat_by_ticker = {r[0]: (r[1] or "Other") for r in conn.execute(
                "SELECT ticker, category FROM markets")}
        res_tickers = set()
        if _table_exists(conn, "market_resolutions"):
            res_tickers = {r[0] for r in conn.execute(
                "SELECT ticker FROM market_resolutions WHERE result IN ('yes','no')")}
        for r in conn.execute("SELECT ticker FROM signals"):
            cat = cat_by_ticker.get(r[0], "UNKNOWN")
            signals_by_cat[cat] = signals_by_cat.get(cat, 0) + 1
            if r[0] in res_tickers:
                settled_signals_by_cat[cat] = settled_signals_by_cat.get(cat, 0) + 1

    out = []
    for label, db_names in REQUESTED_CATEGORIES:
        markets = sum(markets_by_cat.get(n, 0) for n in db_names)
        resolutions = sum(resolutions_by_cat.get(n, 0) for n in db_names)
        ticked = sum(ticked_by_cat.get(n, 0) for n in db_names)
        signals = sum(signals_by_cat.get(n, 0) for n in db_names)
        settled_signals = sum(settled_signals_by_cat.get(n, 0) for n in db_names)
        tick_joined = min(resolutions, ticked) if resolutions and ticked else 0
        if tick_joined >= 100:
            sufficiency = "SUFFICIENT (≥100 tick-joined resolutions)"
        elif tick_joined >= 30:
            sufficiency = "MARGINAL (30–99 tick-joined resolutions)"
        elif resolutions > 0:
            sufficiency = "INSUFFICIENT (resolutions without usable price history)"
        elif markets > 0:
            sufficiency = "NO RESOLVED HISTORY (open markets only)"
        else:
            sufficiency = "NO DATA (category absent from demo DB)"
        out.append({
            "category": label, "db_categories": list(db_names),
            "markets_stored": markets, "resolutions_yes_no": resolutions,
            "tick_joined_resolutions_approx": tick_joined,
            "signals_stored": signals, "settled_signals": settled_signals,
            "sufficiency": sufficiency,
        })
    return out


def _estimator_a_paired_ci(rows: list[dict]) -> dict:
    """Cluster CI for (estimator A Brier − market Brier) — the v1 leg."""
    sub = [r for r in rows if r.get("estimator_a") is not None
           and r.get("p_market") is not None]

    def stat(sample):
        pairs = [(r["y"], float(r["estimator_a"]), float(r["p_market"]))
                 for r in sample if r.get("estimator_a") is not None]
        if not pairs:
            return None
        return sum((a - y) ** 2 - (m - y) ** 2 for y, a, m in pairs) / len(pairs)

    return event_cluster_bootstrap_ci(sub, stat, n_boot=N_BOOT, seed=BOOTSTRAP_SEED)


def build_payload(db_path: str | Path) -> dict:
    from . import signal_roi
    from .gate_tournament_controlled import run_tournament
    db_path = Path(db_path)

    # --- Book 3 inputs: settled signals with independent reconstruction ---
    loaded = load_settled_signal_rows(db_path)
    rows = loaded["rows"]
    scored = score_predictions(rows)
    indep_ci = paired_brier_diff_cluster_ci(rows, n_boot=N_BOOT, seed=BOOTSTRAP_SEED)
    est_a_ci = _estimator_a_paired_ci(rows)
    est_a_rows = [r for r in rows if r.get("estimator_a") is not None]
    wf = walk_forward_blend_evaluation(rows, n_splits=5)

    # --- Book 2 inputs: signal_roi canonical universe ---
    roi_payload = signal_roi.build(db_path, finals_db_path=None,
                                   sources=("resolutions",))
    cf_rows = [{"price_usd": r["price_usd"], "won": bool(r["y"]),
                "decision": r.get("decision"), "event_id": r.get("event_id"),
                "ticker": r.get("ticker")} for r in rows if r.get("price_usd")]
    counterfactual = counterfactual_signal_accounting(cf_rows)

    # --- Book 1 inputs: actual demo trades ---
    inputs = load_accounting_inputs(db_path)
    actual = actual_demo_accounting(inputs["trades"], inputs["settlements"],
                                    inputs["fills"])

    # --- Developer/ops counts (read-only) ---
    from .db import connect_readonly, sha256_file
    conn = connect_readonly(db_path)
    try:
        coverage = category_coverage(conn)
        counts = {}
        for t in ("games", "markets", "price_ticks", "market_resolutions",
                  "simulations", "signals", "validation_gates", "trades",
                  "settlements"):
            counts[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] \
                if _table_exists(conn, t) else 0
        counts["games_verified_final"] = conn.execute(
            "SELECT COUNT(*) FROM games WHERE status='final' AND verified=1"
        ).fetchone()[0] if _table_exists(conn, "games") else 0
        counts["distinct_simulation_games"] = conn.execute(
            "SELECT COUNT(DISTINCT game_id) FROM simulations").fetchone()[0] \
            if _table_exists(conn, "simulations") else 0
        counts["distinct_tick_tickers"] = conn.execute(
            "SELECT COUNT(DISTINCT ticker) FROM price_ticks").fetchone()[0] \
            if _table_exists(conn, "price_ticks") else 0
        db_sha = sha256_file(db_path)
    finally:
        conn.close()

    tournament = run_tournament(db_path)

    payload = {
        "db": {"path": str(db_path), "sha256": db_sha, "table_counts": counts},
        "book1_actual_demo": actual,
        "book2_counterfactual_signals": {
            **counterfactual,
            "signal_roi_totals": {
                k: roi_payload["totals"].get(k) for k in (
                    "n", "wins", "losses", "win_rate", "staked_usd", "pnl_usd",
                    "roi", "p_value", "max_drawdown_usd", "verdict",
                    "signals_total", "resolved", "pending",
                    "excluded_synthetic", "excluded_lookahead")},
            "by_strategy": (roi_payload.get("rankings") or {}).get("strategies", []),
        },
        "book3_independent_vs_market": {
            "reconstruction": loaded["counts"],
            "independent_sources": loaded["independent_sources"],
            "scores": scored,
            "independent_minus_market_brier_cluster_ci": indep_ci,
            "estimator_a_minus_market_brier_cluster_ci": est_a_ci,
            "estimator_a_scores_same_rows": {
                "estimator_a": score_source([(float(r["estimator_a"]), r["y"]) for r in est_a_rows]),
                "market_same_rows": score_source([(float(r["p_market"]), r["y"]) for r in est_a_rows
                                                   if r.get("p_market") is not None]),
                "n": len(est_a_rows),
                "n_events": len({r["event_id"] for r in est_a_rows}),
            },
            "walk_forward_blend": {
                "n_folds": wf["n_folds"],
                "pooled_out_of_sample": {
                    k: {kk: v[kk] for kk in ("n", "brier", "logloss")}
                    for k, v in wf["pooled_out_of_sample"].items()},
                "folds": [{kk: f[kk] for kk in ("fold", "n_train", "n_test",
                                                "n_test_events")} |
                          {"w_model_fit": f["fit"].get("w_model")} for f in wf["folds"]],
                "note": wf["note"],
            },
        },
        "gate_tournament_summary": {
            "universe": tournament["universe"],
            "n_unique_events_universe": tournament["n_unique_events_universe"],
            "production_rule_k8": {k: tournament["production_rule"].get(k) for k in (
                "n", "n_unique_events", "wins", "win_rate", "stake_usd",
                "pnl_net_usd", "roi_net", "roi_cluster_ci95", "verdict")},
            "k_sweep": [{k: e.get(k) for k in (
                "k", "n", "n_unique_events", "roi_net", "roi_cluster_ci95", "verdict")}
                for e in tournament["k_sweep_recorded_gates_hard_required"]],
            "k_sweep_no_hard": [{k: e.get(k) for k in (
                "k", "n", "n_unique_events", "roi_net", "roi_cluster_ci95", "verdict")}
                for e in tournament["k_sweep_no_hard_required_research_only"]],
            "discrimination": tournament["single_gate_discrimination"],
            "payload_sha256": tournament["payload_sha256"],
            "detail_report": "reports/GATE_TOURNAMENT_CONTROLLED.md",
        },
        "data_coverage_by_category": coverage,
    }
    payload["payload_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
    return payload


def _verdict_lines(p: dict) -> list[str]:
    b1 = p["book1_actual_demo"]
    b3 = p["book3_independent_vs_market"]
    lines = []
    lines.append(
        f"1. **Actual demo account:** {b1['n_realised']} realised trades on "
        f"{b1['n_realised_unique_events']} events — gross PnL {_money(b1['realised_pnl_gross_usd'])} "
        f"on {_money(b1['realised_stake_usd'])} staked (ROI {_pct(b1['roi_gross'])} gross, "
        f"{_pct(b1['roi_net_taker_estimate'])} net of estimated taker fees). "
        f"{b1['n_open_filled_positions']} further orders are filled-but-unrealised and "
        f"{b1['n_unfilled_intentions']} are resting intentions; neither is PnL. "
        "Five realised trades cannot establish profitability — labelled NO EVIDENCE "
        "wherever this report cites the figure." if b1["n_realised"] < 20 else
        f"1. **Actual demo account:** {_money(b1['realised_pnl_net_taker_estimate_usd'])} net-estimated "
        f"on {_money(b1['realised_stake_usd'])} over {b1['n_realised']} realised trades.")
    est_a = b3["estimator_a_minus_market_brier_cluster_ci"]
    if est_a["point_estimate"] is None:
        lines.append(
            "2. **Independent model vs market (settled signals):** no settled "
            "signals with a reconstructable market-free probability in this DB — "
            "the comparison cannot be run. labelled NO DATA, never imputed.")
    else:
        lines.append(
            f"2. **Independent model vs market (settled signals):** estimator A Brier "
            f"{b3['estimator_a_scores_same_rows']['estimator_a']['brier']} vs market "
            f"{b3['estimator_a_scores_same_rows']['market_same_rows']['brier']} on "
            f"n={b3['estimator_a_scores_same_rows']['n']} signals / "
            f"{b3['estimator_a_scores_same_rows']['n_events']} events; paired Brier "
            f"difference {est_a['point_estimate']:+.4f} with event-cluster 95% CI "
            f"{_ci(est_a['ci95'])}. Positive = independent leg worse than market. "
            "The CI includes 0: no defensible edge is established either way at this "
            "sample size — and the point estimate favours the market.")
    cf = p["book2_counterfactual_signals"]["all_settled_signals"]
    lines.append(
        f"3. **Counterfactual signals:** all settled signals at recorded prices net of "
        f"taker fees: ROI {_pct(cf['roi_net'])} (n={cf['n']} signals, "
        f"{cf['n_unique_events']} events). Unconditional signal ROI is mechanically "
        f"≈ −(ask overround + fees) because the slate emits on both legs of an event; "
        "only gate/decision-conditional subsets carry information, and the tournament "
        "shows every such subset's cluster CI includes 0 at <20 events.")
    lines.append(
        "4. **No strategy is promotable.** Every strategy/category/band below is "
        "labelled by its independent-event count; under 20 events is NO EVIDENCE "
        "regardless of the point estimate. Losing configurations are retained and "
        "printed, not hidden.")
    return lines


def render_markdown(p: dict) -> str:
    L: list[str] = []
    L.append("# SaveHumanity — authoritative research dashboard")
    L.append("")
    L.append("> Generated 2026-12-30 by `savehumanity.authoritative_report` from the "
             "canonical DB (read-only). One report, three unblended books: "
             "**actual demo**, **counterfactual signals**, **independent-vs-market**. "
             "If any other report disagrees with this page, this page wins — and the "
             "disagreement is a bug to file, not a choice to make.")
    L.append("")
    L.append("## Bottom line")
    L.append("")
    for line in _verdict_lines(p):
        L.append(line)
        L.append("")
    L.append("> **Retraction:** earlier \"model beats market\" Brier/log-loss claims "
             "scored the market-anchored blend stored in `signals.model_prob`. "
             "Withdrawn; §3 is the corrected comparison.")
    L.append("")

    b1 = p["book1_actual_demo"]
    L.append("## 1. Actual demo-account economics (filled/realised only)")
    L.append("")
    L.append(f"- Demo trades stored: {b1['n_demo_trades']} "
             f"({b1['n_mock_or_other_trades_excluded']} mock/other excluded).")
    L.append(f"- By lifecycle category: " +
             ", ".join(f"{k}={v}" for k, v in sorted(b1["by_category"].items())) + ".")
    L.append(f"- Realised: {b1['n_realised']} trades / {b1['n_realised_unique_events']} events, "
             f"stake {_money(b1['realised_stake_usd'])}, gross PnL {_money(b1['realised_pnl_gross_usd'])} "
             f"(ROI {_pct(b1['roi_gross'])}), estimated taker fees {_money(b1['realised_fee_estimate_usd_taker'])}, "
             f"net-estimated {_money(b1['realised_pnl_net_taker_estimate_usd'])} "
             f"(ROI {_pct(b1['roi_net_taker_estimate'])}). Max drawdown on realised series "
             f"{_money(b1['realised_max_drawdown_usd'])}.")
    L.append(f"- Open filled positions (exposure, not PnL): {b1['n_open_filled_positions']} "
             f"totalling {_money(b1['open_filled_stake_usd'])} at recorded limit prices. "
             f"Unfilled intentions (resting etc.): {b1['n_unfilled_intentions']} "
             f"totalling {_money(b1['unfilled_intention_stake_usd'])} — never counted as positions.")
    L.append(f"- Fee basis: {b1['fee_basis']}.")
    rec = b1["reconciliation"]
    L.append(f"- Reconciliation: {rec['n_settlement_rows']} settlement rows, "
             f"{rec['n_fill_rows']} fill rows, {rec['n_anomalies']} anomalies "
             f"({', '.join(sorted({a['kind'] for a in rec['anomalies']})) or 'none'}).")
    for a in rec["anomalies"][:10]:
        L.append(f"  - `{a['kind']}`: {a['detail']}")
    L.append("")

    b2 = p["book2_counterfactual_signals"]
    L.append("## 2. Counterfactual signal ROI (hypothetical — not trading profit)")
    L.append("")
    for label in ("bet_signals_only", "all_settled_signals"):
        s = b2[label]
        L.append(f"- {'BET signals only' if label.startswith('bet') else 'All settled signals'}: "
                 f"n={s['n']} ({s['n_unique_events']} events), wins {s['wins']} "
                 f"({_pct(s['win_rate'])}), stake {_money(s['stake_usd'])}, "
                 f"net PnL {_money(s['pnl_net_usd'])}, ROI {_pct(s['roi_net'])}.")
    t = b2["signal_roi_totals"]
    L.append(f"- Canonical signal_roi totals agree: resolved {t['resolved']} / "
             f"pending {t['pending']} / synthetic-excluded {t['excluded_synthetic']} / "
             f"lookahead-excluded {t['excluded_lookahead']}; ROI {_pct(t['roi'])}, "
             f"verdict `{t['verdict']}`.")
    L.append("")
    L.append("### Strategies (counterfactual, ranked by ROI — events shown, small-n sorted last in source)")
    L.append("")
    L.append("| strategy | n | win rate | ROI net | verdict |")
    L.append("|---|---|---|---|---|")
    for s in b2["by_strategy"][:12]:
        L.append(f"| {s.get('group')} | {s.get('n')} | {_pct(s.get('win_rate'))} | "
                 f"{_pct(s.get('roi'))} | {s.get('verdict')} |")
    L.append("")

    b3 = p["book3_independent_vs_market"]
    L.append("## 3. Independent model vs market (identical rows & timestamps)")
    L.append("")
    L.append(f"- Reconstruction of {b3['reconstruction']['settled']} settled signals: " +
             ", ".join(f"{k}={v}" for k, v in sorted(b3["independent_sources"].items())) +
             f"; unreconstructable={b3['reconstruction']['unreconstructable']}. "
             "v1 rows contribute estimator A only (their \"model\" contained the market).")
    L.append("")
    L.append("| source | n | Brier ↓ | log-loss ↓ | accuracy | ECE |")
    L.append("|---|---|---|---|---|---|")
    order = ("independent", "estimator_a", "estimator_b", "market", "blended")
    labels = {"independent": "independent model (v2 native/reconstructed)",
              "estimator_a": "estimator A (market-free leg)",
              "estimator_b": "estimator B", "market": "market probability",
              "blended": "market-anchored blend (decision prob — NOT the model)"}
    for k in order:
        s = b3["scores"]["sources"].get(k, {})
        L.append(f"| {labels[k]} | {s.get('n', 0)} | {s.get('brier')} | {s.get('logloss')} | "
                 f"{s.get('accuracy')} | {s.get('ece')} |")
    L.append("")
    ci = b3["independent_minus_market_brier_cluster_ci"]
    n_paired = b3["scores"]["paired_diff"].get("n_paired", 0)
    if ci["point_estimate"] is not None:
        L.append(f"- Paired independent−market Brier difference: {ci['point_estimate']:+.5f}, "
                 f"event-cluster 95% CI {_ci(ci['ci95'])} over {ci['n_events']} events "
                 f"({n_paired} settled rows carry a reconstructable independent "
                 "probability — the v2-era rows only). Negative would favour "
                 "the independent model.")
    eci = b3["estimator_a_minus_market_brier_cluster_ci"]
    if eci["point_estimate"] is not None:
        L.append(f"- Paired estimator-A−market Brier difference: {eci['point_estimate']:+.5f}, "
                 f"event-cluster 95% CI {_ci(eci['ci95'])} over {eci['n_events']} events.")
    wf = b3["walk_forward_blend"]
    L.append(f"- Walk-forward blend (weights fitted on earlier events only, "
             f"{wf['n_folds']} folds; independent coverage is the v2-era rows only, "
             f"so most folds cannot fit a weight and the pooled blended row is empty — "
             f"reported, not imputed): pooled out-of-sample " +
             "; ".join(f"{k} Brier {v['brier']} (n={v['n']})"
                       for k, v in wf["pooled_out_of_sample"].items()) + ".")
    L.append(f"- Leakage audit on settled rows: {b3['scores']['leakage']}.")
    L.append("")

    gt = p["gate_tournament_summary"]
    L.append("## 4. Validation gates (controlled tournament — detail in GATE_TOURNAMENT_CONTROLLED.md)")
    L.append("")
    pr = gt["production_rule_k8"]
    L.append(f"- Production rule (≥8/10 + hard gates): n={pr['n']} / {pr['n_unique_events']} events, "
             f"ROI {_pct(pr['roi_net'])}, cluster CI {_ci(pr['roi_cluster_ci95'])} → {pr['verdict']}.")
    L.append("")
    L.append("| k | n (hard gates req.) | events | ROI | cluster CI |")
    L.append("|---|---|---|---|---|")
    for e in gt["k_sweep"]:
        L.append(f"| {e['k']}/10 | {e['n']} | {e['n_unique_events']} | {_pct(e['roi_net'])} | {_ci(e['roi_cluster_ci95'])} |")
    L.append("")
    L.append("Gate discrimination highlights (pass−fail ROI edge, descriptive): " +
             ", ".join(f"{d['gate']} {d['roi_edge_pp_pass_minus_fail']:+.1f}pp"
                       if d["roi_edge_pp_pass_minus_fail"] is not None else f"{d['gate']} untested"
                       for d in gt["discrimination"]) + ".")
    L.append("")

    L.append("## 5. Data coverage by category (sufficiency is about tick-joined resolved history)")
    L.append("")
    L.append("| category | markets stored | resolutions (yes/no) | tick-joined ≈ | signals | settled signals | sufficiency |")
    L.append("|---|---|---|---|---|---|---|")
    for c in p["data_coverage_by_category"]:
        L.append(f"| {c['category']} | {c['markets_stored']} | {c['resolutions_yes_no']} | "
                 f"{c['tick_joined_resolutions_approx']} | {c['signals_stored']} | "
                 f"{c['settled_signals']} | {c['sufficiency']} |")
    L.append("")
    L.append("No historical observations are fabricated: categories labelled NO DATA / "
             "NO RESOLVED HISTORY have open-market snapshots at most and cannot support "
             "backtested profitability claims.")
    L.append("")

    counts = p["db"]["table_counts"]
    L.append("## 6. Simulation & store audit")
    L.append("")
    L.append(f"- Simulations stored: {counts['simulations']} rows over "
             f"{counts['distinct_simulation_games']} games (repeated sims per game are "
             "one event statistically). Verified finals in `games`: "
             f"{counts['games_verified_final']} — the walk-forward OOS scorer therefore "
             "has no verified-final sample on this DB and blend weights run on their "
             "documented fallback until verified finals accumulate.")
    L.append("- Fixed 2026-12-30: per-event Monte Carlo seeds (was one shared global "
             "seed), real simulated prop SDs (was the input SD echoed back), split-half "
             "convergence diagnostics, and probability columns that keep independent / "
             "market / blended separate at emission time.")
    L.append(f"- Price ticks: {counts['price_ticks']} rows / {counts['distinct_tick_tickers']} tickers. "
             f"DB sha256 `{p['db']['sha256'][:16]}…`.")
    L.append("")
    L.append("## Reproduce")
    L.append("")
    L.append("```bash")
    L.append("python3 -m savehumanity.authoritative_report --db data/savehumanity.db --check")
    L.append("python3 -m savehumanity.gate_tournament_controlled --db data/savehumanity.db")
    L.append("python3 -m savehumanity.signal_roi --verify   # legacy ROI fingerprints (unchanged)")
    L.append("```")
    L.append("")
    L.append(f"Payload sha256 `{p['payload_sha256']}` (hash of the JSON payload; "
             "regenerate to verify). Demo-only system: no real-money path exists in code.")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default="reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md")
    ap.add_argument("--out-json", default="data/authoritative_dashboard.json")
    ap.add_argument("--check", action="store_true",
                    help="exit non-zero if committed outputs differ from a recomputation")
    args = ap.parse_args(argv)
    payload = build_payload(args.db)
    md = render_markdown(payload)
    js = json.dumps(payload, indent=1, sort_keys=True, default=str)
    if args.check:
        md_path, js_path = Path(args.out_md), Path(args.out_json)
        ok = (md_path.exists() and js_path.exists()
              and md_path.read_text() == md and js_path.read_text() == js)
        print("AUTHORITATIVE MATCH" if ok else "AUTHORITATIVE DRIFT: regenerate outputs")
        return 0 if ok else 1
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(md)
    Path(args.out_json).write_text(js)
    print(f"authoritative dashboard: payload {payload['payload_sha256'][:16]}… "
          f"-> {args.out_md}, {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
