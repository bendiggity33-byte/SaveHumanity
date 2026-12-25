"""Static dashboard builder (GitHub Pages: docs/index.html, platform name).

The page is split into two surfaces that are NEVER mixed:
- PROJECTION (safe to publish now): two independent estimators, their
  DISAGREEMENT as the headline confidence number, the blend underneath.
- BET (gated): only events that passed >=75% of applicable gates incl. hard
  G10 appear here, with full gate-by-gate reasoning and 1-unit sizing.
Plus: trade-analysis summary, price-vs-time sparkline (inline SVG, no JS
libraries), injuries banner with revision+retrieval times, weather lane,
limitations and flagged-for-review sections. Stdlib only; works offline.
"""
import html
import json
import os


def _esc(x):
    return html.escape(str(x if x is not None else "—"))


def _sparkline(points):
    if not points or len(points) < 2:
        return "<span class='muted'>no price history yet</span>"
    ys = [p["price_usd"] for p in points]
    lo, hi = min(ys), max(ys)
    span = (hi - lo) or 1.0
    w, h = 560, 90
    pts = []
    for i, y in enumerate(ys):
        x = i * (w / (len(ys) - 1))
        yy = h - 4 - ((y - lo) / span) * (h - 8)
        pts.append(f"{x:.1f},{yy:.1f}")
    return (f"<svg width='{w}' height='{h}' viewBox='0 0 {w} {h}' role='img'>"
            f"<polyline fill='none' stroke='#2f81f7' stroke-width='2' points='{' '.join(pts)}'/></svg>"
            f"<div class='muted'>min ${lo:.2f} · max ${hi:.2f} · n={len(ys)} ticks</div>")


def build(state: dict, ticks_by_ticker: dict | None = None) -> str:
    projs = state.get("projections", [])
    bets = [t for t in state.get("trades", []) if "PLACED" in str(t.get("entry_reasoning", "")) or t.get("status") == "placed"]
    inj = state.get("injury_banner", {}) or {}
    proj_rows = "".join(
        f"<tr><td>{_esc(p.get('event'))}</td><td>{_esc(p.get('league'))}</td><td>{_esc(p.get('p_home_estimator_a'))}</td>"
        f"<td>{_esc(p.get('p_home_estimator_b'))}</td><td><strong>{_esc(p.get('disagreement_headline'))}</strong></td>"
        f"<td>{_esc(p.get('blend_p_home'))}</td><td>{_esc(p.get('p_home_simulation'))}</td>"
        f"<td>${_esc(p.get('market_price_usd'))}</td><td>{_esc((p.get('gates') or {}).get('trade_allowed'))} "
        f"({_esc((p.get('gates') or {}).get('gates_passed'))}/{_esc((p.get('gates') or {}).get('gates_applicable'))})</td></tr>"
        for p in projs) or "<tr><td colspan='9'>No projections this cycle.</td></tr>"
    bet_cards = "".join(
        f"<div class='card'><h3>{_esc(t.get('event'))} <span class='badge'>{_esc(t.get('status'))}</span></h3>"
        f"<p><strong>Entry:</strong> {_esc(t.get('entry_reasoning'))}</p><p><strong>Exit:</strong> {_esc(t.get('exit_reasoning'))}</p>"
        f"<p><strong>Gates:</strong> {_esc(t.get('gate_summary'))}</p><p><strong>Sizing:</strong> <code>{_esc(t.get('sizing'))}</code></p>"
        f"<p class='muted'>order {_esc(t.get('order_id'))} · client {_esc(t.get('client_order_id'))}</p></div>"
        for t in bets) or "<p>No gated bets placed/allowed this cycle. Every consideration is in the trade-analysis report.</p>"
    spark = ""
    for ticker, ticks in (ticks_by_ticker or {}).items():
        spark += f"<h3>{_esc(ticker)}</h3>{_sparkline(ticks)}"
    if not spark:
        spark = "<p class='muted'>Price-vs-time series will appear after the first tracked ticks.</p>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity SH2 — Demo Research &amp; Trading System</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:1100px;padding:0 1rem;background:#0d1117;color:#e6edf3}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #30363d;padding:.35rem .5rem;font-size:.9rem}}
.card{{border:1px solid #30363d;border-radius:8px;padding:1rem;margin:.7rem 0}} .badge{{background:#238636;color:#fff;border-radius:4px;padding:.1rem .4rem;font-size:.75rem}}
.muted{{color:#8b949e}} .bet{{border-color:#8957e5}} code{{word-break:break-all}} a{{color:#58a6ff}}</style></head>
<body>
<h1>SaveHumanity SH2 — Self-Improving Research &amp; Demo-Trading System</h1>
<p><strong>Kalshi DEMO account only — no real-money trading.</strong> Generated {_esc(state.get('generated_at'))} ·
provenance: {_esc(state.get('provenance_note'))} · ledger verified: <strong>{_esc(state.get('ledger_verified'))}</strong> ({_esc(state.get('ledger_verify_msg'))})</p>
<div class="card"><strong>Injuries:</strong> NBA official report revision/retrieval time: {_esc(inj.get('revision_or_retrieval'))} ·
source: <a href="{_esc(inj.get('source'))}">{_esc(inj.get('source'))}</a> · status: {_esc(inj.get('error') or 'stored')}</div>

<h2>PROJECTION surface (safe to publish now)</h2>
<p class="muted">Headline = <strong>disagreement between the two independent estimators</strong>. The blend is printed underneath, never as a single rating.</p>
<table><tr><th>Event</th><th>League</th><th>Est A (fundamentals)</th><th>Est B (market-anchored)</th><th>Disagreement (headline)</th><th>Blend</th><th>MC simulation</th><th>Market</th><th>Gates allowed</th></tr>
{proj_rows}</table>

<h2>BET surface (gated — never mixed with projections)</h2>
<div class="card bet">{bet_cards}</div>

<h2>Trade analysis</h2>
<p>Full report: <code>{_esc(state.get('report_file'))}</code> in the repository (rankings, every trade's reasoning, ROI, questions list).</p>

<h2>Price as a function of time</h2>{spark}

<h2>Weather lane</h2><pre>{_esc(state.get('weather_summary'))}</pre>
<h2>Daily prop parlay (9-of-10)</h2><pre>{_esc(state.get('parlay_summary'))}</pre>
<h2>Suggestions / self-improvement</h2><ul>{''.join(f'<li>{_esc(s)}</li>' for s in state.get('suggestions', []))}</ul>
<h2>Limitations &amp; Flagged for Review</h2><p>{_esc(state.get('limitations_summary'))}</p>
<p><a href="https://github.com/bendiggity33-byte/SaveHumanity/blob/main/SUPREME_MASTER_RESEARCH_LINKS.md">SUPREME MASTER RESEARCH LINKS</a></p>
</body></html>"""


def main(out_name="sh2_dashboard.html"):
    # Default output is docs/sh2_dashboard.html so the SH2 cycle never
    # overwrites the integrated main dashboard at docs/index.html.
    import sys
    if len(sys.argv) > 1:
        out_name = sys.argv[1]
    import core_engine_sh2869bdc8f33819f97 as ENG
    state_path = os.path.join(ENG.DATA, "latest_state_sh2state.json")
    state = {"generated_at": "", "projections": [], "trades": []}
    if os.path.exists(state_path):
        state = json.load(open(state_path))
    ticks = {}
    tick_dir = os.path.join(ENG.DATA, "ticks")
    if os.path.isdir(tick_dir):
        for f in sorted(os.listdir(tick_dir))[:3]:
            rows = [json.loads(l) for l in open(os.path.join(tick_dir, f)) if l.strip()]
            if rows:
                ticks[rows[0].get("ticker", f)] = rows
    os.makedirs(ENG.DOCS, exist_ok=True)
    with open(os.path.join(ENG.DOCS, out_name), "w", encoding="utf-8") as fh:
        fh.write(build(state, ticks))
    print(f"dashboard written to docs/{out_name}")


if __name__ == "__main__":
    main()
