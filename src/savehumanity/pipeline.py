"""End-to-end autonomous cycle: refresh -> freshness/provenance gates -> simulate (A vs B,
disagreement headline) -> market-anchor blend -> 10 gates -> sealed ledger -> demo order
(if keys+allow flag) or labelled PAPER trade -> settle from verified finals -> reports data.
Demo account exclusively. Any failed connection is logged and the cycle continues."""
from __future__ import annotations
import hashlib, math, random, sqlite3, time, uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from .config import Settings, LEAGUES, KALSHI_CATEGORIES, ROOT
from .db import connect, jdump, log_limitation
from .kalshi_client import KalshiDemoClient, deterministic_client_order_id, build_v2_exit_body
from .simulation import (TeamInput, estimate_matchup, market_anchor_blend, luck_zscore,
                         player_points_mc, over_prob, gaussian_copula_joint, naive_product, injury_adjustment, quarter_winprob_path)
from .strategy import (default_strategies, evaluate_gates, gates_allow_trade, ev_per_contract,
                       stake_units, contracts_for_units, break_even_prob, canonical, sha256_hex, fee_per_contract_usd)
from .ledger import seal_pick, verify_chain
from . import data_feeds

SYNTH_TEAMS = ["Atlanta Hawks","Boston Celtics","Chicago Bulls","Dallas Mavericks","Denver Nuggets",
 "Golden State Warriors","Houston Rockets","Los Angeles Lakers","Miami Heat","Milwaukee Bucks",
 "New York Knicks","Phoenix Suns"]

def utcnow() -> datetime: return datetime.now(timezone.utc)

def ensure_preregistrations(c: sqlite3.Connection):
    """Freeze a pre-registration file per strategy before its first bet. Immutable in DB."""
    out = {}
    reg_dir = ROOT / "strategies"; reg_dir.mkdir(exist_ok=True)
    for s in default_strategies():
        row = c.execute("SELECT digest FROM preregistrations WHERE strategy_id=?", (s.strategy_id,)).fetchone()
        digest = s.digest()
        if row and row["digest"] != digest:
            log_limitation(c, "preregistration", f"Strategy {s.strategy_id} payload changed after freeze (stored {row['digest'][:12]} vs new {digest[:12]}). Trade refused until new version registered.", "Version-bump strategy_id/version and re-freeze.")
            out[s.strategy_id] = {"frozen": False, "digest": digest, "conflict": True}
            continue
        if not row:
            c.execute("INSERT INTO preregistrations VALUES(?,?,?,?)", (s.strategy_id, time.time(), jdump(s.payload()), digest))
            (reg_dir / f"{s.strategy_id}.v{s.version}.{digest[:12]}.json").write_text(jdump({**s.payload(), "digest": digest, "frozen_epoch": time.time()}), encoding="utf-8")
        out[s.strategy_id] = {"frozen": True, "digest": digest, "conflict": False}
    c.commit(); return out

# ---------- synthetic offline universe (explicitly labelled; used only when live feeds unreachable) ----------
def seed_synthetic(c: sqlite3.Connection, seed: int = 20261225):
    rng = random.Random(seed)
    if c.execute("SELECT COUNT(*) n FROM team_stats WHERE source='synthetic-seed'").fetchone()["n"]:
        return {"synthetic": True, "note": "already seeded"}
    ratings = {}
    for t in SYNTH_TEAMS:
        off = rng.gauss(112, 4); d = rng.gauss(112, 4); ratings[t] = (off, d)
        w = max(5, int(41 + (off - d) * 2 + rng.gauss(0, 4))); l = 82 - w
        c.execute("INSERT OR REPLACE INTO team_stats VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  ("NBA", t, "2026-27-synthetic", off, d, rng.gauss(99, 2), w, l, 0.58, "synthetic-seed", time.time()))
    # 60 historical synthetic games with quarter scores
    base = utcnow().date() - timedelta(days=90)
    gid = 900000
    for i in range(60):
        h, a = rng.sample(SYNTH_TEAMS, 2)
        eh = (ratings[h][0] + ratings[a][1]) / 2 + 3
        ea = (ratings[a][0] + ratings[h][1]) / 2
        sh, sa = int(rng.gauss(eh, 12)), int(rng.gauss(ea, 12))
        if sh == sa: sh += 2
        qs = [sh//4]*4; qs[3] += sh - sum(qs); qa = [sa//4]*4; qa[3] += sa - sum(qa)
        c.execute("INSERT OR REPLACE INTO games(game_id,league,date,home_team,away_team,home_score,away_score,q1_home,q2_home,q3_home,q4_home,q1_away,q2_away,q3_away,q4_away,status,verified,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (str(gid+i), "NBA", (base+timedelta(days=i)).isoformat(), h, a, sh, sa, *qs, *qa, "STATUS_FINAL", 1, "synthetic-seed", time.time()))
    # player gamelogs: 2 stars per team
    for t in SYNTH_TEAMS:
        for k in range(2):
            name = f"{t.split()[-1]} Star{k+1} (synthetic)"
            mu = rng.uniform(18, 30)
            for d in range(12):
                c.execute("INSERT INTO player_game_log(league,player,team,game_date,minutes,pts,reb,ast,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          ("NBA", name, t, (base+timedelta(days=70+d)).isoformat(), rng.gauss(32,3),
                           max(0, rng.gauss(mu, 6)), rng.gauss(5,2), rng.gauss(4,2), "synthetic-seed", time.time()))
    c.commit(); return {"synthetic": True, "teams": len(ratings)}

def load_teams(c: sqlite3.Connection, league: str) -> list[TeamInput]:
    rows = c.execute("SELECT * FROM team_stats WHERE league=? ORDER BY fetched_epoch DESC", (league,)).fetchall()
    seen, out = set(), []
    for r in rows:
        if r["team"] in seen: continue
        seen.add(r["team"]); out.append(TeamInput(r["team"], r["off_rtg"] or 112, r["def_rtg"] or 112, r["pace"] or 100, r["wins"] or 0, r["losses"] or 0))
    return out

def league_home_rate(c: sqlite3.Connection, league: str) -> float:
    r = c.execute("SELECT COUNT(*) n, SUM(CASE WHEN home_score>away_score THEN 1 ELSE 0 END) hw FROM games WHERE league=? AND verified=1", (league,)).fetchone()
    if r and r["n"] >= 20: return max(0.35, min(0.75, r["hw"]/r["n"]))
    return 0.58  # documented prior if insufficient verified finals (flagged in reports)

# ---------- Kalshi ingest ----------
def ingest_kalshi_markets(c: sqlite3.Connection, client: KalshiDemoClient, limit_series_per_cat: int = 12) -> dict:
    summary = {"categories": {}, "ticks": 0, "errors": []}
    for cat in KALSHI_CATEGORIES:
        data, meta = client.list_series(category=cat, limit=20)
        if data is None:
            summary["categories"][cat] = {"ok": False, "error": meta.get("error")}
            summary["errors"].append(f"{cat}: {meta.get('error')}")
            continue
        series = data.get("series", [])[:limit_series_per_cat]
        summary["categories"][cat] = {"ok": True, "series_sample": [s.get("ticker") for s in series]}
        for s in series:
            mdata, mmeta = client.list_markets(series_ticker=s.get("ticker"), limit=50)
            if not mdata: continue
            for m in mdata.get("markets", []):
                bid, ask, mid_f, last_f = parse_market_fields(m)
                c.execute("INSERT INTO price_ticks(ts_epoch,ticker,series_ticker,category,yes_bid,yes_ask,yes_mid,last_price,source,title) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (time.time(), m.get("ticker"), s.get("ticker"), cat, bid, ask, mid_f, last_f, "kalshi-demo", m.get("title") or ""))
                summary["ticks"] += 1
    c.commit(); return summary


def parse_market_fields(m: dict) -> tuple[float | None, float | None, float | None, float | None]:
    """Normalize Kalshi market fields -> (yes_bid, yes_ask, yes_mid, last) in dollars.
    Live schema (verified on main-lineage Actions sample 2026-12-26): yes_bid_dollars,
    yes_ask_dollars, last_price_dollars are dollar strings; no guaranteed mid field exists,
    so mid = (bid+ask)/2 when both present, else yes_mid_dollars, else last price."""
    bid = _f(m.get("yes_bid_dollars") if m.get("yes_bid_dollars") is not None else m.get("yes_bid"))
    ask = _f(m.get("yes_ask_dollars") if m.get("yes_ask_dollars") is not None else m.get("yes_ask"))
    last = _f(m.get("last_price_dollars") if m.get("last_price_dollars") is not None else m.get("last_price"))
    mid = None
    if bid is not None and ask is not None: mid = (bid + ask) / 2.0
    if mid is None: mid = _f(m.get("yes_mid_dollars"))
    if mid is None: mid = last
    return bid, ask, mid, last

def _f(x):
    try: return float(x) if x is not None else None
    except Exception: return None

# ---------- backtest (walk-forward on verified finals; synthetic if none) ----------
def backtest(c: sqlite3.Connection, league: str = "NBA", seed: int = 20261225) -> dict:
    """Out-of-sample log-loss for A, B, blend, blend+market-anchor (market = true prob + noise in synthetic mode).
    Returns measured loglosses used as market-anchor weights. No in-sample fitting of home advantage."""
    teams = {t.name: t for t in load_teams(c, league)}
    rows = c.execute("SELECT * FROM games WHERE league=? AND verified=1 ORDER BY date", (league,)).fetchall()
    if len(rows) >= 40:
        # Preferred: leakage-free walk-forward (prior-games-only inputs). Market log-loss is not
        # yet measured from closing lines at scale, so anchor weight falls back to blend log-loss
        # (documented in BACKTEST_OOS report) until closing_lines n sufficient.
        from .analysis import walkforward_oos
        wf = walkforward_oos(c, league)
        if wf.get("n_scored", 0) >= 15 and wf.get("ll_blend") is not None:
            return {"n": wf["n_scored"], "ll_a": wf["ll_a"], "ll_b": wf["ll_b"], "ll_blend": wf["ll_blend"],
                    "ll_market": wf["ll_blend"], "ll_anchor": wf["ll_blend"],
                    "source": "walkforward-prior-games-only", "t_blend_minus_a": wf.get("t_blend_minus_a"),
                    "t_blend_minus_b": wf.get("t_blend_minus_b")}
    sd = LEAGUES[league]["margin_sd"]; hwr = league_home_rate(c, league)
    rng = random.Random(seed)
    res = {"n": 0, "ll_a": [], "ll_b": [], "ll_blend": [], "ll_market": [], "ll_anchor": [], "source": "verified-finals"}
    if len(rows) < 10:
        res["source"] = "synthetic-simulated-season"
        # simulate a season from team inputs
        names = list(teams) or SYNTH_TEAMS
        ratings = {n: (teams[n].off_rtg, teams[n].def_rtg) if n in teams else (112,112) for n in names}
        losses = {k: [] for k in res if k.startswith("ll_")}
        for _ in range(400):
            h, a = rng.sample(names, 2)
            eh = (ratings[h][0]+ratings[a][1])/2 + 3; ea = (ratings[a][0]+ratings[h][1])/2
            y = 1 if rng.gauss(eh-ea, sd) > 0 else 0
            from .simulation import norm_cdf
            true_p = norm_cdf((eh-ea)/sd)
            mkt = min(max(true_p + rng.gauss(0, 0.05), 0.01), 0.99)
            ht = teams.get(h, TeamInput(h, ratings[h][0], ratings[h][1], 100, 41, 41))
            at = teams.get(a, TeamInput(a, ratings[a][0], ratings[a][1], 100, 41, 41))
            est = estimate_matchup(ht, at, margin_sd=sd, league_home_win_rate=hwr)
            anch, _ = market_anchor_blend(est.blend_p_home, mkt, 0.62, 0.60)
            for k, p in [("ll_a",est.p_home_a),("ll_b",est.p_home_b),("ll_blend",est.blend_p_home),("ll_market",mkt),("ll_anchor",anch)]:
                losses[k].append((min(max(p,1e-9),1-1e-9), y))
        for k in losses:
            res[k] = sum(-(y*math.log(p)+(1-y)*math.log(1-p)) for p,y in losses[k]) / max(len(losses[k]),1)
        res["n"] = 400; return res
    losses = {k: [] for k in res if k.startswith("ll_")}
    for r in rows:
        if r["home_team"] not in teams or r["away_team"] not in teams: continue
        est = estimate_matchup(teams[r["home_team"]], teams[r["away_team"]], margin_sd=sd, league_home_win_rate=hwr)
        y = 1 if r["home_score"] > r["away_score"] else 0
        for k, p in [("ll_a",est.p_home_a),("ll_b",est.p_home_b),("ll_blend",est.blend_p_home)]:
            losses[k].append((min(max(p,1e-9),1-1e-9), y))
    for k in ("ll_a","ll_b","ll_blend"):
        res[k] = sum(-(y*math.log(p)+(1-y)*math.log(1-p)) for p,y in losses[k]) / max(len(losses[k]),1) if losses[k] else 0.69
    res["ll_market"] = res["ll_blend"]; res["ll_anchor"] = res["ll_blend"]; res["n"] = len(losses["ll_a"])
    return res

# ---------- settlement ----------
def settle_trades(c: sqlite3.Connection, client=None) -> dict:
    settled = 0
    rows = c.execute("""SELECT t.*, p.event_key, p.side, p.league, p.market_prob FROM trades t
                        JOIN picks p ON p.pick_id=t.pick_id WHERE t.status IN ('paper','filled','resting')""").fetchall()
    for r in rows:
        # event_key format: NBA|Away@Home|game_id  or PROP|player|line  or WX|series|bucket
        parts = (r["event_key"] or "").split("|")
        outcome_yes = None; src = ""
        if len(parts) == 3 and parts[0] in LEAGUES:
            g = c.execute("SELECT * FROM games WHERE game_id=? AND verified=1", (parts[2],)).fetchone()
            if g:
                import json as _json
                prow = c.execute("SELECT payload FROM picks WHERE pick_id=?", (r["pick_id"],)).fetchone()
                backed = (_json.loads(prow["payload"]).get("backed_team") if prow else None)
                winner = g["home_team"] if g["home_score"] > g["away_score"] else g["away_team"]
                if backed:
                    outcome_yes = 1 if winner == backed else 0
                else:
                    home_won = g["home_score"] > g["away_score"]
                    outcome_yes = 1 if (home_won if r["side"]=="yes" else not home_won) else 0
                src = f"official-final game {g['game_id']} {g['away_score']}@{g['home_score']} winner={winner}"
        elif len(parts) == 3 and parts[0] == "WX":
            # Settle from Kalshi's official market result (named station/rules) when reachable.
            if client is not None and getattr(client, "configured", False):
                try:
                    mdata, _mm = client.get_market(r["ticker"])
                    result = ((mdata or {}).get("market") or {}).get("result") or (mdata or {}).get("result")
                    if result in ("yes", "no"):
                        outcome_yes = 1 if result == "yes" else 0
                        src = f"kalshi market result={result} ticker={r['ticker']}"
                except Exception:
                    outcome_yes = None
        elif len(parts) == 3 and parts[0] == "PROP":
            # Settle from the first official gamelog row AFTER the seal date: pts > line wins (over).
            import json as _json2
            prow2 = c.execute("SELECT payload, sealed_epoch FROM picks WHERE pick_id=?", (r["pick_id"],)).fetchone()
            if prow2:
                pl = _json2.loads(prow2["payload"])
                pl_player, pl_line = pl.get("player"), pl.get("line")
                seal_date = time.strftime("%Y-%m-%d", time.gmtime(prow2["sealed_epoch"]))
                grow = c.execute("SELECT pts, game_date FROM player_game_log WHERE player=? AND game_date>? ORDER BY game_date ASC LIMIT 1",
                                 (pl_player, seal_date)).fetchone() if pl_player else None
                if grow and grow["pts"] is not None and pl_line is not None:
                    outcome_yes = 1 if grow["pts"] > pl_line else 0
                    src = f"official gamelog {pl_player} pts={grow['pts']} vs line {pl_line} on {grow['game_date']} source=player_game_log"
        if outcome_yes is None: continue
        won = outcome_yes
        _fee_total = fee_per_contract_usd(r["price_cents"]) * (r["contracts"] or 0)  # taker-fee assumption, labelled
        pnl = ((r["contracts"] * (1 - r["price_cents"]/100)) if won else -(r["contracts"] * r["price_cents"]/100)) - _fee_total
        c.execute("INSERT OR REPLACE INTO settlements(trade_id,pick_id,settled_epoch,result_yes,won,pnl_dollars,source) VALUES(?,?,?,?,?,?,?)", (r["trade_id"], r["pick_id"], time.time(), outcome_yes, won, pnl, src))
        c.execute("UPDATE trades SET status='settled', exit_reason=? WHERE trade_id=?", (f"settled from verified final: {src}", r["trade_id"]))
        settled += 1
    c.commit(); return {"settled": settled}


# ---------- portfolio sync (demo account; read-only) ----------
def sync_portfolio(c: sqlite3.Connection, client) -> dict:
    if not getattr(client, "configured", False):
        return {"ok": False, "error": "demo credentials not configured"}
    bal, bm = client.get_balance(); pos, pm = client.get_positions(); fills, fm = client.list_fills(); ords, om = client.list_orders()
    errs = [m.get("error") for m in (bm, pm, fm, om) if m.get("error")]
    c.execute("INSERT INTO portfolio_snapshots(ts_epoch,balance_cents,positions,fills,orders,source) VALUES(?,?,?,?,?,?)",
              (time.time(), (bal or {}).get("balance"), jdump(pos or {}), jdump(fills or {}), jdump(ords or {}), "kalshi-demo"))
    c.commit()
    return {"ok": not errs, "balance_cents": (bal or {}).get("balance"), "errors": errs[:3],
            "n_fills": len((fills or {}).get("fills", [])) if isinstance(fills, dict) else 0}

# ---------- closing-line capture (market-anchored prior vs closing line evidence) ----------
def capture_closing_lines(c: sqlite3.Connection) -> dict:
    rows = c.execute("SELECT pick_id, market_ticker, tip_epoch FROM picks WHERE tip_epoch IS NOT NULL AND tip_epoch<=? AND market_ticker IS NOT NULL AND market_ticker<>''", (time.time(),)).fetchall()
    n = 0
    for r in rows:
        if c.execute("SELECT COUNT(*) x FROM closing_lines WHERE pick_id=?", (r["pick_id"],)).fetchone()["x"]: continue
        tick = c.execute("SELECT ts_epoch, yes_mid, COUNT(*) OVER () n FROM price_ticks WHERE ticker=? AND ts_epoch<=? AND yes_mid IS NOT NULL ORDER BY ts_epoch DESC LIMIT 1",
                         (r["market_ticker"], r["tip_epoch"])).fetchone()
        if tick:
            c.execute("INSERT OR REPLACE INTO closing_lines VALUES(?,?,?,?,?,?)",
                      (r["pick_id"], r["market_ticker"], r["tip_epoch"], tick["yes_mid"], tick["ts_epoch"], tick["n"]))
            n += 1
    c.commit(); return {"captured": n}

# ---------- exit review (reasoning logged; no auto-sell without explicit exit gate path) ----------
def review_exits(c: sqlite3.Connection) -> list[dict]:
    """Flag open trades whose latest same-event pick now shows model_p < market_p (edge gone).
    Writes exit_reason review note; does NOT place sell orders (exits require their own gates)."""
    flagged = []
    rows = c.execute("""SELECT t.trade_id, t.pick_id, p.event_key FROM trades t JOIN picks p ON p.pick_id=t.pick_id
                        WHERE t.status IN ('paper','filled','resting')""").fetchall()
    for r in rows:
        newer = c.execute("SELECT model_prob, market_prob, sealed_epoch FROM picks WHERE event_key=? ORDER BY sealed_epoch DESC LIMIT 1", (r["event_key"],)).fetchone()
        my = c.execute("SELECT model_prob, market_prob, sealed_epoch FROM picks WHERE pick_id=?", (r["pick_id"],)).fetchone()
        if newer and my and newer["sealed_epoch"] > my["sealed_epoch"] and newer["model_prob"] is not None and newer["market_prob"] is not None:
            if newer["model_prob"] < newer["market_prob"]:
                note = (f"EXIT REVIEW {time.strftime('%FT%TZ', time.gmtime())}: latest model_p={newer['model_prob']:.3f} < market_p={newer['market_prob']:.3f} "
                        f"(was model_at_entry={my['model_prob']}, market_at_entry={my['market_prob']}). Edge gone on re-estimation; exit candidate for gated exit review — no auto-sell placed.")
                c.execute("UPDATE trades SET exit_reason=? WHERE trade_id=?", (note, r["trade_id"]))
                flagged.append({"trade_id": r["trade_id"], "event_key": r["event_key"], "note": note})
    c.commit(); return flagged


def _injury_adj_for_team(c: sqlite3.Connection, team: str) -> tuple[float, list]:
    """Expected-points adjustment from latest injury batch: OUT players' production redistributed
    to teammates (injury_adjustment). Returns (adj_pts, out_names). Roster from player_game_log
    last-10 averages; unknown roster -> adj 0 (never invents an adjustment)."""
    try:
        latest = c.execute("SELECT MAX(fetched_epoch) m FROM injuries").fetchone()
        if not latest or not latest["m"]: return 0.0, []
        outs = c.execute("SELECT player, status FROM injuries WHERE fetched_epoch=? AND team=? AND status='Out'", (latest["m"], team)).fetchall()
        if not outs: return 0.0, []
        roster = []
        for r in c.execute("SELECT player, AVG(pts) p, AVG(minutes) m FROM player_game_log WHERE team=? GROUP BY player", (team,)):
            roster.append({"name": r["player"], "minutes": r["m"] or 24.0, "pts_per_game": r["p"] or 10.0, "usage": (r["p"] or 10.0)})
        avg = {x["name"]: x for x in roster}
        out_players = [avg[o["player"]] for o in outs if o["player"] in avg]
        if not out_players or not roster: return 0.0, [o["player"] for o in outs]
        res = injury_adjustment(out_players, roster)
        return float(res["adj_pts"]), [x["name"] for x in out_players]
    except Exception:
        return 0.0, []


def _weather_cycle(c: sqlite3.Connection, settings: Settings, run_id: str, client, place_demo, prereg: dict) -> dict:
    """Weather strategy: NWS forecast -> bucket probs -> matched Kalshi temperature markets ->
    sealed pick (best fee-net edge bucket per series) -> 10 gates -> gated execution.
    Settlement is from the Kalshi market result (official named station/rules), never the forecast."""
    from .weather import CITIES, record_forecasts, parse_bucket, bucket_prob
    out = {"series": {}, "sealed_picks": []}
    for series in CITIES:
        try: record_forecasts(c, series)
        except Exception: pass
        fc = c.execute("SELECT forecast_high_f, ts_epoch FROM forecasts WHERE series_ticker=? ORDER BY ts_epoch DESC LIMIT 1", (series,)).fetchone()
        if not fc: 
            out["series"][series] = {"forecast": None}; continue
        fc_age_h = (time.time() - fc["ts_epoch"])/3600
        rows = c.execute("""SELECT ticker, title, yes_mid FROM price_ticks
            WHERE series_ticker=? AND yes_mid IS NOT NULL AND (ticker, ts_epoch) IN
              (SELECT ticker, MAX(ts_epoch) FROM price_ticks WHERE series_ticker=? AND yes_mid IS NOT NULL GROUP BY ticker)""",
            (series, series)).fetchall()
        best = None
        for r in rows:
            spec = parse_bucket(r["title"] or "")
            if not spec: continue
            p_model = bucket_prob(spec, float(fc["forecast_high_f"]))
            mkt = float(r["yes_mid"]); cents = max(1, min(99, round(mkt*100)))
            fee = fee_per_contract_usd(cents)
            edge = p_model - break_even_prob(cents, fee)
            if best is None or edge > best["edge"]: best = {"ticker": r["ticker"], "title": r["title"], "p_model": p_model, "market_p": mkt, "edge": edge, "spec": spec, "cents": cents, "fee": fee}
        out["series"][series] = {"forecast_high_f": fc["forecast_high_f"], "forecast_age_h": round(fc_age_h,2), "candidates": len(rows), "best": best}
        if not best or best["edge"] < 0.04:
            if best: out["series"][series]["reason_no_trade"] = f"best bucket edge {best['edge']:.3f} < 4c weather threshold"
            continue
        ev = best["p_model"] - best["cents"]/100.0 - best["fee"]
        units = stake_units(0.05, best["edge"], ev, settings.max_units_per_event)
        pick = {"league": "WEATHER", "event_key": f"WX|{series}|{best['ticker']}", "side": "yes",
                "model_prob": best["p_model"], "market_prob": best["market_p"], "prob_a": best["p_model"], "prob_b": best["p_model"],
                "disagreement": 0.05, "ev": ev, "stake_units": units, "strategy_id": "SH-WEATHER-FCST",
                "tip_epoch": time.time() + 12*3600, "surface": "bet", "market_ticker": best["ticker"],
                "series_ticker": series, "forecast_high_f": float(fc["forecast_high_f"]), "bucket": best["spec"],
                "fee_per_contract_usd": round(best["fee"], 6)}
        sealed = seal_pick(c, pick)
        ctx = {"stats_source_ok": fc_age_h <= 6, "schedule_source_ok": True, "data_age_hours": fc_age_h,
               "edge": best["edge"], "ev_per_unit": ev, "disagreement": 0.05,
               "model_oos_logloss": 0.69, "market_oos_logloss": 0.69,
               "luck_z_home": 0.0, "luck_z_away": 0.0, "side_is_home": True,
               "injury_fresh": True, "injury_known": True, "liquidity_usable": True,
               "seconds_to_tip": 12*3600, "min_seconds_to_tip": 300, "demo_only": True,
               "duplicate": _is_duplicate(c, sealed["pick_id"]), "open_units": _open_units(c),
               "max_open_units": settings.max_open_units, "sealed": True,
               "preregistered_ok": (prereg or {}).get("SH-WEATHER-FCST", {}).get("frozen", False)}
        gates = evaluate_gates(ctx)
        for gr in gates:
            c.execute("INSERT INTO gate_results(pick_id,run_id,ts_epoch,gate_id,passed,detail,value) VALUES(?,?,?,?,?,?,?)",
                      (sealed["pick_id"], run_id, time.time(), gr.gate_id, 1 if gr.passed else 0, gr.detail, gr.value))
        c.commit()
        allow, frac, why = gates_allow_trade(gates, settings.min_gate_pass_fraction)
        rec = {"pick_id": sealed["pick_id"], "series": series, "ticker": best["ticker"], "edge": round(best["edge"],4), "gates_passed": sum(g.passed for g in gates), "allow": allow, "why": why}
        if allow and units > 0:
            tr = _execute(c, client, pick, sealed, settings, place_demo,
                          f"WX forecast={fc['forecast_high_f']}F bucket={best['spec']} model={best['p_model']:.3f} market={best['market_p']:.3f} edge={best['edge']:.3f} gates {why}")
            rec["trade"] = tr
        out["series"][series]["sealed_pick"] = rec; out["sealed_picks"].append(rec)
    return out

# ---------- main cycle ----------
def run_cycle(settings: Settings, mode: str = "auto", place_demo: bool | None = None) -> dict:
    c = connect(settings.db_path)
    run_id = "run-" + uuid.uuid4().hex[:10]
    c.execute("INSERT INTO runs VALUES(?,?,?,?)", (run_id, time.time(), mode, "{}")); c.commit()
    summary: dict = {"run_id": run_id, "started_epoch": time.time(), "errors": [], "picks": [], "trades": []}
    prereg = ensure_preregistrations(c); summary["preregistrations"] = {k: v.get("digest","")[:12] for k,v in prereg.items()}
    client = KalshiDemoClient()
    summary["kalshi_configured"] = client.configured
    if client.configured:
        ok, data, meta = client.auth_check()
        summary["kalshi_auth_check"] = {"ok": ok, "balance": data.get("balance") if isinstance(data, dict) else None, "meta_status": meta.get("status"), "error": meta.get("error")}
        if not ok:
            log_limitation(c, "kalshi-auth", f"Read-only auth check failed: {meta.get('error')}", "Check KALSHI_KEY_ID/KALSHI_PRIVATE_KEY secrets (demo key, Ed25519, clock sync). Continuing offline.")
            summary["errors"].append(f"kalshi auth: {meta.get('error')}")
    else:
        summary["kalshi_auth_check"] = {"ok": False, "error": "credentials not present in this environment (expected in sandbox; set GH Actions secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)"}
        log_limitation(c, "kalshi-auth", "No demo credentials in environment.", "Set GitHub Actions secrets; workflow performs read-only check first.")
    try:
        summary["portfolio_sync"] = sync_portfolio(c, client)
    except Exception as e:
        summary["portfolio_sync"] = {"ok": False, "error": str(e)[:300]}
    # Kalshi market ingest (public reads; fails gracefully when egress blocked)
    try:
        ing = ingest_kalshi_markets(c, client)
        summary["kalshi_ingest"] = {"ticks": ing["ticks"], "category_ok": sum(1 for v in ing["categories"].values() if v.get("ok"))}
        if ing["ticks"] == 0:
            log_limitation(c, "kalshi-public-read", f"No market ticks ingested. Errors sample: {ing['errors'][:2]}", "In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.")
    except Exception as e:
        summary["errors"].append(f"kalshi ingest: {e}"); log_limitation(c, "kalshi-public-read", str(e), "Continue offline.")
    # ESPN refresh for today (NBA focus; other leagues same code path)
    espn_ok = False
    try:
        r = data_feeds.fetch_scoreboard(c, "NBA", utcnow())
        summary["espn_nba_today"] = {"n_games": len(r["games"]), "ok": r["ok"], "error": r["meta"].get("error")}
        espn_ok = r["ok"]
        inj = data_feeds.fetch_injury_pdfs(limit=2)
        summary["injury_pdfs"] = {"saved": len(inj["saved"]), "error": inj["page_meta"].get("error")}
        if not inj["saved"]:
            log_limitation(c, "injury-pdf", f"No injury PDFs saved ({inj['page_meta'].get('error')})", "Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.")
        else:
            newest = inj["saved"][0]
            text, how = data_feeds.extract_pdf_text(newest["path"])
            if text:
                parsed = data_feeds.parse_injury_pdf_text(text)
                changes = data_feeds.store_injury_batch(c, parsed, newest["path"], newest["sha256"], newest["url"])
                summary["injury_pdfs"].update({"parsed_rows": len(parsed), "status_changes": changes, "extract": how, "newest_sha": newest["sha256"][:12]})
            else:
                log_limitation(c, "injury-pdf-parse", f"PDF text extraction failed: {how}", "Install pypdf in workflow; PDF bytes+sha still stored with timestamp.")
        # Re-read the three official NBA team-stat pages (traditional/opponent/advanced); provenance-gated.
        try:
            pages = data_feeds.fetch_nba_team_stat_pages()
            summary["nba_stat_pages"] = {k: {"ok": v["ok"], "bytes": v["bytes"]} for k, v in pages.items()}
            if not all(v["ok"] for v in pages.values()):
                log_limitation(c, "nba-stat-pages", f"Official stat page fetch incomplete: {summary['nba_stat_pages']}", "stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).")
        except Exception as e:
            summary["errors"].append(f"nba stat pages: {e}")
        # Multi-league rolling slate refresh (projection inputs for all covered leagues).
        summary["league_slates"] = {}
        for lg in ("NBA","NFL","NCAAF","NCAA_WBB","NCAA_MBB"):
            if lg == "NBA": continue
            try:
                rr = data_feeds.fetch_scoreboard(c, lg, utcnow())
                st = data_feeds.fetch_standings(c, lg)
                n_stats = data_feeds.store_standings_stats(c, lg, st.get("teams", []), st.get("source_url","")) if st.get("teams") else 0
                summary["league_slates"][lg] = {"n_games": len(rr["games"]), "ok": rr["ok"], "standings_ok": st.get("ok"), "team_stats_stored": n_stats}
            except Exception as e:
                summary["league_slates"][lg] = {"ok": False, "error": str(e)[:200]}
    except Exception as e:
        summary["errors"].append(f"espn/injury: {e}")
    if mode == "synthetic" or not load_teams(c, "NBA"):
        summary["synthetic_seed"] = seed_synthetic(c, settings.seed)
    # injury rows (freshness gate ctx): latest stored age
    inj_row = c.execute("SELECT MAX(fetched_epoch) m FROM injuries").fetchone()
    injury_age_h = (time.time() - inj_row["m"])/3600 if inj_row and inj_row["m"] else 999
    _sa = c.execute("SELECT MAX(fetched_epoch) m FROM team_stats").fetchone()
    stats_age_h = (time.time() - _sa["m"]) / 3600 if _sa and _sa["m"] else 999.0
    summary["stats_age_hours"] = stats_age_h
    # backtest OOS loglosses
    bt = backtest(c, "NBA", settings.seed); summary["backtest_oos"] = bt
    teams_by_league = {lg: {x.name: x for x in load_teams(c, lg)} for lg in LEAGUES}
    teams = teams_by_league.get("NBA", {})
    if len(teams) < 2:
        summary["errors"].append("insufficient team inputs"); return summary
    hwr_by_league = {lg: league_home_rate(c, lg) for lg in LEAGUES}
    summary["home_win_rate_pinned"] = hwr_by_league
    bt_by_league = {"NBA": bt}
    # today's/upcoming slate across all covered leagues (picks only where team inputs exist)
    slate = c.execute("SELECT * FROM games WHERE verified=0 AND league IN ('NBA','NFL','NCAAF','NCAA_WBB','NCAA_MBB') ORDER BY league, date LIMIT 24").fetchall()
    if not any(g["league"] == "NBA" for g in slate):
        # create next synthetic slate for simulation exercise (labelled)
        rng = random.Random(settings.seed + 1)
        names = list(teams)
        for i in range(4):
            h, a = rng.sample(names, 2)
            gid = f"synth-{utcnow().date().isoformat()}-{i}"
            c.execute("INSERT OR REPLACE INTO games(game_id,league,date,home_team,away_team,home_score,away_score,q1_home,q2_home,q3_home,q4_home,q1_away,q2_away,q3_away,q4_away,status,verified,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (gid, "NBA", utcnow().date().isoformat(), h, a, 0, 0, 0,0,0,0, 0,0,0,0, "STATUS_SCHEDULED", 0, "synthetic-slate", time.time()))
        c.commit()
        slate = c.execute("SELECT * FROM games WHERE verified=0 AND league IN ('NBA','NFL','NCAAF','NCAA_WBB','NCAA_MBB') ORDER BY league, date LIMIT 24").fetchall()
    open_units = _open_units(c)
    for g in slate:
        lg = g["league"]; lteams = teams_by_league.get(lg, {})
        if g["home_team"] not in lteams or g["away_team"] not in lteams: continue
        teams = lteams; sd = LEAGUES[lg]["margin_sd"]; hwr = hwr_by_league[lg]
        if lg not in bt_by_league:
            bt_by_league[lg] = backtest(c, lg, settings.seed) if c.execute("SELECT COUNT(*) n FROM games WHERE league=? AND verified=1", (lg,)).fetchone()["n"] >= 40 else {"ll_blend": 0.69, "ll_market": 0.69, "source": "insufficient-history-fallback"}
        bt = bt_by_league[lg]
        strat_id = "SH-FULLGAME-EDGE" if lg == "NBA" else "SH-FULLGAME-EDGE-XLEAGUE"
        rt = data_feeds.rest_and_travel(c, lg, g["date"] or utcnow().date().isoformat(), g["home_team"], g["away_team"])
        adj_h, out_h = _injury_adj_for_team(c, g["home_team"])
        adj_a, out_a = _injury_adj_for_team(c, g["away_team"])
        est = estimate_matchup(teams[g["home_team"]], teams[g["away_team"]], margin_sd=sd, league_home_win_rate=hwr,
                               rest_home=rt["rest_home_days"], rest_away=rt["rest_away_days"],
                               travel_home_mi=rt["travel_home_mi"], travel_away_mi=rt["travel_away_mi"],
                               injury_adj_home_pts=adj_h, injury_adj_away_pts=adj_a)
        # market prob: matched Kalshi market for THIS game (title/codes matcher) else labelled synthetic mid
        from .matching import match_market as _mm
        _cand_rows = c.execute("""SELECT ticker, title, series_ticker, yes_mid FROM price_ticks
            WHERE yes_mid IS NOT NULL AND (ticker, ts_epoch) IN
              (SELECT ticker, MAX(ts_epoch) FROM price_ticks WHERE yes_mid IS NOT NULL AND ts_epoch>=? GROUP BY ticker)""", (time.time()-7*86400,)).fetchall()
        _match = _mm([dict(r) for r in _cand_rows], lg, g["home_team"], g["away_team"])
        synthetic_market = not (_match and _match.get("p_home") is not None)
        if _match and _match.get("p_home") is not None:
            market_p = float(_match["p_home"])
        else:
            market_p = min(max(est.blend_p_home + random.Random(hash(g["game_id"]) & 9999).gauss(0,0.02), 0.02), 0.98)
        anchored, w_model = market_anchor_blend(est.blend_p_home, market_p, bt.get("ll_blend") or 0.62, bt.get("ll_market") or 0.62)
        side_home = anchored >= 0.5
        model_p = anchored if side_home else 1 - anchored
        mkt_p_side = market_p if side_home else 1 - market_p
        price_cents = max(1, min(99, round(mkt_p_side * 100)))
        fee_pc = fee_per_contract_usd(price_cents)  # taker fee, official 0.07 formula
        ev = ev_per_contract(model_p, price_cents, include_fees=True); edge = model_p - break_even_prob(price_cents, fee_pc)
        units = stake_units(est.disagreement, edge, ev, settings.max_units_per_event)
        tip_epoch = _tip_epoch(g)
        pick = {"league":lg,"event_key":f"{lg}|{g['away_team']}@{g['home_team']}|{g['game_id']}","side":"yes",
                "model_prob":model_p,"market_prob":mkt_p_side,"prob_a":est.p_home_a if side_home else 1-est.p_home_a,
                "prob_b":est.p_home_b if side_home else 1-est.p_home_b,"disagreement":est.disagreement,"ev":ev,
                "stake_units":units,"strategy_id":strat_id,"tip_epoch":tip_epoch,"surface":"bet",
                "backed_team": g["home_team"] if side_home else g["away_team"], "market_ticker": ("" if synthetic_market else (_match or {}).get("ticker","")), "market_match_how": (None if synthetic_market else (_match or {}).get("how")),
                "exp_home_pts":est.exp_home_pts,"exp_away_pts":est.exp_away_pts,"market_p_synthetic":synthetic_market,
                "anchor_weight_model":w_model,"fee_per_contract_usd":round(fee_pc,6),"rest":rt,
                "injury_adj_home_pts":adj_h,"injury_adj_away_pts":adj_a,"injury_out_home":out_h,"injury_out_away":out_a,
                "quarter_winprob_path_home": [round(x, 4) for x in quarter_winprob_path(est.exp_margin, sd)]}
        sealed = seal_pick(c, pick)
        ctx = {"stats_source_ok": True, "schedule_source_ok": espn_ok or str(g["source"]).startswith("synthetic"),
               "data_age_hours": stats_age_h, "edge":edge,"ev_per_unit":ev,
               "disagreement":est.disagreement,"model_oos_logloss":bt.get("ll_blend"),"market_oos_logloss":bt.get("ll_market"),
               "luck_z_home":luck_zscore(teams[g["home_team"]]),"luck_z_away":luck_zscore(teams[g["away_team"]]),"side_is_home":side_home,
               "injury_fresh": injury_age_h <= settings.injury_max_age_hours, "injury_known": inj_row["m"] is not None,
               "liquidity_usable": True, "seconds_to_tip": max(0, int(tip_epoch - time.time())) if tip_epoch else 86400, "min_seconds_to_tip":300,
               "demo_only": True, "duplicate": _is_duplicate(c, sealed["pick_id"]), "open_units":open_units, "max_open_units":settings.max_open_units,
               "sealed": True, "preregistered_ok": prereg.get(strat_id,{}).get("frozen", False)}
        # In synthetic/offline mode freshness of injuries is unknown -> G07 fails honestly (counts toward 75%).
        gates = evaluate_gates(ctx)
        for gr in gates:
            c.execute("INSERT INTO gate_results(pick_id,run_id,ts_epoch,gate_id,passed,detail,value) VALUES(?,?,?,?,?,?,?)",
                      (sealed["pick_id"], run_id, time.time(), gr.gate_id, 1 if gr.passed else 0, gr.detail, gr.value))
        c.commit()
        allow, frac, why = gates_allow_trade(gates, settings.min_gate_pass_fraction)
        entry_reason = (f"model_p={model_p:.3f} market={mkt_p_side:.3f} edge={edge:.3f} ev={ev:.3f} "
                        f"A={pick['prob_a']:.3f} B={pick['prob_b']:.3f} disagreement={est.disagreement:.3f} "
                        f"anchor_w_model={w_model:.2f} gates: {why}")
        rec = {"pick_id": sealed["pick_id"], "event": pick["event_key"], "model_p": model_p, "market_p": mkt_p_side,
               "edge": edge, "ev": ev, "disagreement": est.disagreement, "gates_passed": sum(x.passed for x in gates),
               "gates_allow": allow, "gate_why": why, "units": units, "sealed_hash": sealed["chain_hash"][:16],
               "projection_p_home_a": est.p_home_a, "projection_p_home_b": est.p_home_b, "projection_blend": est.blend_p_home}
        summary["picks"].append(rec)
        if allow and units > 0:
            trade = _execute(c, client, pick, sealed, settings, place_demo, entry_reason)
            if trade: summary["trades"].append(trade); open_units += units
        else:
            rec["reason_no_trade"] = f"Rejected/not placed: {why}. units={units}. This rejection is logged for false-reject analysis."
    # player props 9-of-10 + parlays
    summary["props"] = _props_and_parlays(c, settings, run_id, client, place_demo, bt, prereg=prereg)
    try:
        summary["weather_cycle"] = _weather_cycle(c, settings, run_id, client, place_demo, prereg)
    except Exception as e:
        summary["errors"].append(f"weather cycle: {e}")
    # weather (best effort)
    try:
        from .weather import record_forecasts
        wx = record_forecasts(c, "KXHIGHNY"); summary["weather_nyc"] = {k: wx.get(k) for k in ("ok","city","forecast_high_f")}
        if not wx.get("ok"): log_limitation(c, "weather-nws", f"NWS fetch failed: {(wx.get('meta') or {}).get('error')}", "Actions egress; api.weather.gov requires UA header (set).")
    except Exception as e:
        summary["errors"].append(f"weather: {e}")
    # Self-improvement loop: gate-ablation suggestions from settled outcomes (no-op until n>=10 settled).
    try:
        from .analysis import suggest_improvements
        summary["self_review_suggestions"] = suggest_improvements(c, min_settled=10)
    except Exception as e:
        summary["errors"].append(f"self-review: {e}")
    try:
        summary["closing_lines"] = capture_closing_lines(c)
        summary["exit_review"] = review_exits(c)
    except Exception as e:
        summary["errors"].append(f"closing/exit review: {e}")
    summary["settlement"] = settle_trades(c, client)
    summary["ledger_verify"] = verify_chain(c)
    summary["finished_epoch"] = time.time()
    c.execute("UPDATE runs SET meta=? WHERE run_id=?", (jdump({k:v for k,v in summary.items() if k not in ('picks','trades')}), run_id)); c.commit()
    return summary

def _open_units(c) -> float:
    r = c.execute("SELECT COALESCE(SUM(stake_units),0) u FROM trades WHERE status IN ('paper','filled','resting')").fetchone()
    return float(r["u"] or 0)

def _is_duplicate(c, pick_id: str) -> bool:
    return c.execute("SELECT COUNT(*) n FROM trades WHERE pick_id=? AND status IN ('paper','filled','resting')", (pick_id,)).fetchone()["n"] > 0

def _tip_epoch(g) -> float:
    try:
        if g["date"]:
            dt = datetime.fromisoformat(str(g["date"]).replace("Z","+00:00"))
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp() + 24*3600  # date-only slate: tip next day placeholder, flagged
    except Exception: pass
    return time.time() + 6*3600

def _execute(c, client, pick, sealed, settings: Settings, place_demo, entry_reason: str):
    price_cents = max(1, min(99, round(pick["market_prob"] * 100)))
    stake_dollars = pick["stake_units"] * settings.unit_dollars
    contracts = contracts_for_units(stake_dollars, price_cents)
    if contracts <= 0: return None
    coid = deterministic_client_order_id(pick.get("market_ticker") or pick["event_key"], pick["side"], sealed["payload_sha256"])
    if c.execute("SELECT COUNT(*) n FROM trades WHERE client_order_id=?", (coid,)).fetchone()["n"]:
        return {"trade_id": None, "status": "duplicate-skipped", "client_order_id": coid}
    do_demo = client.configured and settings.allow_demo_trading if place_demo is None else (place_demo and client.configured)
    # Demo orders require a real Kalshi market ticker; synthetic events have none -> paper only.
    ticker = pick.get("market_ticker") or ""
    mode, status, order_id, raw = "paper", "paper", "", "{}"
    if do_demo and ticker:
        data, meta = client.place_order(ticker, pick["side"], contracts, price_cents, coid, order_path=settings.order_path)
        _oid = None
        if data:
            _oid = data.get("order_id") or (((data.get("order") or {}).get("order_id")) if isinstance(data.get("order"), dict) else None)
        if _oid:
            mode, status, order_id = "demo", "filled", str(_oid); raw = jdump(data)
        else:
            log_limitation(c, "kalshi-order", f"Demo order failed ticker={ticker}: {meta.get('error')}", "Verify order_path/payload against current OpenAPI; recorded as PAPER fallback with full error.")
            raw = jdump(meta)
    trade_id = "trade-" + uuid.uuid4().hex[:12]
    c.execute("INSERT INTO trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (trade_id, sealed["pick_id"], time.time(), ticker or pick["event_key"], pick["side"], contracts, price_cents,
               pick["stake_units"], mode, order_id, coid, entry_reason, "", status, raw))
    c.commit()
    return {"trade_id": trade_id, "mode": mode, "status": status, "contracts": contracts, "price_cents": price_cents,
            "stake_units": pick["stake_units"], "client_order_id": coid, "ticker": ticker or pick["event_key"]}


def _seal_prop_pick(c, settings, run_id, client, place_demo, player, line, p_model, cleared, mean_p, sd_p, prereg, bt) -> dict | None:
    """Match -> seal (surface=bet) -> 10 gates -> gated execution. Unmatched: sealed as
    surface=projection with explicit no-trade reason (audit trail), never executed."""
    from .matching import match_prop
    rows = c.execute("""SELECT ticker, title, series_ticker, yes_mid FROM price_ticks
        WHERE yes_mid IS NOT NULL AND (ticker, ts_epoch) IN
          (SELECT ticker, MAX(ts_epoch) FROM price_ticks WHERE yes_mid IS NOT NULL AND ts_epoch>=? GROUP BY ticker)""",
        (time.time()-7*86400,)).fetchall()
    m = match_prop([dict(r) for r in rows], player)
    matched = bool(m)
    market_p = float(m["yes_mid"]) if m else p_model  # projection implied falls back to model (edge 0 by construction)
    fee = fee_per_contract_usd(max(1, min(99, round(market_p*100))))
    ev = ev_per_contract(p_model, max(1, min(99, round(market_p*100))), include_fees=True)
    edge = p_model - break_even_prob(max(1, min(99, round(market_p*100))), fee)
    units = stake_units(0.05, edge, ev, settings.max_units_per_event) if matched else 0.0
    team_row = c.execute("SELECT team FROM player_game_log WHERE player=? ORDER BY game_date DESC LIMIT 1", (player,)).fetchone()
    pick = {"league": "NBA", "event_key": f"PROP|{player}|{line}", "side": "yes",
            "model_prob": p_model, "market_prob": market_p, "prob_a": p_model, "prob_b": p_model,
            "disagreement": 0.05, "ev": ev, "stake_units": units, "strategy_id": "SH-PROP-9OF10",
            "tip_epoch": time.time() + 6*3600, "surface": "bet" if matched else "projection",
            "player": player, "line": line, "team": team_row["team"] if team_row else "",
            "market_ticker": m["ticker"] if m else "", "cleared_last10": cleared,
            "mean_last10": round(float(mean_p), 2), "sd_last10": round(float(sd_p), 2),
            "fee_per_contract_usd": round(fee, 6)}
    sealed = seal_pick(c, pick)
    _sa = c.execute("SELECT MAX(fetched_epoch) m FROM team_stats").fetchone()
    stats_age_h = (time.time() - _sa["m"])/3600 if _sa and _sa["m"] else 999.0
    inj = c.execute("SELECT MAX(fetched_epoch) m FROM injuries").fetchone()
    ctx = {"stats_source_ok": True, "schedule_source_ok": True, "data_age_hours": stats_age_h,
           "edge": edge, "ev_per_unit": ev, "disagreement": 0.05,
           "model_oos_logloss": bt.get("ll_blend") if isinstance(bt, dict) else None,
           "market_oos_logloss": bt.get("ll_market") if isinstance(bt, dict) else None,
           "luck_z_home": 0.0, "luck_z_away": 0.0, "side_is_home": True,
           "injury_fresh": bool(inj and inj["m"] and (time.time()-inj["m"])/3600 <= settings.injury_max_age_hours),
           "injury_known": bool(inj and inj["m"]),
           "liquidity_usable": matched, "seconds_to_tip": 6*3600, "min_seconds_to_tip": 300,
           "demo_only": True, "duplicate": _is_duplicate(c, sealed["pick_id"]),
           "open_units": _open_units(c), "max_open_units": settings.max_open_units,
           "sealed": True, "preregistered_ok": (prereg or {}).get("SH-PROP-9OF10", {}).get("frozen", False)}
    gates = evaluate_gates(ctx)
    for gr in gates:
        c.execute("INSERT INTO gate_results(pick_id,run_id,ts_epoch,gate_id,passed,detail,value) VALUES(?,?,?,?,?,?,?)",
                  (sealed["pick_id"], run_id, time.time(), gr.gate_id, 1 if gr.passed else 0, gr.detail, gr.value))
    c.commit()
    allow, frac, why = gates_allow_trade(gates, settings.min_gate_pass_fraction)
    rec = {"pick_id": sealed["pick_id"], "player": player, "matched": matched,
           "ticker": m["ticker"] if m else "", "gates_passed": sum(g.passed for g in gates), "allow": allow, "why": why}
    if allow and units > 0 and matched:
        exec_pick = dict(pick); exec_pick["market_prob"] = market_p
        tr = _execute(c, client, exec_pick, sealed, settings, place_demo,
                      f"PROP 9of10: cleared {cleared}/10 line={line} model={p_model:.3f} market={market_p:.3f} edge={edge:.3f} ev={ev:.3f} gates {why}")
        rec["trade"] = tr
    elif not matched:
        rec["reason_no_trade"] = "No matched Kalshi prop market in ingested ticks — projection only, sealed for false-reject/audit analysis."
    else:
        rec["reason_no_trade"] = f"Gates rejected: {why}"
    return rec

def _props_and_parlays(c, settings, run_id, client, place_demo, bt, prereg=None) -> dict:
    out = {"candidates": [], "daily_parlay": None, "sealed_prop_picks": []}
    rows = c.execute("SELECT player, team, pts FROM player_game_log ORDER BY player, game_date").fetchall()
    by_player: dict[str, list] = {}
    for r in rows: by_player.setdefault(r["player"], []).append(r["pts"])
    legs = []
    for player, pts_list in by_player.items():
        last10 = pts_list[-10:]
        if len(last10) < 10: continue
        line = round((sum(last10)/len(last10)) * 0.85 * 2) / 2  # offline proxy line = 85% of mean; live mode must use the actual Kalshi line
        cleared = sum(1 for x in last10 if x > line)
        mean_p, sd_p = sum(last10)/len(last10), (sum((x-sum(last10)/len(last10))**2 for x in last10)/len(last10)) ** 0.5 or 5.0
        samples = player_points_mc(mean_p, max(sd_p, 3.0), 32, 4, n=2000, rng=random.Random(abs(hash(player)) % 99999))
        p_over = over_prob(samples, line)
        cand = {"player": player, "line_median_proxy": round(float(line),1), "cleared_last10": cleared,
                "mc_over_prob": round(p_over,3), "mean_last10": round(float(mean_p),1)}
        out["candidates"].append(cand)
        if cleared >= 9:
            legs.append((player, float(line), p_over, cleared))
            # Sealed gated prop pick ONLY when a real Kalshi prop market matches; else projection-only.
            if prereg:
                _rec = _seal_prop_pick(c, settings, run_id, client, place_demo, player, float(line), p_over, cleared, mean_p, sd_p, prereg, bt)
                if _rec: out["sealed_prop_picks"].append(_rec)
    legs.sort(key=lambda x: -x[2])
    if len(legs) >= 2:
        chosen = legs[:4]
        rho = 0.18  # prior; replaced by measured co-hit rho when gamelog pairs available (flagged)
        measured = _measured_rho(c)
        if measured is not None: rho = measured["rho"]
        joint = gaussian_copula_joint([x[2] for x in chosen], rho)
        out["daily_parlay"] = {"legs": [{"player": x[0], "line": x[1], "p_over": round(x[2],3), "cleared_last10": x[3]} for x in chosen],
                               "rho_used": rho, "rho_measured": measured, "fair_prob_copula": round(joint,4),
                               "naive_product_prob": round(naive_product([x[2] for x in chosen]),4),
                               "note": "Priced with Gaussian copula rho; naive product printed alongside per spec. Parlay is a projection unless its own gates pass."}
    return out

def _measured_rho(c) -> dict | None:
    """Co-hit correlation of 'over median' indicators across players on same dates (phi coefficient)."""
    rows = c.execute("SELECT game_date, player, pts FROM player_game_log ORDER BY game_date").fetchall()
    if len(rows) < 100: return None
    from collections import defaultdict
    by_date = defaultdict(dict); medians = {}
    by_player = defaultdict(list)
    for r in rows: by_player[r["player"]].append(r["pts"])
    for p, v in by_player.items(): medians[p] = sorted(v)[len(v)//2]
    for r in rows: by_date[r["game_date"]][r["player"]] = 1 if r["pts"] > medians[r["player"]] else 0
    pairs = []
    for d, pd in by_date.items():
        ks = list(pd)
        for i in range(len(ks)):
            for j in range(i+1, len(ks)):
                pairs.append((pd[ks[i]], pd[ks[j]]))
    if len(pairs) < 50: return None
    pearson = sum((a-0.5)*(b-0.5) for a,b in pairs) / max(len(pairs)*0.25, 1e-9)  # phi approx vs .5 base
    return {"rho": round(max(-0.5, min(0.9, pearson)), 3), "pairs": len(pairs)}


def place_gated_exit(c: sqlite3.Connection, client, trade: dict, exit_ctx: dict, settings: Settings) -> dict:
    """Gated exit execution. Same discipline as entry: 10 gates evaluated on the EXIT thesis
    (edge gone / model flipped), >=75% + hard gates, demo-only, deduped client_order_id.
    Without demo credentials+allow flag (or without a real ticker) this records the gated
    decision as a PAPER exit review and places nothing — it never invents a fill."""
    from .strategy import evaluate_gates, gates_allow_trade
    gates = evaluate_gates(exit_ctx)
    allow, frac, why = gates_allow_trade(gates, settings.min_gate_pass_fraction)
    base = {"trade_id": trade.get("trade_id"), "gates_passed": sum(g.passed for g in gates), "why": why, "allow": allow}
    if not allow:
        return {**base, "status": "exit-rejected-by-gates"}
    ticker = trade.get("ticker") or ""
    coid = deterministic_client_order_id(ticker or str(trade.get("trade_id")), "exit-" + str(trade.get("side")), trade.get("trade_id",""))
    do_demo = getattr(client, "configured", False) and settings.allow_demo_trading and bool(ticker)
    if not do_demo:
        return {**base, "status": "paper-exit-approved-not-sent", "client_order_id": coid,
                "reason": "demo credentials/allow-flag/ticker absent in this environment; gated exit recorded, nothing sent"}
    body = build_v2_exit_body(ticker, str(trade.get("side","yes")), int(trade.get("price_cents") or 50),
                              int(trade.get("contracts") or 0), coid)
    data, meta = client.place_order_body(body, order_path=settings.order_path)
    oid = None
    if data: oid = data.get("order_id") or ((data.get("order") or {}).get("order_id") if isinstance(data.get("order"), dict) else None)
    if oid:
        c.execute("UPDATE trades SET status='exit-placed', exit_reason=? WHERE trade_id=?",
                  (f"GATED EXIT placed demo order {oid}: {why}", trade.get("trade_id"))); c.commit()
        return {**base, "status": "demo-exit-placed", "order_id": str(oid), "client_order_id": coid}
    log_limitation(c, "kalshi-exit", f"Gated exit failed ticker={ticker}: {meta.get('error')}", "Check payload/endpoint against current OpenAPI; exit remains flagged for review.")
    return {**base, "status": "demo-exit-failed-logged", "error": meta.get("error")}
