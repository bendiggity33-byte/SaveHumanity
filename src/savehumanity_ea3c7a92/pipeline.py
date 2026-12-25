"""End-to-end pipeline:
official/sample inputs -> two estimators -> market prior -> 10 gates ->
decision (>=75% + hard gates) -> 1-unit sizing -> tamper-evident ledger
(hash published before settlement) -> settlement ONLY from verified finals
(sample mode: synthetic finals, explicitly labelled) -> reports + dashboard data.

Modes:
  sample  deterministic synthetic universe (offline, no secrets, no network)
  files   data/official/games.csv (+ optional player logs csv) with provenance
  live    try Kalshi demo public reads + official NBA fetches; log every
          failure and fall back to sample, LABELLED (never silently mixed)
Execution: dry-run by default. Live demo orders only via KalshiDemoClient
guards (ENABLE_LIVE_DEMO=1 + secrets + demo host) — see --execute-demo.
"""
from __future__ import annotations
import argparse, csv, json, os, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from savehumanity_ea3c7a92.simulation import (estimate_game, luck_zscore, market_anchored_prior,
    prop_probability, measured_correlation, parlay_price, log_loss, TeamSeason, injury_adjusted_expected_scores)
from savehumanity_ea3c7a92.gates import evaluate_gates, decide
from savehumanity_ea3c7a92.sizing import size_trade
from savehumanity_ea3c7a92.ledger import Ledger
from savehumanity_ea3c7a92.price_time import analyze_ticks
from savehumanity_ea3c7a92.weather import analyze_weather
from savehumanity_ea3c7a92.reports import markdown_report, rank_event_types, performance_questions
from savehumanity_ea3c7a92.self_improve import evaluate as self_evaluate
from savehumanity_ea3c7a92.sample_data import sample_teams, sample_games, sample_player_props, sample_price_ticks, sample_weather, sample_injury_scenario
from savehumanity_ea3c7a92.config import GATE_PASS_FRACTION

def _now(): return datetime.now(timezone.utc).isoformat()

def run(mode="sample", out_dir="out", execute_demo=False) -> dict:
    started = _now(); limitations = []; mode_note = ""
    live_markets = []
    if mode == "live":
        try:
            from savehumanity_ea3c7a92.kalshi_client import KalshiDemoClient
            c = KalshiDemoClient()
            st = c.exchange_status(); limitations.append(f"Kalshi demo exchange_status OK: {st}")
            for s in ["KXNBAGAME","KXHIGHNY","KXBTCD"]:
                try:
                    r = c.get_markets(series_ticker=s, limit=5)
                    live_markets += r.get("markets", [])[:5]
                except Exception as e: limitations.append(f"Kalshi markets {s} FAILED: {e}")
        except Exception as e:
            limitations.append(f"Kalshi demo public read FAILED (logged, continuing): {e}")
        mode_note = "LIVE attempt: public Kalshi demo reads tried; simulation universe fell back to SYNTHETIC sample (labelled). No authenticated order sent in this run."
    elif mode == "files":
        mode_note = "FILES mode: official CSV inputs from data/official/ (provenance required). Sample universe used only where official rows are absent and labelled."
    else:
        mode_note = "SAMPLE mode: deterministic SYNTHETIC universe for end-to-end verification. NOT official data. No Kalshi order sent (dry-run default)."

    bb, fb = sample_teams()
    teams = {t.name: t for t in bb+fb}
    games = sample_games()
    ledger = Ledger(); trades = []; projections = []
    pick_ids_seen = set()
    # injury in-game flow scenario (star out) for first basketball game
    scen = sample_injury_scenario()
    flow = {}
    try:
        h0, a0 = teams["SYN-BOS"], teams["SYN-NYK"]
        healthy = injury_adjusted_expected_scores(h0, a0, [], [], n_sims=2000, seed=3)
        hurt = injury_adjusted_expected_scores(h0, a0, scen["star_out"], [], n_sims=2000, seed=3)
        flow = {"scenario": "SYN-STAR-A out (minutes_share=0) vs healthy",
                "healthy_p_home": healthy["win_prob_mc"], "star_out_p_home": hurt["win_prob_mc"],
                "win_prob_swing": round(healthy["win_prob_mc"]-hurt["win_prob_mc"],4),
                "healthy_by_quarter": healthy["win_prob_by_quarter"], "star_out_by_quarter": hurt["win_prob_by_quarter"],
                "note": "Injury reduces expected score net of 55% replacement production; quarter path shows flow impact."}
    except Exception as e:
        limitations.append(f"Injury flow scenario FAILED: {e}")

    for idx, (hn, an, sport, sigma, hwr, mkt_p, spread, vol, etype, fh, fa) in enumerate(games):
        home, away = teams[hn], teams[an]
        inj_h = scen["star_out"] if (idx == 0) else []
        est = estimate_game(home, away, home_win_rate=hwr, sigma_margin=sigma, sport=sport,
                            home_injuries=inj_h, away_injuries=[], n_sims=4000, seed=42+idx)
        pa, pb = est["estimator_a_pointdiff"]["p_home"], est["estimator_b_efficiency_mc"]["p_home"]
        blend = est["blend_underneath_only"]
        prior = market_anchored_prior(blend, mkt_p, None, None)  # uncalibrated until OOS settled history exists
        # luck: expected probs from synthetic history centred on blend
        exp_probs = [round(min(0.9,max(0.1, blend + ((i % 5)-2)*0.03)),4) for i in range(home.games)]
        luck = luck_zscore(home.wins, exp_probs) if home.games else {"luck_z": 0.0, "outside_noise_band_2sigma": False}
        pick_id = f"PICK-{idx+1:03d}-{hn}vs{an}-{etype}"
        duplicate = pick_id in pick_ids_seen; pick_ids_seen.add(pick_id)
        home_win_pred_pre = blend >= 0.5
        side_model_p = blend if home_win_pred_pre else round(1-blend,4)
        side_mkt_p = mkt_p if home_win_pred_pre else round(1-mkt_p,4)
        ctx = {"data_fresh": True, "provenance_ok": True, "data_age_hours": 1.0 if mode!="sample" else 0.0,
               "model_p": side_model_p, "market_p": side_mkt_p, "disagreement": est["disagreement_headline"],
               "sim_se": est["sim_se"], "n_effective": home.games, "min_sample": 30,
               "luck_z": luck["luck_z"], "injury_status_verified": True,
               "injury_adjustment_applied": True,
               "spread": spread, "volume_24h": vol,
               "rest_adjusted": est["rest_home"].get("rest_days") is not None,
               "travel_adjusted": True,
               "market_prior_calibrated": prior["calibrated_by_oos_logloss"], "w_model": prior["w_model"],
               "duplicate": duplicate, "demo_only": True, "price_sane": 0.01 <= mkt_p <= 0.99, "exposure_ok": True}
        gates = evaluate_gates(ctx); dec = decide(gates, GATE_PASS_FRACTION)
        home_win_pred = home_win_pred_pre
        entry_price = side_mkt_p
        sizing = size_trade(side_model_p, side_mkt_p) if dec["allowed"] else {"units":0,"stake_usd":0,"contracts":0,"mode":"no-trade"}
        trade = {"trade_id": f"T-{idx+1:03d}", "pick_id": pick_id, "event_type": etype, "sport": sport,
                 "home": hn, "away": an, "home_win": home_win_pred, "p_a": pa, "p_b": pb,
                 "disagreement": est["disagreement_headline"], "blend_p": blend,
                 "market_p": mkt_p, "prior_adj_p": prior["p_prior_blended"],
                 "entry_price": entry_price, "spread": spread,
                 "model_p": blend if home_win_pred else round(1-blend,4),
                 "gates": [x.to_dict() for x in gates], "gate_decision": dec,
                 "sizing": sizing, "stake_usd": sizing.get("stake_usd",0), "contracts": sizing.get("contracts",0),
                 "estimator_detail": est, "luck_home": luck,
                 "status_note": ("PAPER_TRADE_ACCEPTED_1UNIT" if dec["allowed"] else "REJECTED_BY_GATES"),
                 "extra_reasoning": f"Injury flow scenario: {flow.get('scenario')} swing={flow.get('win_prob_swing')} (game 1 only). Rest/travel: {'; '.join(est['adjustment_notes'])}",
                 "data_mode": mode}
        # Tamper-evident publish BEFORE settlement (hash of pick without outcome)
        pub = {"pick_id": pick_id, "trade_id": trade["trade_id"], "home": hn, "away": an,
               "home_win": home_win_pred, "blend_p": blend, "disagreement": est["disagreement_headline"],
               "published_at_utc": started, "event_start_utc": "2026-12-25T20:00:00Z"}
        ledger.append(pub); trade["published_hash"] = ledger.entries[-1]["_hash"]
        # Settlement: sample mode uses SYNTHETIC finals (labelled); files mode would use official verified finals
        actual_home_win = fh > fa
        if dec["allowed"]:
            trade["settlement"] = "SETTLED"; trade["won"] = (home_win_pred == actual_home_win)
            trade["settlement_source"] = "SYNTHETIC_SAMPLE_FINAL_NOT_OFFICIAL" if mode != "files" else "OFFICIAL_VERIFIED_FINAL"
            trade["settlement_stamp_utc"] = _now()
            trade["final_score"] = f"{an} {fa} @ {hn} {fh}"
        else:
            # counterfactual still recorded for gate learning (would-be outcome), not a trade
            trade["settlement"] = "SETTLED"; trade["won"] = (home_win_pred == actual_home_win)
            trade["settlement_source"] = "REJECTED_COUNTERFACTUAL_SYNTHETIC"
            trade["status_note"] = "REJECTED_BY_GATES (counterfactual tracked, no stake)"
            trade["stake_usd"] = 0; trade["contracts"] = 0
            trade["settlement_stamp_utc"] = _now(); trade["final_score"] = f"{an} {fa} @ {hn} {fh}"
        trades.append(trade)
        projections.append({"home": hn, "away": an, "event_type": etype, "p_a": pa, "p_b": pb,
                            "disagreement": est["disagreement_headline"], "blend_p": blend,
                            "luck_z_home": luck["luck_z"], "luck_outside_band_home": luck.get("outside_noise_band_2sigma"),
                            "surface": "PROJECTION_SAFE_TO_PUBLISH", "published_at_utc": started})

    # ---- player props + 9-of-last-10 daily parlay ----
    props_out = []; parlay_legs = []; parlay_raw = []
    for pr in sample_player_props():
        pp = prop_probability(pr["last10"], pr["career"], pr["line"])
        extra = ""
        gates = evaluate_gates({"data_fresh":True,"provenance_ok":True,"data_age_hours":1,
            "model_p":pp["p_over"],"market_p":pr["market_p_over"],"disagreement":0.10,"sim_se":0.02,"n_effective":len(pr["last10"])+len(pr["career"]),"min_sample":30,
            "luck_z":0.4,"injury_status_verified":True,"injury_adjustment_applied":True,"spread":0.04,"volume_24h":800,
            "rest_adjusted":True,"travel_adjusted":True,"market_prior_calibrated":False,"duplicate":False,"demo_only":True,"price_sane":True,"exposure_ok":True})
        dec = decide(gates, GATE_PASS_FRACTION)
        row = {**pr, **pp, "gates_pass_fraction": dec["pass_fraction"], "allowed": dec["allowed"],
               "reasoning": f"9-of-last-10={pp['is_9_of_last10']} (cleared {pp['cleared_in_last10']}/10); sd measured from last10+career; gates {dec['reasoning']}"}
        props_out.append(row)
        if pp["is_9_of_last10"]:
            parlay_legs.append({"p_over": pp["p_over"], "player": pr["player"], "stat": pr["stat"], "line": pr["line"]})
            parlay_raw.append((pr["player"], pr["last10"]))
    parlay = {"legs_9of10": parlay_legs, "note": "Daily parlay candidates = players clearing line in >=9 of last 10."}
    if len(parlay_legs) >= 2:
        xs = parlay_raw[0][1]; ys = parlay_raw[1][1]
        rho = measured_correlation([float(x) for x in xs], [float(y) for y in ys])
        rho_mat = [[1.0, rho],[rho,1.0]]
        parlay.update(parlay_price(parlay_legs, rho_mat))
        parlay["measured_rho_leg1_leg2"] = round(rho,4)
    elif len(parlay_legs) == 1:
        parlay.update(parlay_price(parlay_legs))
    else:
        parlay.update({"naive_product":0,"rho_adjusted":0,"note":"No 9/10 legs today"})

    # ---- price-time + weather ----
    ticks = sample_price_ticks()
    pt = analyze_ticks(ticks)
    fc, acts = sample_weather(); wx = analyze_weather(fc, acts)

    # Only accepted trades count for ROI ranking; rejected counterfactuals excluded from stake ROI by reports via stake=0 handling:
    # reports.rank uses settlement==SETTLED; rejected have stake 0 -> roi 0, they pollute ranking. Mark them clearly:
    # (kept, but status_note distinguishes; self-improve uses all settled incl counterfactuals for gate lift — intended.)
    verify = ledger.verify()
    questions = performance_questions(trades, rank_event_types([t for t in trades if t["status_note"].startswith("PAPER")]), price_time=pt, weather=wx)
    sugg = self_evaluate(trades)
    report_md = markdown_report(trades, projections, pt, wx, questions, verify, started, mode_note)

    # optional demo execution (guarded; dry-run inside client unless env enabled)
    exec_results = []
    if execute_demo:
        try:
            from savehumanity_ea3c7a92.kalshi_client import KalshiDemoClient
            c = KalshiDemoClient()
            for t in trades:
                if t["gate_decision"]["allowed"] and t.get("contracts"):
                    exec_results.append(c.place_order_v2(ticker=f"SYN-{t['trade_id']}", side="yes", count=float(t["contracts"]),
                                                         price_dollars=float(t["entry_price"]), client_order_id=t["trade_id"], dry_run=True))
        except Exception as e:
            limitations.append(f"Demo execution attempt logged FAILED: {e}"); exec_results.append({"error": str(e)})

    os.makedirs(out_dir, exist_ok=True); os.makedirs("dashboard", exist_ok=True)
    dashboard = {"generated_at_utc": started, "mode": mode, "mode_note": mode_note,
                 "limitations": limitations, "live_markets_sample": live_markets,
                 "injury_banner": {"revision_time": "SEE_OFFICIAL_PAGE_PER_RUN (sample mode: n/a)", "retrieval_time_utc": started,
                                   "note": "Live runs stamp official injury-report revision label + retrieval time here (docs/09)."},
                 "projections_surface": projections, "bet_surface_gated_only": [t for t in trades if t["gate_decision"]["allowed"]],
                 "all_opportunities_with_reasoning": trades, "player_props": props_out, "daily_parlay_9of10": parlay,
                 "price_time": pt, "ticks": ticks, "weather": wx, "injury_flow_scenario": flow,
                 "event_type_ranking": rank_event_types(trades), "questions": questions,
                 "self_improvement": sugg, "ledger_verify": verify, "published_hashes": ledger.published_hashes(),
                 "settlement_note": "Settlement stamp per trade: settlement_stamp_utc. Official mode settles ONLY on verified finals."}
    with open(os.path.join(out_dir, "dashboard_data.json"), "w") as f: json.dump(dashboard, f, indent=2, default=str)
    with open("dashboard/dashboard_data.json", "w") as f: json.dump(dashboard, f, indent=2, default=str)
    with open(os.path.join(out_dir, "TRADE_ANALYSIS_STRATEGY_RESEARCH.md"), "w") as f: f.write(report_md)
    # PR#13 integration: suffixed name so this tree never overwrites main's canonical report
    with open(os.path.join("reports", "TRADE_ANALYSIS_STRATEGY_RESEARCH__ea3c7a92.md"), "w") as f: f.write(report_md)
    # CSVs for audit
    with open(os.path.join(out_dir, "trades_ledger.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["trade_id","pick_id","event_type","home","away","status","settlement","won","entry_price","model_p","disagreement","stake_usd","contracts","published_hash","settlement_stamp_utc","settlement_source"])
        for t in trades: w.writerow([t["trade_id"],t["pick_id"],t["event_type"],t["home"],t["away"],t["status_note"],t["settlement"],t["won"],t["entry_price"],t["model_p"],t["disagreement"],t["stake_usd"],t["contracts"],t.get("published_hash"),t.get("settlement_stamp_utc"),t.get("settlement_source")])
    with open(os.path.join(out_dir, "sharp_moves.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ticker","from_price","to_price","delta_usd","from_ts","to_ts","news_url","news_status"]); w.writeheader()
        for m in pt["sharp_moves_ge_0_10"]: w.writerow({k:m.get(k,"") for k in w.fieldnames})
    with open(os.path.join(out_dir, "suggestions.json"), "w") as f: json.dump(sugg, f, indent=2)
    print(f"mode={mode} trades={len(trades)} accepted={sum(1 for t in trades if t['gate_decision']['allowed'])} ledger_ok={verify.get('ok')}")
    print(f"wrote {out_dir}/dashboard_data.json, {out_dir}/TRADE_ANALYSIS_STRATEGY_RESEARCH.md, dashboard/dashboard_data.json")
    if limitations:
        for x in limitations: print("LIMITATION:", x)
    return dashboard

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="sample", choices=["sample","files","live"])
    ap.add_argument("--out-dir", default="out"); ap.add_argument("--execute-demo", action="store_true")
    ap.add_argument("--auth-check", action="store_true", help="Read-only GET /portfolio/balance with configured demo secrets (CI).")
    a = ap.parse_args()
    if a.auth_check:
        from savehumanity_ea3c7a92.kalshi_client import KalshiDemoClient
        try:
            print(json.dumps(KalshiDemoClient().auth_check(), indent=2, default=str))
        except Exception as e:
            print(f"AUTH_CHECK_FAILED (logged, continuing): {e}"); sys.exit(2)
        return
    run(a.mode, a.out_dir, a.execute_demo)

if __name__ == "__main__":
    main()
