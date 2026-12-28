"""Weather candidates -> 10-gate evaluation (STRAT-WEATHER-REV v2).

Builds gate contexts for Kalshi demo weather markets from NWS forecasts
and runs the standard gates.evaluate_gates. The gate-context mapping
(preregistered in STRAT-WEATHER-REV__v2.json, frozen before any weather
bet) substitutes weather-appropriate semantics where the sports-shaped
gates need them — notably G7 (no injury surface -> NWS observation feed
current & accounted) and G8 (no team-luck surface -> luck_z=None). Both
substitutions are documented in the preregistry, never silent.

Two candidate kinds:
  * revision_signal — previous NWS issue exists and |pA-pB| >= 0.08
    (preregistered min_implied_shift). ONLY this kind may ever reach
    execution.
  * standing_evaluation — logged gate reasoning for opportunity
    tracking; never executable in v2.

Estimator definitions (G2 disagreement):
  A = current-issue Normal(forecast, sd=3.5F config) probability.
  B = previous-issue probability at the same valid hourpoint
      (independent forecast issue); if unavailable, sd-inflated (x2)
      probability from the current issue (flagged in every record).
"""
from __future__ import annotations

import hashlib
import random
from datetime import datetime, timezone

from ..gates import evaluate_gates
from ..staking import SIZING_PRICE_FLOOR, size_order
from .weather_live import _forecast_at, city_of_market, is_weather_market, parse_interval, parse_threshold
from .weather_strategy import (DEFAULT_FORECAST_SD_F, DEFAULT_REVISION_THRESHOLD,
                               prob_interval_cross, prob_threshold_cross)

MC_DRAWS = 20000
MC_SEED = 20261225
STRATEGY_ID = "STRAT-WEATHER-REV"


def _epoch_of(iso: str | None) -> int | None:
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    except ValueError:
        return None


def _analytic_prob(kind: str, spec: dict, temp_f: float, sd: float) -> float:
    if kind == "threshold":
        return prob_threshold_cross(temp_f, spec["threshold_f"],
                                    above=spec["threshold_above"], sd=sd)
    return prob_interval_cross(temp_f, spec["lo_f"], spec["hi_f"], sd=sd)


def _membership(kind: str, spec: dict):
    if kind == "threshold":
        if spec["threshold_above"]:
            return lambda o: o >= spec["threshold_f"]
        return lambda o: o < spec["threshold_f"]
    return lambda o: spec["lo_f"] <= o < spec["hi_f"]


def _mc_se(kind: str, spec: dict, temp_f: float, sd: float, n: int = MC_DRAWS) -> float:
    """Monte Carlo standard error of the (analytic) probability estimate:
    draws observations from Normal(forecast, sd) and measures path
    variability of the empirical frequency. Decision prob stays analytic."""
    rng = random.Random(MC_SEED)
    inside = _membership(kind, spec)
    hits = sum(1 for _ in range(n) if inside(rng.gauss(temp_f, sd)))
    p = hits / n
    return (p * (1.0 - p) / n) ** 0.5


def _ev_per_dollar(p_side: float, price: float | None, spread: float | None) -> float | None:
    """Mirrors staking.size_order EV math exactly (fee 0.07*C*p*(1-p) ->
    per-dollar 0.07*(1-price); slippage half-spread/price). True-price EV:
    kept as provenance in candidate records."""
    if price is None or not 0.0 < price < 1.0:
        return None
    gross = p_side * (1.0 - price) / price - (1.0 - p_side)
    fee_pd = 0.07 * (1.0 - price)
    slip = (max(spread or 0.0, 0.0) / 2.0) / price
    return gross - fee_pd - slip


def _ev_per_dollar_sizing(p_side: float, price: float | None, spread: float | None) -> float | None:
    """Size-aware EV (turn-12): same math at the floored sizing price.
    Used for the gate edge input and leaderboard ranking so penny-bracket
    quotes cannot manufacture unbounded EV/$1 at untransactable size."""
    if price is None or not 0.0 < price < 1.0:
        return None
    return _ev_per_dollar(p_side, max(price, SIZING_PRICE_FLOOR), spread)


def build_weather_candidates(markets, forecasts: dict, cfg, *, oos: dict,
                             exposure_units_now: float, bankroll_ok: bool,
                             prereg_ok: bool, now_epoch_s: int) -> dict:
    """Evaluate every trackable weather market through the 10 gates.

    forecasts: {city: {"current": hourly, "prev": hourly|None,
                       "source_url": str, "retrieved_iso": str}}
    oos: score_weather_probs summary dict.
    Returns {"records": [...], "evaluated": int, "skipped_no_price": int,
             "skipped_no_forecast": int}.
    """
    records: list[dict] = []
    skipped_no_price = 0
    skipped_no_forecast = 0
    demo_env_ok = "demo.kalshi.co" in (getattr(cfg, "kalshi_base_url", "") or "")
    for q in markets:
        if not is_weather_market(q):
            continue
        city = city_of_market(q)
        fc = forecasts.get(city) if city else None
        if fc is None:
            skipped_no_forecast += 1
            continue
        text = (f"{getattr(q, 'title', '')} {getattr(q, 'subtitle', '')} "
                f"{getattr(q, 'rules_primary', '')}")
        thr = parse_threshold(text)
        iv = None if thr else parse_interval(text)
        if thr is None and iv is None:
            skipped_no_forecast += 1  # unparseable strike text: cannot form a candidate honestly
            continue
        kind = "threshold" if thr else "interval"
        spec = ({"threshold_f": thr[0], "threshold_above": thr[1]} if thr
                else {"lo_f": iv[0], "hi_f": iv[1]})
        at = _forecast_at(fc["current"], getattr(q, "expires_iso", None))
        if at is None:
            skipped_no_forecast += 1
            continue
        valid_iso, temp_f = at
        sd = DEFAULT_FORECAST_SD_F
        p_a = _analytic_prob(kind, spec, temp_f, sd)
        # Estimator B: previous issue at same valid hourpoint, else sd-inflated.
        p_b = None
        b_source = "sd_inflated_x2"
        if fc.get("prev"):
            prev_temps = {r.get("start_iso"): r.get("temperature_f") for r in fc["prev"]
                          if r.get("start_iso") and r.get("temperature_f") is not None}
            if valid_iso in prev_temps:
                p_b = _analytic_prob(kind, spec, float(prev_temps[valid_iso]), sd)
                b_source = "prev_issue"
        if p_b is None:
            p_b = _analytic_prob(kind, spec, temp_f, sd * 2.0)
        disagreement = abs(p_a - p_b)
        mid = q.mid
        if mid is None or q.yes_bid is None or q.yes_ask is None:
            skipped_no_price += 1
            continue
        spread = q.yes_ask - q.yes_bid
        if p_a >= mid:
            side, price_exec, p_side = "yes", q.yes_ask, p_a
        else:
            side, price_exec, p_side = "no", 1.0 - q.yes_bid, 1.0 - p_a
        if price_exec is None or not 0.0 < price_exec < 1.0:
            skipped_no_price += 1
            continue
        ev = _ev_per_dollar(p_side, price_exec, spread)
        ev_sizing = _ev_per_dollar_sizing(p_side, price_exec, spread)
        ret_epoch = _epoch_of(getattr(q, "retrieved_iso", None))
        quote_age_s = (now_epoch_s - ret_epoch) if ret_epoch is not None else None
        fc_epoch = _epoch_of(fc.get("retrieved_iso"))
        data_age_h = ((now_epoch_s - fc_epoch) / 3600.0) if fc_epoch is not None else None
        cand_kind = ("revision_signal"
                     if b_source == "prev_issue" and disagreement >= DEFAULT_REVISION_THRESHOLD
                     else "standing_evaluation")
        ctx = {
            "candidate_id": f"WXREV-{q.ticker}",
            "strategy_id": STRATEGY_ID,
            "ticker": q.ticker, "side": side, "event_kind": "weather",
            "prob_model": p_a, "prob_market_pair": (mid, 1.0 - mid),
            "data_age_h": data_age_h,
            "data_provenance_ok": bool(fc.get("source_url")),
            "disagreement": disagreement,
            "edge_after_costs": ev_sizing,
            "sim_se": _mc_se(kind, spec, temp_f, sd),
            "n_sims": MC_DRAWS,
            "oos_n": int((oos or {}).get("n") or 0),
            "oos_logloss": (oos or {}).get("model_logloss"),
            "market_logloss": (oos or {}).get("market_logloss"),
            "spread": spread, "quote_age_s": quote_age_s,
            "price_ok": bool(0.0 < q.yes_bid < q.yes_ask < 1.0 and 0.01 < mid < 0.99),
            # G7 weather mapping (preregistered v2): NWS feed current & accounted.
            "injury_fresh_ok": data_age_h is not None and data_age_h <= cfg.data_freshness_max_age_h,
            "injuries_accounted": bool(fc.get("source_url")),
            # G8 weather mapping: no team-luck surface.
            "luck_z_max_abs": None, "strategy_leans_on_flagged_team": False,
            "exposure_after_units": float(exposure_units_now or 0.0) + 1.0,
            "bankroll_ok": bool(bankroll_ok),
            "prereg_ok": bool(prereg_ok),
            "settlement_rule_clear": bool(getattr(q, "rules_primary", "")) and kind is not None,
            "market_open": str(getattr(q, "status", "") or "").lower() in ("active", "open"),
            "demo_env_ok": demo_env_ok,
        }
        report = evaluate_gates(ctx, cfg)
        # Strategy-level mandatory supplement (prereg v2): G5 cannot be
        # outvoted for weather — no OOS sample, no execution.
        _oos_n = int((oos or {}).get("n") or 0)
        _oml = (oos or {}).get("model_logloss")
        _mkl = (oos or {}).get("market_logloss")
        g5_ok = _oos_n >= 20 and _oml is not None and (_mkl is None or _oml <= _mkl)
        sized = None
        if ev is not None and price_exec:
            try:
                so = size_order(prob_model=p_side, price=price_exec,
                                pass_fraction=report.pass_fraction,
                                disagreement=disagreement, spread=spread, cfg=cfg)
                sized = {"units": so.units, "contracts": so.contracts,
                         "stake_usd": round(so.stake_usd, 4), "est_fee_usd": round(so.est_fee_usd, 4),
                         "kelly_fraction": so.kelly_fraction,
                         "ev_per_dollar_sizing": round(so.ev_per_dollar_sizing, 4),
                         "price_eff_for_sizing": so.price_eff_for_sizing}
            except ValueError:
                sized = None
        records.append({
            "candidate_id": ctx["candidate_id"], "strategy_id": STRATEGY_ID,
            "kind": cand_kind, "ticker": q.ticker, "city": city, "side": side,
            "spec_kind": kind, **spec, "valid_iso": valid_iso, "forecast_f": temp_f,
            "prob_a": round(p_a, 4), "prob_b": round(p_b, 4), "b_source": b_source,
            "disagreement": round(disagreement, 4), "mid": mid,
            "price_exec": price_exec, "spread": spread, "ev_per_dollar": ev,
            "ev_per_dollar_sizing": ev_sizing,
            "sized": sized, "gate_report": report.to_dict(),
            "allows_trade": report.allows_trade(cfg.gate_pass_threshold)
                            and cand_kind == "revision_signal" and g5_ok,
            "allows_trade_any_kind": report.allows_trade(cfg.gate_pass_threshold),
            "g5_strategy_mandatory_ok": g5_ok,
            "gate_ctx_mapping": "STRAT-WEATHER-REV v2 (G7=NWS feed current&accounted; G8=luck N/A)",
        })
    return {"records": records, "evaluated": len(records),
            "skipped_no_price": skipped_no_price, "skipped_no_forecast": skipped_no_forecast}


def pending_settlements(sealed_payloads, outcomes: dict, settled_keys: set) -> list[dict]:
    """Sealed payloads whose market has now resolved and that have not yet
    been settlement-verified. Pure selection; caller appends via ledger."""
    out = []
    for p in sealed_payloads or []:
        key = p.get("pick_sha256")
        tk = p.get("ticker")
        if key and tk in outcomes and key not in settled_keys:
            out.append(p)
    return out


def weather_client_order_id(record: dict) -> str:
    """Deterministic idempotency key per (market, valid hour, side):
    stable across reruns so a crash+retry cannot double-fill."""
    key = (f"{record['candidate_id']}|{STRATEGY_ID}|{record['ticker']}|"
           f"{record['side']}|{record.get('valid_iso', '')}")
    return hashlib.sha256(key.encode()).hexdigest()[:32]


def execute_weather_candidate(record: dict, cfg, client, store, ledger, now_iso_str: str) -> dict:
    """Execute a passed weather candidate on the DEMO account, mirroring
    pipeline.execute_decision: gates -> SH_EXECUTE -> sizing -> idempotent
    order -> store + ledger. Only revision_signal candidates may execute
    (record["allows_trade"] already enforces this; re-guarded here)."""
    import json as _json
    if not record.get("allows_trade"):
        return {"placed": False, "reason": "Validation gates did not pass (or kind != revision_signal); no order sent."}
    if record.get("kind") != "revision_signal":
        return {"placed": False, "reason": "Standing evaluations never execute (prereg v2)."}
    if not getattr(cfg, "execute", False):
        return {"placed": False, "mode": "evaluate-only (SH_EXECUTE=0)",
                "reason": "Gates passed but execution disabled by config; decision logged only."}
    sized = record.get("sized") or {}
    contracts = int(sized.get("contracts") or 0)
    if contracts <= 0:
        return {"placed": False, "reason": "Zero contracts sized (stake below one contract at this price)."}
    coid = weather_client_order_id(record)
    existing = store.order_seen(coid)
    if existing:
        ledger.append("duplicate_order_prevented",
                      {"client_order_id": coid, "candidate_id": record["candidate_id"]},
                      recorded_at=now_iso_str)
        return {"placed": False, "duplicate_prevented": True, "client_order_id": coid, "existing": existing}
    price = float(record["price_exec"])
    resp = client.create_order_v2(
        ticker=record["ticker"], outcome_side=record["side"], action="buy",
        price_dollars=price, count=float(contracts), client_order_id=coid)
    store.record_order(coid, record["ticker"], record["side"], price,
                       float(contracts), "placed", _json.dumps(resp, default=str)[:500], now_iso_str)
    ledger.append("order_placed", {
        "candidate_id": record["candidate_id"], "strategy_id": STRATEGY_ID,
        "ticker": record["ticker"], "side": record["side"], "price": price,
        "contracts": contracts, "client_order_id": coid, "response": resp,
        "kind": record["kind"], "prob_a": record.get("prob_a"),
        "ev_per_dollar": record.get("ev_per_dollar"),
    }, recorded_at=now_iso_str)
    return {"placed": True, "demo": True, "client_order_id": coid, "response": resp}
