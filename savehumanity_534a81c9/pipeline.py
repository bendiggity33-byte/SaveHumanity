"""End-to-end orchestrator: collect -> simulate -> gate -> ledger -> order
(dry-run unless explicitly live-demo) -> settle -> analyse -> report.

Modes:
  --mode sample   Deterministic SYNTHETIC fixture slate. Proves every
                  mechanism offline; outputs are labelled SYNTHETIC_FIXTURE
                  everywhere. Never sends orders.
  --mode live     Real collectors (ESPN Tier B, NWS/NBA Tier A, Kalshi demo
                  public markets) with provenance; authenticated calls only
                  with KALSHI_KEY_ID/KALSHI_PRIVATE_KEY; orders only with
                  KALSHI_DEMO_LIVE=1. Failures are logged and the run
                  continues with whatever else succeeded (per spec).

Usage:
  python3 -m savehumanity.pipeline --mode sample
  python3 -m savehumanity.pipeline --mode live --tickers KXNBAGAME-... [more]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from . import collectors, sample_data
from .analysis import analyse_trades, data_driven_questions, generate_suggestions, trade_pnl
from .config import Settings
from .gates import evaluate_gates, fee_estimate
from .kalshi_client import KalshiDemoClient
from .ledger import (HARD_MAX_UNITS_PER_EVENT, Ledger, deterministic_client_order_id,
                     has_verified_final_outcome, is_synthetic_record, order_id_from_response,
                     write_trades_csv)
from .models import (luck_z_scores, phi, simulate_game)
from .reports import write_dashboard_json, write_master_links, write_reports
from .simulator import prop_clear_rate
from .strategies import (DEFAULT_STRATEGIES, build_daily_parlays,
                         confidence_units, contracts_for_units, freeze_preregistrations)
from .collectors import google_news_search_url
from .tracking import detect_jumps, poll_market_once, read_series, series_path
from .unique_names import write_registry


def _pnl(record) -> dict:
    """Return the record's pnl dict; a missing OR null pnl becomes {}.

    ``r.get("pnl", {})`` only defaults when the key is absent. Ledger rows
    written before settlement carry an explicit ``"pnl": null``, and calling
    ``.get`` on that None crashed the live tracker (2026-12-30 run 52781712007).
    """
    p = record.get("pnl") if isinstance(record, dict) else None
    return p if isinstance(p, dict) else {}


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROCESSED = DATA_DIR / "processed"


def _iso(ts_s: int) -> str:
    return datetime.fromtimestamp(ts_s, timezone.utc).isoformat()


def _ev_per_contract(p_model: float, price: float, contracts: float, fee_rate: float) -> float:
    """EV of buying 1 contract at *price*, net of estimated fees per contract."""
    if contracts <= 0:
        return 0.0
    payout_ev = p_model * 1.0 - price
    fee_pc = fee_estimate(price, contracts, fee_rate) / contracts
    return payout_ev - fee_pc


def _evaluate_opportunity(*, ledger: Ledger, settings: Settings, client: KalshiDemoClient,
                          label: str, strategy_id: str, family: str, ticker: str,
                          side: str, p_model_side: float, market_p_side: float,
                          price: float, disagreement: float | None, confidence_tier: str | None,
                          gate_ctx: dict, as_of: datetime, mode: str,
                          bankroll: float, daily_units_used: float,
                          extra: dict | None = None, price_ranges: list[dict] | None = None) -> dict:
    """Gate -> size -> publish pick (hash before start) -> maybe order -> log."""
    risk = settings.risk
    raw_price = price
    price_error = None
    try:
        price = float(price)
    except (TypeError, ValueError):
        price = 0.0
        price_error = "price is not numeric"
    if price_error is None and (not math.isfinite(price) or price <= 0):
        price_error = "price must be finite and positive"
        price = 0.0
    gate_ctx = dict(gate_ctx)
    gate_ctx.setdefault("demo_only_confirmed", True)
    res = evaluate_gates(gate_ctx, risk=risk, now=as_of)
    if price_error:
        res["decision"] = "NO_TRADE"
        res["reasoning_summary"].append(f"INVALID_PRICE: {price_error}; no order will be submitted.")
    contracts = 0
    units = 0.0
    sizing = {}
    if res["decision"] == "TRADE" and price > 0:
        sizing = confidence_units(p_model_side, price, disagreement or 0.15, risk)
        c = contracts_for_units(sizing["units"], bankroll, price, risk)
        units, contracts = sizing["units"], c["contracts"]
        sizing.update(c)
        if daily_units_used + units > risk.max_daily_risk_units:
            contracts, units = 0, 0.0
            res["decision"] = "NO_TRADE"
            res["reasoning_summary"].append(
                "DAILY_RISK_CAP: placement would exceed max_daily_risk_units; downgraded to NO_TRADE.")
        if res["decision"] == "TRADE" and contracts <= 0:
            # Gates passed but quarter-Kelly/tier sizing rounds to zero —
            # a zero-contract "TRADE" is meaningless; record it honestly.
            res["decision"] = "NO_TRADE"
            res["reasoning_summary"].append(
                "ZERO_SIZE: confidence/Kelly sizing rounds to 0 contracts at this price; "
                "downgraded to NO_TRADE (edge too small to stake).")
    # Enforce the policy again at the execution boundary.  This is intentionally
    # independent of RiskConfig, which can be constructed by legacy callers.
    if res["decision"] == "TRADE" and (
            not math.isfinite(float(units)) or units <= 0
            or units > HARD_MAX_UNITS_PER_EVENT + 1e-12
            or sizing.get("within_unit_cap") is False):
        res["decision"] = "NO_TRADE"
        res["reasoning_summary"].append(
            "UNIT_CAP: requested sizing is invalid or exceeds the hard 1.0-unit "
            "per-event cap; no order will be submitted.")
        units, contracts = 0.0, 0
        sizing.update({"units": 0.0, "contracts": 0, "within_unit_cap": True})
    edge = p_model_side - market_p_side
    ev_pc = _ev_per_contract(p_model_side, price, max(contracts, 1), risk.kalshi_fee_rate)
    record = {
        "ts": _iso(int(as_of.timestamp())), "ts_s": int(as_of.timestamp()),
        "event_label": label, "strategy_id": strategy_id, "event_family": family,
        "ticker": ticker, "decision": res["decision"], "side": side,
        "model_prob": round(p_model_side, 4), "market_prob": round(market_p_side, 4),
        "edge": round(edge, 4), "ev_per_contract": round(ev_pc, 4),
        "units": units, "contracts": contracts, "price_dollars": round(price, 4),
        "price_validation": {"valid": price_error is None, "reason": price_error or "numeric positive price",
                             "requested_price": str(raw_price)},
        "gate_pass_fraction": res["pass_fraction"], "passed_gates": res["passed_gates"],
        "applicable_gates": res["applicable_gates"], "gates": res["gates"],
        "gate_summary": res["reasoning_summary"],
        "estimator_disagreement": (round(disagreement, 4) if disagreement is not None else None),
        "confidence_tier": confidence_tier,
        "sizing": sizing, "mode": mode,
        "entry_reasoning": ("; ".join(res["reasoning_summary"])),
        "exit_reasoning": ("Hold to settlement (binary). Early exit only on logged counter-signal: "
                           "estimator flip or injury news invalidating the pre-registered signal."),
        **(extra or {}),
    }
    # Hash-stamp the pick BEFORE any start/settlement (tamper-evident ledger).
    pick_entry = ledger.publish_pick({
        "event_label": label, "strategy_id": strategy_id, "ticker": ticker,
        "side": side, "decision": res["decision"], "model_prob": record["model_prob"],
        "market_prob": record["market_prob"], "price_dollars": record["price_dollars"],
        "units": units, "contracts": contracts,
        "published_at": _iso(int(as_of.timestamp()))})
    record["pick_id"] = pick_entry["payload"]["pick_id"]

    if res["decision"] == "TRADE" and contracts > 0:
        intent = "buy_yes" if side == "yes" else "buy_no"
        # Validate the original quote, not a rounded copy: rounding first
        # could turn an off-grid 0.00504 into an apparently valid 0.005.
        requested_price = float(price)
        sizing_key = hashlib.sha256(json.dumps(
            {"p": record["model_prob"], "u": units, "d": str(as_of.date())},
            sort_keys=True).encode()).hexdigest()[:12]
        # The idempotency key is derived from the requested intent.  An invalid
        # quote is logged once; a corrected quote has a different key and an
        # exact repeat is prevented without another POST.
        coid = deterministic_client_order_id(strategy_id, ticker, intent,
                                             f"{requested_price:.4f}", sizing_key)
        record["client_order_id"] = coid
        record["order_price_dollars_requested"] = requested_price
        if coid in ledger.seen_client_order_ids():
            record["order_status"] = "DUPLICATE_PREVENTED"
            ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                      "status": "DUPLICATE_PREVENTED",
                                      "reasoning": "client_order_id already in ledger; not resent."})
        else:
            validate_price = getattr(client, "validate_price", KalshiDemoClient.validate_price)
            grid = validate_price(requested_price, price_ranges)
            record["price_grid_validation"] = grid
            if not grid.get("valid"):
                record["price_validation"] = {"valid": False, "reason": grid.get("reason"),
                                               "requested_price": str(raw_price)}
                status = "INVALID_PRICE_PREVALIDATED"
                resp = {"prevalidated": False, "reason": grid.get("reason", "invalid price"),
                        "requested_price": requested_price, "price_ranges": price_ranges}
                record["order_status"] = status
                record["order_response"] = resp
                # This is an audit event, not a submission: place_order is not
                # called and there is deliberately no retry loop.
                ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                          "status": status, "body": None,
                                          "requested_price": requested_price,
                                          "price_ranges": price_ranges, "response": resp})
            else:
                record["price_validation"] = {"valid": True, "reason": grid.get("reason"),
                                               "requested_price": str(raw_price)}
                snapped_price = client.snap_price(requested_price, price_ranges) \
                    if hasattr(client, "snap_price") else KalshiDemoClient.snap_price(
                        requested_price, price_ranges)
                record["order_price_dollars_snapped"] = snapped_price
                body = client.build_order_body(ticker, coid, intent, requested_price, contracts,
                                               price_ranges=price_ranges)
                validate_body = getattr(client, "validate_order_body",
                                        KalshiDemoClient.validate_order_body)
                final_grid = validate_body(body, price_ranges)
                record["final_order_price_grid_validation"] = final_grid
                if not final_grid.get("valid"):
                    record["price_validation"] = {"valid": False, "reason": final_grid.get("reason"),
                                                   "requested_price": str(raw_price)}
                    status = "INVALID_PRICE_PREVALIDATED"
                    resp = {"prevalidated": False, "reason": final_grid.get("reason"),
                            "body_price": body.get("price")}
                    record["order_status"] = status
                    record["order_response"] = resp
                    ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                              "status": status, "body": body,
                                              "price_ranges": price_ranges, "response": resp})
                else:
                    dry = (mode != "live") or (not settings.kalshi.live_demo)
                    try:
                        resp = client.place_order(body, dry_run=dry, price_ranges=price_ranges)
                        if resp.get("dry_run"):
                            status = "DRY_RUN"
                        elif order_id_from_response(resp):
                            status = "SENT"
                        else:
                            status = "SENT_UNVERIFIED_LOGGED"
                    except Exception as exc:  # never retry; log and continue
                        resp = {"error": str(exc)}
                        status = _classify_order_error(str(exc))
                    record["order_status"] = status
                    record["order_response"] = resp
                    ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                              "status": status, "body": body, "response": resp})
    ledger.log_evaluation(record)
    return record


def _classify_order_error(error_text: str) -> str:
    """Map Kalshi order errors to ledger statuses (never retried either way).

    Verified live 2026-12-25: runners geolocated in Washington state get
    HTTP 403 Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports...
    while other runners place the same orders fine — an environmental
    jurisdiction block, recorded distinctly from validation failures.
    """
    if "Trading_is_not_currently_allowed" in error_text or "Washington" in error_text:
        return "JURISDICTION_BLOCKED_LOGGED"
    if "invalid_price" in error_text:
        return "INVALID_PRICE_LOGGED"
    if "order_in_progress" in error_text or "409" in error_text:
        return "CONFLICT_IN_PROGRESS_LOGGED"
    return "FAILED_LOGGED"


def _refresh_order_eligibility(ledger: Ledger, record: dict, settings: Settings,
                               client: KalshiDemoClient | None, eligibility: dict) -> dict:
    """Best-effort authenticated GET reconciliation; never a POST retry."""
    if (client is None or not settings.kalshi.has_credentials
            or is_synthetic_record(record) or record.get("order_status") != "SENT"
            or eligibility.get("eligible")):
        return eligibility
    try:
        if float(record.get("units") or 0.0) > HARD_MAX_UNITS_PER_EVENT + 1e-12:
            return eligibility
    except (TypeError, ValueError):
        return eligibility
    attempts = [a for a in ledger.order_attempts(record.get("client_order_id"), record.get("ticker"))
                if a.get("status") == "SENT"]
    for attempt in attempts:
        order_id = order_id_from_response(attempt.get("response"))
        if not order_id:
            continue
        try:
            state = client.get_order(order_id, ticker=record.get("ticker"))
            fills = []
            if hasattr(client, "get_fills"):
                try:
                    fill_response = client.get_fills(order_id)
                    if isinstance(fill_response, dict) and isinstance(fill_response.get("fills"), list):
                        fills = fill_response["fills"]
                except Exception as exc:
                    # Order-state evidence can still be sufficient; retain the
                    # fills read failure as an audit limitation.
                    ledger.append("ORDER_FILL_READ_ERROR", {
                        "pick_id": record.get("pick_id"), "order_id": order_id,
                        "error": f"{exc.__class__.__name__}: {str(exc)[:500]}"})
            verified = {"order_id": order_id, "order": state, "fills": fills}
            refreshed = ledger.settlement_eligibility(record, verified_order=verified)
            ledger.append("ORDER_VERIFICATION", {
                "pick_id": record.get("pick_id"), "order_id": order_id,
                "eligible": refreshed.get("eligible", False),
                "fill_count": (refreshed.get("evidence") or {}).get("filled_count")
                              if isinstance(refreshed.get("evidence"), dict) else None,
                "source": "authenticated GET order + fills",
                # Persist the exact readback payload so the ledger-level
                # settlement boundary can independently re-audit it later.
                "verified_order": verified})
            if refreshed.get("eligible"):
                return refreshed
            eligibility = refreshed
        except Exception as exc:
            ledger.append("ORDER_VERIFICATION_ERROR", {
                "pick_id": record.get("pick_id"), "order_id": order_id,
                "error": f"{exc.__class__.__name__}: {str(exc)[:500]}"})
    return eligibility


def _settle_record(ledger: Ledger, record: dict, outcome_yes: bool, settings: Settings,
                   outcome_evidence: dict | None = None,
                   client: KalshiDemoClient | None = None) -> dict:
    """Settle only with a verified final and eligible order evidence.

    The explicit sample-mode exception creates a *fixture* settlement for
    offline mechanism tests.  It is labelled non-realized and is filtered out
    of performance aggregates.  Live dry runs and resting/unfilled orders are
    never settled, and partial fills are left for review rather than assigned
    full-position PnL.
    """
    record = dict(record)
    synthetic = is_synthetic_record(record)
    allow_fixture = synthetic and record.get("mode") == "sample"
    eligibility = ledger.settlement_eligibility(record, allow_synthetic=allow_fixture)
    evidence = dict(outcome_evidence or {})
    outcome_candidate = dict(record, outcome_yes=outcome_yes, outcome_evidence=evidence)
    provenance_ok = has_verified_final_outcome(outcome_candidate, fixture=synthetic)
    if synthetic:
        provenance_ok = provenance_ok and allow_fixture
    if not provenance_ok:
        eligibility = {**eligibility, "eligible": False,
                       "reason": "verified final outcome provenance is missing or synthetic"}
    if outcome_yes is None:
        eligibility = {**eligibility, "eligible": False,
                       "reason": "no verified final outcome supplied"}
    elif not isinstance(outcome_yes, bool):
        eligibility = {**eligibility, "eligible": False,
                       "reason": "verified final outcome must be a boolean YES/NO value"}
    elif provenance_ok:
        eligibility = _refresh_order_eligibility(ledger, record, settings, client, eligibility)
    if not eligibility.get("eligible"):
        record["settlement_eligible"] = False
        record["settlement_status"] = "BLOCKED"
        record["settlement_block_reason"] = eligibility.get("reason", "settlement not eligible")
        record["settlement_audit"] = eligibility
        blocked = {"pick_id": record.get("pick_id"), "reason": record["settlement_block_reason"],
                   "order_status": record.get("order_status"), "synthetic": synthetic,
                   "client_order_id": record.get("client_order_id")}
        # Polling the same unresolved final must not grow duplicate audit rows
        # forever; a changed reason/evidence state is still logged anew.
        if not any(e.get("type") == "SETTLEMENT_BLOCKED"
                   and e.get("payload", {}).get("pick_id") == blocked["pick_id"]
                   and e.get("payload", {}).get("reason") == blocked["reason"]
                   for e in ledger.entries):
            ledger.append("SETTLEMENT_BLOCKED", blocked)
        return record
    pnl = trade_pnl(record["decision"], record["side"], record["price_dollars"],
                    record["contracts"], outcome_yes, settings.risk.kalshi_fee_rate)
    pnl["settled"] = True
    pnl["realized"] = not synthetic
    pnl["settlement_class"] = eligibility["settlement_class"]
    record["outcome_yes"] = outcome_yes
    record["pnl"] = pnl
    record["settlement_eligible"] = True
    record["settlement_class"] = eligibility["settlement_class"]
    record["settlement_evidence"] = eligibility.get("evidence", {})
    record["outcome_evidence"] = evidence
    record["settlement_status"] = ("SETTLED_SYNTHETIC_FIXTURE" if synthetic
                                   else "SETTLED_VERIFIED")
    ledger.settle_pick(record["pick_id"], {
        "outcome_yes": outcome_yes, "pnl": pnl,
        "settled_at": datetime.now(timezone.utc).isoformat(),
        "settlement_eligible": True, "settlement_class": eligibility["settlement_class"],
        "settlement_evidence": eligibility.get("evidence", {}),
        "outcome_evidence": evidence}, record=record, allow_synthetic=allow_fixture)
    return record


def _stored_settlement_eligibility(ledger: Ledger, record: dict,
                                   settlement: dict | None) -> dict | None:
    """Validate evidence persisted by a successful settlement/readback.

    The original EVALUATION is immutable and may still contain the initial
    zero-fill response.  A later authenticated readback is stored on the
    settlement entry; accept it only when its order ID matches a SENT attempt
    and its quantity exactly matches the evaluated full position.
    """
    if not settlement or not settlement.get("settlement_eligible") \
            or settlement.get("settlement_class") == "SYNTHETIC_FIXTURE":
        return None
    evidence = settlement.get("settlement_evidence")
    if not isinstance(evidence, dict) or not evidence.get("full_fill"):
        return None
    try:
        contracts = float(record.get("contracts") or 0.0)
        filled = float(evidence.get("filled_count") or 0.0)
        remaining = float(evidence.get("remaining_count") or 0.0)
    except (TypeError, ValueError):
        return None
    if contracts <= 0 or abs(filled - contracts) > 1e-6 or remaining > 1e-6:
        return None
    order_id = str(evidence.get("order_id") or "")
    if not order_id:
        return None
    attempts = ledger.order_attempts(record.get("client_order_id"), record.get("ticker"))
    if not any(a.get("status") == "SENT"
               and order_id_from_response(a.get("response")) == order_id for a in attempts):
        return None
    return {"eligible": True, "settlement_class": "REALIZED", "order_id": order_id,
            "filled_count": filled, "evidence": evidence, "client_order_id": record.get("client_order_id"),
            "reason": "stored verified settlement evidence matched to SENT order"}


def _merged_records(ledger: Ledger, settings: Settings) -> list[dict]:
    """Merge durable history while explicitly separating realized and audit PnL."""
    evals = ledger.evaluations()
    settled_by_pick = {}
    for e in ledger.entries:
        if e["type"] == "PICK_SETTLED":
            settled_by_pick[e["payload"]["pick_id"]] = e["payload"]
    merged = []
    seen_picks = set()
    for original in evals:
        r = dict(original)
        s = settled_by_pick.get(r.get("pick_id"))
        if s is not None and r["pick_id"] not in seen_picks:
            r["outcome_yes"] = s.get("outcome_yes")
            stored_pnl = s.get("pnl")
            r["pnl"] = (dict(stored_pnl) if isinstance(stored_pnl, dict) else trade_pnl(
                r["decision"], r["side"], r["price_dollars"], r["contracts"],
                s.get("outcome_yes"), settings.risk.kalshi_fee_rate))
            r["settled_at"] = s.get("settled_at")
            r["outcome_evidence"] = s.get("outcome_evidence") or {}
            r["settlement_class"] = s.get("settlement_class")
            seen_picks.add(r["pick_id"])
        # Re-audit against the immutable order attempts.  In particular, an
        # old dry-run/settled row must not become realized by recomputing PnL.
        eligibility = (_stored_settlement_eligibility(ledger, r, s)
                       or ledger.settlement_eligibility(r))
        r["settlement_audit"] = eligibility
        synthetic = is_synthetic_record(r)
        r["settlement_eligible"] = bool(eligibility.get("eligible") and not synthetic)
        # Work on a copy so audit annotations can never mutate an in-memory
        # ledger payload (and certainly cannot rewrite the hash chain).
        pnl = dict(r["pnl"]) if isinstance(r.get("pnl"), dict) else r.get("pnl")
        r["pnl"] = pnl
        outcome_ok = has_verified_final_outcome(r, fixture=synthetic)
        r["settlement_outcome_verified"] = outcome_ok
        if isinstance(pnl, dict) and pnl.get("settled") and not outcome_ok:
            eligibility = {**eligibility, "eligible": False,
                           "reason": "verified final outcome provenance is missing or invalid"}
            r["settlement_audit"] = eligibility
            r["settlement_eligible"] = False
        if isinstance(pnl, dict) and pnl.get("settled"):
            if synthetic:
                pnl["realized"] = False
                pnl["settlement_class"] = "SYNTHETIC_FIXTURE"
                r["settlement_status"] = "AUDIT_ONLY_SYNTHETIC_FIXTURE"
            elif not r["settlement_eligible"]:
                pnl["realized"] = False
                pnl["historical_unverified"] = True
                r["settlement_status"] = "AUDIT_ONLY_INVALID_SETTLEMENT"
            else:
                pnl["realized"] = True
                r["settlement_status"] = "SETTLED_VERIFIED"
                r["settlement_evidence"] = eligibility.get("evidence", {})
        merged.append(r)
    return merged


# ---------------------------------------------------------------------------
# SAMPLE mode
# ---------------------------------------------------------------------------
def run_sample(settings: Settings, ledger: Ledger, client: KalshiDemoClient,
               limitations: list[str], flagged: list[str]) -> dict:
    now = datetime.now(timezone.utc)
    bankroll = settings.risk.bankroll_default_demo_units
    records_today: list[dict] = []
    projections: list[dict] = []
    daily_units = 0.0

    results = sample_data.sample_results()
    feed_path = PROCESSED / "OFFICIAL_RESULTS_FEED.csv"
    # synthetic fixture feed (labelled); append_results_feed dedupes
    collectors.append_results_feed(results, feed_path)

    # --- historical settled batch (proves settlement + ROI mechanics) ---
    hist_games = sample_data.sample_games()
    for i, row in enumerate(results):
        game = hist_games[i % len(hist_games)]
        hs, as_ = int(row["home_score"]), int(row["away_score"])
        asof = datetime.fromisoformat(row["date"]).replace(tzinfo=timezone.utc) - timedelta(hours=6)
        home_won = hs > as_
        # market prob set before knowing result in-fixture (scripted values)
        market_p = [0.58, 0.45, 0.62, 0.40, 0.55, 0.44][i]
        sim = simulate_game(game["home"], game["away"], game["league"], game["sport"],
                            n_sims=2000, seed=1000 + i)
        p_home = sim["p_home_blend_underneath"]
        # Side is model-vs-market (same rule as live/today): bet the side the
        # model rates higher than the market, never just the favourite.
        side = "yes" if p_home >= market_p else "no"
        p_side = p_home if side == "yes" else 1 - p_home
        mkt_side = market_p if side == "yes" else 1 - market_p
        price = mkt_side
        ctx = {
            "retrieved_at_iso": (asof - timedelta(hours=2)).isoformat(),
            "provenance_ok": True,
            "edge": p_side - mkt_side,
            "ev_per_contract": _ev_per_contract(p_side, price, 10, settings.risk.kalshi_fee_rate),
            "estimator_disagreement": sim["disagreement"],
            "luck_z_home": 0.4, "luck_z_away": -0.3,
            "injury_status_known": True,
            "rest_diff_days": 0, "travel_miles_diff": 120.0,
            "spread_dollars": 0.04, "open_interest": 500.0,
            "daily_risk_units_after": None,
        }
        rec = _evaluate_opportunity(
            ledger=ledger, settings=settings, client=client,
            label=f"{row['away_team']} @ {row['home_team']} ({row['date']}, SYNTHETIC settled history)",
            strategy_id=game["strategy_id"], family=game["event_family"],
            ticker=f"{game['ticker']}-HIST{i}", side=side, p_model_side=p_side,
            market_p_side=mkt_side, price=price, disagreement=sim["disagreement"],
            confidence_tier=sim["confidence_tier"], gate_ctx=ctx, as_of=asof,
            mode="sample", bankroll=bankroll, daily_units_used=daily_units)
        daily_units += rec.get("units") or 0.0
        if rec["decision"] == "TRADE":
            # Fixture outcomes are explicitly non-realized.  _settle_record
            # applies the offline fixture exception and labels the PnL so it
            # cannot leak into live ROI/rankings.
            rec = _settle_record(ledger, rec, home_won, settings,
                                 outcome_evidence={"source": "SYNTHETIC_FIXTURE",
                                                   "verified_final": "fixture_only"})
        records_today.append(rec)

    # --- today's slate projections + gated bets ---
    luck = luck_z_scores(
        [{"home": r["home_team"], "away": r["away_team"],
          "home_score": int(r["home_score"]), "away_score": int(r["away_score"])}
         for r in results], sample_data.BASKETBALL_LEAGUE)
    arena = collectors.load_arena_coords(DATA_DIR / "arena_coords.csv")
    schedule = sample_data.sample_schedule()
    today = now.date().isoformat()

    for g in sample_data.sample_games():
        sim = simulate_game(g["home"], g["away"], g["league"], g["sport"],
                            n_sims=4000, seed=4242)
        rd = collectors.rest_diff(schedule, arena, g["home"].name, g["away"].name, today)
        z_home = luck.get(g["home"].name, 0.0)
        z_away = luck.get(g["away"].name, 0.0)
        market_p = g["market_p_home"]
        p_home = sim["p_home_blend_underneath"]
        side = "yes" if p_home >= market_p else "no"
        p_side = p_home if side == "yes" else 1 - p_home
        mkt_side = market_p if side == "yes" else 1 - market_p
        price = round(mkt_side, 4)
        projections.append({
            "event_label": g["event_label"], "ticker": g["ticker"], "sport": g["sport"],
            "p_home_a": round(sim["p_home_a"], 4), "p_home_b": round(sim["p_home_b"], 4),
            "disagreement": round(sim["disagreement"], 4),
            "confidence_tier": sim["confidence_tier"],
            "p_home_blend_underneath": round(p_home, 4),
            "home_court_points_pinned": sim["home_court_points_pinned"],
            "luck_z_home": z_home, "luck_z_away": z_away,
            "rest_travel": rd,
            "market": {"p_home": market_p, "price_dollars": price,
                       "ts_s": int(now.timestamp()), "ts": now.isoformat(),
                       "source": "SYNTHETIC_FIXTURE market prob (not a live Kalshi quote)"},
            "estimator_a": sim["estimator_a"], "estimator_b": sim["estimator_b"],
        })
        gate_ctx = {
            "retrieved_at_iso": now.isoformat(), "provenance_ok": True,
            "edge": p_side - mkt_side,
            "ev_per_contract": _ev_per_contract(p_side, price, 10, settings.risk.kalshi_fee_rate),
            "estimator_disagreement": sim["disagreement"],
            "luck_z_home": z_home, "luck_z_away": z_away,
            "injury_status_known": True,
            "rest_diff_days": rd["rest_diff_days"], "travel_miles_diff": rd["travel_miles_diff"],
            "spread_dollars": 0.05, "open_interest": 750.0,
            "daily_risk_units_after": None,
        }
        rec = _evaluate_opportunity(
            ledger=ledger, settings=settings, client=client, label=g["event_label"],
            strategy_id=g["strategy_id"], family=g["event_family"], ticker=g["ticker"],
            side=side, p_model_side=p_side, market_p_side=mkt_side, price=price,
            disagreement=sim["disagreement"], confidence_tier=sim["confidence_tier"],
            gate_ctx=gate_ctx, as_of=now, mode="sample", bankroll=bankroll,
            daily_units_used=daily_units)
        daily_units += rec.get("units") or 0.0
        records_today.append(rec)

    # --- player props + 9/10 parlay builder ---
    props_out = []
    for p in sample_data.sample_props():
        clear = prop_clear_rate(p["last_n_values"], p["line"])
        props_out.append({**p, "clears_last_10": clear["clears"],
                          "clear_rate_last_10": clear["clear_rate"],
                          "ts_s": int(now.timestamp()), "ts": now.isoformat()})
    parlays = build_daily_parlays(props_out)
    from .models import price_parlay_copula
    for par in parlays:
        probs = [l["sim_p_over"] if l["sim_p_over"] is not None else l["hit_rate"]
                 for l in par["legs"]]
        # same-game / correlated legs: use a measured-style rho placeholder
        # derived from clear-rate co-movement is unavailable in fixture; use
        # rho=0.15 with explicit labelling (live runs estimate rho from logs).
        n = len(probs)
        corr = [[1.0 if i == j else 0.15 for j in range(n)] for i in range(n)]
        priced = price_parlay_copula(probs, corr, n_sims=8000, seed=55) if n else {}
        par.update(priced)
        par["p_copula_adjacent"] = priced.get("p_copula")
        par["rho_assumption"] = "0.15 off-diagonal FIXTURE (live: estimate from co-clear history)"

    injuries = {
        "status": "SAMPLE",
        "banner": "SYNTHETIC injury example — not a real NBA report.",
        "revision_time": (now - timedelta(hours=3)).isoformat(),
        "retrieved_at": now.isoformat(),
        "source_url": "SYNTHETIC_FIXTURE (live: official NBA PDF)",
        "status_changes": [
            {"player": "Synthetic Wing A (SYN)", "from": "Questionable", "to": "Probable"},
            {"player": "Synthetic Big C (SYN)", "from": "Probable", "to": "Out"}],
        "note": "Live runs store each dated NBA PDF + retrieval epoch and diff consecutive reports.",
    }
    weather_md = _sample_weather_markdown(now)
    return {"records_new": records_today, "projections": projections,
            "props": props_out, "parlays": parlays, "injuries": injuries,
            "weather_markdown": weather_md, "weather": {"mode": "synthetic_fixture"},
            "tracking": {"mode": "sample_no_live_polls"}}


def _sample_weather_markdown(now: datetime) -> str:
    """Computed synthetic weather study (labelled fixture, real arithmetic)."""
    from .weather import (ForecastPoint, forecast_revision_series,
                          market_reaction_study, revision_deltas,
                          CITY_STATIONS_NOTE)
    valid = "2026-12-26T18:00:00Z"
    issues = [
        [ForecastPoint("2026-12-24T06:00:00Z", valid, 44.0, 0.10)],
        [ForecastPoint("2026-12-24T18:00:00Z", valid, 46.0, 0.15)],
        [ForecastPoint("2026-12-25T06:00:00Z", valid, 47.0, 0.20)],
    ]
    revs = forecast_revision_series(issues, valid)
    deltas = revision_deltas(revs)
    t0 = int(datetime(2026, 12, 24, 5, 0, tzinfo=timezone.utc).timestamp())
    ticks = [  # synthetic bracket price path (fixture only)
        {"ts_s": t0, "ts": _iso(t0), "price": 0.40},
        {"ts_s": t0 + 3600, "ts": _iso(t0 + 3600), "price": 0.41},
        {"ts_s": t0 + 13 * 3600, "ts": _iso(t0 + 13 * 3600), "price": 0.44},
        {"ts_s": t0 + 25 * 3600, "ts": _iso(t0 + 25 * 3600), "price": 0.52},
        {"ts_s": t0 + 37 * 3600, "ts": _iso(t0 + 37 * 3600), "price": 0.50},
    ]
    study = market_reaction_study(revs, ticks)
    lines = [
        "**SYNTHETIC_FIXTURE weather study** — arithmetic is real, inputs are invented:",
        "",
        "| Forecast issued (UTC) | Forecast high °F | Revision Δ °F |",
        "|---|---|---|",
    ]
    dmap = {(d["from_issued"], d["to_issued"]): d["delta_f"] for d in deltas}
    for i, r in enumerate(revs):
        delta = "—"
        if i:
            delta = f"{dmap.get((revs[i-1]['issued_at'], r['issued_at']), 0):+.1f}"
        lines.append(f"| {r['issued_at']} | {r['temperature_f']} | {delta} |")
    lines += ["", "Price reaction (nearest tick after each revision):", ""]
    if study["revisions_with_prices"]:
        lines.append("| Revision | Price before | Price after | Δ | Seconds to tick |")
        lines.append("|---|---|---|---|---|")
        for r in study["revisions_with_prices"]:
            lines.append(f"| {r['to_issued']} | {r['price_before']} | {r['price_after_next_tick']} | "
                         f"{r['price_delta_after_revision']:+.2f} | {r['seconds_to_next_tick']} |")
    lines.append(f"- Mean |price move| after a revision (fixture): "
                 f"{study['mean_abs_price_move_after_revision']}")
    lines.append("- Fixture reading: the warmer revisions coincide with the 'above' bracket "
                 "rising (0.41→0.52) — the *mechanism* the live study tests with real NWS "
                 "issues + Kalshi demo ticks + settlement actuals. Live runs replace every "
                 "number above; forecast errors (actual − forecast) accumulate per city.")
    lines.append(f"- {CITY_STATIONS_NOTE}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# LIVE mode
# ---------------------------------------------------------------------------
def _verified_flag(value: Any) -> bool:
    return value is True or (isinstance(value, str) and value.strip().lower() in
                             ("true", "1", "yes", "verified"))


def match_final_row(label: str, feed_rows: list[dict], verified_only: bool = True) -> dict | None:
    """Match a pick label to a final row, optionally requiring provenance.

    Settlement uses ``verified_only=True``: a score alone is not enough.  The
    row must be marked verified and have a non-synthetic source URL.  The
    lower-level helper retains the old behavior for callers that only need
    label matching.
    """
    import re as _re
    m = _re.match(r"[^:]+: (.+) @ (.+) \((\d{4}-\d{2}-\d{2})\)", label or "")
    if not m:
        return None
    away, home, date = m.group(1).strip(), m.group(2).strip(), m.group(3)
    for r in feed_rows:
        if not (r.get("home_team") == home and r.get("away_team") == away
                and r.get("date") == date
                and r.get("home_score") not in (None, "") and r.get("away_score") not in (None, "")):
            continue
        try:
            float(r["home_score"]), float(r["away_score"])
        except (TypeError, ValueError):
            continue
        if verified_only:
            source = str(r.get("source_url") or "")
            if not _verified_flag(r.get("verified_final")) or not source \
                    or "SYNTHETIC" in source.upper():
                continue
        return r
    return None


def match_final_outcome(label: str, feed_rows: list[dict]) -> bool | None:
    """Return the home/YES outcome for a label match, or None if unmatched."""
    row = match_final_row(label, feed_rows, verified_only=False)
    if row is None:
        return None
    return float(row["home_score"]) > float(row["away_score"])


def settle_from_feed(ledger: Ledger, settings: Settings, feed_rows: list[dict],
                     client: KalshiDemoClient | None = None) -> int:
    """Settle eligible picks only from provenance-bearing verified finals."""
    settled_ids = {e["payload"].get("pick_id") for e in ledger.entries
                   if e["type"] == "PICK_SETTLED"}
    n = 0
    for ev in ledger.evaluations():
        if ev.get("decision") != "TRADE" or ev.get("pick_id") in settled_ids:
            continue
        row = match_final_row(ev.get("event_label", ""), feed_rows, verified_only=True)
        if row is None:
            continue
        outcome = float(row["home_score"]) > float(row["away_score"])
        settled = _settle_record(ledger, ev, outcome, settings, outcome_evidence={
            "source": "official_results_feed", "source_url": row.get("source_url", ""),
            "retrieved_at": row.get("retrieved_at", ""), "sha256": row.get("sha256", ""),
            "verified_final": True}, client=client)
        if settled.get("settlement_eligible") and _pnl(settled).get("settled"):
            n += 1
    return n


def discover_tickers(client: KalshiDemoClient, ledger: Ledger, cap: int = 12) -> list[str]:
    """Auto-discover pollable Kalshi demo tickers when none are configured.

    Queries open markets for verified series (game + NYC weather + NBA
    points props), preferring volume, skipping near-settled quotes.
    """
    out: list[str] = []
    for series in ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME",
                   "KXNCAAWBGAME", "KXHIGHNY", "KXNBAPTS"):
        try:
            resp = client.get_markets(series_ticker=series, status="open", limit=100)
        except Exception:
            continue
        markets = resp.get("markets") or []

        def _vol(m):
            try:
                return float(m.get("volume_fp") or 0)
            except (TypeError, ValueError):
                return 0.0
        for m in sorted(markets, key=_vol, reverse=True)[:3]:
            tk = m.get("ticker")
            if not tk or tk in out:
                continue
            try:
                mid = float(m.get("yes_bid_dollars") or 0)  # coarse filter only
            except (TypeError, ValueError):
                mid = 0.0
            if 0.005 < mid < 0.995:
                out.append(tk)
        if len(out) >= cap:
            break
    out = out[:cap]
    if out:
        ledger.append("FINDING", {"auto_discovered_tickers": out,
                                  "note": "TRACKED_TICKERS var unset; discovered from open demo markets"})
    return out


WEATHER_CITIES = [
    ("New York", 40.7128, -74.0060, "KXHIGHNY"),   # series verified vs Kalshi docs
    ("Chicago", 41.8781, -87.6298, "KXHIGHCHI"),   # candidate series; empty tolerated
    ("Denver", 39.7392, -104.9903, "KXHIGHDEN"),   # candidate series; empty tolerated
]


def live_weather(client: KalshiDemoClient, ledger: Ledger,
                 limitations: list[str]) -> tuple[dict, str]:
    """NWS point forecasts (Tier A) vs Kalshi demo weather brackets.

    Stores one revision row per city per run (forecasts accumulate, so the
    revision-reaction study gains evidence every cycle). Bracket mids and
    the first market's rules text are surfaced verbatim for provenance.
    """
    from .unique_names import unique_name as _uq
    cities: list[dict] = []
    lines = ["Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo "
             "bracket prices. Settlement follows each contract's rules_primary (quoted below).",
             ""]
    rev_path = PROCESSED / _uq("data/processed/WEATHER_FORECASTS.jsonl")
    for name, lat, lon, series in WEATHER_CITIES:
        entry: dict[str, Any] = {"city": name, "series": series}
        try:
            data, prov = collectors.nws_forecast(lat, lon)
            ledger.log_data_fetch(prov)
            periods = (((data or {}).get("properties") or {}).get("periods") or [])
            daytime = [p.get("temperature") for p in periods
                       if isinstance(p.get("temperature"), (int, float)) and p.get("isDaytime")]
            highs = [p.get("temperature") for p in periods
                     if isinstance(p.get("temperature"), (int, float))]
            entry["forecast_high_f"] = max(daytime) if daytime else (highs[0] if highs else None)
            entry["forecast_source_url"] = prov.get("source_url")
            entry["retrieved_at"] = prov.get("retrieved_at")
            if entry["forecast_high_f"] is not None:
                PROCESSED.mkdir(parents=True, exist_ok=True)
                with rev_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({**entry}, sort_keys=True) + "\n")
        except Exception as exc:
            entry["forecast_error"] = str(exc)
            limitations.append(f"Weather forecast fetch failed for {name}: {exc}. Logged; continuing.")
        try:
            resp = client.get_markets(series_ticker=series, status="open", limit=50)
            mkts = resp.get("markets") or []
            brackets = []
            for m in mkts:
                def _f(k):
                    try:
                        return float(m.get(k))
                    except (TypeError, ValueError):
                        return None
                bid, ask = _f("yes_bid_dollars"), _f("yes_ask_dollars")
                mid = ((bid + ask) / 2 if (bid is not None and ask is not None and ask > 0)
                       else _f("last_price_dollars"))
                brackets.append({"ticker": m.get("ticker"), "title": m.get("title"),
                                 "mid": mid, "close_time": m.get("close_time")})
            entry["brackets"] = brackets
            if mkts:
                entry["rules_primary_excerpt"] = (mkts[0].get("rules_primary") or "")[:300]
        except Exception as exc:
            entry["brackets_error"] = str(exc)
        cities.append(entry)
        lines.append(f"### {name} ({series})")
        lines.append(f"- NWS forecast high: {entry.get('forecast_high_f')}°F "
                     f"(retrieved {entry.get('retrieved_at')}, {entry.get('forecast_source_url')})")
        for b in entry.get("brackets") or []:
            lines.append(f"- `{b['ticker']}` {b['title']}: ${b['mid']}")
        if entry.get("rules_primary_excerpt"):
            lines.append(f"- Rules (first bracket): {entry['rules_primary_excerpt']}")
        lines.append("")
    return {"mode": "live", "cities": cities,
            "forecasts_file": rev_path.name if rev_path.exists() else None}, "\n".join(lines)


PROP_SERIES = {"KXNBAPTS": "pts", "KXNBAREB": "reb", "KXNBAAST": "ast"}
PROP_STAT_WORDS = {"points": "pts", "rebounds": "reb", "assists": "ast"}


def _player_last10_logs(sport: str, team_id: str, athlete_id: str, player_name: str,
                        ledger: Ledger, summary_cache: dict, max_games: int = 10) -> list[dict]:
    """Last-N game lines for one player via schedule + boxscore summaries (Tier B)."""
    sched, prov = collectors.espn_team_schedule(sport, team_id)
    ledger.log_data_fetch(prov)
    finals = [r for r in collectors.parse_schedule(sched or {})
              if r["status"] == "STATUS_FINAL" and r["event_id"] and r["event_id"] != "None"]
    finals.sort(key=lambda r: r["date"], reverse=True)
    logs = []
    for row in finals[:max_games]:
        eid = row["event_id"]
        if eid not in summary_cache:
            data, prov2 = collectors.espn_game_summary(sport, eid)
            ledger.log_data_fetch(prov2)
            summary_cache[eid] = collectors.parse_summary_player_lines(data or {})
        line = summary_cache[eid].get(player_name)
        if line:
            logs.append(line)
    return logs


def live_props(settings: Settings, ledger: Ledger, client: KalshiDemoClient,
               scoreboards: dict, injuries: dict, limitations: list[str],
               daily_units_start: float = 0.0, max_evals: int = 24) -> tuple[list[dict], list[dict], list[dict], float]:
    """NBA player props: Kalshi ladder markets × ESPN last-10 logs × simulator.

    For each player+stat we evaluate the ladder rung nearest the player's
    median last-10 value (the economically relevant line), simulate P(over)
    with the Poisson-gamma prop model, and record the empirical clear-rate
    as the second estimator (disagreement = headline confidence). Bounded
    per run for API/time safety; every fetch is provenance-logged.
    """
    from .simulator import PlayerSeasonLine, simulate_player_prop
    from .strategies import build_daily_parlays
    from .models import price_parlay_copula
    from .analysis import pearson as _pearson
    now = datetime.now(timezone.utc)
    bankroll = settings.risk.bankroll_default_demo_units
    records: list[dict] = []
    props_out: list[dict] = []
    daily_units = daily_units_start

    nba = scoreboards.get("NBA") or {}
    # team_id -> roster {name: athlete_id}; player name -> team_id
    roster_cache: dict[str, dict] = {}
    player_team: dict[str, str] = {}
    team_names: dict[str, str] = {}
    for ev in nba.get("events") or []:
        comp = (ev.get("competitions") or [{}])[0]
        for c in comp.get("competitors") or []:
            t = c.get("team") or {}
            if t.get("id") and t.get("displayName"):
                team_names[str(t["id"])] = t["displayName"]
    for tid in list(team_names):
        data, prov = collectors.espn_roster("NBA", tid)
        ledger.log_data_fetch(prov)
        roster = collectors.parse_roster(data or {})
        roster_cache[tid] = roster
        for pname in roster:
            player_team.setdefault(pname, tid)
    if not roster_cache:
        limitations.append("NBA props: no rosters fetched (scoreboard had no NBA teams) — prop sims skipped this run.")
        return props_out, [], records, daily_units

    # Discover ladder markets per stat series.
    groups: dict[tuple[str, str], list[dict]] = {}
    for series, stat_key in PROP_SERIES.items():
        try:
            resp = client.get_markets(series_ticker=series, status="open", limit=200)
        except Exception as exc:
            limitations.append(f"Kalshi prop discovery failed for {series}: {exc}. Logged; continuing.")
            continue
        for m in resp.get("markets") or []:
            title = m.get("title") or ""
            if ": " not in title:
                continue
            player, rest = title.split(": ", 1)
            word = rest.split()[-1].lower() if rest.split() else ""
            if PROP_STAT_WORDS.get(word) != stat_key:
                continue
            def _f(k):
                try:
                    return float(m.get(k))
                except (TypeError, ValueError):
                    return None
            bid, ask = _f("yes_bid_dollars"), _f("yes_ask_dollars")
            mid = (bid + ask) / 2 if (bid is not None and ask is not None and ask > 0) else _f("last_price_dollars")
            if mid is None or mid < 0.02 or mid > 0.98:
                continue
            strike = _f("floor_strike")
            line = strike if strike is not None else None
            if line is None:
                continue
            groups.setdefault((player.strip(), stat_key), []).append({
                "ticker": m.get("ticker"), "event_ticker": m.get("event_ticker"),
                "line": line, "mid": mid,
                "spread": (ask - bid) if (bid is not None and ask is not None) else None,
                "open_interest": _f("open_interest_fp"), "title": title,
                "price_ranges": m.get("price_ranges")})

    summary_cache: dict = {}
    logs_by_player: dict[str, list[dict]] = {}
    evals_done = 0
    # Prioritise groups whose closest rung trades near 50c (the real main
    # lines) so the bounded evaluation budget reaches stars/mains first.
    ordered_groups = sorted(groups.items(),
                            key=lambda kv: min(abs(r["mid"] - 0.5) for r in kv[1]))
    for (player, stat_key), rungs in ordered_groups:
        if evals_done >= max_evals:
            break
        tid = player_team.get(player)
        if not tid:
            continue  # Kalshi lists some players not on tonight's rosters; skip, don't guess team
        if player not in logs_by_player:
            logs_by_player[player] = _player_last10_logs(
                "NBA", tid, roster_cache[tid].get(player, ""), player, ledger, summary_cache)
        logs = logs_by_player[player]
        values = [lg[stat_key.upper()] for lg in logs if lg.get(stat_key.upper()) is not None]
        if len(values) < 5:
            continue
        med = sorted(values)[len(values) // 2]
        rung = min(rungs, key=lambda r: abs(r["line"] - med))
        avg = lambda k: (sum(lg.get(k, 0.0) for lg in logs) / len(logs)) if logs else 0.0
        pl = PlayerSeasonLine(name=player, team=team_names.get(tid, ""), minutes_per_game=avg("MIN"),
                              pts_per_game=avg("PTS"), reb_per_game=avg("REB"), ast_per_game=avg("AST"))
        sim = simulate_player_prop(pl, stat_key, rung["line"], minutes=avg("MIN") or None,
                                   n_sims=3000, seed=abs(hash((player, stat_key, rung["line"]))) % 100000)
        sim_p = sim["p_over"]
        clears = sum(1 for v in values if v > rung["line"])
        clear_rate = clears / len(values)
        props_out.append({
            "player": player, "team": team_names.get(tid, ""), "stat": stat_key,
            "line": rung["line"], "last_n_values": values,
            "clears_last_10": clears, "clear_rate_last_10": clear_rate,
            "sim_p_over": round(sim_p, 4), "market_price": round(rung["mid"], 4),
            "ticker": rung["ticker"], "event_ticker": rung["event_ticker"],
            "ts_s": int(now.timestamp()), "ts": now.isoformat(),
            "logs": [{"date": lg.get("date"), "value": lg.get(stat_key.upper())} for lg in logs]})
        # evaluate best side (over vs under, by edge)
        mid = rung["mid"]
        if sim_p >= mid:
            side, p_side, mkt_side = "yes", sim_p, mid
        else:
            side, p_side, mkt_side = "no", 1 - sim_p, 1 - mid
        ctx = {"retrieved_at_iso": now.isoformat(), "provenance_ok": True,
               "edge": p_side - mkt_side,
               "ev_per_contract": _ev_per_contract(p_side, mkt_side, 10, settings.risk.kalshi_fee_rate),
               "estimator_disagreement": abs(sim_p - clear_rate),
               "spread_dollars": rung.get("spread"), "open_interest": rung.get("open_interest")}
        if injuries.get("status") == "ok":
            ctx["injury_status_known"] = True
        rec = _evaluate_opportunity(
            ledger=ledger, settings=settings, client=client,
            label=f"NBA PROP: {player} {stat_key} {rung['line']} ({rung['event_ticker']})",
            strategy_id="SH-PROP-9OF10-V1", family="NBA_PLAYER_PROP",
            ticker=rung["ticker"], side=side, p_model_side=p_side, market_p_side=mkt_side,
            price=round(mkt_side, 4), price_ranges=rung.get("price_ranges"),
            disagreement=abs(sim_p - clear_rate),
            confidence_tier=("HIGH_AGREEMENT" if abs(sim_p - clear_rate) <= 0.05 else
                             "MODERATE_AGREEMENT" if abs(sim_p - clear_rate) <= 0.15 else "LOW_AGREEMENT"),
            gate_ctx=ctx, as_of=now, mode="live", bankroll=bankroll, daily_units_used=daily_units)
        daily_units += rec.get("units") or 0.0
        records.append(rec)
        evals_done += 1

    # Parlay candidate scan: among tradable rungs (50c..92c), the rung with
    # the most last-10 clears — this is the "cleared 9 of last 10" pool the
    # daily parlay builder selects from (display/pool only; gate-evaluated
    # records above remain the median main lines).
    _cand_added = 0
    for (player, stat_key), rungs in ordered_groups:
        if _cand_added >= 10:
            break
        logs = logs_by_player.get(player) or []
        values = [lg[stat_key.upper()] for lg in logs if lg.get(stat_key.upper()) is not None]
        if len(values) < 10:
            continue
        tradable = [r for r in rungs if 0.50 <= r["mid"] <= 0.92]
        if not tradable:
            continue
        best_rung = max(tradable, key=lambda r: (sum(1 for v in values if v > r["line"]), -r["line"]))
        clears = sum(1 for v in values if v > best_rung["line"])
        if clears >= 9 and not any(p["player"] == player and p["stat"] == stat_key
                                   and p["line"] == best_rung["line"] for p in props_out):
            tid = player_team.get(player, "")
            avg = lambda k: (sum(lg.get(k, 0.0) for lg in logs) / len(logs)) if logs else 0.0
            pl = PlayerSeasonLine(name=player, team=team_names.get(tid, ""), minutes_per_game=avg("MIN"),
                                  pts_per_game=avg("PTS"), reb_per_game=avg("REB"), ast_per_game=avg("AST"))
            sim_c = simulate_player_prop(pl, stat_key, best_rung["line"], minutes=avg("MIN") or None,
                                         n_sims=2000, seed=abs(hash((player, stat_key, best_rung["line"], "cand"))) % 100000)
            props_out.append({
                "player": player, "team": team_names.get(tid, ""), "stat": stat_key,
                "line": best_rung["line"], "last_n_values": values,
                "clears_last_10": clears, "clear_rate_last_10": clears / len(values),
                "sim_p_over": round(sim_c["p_over"], 4), "market_price": round(best_rung["mid"], 4),
                "ticker": best_rung["ticker"], "event_ticker": best_rung["event_ticker"],
                "ts_s": int(now.timestamp()), "ts": now.isoformat(), "parlay_candidate": True,
                "logs": [{"date": lg.get("date"), "value": lg.get(stat_key.upper())} for lg in logs]})
            _cand_added += 1

    # Daily parlays: 9-of-10 legs, copula rho measured from shared-date hit co-movement.
    parlays = build_daily_parlays(
        [{**p, "last_n_values": p["last_n_values"]} for p in props_out])
    by_key = {(p["player"], p["stat"]): p for p in props_out}
    for par in parlays:
        legs = par["legs"]
        probs = [(l["sim_p_over"] if l["sim_p_over"] is not None else l["hit_rate"]) for l in legs]
        n = len(legs)
        corr = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        est = 0
        for i in range(n):
            for j in range(i + 1, n):
                pi = by_key.get((legs[i]["player"], legs[i]["stat"]))
                pj = by_key.get((legs[j]["player"], legs[j]["stat"]))
                rho = 0.15  # flagged fallback
                if pi and pj:
                    di = {e["date"]: (1 if e["value"] > legs[i]["line"] else 0) for e in pi.get("logs", [])}
                    dj = {e["date"]: (1 if e["value"] > legs[j]["line"] else 0) for e in pj.get("logs", [])}
                    shared = sorted(set(di) & set(dj))
                    if len(shared) >= 5:
                        r = _pearson([di[d] for d in shared], [dj[d] for d in shared])
                        if r is not None:
                            rho = max(-0.9, min(0.9, r)); est += 1
                corr[i][j] = corr[j][i] = rho
        if n:
            priced = price_parlay_copula(probs, corr, n_sims=8000, seed=77)
            par.update(priced)
            par["p_copula_adjacent"] = priced.get("p_copula")
            par["rho_assumption"] = (f"measured from shared-date hit co-movement ({est} pairs)" if est
                                     else "0.15 fallback off-diagonal (insufficient shared history)")
    return props_out, parlays, records, daily_units


EXIT_OK = 0
EXIT_BAD_INPUT = 2          # malformed --tickers: refuse before any API call
EXIT_NO_TICKERS_POLLED = 3  # live mode produced zero successful ticker polls

_TICKER_RE = re.compile(r"^[A-Z0-9][A-Z0-9._-]{0,127}$")


def normalize_tickers(raw: list[str] | None) -> list[str]:
    """Split, trim, de-duplicate and validate Kalshi tickers.

    Empty tokens (e.g. an unset ``${{ vars.TRACKED_TICKERS }}`` expanding to
    nothing, or stray commas/whitespace) are dropped and return ``[]`` so the
    caller falls back to discovery. Malformed tokens raise ``ValueError`` so
    that no request is ever built from bad input.
    """
    out: list[str] = []
    for chunk in raw or []:
        for tok in re.split(r"[\s,]+", str(chunk)):
            tok = tok.strip()
            if not tok:
                continue
            if not _TICKER_RE.match(tok):
                raise ValueError(f"invalid Kalshi ticker {tok!r}: expected [A-Z0-9._-], max 128 chars")
            if tok not in out:
                out.append(tok)
    return out


def poll_exit_code(requested: int, ok: int) -> int:
    """Exit status for a live run.  Zero successful polls is a failure, never a
    silent success; partial success still exits 0 (outputs are written) and is
    surfaced through the ::warning:: annotation printed by main()."""
    if requested > 0 and ok == 0:
        return EXIT_NO_TICKERS_POLLED
    if requested == 0:
        return EXIT_NO_TICKERS_POLLED
    return EXIT_OK


def run_live(settings: Settings, ledger: Ledger, client: KalshiDemoClient,
             tickers: list[str], limitations: list[str], flagged: list[str]) -> dict:
    now = datetime.now(timezone.utc)
    portfolio: dict[str, Any] = {"status": "not_checked"}
    if settings.kalshi.has_credentials:
        try:
            check = client.auth_check()
            ledger.append("AUTH_CHECK", {"ok": True,
                                         "balance_keys": list((check.get("balance") or {}).keys())})
            portfolio = {"status": "authenticated_read_only", "checked_at": check["checked_at"],
                         "balance": check.get("balance")}
        except Exception as exc:
            ledger.append("AUTH_CHECK", {"ok": False, "error": str(exc)})
            limitations.append(f"Kalshi demo auth check failed ({exc.__class__.__name__}): {exc}. "
                               "Continuing with public-data work only; no orders will be sent.")
            portfolio = {"status": "auth_failed", "error": str(exc)}
    else:
        limitations.append("KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in this environment — "
                           "read-only auth check skipped; public demo markets still collected. "
                           "Set repo secrets (see README) to enable authenticated checks/orders.")

    discovered = False
    if not tickers:
        tickers = discover_tickers(client, ledger)
        discovered = True
        if not tickers:
            limitations.append("No Kalshi tickers configured (TRACKED_TICKERS empty) and discovery "
                               "returned none; no market polls were made this run.")
    tracking_summary: dict[str, Any] = {}
    poll_ok = 0
    poll_failed: list[str] = []
    for ticker in tickers:
        try:
            res = poll_market_once(client, ticker, PROCESSED)
            poll_ok += 1
            jumps = enrich_jump_news(detect_jumps(read_series(series_path(PROCESSED, ticker))))
            tracking_summary[ticker] = {"stats": res["stats"], "jumps": jumps,
                                        "resolved": res["resolved"], "resolution": res["resolution"],
                                        "last_tick": res["tick"]}
            # A market result is a verified final only when the poll explicitly
            # reports resolution.  Order/fill eligibility is still checked by
            # _settle_record; a resolution alone cannot manufacture PnL.
            if res.get("resolved") and res.get("resolution") in ("yes", "no"):
                settled_ids = {e["payload"].get("pick_id") for e in ledger.entries
                               if e["type"] == "PICK_SETTLED"}
                for ev in ledger.evaluations():
                    if (ev.get("ticker") == ticker and ev.get("decision") == "TRADE"
                            and ev.get("pick_id") not in settled_ids):
                        _settle_record(ledger, ev, res["resolution"] == "yes", settings,
                                       outcome_evidence={
                                           "source": "Kalshi_demo_market_resolution",
                                           "ticker": ticker, "resolution": res["resolution"],
                                           "verified_final": True}, client=client)
        except Exception as exc:
            poll_failed.append(ticker)
            ledger.append("TRACKING_ERROR", {"ticker": ticker, "error": str(exc)})
            limitations.append(f"Live poll failed for {ticker}: {exc}. Logged; continuing.")

    # ESPN scoreboards today (Tier B) with provenance + official results feed
    fetches = []
    today_yyyymmdd = now.strftime("%Y%m%d")
    feed_path = PROCESSED / "OFFICIAL_RESULTS_FEED.csv"
    scoreboards: dict[str, Any] = {}
    for sport in ("NBA", "NFL", "NCAAF", "NCAAMB", "NCAWB"):
        try:
            data, prov = collectors.espn_scoreboard(sport, today_yyyymmdd)
            ledger.log_data_fetch(prov)
            scoreboards[sport] = data
            fetches.append({"sport": sport, "ok": data is not None,
                            "events": len(((data or {}).get("events") or [])),
                            "provenance": prov})
            append_finals_to_feed(sport, data, prov, feed_path)
        except Exception as exc:
            fetches.append({"sport": sport, "ok": False, "error": str(exc)})

    injuries = fetch_injuries_live(ledger, limitations)
    # Settle sealed picks from verified finals as soon as the feed updates.
    feed_rows_now = collectors.read_results_feed(feed_path)
    n_settled = settle_from_feed(ledger, settings, feed_rows_now, client=client)
    if n_settled:
        ledger.append("FINDING", {"settled_from_verified_finals": n_settled})
    projections, new_records = live_opportunities(
        settings, ledger, client, scoreboards, injuries, limitations)
    daily_so_far = sum(r.get("units") or 0.0 for r in new_records)
    try:
        props_out, parlays_out, prop_records, _du = live_props(
            settings, ledger, client, scoreboards, injuries, limitations,
            daily_units_start=daily_so_far)
    except Exception as exc:
        ledger.append("FINDING", {"live_props_error": str(exc)})
        limitations.append(f"Live props module failed ({exc.__class__.__name__}: {exc}). "
                           "Logged; full-game slate unaffected.")
        props_out, parlays_out, prop_records = [], [], []
    try:
        weather, weather_md = live_weather(client, ledger, limitations)
    except Exception as exc:
        weather, weather_md = {"mode": "live", "error": str(exc)}, weather_markdown_live(tracking_summary)
        limitations.append(f"Live weather module failed ({exc.__class__.__name__}: {exc}). Logged; continuing.")
    return {"records_new": new_records + prop_records, "projections": projections,
            "props": props_out, "parlays": parlays_out,
            "injuries": injuries,
            "weather_markdown": weather_md + "\n\n" + weather_markdown_live(tracking_summary),
            "weather": weather, "tracking": tracking_summary,
            "portfolio": portfolio, "espn_fetches": fetches,
            "poll_status": {"requested": len(tickers), "ok": poll_ok, "failed": poll_failed,
                            "discovered": discovered}}


def append_finals_to_feed(sport: str, data: Any, prov: dict, feed_path: Path) -> int:
    """One row per verified final: date, teams, final + quarter scores."""
    if not data:
        return 0
    rows = []
    for ev in data.get("events") or []:
        comp = (ev.get("competitions") or [{}])[0]
        status = ((comp.get("status") or {}).get("type") or {}).get("name", "")
        if status != "STATUS_FINAL":
            continue
        sides = {}
        for c in comp.get("competitors") or []:
            team = c.get("team") or {}
            scores = [ls.get("value") for ls in (c.get("linescores") or [])]
            sides[c.get("homeAway")] = {
                "name": team.get("displayName"), "total": c.get("score"),
                "quarters": scores, "abbr": team.get("abbreviation")}
        if "home" not in sides or "away" not in sides:
            continue
        h, a = sides["home"], sides["away"]
        def q(side, i):
            vals = side.get("quarters") or []
            return int(float(vals[i])) if i < len(vals) and vals[i] is not None else ""
        qs_h = [q(h, i) for i in range(4)]; qs_a = [q(a, i) for i in range(4)]
        rows.append({
            "date": (ev.get("date") or "")[:10], "sport": sport,
            "home_team": h["name"], "away_team": a["name"],
            "home_score": int(float(h["total"])), "away_score": int(float(a["total"])),
            "q1_home": qs_h[0], "q1_away": qs_a[0], "q2_home": qs_h[1], "q2_away": qs_a[1],
            "q3_home": qs_h[2], "q3_away": qs_a[2], "q4_home": qs_h[3], "q4_away": qs_a[3],
            "ot_home": "", "ot_away": "",
            "source_url": prov.get("source_url", ""), "retrieved_at": prov.get("retrieved_at", ""),
            "sha256": prov.get("sha256", ""), "verified_final": True})
    return collectors.append_results_feed(rows, feed_path)


KALSHI_GAME_SERIES = {"NBA": "KXNBAGAME", "NFL": "KXNFLGAME", "NCAAF": "KXNCAAFGAME",
                      "NCAAMB": "KXNCAAMBGAME", "NCAWB": "KXNCAAWBGAME"}


def _live_league_context(sport: str, feed_rows: list[dict]):
    from .models import LeagueContext
    rate, n = collectors.measured_home_win_rate(
        [r for r in feed_rows if r.get("sport") == sport] or feed_rows)
    football = sport in ("NFL", "NCAAF")
    if rate is None or n < 20:
        return LeagueContext(22.5 if football else 112.0, 13.5 if football else 12.0,
                             0.545 if football else 0.60,
                             f"DEFAULT prior (measured feed n={n} <20; pin updates as feed grows)"), rate, n
    return LeagueContext(22.5 if football else 112.0, 13.5 if football else 12.0, rate,
                         f"Measured from verified results feed (n={n} games)"), rate, n


def _kalshi_game_quote(client: KalshiDemoClient, sport: str, home_abbr: str,
                       away_abbr: str, cache: dict) -> dict | None:
    series = KALSHI_GAME_SERIES.get(sport)
    if not series:
        return None
    if series not in cache:
        try:
            resp = client.get_markets(series_ticker=series, status="open", limit=200)
            cache[series] = resp.get("markets") or []
        except Exception:
            cache[series] = []
    for m in cache[series]:
        # Skip markets already closed/expired (stale quotes near settlement
        # otherwise poison edge/EV with ~0.99 prints).
        ct = m.get("close_time") or m.get("latest_expiration_time") or ""
        if ct:
            try:
                from datetime import datetime as _dt
                if _dt.fromisoformat(ct.replace("Z", "+00:00")) <= datetime.now(timezone.utc):
                    continue
            except Exception:
                pass
        et = (m.get("event_ticker") or "").upper()
        tk = (m.get("ticker") or "").upper()
        if home_abbr.upper() in et and away_abbr.upper() in et:
            def _f(k):
                try:
                    return float(m.get(k))
                except (TypeError, ValueError):
                    return None
            bid, ask = _f("yes_bid_dollars"), _f("yes_ask_dollars")
            last = _f("last_price_dollars")
            mid = None
            if bid is not None and ask is not None and ask > 0:
                mid = (bid + ask) / 2
            elif last is not None:
                mid = last
            if mid is None or mid < 0.02 or mid > 0.98:
                continue  # near-settled/locked market: no tradable pre-event price
            is_home_side = tk.endswith("-" + home_abbr.upper())
            # price_dollars = matched market's own YES price (mid). The
            # economically relevant HOME price is p_home below; the SIDE
            # price for a NO bet is derived in live_opportunities.
            return {"ticker": m.get("ticker"), "p_home": mid if is_home_side else 1 - mid,
                    "price_dollars": mid,
                    "yes_bid": bid, "yes_ask": ask,
                    "spread_dollars": (ask - bid) if (bid is not None and ask is not None) else None,
                    "open_interest": _f("open_interest_fp"),
                    "price_ranges": m.get("price_ranges"),
                    "ts_s": int(time.time()), "ts": datetime.now(timezone.utc).isoformat()}
    return None


def _settled_calibration_rows(merged: list[dict]) -> tuple[list[float], list[float], list[int]]:
    """(model, market, outcome) triples for settled rows with complete inputs.

    Rows whose ``pnl`` is absent or null (unsettled / legacy) are skipped via
    ``_pnl`` instead of raising AttributeError, which crashed the live tracker.
    """
    mp: list[float] = []
    kp: list[float] = []
    oc: list[int] = []
    for r in merged:
        if _pnl(r).get("settled") and r.get("model_prob") is not None \
                and r.get("outcome_yes") is not None and r.get("market_prob") is not None:
            mp.append(r["model_prob"] if r.get("side") == "yes" else 1 - r["model_prob"])
            kp.append(r["market_prob"] if r.get("side") == "yes" else 1 - r["market_prob"])
            oc.append(1 if r["outcome_yes"] else 0)
    return mp, kp, oc


def live_opportunities(settings: Settings, ledger: Ledger, client: KalshiDemoClient,
                       scoreboards: dict, injuries: dict,
                       limitations: list[str]) -> tuple[list[dict], list[dict]]:
    """ESPN lines -> Estimators A+B -> Kalshi demo quote -> gates -> ledger."""
    from .models import TeamSeason
    now = datetime.now(timezone.utc)
    feed_rows = collectors.read_results_feed(PROCESSED / "OFFICIAL_RESULTS_FEED.csv")
    projections: list[dict] = []
    records: list[dict] = []
    bankroll = settings.risk.bankroll_default_demo_units
    quote_cache: dict = {}
    stats_cache: dict = {}      # team_id -> measured possession profile | None
    schedule_cache: dict = {}   # team_id -> parsed schedule rows
    arena_coords = collectors.load_arena_coords(DATA_DIR / "arena_coords.csv")
    daily_units = 0.0           # running daily risk (G10/day-cap input)

    def profile_for(line: dict) -> dict | None:
        """Measured shooting profile from ESPN team statistics (Tier B)."""
        tid = line.get("team_id") or ""
        if not tid:
            return None
        if tid not in stats_cache:
            data, prov = collectors.espn_team_statistics(line_sport, tid)
            ledger.log_data_fetch(prov)
            flat = collectors.parse_team_statistics(data or {})
            stats_cache[tid] = collectors.derive_possession_profile(flat)
        return stats_cache[tid]

    def schedule_rows_for(line: dict) -> list[dict]:
        tid = line.get("team_id") or ""
        if not tid:
            return []
        if tid not in schedule_cache:
            data, prov = collectors.espn_team_schedule(line_sport, tid)
            ledger.log_data_fetch(prov)
            schedule_cache[tid] = collectors.parse_schedule(data or {})
        return schedule_cache[tid]

    # Market-anchored prior weights from measured out-of-sample log-loss.
    from .models import logloss_blend_weights as _llw
    _merged = _merged_records(ledger, settings)
    _mp, _kp, _oc = _settled_calibration_rows(_merged)
    if len(_oc) >= 10:
        anchored_weights = _llw(_mp, _kp, _oc)
        anchored_weights["method"] = f"measured out-of-sample log-loss (n={len(_oc)} settled)"
    else:
        anchored_weights = {"w_model": 0.5, "w_market": 0.5,
                            "method": f"DEFAULT 50/50 prior (only n={len(_oc)} settled; "
                                      "replaced by measured log-loss weights at n>=10)"}
    retrieved_iso = now.isoformat()
    season = now.year if now.month >= 7 else now.year - 1

    for sport, data in scoreboards.items():
        if not data:
            continue
        standings, prov = collectors.espn_standings(sport, season)
        ledger.log_data_fetch(prov)
        lines = collectors.parse_espn_team_lines(standings or {}, sport)
        league, rate, n_feed = _live_league_context(sport, feed_rows)
        if not lines:
            limitations.append(f"{sport}: no team season lines parsed from ESPN standings "
                               "(schema/fields unavailable) — projections marked unavailable, "
                               "nothing fabricated. See Flagged for Review.")
            continue
        luck = luck_z_scores(
            [{"home": r["home_team"], "away": r["away_team"],
              "home_score": int(float(r["home_score"])), "away_score": int(float(r["away_score"]))}
             for r in feed_rows if r.get("home_score") not in (None, "")], league)
        for ev in data.get("events") or []:
            comp = (ev.get("competitions") or [{}])[0]
            _st = (((comp.get("status") or {}).get("type") or {}).get("name", ""))
            if _st not in ("", "STATUS_SCHEDULED"):
                # STATUS_IN_PROGRESS / FINAL / POST: no clean pre-game edge
                # exists (live prices near settlement poison EV/edge).
                continue
            sides = {}
            for c in comp.get("competitors") or []:
                t = c.get("team") or {}
                sides[c.get("homeAway")] = t
            ht, at = sides.get("home") or {}, sides.get("away") or {}
            hl = lines.get(ht.get("displayName") or "")
            al = lines.get(at.get("displayName") or "")
            if not hl or not al:
                continue
            line_sport = sport
            def _season(line, name):
                prof = profile_for(line) or {}
                return TeamSeason(name=name, games=line["games"],
                                  points_for_per_game=line["pf"], points_against_per_game=line["pa"],
                                  p_two_pt_make=prof.get("p_two_pt_make", line.get("p_two_pt_make", 0.0)),
                                  p_three_pt_make=prof.get("p_three_pt_make", line.get("p_three_pt_make", 0.0)),
                                  p_free_throw_trip_pts=prof.get("p_free_throw_trip_pts", line.get("p_free_throw_trip_pts", 0.0)),
                                  possessions_per_game=prof.get("possessions_per_game", line.get("possessions_per_game", 100.0)),
                                  drives_per_game=line.get("drives_per_game", 11.0),
                                  p_td_per_drive=line.get("p_td_per_drive", 0.0),
                                  p_fg_per_drive=line.get("p_fg_per_drive", 0.0))
            game_date = (ev.get("date") or now.isoformat())[:10]
            sim = simulate_game(_season(hl, hl["name"]), _season(al, al["name"]),
                                league, sport, n_sims=3000, seed=20261225)
            quote = _kalshi_game_quote(client, sport, ht.get("abbreviation") or "",
                                       at.get("abbreviation") or "", quote_cache)
            _sched = schedule_rows_for(hl) + schedule_rows_for(al)
            _seen = set(); _sched_rows = []
            for _row in _sched:
                _k = (_row["date"], _row["home_team"], _row["away_team"])
                if _k not in _seen and _row["home_team"] and _row["away_team"]:
                    _seen.add(_k); _sched_rows.append(
                        {"date": _row["date"], "home_team": _row["home_team"], "away_team": _row["away_team"]})
            rest = collectors.rest_diff(_sched_rows, arena_coords, hl["name"], al["name"],
                                        (ev.get("date") or now.isoformat())[:10]) if _sched_rows else {}
            label = f"{sport}: {al['name']} @ {hl['name']} ({game_date})"
            projections.append({
                "event_label": label, "sport": sport, "ticker": (quote or {}).get("ticker"),
                "p_home_a": round(sim["p_home_a"], 4), "p_home_b": round(sim["p_home_b"], 4),
                "disagreement": round(sim["disagreement"], 4),
                "confidence_tier": sim["confidence_tier"],
                "p_home_blend_underneath": round(sim["p_home_blend_underneath"], 4),
                "home_court_points_pinned": sim["home_court_points_pinned"],
                "luck_z_home": luck.get(hl["name"]), "luck_z_away": luck.get(al["name"]),
                "market": ({"p_home": quote["p_home"], "price_dollars": round(quote["p_home"], 4),
                            "ts_s": quote["ts_s"], "ts": quote["ts"],
                            "source": "Kalshi demo public market quote"} if quote else
                           {"p_home": None, "price_dollars": None, "ts_s": int(now.timestamp()),
                            "ts": now.isoformat(), "source": "no matching Kalshi demo game market found"}),
                "anchored_p_home": (round(anchored_weights["w_model"] * sim["p_home_blend_underneath"]
                                          + anchored_weights["w_market"] * quote["p_home"], 4)
                                    if quote else None),
                "anchored_weights": anchored_weights,
                "rest_travel": rest or None,
                "estimator_a": sim["estimator_a"], "estimator_b": sim["estimator_b"],
                "league_context": {"method": league.home_win_rate_method,
                                   "measured_home_win_rate": league.measured_home_win_rate,
                                   "feed_games": n_feed}})
            if not quote:
                continue
            p_home = sim["p_home_blend_underneath"]
            side = "yes" if p_home >= quote["p_home"] else "no"
            p_side = p_home if side == "yes" else 1 - p_home
            mkt_side = quote["p_home"] if side == "yes" else 1 - quote["p_home"]
            side_price = round(mkt_side, 4)  # cost of backing OUR side (YES home or NO home)
            ctx = {"retrieved_at_iso": retrieved_iso, "provenance_ok": True,
                   "edge": p_side - mkt_side,
                   "ev_per_contract": _ev_per_contract(p_side, side_price, 10,
                                                        settings.risk.kalshi_fee_rate),
                   "estimator_disagreement": sim["disagreement"],
                   "luck_z_home": luck.get(hl["name"]), "luck_z_away": luck.get(al["name"]),
                   "spread_dollars": quote.get("spread_dollars"),
                   "open_interest": quote.get("open_interest")}
            if sport == "NBA" and injuries.get("status") == "ok":
                ctx["injury_status_known"] = True
            if rest and rest.get("rest_diff_days") is not None:
                ctx["rest_diff_days"] = rest["rest_diff_days"]
                ctx["travel_miles_diff"] = rest.get("travel_miles_diff")
            rec = _evaluate_opportunity(
                ledger=ledger, settings=settings, client=client, label=label,
                strategy_id="SH-FULLGAME-FADE-BLEND-V1", family=f"{sport}_FULL_GAME",
                ticker=quote["ticker"], side=side, p_model_side=p_side,
                market_p_side=mkt_side, price=side_price,
                price_ranges=quote.get("price_ranges"),
                disagreement=sim["disagreement"], confidence_tier=sim["confidence_tier"],
                gate_ctx=ctx, as_of=now, mode="live", bankroll=bankroll, daily_units_used=daily_units)
            daily_units += rec.get("units") or 0.0
            records.append(rec)
    return projections, records


def enrich_jump_news(jumps: list[dict]) -> list[dict]:
    out = []
    for j in jumps:
        item = dict(j)
        item["news_search_url"] = google_news_search_url(
            f"{j.get('ticker')} Kalshi contract news")
        out.append(item)
    return out


def fetch_injuries_live(ledger: Ledger, limitations: list[str]) -> dict:
    raw_dir = DATA_DIR / "raw"
    result = collectors.fetch_nba_injury_pdf(raw_dir=raw_dir)
    if not result.get("ok"):
        limitations.append(f"NBA official injury PDF unavailable: {result.get('error')}. "
                           "Injuries surface will show the retrieval banner with this failure "
                           "rather than stale/guessed statuses (gate G07 -> NA/FAIL).")
        return {"status": "unavailable", "banner": "Official injury report could not be retrieved.",
                "revision_time": result.get("revision_time"),
                "retrieved_at": result.get("retrieved_at"),
                "source_url": collectors.NBA_INJURY_PDF_URL or "(not configured)",
                "error": result.get("error"), "status_changes": []}
    ledger.log_data_fetch({"nba_injury_pdf": result.get("provenance")})
    return {"status": "ok", "banner": "Official NBA injury report (Tier A).",
            "revision_time": result.get("revision_time"),
            "retrieved_at": result.get("retrieved_at"),
            "source_url": result["provenance"]["source_url"],
            "stored_path": result.get("stored_path"),
            "status_changes": [],  # filled by consecutive-report diff in refresh workflow
            "note": "Revision time = PDF retrieval time until PDF-internal timestamps are parsed."}


def weather_markdown_live(tracking: dict) -> str:
    lines = ["Live weather study accumulates: NWS forecasts per issue (api.weather.gov), "
             "settlement actuals, and Kalshi demo price ticks in data/processed/.",
             f"Tracked tickers this run: {', '.join(tracking.keys()) or '(none configured)'}."]
    return "\n".join(lines)


def tracking_markdown(tracking: dict) -> str:
    if not tracking or tracking.get("mode") == "sample_no_live_polls":
        return ("Sample mode: no live polls executed. Live mode polls configured Kalshi demo "
                "tickers, appends (price, epoch-seconds) ticks, flags ≥$0.10 moves within 15 "
                "minutes, and attaches news-search links to each jump.")
    lines = []
    for ticker, s in tracking.items():
        st = s.get("stats", {})
        lines.append(f"- `{ticker}`: ticks={st.get('ticks')}, span={st.get('span_seconds')}s, "
                     f"net change={st.get('net_change')}, mean |tick move|={st.get('mean_abs_tick_move')}, "
                     f"lag-1 autocorr of changes={st.get('lag1_autocorrelation_of_changes')} "
                     f"({st.get('autocorr_interpretation')}), resolved={s.get('resolved')} "
                     f"({s.get('resolution') or 'open'}). Jumps flagged: {len(s.get('jumps', []))}.")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Assemble + main
# ---------------------------------------------------------------------------
def build_context(settings: Settings, ledger: Ledger, mode: str, run_out: dict,
                  limitations: list[str], flagged: list[str]) -> dict:
    merged = _merged_records(ledger, settings)
    analysis = analyse_trades(merged)
    suggestions = generate_suggestions(analysis, merged)
    lessons = [
        "Rankings with <30 settled trades are noise-dominated; reports label them provisional.",
        "Rejections are logged with full gate reasoning — tomorrow's strategy data comes from today's NO_TRADEs.",
        "Any strategy change requires a new pre-registration version; frozen files are never edited.",
        "Estimator disagreement (not a blended rating) is the headline confidence signal.",
    ]
    if analysis.get("gate_pass_vs_win_correlation") is not None:
        lessons.append(f"Gate pass-fraction vs win correlation is currently "
                       f"{analysis['gate_pass_vs_win_correlation']} — gates must keep earning their keep.")
    questions = list(dict.fromkeys(
        [q for q in __import__("savehumanity.analysis", fromlist=["STANDING_QUESTIONS"]).STANDING_QUESTIONS]
        + data_driven_questions(analysis)))
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": mode.upper(),
        "mode_note": ("SYNTHETIC fixture data — pipeline mechanics verified; NOT real stats or real quotes."
                      if mode == "sample" else
                      "Live demo collection. Orders only if KALSHI_DEMO_LIVE=1 with credentials."),
        "records": merged,
        "analysis": analysis,
        "suggestions": suggestions,
        "lessons": lessons,
        "questions": questions,
        "ledger_verify": ledger.verify(),
        "projections": run_out.get("projections", []),
        "props": run_out.get("props", []),
        "parlays": run_out.get("parlays", []),
        "injuries": run_out.get("injuries", {}),
        "weather": run_out.get("weather", {}),
        "weather_markdown": run_out.get("weather_markdown", ""),
        "tracking": run_out.get("tracking", {}),
        "tracking_markdown": tracking_markdown(run_out.get("tracking", {})),
        "portfolio": run_out.get("portfolio", {"status": "n/a (sample mode)"}),
        "limitations": limitations,
        "flagged": flagged,
        "strategies": [s.preregistration() for s in DEFAULT_STRATEGIES],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SaveHumanity end-to-end pipeline")
    ap.add_argument("--mode", choices=["sample", "live"], default="sample")
    ap.add_argument("--tickers", nargs="*", default=[],
                    help="Kalshi demo tickers to poll (live mode)")
    ap.add_argument("--branch", default="main", help="Branch used in master links")
    args = ap.parse_args(argv)
    try:
        args.tickers = normalize_tickers(args.tickers)
    except ValueError as exc:
        print(f"live_status=BAD_INPUT error={exc}", file=sys.stderr)
        return EXIT_BAD_INPUT

    settings = Settings.from_env()
    ledger = Ledger(DATA_DIR)
    client = KalshiDemoClient(settings.kalshi)
    limitations: list[str] = []
    flagged: list[str] = [
        "Arena coordinates table (data/arena_coords.csv) uses approximate public-address "
        "geocodes — verify each arena before using travel gates for real stakes.",
        "Kalshi fee estimate uses the documented ~0.07·C·P·(1−P) formula APPROXIMATELY; "
        "verify against the live fee schedule (rounding to cents) before trusting penny EV.",
        "GitHub Actions cron is best-effort (delays/drops, minimum intervals) — '24/7' live "
        "tracking via Actions is poll-per-run, not a persistent socket; see limitations report.",
        "ESPN public API is Tier B (reputable but not league-official); official standings/stats "
        "PDFs should replace it where the league publishes them.",
    ]
    limitations += [
        "Kalshi fee EV uses the published ~0.07·C·P·(1−P) formula APPROXIMATELY (live schedule rounds to cents) — verify before trusting sub-cent edges.",
        "GitHub Actions cron is best-effort (delays/drops); '24/7 tracking' via Actions is poll-per-run checkpointing ticks to disk, not a persistent WebSocket. A persistent host gives true streaming.",
        "ESPN public API is Tier B provenance (reputable, not league-official); official league stats should progressively replace it. Every fetch records its tier.",
        "NBA injury-report PDFs: URL rotates (NBA_INJURY_PDF_URL), text extraction is heuristic without a PDF parser, and revision_time falls back to retrieval time until PDF-internal timestamps are parsed. G07 blocks blind betting on stale injury data.",
        "Arena coordinates are approximate public-address geocodes (verified=FALSE rows in data/arena_coords.csv); travel distances are estimates to be verified per arena.",
        "GitHub Projects board could not be provisioned from the build sandbox (gh build lacks `project`, token lacked secrets scope — HTTP 403 observed); GitHub Issues + docs/LIMITATIONS_AND_REVIEW_LOG.md coordination table is the fallback of record.",
        "Unique (<sha256-16>__name>) filenames apply to all content artifacts; tool-required entry-point names (index.html, workflow YAML, __init__.py) stay stable but are UID-registered in data/<uid>__FILE_REGISTRY.json.",
        "Live Estimator-B shooting splits default to a documented approximation when official splits are unavailable (flagged per-projection); football drive profile is derived from points/game.",
        "Kalshi demo order placement is runner-jurisdiction dependent: GitHub runners geolocated in Washington receive HTTP 403 (Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports...) while other runners fill identical orders (verified live 2026-12-25: 3 SENT, then a WA-runner run fully blocked). Logged as JURISDICTION_BLOCKED_LOGGED; no retry is attempted.",
    ]
    if args.mode == "sample":
        limitations.append("Sample mode run: all statistics/market prices are SYNTHETIC fixtures; "
                           "no network calls, no orders sent. Run --mode live for real collection.")
    try:
        freeze_preregistrations(DEFAULT_STRATEGIES, ROOT, ledger=ledger)
    except FileExistsError as exc:
        limitations.append(f"Pre-registration conflict: {exc}")
        flagged.append(str(exc))

    if args.mode == "sample":
        run_out = run_sample(settings, ledger, client, limitations, flagged)
    else:
        run_out = run_live(settings, ledger, client, args.tickers, limitations, flagged)

    ctx = build_context(settings, ledger, args.mode, run_out, limitations, flagged)
    paths = write_reports(ctx, ROOT)
    dash = write_dashboard_json(ctx, ROOT)
    csv_path = write_trades_csv(merged_records_for_csv(ledger, settings), DATA_DIR) \
        if hasattr(ledger, "evaluations") else None
    registry = write_registry(ROOT)
    master = write_master_links(ROOT, branch=args.branch)
    # second registry pass so the registry itself + master links are listed
    registry = write_registry(ROOT)

    print(f"mode={args.mode} evaluations={ctx['analysis']['total_evaluations']} "
          f"trades={ctx['analysis']['trades_placed']} settled={ctx['analysis']['settled']}")
    print(f"ledger_ok={ctx['ledger_verify']['ok']} entries={ctx['ledger_verify']['entries']}")
    for k, p in paths.items():
        print(f"report[{k}]={p.relative_to(ROOT)}")
    print(f"dashboard_json={dash.relative_to(ROOT)}")
    print(f"trade_log_csv={csv_path.relative_to(ROOT) if csv_path else 'n/a'}")
    print(f"registry={registry.relative_to(ROOT)}")
    print(f"master_links={master.relative_to(ROOT)}")
    if args.mode == "live":
        ps = run_out.get("poll_status", {})
        requested, ok = ps.get("requested", 0), ps.get("ok", 0)
        code = poll_exit_code(requested, ok)
        if code != EXIT_OK:
            print(f"live_status=NO_TICKERS_POLLED requested={requested} ok={ok} "
                  f"failed={','.join(ps.get('failed', [])) or '-'}")
            print("::error title=live tracker::no Kalshi ticker was polled successfully")
        elif ps.get("failed"):
            print(f"live_status=PARTIAL requested={requested} ok={ok} "
                  f"failed={','.join(ps['failed'])}")
            print(f"::warning title=live tracker::{len(ps['failed'])} of {requested} ticker polls failed")
        else:
            print(f"live_status=OK requested={requested} ok={ok}")
        return code
    return EXIT_OK


def merged_records_for_csv(ledger: Ledger, settings: Settings) -> list[dict]:
    return _merged_records(ledger, settings)


if __name__ == "__main__":
    sys.exit(main())
