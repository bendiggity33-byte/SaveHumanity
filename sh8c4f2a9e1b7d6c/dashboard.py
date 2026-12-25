# SH-UID:unique_id('sh8c4f2a9e1b7d6c/dashboard.py')
"""Static dashboard generator with two STRICTLY SEPARATED surfaces:

- PROJECTION (index): safe to publish now — probabilities, disagreement
  headline, blend underneath, pre-tip pick hashes, injury banner,
  parlay rho-vs-naive prices, price/time tables.
- BET (bets.html): gated surface — only candidates that passed
  >=75% of validation gates with positive EV appear here.

The two surfaces are never mixed on one page.
"""
from __future__ import annotations

import html
from pathlib import Path

CSS = """
body{font-family:system-ui,Segoe UI,Roboto,sans-serif;margin:2rem auto;max-width:1150px;padding:0 1rem;color:#14202e;background:#f7f9fb}
h1{font-size:1.6rem} h2{margin-top:2.2rem;border-bottom:2px solid #1b4f72;padding-bottom:.3rem}
table{border-collapse:collapse;width:100%;margin:.8rem 0;background:#fff}
th,td{border:1px solid #c9d4de;padding:.35rem .5rem;font-size:.88rem;text-align:left}
th{background:#dcebf5} .banner{background:#fff3cd;border:1px solid #d6b84f;padding:.7rem 1rem;border-radius:6px}
.betbanner{background:#fdecea;border:1px solid #c0392b;padding:.7rem 1rem;border-radius:6px}
.projbanner{background:#e8f6ec;border:1px solid #2e7d32;padding:.7rem 1rem;border-radius:6px}
code{background:#eef2f5;padding:.1rem .3rem;border-radius:3px} .small{font-size:.82rem;color:#46586a}
nav a{margin-right:1rem;font-weight:600}
"""


def _esc(x) -> str:
    return html.escape(str(x))


def _table(headers, rows) -> str:
    if not rows:
        return "<p class=small>No rows.</p>"
    th = "".join(f"<th>{_esc(h)}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{_esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"


def render_projection(cycle, *, injury_banner: str, jumps, series_summary, weather_note: str) -> str:
    ev_rows = [[
        e["matchup"], e["league"],
        f"{e['p_a_team_rating']:.3f}", f"{e['p_b_player_minutes']:.3f}",
        f"**{e['disagreement_HEADLINE']:.3f}**", f"{e['p_blend_beneath']:.3f}",
        f"{e['p_market_anchored']:.3f}", f"${e['market_price']:.2f}", f"{e['edge']:+.3f}",
        f"luck z H{e['luck_home_z']} / A{e['luck_away_z']}",
    ] for e in cycle.game_evals]
    prop_rows = [[
        p["player"], p["team"], p["line"], p["status"], f"{p['adj_mean']:.1f}",
        f"{p['p_over_analytic']:.3f}", f"${p['p_over_analytic']:.2f}",
        p["cleared_last_10"], (f"${p['market_price_if_any']:.2f}" if p["market_price_if_any"] is not None else "—"),
    ] for p in cycle.prop_evals]
    series_rows = [[s["ticker"], s["span_seconds"], f"${s['first_cents']/100:.2f}", f"${s['last_cents']/100:.2f}",
                    f"${s['min_cents']/100:.2f}", f"${s['max_cents']/100:.2f}", s["observations"]]
                   for s in series_summary]
    pick_rows = [[t["ticker"], f"${t['price']:.2f}", f"{t['anchored_p']:.3f}", t["units"],
                  f"{t['gate_fraction']:.0%}", f"<code>{t['pick_hash'][:16]}…</code>", t["published_at"]]
                 for t in cycle.trades]
    parlay_html = "<p class=small>No 9-of-10 parlay this cycle.</p>"
    if cycle.parlay:
        legs = "<br>".join(f"{l['label']}: p={l['p']:.3f}" for l in cycle.parlay["legs"])
        parlay_html = (f"<p>Legs:<br>{legs}</p>"
                       f"<p><b>Measured rho = {cycle.parlay['rho_measured']}</b> · "
                       f"Copula P(all hit) = <b>{cycle.parlay['p_all_hit_copula']}</b> · "
                       f"Naive product = {cycle.parlay['p_all_hit_naive']} · "
                       f"correlation adjustment {cycle.parlay['correlation_adjustment']:+}</p>")
    jump_html = "".join(
        f"<li><b>{_esc(j['ticker'])}</b> {j['from_cents']}c → {j['to_cents']}c "
        f"({_esc(j['delta_cents'])}c) epochs {j['from_epoch']}→{j['to_epoch']}: "
        f"<a href='{_esc(j['candidate_cause_search'])}'>candidate-cause news search (UNVERIFIED)</a></li>"
        for j in jumps) or "<li>No ≥$0.10 jumps in tracked series.</li>"
    settle_html = "".join(
        f"<li>{_esc(s['ticker'])} settled outcome_yes={s['outcome']} P&L ${s['pnl_demo_usd']} demo "
        f"at {_esc(s['settled_at'])} (ledger <code>{s['settlement_ledger_hash'][:16]}…</code>)</li>"
        for s in cycle.settlements) or "<li>No settlements yet — ledger settles only from verified official finals.</li>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity — PROJECTION (safe to publish)</title><link rel="stylesheet" href="style__sh-942214297b246219.css"></head><body>
<nav><a href="index__sh-d01de4e0b8d2fc81.html">PROJECTION</a><a href="bets__sh-821c0f41514e4a15.html">BET (gated)</a></nav>
<h1>SaveHumanity Research — PROJECTION surface</h1>
<div class="projbanner"><b>PROJECTION — safe to publish now.</b> Probabilities, disagreement, hashes and prices only. No bet instructions live here. Betting surface: <a href="bets__sh-821c0f41514e4a15.html">BET page</a> (separate, gated).</div>
<div class="banner"><b>Data banner:</b> {_esc(cycle.sample_label)} Generated {_esc(cycle.generated_at)}.</div>
<div class="banner"><b>Injuries:</b> {_esc(injury_banner)}</div>
<h2>Headline: estimator disagreement (confidence) — blend underneath</h2>
<p class=small>Disagreement between the two independent estimators is the primary confidence signal. The blended rating is printed beneath it, never instead of it. Home-court is pinned to the measured home-win rate; luck z-scores shown per team.</p>
{_table(["matchup","league","A team-rating p","B player-minutes p","DISAGREEMENT (headline)","blend (underneath)","market-anchored p","market price USD","backed side @ price","edge","luck z"], ev_rows)}
<h2>Pre-tip published pick hashes (tamper-evident ledger)</h2>
{_table(["ticker","price USD","anchored p","units","gates","pick hash (SHA-256 chain)","published at"], pick_rows)}
<h2>Player props — price (USD) &amp; line table</h2>
{_table(["player","team","line","status","adj mean","model p(over)","fair price USD","cleared last 10","market price USD"], prop_rows)}
<h2>Daily parlay (9-of-10 builders) — measured-rho price vs naive</h2>
{parlay_html}
<h2>Price as a function of time (USD; spans in seconds)</h2>
{_table(["ticker","span (sec)","first USD","last USD","min USD","max USD","obs"], series_rows)}
<h2>Sharp jumps ≥ $0.10 — candidate-cause links (UNVERIFIED)</h2><ul>{jump_html}</ul>
<h2>Weather</h2><p>{_esc(weather_note)}</p>
<h2>Settlements (official finals)</h2><ul>{settle_html}</ul>
<p class=small>Kalshi <b>DEMO</b> only. Full reasoning, rejected candidates, ROI tables and questions: see the Trade Analysis report linked from SUPREME MASTER RESEARCH LINKS.</p>
</body></html>"""


def render_bets(cycle) -> str:
    blocks = []
    for e in cycle.game_evals:
        if not e["trade_allowed"]:
            continue
        gate_rows = [[g["gate"], g["passed"], g["evidence"]] for g in e["gates"]]
        blocks.append(
            f"<h2>{_esc(e['matchup'])} ({_esc(e['league'])})</h2>"
            f"<p>Anchored p={e['p_market_anchored']:.3f} vs price ${_esc(e['market_price'])} "
            f"(edge {e['edge']:+}) · disagreement HEADLINE {_esc(e['disagreement_HEADLINE'])} · "
            f"stake {e['stake_units']} units ({_esc(e['stake_tier'])}) · { _esc(e['gate_summary'])}</p>"
            + _table(["gate", "passed", "evidence"], gate_rows))
    body = "".join(blocks) or "<p>No candidate passed ≥75% of gates with positive EV this cycle. Rejections with full evidence are in the Trade Analysis report.</p>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity — BET (gated)</title><link rel="stylesheet" href="style__sh-942214297b246219.css"></head><body>
<nav><a href="index__sh-d01de4e0b8d2fc81.html">PROJECTION</a><a href="bets__sh-821c0f41514e4a15.html">BET (gated)</a></nav>
<h1>SaveHumanity Research — BET surface (gated)</h1>
<div class="betbanner"><b>BET surface — gated.</b> Only gate-passing (≥75% of 10 gates), positive-EV, non-duplicate candidates appear here. Nothing on the PROJECTION page is a bet instruction; the surfaces are never mixed. Kalshi DEMO account only.</div>
{body}
</body></html>"""


def write_dashboard(out_dir: Path, cycle, *, injury_banner: str, jumps, series_summary, weather_note: str) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    proj = render_projection(cycle, injury_banner=injury_banner, jumps=jumps,
                             series_summary=series_summary, weather_note=weather_note)
    bets = render_bets(cycle)
    files = {
        "index__sh-d01de4e0b8d2fc81.html": proj,
        "bets__sh-821c0f41514e4a15.html": bets,
        "style__sh-942214297b246219.css": CSS,
        # Hosting aliases (GitHub Pages needs index.html at the published root).
        # These are generated copies; canonical files carry the SH suffix.
        "index.html": proj,
        "bets.html": bets,
    }
    for name, content in files.items():
        (out_dir / name).write_text(content, encoding="utf-8")
    return {"projection": "index__sh-d01de4e0b8d2fc81.html", "bets": "bets__sh-821c0f41514e4a15.html",
            "pages_aliases": ["index.html", "bets.html"]}
