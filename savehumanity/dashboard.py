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
        ("weather.html", "Weather"), ("roi.html", "Signal ROI"),
        ("integrity.html", "Data Integrity"),
        ("limitations.html", "Limitations")])
    banner = ""
    if surface == "projection":
        banner = '<div class="banner proj">PROJECTION SURFACE — safe to publish. Model output only; nothing here is a bet recommendation.</div>'
    elif surface == "bet":
        banner = '<div class="banner bet">BET SURFACE — gated. Only signals passing ≥75% of 10 validation gates incl. hard gates appear here.</div>'
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><header><strong>SaveHumanity Research Dashboard</strong>"
            f"<div style='color:#8b949e;font-size:12px'>Kalshi DEMO research system · generated {stamp} UTC</div>"
            f"<nav>{nav}</nav></header><main>{banner}{extra_banner}{body}</main></body></html>")


class _RawHtml(str):
    """HTML built by this module (inline SVG) that must reach the page raw.

    Replaces a string-prefix test in _cell ('<svg'), which would have passed
    any DB-derived string beginning with those characters through unescaped.
    Only _sparkline_svg may construct this."""


def _sparkline_svg(conn, ticker, width=140, height=36, max_points=60):
    """Inline SVG price-vs-time sparkline for one ticker (no JS deps).

    Uses the last ``max_points`` price ticks (yes_mid, else last_price).
    Returns an escaped-free SVG string (values are numeric DB floats), or
    an em-dash when no usable ticks exist. Presentation only — the gated
    numbers in the adjacent columns remain the decision record.
    """
    try:
        ticks = rows(conn, "SELECT yes_bid, yes_ask, yes_mid, last_price FROM price_ticks WHERE ticker=? "
                           "ORDER BY ts DESC LIMIT ?", (ticker, max_points))
    except Exception:
        return "—"
    from .price_tracker import usable_yes_price as _uyp  # dead-book safe (sh_4b843912)
    pts = []
    for t in reversed(ticks):
        v, _src = _uyp(t["yes_bid"], t["yes_ask"], t["yes_mid"], t["last_price"])
        if v is not None:
            pts.append(float(v))
    if len(pts) < 2:
        return "—"
    lo, hi = min(pts), max(pts)
    span = (hi - lo) or 0.01
    coords = " ".join(f"{i * width / (len(pts) - 1):.1f},{height - 2 - (p - lo) / span * (height - 4):.1f}"
                      for i, p in enumerate(pts))
    return _RawHtml(f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'style="background:#161b22;border:1px solid #30363d;border-radius:4px" '
            f'aria-label="price vs time {html.escape(str(ticker))}">'
            f'<polyline fill="none" stroke="#58a6ff" stroke-width="1.5" points="{coords}"/></svg>')
def _move_ts(m):
    """Move rows carry their detection timestamp; default to now when absent."""
    return float(m["ts"]) if "ts" in m.keys() and m["ts"] is not None else time.time()


def _table(headers, data):
    if not data:
        return "<p><em>No rows.</em></p>"
    th = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    # Cells built by this module's own helpers (inline SVG sparklines, numeric
    # content only) are inserted raw; everything else is escaped.
    def _cell(c):
        # Only this module's own _RawHtml cells (inline SVG) pass through raw;
        # every other value — including one starting with '<svg' — is escaped.
        if isinstance(c, _RawHtml):
            return str(c)
        return html.escape(str(c))
    trs = "".join("<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in r) + "</tr>" for r in data)
    return f"<table><tr>{th}</tr>{trs}</table>"


def _latest_per(rows_desc: list[dict], key_fn, limit: int) -> list[dict]:
    """First row per key from a newest-first list (defect #188).

    Every pipeline cycle appends a fresh simulation/signal row per game, so
    a plain ``ORDER BY id DESC LIMIT 30`` repeats the same game once per
    cycle — the live Pages site showed 4 seed games repeated 7-13x. The
    dashboard is a *current-state* surface: it shows the latest row per
    game / per signal key only. Historical rows stay in the DB/report.
    """
    seen: set = set()
    out: list[dict] = []
    for r in rows_desc:
        k = key_fn(r)
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
        if len(out) >= limit:
            break
    return out


def generate_dashboard(conn, cfg: Config, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    # #188 fix: latest simulation per game only (null-game rows keyed by id).
    sims_all = rows(conn, "SELECT * FROM simulations ORDER BY id DESC LIMIT 1000")
    sims = _latest_per(sims_all, lambda s: s["game_id"] or f"__sim-{s['id']}", 30)
    # #188 fix: latest signal per (ticker, side, strategy) only. A newer
    # REJECT superseding an older BET is shown honestly on projections;
    # placed trades remain listed from the trades table on the bet surface.
    signals_all = rows(conn, "SELECT * FROM signals ORDER BY id DESC LIMIT 1000")
    signals = _latest_per(
        signals_all,
        lambda s: (s["ticker"], s["side"], s["strategy_id"]) if s["ticker"] else f"__sig-{s['id']}",
        100)
    total_signals = conn.execute("SELECT COUNT(*) n FROM signals").fetchone()["n"]
    signals_evaluated = total_signals  # name used by dashboard_data.json below (merge of #188 fix variants)
    total_sims = conn.execute("SELECT COUNT(*) n FROM simulations").fetchone()["n"]
    bets = [s for s in signals if s["decision"] == "BET"]
    projs = [s for s in signals if s["decision"] != "BET"]
    trades = rows(conn, "SELECT * FROM trades ORDER BY id DESC LIMIT 100")

    # index: disagreement headline FIRST, blend underneath (never the reverse)
    body = "<h1>Headline confidence = estimator disagreement</h1>"
    body += ("<p>The two independent estimators (A: points/pinned-HCA, B: player-rotation) publish their "
             "<strong>disagreement</strong> as the headline. The blended probability sits underneath it. "
             "A single blended rating is never the headline. "
             "<strong>Bases (2026-12-30):</strong> “Blend” is the independent pre-market A+B average "
             "(no market input — the probability calibration judges); “Final” is the "
             "market-anchored blend and is never presented as the model prediction.</p>")
    body += _table(["Game", "Disagreement (HEADLINE)", "Blend (underneath)", "Est A", "Est B", "Market", "Final (market-anchored)"],
                   [[s["game_id"], round(s["disagreement"], 3), round(s["blended_home_win"], 3),
                     round(s["estimator_a_home_win"], 3), round(s["estimator_b_home_win"], 3),
                     round(s["market_home_win"], 3) if s["market_home_win"] is not None else "—",
                     round(s["final_home_win"], 3)] for s in sims])
    body += (f"<p>Signals evaluated (raw, all cycles): {total_signals} · latest per signal shown: {len(signals)} · "
             f"gated bets (latest): {len(bets)} · demo trades placed: {len(trades)} · "
             f"simulations (all history): {total_sims} · latest per game shown: {len(sims)}. "
             "Real-money trading is disabled; Kalshi DEMO only.</p>")
    written["index.html"] = _page("SaveHumanity — Headline", body)
    written["projections.html"] = _page("Projections", "<h1>Projections</h1>" + _table(
        ["Signal", "Game", "Ticker", "Model p", "Price $", "Decision", "Reason"],
        [[s["id"], s["game_id"], s["ticker"], round(s["model_prob"], 3) if s["model_prob"] else "—",
          s["price_usd"], s["decision"], (s["decision_reason"] or "")[:120]] for s in projs]), surface="projection")
    written["bets.html"] = _page("Bets (gated)", "<h1>Gated bets</h1>" + _table(
        ["Signal", "Ticker", "Strategy", "Model p", "Price $", "Units", "Reason"],
        [[s["id"], s["ticker"], s["strategy_id"], round(s["model_prob"], 3) if s["model_prob"] else "—",
          s["price_usd"], s["units"], (s["decision_reason"] or "")[:140]] for s in bets]) +
        "<h2>Demo trades placed</h2>" + _table(
        ["ID", "Ticker", "Contracts", "Price $", "Units", "Status", "Outcome", "PnL $", "Settled stamp (UTC)"],
        [[t["id"], t["ticker"], t["contracts"], t["price_usd"], t["units"], t["status"], t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t["settled_at"])) if t.get("settled_at") else "awaiting verified final"] for t in trades]),
        surface="bet")

    # trades page = main focus: reuse report logic in miniature
    # #108 residual (shaff3a749): synthetic fixtures stay LISTED below
    # (marked †) but never enter settled/realized aggregates or counts.
    from .reports import is_synthetic_trade
    real_trades = [t for t in trades if not is_synthetic_trade(t)]
    synth_excluded = len(trades) - len(real_trades)
    settled = [t for t in real_trades if t["status"] == "settled"]
    exited = [t for t in real_trades if t["status"] == "closed"]
    realized = settled + exited  # both are realized cash (fix sh20e0bddf)
    # NET of fees (arena/0b42067a): legacy gross-stored rows are restated
    # via the shared helper so every surface reports the same realized PnL;
    # cost basis includes the taker fee actually charged to stake.
    from .trade_accounting import realized_row_economics

    def _net(t):
        e = realized_row_economics(t)
        return e["net_pnl_usd"] if e else (t["pnl_usd"] or 0)

    def _cost(t):
        e = realized_row_economics(t)
        return e["cost_incl_fees_usd"] if e else (t["contracts"] or 0) * (t["price_usd"] or 0)

    pnl = sum(_net(t) for t in settled)
    r_pnl = sum(_net(t) for t in realized)
    cost = sum(_cost(t) for t in settled)
    r_cost = sum(_cost(t) for t in realized)
    body = "<h1>Trade Analysis (main focus)</h1>"
    body += (f"<p>Settled: {len(settled)} · PnL ${pnl:.2f} · Exited: {len(exited)} · "
             f"Realized (settled+exited): ${r_pnl:.2f} · Realized ROI {(r_pnl/r_cost*100 if r_cost else 0):.1f}% · "
             f"Open/resting: {len(real_trades)-len(realized)} · "
             f"Synthetic fixtures excluded from aggregates: {synth_excluded} "
             f"(marked † in the table; counted in reports, never in PnL — #108)</p>")
    body += _table(["ID", "Ticker", "Price vs time", "Entry reasoning", "Exit reasoning", "Status", "Outcome", "PnL $", "Settled stamp (UTC)"],
                   [[t["id"], t["ticker"] + (" †" if is_synthetic_trade(t) else ""), _sparkline_svg(conn, t["ticker"]),
                     (t["entry_reason"] or "")[:160], (t["exit_reason"] or "open")[:160],
                     t["status"], t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—",
                     time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t["settled_at"])) if t.get("settled_at") else "awaiting verified final"]
                    for t in trades])
    body += "<p>Full report: <code>reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md</code> (rankings, correlations, lessons, weather).</p>"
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

    # data-integrity page: book quality + honest move counts (added 2026-12-25)
    tq = conn.execute(
        "SELECT COUNT(*) n,"
        " SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask THEN 1 ELSE 0 END) live,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask=0 THEN 1 ELSE 0 END) zero_zero,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask>=0.99 THEN 1 ELSE 0 END) zero_one"
        " FROM price_ticks").fetchone()
    body = "<h1>Data integrity — what the numbers are actually made of</h1>"
    body += ('<div class="banner warn">A price is a price only when the book was two-sided: '
             '<code>0 &lt; yes_bid &lt;= yes_ask &lt; 1</code>. Empty books (bid 0 / ask 0, or bid 0 / ask 100) '
             'are recorded as <em>no quote</em>, never averaged into $0.00 or $0.50.</div>')
    if tq["n"]:
        dead = tq["n"] - tq["live"]
        body += _table(["Tick store metric", "Ticks", "Share"], [
            ["Total ticks", tq["n"], "100.0%"],
            ["Live two-sided book", tq["live"], f"{tq['live'] / tq['n']:.1%}"],
            ["Empty book (bid 0 / ask 0)", tq["zero_zero"], f"{tq['zero_zero'] / tq['n']:.1%}"],
            ["Empty book (bid 0 / ask 100)", tq["zero_one"], f"{tq['zero_one'] / tq['n']:.1%}"],
            ["Dead-book ticks (no usable price)", dead, f"{dead / tq['n']:.1%}"],
        ])
    moves = rows(conn, "SELECT id, ts, ticker, from_price, to_price, move_usd, news_status FROM price_moves "
                       "ORDER BY id DESC LIMIT 50")
    if moves:
        from .price_tracker import classify_move
        body += "<h2>Logged >= $0.10 moves, audited</h2>"
        body += _table(["ID", "Ticker", "From $", "To $", "Move $", "Class", "News"], [
            [m["id"], m["ticker"], round(float(m["from_price"] or 0), 3), round(float(m["to_price"] or 0), 3),
             round(float(m["move_usd"] or 0), 3),
             (classify_move(conn, m["ticker"], float(m["from_price"] or 0), float(m["to_price"] or 0),
                            _move_ts(m))[0]),
             m["news_status"]] for m in moves])
        body += ("<p>Artifact classes (OPEN_BOOK_ARTIFACT / WARMUP / YOUNG_SERIES) are listing noise and are "
                 "excluded from event counts. Only REAL_MOVE rows belong in a news-attribution study.</p>")
    body += "<p>Full analysis: <code>reports/PRICE_TIME_RESEARCH.md</code>.</p>"
    # Signal ROI ranked by measured outcome (session arena/214a4f89). Read-only:
    # the same payload the markdown report is rendered from, so the dashboard and
    # reports/SIGNAL_ROI_RANKING.md can never tell different stories.
    roi_body = "<h1>Signal ROI — ranked by what actually settled</h1>"
    try:
        from .signal_roi import build as _roi_build
        roi = _roi_build(conn=conn)
        t = roi["totals"]
        import re as _re
        # Escape BEFORE the **bold** substitution. The old order escaped only
        # '&' (then patched entities back), so a literal '<' in the headline
        # would have reached the page raw. '*' is untouched by html.escape,
        # so legitimate output is unchanged.
        _headline_html = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>",
                                 html.escape(roi["headline"]))
        roi_body += f"<p style='font-size:15px'>{_headline_html}</p>"
        def _roi_txt(v, signed=True):
            if v is None:
                return "—"
            return f"{v * 100:+.1f}%" if signed else f"{v * 100:.1f}%"

        pnl_txt = "—" if t["pnl_usd"] is None else f"${t['pnl_usd']:+.2f}"
        staked_txt = "—" if t["staked_usd"] is None else f"${t['staked_usd']:,.2f}"
        roi_body += (f"<p>{t['resolved']} resolved · {t['pending']} pending · "
                     f"{t['excluded_synthetic']} synthetic excluded · "
                     f"net P&amp;L {pnl_txt} on {staked_txt} staked · "
                     f"ROI {_roi_txt(t['roi'])} · p={t['p_value']}</p>")
        roi_body += "<p>Rule: one contract at the recorded price, held to verified "
        roi_body += ("settlement, net of the published taker fee — identical for every row. "
                     "Full method and reproduction command: "
                     "<code>reports/SIGNAL_ROI_RANKING.md</code>.</p>")
        rows_ = roi["rankings"]["strategies"][:12]
        roi_body += "<h2>Strategies by ROI</h2>" + _table(
            ["Rank", "Strategy", "Signals", "W/L", "Win rate", "Net P&L $", "ROI", "Verdict"],
            [[r["rank"], r["group"], r["n"], f"{r['wins']}/{r['losses']}",
              "—" if r["win_rate"] is None else f"{r['win_rate'] * 100:.1f}%",
              "—" if r["pnl_usd"] is None else f"{r['pnl_usd']:+.2f}",
              "—" if r["roi"] is None else f"{r['roi'] * 100:+.1f}%", r["verdict"]]
             for r in rows_])
        roi_body += "<h2>Steps: does passing more gates pay?</h2>" + _table(
            ["Gates passed", "Signals", "Win rate", "Net P&L $", "ROI", "Verdict"],
            [[r["group"], r["n"],
              "—" if r["win_rate"] is None else f"{r['win_rate'] * 100:.1f}%",
              "—" if r["pnl_usd"] is None else f"{r['pnl_usd']:+.2f}",
              "—" if r["roi"] is None else f"{r['roi'] * 100:+.1f}%", r["verdict"]]
             for r in roi["rankings"]["by_gate_count"]])
        roi_body += "<h2>Best individual signals by ROI</h2>" + _table(
            ["Signal", "Ticker", "Entry $", "Outcome", "Net P&L $", "ROI"],
            [[s_["signal_id"], s_["ticker"], f"{s_['price_usd']:.2f}",
              "WIN" if s_["won"] else "LOSS", f"{s_['pnl_usd']:+.2f}",
              "—" if s_["roi"] is None else f"{s_['roi'] * 100:+.1f}%"]
             for s_ in roi["rankings"]["signals"][:12]])
        recs = (roi.get("recommendations") or [])[:6]
        if recs:
            roi_body += "<h2>Next experiments (auto-generated, nothing changed)</h2><ul>"
            for r in recs:
                roi_body += (f"<li><strong>{html.escape(r['rule'])}</strong> — "
                             f"{html.escape(r['finding'])} <em>Proposed:</em> "
                             f"{html.escape(r['proposal'])} "
                             f"<span style='color:#8b949e'>({html.escape(r['evidence_strength'])})</span></li>")
            roi_body += "</ul>"
        roi_body += ("<p class=note>Input fingerprint "
                     f"<code>{roi['reproduce']['input_fingerprint'][:16]}…</code>, result "
                     f"fingerprint <code>{roi['reproduce']['result_fingerprint'][:16]}…</code>. "
                     "Reproduce with <code>python3 -m savehumanity.signal_roi --verify</code>.</p>")
    except Exception as exc:  # never let a research page break the dashboard
        roi_body += f"<p>ROI ranking unavailable this cycle: {type(exc).__name__}: {exc}</p>"
    written["roi.html"] = _page("Signal ROI", roi_body, surface="projection")

    written["integrity.html"] = _page("Data Integrity", body, surface="projection")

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
         "signals": signals_evaluated, "bets": len(bets), "trades": len(trades),
         "latest_sims": [{k: s[k] for k in ("game_id", "estimator_a_home_win", "estimator_b_home_win", "disagreement", "final_home_win")} for s in sims[:10]]},
        indent=2), encoding="utf-8")
    return {k: (out_dir / k).as_posix() for k in written}
