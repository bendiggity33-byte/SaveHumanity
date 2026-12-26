"""Performance analysis: ROI, log-loss, Brier, time-price correlation, jump flags, rankings."""
from __future__ import annotations
import math, sqlite3, time, urllib.parse
from collections import defaultdict

def logloss(probs: list[float], outcomes: list[int]) -> float:
    eps = 1e-9; tot = 0.0
    for p, y in zip(probs, outcomes):
        p = min(max(p, eps), 1-eps); tot += -(y*math.log(p) + (1-y)*math.log(1-p))
    return tot / max(len(probs),1)

def brier(probs, outcomes) -> float:
    return sum((p-y)**2 for p,y in zip(probs,outcomes)) / max(len(probs),1)

def pearson(xs, ys) -> float:
    n = len(xs)
    if n < 3: return 0.0
    mx, my = sum(xs)/n, sum(ys)/n
    num = sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return num/den if den else 0.0

def trade_stats(c: sqlite3.Connection) -> dict:
    rows = c.execute("""SELECT t.*, s.won, s.pnl_dollars FROM trades t LEFT JOIN settlements s ON s.trade_id=t.trade_id""").fetchall()
    settled = [r for r in rows if r["won"] is not None]
    stake = sum((r["contracts"] or 0) * (r["price_cents"] or 0)/100 for r in settled)
    pnl = sum(r["pnl_dollars"] or 0 for r in settled)
    by_strategy_pnl = defaultdict(float); by_event_pnl = defaultdict(float)
    for r in settled:
        by_strategy_pnl[r["trade_id"]] += 0  # placeholder replaced below via picks join
    joined = c.execute("""SELECT t.ticker, p.strategy_id, s.won, s.pnl_dollars, t.stake_units, t.mode
        FROM trades t JOIN picks p ON p.pick_id=t.pick_id JOIN settlements s ON s.trade_id=t.trade_id""").fetchall() if settled else []
    by_strat = defaultdict(lambda: dict(n=0, pnl=0.0, stake=0.0))
    by_ticker = defaultdict(lambda: dict(n=0, pnl=0.0))
    for r in joined:
        d = by_strat[r["strategy_id"]]; d["n"]+=1; d["pnl"]+=r["pnl_dollars"] or 0
        by_ticker[r["ticker"]]["n"]+=1; by_ticker[r["ticker"]]["pnl"]+=r["pnl_dollars"] or 0
    return {"n_trades": len(rows), "n_settled": len(settled), "pnl_dollars": pnl, "staked_dollars": stake,
            "roi_pct": (100*pnl/stake if stake else 0.0), "win_rate": (sum(1 for r in settled if r["won"])/len(settled) if settled else 0.0),
            "by_strategy": dict(by_strat), "by_ticker": dict(by_ticker),
            "by_mode": _count_by(rows)}

def _count_by(rows) -> dict:
    out = defaultdict(int)
    for r in rows: out[r["mode"]] += 1
    return dict(out)

def price_time_correlation(c: sqlite3.Connection, ticker: str) -> dict:
    rows = c.execute("SELECT ts_epoch, yes_mid FROM price_ticks WHERE ticker=? AND yes_mid IS NOT NULL ORDER BY ts_epoch", (ticker,)).fetchall()
    if len(rows) < 3: return {"ticker": ticker, "n": len(rows), "corr_time_price": None}
    xs = [r["ts_epoch"] for r in rows]; ys = [r["yes_mid"] for r in rows]
    return {"ticker": ticker, "n": len(rows), "corr_time_price": pearson(xs, ys),
            "first_ts": xs[0], "last_ts": xs[-1], "first_price": ys[0], "last_price": ys[-1]}

def flag_jumps(c: sqlite3.Connection, ticker: str, threshold: float = 0.10) -> list[dict]:
    rows = c.execute("SELECT ts_epoch, yes_mid FROM price_ticks WHERE ticker=? AND yes_mid IS NOT NULL ORDER BY ts_epoch", (ticker,)).fetchall()
    out = []
    for a, b in zip(rows, rows[1:]):
        d = b["yes_mid"] - a["yes_mid"]
        if abs(d) >= threshold:
            q = urllib.parse.quote(f"{ticker} Kalshi price move {b['ts_epoch']:.0f}")
            url = f"https://html.duckduckgo.com/html/?q={q}"
            c.execute("INSERT INTO jump_flags(ticker,ts_epoch,prev_mid,mid,delta,news_search_url) VALUES(?,?,?,?,?,?)",
                      (ticker, b["ts_epoch"], a["yes_mid"], b["yes_mid"], d, url))
            out.append({"ticker": ticker, "ts_epoch": b["ts_epoch"], "prev": a["yes_mid"], "mid": b["yes_mid"], "delta": d, "news_search_url": url})
    c.commit(); return out

def ranked_tables(c: sqlite3.Connection) -> dict:
    s = trade_stats(c)
    best_trades = sorted(s["by_ticker"].items(), key=lambda kv: -kv[1]["pnl"])[:10]
    best_strats = sorted(s["by_strategy"].items(), key=lambda kv: -(kv[1]["pnl"]/kv[1]["n"] if kv[1]["n"] else 0))[:10]
    return {"best_trades_by_ticker": [(k, v["pnl"], v["n"]) for k,v in best_trades],
            "strategies_ranked": [(k, v["pnl"], v["n"]) for k,v in best_strats], "stats": s}

QUESTIONS_DEFAULT = [
 "Which gate(s) most often fail on eventual winners (false rejects)? Re-tune thresholds OOS, never in-sample.",
 "Does estimator disagreement predict loss better than edge size? If so, tighten G04 cap below 0.12.",
 "Is the market-anchored weight stable by league? Report model vs market log-loss per league weekly.",
 "Do B2B/3-in-4 and travel adjustments improve log-loss OOS, or are the priors harmful? Ablate them.",
 "Do injury-minute redistributions improve prop calibration, especially for starter OUT vs GTD?",
 "What rho should price parlays by league pair (same-game props correlate via pace)? Measure co-hit rates.",
 "Are weather-bucket edges real or forecast-sd misspecification? Compare NWS sd=3F vs observed forecast error.",
 "Do >=$0.10 price jumps precede settlement direction (news) or mean-revert? Event-study the jump flags.",
 "Is 1-unit confidence staking calibrated (units vs realized ROI by tier)?",
 "Which teams sit outside the luck noise band, and does refusing to lean on them improve OOS ROI?",
]

def suggest_improvements(c: sqlite3.Connection, min_settled: int = 10) -> list[dict]:
    """Self-improvement loop: compare gate-failure rates on settled winners vs losers.
    A gate that fails disproportionately on winners is a false-reject suspect -> suggestion to ablate/re-tune OOS.
    Rows are inserted into suggestions (deduped by title) for human review; nothing auto-changes thresholds."""
    rows = c.execute("""SELECT p.pick_id, s.won FROM picks p JOIN settlements s ON s.pick_id=p.pick_id""").fetchall()
    if len(rows) < min_settled: return []
    winner_ids = {r["pick_id"] for r in rows if r["won"]}; loser_ids = {r["pick_id"] for r in rows if not r["won"]}
    gates = c.execute("SELECT pick_id, gate_id, passed FROM gate_results").fetchall()
    from collections import Counter
    fw, fl = Counter(), Counter()
    for g in gates:
        if g["passed"]: continue
        if g["pick_id"] in winner_ids: fw[g["gate_id"]] += 1
        elif g["pick_id"] in loser_ids: fl[g["gate_id"]] += 1
    out = []
    for gid in sorted(set(fw) | set(fl)):
        wr = fw[gid] / max(len(winner_ids), 1); lr = fl[gid] / max(len(loser_ids), 1)
        if wr - lr >= 0.25 and fw[gid] >= 3:
            title = f"Ablate/re-tune gate {gid}: fails on {fw[gid]} winners vs {fl[gid]} losers"
            rationale = (f"Gate {gid} failure rate winners={wr:.0%} losers={lr:.0%} over n={len(rows)} settled. "
                         "False-reject suspect: test relaxed threshold on out-of-sample walk-forward before any change; requires new pre-registration version.")
            exists = c.execute("SELECT COUNT(*) n FROM suggestions WHERE title=?", (title,)).fetchone()["n"]
            if not exists:
                c.execute("INSERT INTO suggestions(ts_epoch,title,rationale,test_result,status) VALUES(?,?,?,?,?)",
                          (time.time(), title, rationale, "pending OOS ablation test", "proposed"))
            out.append({"gate": gid, "winner_failures": fw[gid], "loser_failures": fl[gid], "title": title})
    c.commit(); return out

# ---------- Leakage-free walk-forward OOS evaluation (scientific method core) ----------
def walkforward_oos(c: sqlite3.Connection, league: str = "NBA", min_prior_games: int = 5) -> dict:
    """Expanding-window evaluation: for each verified final in chronological order, team inputs
    are computed ONLY from games before it (prior PF/PA averages as off/def ratings, prior W/L,
    prior overall home-win rate pinned). No future data touches any prediction — no leakage.
    Estimators A/B/blend are scored with log-loss & Brier; calibration bins and a paired
    t-statistic on per-game log-loss differences (blend vs A, blend vs B) are reported.
    Hypothesis: simulation blend beats BOTH single estimators out-of-sample (H1);
    H0: it does not. Promotion rule lives in docs/SCIENTIFIC_METHOD.md."""
    from .simulation import TeamInput, estimate_matchup
    from .config import LEAGUES
    sd = LEAGUES[league]["margin_sd"]
    rows = c.execute("SELECT * FROM games WHERE league=? AND verified=1 ORDER BY date, game_id", (league,)).fetchall()
    # expanding state
    pf: dict[str, list[float]] = {}; pa: dict[str, list[float]] = {}
    wins: dict[str, int] = {}; losses: dict[str, int] = {}
    home_w = home_n = 0
    scored = []  # dicts with y, p_a, p_b, blend
    def team(name):
        n = len(pf.get(name, []))
        off = sum(pf[name])/n if n else 112.0
        dfn = sum(pa[name])/n if n else 112.0
        return TeamInput(name, off, dfn, 100.0, wins.get(name, 0), losses.get(name, 0))
    for r in rows:
        h, a = r["home_team"], r["away_team"]
        if len(pf.get(h, [])) >= min_prior_games and len(pf.get(a, [])) >= min_prior_games and home_n >= 10:
            hwr = max(0.35, min(0.75, home_w/home_n))  # pinned from PRIOR games only
            est = estimate_matchup(team(h), team(a), margin_sd=sd, league_home_win_rate=hwr)
            y = 1 if r["home_score"] > r["away_score"] else 0
            scored.append({"date": r["date"], "home": h, "away": a, "y": y,
                           "p_a": est.p_home_a, "p_b": est.p_home_b, "blend": est.blend_p_home,
                           "disagreement": est.disagreement})
        # update state AFTER prediction
        pf.setdefault(h, []).append(r["home_score"]); pa.setdefault(h, []).append(r["away_score"])
        pf.setdefault(a, []).append(r["away_score"]); pa.setdefault(a, []).append(r["home_score"])
        hw = r["home_score"] > r["away_score"]
        wins[h] = wins.get(h, 0) + (1 if hw else 0); losses[h] = losses.get(h, 0) + (0 if hw else 1)
        wins[a] = wins.get(a, 0) + (0 if hw else 1); losses[a] = losses.get(a, 0) + (1 if hw else 0)
        home_n += 1; home_w += 1 if hw else 0
    def ll(p, y):
        p = min(max(p, 1e-9), 1-1e-9); return -(y*math.log(p) + (1-y)*math.log(1-p))
    def paired_t(diffs):
        n = len(diffs)
        if n < 10: return None
        m = sum(diffs)/n; var = sum((d-m)**2 for d in diffs)/(n-1)
        return m/math.sqrt(var/n) if var > 0 else 0.0
    out = {"league": league, "n_scored": len(scored), "n_verified_total": len(rows),
           "source": "walkforward-prior-games-only", "source_rows_note": "games table source mix: " + ",".join(sorted({r['source'] for r in rows}))[:120] if rows else "none"}
    if scored:
        out["ll_a"] = sum(ll(s["p_a"], s["y"]) for s in scored)/len(scored)
        out["ll_b"] = sum(ll(s["p_b"], s["y"]) for s in scored)/len(scored)
        out["ll_blend"] = sum(ll(s["blend"], s["y"]) for s in scored)/len(scored)
        out["brier_a"] = sum((s["p_a"]-s["y"])**2 for s in scored)/len(scored)
        out["brier_b"] = sum((s["p_b"]-s["y"])**2 for s in scored)/len(scored)
        out["brier_blend"] = sum((s["blend"]-s["y"])**2 for s in scored)/len(scored)
        out["t_blend_minus_a"] = paired_t([ll(s["blend"], s["y"])-ll(s["p_a"], s["y"]) for s in scored])
        out["t_blend_minus_b"] = paired_t([ll(s["blend"], s["y"])-ll(s["p_b"], s["y"]) for s in scored])
        # calibration bins on blend
        bins = []
        for lo in [i/10 for i in range(10)]:
            grp = [s for s in scored if lo <= s["blend"] < lo+0.1]
            if grp:
                bins.append({"bin": f"{lo:.1f}-{lo+0.1:.1f}", "n": len(grp),
                             "mean_pred": round(sum(s["blend"] for s in grp)/len(grp), 4),
                             "empirical_rate": round(sum(s["y"] for s in grp)/len(grp), 4)})
        out["calibration_blend"] = bins
        out["mean_disagreement"] = round(sum(s["disagreement"] for s in scored)/len(scored), 4)
        out["scored"] = scored[:5]
        out["scored_all"] = scored
    return out

def prop_walkforward(c: sqlite3.Connection, league: str = "NBA", min_prior: int = 10) -> dict:
    """Leakage-free player-prop calibration: for each logged game after the first `min_prior`
    per player, line = round2(prior-mean * 0.85) (same proxy rule as the live candidate builder,
    computed from PRIOR games only), MC-free normal approx P(over) from prior mean/sd,
    scored vs the realized outcome. Reports log-loss/Brier + calibration of P(over)."""
    from .simulation import norm_cdf
    rows = c.execute("SELECT * FROM player_game_log WHERE league=? ORDER BY player, game_date", (league,)).fetchall()
    by: dict[str, list] = {}
    for r in rows: by.setdefault(r["player"], []).append(r)
    scored = []
    for player, games in by.items():
        for i in range(min_prior, len(games)):
            prior = [g["pts"] for g in games[:i] if g["pts"] is not None]
            if len(prior) < min_prior: continue
            mean = sum(prior)/len(prior)
            sd = (sum((x-mean)**2 for x in prior)/len(prior))**0.5 or 5.0
            line = round(mean*0.85*2)/2
            p_over = 1 - norm_cdf((line-mean)/max(sd, 0.5))
            y = 1 if games[i]["pts"] > line else 0
            cleared_prior = sum(1 for x in prior[-10:] if x > line)
            scored.append({"player": player, "date": games[i]["game_date"], "line": line,
                           "p_over": p_over, "y": y, "cleared_prior10": cleared_prior})
    def ll(p, y):
        p = min(max(p, 1e-9), 1-1e-9); return -(y*math.log(p)+(1-y)*math.log(1-p))
    out = {"league": league, "n_scored": len(scored), "source": "walkforward-prior-games-only",
           "source_rows_note": "player_game_log (see source column in DB)"}
    if scored:
        out["ll_over_model"] = sum(ll(s["p_over"], s["y"]) for s in scored)/len(scored)
        out["brier_over_model"] = sum((s["p_over"]-s["y"])**2 for s in scored)/len(scored)
        out["base_rate_over"] = round(sum(s["y"] for s in scored)/len(scored), 4)
        # Does the 9-of-10 flag actually predict? Compare realized over-rate for flagged vs not.
        flagged = [s for s in scored if s["cleared_prior10"] >= 9]
        unflagged = [s for s in scored if s["cleared_prior10"] < 9]
        out["flagged_9of10"] = {"n": len(flagged), "realized_over_rate": round(sum(s["y"] for s in flagged)/len(flagged),4) if flagged else None,
                                "mean_pred": round(sum(s["p_over"] for s in flagged)/len(flagged),4) if flagged else None}
        out["unflagged"] = {"n": len(unflagged), "realized_over_rate": round(sum(s["y"] for s in unflagged)/len(unflagged),4) if unflagged else None}
        bins = []
        for lo in (0.0,0.2,0.4,0.5,0.6,0.8):
            hi = lo+ (0.2 if lo in (0.0,0.2,0.8) else 0.1)
            grp = [s for s in scored if lo <= s["p_over"] < hi]
            if grp: bins.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(grp),
                                 "mean_pred": round(sum(s["p_over"] for s in grp)/len(grp),4),
                                 "empirical": round(sum(s["y"] for s in grp)/len(grp),4)})
        out["calibration"] = bins
    return out

# ---------- Time-price relationship study ----------
def lin_slope(xs, ys) -> float:
    n = len(xs)
    if n < 3: return 0.0
    mx, my = sum(xs)/n, sum(ys)/n
    den = sum((x-mx)**2 for x in xs)
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys))/den if den else 0.0

def autocorr_lag1(ys) -> float:
    if len(ys) < 4: return 0.0
    return pearson(ys[:-1], ys[1:])

def time_price_study(c: sqlite3.Connection, min_ticks: int = 10) -> dict:
    """Per-ticker price-as-function-of-time: OLS slope ($/hour), corr(time,price), lag-1
    autocorrelation of mids (momentum vs mean-reversion signature), realized vol/hour.
    Only tickers with >=min_ticks are scored; others listed as insufficient (no fake numbers)."""
    tickers = [r["ticker"] for r in c.execute("SELECT ticker FROM price_ticks WHERE yes_mid IS NOT NULL GROUP BY ticker").fetchall()]
    out = {"tickers_scored": [], "insufficient": []}
    for tk in tickers:
        rows = c.execute("SELECT ts_epoch, yes_mid FROM price_ticks WHERE ticker=? AND yes_mid IS NOT NULL ORDER BY ts_epoch", (tk,)).fetchall()
        if len(rows) < min_ticks:
            out["insufficient"].append({"ticker": tk, "n": len(rows)}); continue
        xs = [r["ts_epoch"] for r in rows]; ys = [r["yes_mid"] for r in rows]
        span_h = max((xs[-1]-xs[0])/3600.0, 1e-9)
        diffs = [abs(b-a) for a, b in zip(ys, ys[1:])]
        out["tickers_scored"].append({
            "ticker": tk, "n": len(rows), "span_hours": round(span_h, 3),
            "slope_usd_per_hour": lin_slope(xs, ys)*3600.0,
            "corr_time_price": pearson(xs, ys), "autocorr_lag1": autocorr_lag1(ys),
            "mean_abs_tick_move": sum(diffs)/len(diffs) if diffs else 0.0,
            "first_mid": ys[0], "last_mid": ys[-1]})
    out["tickers_scored"].sort(key=lambda x: -abs(x["corr_time_price"]))
    return out

def _wf_signals(c: sqlite3.Connection, league: str, seed: int = 20261225) -> list[dict]:
    """Shared signal set for staking/sensitivity studies: walk-forward scored games with
    SYNTHETIC market prices (blend + seeded noise) and fee-net edge/EV. Deterministic."""
    import random as _random
    from .strategy import fee_per_contract_usd as _fee
    wf = walkforward_oos(c, league)
    rng = _random.Random(seed)
    out = []
    for s in (wf.get("scored_all") or []):
        mkt = min(max(s["blend"] + rng.gauss(0, 0.04), 0.02), 0.98)
        price_cents = max(1, min(99, round(mkt*100)))
        p_side = s["blend"] if s["blend"] >= 0.5 else 1-s["blend"]
        y_side = s["y"] if s["blend"] >= 0.5 else 1-s["y"]
        fee = _fee(price_cents)
        out.append({"p_side": p_side, "y_side": y_side, "price_cents": price_cents,
                    "edge_net": p_side - price_cents/100.0 - fee, "fee": fee,
                    "disagreement": s["disagreement"]})
    return out

def gate_sensitivity(c: sqlite3.Connection, league: str = "NBA") -> dict:
    """How do outcomes change if G02/G03/G04 thresholds move? Flat 1-unit staking, fee-net.
    Counts must be non-increasing as thresholds tighten (tested invariant)."""
    sigs = _wf_signals(c, league)
    def run(min_edge, max_dis):
        rows = [s for s in sigs if s["edge_net"] >= min_edge and s["disagreement"] <= max_dis]
        if not rows: return {"n": 0, "pnl_units": 0.0, "roi_pct": 0.0}
        pnl = 0.0
        for s in rows:
            _c = s["price_cents"]/100.0
            pnl += ((1-_c-s["fee"])/_c) if s["y_side"] else (-1.0 - s["fee"]/_c)
        return {"n": len(rows), "pnl_units": round(pnl,4), "roi_pct": round(100*pnl/len(rows),2)}
    return {"league": league, "market": "synthetic (see staking_study)",
            "grid": {f"edge>={e},dis<={d}": run(e, d) for e in (0.02, 0.03, 0.05, 0.08) for d in (0.08, 0.12, 0.20)}}


def staking_study(c: sqlite3.Connection, league: str = "NBA", seed: int = 20261225, bankroll_units: float = 100.0) -> dict:
    """Compare staking policies on walk-forward scored games with SYNTHETIC market prices
    (blend + seeded noise, labelled simulation — not live prices). Policies: flat 1u whenever
    gates-lite pass (edge>=3c, disagreement<=0.12), confidence tiers (stake_units), quarter-Kelly
    capped at 1u. Reports ROI on staked units, units wagered, max drawdown in units, and
    calibration of tiers (does the 1.0u tier actually win more?)."""
    import random as _random
    from .strategy import stake_units, kelly_units
    wf = walkforward_oos(c, league)
    scored = wf.get("scored_all") or []
    rng = _random.Random(seed)
    policies = {"flat_1u": [], "confidence_tiers": [], "quarter_kelly_capped": []}
    tier_stats: dict[str, list[int]] = {}
    for s in scored:
        mkt = min(max(s["blend"] + rng.gauss(0, 0.04), 0.02), 0.98)
        price_cents = max(1, min(99, round(mkt*100)))
        p_side = s["blend"] if s["blend"] >= 0.5 else 1-s["blend"]
        y_side = s["y"] if s["blend"] >= 0.5 else 1-s["y"]
        from .strategy import fee_per_contract_usd as _fee
        _f = _fee(price_cents)
        edge = p_side - price_cents/100.0 - _f
        ev = edge
        if edge < 0.03 or s["disagreement"] > 0.12: continue
        u_conf = stake_units(s["disagreement"], edge, ev, 1.0)
        u_kelly = kelly_units(p_side, price_cents, bankroll_units)
        for name, u in (("flat_1u", 1.0), ("confidence_tiers", u_conf), ("quarter_kelly_capped", u_kelly)):
            if u <= 0: continue
            # u is units STAKED (dollars at risk). P&L per unit staked: win -> (1-c)/c ; lose -> -1.
            _c = price_cents/100.0
            pnl = u * (((1-_c-_f)/_c) if y_side else (-1.0 - _f/_c))  # net of taker fee per contract
            policies[name].append({"u": u, "pnl": pnl, "won": y_side})
        tier = "0.25u" if u_conf <= 0.3 else ("0.5u" if u_conf <= 0.65 else "1.0u")
        tier_stats.setdefault(tier, []).append(y_side)
    def summarize(rows):
        if not rows: return {"n": 0}
        staked = sum(r["u"] for r in rows); pnl = sum(r["pnl"] for r in rows)
        peak = cur = 0.0; dd = 0.0
        for r in rows:
            cur += r["pnl"]; peak = max(peak, cur); dd = max(dd, peak-cur)
        return {"n": len(rows), "units_staked": round(staked,2), "pnl_units": round(pnl,4),
                "roi_pct": round(100*pnl/staked,2) if staked else 0.0, "win_rate": round(sum(r["won"] for r in rows)/len(rows),4),
                "max_drawdown_units": round(dd,4)}
    return {"league": league, "n_gates_passed_signals": len(policies["flat_1u"]),
            "market": "synthetic (blend + seeded noise sd=0.04) — simulation only, not live prices",
            "policies": {k: summarize(v) for k, v in policies.items()},
            "tier_calibration": {k: {"n": len(v), "win_rate": round(sum(v)/len(v),4)} for k, v in sorted(tier_stats.items())}}

def resolved_events_report(c: sqlite3.Connection) -> dict:
    """Live-event tracking until resolution: verified finals (resolved yes/no per pick side),
    settlements from official finals with stamps, and still-open games list."""
    finals = c.execute("SELECT COUNT(*) n FROM games WHERE verified=1").fetchone()["n"]
    open_games = c.execute("SELECT COUNT(*) n FROM games WHERE verified=0").fetchone()["n"]
    settles = c.execute("SELECT result_yes, won, COUNT(*) n FROM settlements GROUP BY result_yes, won").fetchall()
    latest = c.execute("SELECT MAX(settled_epoch) m, COUNT(*) n FROM settlements").fetchone()
    return {"verified_finals": finals, "open_games": open_games,
            "settlements_total": latest["n"] if latest else 0,
            "latest_settlement_epoch": latest["m"] if latest else None,
            "by_outcome": [{"result_yes": r["result_yes"], "won": r["won"], "n": r["n"]} for r in settles]}
