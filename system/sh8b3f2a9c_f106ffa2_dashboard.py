"""Dashboard generator (logical: dashboard.py) — GitHub Pages static site.

SURFACE SPLIT (never mixed):
- PROJECTION surface: safe to publish now (model probabilities, disagreement
  headline, blend underneath, verified finals, luck/rest tables).
- BET surface: gated only (gate-passed candidates with 1-unit sizing;
  rejected candidates listed separately as NO-BET with reasons).
"""
from __future__ import annotations
import html, json
from pathlib import Path

def _esc(x): return html.escape(str(x))

def build_dashboard(data: dict, out_dir: Path) -> Path:
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data)
    cand = data.get("candidates", [])
    proj_rows = "".join(
        f"<tr><td>{_esc(c.get('event'))}</td><td>{_esc(c.get('league'))}</td>"
        f"<td><b>{_esc(c.get('disagreement_headline'))}</b> ({_esc(c.get('confidence'))})</td>"
        f"<td>{_esc(c.get('p_home_elo'))} / {_esc(c.get('p_home_stats'))}</td>"
        f"<td>{_esc(c.get('p_model_final'))}</td><td>${_esc(c.get('price'))}</td></tr>" for c in cand)
    bet_rows, nobet_rows = [], []
    for c in cand:
        g = c.get("gates", {})
        row = (f"<tr><td>{_esc(c.get('event'))}</td><td>{_esc(c.get('ticker'))}</td>"
               f"<td>{_esc(g.get('summary'))}</td><td>{_esc(c.get('sizing_1unit',{}).get('units'))}u / "
               f"${_esc(c.get('sizing_1unit',{}).get('risk_usd'))}</td><td>{_esc(g.get('failed_gates'))}</td></tr>")
        (bet_rows if c.get("trade_allowed_by_gates") else nobet_rows).append(row)
    trades = data.get("trades", [])
    trade_rows = "".join(
        f"<tr><td>{_esc(t.get('timestamp_utc'))}</td><td>{_esc(t.get('ticker'))}</td><td>${_esc(t.get('price'))}</td>"
        f"<td>{_esc(t.get('p_model'))}</td><td>{_esc(t.get('outcome'))}</td><td>{_esc(t.get('pnl_usd'))}</td>"
        f"<td>{_esc(t.get('roi'))}</td></tr>" for t in trades)
    sharp = "".join(f"<li>{_esc(m.get('ticker'))}: ${_esc(m.get('from_price'))} → ${_esc(m.get('to_price'))} "
                    f"({ _esc(m.get('change'))}) — <a href='{_esc(m.get('news_search_url',''))}'>news search</a></li>"
                    for m in data.get("sharp_moves", [])) or "<li>No ≥$0.10 moves detected this run.</li>"
    html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity — Research &amp; Trading System (Kalshi DEMO)</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:1100px;padding:0 1rem;background:#0b1020;color:#e8ecf6}}
a{{color:#8ab4ff}} table{{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}} th,td{{border:1px solid #334;padding:.35rem .5rem;text-align:left;font-size:.92rem}}
th{{background:#18213d}} .proj{{border:2px solid #2e7d32;padding:1rem;border-radius:8px}} .bet{{border:2px solid #c62828;padding:1rem;border-radius:8px}}
.banner{{background:#14204a;padding:.8rem;border-radius:8px}}
small{{color:#9aa7c7}} .flag{{color:#ffb74d}}
</style></head><body>
<h1>SaveHumanity — self-improving research &amp; trading system</h1>
<p><small>Kalshi <b>DEMO ONLY</b> · Generated {_esc(data.get('generated_at'))} · Mode: {_esc(data.get('mode'))}</small></p>
<div class="banner">
<div>Injury report: {_esc(data.get('injury_banner'))}</div>
<div>Ledger: {_esc(data.get('ledger_status'))} · Settlement stamp: {_esc(data.get('settlement_stamp'))}</div>
<div>Portfolio: placed={_esc(data.get('summary',{}).get('n_placed'))} settled={_esc(data.get('summary',{}).get('n_settled'))} PnL=${_esc(data.get('summary',{}).get('total_pnl_usd'))} ROI={_esc(data.get('summary',{}).get('overall_roi'))}</div>
</div>
<section class="proj"><h2>PROJECTION surface — safe to publish now</h2>
<p>HEADLINE = disagreement between the two independent estimators. Blend printed underneath; never headline alone.</p>
<table><tr><th>Event</th><th>League</th><th>Disagreement (headline)</th><th>Elo / Stats p(home)</th><th>Blend p(home)</th><th>Market $</th></tr>{proj_rows}</table>
<h3>Verified finals (one row per game; settlement source named)</h3>
<p>{_esc(data.get('verified_finals_summary'))}</p></section>
<section class="bet"><h2>BET surface — gated (≥75% of 10 gates)</h2>
<h3>Gate-passed (bet-eligible)</h3>
<table><tr><th>Event</th><th>Ticker</th><th>Gates</th><th>1-unit sizing</th><th>Failed gates</th></tr>{''.join(bet_rows) or '<tr><td colspan=5>None this run</td></tr>'}</table>
<h3>NO-BET (rejected, with reasons)</h3>
<table><tr><th>Event</th><th>Ticker</th><th>Gates</th><th>Sizing</th><th>Failed gates</th></tr>{''.join(nobet_rows) or '<tr><td colspan=5>None</td></tr>'}</table>
<h3>Trades (every trade, with reasoning in the full report)</h3>
<table><tr><th>Time UTC</th><th>Ticker</th><th>Price $</th><th>Model p</th><th>Outcome</th><th>PnL $</th><th>ROI</th></tr>{trade_rows or '<tr><td colspan=7>No trades placed this run — rejections logged above.</td></tr>'}</table></section>
<h2>Sharp price moves ≥ $0.10 + news search</h2><ul>{sharp}</ul>
<h2>Limitations &amp; flagged-for-review</h2><p>{_esc(data.get('limitations_summary'))}</p>
<p><small>Full reasoning for every entry/exit/rejection: TRADE_ANALYSIS_STRATEGY_RESEARCH report in the repository. Projection and bet surfaces are intentionally separate — do not mix.</small></p>
<script type="application/json" id="data">{payload}</script>
</body></html>"""
    p = out_dir / "sh8b3f2a9c_1a771c75_index.html"  # hashed name; copied to docs/index.html for Pages
    p.write_text(html_doc, encoding="utf-8")
    (out_dir / "sh8b3f2a9c_970539f7_data.json").write_text(payload, encoding="utf-8")
    return p
