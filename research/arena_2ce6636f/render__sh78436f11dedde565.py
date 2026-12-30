"""Render isolated, static research publications from an offline snapshot."""
from __future__ import annotations

import argparse
import html
import json
import re
from collections import Counter
from pathlib import Path

try:
    from .engine__sh78436f11dedde565 import BROWSER, ROOT, SNAPSHOT, build_snapshot, json_text, write
    from .model__sh78436f11dedde565 import PROP_STRATEGY, STRATEGY, digest, independent, prop_form
except ImportError:
    from engine__sh78436f11dedde565 import BROWSER, ROOT, SNAPSHOT, build_snapshot, json_text, write
    from model__sh78436f11dedde565 import PROP_STRATEGY, STRATEGY, digest, independent, prop_form

DOCS = ROOT / "docs" / "arena_2ce6636f"
UNIVERSE = ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball", "Weather", "Culture", "Crypto", "Elections/Politics", "Tech/Science", "Mentions", "Economics", "Commodities", "Finance", "Companies", "Perps", "Invest", "Other")


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def usd(value):
    return "—" if value is None else f"${value:,.2f}"


def percent(value):
    return "—" if value is None else f"{value:.1%}"


def link(value, label=None):
    return f'<a href="{esc(value)}" target="_blank" rel="noopener">{esc(label or value)}</a>' if value else "—"


def compact_market(market):
    keys = ("ticker", "event_ticker", "title", "category", "market_kind", "event_date", "yes_bid", "yes_ask", "yes_mid", "last_price", "spread", "two_sided", "open_interest", "volume", "seconds_to_close", "seconds_to_event", "close_time", "occurrence_datetime", "status", "retrieved_at", "capture_precision", "source", "source_url")
    return {key: market.get(key) for key in keys}


def build_public(snapshot):
    markets = snapshot.get("markets", [])
    browser = snapshot.get("browser", {})
    by_ticker = {m["ticker"]: m for m in markets}
    browser_tickers = {m["ticker"] for m in browser.get("markets", [])}
    counts = Counter(m.get("category") or "Other" for m in markets)
    kinds = Counter(m.get("market_kind") or "event" for m in markets)
    def rank(m):
        return (-(m.get("open_interest") or 0), -(m.get("volume") or 0), m.get("ticker", ""))
    selected = {t: by_ticker[t] for t in browser_tickers if t in by_ticker}
    for cat in UNIVERSE:
        if cat == "NBA":
            for kind in ("full_game", "player_prop"):
                for m in sorted((m for m in markets if m.get("category") == cat and m.get("market_kind") == kind and m.get("event_date") == snapshot.get("date")), key=rank)[:12]:
                    selected[m["ticker"]] = m
        else:
            for m in sorted((m for m in markets if m.get("category") == cat and m.get("event_date") == snapshot.get("date")), key=rank)[:4]:
                selected[m["ticker"]] = m
    for t in snapshot.get("trades", []):
        if t.get("ticker") in by_ticker: selected[t["ticker"]] = by_ticker[t["ticker"]]
    selected = sorted(selected.values(), key=lambda m: (m.get("ticker") not in browser_tickers, m.get("category", ""), m.get("market_kind", ""), rank(m)))
    signals = snapshot.get("signals", [])
    bets = [s for s in signals if s.get("decision") == "BET"]
    rejects = [s for s in signals if s.get("decision") != "BET"]
    noteworthy = (bets[:15] + rejects[:20])
    seen = set(); chosen_signals = []
    for s in noteworthy:
        if s.get("id") not in seen:
            seen.add(s.get("id")); chosen_signals.append(s)
    moves = snapshot.get("moves", [])[:20]
    players = []
    for p in browser.get("players", []):
        rows = [m for m in browser.get("markets", []) if (p.get("name") or "").casefold() in (m.get("title") or "").casefold()]
        lines = {}
        for m in rows:
            match = re.search(r"(\d+)\+\s+points", m.get("title") or "", re.I)
            if match:
                line = int(match.group(1)); eligible = [r for r in p.get("last10", []) if not m.get("event_date") or r.get("date", "9999") < m["event_date"]]
                form = prop_form(eligible, line)
                if form: lines[str(line)] = {"ticker": m["ticker"], "form": form, "source_url": m.get("source_url")}
        if not lines and p.get("line") is not None:
            form = prop_form(p.get("last10", []), p["line"])
            if form: lines[str(p["line"])] = {"form": form}
        players.append({**p, "lines": lines})
    trades = snapshot.get("trades", [])
    portfolio = snapshot.get("portfolio", [])
    stats={s.get("team"):s for s in browser.get("stats", [])}
    projections=[]
    if 'Dallas Mavericks' in stats and 'Phoenix Suns' in stats:
        p=independent(stats['Dallas Mavericks'],stats['Phoenix Suns'],'NBA')
        if p:
            projections.append({'event':'Phoenix Suns at Dallas Mavericks','event_ticker':'KXNBAGAME-26DEC26PHXDAL','home':'Dallas Mavericks','away':'Phoenix Suns','model':p,'executable':False,'label':'browser-transcribed official stats; no HCA applied; illustrative only','source_urls':stats['Dallas Mavericks'].get('source_urls',[])})
    return {"session": snapshot.get("session"), "date": snapshot.get("date"), "generated_at": snapshot.get("generated_at"), "strategy": STRATEGY, "prop_strategy": PROP_STRATEGY,
            "summary": snapshot.get("summary", {}), "market_counts": {c: counts.get(c, 0) for c in UNIVERSE}, "market_kinds": dict(kinds), "displayed_market_count": len(selected),
            "markets": [compact_market(m) for m in selected], "trades": trades, "signals": chosen_signals, "signal_counts": {"displayed": len(chosen_signals), "available": len(signals), "bet": len(bets), "reject": len(rejects)},
            "moves": moves, "portfolio": portfolio, "ticks": snapshot.get("ticks", {}), "ingestions": snapshot.get("ingestions", []), "db_sha256": snapshot.get("db_sha256"),
            "browser_window": browser.get("retrieval_window_utc", []), "official_sources": browser.get("official_sources", []), "stats": browser.get("stats", []), "schedule": browser.get("schedule", []),
            "official_finals": browser.get("official_finals", []), "projections": projections, "players": players, "injury": browser.get("injury", {}), "weather": browser.get("weather", {}), "crypto": browser.get("crypto", {}), "exchange": browser.get("exchange", {}), "limitations": snapshot.get("limitations", []), "session_ledger": snapshot.get("session_ledger", {}), "session_runtime": snapshot.get("session_runtime", {})}


def market_table(markets):
    if not markets: return "<p>No matching records.</p>"
    rows = []
    for m in markets:
        badge = "browser" if m.get("source") == "browser_verified_kalshi_demo" else "canonical"
        rows.append(f'<tr data-category="{esc(m.get("category"))}" data-kind="{esc(m.get("market_kind"))}" data-origin="{badge}"><td><strong>{esc(m.get("title"))}</strong><br><small>{esc(m.get("ticker"))}</small></td><td>{esc(m.get("category"))}<br><small>{esc(m.get("market_kind"))}</small></td><td>{usd(m.get("yes_bid"))} / {usd(m.get("yes_ask"))}<br><small>spread {usd(m.get("spread"))}</small></td><td>{esc(m.get("open_interest") if m.get("open_interest") is not None else "—")}</td><td>{esc(m.get("seconds_to_close") if m.get("seconds_to_close") is not None else "—")}s<br><small>{esc(m.get("retrieved_at"))}</small></td><td>{badge}<br>{link(m.get("source_url"), "market data")}</td></tr>')
    return '<div class="scroll"><table><thead><tr><th>Market</th><th>Category / kind</th><th>Bid / ask (USD)</th><th>Open interest</th><th>Seconds to close at capture</th><th>Origin / source</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"


def trade_table(trades):
    if not trades: return "<p>No local trade records.</p>"
    rows = []
    for t in trades:
        rows.append(f'<tr><td><strong>{esc(t.get("ticker"))}</strong><br><small>{esc(t.get("client_order_id"))}</small></td><td>{esc(t.get("status"))}<br><small>{esc(t.get("placed_iso"))}</small></td><td>{esc(t.get("contracts"))} × {usd(t.get("price_usd"))}<br><small>{esc(t.get("units"))}u · {esc(t.get("passed_gates"))}/{esc(t.get("gate_count"))} gates</small></td><td>{usd(t.get("pnl_usd"))}<br><small>{percent(t.get("recorded_roi"))} recorded ROI</small></td><td>{esc(t.get("outcome") or "unresolved")}<br><small>fill: {esc(t.get("fill_verification"))}</small></td><td>{esc(t.get("exit_reason") or "—")}<br>{link(t.get("source_url"), "canonical DB")}</td></tr>')
    return '<div class="scroll"><table><thead><tr><th>Canonical record / client ID</th><th>Local status / time</th><th>Size / gates</th><th>Recorded P&amp;L / ROI</th><th>Outcome / fill</th><th>Exit / source</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"


def signal_table(signals):
    if not signals: return "<p>No canonical signals available.</p>"
    rows = []
    for s in signals:
        gates = ", ".join(g["name"] for g in s.get("gates", []) if not g.get("passed")) or "none"
        rows.append(f'<tr><td>{esc(s.get("ticker"))}<br><small>{esc(s.get("at"))}</small></td><td><strong>{esc(s.get("decision"))}</strong><br><small>{esc(s.get("passed_gates"))}/{esc(s.get("gate_count"))}</small></td><td>{percent(s.get("model_prob"))} / {percent(s.get("market_prob"))}<br><small>EV {usd(s.get("ev_per_contract"))}</small></td><td>{esc(gates)}</td><td>{esc(s.get("decision_reason"))}</td></tr>')
    return '<div class="scroll"><table><thead><tr><th>Canonical signal</th><th>Decision / gates</th><th>Model / market / EV</th><th>Failed gates</th><th>Reason</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"


def player_table(players):
    if not players: return "<p>No browser player observations.</p>"
    rows = []
    for p in players:
        line = "; ".join(f'{k}+ {v["form"]["hits"]}/10' for k, v in p.get("lines", {}).items()) or "—"
        rows.append(f'<tr><td><strong>{esc(p.get("name"))}</strong><br><small>{esc(p.get("team"))}</small></td><td>{esc(p.get("current", {}).get("ppg"))} PPG / {esc(p.get("current", {}).get("games"))} GP</td><td>{esc(line)}<br><small>inclusive ≥ line; observational</small></td><td>{esc(", ".join(str(r.get("value")) for r in p.get("last10", [])))}</td><td>{link(p.get("source_url"), "game logs")}<br>{link(p.get("career_url"), "career")}</td></tr>')
    return '<div class="scroll"><table><thead><tr><th>Player</th><th>Current season</th><th>Form / 9-of-10 screen</th><th>Recent points, newest first</th><th>Official NBA</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"


def projection_table(projections):
    if not projections: return '<p>No unadjusted full-game illustration available.</p>'
    rows=[]
    for p in projections:
        model=p.get('model',{}); sources=' · '.join(link(u,'official stats') for u in p.get('source_urls',[]))
        rows.append(f'<tr><td><strong>{esc(p.get("event"))}</strong><br><small>{esc(p.get("label"))}</small></td><td>{percent(model.get("estimator_a"))} / {percent(model.get("estimator_b"))}<br><small>home-side probabilities</small></td><td>{percent(model.get("disagreement"))}<br><small>headline confidence</small></td><td>{percent(model.get("blend"))}<br><small>equal blend; HCA unpinned</small></td><td>{sources}</td></tr>')
    return '<div class="scroll"><table><thead><tr><th>Illustration</th><th>A / B</th><th>Disagreement</th><th>Blend</th><th>Sources</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'


def render_html(data):
    summary = data.get("summary", {})
    runtime=data.get('session_runtime',{}); runtime_auth=runtime.get('auth',{}); runtime_issues=', '.join(f'{k}: {v}' for k,v in sorted(runtime.get('issues',{}).items(),key=lambda x:(-x[1],x[0]))[:3]) or 'none'
    counts = data.get("market_counts", {})
    category_cards = "".join(f'<div class="mini"><strong>{esc(k)}</strong><span>{counts.get(k, 0):,}</span></div>' for k in UNIVERSE)
    sources = "".join(f'<li>{link(s.get("url"), s.get("name"))}{" — " + esc(s.get("result")) if s.get("result") else ""}</li>' for s in data.get("official_sources", []))
    limitations = "".join(f'<li>{esc(x)}</li>' for x in data.get("limitations", []))
    injury = data.get("injury", {})
    injury_rows = "".join(f'<li><strong>{esc(x.get("player"))}</strong> — {esc(x.get("team"))}, {esc(x.get("status"))}; {esc(x.get("reason"))} ({esc(x.get("matchup"))})</li>' for x in injury.get("selected", []))
    weather = data.get("weather", {}); crypto = data.get("crypto", {})
    moves = "".join(f'<li><strong>{esc(m.get("ticker"))}</strong>: {usd(m.get("from_price"))} → {usd(m.get("to_price"))} ({usd(m.get("move_usd"))}); {esc(m.get("causation"))} — {link(m.get("news_urls", [None])[0], "official context")}</li>' for m in data.get("moves", []))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><title>SaveHumanity · Isolated evidence dashboard</title><style>
:root{{--bg:#0b1220;--panel:#121d31;--muted:#9fb1cc;--text:#edf4ff;--accent:#62e4ba;--line:#263752;--warn:#ffc56f}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}}a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}header{{padding:42px 6vw 28px;background:linear-gradient(130deg,#142b42,#111b2d 70%);border-bottom:1px solid var(--line)}}h1{{font-size:clamp(30px,5vw,48px);margin:0 0 8px}}h2{{margin:0 0 14px;font-size:25px}}h3{{margin-top:0}}p{{margin:8px 0 15px}}small,.muted{{color:var(--muted)}}nav{{display:flex;flex-wrap:wrap;gap:10px 18px;margin-top:20px}}main{{max-width:1440px;margin:auto;padding:28px 6vw 70px}}section{{margin:0 0 26px;padding:22px;background:var(--panel);border:1px solid var(--line);border-radius:14px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}.mini{{background:#172740;border:1px solid var(--line);padding:12px;border-radius:8px}}.mini strong{{display:block;color:var(--muted);font-size:13px}}.mini span{{font-size:23px;color:var(--accent)}}.warning{{color:var(--warn)}}.scroll{{overflow:auto}}table{{width:100%;border-collapse:collapse;min-width:760px;text-align:left}}th,td{{padding:10px;border-bottom:1px solid var(--line);vertical-align:top}}th{{color:var(--muted);font-size:13px}}td{{font-size:14px}}tr:hover{{background:#182944}}.controls{{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px}}select,input{{background:#172740;color:var(--text);border:1px solid var(--line);border-radius:6px;padding:8px}}li{{margin:6px 0}}.badge{{display:inline-block;color:var(--warn);border:1px solid var(--warn);border-radius:20px;padding:3px 10px;font-size:13px}}footer{{color:var(--muted);margin-top:28px}}@media(max-width:680px){{header{{padding:28px 4vw}}main{{padding:18px 4vw}}section{{padding:14px}}}}</style></head><body><header><span class="badge">DEMO ONLY · ISOLATED BRANCH EVIDENCE</span><h1>SaveHumanity / research dashboard</h1><p>Daily slate and trade analysis · {esc(data.get("date"))} · generated {esc(data.get("generated_at"))}</p><p class="warning">Projections are separate from bets. Historical canonical records are not this session’s fills. No real-money trading.</p><nav><a href="#slate">Slate</a><a href="#projections">Projections</a><a href="#trades">Canonical trades</a><a href="#signals">Signals</a><a href="#moves">Moves / news</a><a href="#sources">Sources &amp; limitations</a><a href="daily_slate__sh78436f11dedde565.json">Compact JSON</a><a href="trade_analysis__sh78436f11dedde565.md">Trade report</a></nav></header><main>
<section><h2>Evidence summary</h2><div class="grid"><div class="mini"><strong>Canonical trade records</strong><span>{summary.get("canonical_trade_records", 0)}</span></div><div class="mini"><strong>Canonical closed locally</strong><span>{summary.get("canonical_closed_local", 0)}</span></div><div class="mini"><strong>Recorded P&amp;L (unverified)</strong><span>{usd(summary.get("canonical_recorded_pnl", 0))}</span></div><div class="mini"><strong>Session orders</strong><span>{summary.get("session_orders", 0)}</span></div><div class="mini"><strong>Session verified fills</strong><span>{summary.get("session_verified_fills", 0)}</span></div><div class="mini"><strong>Snapshot market rows</strong><span>{summary.get("market_rows", 0):,}</span></div></div><p>Canonical database SHA-256: <code>{esc(data.get("db_sha256"))}</code>. Browser capture: {esc(" → ".join(data.get("browser_window", [])))}. Browser quotes are selective transcriptions; not executable provenance.</p><p>Isolated runtime: auth <strong>{esc(runtime_auth.get('status','not_requested'))}</strong>; ledger entries <strong>{esc(data.get('session_ledger',{}).get('count',0))}</strong>; isolated public markets <strong>{esc(runtime.get('isolated_markets',0))}</strong>; player attempts <strong>{esc(runtime.get('isolated_player_attempts',0))}</strong> / with logs <strong>{esc(runtime.get('isolated_players_with_logs',0))}</strong>; issue records <strong>{esc(runtime.get('issue_total',0))}</strong> (top: {esc(runtime_issues)}).</p></section>
<section id="slate"><h2>Daily slate / cross-category rankings</h2><p>Showing {data.get("displayed_market_count", 0)} selected rows from {summary.get("market_rows", 0):,}; browser rows first, then canonical rows ranked by open interest / volume. Counts below include the stored snapshot, not a claim of live availability. Dollar quotes and seconds to close are from the recorded capture, not a live countdown.</p><div class="grid">{category_cards}</div><div class="controls"><input id="search" type="search" placeholder="Filter ticker or title" aria-label="Filter ticker or title"><select id="category" aria-label="Filter category"><option value="">All categories</option>{''.join(f'<option>{esc(k)}</option>' for k in UNIVERSE)}</select><select id="kind" aria-label="Filter market kind"><option value="">All kinds</option><option value="full_game">Full game</option><option value="player_prop">Player prop</option><option value="event">Event</option><option value="game_market">Game market</option></select><select id="origin" aria-label="Filter origin"><option value="">All origins</option><option value="browser">Browser capture</option><option value="canonical">Canonical snapshot</option></select></div>{market_table(data.get("markets", []))}</section>
<section id="projections"><h2>Projections / player observations</h2><p>NBA full-game is the only executable universe. Independent formulas A/B use official team tables and measured home-court advantage from ≥30 verified finals. NFL, NCAA, and player props are observation-only until separately verified. Player 9-of-10 is an inclusive screen, not a calibrated probability. No joint parlay probability is claimed without measured ρ.</p>{projection_table(data.get("projections", []))}{player_table(data.get("players", []))}<h3>Weather / crypto context</h3><p>Weather: NWS New York grid forecast high <strong>{esc(weather.get("forecast_high_f"))}°F</strong> for {esc(weather.get("forecast_date"))}; Kalshi settlement is The Weather Company / CLINYC, not NWS. Example: {esc(weather.get("weather_example", {}).get("ticker"))}, bid {usd(weather.get("weather_example", {}).get("yes_bid"))} / ask {usd(weather.get("weather_example", {}).get("yes_ask"))}. {link(weather.get("nws_forecast"), "NWS forecast")} · {link(weather.get("market_url"), "demo market")}</p><p>Crypto: {esc(crypto.get("settlement"))}. Example {esc(crypto.get("example", {}).get("ticker"))}: bid {usd(crypto.get("example", {}).get("yes_bid"))} / ask {usd(crypto.get("example", {}).get("yes_ask"))}. {link(crypto.get("market_url"), "demo market")}</p></section>
<section id="trades"><h2>Canonical trades (not session orders)</h2><p>These are checked-in historical records. An acknowledgment is not a fill; recorded P&amp;L and local closed status are not independently reconciled. The strategy shown in those records is not the isolated strategy.</p>{trade_table(data.get("trades", []))}</section>
<section id="signals"><h2>Canonical signals / rejections</h2><p>{data.get("signal_counts", {}).get("available", 0)} historical signals in the snapshot; {data.get("signal_counts", {}).get("bet", 0)} BET and {data.get("signal_counts", {}).get("reject", 0)} REJECT. Displaying {data.get("signal_counts", {}).get("displayed", 0)} selected records, not current session recommendations.</p>{signal_table(data.get("signals", []))}</section>
<section id="moves"><h2>Price moves and news context</h2><p>Moves ≥$0.10 from the canonical history are shown; links are context, not proven causation. Boundary quotes can be absent liquidity and are explicitly flagged in compact data.</p><ul>{moves}</ul></section>
<section id="sources"><h2>Official sources, injuries and limitations</h2><p>NBA injury revision {esc(injury.get("revision_time"))}; browser retrieval {esc(injury.get("retrieved_at"))}. {link(injury.get("url"), "Official injury PDF")} · {link(injury.get("index_url"), "revision index")}</p><ul>{injury_rows}</ul><h3>Official source links</h3><ul>{sources}</ul><h3>Limitations and unverified items</h3><ul>{limitations}</ul><p>Isolated strategy: <code>{esc(data.get("strategy"))}</code> · Player screen: <code>{esc(data.get("prop_strategy"))}</code>.</p></section><footer>SaveHumanity · isolated branch <code>arena/2ce6636f-savehumanity</code> · <a href="https://github.com/bendiggity33-byte/SaveHumanity/issues/104">claim #104</a> · <a href="https://github.com/bendiggity33-byte/SaveHumanity/issues/25">coordination #25</a></footer></main><script>const search=document.querySelector('#search'),category=document.querySelector('#category'),kind=document.querySelector('#kind'),origin=document.querySelector('#origin');function filter(){{const q=search.value.toLowerCase();for(const row of document.querySelectorAll('#slate tbody tr')){{row.hidden=!!((q&&!row.textContent.toLowerCase().includes(q))||(category.value&&row.dataset.category!==category.value)||(kind.value&&row.dataset.kind!==kind.value)||(origin.value&&row.dataset.origin!==origin.value));}}}}for(const el of [search,category,kind,origin])el.addEventListener('input',filter);</script></body></html>'''


def render_report(data):
    summary = data.get("summary", {})
    lines = ["# Trade Analysis & Strategy Research — isolated evidence", "", f"Date: `{data.get('date')}`; generated `{data.get('generated_at')}`. Session: `{data.get('session')}`.", "", "> DEMO ONLY. Projections, canonical historical records and session fills are separate. No real-money trading.", "", "## Executive evidence", "", f"- Canonical local records: **{summary.get('canonical_trade_records', 0)}**; locally closed: **{summary.get('canonical_closed_local', 0)}**; recorded P&L: **{usd(summary.get('canonical_recorded_pnl', 0))}** (not independently reconciled).", f"- Session order attempts: **{summary.get('session_orders', 0)}**; session verified fills: **{summary.get('session_verified_fills', 0)}**.", f"- Snapshot markets: **{summary.get('market_rows', 0):,}**; compact dashboard displays **{data.get('displayed_market_count', 0)}** selected rows. Browser capture: `{data.get('browser_window')}`.", f"- Canonical DB SHA-256: `{data.get('db_sha256')}` (read-only).", "", "## Isolated strategy", "", f"`{data.get('strategy')}`: NBA full-game only; 10 gates, trade at ≥75% (8/10 minimum), hard PROVENANCE and RISK, edge/EV ≥$0.03, disagreement ≤0.15, spread ≤$0.06, OI ≥50, max 1 unit/trade and 20 units/day, event exposure ≤20%, 1 unit = 1% bankroll. 7% fee and NBA SD=12 are assumptions, not verified constants.", "", "A uses official traditional/opponent points; B uses official advanced pace/offense/defense Monte Carlo. Disagreement is the headline confidence; equal blend underneath. HCA is unavailable below 30 verified official final samples. NFL/NCAA and other categories remain observational until independently verified.", "", "## Canonical historical trade records", "", "| Ticker | Local status | Contracts × entry | Units | Gates | Recorded P&L | Recorded ROI | Fill verification |", "|---|---|---:|---:|---:|---:|---:|---|"]
    for t in data.get("trades", []):
        lines.append(f"| `{t.get('ticker')}` | {t.get('status')} | {t.get('contracts')} × {usd(t.get('price_usd'))} | {t.get('units')} | {t.get('passed_gates')}/{t.get('gate_count')} | {usd(t.get('pnl_usd'))} | {percent(t.get('recorded_roi'))} | {t.get('fill_verification')} |")
    lines.extend(["", "## ROI by event type", "", "| Event type | Local closed | Recorded P&L | Independently verified fills |", "|---|---:|---:|---:|"])
    cats = sorted({t.get("category") or "Other" for t in data.get("trades", [])})
    for cat in cats:
        trades = [t for t in data.get("trades", []) if (t.get("category") or "Other") == cat]
        closed = [t for t in trades if t.get("status") in ("closed", "settled")]
        lines.append(f"| {cat} | {len(closed)} | {usd(sum(t.get('pnl_usd') or 0 for t in closed))} | 0 (not checked in session) |")
    if not cats: lines.append("| — | 0 | — | 0 |")
    lines.extend(["", "## Full-game illustration (not executable)", ""])
    for p in data.get('projections', []):
        model=p.get('model',{}); lines.append(f"- {p.get('event')}: home-side A={percent(model.get('estimator_a'))}, B={percent(model.get('estimator_b'))}, disagreement={percent(model.get('disagreement'))}, equal blend={percent(model.get('blend'))}. {p.get('label')}.")
    lines.extend(["", "## Player screen / daily parlay", "", "`9 of last 10` means ≥9 of 10, inclusive `≥` for plus-point markets. These are browser-transcribed official NBA observations, not executable bets or calibrated probabilities. No measured ρ means no joint parlay probability; naive product is not a claim.", "", "| Player | Line | Hits / 10 | Official logs |", "|---|---:|---:|---|"])
    for p in data.get("players", []):
        for line, v in p.get("lines", {}).items():
            lines.append(f"| {p.get('name')} | {line}+ | {v['form']['hits']}/10 | [NBA]({p.get('source_url')}) |")
    lines.extend(["", "## Price / time, news and weather", "", "Dollar quotes and seconds to close are measured at capture; a zero-size boundary is not a tradable quote. Canonical moves are not causal evidence; links are context only. The NWS grid forecast is independent context, not Kalshi’s The Weather Company CLINYC settlement source.", "", "## Isolated runtime", ""])
    runtime=data.get('session_runtime',{}); top=', '.join(f'{k}={v}' for k,v in sorted(runtime.get('issues',{}).items(),key=lambda x:(-x[1],x[0]))[:3]) or 'none'; lines.append(f"- Auth: `{runtime.get('auth',{}).get('status','not_requested')}`; isolated public markets: {runtime.get('isolated_markets',0)}; player attempts/with logs: {runtime.get('isolated_player_attempts',0)}/{runtime.get('isolated_players_with_logs',0)}; issue records: {runtime.get('issue_total',0)} (top: {top}); ledger entries: {data.get('session_ledger',{}).get('count',0)}.")
    lines.extend(["", "## Limitations / next verification", ""])
    lines.extend(f"- {x}" for x in data.get("limitations", []))
    lines.extend(["", "## Source links", ""])
    lines.extend(f"- [{s.get('name')}]({s.get('url')})" for s in data.get("official_sources", []))
    lines.extend(["", "Coordination: [claim #104](https://github.com/bendiggity33-byte/SaveHumanity/issues/104) · [board #25](https://github.com/bendiggity33-byte/SaveHumanity/issues/25).", ""])
    return "\n".join(lines)


def render(snapshot, output=DOCS):
    data = build_public(snapshot); output = Path(output); output.mkdir(parents=True, exist_ok=True)
    write(output / "daily_slate__sh78436f11dedde565.json", data)
    (output / "index.html").write_text(render_html(data), encoding="utf-8")
    (output / "trade_analysis__sh78436f11dedde565.md").write_text(render_report(data), encoding="utf-8")
    return data


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--snapshot", type=Path); p.add_argument("--date"); p.add_argument("--output", type=Path, default=DOCS); args = p.parse_args(argv)
    snapshot = json.loads(args.snapshot.read_text()) if args.snapshot else build_snapshot(date=args.date)
    data = render(snapshot, args.output); print(json.dumps({"date":data["date"],"markets":data["displayed_market_count"],"trades":len(data["trades"]),"output":str(args.output)})); return 0


if __name__ == "__main__": raise SystemExit(main())
