"""End-to-end evaluation pipeline.

For each candidate (one event hypothesis):
  1. run the two independent estimators (games) or sim-vs-market (props)
  2. run Monte Carlo simulation
  3. build the 10-gate context and evaluate gates (reasoning for accept
     AND reject is always produced)
  4. if (and only if) gates allow AND execution is enabled, place a DEMO
     order with a deterministic idempotency key (reruns cannot duplicate)
  5. seal the pick in the hash-chained ledger BEFORE tip where applicable
  6. persist gate report (SQLite) + ledger records (full audit trail)

The pipeline never trades on missing data: absence flows into gate
failures with explicit reasons.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from .. import simulation as sim
from ..config import Config
from ..estimators import estimate_game
from ..gates import evaluate_gates
from ..models import Candidate
from ..staking import size_order
from ..stats_math import clamp, devig_two_way


@dataclass
class Decision:
    candidate_id: str
    strategy_id: str
    event_kind: str
    description: str
    ticker: str | None
    side: str | None
    prob_model: float | None
    prob_market_devigged: float | None
    disagreement: float | None
    sim_details: dict = field(default_factory=dict)
    estimator_details: dict = field(default_factory=dict)
    gate_report: dict | None = None
    allows_trade: bool = False
    order: dict | None = None          # SizedOrder dict when sized
    execution: dict | None = None      # demo order result / skipped reason
    reasoning: str = ""


def _devigged_market_prob(c: Candidate) -> float | None:
    """De-vigged P(yes) for the candidate's market."""
    if c.market_yes_price is None:
        return None
    p_yes = c.market_yes_price
    p_no = c.market_no_price if c.market_no_price is not None else 1.0 - p_yes
    try:
        dy, _dn = devig_two_way(p_yes, p_no)
        return dy
    except ValueError:
        return None


def _freshness_hours(context: dict) -> float | None:
    return context.get("data_age_h")


def build_gate_context(c: Candidate, decision_prob: float, market_devig: float | None,
                       disagreement: float | None, sim_se: float | None, n_sims: int,
                       ev_per_dollar: float, base_ctx: dict) -> dict:
    ctx = dict(base_ctx)
    ctx.update({
        "candidate_id": c.candidate_id,
        "strategy_id": c.strategy_id,
        "ticker": c.ticker,
        "side": c.side,
        "event_kind": c.event_kind,
        "prob_model": decision_prob,
        "disagreement": disagreement,
        "sim_se": sim_se,
        "n_sims": n_sims,
        "edge_after_costs": ev_per_dollar,
        "prob_market_pair": market_devig,
    })
    return ctx


def evaluate_candidate(c: Candidate, cfg: Config, base_ctx: dict, *,
                       home_win_rate: float | None = None, margin_sd: float | None = None,
                       oos_blend_weight: float | None = None,
                       oos_records: list[tuple[float, bool]] | None = None,
                       market_logloss: float | None = None,
                       player_values: dict[str, float] | None = None,
                       n_sims: int = 4000, seed: int = 20261225) -> Decision:
    """Pure evaluation (no execution). Returns the full Decision record."""
    market_devig = _devigged_market_prob(c)
    sim_details: dict = {}
    est_details: dict = {}
    prob_model: float | None = None
    disagreement: float | None = None
    sim_se: float | None = None

    if c.event_kind == "game" and c.home is not None and c.away is not None:
        if home_win_rate is None or margin_sd is None:
            raise ValueError("game candidates require measured home_win_rate and margin_sd")
        gp = estimate_game(c.home, c.away, home_win_rate=home_win_rate, margin_sd=margin_sd,
                           market_prob_home=market_devig, oos_blend_weight=oos_blend_weight)
        est_details = {
            "headline_disagreement": gp.disagreement,
            "estimator_a": {"prob_home_win": gp.est_a.prob_home_win, "expected_margin": gp.est_a.expected_margin, "details": gp.est_a.details},
            "estimator_b": {"prob_home_win": gp.est_b.prob_home_win, "expected_margin": gp.est_b.expected_margin, "details": gp.est_b.details},
            "blend_prob_home_win_underneath": gp.blend_prob_home_win,
            "blend_measured_oos": gp.blend_measured,
            "home_court_points_pinned": gp.home_court_points,
            "luck_z": gp.luck_z,
        }
        gs = sim.simulate_game(c.home, c.away, home_court_points=gp.home_court_points,
                               n_sims=n_sims, seed=seed,
                               injuries_home=c.injuries.get("home", []),
                               injuries_away=c.injuries.get("away", []),
                               player_values=player_values or {})
        sim_details = {"prob_home_win_sim": gs.prob_home_win, "prob_home_win_se": gs.prob_home_win_se,
                       "mean_margin": gs.mean_margin, "margin_sd_sim": gs.margin_sd_sim,
                       "mean_home_score": gs.mean_home_score, "mean_away_score": gs.mean_away_score,
                       "quarter_win_prob_home": gs.quarter_win_prob_home, "n_sims": gs.n_sims, "seed": gs.seed,
                       "injury_note": "in-game WP by quarter under current injury scenario; "
                                      "compare with no-injury run for swing"}
        prob_model = gs.prob_home_win if c.side == "yes" else 1.0 - gs.prob_home_win
        # side semantics: for game markets 'yes' = home team wins (documented
        # mapping assumption, verified per-series before any real mapping use)
        disagreement = gp.disagreement
        sim_se = gs.prob_home_win_se
        base_ctx.setdefault("luck_z_max_abs", max([abs(v) for v in gp.luck_z.values() if v is not None], default=None))
        # strategy leans on flagged team iff its side is the flagged team itself
        flagged = [t for t, z in gp.luck_z.items() if z is not None and abs(z) > 2.0]
        base_ctx.setdefault("strategy_leans_on_flagged_team",
                            bool(flagged) and c.home.team in flagged and c.side == "yes")

    elif c.event_kind == "player_prop" and c.player is not None and c.prop_line is not None:
        inj_status = None
        for entries in c.injuries.values():
            for e in entries:
                if e.player.lower() == c.player.player.lower():
                    inj_status = e.status
        # Two independent prop estimators: A = recent-form window (last 10),
        # B = long-window baseline (full supplied log). Their disagreement
        # is the gated headline; sim-vs-market gap is edge information,
        # printed separately and NOT gated (gating on it would punish the
        # very edge the strategy seeks).
        ps_a = sim.simulate_prop(c.player, c.prop_line, n_sims=n_sims, seed=seed,
                                 injury_status=inj_status, window=10)
        ps_b = sim.simulate_prop(c.player, c.prop_line, n_sims=n_sims, seed=seed + 1,
                                 injury_status=inj_status, window=len(c.player.points))
        ps = ps_a
        sim_details = {"prob_over_sim": ps.prob_over, "prob_over_se": ps.prob_over_se,
                       "mean_points": ps.mean_points, "mean_minutes": ps.mean_minutes,
                       "hits_last10_vs_line": sim.hits_in_last(c.player, c.prop_line, 10),
                       "clear_rate_last10": sim.clear_rate_last10(c.player, c.prop_line),
                       "n_sims": ps.n_sims, "seed": ps.seed, "injury_status": inj_status}
        prob_model = ps_a.prob_over if c.side == "yes" else 1.0 - ps_a.prob_over
        prob_b = ps_b.prob_over if c.side == "yes" else 1.0 - ps_b.prob_over
        sim_se = ps_a.prob_over_se
        disagreement = abs(prob_model - prob_b)
        if inj_status and inj_status.lower().startswith("out"):
            # An Out player cannot be bet over: injury not "accounted" for trading.
            base_ctx["injuries_accounted"] = False
        mkt_side = market_devig if (market_devig is None or c.side == "yes") else 1 - market_devig
        est_details = {
            "estimator_a_recent_form_prob": prob_model,
            "estimator_b_long_window_prob": prob_b,
            "headline_disagreement": disagreement,
            "sim_vs_market_gap_not_gated": (abs(prob_model - mkt_side) if mkt_side is not None else None),
            "note": "A=last-10 form sim, B=full-log baseline sim; blend underneath = mean(A,B). "
                    "Short logs make A≈B by construction (flagged in limitations).",
            "blend_prob_underneath": (prob_model + prob_b) / 2.0,
        }

    elif c.event_kind == "weather":
        # Weather candidates must supply model prob via context (NWS-derived
        # probability computed by the weather strategy module caller).
        prob_model = c.context.get("prob_model")
        sim_se = c.context.get("sim_se")
        disagreement = c.context.get("disagreement")
        sim_details = dict(c.context.get("sim_details", {}))
        est_details = dict(c.context.get("estimator_details", {}))

    else:
        # Unknown/unbuildable candidate: prob stays None -> gates fail closed.
        sim_details = {"error": "candidate lacks inputs for its event_kind"}

    # executable price for our side
    price = (c.market_yes_price if c.side == "yes" else c.market_no_price)
    spread = 0.02  # placeholder overwritten by base_ctx when real quotes exist
    if c.market_yes_price is not None and c.market_no_price is not None:
        spread = max(0.0, (c.market_yes_price + c.market_no_price) - 1.0)

    sized = None
    ev_pd = -1.0
    if prob_model is not None and price is not None and 0 < price < 1:
        sized = size_order(prob_model=prob_model, price=price, pass_fraction=0.0,
                           disagreement=disagreement or 0.5, spread=spread, cfg=cfg)
        ev_pd = sized.ev_per_dollar

    ctx = build_gate_context(
        c, prob_model or 0.0, market_devig, disagreement, sim_se, n_sims, ev_pd,
        {**base_ctx,
         "oos_n": len(oos_records or []),
         "oos_logloss": _logloss_of(oos_records),
         "market_logloss": market_logloss,
         "spread": spread,
         "price_ok": price is not None and 0.02 <= price <= 0.98,
         })
    report = evaluate_gates(ctx, cfg)

    # re-size with the true pass fraction (confidence ladder input)
    order_dict = None
    if sized is not None and price is not None:
        sized = size_order(prob_model=prob_model, price=price,
                           pass_fraction=report.pass_fraction,
                           disagreement=disagreement or 0.5, spread=spread, cfg=cfg)
        order_dict = vars(sized) | {"unit_usd": cfg.unit_usd}

    allows = report.allows_trade(cfg.gate_pass_threshold)
    failed = [r.gate_id for r in report.results if not r.passed]
    reasoning = (
        f"{'ACCEPT' if allows else 'REJECT'}: {report.passed_count}/{len(report.results)} gates passed "
        f"(pass_fraction={report.pass_fraction:.2f}, threshold={cfg.gate_pass_threshold}); "
        f"failed gates: {failed or 'none'}. "
        f"Model prob={prob_model}, market de-vigged={market_devig}, disagreement={disagreement}. "
        + (sized.sizing_reason if sized else "No sizing (missing prob/price).")
    )
    return Decision(
        candidate_id=c.candidate_id, strategy_id=c.strategy_id, event_kind=c.event_kind,
        description=c.description, ticker=c.ticker, side=c.side,
        prob_model=prob_model, prob_market_devigged=market_devig,
        disagreement=disagreement, sim_details=sim_details, estimator_details=est_details,
        gate_report=report.to_dict(), allows_trade=allows, order=order_dict,
        reasoning=reasoning,
    )


def _logloss_of(records: list[tuple[float, bool]] | None) -> float | None:
    if not records:
        return None
    from ..stats_math import log_loss
    return sum(log_loss(p, y) for p, y in records) / len(records)


def deterministic_client_order_id(decision: Decision, seal_hash: str = "") -> str:
    """Restart-safe idempotency: same decision -> same client_order_id,
    so a crash+rerun returns the original order instead of double-filling."""
    key = f"{decision.candidate_id}|{decision.strategy_id}|{decision.ticker}|{decision.side}|{seal_hash}"
    return hashlib.sha256(key.encode()).hexdigest()[:32]


def execute_decision(decision: Decision, cfg: Config, client, store, ledger: LedgerLike,
                     *, seal_hash: str = "", now_iso: str) -> Decision:
    """Execute a gated decision on the DEMO account (or record why not)."""
    if not decision.allows_trade:
        decision.execution = {"placed": False,
                              "reason": "Validation gates did not pass; no order sent. " + decision.reasoning}
        return decision
    if not cfg.execute:
        decision.execution = {"placed": False,
                              "mode": "evaluate-only (SH_EXECUTE=0)",
                              "reason": "Gates passed but execution disabled by config; decision logged only."}
        return decision
    if decision.ticker is None or decision.order is None or decision.order.get("contracts", 0) <= 0:
        decision.execution = {"placed": False, "reason": "No ticker or zero contracts sized."}
        return decision
    coid = deterministic_client_order_id(decision, seal_hash)
    existing = store.order_seen(coid)
    if existing:
        decision.execution = {"placed": False, "duplicate_prevented": True,
                              "client_order_id": coid, "existing": existing}
        ledger.append("duplicate_order_prevented", {"client_order_id": coid,
                                                    "candidate_id": decision.candidate_id})
        return decision
    price = decision.order["price"]
    book_side_outcome = decision.side or "yes"
    resp = client.create_order_v2(
        ticker=decision.ticker, outcome_side=book_side_outcome, action="buy",
        price_dollars=price, count=float(decision.order["contracts"]), client_order_id=coid)
    store.record_order(coid, decision.ticker, book_side_outcome, price,
                       float(decision.order["contracts"]), "placed", _safe_json(resp), now_iso)
    decision.execution = {"placed": True, "demo": True, "client_order_id": coid, "response": resp}
    ledger.append("order_placed", {
        "candidate_id": decision.candidate_id, "strategy_id": decision.strategy_id,
        "ticker": decision.ticker, "side": decision.side, "price": price,
        "contracts": decision.order["contracts"], "client_order_id": coid,
        "response": resp, "reasoning": decision.reasoning,
        "prob_model": decision.prob_model,
    }, recorded_at=now_iso)
    return decision


class LedgerLike:  # typing shim (avoids circular import in annotations)
    pass


def _safe_json(obj) -> str:
    import json
    return json.dumps(obj, default=str)[:8000]
