"""Orchestrator CLI (logical: main.py).

Usage:
  python -m ...main run [--paper] [--live-only] [--sims N]
  python ... auth-check        # read-only Kalshi demo auth check (secrets)
  python ... settle            # settle placed trades from verified finals
  python ... verify-ledger
  python ... track-live        # one live poll cycle: prices vs time, sharp moves
  python ... daily-parlays

Pipeline: freeze pre-registrations -> publish pick hashes (pre-tip) ->
collect (live attempts logged; fixture fallback flagged) -> simulate ->
10 gates @75% -> 1-unit sizing -> dedup -> demo/paper order -> ledger ->
settle from verified finals -> reports + dashboard. Failures never halt:
each is logged to collection_log / LIMITATIONS and other work continues.
"""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sh8b3f2a9c_0b133c93_config as cfg
import sh8b3f2a9c_898d2519_kalshi_client as kc
import sh8b3f2a9c_63e37a93_kalshi_ws as kws
import sh8b3f2a9c_7a1e180c_data_collectors as coll
import sh8b3f2a9c_7ddec100_estimators as est
import sh8b3f2a9c_79264872_simulation as sim
import sh8b3f2a9c_904d1cbe_strategies as strat
import sh8b3f2a9c_8b1d5ef1_trading_engine as eng
import sh8b3f2a9c_c86ff9ba_reporting as rep
import sh8b3f2a9c_f106ffa2_dashboard as dash
import sh8b3f2a9c_b704e61f_ledger as led

SNAPSHOT = cfg.SYSTEM_DIR / "sh8b3f2a9c_c5d5b38b_bundled_snapshot.json"
ARENAS = cfg.SYSTEM_DIR / "sh8b3f2a9c_c5ccd47d_arena_coordinates.json"
LEDGER_PATH = cfg.DATA_DIR / "sh8b3f2a9c_a5c6a0ca_ledger_chain.jsonl"
TRADES_PATH = cfg.DATA_DIR / "sh8b3f2a9c_978d6d34_trades.jsonl"
CANDIDATES_PATH = cfg.DATA_DIR / "sh8b3f2a9c_bc333aa2_candidates.jsonl"
TIMESERIES_PATH = cfg.DATA_DIR / "sh8b3f2a9c_8753329b_time_price.jsonl"
RESULTS_HISTORY_PATH = cfg.DATA_DIR / "sh8b3f2a9c_edecd174_results_history.jsonl"
TRACKER_STATE_PATH = cfg.DATA_DIR / "sh8b3f2a9c_96011d8c_tracker_state.json"
RESOLUTIONS_PATH = cfg.DATA_DIR / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
PORTFOLIO_PATH = cfg.DATA_DIR / "sh8b3f2a9c_08f7e477_portfolio_snapshots.jsonl"
WEATHER_FORECASTS_PATH = cfg.DATA_DIR / "sh8b3f2a9c_ef410d93_weather_forecasts.jsonl"
WEATHER_OBS_PATH = cfg.DATA_DIR / "sh8b3f2a9c_510c1949_weather_observations.jsonl"

def append_jsonl(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")


# --- time-price series bounding (issue #232) -------------------------------
# GitHub HARD-REJECTS pushes of blobs over 100 MiB, and the ~15-minute
# collect cycle appends ~3 MB/h to the time-price JSONL. Left unbounded the
# file breaks every push repo-wide (it reached 95.87 MiB on 2026-12-28,
# ~4 MiB from the limit; flagged in SUPREME_MASTER_RESEARCH_LINKS_b2def78a).
# When the file exceeds TIMESERIES_CAP_BYTES it is atomically rewritten
# keeping the most recent complete lines (up to TIMESERIES_TRIM_TO_BYTES).
# Older ticks stay recoverable in git history (prior committed versions)
# and in the one-time gzip archive committed 2026-12-28.
TIMESERIES_CAP_BYTES = 80 * 1024 * 1024
TIMESERIES_TRIM_TO_BYTES = 40 * 1024 * 1024

def bound_timeseries(path: Path = None, cap: int = TIMESERIES_CAP_BYTES,
                     trim_to: int = TIMESERIES_TRIM_TO_BYTES) -> bool:
    """Keep the time-price JSONL under GitHub's push limit.

    If `path` exceeds `cap` bytes, atomically rewrite it keeping only the
    most recent complete lines (total <= trim_to bytes; a single oversized
    line is always kept so the file never becomes empty). Returns True when
    a trim happened. Never raises on IO problems (the collector must keep
    running); a failed trim is logged to stdout only.
    """
    path = Path(path or TIMESERIES_PATH)
    try:
        size = path.stat().st_size
    except OSError:
        return False
    if size <= cap:
        return False
    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        keep: list[str] = []
        total = 0
        for line in reversed(lines):
            n = len(line.encode("utf-8", "replace"))
            if keep and total + n > trim_to:
                break
            keep.append(line)
            total += n
        keep.reverse()
        tmp = path.with_name(path.name + ".tmp__bounding")
        tmp.write_text("".join(keep), encoding="utf-8")
        tmp.replace(path)
        print(json.dumps({"bounded_timeseries": str(path),
                          "before_bytes": size, "after_bytes": total,
                          "kept_lines": len(keep)}))
        return True
    except Exception as e:  # never halt the collector over housekeeping
        print(json.dumps({"bounded_timeseries": "failed",
                          "path": str(path),
                          "error": f"{type(e).__name__}: {e}"}))
        return False

def load_arenas():
    try:
        d = json.loads(ARENAS.read_text(encoding="utf-8"))
        return d.get("venues_keyed_by_team_abbrev", {})
    except Exception:
        return {}

def _dedupe_results(rows: list[dict]) -> list[dict]:
    seen, out = set(), []
    for r in rows:
        k = r.get("game_id") or f"{r.get('league')}|{r.get('date')}|{r.get('away')}@{r.get('home')}"
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out

def collect_all(args) -> dict:
    log = []
    snapshot = coll.load_bundled_snapshot(SNAPSHOT)
    results, upcoming, players, injuries = [], [], [], []
    fixture_only = True
    stats_retrieved = snapshot["provenance"]["retrieved_at"]
    # verified finals from snapshot (source-named)
    for g in snapshot.get("verified_finals", []):
        if g.get("away_score") is not None and g.get("home_score") is not None:
            results.append({"league": g["league"], "date": g["date"], "home": g["home"], "away": g["away"],
                            "home_score": g["home_score"], "away_score": g["away_score"],
                            "home_linescores": g.get("home_linescores"), "away_linescores": g.get("away_linescores")})
    fx = snapshot.get("synthetic_fixtures", {})
    results += list(fx.get("results", []))
    history_rows = coll.load_results_history(RESULTS_HISTORY_PATH)
    results += history_rows
    log.append({"label": f"results history file ({len(history_rows)} rows)", "ok": True,
                "retrieved_at": coll.now_iso(), "source_url": str(RESULTS_HISTORY_PATH), "error": ""})
    if not args.live_only:
        players = list(fx.get("synthetic_players", []))
        injuries = list(fx.get("injuries_synthetic", []))
        for u in fx.get("upcoming", []):
            upcoming.append({**u, "fixture": True})
    # ---- live attempts (sandbox egress is allowlist-limited; Actions has full egress) ----
    client = kc.KalshiDemoClient(dry_paper=args.paper)
    live_games = []
    for league in ["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"]:
        r = coll.espn_scoreboard(league)
        log.append({"label": f"ESPN {league} scoreboard", "ok": r.get("ok"), "retrieved_at": r.get("retrieved_at"),
                    "source_url": r.get("source_url", ""), "error": r.get("error", "")})
        if r.get("ok"):
            fixture_only = False if league in ("NBA", "NFL") else fixture_only
            stats_retrieved = r.get("retrieved_at", stats_retrieved)
            for g in r.get("games", []):
                live_games.append(g)
                if g.get("completed") and g.get("home_score") is not None and g.get("away_score") is not None:
                    row = {"league": league, "date": g["date"], "home": g["home"], "away": g["away"],
                           "home_score": g["home_score"], "away_score": g["away_score"],
                           "home_linescores": g.get("home_linescores"), "away_linescores": g.get("away_linescores")}
                    if row not in results: results.append(row)
                elif not g.get("completed"):
                    upcoming.append({**g, "fixture": False})
    # Kalshi public markets (demo read host): poll all candidate series
    poll = coll.poll_market_prices(client, limit=50)
    kalshi_markets = poll["markets"]
    log.extend(poll["log"])
    # injury PDFs
    inj = coll.fetch_nba_injury_pdfs(cfg.DATA_DIR / "injuries")
    log.append({"label": "NBA injury PDFs", "ok": inj["index"].get("ok"), "retrieved_at": inj["index"].get("retrieved_at"),
                "source_url": inj["index"]["url"], "error": inj.get("error", "")})
    # Official NBA team-stat pages: traditional / opponent / advanced re-cut
    stats_by_kind, team_inputs, external_diffs = {}, [], {}
    for kind in ("traditional", "opponent", "advanced"):
        stn = coll.fetch_nba_team_stats(kind)
        log.append({"label": f"NBA stats {kind} page", "ok": stn.get("ok"), "retrieved_at": stn.get("retrieved_at"),
                    "source_url": stn.get("source_url", ""), "error": stn.get("error") or stn.get("note", "")})
        if stn.get("rows"):
            stats_by_kind[kind] = stn["rows"]
    if stats_by_kind:
        team_inputs = coll.recut_team_inputs(stats_by_kind.get("traditional"), stats_by_kind.get("opponent"), stats_by_kind.get("advanced"))
        external_diffs = {r["team"]: r["diff_recut"] for r in team_inputs if r.get("diff_recut") is not None}
    # NWS weather probe (Chicago)
    w = coll.nws_forecast(41.8781, -87.6298)
    log.append({"label": "NWS forecast Chicago", "ok": bool(w.get("ok")), "retrieved_at": w.get("retrieved_at"),
                "source_url": w.get("source_url", "https://api.weather.gov/points/41.8781,-87.6298"), "error": w.get("error", "")})
    # Standings refresh (NBA/NFL) per rolling slate
    standings = {}
    for league in ("NBA", "NFL"):
        sr = coll.fetch_standings_records(league)
        standings[league] = sr.get("records", [])
        log.append({"label": f"ESPN {league} standings", "ok": sr.get("ok"), "retrieved_at": sr.get("retrieved_at"),
                    "source_url": sr.get("source_url", ""), "error": sr.get("error", "")})
    # Weather: forecast snapshots + station observations for revision study
    wx = coll.snapshot_weather(WEATHER_FORECASTS_PATH, WEATHER_OBS_PATH)
    log.extend(wx["log"])
    weather_revisions = coll.diff_forecast_revisions(coll.load_jsonl(WEATHER_FORECASTS_PATH))
    weather_alignment = coll.align_revisions_to_prices(weather_revisions, poll["rows"])
    results = _dedupe_results(results)
    return {"results": results, "upcoming": upcoming, "players": players, "injuries": injuries,
            "fixture_only": fixture_only and args.live_only is False and not any(not u.get("fixture") for u in upcoming),
            "stats_retrieved": stats_retrieved, "collection_log": log, "snapshot": snapshot,
            "kalshi_markets": kalshi_markets, "live_games": live_games,
            "team_inputs": team_inputs, "external_diffs": external_diffs,
            "standings": standings, "weather_revisions": weather_revisions,
            "weather_alignment": weather_alignment, "weather_added": wx,
            "market_poll_log": poll["log"],
            "injury_fetch": inj, "weather_probe": w, "client": client}

def run_pipeline(args) -> dict:
    cfg.DATA_DIR.mkdir(parents=True, exist_ok=True)
    frozen = strat.freeze_all(cfg.REGISTRY_DIR)
    ledger = led.Ledger(LEDGER_PATH)
    data = collect_all(args)
    client = data["client"]
    arenas = load_arenas()
    stats_age = coll.age_hours(data["stats_retrieved"])
    if stats_age is None: stats_age = 1.0  # snapshot retrieved moments ago in this session; collectors set real ts in Actions
    existing_ids = {t.get("client_order_id") for t in eng.load_trades(TRADES_PATH)}
    existing_ids.update(t.get("client_order_id") for t in eng.load_trades(CANDIDATES_PATH))
    candidates, trades = [], []
    settled_history = [t for t in eng.load_trades(TRADES_PATH) if t.get("outcome") in ("won", "lost") and t.get("p_model") is not None and t.get("y_home") is not None]
    exposure = sum(t.get("risk_usd") or 0 for t in eng.load_trades(TRADES_PATH) if t.get("outcome") is None)
    for game in data["upcoming"]:
        # price: live Kalshi match by ticker/team strings else fixture price
        price = float(game.get("market_price") or 0.50)
        ticker = game.get("kalshi_ticker") or game.get("ticker") or f"SYNTH-{game.get('league')}-{game.get('away')}@{game.get('home')}"
        for m in data["kalshi_markets"]:
            blob = (m.get("ticker","") + " " + m.get("title","")).upper()
            if game.get("away","") in blob and game.get("home","") in blob:
                price = kc.price_of(m); ticker = m.get("ticker"); break
        game_injuries = [i for i in data["injuries"] if i.get("team") in (game.get("home"), game.get("away"))]
        # live market liquidity overrides fixture liquidity when matched
        g_spread = game.get("spread") if game.get("fixture") else None
        g_vol = game.get("volume_24h") if game.get("fixture") else None
        for m in data["kalshi_markets"]:
            if m.get("ticker") == ticker:
                try:
                    g_vol = float(m.get("volume_24h_fp") or m.get("volume_fp") or 0) or None
                    ba, bb = m.get("yes_bid_dollars"), m.get("yes_ask_dollars")
                    if ba and bb: g_spread = abs(float(bb) - float(ba))
                except Exception: pass
        cand = eng.evaluate_game_candidate(
            game=game, results=data["results"], price=price, ticker=ticker,
            stats_age_hours=stats_age, stats_source=("live ESPN/Kalshi" if not data["fixture_only"] else "bundled snapshot (fixture)"),
            fixture_only=bool(game.get("fixture", data["fixture_only"])),
            injury_age_hours=30.0 if game_injuries else None,
            # unresolved ONLY if a questionable/doubtful player on an involved team
            # has no quantified impact in source data (quantified = modelled, flagged)
            injury_unresolved_high=any(i.get("status") in ("Questionable", "Doubtful") and i.get("impact_pts") is None for i in game_injuries),
            injury_revision_time=data["injury_fetch"] and data["injury_fetch"].get("index", {}).get("retrieved_at"),
            volume_24h=g_vol, spread=g_spread,
            settled_history=settled_history or None, exposure_usd=exposure,
            arenas=arenas, schedule=data["results"] + data["upcoming"],
            injuries=[i for i in data["injuries"] if i.get("team") in (game.get("home"), game.get("away"))],
            existing_client_ids=existing_ids, external_diffs=data.get("external_diffs") or None, n_sims=args.sims)
        # publish pick hash BEFORE tip (ledger append; hash committable)
        pick = {"ticker": ticker, "event": cand["event"], "p_model": cand["p_model_final"],
                "price": price, "published_at": coll.now_iso(), "fixture": bool(game.get("fixture"))}
        pick_hash = ledger.publish_pick_hash(pick)
        pick_rec = ledger.append("pick_pre_tip", {**pick, "pick_hash": pick_hash})
        cand["pick_hash"] = pick_rec["hash"]; cand["pick_published_at"] = pick_rec["ts"]
        append_jsonl(CANDIDATES_PATH, cand)
        existing_ids.add(cand["client_order_id"])
        dry = args.paper or bool(game.get("fixture")) or data["fixture_only"]
        trade = eng.execute_candidate(cand, client, ledger, dry_run=dry)
        trade["mode"] = "paper_fixture" if dry else "demo_live"
        if trade.get("status") == "placed_demo_or_paper":
            eng.save_trade(TRADES_PATH, trade); trades.append(trade); exposure += trade.get("risk_usd") or 0
        else:
            trades.append(trade)  # rejected record for report (also in candidates file)
        candidates.append(cand)
    # ---- props + daily parlays (9-of-10) ----
    parlays, prop_rows = [], []
    for p in data["players"]:
        s = sim.simulate_prop(p, n_sims=args.sims); prop_rows.append(s)
    legs9 = [p for p in data["players"] if sim.simulate_prop(p, n_sims=200)["cleared_9_of_last_10"]]
    if legs9:
        ps = [sim.simulate_prop(p, n_sims=args.sims)["p_over_normal"] for p in legs9]
        pricing = sim.parlay_price(ps, rho=cfg.PARLAY_RHO_DEFAULT, seed_text="daily-parlay-" + coll.now_iso()[:10])
        parlays.append({"name": "Daily parlay — cleared line 9+ of last 10 (" + coll.now_iso()[:10] + ")",
                        "legs": [{"player": p["player"], "prop": p["prop"], "line": p["line"]} for p in legs9],
                        "pricing": pricing, "synthetic_fixture_data": data["fixture_only"]})
    # ---- time-price + sharp moves ----
    sharp_moves = []
    for m in data["kalshi_markets"][:10]:
        series = (m.get("ticker","").split("-")[0])
        tp = coll.kalshi_time_price_series(client, series, m.get("ticker"), hours_back=24)
        for row in tp.get("rows", []):
            append_jsonl(TIMESERIES_PATH, {"retrieved_at": coll.now_iso(), "ticker": m.get("ticker"), **{k: row[k] for k in row if k != "raw"}})
        for mv in coll.detect_sharp_moves(tp.get("rows", [])):
            sharp_moves.append({**mv, "ticker": m.get("ticker"),
                                "news_search_url": coll.news_search_url(f"{m.get('ticker')} {m.get('title','')}")})
    bound_timeseries()  # issue #232: keep the time-price JSONL under the 100 MiB push limit
    # ---- daily slate report + time-price analytics over stored series ----
    rep.build_daily_slate_report(
        games=data.get("live_games", []) + [u for u in data["upcoming"] if u.get("fixture")],
        markets=data["kalshi_markets"], prop_rows=prop_rows,
        team_inputs=data.get("team_inputs") or [], collection_log=data["collection_log"],
        standings=data.get("standings"),
        docs_dir=cfg.DOCS_DIR, retrieved_epoch=coll.ts_epoch())
    tp_rows = []
    if TIMESERIES_PATH.exists():
        for line in TIMESERIES_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try: tp_rows.append(json.loads(line))
                except Exception: pass
    tp_analytics = coll.analyze_time_price(tp_rows)
    # ---- settlement from verified finals only ----
    verified = {f"{g['away']}@{g['home']}|{g['date']}": g for g in data["snapshot"].get("verified_finals", [])
                if g.get("home_score") is not None and g.get("away_score") is not None}
    all_trades = eng.load_trades(TRADES_PATH)
    n_settled_now = 0
    for t in list(all_trades):
        if t.get("outcome") in ("won", "lost"): continue
        key = f"{t.get('event','').replace(' @ ','@')}|{t.get('date','')}"
        fin = verified.get(key)
        if fin:
            settled = eng.settle_trade(t, {**fin, "completed": True})
            if settled.get("outcome") in ("won", "lost"):
                ledger.append("trade_settled", {"ticker": t.get("ticker"), "outcome": settled["outcome"], "pnl": settled["pnl_usd"]})
                n_settled_now += 1
    # rewrite trades file with settlements applied (append a settled-lines file instead of rewriting history)
    summary = rep.summarize_trades(all_trades)
    luck_tables = {lg: est.luck_zscores(data["results"], lg) for lg in ["NBA", "NFL"] if any(r["league"]==lg for r in data["results"])}
    ledger_status = led.verify_chain(LEDGER_PATH)
    injury_banner = (f"retrieval={data['injury_fetch']['index'].get('retrieved_at')} ok={data['injury_fetch']['index'].get('ok')}; "
                     f"pdfs_stored={len(data['injury_fetch'].get('pdfs', []))}; diff_vs_previous={data['injury_fetch'].get('diff_vs_previous')}")
    settlement_stamp = coll.now_iso() if n_settled_now else "no settlements this run (awaiting verified finals)"
    rep.build_reports(candidates=candidates, trades=all_trades, summary=summary, parlays=parlays,
                      sharp_moves=sharp_moves, luck_tables=luck_tables, collection_log=data["collection_log"],
                      ledger_status=ledger_status, injury_banner=injury_banner, settlement_stamp=settlement_stamp,
                      docs_dir=cfg.DOCS_DIR)
    # extra generated docs
    (cfg.DOCS_DIR / "sh8b3f2a9c_6c3370a2_DAILY_PARLAYS.md").write_text(
        "# DAILY PARLAYS — players who cleared the line in 9+ of last 10\n\n" +
        (json.dumps(parlays, indent=2) if parlays else "_No player cleared 9/10 in current data._") +
        f"\n\nProp simulations (Normal vs empirical last-10):\n\n```json\n{json.dumps(prop_rows, indent=2)}\n```\n", encoding="utf-8")
    tp_table = ("| Ticker | n obs | Span (s) | First $ | Last $ | Change $ | Diff SD | Lag-1 autocorr | Max drawdown | Sharp ≥$0.10 |\n"
                "|" + "---|" * 10 + "\n" +
                "\n".join(f"| {a['ticker']} | {a['n']} | {a['span_seconds']} | {a['first_price']} | {a['last_price']} | {a['change_usd']} | {a['realized_vol_diff_sd']} | {a['lag1_autocorr_diffs']} | {a['max_drawdown']} | {a['sharp_moves_ge_010']} |" for a in tp_analytics)
                if tp_analytics else "_No time-price observations stored yet (live poll/WS in GitHub Actions populates data/sh8b3f2a9c_8753329b_time_price.jsonl)._")
    (cfg.DOCS_DIR / "sh8b3f2a9c_bb5034f2_TIME_PRICE_RELATIONSHIP.md").write_text(
        "# TIME–PRICE RELATIONSHIP\n\n" + f"Generated {coll.now_iso()}. Series stored in data/sh8b3f2a9c_8753329b_time_price.jsonl "
        f"(price USD + epoch seconds per observation, from Kalshi 1m candlesticks when reachable; "
        f"sandbox egress to Kalshi is blocked so local runs may collect 0 rows — Actions collects live).\n\n"
        f"Sharp moves >= ${cfg.SHARP_MOVE_USD}: {len(sharp_moves)}\n\n" +
        ("\n".join(f"- {m['ticker']}: ${m['from_price']}→${m['to_price']} ({m['change']}) [{m['from_ts']}..{m['to_ts']}] news: {m['news_search_url']}" for m in sharp_moves) or "_None detected this run._") +
        "\n\n## Analytics over stored series (price USD vs epoch seconds)\n" + tp_table +
        "\n\nInterpretation guide: lag-1 autocorr of diffs near 0 = no simple serial edge in changes; "
        "negative = mean reversion at sampling frequency; realized diff-SD scales with time-to-expiry (test Q3/Q6 by bucketing entries by seconds-to-expiry).\n"
        "\n## Weather note\nSee WEATHER_MARKET_RESEARCH doc: forecast issuance/revision timestamps are aligned to candlestick ts to test revision-vs-level effects (Q6).\n", encoding="utf-8")
    wx_lines = "\n".join(
        f"- {a['city']} period {a['period_start']}: changes {', '.join(a['changes'])} "
        f"(detected {a['new_retrieved_at']}); "
        f"weather-ticker ±1h alignment: {'FLAGGED ' + str([(f['ticker'], f['range_usd']) for f in a['flagged_tickers']]) if a.get('any_flag') else 'no ≥$0.10 range'}"
        for a in (data.get("weather_alignment") or [])) or "_No forecast revisions detected yet (needs ≥2 snapshot cycles; daily Actions snapshots accumulate)._"
    (cfg.DOCS_DIR / "sh8b3f2a9c_96f47533_WEATHER_MARKET_RESEARCH.md").write_text(
        "# WEATHER MARKET RESEARCH\n\n"
        f"- NWS probe this run: ok={data['weather_probe'].get('ok')} at {data['weather_probe'].get('retrieved_at')} ({data['weather_probe'].get('error','')})\n"
        f"- Forecast snapshots added this run: {(data.get('weather_added') or {}).get('forecasts_added')} · observations added: {(data.get('weather_added') or {}).get('observations_added')} "
        f"(files: data/sh8b3f2a9c_ef410d93_weather_forecasts.jsonl, data/sh8b3f2a9c_510c1949_weather_observations.jsonl)\n"
        f"- Forecast revisions detected (temp ≥2F / wind ≥10mph / precip ≥20pp between consecutive snapshots): {len(data.get('weather_revisions') or [])}\n"
        f"{wx_lines}\n"
        "- Method: forecast snapshots are stored with retrieval timestamps; revisions are diffed by period startTime; "
        "revision detection times are aligned to Kalshi weather-ticker price rows (±1h window, ≥$0.10 range flagged) to test "
        "whether prices respond to REVISIONS more than to forecast LEVELS (hypothesis H1-W / question Q6). Alignment is exploratory "
        "co-movement screening — city↔ticker mapping is manual and causation is not claimed.\n"
        "- Actuals: station observations (temp/dewpoint/wind/METAR) stored per cycle; settlement-station actual vs forecast at decision time "
        "is logged for every weather candidate when the strategy trades.\n"
        "- Session-verified example (2026-12-25, fetch tool): KNYC Central Park obs 20:51Z temp 2.8C, wind 280deg/16.56kmh — endpoint + parser verified live.\n"
        "- Unexpected weather (warnings/watch issuance) flagged as regime breaks in time-price series.\n"
        "- Pre-registered strategy: weather_forecast_revision (registry/). No weather bet without G01–G10 reasoning record.\n", encoding="utf-8")
    dash_data = {"generated_at": coll.now_iso(), "mode": "paper_fixture" if data["fixture_only"] else "live_collectors",
                 "candidates": candidates, "trades": all_trades, "summary": summary,
                 "sharp_moves": sharp_moves, "ledger_status": ledger_status,
                 "injury_banner": injury_banner, "settlement_stamp": settlement_stamp,
                 "verified_finals_summary": "; ".join(f"{g['away']} {g['away_score']} @ {g['home']} {g['home_score']} ({g['date']}, {g.get('source_url','')})" for g in data["snapshot"].get("verified_finals", [])),
                 "limitations_summary": "See docs/LIMITATIONS_AND_REVIEW_LOG (hashed filename sh8b3f2a9c_a86a93dc_LIMITATIONS_AND_REVIEW_LOG.md). Sandbox cannot reach Kalshi/ESPN directly (egress allowlist); GitHub Actions collects live. Fixture data is flagged (fixture_only gate)."}
    dash.build_dashboard(dash_data, cfg.DASHBOARD_DIR)
    # docs/index.html copy for GitHub Pages (Pages entrypoint exception, documented)
    pages_src = cfg.DASHBOARD_DIR / "sh8b3f2a9c_1a771c75_index.html"
    (cfg.DOCS_DIR / "index.html").write_text(pages_src.read_text(encoding="utf-8"), encoding="utf-8")
    ledger.append("run_complete", {"candidates": len(candidates), "placed": summary["n_placed"],
                                   "settled_total": summary["n_settled"], "fixture_only": data["fixture_only"]})
    out = {"ok": True, "candidates": len(candidates), "trades_placed_total": summary["n_placed"],
           "settled": summary["n_settled"], "summary": summary, "ledger": led.verify_chain(LEDGER_PATH),
           "frozen_preregistrations": [str(p) for p in frozen], "parlays": parlays,
           "sharp_moves": len(sharp_moves), "collection_ok": sum(1 for c in data["collection_log"] if c.get("ok")),
           "collection_total": len(data["collection_log"]),
           "history_results": len(data["results"]), "kalshi_markets_polled": len(data["kalshi_markets"]),
           "team_inputs_recut": len(data.get("team_inputs") or []), "time_price_observations": len(tp_rows),
           "standings_teams": sum(len(v) for v in (data.get("standings") or {}).values()),
           "weather_revisions": len(data.get("weather_revisions") or [])}
    print(json.dumps(out, indent=2)[:8000])
    return out

def run_live_poll(args) -> dict:
    """Lightweight live tracking (no simulation/trades): poll open markets,
    append (price USD, epoch s) rows, track tickers until resolved yes/no
    (resolution emitted once), then stop tracking resolved tickers."""
    client = kc.KalshiDemoClient(dry_paper=getattr(args, "paper", False))
    poll = coll.poll_market_prices(client, limit=100)
    for row in poll["rows"]:
        append_jsonl(TIMESERIES_PATH, row)
    bound_timeseries()  # issue #232: keep the time-price JSONL under the 100 MiB push limit
    state = coll.load_json_file(TRACKER_STATE_PATH, {})
    state, resolutions = coll.update_tracker_state(state, poll["markets"], coll.now_iso())
    open_tickers = {m.get("ticker") for m in poll["markets"]}
    checked = 0
    for t, st in list(state.items()):
        if st.get("resolved") or t in open_tickers or checked >= 100:
            continue
        checked += 1
        try:
            resp = client.get_market(t)
            mm = resp.get("market", resp) if isinstance(resp, dict) else {}
            if isinstance(mm, dict) and mm.get("ticker"):
                state, res2 = coll.update_tracker_state(state, [mm], coll.now_iso())
                resolutions.extend(res2)
        except Exception:
            pass  # logged via summary counts; other tickers continue
    coll.save_json_file(TRACKER_STATE_PATH, state)
    for r in resolutions:
        append_jsonl(RESOLUTIONS_PATH, r)
    out = {"ok": True, "mode": "live_poll", "markets_polled": len(poll["markets"]),
           "rows_appended": len(poll["rows"]), "series_ok": sum(1 for c in poll["log"] if c.get("ok")),
           "series_total": len(poll["log"]), "tracked_tickers": len(state),
           "unresolved_tracked": sum(1 for s in state.values() if not s.get("resolved")),
           "resolutions_this_poll": resolutions}
    print(json.dumps(out, indent=2)[:4000])
    return out

def run_backfill(args) -> dict:
    res = coll.backfill_results(["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"], args.days, RESULTS_HISTORY_PATH)
    print(json.dumps(res, indent=2)[:4000])
    return res

def run_portfolio(args) -> dict:
    client = kc.KalshiDemoClient(dry_paper=getattr(args, "paper", False))
    snap = eng.snapshot_portfolio(client, PORTFOLIO_PATH)
    print(json.dumps({k: snap[k] for k in snap if k not in ("positions", "fills_recent")}, indent=2)[:4000])
    return snap

def run_ws_capture(args) -> dict:
    tickers = [t.strip() for t in (getattr(args, "tickers", "") or "").split(",") if t.strip()]
    res = kws.capture_ws(cfg.kalshi_key_id(), cfg.kalshi_private_key_pem(),
                         seconds=args.seconds, tickers=tickers or None, out_path=TIMESERIES_PATH)
    bound_timeseries()  # issue #232: keep the time-price JSONL under the 100 MiB push limit
    print(json.dumps(res, indent=2)[:4000])
    return res

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--paper", action="store_true"); r.add_argument("--live-only", action="store_true")
    r.add_argument("--sims", type=int, default=cfg.DEFAULT_SIMS)
    sub.add_parser("auth-check"); sub.add_parser("settle"); sub.add_parser("verify-ledger"); sub.add_parser("daily-parlays")
    tl = sub.add_parser("track-live"); tl.add_argument("--paper", action="store_true")
    bf = sub.add_parser("backfill"); bf.add_argument("--days", type=int, default=7)
    pf = sub.add_parser("portfolio"); pf.add_argument("--paper", action="store_true")
    ws = sub.add_parser("ws-capture"); ws.add_argument("--seconds", type=float, default=30.0)
    ws.add_argument("--tickers", default="", help="comma-separated market tickers for orderbook_delta")
    args = ap.parse_args()
    if args.cmd == "auth-check":
        client = kc.KalshiDemoClient()
        if client.paper:
            print(json.dumps({"ok": False, "mode": "paper", "error": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set (set GitHub Actions secrets). Read-only check skipped; continuing other work."})); return
        try:
            print(json.dumps(client.auth_check(), indent=2)[:4000])
        except Exception as e:
            print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}", "note": "log and continue — auth failure does not halt research pipeline"}))
    elif args.cmd == "verify-ledger":
        print(json.dumps(led.verify_chain(LEDGER_PATH), indent=2))
    elif args.cmd == "run":
        run_pipeline(args)
    elif args.cmd == "track-live":
        run_live_poll(args)
    elif args.cmd == "backfill":
        run_backfill(args)
    elif args.cmd == "portfolio":
        run_portfolio(args)
    elif args.cmd == "ws-capture":
        run_ws_capture(args)
    elif args.cmd in ("settle", "daily-parlays"):
        args.paper = False; args.live_only = False; args.sims = cfg.DEFAULT_SIMS
        print(json.dumps(run_pipeline(args), indent=2)[:4000], f"({args.cmd} runs full pipeline incl. settlement/time-price/parlays)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
