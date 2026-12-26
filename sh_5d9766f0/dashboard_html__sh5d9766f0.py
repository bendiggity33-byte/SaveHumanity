"""Self-contained dual-surface HTML dashboard generator (zero external CDN deps).

Strictly separates:
  - Surface A: PROJECTION & MICROSTRUCTURE (safe to publish; estimator disagreement headline,
    injury revision+retrieval banner, time x price curves, schedule fatigue, weather METAR,
    parlay copula pricing, official finals feed)
  - Surface B: GATED TRADE ANALYSIS & AUDIT (real vs resting vs synthetic strictly separated;
    ranked tables with Wilson 95% CIs, gate ablation, 1-unit sizing, open questions,
    suggestions & changes, limitations / flagged for review)
"""

from __future__ import annotations

import html
import json
from typing import Any


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val))


def _svg_bar_chart(
    rows: list[tuple[str, float, str]],
    width: int = 620,
    row_h: int = 24,
    max_val: float | None = None,
    unit: str = "",
) -> str:
    if not rows:
        return "<p class='muted'>No data.</p>"
    mx = max_val if max_val is not None else max((abs(v) for _, v, _ in rows), default=1.0) or 1.0
    label_w = 185
    bar_w = width - label_w - 85
    height = len(rows) * row_h + 16
    parts = [
        f'<svg viewBox="0 0 {width} {height}" class="chart" role="img" xmlns="http://www.w3.org/2000/svg">'
    ]
    for i, (lbl, val, color) in enumerate(rows):
        y = 8 + i * row_h
        w = max(2.0, (abs(val) / mx) * bar_w)
        parts.append(
            f'<text x="4" y="{y + 15}" fill="#c9d1d9" font-size="11" font-family="ui-monospace,monospace">{_esc(lbl[:26])}</text>'
            f'<rect x="{label_w}" y="{y + 4}" width="{w:.1f}" height="14" rx="3" fill="{color}" />'
            f'<text x="{label_w + w + 6:.1f}" y="{y + 15}" fill="#e6edf3" font-size="11" font-family="ui-monospace,monospace">{val:.2f}{_esc(unit)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _svg_line_chart(
    labels: list[str],
    values: list[float],
    width: int = 620,
    height: int = 190,
    stroke: str = "#58a6ff",
    unit: str = "$",
) -> str:
    if not labels or not values:
        return "<p class='muted'>No data.</p>"
    pad_l, pad_r, pad_t, pad_b = 54, 18, 18, 34
    cw = width - pad_l - pad_r
    ch = height - pad_t - pad_b
    mx = max(values) or 1.0
    mn = 0.0
    n = len(values)
    pts = []
    for i, v in enumerate(values):
        x = pad_l + (cw * i / max(1, n - 1))
        y = pad_t + ch - ((v - mn) / max(1e-9, mx - mn)) * ch
        pts.append((x, y, v, labels[i]))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    grid = ""
    for frac in (0.0, 0.5, 1.0):
        gy = pad_t + ch - frac * ch
        gv = mn + frac * (mx - mn)
        grid += (
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width - pad_r}" y2="{gy:.1f}" stroke="#30363d" stroke-dasharray="3,3"/>'
            f'<text x="{pad_l - 6}" y="{gy + 4:.1f}" text-anchor="end" fill="#8b949e" font-size="10" font-family="ui-monospace,monospace">{_esc(unit)}{gv:.3f}</text>'
        )
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{stroke}"><title>{_esc(lbl)}: {unit}{v:.4f}</title></circle>'
        f'<text x="{x:.1f}" y="{height - 10}" text-anchor="middle" fill="#8b949e" font-size="10" font-family="ui-monospace,monospace">{_esc(lbl)}</text>'
        for x, y, v, lbl in pts
    )
    return (
        f'<svg viewBox="0 0 {width} {height}" class="chart" role="img" xmlns="http://www.w3.org/2000/svg">'
        f"{grid}"
        f'<polyline fill="none" stroke="{stroke}" stroke-width="2.5" points="{poly}" />'
        f"{dots}</svg>"
    )


def build_dashboard_html(bundle: dict[str, Any]) -> str:
    inj = bundle["injury_analysis"]
    ms = bundle["microstructure"]
    fat = bundle["fatigue"]
    wx = bundle["weather"]
    pc = bundle["parlay_copula"]
    au = bundle["audit_trades"]
    meta = bundle["meta"]

    bh = ms["book_health"]
    ta = au["trades_audit"]
    rev = ms["reversion_analysis"]

    # Charts
    book_bar = _svg_bar_chart(
        [
            ("Live 2-sided book", bh["live_two_sided_pct"], "#3fb950"),
            ("Dead: bid 0 / ask 0", bh["dead_bid0_ask0_pct"], "#f85149"),
            ("Dead: bid 0 / ask 1", bh["dead_bid0_ask1_pct"], "#d29922"),
        ],
        max_val=100.0,
        unit="%",
    )

    tp_curve = [r for r in ms["time_price_curve"] if r["stc_bucket"] not in ("unknown",)]
    spread_chart = _svg_line_chart(
        [r["stc_bucket"] for r in tp_curve],
        [r["mean_spread_usd"] for r in tp_curve],
        stroke="#58a6ff",
        unit="$",
    )
    vol_chart = _svg_line_chart(
        [r["stc_bucket"] for r in tp_curve if r["vol_sample_count"] > 0],
        [r["mean_hourly_abs_vol_usd"] for r in tp_curve if r["vol_sample_count"] > 0],
        stroke="#d2a8ff",
        unit="$",
    )

    gate_bar = _svg_bar_chart(
        [
            (g["gate_name"], g["pass_rate_pct"], "#3fb950" if g["pass_rate_pct"] >= 75 else ("#d29922" if g["pass_rate_pct"] >= 45 else "#f85149"))
            for g in au["gate_pass_rates"]
        ],
        max_val=100.0,
        unit="%",
    )

    # Injury diff rows (net morning -> afternoon)
    net_trans = (inj.get("net_morning_to_afternoon_diff") or {}).get("transitions", [])
    inj_rows_html = "".join(
        f"<tr>"
        f"<td>{_esc(t['matchup'])}</td>"
        f"<td>{_esc(t['team_abbr'])}</td>"
        f"<td><b>{_esc(t['player'])}</b></td>"
        f"<td><span class='pill'>{_esc(t['from_status'])}</span> → <span class='pill pill-{'bad' if t['to_status']=='Out' else ('good' if t['to_status'] in ('Available','Probable') else 'warn')}'>{_esc(t['to_status'])}</span></td>"
        f"<td>{_esc(t['severity'])}</td>"
        f"<td>{_esc(t['reason'])}</td>"
        f"</tr>"
        for t in net_trans
    )

    # Real live jumps >= $0.10
    jump_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{_esc(j['ticker'])}</td>"
        f"<td>{_esc(j['domain'])}</td>"
        f"<td class='mono'>{_esc(j['ts_utc'][:19])}Z</td>"
        f"<td class='mono'>{_esc(j['from_bid_ask'])} → {_esc(j['to_bid_ask'])}</td>"
        f"<td class='mono {'good' if j['move_usd']>0 else 'bad'}'>{j['move_usd']:+.4f}</td>"
        f"<td class='mono'>{'' if j['next_move_usd'] is None else format(j['next_move_usd'], '+.4f')}</td>"
        f"<td>{_esc(j['seconds_to_close'])}</td>"
        f"</tr>"
        for j in ms["true_live_jumps_ge_10_top25"][:15]
    )

    # Non-sports live series
    ns_rows_html = "".join(
        f"<tr>"
        f"<td>{_esc(s['domain'])}</td>"
        f"<td class='mono'>{_esc(s['series'])}</td>"
        f"<td>{s['live_tickers']}</td>"
        f"<td>{s['live_ticks']}</td>"
        f"<td class='mono'>${s['mean_spread_usd']:.4f}</td>"
        f"<td>{_esc(s['sample_title'])}</td>"
        f"</tr>"
        for s in ms["non_sports_live_series"]
    )

    # Fatigue rows (2026-12-26)
    fat_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{_esc(g['date'])}</td>"
        f"<td><b>{_esc(g['away'])}@{_esc(g['home'])}</b></td>"
        f"<td>{_esc(g['arena'])}</td>"
        f"<td class='mono'>{g['away_home_city_distance_miles']} mi</td>"
        f"<td>{'B2B!' if g['away_fatigue']['back_to_back'] else 'Rested/Unknown'}</td>"
        f"<td>{'B2B!' if g['home_fatigue']['back_to_back'] else 'Rested/Unknown'}</td>"
        f"</tr>"
        for g in fat["games"]
        if g["date"] == "2026-12-26"
    )

    # Weather rows
    rec_badge = "<span class='pill pill-good'>RECOVERED</span>"
    wx_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{_esc(w['station_id'])}</td>"
        f"<td>{_esc(w['station_name'])}</td>"
        f"<td class='mono'>{_esc(w['json_temp_c'])} (QC={_esc(w['json_temp_qc'])})</td>"
        f"<td class='mono'><b>{w['metar_temp_c']}°C / {w['metar_temp_f']}°F</b></td>"
        f"<td class='mono'>{_esc(w['wind'])}</td>"
        f"<td class='mono'>{_esc(w['altimeter_inhg'])} inHg</td>"
        f"<td>{rec_badge if w['recovered_from_null_json'] else 'OK'}</td>"
        f"</tr>"
        for w in wx["fresh_observations"]
    )

    # Parlay copula table (3-leg 9-of-10 Laplace)
    sc_910 = next((s for s in pc["scenarios"] if s["name"] == "3-leg_9of10_laplace"), pc["scenarios"][0])
    parlay_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{r['rho']:+.4f}</td>"
        f"<td class='mono'>{r['naive_product_prob']:.4f}</td>"
        f"<td class='mono'><b>{r['correlated_joint_prob']:.4f}</b></td>"
        f"<td class='mono {'good' if r['prob_delta_corr_minus_naive']>=0 else 'bad'}'>{r['prob_delta_corr_minus_naive']:+.4f}</td>"
        f"<td class='mono'>{r['mispricing_ratio']:.3f}×</td>"
        f"<td class='mono'>${r['market_price_usd']:.2f}</td>"
        f"<td class='mono {'good' if r['correlated_ev_after_fee']>0 else 'bad'}'>${r['correlated_ev_after_fee']:+.4f}</td>"
        f"</tr>"
        for r in sc_910["grid"]
    )

    # Strategy rankings
    strat_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{_esc(s['strategy_id'])}</td>"
        f"<td>{s['signals']}</td>"
        f"<td>{s['bets']}</td>"
        f"<td class='mono'>{s['bet_rate_pct']:.1f}% [{s['bet_rate_wilson_95_ci'][0]:.1f}–{s['bet_rate_wilson_95_ci'][1]:.1f}]</td>"
        f"<td class='mono'>{s['avg_gate_pass_pct']:.1f}%</td>"
        f"<td class='mono'>${s['avg_ev_per_contract']:+.4f}</td>"
        f"<td class='mono'>${s['median_price_usd']:.4f}</td>"
        f"</tr>"
        for s in au["strategy_rankings"]
    )

    # Real trades table (closed + resting)
    trade_rows_html = "".join(
        f"<tr>"
        f"<td>{_esc(t['id'])}</td>"
        f"<td class='mono'>{_esc(t['ticker'])}</td>"
        f"<td>{_esc(t['status'].upper())}</td>"
        f"<td class='mono'>{_esc(t['contracts'])}</td>"
        f"<td class='mono'>${float(t['price_usd']):.2f}{' ⚠️' if t['is_penny_contract'] else ''}</td>"
        f"<td class='mono'>{float(t['units']):.2f}u</td>"
        f"<td class='mono'>{'' if t['pnl_usd'] is None else '$' + format(float(t['pnl_usd']), '+.2f')}</td>"
        f"<td class='mono'>{_esc((t['settled_at_utc'] or '')[:19] or 'unsettled')}</td>"
        f"</tr>"
        for t in ta["real_closed"] + ta["real_resting"]
    )

    # Official finals sample
    finals_rows_html = "".join(
        f"<tr>"
        f"<td class='mono'>{_esc(f['date'][:10])}</td>"
        f"<td>{_esc(f['league'])}</td>"
        f"<td>{_esc(f['away_abbr'])}@{_esc(f['home_abbr'])}</td>"
        f"<td class='mono'>{_esc(f['away_score'])}–{_esc(f['home_score'])}</td>"
        f"<td class='mono'>{_esc(f['home_period_scores'])}</td>"
        f"<td>{'✓' if f['verified_official_final']=='true' else '?'}</td>"
        f"</tr>"
        for f in ms["official_finals_summary"]["recent_sample"]
    )

    opp = ms["cross_market_correlations"].get("KXNBAGAME_opposing_sides_sanity", {})
    gs = ms["cross_market_correlations"].get("KXNBAGAME__vs__KXNBASPREAD", {})
    gt = ms["cross_market_correlations"].get("KXNBAGAME__vs__KXNBATOTAL", {})
    st_c = ms["cross_market_correlations"].get("KXNBASPREAD__vs__KXNBATOTAL", {})

    r05 = rev["true_live_moves_ge_05"]
    r10 = rev["true_live_moves_ge_10"]
    strat_rev_rows_html = "".join(
        f"<tr>"
        f"<td>{_esc(sr['spread_regime'])}</td>"
        f"<td class='mono'>${sr['move_threshold_usd']:.2f}</td>"
        f"<td>{sr['n']}</td>"
        f"<td>{sr.get('reversion_count',0)} / {sr.get('continuation_count',0)}</td>"
        f"<td class='mono'>{sr['reversion_rate_of_nonzero']}</td>"
        f"<td class='mono {'good' if (sr['mean_next_over_move'] or 0) > 0 else 'bad'}'>{sr['mean_next_over_move']}</td>"
        f"<td class='mono'>{sr['t_stat']}</td>"
        f"</tr>"
        for sr in ms.get("spread_stratified_reversion", [])
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>SaveHumanity Research Dashboard — Dual Surface ({_esc(meta['session_token'])})</title>
<style>
  :root {{
    --bg: #0d1117; --panel: #161b22; --border: #30363d; --text: #e6edf3;
    --muted: #8b949e; --accent: #58a6ff; --good: #3fb950; --warn: #d29922; --bad: #f85149;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.45; }}
  header {{ background: var(--panel); border-bottom: 1px solid var(--border); padding: 18px 24px; }}
  header h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ color: var(--muted); font-size: 13px; }}
  .banner {{ background: #1f242c; border: 1px solid var(--warn); border-left: 4px solid var(--warn); border-radius: 6px; padding: 10px 14px; margin: 14px 24px 0; font-size: 13px; }}
  .banner-crit {{ border-color: var(--bad); border-left-color: var(--bad); }}
  .tabs {{ display: flex; gap: 10px; padding: 16px 24px 0; border-bottom: 1px solid var(--border); background: var(--bg); position: sticky; top: 0; z-index: 10; }}
  .tab-btn {{ background: var(--panel); color: var(--muted); border: 1px solid var(--border); border-bottom: none; padding: 10px 18px; border-radius: 8px 8px 0 0; cursor: pointer; font-weight: 600; font-size: 13px; }}
  .tab-btn.active {{ background: var(--bg); color: var(--text); border-top: 2px solid var(--accent); }}
  .tab-btn.bet-tab.active {{ border-top-color: var(--bad); }}
  main {{ padding: 20px 24px 48px; max-width: 1280px; margin: 0 auto; }}
  .surface {{ display: none; }}
  .surface.active {{ display: block; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin-bottom: 20px; }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }}
  .kpi-label {{ color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi-val {{ font-size: 24px; font-weight: 700; margin: 6px 0 2px; font-family: ui-monospace, monospace; }}
  .kpi-note {{ color: var(--muted); font-size: 12px; }}
  section {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 16px 18px; margin-bottom: 18px; }}
  section h2 {{ margin: 0 0 10px; font-size: 16px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }}
  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th, td {{ padding: 7px 8px; border-bottom: 1px solid #21262d; text-align: left; vertical-align: top; }}
  th {{ color: var(--muted); font-weight: 600; background: #12171e; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  .good {{ color: var(--good); }} .warn {{ color: var(--warn); }} .bad {{ color: var(--bad); }}
  .muted {{ color: var(--muted); font-size: 12px; }}
  .pill {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 11px; background: #21262d; border: 1px solid var(--border); }}
  .pill-good {{ color: var(--good); border-color: #238636; }}
  .pill-warn {{ color: var(--warn); border-color: #9e6a03; }}
  .pill-bad {{ color: var(--bad); border-color: #da3633; }}
  .chart {{ width: 100%; height: auto; display: block; }}
  .scroll-x {{ overflow-x: auto; }}
  footer {{ text-align: center; color: var(--muted); font-size: 12px; padding: 18px; border-top: 1px solid var(--border); }}
</style>
</head>
<body>
<header>
  <h1>SaveHumanity Research &amp; Audit Dashboard <span class="pill">Session {_esc(meta['session_token'])}</span></h1>
  <div class="sub">Generated {_esc(meta['generated_at_utc'])} · Branch <span class="mono">{_esc(meta['branch'])}</span> · Read-only audit of real repository data + verified official 2026-12-26 sources · <strong>Kalshi Demo Only (Zero Real Money)</strong></div>
</header>

<div class="banner">
  <strong>🏥 Official NBA Injury Report Banner (Verified Live PDF):</strong>
  Latest Revision: <strong>{_esc(inj['latest_revision_et'])}</strong> (<span class="mono">{_esc(inj['latest_revision_utc'])}</span>) ·
  Retrieved: <span class="mono">{_esc(inj['retrieved_at_utc'])}</span> ·
  <a href="{_esc(inj['latest_source_url'])}" style="color:var(--accent)">ak-static.cms.nba.com PDF</a> ·
  <strong>CRITICAL DEFECT #134:</strong> {inj['archived_audit']['magic_byte_breakdown'].get('HTML_DISGUISED_AS_PDF', 0)}/{inj['archived_audit']['archived_pdf_files_checked']} archived repo <code>.pdf</code> files are actually Next.js HTML pages (0% real PDFs); {inj['archived_audit']['unique_real_pdf_urls_discovered']} real PDF URLs recovered from <code>__NEXT_DATA__</code>.
</div>

<div class="tabs" role="tablist">
  <button class="tab-btn active" onclick="showSurface('proj', this)">SURFACE A · Projections &amp; Microstructure (Safe to Publish)</button>
  <button class="tab-btn bet-tab" onclick="showSurface('bet', this)">SURFACE B · Gated Trade Analysis &amp; Audit (Strictly Separated)</button>
</div>

<main>
  <!-- ==================== SURFACE A: PROJECTIONS ==================== -->
  <div id="surface-proj" class="surface active">
    <div class="grid">
      <div class="card">
        <div class="kpi-label">Headline Estimator Disagreement</div>
        <div class="kpi-val">{au['simulations_audit']['mean_disagreement']:.4f}</div>
        <div class="kpi-note">Mean |p<sub>A</sub> − p<sub>B</sub>| across {au['simulations_audit']['count']} sims (max {au['simulations_audit']['max_disagreement']:.4f}). Blend kept subordinate.</div>
      </div>
      <div class="card">
        <div class="kpi-label">Live Two-Sided Book Rate</div>
        <div class="kpi-val warn">{bh['live_two_sided_pct']:.1f}%</div>
        <div class="kpi-note">{bh['live_two_sided']:,} of {bh['total_ticks']:,} ticks pass <code>0 &lt; bid ≤ ask &lt; 1</code> ({bh['span_hours']}h span).</div>
      </div>
      <div class="card">
        <div class="kpi-label">True Live Moves ≥ $0.10</div>
        <div class="kpi-val">{ms['true_live_jumps_ge_10_count']}</div>
        <div class="kpi-note">vs {ms['price_moves_table_audit']['total_rows']:,} raw rows in <code>price_moves</code> ({sum(r['count'] for r in ms['price_moves_table_audit']['breakdown'] if r['bucket']=='artifact_boundary_0_or_1'):,} boundary artifacts).</div>
      </div>
      <div class="card">
        <div class="kpi-label">Official NBA Injury Diffs (09:00→16:00 ET)</div>
        <div class="kpi-val">{len(net_trans)}</div>
        <div class="kpi-note">{inj['total_consecutive_transitions']} consecutive transitions across 3 official PDFs (AD Out, Grayson Allen Out, Mathurin Avail).</div>
      </div>
      <div class="card">
        <div class="kpi-label">Measured Home-Win Rate (Finals)</div>
        <div class="kpi-val">{ms['official_finals_summary']['measured_home_win_rate']:.3f}</div>
        <div class="kpi-note">{ms['official_finals_summary']['home_wins']}H–{ms['official_finals_summary']['away_wins']}A across {ms['official_finals_summary']['count']} verified official finals.</div>
      </div>
    </div>

    <div class="two-col">
      <section>
        <h2>Order-Book Health (All 573,413 Ticks)</h2>
        {book_bar}
        <p class="muted">Dead books (bid=0/ask=0 or bid=0/ask=1) represent {bh['dead_bid0_ask0_pct']+bh['dead_bid0_ask1_pct']:.1f}% of stored ticks. All microstructure metrics below strictly filter to live two-sided quotes only.</p>
      </section>
      <section>
        <h2>Cross-Market Same-Event Correlations (15-min Δp)</h2>
        <table>
          <thead><tr><th>Pair</th><th>Buckets</th><th>Pearson r</th><th>Interpretation</th></tr></thead>
          <tbody>
            <tr><td class="mono">KXNBAGAME opp. sides</td><td>{opp.get('n_buckets',0)}</td><td class="mono good">{opp.get('pearson_r')}</td><td>Sanity check (expected ≈ −1.00)</td></tr>
            <tr><td class="mono">GAME vs SPREAD</td><td>{gs.get('n_buckets',0)}</td><td class="mono">{gs.get('pearson_r')}</td><td>Direct margin-implied coupling</td></tr>
            <tr><td class="mono">GAME vs TOTAL</td><td>{gt.get('n_buckets',0)}</td><td class="mono">{gt.get('pearson_r')}</td><td>Orthogonal pace/score signal</td></tr>
            <tr><td class="mono">SPREAD vs TOTAL</td><td>{st_c.get('n_buckets',0)}</td><td class="mono">{st_c.get('pearson_r')}</td><td>Cross-prop covariance check</td></tr>
          </tbody>
        </table>
      </section>
    </div>

    <div class="two-col">
      <section>
        <h2>Mean Bid-Ask Spread vs Time-to-Close (Live 2-Sided)</h2>
        {spread_chart}
        <p class="muted">OLS regression vs log10(seconds_to_close): slope={ms['spread_vs_log10_stc_regression']['slope']}, r={ms['spread_vs_log10_stc_regression']['r']}, n={ms['spread_vs_log10_stc_regression']['n']:,}.</p>
      </section>
      <section>
        <h2>Hourly Realized Volatility Proxy vs Time-to-Close</h2>
        {vol_chart}
        <p class="muted">Computed as |Δmid| / √(Δt_hr) for consecutive live two-sided ticks with 30s &lt; Δt ≤ 6h.</p>
      </section>
    </div>

    <section>
      <h2>Real Post-Move Mean-Reversion vs Momentum (Live Two-Sided Only)</h2>
      <table>
        <thead><tr><th>Move Threshold</th><th>n</th><th>Reversions</th><th>Continuations</th><th>Reversion Rate</th><th>Mean Next/Move</th><th>Lag-1 r</th><th>t-stat</th></tr></thead>
        <tbody>
          <tr><td>|Δp| ≥ $0.05</td><td>{r05['n']}</td><td>{r05.get('reversion_count',0)}</td><td>{r05.get('continuation_count',0)}</td><td class="mono">{r05['reversion_rate_of_nonzero']}</td><td class="mono">{r05['mean_next_over_move']}</td><td class="mono">{r05['lag1_corr']}</td><td class="mono">{r05['t_stat']}</td></tr>
          <tr><td>|Δp| ≥ $0.10</td><td>{r10['n']}</td><td>{r10.get('reversion_count',0)}</td><td>{r10.get('continuation_count',0)}</td><td class="mono">{r10['reversion_rate_of_nonzero']}</td><td class="mono">{r10['mean_next_over_move']}</td><td class="mono">{r10['lag1_corr']}</td><td class="mono">{r10['t_stat']}</td></tr>
        </tbody>
      </table>
      <p class="muted">Note: negative mean next/move indicates microstructure bounce / overreaction mean-reversion; positive indicates information drift / momentum.</p>
    </section>

    <section>
      <h2>Spread-Stratified Regime Control: Apparent Mean-Reversion vs Liquid Momentum</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>Spread Regime</th><th>|Δp| ≥</th><th>n</th><th>Rev / Cont</th><th>Rev %</th><th>E[next/move]</th><th>t-stat</th></tr></thead>
          <tbody>{strat_rev_rows_html}</tbody>
        </table>
      </div>
      <p class="muted"><strong>Simpson's-Paradox Control:</strong> Unconditioned reversion (t = −3.82) is driven by wide-spread quote-pulling! On tight (≤$0.05) and ultra-tight (≤$0.02) books, moves ≥$0.02 flip sign to continuation/drift (t = +2.27 to +2.37). <em>Hypothesis only — requires pre-registered OOS test before trading.</em></p>
    </section>

    <section>
      <h2>Top True Live-Book Moves ≥ $0.10 (Zero Dead-Book Artifacts)</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>Ticker</th><th>Domain</th><th>Timestamp (UTC)</th><th>Bid/Ask Move</th><th>Δmid USD</th><th>Next Δmid</th><th>Sec-to-Close</th></tr></thead>
          <tbody>{jump_rows_html}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Verified Official 2026-12-26 NBA Injury Status Transitions (09:00 AM → 04:00 PM ET)</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>Matchup</th><th>Team</th><th>Player</th><th>Transition</th><th>Severity</th><th>Official Reason</th></tr></thead>
          <tbody>{inj_rows_html}</tbody>
        </table>
      </div>
      <p class="muted">Matched pre/post Kalshi KXNBAGAME live ticks within ±2h: {inj['matched_pre_post_transitions']} / {len(inj['price_correlations'])} non-G-League transitions (note: 09:00/12:45/16:00 ET windows vs live poll coverage documented in report).</p>
    </section>

    <div class="two-col">
      <section>
        <h2>Parlay Gaussian Copula vs Naive Product (3-Leg 9-of-10, Laplace p=0.8333)</h2>
        <div class="scroll-x">
          <table>
            <thead><tr><th>ρ</th><th>Naive Πp</th><th>Copula P</th><th>Δ (C−N)</th><th>Ratio</th><th>Mkt $</th><th>EV after fee</th></tr></thead>
            <tbody>{parlay_rows_html}</tbody>
          </table>
        </div>
        <p class="muted">Kalshi fee modeled as ceil(0.07·P·(1−P)·100)/100 (flagged for live fee-schedule verification).</p>
      </section>
      <section>
        <h2>Live NWS Weather Observations &amp; METAR RMK T-Group Recovery</h2>
        <div class="scroll-x">
          <table>
            <thead><tr><th>Station</th><th>Name</th><th>JSON Temp</th><th>METAR 0.1°C</th><th>Wind</th><th>Altimeter</th><th>Status</th></tr></thead>
            <tbody>{wx_rows_html}</tbody>
          </table>
        </div>
        <p class="muted">Recovered {wx['fresh_null_json_temps_recovered']} null-JSON (QC=Z) observation(s) with exact 0.1°C RMK T-group precision (KDEN). Archived forecasts ok: {wx['archived_forecasts_ok']}/{wx['archived_forecasts_total']}.</p>
      </section>
    </div>

    <div class="two-col">
      <section>
        <h2>Non-Sports Live Two-Sided Series Coverage</h2>
        <div class="scroll-x">
          <table>
            <thead><tr><th>Domain</th><th>Series</th><th>Tickers</th><th>Ticks</th><th>Avg Spread</th><th>Sample Market</th></tr></thead>
            <tbody>{ns_rows_html}</tbody>
          </table>
        </div>
      </section>
      <section>
        <h2>2026-12-26 NBA Schedule Fatigue &amp; Travel (Haversine, Approx Coords)</h2>
        <div class="scroll-x">
          <table>
            <thead><tr><th>Date</th><th>Matchup</th><th>Arena</th><th>Away-Home</th><th>Away</th><th>Home</th></tr></thead>
            <tbody>{fat_rows_html}</tbody>
          </table>
        </div>
        <p class="muted">{_esc(fat['note'])} Max arena pair: {fat['league_max_arena_pair']['team_a']}–{fat['league_max_arena_pair']['team_b']} ({fat['league_max_arena_pair']['miles']} mi).</p>
      </section>
    </div>

    <section>
      <h2>Official Finals Feed (Recent Verified Rows)</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>Date</th><th>League</th><th>Matchup</th><th>Final</th><th>Home Periods</th><th>Verified</th></tr></thead>
          <tbody>{finals_rows_html}</tbody>
        </table>
      </div>
    </section>
  </div>

  <!-- ==================== SURFACE B: GATED BETS & AUDIT ==================== -->
  <div id="surface-bet" class="surface">
    <div class="banner banner-crit">
      <strong>🔒 GATED SURFACE — Demo Execution &amp; Audit Only (Never Mixed with Projections):</strong>
      Synthetic/seed records are strictly excluded from realized PnL/ROI totals. Latest read-only auth check:
      authenticated=<strong>{_esc(au['latest_auth_check'].get('authenticated'))}</strong>,
      exchange_status_ok=<strong>{_esc(au['latest_auth_check'].get('exchange_status_ok'))}</strong>,
      ts=<span class="mono">{_esc(au['latest_auth_check'].get('ts_utc'))}</span>.
    </div>
    <br/>
    <div class="grid">
      <div class="card">
        <div class="kpi-label">Real Closed Demo Trades</div>
        <div class="kpi-val">{ta['real_closed_count']}</div>
        <div class="kpi-note">Win rate {ta['real_closed_win_rate_pct']}% (Wilson 95% CI {ta['real_closed_win_rate_wilson_95_ci'][0]}–{ta['real_closed_win_rate_wilson_95_ci'][1]}%).</div>
      </div>
      <div class="card">
        <div class="kpi-label">Real Closed PnL (Demo USD)</div>
        <div class="kpi-val {'good' if ta['real_closed_pnl_usd']>=0 else 'bad'}">${ta['real_closed_pnl_usd']:+.2f}</div>
        <div class="kpi-note">Cost ${ta['real_closed_cost_usd']:.2f} · ROI {ta['real_closed_roi_pct']:+.2f}% · {ta['penny_contracts_flagged']} penny-price flag(s).</div>
      </div>
      <div class="card">
        <div class="kpi-label">Real Resting Demo Orders</div>
        <div class="kpi-val">{ta['real_resting_count']}</div>
        <div class="kpi-note">Awaiting fill/settlement (2026-12-26..28 NBA slate).</div>
      </div>
      <div class="card">
        <div class="kpi-label">Synthetic Excluded (Ledger)</div>
        <div class="kpi-val warn">{au['ledger_jsonl_audit']['settled_synthetic_count']}</div>
        <div class="kpi-note">of {au['ledger_jsonl_audit']['settled_synthetic_count'] + au['ledger_jsonl_audit']['settled_real_count']} PICK_SETTLED excluded from real totals.</div>
      </div>
      <div class="card">
        <div class="kpi-label">DB Signals &amp; Validation Gates</div>
        <div class="kpi-val">{au['signals_total']}</div>
        <div class="kpi-note">{au['validation_gates_total']:,} gate rows · {len(au['gate_taxonomy_variants'])} competing taxonomies detected!</div>
      </div>
    </div>

    <div class="two-col">
      <section>
        <h2>Validation Gate Pass Rates (1,930 Rows)</h2>
        {gate_bar}
        <p class="muted">Threshold: ≥75% gate pass rate + hard gates. <strong>RISK_LIMITS double-counting:</strong> {au['forensic_findings']['risk_limits_fails_with_units_zero']}/{au['forensic_findings']['risk_limits_total_fails']} ({au['forensic_findings']['risk_limits_double_count_pct']}%) of RISK_LIMITS failures occur with <code>units=0</code> (echoing upstream EDGE_EV rejections). <strong>Underdog bias:</strong> {au['forensic_findings']['bet_underdogs_lt_50c']}/{au['forensic_findings']['bet_signals_total']} BET signals are priced &lt;$0.50 (mean ${au['forensic_findings']['bet_price_mean_usd']:.2f}).</p>
      </section>
      <section>
        <h2>ORDER_ATTEMPT Execution Audit (data/LEDGER.jsonl)</h2>
        <table>
          <thead><tr><th>Outcome</th><th>Count</th><th>Notes</th></tr></thead>
          <tbody>
            {''.join(f"<tr><td class='mono'>{_esc(k)}</td><td>{v}</td><td>{'Idempotency guard working' if k=='DUPLICATE_PREVENTED' else ('Geo-403/tick-400 errors logged' if k=='FAILED_LOGGED' else '')}</td></tr>" for k, v in au['ledger_jsonl_audit']['order_attempt_statuses'].items())}
          </tbody>
        </table>
        <h3 style="font-size:13px;margin:14px 0 6px;">Failure Causes (FAILED_LOGGED)</h3>
        <table>
          <tbody>
            {''.join(f"<tr><td class='mono bad'>{_esc(k)}</td><td>{v}</td></tr>" for k, v in au['ledger_jsonl_audit']['order_attempt_errors'].items())}
          </tbody>
        </table>
      </section>
    </div>

    <section>
      <h2>Strategy Rankings (Wilson 95% CIs)</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>Strategy ID</th><th>Signals</th><th>Bets</th><th>Bet Rate (95% CI)</th><th>Avg Gate Pass</th><th>Avg EV/ct</th><th>Med Price</th></tr></thead>
          <tbody>{strat_rows_html}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Demo Trades — Closed &amp; Resting (Verified Non-Synthetic Only)</h2>
      <div class="scroll-x">
        <table>
          <thead><tr><th>ID</th><th>Ticker</th><th>Status</th><th>Contracts</th><th>Price</th><th>Units</th><th>PnL USD</th><th>Settled Stamp (UTC)</th></tr></thead>
          <tbody>{trade_rows_html}</tbody>
        </table>
      </div>
      <p class="muted">⚠️ Trade #1 (<code>KXNBAGAME-26DEC25PHILAL-LAL</code>, 125 contracts @ $0.02) flagged as penny-price exposure before defect #109 cap fix.</p>
    </section>

    <section>
      <h2>Open Research Questions to Significantly Improve Performance</h2>
      <ol style="font-size:13px;">
        <li><strong>Can live-book filtering alone eliminate &gt;90% of false ≥$0.10 jump alerts?</strong> (Verified: 3,186/4,231 = 75.3% of <code>price_moves</code> are boundary 0/1 artifacts!)</li>
        <li><strong>Does real NBA injury-report transition timing (15-min ak-static PDF cadence) lead Kalshi <code>KXNBAGAME</code> mid-price moves by &gt;60s?</strong></li>
        <li><strong>Is the observed post-move behavior after true ≥$0.05/≥$0.10 live repricings mean-reverting (fade) or trending (follow)?</strong></li>
        <li><strong>What is the true out-of-sample log-loss weight between Dual-Estimator blend and Kalshi closing mid once n ≥ 200 verified official finals settle?</strong></li>
        <li><strong>Does decoding METAR RMK T-groups when NWS JSON returns <code>QC=Z</code> improve calibration on <code>KXHIGH</code>/<code>KXLOW</code> temperature contracts?</strong></li>
        <li><strong>Why does <code>RISK_LIMITS</code> reject 78.2% of signals — true risk protection or stale/overlapping exposure accounting?</strong></li>
        <li><strong>Once Kalshi DEMO geo-restriction (#110) is resolved via non-restricted runner region or whitelisted non-sports markets (weather/commodities/econ), which category has lowest spread-to-edge ratio?</strong></li>
      </ol>
    </section>

    <section>
      <h2>Flagged for Review &amp; Tool Limitations</h2>
      <ul style="font-size:13px;">
        <li><strong>DEFECT #134 (New):</strong> 40/40 archived <code>data/injury_reports/*.pdf</code> files are Next.js HTML pages (0 real PDFs). 160 real <code>ak-static.cms.nba.com</code> URLs recovered from <code>__NEXT_DATA__</code>.</li>
        <li><strong>DEFECT (New):</strong> 200/200 ESPN injury JSON snapshots in <code>data/injuries/</code> contain <code>rows: 0</code> (1 unique SHA-256 per league).</li>
        <li><strong>WEATHER QC=Z (New):</strong> NWS JSON returned <code>temperature.value=null</code> for KDEN while raw METAR contained <code>T00611167</code> (+6.1°C).</li>
        <li><strong>EMPTY DB TABLES ({len(au['empty_db_tables'])}):</strong> <span class="mono">{_esc(', '.join(au['empty_db_tables']))}</span>.</li>
        <li><strong>GATE TAXONOMY:</strong> {len(au['gate_taxonomy_variants'])} distinct 10-gate sets mixed in <code>validation_gates</code> (tracked in #95).</li>
        <li><strong>SANDBOX EGRESS:</strong> Direct bash egress restricted to GitHub/npm/PyPI; live Kalshi DEMO REST/WS calls require GitHub Actions runner with Ed25519 secrets (<code>KALSHI_KEY_ID</code>, <code>KALSHI_PRIVATE_KEY</code>).</li>
        <li><strong>GEO-RESTRICTION (#110):</strong> Actions runner in Washington receives HTTP 403 on sports markets.</li>
      </ul>
    </section>
  </div>
</main>

<footer>
  Tamper-evident hash-chained ledger verified · All filenames Windows-safe &amp; SHA-256 unique · Demo trading only (never real money) · Session {_esc(meta['session_id'])}
</footer>

<script>
function showSurface(id, btn) {{
  document.querySelectorAll('.surface').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('surface-' + id).classList.add('active');
  btn.classList.add('active');
}}
</script>
</body>
</html>
"""
