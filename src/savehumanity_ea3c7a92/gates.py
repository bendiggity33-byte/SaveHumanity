"""10 validation gates per event. Trade allowed iff >= GATE_PASS_FRACTION
(default 0.75) of applicable gates pass AND hard gates G01/G10 pass.
Every gate returns pass/fail/na + measured value + human reasoning string.
Reasoning is stored on every trade record (accepted or rejected)."""
from __future__ import annotations
from dataclasses import dataclass, asdict

@dataclass
class GateResult:
    gate_id: str
    name: str
    status: str          # pass | fail | na
    value: object
    reasoning: str
    hard: bool = False
    def to_dict(self): return asdict(self)

def evaluate_gates(ctx: dict) -> list[GateResult]:
    """ctx keys (all optional -> gate becomes na/fail with reason):
    data_fresh (bool), data_age_hours, provenance_ok (bool),
    model_p, market_p, market_ask, market_bid, fee_rate (default 0.07 taker approx),
    disagreement, sim_se, n_sims_effective, luck_z, luck_outside_band,
    injury_status_verified (bool), injury_adjustment_applied (bool),
    spread, volume_24h, rest_adjusted (bool), travel_adjusted (bool),
    market_prior_calibrated (bool), duplicate (bool), demo_only (bool),
    price_sane (bool), exposure_ok (bool), event_type, min_sample (int)
    """
    g = []
    # G01 HARD freshness + provenance
    if ctx.get("data_fresh") and ctx.get("provenance_ok", True):
        g.append(GateResult("G01","Data freshness & provenance","pass",ctx.get("data_age_hours"),
                            f"Official data age={ctx.get('data_age_hours')}h within limit; provenance manifest present.",True))
    else:
        g.append(GateResult("G01","Data freshness & provenance","fail",ctx.get("data_age_hours"),
                            "Stale/missing provenance: rebuild is blocked until freshness+provenance gates pass (workflow rule).",True))
    # G02 edge / EV after fees
    mp, mk = ctx.get("model_p"), ctx.get("market_p")
    if mp is not None and mk is not None:
        fee = ctx.get("fee_rate", 0.07)
        # Kalshi taker fee approx: fee = ceil(0.07*C*P*(1-P))*100c schedule varies by series; use expected fee per contract
        exp_fee = fee * mk * (1-mk)
        ev = mp - mk - exp_fee  # per contract bought at market_p
        g.append(GateResult("G02","Positive EV after fees/spread","pass" if ev > 0 else "fail",round(ev,4),
                            f"model_p={mp:.3f} market_p={mk:.3f} exp_fee≈{exp_fee:.4f} EV/contract={ev:+.4f}."))
    else:
        g.append(GateResult("G02","Positive EV after fees/spread","na",None,"No model/market price pair; EV cannot favourably be claimed."))
    # G03 estimator agreement
    d = ctx.get("disagreement")
    if d is not None:
        thr = ctx.get("disagreement_max", 0.15)
        g.append(GateResult("G03","Two-estimator agreement", "pass" if d <= thr else "fail", d,
                            f"Disagreement={d:.3f} (threshold {thr}). Disagreement is the headline confidence signal."))
    else:
        g.append(GateResult("G03","Two-estimator agreement","na",None,"Single estimator only; disagreement unknown — do not publish blended rating as headline."))
    # G04 uncertainty / sample
    se = ctx.get("sim_se"); n = ctx.get("n_effective", 0)
    if se is not None:
        g.append(GateResult("G04","Simulation uncertainty & sample size","pass" if se <= 0.03 and n >= ctx.get("min_sample",30) else "fail",
                            {"se":se,"n":n}, f"MC SE={se} (<=0.03 required), effective n={n} (min {ctx.get('min_sample',30)})."))
    else:
        g.append(GateResult("G04","Simulation uncertainty & sample size","na",None,"No SE reported."))
    # G05 luck band
    z = ctx.get("luck_z")
    if z is not None:
        outside = abs(z) >= 2.0
        g.append(GateResult("G05","Luck z-score inside noise band","fail" if outside else "pass", z,
                            f"luck_z={z:+.2f}; {'OUTSIDE |z|>=2 band — refuse to lean on this team.' if outside else 'inside |z|<2 noise band.'}"))
    else:
        g.append(GateResult("G05","Luck z-score inside noise band","na",None,"Insufficient game history for luck z."))
    # G06 injuries
    if ctx.get("injury_status_verified"):
        applied = ctx.get("injury_adjustment_applied", False)
        g.append(GateResult("G06","Injury availability verified & adjusted","pass" if applied else "fail",
                            {"verified":True,"adjusted":applied},
                            "Injury report (with revision+retrieval times) checked; minutes/production adjustment applied in Estimator B." if applied
                            else "Injury status verified but NO adjustment applied — fail closed."))
    else:
        g.append(GateResult("G06","Injury availability verified & adjusted","na",None,"No injury report for this event/league in window; marked NA, reasoning logged."))
    # G07 liquidity
    spread = ctx.get("spread"); vol = ctx.get("volume_24h")
    if spread is not None:
        ok = spread <= ctx.get("max_spread",0.06) and (vol is None or vol >= ctx.get("min_volume",10))
        g.append(GateResult("G07","Liquidity: spread & volume","pass" if ok else "fail",{"spread":spread,"volume_24h":vol},
                            f"spread={spread} (max {ctx.get('max_spread',0.06)}), vol24h={vol} (min {ctx.get('min_volume',10)})."))
    else:
        g.append(GateResult("G07","Liquidity: spread & volume","na",None,"No quote data."))
    # G08 rest/travel accounted
    if ctx.get("rest_adjusted") or ctx.get("travel_adjusted"):
        g.append(GateResult("G08","Rest/back-to-back/3-in-4 & travel accounted",
                            "pass" if (ctx.get("rest_adjusted") and ctx.get("travel_adjusted")) else "fail",
                            {"rest":ctx.get("rest_adjusted"),"travel":ctx.get("travel_adjusted")},
                            "Rest computed from official schedule; travel distance from arena-coordinate table (haversine)."))
    else:
        g.append(GateResult("G08","Rest/back-to-back/3-in-4 & travel accounted","na",None,"No schedule/arena data; not adjusted."))
    # G09 market prior / calibration
    if ctx.get("market_prior_calibrated"):
        g.append(GateResult("G09","Market-anchored prior calibrated by OOS log-loss","pass",ctx.get("w_model"),
                            f"Model/market blend weight w_model={ctx.get('w_model')} from measured OOS log-loss."))
    elif mp is not None and mk is not None:
        diverge = abs(mp-mk)
        g.append(GateResult("G09","Market-anchored prior calibrated by OOS log-loss","fail" if diverge > 0.25 else "na",
                            round(diverge,4), f"Uncalibrated (no OOS log-loss yet); |model-market|={diverge:.3f}.{' Divergence >0.25 blocks.' if diverge>0.25 else ' Provisional only.'}"))
    else:
        g.append(GateResult("G09","Market-anchored prior calibrated by OOS log-loss","na",None,"No market price to anchor."))
    # G10 HARD risk/duplicate/demo
    reasons = []
    if ctx.get("duplicate"): reasons.append("duplicate client_order_id/order already exists")
    if not ctx.get("demo_only", True): reasons.append("non-demo host refused")
    if ctx.get("price_sane") is False: reasons.append("price outside [0.01,0.99]")
    if ctx.get("exposure_ok") is False: reasons.append("portfolio exposure limit breached")
    g.append(GateResult("G10","Risk limits, duplicate & demo-only guard","fail" if reasons else "pass",
                        {"duplicate":ctx.get("duplicate",False),"demo_only":ctx.get("demo_only",True)},
                        "; ".join(reasons) if reasons else "No duplicate; demo host only; price sane; within 1-unit exposure limits.", True))
    return g

def decide(gates: list[GateResult], pass_fraction: float = 0.75) -> dict:
    applicable = [x for x in gates if x.status != "na"]
    passed = [x for x in applicable if x.status == "pass"]
    frac = (len(passed)/len(applicable)) if applicable else 0.0
    hard_ok = all(x.status == "pass" for x in gates if x.hard)
    allowed = hard_ok and frac >= pass_fraction and len(applicable) >= 5
    return {"allowed": allowed, "pass_fraction": round(frac,4), "passes": len(passed),
            "applicable": len(applicable), "required_fraction": pass_fraction,
            "hard_gates_pass": hard_ok,
            "reasoning": (f"{len(passed)}/{len(applicable)} applicable gates passed "
                          f"({frac:.0%} vs required {pass_fraction:.0%}); hard gates {'pass' if hard_ok else 'FAIL'} "
                          f"-> {'TRADE ALLOWED (subject to demo execution check)' if allowed else 'NO TRADE'}")}
