"""Payload assembly, rankings/correlations, open questions, suggestions,
markdown reports and the standalone dashboard (projection vs bet split).

Dashboard headline discipline: the disagreement between the two
estimators is the headline confidence signal, never a single blended
rating. Where only the market-slate estimator exists, the dashboard
says so instead of inventing a second number.
"""
from __future__ import annotations

import html
import json
import time
from collections import Counter, defaultdict

from .core__sh8b476043 import (SESSION, fmt_ts, md_table, money, parse_ts,
                               pearson, rows, spearman, wilson_interval)
from .gates_staking__sh8b476043 import gate_audit, staking_audit
from .slate__sh8b476043 import (category_coverage, daily_slate,
                                nine_of_ten_parlay_candidates)
from .timeprice_weather__sh8b476043 import (price_moves_audit, time_price_study,
                                            weather_study)

# Resolution of the two CLOSED demo trades against ESPN Dec-25 finals
# (Tier-B single source; canonical DB games rows were never marked final,
# so canonical settlement never fired — see LIMITATIONS).
TRADE_RESOLUTIONS_ESPN = {
    1: {"espn_final": "PHI 126 @ LAL 104", "kalshi_yes_resolves": "NO",
        "had_it_held": "payout $0.00 (cost $2.50 lost in full); HARD_STOP exit at $0.01 recovered $1.25"},
    2: {"espn_final": "OKC 114 @ MIN 107", "kalshi_yes_resolves": "YES",
        "had_it_held": "payout $6.00 (+$3.66); THESIS_INVALIDATED exit at $0.50 crystallised +$0.66 and forfeited $3.00"},
    3: {"espn_game": "PHX @ DAL Dec 26, ESPN in-progress/scheduled at fetch", "kalshi_yes_resolves": "pending (game not final at fetch)"},
}


def rankings_and_correlations(conn, gates, staking):
    trades = staking["trades"]
    by_pnl = sorted([t for t in trades if t["pnl_usd"] is not None],
                    key=lambda t: -float(t["pnl_usd"]))
    # Event-type / strategy signal ranking with Wilson CIs on BET rate.
    sigs = gates["per_signal"]
    groups = defaultdict(list)
    for s in sigs:
        groups[s["strategy_id"] or "?"].append(s)
    strat_rows = []
    for strat, ss in groups.items():
        bets = sum(1 for s in ss if s["decision"] == "BET")
        evs = [float(s["ev_per_contract"]) for s in ss if s["ev_per_contract"] is not None]
        lo, hi = wilson_interval(bets, len(ss))
        strat_rows.append({
            "strategy_id": strat, "n_signals": len(ss), "bets": bets,
            "bet_rate": round(bets / len(ss), 4) if ss else None,
            "bet_rate_wilson95": [lo, hi],
            "mean_ev_usd": round(sum(evs) / len(evs), 4) if evs else None,
            "mean_gate_passes": round(sum(s["n_pass"] for s in ss) / len(ss), 2) if ss else None,
            "small_n_flag": len(ss) < 30,
        })
    strat_rows.sort(key=lambda r: -(r["mean_ev_usd"] or -9))
    # Category ranking uses stored trade category (resting trades are all NBA).
    cat_rows = []
    cats = defaultdict(list)
    for t in trades:
        cats[t["ticker"].split("-")[0]].append(t)  # series prefix as event type proxy
    for cat, ts in cats.items():
        settled = [t for t in ts if t["pnl_usd"] is not None]
        cat_rows.append({"event_type_series_prefix": cat, "n_trades": len(ts),
                         "closed": len(settled),
                         "realized_pnl_usd": round(sum(float(t["pnl_usd"]) for t in settled), 2),
                         "open_cost_usd": round(sum(float(t["cost_usd"] or 0) for t in ts
                                                    if t["status"] not in ("closed", "settled")), 2)})
    cat_rows.sort(key=lambda r: -r["realized_pnl_usd"])
    evs = [s["ev_per_contract"] for s in sigs]
    prices = [s["price_usd"] for s in sigs]
    probs = [s["model_prob"] for s in sigs]
    sims = rows(conn, "SELECT disagreement, blended_home_win, market_home_win, "
                      "estimator_a_home_win, estimator_b_home_win FROM simulations")
    latest_sim = sims[-1] if sims else None
    return {
        "trades_by_pnl_ranking": by_pnl,
        "strategy_ranking": strat_rows,
        "event_type_ranking": cat_rows,
        "correlations": {
            "model_prob_vs_price_pearson": pearson(probs, prices),
            "model_prob_vs_price_spearman": spearman(probs, prices),
            "ev_vs_price_pearson": pearson(evs, prices),
            "note": "Positive model-vs-price correlation is expected (signals are chosen near market); "
                    "it is NOT evidence of edge. Edge evidence requires settled outcomes vs price paid.",
        },
        "latest_simulation": latest_sim,
        "n_simulations_rows": len(sims),
        "disagreement_summary": ({
            "mean": round(sum(float(s["disagreement"]) for s in sims if s["disagreement"] is not None) / max(1, sum(1 for s in sims if s["disagreement"] is not None)), 4),
            "max": max((float(s["disagreement"]) for s in sims if s["disagreement"] is not None), default=None),
        } if sims else None),
        "trade_resolutions_espn": {str(k): v for k, v in TRADE_RESOLUTIONS_ESPN.items()},
    }


def open_questions(payload, conn):
    g = payload["gates"]; s = payload["staking"]; r = payload["rankings"]
    tp = payload["time_price"]; wm = payload["weather"]
    n_settled = conn.execute(
        "SELECT COUNT(*) FROM trades WHERE status='settled'").fetchone()[0] if True else 0
    qs = [
        {"q": f"RSK: RISK_LIMITS is the top blocker AND a hard gate — how many of its failures are 'units planned = 0 on negative-EV signals' (ladder semantics) rather than true risk breaches?",
         "test": "Join validation_gates.value for RISK_LIMITS=0 rows; re-score decisions under '0-unit plan passes RISK_LIMITS, EDGE_EV still rejects'. Accept only if BET/REJECT set is unchanged (attribution-only fix). Requires new pre-registration; never edit a frozen spec.",
         "informs": "v3 gate semantics; pass-fraction honesty"},
        {"q": f"Near-miss cohort: {g['near_miss_count']} REJECTs passed >=7/10 with EV>0. Do they win at their model rate counterfactually?",
         "test": "Settle the cohort from verified finals (Kalshi resolutions / Tier-A scores), compare win rate + mean EV vs the BET cohort. If near-misses win at model rate, the blocking gate — not the model — is the problem. n needed: >=30 per cohort before any threshold move.",
         "informs": "whether 75% is the right bar, or a specific gate is mis-calibrated"},
        {"q": "Settlements are 0 and market_resolutions is empty: resting trades have no settlement path in the committed DB (games.verified=0 for all 30 games). Which link breaks first — finals ingest, games linkage, or resolution polling?",
         "test": "Trace one resting ticker end-to-end (trade 3, KXNBAGAME-26DEC26PHXDAL-PHX): markets.game_id -> games row -> settlement inputs. Log the exact missing link per ticker.",
         "informs": "unblocks ALL calibration/ROI claims; currently every 'performance' number is signal-level, not trade-level"},
        {"q": f"Thesis-exit lesson (trade 2): exit fired at $0.50 vs entry $0.39 (+$0.11 favourable) because model EV at the new price went negative; the YES still resolved YES (OKC won 114-107). Should THESIS_INVALIDATED require EV < -$0.03 (a margin beyond MC noise) instead of EV < 0?",
         "test": "Replay exit engine on stored ticks for all 10 trades under EV<0 vs EV<-$0.03 vs EV<-0.05; compare exit PnL vs hold-to-resolution PnL (using ESPN finals for Dec-25 games, Kalshi resolutions when they land).",
         "informs": "exit-rule v2 pre-registration"},
        {"q": f"Valid-book scarcity: only {tp['valid_share_pct']}% of ticks (and a small minority of markets) carry a quotable two-sided book. Is the demo feed's 0/0 + 0/1 pattern a collector bug (wrong fields) or real demo illiquidity?",
         "test": "Compare raw Kalshi demo orderbook payloads for 20 tickers against stored ticks in Actions (secrets present there); check whether yes_bid_cents=0 truly means no bid.",
         "informs": "whether LIQUIDITY gate inputs and all time-price stats are computable at all"},
        {"q": f"Jumps: {tp['jumps_ge_10c_valid_only_within_1h']} valid-book jumps >=$0.10 within 1h exist in ticks, vs {payload['price_moves']['n_price_moves_stored']} stored price_moves of which {payload['price_moves']['extreme_share_pct']}% touch 0/1 extremes (book-appearance artifacts). After an injury-news timestamp, do valid jumps persist 30m (drift) or revert?",
         "test": "Event-study valid jumps around injury_diffs timestamps (currently 0 diffs stored — blocker) and around ESPN injury-report revision times; persistence = tradable drift candidate.",
         "informs": "SH-STRAT-004-style drift strategy; news-link requirement"},
        {"q": "Kalshi close_time lags tip by 1-3 days for game markets, so seconds_to_close does NOT measure time-to-resolution for sports. How much of the canonical 'time-price convergence' is an artifact of that lag?",
         "test": "Rebuild seconds_to_resolution from tip_time (ESPN/official schedule) instead of close_time; recompute bucketed jump rates and |mid-0.5| convergence. Compare shapes.",
         "informs": "correct theta/convergence feature for every strategy"},
        {"q": f"Weather: {wm['weather_closing_2026_12_26']} brackets close today but {wm['closing_today_with_valid_book_now']} carry a valid book and forecast revisions exist only for the synthetic seed ticker. What is dPrice/dForecast on REAL weather series?",
         "test": "Wire NWS forecast revisions (api.weather.gov, no key) keyed by Kalshi station/city mapping + valid-book ticks only; run revision_event_study per ticker once n>=10 real revisions exist. Until then SH-STRAT-004 stays paper-only.",
         "informs": "weather strategy promotion decision"},
        {"q": "Legacy v1 signals planned up to 5 units; standardized v2 caps at 1. What would v1-era exposure have been in dollars, and did any v1 plan ever reach an order?",
         "test": f"Staking audit: {s['legacy_v1_over_cap_signals']} signals over cap, units distribution {s['signal_units_distribution']}. Cross-check client_order_ids: all 10 real trades are 0.25u v2/005 — confirm no v1 order was ever sent.",
         "informs": "retrospective risk report; proves cap is enforced at order time, not just in prose"},
        {"q": "MBB/WBB have no games on 2026-12-26 (verified negative on ESPN) yet the mandate spans them: is the Dec-27+ slate reachable by the same collectors, or does the marketplace-close lag hide them?",
         "test": "Re-run daily_slate for 2026-12-27/28 ticker game-dates for KXNCAAMB/KXNCAAWB series in the next Actions cycle; count full_game + prop series present.",
         "informs": "NCAA coverage claim in reports"},
        {"q": "9-of-10 parlay legs: every players row is synthetic and player_game_stats is empty. What is the REAL last-10 hit-rate distribution, and does 9/10 survive multiple-testing correction across all players?",
         "test": "Ingest official per-game player logs (Tier-A), compute over-rates for every player/stat/line, apply BH correction; only then price parlays with measured rho (copula), printing naive product beside it.",
         "informs": "STRAT-003 promotion; currently blocked on data, correctly"},
        {"q": "Calibration n=0 settled. Which estimator (A, B, blend, market) deserves weight once n>=30 settles — and does disagreement predict error (the headline-confidence hypothesis)?",
         "test": "Log-loss/Brier per estimator on settled games only; regress |model_p - outcome| on simulations.disagreement. Promote blend weights only on held-out games.",
         "informs": "market-anchored prior weights; staking ladder tiers"},
    ]
    return qs


def suggestions(payload):
    tp = payload["time_price"]; pm = payload["price_moves"]
    return [
        {"title": "Filter every price statistic to valid books (0<bid<=ask<1) and label the discarded share",
         "status": "TESTED this session (isolated module): valid share and artifact inflation measured",
         "evidence": f"valid ticks = {tp['valid_share_pct']}% of stored ticks; stored price_moves touching extremes = {pm['extreme_share_pct']}%",
         "next": "Integrate valid-only filter into canonical price_tracker.detect_moves + deep_analysis.time_price (owner: integration agent; conflicts with in-flight #96 — coordinate there)"},
        {"title": "Track seconds-to-TIP separately from seconds-to-close for sports markets",
         "status": "PROPOSED with measured lag (game-date vs close_time in daily slate)",
         "evidence": "Dec-26 NBA game markets close Dec 28-29 in DB snapshot",
         "next": "Add tip_time-sourced seconds_to_resolution at ingest; keep close_time for settlement scheduling"},
        {"title": "THESIS_INVALIDATED exit needs an EV margin (e.g. EV < -$0.03), not EV < 0",
         "status": "TESTABLE NOW on Dec-25 games (trade 2 counterfactual in trade report)",
         "evidence": "Trade 2 exit at +$0.11 favourable move forfeited $3.00 vs hold-to-resolution",
         "next": "Replay exits on stored ticks under margin variants; pre-register winner as exit v2"},
        {"title": "Settle via Kalshi resolution poll as a redundant path when games linkage is missing",
         "status": "PROPOSED (blocker documented: market_resolutions empty, all games verified=0)",
         "evidence": "ESPN Dec-25 finals exist while DB games rows still say scheduled/unverified",
         "next": "Poll settled markets daily; map ticker -> YES/NO outcome into market_resolutions; settle resting trades from it"},
        {"title": "Weather: wire NWS revisions keyed to real KXHIGH stations before any weather bet",
         "status": "BLOCKED on data wiring (0 actuals, synthetic-only revisions)",
         "evidence": f"weather brackets closing today: {payload['weather']['weather_closing_2026_12_26']}, valid books now: {payload['weather']['closing_today_with_valid_book_now']}",
         "next": "Station/city map from market titles; record_revision on each NWS cycle; valid-book-only event study"},
        {"title": "Drop-one-gate ablation as a standing weekly report",
         "status": "IMPLEMENTED in isolated module (gates_staking.gate_audit)",
         "evidence": "ablation table in trade report",
         "next": "Promote to canonical weekly research cycle after integration review"},
    ]


def build_payload(db_path, as_of_ts=None, slate_date="2026-12-26"):
    as_of_ts = as_of_ts or time.time()
    from .core__sh8b476043 import connect_ro
    conn = connect_ro(db_path)
    try:
        gates = gate_audit(conn)
        staking = staking_audit(conn)
        slate = daily_slate(conn, as_of_ts, slate_date)
        cats = category_coverage(conn, as_of_ts)
        parlays = nine_of_ten_parlay_candidates(conn)
        tp = time_price_study(conn)
        pm = price_moves_audit(conn)
        wm = weather_study(conn, as_of_ts)
        rankings = rankings_and_correlations(conn, gates, staking)
        payload = {
            "session": SESSION, "tag": "sh8b476043",
            "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(as_of_ts)),
            "as_of_ts": as_of_ts, "slate_date": slate_date, "db_path": str(db_path),
            "gates": gates, "staking": staking, "slate": slate,
            "category_coverage": cats, "parlays_9of10": parlays,
            "time_price": tp, "price_moves": pm, "weather": wm,
            "rankings": rankings,
            "portfolio_note": ("Canonical DB snapshot: 10 demo trades (2 closed via exits, "
                               "8 resting, 0 settled as of generation). This pack never "
                               "places orders and never mutates the DB."),
        }
        payload["open_questions"] = open_questions(payload, conn)
        payload["suggestions"] = suggestions(payload)
        # Strip bulky per-signal rows from the published JSON? Keep them:
        # they are the audit trail. Size is modest (~193 rows).
        return payload
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def _trade_table(payload):
    rows_out = []
    for t in payload["staking"]["trades"]:
        res = payload["rankings"]["trade_resolutions_espn"].get(str(t["trade_id"]), {})
        res_txt = ""
        if res.get("kalshi_yes_resolves"):
            res_txt = f"{res.get('espn_final','')} -> YES resolves {res['kalshi_yes_resolves']}"
        elif res.get("kalshi_yes_resolves") is None and res.get("espn_game"):
            res_txt = res["espn_game"]
        rows_out.append([
            t["trade_id"], t["ticker"], t["side"], t["contracts"],
            money(t["price_usd"], 2), t["units"], money(t["cost_usd"], 2),
            t["status"], (t["outcome"] or "—"), money(t["pnl_usd"], 2),
            "; ".join(t["flags"]) or "—", res_txt,
            (t["entry_reason"] or "")[:300], (t["exit_reason"] or "—")[:300],
        ])
    return md_table(
        ["#", "Ticker", "Side", "Ctr", "Price $", "Units", "Cost $", "Status",
         "Outcome", "PnL $", "Flags", "Resolution (ESPN Tier-B)",
         "Entry reasoning", "Exit reasoning"], rows_out)


def render_trade_report(payload):
    g, s, r = payload["gates"], payload["staking"], payload["rankings"]
    tp, pm, wm = payload["time_price"], payload["price_moves"], payload["weather"]
    lines = [
        f"# TRADE ANALYSIS & STRATEGY RESEARCH — session sh8b476043",
        "",
        f"_Generated {payload['generated_at_utc']} UTC from the committed canonical DB "
        f"(read-only). Kalshi DEMO only; this pack places no orders._",
        "",
        "> **PROVENANCE:** signals/trades mix SEED_SYNTHETIC seed rows (never bettable, "
        "PROVENANCE hard gate fails by design) with kalshi_demo market-slate rows. "
        "Settled trades in DB: **0**. ESPN finals below are Tier-B single-source "
        "cross-checks fetched 2026-12-26, not Tier-A verification.",
        "",
        "## Portfolio summary (Kalshi DEMO, canonical DB snapshot)",
        md_table(["Metric", "Value"], [
            ["Trades in DB", len(s["trades"])],
            ["Closed (exit) trades", sum(1 for t in s["trades"] if t["status"] in ("closed", "settled"))],
            ["Settled trades", sum(1 for t in s["trades"] if t["status"] == "settled")],
            ["Realized PnL on closed trades ($)", s["closed_trades_pnl_usd"]],
            ["Open (resting) cost basis ($)", s["open_cost_usd"]],
            ["Signals logged", g["n_signals"]],
            ["BET signals", g["stored_bets"]],
            ["1 unit ($)", s["unit_usd"]],
        ]),
        "## Every trade placed — reasoning, flags, resolution",
        _trade_table(payload),
        "### Exit lessons (verified against ESPN Dec-25 finals)",
        "- **Trade 1** (LAL YES @ $0.02, 125 ctr): PHI won 126-104, so YES resolves NO. "
        "HARD_STOP exit at $0.01 recovered $1.25 of the $2.50 cost — holding would have returned $0. "
        "Exit correct; entry was a penny-price lottery the 1-unit ladder priced at only 0.25u.",
        "- **Trade 2** (OKC YES @ $0.39, 6 ctr): OKC won 114-107, YES resolves YES. "
        "THESIS_INVALIDATED exit at $0.50 (+$0.11 favourable!) crystallised +$0.66 but forfeited "
        "$3.00 vs hold-to-settlement (+$3.66). Model p was 0.485 vs price 0.50 — inside MC noise "
        "(stderr 0.0035 is small, but estimator disagreement was 0.21). Candidate fix: require "
        "EV < -$0.03 for thesis exits (see Open Questions).",
        "",
        "## Validation gates — 10 per event, >=75% rule, recomputed",
        f"- Rule: {g['decision_rule']}",
        f"- Signals with exactly 10 gate rows: **{g['signals_with_exactly_10_gates']}/{g['n_signals']}**; "
        f"gate rows total {g['n_gate_rows']}; distinct gate names {len(g['distinct_gate_names'])} "
        f"(two taxonomies: dual-estimator set vs market-slate set — see taxonomy table).",
        f"- Decision mismatches (stored vs recomputed from stored gate rows): **{g['n_mismatches']}**.",
        f"- Pass-count distribution: {g['pass_count_distribution']}",
        f"- Near-miss cohort (>=7/10, EV>0, REJECT): **{g['near_miss_count']}** signals "
        f"(distinct ticker/strategy/prob/price keys in DB: {g.get('distinct_signal_keys')} of "
        f"{g['n_signals']} rows — seed signals recur ~13x across cycles, so read cohort sizes deduplicated).",
        f"- RISK_LIMITS failure reasons (parsed from stored values): {g.get('risk_limits_fail_reasons')} — "
        "the dominant mode is 'units planned = 0' on negative/sub-tier EV, i.e. the hard gate double-counts "
        "the EDGE_EV rejection; dropping RISK_LIMITS in ablation therefore mostly promotes already-rejected "
        "negative-EV signals and must NOT be read as '56 missed bets'.",
        f"- Threshold sweep (BETs if bar were changed): {g['threshold_sweep_bets']}",
        f"- Corr(gate passes, EV): Pearson {g['corr_gate_passes_vs_ev_pearson']}, Spearman {g['corr_gate_passes_vs_ev_spearman']}.",
        "",
        "### Per-gate profile (worst first)",
        md_table(["Gate", "Evaluated", "Pass rate", "Failed on +EV signals"],
                 [[x["gate"], x["evaluated"], x["pass_rate"], x["failed_positive_ev"]] for x in g["gate_profile"]]),
        "### Drop-one-gate ablation (new BETs if that gate were removed, 9-gate 75% rule)",
        md_table(["Dropped gate", "New BETs"],
                 [[k, v["new_bets_if_dropped"]] for k, v in sorted(g["drop_one_gate_ablation"].items(), key=lambda kv: -kv[1]["new_bets_if_dropped"])]),
        "### Gate taxonomy by strategy",
        md_table(["Strategy", "Gate set"],
                 [[k, ", ".join(v)] for k, v in g["taxonomy_by_strategy"].items()]),
        "### Near-miss cohort (top 15)",
        md_table(["Signal", "Ticker", "Strategy", "Passes", "Failed gates", "EV $/ctr"],
                 [[x["signal_id"], x["ticker"], x["strategy_id"], x["n_pass"], ", ".join(x["failed_gates"]), x["ev_per_contract"]] for x in g["near_miss_top"][:15]]),
        "",
        "## 1-unit confidence staking — standardization audit",
        f"- Standard: {s['standard']}",
        f"- Stored signal units distribution: {s['signal_units_distribution']}",
        f"- BET signals: {s['bet_signals']}, total planned units {s['bet_units_total']}, max {s['bet_units_max']}.",
        f"- Legacy v1 signals over the 1-unit cap: **{s['legacy_v1_over_cap_signals']}** "
        "(v1 ladder allowed 0-5u; all 10 real demo trades are v2/005 at 0.25u — no v1 order appears to have been sent).",
        f"- EV recomputation mismatches (>|$0.0001|/ctr): {s['n_ev_mismatches_gt_1e4']}.",
        md_table(["Kind", "Signal", "Strategy", "Units", "Note"],
                 [[v["kind"], v.get("signal_id"), v.get("strategy_id"), v.get("units"), v.get("note", "")] for v in s["violations"][:30]]),
        "",
        "## Rankings — best trades & best event types",
        "### Trades by realized PnL (closed only; settled = 0, so this is exit PnL, not settlement ROI)",
        md_table(["Rank", "Trade", "Ticker", "PnL $", "Status"],
                 [[i + 1, t["trade_id"], t["ticker"], t["pnl_usd"], t["status"]] for i, t in enumerate(r["trades_by_pnl_ranking"])]),
        "### Strategies / event families (signals; small-n flagged, never trusted silently)",
        md_table(["Strategy", "Signals", "BETs", "BET rate", "Wilson95", "Mean EV $/ctr", "Mean passes", "Small-n?"],
                 [[x["strategy_id"], x["n_signals"], x["bets"], x["bet_rate"], f"{x['bet_rate_wilson95'][0]}-{x['bet_rate_wilson95'][1]}", x["mean_ev_usd"], x["mean_gate_passes"], "YES" if x["small_n_flag"] else "no"] for x in r["strategy_ranking"]]),
        "### Event types by demo trades (series prefix)",
        md_table(["Series prefix", "Trades", "Closed", "Realized $", "Open cost $"],
                 [[x["event_type_series_prefix"], x["n_trades"], x["closed"], x["realized_pnl_usd"], x["open_cost_usd"]] for x in r["event_type_ranking"]]),
        f"- Correlations: {r['correlations']}",
        f"- Latest simulation row: n={r['n_simulations_rows']}, disagreement summary {r['disagreement_summary']}, "
        f"latest {r['latest_simulation']}",
        "",
        "## Time x price (valid books only) + jump audit",
        f"- Valid quotable ticks: **{tp['valid_share_pct']}%** ({tp['ticks_valid_book']:,}/{tp['ticks_total']:,}); "
        f"tight (spread <= $0.10) valid ticks: {tp.get('tight_valid_share_pct')}% "
        f"({tp.get('ticks_valid_tight_spread_le_10c', 0):,}); "
        f"tickers with any valid book: {tp['tickers_with_any_valid_book']:,}/{tp['tickers_total']:,}. "
        "Most valid ticks repeat an unchanged quote (mean |delta mid| ~ $0.00 in near buckets) — "
        "the collector polls far more often than the demo book updates.",
        md_table(["Seconds-to-close bucket", "Pairs", "Mean |Δmid| $", "Jump rate >=10c", "Jumps", "Mean spread $"],
                 [[b["bucket"], b["pairs"], b["mean_abs_delta_usd"], b["jump_rate_ge_10c"], b["jumps"], b["mean_spread_usd"]] for b in tp["valid_only_buckets"]]),
        f"- Valid-only jumps >=$0.10 within 1h: **{tp['jumps_ge_10c_valid_only_within_1h']}**. "
        f"Stored price_moves: {pm['n_price_moves_stored']}, touching 0/1 extremes: {pm['n_touching_book_extremes_le_1c_or_ge_99c']} "
        f"({pm['extreme_share_pct']}%) — mostly book-appearance artifacts, not information.",
        f"- News linkage on stored moves: {pm['news_status_counts']}; with URLs: {pm['n_with_news_links']}.",
        f"- Convergence proxy |mid-0.5| by bucket: {tp['mean_abs_mid_minus_half_by_bucket']}",
        f"- Per-ticker corr(|mid-0.5|, seconds_to_close): {tp['per_ticker_corr_absmid_vs_seconds_to_close']}",
        "",
        "## Weather markets",
        f"- {wm['finding']}",
        md_table(["Metric", "Value"], [
            ["Weather markets in DB", wm["weather_markets_in_db"]],
            ["Closing 2026-12-26", wm["weather_closing_2026_12_26"]],
            ["…with valid book now", wm["closing_today_with_valid_book_now"]],
            ["…with positive last price", wm["closing_today_with_positive_last_price"]],
            ["Weather-prefix ticks (valid)", f"{wm['ticks_weather_prefix_valid_book_rows']:,}/{wm['ticks_weather_prefix_rows']:,}"],
            ["Forecast revisions by ticker", json.dumps(wm["forecast_revisions_by_ticker"])],
            ["Weather actuals rows", wm["weather_actuals_rows"]],
        ]),
        "",
        "## 9-of-10 parlay legs (players table)",
        f"- {payload['parlays_9of10']['provenance_warning']}",
        f"- Legs >=9/10: {payload['parlays_9of10']['n_legs_ge_9_of_10']}; top-3 naive product "
        f"{payload['parlays_9of10']['top3_naive_product']} (independence assumption; honest pricing is in-simulation).",
        "",
        "## Open questions (data-driven; answering these most increases performance)",
    ]
    for i, q in enumerate(payload["open_questions"], 1):
        lines += [f"{i}. **{q['q']}**", f"   - Test: {q['test']}", f"   - Informs: {q['informs']}"]
    lines += ["", "## Suggestions & changes (this session)", ""]
    for sg in payload["suggestions"]:
        lines += [f"- **{sg['title']}** — status: {sg['status']}. Evidence: {sg['evidence']}. Next: {sg['next']}"]
    lines += [
        "",
        "## Limitations for manual review (session-scoped; canonical LIMITATIONS.md governs)",
        "- Sandbox egress to Kalshi/NBA/NWS is blocked (SSL syscall failure); live verification routes through GitHub Actions secrets or the fetch tool (ESPN only, Tier-B).",
        "- No KALSHI_* keys exist in this sandbox environment (names checked, values never read); zero orders placed by this pack. Auth-check attempts are logged in the session log.",
        "- ESPN was fetched once per league/date in this session; in-progress scores are point-in-time, spreads/totals are DraftKings-via-ESPN display odds.",
        "- Canonical gate taxonomy duplication (12 names, 2 sets) is documented here, not fixed — claimed by issue #95. Workflow consolidation is #71. Defects #108-#111 are #123/#122. This pack deliberately overlaps none of them.",
        "",
    ]
    return "\n".join(lines) + "\n"


def render_daily_slate(payload):
    sl = payload["slate"]
    lines = [
        f"# DAILY SLATE — {sl['slate_date']} (session sh8b476043)",
        "",
        f"_DB snapshot slice (max markets.retrieved_at in committed DB); seconds_to_close measured to Kalshi close_time at generation {payload['generated_at_utc']}._",
        f"> {sl['note']}",
        "",
        "## Official-ish schedule (ESPN, Tier-B, fetched 2026-12-26)",
        f"Sources: {json.dumps(sl['espn_sources'])}",
        md_table(["League", "Away", "Home", "Status at fetch", "Score", "Venue / DK line (ESPN display)", "ESPN gameId"],
                 [list(x) for x in sl["espn_today"]]),
        "",
        "## Kalshi demo full-game markets with game-date = slate date",
        f"Count: {len(sl['sports_full_game_today'])} (valid books: "
        f"{sum(1 for r in sl['sports_full_game_today'] if r['valid_book'])}). "
        "Prices are USD per $1 contract as stored (cents/100).",
        md_table(["Ticker", "Title", "Bid $", "Ask $", "Mid $", "Last $", "Secs to close", "OI", "Valid book?"],
                 [[r["ticker"], r["title"], r["yes_bid_usd"], r["yes_ask_usd"], r["yes_mid_usd"],
                   r["last_price_usd"], r["seconds_to_close"], r["open_interest"],
                   "yes" if r["valid_book"] else "NO"] for r in sl["sports_full_game_today"][:80]]),
        "",
        "## Kalshi demo player props with game-date = slate date",
        f"Count: {sl.get('sports_props_today_total', len(sl['sports_props_today']))} "
        f"(valid-book markets among all: {sl.get('sports_props_today_valid_books_total')}; "
        f"table shows earliest-closing 80). "
        "No verified last-10 player logs exist in the DB (player_game_stats = 0 rows), "
        "so no prop leg is bettable under PROVENANCE today.",
        md_table(["Ticker", "Title", "Bid $", "Ask $", "Mid $", "Last $", "Secs to close", "OI", "Valid book?"],
                 [[r["ticker"], r["title"], r["yes_bid_usd"], r["yes_ask_usd"], r["yes_mid_usd"],
                   r["last_price_usd"], r["seconds_to_close"], r["open_interest"],
                   "yes" if r["valid_book"] else "NO"] for r in sl["sports_props_today"][:80]]),
        "",
        "## Totals / spreads with game-date = slate date",
        f"Count: {sl.get('sports_totals_spreads_today_total', len(sl['sports_totals_spreads_today']))} (table shows earliest-closing 40).",
        md_table(["Ticker", "Title", "Bid $", "Ask $", "Secs to close", "Valid book?"],
                 [[r["ticker"], r["title"], r["yes_bid_usd"], r["yes_ask_usd"], r["seconds_to_close"],
                   "yes" if r["valid_book"] else "NO"] for r in sl["sports_totals_spreads_today"][:40]]),
        "",
        "## Markets closing on the slate date (all categories)",
        f"Count: {sl['closing_today_count']} by kind {sl['closing_today_by_kind']}; "
        f"valid books among them: {sl['closing_today_valid_books']}.",
        "### Non-sports category coverage (mandate list, prefix evidence from DB titles/series)",
        md_table(["Requested category", "Prefixes", "In DB", "Future close", "Valid books (future)"],
                 [[c, ", ".join(v["prefixes"][:4]) + ("…" if len(v["prefixes"]) > 4 else ""), v["markets_in_db"], v["future_close"], v["future_valid_books"]]
                  for c, v in payload["category_coverage"]["requested_categories"].items()]),
        f"- Stored category counts in DB: {payload['category_coverage']['stored_category_counts']}",
        f"- DB total markets: {sl['total_markets_in_db']}; stored market_kind NULL: {sl['market_kind_stored_null']} "
        "(kind classified here from series_ticker — see slate module rules).",
        f"- League x kind (classified): {sl['league_kind_counts']}",
        "",
        "## 9-of-10 parlay candidate legs (synthetic seed — NOT bettable)",
        f"- {payload['parlays_9of10']['provenance_warning']}",
        md_table(["Player", "Team", "Stat line", "Last-10 over", "Empirical p", "Source"],
                 [[x["player"], x["team"], x["stat_line"], x["last10_over"], x["empirical_p"], x["source"]]
                  for x in payload["parlays_9of10"]["legs"][:20]]),
        "",
    ]
    return "\n".join(lines) + "\n"


def render_dashboard_html(payload):
    sl, s, g = payload["slate"], payload["staking"], payload["gates"]
    r, tp = payload["rankings"], payload["time_price"]
    latest = r["latest_simulation"] or {}
    dis = latest.get("disagreement")
    def esc(x):
        return html.escape("" if x is None else str(x))
    espn_rows = "".join(
        f"<tr><td>{esc(x[0])}</td><td>{esc(x[1])} @ {esc(x[2])}</td><td>{esc(x[3])}</td><td>{esc(x[4])}</td><td>{esc(x[5])}</td></tr>"
        for x in sl["espn_today"])
    bet_rows = "".join(
        f"<tr><td>{esc(t['trade_id'])}</td><td>{esc(t['ticker'])}</td><td>{esc(t['status'])}</td>"
        f"<td>{esc(t['contracts'])} @ {esc(t['price_usd'])}</td><td>{esc(t['units'])}</td><td>{esc(t['pnl_usd'])}</td></tr>"
        for t in s["trades"])
    fg_rows = "".join(
        f"<tr><td>{esc(x['ticker'])}</td><td>{esc(x['title'])}</td><td>{esc(x['yes_bid_usd'])}</td>"
        f"<td>{esc(x['yes_ask_usd'])}</td><td>{esc(x['last_price_usd'])}</td><td>{esc(x['seconds_to_close'])}</td>"
        f"<td>{'yes' if x['valid_book'] else 'NO'}</td></tr>" for x in sl["sports_full_game_today"][:40])
    return f"""<!DOCTYPE html>
<!-- session arena/8b476043-savehumanity :: projection and bet surfaces are intentionally separate -->
<html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity research dashboard — sh8b476043</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem;background:#0f1419;color:#e6edf3}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #30363d;padding:.35rem .6rem;text-align:left}}
.panel{{border:1px solid #30363d;border-radius:8px;padding:1rem;margin:1rem 0}}
.projection{{border-color:#1f6feb}} .bet{{border-color:#d29922}}
.warn{{color:#f0883e}} .small{{color:#8b949e;font-size:.85em}}
</style></head><body>
<h1>SaveHumanity — self-improving gated research (DEMO only)</h1>
<p>Generated {esc(payload['generated_at_utc'])} UTC · session {esc(payload['session'])} · read-only pack, places no orders.</p>
<section class="panel"><h2>Headline confidence: estimator disagreement</h2>
<p>{('Latest committed simulation disagreement = <strong>'+esc(dis)+'</strong> (A=' + esc(latest.get('estimator_a_home_win')) + ', B=' + esc(latest.get('estimator_b_home_win')) + ', blend=' + esc(latest.get('blended_home_win')) + ', market=' + esc(latest.get('market_home_win')) + '). The blend is printed underneath, never as the headline.') if dis is not None else 'No dual-estimator simulation row in DB snapshot — disagreement headline unavailable; market-slate signals carry one estimator only and are labelled as such.'}</p>
<p class="small">Gate rule: 10 gates/event, BET needs &ge;75% passed incl. hard gates {esc(', '.join(['PROVENANCE','RISK_LIMITS']))}. Staking: standardized 1-unit ladder (1.00/0.50/0.25/0), never above 1 unit.</p></section>
<section class="panel projection"><h2>PROJECTION surface (safe to publish; no orders)</h2>
<p>ESPN Tier-B slate {esc(payload['slate_date'])} (single source; DK lines are ESPN display odds, not Kalshi prices):</p>
<table><tr><th>League</th><th>Matchup</th><th>Status at fetch</th><th>Score</th><th>Venue / line</th></tr>{espn_rows}</table>
<p class="small">Signals: {g['n_signals']} logged, {g['stored_bets']} BET decisions in DB, {g['n_mismatches']} decision recomputation mismatches, near-miss cohort {g['near_miss_count']}.</p></section>
<section class="panel bet"><h2>BET surface (gated demo trades only)</h2>
<p>Realized (closed-exit) PnL: ${esc(s['closed_trades_pnl_usd'])} · Open cost: ${esc(s['open_cost_usd'])} · Settled trades: 0 (settlement path blocked — see trade report).</p>
<table><tr><th>#</th><th>Ticker</th><th>Status</th><th>Size @ price</th><th>Units</th><th>PnL $</th></tr>{bet_rows}</table>
<p class="warn">Resting trades have no settlement path in the committed DB (games.verified=0 everywhere, market_resolutions empty). ESPN Dec-25 finals show both closed trades' YES legs resolved (LAL: NO, OKC: YES).</p></section>
<section class="panel"><h2>Kalshi full-game markets today — price USD × seconds-to-close</h2>
<table><tr><th>Ticker</th><th>Title</th><th>Bid</th><th>Ask</th><th>Last</th><th>Secs to close</th><th>Valid book</th></tr>{fg_rows}</table>
<p class="small">Valid quotable ticks overall: {esc(tp['valid_share_pct'])}% of stored ticks ({esc(f"{tp['ticks_valid_book']:,}/{tp['ticks_total']:,}")}). Seconds-to-close uses Kalshi close_time, which lags tip by 1–3 days for game markets.</p></section>
<p class="small">Full reasoning, rankings, correlations, weather study, open questions and suggestions: TRADE_ANALYSIS__sh8b476043.md and DAILY_SLATE__sh8b476043.md in this pack.</p>
</body></html>
"""
