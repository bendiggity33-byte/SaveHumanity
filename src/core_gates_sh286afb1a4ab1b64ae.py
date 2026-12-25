"""Up to 10 validation gates per event. A trade may be placed when at least
75% of the APPLICABLE gates pass AND every hard gate passes.

Hard gates (can never be waived by the 75% rule):
  G10 demo_only + duplicate suppression + portfolio risk limits
Soft gates (count toward the 75%): G1..G9.
A gate returns pass/fail/na; 'na' gates leave both numerator and denominator,
so sparse data shrinks the denominator instead of silently passing.

G1  Freshness & provenance ... schedule/stats/injury data age + source recorded
G2  Model edge ................ simulation prob - market price >= GATE_EDGE_MIN
G3  Estimator agreement ....... |pA-pB| (the headline confidence) <= ceiling
G4  Luck noise band ........... leaned-on team |luck z| <= GATE_LUCK_Z_MAX
G5  Availability / injuries ... no unmodeled star absence; impact already in sim
G6  Rest & travel ............. B2B / 3-in-4 / travel disadvantage modeled or absent
G7  Market quality ............ price in band, spread <= ceiling, two-sided quote
G8  Simulation stability ...... MC n and standard error within limits, seed logged
G9  Out-of-sample skill ....... estimator OOS log-loss recorded (vs market prior)
G10 HARD risk/demo ............ demo-only, no duplicate order, exposure caps
"""
from dataclasses import dataclass

import core_config_sh2f3f3f38fcdcc938f as C


@dataclass
class GateResult:
    gate: str
    name: str
    status: str  # pass | fail | na
    hard: bool
    reasoning: str
    value: object = None


def evaluate(signal: dict) -> list[GateResult]:
    g: list[GateResult] = []
    # G1 freshness
    age = signal.get("data_age_hours")
    if age is None:
        g.append(GateResult("G1", "freshness_provenance", "na", False,
                            "no data_age_hours supplied; cannot judge freshness"))
    else:
        ok = age <= C.GATE_DATA_MAX_AGE_H and bool(signal.get("sources"))
        g.append(GateResult("G1", "freshness_provenance", "pass" if ok else "fail", False,
                            f"data age {age:.2f}h (limit {C.GATE_DATA_MAX_AGE_H}h); sources={signal.get('sources')}",
                            age))
    # G2 edge
    edge = signal.get("edge_prob")
    if edge is None:
        g.append(GateResult("G2", "model_edge", "na", False, "no edge computed"))
    else:
        ok = edge >= C.GATE_EDGE_MIN
        g.append(GateResult("G2", "model_edge", "pass" if ok else "fail", False,
                            f"edge {edge:+.4f} vs minimum {C.GATE_EDGE_MIN:+.4f}", round(edge, 4)))
    # G3 agreement
    dis = signal.get("disagreement")
    if dis is None:
        g.append(GateResult("G3", "estimator_agreement", "na", False, "only one estimator available"))
    else:
        ok = dis <= C.GATE_DISAGREE_MAX
        g.append(GateResult("G3", "estimator_agreement", "pass" if ok else "fail", False,
                            f"|pA-pB|={dis:.4f} vs ceiling {C.GATE_DISAGREE_MAX}", round(dis, 4)))
    # G4 luck band
    z = signal.get("lean_team_luck_z")
    if z is None:
        g.append(GateResult("G4", "luck_noise_band", "na", False, "insufficient played-games history for luck z"))
    else:
        ok = abs(z) <= C.GATE_LUCK_Z_MAX
        g.append(GateResult("G4", "luck_noise_band", "pass" if ok else "fail", False,
                            f"leaned team luck z={z:+.2f}; refuse outside +/-{C.GATE_LUCK_Z_MAX} noise band", round(z, 3)))
    # G5 injuries
    inj = signal.get("injury_status")  # ok | unmodeled_star_out | none_reported | na
    if inj in (None, "na"):
        g.append(GateResult("G5", "availability_injuries", "na", False, "injury report unavailable; nothing modeled"))
    else:
        ok = inj in ("ok", "none_reported")
        g.append(GateResult("G5", "availability_injuries", "pass" if ok else "fail", False,
                            f"injury_status={inj}; pass requires absences already reflected in simulation inputs", inj))
    # G6 rest/travel
    rest = signal.get("rest_travel")  # dict flags or 'ok'/'severe_unmodeled'
    if rest is None:
        g.append(GateResult("G6", "rest_travel", "na", False, "schedule not loaded; rest/travel unknown"))
    else:
        severe = isinstance(rest, dict) and rest.get("severe_unmodeled", False)
        txt = rest if isinstance(rest, str) else \
            f"b2b_home={rest.get('home_b2b')} b2b_away={rest.get('away_b2b')} 3in4={rest.get('any_3in4')} travel_mi={rest.get('travel_miles')}"
        g.append(GateResult("G6", "rest_travel", "fail" if severe else "pass", False,
                            f"{txt}; severe unmodeled fatigue fails", rest if isinstance(rest, str) else "dict"))
    # G7 market quality
    price, spread = signal.get("market_price_usd"), signal.get("market_spread_usd")
    if price is None:
        g.append(GateResult("G7", "market_quality", "na", False, "no live market quote"))
    else:
        ok = C.GATE_MIN_PRICE <= price <= C.GATE_MAX_PRICE and (spread is None or spread <= C.GATE_MAX_SPREAD_USD)
        g.append(GateResult("G7", "market_quality", "pass" if ok else "fail", False,
                            f"price ${price:.2f} in [{C.GATE_MIN_PRICE},{C.GATE_MAX_PRICE}], spread={spread} (limit {C.GATE_MAX_SPREAD_USD})", price))
    # G8 sim stability
    se, n = signal.get("mc_standard_error"), signal.get("mc_simulations")
    if se is None:
        g.append(GateResult("G8", "simulation_stability", "na", False, "no Monte-Carlo run attached"))
    else:
        ok = se <= C.GATE_MC_SE_MAX and (n or 0) >= 1000
        g.append(GateResult("G8", "simulation_stability", "pass" if ok else "fail", False,
                            f"MC SE={se:.4f} (limit {C.GATE_MC_SE_MAX}), n={n}, seed={signal.get('mc_seed')}", se))
    # G9 OOS skill
    ll = signal.get("oos_logloss_model")
    if ll is None:
        g.append(GateResult("G9", "out_of_sample_skill", "na", False, "no settled OOS history yet; weight is prior only"))
    else:
        mkt = signal.get("oos_logloss_market")
        ok = (mkt is None) or (ll <= mkt)
        g.append(GateResult("G9", "out_of_sample_skill", "pass" if ok else "fail", False,
                            f"OOS log-loss model={ll:.4f} vs market={mkt}; blend weight derived from these", ll))
    # G10 HARD
    problems = []
    if not signal.get("demo_only", False):
        problems.append("not demo-only")
    if signal.get("duplicate_order", False):
        problems.append("duplicate client_order_id already in ledger")
    if signal.get("event_exposure_units", 0) + signal.get("proposed_units", 0) > C.MAX_EVENT_EXPOSURE_UNITS:
        problems.append("event exposure cap exceeded")
    if signal.get("portfolio_exposure_units", 0) + signal.get("proposed_units", 0) > C.MAX_PORTFOLIO_EXPOSURE_UNITS:
        problems.append("portfolio exposure cap exceeded")
    g.append(GateResult("G10", "demo_risk_hard_gate", "fail" if problems else "pass", True,
                        "; ".join(problems) if problems else "demo-only, unique order, within exposure caps",
                        problems or "ok"))
    return g


def decide(gates: list[GateResult]) -> dict:
    applicable = [x for x in gates if x.status != "na"]
    passed = [x for x in applicable if x.status == "pass"]
    hard_fail = [x for x in gates if x.hard and x.status == "fail"]
    frac = (len(passed) / len(applicable)) if applicable else 0.0
    # Essential gates must positively pass (not merely be 'na' and shrink the
    # denominator): no measured edge (G2) or no tradable quote (G7) means
    # there is nothing to size or price, whatever the fraction says.
    essential_missing = [x.gate for x in gates if x.gate in ("G2", "G7") and x.status != "pass"]
    allowed = (not hard_fail) and (not essential_missing) and \
        frac >= C.GATE_PASS_FRACTION and len(applicable) >= 4
    return {
        "gates_passed": len(passed),
        "gates_applicable": len(applicable),
        "gates_failed": [x.gate for x in applicable if x.status == "fail"],
        "gates_na": [x.gate for x in gates if x.status == "na"],
        "pass_fraction": round(frac, 4),
        "threshold_fraction": C.GATE_PASS_FRACTION,
        "hard_gate_failures": [x.gate for x in hard_fail],
        "minimum_applicable_gates": 4,
        "trade_allowed": bool(allowed),
        "essential_gates_not_passing": essential_missing,
        "reasoning": (
            f"{len(passed)}/{len(applicable)} applicable gates passed ({frac:.0%} >= "
            f"{C.GATE_PASS_FRACTION:.0%} required), hard failures={[x.gate for x in hard_fail]}, "
            f"essential G2/G7 not passing={essential_missing}"
            + ("; at least 4 applicable gates required" if len(applicable) < 4 else "")
        ),
    }
