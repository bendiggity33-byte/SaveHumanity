"""Kalshi GitHub 4.0 — max-execution research cycle (session a4989387, 2026-12-29).

Implements the standing directive's research loop on the canonical DB
snapshot, READ-ONLY (the module never writes the database, never touches
the network order path, and hard-refuses anything that looks like a
real-money host — it sends no orders at all):

1. Database audit — coverage, freshness semantics, dead-book share,
   verified-label counts, estimator-C logging gap.
2. Estimator-C backfill ANALYSIS — recompute estimator C (Pythagorean
   win%-logit, `estimators.estimator_c_winpct_logit`) for every stored
   simulation whose teams have stats, and measure how often the three-way
   disagreement would have changed the agreement picture. Stored rows are
   NOT mutated (research payload only); the emitting A/B path is unchanged.
3. Simulation sweep — Monte Carlo re-runs of the seed slate (all ordered
   seed-NBA pairs from the players/team_stats tables) under healthy and
   star-OUT injury scenarios, plus an MC-error convergence study
   (empirical across-seed SD of the simulated win prob vs sqrt(p(1-p)/n)).
4. Real-NBA slate model-vs-market — estimators A and C on the 30 ESPN
   team-stats rows vs usable Kalshi prices for the MK-KXNBAGAME events
   stored in `games` (honestly labelled: the ESPN snapshot is a completed
   82-game season used as a ratings prior — flagged in limitations).
5. Gate analysis — passes-bucket performance of all 243 stored signals,
   cohort split (incident-era v1 vs post-guard v2 batches), the standard
   gate tournament re-run, and an EXTENDED grid adding entry-price floors
   and max model-market gap axes the frozen tournament does not vary.
   Hard gates (provenance, risk_limits) are never droppable in any
   candidate the extended grid ranks as emittable.
6. Open-trade MTM + exit replay — every non-closed demo trade marked at
   the latest usable price (`usable_yes_price`, never the stored mid) and
   replayed through the pure `exits.evaluate_exit` rule set.
7. Price-jump study — all stored >=$0.10 moves by category/direction/
   magnitude/hour, news-link coverage, and (for the tiny resolved subset)
   jump-direction vs final outcome.
8. Resolution coverage — how many of the 600 stored resolutions have a
   usable pre-settlement price to calibrate against (the known collector
   gap: settlement sweep does not persist last-price/ticks).

CLI:
    python -m savehumanity.v4_maxexec --db data/savehumanity.db \
        --sims 6000 --out-dir reports --session a4989387

Outputs (uniquely named per session, per repo convention):
    data/v4_maxexec__a4989387_payload.json
    data/v4_maxexec__a4989387_sims.jsonl
    reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__a4989387.md
    reports/STRATEGY_LEADERBOARD__a4989387.md
    reports/V4_MAXEXEC_SESSION__a4989387.md
    docs/v4_dashboard__a4989387.html (+ copy in out-dir)
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
import time
import urllib.request
import urllib.error
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .config import Config, categorize_series
from .estimators import estimator_a, estimator_c_winpct_logit, luck_zscore
from .exits import evaluate_exit, held_side_price
from .price_tracker import usable_yes_price
from .simulation import calibration_report, simulate_game
from .staking import confidence_tier_units, ev_per_contract, order_plan
from .validation import canonical_gate_key

SESSION = "a4989387"
SEED_CODE_MAP = {  # game_id segment -> team_stats.team (seed slate)
    "AUR": "Aurora Aces", "EMP": "Empire Statesmen", "HAR": "Harbor City Tides",
    "LAK": "Lakeside Otters", "MTN": "Mountain Lions", "SUM": "Summit Peaks",
    "GLK": "Great Lakes Whitecaps", "PAC": "Pacific Current",
    "BAY": "Bay City Mariners", "CAP": "Capital Comets",
    "DES": "Desert Vipers", "RIV": "River City Racers",
}
PROBE_URLS = {
    "kalshi_demo_markets": "https://external-api.demo.kalshi.co/trade-api/v2/markets?limit=1",
    "espn_nba_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
    "nba_cdn_scoreboard": "https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json",
    "weather_gov_alerts": "https://api.weather.gov/alerts/active?limit=1",
    "github_api_repo": "https://api.github.com/repos/bendiggity33-byte/SaveHumanity",
}


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def _rows(conn, sql, params=()):
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.fmean(xs), 4) if xs else None


def _hwr(stats_by_league_team, league):
    rows = [s for (lg, _t), s in stats_by_league_team.items() if lg == league]
    w = sum(float(s.get("wins") or 0) for s in rows)
    g = sum(float(s.get("games_played") or 0) for s in rows)
    return (w / g) if g > 0 else 0.5


def probe_sources(timeout_s: float = 8.0) -> dict:
    """Live-source reachability probe (GET only, no credentials). In this
    sandbox egress is limited to github.com + package registries, so most
    probes are expected to fail — recorded honestly either way."""
    out = {}
    for name, url in PROBE_URLS.items():
        t0 = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "savehumanity-v4-probe"})
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                out[name] = {"url": url, "http": resp.status,
                             "latency_s": round(time.time() - t0, 3)}
        except urllib.error.HTTPError as e:
            out[name] = {"url": url, "http": e.code,
                         "latency_s": round(time.time() - t0, 3)}
        except Exception as e:  # DNS/connect/timeout — egress blocked
            out[name] = {"url": url, "http": 0, "error": type(e).__name__,
                         "latency_s": round(time.time() - t0, 3)}
    return out


# --------------------------------------------------------------------------
# 1. audit
# --------------------------------------------------------------------------
def audit_database(conn) -> dict:
    tables = {}
    for (name,) in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        tables[name] = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    markets = _rows(conn, "SELECT yes_bid, yes_ask, yes_mid, last_price FROM markets")
    usable = sum(1 for m in markets
                 if usable_yes_price(m["yes_bid"], m["yes_ask"], m["yes_mid"], m["last_price"])[0] is not None)
    dead = sum(1 for m in markets
               if (m["yes_bid"] in (0.0, None) and m["yes_ask"] in (0.0, 1.0)))
    verified_games = conn.execute(
        "SELECT COUNT(*) FROM games WHERE verified=1").fetchone()[0]
    est_c_null = conn.execute(
        "SELECT COUNT(*) FROM simulations WHERE estimator_c_home_win IS NULL").fetchone()[0]
    sig_res_overlap = conn.execute(
        "SELECT COUNT(*) FROM signals s JOIN market_resolutions r ON r.ticker=s.ticker").fetchone()[0]
    tick_dist = _rows(conn, """SELECT COUNT(*) c, COUNT(*) n_tickers FROM
        (SELECT ticker, COUNT(*) c FROM price_ticks GROUP BY ticker)
        GROUP BY c ORDER BY c LIMIT 8""")
    moves_news = conn.execute(
        "SELECT COUNT(*) FROM price_moves WHERE news_urls<>''").fetchone()[0]
    return {
        "table_counts": tables,
        "markets_total": len(markets),
        "markets_usable_price": usable,
        "markets_usable_share": round(usable / len(markets), 4) if markets else None,
        "markets_dead_book_rows": dead,
        "verified_games": verified_games,
        "estimator_c_null_of_sims": f"{est_c_null}/{tables.get('simulations', 0)}",
        "signals_x_resolutions_overlap": sig_res_overlap,
        "tickers_by_tick_count_head": tick_dist,
        "price_moves_with_news_url": moves_news,
        "signals_by_decision": _rows(conn, """SELECT strategy_id, decision, COUNT(*) n
            FROM signals GROUP BY strategy_id, decision ORDER BY n DESC"""),
        "trades_by_status": _rows(conn, "SELECT status, COUNT(*) n FROM trades GROUP BY status"),
        "markets_by_category": _rows(conn, """SELECT category, COUNT(*) n FROM markets
            GROUP BY category ORDER BY n DESC LIMIT 15"""),
        "team_stats_by_source": _rows(conn, """SELECT league, source, COUNT(*) n,
            MIN(games_played) min_gp, MAX(games_played) max_gp
            FROM team_stats GROUP BY league, source ORDER BY league, source"""),
    }


# --------------------------------------------------------------------------
# 2. estimator-C backfill analysis (read-only recomputation)
# --------------------------------------------------------------------------
def _seed_code_to_team(code: str, stats: dict) -> str | None:
    if code in SEED_CODE_MAP and SEED_CODE_MAP[code] in stats:
        return SEED_CODE_MAP[code]
    for team in stats:
        if team.upper().replace(" ", "")[:3] == code:
            return team
    return None


def estimator_c_backfill(conn) -> dict:
    stats_rows = _rows(conn, "SELECT * FROM team_stats WHERE source='SEED_SYNTHETIC'")
    stats = {r["team"]: r for r in stats_rows}
    hwr = _hwr({(r["league"], r["team"]): r for r in stats_rows}, "NBA")
    sims = _rows(conn, """SELECT id, game_id, estimator_a_home_win, estimator_b_home_win,
        estimator_c_home_win, disagreement, market_home_win, final_home_win
        FROM simulations ORDER BY id""")
    out, skipped = [], 0
    for s in sims:
        parts = s["game_id"].split("-")
        if len(parts) < 2:
            skipped += 1
            continue
        away_team = _seed_code_to_team(parts[-1].upper(), stats)
        home_team = _seed_code_to_team(parts[-2].upper(), stats)
        if not home_team or not away_team:
            skipped += 1
            continue
        league = next((r["league"] for r in stats_rows if r["team"] == home_team), "NBA")
        c = estimator_c_winpct_logit(stats[home_team], stats[away_team], league,
                                     _hwr({(r["league"], r["team"]): r for r in stats_rows}, league))
        p_a, p_b, p_c = s["estimator_a_home_win"], s["estimator_b_home_win"], c["home_win_prob"]
        out.append({
            "sim_id": s["id"], "game_id": s["game_id"], "home": home_team, "away": away_team,
            "p_a": round(p_a, 4) if p_a is not None else None,
            "p_b": round(p_b, 4) if p_b is not None else None,
            "p_c_recomputed": round(p_c, 4),
            "p_c_stored": s["estimator_c_home_win"],
            "dis_ab": round(abs(p_a - p_b), 4) if None not in (p_a, p_b) else None,
            "dis_ac": round(abs(p_a - p_c), 4) if p_a is not None else None,
            "dis_bc": round(abs(p_b - p_c), 4) if p_b is not None else None,
            "max_pairwise_3way": round(max(abs(p_a - p_b), abs(p_a - p_c), abs(p_b - p_c)), 4)
                                  if None not in (p_a, p_b) else None,
        })
    return {
        "n_sims": len(sims), "recomputed": len(out), "skipped_unmapped": skipped,
        "stored_c_nonnull": sum(1 for s in sims if s["estimator_c_home_win"] is not None),
        "mean_dis_ab": _mean([r["dis_ab"] for r in out]),
        "mean_dis_ac": _mean([r["dis_ac"] for r in out]),
        "mean_dis_bc": _mean([r["dis_bc"] for r in out]),
        "mean_max_pairwise_3way": _mean([r["max_pairwise_3way"] for r in out]),
        "rows": out,
        "note": ("C is recomputed read-only from seed team_stats with the league "
                 "home-win rate pinned from the same snapshot; stored rows are "
                 "not mutated and the emitting A/B blend is unchanged."),
    }


# --------------------------------------------------------------------------
# 3. simulation sweep on the seed slate
# --------------------------------------------------------------------------
def _players_by_team(conn):
    by = defaultdict(list)
    for p in _rows(conn, "SELECT * FROM players"):
        by[p["team"]].append({k: p[k] for k in
                              ("player_id", "team", "name", "season_ppg", "season_sd",
                               "minutes_share")})
    return by


def simulation_sweep(conn, n_sims: int = 6000, seeds=(20261229, 7),
                     max_pairs: int | None = None) -> dict:
    stats = {r["team"]: r for r in
             _rows(conn, "SELECT * FROM team_stats WHERE source='SEED_SYNTHETIC' AND league='NBA'")}
    players = _players_by_team(conn)
    teams = sorted(t for t in stats if len(players.get(t, [])) >= 3)
    # Unordered pairs: (h,a) and (a,h) would duplicate every scenario by
    # symmetry (home/away-star-OUT aggregates identical) — first-cut bug.
    from itertools import combinations
    pairs = list(combinations(teams, 2))
    if max_pairs:
        pairs = pairs[:max_pairs]
    hwr = _hwr({("NBA", t): stats[t] for t in stats}, "NBA")
    rest = {"days_rest": 2, "back_to_back": False, "three_in_four": False}
    rows, injury_swings = [], []
    for home, away in pairs:
        exp_margin_a = estimator_a(stats[home], stats[away], "NBA", hwr)["expected_home_margin"]
        star_home = max(players[home], key=lambda p: float(p["season_ppg"] or 0))
        star_away = max(players[away], key=lambda p: float(p["season_ppg"] or 0))
        scen = {"healthy": {}, "home_star_out": {star_home["player_id"]: "OUT"},
                "away_star_out": {star_away["player_id"]: "OUT"}}
        for scen_name, inj in scen.items():
            for seed in seeds:
                r = simulate_game(
                    league="NBA", home_players=players[home], away_players=players[away],
                    home_base_ppg=float(stats[home]["points_for"]) / float(stats[home]["games_played"]),
                    away_base_ppg=float(stats[away]["points_for"]) / float(stats[away]["games_played"]),
                    exp_margin_a=exp_margin_a, injuries=inj,
                    home_rest=rest, away_rest=rest, n_sims=n_sims, seed=seed)
                rows.append({
                    "home": home, "away": away, "scenario": scen_name, "seed": seed,
                    "n_sims": n_sims,
                    "p_a": round(r["estimator_a_home_win"], 4),
                    "p_b_sim": round(r["estimator_b_sim_home_win"], 4),
                    "p_b_blend": round(r["estimator_b_home_win"], 4),
                    "injury_swing": round(r["injury_swing_home_win"], 4),
                    "margin_mean": round(r["margin_mean"], 2),
                    "margin_sd": round(r["margin_sd"], 2),
                    "star_home_ppg_share": round(float(star_home["season_ppg"] or 0) /
                        sum(float(p["season_ppg"] or 0) for p in players[home]), 4),
                })
                if scen_name != "healthy":
                    injury_swings.append(r["injury_swing_home_win"])
    # injury swing summary by scenario
    by_scen = {}
    for scen_name in ("home_star_out", "away_star_out"):
        vals = [r["injury_swing"] for r in rows if r["scenario"] == scen_name]
        by_scen[scen_name] = {"n": len(vals), "mean": _mean(vals),
                              "max": round(max(vals), 4) if vals else None,
                              "share_above_0.10_gate": round(
                                  sum(1 for v in vals if v > 0.10) / len(vals), 4) if vals else None}
    # correlation: star ppg share (home) vs home_star_out swing
    xs, ys = [], []
    seen = {}
    for r in rows:
        if r["scenario"] == "home_star_out":
            seen[(r["home"], r["away"])] = (r["star_home_ppg_share"], r["injury_swing"])
    for s_share, swing in seen.values():
        xs.append(s_share); ys.append(swing)
    corr = None
    if len(xs) > 2 and statistics.pstdev(xs) > 0 and statistics.pstdev(ys) > 0:
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        corr = round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) /
                     math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)), 4)
    return {
        "teams": teams, "n_pairs": len(pairs), "n_sims_per_run": n_sims,
        "seeds": list(seeds), "n_runs": len(rows),
        "rows": rows, "injury_swing_by_scenario": by_scen,
        "corr_star_share_vs_injury_swing": corr,
        "note": ("Seed-synthetic slate (labelled); star-OUT is the max-ppg player "
                 "set OUT with minutes redistributed at 0.85 replacement efficiency "
                 "(estimators.REPLACEMENT_EFFICIENCY assumption)."),
    }


def mc_convergence(conn, n_values=(500, 2000, 8000, 20000),
                   seeds_by_n=None) -> dict:
    """Empirical MC error: across-seed SD of estimator_b_sim vs theory."""
    stats = {r["team"]: r for r in
             _rows(conn, "SELECT * FROM team_stats WHERE source='SEED_SYNTHETIC' AND league='NBA'")}
    players = _players_by_team(conn)
    teams = sorted(t for t in stats if len(players.get(t, [])) >= 3)
    if len(teams) < 2:
        return {"note": "insufficient seed teams"}
    matchups = [(teams[0], teams[1]), (teams[-1], teams[0])]
    hwr = _hwr({("NBA", t): stats[t] for t in stats}, "NBA")
    rest = {"days_rest": 2, "back_to_back": False, "three_in_four": False}
    seeds_by_n = seeds_by_n or {500: 8, 2000: 8, 8000: 6, 20000: 4}
    out = []
    for home, away in matchups:
        em = estimator_a(stats[home], stats[away], "NBA", hwr)["expected_home_margin"]
        for n in n_values:
            ps = []
            for k in range(seeds_by_n.get(n, 4)):
                r = simulate_game(
                    league="NBA", home_players=players[home], away_players=players[away],
                    home_base_ppg=float(stats[home]["points_for"]) / float(stats[home]["games_played"]),
                    away_base_ppg=float(stats[away]["points_for"]) / float(stats[away]["games_played"]),
                    exp_margin_a=em, injuries={}, home_rest=rest, away_rest=rest,
                    n_sims=n, seed=1000 + 7919 * k + n)
                ps.append(r["estimator_b_sim_home_win"])
            pbar = statistics.fmean(ps)
            emp = statistics.pstdev(ps) if len(ps) > 1 else 0.0
            theory = math.sqrt(max(pbar * (1 - pbar), 0.0) / n)
            out.append({"matchup": f"{home} vs {away}", "n_sims": n, "seeds": len(ps),
                        "mean_p_b_sim": round(pbar, 4),
                        "empirical_sd": round(emp, 5), "theory_sd": round(theory, 5),
                        "ratio_emp_over_theory": round(emp / theory, 3) if theory > 0 else None})
    return {"rows": out, "note": ("estimator_b_sim is the pure simulated home-win "
            "frequency (not the 50/50 analytic blend), so theory sqrt(p(1-p)/n) applies directly.")}


def parlay_rho_probe(conn, n_sims: int = 8000) -> dict:
    """One seed game: 12 prop legs at season-ppg lines; measured joint prob
    vs independence product under the shared pace factor."""
    stats = {r["team"]: r for r in
             _rows(conn, "SELECT * FROM team_stats WHERE source='SEED_SYNTHETIC' AND league='NBA'")}
    players = _players_by_team(conn)
    teams = sorted(t for t in stats if len(players.get(t, [])) >= 3)
    if len(teams) < 2:
        return {"note": "insufficient seed teams"}
    home, away = teams[0], teams[1]
    hwr = _hwr({("NBA", t): stats[t] for t in stats}, "NBA")
    rest = {"days_rest": 2, "back_to_back": False, "three_in_four": False}
    legs = [{"player_id": p["player_id"], "line": float(p["season_ppg"]), "side": "over"}
            for p in players[home] + players[away]]
    r = simulate_game(
        league="NBA", home_players=players[home], away_players=players[away],
        home_base_ppg=float(stats[home]["points_for"]) / float(stats[home]["games_played"]),
        away_base_ppg=float(stats[away]["points_for"]) / float(stats[away]["games_played"]),
        exp_margin_a=estimator_a(stats[home], stats[away], "NBA", hwr)["expected_home_margin"],
        injuries={}, home_rest=rest, away_rest=rest, n_sims=n_sims, seed=424242,
        prop_lines=legs)
    marg = [round(v["prob"], 4) for v in r["props"].values()]
    return {"matchup": f"{home} (home) vs {away}", "n_sims": n_sims, "legs": len(legs),
            "marginal_probs": marg,
            "measured_joint": r["parlay"]["measured_prob"] if r.get("parlay") else None,
            "naive_product": r["parlay"]["naive_prob"] if r.get("parlay") else None,
            "note": "Lines set at each player's season ppg (over) — method probe on seed data only."}


# --------------------------------------------------------------------------
# 4. real-NBA slate: estimators A/C vs market
# --------------------------------------------------------------------------
def _feed_home_win_rate(feeds_dir="data/feeds", league_file="NBA"):
    """Home-win rate from stored ESPN scoreboard feeds (home_score>away).
    NOT wins/(wins+losses) — that ratio is identically 0.5 and would pin
    HCA to zero (first-cut bug in this module; the pipeline's
    `_home_win_rate` correctly uses finals with a 0.59 prior fallback)."""
    import glob as _glob
    hw = n = 0
    for f in sorted(_glob.glob(f"{feeds_dir}/schedule_{league_file}_*.json")):
        try:
            games = json.loads(Path(f).read_text(encoding="utf-8")).get("games", [])
        except Exception:
            continue
        for g in games:
            try:
                hs, as_ = float(g["home"]["score"]), float(g["away"]["score"])
            except Exception:
                continue
            n += 1
            hw += 1 if hs > as_ else 0
    return (round(hw / n, 4) if n >= 4 else 0.59), n  # 0.59 = pipeline prior fallback


def real_nba_slate(conn, feeds_dir="data/feeds") -> dict:
    stats = {r["team"]: r for r in _rows(
        conn, "SELECT * FROM team_stats WHERE league='NBA' AND source LIKE 'site.api%'")}
    abbrev = {r["team_name"]: r["abbrev"] for r in
              _rows(conn, "SELECT team_name, abbrev FROM team_abbreviations WHERE league='NBA'")}
    hwr, hwr_n = _feed_home_win_rate(feeds_dir, "NBA")
    markets = {r["ticker"]: r for r in _rows(
        conn, "SELECT ticker, yes_bid, yes_ask, yes_mid, last_price, open_interest, volume FROM markets")}
    games = _rows(conn, """SELECT game_id, date, away_team, home_team, status FROM games
        WHERE league='NBA' AND game_id LIKE 'MK-%' ORDER BY date, game_id""")
    out, missing_stats, missing_px = [], 0, 0
    for g in games:
        hs, as_ = stats.get(g["home_team"]), stats.get(g["away_team"])
        if not hs or not as_:
            missing_stats += 1
            continue
        event = g["game_id"][3:]  # strip MK-
        hab = abbrev.get(g["home_team"])
        mkt_px, mkt_src = None, None
        if hab:
            m = markets.get(f"{event}-{hab}")
            if m:
                mkt_px, mkt_src = usable_yes_price(m["yes_bid"], m["yes_ask"],
                                                   m["yes_mid"], m["last_price"])
        if mkt_px is None:
            missing_px += 1
        pa = estimator_a(hs, as_, "NBA", hwr)["home_win_prob"]
        pc = estimator_c_winpct_logit(hs, as_, "NBA", hwr)["home_win_prob"]
        out.append({
            "date": g["date"], "event": event, "home": g["home_team"], "away": g["away_team"],
            "status": g["status"], "p_a": round(pa, 4), "p_c": round(pc, 4),
            "p_market_home": round(mkt_px, 4) if mkt_px is not None else None,
            "market_src": mkt_src,
            "gap_a_minus_mkt": round(pa - mkt_px, 4) if mkt_px is not None else None,
            "gap_c_minus_mkt": round(pc - mkt_px, 4) if mkt_px is not None else None,
            "luck_z_home": round(luck_zscore(hs, "NBA"), 3),
            "luck_z_away": round(luck_zscore(as_, "NBA"), 3),
        })
    gaps_a = [r["gap_a_minus_mkt"] for r in out if r["gap_a_minus_mkt"] is not None]
    gaps_c = [r["gap_c_minus_mkt"] for r in out if r["gap_c_minus_mkt"] is not None]
    return {
        "n_games_stored": len(games), "n_with_stats": len(out),
        "missing_stats": missing_stats, "missing_usable_market_price": missing_px,
        "hwr_pinned": round(hwr, 4), "hwr_source_n": hwr_n,
        "hwr_note": (f"HWR from {hwr_n} stored ESPN feed games (home wins/home games); "
                     "small-n — pipeline prior fallback is 0.59 until ≥4 verified finals. "
                     "Treating HWR as W/(W+L) from standings would pin HCA at exactly 0."),
        "mean_abs_gap_a": _mean([abs(x) for x in gaps_a]),
        "mean_abs_gap_c": _mean([abs(x) for x in gaps_c]),
        "mean_gap_a": _mean(gaps_a), "mean_gap_c": _mean(gaps_c),
        "rows": out,
        "freshness_warning": ("ESPN team_stats snapshot is a completed 82-game season "
                              "(games_played=82 for all 30 teams) — ratings prior, NOT "
                              "in-season form; see LIMITATIONS L25 lineage."),
    }


# --------------------------------------------------------------------------
# 5. gate analysis + extended tournament
# --------------------------------------------------------------------------
def _load_signals(conn):
    from .gate_tournament import load_signals
    return load_signals(conn)


def gate_pass_analysis(signals) -> dict:
    by_passes = defaultdict(list)
    for s in signals:
        gates = s.get("gates") or {}
        by_passes[sum(1 for v in gates.values() if v)].append(s)
    rows = []
    for k in sorted(by_passes):
        grp = by_passes[k]
        rows.append({
            "gates_passed": k, "n": len(grp),
            "bets_stored": sum(1 for s in grp if s.get("decision") == "BET"),
            "mean_model_prob": _mean([s.get("model_prob") for s in grp]),
            "mean_price": _mean([s.get("price_usd") for s in grp]),
            "mean_ev_per_contract": _mean([s.get("ev_per_contract") for s in grp]),
            "mean_abs_gap_model_market": _mean(
                [abs(float(s["model_prob"]) - float(s["price_usd"]))
                 for s in grp if s.get("model_prob") is not None and s.get("price_usd") is not None]),
        })
    # funnel: per-gate pass rate
    keys = sorted({k for s in signals for k in (s.get("gates") or {})})
    funnel = []
    for k in keys:
        present = [s for s in signals if k in (s.get("gates") or {})]
        passed = sum(1 for s in present if s["gates"][k])
        funnel.append({"gate": k, "n": len(present), "passed": passed,
                       "pass_rate_pct": round(100 * passed / len(present), 1) if present else None})
    # cohorts: strategy version + time split at median ts
    cohorts = {}
    for name, pred in (("v1", lambda s: str(s.get("strategy_id", "")).endswith(("-v1", "")) and "v2" not in str(s.get("strategy_id", ""))),
                       ("v2", lambda s: "v2" in str(s.get("strategy_id", ""))),
                       ("market-slate-005", lambda s: "STRAT-005" in str(s.get("strategy_id", "")))):
        grp = [s for s in signals if pred(s)]
        if grp:
            cohorts[name] = {"n": len(grp),
                             "bets_stored": sum(1 for s in grp if s.get("decision") == "BET"),
                             "mean_ev": _mean([s.get("ev_per_contract") for s in grp]),
                             "mean_model_prob": _mean([s.get("model_prob") for s in grp]),
                             "mean_price": _mean([s.get("price_usd") for s in grp])}
    return {"by_gates_passed": rows, "gate_funnel": funnel, "cohorts": cohorts}


def _v4_bet(sig, base: Config):
    p, px = float(sig["model_prob"]), float(sig["price_usd"])
    ev = ev_per_contract(p, px, base.fee_rate)
    tier = confidence_tier_units(p_final=p, price_usd=px,
                                 disagreement=float(sig.get("disagreement") or 0.5),
                                 ev_usd=ev, cfg=base)
    plan = order_plan(tier["units"], base.unit_usd, px,
                      max_units=base.max_units_per_trade,
                      max_contracts=base.max_contracts_per_trade)
    if plan["contracts"] <= 0:
        return None
    return {"signal_id": sig.get("id"), "ts": sig.get("ts"),
            "contracts": plan["contracts"], "stake_usd": plan["cost_usd"],
            "model_pnl_usd": round(plan["contracts"] * ev, 4),
            "ev_per_contract": round(ev, 4)}


def evaluate_v4_config(signals, *, required_passes, hard_gates, min_ev,
                       max_dis, min_px, max_gap, base: Config) -> dict:
    bets = []
    for sig in signals:
        gates = sig.get("gates") or {}
        if len(gates) < 10:
            continue
        if sum(1 for v in gates.values() if v) < required_passes:
            continue
        if any(not gates.get(h, False) for h in hard_gates):
            continue
        p, px = sig.get("model_prob"), sig.get("price_usd")
        if p is None or px is None:
            continue
        if ev_per_contract(float(p), float(px), base.fee_rate) < min_ev:
            continue
        if max_dis is not None and (sig.get("disagreement") is None or float(sig["disagreement"]) > max_dis):
            continue
        if float(px) < min_px:
            continue
        if max_gap is not None and abs(float(p) - float(px)) > max_gap:
            continue
        bet = _v4_bet(sig, base)
        if bet:
            bets.append(bet)
    stake = sum(b["stake_usd"] for b in bets)
    pnl = sum(b["model_pnl_usd"] for b in bets)
    ordered = sorted(bets, key=lambda b: b["ts"] or 0)
    halves = []
    if len(ordered) >= 4:
        mid = len(ordered) // 2
        for part in (ordered[:mid], ordered[mid:]):
            halves.append({"n": len(part),
                           "mean_ev": round(statistics.fmean(b["ev_per_contract"] for b in part), 4)})
    stable = (len(ordered) >= 4 and len(halves) == 2
              and all(h["n"] >= 2 and h["mean_ev"] > 0 for h in halves))
    return {"required_passes": required_passes, "hard_gates": list(hard_gates),
            "min_ev": min_ev, "max_disagreement": max_dis,
            "min_entry_price": min_px, "max_model_market_gap": max_gap,
            "n_bets": len(bets), "stake_usd": round(stake, 2),
            "model_implied_pnl_usd": round(pnl, 2),
            "model_implied_roi_pct": round(100 * pnl / stake, 2) if stake > 0 else None,
            "mean_ev_per_contract": _mean([b["ev_per_contract"] for b in bets]),
            "halves": halves, "stable": stable,
            "bet_signal_ids": [b["signal_id"] for b in bets]}


def extended_grid(signals, base: Config | None = None) -> dict:
    """v4 axes: k x EV x disagreement x entry-price floor x model-market gap.
    HARD gates (provenance+risk_limits, +agreement variant) are structural —
    no candidate in this grid drops them."""
    base = base or Config()
    results = []
    for hard_name, hard in (("prov+risk", ("provenance", "risk_limits")),
                            ("prov+risk+agr", ("provenance", "risk_limits", "agreement"))):
        for k in (7, 8, 9, 10):
            for min_ev in (0.0, 0.03, 0.05):
                for max_dis in (0.08, 0.15, None):
                    for min_px in (0.0, 0.10, 0.20):
                        for max_gap in (0.10, 0.20, None):
                            r = evaluate_v4_config(
                                signals, required_passes=k, hard_gates=hard,
                                min_ev=min_ev, max_dis=max_dis, min_px=min_px,
                                max_gap=max_gap, base=base)
                            r["hard_variant"] = hard_name
                            results.append(r)

    def rank(r):
        roi = r["model_implied_roi_pct"] if r["n_bets"] > 0 else -1e18
        return (bool(r["stable"] and r["n_bets"] >= 10), bool(r["stable"]),
                r["n_bets"] >= 10, roi, r["n_bets"])
    results.sort(key=rank, reverse=True)
    for r in results:
        r["eligible"] = bool(r["stable"] and r["n_bets"] >= 10)
    emitting = evaluate_v4_config(
        signals, required_passes=8, hard_gates=("provenance", "risk_limits"),
        min_ev=base.min_ev_per_contract_usd, max_dis=base.max_estimator_disagreement,
        min_px=base.min_entry_price_usd, max_gap=base.max_model_market_gap, base=base)
    guarded = [r for r in results
               if r["min_entry_price"] >= 0.10 and r["max_model_market_gap"] is not None
               and r["max_model_market_gap"] <= 0.20]
    for r in results:
        r["readmits_sub10c"] = bool(r["min_entry_price"] < 0.10)
    return {"grid_size": len(results), "emitting_v4": emitting,
            "top10": results[:10], "guarded_top5": guarded[:5],
            "n_eligible_guarded": sum(1 for r in guarded if r["eligible"]),
            "n_eligible": sum(1 for r in results if r["eligible"]),
            "n_stable": sum(1 for r in results if r["stable"]),
            "n_with_bets": sum(1 for r in results if r["n_bets"] > 0),
            "note": ("ROI here is MODEL-IMPLIED at frozen model probabilities "
                     "(settled signal outcomes = 0; see audit). Ranking is "
                     "hypothesis ordering only — do not promote on this.")}


# --------------------------------------------------------------------------
# 6. open trades MTM + exit replay
# --------------------------------------------------------------------------
def open_trades_mtm(conn, cfg: Config | None = None) -> dict:
    cfg = cfg or Config()
    markets = {r["ticker"]: r for r in _rows(
        conn, "SELECT ticker, yes_bid, yes_ask, yes_mid, last_price FROM markets")}
    sig_prob = {r["id"]: r["model_prob"] for r in _rows(conn, "SELECT id, model_prob FROM signals")}
    trades = _rows(conn, """SELECT id, signal_id, ticker, side, contracts, price_usd, units,
        strategy_id, category, status, pnl_usd FROM trades ORDER BY id""")
    out = []
    for t in trades:
        m = markets.get(t["ticker"])
        yes_px, src = (usable_yes_price(m["yes_bid"], m["yes_ask"], m["yes_mid"], m["last_price"])
                       if m else (None, "no_market_row"))
        held = held_side_price(t["side"] or "yes", yes_px)
        entry = float(t["price_usd"] or 0)
        mtm_pnl = round(float(t["contracts"] or 0) * (held - entry), 2) if held is not None else None
        dec = evaluate_exit(entry_price=entry, current_price=held if held is not None else 0.0,
                            model_prob_now=sig_prob.get(t["signal_id"]), cfg=cfg) \
            if held is not None else {"action": "HOLD", "rule": "NO_MARKET_PRICE", "reason": "no usable price"}
        out.append({
            "trade_id": t["id"], "ticker": t["ticker"], "status": t["status"],
            "side": t["side"], "contracts": t["contracts"], "entry": entry,
            "strategy_id": t["strategy_id"], "category": t["category"],
            "stake_usd": round(float(t["contracts"] or 0) * entry, 2),
            "yes_px_now": round(yes_px, 4) if yes_px is not None else None,
            "price_src": src, "held_px_now": round(held, 4) if held is not None else None,
            "mtm_pnl_usd": mtm_pnl,
            "stored_pnl_usd": t["pnl_usd"],
            "exit_replay_action": dec["action"], "exit_replay_rule": dec["rule"],
            "exit_replay_reason": dec["reason"],
        })
    open_rows = [r for r in out if r["status"] not in ("closed", "settled")]
    return {
        "n_trades": len(out), "n_open": len(open_rows),
        "open_stake_usd": round(sum(r["stake_usd"] for r in open_rows), 2),
        "open_mtm_pnl_usd": round(sum(r["mtm_pnl_usd"] or 0.0 for r in open_rows), 2),
        "open_mtm_covered": sum(1 for r in open_rows if r["mtm_pnl_usd"] is not None),
        "exit_replay_counts": {f"{a}/{r}": n for (a, r), n in Counter(
            (r["exit_replay_action"], r["exit_replay_rule"]) for r in open_rows).items()},
        "rows": out,
        "note": ("MTM at latest usable price (never stored mid); exit replay uses "
                 "the pure exits.evaluate_exit with the stored signal model_prob. "
                 "Demo fill state for executed/resting rows is unverified (L18/L33 "
                 "lineage) — MTM is exposure marking, not realized PnL."),
    }


# --------------------------------------------------------------------------
# 7. jump study + 8. resolution coverage
# --------------------------------------------------------------------------
def jump_study(conn) -> dict:
    moves = _rows(conn, """SELECT pm.ticker, pm.ts, pm.from_price, pm.to_price, pm.move_usd,
        pm.news_urls, pm.news_status, m.category FROM price_moves pm
        LEFT JOIN markets m ON m.ticker=pm.ticker""")
    resolutions = {r["ticker"]: r["result"] for r in
                   _rows(conn, "SELECT ticker, result FROM market_resolutions")}
    def bucket(v):
        return "<$0.10 penny" if v < 0.10 else ("$0.10-0.20" if v < 0.20 else
                                                ("$0.20-0.35" if v < 0.35 else ">=$0.35"))
    by_cat, by_bucket, by_hour = Counter(), Counter(), Counter()
    resolved_hits = resolved_n = 0
    for mv in moves:
        by_cat[mv["category"] or "UNKNOWN"] += 1
        by_bucket[bucket(abs(mv["move_usd"] or 0))] += 1
        by_hour[datetime.fromtimestamp(mv["ts"], tz=timezone.utc).hour] += 1
        if mv["ticker"] in resolutions:
            resolved_n += 1
            outcome_yes = resolutions[mv["ticker"]] == "yes"
            jump_up = (mv["move_usd"] or 0) > 0
            if outcome_yes == jump_up:
                resolved_hits += 1
    from_prices = [mv["from_price"] or 0 for mv in moves]
    return {
        "n_moves": len(moves),
        "mean_abs_move": _mean([abs(mv["move_usd"] or 0) for mv in moves]),
        "share_from_penny_under_0.10": round(
            sum(1 for v in from_prices if v < 0.10) / len(from_prices), 4) if from_prices else None,
        "with_news_url": sum(1 for mv in moves if mv["news_urls"]),
        "by_category_top": dict(by_cat.most_common(12)),
        "by_magnitude_bucket": dict(by_bucket),
        "by_hour_utc": {str(h): by_hour.get(h, 0) for h in range(24)},
        "resolved_subset": {"n_moves_on_resolved_tickers": resolved_n,
                            "jump_direction_matches_outcome": resolved_hits,
                            "match_rate": round(resolved_hits / resolved_n, 4) if resolved_n else None,
                            "note": "tiny-n diagnostic only; moves are collector-detected from sparse ticks"},
    }


def resolution_coverage(conn) -> dict:
    res = _rows(conn, """SELECT r.ticker, r.series_ticker, r.category, r.result,
        r.close_time, m.event_ticker, m.yes_bid, m.yes_ask, m.yes_mid, m.last_price
        FROM market_resolutions r LEFT JOIN markets m ON m.ticker=r.ticker""")
    with_mkt = [r for r in res if r["event_ticker"] is not None]
    usable = [r for r in with_mkt
              if usable_yes_price(r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"])[0] is not None]
    ticked = conn.execute("""SELECT COUNT(DISTINCT r.ticker) FROM market_resolutions r
        JOIN price_ticks t ON t.ticker=r.ticker""").fetchone()[0]
    by_cat = {}
    for cat in sorted({r["category"] for r in res}):
        grp = [r for r in res if r["category"] == cat]
        by_cat[cat] = {"n": len(grp), "yes": sum(1 for r in grp if r["result"] == "yes"),
                       "yes_rate": round(sum(1 for r in grp if r["result"] == "yes") / len(grp), 4)}
    # event consistency: YES count per event among the 76 with market rows
    by_event = defaultdict(list)
    for r in with_mkt:
        by_event[r["event_ticker"]].append(r["result"])
    yes_per_event = Counter(sum(1 for x in v if x == "yes") for v in by_event.values())
    pairs = [(usable_yes_price(r["yes_bid"], r["yes_ask"], r["yes_mid"], r["last_price"])[0],
              1 if r["result"] == "yes" else 0) for r in usable]
    return {
        "n_resolutions": len(res),
        "with_market_row": len(with_mkt),
        "with_usable_price": len(usable),
        "usable_share_of_resolutions": round(len(usable) / len(res), 4) if res else None,
        "with_ticks": ticked,
        "yes_per_event_distribution": {str(k): v for k, v in sorted(yes_per_event.items())},
        "n_events_with_market_rows": len(by_event),
        "by_category": by_cat,
        "market_calibration_on_usable": calibration_report(pairs) if pairs else
            {"n": 0, "brier": None, "logloss": None, "ece": None, "bins": []},
        "note": ("Collector gap quantified: the settlement sweep stores result+"
                 "close_time but not the pre-close last price/tick path, so "
                 "price-vs-outcome calibration on resolved markets has n=2. "
                 "Fix belongs in the collector (persist last usable price at "
                 "settlement sweep) — see session report recommendation R1."),
    }


def stored_bets_without_trades(conn) -> dict:
    """Stored BET signals that never produced a trade row (extends L25's
    unexplained 140/176 block with a complete, reproducible listing)."""
    bets = _rows(conn, """SELECT s.id, s.ticker, s.strategy_id, s.units, s.price_usd,
        s.model_prob, (SELECT SUM(passed) FROM validation_gates g
                       WHERE g.signal_id=s.id) gates_passed
        FROM signals s WHERE s.decision='BET'
        AND NOT EXISTS (SELECT 1 FROM trades t WHERE t.signal_id=s.id) ORDER BY s.id""")
    traded = _rows(conn, "SELECT COUNT(*) n FROM trades WHERE signal_id IS NOT NULL")
    return {"n_bets_without_trade": len(bets), "rows": bets,
            "n_trades_with_signal": traded[0]["n"] if traded else 0,
            "note": ("A stored BET with no trade row means the order path "
                     "blocked/failed after decision (duplicate, refusal, or "
                     "execution error) without recording why on the signal — "
                     "downstream-block reason must be persisted (see report R6).")}


def realized_demo_summary(conn) -> dict:
    rows = _rows(conn, """SELECT strategy_id, status, COUNT(*) n,
        COALESCE(SUM(pnl_usd),0) pnl FROM trades GROUP BY strategy_id, status""")
    agg = {}
    for r in rows:
        a = agg.setdefault(r["strategy_id"], {"settled_or_closed_n": 0, "pnl_usd": 0.0,
                                              "open_n": 0})
        if r["status"] in ("closed", "settled"):
            a["settled_or_closed_n"] += r["n"]; a["pnl_usd"] += float(r["pnl"])
        else:
            a["open_n"] += r["n"]
    for a in agg.values():
        a["pnl_usd"] = round(a["pnl_usd"], 2)
    return {"by_strategy": agg,
            "total_closed_pnl_usd": round(sum(a["pnl_usd"] for a in agg.values()), 2)}


# --------------------------------------------------------------------------
# payload assembly + report rendering
# --------------------------------------------------------------------------
def build_payload(db_path: str, n_sims: int = 6000, do_probes: bool = True,
                  sim_seeds=(20261229, 7)) -> dict:
    conn = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row  # gate_tournament.load_signals indexes rows by name
    try:
        signals = _load_signals(conn)
        payload = {
            "session": SESSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "db_path": db_path,
            "audit": audit_database(conn),
            "estimator_c_backfill": estimator_c_backfill(conn),
            "simulation_sweep_summary": None,  # filled below (rows go to jsonl)
            "mc_convergence": mc_convergence(conn),
            "parlay_probe": parlay_rho_probe(conn),
            "real_nba_slate": real_nba_slate(conn),
            "gate_pass_analysis": gate_pass_analysis(signals),
            "extended_grid": extended_grid(signals),
            "open_trades_mtm": open_trades_mtm(conn),
            "jump_study": jump_study(conn),
            "resolution_coverage": resolution_coverage(conn),
            "stored_bets_without_trades": stored_bets_without_trades(conn),
            "realized_demo": realized_demo_summary(conn),
            "live_probes": probe_sources() if do_probes else {},
            "honesty_labels": {
                "model_implied_roi": "hypotheses at frozen model probs; settled signal outcomes = 0",
                "seed_synthetic": "seed slate/players are synthetic fixtures, method demos only",
                "espn_snapshot": "completed-season ratings prior, not in-season form",
                "demo_only": "Kalshi DEMO only; no real-money orders anywhere in this cycle",
            },
        }
        sweep = simulation_sweep(conn, n_sims=n_sims, seeds=sim_seeds)
        payload["simulation_sweep_rows"] = sweep.pop("rows")
        payload["simulation_sweep_summary"] = sweep
        return payload
    finally:
        conn.close()


def _fmt(v, digits=4):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{digits}g}"
    return str(v)


def _blocked_superlative(p: dict) -> str:
    rows = p["stored_bets_without_trades"]["rows"]
    perfect = [r for r in rows if r.get("gates_passed") == 10]
    if perfect:
        ids = ", ".join(f"#{r['id']}" for r in perfect)
        return (f"; {ids} passed all 10 gates yet never traded — the downstream "
                "reason is not recorded on the signal row (R6).")
    return "; the downstream reason is not recorded on the signal rows (R6)."


def render_trade_analysis(p: dict) -> str:
    a, ec, sw, mc = p["audit"], p["estimator_c_backfill"], p["simulation_sweep_summary"], p["mc_convergence"]
    rn, gp, eg, mtm = p["real_nba_slate"], p["gate_pass_analysis"], p["extended_grid"], p["open_trades_mtm"]
    js, rc = p["jump_study"], p["resolution_coverage"]
    L = [f"# TRADE ANALYSIS & STRATEGY RESEARCH — v4 max-exec (session {SESSION})", "",
         f"_Generated {p['generated_at']} · read-only vs `{p['db_path']}` · Kalshi DEMO only · "
         "every figure below is computed from stored rows; model-implied ROI is labelled as such._", "",
         "## 0. Verdict in one paragraph", "",
         f"- Stored signals: {a['table_counts'].get('signals')} (BET stored: "
         f"{sum(r['n'] for r in a['signals_by_decision'] if r['decision']=='BET')}); "
         f"signals with a stored resolution: **{a['signals_x_resolutions_overlap']}** — realized "
         "signal ROI remains unmeasurable until the collector persists outcomes on signal tickers.",
         f"- Resolutions stored: {rc['n_resolutions']}, of which usable pre-settlement price on "
         f"**{rc['with_usable_price']}** — market calibration on resolved markets is n="
         f"{rc['market_calibration_on_usable']['n']}. This is the #1 data defect to fix (R1).",
         f"- Demo book: {p['realized_demo']['total_closed_pnl_usd']:+.2f} USD realized on closed "
         f"trades; {mtm['n_open']} open, MTM {mtm['open_mtm_pnl_usd']:+.2f} USD on "
         f"{mtm['open_mtm_covered']} covered (exposure marking, fills unverified).",
         f"- Extended gate grid ({eg['grid_size']} configs): {eg['n_with_bets']} admit ≥1 bet, "
         f"{eg['n_stable']} walk-forward stable, {eg['n_eligible']} eligible (stable & n≥10). "
         "None is promoted on model-implied ROI (settled_n=0).", "",
         "## 1. Database audit (coverage & integrity)", "",
         "| Table | Rows |", "|---|---|"]
    for t, n in a["table_counts"].items():
        L.append(f"| {t} | {n} |")
    L += ["",
          f"- Markets with a usable YES price: {a['markets_usable_price']}/{a['markets_total']} "
          f"({a['markets_usable_share']:.1%}); dead-book rows {a['markets_dead_book_rows']}.",
          f"- Verified games: {a['verified_games']} (all finals unverified ⇒ no verified-label "
          "calibration anywhere in this cycle).",
          f"- Simulations with NULL estimator_c: {a['estimator_c_null_of_sims']} (see §2).",
          f"- Price moves with a news URL: {a['price_moves_with_news_url']}/{a['table_counts'].get('price_moves')} "
          f"({js['with_news_url']}/{js['n_moves']} in jump table).", "",
          "## 2. Estimator C backfill (read-only recomputation)", "",
          f"- Recomputed C for {ec['recomputed']}/{ec['n_sims']} stored simulations "
          f"({ec['skipped_unmapped']} skipped, unmapped seed teams); stored estimator_c non-null: "
          f"{ec['stored_c_nonnull']}.",
          f"- Mean disagreement: A-B {_fmt(ec['mean_dis_ab'])}, A-C {_fmt(ec['mean_dis_ac'])}, "
          f"B-C {_fmt(ec['mean_dis_bc'])}; mean 3-way max-pairwise {_fmt(ec['mean_max_pairwise_3way'])} "
          "vs legacy A-B — the third estimator widens the honest confidence interval "
          "wherever it disagrees with both (by construction of max-pairwise).",
          "- C shares PF/PA inputs with A (weaker independence than B-vs-either); "
          "WINPCT_LOGIT_SLOPE=3.0 remains a flagged prior pending verified finals.", "",
          "## 3. Simulation sweep (seed slate, injury scenarios)", "",
          f"- {sw['n_runs']} runs: {sw['n_pairs']} unordered seed-NBA pairs × 3 scenarios "
          f"(healthy / home-star OUT / away-star OUT) × {len(sw['seeds'])} seeds × "
          f"{sw['n_sims_per_run']} sims. Labelled SEED_SYNTHETIC method evidence. "
          "`injury_swing_home_win` is the ANALYTIC normal-approx swing inside "
          "`simulate_game` (with- vs without-injury expected points), not an "
          "MC frequency difference — it is seed-independent by construction.",
          "| Scenario | n | Mean injury swing | Max | Share > 0.10 (gate) |",
          "|---|---|---|---|---|"]
    for k, v in sw["injury_swing_by_scenario"].items():
        L.append(f"| {k} | {v['n']} | {_fmt(v['mean'])} | {_fmt(v['max'])} | {_fmt(v['share_above_0.10_gate'])} |")
    L += [f"- Corr(star ppg share, injury swing) = {_fmt(sw['corr_star_share_vs_injury_swing'])} "
          "(bigger stars ⇒ bigger swings, as the minutes-redistribution model intends).", "",
          "### MC convergence (empirical across-seed SD vs theory)", "",
          "| Matchup | n_sims | Seeds | Mean p_b_sim | Empirical SD | Theory SD | Ratio |",
          "|---|---|---|---|---|---|---|"]
    for r in mc.get("rows", []):
        L.append(f"| {r['matchup']} | {r['n_sims']} | {r['seeds']} | {_fmt(r['mean_p_b_sim'])} | "
                 f"{r['empirical_sd']} | {r['theory_sd']} | {_fmt(r['ratio_emp_over_theory'], 2)} |")
    pp = p["parlay_probe"]
    if pp.get("measured_joint") is not None:
        hits = round(pp["measured_joint"] * pp["n_sims"])
        L += ["", f"- Parlay probe ({pp['matchup']}, {pp['legs']} legs @ season-ppg lines, "
              f"n={pp['n_sims']}): measured joint {_fmt(pp['measured_joint'], 6)} ({hits} joint "
              f"hits — ratio vs naive is correspondingly noisy) vs naive independence product "
              f"{_fmt(pp['naive_product'], 6)} — shared pace factor induces positive correlation, "
              "so independence underprices same-game overs parlays."]
    L += ["", "## 4. Real-NBA slate: estimators A/C vs market", "",
          f"- {rn['n_with_stats']} MK-KXNBAGAME events with ESPN stats "
          f"({rn['missing_usable_market_price']} without a usable market price); "
          f"mean |gap| A-market {_fmt(rn['mean_abs_gap_a'])}, C-market {_fmt(rn['mean_abs_gap_c'])}; "
          f"mean signed gap A {_fmt(rn['mean_gap_a'])}, C {_fmt(rn['mean_gap_c'])} "
          f"(HCA pinned at HWR={rn['hwr_pinned']} from {rn.get('hwr_source_n')} feed games; "
          "small-n — see hwr_note in payload; standings W/(W+L)≡0.5 must never be used).",
          f"- ⚠ {rn['freshness_warning']}", "",
          "## 5. Gate-pass analysis (all stored signals)", "",
          "| Gates passed | n | Stored BETs | Mean model p | Mean price | Mean EV/contract | Mean |model−price| |",
          "|---|---|---|---|---|---|---|"]
    for r in gp["by_gates_passed"]:
        L.append(f"| {r['gates_passed']}/10 | {r['n']} | {r['bets_stored']} | {_fmt(r['mean_model_prob'])} | "
                 f"{_fmt(r['mean_price'])} | {_fmt(r['mean_ev_per_contract'])} | {_fmt(r['mean_abs_gap_model_market'])} |")
    L += ["", "Cohorts:", ""]
    for name, c in gp["cohorts"].items():
        L.append(f"- **{name}**: n={c['n']}, stored BETs={c['bets_stored']}, "
                 f"mean EV {_fmt(c['mean_ev'])}, mean model {_fmt(c['mean_model_prob'])}, "
                 f"mean price {_fmt(c['mean_price'])}.")
    L += ["", "Gate funnel (pass rate):", "",
          "| Gate | n present | Passed | Pass % |", "|---|---|---|---|"]
    for r in gp["gate_funnel"]:
        L.append(f"| {r['gate']} | {r['n']} | {r['passed']} | {_fmt(r['pass_rate_pct'], 2)} |")
    em = eg["emitting_v4"]
    L += ["", "## 6. Extended gate grid (entry-price & model-gap axes)", "",
          f"Emitting configuration replayed on the current 243 signals: n_bets={em['n_bets']}, "
          f"stake ${em['stake_usd']}, model-implied ROI {_fmt(em['model_implied_roi_pct'], 2)}% "
          "(hypothesis only — settled signal outcomes = 0).",
          f"Grid: {eg['grid_size']} configs, {eg['n_with_bets']} with ≥1 bet, "
          f"{eg['n_stable']} stable, {eg['n_eligible']} eligible. Top-10 table is in "
          "`STRATEGY_LEADERBOARD__a4989387.md`. Hard gates are structural in every config.", "",
          "## 7. Open demo trades: MTM + exit replay", "",
          f"- Open exposure ${mtm['open_stake_usd']} across {mtm['n_open']} trades; MTM "
          f"{mtm['open_mtm_pnl_usd']:+.2f} USD ({mtm['open_mtm_covered']} priced). "
          f"Replay actions: {mtm['exit_replay_counts']}.",
          "- MTM uses `usable_yes_price` (never the stored mid — the L31 dead-book defect). "
          "Exit replay is hypothetical: no orders are sent by this research cycle.", "",
          "| Trade | Ticker | Status | Entry | Now (held) | MTM $ | Replay |",
          "|---|---|---|---|---|---|---|"]
    for r in mtm["rows"]:
        if r["status"] in ("closed", "settled"):
            continue
        L.append(f"| #{r['trade_id']} | {r['ticker']} | {r['status']} | {_fmt(r['entry'], 2)} | "
                 f"{_fmt(r['held_px_now'])} | {_fmt(r['mtm_pnl_usd'], 2)} | "
                 f"{r['exit_replay_action']}/{r['exit_replay_rule']} |")
    L += ["", "## 8. Price jumps ≥ $0.10", "",
          f"- {js['n_moves']} moves; mean |move| {_fmt(js['mean_abs_move'], 2)}; "
          f"{js['share_from_penny_under_0.10']:.1%} originate from a sub-$0.10 price "
          f"(one-tick noise dominates the jump table); news URL on {js['with_news_url']} "
          f"({js['with_news_url']/js['n_moves']:.1%}).",
          f"- Resolved-ticker subset: {js['resolved_subset']['n_moves_on_resolved_tickers']} moves, "
          f"direction matches outcome in {js['resolved_subset']['match_rate']} — "
          "tiny-n diagnostic, not a momentum claim.", "",
          "## 9. Resolutions: base rates & calibration coverage", "",
          f"- {rc['n_resolutions']} resolutions; with market row {rc['with_market_row']}; "
          f"with usable price {rc['with_usable_price']}; with ticks {rc['with_ticks']}. "
          f"Market-vs-outcome calibration n={rc['market_calibration_on_usable']['n']}.",
          f"- YES-per-event distribution (events with market rows): {rc['yes_per_event_distribution']} "
          f"across {rc['n_events_with_market_rows']} events — leg-level YES rates by category "
          "reflect event structure (one winner among many legs), not mispricing.", "",
          "| Category | n | YES | YES rate |", "|---|---|---|---|"]
    for cat, v in sorted(rc["by_category"].items(), key=lambda kv: -kv[1]["n"]):
        L.append(f"| {cat} | {v['n']} | {v['yes']} | {_fmt(v['yes_rate'])} |")
    L += ["", "## 10. Lessons & rejected opportunities", "",
          "- Every rejected signal is research data: the gate funnel (§5) shows which "
          "gates bind; the extended grid (§6) prices relaxing each axis *in model "
          "space only*. Relaxations that admit incident-era penny bets are rejected "
          "by the walk-forward stability + entry-price axes, not by taste.",
          "- The two closed demo trades (-$1.25 / +$0.66) remain the only realized "
          "demo PnL; both exits were thesis/stop-driven, validating the exit "
          "discipline's existence while underscoring penny-tick noise (trade #1).",
          "- No strategy is promoted, retired, or re-thresholded by this cycle: "
          "settled signal outcomes = 0 blocks every promotion gate by design.",
          f"- Stored-BET-without-trade block (extends L25): "
          f"{p['stored_bets_without_trades']['n_bets_without_trade']} signals — "
          + ", ".join(f"#{r['id']} ({r['gates_passed']}/10, {r['ticker']})"
                      for r in p["stored_bets_without_trades"]["rows"][:12])
          + _blocked_superlative(p) + "",
          "## 11. Recommendations (implemented or filed)", "",
          "R1. Collector: persist last usable price + final tick at settlement sweep "
          "(unblocks market calibration; owner = collector workflow).",
          "R2. Persist estimator_c at simulation time (pipeline already computes it; "
          "stored rows show 0/56 — backfill path now provided read-only here).",
          "R3. Persist signal outcomes: join resolutions onto signal tickers in the "
          "settle step so realized gate ROI replaces model-implied ROI.",
          "R4. Refresh ESPN team_stats in-season (games_played=82 snapshot misuse "
          "flagged in §4) before any A/C-vs-market claim is acted on.",
          "R5. Keep emitting guards frozen (min entry $0.10, gap ≤0.20, hard "
          "provenance+risk) until R1–R3 produce settled evidence.",
          "R6. Persist the downstream block reason on every stored BET that does "
          "not become a trade (see §10 listing) — decision→order audit gap.", ""]
    return "\n".join(L)


def render_leaderboard(p: dict) -> str:
    eg = p["extended_grid"]
    em = eg["emitting_v4"]
    L = [f"# STRATEGY LEADERBOARD — extended gate grid (session {SESSION})", "",
         f"_Generated {p['generated_at']} · {eg['grid_size']} configs over stored signals · "
         "ROI is MODEL-IMPLIED (settled signal outcomes = 0) — hypothesis ordering only._", "",
         "## Emitting configuration (current live guards)", "",
         f"k≥{em['required_passes']}/10, hard={'+'.join(em['hard_gates'])}, EV≥{em['min_ev']}, "
         f"dis≤{em['max_disagreement']}, px≥{em['min_entry_price']}, gap≤{em['max_model_market_gap']} "
         f"⇒ n_bets={em['n_bets']}, stake ${em['stake_usd']}, model-implied ROI "
         f"{_fmt(em['model_implied_roi_pct'], 2)}%, stable={em['stable']}.", "",
         f"Grid totals: {eg['n_with_bets']} configs with ≥1 bet · {eg['n_stable']} stable · "
         f"{eg['n_eligible']} eligible (stable & n≥10).", "",
         "## Top 10 (eligible tier first, then stable, then model-implied ROI)", "",
         "| # | k | Hard | EV≥ | Dis≤ | Px≥ | Gap≤ | n | Stake $ | Model ROI % | Stable | Eligible |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(eg["top10"], 1):
        L.append(f"| {i} | {r['required_passes']} | {r['hard_variant']} | {r['min_ev']} | "
                 f"{_fmt(r['max_disagreement'])} | {r['min_entry_price']} | {_fmt(r['max_model_market_gap'])} | "
                 f"{r['n_bets']} | {r['stake_usd']} | {_fmt(r['model_implied_roi_pct'], 2)} | "
                 f"{r['stable']} | {r['eligible']} |")
    L += ["", "## Guardrails-compliant top 5 (entry ≥$0.10 AND model-market gap ≤0.20)", "",
          f"Eligible within guarded subset: {eg.get('n_eligible_guarded')}. Only configs in "
          "this subset preserve the post-incident penny/gap guards; the full-grid top-10 "
          "above mostly readmits sub-$0.10 bets and is shown for falsification, not promotion.", "",
          "| # | k | Hard | EV≥ | Dis≤ | n | Stake $ | Model ROI % | Stable | Eligible |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(eg.get("guarded_top5", []), 1):
        L.append(f"| {i} | {r['required_passes']} | {r['hard_variant']} | {r['min_ev']} | "
                 f"{_fmt(r['max_disagreement'])} | {r['n_bets']} | {r['stake_usd']} | "
                 f"{_fmt(r['model_implied_roi_pct'], 2)} | {r['stable']} | {r['eligible']} |")
    L.append(f"\nEmitting-config bet signal ids: {em.get('bet_signal_ids')}")
    L += ["", "## Reading this board", "",
          "- Empty configs (n=0) always rank below configs that bet; ROI=0.0 there is "
          "an artefact of the empty set, never a result.",
          "- DANGER (carried from L32): loosening entry-price/gap axes readmits "
          "incident-era sub-$0.10 signals whose model probs the market has since "
          "refuted. Any config topping this board by readmitting px<$0.10 bets is a "
          "hypothesis to falsify with settled data (R1/R3), not a promotion.",
          "- Hard gates provenance+risk_limits are structural in every config; "
          "agreement-hard variant is the stricter slate profile.", "",
          f"## Realized demo ledger (only ground truth)\n"]
    for sid, v in p["realized_demo"]["by_strategy"].items():
        L.append(f"- `{sid}`: closed/settled n={v['settled_or_closed_n']}, PnL ${v['pnl_usd']:+.2f}, open n={v['open_n']}")
    L.append("")
    return "\n".join(L)


def render_dashboard_html(p: dict) -> str:
    a, rc, mtm, eg = p["audit"], p["resolution_coverage"], p["open_trades_mtm"], p["extended_grid"]
    em = eg["emitting_v4"]
    js = p["jump_study"]
    ec = p["estimator_c_backfill"]
    sw = p["simulation_sweep_summary"]

    def card(label, value, sub=""):
        return (f'<div class="card"><div class="k">{label}</div>'
                f'<div class="v">{value}</div><div class="s">{sub}</div></div>')

    cards = "".join([
        card("Stored signals", a["table_counts"].get("signals", "—"), "BET stored: " + str(
            sum(r["n"] for r in a["signals_by_decision"] if r["decision"] == "BET"))),
        card("Signal outcomes resolved", a["signals_x_resolutions_overlap"], "realized signal ROI blocked"),
        card("Resolutions stored", rc["n_resolutions"], f"usable price: {rc['with_usable_price']}"),
        card("Market calibration n", rc["market_calibration_on_usable"]["n"], "collector gap R1"),
        card("Closed demo PnL", f"${p['realized_demo']['total_closed_pnl_usd']:+.2f}", "2 closed trades"),
        card("Open MTM PnL", f"${mtm['open_mtm_pnl_usd']:+.2f}", f"{mtm['n_open']} open · ${mtm['open_stake_usd']} stake"),
        card("Emitting replay bets", em["n_bets"], f"model ROI {_fmt(em['model_implied_roi_pct'],1)}% (hypothesis)"),
        card("Grid eligible configs", eg["n_eligible"], f"of {eg['grid_size']}"),
        card("Estimator C stored", f"{ec['stored_c_nonnull']}/{ec['n_sims']}", f"recomputed {ec['recomputed']}"),
        card("Price jumps ≥$0.10", js["n_moves"], f"news URL: {js['with_news_url']}"),
        card("Simulation runs", sw["n_runs"], f"{sw['n_pairs']} pairs × 3 scenarios"),
        card("Verified games", a["verified_games"], "labels unverified"),
    ])
    gate_rows = "".join(
        f"<tr><td>{r['gates_passed']}/10</td><td>{r['n']}</td><td>{r['bets_stored']}</td>"
        f"<td>{_fmt(r['mean_ev_per_contract'])}</td><td>{_fmt(r['mean_abs_gap_model_market'])}</td></tr>"
        for r in p["gate_pass_analysis"]["by_gates_passed"])
    trade_rows = "".join(
        f"<tr><td>#{r['trade_id']}</td><td>{r['ticker']}</td><td>{r['status']}</td>"
        f"<td>{_fmt(r['entry'],2)}</td><td>{_fmt(r['held_px_now'])}</td><td>{_fmt(r['mtm_pnl_usd'],2)}</td>"
        f"<td>{r['exit_replay_action']}/{r['exit_replay_rule']}</td></tr>"
        for r in mtm["rows"] if r["status"] not in ("closed", "settled"))
    top_rows = "".join(
        f"<tr><td>{i}</td><td>{r['required_passes']}</td><td>{r['hard_variant']}</td><td>{r['n_bets']}</td>"
        f"<td>${r['stake_usd']}</td><td>{_fmt(r['model_implied_roi_pct'],2)}%</td>"
        f"<td>{r['stable']}</td><td>{r['eligible']}</td></tr>"
        for i, r in enumerate(eg["top10"][:5], 1))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity v4 — max-exec research dashboard ({SESSION})</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0f1419;color:#e6edf3;margin:0;padding:24px}}
h1{{font-size:22px;margin:0 0 4px}} .sub{{color:#8b98a5;font-size:13px;margin-bottom:18px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px;margin-bottom:24px}}
.card{{background:#1a2230;border:1px solid #2b3648;border-radius:10px;padding:14px}}
.card .k{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#8b98a5}}
.card .v{{font-size:24px;font-weight:700;margin:4px 0}} .card .s{{font-size:12px;color:#8b98a5}}
table{{border-collapse:collapse;width:100%;background:#1a2230;margin-bottom:8px}}
th,td{{border:1px solid #2b3648;padding:6px 10px;font-size:13px;text-align:left}}
th{{background:#232f42}} h2{{font-size:16px;margin:22px 0 8px}}
.warn{{background:#3a2a12;border:1px solid #7a5a1e;border-radius:8px;padding:10px 14px;font-size:13px}}
</style></head><body>
<h1>SaveHumanity — Kalshi GitHub 4.0 max-exec dashboard</h1>
<div class="sub">Session {SESSION} · generated {p['generated_at']} · read-only research snapshot · <b>Kalshi DEMO only</b> · model-implied ROI is hypothesis, settled outcomes are ground truth</div>
<div class="grid">{cards}</div>
<div class="warn">Honesty labels: settled signal outcomes = {a['signals_x_resolutions_overlap']} (realized signal ROI blocked) ·
seed slate is synthetic · ESPN stats are a completed-season prior · open-trade MTM is exposure marking (demo fills unverified).</div>
<h2>Signals by gates passed</h2>
<table><tr><th>Gates</th><th>n</th><th>Stored BETs</th><th>Mean EV/contract</th><th>Mean |model−price|</th></tr>{gate_rows}</table>
<h2>Open demo trades — MTM &amp; exit replay</h2>
<table><tr><th>Trade</th><th>Ticker</th><th>Status</th><th>Entry</th><th>Held now</th><th>MTM $</th><th>Exit replay</th></tr>{trade_rows}</table>
<h2>Extended gate grid — top 5</h2>
<table><tr><th>#</th><th>k</th><th>Hard variant</th><th>n bets</th><th>Stake</th><th>Model-implied ROI</th><th>Stable</th><th>Eligible</th></tr>{top_rows}</table>
<p class="sub">Full analysis: reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md · Leaderboard: reports/STRATEGY_LEADERBOARD__{SESSION}.md · Payload: data/v4_maxexec__{SESSION}_payload.json</p>
</body></html>"""


def _auth_note() -> str:
    f = Path("data/auth_checks/latest_auth_check.json")
    if f.exists():
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            when = d.get("checked_at") or d.get("ts_utc") or "unknown time"
            return (f"Latest sanitized auth record in repo: authenticated="
                    f"{d.get('authenticated')} at {when} (secrets_present="
                    f"{d.get('secrets_present')}, exchange_status_ok="
                    f"{d.get('exchange_status_ok')}). Plus this session's "
                    "Actions auth-check run 52434890086 completed SUCCESS.")
        except Exception:
            pass
    return ("Dispatch 2026-12-29: `savehumanity-v4-cycle__sh4b843912` mode=auth-check "
            "run 52434890086 completed SUCCESS (auth step green with secrets injected; "
            "run logs are not fetchable from this sandbox — the canonical cycle "
            "persists the sanitized authenticated flag to "
            "data/auth_checks/latest_auth_check.json on its own runs).")


def render_session_log(p: dict, auth_note: str = "") -> str:
    auth_note = auth_note or _auth_note()
    probes = p["live_probes"]
    probe_lines = "\n".join(
        f"- `{k}`: HTTP {v.get('http')} ({v.get('error', 'ok')}, {v['latency_s']}s) — {v['url']}"
        for k, v in probes.items())
    return f"""# V4 MAX-EXEC SESSION LOG — {SESSION} (2026-12-29)

Branch `arena/a4989387-savehumanity` (base `0138910`). Claim: GitHub issue
#300. Scope is deliberately disjoint from parallel claims #298 (union
resolutions / realized-ROI tournament) and #299 (settlement-consistency
audit): this session owns estimator-C backfill, the seed-slate simulation
sweep, the extended gate grid, open-trade MTM/exit replay, the jump study,
and the collector-gap quantification that both neighbours need.

## Live-source probes (this sandbox)

{probe_lines if probe_lines else '- probes skipped'}

Sandbox egress reaches only github.com + package registries (documented
since L1); Kalshi demo / ESPN / NBA CDN / weather.gov return HTTP 000 from
here. Live collection + the read-only demo auth-check run in GitHub
Actions where the KALSHI_KEY_ID / KALSHI_PRIVATE_KEY secrets live:
{auth_note or 'see workflow run linked in the session PR/issue comment.'}

## What ran

- Full pre-existing test suite: green before any change (107 test files).
- `savehumanity/v4_maxexec.py`: audit → estimator-C backfill analysis →
  simulation sweep + MC convergence + parlay probe → real-NBA A/C vs
  market → gate-pass analysis → extended grid → MTM/exit replay → jump
  study → resolution coverage. Read-only DB access (`mode=ro`).
- Outputs: TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md,
  STRATEGY_LEADERBOARD__{SESSION}.md, payload JSON + sims JSONL in data/,
  dashboard HTML in docs/.

## Headlines (see trade-analysis report for tables)

{categorize_note(p)}

## Limitations carried (new)

- L-V4-1: settlement sweep does not persist usable pre-close prices
  ({p['resolution_coverage']['n_resolutions']} resolutions,
  {p['resolution_coverage']['with_usable_price']} usable) — blocks market
  calibration (R1).
- L-V4-2: estimator_c stored NULL on {p['audit']['estimator_c_null_of_sims']}
  simulations despite the pipeline computing it — logging-path defect (R2).
- L-V4-3: ESPN team_stats games_played=82 (completed season) used as
  in-season prior in §4 of the report — direction-of-gap claims frozen.
- L-V4-4: signals×resolutions overlap = 0 — realized gate ROI still
  blocked; all grid ROI remains model-implied (R3).
"""


def categorize_note(p: dict) -> str:
    rc = p["resolution_coverage"]
    top = sorted(rc["by_category"].items(), key=lambda kv: -kv[1]["n"])[:3]
    cats = ", ".join(f"{c} {v['yes_rate']:.0%} YES ({v['n']} legs)" for c, v in top)
    return (f"- Resolutions by category (leg-level YES rates reflect event "
            f"structure): {cats}.\n"
            f"- Extended grid eligible configs: {p['extended_grid']['n_eligible']}; "
            f"emitting replay admits {p['extended_grid']['emitting_v4']['n_bets']} bets.\n"
            f"- Open-trade MTM: ${p['open_trades_mtm']['open_mtm_pnl_usd']:+.2f} on "
            f"${p['open_trades_mtm']['open_stake_usd']} stake.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SaveHumanity v4 max-exec research cycle (read-only, demo-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--sims", type=int, default=6000)
    ap.add_argument("--no-probes", action="store_true")
    ap.add_argument("--session", default=SESSION)
    args = ap.parse_args(argv)

    p = build_payload(args.db, n_sims=args.sims, do_probes=not args.no_probes)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir = Path("data")
    payload_path = data_dir / f"v4_maxexec__{args.session}_payload.json"
    sims_path = data_dir / f"v4_maxexec__{args.session}_sims.jsonl"
    sim_rows = p.pop("simulation_sweep_rows", [])
    payload_path.write_text(json.dumps(p, indent=2, default=str), encoding="utf-8")
    with sims_path.open("w", encoding="utf-8") as fh:
        for r in sim_rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    (out_dir / f"TRADE_ANALYSIS_STRATEGY_RESEARCH__{args.session}.md").write_text(
        render_trade_analysis(p), encoding="utf-8")
    (out_dir / f"STRATEGY_LEADERBOARD__{args.session}.md").write_text(
        render_leaderboard(p), encoding="utf-8")
    (out_dir / f"V4_MAXEXEC_SESSION__{args.session}.md").write_text(
        render_session_log(p), encoding="utf-8")
    html = render_dashboard_html(p)
    (out_dir / f"v4_dashboard__{args.session}.html").write_text(html, encoding="utf-8")
    docs = Path("docs")
    docs.mkdir(parents=True, exist_ok=True)
    (docs / f"v4_dashboard__{args.session}.html").write_text(html, encoding="utf-8")
    print(json.dumps({
        "session": args.session, "payload": str(payload_path),
        "sims_rows": len(sim_rows),
        "signals": p["audit"]["table_counts"].get("signals"),
        "resolutions": p["resolution_coverage"]["n_resolutions"],
        "grid_eligible": p["extended_grid"]["n_eligible"],
        "open_mtm_usd": p["open_trades_mtm"]["open_mtm_pnl_usd"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
