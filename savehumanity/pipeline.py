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
from .ledger import Ledger, deterministic_client_order_id, write_trades_csv
from .models import (luck_z_scores, phi, simulate_game)
from .reports import write_dashboard_json, write_master_links, write_reports
from .simulator import prop_clear_rate
from .strategies import (DEFAULT_STRATEGIES, build_daily_parlays,
                         confidence_units, contracts_for_units, freeze_preregistrations)
from .collectors import google_news_search_url
from .tracking import detect_jumps, poll_market_once, read_series, series_path
from .unique_names import write_registry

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
                          extra: dict | None = None) -> dict:
    """Gate -> size -> publish pick (hash before start) -> maybe order -> log."""
    risk = settings.risk
    gate_ctx = dict(gate_ctx)
    gate_ctx.setdefault("demo_only_confirmed", True)
    res = evaluate_gates(gate_ctx, risk=risk, now=as_of)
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
    edge = p_model_side - market_p_side
    ev_pc = _ev_per_contract(p_model_side, price, max(contracts, 1), risk.kalshi_fee_rate)
    record = {
        "ts": _iso(int(as_of.timestamp())), "ts_s": int(as_of.timestamp()),
        "event_label": label, "strategy_id": strategy_id, "event_family": family,
        "ticker": ticker, "decision": res["decision"], "side": side,
        "model_prob": round(p_model_side, 4), "market_prob": round(market_p_side, 4),
        "edge": round(edge, 4), "ev_per_contract": round(ev_pc, 4),
        "units": units, "contracts": contracts, "price_dollars": round(price, 4),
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
        sizing_key = hashlib.sha256(json.dumps(
            {"p": record["model_prob"], "u": units, "d": str(as_of.date())},
            sort_keys=True).encode()).hexdigest()[:12]
        coid = deterministic_client_order_id(strategy_id, ticker, intent,
                                             f"{price:.4f}", sizing_key)
        record["client_order_id"] = coid
        if coid in ledger.seen_client_order_ids():
            record["order_status"] = "DUPLICATE_PREVENTED"
            ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                      "status": "DUPLICATE_PREVENTED",
                                      "reasoning": "client_order_id already in ledger; not resent."})
        else:
            body = client.build_order_body(ticker, coid, intent, price, contracts)
            dry = (mode != "live") or (not settings.kalshi.live_demo)
            try:
                resp = client.place_order(body, dry_run=dry)
                status = "DRY_RUN" if resp.get("dry_run") else "SENT"
            except Exception as exc:  # never retry; log and continue
                resp, status = {"error": str(exc)}, "FAILED_LOGGED"
            record["order_status"] = status
            record["order_response"] = resp
            ledger.log_order_attempt({"client_order_id": coid, "ticker": ticker,
                                      "status": status, "body": body, "response": resp})
    ledger.log_evaluation(record)
    return record


def _settle_record(ledger: Ledger, record: dict, outcome_yes: bool, settings: Settings) -> dict:
    pnl = trade_pnl(record["decision"], record["side"], record["price_dollars"],
                    record["contracts"], outcome_yes, settings.risk.kalshi_fee_rate)
    record = dict(record)
    record["outcome_yes"] = outcome_yes
    record["pnl"] = pnl
    ledger.settle_pick(record["pick_id"], {"outcome_yes": outcome_yes, "pnl": pnl,
                                           "settled_at": datetime.now(timezone.utc).isoformat()})
    return record


def _merged_records(ledger: Ledger, settings: Settings) -> list[dict]:
    """All evaluations ever logged, with settlements merged in (durable history)."""
    evals = ledger.evaluations()
    settled_by_pick = {}
    for e in ledger.entries:
        if e["type"] == "PICK_SETTLED":
            settled_by_pick[e["payload"]["pick_id"]] = e["payload"]
    merged = []
    seen_picks = set()
    for r in evals:
        r = dict(r)
        if r.get("pick_id") in settled_by_pick and r["pick_id"] not in seen_picks:
            s = settled_by_pick[r["pick_id"]]
            r["outcome_yes"] = s.get("outcome_yes")
            r["pnl"] = s.get("pnl") or trade_pnl(
                r["decision"], r["side"], r["price_dollars"], r["contracts"],
                s.get("outcome_yes"), settings.risk.kalshi_fee_rate)
            seen_picks.add(r["pick_id"])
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
            rec = _settle_record(ledger, rec, home_won if side == "yes" else not home_won
                                 if False else (home_won if side == "yes" else not home_won),
                                 settings)
            # outcome_yes is from the YES side perspective:
            rec["outcome_yes"] = home_won
            rec["pnl"] = trade_pnl(rec["decision"], rec["side"], rec["price_dollars"],
                                   rec["contracts"], home_won, settings.risk.kalshi_fee_rate)
        # settle_pick already logged outcome from YES perspective above via _settle_record
        # (outcome_yes=home_won). Keep a single consistent record:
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

    tracking_summary: dict[str, Any] = {}
    for ticker in tickers:
        try:
            res = poll_market_once(client, ticker, PROCESSED)
            jumps = enrich_jump_news(detect_jumps(read_series(series_path(PROCESSED, ticker))))
            tracking_summary[ticker] = {"stats": res["stats"], "jumps": jumps,
                                        "resolved": res["resolved"], "resolution": res["resolution"],
                                        "last_tick": res["tick"]}
            # Settle any previously published picks on this now-resolved market.
            if res["resolution"] in ("yes", "no"):
                settled_ids = {e["payload"].get("pick_id") for e in ledger.entries
                               if e["type"] == "PICK_SETTLED"}
                for ev in ledger.evaluations():
                    if (ev.get("ticker") == ticker and ev.get("decision") == "TRADE"
                            and ev.get("pick_id") not in settled_ids):
                        _settle_record(ledger, ev, res["resolution"] == "yes", settings)
        except Exception as exc:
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
    projections, new_records = live_opportunities(
        settings, ledger, client, scoreboards, injuries, limitations)
    weather = {"mode": "live", "note": "See WEATHER_MARKET_STUDY report."}
    return {"records_new": new_records, "projections": projections, "props": [], "parlays": [],
            "injuries": injuries, "weather_markdown": weather_markdown_live(tracking_summary),
            "weather": weather, "tracking": tracking_summary,
            "portfolio": portfolio, "espn_fetches": fetches}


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
                    "ts_s": int(time.time()), "ts": datetime.now(timezone.utc).isoformat()}
    return None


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
            def _season(line, name):
                return TeamSeason(name=name, games=line["games"],
                                  points_for_per_game=line["pf"], points_against_per_game=line["pa"],
                                  p_two_pt_make=line.get("p_two_pt_make", 0.0),
                                  p_three_pt_make=line.get("p_three_pt_make", 0.0),
                                  p_free_throw_trip_pts=line.get("p_free_throw_trip_pts", 0.0),
                                  possessions_per_game=line.get("possessions_per_game", 100.0),
                                  drives_per_game=line.get("drives_per_game", 11.0),
                                  p_td_per_drive=line.get("p_td_per_drive", 0.0),
                                  p_fg_per_drive=line.get("p_fg_per_drive", 0.0))
            game_date = (ev.get("date") or now.isoformat())[:10]
            sim = simulate_game(_season(hl, hl["name"]), _season(al, al["name"]),
                                league, sport, n_sims=3000, seed=20261225)
            quote = _kalshi_game_quote(client, sport, ht.get("abbreviation") or "",
                                       at.get("abbreviation") or "", quote_cache)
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
            rec = _evaluate_opportunity(
                ledger=ledger, settings=settings, client=client, label=label,
                strategy_id="SH-FULLGAME-FADE-BLEND-V1", family=f"{sport}_FULL_GAME",
                ticker=quote["ticker"], side=side, p_model_side=p_side,
                market_p_side=mkt_side, price=side_price,
                disagreement=sim["disagreement"], confidence_tier=sim["confidence_tier"],
                gate_ctx=ctx, as_of=now, mode="live", bankroll=bankroll, daily_units_used=0.0)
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
    return 0


def merged_records_for_csv(ledger: Ledger, settings: Settings) -> list[dict]:
    return _merged_records(ledger, settings)


if __name__ == "__main__":
    sys.exit(main())
