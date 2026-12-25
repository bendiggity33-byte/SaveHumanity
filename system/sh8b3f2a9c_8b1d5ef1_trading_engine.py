"""Trading engine: evaluate -> gates -> size -> dedup -> demo/paper order
-> ledger -> settle (logical: trading_engine.py). DEMO/PAPER ONLY.

Every candidate (taken or not) produces a reasoning record. Duplicate
prevention: deterministic client_order_id = sha256(strategy|ticker|side|event_date)[:32]
plus a local check against the trade log and ledger.
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
    from . import sh8b3f2a9c_7ddec100_estimators as est
    from . import sh8b3f2a9c_79264872_simulation as sim
    from . import sh8b3f2a9c_692d2007_validation as val
    from . import sh8b3f2a9c_904d1cbe_strategies as strat
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg
    import sh8b3f2a9c_7ddec100_estimators as est
    import sh8b3f2a9c_79264872_simulation as sim
    import sh8b3f2a9c_692d2007_validation as val
    import sh8b3f2a9c_904d1cbe_strategies as strat

def client_order_id(strategy: str, ticker: str, side: str, event_key: str) -> str:
    raw = f"{strategy}|{ticker}|{side}|{event_key}"
    return "sh" + hashlib.sha256(raw.encode()).hexdigest()[:30]

def logloss(p: float, y: int) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    return -(y * __import__("math").log(p) + (1 - y) * __import__("math").log(1 - p))

def evaluate_game_candidate(*, game: dict, results: list[dict], price: float, ticker: str,
                            strategy: str = "sim_edge_1unit", stats_age_hours, stats_source,
                            fixture_only: bool, injury_age_hours=None, injury_unresolved_high=False,
                            injury_revision_time=None, spread=None, volume_24h=None,
                            sharp_move_1h_abs=0.0, sharp_move_news_sourced=False,
                            settled_history: list[dict] | None = None,
                            exposure_usd: float = 0.0, max_exposure_usd: float = 25.0,
                            arenas: dict | None = None, schedule: list[dict] | None = None,
                            injuries: list[dict] | None = None, existing_client_ids: set | None = None,
                            external_diffs: dict | None = None,
                            n_sims: int = cfg.DEFAULT_SIMS) -> dict:
    league = game["league"]; home, away = game["home"], game["away"]
    elo = est.EloEstimator().predict(results, league, home, away)
    stats = est.StatsEstimator().predict(results, league, home, away, external_diffs=external_diffs)
    dis = est.disagreement(elo["p_home_win"], stats["p_home_win"])
    p_model_raw = 0.5 * (elo["p_home_win"] + stats["p_home_win"])
    # market-anchored prior; weight from settled-history log-loss when available
    w_model = 0.5
    skill = None
    if settled_history:
        ml = sum(logloss(r["p_model"], r["y_home"]) for r in settled_history) / len(settled_history)
        mk = sum(logloss(r["p_market"], r["y_home"]) for r in settled_history) / len(settled_history)
        skill = ml < mk
        # inverse-logloss weight (disclosed heuristic, bounded)
        w_model = min(0.85, max(0.15, (1/ml) / ((1/ml) + (1/mk)))) if ml > 0 and mk > 0 else 0.5
    blended = est.blend_with_market(p_model_raw, price if 0 < price < 1 else None, w_model)
    p_model = blended["p_blended"]
    # injury adjustment (quantified impacts only)
    inj_adj = est.injury_adjustment(statistics_p := p_model, injuries or [], home, away,
                                    cfg.LEAGUE[league]["margin_sd"], league) if injuries else {"p_home_adjusted": p_model, "delta_pts": 0.0, "flags": []}
    p_adj = inj_adj["p_home_adjusted"]
    # In-game flow scenarios: quantified-impact injuries -> win-prob swing if OUT
    injury_scenarios = []
    for inj in (injuries or []):
        if inj.get("impact_pts") is not None and str(inj.get("status", "")).lower() in ("out", "doubtful", "questionable"):
            swing = sim.injury_scenario_swing(p_adj, float(inj["impact_pts"]), league=league)
            injury_scenarios.append({"player": inj.get("player"), "team": inj.get("team"),
                                     "status": inj.get("status"), "impact_pts": inj.get("impact_pts"),
                                     "synthetic_impact": bool(inj.get("synthetic")), **swing})
    sizing = strat.one_unit_sizing(p_adj, price, dis)
    mc = sim.simulate_game(game.get("game_id", f"{away}@{home}"), league,
                           est.PhiInv(min(max(p_adj,1e-6),1-1e-6)) * cfg.LEAGUE[league]["margin_sd"],
                           p_adj, n_sims=n_sims)
    luck = est.luck_zscores(results, league)
    involved = [luck.get(home, {}).get("luck_z", 0.0), luck.get(away, {}).get("luck_z", 0.0)]
    rest_home = est.rest_and_travel(schedule or results, home, game.get("date"), arenas) if schedule else {}
    rest_away = est.rest_and_travel(schedule or results, away, game.get("date"), arenas) if schedule else {}
    cid = client_order_id(strategy, ticker, "bid", f"{game.get('date','')}|{away}@{home}")
    duplicate = bool(existing_client_ids and cid in existing_client_ids)
    ctx = {
        "p_model": round(p_adj, 4), "price": price, "ev_per_contract": round(sim.ev(p_adj, price), 4),
        "disagreement": round(dis, 4), "stats_age_hours": stats_age_hours, "stats_source": stats_source,
        "fixture_only": fixture_only, "spread": spread, "volume_24h": volume_24h,
        "n_games": elo["n_games"], "n_recent": elo["n_games"],
        "luck_z_max_abs": round(max(abs(x) for x in involved), 3) if involved else None,
        "injury_age_hours": injury_age_hours, "injury_unresolved_high": injury_unresolved_high,
        "injury_revision_time": injury_revision_time,
        "sharp_move_1h_abs": sharp_move_1h_abs, "sharp_move_news_sourced": sharp_move_news_sourced,
        "oos_logloss_beats_baseline": skill,
        "risk_ok": (exposure_usd + sizing["risk_usd"] <= max_exposure_usd) and sizing["units"] > 0,
        "duplicate": duplicate, "units": sizing["units"], "exposure_usd": exposure_usd,
    }
    gates = val.evaluate_gates(ctx, event_type="game")
    side_team = home if p_adj >= 0.5 else away
    return {
        "kind": "game", "strategy": strategy, "game_id": game.get("game_id"), "league": league,
        "event": f"{away} @ {home}", "date": game.get("date"), "ticker": ticker, "side": "bid_yes_" + side_team,
        "p_home_elo": round(elo["p_home_win"],4), "p_home_stats": round(stats["p_home_win"],4),
        "p_model_blend_raw": round(p_model_raw,4), "p_model_market_anchored": round(p_model,4),
        "p_model_final": round(p_adj,4), "w_model_vs_market": w_model,
        "disagreement_headline": round(dis,4), "confidence": est.confidence_from_disagreement(dis),
        "expected_margin_home_elo": round(elo["expected_margin_home"],2),
        "expected_margin_home_stats": round(stats["expected_margin_home"],2),
        "mc": mc, "price": price, "ev_per_contract": ctx["ev_per_contract"],
        "sizing_1unit": sizing, "gates": gates, "gate_ctx": ctx,
        "luck_z": {home: luck.get(home), away: luck.get(away)},
        "rest_home": rest_home, "rest_away": rest_away,
        "injury_adjustment": inj_adj, "injury_scenarios": injury_scenarios, "client_order_id": cid,
        "trade_allowed_by_gates": gates["trade_allowed"],
        "reasoning_entry": "",
        "reasoning_rejected": "" if gates["trade_allowed"] else
            f"Rejected: failed gates {gates['failed_gates']}; EV={ctx['ev_per_contract']}; disagreement={round(dis,4)}; fixture_only={fixture_only}",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

def execute_candidate(cand: dict, client, ledger, dry_run: bool = False) -> dict:
    """Place demo/paper order only if gates allow. Returns the trade record."""
    if not cand["trade_allowed_by_gates"]:
        rec = {"status": "rejected_no_trade", "candidate": cand,
               "exit_reasoning": "No position taken — no exit needed. Rejection reason in candidate.reasoning_rejected."}
        ledger.append("candidate_rejected", {"ticker": cand.get("ticker"), "strategy": cand.get("strategy"),
                                             "failed_gates": cand["gates"]["failed_gates"],
                                             "p_model": cand.get("p_model_final"), "price": cand.get("price")})
        return rec
    contracts = cand["sizing_1unit"]["contracts_at_price"]
    # Kalshi handicaps: buy YES of the favored side-team contract; ticker mapping
    # is the market's own YES contract for that team (caller supplies ticker).
    res = client.place_order(cand["ticker"], "bid", max(contracts, 0.01), cand["price"],
                             client_order_id=cand["client_order_id"], dry_run=dry_run)
    cand["reasoning_entry"] = (
        f"Entered {contracts} contracts of {cand['ticker']} ({cand['side']}) at ${cand['price']} "
        f"= {cand['sizing_1unit']['units']} units (1-unit system). Model p={cand['p_model_final']} "
        f"vs market ${cand['price']}, EV ${cand['ev_per_contract']}/contract. Estimators: Elo "
        f"{cand['p_home_elo']} / Stats {cand['p_home_stats']} (home), disagreement {cand['disagreement_headline']} "
        f"= HEADLINE confidence {cand['confidence']}. Gates {cand['gates']['summary']}. "
        f"Exit plan: hold to settlement unless sharp adverse move >=$0.10 with sourced news or post-injury "
        f"disagreement >0.20 — then exit with logged reason.")
    trade = {"status": "placed_demo_or_paper", "strategy": cand["strategy"], "ticker": cand["ticker"],
             "side": cand["side"], "price": cand["price"], "contracts": contracts,
             "units": cand["sizing_1unit"]["units"], "risk_usd": cand["sizing_1unit"]["risk_usd"],
             "p_model": cand["p_model_final"], "ev_per_contract": cand["ev_per_contract"],
             "gates_summary": cand["gates"]["summary"], "client_order_id": cand["client_order_id"],
             "disagreement_headline": cand.get("disagreement_headline"), "confidence": cand.get("confidence"),
             "order_result": res, "entry_reasoning": cand["reasoning_entry"],
             "exit_reasoning_planned": "Hold to settlement (strategy exit_rule in pre-registration).",
             "event": cand["event"], "league": cand["league"], "game_id": cand.get("game_id"),
             "timestamp_utc": cand["timestamp_utc"], "outcome": None, "pnl_usd": None, "roi": None}
    ledger.append("trade_placed", trade)
    return trade

def settle_trade(trade: dict, official_final: dict) -> dict:
    """Settle ONLY from a verified final (both scores + completed)."""
    hs, as_ = official_final.get("home_score"), official_final.get("away_score")
    if hs is None or as_ is None or not official_final.get("completed", official_final.get("status") in ("STATUS_FINAL", "final")):
        return {**trade, "outcome": "not_settled_unverified_final", "settlement_note": "Blocked: final not verified (score/completed missing)."}
    winner = official_final["home"] if hs > as_ else official_final["away"]
    picked = trade["side"].replace("bid_yes_", "")
    won = picked == winner
    stake = trade["risk_usd"]
    payout = trade["contracts"] * 1.0 if won else 0.0
    pnl = round(payout - stake, 4)
    return {**trade, "outcome": "won" if won else "lost", "winner": winner,
            "final_score": f"{official_final['away']} {int(as_)} @ {official_final['home']} {int(hs)}",
            "pnl_usd": pnl, "roi": round(pnl / stake, 4) if stake else None,
            "settled_at": datetime.now(timezone.utc).isoformat(),
            "settlement_source": official_final.get("source_url", "official final"),
            "exit_reasoning": f"Settled at expiry: {winner} won {int(as_)}-{int(hs)}; position {'won' if won else 'lost'} ${abs(pnl):.2f} (ROI {pnl/stake if stake else 0:.1%})." if stake else "settled"}

def load_trades(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists(): return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except Exception: pass
    return out

def save_trade(path: Path, trade: dict):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("a", encoding="utf-8") as f:
        f.write(json.dumps(trade, sort_keys=True) + "\n")

def snapshot_portfolio(client, path=None) -> dict:
    """Read-only demo portfolio snapshot: balance + positions + fills counts.
    Appends one JSONL row when path given. Paper mode / errors are returned
    as logged dicts, never raised (pipeline continues other work)."""
    if getattr(client, "paper", False):
        return {"ok": False, "mode": "paper",
                "error": "no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY — portfolio snapshot skipped"}
    try:
        bal = client.get_balance()
        pos = client.get_positions()
        fills = client.get_fills()
    except Exception as e:
        return {"ok": False, "mode": "demo", "error": f"{type(e).__name__}: {e}"}
    positions = pos.get("market_positions") or pos.get("positions") or []
    fill_rows = fills.get("fills") or []
    snap = {"ts": datetime.now(timezone.utc).isoformat(), "mode": "demo",
            "ok": True, "balance_response": bal,
            "n_positions": len(positions), "n_fills": len(fill_rows),
            "positions": positions, "fills_recent": fill_rows[:50]}
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with Path(path).open("a", encoding="utf-8") as f:
            f.write(json.dumps(snap, sort_keys=True) + "\n")
    return snap
