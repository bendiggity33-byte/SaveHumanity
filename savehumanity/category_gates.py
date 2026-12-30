"""Per-category validation-gate profiles (session arena/2f20767d).

Frozen spec: ``strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json``.
The canonical sports pipeline keeps its own ten-gate rosters
(``validation.py`` / ``gates.py``) — this module does NOT modify them. It
adds the category-specific counterpart the directive asks for: weather,
culture, elections, politics, mentions, crypto, economics, finance,
commodities, companies and tech/science each get a ten-gate roster whose
gate *names* are honest about what is being checked (a forecast-freshness
gate is not a luck-z gate), while gate *keys* stay stable so the sweep can
aggregate pass rates across categories.

Semantics deliberately mirror the canonical evaluators:

* ``NA`` is never a pass and cannot be omitted to inflate the ratio.
* A decision requires a complete roster (all ten gates evaluated).
* Hard gates (per strategy config) must all pass regardless of fraction.
* ``min_gates_passed`` k in 1..10 is the competition axis: the sweep tests
  every k so the ROI-by-gate-count curve is measured, not assumed.

Geo-block honesty: Kalshi DEMO trading from the account's documented region
returns 403 ``Trading_is_not_currently_allowed_in_Washington_on_markets_in_
Sports, Elections, Politics, Culture, Tech and Science, and Mentions``
(LIMITATIONS L18; category_probe DOCUMENTED_GEO_BLOCK_CATEGORIES). Those
categories are therefore RESEARCH-ONLY here: in ``mode="research"`` the
DEMO_ALLOWED gate passes but the decision is flagged ``actionable=False``
and must never reach an order path. In ``mode="trade"`` the gate fails
closed. No code in this module can place an order.
"""
from __future__ import annotations

from dataclasses import dataclass

# Categories (stored DB labels) whose DEMO trading is documented geo-blocked.
GEO_BLOCKED_CATEGORIES = frozenset({
    "Elections/Politics", "Politics", "Culture", "Mentions", "Tech/Science",
    "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
    "NCAA Women's Basketball", "NHL", "Soccer", "Intl Basketball",
    "Intl Hockey", "Baseball", "Tennis", "Cricket", "Esports",
    # Expanded sports (session e7850d07, #397): fail-closed research-only
    # until a frozen strategy + demo eligibility are evidenced. Golf/
    # Boxing/MMA/Rugby labels are new in config wave six; NCAA Hockey is
    # the evidenced adjacent finding (KXNCAAHGAME).
    "Golf", "Boxing", "MMA", "Rugby", "NCAA Hockey",
})

# Shared roster keys (stable across categories for sweep aggregation).
PROVENANCE = "PROVENANCE"
INPUT_FRESHNESS = "INPUT_FRESHNESS"
MODEL_AGREEMENT = "MODEL_AGREEMENT"
EDGE_VS_MARKET = "EDGE_VS_MARKET"
EDGE_EV = "EDGE_EV"
LIQUIDITY = "LIQUIDITY"
TIME_TO_CLOSE = "TIME_TO_CLOSE"
DEMO_ALLOWED = "DEMO_ALLOWED"
NO_DUPLICATE = "NO_DUPLICATE"
RISK_LIMITS = "RISK_LIMITS"

CATEGORY_GATE_KEYS = (
    PROVENANCE, INPUT_FRESHNESS, MODEL_AGREEMENT, EDGE_VS_MARKET, EDGE_EV,
    LIQUIDITY, TIME_TO_CLOSE, DEMO_ALLOWED, NO_DUPLICATE, RISK_LIMITS,
)

# Frozen hard-gate sets (pre-registration §gate_system.hard_sets).
HARD_SETS: dict[str, tuple[str, ...]] = {
    "STRICT": (PROVENANCE, RISK_LIMITS, EDGE_EV),
    "STANDARD": (PROVENANCE, RISK_LIMITS),
    "PROV_ONLY": (PROVENANCE,),
    "NONE_DIAGNOSTIC": (),
}

# Category-specific names + freshness/agreement semantics for gates 2-3.
# (input_name, agreement_name, max_input_age_hours, max_agreement_value,
#  agreement_unit_note)
CATEGORY_GATE_NAMES: dict[str, tuple[str, str, float, float, str]] = {
    "Weather": ("FORECAST_FRESHNESS", "FORECAST_AGREEMENT", 12.0, 3.5,
                "ensemble sd (contract degrees)"),
    "Crypto": ("SPOT_FRESHNESS", "VOLATILITY_KNOWN", 1.0, 240.0,
               "trailing observations behind sigma"),
    "Finance": ("SPOT_FRESHNESS", "VOLATILITY_KNOWN", 1.0, 240.0,
                "trailing observations behind sigma"),
    "Commodities": ("SPOT_FRESHNESS", "VOLATILITY_KNOWN", 4.0, 120.0,
                    "trailing observations behind sigma"),
    "Economics": ("RELEASE_FRESHNESS", "VOLATILITY_KNOWN", 168.0, 120.0,
                  "trailing observations behind sigma"),
    "Companies": ("SPOT_FRESHNESS", "VOLATILITY_KNOWN", 1.0, 240.0,
                  "trailing observations behind sigma"),
    "Mentions": ("COUNT_HISTORY_FRESHNESS", "RATE_STABILITY", 48.0, 1.5,
                 "coefficient of variation of trailing counts"),
    "Politics": ("COUNT_HISTORY_FRESHNESS", "RATE_STABILITY", 48.0, 1.5,
                 "coefficient of variation of trailing counts"),
    "Elections/Politics": ("POLL_FRESHNESS", "POLL_DIVERSITY", 14.0, 3.0,
                           "independent polls in the average"),
    "Culture": ("COUNT_HISTORY_FRESHNESS", "TREND_STABILITY", 48.0, 0.8,
                "log-residual sd of the shrunk trend"),
    "Tech/Science": ("COUNT_HISTORY_FRESHNESS", "RATE_STABILITY", 48.0, 1.5,
                     "coefficient of variation of trailing counts"),
}

# Defaults mirrored from Config where the canonical package defines them;
# kept local so this module stays importable if Config changes shape.
DEFAULT_MIN_EDGE_PROB = 0.03
DEFAULT_MIN_EV_PER_CONTRACT = 0.03
DEFAULT_MAX_SPREAD_USD = 0.06
MIN_SECONDS_TO_CLOSE = 120  # refuse last-two-minutes entries (fill race)


@dataclass(frozen=True)
class GateConfig:
    """One competing strategy configuration (category x k x hard set)."""

    category: str
    min_gates_passed: int
    hard_set_name: str

    @property
    def hard_gates(self) -> tuple[str, ...]:
        return HARD_SETS[self.hard_set_name]

    @property
    def config_id(self) -> str:
        return f"{self.category}|k={self.min_gates_passed}|hard={self.hard_set_name}"


def configs_for_category(category: str) -> list[GateConfig]:
    """All 40 competing configs for a category (k=1..10 x 4 hard sets)."""
    return [GateConfig(category, k, h) for k in range(1, 11) for h in HARD_SETS]


def _gate(gid, key, name, status, value, threshold, reasoning):
    return {"gate_id": gid, "gate_key": key, "name": name, "status": status,
            "passed": status == "PASS", "value": value,
            "threshold": threshold, "reasoning": reasoning}


def evaluate_category_gates(category: str, ctx: dict, *, min_gates_passed: int,
                            hard_gates: tuple[str, ...] = HARD_SETS["STANDARD"],
                            mode: str = "research", cfg=None) -> dict:
    """Evaluate the ten-gate roster for one candidate in one category.

    ``ctx`` keys (all optional; missing -> NA, never a pass):
      provenance_ok: bool
      input_age_hours: float          (gate 2: forecast/spot/poll/count age)
      agreement_value: float          (gate 3: ensemble sd / vol n / CV / polls)
      edge_prob: float                (model_prob - ask for the chosen side)
      ev_per_contract: float          (after canonical fee estimate)
      spread_dollars, open_interest: float/int
      seconds_to_close: float
      duplicate_client_order_id: bool
      daily_risk_units_after: float   (vs cfg.max_daily_units, default 20)
      thresholds: optional dict overriding frozen defaults
        {min_edge_prob, min_ev_per_contract, max_spread_usd,
         max_input_age_hours, max_agreement_value, max_daily_units}
    """
    th = dict(ctx.get("thresholds") or {})
    min_edge = float(th.get("min_edge_prob",
                            getattr(cfg, "min_edge_prob", DEFAULT_MIN_EDGE_PROB)))
    min_ev = float(th.get("min_ev_per_contract",
                          getattr(cfg, "min_ev_per_contract_usd", DEFAULT_MIN_EV_PER_CONTRACT)))
    max_spread = float(th.get("max_spread_usd",
                              getattr(cfg, "max_market_spread_usd", DEFAULT_MAX_SPREAD_USD)))
    max_daily = float(th.get("max_daily_units", getattr(cfg, "max_daily_units", 20.0)))
    in_name, ag_name, def_age, def_agree, ag_unit = CATEGORY_GATE_NAMES.get(
        category, ("INPUT_FRESHNESS", "MODEL_AGREEMENT", 24.0, 1.5, "agreement"))
    max_age = float(th.get("max_input_age_hours", def_age))
    # Agreement direction differs: Weather/CV/trend are "smaller is better";
    # VOLATILITY_KNOWN / POLL_DIVERSITY are counts ("larger is better").
    larger_better = ag_name in ("VOLATILITY_KNOWN", "POLL_DIVERSITY")
    if larger_better:
        # def_agree stores the minimum count for those gates.
        max_agree = float(th.get("min_agreement_value", def_agree))
    else:
        max_agree = float(th.get("max_agreement_value", def_agree))

    gates: list[dict] = []

    ok = ctx.get("provenance_ok")
    gates.append(_gate("G01", PROVENANCE, "PROVENANCE",
                       "NA" if ok is None else ("PASS" if ok else "FAIL"), ok, True,
                       "Source URL, content hash and retrieval time recorded."
                       if ok else "Inputs lack verified provenance."))

    age = ctx.get("input_age_hours")
    if age is None:
        gates.append(_gate("G02", INPUT_FRESHNESS, in_name, "NA", None,
                           f"<={max_age}h", "No input-freshness value supplied."))
    else:
        good = float(age) <= max_age
        gates.append(_gate("G02", INPUT_FRESHNESS, in_name,
                           "PASS" if good else "FAIL", round(float(age), 4),
                           f"<={max_age}h",
                           f"Input age {float(age):.2f}h within {max_age}h."
                           if good else f"Input age {float(age):.2f}h exceeds {max_age}h — stale signal."))

    agree = ctx.get("agreement_value")
    if agree is None:
        gates.append(_gate("G03", MODEL_AGREEMENT, ag_name, "NA", None,
                           f">={max_agree} ({ag_unit})" if larger_better
                           else f"<={max_agree} ({ag_unit})",
                           "No agreement/history value supplied."))
    else:
        good = float(agree) >= max_agree if larger_better else float(agree) <= max_agree
        thr = f">={max_agree} ({ag_unit})" if larger_better else f"<={max_agree} ({ag_unit})"
        gates.append(_gate("G03", MODEL_AGREEMENT, ag_name,
                           "PASS" if good else "FAIL", round(float(agree), 6), thr,
                           f"{ag_name}={float(agree):.4g} ({ag_unit}) acceptable."
                           if good else f"{ag_name}={float(agree):.4g} ({ag_unit}) outside frozen bound."))

    edge = ctx.get("edge_prob")
    if edge is None:
        gates.append(_gate("G04", EDGE_VS_MARKET, "EDGE_VS_MARKET", "NA", None,
                           f">={min_edge}", "No model-vs-market edge supplied."))
    else:
        good = float(edge) >= min_edge
        gates.append(_gate("G04", EDGE_VS_MARKET, "EDGE_VS_MARKET",
                           "PASS" if good else "FAIL", round(float(edge), 4),
                           f">={min_edge}",
                           f"Model edge {float(edge):+.1%} vs executable ask (min {min_edge:.0%})."
                           if good else f"Model edge {float(edge):+.1%} below {min_edge:.0%} — noise, not edge."))

    ev = ctx.get("ev_per_contract")
    if ev is None:
        gates.append(_gate("G05", EDGE_EV, "EXPECTED_VALUE_AFTER_FEES", "NA", None,
                           f">{min_ev}", "No EV estimate supplied."))
    else:
        good = float(ev) > min_ev
        gates.append(_gate("G05", EDGE_EV, "EXPECTED_VALUE_AFTER_FEES",
                           "PASS" if good else "FAIL", round(float(ev), 4),
                           f">{min_ev}",
                           f"EV/contract ${float(ev):+.4f} after estimated fees."
                           if good else f"EV/contract ${float(ev):+.4f} does not clear ${min_ev} after fees."))

    spread, oi = ctx.get("spread_dollars"), ctx.get("open_interest")
    if spread is None and oi is None:
        gates.append(_gate("G06", LIQUIDITY, "LIQUIDITY", "NA", None,
                           f"spread<={max_spread} & OI>0",
                           "No market liquidity data supplied."))
    elif spread is None or oi is None:
        gates.append(_gate("G06", LIQUIDITY, "LIQUIDITY", "FAIL",
                           {"spread": spread, "open_interest": oi},
                           f"spread<={max_spread} & OI>0",
                           "Both spread and open interest are required."))
    else:
        good = float(spread) <= max_spread + 1e-9 and float(oi) > 0  # epsilon: canonical float fix (S18)
        gates.append(_gate("G06", LIQUIDITY, "LIQUIDITY",
                           "PASS" if good else "FAIL",
                           {"spread": spread, "open_interest": oi},
                           f"spread<={max_spread} & OI>0",
                           "Spread/OI acceptable for exit." if good
                           else "Spread too wide or no open interest."))

    stc = ctx.get("seconds_to_close")
    if stc is None:
        gates.append(_gate("G07", TIME_TO_CLOSE, "TIME_TO_CLOSE", "NA", None,
                           f">={MIN_SECONDS_TO_CLOSE}s",
                           "No time-to-close supplied."))
    else:
        good = float(stc) >= MIN_SECONDS_TO_CLOSE
        gates.append(_gate("G07", TIME_TO_CLOSE, "TIME_TO_CLOSE",
                           "PASS" if good else "FAIL", round(float(stc), 1),
                           f">={MIN_SECONDS_TO_CLOSE}s",
                           f"{float(stc)/3600:.2f}h to close — entry window open."
                           if good else "Under two minutes to close — fill race refused."))

    geo = category in GEO_BLOCKED_CATEGORIES
    if mode == "trade":
        good = not geo
        gates.append(_gate("G08", DEMO_ALLOWED, "DEMO_ALLOWED",
                           "PASS" if good else "FAIL", {"geo_blocked": geo, "mode": mode},
                           "not geo-blocked for DEMO trading",
                           "Category is DEMO-tradable in this region." if good
                           else "BLOCKED: documented Kalshi DEMO geo-block (403) for this category."))
    else:
        gates.append(_gate("G08", DEMO_ALLOWED, "DEMO_ALLOWED", "PASS",
                           {"geo_blocked": geo, "mode": mode},
                           "research-only recording",
                           "Research-only category: would-be decision recorded, never ordered."
                           if geo else "Category not geo-blocked; still research-recording in this mode."))

    dup = ctx.get("duplicate_client_order_id")
    if dup is None:
        gates.append(_gate("G09", NO_DUPLICATE, "NO_DUPLICATE", "NA", None, False,
                           "No duplicate check supplied."))
    else:
        good = not bool(dup)
        gates.append(_gate("G09", NO_DUPLICATE, "NO_DUPLICATE",
                           "PASS" if good else "FAIL", bool(dup), False,
                           "No duplicate client_order_id." if good
                           else "BLOCKED: duplicate client_order_id."))

    daily = ctx.get("daily_risk_units_after")
    if daily is None:
        gates.append(_gate("G10", RISK_LIMITS, "RISK_LIMITS", "NA", None,
                           f"daily<={max_daily}u", "No post-trade daily-risk value supplied."))
    else:
        good = float(daily) <= max_daily
        gates.append(_gate("G10", RISK_LIMITS, "RISK_LIMITS",
                           "PASS" if good else "FAIL", round(float(daily), 4),
                           f"daily<={max_daily}u",
                           f"Daily risk {float(daily):.2f}u within {max_daily}u cap."
                           if good else f"Daily risk {float(daily):.2f}u exceeds {max_daily}u cap."))

    applicable = [g for g in gates if g["status"] != "NA"]
    passed = [g for g in applicable if g["passed"]]
    complete = len(applicable) == 10 and len(gates) == 10
    keys_ok = [g["gate_key"] for g in gates] == list(CATEGORY_GATE_KEYS)
    by_key = {g["gate_key"]: g for g in gates}
    # Trade-mode safety gates are hard regardless of the config's hard set
    # (mirrors canonical G10: demo-only + no-duplicates can never be
    # outvoted by a low k). Research mode stays purely diagnostic.
    effective_hard = tuple(hard_gates)
    if mode == "trade":
        for extra in (DEMO_ALLOWED, NO_DUPLICATE):
            if extra not in effective_hard:
                effective_hard += (extra,)
    hard_missing = [k for k in effective_hard if k not in by_key or not by_key[k]["passed"]]
    threshold_ok = complete and keys_ok and len(passed) >= int(min_gates_passed)
    decision = "TRADE" if (threshold_ok and not hard_missing) else "NO_TRADE"
    return {
        "category": category,
        "gates": gates,
        "profile": "category_10gate_v1",
        "applicable_gates": len(applicable),
        "passed_gates": len(passed),
        "pass_fraction": round(len(passed) / len(applicable), 4) if applicable else 0.0,
        "min_gates_passed": int(min_gates_passed),
        "threshold_met": threshold_ok,
        "complete_gate_set": bool(complete and keys_ok),
        "hard_gates": list(hard_gates),
        "hard_missing": hard_missing,
        "decision": decision,
        # Research-recording is never an order, geo-blocked or not.
        "actionable": bool(decision == "TRADE" and not geo and mode == "trade"),
        "research_only": bool(geo or mode != "trade"),
        "reasoning_summary": [f"{g['gate_id']} {g['name']}: {g['status']} — {g['reasoning']}"
                             for g in gates],
    }
