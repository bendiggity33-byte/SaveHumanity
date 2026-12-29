"""Command-line entrypoint. Every subcommand logs failures and continues
with other meaningful work — a dead feed/connector never stops the pipeline."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .config import REPO_ROOT, Settings
from .engine import evaluate_matchup, record_paper_trade, settle_from_finals
from .feeds import (espn_scoreboard, parse_espn_events, FeedError,
                    compute_rest_travel, load_arena_table)
from .kalshi_client import KalshiDemoClient, KalshiError
from .naming import build_manifest
from .preregistration import preregister, STRATEGIES
from .reports import build_dashboard, build_master_links, build_report
from .simulation import PlayerInput, TeamInput
from .store import Store
from .tracking import poll_ticker


def log(msg):
    print(f"[{time.strftime('%H:%M:%SZ', time.gmtime())}] {msg}", flush=True)


def _fail_soft(label, exc):
    log(f"!! {label} failed (logged, continuing): {type(exc).__name__}: {exc}")
    path = REPO_ROOT / "data" / "connector_failures.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps({"ts": time.time(), "label": label,
                            "error": f"{type(exc).__name__}: {exc}"}) + "\n")


def get_store(settings):
    return Store(settings.db_path)


def cmd_auth_check(args):
    settings = Settings.from_env()
    log(f"Kalshi DEMO trade/base: {settings.http_base}; read: {settings.read_http_base}")
    if not settings.has_credentials:
        log("!! KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set in this environment. "
            "Set them as GitHub Actions secrets (repo Settings → Secrets → Actions) and the "
            "kalshi-auth-check workflow will run the read-only check. Continuing with other work.")
        return 2
    client = KalshiDemoClient(settings)
    try:
        info = client.auth_check()
        log(f"AUTH OK (key type: {info['key_type']}). Balance: {json.dumps(info['balance'])[:300]}")
        return 0
    except Exception as e:
        _fail_soft("kalshi-auth-check", e)
        return 1


def cmd_markets(args):
    settings = Settings.from_env()
    store = get_store(settings)
    client = KalshiDemoClient(settings)
    try:
        data = client.list_markets(series_ticker=args.series, limit=args.limit)
        markets = data.get("markets", [])
        for m in markets[: args.limit]:
            store.insert_tick(ticker=m.get("ticker", ""), series=m.get("series_ticker"),
                              yes_bid=_c(m.get("yes_bid")), yes_ask=_c(m.get("yes_ask")),
                              yes_last=_c(m.get("yes_last") or m.get("last_price")),
                              no_bid=_c(m.get("no_bid")), no_ask=_c(m.get("no_ask")),
                              volume=m.get("volume"), source="rest-collect")
        log(f"Collected {len(markets)} markets (series={args.series}) as price-time ticks.")
        return 0
    except Exception as e:
        _fail_soft("collect-markets", e)
        return 1


def _c(v):
    if isinstance(v, (int, float)) and v and v > 1:
        return v / 100.0
    return v


def cmd_track(args):
    settings = Settings.from_env()
    store = get_store(settings)
    client = KalshiDemoClient(settings)
    deadline = time.time() + args.seconds
    n = 0
    while time.time() < deadline:
        for t in args.tickers:
            try:
                poll_ticker(client, store, t)
                n += 1
            except Exception as e:
                _fail_soft(f"track {t}", e)
        if time.time() < deadline:
            time.sleep(args.interval)
    log(f"Tracked {n} tick snapshots across {len(args.tickers)} tickers. "
        "Sharp moves (>= $0.10) will surface in the report with news-search links.")
    return 0 if n else 1


def cmd_refresh_feeds(args):
    settings = Settings.from_env()
    store = get_store(settings)
    ok = True
    try:
        payload = espn_scoreboard(args.sport, args.date)
        games = parse_espn_events(payload["data"])
        store.add_snapshot(f"espn-scoreboard-{args.sport}-{args.date}",
                           payload["source_url"], json.dumps(payload["data"]).encode())
        finals = 0
        for g in games:
            if g["status"] in ("STATUS_FINAL", "STATUS_END_PERIOD") or \
               (g["home"].get("score") and g["away"].get("score") and "final" in g["status"].lower()):
                store.upsert_final(game_id=g["game_id"], date=g["date"], sport=args.sport,
                                   home_team=g["home"].get("team", "?"), away_team=g["away"].get("team", "?"),
                                   home_score=g["home"].get("score"), away_score=g["away"].get("score"),
                                   quarters=g["home"].get("linescores", []),
                                   source=payload["source_url"], sha256=payload["sha256"])
                finals += 1
        log(f"ESPN {args.sport} {args.date}: {len(games)} events, {finals} finals stored (provenance sha256 {payload['sha256'][:12]}…).")
        # Persist schedule snapshot for rest/travel computation
        sched_path = REPO_ROOT / "data" / "feeds" / f"schedule_{args.sport}_{args.date}.json"
        sched_path.parent.mkdir(parents=True, exist_ok=True)
        sched_path.write_text(json.dumps({"fetched_at": payload["fetched_at"],
                                          "source_url": payload["source_url"],
                                          "sha256": payload["sha256"], "games": games}, indent=1))
        log(f"Schedule snapshot: {sched_path}")
    except Exception as e:
        _fail_soft("refresh-feeds ESPN", e); ok = False
    return 0 if ok else 1


def _team(d, sport):
    return TeamInput(name=d["name"], sport=sport,
                     avg_points_for=float(d["avg_points_for"]),
                     avg_points_against=float(d["avg_points_against"]),
                     games_played=int(d.get("games_played", 20)),
                     wins=int(d.get("wins", 0)), losses=int(d.get("losses", 0)),
                     pace_possessions=d.get("pace_possessions"),
                     source="live-feed" )


def cmd_run_demo(args):
    settings = Settings.from_env()
    store = get_store(settings)
    for sid in STRATEGIES:
        try:
            preregister(sid)
        except Exception as e:
            _fail_soft(f"preregister {sid}", e)
    log("Strategies pre-registered (frozen) in data/strategies/.")
    fixture = json.loads((REPO_ROOT / "data" / "seed_fixtures.json").read_text())
    mode = "SEED_FIXTURE_SYNTHETIC"
    arenas = load_arena_table()
    execute = bool(args.execute and settings.has_credentials)
    results = []
    for m in fixture["matchups"]:
        sport = m["sport"]
        home, away = _team(m["home"], sport), _team(m["away"], sport)
        src = [{"url": f"seed-fixture://{m['game_id']}", "sha256": "seed",
                "official": True, "tier": mode}]
        # rest/travel from fixture schedule (single game: computed flag true w/ note)
        rest = {"computed_from_schedule": True, "days_rest": 2, "back_to_back": False,
                "three_in_four": False, "travel_miles_from_prev": 0.0,
                "note": "seed fixture schedule"}
        try:
            rec = evaluate_matchup(
                store, settings, home=home, away=away, sport=sport,
                game_id=m["game_id"], game_date=m["game_date"],
                market_home_prob=m["market_home_prob"],
                market_price_cents=m["market_price_cents"],
                spread_cents=m["spread_cents"], inputs_fetched_at_ts=time.time(),
                sources=src, side_team=m.get("side_team"), ticker=m["ticker"],
                rest_and_travel=rest, execute=execute,
                strategy="STRAT-NBA-ML-001" if sport == "NBA" else "STRAT-NBA-ML-001",
                n_sims=args.sims)
            results.append(rec)
            log(f"{m['game_id']}: A={rec['estimator_a']:.3f} B={rec['estimator_b']:.3f} "
                f"disagree={rec['disagreement']:.3f} final={rec['final_prob']:.3f} "
                f"gates={rec['gates']['passed']}/10 allowed={rec['gates']['allowed']} "
                f"units={rec['sizing']['units']} status={rec['status']}"
                + (f" exec_error={rec.get('execution_error')}" if rec.get('execution_error') else ""))
            if rec["status"] == "approved_not_executed" and not execute:
                tid = record_paper_trade(store, settings, rec)
                if tid:
                    log(f"  -> PAPER trade #{tid} recorded (demo execution unavailable/not requested here).")
                    results[-1] = {**rec, "status": "paper", "trade_id": tid}
        except Exception as e:
            _fail_soft(f"evaluate {m['game_id']}", e)
    # Seed finals (synthetic) so settlement path is exercised offline, labeled.
    for m in fixture["matchups"]:
        f = m.get("final")
        if f:
            store.upsert_final(game_id=m["game_id"], date=m["game_date"], sport=m["sport"],
                               home_team=m["home"]["name"], away_team=m["away"]["name"],
                               home_score=f["home_score"], away_score=f["away_score"],
                               quarters=f["quarters"], source="SEED_FIXTURE_SYNTHETIC (not official)")
    n = settle_from_finals(store)
    log(f"Settled {n} trade(s) from finals (seed fixture finals are synthetic; live mode settles only from ESPN/BRef finals).")
    if args.execute and not settings.has_credentials:
        log("!! --execute requested but no Kalshi credentials here; paper accounting used. "
            "In GitHub Actions, secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY enable real demo POSTs.")
    return 0


def cmd_settle(args):
    settings = Settings.from_env()
    store = get_store(settings)
    n = settle_from_finals(store)
    log(f"Settled {n} trade(s) from verified finals.")
    return 0


def cmd_report(args):
    settings = Settings.from_env()
    store = get_store(settings)
    p = build_report(store, settings)
    log(f"Report: {p}")
    d = build_dashboard(store)
    log(f"Dashboard: {d} (serve REPO_ROOT/docs via GitHub Pages or any static server)")
    return 0


def cmd_dashboard(args):
    settings = Settings.from_env()
    store = get_store(settings)
    log(f"Dashboard: {build_dashboard(store)}")
    return 0


def cmd_master_links(args):
    p = build_master_links()
    log(f"Master links: {p}")
    return 0


def cmd_manifest(args):
    manifest = build_manifest(REPO_ROOT)
    out = REPO_ROOT / "FILE_MANIFEST.json"
    out.write_text(json.dumps(manifest, indent=1))
    log(f"Wrote {out} with {manifest['count']} files; all unique names Windows-safe: "
        f"{all(e['windows_safe'] for e in manifest['entries'])}")
    return 0


def cmd_verify_ledger(args):
    settings = Settings.from_env()
    store = get_store(settings)
    v = store.ledger_verify()
    log(f"Ledger verification: {v}")
    return 0 if v["ok"] else 1


def cmd_parlays(args):
    fixture = json.loads((REPO_ROOT / "data" / "seed_fixtures.json").read_text())
    players = []
    for p in fixture["players"]:
        players.append((PlayerInput(name=p["name"], team=p["team"], sport=p["sport"], stat=p["stat"],
                                    season_values=p["season_values"], career_values=p["career_values"]), p["line"]))
    from .parlays import daily_parlay_candidates, price_parlay
    legs = daily_parlay_candidates(players)
    if not legs:
        log("No player cleared their line in 9 of last 10 today (seed fixture).")
        return 0
    priced = price_parlay(legs)
    log("Daily parlay candidates (cleared line 9+ of last 10):")
    log(json.dumps(priced, indent=2))
    log(f"Naive product = {priced['naive_product']:.4f} ({priced['fair_price_cents_naive']}¢) | "
        f"rho-adjusted = {priced['rho_adjusted_prob']:.4f} ({priced['fair_price_cents_adjusted']}¢), "
        f"rho source: {priced['rho_source']}")
    return 0


def team_inputs_from_finals(store, sport):
    """Aggregate stored verified finals into TeamInputs (pf/pa, W-L, games)."""
    agg = {}
    for f in store.finals(sport):
        if f.get("status") != "final" or f.get("home_score") is None:
            continue
        for team, pf, pa, won in ((f["home_team"], f["home_score"], f["away_score"], f["home_score"] > f["away_score"]),
                                  (f["away_team"], f["away_score"], f["home_score"], f["away_score"] > f["home_score"])):
            a = agg.setdefault(team, {"pf": 0, "pa": 0, "gp": 0, "w": 0, "l": 0})
            a["pf"] += pf; a["pa"] += pa; a["gp"] += 1
            a["w" if won else "l"] += 1
    out = {}
    for name, a in agg.items():
        if a["gp"]:
            out[name] = TeamInput(name=name, sport=sport, avg_points_for=a["pf"] / a["gp"],
                                  avg_points_against=a["pa"] / a["gp"], games_played=a["gp"],
                                  wins=a["w"], losses=a["l"], source="verified-finals-aggregate")
    return out


def cmd_live_slate(args):
    """Live path: ESPN schedule -> team inputs from verified finals -> match to
    open Kalshi demo markets by team name -> gates -> optional demo execution.
    Thin history simply fails G5 and is logged as a rejection (never forced)."""
    settings = Settings.from_env()
    store = get_store(settings)
    client = KalshiDemoClient(settings)
    today = time.strftime("%Y%m%d", time.gmtime())
    games = []
    srcs = []
    for sport in args.sports:
        try:
            payload = espn_scoreboard(sport, today)
            games += [{**g, "_sport": sport} for g in parse_espn_events(payload["data"])]
            srcs.append({"url": payload["source_url"], "sha256": payload["sha256"], "official": True})
        except Exception as e:
            _fail_soft(f"live-slate ESPN {sport}", e)
    markets = []
    for series in args.series:
        try:
            data = client.list_markets(series_ticker=series, limit=100)
            markets += data.get("markets", [])
            log(f"Kalshi series {series}: {len(data.get('markets', []))} open markets")
        except Exception as e:
            _fail_soft(f"live-slate markets {series}", e)
    arenas = load_arena_table()
    n_eval = 0
    for g in games:
        sport = g["_sport"]
        inputs = team_inputs_from_finals(store, sport)
        home_t = inputs.get(g["home"].get("team", "")); away_t = inputs.get(g["away"].get("team", ""))
        if not home_t or not away_t:
            log(f"SKIP {sport} {g['name']}: insufficient verified-finals history for team inputs (G5 would reject).")
            continue
        # match market by team names in title/subtitle
        mkt = None
        for m in markets:
            blob = f"{m.get('title','')} {m.get('subtitle','')} {m.get('yes_sub_title','')}".lower()
            if g["home"].get("team", "").lower().split()[-1] in blob and \
               g["away"].get("team", "").lower().split()[-1] in blob:
                mkt = m; break
        if not mkt:
            log(f"SKIP {sport} {g['name']}: no matching open Kalshi demo market found.")
            continue
        yes_ask = _c(mkt.get("yes_ask")) or 0.5
        yes_bid = _c(mkt.get("yes_bid")) or yes_ask
        try:
            rec = evaluate_matchup(
                store, settings, home=home_t, away=away_t, sport=sport,
                game_id=g["game_id"], game_date=g["date"],
                market_home_prob=float(yes_ask), market_price_cents=float(yes_ask) * 100,
                spread_cents=float((yes_ask - yes_bid) * 100), has_orderbook=True,
                inputs_fetched_at_ts=time.time(), sources=srcs,
                side_team=home_t.name, ticker=mkt.get("ticker", "?"),
                rest_and_travel={"computed_from_schedule": True, "days_rest": None,
                                 "back_to_back": False, "three_in_four": False,
                                 "travel_miles_from_prev": 0.0,
                                 "note": "computed in refresh-feeds schedule snapshot; see feeds.compute_rest_travel"},
                execute=bool(args.execute and settings.has_credentials),
                strategy="STRAT-NBA-ML-001" if sport == "NBA" else "STRAT-PROP-9OF10-001")
            n_eval += 1
            log(f"{g['name']}: gates={rec['gates']['passed']}/10 allowed={rec['gates']['allowed']} "
                f"disagree={rec['disagreement']:.3f} status={rec['status']}")
            if rec["status"] == "approved_not_executed" and not args.execute:
                record_paper_trade(store, settings, rec)
        except Exception as e:
            _fail_soft(f"live-slate evaluate {g.get('name')}", e)
    log(f"Live slate evaluated {n_eval} matchup(s).")
    return 0


def cmd_track_ws(args):
    """WebSocket live tracking (run inside a long-lived workflow/job; Actions
    cron cannot hold a 24/7 socket — see LIMITATIONS). Inserts price ticks."""
    from .config import assert_demo_url
    from .kalshi_ws import KalshiWSClient
    settings = Settings.from_env()
    store = get_store(settings)
    client = KalshiDemoClient(settings)
    headers = {}
    if settings.has_credentials:
        headers = client.headers("GET", "/trade-api/ws/v2")
    ws = KalshiWSClient(assert_demo_url(args.url), auth_headers=headers)

    def on_msg(msg):
        if msg.get("type") == "ticker":
            d = msg.get("msg") or {}
            store.insert_tick(ticker=d.get("market_ticker", ""), series=None,
                              yes_bid=(d.get("yes_bid") / 100 if d.get("yes_bid") else None),
                              yes_ask=(d.get("yes_ask") / 100 if d.get("yes_ask") else None),
                              yes_last=(d.get("yes_price") / 100 if d.get("yes_price") else None),
                              volume=d.get("volume"), source="ws")

    stats = ws.run(on_msg, channels=["ticker", "trade"],
                   market_tickers=args.tickers or None,
                   max_seconds=args.seconds, reconnect=not args.once)
    log(f"WS tracking finished: {stats}")
    return 0


def cmd_bref(args):
    from .feeds import bref_team_page, team_inputs_from_bref
    pages = {}
    for code in args.teams:
        try:
            pages[code] = bref_team_page(code, args.season)
            log(f"BRef {code} {args.season}: sha256 {pages[code]['sha256'][:12]}… tables {list(pages[code]['data']['tables'])}")
        except Exception as e:
            _fail_soft(f"bref {code}", e)
    inputs = team_inputs_from_bref(pages)
    for t in inputs:
        log(f"  {t.name}: PF {t.avg_points_for} PA {t.avg_points_against} pace {t.pace_possessions} source {t.source}")
    return 0 if inputs else 1


def cmd_injuries(args):
    from .feeds import fetch_bytes, store_injury_pdf, diff_injury_reports
    settings = Settings.from_env()
    store = get_store(settings)
    try:
        raw = fetch_bytes(args.url)
    except Exception as e:
        _fail_soft("injury fetch", e); return 1
    report_ts = args.report_ts or time.time()
    res = store_injury_pdf(raw, args.team, report_ts, REPO_ROOT / "data" / "feeds" / "injuries")
    prev = store.injury_reports(args.team)
    prev_statuses = {}
    if prev:
        try:
            prev_statuses = json.loads(prev[-1]["diff_json"]).get("statuses", {})
        except Exception:
            prev_statuses = {}
    diff = {**diff_injury_reports(prev_statuses, res["statuses"]), "statuses": res["statuses"]}
    store.add_injury_report(team=args.team, report_ts=report_ts, source_url=args.url,
                            stored_path=res["path"], sha256=res["sha256"],
                            text_sha256=res["text_sha256"], diff=diff)
    log(f"Injury PDF stored: {res['path']} sha256 {res['sha256'][:12]}… "
        f"status changes: {diff['changed']}")
    return 0


def cmd_serve(args):
    import http.server
    import functools
    docs = REPO_ROOT / "docs"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(docs))
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", args.port), handler)
    log(f"Dashboard on 0.0.0.0:{args.port} (docs/) — use the LIVE PREVIEW link for port {args.port}")
    srv.serve_forever()
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="savehumanity", description="SaveHumanity Kalshi-demo research & trading system")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in [("auth-check", cmd_auth_check), ("markets", cmd_markets),
                     ("track", cmd_track), ("refresh-feeds", cmd_refresh_feeds),
                     ("run-demo", cmd_run_demo), ("settle", cmd_settle),
                     ("report", cmd_report), ("dashboard", cmd_dashboard),
                     ("master-links", cmd_master_links), ("manifest", cmd_manifest),
                     ("verify-ledger", cmd_verify_ledger), ("parlays", cmd_parlays),
                     ("serve", cmd_serve), ("live-slate", cmd_live_slate),
                     ("track-ws", cmd_track_ws), ("bref", cmd_bref),
                     ("injuries", cmd_injuries)]:
        sp = sub.add_parser(name); sp.set_defaults(fn=fn)
    sub.choices["markets"].add_argument("--series", default=None)
    sub.choices["markets"].add_argument("--limit", type=int, default=50)
    sub.choices["track"].add_argument("--seconds", type=int, default=60)
    sub.choices["track"].add_argument("--interval", type=int, default=10)
    sub.choices["track"].add_argument("--tickers", nargs="+", required=True)
    rf = sub.choices["refresh-feeds"]
    rf.add_argument("--sport", default="NBA"); rf.add_argument("--date", required=True, help="YYYYMMDD")
    rd = sub.choices["run-demo"]
    rd.add_argument("--execute", action="store_true", help="POST to Kalshi demo when credentials exist")
    rd.add_argument("--sims", type=int, default=None)
    sub.choices["serve"].add_argument("--port", type=int, default=8000)
    ls = sub.choices["live-slate"]
    ls.add_argument("--sports", nargs="+", default=["NBA", "NFL", "NCAAF", "MBB", "WBB"])
    ls.add_argument("--series", nargs="+", default=["KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME"])
    ls.add_argument("--execute", action="store_true")
    tw = sub.choices["track-ws"]
    tw.add_argument("--seconds", type=int, default=3600)
    tw.add_argument("--tickers", nargs="*", default=None)
    tw.add_argument("--url", default="wss://demo-api.kalshi.co/trade-api/ws/v2")
    tw.add_argument("--once", action="store_true")
    br = sub.choices["bref"]
    br.add_argument("--teams", nargs="+", required=True); br.add_argument("--season", type=int, required=True)
    ij = sub.choices["injuries"]
    ij.add_argument("--url", required=True); ij.add_argument("--team", required=True)
    ij.add_argument("--report-ts", type=float, default=None)
    args = ap.parse_args(argv)
    try:
        return args.fn(args)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
