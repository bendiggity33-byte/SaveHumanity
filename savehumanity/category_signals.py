"""Non-sports category models -> gated signals (UID h8b0f31c6e2).

Directive scope this module addresses: "develop category-specific predictive
models and competing validation-gate strategies ... measuring performance and
ROI independently for each category", starting with weather because it is the
only non-sports category in the live demo DB that already has volume on both
sides of a real book (``KXRAINSHARD2``: 35 markets, ~18k contracts, 0.48/0.52).

Design rule: **no new gate semantics**. The ten weighted gates are exactly the
existing executable ``market_slate`` roster produced by
``validation.evaluate_market_gates``. What changes is the *evidence* fed into
each slot, and every substitution is stated here and written into the signal's
decision reason so the audit trail shows it:

======================  =========================  ==============================
gate                    sports meaning             category meaning (this module)
======================  =========================  ==============================
FRESHNESS               quote + ratings age        quote age + climatology age
PROVENANCE              hashed batch + stats rows  hashed ERA5 payload + coords provenance
EDGE_VS_MARKET          |pA-pB| vs ask              |p_model - p_ask| vs ask
EDGE_EV                 after-fee EV/contract      after-fee EV/contract (same)
AGREEMENT               |estimator A - B|          |climatology - forecast-blend|
SAMPLE_MC               sims + MC stderr           bootstrap draws + bootstrap SE
LIQUIDITY               leg spreads + OI           contract spread + OI
EVENT_INTEGRITY         two complementary legs     one binary contract, live book,
                                                   future close, settlement rule on file
CONCENTRATION           event exposure             event exposure (same)
RISK_LIMITS             demo-only 1-unit ladder    same
======================  =========================  ==============================

Fail-closed consequences (deliberate):
* No climatology row -> no model probability -> no signal at all.
* No forecast coverage -> AGREEMENT cannot be computed -> gate fails, no BET.
* No ``rules_primary`` on the contract -> EVENT_INTEGRITY fails, because the
  payout convention would be unverified.
* Ambiguous city (e.g. Springfield) -> refused before pricing.
"""
from __future__ import annotations

import math
import time

from .weather_normals import (RAIN_DAY_MM, at_least_one_rain_day, days_in_month,
                              forecast_age_hours, load_normals, month_normals)


def wanted_amount(threshold_mm: float) -> str:
    return f"amount>= {threshold_mm:.2f}mm"


def _normals_ts(conn, city: str, month: int):
    r = conn.execute("SELECT retrieved_at FROM weather_normals WHERE city=? AND month=? "
                     "AND variable='precip'", (city, month)).fetchone()
    return r[0] if r else None


def _normals_sha(conn, city: str, month: int) -> str:
    r = conn.execute("SELECT payload_sha256 FROM weather_normals WHERE city=? AND month=? "
                     "AND variable='precip'", (city, month)).fetchone()
    return (r[0] or "") if r else ""

STRATEGY_RAIN_MONTH = "SH-STRAT-006-weather-rain-month-climatology-v1"
STRATEGY_RAIN_DAY = "SH-STRAT-007-weather-rain-day-forecast-blend-v1"

# A monthly "does it rain at all" contract saturates: with p_rain_day = 0.43
# (Atlanta January) 1 - 0.57**31 = 1.0, so the model says "essentially certain"
# for every city and carries no information. That is not a modelling bug — a
# month always contains rain somewhere in these cities — it means the *contract*
# must be a threshold contract ("total precipitation >= X"), and the threshold
# lives in rules_primary, which the exchange only started being captured on
# 2026-12-29. Until a rule is on file the monthly model refuses to price.
MONTHLY_SATURATION = 0.99
THRESHOLD_RULE_HINTS = ("at least", ">=", "greater than", "more than", "exceed")


def amount_threshold_mm(rules_primary: str | None) -> float | None:
    """Precipitation amount named by the contract rule, in mm, or None.

    The monthly rain contracts are amount contracts (an any-rain read saturates),
    so the threshold has to come from the rule text. Returns None rather than a
    default when the rule names no amount: a default threshold would be an
    invented contract.
    """
    import re as _re
    low = (rules_primary or "").lower()
    m = _re.search(r"(at least|>=|greater than|more than|exceed[s]?)\s*([\d.]+)\s*"
                   r"(inch|inches|in\b|mm|cm)", low)
    if not m:
        return None
    value, unit = float(m.group(2)), m.group(3)
    if unit.startswith("in"):
        return value * 25.4
    if unit == "cm":
        return value * 10.0
    return value


def monthly_rule_interpretation(rules_primary: str | None) -> dict:
    """Decide whether an ANY-RAIN-DAY model is the right reading of a contract.

    Returns {"usable": bool, "reason": str}. Deliberately conservative: without
    the rule text we cannot tell an "any rain" contract from a ">= 1 inch"
    contract, and pricing the second with the first produces a confident 1.0.
    """
    text = (rules_primary or "").strip()
    if not text:
        return {"usable": False, "reason": "no rules_primary on file"}
    low = text.lower()
    if "rain" not in low and "precipitation" not in low:
        return {"usable": False, "reason": "rule text mentions neither rain nor precipitation"}
    import re as _re
    amount = _re.search(r"(at least|>=|greater than|more than)\s*([\d.]+)\s*(inch|inches|in\b|mm|cm)", low)
    if amount:
        value = float(amount.group(2))
        unit = amount.group(3)
        mm = value * 25.4 if unit.startswith("in") else (value * 10.0 if unit == "cm" else value)
        # 0.01 in (0.254 mm) IS the measurable-rain definition, so that contract
        # is an any-rain contract, not an amount contract.
        if mm <= 0.3:
            return {"usable": True,
                    "reason": f"measurable-rain threshold ({amount.group(0).strip()}) "
                              "== any-rain-day definition"}
        return {"usable": False,
                "reason": f"threshold contract ({amount.group(0).strip()}) needs a "
                          "precipitation-amount model, not an any-rain-day model"}
    if any(h in low for h in THRESHOLD_RULE_HINTS) and not amount:
        return {"usable": True, "reason": "rule reads as an any-measurable-rain contract"}
    return {"usable": True, "reason": "rule has no amount threshold; any-rain reading stands"}


def day_probability(conn, *, city: str, day_iso: str, forecast: dict[int, float] | None = None,
                    normals: dict | None = None) -> dict | None:
    """P(rain on one date): forecast POP when in horizon, climatology otherwise.

    Returns {"p", "source", "se"} or None when neither input exists. The two
    sources are never averaged: a forecast is a better estimate than a monthly
    base rate, so the blend is "forecast where we have it, climatology beyond".
    """
    if forecast and _day_of_month(day_iso) in forecast:
        return {"p": float(forecast[_day_of_month(day_iso)]), "source": "forecast_pop",
                "se": None}
    if normals is None:
        month = int(day_iso[5:7])
        normals = load_normals(conn, city, month) or month_normals(conn, city, month)
    if normals:
        return {"p": float(normals["p_rain_day"]), "source": "climatology",
                "se": float(normals["se_boot"])}
    return None


def _day_of_month(day_iso: str) -> int:
    return int(str(day_iso)[8:10])


def category_cfg(cfg):
    """Return a cfg whose SAMPLE_MC bars are the category (empirical) ones.

    Documented substitution: a forecast/climatology estimator has no Monte Carlo
    error, so ``min_simulations``/``max_mc_stderr`` are replaced by
    ``min_category_pairs``/``max_category_stderr``. The gate keeps its meaning
    (enough evidence, tight error); the bar is calibrated per estimator family
    and the gate detail states which bar was applied.
    """
    import dataclasses
    try:
        return dataclasses.replace(
            cfg, min_simulations=int(getattr(cfg, "min_category_pairs", 200)),
            max_mc_stderr=float(getattr(cfg, "max_category_stderr", 0.05)))
    except (TypeError, ValueError):
        return cfg


def _market_quote(market) -> tuple[float | None, float | None]:
    bid = market["yes_bid"] if market["yes_bid"] is not None else None
    ask = market["yes_ask"] if market["yes_ask"] is not None else None
    return bid, ask


def is_two_sided(market) -> bool:
    bid, ask = _market_quote(market)
    return bid is not None and ask is not None and 0.0 < bid < ask < 1.0


def climatology_estimate(conn, *, city: str, year: int, month: int) -> dict | None:
    """Estimator A for a monthly rain contract: P(at least one measurable rain
    day in the calendar month). Returns None when normals are unavailable."""
    normals = load_normals(conn, city, month)
    if not normals:
        normals = month_normals(conn, city, month)
    if not normals:
        return None
    n_days = days_in_month(year, month)
    window = at_least_one_rain_day(normals, n_days)
    return {
        "p": window["p"], "se": window["se"], "n_years": window["n_years"],
        "n_boot": 2000, "p_rain_day": normals["p_rain_day"],
        "p_rain_day_se": normals["se_boot"], "n_days": n_days,
        "normals_retrieved_at": normals.get("retrieved_at"),
        "source": normals.get("source"), "source_url": normals.get("source_url"),
        "payload_sha256": normals.get("payload_sha256"),
        "city": city, "month": month,
    }


def forecast_blend_estimate(climatology: dict, forecast_probs: dict[int, float],
                            *, today: int | None = None) -> dict | None:
    """Estimator B: replace climatology-implied daily rates with forecast POPs
    for the days we actually have a forecast for, keep climatology for the rest.

    ``forecast_probs`` maps day-of-month -> P(rain that day). Returns None when
    the horizon covers less than ``MIN_HORIZON_DAYS`` of the window, because a
    blend driven by two forecast days would look like an independent estimator
    while being 90% the same climatology (a fake agreement).
    """
    MIN_HORIZON_DAYS = 7
    n_days = climatology["n_days"]
    covered = {d: p for d, p in forecast_probs.items() if 1 <= d <= n_days}
    if len(covered) < MIN_HORIZON_DAYS:
        return None
    q_dry = 1.0
    for d in range(1, n_days + 1):
        p_d = covered.get(d, climatology["p_rain_day"])
        q_dry *= max(0.0, min(1.0, 1.0 - p_d))
    return {"p": 1.0 - q_dry, "horizon_days": len(covered),
            "n_days": n_days, "p_rain_day": climatology["p_rain_day"]}


def _parse_month_title(title: str) -> dict | None:
    from .weather import parse_weather_title
    return parse_weather_title(title)


def monthly_rain_candidates(conn, *, now_ts: float | None = None) -> list[dict]:
    """Open weather markets whose title is a monthly rain contract with a live
    two-sided book. Nothing is inferred from ticker names alone."""
    from .weather import parse_weather_title
    now = now_ts or time.time()
    out = []
    for m in conn.execute(
            "SELECT ticker, title, category, yes_bid, yes_ask, yes_mid, last_price, "
            "volume, open_interest, close_time, rules_primary, rules_secondary, "
            "retrieved_at, settlement_sources FROM markets WHERE category='Weather' "
            "AND yes_bid IS NOT NULL AND yes_ask IS NOT NULL AND yes_bid > 0 "
            "AND yes_ask > yes_bid AND yes_ask < 1").fetchall():
        parsed = parse_weather_title(m["title"])
        if not parsed or parsed.get("kind") != "precip":
            continue
        if parsed.get("interval") != "month":
            continue
        out.append(dict(m) | {"parsed": parsed})
    return out


def evaluate_rain_month(conn, cfg, *, mode: str = "collect", kalshi_client=None,
                        summary: dict | None = None) -> dict:
    """Price every monthly rain contract, run the ten-gate market profile, and
    record a signal row for each. Returns a summary dict (never raises on a
    single bad market)."""
    from .pipeline import _open_exposure, _units_used_today
    from .staking import confidence_tier_units
    from .staking import ev_per_contract
    from .validation import (decision_from_gates, evaluate_market_gates)

    summary = summary if summary is not None else {}
    summary.setdefault("weather_rain_month_evaluated", 0)
    summary.setdefault("weather_rain_month_signals", 0)
    summary.setdefault("weather_rain_month_skipped", {})
    now = time.time()
    considered = 0
    for m in monthly_rain_candidates(conn, now_ts=now):
        considered += 1
        parsed = m["parsed"]
        city = parsed.get("city")
        month = parsed.get("month")
        year = parsed.get("year")
        skip = None
        if not city or not month or not year:
            skip = "unparsed_title"
        elif parsed.get("ambiguous"):
            skip = "ambiguous_city"
        if skip:
            summary["weather_rain_month_skipped"][skip] = \
                summary["weather_rain_month_skipped"].get(skip, 0) + 1
            continue
        rule = monthly_rule_interpretation(m.get("rules_primary"))
        threshold = amount_threshold_mm(m.get("rules_primary"))
        # An amount contract is priced by the empirical exceedance estimator; an
        # any-rain contract uses the day-rate model (and is refused when it
        # saturates). If the rule names an amount the any-rain reading does not
        # apply at all, so it must never be used as a fallback.
        amount = None
        if threshold is not None and threshold > RAIN_DAY_MM + 1e-9:
            from .weather_normals import amount_estimate
            amount = amount_estimate(conn, city, month, threshold)
            if amount is None:
                summary["weather_rain_month_skipped"]["no_amount_climatology"] = \
                    summary["weather_rain_month_skipped"].get("no_amount_climatology", 0) + 1
                continue
        if amount is None and not rule["usable"]:
            summary["weather_rain_month_skipped"]["rule_uninterpretable"] = \
                summary["weather_rain_month_skipped"].get("rule_uninterpretable", 0) + 1
            continue
        if amount is not None:
            clim = {"p": amount["p"], "se": amount["se"], "n_years": amount["n_years"],
                    "n_boot": 2000, "p_rain_day": amount["p"] / 31.0,
                    "p_rain_day_se": amount["se"], "n_days": days_in_month(year, month),
                    "normals_retrieved_at": _normals_ts(conn, city, month),
                    "source": amount["source"], "city": city, "month": month,
                    "payload_sha256": _normals_sha(conn, city, month),
                    "model": wanted_amount(threshold)}
        else:
            clim = climatology_estimate(conn, city=city, year=year, month=month)
        if (amount is None and clim is not None
                and clim["p"] >= MONTHLY_SATURATION):
            summary["weather_rain_month_skipped"]["saturated_any_rain"] = \
                summary["weather_rain_month_skipped"].get("saturated_any_rain", 0) + 1
            continue
        if clim is None or not math.isfinite(clim["p"]) :
            summary["weather_rain_month_skipped"]["no_climatology"] = \
                summary["weather_rain_month_skipped"].get("no_climatology", 0) + 1
            continue
        # Estimator B is only available once a forecast collector has stored
        # POPs for the month; without it AGREEMENT must fail closed rather than
        # compare climatology with itself. A stale forecast is not an estimator
        # either, so its age is folded into the freshness check below.
        fc_age_h = forecast_age_hours(conn, city)
        alt = _stored_forecast_estimate(conn, city=city, month=month, year=year,
                                        climatology=clim)
        if alt is not None and (fc_age_h is None or fc_age_h > cfg.sla_stats_h):
            alt = None
        summary["weather_rain_month_evaluated"] += 1
        ask = float(m["yes_ask"])
        p_model = float(clim["p"])
        edge = p_model - ask
        ev = ev_per_contract(p_model, ask, cfg.fee_rate)
        disagreement = (abs(p_model - alt["p"]) if alt is not None
                        else float("inf"))
        stake = confidence_tier_units(p_final=p_model, price_usd=ask,
                                      disagreement=disagreement, ev_usd=ev, cfg=cfg)
        units = float(stake["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
        exposure_after = _open_exposure(conn, cfg) + (
            units * cfg.unit_usd * ask / cfg.bankroll_usd if units else 0.0)
        dup = conn.execute(
            "SELECT 1 FROM trades WHERE client_order_id=?",
            (f"{STRATEGY_RAIN_MONTH}|{m['ticker']}|YES",)).fetchone() is not None
        execution_ready = mode in ("live", "mock") and kalshi_client is not None
        rules_ok = bool((m.get("rules_primary") or "").strip())
        close_ok = _close_in_future(m.get("close_time"), now)
        integrity = (rules_ok and close_ok and is_two_sided(m),
                     f"rules_primary={'yes' if rules_ok else 'MISSING'} "
                     f"close_in_future={close_ok} two_sided={is_two_sided(m)}")
        market_age_h = (now - float(m["retrieved_at"])) / 3600.0 if m.get("retrieved_at") else float("inf")
        clim_age_h = ((now - float(clim["normals_retrieved_at"])) / 3600.0
                      if clim.get("normals_retrieved_at") else float("inf"))
        # The freshness slot covers every input the model stands on: climatology
        # and (when present) the forecast that forms the second estimator.
        input_age_h = max(clim_age_h, fc_age_h) if fc_age_h is not None else clim_age_h
        provenance_ok = bool(clim.get("payload_sha256")) and bool(clim.get("city"))
        gates = evaluate_market_gates(
            cfg=cfg, market_age_hours=market_age_h, ratings_age_hours=input_age_h,
            provenance_ok=provenance_ok,
            provenance_reasons=[] if provenance_ok else ["climatology payload hash missing"],
            edge_prob=edge, ev_usd=ev, disagreement=disagreement,
            n_sims=int(clim["n_boot"]), mc_stderr=float(clim["se"]),
            spreads_usd=[float(m["yes_ask"]) - float(m["yes_bid"])],
            open_interests=[m["open_interest"]],
            event_integrity=integrity,
            exposure_after_fraction=exposure_after, units_planned=units,
            units_used_today=_units_used_today(conn),
            duplicate_open_order=dup, execution_ready=execution_ready,
            entry_price_usd=ask)
        dec = decision_from_gates(gates, cfg, profile="market_slate")
        _model_label = (f"model={clim['model']}; real exceedances "
                        if clim.get("model") else "model=any-rain-day; ")
        reason = (f"category=weather rain-month {city} {year}-{month:02d}; {_model_label}"
                  f"p={p_model:.4f} (per-day/rate={clim['p_rain_day']:.4f}, "
                  f"{clim['n_years']} yrs, se={clim['se']:.4f}); "
                  f"forecast-blend p={alt['p']:.4f}" if alt is not None else
                  f"category=weather rain-month {city} {year}-{month:02d}; {_model_label}"
                  f"p={p_model:.4f} (per-day/rate={clim['p_rain_day']:.4f}, "
                  f"{clim['n_years']} yrs, se={clim['se']:.4f}); forecast-blend=unavailable")
        reason += (f"; ask={ask:.3f} edge={edge:+.4f} EV=${ev:.4f}; tier={stake['tier']}; "
                   f"gate-profile=market_slate (evidence substitution documented in "
                   f"category_signals.py); {dec['reason']}")
        if _duplicate_signal(conn, m["ticker"], STRATEGY_RAIN_MONTH, "YES", p_model, ask):
            summary["weather_rain_month_skipped"]["duplicate_signal"] = \
                summary["weather_rain_month_skipped"].get("duplicate_signal", 0) + 1
            continue
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
            "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (now, None, m["ticker"], STRATEGY_RAIN_MONTH, "YES", p_model, ask, ask, ev,
             units, dec["decision"], reason, now))
        sid = cur.lastrowid
        for g in gates:
            conn.execute(
                "INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                "VALUES(?,?,?,?,?)",
                (sid, g["gate_name"], 1 if g["passed"] else 0, g["value"], g["detail"]))
        conn.commit()
        summary["weather_rain_month_signals"] += 1
    summary["weather_rain_month_considered"] = considered
    # Return a SEPARATE dict: the pipeline stores this under
    # summary["category_weather"], and handing back the shared summary would make
    # the run summary self-referential (json.dump -> "Circular reference
    # detected", which broke the CI seed smoke run on 2026-12-29).
    return {k: summary[k] for k in
            ("weather_rain_month_considered", "weather_rain_month_evaluated",
             "weather_rain_month_signals", "weather_rain_month_skipped")}


def _duplicate_signal(conn, ticker, strategy_id, side, p_model, price) -> bool:
    return conn.execute(
        "SELECT 1 FROM signals WHERE ticker=? AND strategy_id=? AND side=? "
        "AND abs(model_prob-?)<1e-9 AND abs(price_usd-?)<1e-9 LIMIT 1",
        (ticker, strategy_id, side, p_model, price)).fetchone() is not None


def _close_in_future(close_time, now: float) -> bool:
    from .price_tracker import parse_close_ts
    ts = parse_close_ts(close_time) if close_time else None
    return bool(ts and ts > now)


def _stored_forecast_estimate(conn, *, city: str, month: int, year: int,
                              climatology: dict) -> dict | None:
    """Build estimator B from stored daily POPs when a collector has written
    them. ``weather_forecast_days`` is filled by refresh_live_weather; until a
    run has stored rows this returns None and AGREEMENT fails closed."""
    try:
        rows = conn.execute(
            "SELECT day, precip_prob FROM weather_forecast_days WHERE city=? "
            "AND day LIKE ?", (city, f"{year}-{month:02d}-%")).fetchall()
    except Exception:
        return None
    probs: dict[int, float] = {}
    for day, p in rows:
        try:
            probs[int(str(day).split("-")[2])] = float(p)
        except (ValueError, TypeError, IndexError):
            continue
    if not probs:
        return None
    return forecast_blend_estimate(climatology, probs)


def daily_rain_candidates(conn, *, now_ts: float | None = None) -> list[dict]:
    """Open daily rain contracts with a live two-sided book.

    This is where the volume actually is: ``KXRAINSHARD2`` carried ~18k
    contracts at 0.48/0.52 across 35 markets on 2026-12-29, while the monthly
    rain series sat on 0.01/1.00 dead books.
    """
    from .weather import parse_weather_title
    now = now_ts or time.time()
    out = []
    for m in conn.execute(
            "SELECT ticker, title, yes_bid, yes_ask, volume, open_interest, close_time, "
            "rules_primary, retrieved_at FROM markets WHERE category='Weather' "
            "AND yes_bid IS NOT NULL AND yes_ask IS NOT NULL AND yes_bid > 0 "
            "AND yes_ask > yes_bid AND yes_ask < 1 AND volume > 0").fetchall():
        parsed = parse_weather_title(m["title"])
        if not parsed or parsed.get("kind") != "precip" or parsed.get("interval") != "day":
            continue
        if not parsed.get("event_date_iso"):
            continue
        out.append(dict(m) | {"parsed": parsed})
    return out


def _forecast_map(conn, city: str) -> dict[int, float]:
    """day-of-month -> stored POP for the city, if the collector wrote any."""
    rows = conn.execute(
        "SELECT day, precip_prob FROM weather_forecast_days WHERE city=?",
        (city,)).fetchall()
    today = time.strftime("%Y-%m", time.gmtime())
    out: dict[int, float] = {}
    for day, p in rows:
        if str(day).startswith(today) and p is not None:
            try:
                out[int(str(day)[8:10])] = float(p)
            except (ValueError, TypeError):
                continue
    return out


def evaluate_rain_day(conn, cfg, *, mode: str = "collect", kalshi_client=None,
                      summary: dict | None = None) -> dict:
    """Price daily rain contracts with estimator B (forecast POP) as the model
    and estimator A (climatology p_rain_day) as the disagreement reference.

    Estimator roles are the mirror image of the monthly pass because here the
    forecast is the better estimate; AGREEMENT is the same quantity in both
    directions (|A - B|), so the gate means one thing across categories.
    """
    from .pipeline import _open_exposure, _units_used_today
    from .staking import confidence_tier_units, ev_per_contract
    from .validation import decision_from_gates, evaluate_market_gates

    summary = summary if summary is not None else {}
    for k in ("weather_rain_day_considered", "weather_rain_day_evaluated",
              "weather_rain_day_signals"):
        summary.setdefault(k, 0)
    summary.setdefault("weather_rain_day_skipped", {})
    now = time.time()
    for m in daily_rain_candidates(conn, now_ts=now):
        summary["weather_rain_day_considered"] += 1
        parsed = m["parsed"]
        city, day_iso = parsed.get("city"), parsed["event_date_iso"]

        def skip(reason):
            summary["weather_rain_day_skipped"][reason] = \
                summary["weather_rain_day_skipped"].get(reason, 0) + 1

        if parsed.get("ambiguous") or parsed.get("coords") is None:
            skip("ambiguous_city")
            continue
        rule = monthly_rule_interpretation(m.get("rules_primary"))
        if not rule["usable"]:
            skip("rule_uninterpretable")
            continue
        if not _close_in_future(m.get("close_time"), now):
            skip("closed")
            continue
        fc = _forecast_map(conn, city)
        normals = (load_normals(conn, city, int(day_iso[5:7]))
                   or month_normals(conn, city, int(day_iso[5:7])))
        est = day_probability(conn, city=city, day_iso=day_iso,
                              forecast=fc, normals=normals)
        if est is None:
            skip("no_forecast_or_climatology")
            continue
        if normals is None:
            skip("no_climatology_agreement_input")
            continue
        summary["weather_rain_day_evaluated"] += 1
        p_model = float(est["p"])
        clim_p = float(normals["p_rain_day"])
        disagreement = abs(p_model - clim_p)
        ask = float(m["yes_ask"])
        ev = ev_per_contract(p_model, ask, cfg.fee_rate)
        stake = confidence_tier_units(p_final=p_model, price_usd=ask,
                                      disagreement=disagreement, ev_usd=ev, cfg=cfg)
        units = float(stake["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
        exposure_after = _open_exposure(conn, cfg) + (
            units * cfg.unit_usd * ask / cfg.bankroll_usd if units else 0.0)
        dup = conn.execute(
            "SELECT 1 FROM trades WHERE client_order_id=?",
            (f"{STRATEGY_RAIN_DAY}|{m['ticker']}|YES",)).fetchone() is not None
        fc_age_h = forecast_age_hours(conn, city)
        market_age_h = ((now - float(m["retrieved_at"])) / 3600.0
                        if m.get("retrieved_at") else float("inf"))
        # Freshness must cover the input the model actually leans on.
        input_age_h = fc_age_h if fc_age_h is not None else float("inf")
        execution_ready = mode in ("live", "mock") and kalshi_client is not None
        provenance_ok = bool(normals.get("payload_sha256")) and fc_age_h is not None
        integrity = (bool((m.get("rules_primary") or "").strip())
                     and _close_in_future(m.get("close_time"), now) and is_two_sided(m),
                     f"rules_primary={'yes' if (m.get('rules_primary') or '').strip() else 'MISSING'} "
                     f"two_sided={is_two_sided(m)}")
        # SAMPLE_MC evidence: how many matched forecast-vs-observed pairs sit
        # behind this POP bucket at this city? Zero pairs -> no evidence -> the
        # gate fails, which is the whole point of collecting the calibration.
        from .weather_calibration import evidence_for
        cal = evidence_for(conn, city, p_model) if est["source"] == "forecast_pop" else None
        n_pairs = int(cal["n_pairs"]) if cal else 0
        pair_se = float(cal["stderr"]) if cal else float("nan")
        gates = evaluate_market_gates(
            cfg=category_cfg(cfg), market_age_hours=market_age_h, ratings_age_hours=input_age_h,
            provenance_ok=provenance_ok,
            provenance_reasons=[] if provenance_ok else ["forecast/climatology evidence incomplete"],
            edge_prob=p_model - ask, ev_usd=ev, disagreement=disagreement,
            n_sims=n_pairs, mc_stderr=pair_se,
            spreads_usd=[float(m["yes_ask"]) - float(m["yes_bid"])],
            open_interests=[m["open_interest"]], event_integrity=integrity,
            exposure_after_fraction=exposure_after, units_planned=units,
            units_used_today=_units_used_today(conn), duplicate_open_order=dup,
            execution_ready=execution_ready, entry_price_usd=ask)
        dec = decision_from_gates(gates, cfg, profile="market_slate")
        reason = (f"category=weather rain-day {city} {day_iso}; model P={p_model:.4f} "
                  f"({est['source']}); climatology p_rain_day={clim_p:.4f} "
                  f"({normals['n_years']} yrs); ask={ask:.3f} "
                  f"edge={p_model - ask:+.4f} EV=${ev:.4f}; tier={stake['tier']}; "
                  f"rule='{rule['reason']}'; calibration: n_pairs={n_pairs}"
                  + (f" observed_rate={cal['observed_rate']:.3f} se={cal['stderr']:.3f}"
                     if cal else " (no matched pairs yet)")
                  + f"; SAMPLE_MC bar = category ({getattr(cfg, 'min_category_pairs', 200)} "
                    f"pairs / {getattr(cfg, 'max_category_stderr', 0.05)} SE); {dec['reason']}")
        if _duplicate_signal(conn, m["ticker"], STRATEGY_RAIN_DAY, "YES", p_model, ask):
            skip("duplicate_signal")
            continue
        cur = conn.execute(
            "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
            "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (now, None, m["ticker"], STRATEGY_RAIN_DAY, "YES", p_model, ask, ask, ev,
             units, dec["decision"], reason, now))
        sid = cur.lastrowid
        for g in gates:
            conn.execute(
                "INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                "VALUES(?,?,?,?,?)",
                (sid, g["gate_name"], 1 if g["passed"] else 0, g["value"], g["detail"]))
        conn.commit()
        summary["weather_rain_day_signals"] += 1
    return {k: summary[k] for k in ("weather_rain_day_considered",
                                    "weather_rain_day_evaluated",
                                    "weather_rain_day_signals",
                                    "weather_rain_day_skipped")}
