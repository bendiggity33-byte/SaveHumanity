"""End-to-end engine: evaluate -> gates -> sizing -> ledger -> (demo) execute -> settle.

Flow per candidate event:
  1. Two independent estimators + market prior -> final prob, disagreement headline.
  2. Ten validation gates. Trade allowed iff >=75% pass (8/10 integer gates).
  3. Publish pick hash to the tamper-evident ledger BEFORE tip (pre-game).
  4. If executing and credentials/connectivity exist: POST to Kalshi DEMO with
     a stable client_order_id; the SQLite idempotency_key makes duplicates
     impossible even across retries/process restarts.
  5. If demo execution is unavailable (no secrets in this environment, or a
     transport failure): record as PAPER with the failure logged — never
     claimed as a placed trade — and continue with other work.
  6. Settlement only from verified official finals (or Kalshi resolution).
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from .config import REPO_ROOT, Settings
from .estimators import blend_with_market_prior, confidence_tier, units_for_bet, expected_value
from .gates import evaluate_gates
from .kalshi_client import KalshiDemoClient, KalshiError
from .preregistration import preregister
from .simulation import PROFILES, TeamInput, simulate_matchup
from .store import Store


def evaluations_path():
    p = REPO_ROOT / "data" / "evaluations.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def log_evaluation(record: dict):
    with open(evaluations_path(), "a") as f:
        f.write(json.dumps({**record, "logged_at": time.time()}) + "\n")


def settled_history_for_prior(store: Store):
    hist = []
    for t in store.all_trades():
        if t.get("outcome") and t.get("model_prob") is not None and t.get("market_prob") is not None:
            hist.append({"model_prob": t["model_prob"], "market_prob": t["market_prob"],
                         "outcome": 1 if t["outcome"] == "win" else 0})
    return hist


def evaluate_matchup(store: Store, settings: Settings, *, home: TeamInput, away: TeamInput,
                     sport: str, game_id: str, game_date: str,
                     market_home_prob: float, market_price_cents: float,
                     spread_cents: float, has_orderbook: bool = True,
                     inputs_fetched_at_ts: float, sources: list,
                     side_team: str | None = None, rest_and_travel=None,
                     injury_away=None, injury_home=None, strategy="STRAT-NBA-ML-001",
                     event_type="sports_moneyline", ticker="DEMO-TICKER",
                     execute=False, client: KalshiDemoClient | None = None,
                     n_sims=None):
    """Returns a full evaluation record dict (also logged durably)."""
    preregister(strategy)  # frozen before first bet; raises if terms changed
    sim = simulate_matchup(home, away, n_sims=n_sims or settings.sim_games, game_id=game_id,
                           home_win_rate=None)
    # side selection: default side = home; prob from home-team perspective
    side_team = side_team or home.name
    home_side = (side_team == home.name)
    p_a = sim.estimator_a_home_prob if home_side else 1 - sim.estimator_a_home_prob
    p_b = sim.home_win_prob if home_side else 1 - sim.home_win_prob
    model_prob = sim.blended_home_prob if home_side else 1 - sim.blended_home_prob
    prior = blend_with_market_prior(model_prob, market_home_prob if home_side else 1 - market_home_prob,
                                    settled_history_for_prior(store))
    final_prob = prior["final_prob"]
    price = market_price_cents
    ev_c = expected_value(final_prob, price)
    edge = final_prob - price / 100.0
    disagreement = abs(p_a - p_b)
    sizing = units_for_bet(prob=final_prob, price_cents=price, disagreement=disagreement,
                           unit_fraction=settings.unit_fraction, max_units=settings.max_units_per_bet)
    ev_input = {
        "sport": sport, "evaluated_at_ts": time.time(),
        "inputs_fetched_at_ts": inputs_fetched_at_ts, "sources": sources,
        "estimator_a": p_a, "estimator_b": p_b, "model_prob": model_prob,
        "market_prob": market_home_prob if home_side else 1 - market_home_prob,
        "final_prob": final_prob, "price_cents": price, "ev_cents": ev_c,
        "spread_cents": spread_cents, "has_orderbook": has_orderbook,
        "calibrated": prior["calibrated"],
        "home": {"name": home.name, "games_played": home.games_played, "luck_z": round(home.luck_z(), 3),
                 "injury_status_list": injury_home or []},
        "away": {"name": away.name, "games_played": away.games_played, "luck_z": round(away.luck_z(), 3),
                 "injury_status_list": injury_away or []},
        "rest_and_travel": rest_and_travel,
    }
    gate_out = evaluate_gates(ev_input)
    tier = confidence_tier(disagreement, edge)
    reasoning = (
        f"Estimator A (ratings, pinned HCA {sim.hca_margin:.1f}pts from measured {sim.home_win_rate_used:.1%} "
        f"home-win rate) = {p_a:.3f}. Estimator B (Monte Carlo, {sim.n_sims} sims, seed {sim.seed}) = {p_b:.3f}. "
        f"HEADLINE disagreement = {disagreement:.3f} (confidence tier {tier}). "
        f"Blend underneath = {model_prob:.3f}; market-anchored prior final = {final_prob:.3f} "
        f"(weight on model {prior['weight_on_model']:.2f}, calibrated={prior['calibrated']}, n={prior['n_history']}). "
        f"Market prob {ev_input['market_prob']:.3f} at {price:.0f}¢ -> edge {edge:+.3f}, EV {ev_c:+.2f}¢. "
        f"Sizing: {sizing['units']} units (1u = {settings.unit_fraction:.0%} bankroll = ${settings.unit_cents/100:.2f}). "
        f"Gates: {gate_out['passed']}/{gate_out['total']} passed "
        f"({', '.join(g['gate']+('✓' if g['pass'] else '✗') for g in gate_out['gates'])}); "
        f"threshold 75% -> {'ALLOWED' if gate_out['allowed'] else 'REJECTED'}."
    )
    record = {
        "kind": "matchup_evaluation", "sport": sport, "game_id": game_id, "game_date": game_date,
        "home": home.name, "away": away.name, "side_team": side_team, "ticker": ticker,
        "strategy": strategy, "event_type": event_type,
        "estimator_a": p_a, "estimator_b": p_b, "disagreement": disagreement,
        "model_prob": model_prob, "market_prob": ev_input["market_prob"],
        "final_prob": final_prob, "price_cents": price, "edge": edge, "ev_cents": ev_c,
        "confidence_tier": tier, "sizing": sizing, "gates": gate_out,
        "sim": {"expected_home": sim.expected_home, "expected_away": sim.expected_away,
                "home_win_rate_used": sim.home_win_rate_used, "hca_margin": sim.hca_margin},
        "reasoning": reasoning, "executed": False, "status": "rejected_gates" if not gate_out["allowed"] else "approved_not_executed",
    }
    # Tamper-evident ledger: publish pick hash BEFORE tip whenever gates allow.
    if gate_out["allowed"]:
        pick = {"ticker": ticker, "side_team": side_team, "final_prob": round(final_prob, 6),
                "price_cents": price, "units": sizing["units"], "game_id": game_id,
                "strategy": strategy, "reasoning_sha256": hashlib.sha256(reasoning.encode()).hexdigest()}
        entry = store.ledger_append("pick_published", ref=f"{game_id}:{ticker}", payload=pick)
        record["ledger_hash"] = entry["hash"]
        record["ledger_ts"] = entry["ts"]
    if gate_out["allowed"] and sizing["units"] > 0 and execute:
        record = _execute(store, settings, record, client=client)
    log_evaluation(record)
    return record


def _execute(store, settings, record, client=None):
    ticker = record["ticker"]
    price = record["price_cents"]
    contracts = max(1, round(record["sizing"]["units"] * settings.unit_cents / max(price, 1)))
    idem = hashlib.sha256(json.dumps({
        "ticker": ticker, "game_id": record["game_id"], "side": record["side_team"],
        "strategy": record["strategy"], "price": price, "contracts": contracts,
    }, sort_keys=True).encode()).hexdigest()
    if store.trade_exists(idem):
        record["status"] = "duplicate_prevented"
        record["reasoning"] += " Duplicate order prevented by idempotency key."
        return record
    client = client or KalshiDemoClient(settings)
    client_order_id = KalshiDemoClient.client_order_id(idem)
    try:
        resp = client.place_order(ticker=ticker, side="yes", action="buy", count=contracts,
                                  yes_price_cents=int(round(price)), idempotency_key=idem)
        order_id = (resp.get("order") or {}).get("order_id") or resp.get("order_id") or ""
        tid = store.insert_trade(
            idempotency_key=idem, client_order_id=client_order_id, ticker=ticker,
            event_type=record["event_type"], sport=record["sport"], strategy=record["strategy"],
            side="yes", action="buy", price_cents=price, count=contracts,
            units=record["sizing"]["units"], status="placed", kalshi_order_id=str(order_id),
            response=resp, reasoning=record["reasoning"] + f" [game_id={record['game_id']} side_team={record['side_team']}]",
            gates=record["gates"], model_prob=record["final_prob"],
            market_prob=record["market_prob"], edge=record["edge"],
            estimator_a=record["estimator_a"], estimator_b=record["estimator_b"],
            disagreement=record["disagreement"])
        record.update({"executed": True, "status": "placed", "trade_id": tid, "kalshi_response": resp})
    except Exception as e:  # connection/auth failure: log, continue other work
        record["status"] = "execution_failed"
        record["execution_error"] = f"{type(e).__name__}: {e}"
        record["reasoning"] += f" Demo execution failed and was logged (paper candidate retained): {e}"
        log_evaluation({"kind": "execution_failure", **record})
    return record


def record_paper_trade(store, settings, record):
    """Local (no-Kalshi) accounting so ROI/settlement math is exercised honestly
    as PAPER, never mislabeled as a placed demo trade."""
    if not record["gates"]["allowed"] or record["sizing"]["units"] <= 0:
        return None
    price = record["price_cents"]
    contracts = max(1, round(record["sizing"]["units"] * settings.unit_cents / max(price, 1)))
    idem = "paper-" + hashlib.sha256(json.dumps({
        "ticker": record["ticker"], "game_id": record["game_id"], "side": record["side_team"],
        "strategy": record["strategy"], "price": price, "contracts": contracts}, sort_keys=True).encode()).hexdigest()[:40]
    if store.trade_exists(idem):
        return None
    tid = store.insert_trade(
        idempotency_key=idem, client_order_id="paper", ticker=record["ticker"],
        event_type=record["event_type"], sport=record["sport"], strategy=record["strategy"],
        side="yes", action="buy", price_cents=price, count=contracts,
        units=record["sizing"]["units"], status="paper",
        kalshi_order_id="", response={"paper": True, "note": "no Kalshi demo execution in this environment"},
        reasoning=record["reasoning"] + f" [game_id={record['game_id']} side_team={record['side_team']}]",
        gates=record["gates"], model_prob=record["final_prob"], market_prob=record["market_prob"],
        edge=record["edge"], estimator_a=record["estimator_a"], estimator_b=record["estimator_b"],
        disagreement=record["disagreement"])
    return tid


def settle_from_finals(store: Store):
    """Settle open/paper trades whose game has a VERIFIED final. Returns count."""
    import re
    finals = {f["game_id"]: f for f in store.finals()}
    settled = 0
    for t in store.open_trades():
        # Machine-readable suffix appended at placement:
        #   [game_id=<id> side_team=<name possibly containing spaces>]
        reasoning = t.get("reasoning") or ""
        m_gid = re.search(r"game_id=([^\s\]]+)", reasoning)
        m_side = re.search(r"side_team=(.+?)\]\s*$", reasoning) or re.search(r"side_team=(.+?)(?:\]|$)", reasoning)
        gid = m_gid.group(1) if m_gid else None
        side_team = m_side.group(1).strip() if m_side else None
        fin = finals.get(gid)
        if not fin or fin.get("status") != "final" or fin.get("home_score") is None:
            continue
        winner = fin["home_team"] if fin["home_score"] > fin["away_score"] else fin["away_team"]
        won = (winner == side_team)
        stake = t["price_cents"] * t["count"]
        pnl = ((100 - t["price_cents"]) * t["count"]) if won else -stake
        roi = pnl / stake if stake else 0.0
        outcome = "win" if won else "lose"
        exit_reasoning = (f"Settled from verified final {fin['game_id']}: {fin['away_team']} {fin['away_score']} @ "
                          f"{fin['home_team']} {fin['home_score']} (source {fin['source']}). "
                          f"Selected {side_team}; winner {winner} -> {outcome.upper()}. "
                          f"PNL {pnl:+.0f}¢ on {stake:.0f}¢ stake.")
        store.settle_trade(t["id"], outcome, pnl, roi, exit_reasoning)
        store.ledger_append("settlement", ref=f"trade:{t['id']}",
                            payload={"game_id": gid, "outcome": outcome, "pnl_cents": pnl})
        settled += 1
    return settled
