# file-uid: 1510bdd3c03c0df3 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""End-to-end autonomous pipeline.

run          collect -> pin home edge to measured rate -> dual estimators ->
             Monte-Carlo -> 10 gates -> sizing -> ledger publish (pre-tip) ->
             demo/paper order -> journal -> reports + dashboard (rebuild only
             after freshness/provenance gates; sample data => projection only).
settle       settle from VERIFIED official finals file (validate_official_final).
auth-check   read-only Kalshi demo auth check (GET /portfolio/balance).
track        one poll of public Kalshi demo markets -> price_ticks (24/7 in Actions cron).
verify       verify tamper-evident ledger chain.

Modes: --fixture (bundled sample, offline) | --live (fetch official; each source
fails soft into the limitations log, never fabricated). Execution:
--execute-demo requires KALSHI_KEY_ID/KALSHI_PRIVATE_KEY env (Actions secrets)
and a demo host; otherwise decisions are recorded as PAPER (fixture/offline)
or MOCK (only in tests). Duplicate orders are prevented twice: deterministic
client_order_id at Kalshi + UNIQUE journal row checked first.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
from pathlib import Path

from . import backtest as bt
from . import dashboard, estimators, gates as gates_mod, ledger as ledger_mod
from . import preregistration, reports as reports_mod, self_improve, sizing, sports_data
from . import strategies as strat_mod
from . import tracker as tracker_mod
from . import weather as weather_mod
from . import parlay as parlay_mod
from .journal import TradeJournal
from .kalshi_client import KalshiDemoClient, KalshiError, KalshiSigner
from .simulation import InjuryImpact, TeamInput, simulate_game, simulate_player_prop
from .utils import clamp, now_iso, uid_for_content

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB_PATH = DATA / "journal" / "savehumanity.sqlite3"
LEDGER_PATH = DATA / "ledger" / "sealed_ledger.jsonl"
PREREG_DIR = DATA / "preregistrations"
SITE_DIR = ROOT / "site"
REPORTS_DIR = ROOT / "reports"
FIXTURE = DATA / "fixtures" / "sample_slate.json"
ARENAS = DATA / "arena_coordinates.csv"
BANKROLL_USD = 1000.0  # demo bankroll assumption for unit sizing; override via env DEMO_BANKROLL_USD

SCORE_SD = {"NBA": 12.0, "NFL": 13.9, "NCAAF": 17.0, "NCAAM": 11.5, "NCAAW": 13.0}
CATEGORIES = ["weather", "culture", "crypto", "elections", "politics", "tech/science",
              "mentions", "economics", "commodities", "finance", "companies", "perps", "invest"]


def _team_input(t: dict) -> TeamInput:
    return TeamInput(
        name=t["name"], off_rating=float(t["off_rating"]), def_rating=float(t["def_rating"]),
        pace=float(t.get("pace") or 100), games_played=int(t.get("games_played") or 0),
        injuries=[InjuryImpact(player=i["player"], status=i["status"],
                               minutes_share=float(i.get("minutes_share", 0)),
                               usage_share=float(i.get("usage_share", 0))) for i in t.get("injuries", [])],
        rest_days=2, travel_miles=float(t.get("travel_miles") or 0),
    )


def _injury_uncertainty(team_in: TeamInput) -> float:
    u = 0.0
    for inj in team_in.injuries:
        if inj.status.lower().startswith(("questionable", "doubtful")):
            u += 0.5 * inj.minutes_share + 0.3
        elif inj.status.lower().startswith("out"):
            u += 0.05  # known Out is MORE certain (priced in via penalty)
    return min(1.0, u)


def _execute(journal, client, *, mode_execute, decision_id, decision_hash, ticker, outcome_yes,
             price, contracts, units) -> dict:
    """Place (demo) or record (paper) an order with duplicate protection."""
    from .kalshi_client import deterministic_client_order_id
    coid = deterministic_client_order_id(decision_hash, ticker, "bid" if outcome_yes else "ask")
    if journal.order_exists(coid):
        return {"mode": "DEDUPLICATED", "client_order_id": coid, "placed": False}
    if mode_execute and client is not None:
        resp = client.place_order_v2(ticker, outcome_yes, price, contracts, coid)
        oid = ((resp.get("order") or {}).get("order_id") or resp.get("order_id"))
        journal.record_order(coid, decision_id, ticker, "bid" if outcome_yes else "ask",
                             outcome_yes, price, contracts, "DEMO_API", oid,
                             status=str((resp.get("order") or {}).get("status", "submitted")), response=resp)
        return {"mode": "DEMO_API", "client_order_id": coid, "exchange_order_id": oid, "placed": True, "response": resp}
    journal.record_order(coid, decision_id, ticker, "bid" if outcome_yes else "ask",
                         outcome_yes, price, contracts, "PAPER", None, status="paper_recorded")
    return {"mode": "PAPER", "client_order_id": coid, "placed": True}


def run_pipeline(*, slate: dict, provenance: dict, execute_demo: bool = False,
                 client: KalshiDemoClient | None = None, rebuild: bool = True,
                 bankroll: float | None = None, seed: int = 20261225) -> dict:
    bankroll = bankroll or float(os.environ.get("DEMO_BANKROLL_USD", BANKROLL_USD))
    strat_mod.freeze_all(PREREG_DIR)
    journal = TradeJournal(DB_PATH)
    _rehydrate_journal(journal)  # durable cross-cycle decisions (runner DB is ephemeral)
    ledger = ledger_mod.Ledger(LEDGER_PATH)
    coords = bt.load_arena_coordinates(ARENAS) if ARENAS.exists() else {}

    live_official = provenance.get("source_class") == "OFFICIAL"
    # G04 freshness/provenance: inputs were just loaded with a verified hash
    # envelope. Live/demo EXECUTION additionally requires OFFICIAL provenance
    # (enforced below) — sample-mode placements are PAPER-labelled only.
    inputs_verified = bool(provenance.get("sha256")) and provenance.get("source_class") in (
        "OFFICIAL", "BUNDLED_SAMPLE_NOT_OFFICIAL", "EXCHANGE")
    if execute_demo and not live_official:
        execute_demo = False  # never execute demo orders off sample/unverified data
    # --- pin home edge to MEASURED home-win rate (per league) ---
    hist = slate.get("historical_results", [])
    by_league: dict[str, dict] = {}
    for lg in {g.get("league") for g in slate.get("games", [])}:
        rows = [r for r in hist if r.get("league") == lg]
        by_league[lg] = bt.measured_home_win_rate(rows, lg) if rows else {
            "home_win_rate": 0.5, "implied_home_edge_points": None, "sufficient_sample": False, "games": 0}
    default_edge = {"NBA": 2.8, "NFL": 2.1, "NCAAF": 3.2, "NCAAM": 3.4, "NCAAW": 3.0}
    # --- luck z from historical pregame probs ---
    luck = {}
    gw = [{"home": r["home_team"], "away": r["away_team"], "home_win_prob": r.get("home_win_prob_pregame", 0.5),
           "home_win": r["home_score"] > r["away_score"]} for r in hist if r.get("home_win_prob_pregame") is not None]
    # Settled-observation evidence (live path): pregame probs stamped at settlement.
    obs_ev = _observation_evidence(_load_observations())
    if obs_ev["gw"]:
        gw = obs_ev["gw"] + gw
    if gw:
        luck = bt.luck_z_scores(gw)
    # --- walk-forward backtest on history (OOS evidence for G07) ---
    wf = {}
    if len(hist) >= 25:
        def _pred(train, row):
            m = bt.measured_home_win_rate(train, row.get("league"))
            # smoothed with a 10-game prior at the overall train rate (avoids 0/1 early)
            overall = bt.measured_home_win_rate(train, None)["home_win_rate"]
            n = m["games"]
            return clamp((m["home_win_rate"] * n + overall * 10) / (n + 10), 0.05, 0.95)
        wf = bt.walk_forward(
            [{**r, "home_win": r["home_score"] > r["away_score"], "market_home_prob": r.get("market_home_prob")}
             for r in hist], _pred, min_train=20)
    if obs_ev["n"] >= 25 and obs_ev["logloss_model"] is not None:
        # G07 evidence from settled live predictions (model vs market log-loss).
        wf = {**wf, "logloss_model": obs_ev["logloss_model"], "logloss_market": obs_ev["logloss_market"],
              "observations_n": obs_ev["n"]}
    elif obs_ev["n"]:
        wf = {**wf, "observations_n": obs_ev["n"]}

    projections, bets, report_rows = [], [], []
    parlays_out, weather_out = [], []
    bankroll_now = bankroll

    for g in slate.get("games", []):
        league = g.get("league", "NBA")
        thr = strat_mod.thresholds_for("STRAT-FULLGAME-SIM")
        hw = by_league.get(league, {})
        edge_pts = hw.get("implied_home_edge_points")
        if edge_pts is None:
            edge_pts = default_edge.get(league, 2.8)
        home_t = _team_input(g["home"]); away_t = _team_input(g["away"])
        # travel from arena table (only when codes known & different)
        hc, ac = g["home"].get("code"), g["away"].get("code")
        if hc in coords and ac in coords:
            away_t.travel_miles = bt.travel_miles(ac, hc, coords)
        home_rest = bt.rest_profile(g["home"].get("schedule_dates", []), str(g.get("tip_iso", ""))[:10])
        away_rest = bt.rest_profile(g["away"].get("schedule_dates", []), str(g.get("tip_iso", ""))[:10])
        home_t.back_to_back = home_rest["back_to_back"]; away_t.back_to_back = away_rest["back_to_back"]
        home_t.games_last_4_days = home_rest["games_last_4_days"]; away_t.games_last_4_days = away_rest["games_last_4_days"]
        home_t.rest_days = home_rest["rest_days"]; away_t.rest_days = away_rest["rest_days"]

        market_price = float(g["market"]["home_price_usd"])
        est = estimators.compare(home_t, away_t, home_edge_points=edge_pts, league=league,
                                 market_home_prob=market_price,
                                 oos_logloss={"A": wf.get("logloss_model") or 0.7,
                                              "B": wf.get("logloss_model") or 0.7,
                                              "blended": wf.get("logloss_model") or 0.65,
                                              "market": wf.get("logloss_market") or 0.62}
                                 if wf else None)
        sim = simulate_game(home_t, away_t, home_edge_points=edge_pts,
                            score_sd=SCORE_SD.get(league, 12.0), seed=seed)
        p_model_home = est["market_anchor"]["blended_prob"] if "market_anchor" in est else est["blended_home_wp"]
        side_home = p_model_home >= 0.5
        p_side = p_model_home if side_home else 1 - p_model_home
        price_side = market_price if side_home else round(1 - market_price, 4)
        edge = p_side - price_side
        rest_disadv = 0.0
        if home_rest["back_to_back"] and not away_rest["back_to_back"]:
            rest_disadv = 1.8
        elif away_rest["back_to_back"] and not home_rest["back_to_back"]:
            rest_disadv = -1.8
        z_home = (luck.get(g["home"]["name"]) or {}).get("luck_z")
        z_away = (luck.get(g["away"]["name"]) or {}).get("luck_z")
        ctx = {
            "edge": edge, "min_edge": thr["min_edge_usd_prob"],
            "disagreement": est["headline_disagreement"], "max_disagreement": thr["max_disagreement"],
            "sample_size": min(home_t.games_played, away_t.games_played), "min_sample": thr["min_sample_games"],
            "inputs_fresh": True, "provenance_ok": inputs_verified,
            "spread_usd": g["market"].get("spread_usd"), "max_spread": thr["max_spread_usd"],
            "volume": g["market"].get("volume"), "min_volume": thr["min_volume"],
            "injury_uncertainty": max(_injury_uncertainty(home_t), _injury_uncertainty(away_t)),
            "max_injury_uncertainty": thr["max_injury_uncertainty"],
            "oos_logloss_strategy": wf.get("logloss_model"), "oos_logloss_market": wf.get("logloss_market"),
            "luck_z_home": z_home, "luck_z_away": z_away, "luck_z_max": thr["luck_z_max"],
            "rest_disadvantage_pts": rest_disadv, "max_rest_disadvantage": thr["max_rest_disadvantage_pts"],
            "exposure_fraction": 0.0, "max_exposure": thr["max_exposure_fraction"],
            "minutes_since_line_move": g["market"].get("line_move_minutes_ago"), "stale_minutes": 30,
            "preregistration_ok": True, "duplicate_order": False, "demo_only": True,
        }
        gate_eval = gates_mod.evaluate_gates(ctx)
        size = sizing.size_bet(p_model=p_side, price_usd=price_side, bankroll_usd=bankroll_now,
                               disagreement=est["headline_disagreement"],
                               sample_size=ctx["sample_size"],
                               oos_edge=(wf.get("logloss_market") - wf["logloss_model"]) if wf.get("logloss_market") and wf.get("logloss_model") else None)
        # Trading (even PAPER) never happens on unverified sample data pretending to be live:
        # in fixture mode placed PAPER trades are recorded for pipeline verification AND
        # clearly labelled PAPER/BUNDLED_SAMPLE; G04 hard-fails so decision becomes REJECTED
        # unless gate_eval allowed. To keep offline verification meaningful we record the
        # would-be decision, but only auto-place when gates allow.
        selection = f"{g['home']['name']} (YES)" if side_home else f"{g['away']['name']} (NO)"
        reasoning = (
            f"Estimators: A={est['estimator_A_home_wp']:.3f} B={est['estimator_B_home_wp']:.3f} "
            f"disagreement={est['headline_disagreement']:.3f} ({est['confidence_label']}); MonteCarlo home WP={sim['home_win_prob']:.3f}; "
            f"market-anchored blended={p_model_home:.3f}; side price ${price_side:.2f}; edge {edge:+.3f}. {size['reasoning']} "
            f"Gate verdict: {gate_eval['summary']}. Home edge {edge_pts} pts PINNED to measured home-win rate "
            f"{hw.get('home_win_rate')} (n={hw.get('games')})."
            + ("" if gate_eval["decision_allowed"] else " NOT PLACED: " + "; ".join(gate_eval["hard_failures"] or ["gates <75% or no positive edge"]))
        )
        prov_row = {"provenance": provenance, "home_win_rate": hw, "rest_home": home_rest, "rest_away": away_rest,
                    "travel_miles_away": away_t.travel_miles, "estimators": {"A": est["estimator_A_home_wp"], "B": est["estimator_B_home_wp"]}}
        decision_type = "CONSIDERED_NO_TRADE"
        units = contracts = 0
        if gate_eval["decision_allowed"] and contracts_allowed(size):
            decision_type = "PLACED_DEMO" if execute_demo else "PLACED_PAPER"
            units, contracts = size["units"], size["contracts"]
        elif _shadow_eligible(gate_eval, size, provenance):
            decision_type = "PLACED_PAPER_SHADOW"
            units, contracts = size["units"], size["contracts"]
            reasoning += (" PAPER-SHADOW: gates pass except G04 official-provenance "
                          "(UNOFFICIAL_FLAGGED data); sized and journalled for evidence, NO order sent.")
        did = journal.record_decision(
            event_key=g["event_key"], strategy_id="STRAT-FULLGAME-SIM", league=league, category=g.get("category"),
            market_ticker=g.get("market_ticker"), selection=selection, model_prob=round(p_side, 4),
            market_price_usd=price_side, edge=round(edge, 4), ev_per_contract=round(edge, 4),
            gate_results=gate_eval["gates"], hard_fail="; ".join(gate_eval["hard_failures"]) or None,
            decision=decision_type, units=units, contracts=contracts, unit_usd=size["unit_usd"],
            reasoning=reasoning, provenance=prov_row)
        dhash = journal.decision_hash(did)
        exec_info = {"mode": "NONE"}
        if decision_type in ("PLACED_DEMO", "PLACED_PAPER"):  # shadow never sends orders
            exec_info = _execute(journal, client, mode_execute=execute_demo, decision_id=did,
                                 decision_hash=dhash, ticker=g.get("market_ticker", g["event_key"]),
                                 outcome_yes=side_home, price=price_side, contracts=contracts, units=units)
        # NONE / BET surfaces: only gate-passed, officially-provenanced bets listed as bets
        pick = {"decision_id": did, "event_key": g["event_key"], "selection": selection,
                "strategy_id": "STRAT-FULLGAME-SIM", "decision_hash": dhash, "model_prob": round(p_side, 4),
                "price_usd": price_side, "units": units, "contracts": contracts}
        entry = ledger.publish_pick(pick, tip_iso=str(g.get("tip_iso", "")))
        settlement = journal.conn.execute(
            "SELECT resolution, settled_at FROM settlements WHERE event_key=?", (g["event_key"],)).fetchone()
        projections.append({
            "event_key": g["event_key"], "estimators": est, "simulation": sim,
            "home_edge_points": edge_pts, "home_win_rate": hw.get("home_win_rate"),
            "luck": {"home": z_home, "away": z_away},
            "rest_travel": {"home": home_rest, "away": away_rest, "travel_miles_away": away_t.travel_miles},
            "model_prob_home": round(p_model_home, 4), "market_home_price": market_price,
            "ledger_pick_hash": entry["payload"]["pick_hash"],
            "resolution": settlement["resolution"] if settlement else None,
            "settlement_stamp": settlement["settled_at"] if settlement else None,
        })
        if gate_eval["decision_allowed"] and live_official and exec_info.get("mode") in ("DEMO_API", "PAPER"):
            bets.append({"event_key": g["event_key"], "selection": selection, "strategy_id": "STRAT-FULLGAME-SIM",
                         "gates_passed": gate_eval["gates_passed"], "gates_total": gate_eval["gates_total"],
                         "gate_pass_fraction": gate_eval["pass_fraction"], "units": units, "contracts": contracts,
                         "mode": exec_info["mode"], "ledger_pick_hash": entry["payload"]["pick_hash"]})
        report_rows.append({"id": did, "event_key": g["event_key"], "selection": selection,
                            "strategy_id": "STRAT-FULLGAME-SIM", "decision": decision_type,
                            "model_prob": round(p_side, 4), "market_price_usd": price_side, "edge": round(edge, 4),
                            "gates_passed": gate_eval["gates_passed"], "gates_total": gate_eval["gates_total"],
                            "units": units})

        # ---- player props + parlay legs ----
        prop_legs = []
        thr_p = strat_mod.thresholds_for("STRAT-PROP-9OF10")
        for pr in g.get("player_props", []):
            team_in = home_t if pr.get("team") == g["home"].get("code") else away_t
            opp = away_t if team_in is home_t else home_t
            pace_f = clamp(opp.pace / 100.0, 0.8, 1.2) if opp.pace else 1.0
            sim_p = simulate_player_prop(pr, line=float(pr["line"]), prop=pr.get("prop", "points"),
                                         opp_pace_factor=pace_f, seed=seed + 7)
            p_over = sim_p["prob_over"]
            mkt_p = float(pr.get("prop_market_price_usd") or 0.5)
            edge_p = p_over - mkt_p
            inj_u = _injury_uncertainty(team_in)
            if pr.get("player") in {i.player for i in team_in.injuries}:
                inj_u = max(inj_u, 0.4)
            ctxp = {"edge": edge_p, "min_edge": thr_p["min_edge_usd_prob"], "disagreement": abs(p_over - sim_p["prob_over_mc"]),
                    "max_disagreement": thr_p["max_disagreement"], "sample_size": len(pr.get("last10_values", [])) * 4,
                    "min_sample": thr_p["min_sample_games"], "inputs_fresh": True, "provenance_ok": inputs_verified,
                    "spread_usd": 0.04, "max_spread": thr_p["max_spread_usd"], "volume": g["market"].get("volume"),
                    "min_volume": thr_p["min_volume"], "injury_uncertainty": inj_u,
                    "max_injury_uncertainty": thr_p["max_injury_uncertainty"],
                    "oos_logloss_strategy": wf.get("logloss_model"), "oos_logloss_market": wf.get("logloss_market"),
                    "luck_z_home": z_home, "luck_z_away": z_away, "luck_z_max": thr_p["luck_z_max"],
                    "rest_disadvantage_pts": rest_disadv, "max_rest_disadvantage": thr_p["max_rest_disadvantage_pts"],
                    "exposure_fraction": 0.0, "max_exposure": thr_p["max_exposure_fraction"],
                    "minutes_since_line_move": g["market"].get("line_move_minutes_ago"), "stale_minutes": 30,
                    "preregistration_ok": True, "duplicate_order": False, "demo_only": True}
            ge_p = gates_mod.evaluate_gates(ctxp)
            size_p = sizing.size_bet(p_model=p_over, price_usd=mkt_p, bankroll_usd=bankroll_now,
                                     disagreement=ctxp["disagreement"], sample_size=ctxp["sample_size"])
            ptype = "PLACED_PAPER" if (ge_p["decision_allowed"] and contracts_allowed(size_p)) else (
                "PLACED_PAPER_SHADOW" if _shadow_eligible(ge_p, size_p, provenance) else "REJECTED")
            did_p = journal.record_decision(
                event_key=f"{g['event_key']}|{pr['player']}|{pr.get('prop')}>{pr['line']}",
                strategy_id="STRAT-PROP-9OF10", league=league, category=g.get("category"),
                market_ticker=g.get("market_ticker"), selection=f"{pr['player']} OVER {pr['line']} {pr.get('prop')}",
                model_prob=round(p_over, 4), market_price_usd=mkt_p, edge=round(edge_p, 4),
                ev_per_contract=round(edge_p, 4), gate_results=ge_p["gates"],
                hard_fail="; ".join(ge_p["hard_failures"]) or None, decision=ptype,
                units=size_p["units"] if ptype.startswith("PLACED") else 0,
                contracts=size_p["contracts"] if ptype.startswith("PLACED") else 0,
                unit_usd=size_p["unit_usd"],
                reasoning=(f"Prop projection mean={sim_p['projected_mean']:.1f} sd={sim_p['sd']:.1f} "
                           f"P(over)={p_over:.3f} (MC {sim_p['prob_over_mc']:.3f}); empirical 9/10 flag={sim_p['cleared_9_of_last_10']} "
                           f"(hit rate {sim_p['empirical_hit_rate_last10']:.0%}); market ${mkt_p:.2f}; edge {edge_p:+.3f}. {size_p['reasoning']} "
                           f"Gates {ge_p['gates_passed']}/{ge_p['gates_total']}: {ge_p['summary']}."),
                provenance={"provenance": provenance, "prop_sim": sim_p})
            if ptype in ("PLACED_DEMO", "PLACED_PAPER"):  # shadow never sends orders
                _execute(journal, client, mode_execute=execute_demo and bool(pr.get("market_ticker")),
                         decision_id=did_p, decision_hash=journal.decision_hash(did_p),
                         ticker=pr.get("market_ticker") or g.get("market_ticker", g["event_key"]),
                         outcome_yes=True, price=mkt_p, contracts=size_p["contracts"], units=size_p["units"])
            ledger.publish_pick({"decision_id": did_p, "event_key": g["event_key"],
                                 "selection": f"{pr['player']} OVER {pr['line']} {pr.get('prop')}",
                                 "strategy_id": "STRAT-PROP-9OF10", "decision_hash": journal.decision_hash(did_p),
                                 "model_prob": round(p_over, 4), "price_usd": mkt_p,
                                 "units": size_p["units"] if ptype.startswith("PLACED") else 0,
                                 "contracts": size_p["contracts"] if ptype.startswith("PLACED") else 0},
                                tip_iso=str(g.get("tip_iso", "")))
            report_rows.append({"id": did_p, "event_key": g["event_key"], "selection": f"{pr['player']} OVER {pr['line']}",
                                "strategy_id": "STRAT-PROP-9OF10", "decision": ptype, "model_prob": round(p_over, 4),
                                "market_price_usd": mkt_p, "edge": round(edge_p, 4),
                                "gates_passed": ge_p["gates_passed"], "gates_total": ge_p["gates_total"],
                                "units": size_p["units"] if ptype.startswith("PLACED") else 0})
            prop_legs.append({"player": pr["player"], "line": pr["line"], "prob_over": p_over,
                              "last10_values": pr.get("last10_values", []), "rho_with_others": 0.0})
        if prop_legs:
            # measured rho default: indicator correlation proxy set to 0.0 (independence, labelled)
            parl = parlay_mod.build_daily_parlay(prop_legs)
            parlays_out.append({"event_key": g["event_key"], **parl})

    durable_ticks = _load_price_ticks()
    weather_outcomes: list[dict] = []
    try:
        weather_outcomes = _record_weather_outcomes(journal, client)
    except Exception as e:
        print(f"weather outcome recording unavailable ({e}); continuing", file=sys.stderr)
    # ---- weather ----
    for w in slate.get("weather_markets", []):
        revs = sorted(w.get("forecast_revisions", []), key=lambda r: r["ts_epoch"])
        fcast = revs[-1]["forecast_high_F"] if revs else 55
        sd_f = float(w.get("forecast_sd_F") or 3.0)
        z = (fcast - float(w["strike_F"])) / sd_f
        p_yes = 0.5 * (1 + math.erf(z / math.sqrt(2)))
        mkt = float(w["market_price_usd"]); edge_w = p_yes - mkt
        thr_w = strat_mod.thresholds_for("STRAT-WEATHER-REV")
        ctxw = {"edge": edge_w, "min_edge": thr_w["min_edge_usd_prob"], "disagreement": 0.08,
                "max_disagreement": thr_w["max_disagreement"], "sample_size": 12, "min_sample": thr_w["min_sample_games"],
                "inputs_fresh": True, "provenance_ok": inputs_verified,
                "spread_usd": 0.04, "max_spread": thr_w["max_spread_usd"], "volume": 800, "min_volume": thr_w["min_volume"],
                "injury_uncertainty": 0.0, "max_injury_uncertainty": 0.0,
                "oos_logloss_strategy": None, "oos_logloss_market": None,
                "luck_z_home": None, "luck_z_away": None, "luck_z_max": 99,
                "rest_disadvantage_pts": 0.0, "max_rest_disadvantage": 99,
                "exposure_fraction": 0.0, "max_exposure": thr_w["max_exposure_fraction"],
                "minutes_since_line_move": 90, "stale_minutes": 30,
                "preregistration_ok": True, "duplicate_order": False, "demo_only": True}
        ge_w = gates_mod.evaluate_gates(ctxw)
        size_w = sizing.size_bet(p_model=p_yes, price_usd=mkt, bankroll_usd=bankroll_now,
                                 disagreement=0.08, sample_size=12) if edge_w > 0 else {"units": 0, "contracts": 0, "unit_usd": 10.0, "reasoning": "no edge"}
        wtype = "PLACED_PAPER" if (ge_w["decision_allowed"] and contracts_allowed(size_w)) else (
            "PLACED_PAPER_SHADOW" if _shadow_eligible(ge_w, size_w, provenance) else "REJECTED")
        did_w = journal.record_decision(
            event_key=w["ticker"], strategy_id="STRAT-WEATHER-REV", league=None, category="weather",
            market_ticker=w["ticker"], selection=f"YES above {w['strike_F']}F ({w['series']})",
            model_prob=round(p_yes, 4), market_price_usd=mkt, edge=round(edge_w, 4), ev_per_contract=round(edge_w, 4),
            gate_results=ge_w["gates"], hard_fail="; ".join(ge_w["hard_failures"]) or None, decision=wtype,
            units=size_w.get("units", 0) if wtype.startswith("PLACED") else 0,
            contracts=size_w.get("contracts", 0) if wtype.startswith("PLACED") else 0,
            unit_usd=size_w.get("unit_usd", 10.0),
            reasoning=(f"Forecast high {fcast}F vs strike {w['strike_F']}F (sd {sd_f}F) -> P(YES)={p_yes:.3f}; market ${mkt:.2f}; edge {edge_w:+.3f}. "
                       f"Station/source must be confirmed in live market rules ({w.get('station')}). Gates {ge_w['gates_passed']}/{ge_w['gates_total']}: {ge_w['summary']}. {size_w.get('reasoning','')}" ),
            provenance={"provenance": provenance, "revisions": len(revs)})
        if wtype in ("PLACED_DEMO", "PLACED_PAPER"):  # shadow never sends orders
            _execute(journal, client, mode_execute=execute_demo, decision_id=did_w,
                     decision_hash=journal.decision_hash(did_w), ticker=w["ticker"],
                     outcome_yes=True, price=mkt, contracts=size_w.get("contracts", 0), units=size_w.get("units", 0))
        ledger.publish_pick({"decision_id": did_w, "event_key": w["ticker"],
                             "selection": f"{w['series']} > {w['strike_F']}F", "strategy_id": "STRAT-WEATHER-REV",
                             "decision_hash": journal.decision_hash(did_w), "model_prob": round(p_yes, 4),
                             "price_usd": mkt, "units": size_w.get("units", 0) if wtype.startswith("PLACED") else 0,
                             "contracts": size_w.get("contracts", 0) if wtype.startswith("PLACED") else 0},
                            tip_iso=str(w.get("tip_iso", "")))
        report_rows.append({"id": did_w, "event_key": w["ticker"], "selection": f"{w['series']} > {w['strike_F']}F",
                            "strategy_id": "STRAT-WEATHER-REV", "decision": wtype, "model_prob": round(p_yes, 4),
                            "market_price_usd": mkt, "edge": round(edge_w, 4), "gates_passed": ge_w["gates_passed"],
                            "gates_total": ge_w["gates_total"], "units": size_w.get("units", 0) if wtype.startswith("PLACED") else 0})
        ticks_w = [t for t in durable_ticks if t.get("ticker") == w["ticker"]]
        weather_out.append({"ticker": w["ticker"], "series": w.get("series"), "station": w.get("station"),
                            "model_prob": round(p_yes, 4), "market_price_usd": mkt, "decision": wtype,
                            "revision_price_analysis": weather_mod.revision_price_analysis(revs, ticks_w)})

    # ---- tracker ticks ----
    all_jumps, series_out = [], []
    _seen_tickers = set()
    for s in slate.get("tracked_series", []):
        for t in s.get("ticks", []):
            journal.record_tick(t["ticker"], t.get("price_usd"), ts_epoch_sec=t.get("ts_epoch_sec"), source="fixture" if not live_official else "kalshi-demo-rest")
        rel = tracker_mod.price_time_relationship(s.get("ticks", []), close_epoch_sec=s.get("close_epoch_sec"))
        jumps = tracker_mod.detect_jumps(s.get("ticks", []))
        all_jumps.extend(jumps)
        series_out.append({"ticker": s["ticker"], "ticks": s.get("ticks", []), **rel})
        _seen_tickers.add(s["ticker"])
    _by_ticker: dict[str, list] = {}
    for _t in durable_ticks:
        _by_ticker.setdefault(str(_t.get("ticker")), []).append(_t)
    for _ticker, _ts in sorted(_by_ticker.items()):
        if _ticker in _seen_tickers:
            continue
        rel = tracker_mod.price_time_relationship(_ts)
        all_jumps.extend(tracker_mod.detect_jumps(_ts))
        series_out.append({"ticker": _ticker, "ticks": _ts, **rel})

    decisions = journal.all_decisions()
    settled = journal.settled_trades()
    ledger_ok, ledger_msg = ledger.verify()
    ledger_entries = ledger._read()
    summary = journal.summary()

    all_prop_markets = [pm for g in slate.get("games", []) for pm in g.get("raw_prop_markets", [])]
    rebuild_ok = live_official  # BET surface rebuild gate; projection always rebuilds
    report_path = None
    if rebuild:
        report_path = reports_mod.build_report(
            decisions=decisions, settled=settled, backtest=wf or None, parlays=parlays_out,
            jumps=all_jumps, weather_analyses=weather_out, price_time=series_out, prop_markets=all_prop_markets, weather_outcomes=weather_outcomes,
            provenance=provenance, ledger_status={"valid": ledger_ok, "message": ledger_msg, "entries": len(ledger_entries)},
            out_dir=REPORTS_DIR)
        state = {
            "generated_at": now_iso(), "provenance": provenance, "projections": projections, "prop_markets": all_prop_markets,
            "bets": bets if rebuild_ok else [], "report_rows": report_rows, "weather_outcomes": weather_outcomes,
            "latest_report": report_path.name if report_path else None,
            "tracked_series": series_out, "jumps": all_jumps, "weather": weather_out,
            "luck": luck, "ledger": {"valid": ledger_ok, "message": ledger_msg, "entries": len(ledger_entries), "entries_list": ledger_entries[-5:]},
            "injuries_banner": {"revision_time": None, "retrieved_at": None, "stored_pdfs": 0, "changes": []},
            "backtest": wf, "summary": summary,
            "limitations": limitations(provenance),
        }
        state["ledger"]["entries"] = len(ledger_entries)
        # dashboard ledger page expects 'entries' list; keep compact
        state["ledger"]["entries_list"] = ledger_entries[-50:]
        dashboard.build(state, SITE_DIR)
        # suggestions log (append-only, hashed)
        _append_suggestions(decisions, settled, wf)

    _export_journal(journal)
    journal.close()
    return {"decisions": len(decisions), "settled": len(settled), "backtest": wf,
            "ledger_valid": ledger_ok, "ledger_message": ledger_msg, "ledger_entries": len(ledger_entries),
            "jumps": all_jumps, "report": str(report_path) if report_path else None,
            "summary": summary, "live_official": live_official, "bets_surface_live": bool(bets and rebuild_ok)}


def contracts_allowed(size: dict) -> bool:
    return bool(size.get("contracts")) and float(size.get("units") or 0) > 0


def _shadow_eligible(gate_eval: dict, size: dict, provenance: dict) -> bool:
    """Paper-shadow eligibility: every gate passes at >=75% EXCEPT the G04
    official-provenance hard gate, on UNOFFICIAL_FLAGGED data. Such decisions
    are recorded as PLACED_PAPER_SHADOW (sized, journalled, settleable from
    flagged finals for evidence) but NO order is ever sent. This collects
    live strategy evidence while stats.nba.com is unreachable from runners,
    without weakening the demo-execution provenance requirement."""
    if gate_eval.get("decision_allowed"):
        return False
    if gate_eval.get("gates_passed", 0) < 8:  # >=75% of 10
        return False
    hard = gate_eval.get("hard_failures") or []
    if not hard or not all("G04" in h for h in hard):
        return False
    if not str(provenance.get("source_class", "")).startswith("UNOFFICIAL"):
        return False
    return contracts_allowed(size)


def limitations(provenance: dict) -> list[tuple[str, str, str]]:
    items = [
        ("NON_BLOCKING", "Sandbox egress restricted to github/npm/pypi",
         "Local runs cannot reach Kalshi/NBA/NWS. Live collection + demo execution run in GitHub Actions (secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)."),
        ("NON_BLOCKING", "Parallel agent claim (Issue #1 vs #3)",
         "Two sessions built in parallel on separate branches; an integration agent must reconcile. See docs/GITHUB_COORDINATION.md."),
        ("REVIEW", "Arena coordinates approximate",
         "data/arena_coordinates.csv marks every row APPROXIMATE_VERIFY_BEFORE_OPERATIONAL_USE; travel miles are estimates."),
        ("REVIEW", "ESPN endpoints unofficial",
         "ESPN scoreboard JSON is UNOFFICIAL_FLAGGED; never the sole settlement source (official finals rows required)."),
        ("REVIEW", "Parlay execution",
         "Kalshi single orders cannot submit a multi-leg parlay as one order in this build; legs are decided/priced individually and the parlay is journalled as analysis unless exchange parlay products are confirmed in live rules."),
    ]
    if "BUNDLED_SAMPLE" in str(provenance.get("source_class", "")):
        items.append(("BLOCKING_FOR_BETS", "Bundled sample data in use",
                      "BET surface intentionally empty; PAPER decisions from gate-passing sample props are verification artefacts, not trade evidence."))
    return items


def _append_suggestions(decisions, settled, wf):
    cards = self_improve.strategy_scorecard(decisions, settled)
    sug = self_improve.generate_suggestions(cards, backtest_summary=wf or {})
    path = ROOT / "docs" / "SUGGESTIONS_AND_CHANGES.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = now_iso()
    body = f"\n\n## Cycle {stamp}\n"
    for s in sug:
        body += (f"- `{s['id']}` [{s['action']}] {s['strategy']}: {s['evidence']} "
                 f"Expected: {s['expected_effect']} Test: {s['test']}\n")
    body += f"- Cycle content hash (sha256-16): `{uid_for_content(body)}`\n"
    existing = path.read_text(encoding="utf-8") if path.exists() else "# Suggestions & changes log\n\nAppend-only. One section per self-improvement cycle; hashes chain each cycle's content.\n"
    marker = f"Cycle content hash (sha256-16): `{uid_for_content(body)}`"
    if marker not in existing:
        path.write_text(existing.rstrip() + "\n" + body, encoding="utf-8")


JOURNAL_EXPORT = DATA / "journal_export.jsonl"
OBSERVATIONS_PATH = DATA / "live" / "model_observations.jsonl"


def _load_observations() -> list[dict]:
    """Settled pregame predictions (model + market prob) recorded at settlement.

    This is the evidence base for G07 (OOS log-loss vs market) and G08 (luck z)
    on the live path: finals rows alone carry no pregame probs, so without this
    both gates stay UNKNOWN forever and paper-shadow evidence can never accrue."""
    out = []
    if OBSERVATIONS_PATH.exists():
        for line in OBSERVATIONS_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def _load_price_ticks() -> list[dict]:
    """Durable price-tick archive (data/price_ticks.jsonl) -> normalized ticks.

    The SQLite journal's tick table is runner-ephemeral; jump detection,
    price-time stats and weather revision->price analysis must read the
    committed archive instead (previously they silently saw zero ticks)."""
    from datetime import datetime
    path = DATA / "price_ticks.jsonl"
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        ts_iso = r.get("ts_iso") or ""
        epoch = None
        try:
            epoch = datetime.fromisoformat(ts_iso.replace("Z", "+00:00")).timestamp()
        except Exception:
            epoch = None
        out.append({"ticker": r.get("ticker"), "price_usd": r.get("price_usd"),
                    "ts_iso": ts_iso, "ts_epoch_sec": epoch})
    return [t for t in out if t["ts_epoch_sec"] is not None]


def _observation_evidence(obs: list[dict]) -> dict:
    """Dedupe by event_key (earliest decision wins) -> luck-z game list + loglosses."""
    by_key: dict[str, dict] = {}
    for o in sorted(obs, key=lambda x: str(x.get("recorded_at", ""))):
        ek = o.get("event_key")
        if ek and ek not in by_key:
            by_key[ek] = o
    rows = list(by_key.values())
    gw, lm, lk = [], 0.0, 0.0
    for o in rows:
        p = clamp(float(o.get("model_prob_home") or 0.5), 0.01, 0.99)
        m = clamp(float(o.get("market_prob_home") or 0.5), 0.01, 0.99)
        y = 1.0 if o.get("home_win") else 0.0
        lm += -(y * math.log(p) + (1 - y) * math.log(1 - p))
        lk += -(y * math.log(m) + (1 - y) * math.log(1 - m))
        gw.append({"home": o.get("home_team"), "away": o.get("away_team"),
                   "home_win_prob": p, "home_win": bool(o.get("home_win"))})
    n = len(rows)
    return {"n": n, "gw": gw,
            "logloss_model": round(lm / n, 4) if n else None,
            "logloss_market": round(lk / n, 4) if n else None}


def _export_journal(journal) -> int:
    """Append decisions/orders/outcomes not yet in the committed export file.
    The SQLite journal is ephemeral on runners; this JSONL is the durable
    cross-cycle record (dedup: decision_hash / client_order_id / decision_id)."""
    keys: set[tuple[str, str]] = set()
    if JOURNAL_EXPORT.exists():
        for line in JOURNAL_EXPORT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                    keys.add((r.get("kind", ""), str(r.get("key", ""))))
                except Exception:
                    pass
    new_lines: list[str] = []

    def add(kind, key, payload):
        if (kind, str(key)) not in keys:
            new_lines.append(json.dumps({"kind": kind, "key": str(key), **payload}, sort_keys=True, default=str))
            keys.add((kind, str(key)))

    for d in journal.all_decisions():
        add("decision", d.get("decision_hash") or d["id"], d)
    for r in journal.conn.execute("SELECT * FROM orders").fetchall():
        rd = dict(r)
        add("order", rd["client_order_id"], rd)
    for r in journal.conn.execute("SELECT * FROM outcomes").fetchall():
        rd = dict(r)
        add("outcome", rd["decision_id"], rd)
    for r in journal.conn.execute("SELECT * FROM settlements").fetchall():
        rd = dict(r)
        add("settlement", rd["event_key"], rd)
    if new_lines:
        JOURNAL_EXPORT.parent.mkdir(parents=True, exist_ok=True)
        with JOURNAL_EXPORT.open("a", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")
    return len(new_lines)


def _rehydrate_journal(journal) -> int:
    """Load committed journal export into a fresh SQLite DB (explicit ids preserved)."""
    if not JOURNAL_EXPORT.exists():
        return 0
    n = 0
    DEC_COLS = ["id", "created_at", "event_key", "strategy_id", "league", "category", "market_ticker",
                "selection", "model_prob", "market_price_usd", "edge", "ev_per_contract", "gate_results_json",
                "gate_pass_fraction", "gates_passed", "gates_total", "hard_fail", "decision", "units",
                "contracts", "unit_usd", "reasoning", "decision_hash", "provenance_json"]
    seen_placed: set = set()
    for line in JOURNAL_EXPORT.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        kind = r.get("kind")
        try:
            if kind == "decision":
                if str(r.get("decision") or "").startswith("PLACED"):
                    # Drop historical duplicate open positions (same event/
                    # selection/strategy re-recorded across cycles before the
                    # record_decision guard existed): keep the first only, so
                    # settlement can never double-count one position's PnL.
                    _pk = (r.get("event_key"), r.get("selection"), r.get("strategy_id"))
                    if _pk in seen_placed:
                        continue
                    seen_placed.add(_pk)
                vals = []
                for c in DEC_COLS:
                    v = r.get(c)
                    if c == "gate_results_json" and isinstance(r.get("gate_results"), list):
                        v = json.dumps(r["gate_results"])
                    if c == "provenance_json" and isinstance(r.get("provenance"), dict):
                        v = json.dumps(r["provenance"])
                    vals.append(v)
                journal.conn.execute(
                    f"INSERT OR IGNORE INTO decisions ({','.join(DEC_COLS)}) VALUES ({','.join('?' * len(DEC_COLS))})", vals)
                n += 1
            elif kind == "order":
                journal.conn.execute(
                    "INSERT OR IGNORE INTO orders (client_order_id,decision_id,created_at,ticker,side,outcome_yes,price_usd,count,mode,exchange_order_id,status,response_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r.get("client_order_id"), r.get("decision_id"), r.get("created_at"), r.get("ticker"),
                     r.get("side"), r.get("outcome_yes"), r.get("price_usd"), r.get("count"), r.get("mode"),
                     r.get("exchange_order_id"), r.get("status"), r.get("response_json")))
                n += 1
            elif kind == "outcome":
                journal.record_outcome(r["decision_id"], r["outcome"], r.get("pnl_usd"), r.get("basis"))
                n += 1
            elif kind == "settlement":
                journal.record_settlement(r["event_key"], r["resolution"], r.get("source_url"), {})
                n += 1
        except Exception:
            continue
    journal.conn.commit()
    return n


def _record_weather_outcomes(journal, client, max_fetch: int = 40) -> list[dict]:
    """Record settled outcomes for previously evaluated weather markets.

    Polls the public Kalshi market result for tickers from past weather
    decisions (deduped via data/live/weather_outcomes.jsonl). This powers the
    forecast-vs-actual study: model prob vs market price vs realized outcome,
    flagging surprising settlements (large forecast busts / price misses).
    Public read only; failures skip silently (recorded by absence, next cycle retries)."""
    from . import weather_live
    pub = client or KalshiDemoClient(signer=None)
    path = DATA / "live" / "weather_outcomes.jsonl"
    existing: list[dict] = []
    seen: set[str] = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                    existing.append(r)
                    seen.add(str(r.get("ticker")))
                except Exception:
                    pass
    candidates: dict[str, dict] = {}
    for d in journal.all_decisions():
        if d.get("category") != "weather":
            continue
        tk = d.get("market_ticker") or d.get("event_key")
        if tk and tk not in seen and tk not in candidates:
            candidates[str(tk)] = d
    new: list[dict] = []
    for tk, d in list(candidates.items())[:max_fetch]:
        try:
            resp = pub.get_market(tk)
        except Exception:
            continue
        m = (resp or {}).get("market") or resp or {}
        result = str(m.get("result") or "").lower()
        if result not in ("yes", "no"):
            continue
        parsed = weather_live.parse_strike(tk)
        new.append({"ticker": tk, "series": tk.split("-")[0],
                    "strike_F": parsed[0] if parsed else None, "result": result,
                    "model_prob": d.get("model_prob"), "market_price_usd": d.get("market_price_usd"),
                    "decision": d.get("decision"), "recorded_at": now_iso(),
                    "source": "kalshi-demo-public-market-result"})
    if new:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            for r in new:
                f.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    return existing + new


def _summary_url_for(league: str, event_id: str) -> str | None:
    """ESPN summary/boxscore URL per league for flagged prop settlement.

    NBA path is the verified one; NFL summary shape differs (parser may yield
    no rows → every prop skips as DNP/void, never a false settlement). Other
    leagues have no modeled props, so they return None (skip)."""
    if league == "NBA":
        return sports_data.ESPN_SUMMARY_URL.format(event_id=event_id)
    if league == "NFL":
        return sports_data.ESPN_NFL_SUMMARY_URL.format(event_id=event_id)
    return None


def _settle_props_espn() -> dict:
    """Settle PLACED player-prop decisions from ESPN-flagged box scores.

    Evidence-grade only (UNOFFICIAL_FLAGGED_ESPN): full-game finals settle
    officials/flagged separately; prop stat lines come from the ESPN summary
    boxscore for the game's ESPN event id. DNP/no-stat players are skipped
    (Kalshi settles those at fair price — void, never a loss)."""
    finals_path = DATA / "live" / "espn_finals.jsonl"
    if not finals_path.exists():
        return {"skipped": "espn_finals.jsonl not present"}
    by_key = {}
    for line in finals_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                r = json.loads(line)
                by_key[r["event_key"]] = r
            except Exception:
                pass
    journal = TradeJournal(DB_PATH)
    n_rehydrated = _rehydrate_journal(journal)
    ledger = ledger_mod.Ledger(LEDGER_PATH)
    targets: dict[str, list[dict]] = {}
    for d in journal.all_decisions():
        if not str(d.get("decision", "")).startswith("PLACED"):
            continue
        parts = str(d.get("event_key", "")).split("|")
        if len(parts) < 5 or ">" not in parts[-1]:
            continue
        base = "|".join(parts[:3])
        if base in by_key:
            targets.setdefault(base, []).append(d)
    settled, skipped = 0, []
    for base, decs in targets.items():
        gid = str(by_key[base].get("game_id") or "")
        event_id = gid[len("ESPN-"):] if gid.startswith("ESPN-") else gid
        src_url = _summary_url_for(str(base).split("|")[0], event_id)
        if src_url is None:
            skipped.append(f"{base}: no flagged boxscore path for this league")
            continue
        if not event_id.isdigit():
            skipped.append(f"{base}: no ESPN event id")
            continue
        try:
            payload, _prov = sports_data.fetch_json(src_url, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
        except Exception as e:
            skipped.append(f"{base}: {str(e)[:100]}")
            continue
        box = sports_data.parse_espn_boxscore(payload)
        for d in decs:
            parts = str(d["event_key"]).split("|")
            stat, line_s = parts[-1].split(">", 1)
            try:
                line = float(line_s)
            except ValueError:
                continue
            player = parts[3]
            row = box.get(player) or next((v for k2, v in box.items() if k2.lower() == player.lower()), None)
            if row is None:
                skipped.append(f"{base}|{player}: not in boxscore (DNP/void)")
                continue
            vals = sports_data._stat_series([row], stat)
            if not vals:
                skipped.append(f"{base}|{player}: no {stat} in boxscore")
                continue
            won = vals[0] > line
            price = float(d.get("market_price_usd") or 0)
            cnt = float(d.get("contracts") or 0)
            pnl = cnt * (1 - price) if won else -cnt * price
            if journal.record_outcome(
                    d["id"], "WIN" if won else "LOSS", round(pnl, 4),
                    f"ESPN-flagged boxscore: {player} {stat}={vals[0]:g} vs line {line:g} "
                    f"(game {base}) via {src_url}"):
                settled += 1
            ph = sha256_of_pick(ledger, d)
            if ph:
                ledger.settle_pick(ph, "YES" if won else "NO", src_url)
    _export_journal(journal)
    journal.close()
    return {"settled_props": settled, "games": len(targets), "rehydrated": n_rehydrated,
            "skipped": skipped[:10]}


def settle_from_file(finals_path: Path, source_url: str) -> dict:
    """Settle ONLY from verified FINAL rows. Journal outcomes are insert-or-ignore."""
    data = json.loads(Path(finals_path).read_text(encoding="utf-8"))
    rows = data if isinstance(data, list) else data.get("results", [])
    journal = TradeJournal(DB_PATH)
    _rehydrate_journal(journal)
    ledger = ledger_mod.Ledger(LEDGER_PATH)
    settled_n, refused = 0, []
    new_obs: list[dict] = []
    by_key = {}
    for r in rows:
        ok, problems = sports_data.validate_official_final(r)
        if not r.get("event_key"):
            ok = False; problems = problems + ["missing event_key (required to bind final to a sealed pick)"]
        if not ok:
            refused.append({"row": r.get("game_id") or str(r)[:80], "problems": problems})
            continue
        by_key[r["event_key"]] = r
    decisions = journal.all_decisions()
    for d in decisions:
        ek = d["event_key"]
        base_key = ek.split("|")[0] if False else ek
        row = by_key.get(ek)
        if row is None:
            # full-game event keys embed teams; match by prefix stored in row event_key exactly
            continue
        resolution = "YES" if row["home_score"] > row["away_score"] else "NO"  # home-YES market convention per fixture
        if journal.record_settlement(ek, resolution, source_url, {"final": row}):
            settled_n += 1
        sel = str(d.get("selection") or "")
        # full-game: selection contains home name + (YES)/(NO)
        home_win = row["home_score"] > row["away_score"]
        if "(YES)" in sel:
            won = home_win; home_side = True
        elif "(NO)" in sel:
            won = not home_win; home_side = False
        else:
            continue  # props/weather settle from other verified feeds
        # Evidence observation (G07/G08): record pregame model+market probs for
        # EVERY full-game decision on this event, placed or not — scoring a
        # no-trade prediction against the verified outcome is evidence, not a trade.
        if d.get("model_prob") is not None:
            mp = float(d["model_prob"]); mk = d.get("market_price_usd")
            new_obs.append({
                "decision_id": d.get("id"), "event_key": ek,
                "home_team": row.get("home_team"), "away_team": row.get("away_team"),
                "model_prob_home": round(mp if home_side else 1 - mp, 4),
                "market_prob_home": round((float(mk) if home_side else 1 - float(mk)), 4) if mk is not None else None,
                "home_win": bool(home_win), "source_url": source_url,
                "recorded_at": now_iso(), "settlement_basis": "verified final"})
        # outcome for placed trades on this event
        if not str(d.get("decision", "")).startswith("PLACED"):
            continue
        price = float(d.get("market_price_usd") or 0); cnt = float(d.get("contracts") or 0)
        pnl = cnt * (1 - price) if won else -cnt * price
        journal.record_outcome(d["id"], "WIN" if won else "LOSS", round(pnl, 4),
                               f"verified final {row['away_team']} {row['away_score']} @ {row['home_team']} {row['home_score']} via {source_url}")
        ph = sha256_of_pick(ledger, d)
        if ph:
            ledger.settle_pick(ph, resolution if "(YES)" in sel else ("NO" if resolution == "YES" else "YES"), source_url)
    obs_added = 0
    if new_obs:
        # Dedupe by event_key (evidence semantics): the same settled game must
        # never accrue multiple observation rows across cycles — G07 counts
        # UNIQUE games (n>=25), so duplicates would inflate the row count
        # without adding evidence (observed live 2026-12-28: 26 rows, 4 games).
        seen_keys = set()
        if OBSERVATIONS_PATH.exists():
            for line in OBSERVATIONS_PATH.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        seen_keys.add(json.loads(line).get("event_key"))
                    except Exception:
                        pass
        seen_batch = set()
        fresh = []
        for o in new_obs:
            ek = o.get("event_key")
            if ek in seen_keys or ek in seen_batch:
                continue
            seen_batch.add(ek)
            fresh.append(o)
        if fresh:
            OBSERVATIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
            with OBSERVATIONS_PATH.open("a", encoding="utf-8") as f:
                for o in fresh:
                    f.write(json.dumps(o, sort_keys=True, default=str) + "\n")
            obs_added = len(fresh)
    _export_journal(journal)
    journal.close()
    return {"verified_finals": len(by_key), "settled_events": settled_n, "refused_rows": refused,
            "observations_added": obs_added}


def sha256_of_pick(ledger, decision: dict) -> str | None:
    for e in ledger._read():
        if e.get("kind") == "PICK_PUBLISHED" and e.get("payload", {}).get("pick", {}).get("decision_id") == decision["id"]:
            return e["payload"]["pick_hash"]
    return None


def _default_season() -> str:
    import datetime as _dt
    today = _dt.date.today()
    if today.month >= 10:
        return f"{today.year}-{str(today.year + 1)[2:]}"
    return f"{today.year - 1}-{str(today.year)[2:]}"


def _attach_live_props(slate: dict, client) -> dict:
    """Fetch Kalshi NBA prop-series markets (public) and attach parsed listings
    to slate games. Listings are reported (price + retrieval time) but NOT priced
    until per-player stat inputs exist (limitation L17). Failures logged, never fatal."""
    from . import live_slate
    pub = client or KalshiDemoClient(signer=None)
    pm: list[dict] = []
    counts: dict = {}
    for s in sports_data.NBA_PROP_SERIES + sports_data.NFL_PROP_SERIES:
        try:
            got = pub.list_markets(series_ticker=s, status="open", limit=1000).get("markets", [])
            counts[s] = len(got)
            pm.extend(got)
        except Exception as e:
            counts[s] = f"error: {str(e)[:120]}"
            print(f"prop series {s}: {e}", file=sys.stderr)
    diag = live_slate.attach_prop_markets(slate.get("games", []), pm)
    diag["series_counts"] = counts
    try:
        diag["modeling"] = _model_attached_props(slate)
    except Exception as e:  # modeling must never break the cycle; listings stay unpriced
        diag["modeling"] = {"error": str(e)[:200]}
        print(f"prop modeling unavailable ({e}); listings remain unpriced", file=sys.stderr)
    return diag


def _surname_key(name: str) -> str:
    parts = str(name or "").replace(".", " ").split()
    if not parts:
        return ""
    return "".join(ch for ch in parts[-1].upper() if ch.isalpha())


def _subtitle_player_name(pm: dict) -> str:
    """Kalshi prop subtitle/title carries 'Player Name: 50+ stat' — name before ':'."""
    for src in (pm.get("subtitle"), pm.get("title")):
        sub = str(src or "")
        if ":" in sub:
            name = sub.split(":", 1)[0].strip()
            # titles may lead with the prop ("Baker Mayfield passing yards: ...") — keep only plain names
            if name and len(name.split()) <= 4 and not any(ch.isdigit() for ch in name):
                return name
    return ""


def _match_athlete(idx: dict, code, jersey, subtitle_name: str):
    """Match a roster athlete by subtitle name, then jersey, then surname in CODE."""
    if subtitle_name:
        for (kind, val), a in idx.items():
            if kind == "name" and val == subtitle_name.lower():
                return a
    if subtitle_name:
        sk = _surname_key(subtitle_name)
        if sk:
            a = idx.get(("surname", sk))
            if a:
                return a
    if jersey is not None:
        a = idx.get(("jersey", jersey)) or idx.get(("jersey", str(jersey)))
        if a:
            return a
    if code:
        code_u = str(code).upper()
        for pred in (lambda v: code_u.endswith(v), lambda v: v in code_u):
            for (kind, val), a in idx.items():
                if kind == "surname" and val and pred(val):
                    return a
    return None


_LEAGUE_ESPN = {
    "NBA": ("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams",
            "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{team_id}/roster",
            "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{athlete_id}/gamelog"),
    "NFL": ("https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams",
            "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{team_id}/roster",
            "https://site.web.api.espn.com/apis/common/v3/sports/football/nfl/athletes/{athlete_id}/gamelog"),
}


def _model_attached_props(slate: dict, max_gamelogs: int = 140) -> dict:
    """Build modelable player_props entries for attached Kalshi prop listings.

    Player identity: subtitle display name (Kalshi prop titles carry it), then
    ticker TEAM+CODE+JERSEY matched to ESPN rosters by jersey, surname fallback.
    Inputs per player from ESPN gamelogs (season avg, last-10, minutes profile;
    prior-season shrinkage blend) — UNOFFICIAL_FLAGGED_ESPN grade. Only listings
    with a tradeable YES price (0.02..0.98) and non-protected series are modeled.
    Covers NBA and NFL slates (league-aware URLs/stat keys)."""
    diag: dict = {"rosters_fetched": 0, "players_matched": 0, "gamelogs_fetched": 0,
                  "prior_season_fetched": 0, "props_modeled": 0, "skipped_no_price": 0,
                  "skipped_protected": 0, "errors": []}
    from datetime import datetime, timezone
    _now = datetime.now(timezone.utc)
    _season_end = _now.year + 1 if _now.month >= 7 else _now.year
    prior_season_year = _season_end - 1  # ESPN gamelog ?season= semantics vary by league; fail-soft
    diag["skipped_injured"] = 0
    per_league: dict[str, dict] = {}
    def _pl(lg):
        return per_league.setdefault(lg, {"teams_requested": 0, "team_ids_missing": [],
            "rosters_fetched": 0, "roster_sizes": [], "players_matched": 0,
            "gamelogs_fetched": 0, "props_modeled": 0})
    by_player: dict[tuple, list] = {}
    for g in slate.get("games", []):
        for pm in g.get("raw_prop_markets", []):
            key = (pm.get("league", "NBA"), pm.get("team"), pm.get("player_code"),
                   pm.get("jersey"), _subtitle_player_name(pm))
            by_player.setdefault(key, []).append((g, pm))
    if not by_player:
        return diag
    # team-id maps per league (one call each)
    team_ids_by_league: dict[str, dict] = {}
    for lg in {k[0] for k in by_player}:
        urls = _LEAGUE_ESPN.get(lg)
        if not urls:
            continue
        try:
            tp, _ = sports_data.fetch_json(urls[0], "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
            team_ids_by_league[lg] = sports_data.parse_espn_team_ids(tp)
        except Exception as e:
            diag["errors"].append(f"teams {lg}: {str(e)[:100]}")
    _tid_alias = {"WSH": "WAS", "WAS": "WSH", "LV": "LVR", "LVR": "LV",
                  "LAR": "LA", "LA": "LAR", "JAX": "JAC", "JAC": "JAX"}
    idx_by_league_team: dict[tuple, dict] = {}
    for lg, team in {(k[0], k[1]) for k in by_player if k[1]}:
        _pl(lg)["teams_requested"] += 1
        urls = _LEAGUE_ESPN.get(lg)
        _ids = team_ids_by_league.get(lg) or {}
        tid = _ids.get(str(team).upper()) or _ids.get(_tid_alias.get(str(team).upper(), ""))
        if not urls or not tid:
            _pl(lg)["team_ids_missing"].append(str(team))
            continue
        try:
            rp, _ = sports_data.fetch_json(urls[1].format(team_id=tid),
                                           "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
        except Exception as e:
            diag["errors"].append(f"roster {lg} {team}: {str(e)[:100]}")
            continue
        roster = sports_data.parse_espn_roster(rp)
        diag["rosters_fetched"] += 1
        _pl(lg)["rosters_fetched"] += 1
        _pl(lg)["roster_sizes"].append(len(roster))
        idx: dict = {}
        for a in roster:
            if a["jersey"] is not None:
                idx[("jersey", a["jersey"])] = a
            idx[("name", a["name"].lower())] = a
            sk = _surname_key(a["name"])
            if sk:
                idx[("surname", sk)] = a
        idx_by_league_team[(lg, str(team).upper())] = idx
    matched = []
    for (lg, team, code, jersey, sub_name), listings in by_player.items():
        idx = idx_by_league_team.get((lg, str(team or "").upper())) or {}
        athlete = _match_athlete(idx, code, jersey, sub_name)
        if athlete:
            matched.append((lg, athlete, listings))
            _pl(lg)["players_matched"] += 1
    diag["players_matched"] = len(matched)
    matched.sort(key=lambda t: (t[0] == "NFL", -len(t[2])))  # NBA first; most-listed first under cap
    out_now = {str(inj.get("player")) for g in slate.get("games", [])
               for tb in (g.get("home") or {}, g.get("away") or {})
               for inj in (tb.get("injuries") or [])
               if str(inj.get("status", "")).lower().startswith("out")}
    bump_by_team: dict[str, float] = {}
    for g in slate.get("games", []):
        for tb in (g.get("home") or {}, g.get("away") or {}):
            code_t = str(tb.get("code") or "")
            share = sum(float(inj.get("minutes_share") or 0.0) for inj in (tb.get("injuries") or [])
                        if str(inj.get("status", "")).lower().startswith("out"))
            if share:
                bump_by_team[code_t] = max(bump_by_team.get(code_t, 0.0), min(0.4, 0.5 * share))
    diag["usage_bumped"] = 0
    for lg, athlete, listings in matched[:max_gamelogs]:
        if athlete["name"] in out_now:
            diag["skipped_injured"] += len(listings)
            continue
        gamelog_url = _LEAGUE_ESPN[lg][2]
        try:
            gp, _ = sports_data.fetch_json(
                gamelog_url.format(athlete_id=athlete["id"]),
                "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
        except Exception as e:
            diag["errors"].append(f"gamelog {athlete['name']}: {str(e)[:100]}")
            continue
        rows = sports_data.parse_espn_gamelog(gp)
        diag["gamelogs_fetched"] += 1
        _pl(lg)["gamelogs_fetched"] += 1
        prior_rows: list[dict] = []
        try:  # prior-season gamelog for career shrinkage blend (fail-soft)
            pp, _ = sports_data.fetch_json(
                gamelog_url.format(athlete_id=athlete["id"]) + f"?season={prior_season_year}",
                "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
            prior_rows = sports_data.parse_espn_gamelog(pp)
            if prior_rows:
                diag["prior_season_fetched"] += 1
        except Exception:
            prior_rows = []
        cache: dict[str, dict | None] = {}
        for g, pm in listings:
            if pm.get("protected"):
                diag["skipped_protected"] += 1
                continue
            price = pm.get("yes_price_usd")
            if price is None or price <= 0.02 or price >= 0.98:
                diag["skipped_no_price"] += 1
                continue
            stat = pm.get("stat") or "points"
            if stat not in cache:
                cur_inp = sports_data.player_prop_inputs(rows, stat)
                if cur_inp and prior_rows:
                    pri_inp = sports_data.player_prop_inputs(prior_rows, stat)
                    if pri_inp:  # 70/30 current/prior shrinkage; last10 stays current-season
                        cur_inp = {**cur_inp,
                                   "season_avg": round(0.7 * cur_inp["season_avg"] + 0.3 * pri_inp["season_avg"], 3),
                                   "prior_season_avg": pri_inp["season_avg"]}
                cache[stat] = cur_inp
            inp = cache[stat]
            if not inp:
                continue
            line = pm.get("floor_strike")
            if line is None:
                line = (pm.get("strike") or 0.0) - 0.5
            bump = bump_by_team.get(str(pm.get("team") or ""), 0.0)
            if bump:
                diag["usage_bumped"] += 1
            g.setdefault("player_props", []).append({
                "player": athlete["name"], "team": pm.get("team"), "prop": stat,
                "line": float(line), "season_avg": inp["season_avg"],
                "minutes": inp["minutes"], "season_minutes": inp["season_minutes"],
                "usage_bump": round(bump, 4), "last10_values": inp["last10_values"],
                "prop_market_price_usd": float(price), "market_ticker": pm.get("ticker"),
                "input_games": inp["games"], "input_source": "ESPN_FLAGGED",
                "prior_season_avg": inp.get("prior_season_avg")})
            diag["props_modeled"] += 1
            _pl(lg)["props_modeled"] += 1
    for _d in per_league.values():
        _d["team_ids_missing"] = _d["team_ids_missing"][:8]
    diag["per_league"] = per_league
    diag["errors"] = diag["errors"][:10]
    return diag


def _append_flagged_league(slate: dict, client, *, label: str, scoreboard_url: str,
                           standings_url: str, kalshi_series: str, league: str,
                           max_games: int = 15, market_limit: int = 100,
                           dates_ahead: int = 0, injury_url: str | None = None) -> dict:
    """Append flagged-ESPN games for one league to the slate (fail-soft).

    Same evidence grade (UNOFFICIAL_FLAGGED_ESPN) and same gates as the NBA
    fallback; ratings are standings-ppg approximations at pace=100 exactly
    like the NBA/NFL fallback paths. Any failure leaves the existing slate
    untouched (the caller also guards). Player props are attached separately
    by _attach_live_props for series the parser knows (NBA/NFL today)."""
    from . import live_slate
    diag: dict = {"games_built": 0, "teams_rated": 0, "markets_seen": 0}
    score_payload, _ = sports_data.fetch_json(scoreboard_url,
                                              "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
    lg_games = sports_data.parse_espn_scoreboard(score_payload)
    diag["dates_fetched"] = 1
    if dates_ahead:
        # Default scoreboard = today only; late-UTC cycles find mostly finals.
        # Merge upcoming dates (?dates=YYYYMMDD) so scheduled games are seen.
        from datetime import datetime, timedelta, timezone
        _seen_gids = {g.get("game_id") for g in lg_games}
        for _off in range(1, dates_ahead + 1):
            _d = (datetime.now(timezone.utc) + timedelta(days=_off)).strftime("%Y%m%d")
            _sep = "&" if "?" in scoreboard_url else "?"
            try:
                _p2, _ = sports_data.fetch_json(f"{scoreboard_url}{_sep}dates={_d}",
                                                "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
            except Exception as e:
                diag[f"dates_error_{_off}"] = str(e)[:120]
                continue
            diag["dates_fetched"] += 1
            for _g in sports_data.parse_espn_scoreboard(_p2):
                if _g.get("game_id") not in _seen_gids:
                    _seen_gids.add(_g.get("game_id"))
                    lg_games.append(_g)
    sched = sports_data.espn_games_to_schedule_payload(lg_games)
    standings: dict = {}
    _st_urls = (standings_url,) if isinstance(standings_url, str) else tuple(standings_url)
    _st_errors: list[str] = []
    for _u in _st_urls:
        try:
            st_payload, _ = sports_data.fetch_json(_u, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
            standings = sports_data.parse_espn_standings(st_payload)
            if standings:
                diag["standings_url_used"] = _u
                break
            _st_errors.append(f"{_u}: empty standings parse")
        except Exception as e:
            _st_errors.append(f"{_u}: {str(e)[:80]}")
    if not standings:
        diag["standings_error"] = " | ".join(_st_errors)[:300]
    ratings = sports_data.espn_ratings_from_standings(standings)
    diag["teams_rated"] = len(ratings)
    diag["scoreboard_games"] = len(lg_games)
    if not ratings:
        return diag
    pub = client or KalshiDemoClient(signer=None)
    markets: list[dict] = []
    try:
        markets = pub.list_markets(series_ticker=kalshi_series, status="open",
                                   limit=market_limit).get("markets", [])
    except Exception as e:
        diag["markets_error"] = str(e)[:120]
    diag["markets_seen"] = len(markets)
    injury_rows: list[dict] = []
    if injury_url:
        # Flagged injuries make G06 honest (Questionable/Doubtful uncertainty
        # priced in instead of a blanket 0.00); minutes shares unknown -> 0.
        try:
            inj_payload, _ = sports_data.fetch_json(injury_url, "UNOFFICIAL_FLAGGED_ESPN",
                                                    timeout=60)
            injury_rows = sports_data.parse_espn_injuries(inj_payload)
        except Exception as e:
            diag["injuries_error"] = str(e)[:120]
    diag["injury_rows"] = len(injury_rows)
    lg_slate, meta = live_slate.build_live_slate(
        schedule_payload=sched, ratings=ratings, standings=standings,
        injury_rows=injury_rows, kalshi_markets=markets, historical_rows=[], league=league,
        max_games=max_games)
    slate["games"].extend(lg_slate["games"])
    diag["games_built"] = len(lg_slate["games"])
    diag["skipped"] = meta.get("skipped", [])[:5]
    return diag


def _append_nfl_games(slate: dict, client) -> dict:
    """Append flagged-ESPN NFL games (KXNFLGAME markets) to the NBA slate."""
    return _append_flagged_league(
        slate, client, label="NFL", scoreboard_url=sports_data.ESPN_NFL_SCOREBOARD_URL,
        standings_url=sports_data.ESPN_NFL_STANDINGS_URL, kalshi_series="KXNFLGAME",
        league="NFL", injury_url=sports_data.ESPN_NFL_INJURIES_URL)

def _run_live_espn(*, execute_demo: bool, client, rebuild: bool, bankroll) -> dict:
    """UNOFFICIAL_FLAGGED ESPN fallback enrichment (stats.nba.com blackholes
    datacenter IPs — verified on GH runners 2026-12-25). Projections are LIVE
    but provenance is not OFFICIAL, so run_pipeline's G04 hard-fails demo
    execution: no orders are placed on ESPN-flagged data. Raises on failure."""
    import datetime as _dt

    from . import live_slate
    standings_payload, st_prov = sports_data.fetch_json(
        sports_data.ESPN_NBA_STANDINGS_URL, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
    teams = sports_data.parse_espn_standings(standings_payload)
    ratings = sports_data.espn_ratings_from_standings(teams)
    if len(ratings) < 20:
        raise RuntimeError(f"ESPN standings yielded only {len(ratings)} rated teams")
    standings = {a: {"games_played": t["games_played"]} for a, t in teams.items()}
    games_all, provs = [], [st_prov]
    today = _dt.date.today()
    for offset in (0, 1):
        d = today + _dt.timedelta(days=offset)
        url = f"{sports_data.ESPN_NBA_SCOREBOARD_URL}?dates={d.strftime('%Y%m%d')}"
        payload, prov = sports_data.fetch_json(url, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
        provs.append(prov)
        games_all.extend(sports_data.parse_espn_scoreboard(payload))
    schedule_payload = sports_data.espn_games_to_schedule_payload(games_all)
    historical = sports_data.espn_finals_to_rows(games_all)
    finals_path = DATA / "live" / "official_finals.jsonl"
    if finals_path.exists():
        for line in finals_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    historical.append(json.loads(line))
                except Exception:
                    pass
    injury_rows: list[dict] = []
    try:
        inj_payload, _ = sports_data.fetch_json(
            sports_data.ESPN_NBA_INJURIES_URL, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
        injury_rows = sports_data.parse_espn_injuries(inj_payload)
    except Exception as e:
        print(f"ESPN injuries unavailable ({e}); continuing without", file=sys.stderr)
    markets: list[dict] = []
    public_client = client or KalshiDemoClient(signer=None)
    for series in ("KXNBAGAME", "KXNBA"):
        try:
            resp = public_client.list_markets(series_ticker=series, status="open", limit=100)
            markets.extend(resp.get("markets", []))
        except Exception as e:
            print(f"ESPN-fallback market list {series}: {e}", file=sys.stderr)
    # Weather: NWS official forecasts + Kalshi weather markets. Slate provenance
    # stays UNOFFICIAL_FLAGGED_ESPN, so weather can at most paper-shadow here.
    weather_markets: list[dict] = []
    weather_diag: dict = {"forecasts_ok": 0, "markets_seen": 0, "built": 0}
    try:
        from . import weather_live
        forecasts: dict[str, float] = {}
        for series in weather_live.STATIONS:
            try:
                fh = weather_live.fetch_forecast_high(series)
                if fh is not None:
                    forecasts[series] = fh
            except Exception as e:
                print(f"NWS forecast {series}: {e}", file=sys.stderr)
        wmarkets: list[dict] = []
        for series in forecasts:
            try:
                wmarkets.extend(public_client.list_markets(
                    series_ticker=series, status="open", limit=20).get("markets", []))
            except Exception as e:
                print(f"weather market list {series}: {e}", file=sys.stderr)
        revisions = {s: weather_live.load_revisions(DATA / "live" / "weather_revisions.jsonl", s)
                     for s in forecasts}
        weather_markets = weather_live.build_weather_markets(wmarkets, forecasts, revisions)
        weather_diag = {"forecasts_ok": len(forecasts), "markets_seen": len(wmarkets),
                        "built": len(weather_markets)}
    except Exception as e:
        print(f"weather enrichment unavailable ({e}); continuing without", file=sys.stderr)
    slate, meta = live_slate.build_live_slate(
        schedule_payload=schedule_payload, ratings=ratings, standings=standings,
        injury_rows=injury_rows, kalshi_markets=markets, historical_rows=historical)
    slate["weather_markets"] = weather_markets
    nfl_diag: dict = {}
    try:
        nfl_diag = _append_nfl_games(slate, public_client)
    except Exception as e:
        nfl_diag = {"error": str(e)[:200]}
        print(f"NFL flagged appendix unavailable ({e}); continuing NBA-only", file=sys.stderr)
    ncaa_diag: dict = {}
    for _label, _sb, _st, _series, _lg, _inj in (
            ("MBB", sports_data.ESPN_MBB_SCOREBOARD_URL, (sports_data.ESPN_MBB_STANDINGS_URL, sports_data.ESPN_MBB_STANDINGS_URL_ALT), "KXNCAAMBGAME", "NCAA-MB", sports_data.ESPN_MBB_INJURIES_URL),
            ("WBB", sports_data.ESPN_WBB_SCOREBOARD_URL, (sports_data.ESPN_WBB_STANDINGS_URL, sports_data.ESPN_WBB_STANDINGS_URL_ALT), "KXNCAAWBGAME", "NCAA-WB", sports_data.ESPN_WBB_INJURIES_URL),
            ("CFB", sports_data.ESPN_CFB_SCOREBOARD_URL, (sports_data.ESPN_CFB_STANDINGS_URL, sports_data.ESPN_CFB_STANDINGS_URL_ALT), "KXNCAAFGAME", "NCAA-FB", sports_data.ESPN_CFB_INJURIES_URL)):
        try:
            ncaa_diag[_label] = _append_flagged_league(
                slate, public_client, label=_label, scoreboard_url=_sb, standings_url=_st,
                kalshi_series=_series, league=_lg, max_games=25, market_limit=500,
                dates_ahead=1, injury_url=_inj)
        except Exception as e:
            ncaa_diag[_label] = {"error": str(e)[:200]}
            print(f"NCAA {_label} flagged appendix unavailable ({e}); continuing", file=sys.stderr)
    prop_diag: dict = {}
    try:
        prop_diag = _attach_live_props(slate, public_client)
    except Exception as e:
        print(f"prop market attach unavailable ({e}); continuing without", file=sys.stderr)
    if not slate["games"]:
        sample = [{"ticker": m.get("ticker"), "event_ticker": m.get("event_ticker"),
                   "subtitle": m.get("subtitle"), "yes_sub_title": m.get("yes_sub_title")}
                  for m in markets[:3]]
        raise RuntimeError(
            f"ESPN fallback matched no games (skipped {meta['skipped'][:3]}) markets_seen={len(markets)} sample={sample}")
    from .utils import sha256_hex as _sha
    prov = {"source_url": sports_data.ESPN_NBA_STANDINGS_URL, "source_class": "UNOFFICIAL_FLAGGED_ESPN",
            "retrieved_at": now_iso(), "http_status": 200,
            "sha256": _sha(json.dumps({"provs": provs, "meta": meta}, sort_keys=True, default=str)),
            "enrichment": {"mode": "espn_fallback", "teams_rated": len(ratings),
                           "injury_rows": len(injury_rows), "historical_finals": len(historical), "weather_markets": len(weather_markets), "weather_diag": weather_diag, "prop_diag": prop_diag, "nfl_diag": nfl_diag, "ncaa_diag": ncaa_diag,
                           "markets_seen": len(markets), "slate_meta": meta,
                           "note": "ESPN unofficial (stats.nba.com unreachable from runners). "
                                   "Demo execution stays blocked by G04; projections/paper only."}}
    # execute_demo is forced off inside run_pipeline for non-OFFICIAL provenance.
    return run_pipeline(slate=slate, provenance=prov, execute_demo=execute_demo, client=client,
                        rebuild=rebuild, bankroll=bankroll)


def run_live(*, execute_demo: bool, client, rebuild: bool, bankroll, season: str | None = None) -> dict:
    """Official enrichment path. Raises on any incompleteness — caller falls
    back to labelled sample mode. Nothing is labelled OFFICIAL unless all
    three stat cuts fetched and at least one game matched a Kalshi market."""
    from . import live_slate
    season = season or os.environ.get("NBA_SEASON") or _default_season()
    schedule_payload, sched_prov = sports_data.fetch_json(sports_data.NBA_SCHEDULE_URL, "OFFICIAL")
    ratings, stats_meta = sports_data.fetch_team_stats_all(season, ARENAS)
    if not stats_meta.get("complete"):
        raise RuntimeError(f"team-stat cuts incomplete: {stats_meta.get('cuts_fetched')}")
    try:
        standings, _ = sports_data.fetch_standings(season, ARENAS)
    except Exception:
        standings = {}
    injury_rows: list[dict] = []
    inj_dir = DATA / "injuries"
    if inj_dir.exists():
        pdfs = sorted(inj_dir.glob("*.pdf"))
        if pdfs:
            injury_rows = sports_data.parse_injury_rows(
                sports_data.extract_pdf_text(pdfs[-1].read_bytes()))
    historical = []
    finals_path = DATA / "live" / "official_finals.jsonl"
    if finals_path.exists():
        for line in finals_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    historical.append(json.loads(line))
                except Exception:
                    pass
    markets: list[dict] = []
    public_client = client or KalshiDemoClient(signer=None)
    for series in ("KXNBAGAME", "KXN_MESSAGESAMPLE"):
        try:
            resp = public_client.list_markets(series_ticker=series, status="open", limit=100)
            markets.extend(resp.get("markets", []))
        except Exception as e:
            print(f"live market list {series}: {e}", file=sys.stderr)
    slate, meta = live_slate.build_live_slate(
        schedule_payload=schedule_payload, ratings=ratings, standings=standings,
        injury_rows=injury_rows, kalshi_markets=markets, historical_rows=historical)
    if not slate["games"]:
        raise RuntimeError(f"no live games matched (skipped {len(meta['skipped'])}): {meta['skipped'][:3]}")
    prop_diag_official: dict = {}
    try:
        prop_diag_official = _attach_live_props(slate, public_client)
    except Exception as e:
        print(f"prop market attach unavailable ({e}); continuing without", file=sys.stderr)
    from .utils import sha256_hex as _sha
    prov = {"source_url": sports_data.NBA_SCHEDULE_URL, "source_class": "OFFICIAL",
            "retrieved_at": now_iso(), "http_status": 200,
            "sha256": _sha(json.dumps({"stats": stats_meta["provenance"], "meta": meta},
                                      sort_keys=True, default=str)),
            "enrichment": {"season": season, "stats_meta": {k: stats_meta.get(k) for k in ("cuts_fetched", "complete", "teams_with_ratings")},
                           "standings_teams": len(standings), "injury_rows": len(injury_rows),
                           "historical_finals": len(historical), "markets_seen": len(markets), "prop_diag": prop_diag_official, "slate_meta": meta}}
    return run_pipeline(slate=slate, provenance=prov, execute_demo=execute_demo, client=client,
                        rebuild=rebuild, bankroll=bankroll)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="savehumanity.pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--fixture", action="store_true", help="use bundled sample slate (offline)")
    p_run.add_argument("--live", action="store_true", help="fetch official NBA schedule/injuries (Actions)")
    p_run.add_argument("--execute-demo", action="store_true")
    p_run.add_argument("--bankroll", type=float, default=None)
    p_run.add_argument("--season", default=None, help="NBA season e.g. 2026-27 (default: from date/env)")
    p_run.add_argument("--no-rebuild", action="store_true")
    p_set = sub.add_parser("settle"); p_set.add_argument("finals"); p_set.add_argument("--source-url", default="official-finals-file")
    sub.add_parser("settle-all")
    sub.add_parser("auth-check"); sub.add_parser("verify-ledger"); sub.add_parser("track")
    args = ap.parse_args(argv)

    if args.cmd == "auth-check":
        try:
            signer = KalshiSigner.from_env()
            client = KalshiDemoClient(signer=signer)
            bal = client.auth_check()
            print(json.dumps({"auth_check": "OK", "balance_keys": sorted(bal.keys()),
                              "balance": bal}, indent=2, default=str))
            return 0
        except Exception as e:
            print(json.dumps({"auth_check": "FAILED", "error": str(e),
                              "hint": "Add KALSHI_KEY_ID + KALSHI_PRIVATE_KEY (Kalshi DEMO Ed25519) as GitHub Actions secrets; check clock within 30s and key is demo-environment."}, indent=2))
            return 2
    if args.cmd == "verify-ledger":
        ok, msg = ledger_mod.Ledger(LEDGER_PATH).verify()
        print(json.dumps({"valid": ok, "message": msg}, indent=2))
        return 0 if ok else 2
    if args.cmd == "settle":
        print(json.dumps(settle_from_file(Path(args.finals), args.source_url), indent=2, default=str))
        return 0
    if args.cmd == "settle-all":
        # Settle against accumulated official finals (settlement-grade) and
        # ESPN-flagged finals (paper-shadow evidence only). Rehydrates the
        # journal from the committed export, exports outcomes back.
        out = {}
        for label, fname, src in (
                ("official", "official_finals.jsonl", sports_data.NBA_CDN_SCOREBOARD_URL),
                ("espn_flagged", "espn_finals.jsonl", sports_data.ESPN_NBA_SCOREBOARD_URL)):
            path = DATA / "live" / fname
            if not path.exists():
                out[label] = {"skipped": "finals file not present"}
                continue
            rows = []
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except Exception:
                        pass
            tmp = DATA / "live" / f"_settle_{label}.json"
            tmp.write_text(json.dumps({"results": rows}), encoding="utf-8")
            try:
                out[label] = settle_from_file(tmp, src)
            finally:
                tmp.unlink(missing_ok=True)
        try:
            out["props_espn_flagged"] = _settle_props_espn()
        except Exception as e:
            out["props_espn_flagged"] = {"error": str(e)[:200]}
        print(json.dumps(out, indent=2, default=str))
        return 0
    if args.cmd == "track":
        # Public market poll (no key needed); fails soft with a logged reason.
        try:
            client = KalshiDemoClient(signer=None)
            journal = TradeJournal(DB_PATH)
            count = 0
            # Verified series (2026-12-28 recon): weather NY, BTC/ETH hourly,
            # Fed level+decision, CPI, SPX/Nasdaq-100 intraday, gold daily,
            # NFL/NBA game markets, 2028 election nominee/party (KXPRESNOMD/R,
            # KXPRESPARTY). Poll fail-soft per series.
            for series in ["KXHIGHNY", "KXBTCD", "KXETHD", "KXFED", "KXFEDDECISION",
                           "KXCPI", "KXINXU", "KXNASDAQ100U", "KXGOLDD", "KXNFLGAME", "KXNBAGAME",
                           "KXPRESNOMD", "KXPRESNOMR", "KXPRESPARTY"]:
                try:
                    resp = client.list_markets(series_ticker=series, limit=20)
                    for m in resp.get("markets", []):
                        price = None
                        for key in ("yes_bid_dollars", "last_price_dollars"):
                            if m.get(key) is not None:
                                price = float(m[key]); break
                        journal.record_tick(m.get("ticker", series), price, source="kalshi-demo-rest-track")
                        # durable append-only archive committed by the tracker workflow
                        # (the SQLite journal is local/ephemeral by design)
                        ticks_path = DATA / "price_ticks.jsonl"
                        ticks_path.parent.mkdir(parents=True, exist_ok=True)
                        with ticks_path.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps({"ticker": m.get("ticker", series), "price_usd": price,
                                                 "ts_iso": now_iso(), "source": "kalshi-demo-rest-track"}) + "\n")
                        count += 1
                except Exception as e:
                    print(f"track {series}: {e}", file=sys.stderr)
            journal.close()
            print(json.dumps({"tracked_ticks_added_max": count}))
            return 0
        except Exception as e:
            print(json.dumps({"track": "FAILED", "error": str(e)})); return 2

    # run
    client, execute = None, False
    if args.execute_demo:
        try:
            signer = KalshiSigner.from_env()
            client = KalshiDemoClient(signer=signer)
            client.auth_check()  # read-only first
            execute = True
        except Exception as e:
            print(f"Demo execution unavailable, continuing PAPER-only: {e}", file=sys.stderr)
            client, execute = None, False
    if args.fixture or not args.live:
        slate, prov = sports_data.bundled_fixture(FIXTURE)
        result = run_pipeline(slate=slate, provenance=prov, execute_demo=execute, client=client,
                              rebuild=not args.no_rebuild, bankroll=args.bankroll)
    else:
        # Live: full official enrichment (schedule + team stats x3 + standings +
        # injuries + Kalshi market matching). Any incompleteness falls back to
        # the labelled bundled sample — never upgraded by assertion.
        errors: dict[str, str] = {}
        try:
            result = run_live(execute_demo=execute, client=client, rebuild=not args.no_rebuild,
                              bankroll=args.bankroll, season=args.season)
        except Exception as e:
            errors["official"] = str(e)[:400]
            print(f"Official enrichment unavailable ({e}); trying ESPN-flagged fallback.", file=sys.stderr)
            try:
                result = _run_live_espn(execute_demo=execute, client=client,
                                        rebuild=not args.no_rebuild, bankroll=args.bankroll)
            except Exception as e2:
                errors["espn_fallback"] = str(e2)[:400]
                print(f"ESPN fallback unavailable ({e2}); falling back to labelled bundled sample.", file=sys.stderr)
                try:
                    DATA.mkdir(parents=True, exist_ok=True)
                    (DATA / "live_enrichment_result.json").write_text(json.dumps(
                        {"recorded_at_utc": now_iso(), "errors": errors,
                         "fallback": "BUNDLED_SAMPLE_NOT_OFFICIAL"}, indent=2) + "\n", encoding="utf-8")
                except Exception:
                    pass
                slate, prov = sports_data.bundled_fixture(FIXTURE)
                result = run_pipeline(slate=slate, provenance=prov, execute_demo=False, client=None,
                                      rebuild=not args.no_rebuild, bankroll=args.bankroll)
    print(json.dumps({k: result.get(k) for k in ("decisions", "settled", "ledger_valid", "ledger_message", "ledger_entries", "report", "live_official", "bets_surface_live")}, indent=2, default=str))
    print(json.dumps({"backtest": result.get("backtest"), "summary": result.get("summary")}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
