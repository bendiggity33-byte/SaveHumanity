"""Validation gates: up to TEN gates per event, evaluated for every candidate.

A demo trade may be placed only if >= 75% of gates pass (8 of 10 with the
default integer count). This threshold is frozen in each strategy's
pre-registration before its first bet; changing it means a new strategy.

Gates (each returns pass/fail + human reasoning + evidence):
  G1  data_freshness      — inputs fetched within sport-specific max age
  G2  provenance_official — every input has an official-source URL + hash
  G3  estimator_agreement — |A-B| <= 0.20 (disagreement is headline signal)
  G4  positive_ev         — EV > 0 after fees at the offered price
  G5  sample_size         — enough games for both teams (sport minimum)
  G6  luck_band           — neither team |luck z| > 2.0 (no leaning on luck)
  G7  injury_risk         — no OUT/doubtful starter unaccounted in the sim
  G8  rest_and_travel     — rest/B2B/3-in-4 & travel computed from schedule
  G9  liquidity           — market spread <= 6¢ and book not one-sided-empty
  G10 calibration         — blended prob within calibrated band / market prior sane

Every rejection is logged with reasoning for later strategy testing —
"why we didn't take it" is first-class data.
"""
from __future__ import annotations

from datetime import datetime, timezone

MIN_GAMES = {"NBA": 15, "NFL": 4, "NCAAF": 3, "MBB": 12, "WBB": 12}
MAX_AGE_HOURS = {"NBA": 30, "NFL": 168, "NCAAF": 168, "MBB": 30, "WBB": 30}
LUCK_Z_BAND = 2.0
MAX_DISAGREEMENT = 0.20


def _now_ts(ev):
    return ev.get("evaluated_at_ts") or datetime.now(timezone.utc).timestamp()


class GateResult:
    def __init__(self, gate_id, name, passed, reasoning, evidence=None):
        self.gate_id, self.name, self.passed = gate_id, name, bool(passed)
        self.reasoning, self.evidence = reasoning, evidence or {}

    def to_dict(self):
        return {"gate": self.gate_id, "name": self.name, "pass": self.passed,
                "reasoning": self.reasoning, "evidence": self.evidence}


def evaluate_gates(ev: dict) -> dict:
    """ev keys (all optional except prices/probs):
       sport, home/away {name,games_played,luck_z,injury_status_list},
       inputs_fetched_at_ts, sources[{url,sha256,official}],
       estimator_a, estimator_b, model_prob, market_prob, price_cents,
       ev_cents, spread_cents, has_orderbook, rest{x}, travel_miles{x},
       calibrated(bool), final_prob
    """
    gates = []
    sport = ev.get("sport", "NBA")
    now = _now_ts(ev)

    # G1 freshness
    fat = ev.get("inputs_fetched_at_ts")
    max_age = MAX_AGE_HOURS.get(sport, 48) * 3600
    if fat is None:
        gates.append(GateResult("G1", "data_freshness", False,
                                "No fetch timestamp on inputs; freshness unverifiable."))
    else:
        age_h = (now - fat) / 3600
        gates.append(GateResult("G1", "data_freshness", (now - fat) <= max_age,
                                f"Inputs are {age_h:.1f}h old (limit {max_age/3600:.0f}h for {sport}).",
                                {"age_hours": round(age_h, 2)}))

    # G2 provenance
    srcs = ev.get("sources") or []
    official = [s for s in srcs if s.get("official") and s.get("url") and s.get("sha256")]
    gates.append(GateResult("G2", "provenance_official", bool(srcs) and len(official) == len(srcs) and len(srcs) > 0,
                            f"{len(official)}/{len(srcs)} inputs trace to an official URL with content hash."
                            if srcs else "No source provenance recorded.",
                            {"sources": srcs}))

    # G3 agreement
    a, b = ev.get("estimator_a"), ev.get("estimator_b")
    if a is None or b is None:
        gates.append(GateResult("G3", "estimator_agreement", False, "A required estimator is missing."))
    else:
        d = abs(a - b)
        gates.append(GateResult("G3", "estimator_agreement", d <= MAX_DISAGREEMENT,
                                f"Estimator disagreement |A-B|={d:.3f} (limit {MAX_DISAGREEMENT}). "
                                + ("Agreement supports the price." if d <= MAX_DISAGREEMENT
                                   else "Estimators disagree — confidence signal too weak."),
                                {"a": a, "b": b, "disagreement": d}))

    # G4 EV
    ev_c = ev.get("ev_cents")
    prob = ev.get("final_prob", ev.get("model_prob"))
    if ev_c is None and prob is not None and ev.get("price_cents") is not None:
        from .estimators import expected_value
        ev_c = expected_value(prob, ev["price_cents"])
    gates.append(GateResult("G4", "positive_ev", ev_c is not None and ev_c > 0,
                            f"EV at offered price = {ev_c:.2f}¢/contract." if ev_c is not None
                            else "EV could not be computed (missing prob/price).",
                            {"ev_cents": ev_c}))

    # G5 sample size
    home, away = ev.get("home") or {}, ev.get("away") or {}
    ming = MIN_GAMES.get(sport, 10)
    gh, ga = home.get("games_played", 0), away.get("games_played", 0)
    gates.append(GateResult("G5", "sample_size", gh >= ming and ga >= ming,
                            f"Games played: home {gh}, away {ga} (minimum {ming} for {sport}).",
                            {"home_games": gh, "away_games": ga, "minimum": ming}))

    # G6 luck band
    zh, za = home.get("luck_z"), away.get("luck_z")
    if zh is None or za is None:
        gates.append(GateResult("G6", "luck_band", False, "Luck z-score unavailable for a team."))
    else:
        ok = abs(zh) <= LUCK_Z_BAND and abs(za) <= LUCK_Z_BAND
        gates.append(GateResult("G6", "luck_band", ok,
                                f"Luck z: home {zh:+.2f}, away {za:+.2f} (noise band ±{LUCK_Z_BAND}). "
                                + ("" if ok else "A team is outside the noise band — refusing to lean on it."),
                                {"home_luck_z": zh, "away_luck_z": za}))

    # G7 injury risk
    def unaccounted(team):
        return [p for p in (team.get("injury_status_list") or [])
                if str(p.get("status", "")).lower() in ("out", "doubtful", "suspended")
                and not p.get("accounted_in_sim")]
    bad = unaccounted(home) + unaccounted(away)
    gates.append(GateResult("G7", "injury_risk", not bad,
                            "All OUT/doubtful players are reflected in the simulation inputs."
                            if not bad else f"Unaccounted injured players: {[p.get('name') for p in bad]}.",
                            {"unaccounted": [p.get("name") for p in bad]}))

    # G8 rest & travel (must have been COMPUTED from official schedule)
    rest = ev.get("rest_and_travel")
    gates.append(GateResult("G8", "rest_and_travel", bool(rest and rest.get("computed_from_schedule")),
                            ("Rest (B2B / 3-in-4) and travel distance computed from the official schedule."
                             if rest and rest.get("computed_from_schedule")
                             else "Rest/travel not computed from the official schedule."),
                            rest or {}))

    # G9 liquidity
    spread = ev.get("spread_cents")
    has_book = ev.get("has_orderbook", False)
    ok = has_book and spread is not None and spread <= 6
    gates.append(GateResult("G9", "liquidity", ok,
                            f"Market spread {spread}¢ (limit 6¢), orderbook present={has_book}.",
                            {"spread_cents": spread, "has_orderbook": has_book}))

    # G10 calibration / market prior sanity
    mp, fp = ev.get("market_prob"), ev.get("final_prob", ev.get("model_prob"))
    if mp is None or fp is None:
        gates.append(GateResult("G10", "calibration", False, "Market/model probability missing."))
    else:
        gap = abs(fp - mp)
        ok = gap <= 0.25
        gates.append(GateResult("G10", "calibration", ok,
                                f"Final prob {fp:.3f} vs market {mp:.3f} (gap {gap:.3f}, limit 0.25); "
                                f"calibrated={ev.get('calibrated')}.",
                                {"gap": gap, "calibrated": ev.get("calibrated")}))

    passed = sum(1 for g in gates if g.passed)
    frac = passed / len(gates)
    return {"gates": [g.to_dict() for g in gates], "passed": passed, "total": len(gates),
            "pass_fraction": frac,
            "allowed": frac >= 0.75,
            "threshold": 0.75}
