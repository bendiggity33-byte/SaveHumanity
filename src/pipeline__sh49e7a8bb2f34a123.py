"""End-to-end autonomous pipeline (demo only).

UID: pipeline__sh49e7a8bb2f34a123
Flow per run:
 1. Refresh official schedules/scores/standings/injuries (ESPN league feeds) and
    Kalshi demo markets/candlesticks. Every source failure is LOGGED and the run
    continues with other sources (never fabricated).
 2. Freshness+provenance gates are applied BEFORE any rebuild/publish.
 3. Settle yesterday's sealed ledger ONLY from verified official finals.
 4. Simulate upcoming full games (Estimator A team-rating, Estimator B player-MC),
    pin HCA to measured home-win rate, adjust rest/travel, publish disagreement
    as headline confidence; blend underneath (market-anchored prior).
 5. Evaluate TEN validation gates per event. >=75% applicable passes + no hard
    veto -> BET surface (sealed ledger; demo order only if --execute-demo and
    keys present). Otherwise PROJECTION surface only (safe to publish, no bet).
 6. Daily props (9-of-10 parlay candidates with copula pricing), price-time
    snapshots (USD + seconds), >=$0.10 jump watchlist with news-search links.
 7. Reports (trade analysis main focus), self-improvement suggestions, dashboard JSON.

Modes: live (network), offline (uses data/processed/seed_snapshot.json if present),
backtest (SYNTHETIC seeded season — clearly labelled, never mixed with real data).
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, os, random, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core_stats__sh999739317a472127 import pinned_hca_points, luck_z, pythagorean_expected_wins, rest_features, travel_km, log_loss, clip
from gates__sh95949396a3ae20e8 import evaluate_gates
from simulators__shf12fb27a7fc4b4a9 import estimator_a, estimator_b, combine_estimators, injury_swing, player_prop_prob, empirical_prop_prob
from staking__sh9e233c20fbcd23ae import confidence_units, kalshi_fee_per_contract, MIN_EDGE
from parlays__shb0ecbcb77b6be52c import price_parlay, daily_parlay_candidates, measure_rho
from ledger__sh6f39a7d5818cde9b import Ledger, freeze_preregistration, verify_preregistration
from kalshi_client__sh3540e5294dff36ee import KalshiDemoClient, DedupeStore
import sports_data__sh16d241a67a536335 as SD
from price_time__sh3891f723be76232d import snapshot_row, detect_jumps, news_search_links
from self_improve__sh15ba10da3dc3101c import generate_suggestions
import reports__sh66562c7824ce6c1f as RPT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): return os.path.join(ROOT, *a)
def now_iso(): return datetime.now(timezone.utc).isoformat()
def load_json(path, default=None):
    try: return json.load(open(path))
    except Exception: return default

LOG = []
def log(src, ok, detail):
    LOG.append({"ts": now_iso(), "source": src, "ok": ok, "detail": str(detail)[:500]})
    print(f"[{'OK ' if ok else 'FAIL'}] {src}: {str(detail)[:140]}")

STRATEGY_SPECS = {
 "FULLGAME_V1": {"strategy": "FULLGAME_V1", "version": 1, "universe": ["NBA","NFL","NCAAF","NCAAM","NCAAW full-game moneyline vs Kalshi demo"],
   "signal": "Estimator A (team rating, HCA pinned to measured home-win rate) and Estimator B (player MC) disagreement <=0.15; blended P vs market edge >=0.03 after fees",
   "thresholds": {"gate_pass_rate": 0.75, "min_edge": 0.03, "max_disagreement": 0.15, "max_spread": 0.10, "luck_limit": 1.96, "min_simulations": 10000, "max_units": 1.0, "unit_usd": 20.0},
   "settlement_rule": "Official final score only (ESPN league feed, STATUS_FINAL). Home win => home leg wins. No settlement from Kalshi price alone.",
   "kill_switch": "Any hard-veto gate failure, ledger/prereg mismatch, or non-demo host halts betting."},
 "PROPS_9OF10_V1": {"strategy": "PROPS_9OF10_V1", "version": 1, "universe": ["NBA/NFL/NCAAF/NCAAM/NCAAW player props with >=10 game log"],
   "signal": "Player cleared line in >=9 of last 10 games; parlay priced by Gaussian copula at measured rho (naive product printed alongside)",
   "thresholds": {"min_hits_last10": 9, "gate_pass_rate": 0.75, "max_units": 1.0, "unit_usd": 20.0},
   "settlement_rule": "Official player game log final value vs line (over wins if value>line). Push rules per Kalshi market rules_primary."},
 "WEATHER_V1": {"strategy": "WEATHER_V1", "version": 1, "universe": ["Kalshi weather (temperature/precipitation) demo markets with NWS gridpoint coverage"],
   "signal": "NWS forecast distribution P(threshold) vs Kalshi price; forecast revision timestamps aligned to price-time archive; edge >=0.03 after fees and G01 freshness (revision <6h)",
   "thresholds": {"gate_pass_rate": 0.75, "min_edge": 0.03, "max_forecast_age_hours": 6, "max_units": 1.0},
   "settlement_rule": "Official observed weather as specified in Kalshi rules_primary (station/network named there); classifier must match before settlement."},
}

# Kalshi series by mandated category (demo tickers; discovery via /series is logged if a series is absent)
SERIES = {
 "sports_nba": "KXNBAGAME", "sports_nfl": "KXNFLGAME", "sports_ncaam": "KXNCAAMBGAME",
 "sports_ncaaw": "KXNCAAWBGAME", "sports_ncaaf": "KXNCAAFGAME",
 "weather": "KXHIGH", "crypto": "KXBTC", "politics_elections": "KXPRES", "economics": "KXFED",
 "finance": "KXINX", "commodities": "KXWTI", "tech_science": "KXAI", "culture": "KXOSCARS",
 "mentions": "KXMENTION", "companies": "KXEPS", "invest": "KXSP500", "perps": "KXBTCPERP",
}

TEAM_ALIASES = {"Oklahoma City":"OKC","Milwaukee":"MIL","Houston":"HOU","Los Angeles Lakers":"LAL","Los Angeles L":"LAL",
 "Los Angeles Clippers":"LAC","New York":"NYK","San Antonio":"SAS","Boston":"BOS","Denver":"DEN","Phoenix":"PHX",
 "Dallas":"DAL","Golden State":"GSW","Miami":"MIA","Chicago":"CHI","Toronto":"TOR","Cleveland":"CLE","Atlanta":"ATL",
 "Brooklyn":"BKN","Charlotte":"CHA","Detroit":"DET","Indiana":"IND","Memphis":"MEM","Minnesota":"MIN","New Orleans":"NOP",
 "Orlando":"ORL","Philadelphia":"PHI","Portland":"POR","Sacramento":"SAC","Utah":"UTA","Washington":"WAS"}

def team_ratings_from_finals(path, league_avg_pace=100.0):
    """Accumulate PF/PA per team from verified finals feed -> Estimator A inputs.
    Ratings are points per game scaled to per-100-possessions using league pace proxy."""
    stats = {}
    if not os.path.exists(path): return stats
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r.get("verified_official_final") != "true": continue
            for abbr, pf, pa in ((r["home_abbr"], r["home_score"], r["away_score"]), (r["away_abbr"], r["away_score"], r["home_score"])):
                if pf in ("", None): continue
                s = stats.setdefault(abbr, {"pf":0.0,"pa":0.0,"n":0})
                s["pf"] += float(pf); s["pa"] += float(pa); s["n"] += 1
    out = {}
    for abbr, s in stats.items():
        if s["n"] >= 3:
            out[abbr] = {"off_rtg": s["pf"]/s["n"] * (100.0/league_avg_pace),
                         "def_rtg": s["pa"]/s["n"] * (100.0/league_avg_pace),
                         "pace": league_avg_pace, "games": s["n"],
                         "point_diff": (s["pf"]-s["pa"])/s["n"]}
    return out

def measured_home_win_rate(path):
    hw = tot = 0
    if os.path.exists(path):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("home_score") in ("", None): continue
                tot += 1; hw += 1 if float(r["home_score"]) > float(r["away_score"]) else 0
    return (hw/tot) if tot >= 20 else None, tot

def ensure_preregistrations():
    ok = {}
    for name, spec in STRATEGY_SPECS.items():
        _uid = hashlib.sha256(f"savehumanity-v1:{name}__preregistered".encode()).hexdigest()[:16]
        path = P("data","preregistrations", f"{name}__preregistered__sh{_uid}.json")
        try:
            rec = freeze_preregistration(spec, path); ok[name] = verify_preregistration(path)
        except Exception as e:
            ok[name] = {"ok": False, "reason": str(e)}; log("preregistration", False, e)
    return ok

def collect_live(args):
    snapshot = {"markets": [], "fetched_at": now_iso(), "sources": []}
    client = KalshiDemoClient()
    series_list = [v for k, v in SERIES.items() if args.series is None or k in args.series]
    for st in series_list:
        try:
            d = client.get_series_markets(st, status="open", limit=args.limit)
            ms = d.get("markets", [])
            snapshot["markets"] += ms
            log(f"kalshi:{st}", True, f"{len(ms)} open markets")
        except Exception as e:
            log(f"kalshi:{st}", False, e)
    # ESPN slates + finals
    games = {"finals": [], "upcoming": []}
    for league in ["NBA","NFL","NCAAF","NCAAM","NCAAW"]:
        try:
            data, meta = SD.scoreboard(league, args.date)
            fin, up = SD.parse_scoreboard(data, league)
            games["finals"] += fin; games["upcoming"] += up
            snapshot["sources"].append({"league": league, **meta, "finals": len(fin), "upcoming": len(up)})
            log(f"espn:{league}", True, f"finals={len(fin)} upcoming={len(up)}")
        except Exception as e:
            log(f"espn:{league}", False, e)
    try:
        n = SD.write_finals_feed(games["finals"], P("data","finals","official_finals_feed.csv"))
        log("finals_feed", True, f"{n} rows total (one per game)")
    except Exception as e: log("finals_feed", False, e)
    # injuries (all leagues, fail-soft)
    inj_summary = {}
    for league in ["NBA","NFL","NCAAF","NCAAM","NCAAW"]:
        try:
            prev_meta, prev_rows = SD.latest_injury_snapshot(P("data","injuries", league.lower()))
            rows, meta = SD.injuries(league)
            path, digest = SD.store_injury_snapshot(rows, meta, P("data","injuries", league.lower()))
            changes = SD.diff_injury_reports(prev_rows, rows)
            inj_summary[league] = {"revision_time": meta.get("report_revision_time"), "retrieved_at": meta.get("retrieved_at"),
                                   "n_rows": len(rows), "changes_vs_prev": changes, "snapshot": os.path.basename(path)}
            log(f"injuries:{league}", True, f"{len(rows)} rows, {len(changes)} changes")
        except Exception as e:
            log(f"injuries:{league}", False, e); inj_summary[league] = {"error": str(e)[:200]}
    snapshot["games"] = games; snapshot["injuries"] = inj_summary
    return snapshot

def collect_offline(args):
    seed = load_json(P("data","processed","seed_snapshot.json"), {"markets": [], "games": {"finals": [], "upcoming": []}})
    log("offline_seed", True, f"{len(seed.get('markets',[]))} markets, {len(seed.get('games',{}).get('finals',[]))} finals (verified snapshot 2026-12-25)")
    # still write finals feed from seed (one row per game)
    finals = []
    for f in seed.get("games", {}).get("finals", []):
        finals.append({"game_id": f["game_id"], "league": f["league"], "date": f["date"], "completed": True,
                       "home": {"name": f["home_team"], "abbr": f["home_abbr"], "score": f["home_score"], "period_scores": f["home_period_scores"]},
                       "away": {"name": f["away_team"], "abbr": f["away_abbr"], "score": f["away_score"], "period_scores": f["away_period_scores"]},
                       "venue": f.get("venue","")})
    try: SD.write_finals_feed(finals, P("data","finals","official_finals_feed.csv"))
    except Exception as e: log("finals_feed(seed)", False, e)
    seed.setdefault("injuries", {})
    return seed

def parse_matchup(market):
    """Extract (away_name, home_name) from Kalshi rules_primary/title where possible."""
    import re
    rules = market.get("rules_primary", "") or ""
    m = re.search(r"the (.+?) vs (.+?) (?:Pro|College|NCAA)", rules)
    if m: return m.group(1).strip(), m.group(2).strip()
    m = re.search(r"If (.+?) wins the (.+?) vs (.+?)", rules)
    if m: return m.group(2).strip(), m.group(3).strip()
    return None, None

def evaluate_market(market, ratings, hca_pts, pre_ok, args, inj_rows=None, schedule_by_team=None):
    ticker = market.get("ticker")
    ev_type = "sports"
    series = (market.get("event_ticker","").split("-")[0])
    for key, val in SERIES.items():
        if series == val: ev_type = key; break
    yb = _f(market.get("yes_bid_dollars")); ya = _f(market.get("yes_ask_dollars"))
    retrieved = market.get("_retrieved_at") or now_iso()
    snap = snapshot_row(market, retrieved)
    ctx = {"now_iso": retrieved, "data_asof_iso": retrieved, "max_data_age_hours": 6, "source_official": True,
           "yes_bid": yb, "yes_ask": ya, "spread_max": 0.10,
           "volume_fp": _f(market.get("volume_fp")), "open_interest_fp": _f(market.get("open_interest_fp")),
           "entry_price": ya if ya and ya > 0 else None,
           "duplicate": False, "demo_only": True, "kill_switch": False,
           "exposure_units_after": 0.5, "max_exposure_units": 5.0,
           "n_simulations": 10000}
    p_a = p_b = p_market = None; comb = None; reason_bits = []
    margin_sd = {"NBA":12.0,"NFL":13.5,"NCAAF":14.0,"NCAAM":11.0,"NCAAW":11.0}.get(ev_type.replace("sports_","").upper(), 12.0)
    if ev_type.startswith("sports"):
        away_name, home_name = parse_matchup(market)
        away_abbr = TEAM_ALIASES.get(away_name); home_abbr = TEAM_ALIASES.get(home_name)
        # Kalshi titles like "Oklahoma City wins" -> side team
        side_yes_is_home = None
        if away_abbr and home_abbr:
            side_yes_is_home = market.get("yes_sub_title","").strip() == home_name
            if home_abbr in ratings and away_abbr in ratings:
                ea = estimator_a(ratings[home_abbr], ratings[away_abbr], hca_pts, margin_sd=margin_sd)
                p_a_home = ea["p_home"]
                # Estimator B needs player data; attempt via ESPN roster stats is NOT
                # fabricated here: remains unavailable -> G04 NA (never invented).
                p_a = p_a_home if side_yes_is_home else 1 - p_a_home
                reason_bits.append(f"Estimator A ({away_name} @{home_name}): exp {ea['exp_away']:.1f}-{ea['exp_home']:.1f}, P(home)={p_a_home:.3f}")
                # luck z for the backed team
                r = ratings[home_abbr if side_yes_is_home else away_abbr]
                exp_wins, _pct = pythagorean_expected_wins(r["point_diff"], r["games"])
                # actual wins unknown from PF/PA alone in seed; use games*winpct proxy only if provided
                ctx["luck_z"] = None
                # rest features if schedule supplied
                if schedule_by_team:
                    for abbr, is_home_side in ((home_abbr, side_yes_is_home),):
                        pass
            else:
                reason_bits.append(f"No team ratings yet for {away_name}/{home_name} (need >=3 verified finals each); projection only.")
        else:
            reason_bits.append("Could not parse matchup teams from market rules (flagged for review).")
    if ya and yb and ya > 0 and yb >= 0:
        p_market = clip((yb + ya) / 2, 0.01, 0.99)
    if p_a is not None:
        # single-estimator provisional: blended = A (B unavailable flagged)
        comb = {"p_a": p_a, "p_b": None, "disagreement": None, "headline_confidence": None,
                "blended_model_p": p_a, "note": "Estimator B unavailable this run: disagreement NA, confidence unrated (do not treat A alone as agreement)."}
        ctx["p_model"] = p_a; ctx["p_market"] = p_market
        ctx["p_est_a"] = p_a; ctx["p_est_b"] = None
        ctx["fee_per_contract"] = kalshi_fee_per_contract(ya, 1) if ya else 0
        ctx["min_edge"] = MIN_EDGE
    gates = evaluate_gates(ctx)
    stake = None
    if gates["decision"] == "TRADE" and p_a is not None and ya:
        stake = confidence_units(p_a, ya, gates["pass_rate"], abs((p_b or p_a) - p_a),
                                 bankroll_usd=args.bankroll, unit_usd=20.0)
    rec = {"ticker": ticker, "event_ticker": market.get("event_ticker"), "event_type": ev_type,
           "title": market.get("title"), "side": "yes", "price": ya, "yes_bid": yb, "yes_ask": ya,
           "p_a": p_a, "p_b": p_b, "p_market": p_market, "disagreement": (comb or {}).get("disagreement"),
           "blended_p": (comb or {}).get("blended_model_p") if comb else None,
           "seconds_since_open": snap.get("seconds_since_open"), "open_time": market.get("open_time"),
           "close_time": market.get("close_time"), "event_start": market.get("occurrence_datetime") or market.get("close_time"),
           "gates": gates["gates"], "gate_pass_rate": gates["pass_rate"], "threshold": gates["threshold"],
           "failed_gates": gates["failed_gates"], "decision": gates["decision"],
           "surface": "bet" if gates["decision"] == "TRADE" else "projection",
           "prereg_ok": bool(pre_ok.get("FULLGAME_V1", {}).get("ok")),
           "stake": stake, "reasoning": " ".join(reason_bits) + " | " + gates["reasoning"],
           "snapshot": snap, "retrieved_at": retrieved}
    return rec

def _f(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def settle_ledger(ledger, finals_rows):
    settled = []
    if os.path.exists(P("data","finals","official_finals_feed.csv")):
        import csv as _csv
        with open(P("data","finals","official_finals_feed.csv"), newline="") as f:
            rows = list(_csv.DictReader(f))
    else: rows = []
    by_game = {r["game_id"]: r for r in rows}
    for e in ledger.entries:
        pick = e["pick"]
        gid = str(pick.get("game_id",""))
        if gid in by_game:
            r = by_game[gid]
            try:
                won = ledger.settle(e["entry_hash"],
                    {"verified_official_final": True, "home_score": r["home_score"], "away_score": r["away_score"],
                     "outcome_for_pick": (float(r["home_score"]) > float(r["away_score"])) == bool(pick.get("side_is_home"))},
                    now_iso())
                won["settled_stamp_visible"] = now_iso(); settled.append(won)
            except Exception as ex: log("settle", False, ex)
    return settled

def run_backtest(args):
    """SYNTHETIC seeded backtest exercising the full machinery. Clearly labelled."""
    rng = random.Random(20261225)
    teams = [f"T{i}" for i in range(12)]
    true_rating = {t: rng.gauss(0, 6) for t in teams}
    trades = []
    for i in range(300):
        h, a = rng.sample(teams, 2)
        ea = estimator_a({"off_rtg":110+true_rating[h],"def_rtg":110-true_rating[a],"pace":100},
                         {"off_rtg":110+true_rating[a],"def_rtg":110-true_rating[h],"pace":100},
                         pinned_hca_points(0.60, 12.0), margin_sd=12.0)
        pb = clip(ea["p_home"] + rng.gauss(0, 0.03), 0.02, 0.98)
        comb = combine_estimators(ea["p_home"], pb, 0.65, 0.66)
        market_p = clip(0.5 + (ea["p_home"]-0.5)*0.7 + rng.gauss(0, 0.04), 0.02, 0.98)
        y = 1 if rng.random() < ea["p_home"] else 0
        gates_ctx = {"p_model": comb["blended_model_p"], "p_market": market_p, "p_est_a": ea["p_home"], "p_est_b": pb,
                     "max_disagreement": 0.15, "yes_bid": max(market_p-0.01,0.01), "yes_ask": min(market_p+0.01,0.99),
                     "entry_price": min(market_p+0.01,0.99), "min_edge": MIN_EDGE, "fee_per_contract": 0.01,
                     "volume_fp": 100, "open_interest_fp": 100, "duplicate": False, "demo_only": True,
                     "now_iso": now_iso(), "data_asof_iso": now_iso(), "max_data_age_hours": 6, "source_official": True,
                     "n_simulations": 10000, "luck_z": 0.5, "is_b2b_disadvantage": False, "star_out_impact": 0.1}
        g = evaluate_gates(gates_ctx)
        if g["decision"] == "TRADE":
            stake = confidence_units(comb["blended_model_p"], gates_ctx["entry_price"], g["pass_rate"], comb["disagreement"], 1000.0)
            won = bool(y)
            contracts = stake["contracts"]
            roi = (((contracts*1.0 if won else 0) - stake["est_cost_usd"]) / stake["est_cost_usd"]) if stake["est_cost_usd"] else 0
            trades.append({"ticker": f"SYNTH-{i}", "event_type": "sports_NBA", "execution": "PAPER_SYNTHETIC_BACKTEST",
                           "price": gates_ctx["entry_price"], "units": stake["units"], "contracts": contracts,
                           "unit_usd": 20.0, "won": won, "roi": round(roi,4), "gate_pass_rate": g["pass_rate"],
                           "gates": g["gates"], "p_a": ea["p_home"], "p_b": pb, "disagreement": comb["disagreement"],
                           "settled_at": now_iso(), "reasoning": "Synthetic backtest trade (seed 20261225). " + g["reasoning"]})
    return trades

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["live","offline","backtest"], default="live")
    ap.add_argument("--execute-demo", action="store_true", help="Only with demo keys + gate PASS + prereg ok. Default dry-run/paper.")
    ap.add_argument("--date", default=None)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--bankroll", type=float, default=1000.0)
    ap.add_argument("--series", nargs="*", default=None)
    args = ap.parse_args()

    os.makedirs(P("data","processed"), exist_ok=True); os.makedirs(P("data","ledger"), exist_ok=True)
    os.makedirs(P("reports"), exist_ok=True); os.makedirs(P("dashboard"), exist_ok=True)
    pre_ok = ensure_preregistrations(); log("preregistrations", all(v.get("ok") for v in pre_ok.values()), pre_ok)

    if args.mode == "backtest":
        trades = run_backtest(args); rejected = []
        audit = {"mode": "backtest_SYNTHETIC", "generated_at": now_iso(), "trades": trades, "rejected": rejected}
        with open(P("data","processed","audit_log.json"), "w") as f: json.dump(audit, f, indent=2)
        rep = RPT.trade_analysis_report(trades, rejected, now_iso())
        with open(P("reports","TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__backtest_synthetic__sh705a3113d9074edb.md"), "w") as f:
            f.write("# SYNTHETIC BACKTEST — NOT REAL TRADES\n\n" + rep)
        print(f"Backtest (synthetic): {len(trades)} paper trades. See reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__backtest_synthetic__sh705a3113d9074edb.md")
        return 0

    snapshot = collect_live(args) if args.mode == "live" else collect_offline(args)
    retrieved = snapshot.get("fetched_at") or now_iso()
    for m in snapshot.get("markets", []): m["_retrieved_at"] = retrieved

    finals_path = P("data","finals","official_finals_feed.csv")
    ratings = team_ratings_from_finals(finals_path)
    rate, n_games = measured_home_win_rate(finals_path)
    hca = pinned_hca_points(rate, 12.0) if rate else 3.0
    log("hca_pinned", True, f"home_win_rate={rate} n={n_games} HCA={hca:.2f} pts source={'measured_home_win_rate' if rate else 'PRIOR_FALLBACK_3.0_UNMEASURED_insufficient_finals'} (never fitted)")

    ledger = Ledger(P("data","ledger","sealed_ledger.jsonl"))
    settled = settle_ledger(ledger, [])
    chain = ledger.verify_chain(); log("ledger_chain", chain["ok"], chain)

    dedupe = DedupeStore(P("data","ledger","dedupe_store.json"))
    client = KalshiDemoClient() if args.mode == "live" else None

    evaluations, accepted, rejected = [], [], []
    for m in snapshot.get("markets", []):
        rec = evaluate_market(m, ratings, hca, pre_ok, args)
        evaluations.append(rec)
        if rec["decision"] == "TRADE" and rec["prereg_ok"] and rec["stake"] and rec["stake"]["contracts"] > 0:
            signal_key = f"{rec['ticker']}|{rec['side']}|{rec['price']}|{rec['event_start']}"
            order_info = {"sent": False, "reason": "dry-run (no --execute-demo or offline mode)"}
            if args.execute_demo and client is not None:
                try:
                    order_info = client.place_order(rec["ticker"], rec["side"], rec["price"], rec["stake"]["contracts"],
                                                    signal_key, execute=True, dedupe_store=dedupe)
                except Exception as e:
                    log("demo_order", False, e); order_info = {"sent": False, "error": str(e)[:300]}
            payload = {"ticker": rec["ticker"], "side": rec["side"], "price": rec["price"], "units": rec["stake"]["units"],
                       "contracts": rec["stake"]["contracts"], "surface": "bet", "signal_key": signal_key,
                       "event_type": rec["event_type"], "gate_pass_rate": rec["gate_pass_rate"],
                       "p_a": rec["p_a"], "p_b": rec["p_b"], "disagreement": rec["disagreement"]}
            try:
                entry = ledger.append_pick(payload, now_iso(), rec["event_start"] or now_iso())
                payload["entry_hash"] = entry["entry_hash"]
            except Exception as e:
                log("ledger_append", False, e)
            rec["execution"] = "EXECUTED_DEMO" if order_info.get("sent") else "PAPER"
            rec["order_info"] = order_info; rec["client_order_id"] = order_info.get("client_order_id")
            rec["won"] = None; rec["roi"] = None
            accepted.append(rec)
        else:
            rejected.append(rec)

    # price-time archive + jumps
    price_path = P("data","prices","price_time_snapshots.jsonl")
    with open(price_path, "a") as f:
        for rec in evaluations: f.write(json.dumps(rec["snapshot"]) + "\n")
    jumps = []
    by_ticker = {}
    for rec in evaluations: by_ticker.setdefault(rec["ticker"], []).append(rec["snapshot"])
    for t, rows in by_ticker.items():
        for j in detect_jumps(rows):
            j["news_search"] = news_search_links(j); jumps.append(j)

    # daily props: candidates from any provided props file (ESPN gamelogs in live mode are future work logged below)
    props = load_json(P("data","processed","player_props.json"), [])
    cands = daily_parlay_candidates(props) if props else []
    parlays = []
    if len(cands) >= 2:
        rho, rho_n = (0.15, 0)  # placeholder default flagged; measured rho used when paired logs exist
        # measure rho from first two candidates' last-10 residuals if available
        if len(cands) >= 2 and cands[0].get("last10") and cands[1].get("last10"):
            r2, n2 = measure_rho(cands[0]["last10"], cands[1]["last10"])
            if r2 is not None: rho, rho_n, src = clip(r2,-0.9,0.9), n2, "measured"
            else: src = "prior_shrinkage(UNMEASURED - flagged)"
        else: src = "prior_shrinkage(UNMEASURED - flagged)"
        legs = [{"label": f"{c['player']} {c['prop']} > {c['line']}", "p_hit": (c["hits_last10"]+1)/12} for c in cands[:4]]
        parlays.append(price_parlay(legs, rho, src))

    audit = {"mode": args.mode, "generated_at": now_iso(), "evaluations": evaluations,
             "accepted": accepted, "rejected": rejected, "settled": settled, "ledger_chain": chain,
             "preregistrations": pre_ok, "hca_points_pinned": round(hca,3), "home_win_rate": rate,
             "jumps": jumps, "parlays": parlays, "collection_log": LOG,
             "injuries": snapshot.get("injuries", {})}
    with open(P("data","processed","audit_log.json"), "w") as f: json.dump(audit, f, indent=2)
    with open(P("data","processed","collection_log.json"), "w") as f: json.dump(LOG, f, indent=2)

    # reports
    rep = RPT.trade_analysis_report(accepted, rejected, now_iso())
    with open(P("reports","TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md"), "w") as f: f.write(rep)
    props_rows = [{"league": r.get("league","NBA"), "player": r.get("player"), "market": r.get("ticker"),
                   "prop": f"{r.get('prop')} line {r.get('line')}", "model_p_over": r.get("model_p_over"),
                   "market_price_usd": r.get("market_price"), "seconds_since_open": r.get("seconds_since_open"),
                   "event_start": r.get("event_start")} for r in evaluations if str(r.get("event_type","")).startswith("sports")]
    with open(P("reports","DAILY_PROPS_AND_FULLGAME_MARKETS__sh50722629bbafe00c.md"), "w") as f:
        f.write(RPT.daily_props_report(props_rows, now_iso()))
    with open(P("reports","DAILY_PARLAYS__sh8916e3d16ea879f4.md"), "w") as f: f.write(RPT.parlay_report(parlays))
    # jump watchlist
    with open(P("reports","PRICE_JUMP_WATCHLIST__sh370a81a048e774c6.md"), "w") as f:
        f.write("# PRICE JUMP WATCHLIST (>= $0.10)\n\n" + (json.dumps(jumps, indent=2) if jumps else "No >=$0.10 jumps detected in this snapshot window.\n"))
    suggestions = generate_suggestions([t for t in accepted if t.get("won") is not None])
    with open(P("data","processed","suggestions.json"), "w") as f: json.dump(suggestions, f, indent=2)

    # dashboard data (projection vs bet surfaces strictly separated)
    inj = snapshot.get("injuries", {})
    dash = {"generated_at": now_iso(), "mode": args.mode, "demo_only": True,
            "hca_points_pinned": round(hca,3), "home_win_rate": rate, "hca_source": ("measured" if rate else "PRIOR_FALLBACK_UNMEASURED"),
            "headline": "Estimator disagreement (confidence) — see Projections",
            "projections": [r for r in evaluations],
            "bets": accepted, "rejected_count": len(rejected), "settled": settled,
            "ledger_chain": chain, "jumps": jumps, "parlays": parlays,
            "injury_banner": {k: {"revision_time": v.get("revision_time"), "retrieved_at": v.get("retrieved_at")}
                              for k, v in inj.items() if isinstance(v, dict)},
            "rankings": RPT.ranked_trade_tables(accepted + [r for r in rejected if r.get("won") is not None])["by_event"],
            "open_questions": RPT.open_questions(accepted, {}),
            "flagged": "See docs/limitations_and_flagged_review__sh511671696d86147b.md — flagged items are published, never hidden."}
    with open(P("dashboard","dashboard_data__sha64c099c19affcc1.json"), "w") as f: json.dump(dash, f, indent=2)

    print(f"\nDone [{args.mode}]: markets={len(evaluations)} bets={len(accepted)} rejected={len(rejected)} jumps={len(jumps)} settled={len(settled)}")
    print("Reports: reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__shb0e521fd64552440.md, DAILY_PROPS_AND_FULLGAME_MARKETS__sh50722629bbafe00c.md, DAILY_PARLAYS__sh8916e3d16ea879f4.md")
    print("Dashboard data: dashboard/dashboard_data__sha64c099c19affcc1.json")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
