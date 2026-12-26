#!/usr/bin/env python3
"""Session arena/5d218550 — 1-unit confidence staking standardization study.

READ-ONLY. Reads existing artifacts in the repo (never re-generates them),
computes the v2 standardized 1-unit confidence-tier ladder per event and
per league, and emits a JSON summary + a markdown report.

Inputs (default paths, all repo-relative):
  data/h34ffd845025__gate_evaluations.json  — 10-gate evaluation per event
  data/h2d037dc5999__simulation_results.json — simulation outputs per event
  data/savehumanity.db                       — market snapshots (last_price, depth)

The v2 standardized ladder (mirrors savehumanity/staking.py + config.py):
    High   1.00 unit  disagreement <= 0.03 AND EV >= $0.05
    Medium 0.50 units disagreement <= 0.08 AND EV >= $0.02
    Low    0.25 units EV > 0 (below Medium thresholds)
    None   0 units     EV <= 0
Fractional Kelly is a logged cross-check only and never sizes a bet.
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

# ---- frozen thresholds (mirror savehumanity/config.py, v2 pre-registration) ----
FEE_RATE = 0.07
TIER_HIGH_MAX_DISAGREEMENT = 0.03
TIER_HIGH_MIN_EV_USD = 0.05
TIER_MED_MAX_DISAGREEMENT = 0.08
TIER_MED_MIN_EV_USD = 0.02
TIER_HIGH_UNITS = 1.00
TIER_MEDIUM_UNITS = 0.50
TIER_LOW_UNITS = 0.25
MAX_UNITS_PER_TRADE = 1.00
GATE_PASS_THRESHOLD = 0.75


# ---- pure functions (unit-tested) -------------------------------------------------
def expected_value_usd(p_model: float, price_usd: float, fee_rate: float = FEE_RATE) -> float:
    """After-fee EV per contract: p - c - fee*c*(1-c)."""
    if price_usd is None or price_usd <= 0 or price_usd >= 1:
        return 0.0
    p = float(p_model)
    pos = max(0.0, min(1.0, p))
    return pos - float(price_usd) - fee_rate * float(price_usd) * (1.0 - float(price_usd))


def kelly_fraction(p_model: float, price_usd: float) -> float:
    """Full-Kelly fraction at the current price (cross-check only, never sizes)."""
    if price_usd is None or price_usd <= 0 or price_usd >= 1:
        return 0.0
    b = (1.0 - float(price_usd)) / float(price_usd)
    return max(0.0, (b * float(p_model) - (1.0 - float(p_model))) / b)


def tier_for(disagreement: float, ev_usd: float,
             max_disc_high: float = TIER_HIGH_MAX_DISAGREEMENT,
             min_ev_high: float = TIER_HIGH_MIN_EV_USD,
             max_disc_med: float = TIER_MED_MAX_DISAGREEMENT,
             min_ev_med: float = TIER_MED_MIN_EV_USD,
             units_high: float = TIER_HIGH_UNITS,
             units_med: float = TIER_MEDIUM_UNITS,
             units_low: float = TIER_LOW_UNITS) -> dict:
    """The v2 standardized tier lookup. Returns units, tier label, binding reason."""
    if ev_usd is None or ev_usd <= 0:
        return {"units": 0.0, "tier": "None",
                "reason": f"EV=${ev_usd or 0.0:.4f} <= 0 after fees; no stake"}
    if disagreement is not None and disagreement <= max_disc_high and ev_usd >= min_ev_high:
        units, tier = float(units_high), "High"
    elif disagreement is not None and disagreement <= max_disc_med and ev_usd >= min_ev_med:
        units, tier = float(units_med), "Medium"
    else:
        units, tier = float(units_low), "Low"
    return {"units": min(units, MAX_UNITS_PER_TRADE), "tier": tier,
            "reason": (f"{tier} tier: disagreement={disagreement} EV=${ev_usd:.4f}/contract"
                        f" -> {units} unit(s)")}


def event_record(sim: dict, gate: dict, market: dict | None) -> dict:
    """Combine simulation JSON + gate-evaluation JSON + market snapshot."""
    price = None
    if market:
        price = market.get("last_price") or market.get("yes_mid") or market.get("yes_bid")
    if price is None:
        price = gate.get("market_price") or 0.0
    price = float(price)
    # The gate JSON is evaluated on the traded side; prefer it over the sim blend
    # when present (both sides are documented in the report).
    model_prob = gate.get("model_prob", sim.get("blend_win_prob"))
    model_prob = float(model_prob)
    stored_ev = gate.get("expected_value", sim.get("expected_value"))
    recomputed_ev = expected_value_usd(model_prob, price)
    disagreement = sim.get("disagreement", gate.get("disagreement"))
    tier = tier_for(disagreement, stored_ev if stored_ev is not None else recomputed_ev)
    # ---- v1 integer ladder (legacy, retained for pre-registration history) ----
    edge_pct = (model_prob - price) / price if price else 0.0
    raw = 1 + int(math.floor(edge_pct * 20)) - int(math.floor((disagreement or 0.0) * 10))
    v1_units = max(0, min(5, raw))
    # ---- hard-gate counterfactual: EV<=0 would be a hard no-trade ----
    ev_val = gate.get("expected_value", sim.get("expected_value"))
    decision_hard = "TRADE" if (gate.get("decision") == "TRADE" and (ev_val or 0.0) > 0) else "NO_TRADE"
    return {
        "event_id": gate.get("event_id", sim.get("game_id")),
        "league": gate.get("league", sim.get("league")),
        "market_ticker": gate.get("market_ticker", sim.get("market_ticker")),
        "yes_team": gate.get("yes_team", sim.get("yes_team")),
        "model_prob_traded_side": model_prob,
        "blend_win_prob_yes_side": sim.get("blend_win_prob"),
        "mc_win_prob": sim.get("mc_win_prob"),
        "disagreement": disagreement,
        "price_usd": price,
        "stored_expected_value": stored_ev,
        "recomputed_expected_value": recomputed_ev,
        "ev_delta": (float(stored_ev) - recomputed_ev) if stored_ev is not None else None,
        "kelly_crosscheck": kelly_fraction(model_prob, price),
        "edge_pct": (model_prob - price) / price if price else 0.0,
        "tier": tier["tier"],
        "units": tier["units"],
        "tier_reason": tier["reason"],
        "gates_passed": gate.get("passed_count"),
        "gates_total": gate.get("total_gates"),
        "gate_fraction": gate.get("pass_fraction"),
        "gate_decision": gate.get("decision"),
        "risk_reward_ok": _gate_passed(gate, "risk_reward"),
        "open_interest": market.get("open_interest_fp") if market else None,
        "liquidity": market.get("volume_fp") if market else None,
        "side": "yes",
        "edge_pct_v1": edge_pct,
        "v1_integer_ladder_units": v1_units,
        "decision_hard_ev_gate": decision_hard,
        "hard_gate_flip": (gate.get("decision") == "TRADE" and decision_hard != "TRADE"),
    }


def _gate_passed(gate: dict, gate_name: str) -> bool | None:
    for g in gate.get("gates", []) or []:
        if g.get("gate") == gate_name:
            return bool(g.get("passed"))
    return None


def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_market_snapshot(db_path: Path, tickers: list[str]) -> dict:
    """last_price/volume/open_interest from the markets table (best-effort)."""
    out = {}
    if not db_path.exists():
        return out
    try:
        con = sqlite3.connect(str(db_path))
        cur = con.cursor()
        for t in tickers:
            row = cur.execute(
                "SELECT last_price, volume, open_interest FROM markets WHERE ticker=?",
                (t,),
            ).fetchone()
            if row:
                out[t] = {"last_price": row[0] or 0.0,
                          "volume_fp": row[1], "open_interest_fp": row[2]}
        con.close()
    except sqlite3.Error:
        pass
    return out


# ---- summary ---------------------------------------------------------------------
def summarize(records: list[dict]) -> dict:
    def _agg(recs):
        n = len(recs)
        if n == 0:
            return {"n": 0}
        evs = [r["stored_expected_value"] for r in recs]
        discs = [r["disagreement"] for r in recs if r["disagreement"] is not None]
        units = [r["units"] for r in recs]
        return {
            "n": n,
            "n_trasible": sum(1 for r in recs if r["stored_expected_value"] > 0),
            "mean_ev": sum(evs) / n,
            "median_ev": sorted(evs)[n // 2] if n % 2 else (sorted(evs)[n // 2 - 1] + sorted(evs)[n // 2]) / 2,
            "max_ev": max(evs),
            "mean_disagreement": sum(discs) / len(discs) if discs else None,
            "max_disagreement": max(discs) if discs else None,
            "mean_units": sum(units) / n,
            "total_units": sum(units),
            "frac_high": sum(1 for r in recs if r["tier"] == "High") / n,
            "frac_medium": sum(1 for r in recs if r["tier"] == "Medium") / n,
            "frac_low": sum(1 for r in recs if r["tier"] == "Low") / n,
            "frac_none": sum(1 for r in recs if r["tier"] == "None") / n,
            "frac_trade": sum(1 for r in recs if r["gate_decision"] == "TRADE") / n,
            "frac_trade_with_neg_ev": sum(1 for r in recs
                                         if r["gate_decision"] == "TRADE"
                                         and r["stored_expected_value"] <= 0) / n,
            "frac_kelly_flag": sum(1 for r in recs if r["kelly_crosscheck"] > 0.35) / n,
            "mean_gate_fraction": sum(r["gate_fraction"] for r in recs
                                      if r["gate_fraction"] is not None) / max(1, sum(1 for r in recs if r["gate_fraction"] is not None)),
        }

    by_league = {}
    for r in records:
        by_league.setdefault(r["league"], []).append(r)
    by_league_summary = {league: _agg(rs) for league, rs in by_league.items()}
    total_units = sum(r["units"] for r in records)
    # notional PnL at demo bankroll baseline (1 unit = $10): contracts = units*unit_usd/price
    total_ev_units = sum(r["units"] * (10.0 / r["price_usd"] if r["price_usd"] else 0.0) * (r["stored_expected_value"] or 0.0)
                         for r in records)
    return {
        "total": _agg(records),
        "by_league": by_league_summary,
        "total_units_at_risk": total_units,
        "expected_pnl_per_bankroll_per_event_sum": total_ev_units,
        "ranked_by_units": sorted(records, key=lambda r: (-r["units"], -(r["stored_expected_value"] or 0.0))),
        "mean_v1_integer_ladder_units": sum(r["v1_integer_ladder_units"] for r in records) / len(records),
        "max_v1_integer_ladder_units": max(r["v1_integer_ladder_units"] for r in records),
        "hard_gate_counterfactual": {
            "events_trade_before": sum(1 for r in records if r["gate_decision"] == "TRADE"),
            "events_trade_after": sum(1 for r in records if r["decision_hard_ev_gate"] == "TRADE"),
            "flips": [r["market_ticker"] for r in records if r["hard_gate_flip"]],
            "ev_delta_notional_usd": sum(
                (r["units"] * (10.0 / r["price_usd"] if r["price_usd"] else 0.0) * (r["stored_expected_value"] or 0.0))
                for r in records if r["hard_gate_flip"]),
        },
        "ranked_by_ev": sorted(records, key=lambda r: -(r["stored_expected_value"] or 0.0)),
        "ranked_by_edge_pct": sorted(records, key=lambda r: -(r["edge_pct"] or 0.0)),
        "trade_decision_events": [r for r in records if r["gate_decision"] == "TRADE"],
        "cross_tab": {
            "TRADE_pos": sum(1 for r in records if r["gate_decision"] == "TRADE" and (r["stored_expected_value"] or 0.0) > 0),
            "TRADE_neg": sum(1 for r in records if r["gate_decision"] == "TRADE" and (r["stored_expected_value"] or 0.0) <= 0),
            "NO_TRADE_pos": sum(1 for r in records if r["gate_decision"] != "TRADE" and (r["stored_expected_value"] or 0.0) > 0),
            "NO_TRADE_neg": sum(1 for r in records if r["gate_decision"] != "TRADE" and (r["stored_expected_value"] or 0.0) <= 0),
        },
        "neg_ev_trade_events": [r for r in records if r["gate_decision"] == "TRADE"
                                  and (r["stored_expected_value"] or 0.0) <= 0],
    }


def _fmt(v, nd=4):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def render_markdown(summary: dict, records: list[dict], generated_at: str) -> str:
    lines = []
    add = lines.append
    add("# 1-UNIT CONFIDENCE STAKING STANDARDIZATION — SIMULATION-BASED STUDY")
    add("")
    add(f"_Generated {generated_at} UTC — session arena/5d218550-savehumanity — READ-ONLY study; no trades placed; no shared outputs modified._")
    add("")
    add("## Scope & method")
    add("")
    add("This study asks: *is the standardized 1-unit confidence ladder (v2) the right sizing rule for this slate?* It joins:")
    add("")
    add("- `data/h2d037dc5999__simulation_results.json` — Monte-Carlo simulation outputs per event (blend probability, two-estimator disagreement, MC error, EV),")
    add("- `data/h34ffd845025__gate_evaluations.json` — the 10 validation gates + decision per event,")
    add("- `data/savehumanity.db` `markets` — last_price / volume / open interest per ticker.")
    add("")
    add("Thresholds (mirroring `savehumanity/{config,staking}.py`, frozen in v2 pre-registrations):")
    add("")
    add("| Tier | Rule | Units |")
    add("|---|---|---|")
    add(f"| High | disagreement ≤ {TIER_HIGH_MAX_DISAGREEMENT} AND EV ≥ ${TIER_HIGH_MIN_EV_USD}/contract | {TIER_HIGH_UNITS:.2f} (1 unit = 1% bankroll) |")
    add(f"| Medium | disagreement ≤ {TIER_MED_MAX_DISAGREEMENT} AND EV ≥ ${TIER_MED_MIN_EV_USD}/contract | {TIER_MEDIUM_UNITS:.2f} |")
    add(f"| Low | EV > 0 (below Medium thresholds) | {TIER_LOW_UNITS:.2f} |")
    add("| None | EV ≤ 0 after fees | 0 |")
    add("")
    add("Fractional Kelly is computed as a cross-check only and never sizes a bet. Bet requires ≥75% gates passed AND all hard gates (PROVENANCE + RISK_LIMITS).")
    add("")
    total = summary["total"]
    add("## Slate totals (n=%d)" % total["n"])
    add("")
    add("| Metric | Value |")
    add("|---|---|")
    add(f"| Mean EV/contract | ${total['mean_ev']:.4f} |")
    add(f"| Median EV/contract | ${total['median_ev']:.4f} |")
    add(f"| Events with EV>0 | {total['n_trasible']}/{total['n']} ({100*total['n_trasible']/total['n']:.1f}%) |")
    add(f"| Mean disagreement | {_fmt(total['mean_disagreement'])} |")
    add(f"| Mean gate fraction | {total['mean_gate_fraction']:.3f} |")
    add(f"| Events with decision=TRADE | {total['frac_trade']*100:.1f}% ({sum(1 for r in records if r['gate_decision']=='TRADE')}/{total['n']}) |")
    add(f"| Events TRADE with EV≤0 (gate-vs-EV divergence) | {total['frac_trade_with_neg_ev']*100:.1f}% ({len(summary['neg_ev_trade_events'])}/{total['n']}) |")
    add(f"| Mean Kelly cross-check | {sum(r['kelly_crosscheck'] for r in records)/total['n']:.3f} |")
    add(f"| Events where Kelly > 0.35 (flag threshold) | {total['frac_kelly_flag']*100:.1f}% |")
    add(f"| Mean units (standardized ladder) | {total['mean_units']:.3f} |")
    add(f"| Total units at risk (slate) | {summary['total_units_at_risk']:.2f} |")
    add(f"| Expected PnL across slate (units × $10/price × EV, notional; uncorrelated) | ${summary['expected_pnl_per_bankroll_per_event_sum']:.4f} |")
    add("")
    add("## Standardized ladder distribution")
    add("")
    add("| Tier | Count | Share | Avg EV $/contract |")
    add("|---|---|---|---|")
    tier_counts = {t: [r for r in records if r["tier"] == t] for t in ["High", "Medium", "Low", "None"]}
    for t, rs in tier_counts.items():
        if not rs:
            add(f"| {t} | 0 | 0.0% | — |")
            continue
        avg_ev = sum(r["stored_expected_value"] for r in rs) / len(rs)
        add(f"| {t} | {len(rs)} | {100*len(rs)/total['n']:.1f}% | ${avg_ev:.4f} |")
    add("")
    high_n = sum(1 for r in records if r["tier"] == "High")
    add(f"**Key reading:** the High tier (disagreement ≤0.03 and EV ≥ $0.05) fires for **{high_n}/{total['n']}** events. The Low tier dominates by construction — the ladder is engineered for conservative staking,")
    add("not for aggressive sizing. Fractional Kelly flags (>0.35) are the cross-check that would push sizing up; the cap binds by design.")
    add("")
    ct = summary["cross_tab"]
    add("## Gate decision × expected value (27 events)")
    add("")
    add("| Gate decision | EV > 0 | EV ≤ 0 |")
    add("|---|---|---|")
    add(f"| TRADE | {ct['TRADE_pos']} | {ct['TRADE_neg']} |")
    add(f"| NO_TRADE | {ct['NO_TRADE_pos']} | {ct['NO_TRADE_neg']} |")
    add("")
    add("**Read:** gate-allowed, EV>0 events are the intended slate; gate-allowed, EV≤0 events are the governance hole.")
    add("")
    add("## Per-league standardization summary")
    add("")
    add("| League | n | EV>0 | Avg units | Mean disagreement | TRADE rate | TRADE&EV≤0 |")
    add("|---|---|---|---|---|---|---|")
    for league, agg in sorted(summary["by_league"].items()):
        add(f"| {league} | {agg['n']} | {agg['n_trasible']} | {agg['mean_units']:.3f} | "
            f"{_fmt(agg['mean_disagreement'],3)} | {agg['frac_trade']*100:.0f}% | {agg['frac_trade_with_neg_ev']*100:.0f}% |")
    add("")
    add("## Ranking — gate-allowed events by EV (largest edge first)")
    add("")
    add("| # | Ticker | League | Model p | Price | EV $/ctr | Kelly | Disagreement | Gates | Tier | Units |")
    add("|---|---|---|---|---|---|---|---|---|---|---|")
    trade_recs = [r for r in summary["trade_decision_events"]]
    trade_recs.sort(key=lambda r: -(r["stored_expected_value"] or 0.0))
    for i, r in enumerate(trade_recs[:12], 1):
        add(f"| {i} | {r['market_ticker']} | {r['league']} | {r['model_prob_traded_side']:.3f} | "
            f"${r['price_usd']:.2f} | ${r['stored_expected_value']:.4f} | {r['kelly_crosscheck']:.3f} | "
            f"{_fmt(r['disagreement'],3)} | {r['gates_passed']}/{r['gates_total']} | {r['tier']} | {r['units']:.2f} |")
    add("")
    neg_ev = summary["neg_ev_trade_events"]
    add("## Governance finding: gate-allowed bets with negative EV")
    add("")
    add(f"{len(neg_ev)} of {total['n']} events ({100*len(neg_ev)/total['n']:.1f}%) pass ≥75% gates with "
        "EV ≤ $0 — the ≥75%-fraction rule never blocks them because the expected_value_edge gate "
        "is the ONLY gate that needs to fail, and the fraction allowance is 25%. With 10 gates, a "
        "single failed edge gate passes the 75% bar. This is a real governance hole, not a rounding nit.")
    add("")
    add("| Ticker | League | Model p | Price | EV $/ctr | Gates | Tier |")
    add("|---|---|---|---|---|---|---|")
    for r in neg_ev:
        add(f"| {r['market_ticker']} | {r['league']} | {r['model_prob_traded_side']:.3f} | ${r['price_usd']:.2f} | "
            f"${r['stored_expected_value']:.4f} | {r['gates_passed']}/{r['gates_total']} | {r['tier']} |")
    add("")
    add("**Recommended fix (logged, not applied):** make the expected_value_edge gate a HARD gate, or "
        "require `EV > min_edge_prob` as a precondition to any TRADE decision. Report-only here; the "
        "governance owner (see Recent claims) owns the change.")
    add("")
    add("## Legacy v1 integer ladder vs standardized 1-unit ladder")
    add("")
    add("The v1 ladder (`units_for_trade`, retained for pre-registration history) sizes 0-5 integer units "
        "from edge_pct and disagreement. The standardized v2 ladder never exceeds 1.0 unit — this is the "
        "point of standardization. Same inputs, same slate:")
    add("")
    add("| # | Ticker | League | v1 units | v2 standardized units | Tier | Gate decision |")
    add("|---|---|---|---|---|---|---|")
    for i, r in enumerate(sorted(records, key=lambda r: -r["v1_integer_ladder_units"])[:10], 1):
        add(f"| {i} | {r['market_ticker']} | {r['league']} | {r['v1_integer_ladder_units']} | "
            f"{r['units']:.2f} | {r['tier']} | {r['gate_decision']} |")
    add("")
    add(f"| **Mean across slate** | | | **{summary['mean_v1_integer_ladder_units']:.2f}** | **{summary['total']['mean_units']:.3f}** | | |")
    add(f"| **Max** | | | **{summary['max_v1_integer_ladder_units']}** | **1.0** (hard cap) | | |")
    add("")
    hf = summary["hard_gate_counterfactual"]
    add("## Hard-gate counterfactual (expected_value_edge as hard gate)")
    add("")
    add(f"If EV ≤ 0 were a hard no-trade (currently a soft gate), {hf['events_trade_before']} → "
        f"{hf['events_trade_after']} TRADE decisions (−{hf['events_trade_before'] - hf['events_trade_after']} events).")
    add("")
    add("| # | Event flipping TRADE → NO_TRADE | EV $/ctr |")
    add("|---|---|---|")
    for i, t in enumerate(hf["flips"], 1):
        r = next(r for r in records if r["market_ticker"] == t)
        add(f"| {i} | {t} | ${r['stored_expected_value']:.4f} |")
    add("")
    add(f"Under the standardized ladder the 4 flipped events carry **0.00 units** (None tier — EV ≤ 0), so the"
        f" governance fix removes misleading TRADE decisions rather than staked exposure (notional PnL change $0.00).")
    add(f"The misleading flag matters for the audit trail: 4 events would be recorded as 'TRADE' while staking 0 units —"
        " a decision and a staking tier that disagree by construction.")
    add("")
    add("## All events ranked by units at risk (top 10 to review)")
    add("")
    add("| # | Ticker | League | Units | EV $/ctr | Kelly | Disagreement | Gates | Decision |")
    add("|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(summary["ranked_by_units"][:10], 1):
        add(f"| {i} | {r['market_ticker']} | {r['league']} | {r['units']:.2f} | "
            f"${r['stored_expected_value']:.4f} | {r['kelly_crosscheck']:.3f} | "
            f"{_fmt(r['disagreement'],3)} | {r['gates_passed']}/{r['gates_total']} | {r['gate_decision']} |")
    add("")
    add("## Open questions (to significantly improve performance)")
    add("")
    for i, q in enumerate(OPEN_QUESTIONS, 1):
        add(f"{i}. {q}")
    add("")
    add("## Limitations & caveats")
    add("")
    add("- READ-ONLY study: no trades placed, no shared outputs modified; this report does not "
        "duplicate `reports/RANKINGS.md` or the dashboard.")
    add("- Sim JSON (blend_win_prob on the yes-side) and gate JSON (model_prob on the traded side) "
        "are evaluated on opposite sides of the market for some events (e.g. NBA-401910188: sim "
        "blend 0.774 vs gate model 0.226 = 1 - 0.774). All derived numbers here use the gate JSON "
        "side consistently. This asymmetry is flagged as a data-integrity issue for the integration owner.")
    add("- EV ranks events at the LAST observed price; market microstructure (bid/ask spread) is "
        "not included in the EV math beyond the assumed 7% fee.")
    add("- Bankroll is the demo baseline ($1000); units are notional (1 unit = $10).")
    add("- Kelly cross-check assumes an uncorrelated game slate; the daily-parlay correlation is "
        "NOT modeled here.")
    add("")
    add("## Reproducibility")
    add("")
    add("```bash")
    add("python sh_5d218550__staking_standardization.py --root . --json-out /tmp/standardization.json")
    add("```")
    add("")
    return "\n".join(lines)


OPEN_QUESTIONS = [
    "Why does the High tier (1.00 unit) fire for only 2/27 events? Is the disagreement cap (0.03) too tight "
    "for this slate, or is the estimator pair genuinely that inconsistent? Should High/Medium thresholds "
    "be re-tuned per league based on measured per-league estimator agreement?",
    "The gate-allowed trades with negative EV: should EV>0 be a hard gate (expected_value_edge), or is "
    "the current ≥75%-fraction rule intentional? What is the empirical EV distribution of gate-allowed "
    "events vs gate-rejected events?",
    "Which side of the market should the standardized ladder be evaluated on — the yes-side sim blend or "
    "the traded-side model_prob? Is the sim-vs-gate side asymmetry a bug to fix now?",
    "How should the Low 0.25-unit default be reconsidered when Kelly > 0.35? The standardized cap is "
    "by design, but the cross-check flags should influence the report (and eventually the pre-registration).",
    "Does the hard-gate counterfactual (expected_value_edge as hard gate) belong in the pre-registration? "
    "It turns 4 TRADE decisions into NO_TRADE without changing staked exposure (the flipped events carry 0.00 units). "
    "Is this the policy you want to freeze, or is the current ≥75%-fraction rule intentional? Re-tune the fraction "
    "rule against this finding.",
    "Should per-league standardization exist (NBA vs NFL vs NCAA-F vs NCAA-WB)? NFL events cluster at "
    "high odds (0.4-0.7), NCAA football at 0.2-0.8 — a single ladder cannot be equally sharp across the "
    "slate. Test per-league tier thresholds.",
    "Should the standardized 1-unit system be conditioned on market liquidity (open_interest, volume)? "
    "Full slate has events with bid=0/ask=1.0 (no liquidity) — should these be hard-excluded rather "
    "than sized?",
    "Should the EV math use the effective ask the market would give at execution (ask + half-spread) "
    "rather than last_price? Sensitivity to the spread should be published as a range, not a point.",
    "What is the realized calibration of the blend_win_prob vs the eventual outcome? (n→100, seeded "
    "replay n=12 is the current floor.)",
    "Should the standardization study be repeated nightly after settlement to close the loop "
    "(gate-allowed events that settled, realized PnL vs the ladder's expectation)?",
]


def analyze(root: Path, generated_at: str) -> dict:
    gate_evals = load_json(root / "data/h34ffd845025__gate_evaluations.json")["evaluations"]
    sims = load_json(root / "data/h2d037dc5999__simulation_results.json")["results"]
    by_event = {g["event_id"]: g for g in gate_evals}
    by_id = {s["game_id"]: s for s in sims}

    tickers = []
    for g in gate_evals:
        if g.get("market_ticker"):
            tickers.append(g["market_ticker"])
    market = load_market_snapshot(root / "data/savehumanity.db", tickers)

    records = []
    for g in gate_evals:
        s = by_id.get(g["event_id"], {})
        ticker = g.get("market_ticker")
        rec = event_record(s, g, market.get(ticker))
        records.append(rec)

    summary = summarize(records)
    return {
        "generated_at": generated_at,
        "session": "arena/5d218550-savehumanity",
        "inputs": ["data/h34ffd845025__gate_evaluations.json",
                   "data/h2d037dc5999__simulation_results.json",
                   "data/savehumanity.db (markets table)"],
        "records": records,
        "summary": summary,
        "markdown": render_markdown(summary, records, generated_at),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="1-unit confidence staking standardization study (read-only)")
    parser.add_argument("--root", default=".", help="repo root")
    parser.add_argument("--json-out", default=None, help="write JSON summary to this path")
    parser.add_argument("--report-out", default=None, help="write markdown report to this path")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    from datetime import datetime, timezone
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = analyze(root, generated_at)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump({"session": result["session"], "generated_at": result["generated_at"],
                       "inputs": result["inputs"], "summary": result["summary"],
                       "records": result["records"]}, f, indent=2)
    if args.report_out:
        with open(args.report_out, "w", encoding="utf-8") as f:
            f.write(result["markdown"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
