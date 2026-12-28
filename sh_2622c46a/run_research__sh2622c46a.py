"""Session sh2622c46a research runner (claim #213, branch arena/2622c46a).

Read-only audit of data/savehumanity.db + optional Actions live-probe JSON.
Writes ONLY inside sh_2622c46a/ (reports__sh2622c46a/). Never writes the
canonical DB, dashboard, or shared master-links (integration agent's job).
Deterministic except for generated_at timestamps and the seeded staking MC.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "reports__sh2622c46a"
DATA = HERE / "data__sh2622c46a"
spec = importlib.util.spec_from_file_location("sh2622_analysis", HERE / "analysis__sh2622c46a.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
sys.path.insert(0, str(ROOT))

try:
    from savehumanity.validation import canonical_gate_key
except Exception:  # pragma: no cover
    def canonical_gate_key(name):
        return str(name or "").strip().lower().replace(" ", "_")

SESSION = "sh2622c46a"
TODAY = "2026-12-28"


def iso(ts):
    if ts is None:
        return ""
    return datetime.fromtimestamp(float(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt(x, nd=4):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        cells = [str(c).replace("|", "\\|").replace("\n", " ") for c in r]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main(db_path=None, probe_path=None, out_dir=None):
    db_path = Path(db_path or ROOT / "data" / "savehumanity.db")
    out_dir = Path(out_dir or OUT)
    out_dir.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    gen_at = datetime.now(timezone.utc)
    probe = {}
    pp = Path(probe_path) if probe_path else HERE / "data__sh2622c46a" / "live_probe__sh2622c46a.json"
    if pp.exists():
        try:
            probe = json.loads(pp.read_text())
        except Exception as e:
            probe = {"errors": [f"probe parse failed: {e}"]}

    db_sha = sha256_file(db_path)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    def q(sql, args=()):
        return [dict(r) for r in conn.execute(sql, args).fetchall()]

    def q1(sql, args=()):
        r = conn.execute(sql, args).fetchone()
        return dict(r) if r else {}

    counts = {}
    for t in ("games", "team_stats", "injuries", "players", "player_game_stats", "markets",
              "price_ticks", "price_moves", "simulations", "signals", "validation_gates",
              "trades", "ledger", "preregistrations", "settlements", "market_resolutions",
              "portfolio_snapshots", "limitations_log", "weather_revisions", "weather_actuals"):
        counts[t] = q1(f"SELECT COUNT(*) n FROM {t}").get("n", 0)

    # ---- ledger chain (read-only verify via canonical code) ----
    ledger_v = {"ok": None, "detail": "canonical ledger verify unavailable"}
    try:
        from savehumanity.ledger import verify_chain
        ledger_v = verify_chain(conn)
    except Exception as e:
        ledger_v = {"ok": None, "detail": f"{type(e).__name__}: {e}"}

    # ---- signals + gates ----
    signals = q("SELECT * FROM signals ORDER BY id")
    gate_rows_by_signal = {}
    for r in q("SELECT signal_id, gate_name, passed, value, detail FROM validation_gates ORDER BY id"):
        gate_rows_by_signal.setdefault(r["signal_id"], []).append(
            {"gate_key": canonical_gate_key(r["gate_name"]), "gate_name": r["gate_name"],
             "passed": bool(r["passed"]), "value": r["value"], "detail": r["detail"]})
    signal_gates = {}
    compliance = []
    for s in signals:
        rows = gate_rows_by_signal.get(s["id"], [])
        names = {r["gate_name"] for r in rows}
        profile = "market_slate" if "EVENT_INTEGRITY" in names else "sports"
        signal_gates[s["id"]] = (profile, rows)
        rec = A.recompute_decision(rows, profile)
        s["_profile"] = profile
        s["_rec"] = rec
        s["_gates_passed"] = rec["n_pass"]
        if rec["recomputed"] != s["decision"]:
            compliance.append({"signal_id": s["id"], "stored": s["decision"],
                               "recomputed": rec["recomputed"], "n_pass": rec["n_pass"],
                               "hard_ok": rec["hard_ok"], "failed": rec["failed"],
                               "missing": rec["missing"]})
    gate_stats = A.gate_ablation(signal_gates)
    thresholds = A.counterfactual_thresholds(signal_gates)
    strat_rows = {}
    for s in signals:
        st = strat_rows.setdefault(s["strategy_id"], {"n": 0, "bets": 0, "edge": [], "ev": [], "gates": []})
        st["n"] += 1
        st["bets"] += 1 if s["decision"] == "BET" else 0
        if s["model_prob"] is not None and s["market_prob"] is not None:
            st["edge"].append(s["model_prob"] - s["market_prob"])
        if s["ev_per_contract"] is not None:
            st["ev"].append(s["ev_per_contract"])
        st["gates"].append(s["_gates_passed"])

    # correlations over signals
    def sig_xy(fx, fy):
        xs, ys = [], []
        for s in signals:
            try:
                xs.append(fx(s)); ys.append(fy(s))
            except Exception:
                pass
        return xs, ys
    gx, gy = sig_xy(lambda s: s["_gates_passed"], lambda s: s["ev_per_contract"] or 0)
    ex, ey = sig_xy(lambda s: (s["model_prob"] or 0) - (s["market_prob"] or 0),
                    lambda s: s["ev_per_contract"] or 0)
    corr_gates_ev = A.pearson(gx, gy)
    corr_edge_ev = A.pearson(ex, ey)

    # ---- trades ----
    trades = q("SELECT * FROM trades ORDER BY id")
    games_by_id = {g["game_id"]: g for g in q("SELECT * FROM games")}
    now_ts = gen_at.timestamp()
    trade_rows = []
    for t in trades:
        stake = (t["contracts"] or 0) * (t["price_usd"] or 0)
        sig = next((s for s in signals if s["id"] == t["signal_id"]), {})
        g = games_by_id.get(sig.get("game_id") or "", {})
        t["_stake"] = round(stake, 4)
        t["_roi"] = A.roi(t.get("pnl_usd"), stake) if t.get("pnl_usd") is not None else None
        t["_gates"] = sig.get("_gates_passed")
        t["_game"] = g
        t["_age_days"] = round((now_ts - t["placed_at"]) / 86400, 2) if t.get("placed_at") else None
        trade_rows.append(t)
    closed = [t for t in trade_rows if t["status"] == "closed" and t.get("pnl_usd") is not None]
    closed_stake = sum(t["_stake"] for t in closed)
    closed_pnl = sum(t["pnl_usd"] for t in closed)
    closed_roi = A.roi(closed_pnl, closed_stake)

    # ---- markets / ticks ----
    market_cat = q("SELECT category, COUNT(*) n, SUM(yes_ask>0) quoted, "
                   "SUM(yes_bid=0 AND yes_ask=0 AND last_price=0) zero FROM markets GROUP BY category ORDER BY n DESC")
    ticks = []
    for r in q("SELECT ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source FROM price_ticks ORDER BY ticker, ts"):
        r["yes_mid"] = A.tick_mid(r)
        ticks.append(r)
    n_placeholder_ticks = sum(1 for r in ticks if A.quote_state(r["yes_bid"], r["yes_ask"], r["last_price"]) == "unquoted_placeholder")
    tp = A.time_price_by_ticker(ticks)
    neg_stc = tp.pop("__neg_stc__", 0)
    # aggregate correlations over tickers with >=5 quoted ticks
    tps = [v for v in tp.values() if v["n"] >= 5 and v["pearson_r"] is not None]
    median_r = None
    if tps:
        rs = sorted(v["pearson_r"] for v in tps)
        median_r = rs[len(rs) // 2]
    vol_bucket = A.volatility_by_stc_bucket(ticks)
    moves_new = A.detect_moves(ticks)
    moves_new_sorted = sorted(moves_new, key=lambda m: -abs(m["move_usd"]))
    news_status_counts = q("SELECT news_status, COUNT(*) n FROM price_moves GROUP BY news_status ORDER BY n DESC")
    stored_moves = q("SELECT * FROM price_moves ORDER BY ABS(move_usd) DESC")
    phantom = [m for m in stored_moves if float(m["from_price"] or 0) == 0.0]
    real_stored = [m for m in stored_moves if float(m["from_price"] or 0) != 0.0]

    # ---- Dec-28 slate (DB snapshot + optional fresh probe) ----
    snap_ts = q1("SELECT MAX(retrieved_at) mx FROM markets").get("mx") or now_ts
    dec28_all = [m for m in q("SELECT * FROM markets WHERE ticker LIKE '%-26DEC28%' ORDER BY ticker")]
    # Requested scope only: full-game moneylines for NBA/NFL/NCAAF/NCAA M&W basketball.
    _GAME_SERIES = {"KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME", "KXNCAAWGAME"}
    dec28 = [m for m in dec28_all
             if (m.get("series_ticker") in _GAME_SERIES or m.get("market_kind") == "moneyline")
             and (m.get("league") in ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
                                      "NCAA Women's Basketball", "NCAA-FB", "NCAA-MB", "NCAA-WB", None)
                  and "GAME" in (m["ticker"] or ""))]
    dec28_excluded_other_sports = len(dec28_all) - len(dec28)
    for m in dec28:
        ct = m.get("close_time")
        m["_stc_at_retrieval"] = None
        if ct:
            try:
                cdt = datetime.fromisoformat(str(ct).replace("Z", "+00:00"))
                # Kalshi close_time is often settlement+buffer (e.g. +2d); flag it, don't hide it
                m["_stc_at_retrieval"] = int(cdt.timestamp() - float(m["retrieved_at"] or snap_ts))
            except Exception:
                pass
    games_today = q("SELECT * FROM games WHERE date=? ORDER BY league, game_id", (TODAY,))

    # ---- props / parlays ----
    players = q("SELECT * FROM players ORDER BY league, team, name")
    prop_candidates = []
    for p in players:
        counts10 = A.parse_last10(p.get("last10_over_counts"))
        for key, cnt in counts10.items():
            if cnt >= 9:
                # key like points_24
                try:
                    line = float(key.rsplit("_", 1)[1])
                except Exception:
                    continue
                prob = A.prop_over_prob(p.get("season_ppg"), p.get("season_sd"), line)
                prob_career = A.prop_over_prob(p.get("career_ppg"), p.get("season_sd"), line)
                z = ((float(p["season_ppg"]) - line) / float(p["season_sd"])
                     if p.get("season_sd") else None)
                prop_candidates.append({"player": p["name"], "team": p["team"], "league": p["league"],
                                        "line_key": key, "line": line, "last10": cnt,
                                        "season_ppg": p.get("season_ppg"), "career_ppg": p.get("career_ppg"),
                                        "sd": p.get("season_sd"), "z": z, "prob_season": prob,
                                        "prob_career": prob_career, "source": p.get("source")})
    prop_candidates.sort(key=lambda c: -(c["prob_season"] or 0))
    prop_markets = q("SELECT COUNT(*) n, SUM(yes_ask>0) quoted FROM markets WHERE market_kind='player_prop'")
    prop_series = q("SELECT series_ticker, COUNT(*) n, SUM(yes_ask>0) quoted FROM markets "
                    "WHERE series_ticker LIKE '%PTS%' OR series_ticker LIKE '%REB%' OR series_ticker LIKE '%AST%' "
                    "OR series_ticker LIKE '%PRA%' GROUP BY series_ticker ORDER BY n DESC LIMIT 20")
    # daily parlay: top legs from distinct teams, priced naive vs copula
    parlay_legs, seen_teams = [], set()
    for c in prop_candidates:
        if c["team"] in seen_teams or c["prob_season"] is None:
            continue
        seen_teams.add(c["team"])
        parlay_legs.append(c)
        if len(parlay_legs) >= 4:
            break
    parlay_prices = {rho: A.naive_vs_rho_parlay([c["prob_season"] for c in parlay_legs], rho=rho)
                     for rho in (0.0, 0.1, 0.2, 0.3)} if parlay_legs else {}

    # ---- simulations / estimators ----
    sims_latest = {}
    for r in q("SELECT * FROM simulations ORDER BY id"):
        sims_latest[r["game_id"]] = r  # last wins = latest
    sim_rows = sorted(sims_latest.values(), key=lambda r: -(r["disagreement"] or 0))

    # luck z per team_stats row (canonical estimator, read-only)
    luck_rows = []
    try:
        from savehumanity.estimators import luck_zscore
        for r in q("SELECT * FROM team_stats ORDER BY league, team"):
            luck_rows.append({"league": r["league"], "team": r["team"], "source": r.get("source"),
                              "luck_z": round(luck_zscore(r, r["league"]), 3),
                              "wins": r.get("wins"), "games": r.get("games_played")})
    except Exception as e:
        luck_rows = [{"error": str(e)}]

    # ---- injuries ----
    inj_status = q("SELECT status, COUNT(*) n FROM injuries GROUP BY status")
    inj_latest = q1("SELECT MAX(report_time) mx, MAX(retrieved_at) mr FROM injuries")

    # ---- weather ----
    wrevs = q("SELECT * FROM weather_revisions ORDER BY ticker, ts")
    ticks_by_ticker = {}
    for r in ticks:
        if r["yes_mid"] is not None:
            ticks_by_ticker.setdefault(r["ticker"], []).append((r["ts"], r["yes_mid"]))
    weather = A.weather_event_study(A.dedupe_revisions(wrevs), ticks_by_ticker)
    weather_markets = q1("SELECT COUNT(*) n, SUM(yes_ask>0) quoted FROM markets WHERE category='Weather'")

    # ---- staking MC (sizing study only) ----
    bet_signals = [{"model_prob": s["model_prob"], "market_prob": s["market_prob"],
                    "price_usd": s["price_usd"], "ev_per_contract": s["ev_per_contract"],
                    "disagreement": (s["_rec"] and None) or _disagreement_of(s)}
                   for s in signals if s["decision"] == "BET"]
    mc = {}
    for mode in ("blend50", "market", "model"):
        mc[mode] = A.staking_monte_carlo(bet_signals, n_paths=800, bets_per_path=50,
                                         seed=2622, true_p_mode=mode)
    tier_dist = {}
    for s in signals:
        dis = _disagreement_of(s)
        ev = s["ev_per_contract"]
        _, tier = A.tier_for(dis if dis is not None else 0.5, ev if ev is not None else -1)
        tier_dist[tier] = tier_dist.get(tier, 0) + 1

    # ---- experiments (tested suggestions) ----
    experiments = _experiments(locals())

    data = {
        "session": SESSION, "generated_at": gen_at.isoformat(), "db": str(db_path),
        "db_sha256": db_sha, "counts": counts, "ledger_verify": ledger_v,
        "compliance_mismatches": compliance, "thresholds": {str(k): v for k, v in thresholds.items()},
        "gate_stats": gate_stats, "corr_gates_ev": corr_gates_ev, "corr_edge_ev": corr_edge_ev,
        "closed_pnl": closed_pnl, "closed_stake": closed_stake, "closed_roi": closed_roi,
        "n_placeholder_ticks": n_placeholder_ticks, "neg_seconds_to_close_ticks": neg_stc,
        "stored_moves": len(stored_moves), "phantom_moves_from_zero": len(phantom),
        "rederived_moves_ge_0_10": len(moves_new),
        "prop_candidates_ge9of10": prop_candidates, "parlay_prices": parlay_prices,
        "weather_aggregate": weather["aggregate"], "mc": mc, "tier_dist": tier_dist,
        "experiments": experiments, "probe_present": bool(probe),
        "probe_fetched_at": probe.get("fetched_at"), "probe_errors": probe.get("errors", [])[:10],
    }
    (DATA / f"research_data__{SESSION}.json").write_text(json.dumps(data, indent=2, default=str))

    _write_main_report(out_dir, locals())
    _write_slate_report(out_dir, locals())
    _write_timeprice_report(out_dir, locals())
    _write_weather_report(out_dir, locals())
    _write_gates_staking_report(out_dir, locals())
    _write_suggestions_report(out_dir, locals())
    _write_limitations(out_dir, locals())
    _write_dashboard(out_dir, locals())
    _write_master_addendum(out_dir, locals())
    print(json.dumps({"db_sha256": db_sha[:16], "signals": len(signals),
                      "compliance_mismatches": len(compliance), "trades": len(trade_rows),
                      "closed_roi": closed_roi, "phantom_moves": len(phantom),
                      "rederived_moves": len(moves_new),
                      "prop_candidates": len(prop_candidates)}, indent=2))
    return data


def _disagreement_of(s):
    """Parse disagreement from stored decision_reason/tier text if numeric unavailable."""
    import re
    txt = s.get("decision_reason") or ""
    m = re.search(r"disagreement=([0-9.]+)", txt)
    if m:
        try:
            return float(m.group(1))
        except Exception:
            pass
    m = re.search(r"\|pA-pB\|\s*=\s*([0-9.]+)", txt)
    return float(m.group(1)) if m else None


def _experiments(ctx):
    """Each experiment is a falsifiable filter/rule tested on the snapshot.
    Returns list of dicts with verdicts; wording in reports must not upgrade
    a 'would have blocked/allowed on this snapshot' into a profit claim."""
    exps = []
    signals = ctx["signals"]; stored = ctx["stored_moves"]; phantom = ctx["phantom"]
    exps.append({"id": "E1-phantom-move-filter",
                 "rule": "Drop price_moves with from_price==0.0; re-derive >=$0.10 moves from quoted ticks only.",
                 "result": f"stored={len(stored)} phantom_from_zero={len(phantom)} "
                           f"({len(phantom)/max(len(stored),1):.1%}); rederived_from_ticks={len(ctx['moves_new'])}",
                 "verdict": "ADOPT as research filter: stored jump alerts are majority-placeholder artifacts. "
                            "Do not attach news/trades to unfiltered alerts."})
    price_floor_blocked = [s for s in signals if s["decision"] == "BET" and (s["price_usd"] or 1) < 0.10]
    gap_blocked = [s for s in signals if s["decision"] == "BET"
                   and ((s["model_prob"] or 0) - (s["price_usd"] or 0)) > 0.20]
    exps.append({"id": "E2-price-floor-and-gap-cap",
                 "rule": "BET requires price>=$0.10 and model-market gap<=0.20 (canonical fix after trade #1).",
                 "result": f"of {sum(1 for s in signals if s['decision']=='BET')} stored BETs: below_floor={len(price_floor_blocked)} "
                           f"over_gap={len(gap_blocked)} blocked_signal_ids={sorted({s['id'] for s in price_floor_blocked+gap_blocked})}",
                 "verdict": "KEEP (already canonical): prevents 2-cent lottery sizing; verify on every future BET."})
    resting = [t for t in ctx["trade_rows"] if t["status"] == "resting"]
    exps.append({"id": "E3-resting-order-ttl",
                 "rule": "Resting demo orders whose game date has passed must be status-synced or cancelled within 24h; never counted as open exposure.",
                 "result": f"resting={len(resting)} tickers={[t['ticker'] for t in resting]} "
                           f"ages_days={[t['_age_days'] for t in resting]}",
                 "verdict": "ADOPT operationally: needs authenticated demo order-status sync (Actions-only here). "
                            "Until synced, report resting exposure separately from filled exposure."})
    exps.append({"id": "E4-gate-threshold-ablation",
                 "rule": "Compare BET-eligible counts at 75/80/90/100% (hard gates always on).",
                 "result": str(ctx["thresholds"]),
                 "verdict": "75% (8/10) retained per spec; stricter thresholds mainly remove Low-tier signals. "
                            "Revisit only with verified OOS outcomes."})
    exps.append({"id": "E5-zero-quote-exclusion",
                 "rule": "Exclude bid=ask=last=0 markets/ticks from price statistics.",
                 "result": f"placeholder_ticks={ctx['n_placeholder_ticks']}/{len(ctx['ticks'])} "
                           f"({ctx['n_placeholder_ticks']/max(len(ctx['ticks']),1):.1%})",
                 "verdict": "ADOPT in all time-price stats (done in this pack). Canonical move detector fix flagged for integration."})
    return exps


# --------------------------------------------------------------------------
# Report writers
# --------------------------------------------------------------------------
def _header(ctx, title):
    return (f"# {title}\n\n"
            f"- Session: `{SESSION}` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): {ctx['gen_at'].isoformat()} | Today (user tz): {TODAY}\n"
            f"- Source DB (read-only): `data/savehumanity.db` sha256 `{ctx['db_sha'][:24]}…` | Ledger verify: `{ctx['ledger_v']}`\n"
            f"- Kalshi: DEMO only. Live probe present: {bool(ctx['probe'])}"
            + (f" (fetched {ctx['probe'].get('fetched_at')})" if ctx['probe'] else " (sandbox egress blocked; see Limitations)") + "\n"
            f"- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot\n\n")


def _write_main_report(out_dir, ctx):
    L = []
    L.append(_header(ctx, f"TRADE ANALYSIS & STRATEGY RESEARCH — {SESSION}"))
    L.append("## Executive verdict (read this first)\n")
    L.append(f"- Verified OOS outcomes in DB: settlements={ctx['counts']['settlements']}, "
             f"market_resolutions={ctx['counts']['market_resolutions']}. **No strategy ROI claim is possible yet.**\n"
             f"- Real DEMO trades: {len(ctx['trade_rows'])} placed, {len(ctx['closed'])} closed "
             f"(PnL ${ctx['closed_pnl']:.2f} on ${ctx['closed_stake']:.2f} stake, ROI {fmt(ctx['closed_roi'],3)}), "
             f"{sum(1 for t in ctx['trade_rows'] if t['status']=='resting')} still resting/unfilled.\n"
             f"- Gate compliance recomputation: {len(ctx['compliance'])} mismatches / {len(ctx['signals'])} signals.\n"
             f"- Stored >=$0.10 jump alerts: {len(ctx['stored_moves'])} total, of which {len(ctx['phantom'])} start at $0.00 (phantom). "
             f"Clean re-derived jumps: {len(ctx['moves_new'])}.\n")
    L.append("## Every DEMO trade (entry + exit reasoning verbatim)\n")
    rows = []
    for t in ctx["trade_rows"]:
        g = t["_game"]
        rows.append([t["id"], t["ticker"], t["status"], f"{t['contracts']}@{t['price_usd']}",
                     f"${t['_stake']:.2f}", fmt(t.get("pnl_usd"), 2), fmt(t.get("_roi"), 3),
                     f"{t.get('_gates')}/10", f"{g.get('date','')} {g.get('away_team','')} @ {g.get('home_team','')}"])
    L.append(md_table(["#", "Ticker", "Status", "Contracts@Price", "Stake $", "PnL $", "ROI", "Gates", "Game"], rows))
    L.append("\n### Per-trade reasoning\n")
    for t in ctx["trade_rows"]:
        L.append(f"#### Trade #{t['id']} — {t['ticker']} ({t['status']})\n"
                 f"- Entry: {t.get('entry_reason') or 'n/a'}\n"
                 f"- Exit: {t.get('exit_reason') or 'still open / resting — no exit reason recorded'}\n"
                 f"- Outcome recorded: {t.get('outcome')} · age_days={t['_age_days']} · kalshi_order_id={t.get('kalshi_order_id')}\n")
    L.append("## Ranking — strategies (signals)\n")
    rows = []
    for sid, st in sorted(ctx["strat_rows"].items(),
                          key=lambda kv: -(sum(kv[1]["ev"]) / max(len(kv[1]["ev"]), 1))):
        ev = sum(st["ev"])/len(st["ev"]) if st["ev"] else None
        rows.append([sid, st["n"], st["bets"], fmt(ev, 4), fmt(sum(st["gates"])/max(len(st["gates"]),1), 2)])
    L.append(md_table(["Strategy", "Signals", "BETs", "Mean EV/contract $", "Mean gates /10"], rows))
    L.append("\n## Ranking — closed trades by PnL\n")
    rows = [[t["id"], t["ticker"], fmt(t["pnl_usd"], 2), fmt(t["_roi"], 3), (t.get("exit_reason") or "")[:90]]
            for t in sorted(ctx["closed"], key=lambda x: -(x["pnl_usd"] or 0))]
    L.append(md_table(["#", "Ticker", "PnL $", "ROI", "Exit (truncated)"], rows) if rows else "_No closed trades._")
    L.append("\n## Correlations (signals, descriptive — not causation)\n")
    L.append(f"- gates_passed vs EV/contract: r={fmt(ctx['corr_gates_ev'],3)} (n={len(ctx['signals'])})\n"
             f"- (model−market) edge vs EV/contract: r={fmt(ctx['corr_edge_ev'],3)} — mechanically near 1 by construction (EV = edge − fees); do not cite as skill.\n"
             f"- Median per-ticker price-vs-seconds-to-close r (tickers with ≥5 quoted ticks): {fmt(ctx['median_r'],3)} (n_tickers={len(ctx['tps'])}). Full table in TIME_PRICE report.\n")
    L.append("## Estimator disagreement headline (latest sim per game; blend underneath)\n")
    rows = [[r["game_id"], fmt(r["estimator_a_home_win"], 3), fmt(r["estimator_b_home_win"], 3),
             fmt(r["disagreement"], 3), fmt(r["blended_home_win"], 3), fmt(r["final_home_win"], 3)]
            for r in ctx["sim_rows"][:20]]
    L.append(md_table(["Game", "Est A", "Est B", "|A−B| headline", "Blend", "Final (model/market blend)"], rows))
    L.append("\n_Simulations table contains SEED games only — disagreement for live MK- games comes from signal text, not this table. Flagged._\n")
    L.append("## Questions that would most increase performance (ranked)\n")
    for i, qtxt in enumerate(QUESTIONS, 1):
        L.append(f"{i}. {qtxt}")
    L.append("\n## Limitations (short)\nSee LIMITATIONS report in this pack. Key: no verified outcomes (n=0), "
             "seed-only players/simulations/weather, resting orders unsynced, sandbox cannot reach Kalshi/ESPN/NWS directly.\n")
    (out_dir / f"TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md").write_text("\n".join(L))


QUESTIONS = [
    "What is the verified out-of-sample log-loss/Brier of Estimator A, B, the blend, and the market on FINAL games — per league? (Currently n=0 verified outcomes; this single answer gates every threshold/staking decision.)",
    "Which single gate, when failed, predicts the worst realized outcomes? (Ablation on this snapshot is descriptive only until outcomes exist.)",
    "Is the 75% (8/10) threshold optimal vs 9/10 or 10/10 once hard gates are held constant? Counterfactual counts are in the gates report.",
    "Does estimator disagreement predict error magnitude out-of-sample, or is it mostly propagated input noise (injury/rest/travel assumptions)?",
    "What placebo-calibrated true-p should size bets: market-implied, model, or the 50/50 blend? The staking MC shows tiered sizing cannot rescue a zero-skill (market=true-p) world.",
    "Why do 8 demo orders remain 'resting' past game date, and what is the demo fill/cancel semantics? (Geo-403 history in Limitations L18.)",
    "Can player props be sourced with verified game logs (player_game_stats is empty) so the 9-of-10 rule is measured, not seeded?",
    "What live weather ticker→station mapping + forecast-revision cadence exists, and do weather markets quote at all in demo (120 markets, 0 quoted in snapshot)?",
    "Does seconds-to-close predict price change beyond expiry gravity (prices →0/1 into settlement)? Per-ticker r is reported; pooled causal claim needs event-time alignment.",
    "What fraction of >=$0.10 jumps are followed by news within ±15 min vs phantom placeholder artifacts? (75% of stored alerts start at $0.00.)",
    "Are zero-quote Kalshi demo markets tradable placeholders that should be excluded from universe counts and move detection at ingestion?",
    "What are the actual Kalshi demo fees/fills vs the 0.07·p·(1−p) approximation used in EV?",
]


def _write_slate_report(out_dir, ctx):
    L = [_header(ctx, f"DAILY SLATE — PROPS & FULL-GAME MARKETS {TODAY} — {SESSION}")]
    L.append("## Coverage matrix (DB snapshot)\n")
    rows = [[m["category"], m["n"], m["quoted"], m["zero"]] for m in ctx["market_cat"]]
    L.append(md_table(["Category (Kalshi demo snapshot)", "Markets", "Quoted (ask>0)", "Zero-quote"], rows))
    L.append("\nRequested Kalshi categories NOT present as classified categories in snapshot (they appear inside 'Other'/series tickers and need series→category mapping): weather (present, 0 quoted), culture, elections, politics, tech & science, mentions, economics, commodities, finance, companies, perps, invest — see Limitations. Crypto present (255, 0 quoted in snapshot).\n")
    L.append(f"## Full-game markets for {TODAY} — requested leagues only (NBA/NFL/NCAAF/NCAA M&W); price USD + seconds\n"
             f"_Scope note: {ctx['dec28_excluded_other_sports']} other Dec-28-dated tickers (AHL/KHL/soccer/baseball backups etc. in the demo snapshot) are excluded from this table; they remain in the DB `markets` table._\n")
    L.append("`seconds_to_close` below is computed at each row's `retrieved_at` from the stored `close_time`. Kalshi demo close_time frequently sits ~2 days after tip (settlement buffer) — treat as exchange close, not tip-off.\n")
    rows = []
    for m in ctx["dec28"]:
        sec = m.get("_stc_at_retrieval")
        rows.append([m["ticker"], m.get("title"), fmt(m.get("yes_bid"), 2), fmt(m.get("yes_ask"), 2),
                     fmt(m.get("last_price"), 2), m.get("close_time"), sec if sec is not None else "n/a",
                     iso(m.get("retrieved_at"))])
    L.append(md_table(["Ticker", "Title", "Bid $", "Ask $", "Last $", "Close (exchange)", "Sec to close @retrieval", "Retrieved (UTC)"], rows[:120]))
    if len(rows) > 120:
        L.append(f"\n_…and {len(rows)-120} more Dec-28-dated tickers (full list in research JSON / DB `markets` where ticker LIKE '%-26DEC28%')._\n")
    L.append(f"## Games dated {TODAY} in DB\n")
    rows = [[g["game_id"], g["league"], g["away_team"], g["home_team"], g["status"], g.get("source")] for g in ctx["games_today"]]
    L.append(md_table(["Game ID", "League", "Away", "Home", "Status", "Source"], rows))
    L.append("\n## Player props — 'cleared the line in ≥9 of last 10' (measured candidates)\n")
    L.append(f"player_game_stats rows (verified game logs): {ctx['counts']['player_game_stats']} — so last-10 counts below come from `players.last10_over_counts` (source labelled per row; currently SEED_SYNTHETIC). This is a measurement report, NOT a verified betting signal.\n")
    rows = [[c["player"], c["team"], c["league"], c["line_key"], c["last10"], fmt(c["season_ppg"], 1), fmt(c["career_ppg"], 1),
             fmt(c["sd"], 1), fmt(c["z"], 2), fmt(c["prob_season"], 3), fmt(c["prob_career"], 3), c["source"]]
            for c in ctx["prop_candidates"]]
    L.append(md_table(["Player", "Team", "League", "Line", "Last10 over", "Season PPG", "Career PPG", "SD", "z", "P(over) season", "P(over) career", "Source"], rows))
    L.append(f"\nKalshi prop markets in snapshot: {ctx['prop_markets']} (market_kind='player_prop'; live prop series are mostly unclassified rows — counts by series below).\n")
    rows = [[r["series_ticker"], r["n"], r["quoted"]] for r in ctx["prop_series"]]
    L.append(md_table(["Prop-like series", "Markets", "Quoted"], rows))
    L.append("\n## Daily parlay built ONLY from ≥9/10 legs (distinct teams), naive vs copula-rho pricing\n")
    if ctx["parlay_legs"]:
        rows = [[c["player"], c["team"], c["line_key"], c["last10"], fmt(c["prob_season"], 3)] for c in ctx["parlay_legs"]]
        L.append(md_table(["Leg player", "Team", "Line", "Last10", "P(over)"], rows))
        rows = [[rho, fmt(v["naive"], 4), fmt(v["copula"], 4)] for rho, v in sorted(ctx["parlay_prices"].items())]
        L.append("\n" + md_table(["Assumed latent rho", "Naive product (independence)", "Copula joint P(all over)"], rows))
        L.append("\n_Rho is an assumption here (sensitivity table), not measured from verified logs — player_game_stats is empty. Do not bet this parlay on SEED legs._\n")
    else:
        L.append("_No ≥9/10 legs with a computable probability._\n")
    L.append("## Fresh Actions probe (if present)\n")
    if ctx["probe"]:
        L.append(f"- fetched_at: {ctx['probe'].get('fetched_at')}\n- errors: {ctx['probe'].get('errors', [])[:5]}\n"
                 f"- ESPN events captured: {len(ctx['probe'].get('espn_events', []))} · Kalshi markets captured: {len(ctx['probe'].get('kalshi_markets', []))}\n"
                 "_Probe rows are summarized in the research JSON; this report's price tables remain the DB snapshot unless the probe is the only source for a league._\n")
    else:
        L.append("_No probe JSON in this run (expected in sandbox; Actions workflow `probe_live` fills it)._\n")
    (out_dir / f"DAILY_SLATE_PRICE_TIME__{SESSION}.md").write_text("\n".join(L))


def _write_timeprice_report(out_dir, ctx):
    L = [_header(ctx, f"TIME × PRICE RESEARCH — {SESSION}")]
    L.append("## Headline findings\n")
    L.append(f"- price_ticks: {len(ctx['ticks'])} total; unquoted placeholders excluded from stats: {ctx['n_placeholder_ticks']} "
             f"({ctx['n_placeholder_ticks']/max(len(ctx['ticks']),1):.1%}); negative seconds_to_close ticks excluded: {ctx['neg_stc']}.\n"
             f"- Median per-ticker Pearson r(price_mid, seconds_to_close) for tickers with ≥5 quoted ticks: {fmt(ctx['median_r'],3)} "
             f"(n_tickers={len(ctx['tps'])}). Interpretation: as close approaches (stc→0) prices converge toward 0/1 for decided events, so a pooled r mostly measures expiry gravity + event resolution, NOT a tradable time effect. Per-ticker slopes are in the JSON.\n")
    L.append("## Volatility by seconds-to-close bucket (mean |Δmid| between consecutive quoted ticks)\n")
    rows = []
    for (lo, hi), v in sorted(ctx["vol_bucket"].items()):
        rows.append([f"{lo}..{hi if hi!=float('inf') else 'inf'}", v["n_moves"], fmt(v["mean_abs_move"], 4), fmt(v["sd_abs_move"], 4)])
    L.append(md_table(["Seconds-to-close bucket", "Tick moves", "Mean |Δ| $", "SD |Δ| $"], rows))
    L.append("\n## ≥$0.10 jumps: stored alerts vs clean re-derivation\n")
    L.append(f"- Stored `price_moves`: {len(ctx['stored_moves'])}; from_price==$0.00 phantom alerts: {len(ctx['phantom'])} "
             f"({len(ctx['phantom'])/max(len(ctx['stored_moves']),1):.1%}).\n"
             f"- Re-derived from cleaned quoted ticks (consecutive same-ticker): {len(ctx['moves_new'])} moves ≥$0.10.\n"
             f"- Stored news_status: " + ", ".join(
                 f"{r['news_status']}×{r['n']}" for r in ctx["news_status_counts"]) + "\n")
    rows = [[m["ticker"], iso(m["ts"]), fmt(m["from_price"], 3), fmt(m["to_price"], 3), fmt(m["move_usd"], 3), int(m["dt_seconds"])]
            for m in ctx["moves_new_sorted"][:25]]
    L.append("### Top clean jumps (re-derived)\n" + md_table(["Ticker", "TS (UTC)", "From $", "To $", "Move $", "dt sec"], rows))
    L.append("\n_Reading: the largest clean jumps are Dec-25 game/prop resolutions converging to $0.995/$0.005 at/after finals (expiry gravity), sampled at collect cadence (dt up to ~3h). "
             "They are not intraday news shocks. A tradable time-price effect would need event-time-aligned ticks around identifiable information events — currently unavailable._\n")
    rows = [[m["ticker"], iso(m["ts"]), fmt(m["from_price"], 3), fmt(m["to_price"], 3), fmt(m["move_usd"], 3), (m.get("news_urls") or "")[:60]]
            for m in ctx["real_stored"][:15]]
    L.append("\n### Top stored jumps with a real (non-zero) from-price, incl. any linked news URLs\n" +
             md_table(["Ticker", "TS (UTC)", "From $", "To $", "Move $", "News URLs"], rows))
    L.append("\n_News linkage: only rows with non-empty news_urls support a news-causation claim. NO_NEWS_FOUND / fetch-failed rows are unresolved, not 'no news existed'._\n")
    L.append("## Per-ticker time-price table (tickers with ≥5 quoted ticks; top 60 by |r|)\n")
    items = [(k, v) for k, v in ctx["tp"].items() if v["n"] >= 5]
    items.sort(key=lambda kv: -abs(kv[1]["pearson_r"] or 0))
    rows = [[k, v["n"], fmt(v["pearson_r"], 3), fmt(v["spearman_rho"], 3), fmt(v["slope_per_day"], 4), fmt(v["mean_abs_tick_move"], 4)]
            for k, v in items[:60]]
    L.append(md_table(["Ticker", "n ticks", "Pearson r", "Spearman", "Slope $/day of stc", "Mean |Δtick| $"], rows))
    (out_dir / f"TIME_PRICE_RESEARCH__{SESSION}.md").write_text("\n".join(L))


def _write_weather_report(out_dir, ctx):
    L = [_header(ctx, f"WEATHER MARKET STUDY — {SESSION}")]
    agg = ctx["weather"]["aggregate"]
    n_ticks_w = sum(1 for t in ctx["ticks"] if t["ticker"] == "KXHIGH-SEED-DEMO")
    L.append(f"- weather_events rows: {ctx['counts'].get('weather_revisions')} revisions stored (see below); weather_actuals rows: {ctx['counts']['weather_actuals']}.\n"
             f"- Kalshi Weather-category markets in snapshot: {ctx['weather_markets'].get('n')} (quoted: {ctx['weather_markets'].get('quoted')}).\n"
             f"- Ticks for KXHIGH-SEED-DEMO in price_ticks: {n_ticks_w} (source SEED_SYNTHETIC).\n")
    L.append("## Deduped revision series\n")
    dedup = A.dedupe_revisions(ctx["wrevs"])
    rows = [[r["ticker"], iso(r["ts"]), r["forecast_value"], r.get("source")] for r in dedup[:40]]
    L.append(md_table(["Ticker", "TS (UTC)", "Forecast", "Source"], rows))
    L.append(f"\nStored revisions: {len(ctx['wrevs'])} → deduped (same ticker/value within 300s collapsed): {len(dedup)}.\n")
    L.append("## Event study: forecast revision → price change\n")
    for w in (900, 3600):
        a = agg.get(w, {})
        L.append(f"- Window {w}s: events with usable price {a.get('n_events_with_price')}, mean Δprice {fmt(a.get('mean_dp'),4)}, mean |Δprice| {fmt(a.get('mean_abs_dp'),4)}.\n")
    L.append(f"- Corr(forecast Δ, Δprice@900s): {fmt(agg.get('corr_forecast_delta_dp900'),3)}\n")
    rows = [[e["ticker"], iso(e["ts"]), fmt(e["forecast_delta"], 1), fmt(e.get("pre_mid"), 3),
             fmt(e.get("dp_900s"), 3), fmt(e.get("dp_3600s"), 3)] for e in ctx["weather"]["events"][:40]]
    L.append(md_table(["Ticker", "Revision TS", "Forecast Δ", "Pre mid $", "Δprice 900s", "Δprice 3600s"], rows))
    L.append("\n## Verdict\n"
             "The only weather series in the DB is the SEED demo ticker with ~6 ticks whose spacing does not align to revision windows, "
             "and there are zero weather_actuals. The 2 usable event-study rows both show Δprice=+0.08 regardless of forecast-delta sign (−1.7 and +2.5) — "
             "that is the seed tick ramp (0.42→0.50→0.58), not a market response. "
             "**No live weather effect (lead/lag, revision beta, surprise response) is estimable from this snapshot.** "
             "The method above is the frozen protocol for when live data exists: dedupe revisions → align cleaned quoted ticks → "
             "pre/post windows 900s/3600s → report corr(forecast Δ, Δprice) and mean |Δ| by |forecast Δ| tercile, split by direction vs threshold. "
             "Flagged, not filled with invented station mappings.\n")
    (out_dir / f"WEATHER_MARKET_STUDY__{SESSION}.md").write_text("\n".join(L))


def _write_gates_staking_report(out_dir, ctx):
    L = [_header(ctx, f"GATE ABLATION & 1-UNIT STAKING — {SESSION}")]
    L.append("## Canonical 10-gate catalogues (per event)\n"
             f"- sports profile: {', '.join(A.SPORT_PROFILE)}\n"
             f"- market_slate profile: {', '.join(A.MARKET_PROFILE)}\n"
             f"- Rule: exactly 10 weighted gates, ≥75% pass (≥8/10), hard gates PROVENANCE + RISK_LIMITS. NA/incomplete never shrinks the denominator.\n")
    L.append("## Gate pass rates + blocking power (dropped-gate counterfactual)\n")
    rows = []
    for k, s in sorted(ctx["gate_stats"].items(), key=lambda kv: (kv[1]["pass_rate"] if kv[1]["pass_rate"] is not None else 9)):
        rows.append([k, s["n"], s["passes"], fmt(s["pass_rate"], 3), s["blocking"]])
    L.append(md_table(["Gate key", "Signals evaluated", "Passes", "Pass rate", "Blocking (flips if dropped*)"], rows))
    L.append("\n_*Counterfactual only: dropping a gate from the denominator of that single signal. Blanket gate removal is NOT recommended — hard gates are never droppable._\n")
    L.append("## Threshold counterfactual (BET-eligible signals; hard gates always on)\n")
    rows = [[f"{int(k*100)}% (≥{math.ceil(k*10)}/10)" if k < 1 else "100% (10/10)", v] for k, v in sorted(ctx["thresholds"].items())]
    L.append(md_table(["Threshold", "BET-eligible signals"], rows))
    L.append(f"\n## Compliance recomputation\n- Stored decisions: {len(ctx['signals'])} signals; recomputation mismatches: {len(ctx['compliance'])}.\n")
    if ctx["compliance"]:
        rows = [[c["signal_id"], c["stored"], c["recomputed"], c["n_pass"], c["hard_ok"], ", ".join(c["failed"])] for c in ctx["compliance"][:30]]
        L.append(md_table(["Signal", "Stored", "Recomputed", "Passes", "Hard OK", "Failed gates"], rows))
    L.append("\n## Standardized 1-unit confidence staking — distribution on stored signals\n")
    L.append(f"- Tier counts (local mirror of canonical ladder, test cross-checked): {ctx['tier_dist']}\n"
             "- High 1.00u (disagreement≤0.03 & EV≥$0.05) · Medium 0.50u (≤0.08 & EV≥$0.02) · Low 0.25u (EV>0) · None 0u. 1 unit = $10 (1% of $1,000 demo bankroll). Kelly is a cross-check only.\n")
    L.append("## Staking Monte Carlo (SIZING study — not performance)\n"
             "Bootstrap resamples of the stored BET signals; outcomes Bernoulli(true_p). "
             "`market` mode = model has zero skill (true p = market price) — the honest null. "
             "Identical outcome streams across strategies per path; seed=2622; 800 paths × 50 bets.\n")
    for mode, res in ctx["mc"].items():
        L.append(f"### true_p = {mode}\n")
        rows = [[s, v["mean_final"], v["median_final"], v["p05_final"], v["p95_final"], v["ruin_rate_le_50pct"], v["mean_roi_vs_bankroll"]]
                for s, v in res.items()]
        L.append(md_table(["Strategy", "Mean final $", "Median $", "P5 $", "P95 $", "P(final≤50% bank)", "Mean ROI"], rows))
    L.append("\n_Reading: under `market` truth every EV-filtered strategy must bleed fees; tiering only changes variance/bleed speed. "
             "Under `model`/`blend50` truth, flat-1.00 has the highest mean but the widest left tail (P5), while tiered/flat-0.25 are identical here — see degeneracy note below. "
             "Which truth holds is unknowable until verified OOS outcomes exist (n=0). Standardize on the tiered 1-unit ladder as the risk policy; do not tune tiers on this MC._\n"
             "\n**Degeneracy finding (important):** all 12 stored BET signals — and in fact all 193 signals — tier as Low (0.25u) or None (0u); "
             "zero reach Medium/High. Among EV>0 signals the minimum parsed disagreement is 0.062, and the only 9 signals with disagreement ≤0.08 have EV≈$0.004 (< the $0.02 Medium EV floor). "
             "The High/Medium rungs are unreachable with the current estimator pair on this snapshot, so 'standardized 1-unit staking' currently operates as a flat 0.25-unit policy. "
             "Either the disagreement thresholds (0.03/0.08) or the estimators must change — with OOS outcomes, not by fiat — before tiering can differentiate._\n")
    (out_dir / f"GATE_ABLATION_AND_STAKING__{SESSION}.md").write_text("\n".join(L))


def _write_suggestions_report(out_dir, ctx):
    L = [_header(ctx, f"SUGGESTIONS & CHANGES — TESTED — {SESSION}")]
    L.append("Each suggestion was actually executed against the snapshot (or explicitly marked not executable here with the blocker). "
             "Low performers are removed/flagged; nothing is adopted on intuition.\n")
    for e in ctx["experiments"]:
        L.append(f"## {e['id']}\n- Rule tested: {e['rule']}\n- Result: {e['result']}\n- Verdict: {e['verdict']}\n")
    L.append("## Not executable in this sandbox (blocker + exact next step)\n"
             "- Authenticated demo order-status sync for resting trades → needs KALSHI_* secrets; step exists in GitHub Actions (auth-check workflow dispatched from this branch after push; results in probe/auth JSON).\n"
             "- Live ESPN/NWS/Kalshi fetches from sandbox → egress allowlist (TLS reset verified 2026-12-28T00:34Z); Actions probe workflow in this pack fetches and commits JSON.\n"
             "- Removing/altering canonical gates → integration-agent decision with OOS outcomes; this pack supplies ablation counts only.\n")
    (out_dir / f"SUGGESTIONS_AND_CHANGES__{SESSION}.md").write_text("\n".join(L))


def _write_limitations(out_dir, ctx):
    L = [_header(ctx, f"LIMITATIONS & FLAGGED FOR REVIEW — {SESSION}")]
    L.append("## Connector / environment limitations (this session)\n")
    rows = [
        ["L1", "Sandbox egress allowlist blocks Kalshi/ESPN/NWS/NBA hosts (SSL_ERROR_SYSCALL).", "curl probes 2026-12-28T00:34Z: demo-api.kalshi.co, site.api.espn.com, api.weather.gov all reset; api.github.com works.", "fetch_page tool reached ESPN (JSON returned); Actions workflows run same code with open egress. Failures logged, work continued."],
        ["L2", "No KALSHI_KEY_ID/KALSHI_PRIVATE_KEY in sandbox env (Actions-only).", "env scan: only GITHUB_TOKEN present. BUT Actions run 52196286366 (demo-auth-check, this branch) returned status=ok, demo_only=true, checked 2026-12-28T00:38:09Z; canonical cycle run 52196534527 auth step also authenticated=true at 00:41:12Z and completed a collect (markets 26,227→30,537).", "RESOLVED via Actions secrets. Sandbox-local authenticated calls remain impossible; all authenticated work runs in Actions. First collect attempt (52196351240) failed unit tests on a stale file_registry after the auth bot commit — regenerated, re-dispatched, succeeded."],
        ["L3", "GitHub Projects v2 unavailable to this token (prior sessions).", "See LIMITATIONS_AND_FLAGGED_REVIEW.md L4.", "Board = Issues + PROJECT_BOARD.md; this session claimed via issue #213."],
        ["L4", "No verified outcomes: settlements=0, market_resolutions=0.", f"counts={ctx['counts']['settlements']}/{ctx['counts']['market_resolutions']}", "All ROI/skill claims restricted to closed DEMO trades (n=2) + clearly-labelled sizing MC."],
        ["L5", "player_game_stats empty; players/simulations/weather are SEED-sourced.", f"player_game_stats={ctx['counts']['player_game_stats']}", "9-of-10 and estimator reports label source per row; live logs are the #1 data task."],
    ]
    L.append(md_table(["#", "Limitation", "Evidence", "Workaround"], rows))
    L.append("\n## Flagged for review (unverified — do not cite as verified)\n")
    for c in ctx["compliance"][:20]:
        L.append(f"- Gate compliance mismatch signal #{c['signal_id']}: stored={c['stored']} recomputed={c['recomputed']} passes={c['n_pass']} hard_ok={c['hard_ok']} failed={c['failed']}")
    L.append(f"- Resting trades past/near game date without status sync: {[t['ticker'] for t in ctx['trade_rows'] if t['status']=='resting']}\n"
             f"- Phantom jump alerts (from $0.00): {len(ctx['phantom'])} of {len(ctx['stored_moves'])} stored moves.\n"
             f"- Negative seconds_to_close ticks: {ctx['neg_stc']}; placeholder ticks excluded: {ctx['n_placeholder_ticks']}.\n"
             "- Kalshi demo close_time ≈ tip+2d for Dec-28 games (settlement buffer) — seconds-to-close must use exchange close consistently.\n"
             "- '≥75% of 10 gates' = 8/10 effectively; confirm owner intent if a different denominator was meant.\n"
             "- Normal scoring model for props ignores skew/rotation; career vs season prob differences shown side-by-side.\n")
    (out_dir / f"LIMITATIONS_AND_FLAGGED_REVIEW__{SESSION}.md").write_text("\n".join(L))


def _write_dashboard(out_dir, ctx):
    def esc(s):
        return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    sims = "".join(
        f"<tr><td>{esc(r['game_id'])}</td><td>{fmt(r['disagreement'],3)}</td><td>{fmt(r['estimator_a_home_win'],3)}</td>"
        f"<td>{fmt(r['estimator_b_home_win'],3)}</td><td>{fmt(r['blended_home_win'],3)}</td></tr>"
        for r in ctx["sim_rows"][:15])
    trades = "".join(
        f"<tr><td>{t['id']}</td><td>{esc(t['ticker'])}</td><td>{esc(t['status'])}</td><td>{t['contracts']}@{t['price_usd']}</td>"
        f"<td>{fmt(t.get('pnl_usd'),2)}</td><td>{fmt(t.get('_roi'),3)}</td></tr>" for t in ctx["trade_rows"])
    gates = "".join(
        f"<tr><td>{k}</td><td>{fmt(v['pass_rate'],3)}</td><td>{v['blocking']}</td></tr>"
        for k, v in sorted(ctx["gate_stats"].items(), key=lambda kv: kv[1]["pass_rate"] or 0))
    bets = [s for s in ctx["signals"] if s["decision"] == "BET"]
    bet_rows = "".join(
        f"<tr><td>{s['id']}</td><td>{esc(s['ticker'])}</td><td>{fmt(s['model_prob'],3)}</td><td>{fmt(s['market_prob'],3)}</td>"
        f"<td>{fmt(s['ev_per_contract'],3)}</td><td>{s['_gates_passed']}/10</td></tr>" for s in bets[:30])
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity Research Dashboard — {SESSION}</title><style>
body{{font-family:system-ui,sans-serif;margin:2rem;background:#0f1419;color:#e6edf3}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #30363d;padding:.35rem .6rem}}
.proj{{border:2px solid #1f6feb;padding:1rem}} .bet{{border:2px solid #d29922;padding:1rem}}
small{{color:#8b949e}}</style></head><body>
<h1>SaveHumanity — self-improving research system (DEMO only)</h1>
<p>Session {SESSION} · generated {ctx['gen_at'].isoformat()} · DB sha256 {ctx['db_sha'][:16]}… ·
Ledger: {esc(str(ctx['ledger_v']))} · Closed DEMO ROI: {fmt(ctx['closed_roi'],3)} (n=2 closed; resting unsynced)</p>
<section class="proj"><h2>PROJECTION surface (safe to publish — no bets implied)</h2>
<p><small>Headline = estimator DISAGREEMENT |A−B| (blend underneath). SEED games only in this table.</small></p>
<table><tr><th>Game</th><th>|A−B| headline</th><th>Est A</th><th>Est B</th><th>Blend</th></tr>{sims}</table>
<h3>Gate pass rates</h3><table><tr><th>Gate</th><th>Pass rate</th><th>Blocking</th></tr>{gates}</table></section>
<section class="bet"><h2>BET surface (gated ≥8/10 + hard gates; DEMO orders only)</h2>
<table><tr><th>#</th><th>Ticker</th><th>Status</th><th>Size</th><th>PnL $</th><th>ROI</th></tr>{trades}</table>
<h3>Stored BET signals</h3><table><tr><th>Signal</th><th>Ticker</th><th>Model</th><th>Market</th><th>EV $</th><th>Gates</th></tr>{bet_rows}</table></section>
<p><small>Surfaces are never mixed: projections above never authorize orders; orders require the gated path in the canonical pipeline. "
"Synthetic seed data is labelled SEED wherever used in reports.</small></p></body></html>"""
    (out_dir / f"dashboard__{SESSION}.html").write_text(html)


def _write_master_addendum(out_dir, ctx):
    base = "https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/2622c46a-savehumanity"
    lines = [f"# SUPREME MASTER RESEARCH LINKS — addendum {SESSION}\n",
             f"Session claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/213\n",
             "Integration agent: merge these links into SUPREME_MASTER_RESEARCH_LINKS.md after verifying branch files.\n"]
    for p in sorted(out_dir.iterdir()):
        if p.is_file():
            lines.append(f"- [{p.name}]({base}/sh_2622c46a/reports__sh2622c46a/{p.name})")
    lines.append(f"- [analysis module]({base}/sh_2622c46a/analysis__sh2622c46a.py)")
    lines.append(f"- [research runner]({base}/sh_2622c46a/run_research__sh2622c46a.py)")
    lines.append(f"- [live probe script]({base}/sh_2622c46a/probe_live__sh2622c46a.py)")
    lines.append(f"- [tests]({base}/tests/test_sh2622c46a_analysis.py)")
    lines.append(f"- [research JSON]({base}/sh_2622c46a/data__sh2622c46a/research_data__{SESSION}.json)")
    (out_dir / f"SUPREME_MASTER_LINKS_ADDENDUM__{SESSION}.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
