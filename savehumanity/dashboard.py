# file-uid: 2ff8de10b4dac7a7 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Static dashboard generator (GitHub Pages-ready, no JS framework).

SURFACE SPLIT (hard requirement — never mixed):
  * PROJECTION surface (index.html): safe to publish now. Headline = estimator
    DISAGREEMENT. The blended probability appears underneath, labelled secondary.
    No bet buttons, no order sizes.
  * BET surface (bet.html): gated trades only — events that passed >=75% gates
    with no hard failure, with units/contracts/ledger hash. On sample/unverified
    data this page is a banner explaining why it is empty.
Other pages: trades.html (analysis tables), markets.html (price-time + jumps +
news links), weather.html, injuries.html (revision vs retrieval banner),
ledger.html (tamper-evidence + settlement stamps), limitations.html.
All dynamic text is HTML-escaped.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from .utils import uid_for_content

CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1419;color:#e6edf3}
header{background:#161b22;padding:14px 20px;border-bottom:1px solid #30363d}
nav a{color:#58a6ff;margin-right:16px;text-decoration:none} nav a:hover{text-decoration:underline}
main{max-width:1100px;margin:0 auto;padding:20px}
h1{font-size:26px} h2{font-size:19px;margin-top:28px} .sub{color:#8b949e}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:14px 16px;margin:12px 0}
.headline{font-size:20px;font-weight:700}.ok{color:#3fb950}.bad{color:#f85149}.warn{color:#d29922}
table{border-collapse:collapse;width:100%;font-size:13px} th,td{border:1px solid #30363d;padding:5px 7px;text-align:left}
th{background:#1c2531} code{background:#1f6feb22;padding:1px 4px;border-radius:3px}
.banner{border:1px solid #d29922;background:#3a2d10;border-radius:8px;padding:12px 14px;margin:12px 0}
footer{color:#8b949e;font-size:12px;padding:20px;text-align:center}
""".strip()


def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def _sparkline(ticks: list[dict], width: int = 520, height: int = 90) -> str:
    pts = [t for t in ticks if t.get("price_usd") is not None]
    if len(pts) < 2:
        return "<em>insufficient ticks</em>"
    prices = [p["price_usd"] for p in pts]
    lo, hi = min(prices), max(prices)
    span = (hi - lo) or 0.01
    coords = []
    for i, p in enumerate(prices):
        x = i * width / (len(prices) - 1)
        y = height - (p - lo) / span * (height - 8) - 4
        coords.append(f"{x:.1f},{y:.1f}")
    return (f'<svg width="{width}" height="{height}" style="background:#0d1117;border:1px solid #30363d">'
            f'<polyline fill="none" stroke="#58a6ff" stroke-width="2" points="{" ".join(coords)}"/>'
            f'<text x="6" y="14" fill="#8b949e" font-size="11">${hi:.2f} high</text>'
            f'<text x="6" y="{height-4}" fill="#8b949e" font-size="11">${lo:.2f} low</text></svg>')


def _page(title: str, body: str, nav_active: str = "") -> str:
    links = [("index.html", "Projection (safe)"), ("bet.html", "Bets (gated)"),
             ("trades.html", "Trade analysis"), ("markets.html", "Markets: price×time"),
             ("weather.html", "Weather"), ("injuries.html", "Injuries"), ("ledger.html", "Ledger")]
    parts = []
    for h, t in links:
        style = ' style="font-weight:700"' if h == nav_active else ""
        parts.append(f'<a href="{h}"{style}>{t}</a>')
    nav = " ".join(parts)
    return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{_e(title)} — SaveHumanity Research</title><style>{CSS}</style></head><body>"
            f"<header><nav>{nav}</nav></header><main>{body}</main>"
            "<footer>Demo-only research system. Paper/mock ≠ executable. See Limitations page.</footer></body></html>")


def build(state: dict, out_dir: str | Path) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    gen = state.get("generated_at", "")
    prov = state.get("provenance", {})
    sample = "BUNDLED_SAMPLE" in str(prov.get("source_class", ""))
    banner = (f'<div class="banner"><strong>DATA MODE: {_e(prov.get("source_class","?"))}</strong> — '
              f'{_e(prov.get("warning") or "Live official data.")} Source: <code>{_e(prov.get("source_url",""))}</code> '
              f'Retrieved: {_e(prov.get("retrieved_at",""))} SHA256: <code>{_e(prov.get("sha256",""))[:16]}…</code></div>') if sample else \
             (f'<div class="card">Provenance: <code>{_e(prov.get("source_class","?"))}</code> · '
              f'{_e(prov.get("source_url",""))} · retrieved {_e(prov.get("retrieved_at",""))}</div>')

    # ---- PROJECTION surface ----
    cards = []
    for ev in state.get("projections", []):
        est = ev.get("estimators", {})
        settled_badge = f' · Settled {_e(ev.get("settlement_stamp"))}: <strong>{_e(ev.get("resolution"))}</strong>' if ev.get("resolution") else ""
        cards.append(
            f'<div class="card"><div class="headline">{_e(ev.get("event_key"))} — '
            f'disagreement {_e(est.get("headline_disagreement"))} ({_e(est.get("confidence_label"))})</div>'
            f'<div>Estimator A (ratings) home WP: {_e(est.get("estimator_A_home_wp"))} · '
            f'Estimator B (tempo/split) home WP: {_e(est.get("estimator_B_home_wp"))}{settled_badge}</div>'
            f'<div class="sub">Blend (secondary): {_e(est.get("blended_home_wp"))} · Monte Carlo home WP '
            f'{_e((ev.get("simulation") or {}).get("home_win_prob"))} · Expected margin '
            f'{_e((ev.get("simulation") or {}).get("expected_margin_home"))} · '
            f'Home edge pinned: {_e(ev.get("home_edge_points"))} pts (measured {_e(ev.get("home_win_rate"))})</div>'
            f'<div class="sub">Luck z: home {_e((ev.get("luck") or {}).get("home"))} · away {_e((ev.get("luck") or {}).get("away"))} '
            f'(refuse to lean on |z|>2) · Rest/travel: {_e(json.dumps(ev.get("rest_travel") or {}))}</div></div>')
    _summ = state.get("summary") or {}
    _dbt = _summ.get("decisions_by_type") or {}
    _focus = ('<div class="card"><div class="headline">Main focus: '
              '<a href="trades.html">Trade Analysis &amp; Strategy Research</a></div>'
              f'<div class="sub">Decisions by type (all cycles, durable journal): {_e(json.dumps(_dbt))} · '
              f'Outcomes: {_e(json.dumps(_summ.get("outcomes") or {}))} · '
              f'Price ticks archived: {_e(_summ.get("price_ticks"))} across {_e(_summ.get("tickers_tracked"))} tickers. '
              'Every considered/accepted/rejected opportunity carries full gate reasoning in the generated report.</div></div>')
    proj_body = (f"<h1>Projection surface — publishable now</h1>{_focus}<p class=\"sub\">Generated {_e(gen)}. "
                 "Headline = disagreement between two independent estimators. Blend is secondary, underneath. "
                 "No betting controls exist on this page.</p>" + banner + "".join(cards or ["<p>No projections.</p>"]))
    # luck snapshots
    luck = state.get("luck", {})
    if luck:
        rows = "".join(f"<tr><td>{_e(t)}</td><td>{_e(v.get('games'))}</td><td>{_e(v.get('actual_wins'))}</td>"
                       f"<td>{_e(v.get('expected_wins'))}</td><td>{_e(v.get('luck_z'))}</td>"
                       f"<td class=\"{'bad' if v.get('outside_noise_band') else 'ok'}\">{_e(v.get('interpretation'))}</td></tr>" for t, v in luck.items())
        proj_body += f"<h2>Luck z-score by team (claim-vs-noise)</h2><table><tr><th>Team</th><th>Games</th><th>Actual W</th><th>Expected W</th><th>z</th><th>Band</th></tr>{rows}</table>"
    # today's listed player props (unpriced listings; pricing inputs pending — L17)
    prop_markets = state.get("prop_markets") or []
    if prop_markets:
        prows = ""
        for pm in prop_markets[:300]:
            price = pm.get("yes_price_usd")
            prows += (f"<tr><td>{_e(pm.get('away_code'))}@{_e(pm.get('home_code'))} {_e(pm.get('date'))}</td>"
                      f"<td><code>{_e(pm.get('ticker'))}</code></td>"
                      f"<td>{_e(pm.get('player_code'))} (#{_e(pm.get('jersey'))}, {_e(pm.get('team'))})</td>"
                      f"<td>{_e(pm.get('stat'))}</td><td>{_e(pm.get('strike'))}+</td>"
                      f"<td>{('$%.2f' % price) if isinstance(price, (int, float)) else 'no bid'}</td></tr>")
        proj_body += (f"<h2>Player props listed today ({len(prop_markets)} markets, retrieved {_e(gen)})</h2>"
                      f"<p class=\"sub\">Kalshi YES prices at retrieval. Listings are not model-priced yet — per-player stat inputs are pending (L17).</p>"
                      f"<table><tr><th>Game</th><th>Ticker</th><th>Player (jersey, team)</th><th>Stat</th><th>Line</th><th>YES price USD</th></tr>{prows}</table>"
                      + (f"<p class=\"sub\">…and {len(prop_markets) - 300} more in the Trade Analysis report.</p>" if len(prop_markets) > 300 else ""))

    # ---- BET surface ----
    bets = state.get("bets", [])
    if sample:
        bet_body = (f"<h1>Bet surface — gated</h1>" + banner +
                    '<div class="banner"><strong>No live bets are shown on sample data.</strong> '
                    "The bet surface only lists positions whose validation gates passed (>=75%, no hard fail) "
                    "on OFFICIAL-provenance inputs. Paper decisions made during offline verification are listed "
                    "in Trade analysis, labelled PAPER, with their gate reasoning.</div>")
    else:
        rows = "".join(f"<tr><td>{_e(b.get('event_key'))}</td><td>{_e(b.get('selection'))}</td><td>{_e(b.get('strategy_id'))}</td>"
                       f"<td>{_e(b.get('gates_passed'))}/{_e(b.get('gates_total'))}</td><td>{_e(b.get('gate_pass_fraction'))}</td>"
                       f"<td>{_e(b.get('units'))}</td><td>{_e(b.get('contracts'))}</td><td>{_e(b.get('mode'))}</td>"
                       f"<td><code>{_e(b.get('ledger_pick_hash'))}</code></td></tr>" for b in bets)
        bet_body = (f"<h1>Bet surface — gated (>=75% gates, no hard fail)</h1>" + banner +
                    (f"<table><tr><th>Event</th><th>Selection</th><th>Strategy</th><th>Gates</th><th>Fraction</th><th>Units</th><th>Contracts</th><th>Mode</th><th>Ledger pick hash (pre-tip)</th></tr>{rows}</table>" if bets else "<p>No gated bets this cycle.</p>"))

    # ---- Trades ----
    trows = ""
    for d in state.get("report_rows", []):
        trows += (f"<tr><td>{_e(d.get('id'))}</td><td>{_e(d.get('event_key'))}</td><td>{_e(d.get('selection'))}</td>"
                  f"<td>{_e(d.get('strategy_id'))}</td><td>{_e(d.get('decision'))}</td><td>{_e(d.get('model_prob'))}</td>"
                  f"<td>{_e(d.get('market_price_usd'))}</td><td>{_e(d.get('edge'))}</td><td>{_e(d.get('gates_passed'))}/{_e(d.get('gates_total'))}</td>"
                  f"<td>{_e(d.get('units'))}</td></tr>")
    trades_body = (f"<h1>Trade analysis</h1><p class=\"sub\">Main focus surface. Full reasoning in the "
                   f"generated report: <code>{_e(state.get('latest_report',''))}</code></p>" + banner +
                   f"<table><tr><th>#</th><th>Event</th><th>Selection</th><th>Strategy</th><th>Decision</th><th>Model p</th><th>Price $</th><th>Edge</th><th>Gates</th><th>Units</th></tr>{trows}</table>")

    # ---- Markets ----
    mparts = [f"<h1>Markets — price as a function of time</h1>" + banner]
    for s in state.get("tracked_series", []):
        mparts.append(f"<div class=\"card\"><h3>{_e(s.get('ticker'))}</h3>{_sparkline(s.get('ticks', []))}"
                      f"<div class=\"sub\">{_e(json.dumps({k: s.get(k) for k in ('corr_price_vs_time','corr_price_vs_time_to_close','range_usd','max_drawdown_usd','velocity_usd_per_min_median','velocity_usd_per_min_p95','large_moves_ge_0.10') if k in s}))}</div></div>")
    for j in state.get("jumps", []):
        mparts.append(f'<div class="card bad">JUMP {_e(j.get("ticker"))}: ${_e(j.get("from_price_usd"))} → ${_e(j.get("to_price_usd"))} '
                      f'({_e(j.get("change_usd"))} USD). News: <a href="{_e(j["news_links"]["google_news"])}">Google News</a> · '
                      f'<a href="{_e(j["news_links"]["gdelt_doc_api"])}">GDELT</a></div>')
    markets_body = "".join(mparts)

    # ---- Weather ----
    wrows = "".join(f"<tr><td>{_e(w.get('ticker'))}</td><td>{_e(w.get('series'))}</td><td>{_e(w.get('station'))}</td>"
                    f"<td>{_e(w.get('model_prob'))}</td><td>{_e(w.get('market_price_usd'))}</td><td>{_e(w.get('decision'))}</td></tr>"
                    for w in state.get("weather", []))
    weather_body = (f"<h1>Weather markets</h1>" + banner +
                    "<p class=\"sub\">Settlement source = the source named in live market rules (currently The Weather Company); "
                    "NWS CLI station (e.g. CLINYC Central Park) is a cross-check, not settlement truth.</p>"
                    f"<table><tr><th>Ticker</th><th>Series</th><th>Station (verify in rules)</th><th>Model p</th><th>Market $</th><th>Decision</th></tr>{wrows}</table>")

    # ---- Injuries ----
    inj = state.get("injuries_banner", {})
    inj_body = (f"<h1>Injuries</h1><div class=\"banner\">Report revision time: <strong>{_e(inj.get('revision_time','not fetched this run'))}</strong> · "
                f"Retrieved at: <strong>{_e(inj.get('retrieved_at','not fetched this run'))}</strong> · "
                f"Source: <code>{_e(inj.get('source_url','https://www.nba.com/players/injury-report'))}</code> ({_e(inj.get('source_class','OFFICIAL'))})</div>"
                f"<p>Stored PDFs: {_e(inj.get('stored_pdfs', 0))}. Status changes vs previous report:</p>")
    for ch in inj.get("changes", []):
        inj_body += f"<div class=\"card\">{_e(ch.get('player'))}: {_e(ch.get('from_status'))} → {_e(ch.get('to_status'))} ({_e(ch.get('kind'))})</div>"
    if not inj.get("changes"):
        inj_body += "<p>No diff available (first report or none fetched in this environment — see Limitations).</p>"

    # ---- Ledger ----
    led = state.get("ledger", {})
    led_body = (f"<h1>Tamper-evident ledger</h1><div class=\"card\">Chain status: "
                f"<strong class=\"{'ok' if led.get('valid') else 'bad'}\">{_e(led.get('valid'))}</strong> — {_e(led.get('message'))} "
                f"Entries: {_e(led.get('entries'))}. Pick hashes are published <em>before tip</em>; settlement stamps below verify against them.</div>"
                f"<table><tr><th>Seq</th><th>Time</th><th>Kind</th><th>Pick hash</th><th>Resolution</th><th>Source</th></tr>")
    _entries = led.get("entries_list") or (led.get("entries") if isinstance(led.get("entries"), list) else [])
    for e in _entries[-50:]:
        pl = e.get("payload", {})
        led_body += (f"<tr><td>{_e(e.get('seq'))}</td><td>{_e(e.get('ts'))}</td><td>{_e(e.get('kind'))}</td>"
                     f"<td><code>{_e(pl.get('pick_hash') or e.get('hash'))}</code></td><td>{_e(pl.get('resolution',''))}</td>"
                     f"<td>{_e(pl.get('source_url',''))}</td></tr>")
    led_body += "</table>"

    # ---- Limitations ----
    lim_items = state.get("limitations", [])
    lim_body = "<h1>Limitations & flagged for review</h1>" + "".join(
        f'<div class="card">[{"bad" if s=="BLOCKING" else "warn"}] <strong>{_e(t)}</strong> — {_e(d)}</div>'
        for s, t, d in lim_items)

    pages = {
        "index.html": _page("Projection", proj_body, "index.html"),
        "bet.html": _page("Bets (gated)", bet_body, "bet.html"),
        "trades.html": _page("Trade analysis", trades_body, "trades.html"),
        "markets.html": _page("Markets", markets_body, "markets.html"),
        "weather.html": _page("Weather", weather_body, "weather.html"),
        "injuries.html": _page("Injuries", inj_body, "injuries.html"),
        "ledger.html": _page("Ledger", led_body, "ledger.html"),
        "limitations.html": _page("Limitations", lim_body + banner, ""),
    }
    written = []
    for name, content in pages.items():
        p = out / name
        p.write_text(content, encoding="utf-8")
        written.append(p)
    # state snapshot with UID name (downloadable artifact)
    state_json = json.dumps(state, indent=2, sort_keys=True, default=str)
    sp = out / f"site-state.{uid_for_content(state_json)}.json"
    sp.write_text(state_json, encoding="utf-8")
    for old in out.glob("site-state.*.json"):
        if old != sp:
            old.unlink()
    written.append(sp)
    return written
