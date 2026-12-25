"""Validation gates: up to TEN per event. A trade may be placed when >=75%
of *applicable* gates pass AND no hard-veto gate fails. Every gate returns
pass/fail/na with numeric evidence so rejected trades are as auditable as
accepted ones. UID: gates__sh95949396a3ae20e8
"""
from __future__ import annotations
from datetime import datetime, timezone

GATE_THRESHOLD = 0.75
HARD_VETO = {"G01_FRESHNESS_PROVENANCE", "G02_PRICE_LIQUIDITY", "G09_DUPLICATE_EXPOSURE_SAFETY"}

def _gate(gid, name, status, evidence, detail=""):
    return {"id": gid, "name": name, "status": status, "evidence": evidence, "detail": detail}

def evaluate_gates(ctx):
    """ctx keys (all optional except where noted):
    now_iso, data_asof_iso, max_data_age_hours, source_official(bool),
    yes_bid, yes_ask, spread_max, volume_fp, open_interest_fp,
    p_model, p_market, fee_per_contract, min_edge,
    p_est_a, p_est_b, max_disagreement,
    strategy_oos_precision, strategy_oos_n, breakeven_precision,
    luck_z, luck_limit,
    is_b2b_disadvantage(bool), star_out_impact(float 0..1),
    duplicate(bool), exposure_units_after, max_exposure_units, demo_only(bool), kill_switch(bool),
    n_simulations, oos_logloss_model, oos_logloss_baseline
    Missing input -> NA (excluded from denominator), never silently PASS.
    """
    g = []
    now = ctx.get("now_iso"); asof = ctx.get("data_asof_iso")
    if now and asof and ctx.get("max_data_age_hours") is not None:
        from datetime import datetime, timezone
        def P(s): return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        age_h = (P(now) - P(asof)).total_seconds() / 3600
        ok = age_h <= ctx["max_data_age_hours"] and ctx.get("source_official", False)
        g.append(_gate("G01_FRESHNESS_PROVENANCE", "Data fresh & from official/verified source",
                       "PASS" if ok else "FAIL", {"age_hours": round(age_h, 3), "max_age_hours": ctx["max_data_age_hours"], "source_official": ctx.get("source_official")},
                       "Stale or unverified data must never produce a bet."))
    else:
        g.append(_gate("G01_FRESHNESS_PROVENANCE", "Data fresh & from official/verified source", "NA", {}, "Missing timestamps/source flag."))

    bid, ask = ctx.get("yes_bid"), ctx.get("yes_ask")
    if bid is not None and ask is not None and ask > 0:
        spread = ask - bid
        liq = (ctx.get("volume_fp") or 0) > 0 or (ctx.get("open_interest_fp") or 0) > 0
        ok = spread <= ctx.get("spread_max", 0.10) and liq
        g.append(_gate("G02_PRICE_LIQUIDITY", "Tradable price with acceptable spread & liquidity",
                       "PASS" if ok else "FAIL", {"bid": bid, "ask": ask, "spread": round(spread, 4), "liquid": liq},
                       "Zero-price / no-book demo listings fail here (observed 2026-12-25 KXNBAGAME)."))
    else:
        g.append(_gate("G02_PRICE_LIQUIDITY", "Tradable price with acceptable spread & liquidity", "FAIL",
                       {"bid": bid, "ask": ask}, "No usable two-sided price."))

    if ctx.get("p_model") is not None and bid is not None and ask is not None:
        # conservative: pay the ask for YES (or 1-bid for NO handled by caller via p_model side)
        price = ctx.get("entry_price", ask)
        ev = ctx["p_model"] - price - (ctx.get("fee_per_contract") or 0)
        ok = ev >= ctx.get("min_edge", 0.03)
        g.append(_gate("G03_NET_EDGE_AFTER_FEES", "Positive EV after fees & spread",
                       "PASS" if ok else "FAIL", {"ev_per_contract": round(ev, 4), "min_edge": ctx.get("min_edge", 0.03), "entry_price": price}))
    else:
        g.append(_gate("G03_NET_EDGE_AFTER_FEES", "Positive EV after fees & spread", "NA", {}))

    if ctx.get("p_est_a") is not None and ctx.get("p_est_b") is not None:
        dis = abs(ctx["p_est_a"] - ctx["p_est_b"])
        ok = dis <= ctx.get("max_disagreement", 0.15)
        g.append(_gate("G04_ESTIMATOR_AGREEMENT", "Two independent estimators agree (disagreement is headline confidence)",
                       "PASS" if ok else "FAIL", {"disagreement": round(dis, 4), "max": ctx.get("max_disagreement", 0.15)}))
    else:
        g.append(_gate("G04_ESTIMATOR_AGREEMENT", "Two independent estimators agree", "NA", {}))

    if ctx.get("strategy_oos_precision") is not None and (ctx.get("strategy_oos_n") or 0) >= 20:
        ok = ctx["strategy_oos_precision"] >= ctx.get("breakeven_precision", 0.5)
        g.append(_gate("G05_OOS_STRATEGY_PRECISION", "Strategy precision proven out-of-sample (walk-forward, never in-sample)",
                       "PASS" if ok else "FAIL", {"precision": ctx["strategy_oos_precision"], "n": ctx["strategy_oos_n"], "breakeven": ctx.get("breakeven_precision", 0.5)}))
    else:
        g.append(_gate("G05_OOS_STRATEGY_PRECISION", "Strategy precision proven out-of-sample", "NA",
                       {"n": ctx.get("strategy_oos_n")}, "Insufficient OOS sample: evidence only, cannot pass."))

    if ctx.get("luck_z") is not None:
        ok = abs(ctx["luck_z"]) <= ctx.get("luck_limit", 1.96)
        g.append(_gate("G06_LUCK_NOT_OUTSIDE_NOISE", "Strategy does not lean on a team outside the luck noise band",
                       "PASS" if ok else "FAIL", {"luck_z": round(ctx["luck_z"], 3), "limit": ctx.get("luck_limit", 1.96)},
                       "Pythagorean luck z-score; |z|>1.96 means the edge relies on unsustainable fortune."))
    else:
        g.append(_gate("G06_LUCK_NOT_OUTSIDE_NOISE", "Luck z-score inside noise band", "NA", {}))

    b2b = ctx.get("is_b2b_disadvantage"); star = ctx.get("star_out_impact")
    if b2b is not None or star is not None:
        ok = not b2b and (star is None or star <= ctx.get("max_star_out_impact", 0.35))
        g.append(_gate("G07_REST_TRAVEL_INJURY", "Rest / back-to-back / travel / injury impact acceptable",
                       "PASS" if ok else "FAIL", {"b2b_disadvantage": b2b, "star_out_impact": star}))
    else:
        g.append(_gate("G07_REST_TRAVEL_INJURY", "Rest / travel / injury acceptable", "NA", {}))

    if ctx.get("p_model") is not None and ctx.get("p_market") is not None:
        d = abs(ctx["p_model"] - ctx["p_market"])
        ok = d <= ctx.get("max_model_market_gap", 0.20)
        g.append(_gate("G08_MARKET_PRIOR_SANITY", "Model within sanity distance of market prior (closing-line anchored)",
                       "PASS" if ok else "FAIL", {"gap": round(d, 4), "max": ctx.get("max_model_market_gap", 0.20)}))
    else:
        g.append(_gate("G08_MARKET_PRIOR_SANITY", "Model vs market sanity gap", "NA", {}))

    dup = ctx.get("duplicate"); exp_after = ctx.get("exposure_units_after"); max_exp = ctx.get("max_exposure_units")
    safe = (dup is False) and ctx.get("demo_only", False) and not ctx.get("kill_switch", False) \
           and (exp_after is None or max_exp is None or exp_after <= max_exp)
    if dup is not None:
        g.append(_gate("G09_DUPLICATE_EXPOSURE_SAFETY", "No duplicate order; exposure, demo-only & kill-switch safety",
                       "PASS" if safe else "FAIL", {"duplicate": dup, "demo_only": ctx.get("demo_only"), "kill_switch": ctx.get("kill_switch"), "exposure_after": exp_after, "max_exposure": max_exp}))
    else:
        g.append(_gate("G09_DUPLICATE_EXPOSURE_SAFETY", "Duplicate/exposure/safety", "FAIL", {"duplicate": None}, "Duplicate check must be run; unknown = fail (hard veto)."))

    if ctx.get("n_simulations") is not None:
        ok = ctx["n_simulations"] >= ctx.get("min_simulations", 10000)
        extra = {}
        if ctx.get("oos_logloss_model") is not None and ctx.get("oos_logloss_baseline") is not None:
            extra = {"oos_logloss_model": ctx["oos_logloss_model"], "oos_logloss_baseline": ctx["oos_logloss_baseline"]}
            ok = ok and ctx["oos_logloss_model"] <= ctx["oos_logloss_baseline"]
        g.append(_gate("G10_SIMULATION_SAMPLE_CALIBRATION", "Adequate simulation sample & OOS calibration beats baseline",
                       "PASS" if ok else "FAIL", {"n_simulations": ctx["n_simulations"], **extra}))
    else:
        g.append(_gate("G10_SIMULATION_SAMPLE_CALIBRATION", "Simulation sample & calibration", "NA", {}))

    applicable = [x for x in g if x["status"] != "NA"]
    passes = sum(1 for x in applicable if x["status"] == "PASS")
    fails = [x["id"] for x in applicable if x["status"] == "FAIL"]
    rate = passes / len(applicable) if applicable else 0.0
    hard_veto = any(x["id"] in HARD_VETO and x["status"] == "FAIL" for x in g)
    decision = "TRADE" if (rate >= GATE_THRESHOLD and not hard_veto and passes > 0) else "NO_TRADE"
    return {"gates": g, "applicable": len(applicable), "passes": passes,
            "pass_rate": round(rate, 4), "threshold": GATE_THRESHOLD,
            "hard_veto_failures": [x for x in fails if x in HARD_VETO],
            "failed_gates": fails, "decision": decision,
            "reasoning": (f"{passes}/{len(applicable)} applicable gates passed ({rate:.1%}); "
                          f"threshold {GATE_THRESHOLD:.0%}; hard-veto failures: {[x for x in fails if x in HARD_VETO] or 'none'}; "
                          f"decision={decision}.")}
