"""Static dashboard generator (GitHub Pages, docs/).

SURFACE SEPARATION IS STRUCTURAL:
- projections.html  safe to publish now (model output, disagreement headline)
- bets.html         gated surface ONLY (signals that passed >=75% incl. hard gates + placed demo trades)
The two surfaces are different files, generated from disjoint queries, and
each page carries a banner naming its surface. They are never mixed.
"""
from __future__ import annotations

import html
import json
import time
from pathlib import Path

from .config import Config
from .db import rows
from .reports import pretty_exit_reason

CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1419;color:#e6edf3}
header{background:#161b22;padding:14px 20px;border-bottom:1px solid #30363d}
nav a{color:#58a6ff;margin-right:14px;text-decoration:none}
main{padding:20px;max-width:1100px;margin:0 auto}
table{border-collapse:collapse;width:100%;margin:12px 0}
th,td{border:1px solid #30363d;padding:6px 8px;font-size:13px;text-align:left}
th{background:#161b22}
.banner{padding:10px 14px;border-radius:6px;margin:14px 0;font-weight:600}
.proj{background:#1c2b3a;border:1px solid #388bfd}
.bet{background:#2a1c1c;border:1px solid #f85149}
.warn{background:#2d2a1a;border:1px solid #d29922}
code{background:#161b22;padding:1px 5px;border-radius:4px}
"""


def _page(title, body, surface=None, extra_banner=""):
    stamp = time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime())
    nav = "".join(f'<a href="{p}">{n}</a>' for p, n in [
        ("index.html", "Headline"), ("projections.html", "Projections"),
        ("bets.html", "Bets (gated)"), ("trades.html", "Trade Analysis"),
        ("slate.html", "Daily Slate"), ("injuries.html", "Injuries"),
        ("weather.html", "Weather"), ("limitations.html", "Limitations")])
    banner = ""
    if surface == "projection":
        banner = '<div class="banner proj">PROJECTION SURFACE — safe to publish. Model output only; nothing here is a bet recommendation.</div>'
    elif surface == "bet":
        banner = '<div class="banner bet">BET SURFACE — gated. Only signals passing ≥75% of 10 validation gates incl. hard gates appear here.</div>'
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><header><strong>SaveHumanity Research Dashboard</strong>"
            f"<div style='color:#8b949e;font-size:12px'>Kalshi DEMO research system · generated {stamp} UTC</div>"
            f"<nav>{nav}</nav></header><main>{banner}{extra_banner}{body}</main></body></html>")


def _table(headers, data):
    if not data:
        return "<p><em>No rows.</em></p>"
    th = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in data)
    return f"<table><tr>{th}</tr>{trs}</table>"


def generate_dashboard(conn, cfg: Config, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    sims = rows(conn, "SELECT * FROM simulations ORDER BY id DESC LIMIT 30")
    signals = rows(conn, "SELECT * FROM signals ORDER BY id DESC LIMIT 100")
    bets = [s for s in signals if s["decision"] == "BET"]
    projs = [s for s in signals if s["decision"] != "BET"]
    trades = rows(conn, "SELECT * FROM trades ORDER BY id DESC LIMIT 100")

    # index: disagreement headline FIRST, blend underneath (never the reverse)
    body = "<h1>Headline confidence = estimator disagreement</h1>"
    body += ("<p>The two independent estimators (A: points/pinned-HCA, B: player-rotation) publish their "
             "<strong>disagreement</strong> as the headline. The blended probability sits underneath it. "
             "A single blended rating is never the headline.</p>")
    body += _table(["Game", "Disagreement (HEADLINE)", "Blend (underneath)", "Est A", "Est B", "Market", "Final (market-anchored)"],
                   [[s["game_id"], round(s["disagreement"], 3), round(s["blended_home_win"], 3),
                     round(s["estimator_a_home_win"], 3), round(s["estimator_b_home_win"], 3),
                     round(s["market_home_win"], 3) if s["market_home_win"] is not None else "—",
                     round(s["final_home_win"], 3)] for s in sims])
    resolved = [t for t in trades if t["pnl_usd"] is not None]
    realized = sum(t["pnl_usd"] or 0 for t in resolved)
    cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in resolved)
    qq = {r["quote_quality"] or "ok": r["n"] for r in rows(
        conn, "SELECT COALESCE(quote_quality,'ok') quote_quality, COUNT(*) n FROM price_moves GROUP BY 1")}
    body += (f"<p>Signals evaluated: {len(signals)} · gated bets: {len(bets)} · demo trades placed: "
             f"{len(trades)} · resolved (expiry or exit rule): {len(resolved)} · realized PnL "
             f"${realized:.2f} on ${cost:.2f} cost basis (ROI "
             f"{(realized / cost * 100 if cost else 0):.1f}%). Verified ≥$0.10 price moves: "
             f"{qq.get('ok', 0)} of {sum(qq.values())} stored alerts (empty-book artifacts labelled, "
             "not deleted). Real-money trading is disabled; Kalshi DEMO only.</p>")
    written["index.html"] = _page("SaveHumanity — Headline", body)
    # Within-game projection surface: the same lead is worth more late, and the
    # injury's effect only applies from onset — timing is a projection, never a
    # bet recommendation, so it lives on this page.
    from .ingame import analyse_game
    clock_rows, timing_rows = [], []
    seen = set()
    for srow in sims:
        if srow["game_id"] in seen or len(seen) >= 5:
            continue
        seen.add(srow["game_id"])
        try:
            notes = json.loads(srow.get("notes") or "{}")
        except Exception:
            notes = {}
        fl = notes.get("injury_flow") or {}
        if not fl.get("home_expected_points_healthy"):
            continue
        h0, a0 = fl.get("home_expected_points_healthy"), fl.get("away_expected_points_healthy")
        hi, ai = fl.get("home_expected_points_injured"), fl.get("away_expected_points_injured")
        res = analyse_game(home_exp_healthy=h0, away_exp_healthy=a0,
                           home_exp_injured=hi, away_exp_injured=ai,
                           sd_full=float(srow.get("margin_sd") or 12.0) or 12.0, n_games=2000)
        for pt in res["healthy_path"]:
            clock_rows.append([srow["game_id"], pt["checkpoint"], pt["expected_margin"],
                               pt["home_win_prob"]])
        for sc in res["injury_timing"]["scenarios"]:
            timing_rows.append([srow["game_id"], sc["onset"], sc["final_expected_margin"],
                                sc["home_win_prob"]])
    within_game = ("<h2>Within-game win probability (projection)</h2>"
                   "<p>Normal approximation on the remaining-variance form: a lead is worth more "
                   "the later it is held. The injury effect applies only from onset, so the same "
                   "injury hurts less at the start of Q4 than at tip-off. Model statements on "
                   "assumed quarter noise — not measurements, not bet recommendations.</p>")
    within_game += _table(["Game", "Checkpoint", "Expected margin", "P(home win)"], clock_rows[:20])
    if timing_rows:
        within_game += "<h3>Injury timing: same injury, different onset</h3>"
        within_game += _table(["Game", "Onset", "Final expected margin", "P(home win)"], timing_rows)
    written["projections.html"] = _page("Projections", "<h1>Projections</h1>" + _table(
        ["Signal", "Game", "Ticker", "Model p", "Price $", "Decision", "Reason"],
        [[s["id"], s["game_id"], s["ticker"], round(s["model_prob"], 3) if s["model_prob"] else "—",
          s["price_usd"], s["decision"], (s["decision_reason"] or "")[:120]] for s in projs])
        + within_game, surface="projection")
    written["bets.html"] = _page("Bets (gated)", "<h1>Gated bets</h1>" + _table(
        ["Signal", "Ticker", "Strategy", "Model p", "Price $", "Units", "Reason"],
        [[s["id"], s["ticker"], s["strategy_id"], round(s["model_prob"], 3) if s["model_prob"] else "—",
          s["price_usd"], s["units"], (s["decision_reason"] or "")[:140]] for s in bets]) +
        "<h2>Demo trades placed</h2>" + _table(
        ["ID", "Ticker", "Contracts", "Price $", "Units", "Status", "Outcome", "PnL $", "Settled stamp (UTC)"],
        [[t["id"], t["ticker"], t["contracts"], t["price_usd"], t["units"], t["status"], t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t["settled_at"])) if t.get("settled_at") else "awaiting verified final"] for t in trades]),
        surface="bet")

    # trades page = main focus: reuse report logic in miniature.
    # Resolved = realized PnL on the row (expiry settlement OR exit rule).
    # Filtering status=='settled' made every exited position invisible here.
    overview = rows(conn, "SELECT * FROM trades")
    resolved = [t for t in overview if t["pnl_usd"] is not None]
    expiry = [t for t in resolved if (t["status"] or "").lower() == "settled"]
    exited = [t for t in resolved if (t["status"] or "").lower() == "closed"]
    open_n = len(overview) - len(resolved)
    pnl = sum(t["pnl_usd"] or 0 for t in resolved)
    cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in resolved)
    wins = sum(1 for t in resolved if t["outcome"] == "win")
    body = "<h1>Trade Analysis (main focus)</h1>"
    body += (f"<p>Resolved: {len(resolved)} ({len(expiry)} at expiry · {len(exited)} by exit rule) · "
             f"PnL ${pnl:.2f} · ROI {(pnl/cost*100 if cost else 0):.1f}% · "
             f"win rate {(wins/len(resolved)*100 if resolved else 0):.0f}% · Open: {open_n}</p>")
    body += _table(["ID", "Ticker", "Entry reasoning", "Exit reasoning", "Outcome", "PnL $", "Settled stamp (UTC)"],
                   [[t["id"], t["ticker"], (t["entry_reason"] or "")[:160], (pretty_exit_reason(t["exit_reason"]) or "open")[:160],
                     t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t["settled_at"])) if t.get("settled_at") else "awaiting verified final"] for t in trades])
    # Rankings by event type and by trade type (strategy x league), computed over
    # resolved trades only, with the small-n label kept visible next to each row.
    from .reports import _category_ranking, _signal_decision_ranking, _strategy_ranking
    body += "<h2>Best event types (resolved only — small-n flagged)</h2>"
    body += _table(["Event type", "Trades", "Wins", "Win rate", "PnL $", "ROI %", "Reliable (n>=5)?"],
                   [[c["category"], c["n"], c["wins"], round(c["win_rate"], 3),
                     round(c["pnl"], 2), round(c["roi_pct"], 1), c["reliable"]]
                    for c in _category_ranking(conn)])
    body += "<h2>Best trade types (strategy × league)</h2>"
    body += _table(["Strategy", "Event type", "Trades", "Wins", "Win rate", "PnL $", "ROI %", "Reliable?"],
                   [[s["strategy"], s["event_type"], s["n"], s["wins"], s["win_rate"],
                     round(s["pnl"], 2), s["roi_pct"], s["reliable"]] for s in _strategy_ranking(conn)])
    body += "<h2>Signal → bet conversion by strategy</h2>"
    body += _table(["Strategy", "Signals", "Bets", "Bet rate", "Mean EV $/ctr", "Mean price $", "Mean units"],
                   [[s["strategy"], s["signals"], s["bets"], s["bet_rate"], s["mean_ev"],
                     s["mean_price"], s["mean_units"]] for s in _signal_decision_ranking(conn)])
    # Exit ladder vs hold-to-resolution counterfactual.
    from .counterfactual import exit_vs_hold
    cf = exit_vs_hold(conn, log_ledger=False)
    cs = cf["summary"]
    body += "<h2>Exit ladder vs hold-to-resolution (counterfactual)</h2>"
    measured = (cs["measured_from_verified_final"] + cs["measured_from_exchange_resolution"])
    if measured:
        cmp_txt = (f"Realized ${cs['realized_pnl_total']:.2f} vs hold ${cs['hold_pnl_total']:.2f} "
                   f"(delta ${cs['delta_total']:.2f})")
    else:
        # 0 measured rows means the hold side is UNMEASURED, not $0.00. Printing
        # "$0.00 (delta $0.00)" next to a realized loss reads as "holding would
        # have broken even", which is the opposite of what the data says.
        cmp_txt = (f"Hold side not yet measurable (0 of {cs['exit_trades']} exits have a verified "
                   f"final or exchange resolution), so no exit-vs-hold delta is claimed")
    body += (f"<p>Exit-closed positions: {cs['exit_trades']} · measured from a verified final: "
             f"{cs['measured_from_verified_final']} · measured from an exchange resolution: "
             f"{cs['measured_from_exchange_resolution']} · pending: {cs['pending_verified_final']} · "
             f"unresolvable: {cs['unresolvable']}. {cmp_txt}; verdicts stay provisional "
             f"below n={cs['min_n_for_verdict']}. Unresolved positions are never back-filled.</p>")
    body += _table(["Exit rule", "n", "from final", "from resolution", "Realized $", "Hold $", "Delta $", "Verdict"],
                   [[b["rule"], b["n"], b["from_verified_final"], b["from_exchange_resolution"],
                     b["realized_pnl"], b["hold_pnl"], b["delta"], b["verdict"]]
                    for b in cf["by_rule"].values()])
    body += "<p>Full report: <code>reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md</code> · rankings: <code>reports/RANKINGS.md</code> · questions: <code>reports/OPEN_QUESTIONS.md</code>.</p>"
    written["trades.html"] = _page("Trade Analysis", body)

    # slate with price USD + seconds
    from .reports import _seconds_to_close
    mkts = rows(conn, "SELECT * FROM markets ORDER BY game_id, ticker")
    body = "<h1>Daily slate — price USD & seconds to close</h1>"
    body += _table(["Ticker", "Game", "Kind", "Mid $", "Last $", "Secs to close", "Source"],
                   [[m["ticker"], m["game_id"], m["market_kind"], m["yes_mid"], m["last_price"],
                     _seconds_to_close(conn, m["ticker"], m["close_time"]), m["source"]] for m in mkts])
    written["slate.html"] = _page("Daily Slate", body, surface="projection")

    # injuries with revision + retrieval banner
    latest = conn.execute("SELECT MAX(report_time) r, MAX(retrieved_at) t FROM injuries").fetchone()
    banner = (f'<div class="banner warn">Latest injury-report revision: <strong>{html.escape(str(latest["r"]))}</strong> · '
              f'Retrieved: <strong>{time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(latest["t"])) if latest["t"] else "—"}</strong>'
              f" · Every stored PDF/report carries its timestamp; consecutive reports are diffed below.</div>")
    injs = rows(conn, "SELECT * FROM injuries ORDER BY retrieved_at DESC LIMIT 50")
    body = "<h1>Injuries</h1>" + _table(["League", "Team", "Player", "Status", "Reason", "Report (revision) time", "Retrieved"],
                                      [[i["league"], i["team"], i["player"], i["status"], i["reason"], i["report_time"],
                                        time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(i["retrieved_at"])) if i["retrieved_at"] else "—"] for i in injs])
    diffs = rows(conn, "SELECT * FROM injury_diffs ORDER BY id DESC LIMIT 30")
    body += "<h2>Status changes (diffs)</h2>" + _table(["Player", "Team", "From", "To", "Revision time"],
                                                      [[d["player"], d["team"], d["from_status"], d["to_status"], d["revision_time"]] for d in diffs])
    written["injuries.html"] = _page("Injuries", body, surface="projection", extra_banner=banner)

    # weather page
    body = "<h1>Weather markets</h1>"
    revs = rows(conn, "SELECT * FROM weather_revisions ORDER BY ts DESC LIMIT 30")
    body += _table(["Ticker", "Forecast", "Source", "When"], [[r["ticker"], r["forecast_value"], r["source"],
                                                              time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(r["ts"]))] for r in revs])
    body += "<p>Event-study detail (Δprice per forecast revision): <code>reports/WEATHER_RESEARCH.md</code></p>"
    written["weather.html"] = _page("Weather", body, surface="projection")

    # limitations page mirrors report
    lims = rows(conn, "SELECT * FROM limitations_log ORDER BY id DESC LIMIT 50")
    body = "<h1>Limitations (manual review)</h1>" + _table(
        ["Area", "Issue", "Impact", "Workaround", "Status"],
        [[l["area"], l["issue"], l["impact"], l["workaround"], l["status"]] for l in lims])
    written["limitations.html"] = _page("Limitations", body, surface="projection")

    for fname, text in written.items():
        (out_dir / fname).write_text(text, encoding="utf-8")
    (out_dir / "dashboard_data.json").write_text(json.dumps(
        {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "signals": len(signals), "bets": len(bets), "trades": len(trades),
         "latest_sims": [{k: s[k] for k in ("game_id", "estimator_a_home_win", "estimator_b_home_win", "disagreement", "final_home_win")} for s in sims[:10]]},
        indent=2), encoding="utf-8")
    return {k: (out_dir / k).as_posix() for k in written}
