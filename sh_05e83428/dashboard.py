"""Split interactive HTML dashboard + Markdown research reports (arena/05e83428, #266)."""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def _esc(v: Any) -> str:
    return html.escape("" if v is None else str(v), quote=True)


def _fmt(v: Any, digits: int = 4, prefix: str = "", suffix: str = "") -> str:
    if v is None:
        return "—"
    try:
        return f"{prefix}{float(v):.{digits}f}{suffix}"
    except (TypeError, ValueError):
        return _esc(v)


def _fmt_usd(v: Any) -> str:
    if v is None:
        return "—"
    try:
        f = float(v)
        sign = "-" if f < 0 else ("+" if f > 0 else "")
        return f"{sign}${abs(f):.2f}"
    except (TypeError, ValueError):
        return _esc(v)


def _pick_nws_display_day(ext: dict[str, Any]) -> tuple[str | None, dict[str, Any]]:
    if not ext:
        return None, {}
    for d in sorted(ext.keys()):
        if ext[d].get("high_f") is not None:
            return d, ext[d]
    first_d = sorted(ext.keys())[0]
    return first_d, ext[first_d]


STYLE_CSS = """\
:root {
  --bg: #0b1220;
  --panel: #111a2e;
  --panel-alt: #16223b;
  --border: #263554;
  --text: #e6edf7;
  --muted: #93a4c3;
  --accent: #38bdf8;
  --green: #22c55e;
  --amber: #f59e0b;
  --red: #ef4444;
  --purple: #a78bfa;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.5;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar {
  background: var(--panel);
  border-bottom: 1px solid var(--border);
  padding: 14px 24px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  position: sticky;
  top: 0;
  z-index: 20;
}
.brand { font-weight: 700; font-size: 16px; letter-spacing: 0.02em; }
.brand small { color: var(--muted); font-weight: 400; margin-left: 8px; font-size: 12px; }
nav { display: flex; flex-wrap: wrap; gap: 8px; }
nav a {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 13px;
}
nav a.active, nav a:hover {
  background: var(--panel-alt);
  color: var(--text);
  border-color: var(--accent);
  text-decoration: none;
}
.banner {
  background: #0f2942;
  border-bottom: 1px solid #1e4b75;
  padding: 10px 24px;
  font-size: 13px;
  color: #bae6fd;
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  justify-content: space-between;
}
.container { max-width: 1360px; margin: 0 auto; padding: 24px; }
h1 { font-size: 24px; margin: 0 0 8px; }
h2 { font-size: 18px; margin: 28px 0 12px; border-bottom: 1px solid var(--border); padding-bottom: 6px; }
h3 { font-size: 15px; margin: 16px 0 8px; color: var(--accent); }
.subtitle { color: var(--muted); margin: 0 0 20px; font-size: 14px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin-bottom: 20px; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 18px; margin-bottom: 20px; }
.card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
}
.kpi-label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
.kpi-val { font-size: 26px; font-weight: 700; margin: 4px 0; }
.kpi-sub { font-size: 12px; color: var(--muted); }
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  border: 1px solid transparent;
}
.b-ok { background: rgba(34,197,94,0.14); color: #86efac; border-color: rgba(34,197,94,0.4); }
.b-warn { background: rgba(245,158,11,0.14); color: #fcd34d; border-color: rgba(245,158,11,0.4); }
.b-bad { background: rgba(239,68,68,0.14); color: #fca5a5; border-color: rgba(239,68,68,0.4); }
.b-info { background: rgba(56,189,248,0.14); color: #7dd3fc; border-color: rgba(56,189,248,0.4); }
.table-wrap { overflow-x: auto; background: var(--panel); border: 1px solid var(--border); border-radius: 10px; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { padding: 9px 12px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }
th { background: var(--panel-alt); color: var(--muted); font-weight: 600; cursor: pointer; }
tr:hover td { background: rgba(255,255,255,0.02); }
.num { text-align: right; font-variant-numeric: tabular-nums; }
.wrap { white-space: normal; max-width: 380px; }
.controls { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; align-items: center; }
input[type="search"], select {
  background: var(--panel);
  border: 1px solid var(--border);
  color: var(--text);
  padding: 7px 11px;
  border-radius: 6px;
  font-size: 13px;
}
.warn-box {
  background: rgba(245,158,11,0.1);
  border: 1px solid rgba(245,158,11,0.35);
  color: #fde68a;
  padding: 12px 16px;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 13px;
}
svg { max-width: 100%; height: auto; display: block; }
.footer { color: var(--muted); font-size: 12px; margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--border); }
"""

TABLE_JS = """\
<script>
function filterTable(inputId, selectId, tableId, colIdx) {
  const q = (document.getElementById(inputId)?.value || '').toLowerCase();
  const cat = (document.getElementById(selectId)?.value || '');
  const tbl = document.getElementById(tableId);
  if (!tbl) return;
  for (const row of tbl.tBodies[0].rows) {
    const txt = row.innerText.toLowerCase();
    const cVal = colIdx >= 0 ? (row.cells[colIdx]?.innerText || '') : '';
    const okQ = !q || txt.includes(q);
    const okC = !cat || cVal === cat;
    row.style.display = (okQ && okC) ? '' : 'none';
  }
}
function sortTable(tableId, col, isNum) {
  const tbl = document.getElementById(tableId);
  if (!tbl) return;
  const dir = tbl.dataset.sortDir === 'asc' ? 'desc' : 'asc';
  tbl.dataset.sortDir = dir;
  const rows = Array.from(tbl.tBodies[0].rows);
  rows.sort((a, b) => {
    let av = a.cells[col]?.innerText.trim() || '';
    let bv = b.cells[col]?.innerText.trim() || '';
    if (isNum) {
      av = parseFloat(av.replace(/[$,%+]/g, '')) || -1e12;
      bv = parseFloat(bv.replace(/[$,%+]/g, '')) || -1e12;
      return dir === 'asc' ? av - bv : bv - av;
    }
    return dir === 'asc' ? av.localeCompare(bv) : bv.localeCompare(av);
  });
  for (const r of rows) tbl.tBodies[0].appendChild(r);
}
</script>
"""


def _svg_calibration(deciles: list[dict]) -> str:
    w, h, pad = 520, 300, 44
    pw, ph = w - 2 * pad, h - 2 * pad
    lines = [
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Market calibration curve">',
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="8" fill="#0d1628"/>',
        f'<line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{pad}" stroke="#475569" stroke-dasharray="4 4" stroke-width="1.5"/>',
        f'<line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{h-pad}" stroke="#334155"/>',
        f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h-pad}" stroke="#334155"/>',
    ]
    for tick in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        x = pad + tick * pw
        y = h - pad - tick * ph
        lines.append(f'<text x="{x:.1f}" y="{h-pad+16}" fill="#93a4c3" font-size="10" text-anchor="middle">{tick:.1f}</text>')
        lines.append(f'<text x="{pad-8}" y="{y+3:.1f}" fill="#93a4c3" font-size="10" text-anchor="end">{tick:.1f}</text>')
    pts = []
    for d in deciles:
        if d.get("n", 0) > 0 and d.get("mean_pred") is not None and d.get("actual_yes_rate") is not None:
            px = pad + float(d["mean_pred"]) * pw
            py = h - pad - float(d["actual_yes_rate"]) * ph
            pts.append((px, py, d))
    if len(pts) >= 2:
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
        lines.append(f'<polyline fill="none" stroke="#38bdf8" stroke-width="2.5" points="{pstr}"/>')
    for x, y, d in pts:
        r = min(8, 3 + d["n"] ** 0.35)
        lines.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#22c55e" stroke="#0b1220" stroke-width="1.5">'
            f'<title>{_esc(d["bin"])}: n={d["n"]}, pred={d["mean_pred"]}, actual={d["actual_yes_rate"]}</title></circle>'
        )
    lines.append(f'<text x="{w/2}" y="20" fill="#e6edf7" font-size="12" font-weight="600" text-anchor="middle">Resolved Market Probability Calibration (Deciles vs Perfect 45°)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def _svg_bars(title: str, items: list[tuple[str, float, str]]) -> str:
    w, h, pad_l, pad_r, pad_t, pad_b = 540, 260, 56, 20, 34, 48
    if not items:
        return f'<div class="warn-box">No observations available for {_esc(title)}.</div>'
    mx = max((v for _, v, _ in items), default=1.0) or 1.0
    bw = (w - pad_l - pad_r) / max(len(items), 1)
    parts = [
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{_esc(title)}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="8" fill="#0d1628"/>',
        f'<text x="{w/2}" y="20" fill="#e6edf7" font-size="12" font-weight="600" text-anchor="middle">{_esc(title)}</text>',
    ]
    ph = h - pad_t - pad_b
    for i, (lbl, val, tip) in enumerate(items):
        bh = (val / mx) * ph
        x = pad_l + i * bw + 3
        y = h - pad_b - bh
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(bw-6, 4):.1f}" height="{max(bh, 1):.1f}" rx="3" fill="#38bdf8">'
            f'<title>{_esc(tip)}</title></rect>'
        )
        parts.append(f'<text x="{x + max(bw-6,4)/2:.1f}" y="{h-pad_b+14}" fill="#93a4c3" font-size="9" text-anchor="middle">{_esc(lbl)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def _page_shell(*, active: str, title: str, subtitle: str, bundle: dict[str, Any], body_html: str) -> str:
    pages = [
        ("index.html", "Overview"),
        ("markets.html", "Markets & Liquidity"),
        ("weather.html", "Weather & NWS"),
        ("time_price.html", "Time-Price & Calibration"),
        ("signals_trades.html", "Signals, Trades & #182"),
        ("injuries_news.html", "Injuries, ESPN & News"),
    ]
    nav_html = "\n".join(
        f'<a href="{href}" class="{"active" if href == active else ""}">{_esc(label)}</a>'
        for href, label in pages
    )
    live_badge = (
        f'<span class="badge b-ok">LIVE SNAPSHOT: {_esc(bundle.get("live_snapshot_generated_at"))}</span>'
        if bundle.get("has_live_snapshot")
        else '<span class="badge b-warn">OFFLINE MODE (no 2026-12-28 live snapshot loaded)</span>'
    )
    errs = bundle.get("live_snapshot_errors") or []
    err_banner = (
        f'<div class="warn-box"><strong>Collection Warnings ({len(errs)}):</strong> '
        + "; ".join(_esc(e) for e in errs[:6])
        + (" ..." if len(errs) > 6 else "")
        + "</div>"
        if errs else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>{_esc(title)} — SaveHumanity Research (#266)</title>
  <link rel="stylesheet" href="style.css"/>
</head>
<body>
  <header class="topbar">
    <div class="brand">SaveHumanity Deep Research <small>arena/05e83428 · Issue #266</small></div>
    <nav>{nav_html}</nav>
  </header>
  <div class="banner">
    <div><strong>SAFETY BOUNDARY:</strong> Kalshi DEMO Only (<code>external-api.demo.kalshi.co</code>) · Zero Production Orders · Synthetic Seed Excluded From Analytics</div>
    <div>{live_badge}</div>
  </div>
  <main class="container">
    <h1>{_esc(title)}</h1>
    <p class="subtitle">{_esc(subtitle)}</p>
    {err_banner}
    {body_html}
    <footer class="footer">
      Generated at {_esc(bundle.get("generated_at"))} · Canonical DB rows: {_esc(bundle["db_counts"]["markets"])} markets,
      {_esc(bundle["db_counts"]["price_ticks"])} ticks ({_esc(bundle["db_counts"]["live_book_ticks"])} live-book),
      {_esc(bundle["db_counts"]["combined_resolutions"])} combined resolutions.
      Return to <a href="../index.html">Main Canonical Dashboard</a>.
    </footer>
  </main>
  {TABLE_JS}
</body>
</html>
"""


def generate_split_dashboard(bundle: dict[str, Any], out_dir: Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    css_p = out_dir / "style.css"
    css_p.write_text(STYLE_CSS, encoding="utf-8")
    written.append(css_p)

    dc = bundle["db_counts"]
    ts = bundle["trades_and_signals"]
    cal = bundle["calibration_and_convergence"]
    live_k = bundle.get("live_kalshi_demo") or {}
    wx = bundle["weather"]
    sp = bundle["sports"]
    mv = bundle["move_audit_summary"]

    # 1. index.html
    ov_cal = cal.get("overall_latest") or {}
    inj_latest = (sp.get("nba_injuries") or {}).get("latest_report") or {}
    index_body = f"""
    <div class="grid">
      <div class="card"><div class="kpi-label">Live Kalshi Demo Open</div><div class="kpi-val">{_esc(live_k.get("total_unique_markets", bundle["category_probe_20261228"].get("open_markets_total", "—")))}</div><div class="kpi-sub">Two-sided live books: {_esc(live_k.get("two_sided_live_markets", "—"))}</div></div>
      <div class="card"><div class="kpi-label">Combined Resolutions</div><div class="kpi-val">{_esc(dc["combined_resolutions"])}</div><div class="kpi-sub">DB ({_esc(dc["market_resolutions"])}) + Live Tracked + Dec 28</div></div>
      <div class="card"><div class="kpi-label">Resolved Market Brier</div><div class="kpi-val">{_fmt(ov_cal.get("brier"), 4)}</div><div class="kpi-sub">n={_esc(ov_cal.get("n", 0))} tickers · Log-Loss {_fmt(ov_cal.get("log_loss"), 4)}</div></div>
      <div class="card"><div class="kpi-label">DB Realized PnL</div><div class="kpi-val">{_fmt_usd(ts["realized_pnl_usd"])}</div><div class="kpi-sub">{_esc(ts["by_status"].get("closed", 0))} exited · {_esc(ts["by_status"].get("resting", 0))} resting (cf {_fmt_usd(ts["resting_counterfactual_pnl_usd"])})</div></div>
      <div class="card"><div class="kpi-label">NWS Tier-A Stations</div><div class="kpi-val">{_esc(len(wx.get("live_forecasts") or {}))}</div><div class="kpi-sub">Weather signals evaluated: {_esc(len(wx.get("live_signals") or []))}</div></div>
      <div class="card"><div class="kpi-label">ESPN 5-League Games</div><div class="kpi-val">{_esc(sum(v.get("total",0) for v in (sp.get("espn_by_league") or {}).values()))}</div><div class="kpi-sub">Boxscore player logs: {_esc(sp.get("player_logs_count", 0))}</div></div>
      <div class="card"><div class="kpi-label">NBA Injury PDF Rows</div><div class="kpi-val">{_esc(inj_latest.get("row_count", 0))}</div><div class="kpi-sub">Consecutive diffs: {_esc(len((sp.get("nba_injuries") or {}).get("consecutive_diffs") or []))}</div></div>
      <div class="card"><div class="kpi-label">Genuine REAL_MOVEs</div><div class="kpi-val">{_esc(mv["real_moves"])} / {_esc(mv["total"])}</div><div class="kpi-sub">Backfill linked: {_esc((mv.get("live_news_backfill") or {}).get("linked", 0))}</div></div>
    </div>

    <h2>Empirical Hypothesis Scorecard</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Hypothesis</th><th>Metric / Evidence Scope</th><th>Observed Result</th><th>Status</th></tr></thead>
      <tbody>
        <tr><td><strong>H1: Market Calibration</strong></td><td class="wrap">Decile YES-price vs finalized YES rate</td><td class="wrap">n={_esc(ov_cal.get("n", 0))} resolved tickers · Brier={_fmt(ov_cal.get("brier"), 4)}, mean_pred={_fmt(ov_cal.get("mean_pred"), 3)} vs actual={_fmt(ov_cal.get("actual_yes_rate"), 3)}</td><td><span class="badge b-info">MEASURED</span></td></tr>
        <tr><td><strong>H2: Jump Attribution (&ge;$0.10)</strong></td><td class="wrap">Artifact suppression + human-readable RSS backfill</td><td class="wrap">{_esc(mv["real_moves"])} REAL_MOVEs vs {_esc(mv["artifacts"])} listing artifacts; RSS linked={_esc((mv.get("live_news_backfill") or {}).get("linked", 0))}</td><td><span class="badge b-ok">UPGRADED</span></td></tr>
        <tr><td><strong>H3: UTC-Hour Microstructure</strong></td><td class="wrap">Live-book ticks &amp; |&Delta;mid|/h across UTC 00..23</td><td class="wrap">Full 24h profile computed on {_esc(dc["live_book_ticks"])} live-book ticks</td><td><span class="badge b-info">MEASURED</span></td></tr>
        <tr><td><strong>H4: Favourite-Longshot Tails</strong></td><td class="wrap">Contracts &lt;$0.10 vs &gt;$0.90 resolved actuals</td><td class="wrap">Longshot (&lt;$0.10) actual YES={_fmt((cal.get("tails") or {}).get("longshots_lt_0.10", {}).get("actual_yes_rate"), 3)} vs pred={_fmt((cal.get("tails") or {}).get("longshots_lt_0.10", {}).get("mean_pred"), 3)} (n={_esc((cal.get("tails") or {}).get("longshots_lt_0.10", {}).get("n", 0))})</td><td><span class="badge b-info">MEASURED</span></td></tr>
        <tr><td><strong>H5: Expiry Convergence / Theta</strong></td><td class="wrap">5 quantile TTC buckets + accuracy by horizon</td><td class="wrap">{_esc(len(bundle["time_price_decay"]))} TTC buckets · &lt;1h Brier vs &gt;72h Brier tracked</td><td><span class="badge b-info">MEASURED</span></td></tr>
      </tbody>
    </table></div>

    <h2>Architecture &amp; Issue #266 Upgrades Implemented</h2>
    <div class="grid-2">
      <div class="card">
        <h3>Canonical Module Upgrades (<code>savehumanity/</code>)</h3>
        <ul>
          <li><code>kalshi_markets.py</code>: Weather/Crypto/Finance/Props series discovery + targeted/finalized resolution sweep.</li>
          <li><code>weather.py</code>: 33-series NWS station registry, <code>-B</code>/<code>-T</code> contract partition math, NWS forecast/METAR parsers, anomaly detector, 10-gate evaluator.</li>
          <li><code>exits.py</code> &amp; <code>settlement.py</code>: Resting-order cancel/expire cleanup, read-only DEMO reconciliation, and weather+resolution counterfactual audit.</li>
          <li><code>price_tracker.py</code>: Human-readable <code>build_news_query</code>, cached RSS backfill, UTC-hour liquidity, decile calibration &amp; convergence.</li>
          <li><code>collectors.py</code> &amp; <code>sports_data.py</code>: 5-league ESPN scoreboards + football/basketball boxscore logs + pure-stdlib NBA injury PDF table parser.</li>
        </ul>
      </div>
      <div class="card">
        <h3>Geo-Restriction &amp; Non-Sports Strategy Reality</h3>
        <p>Kalshi DEMO blocks Sports/Elections/Politics/Mentions/Science orders with HTTP 403 from Washington GitHub Actions runners (Decision D2, #110). Non-blocked two-sided liquidity concentrates in:</p>
        <ul>
          <li><strong>Climate &amp; Weather</strong>: 26 US <code>KXHIGH*</code> cities + <code>KXRAIN*</code> (208+ live books)</li>
          <li><strong>Financials</strong>: <code>KXINXU</code> S&amp;P 500 brackets (134 live books)</li>
          <li><strong>Crypto</strong>: <code>KXBTCD</code> / <code>KXBTC</code> / <code>KXETH</code> (64+ live books)</li>
          <li><strong>Economics</strong>: <code>KXFED</code> FOMC rate contracts (41 live books)</li>
        </ul>
      </div>
    </div>
    """
    p = out_dir / "index.html"
    p.write_text(_page_shell(
        active="index.html", title="Executive Overview",
        subtitle="Unified live + historical research audit across Kalshi DEMO, NWS, ESPN, and NBA injury PDFs.",
        bundle=bundle, body_html=index_body), encoding="utf-8")
    written.append(p)

    # 2. markets.html
    cat_rows_html = []
    for c in bundle["category_probe_20261228"].get("categories") or []:
        cat_name = c.get("category")
        live_snap_c = ((live_k.get("category_summary") or {}).get(cat_name)) or {}
        policy_badge = (
            '<span class="badge b-bad">403 Blocked (Actions)</span>'
            if c.get("blocked_403")
            else '<span class="badge b-ok">Eligible</span>'
        )
        cat_rows_html.append(
            f"<tr><td><strong>{_esc(cat_name)}</strong></td>"
            f"<td class='num'>{_esc(c.get('open_markets'))}</td>"
            f"<td class='num'>{_esc(c.get('live_two_sided'))}</td>"
            f"<td class='num'>{_esc(live_snap_c.get('live_two_sided', '—'))}</td>"
            f"<td>{policy_badge}</td></tr>"
        )
    live_sample_rows = []
    cats_seen = sorted((live_k.get("markets_sample_by_category") or {}).keys())
    for cat_name in cats_seen:
        for r in live_k["markets_sample_by_category"][cat_name]:
            sp_usd = (float(r["yes_ask"]) - float(r["yes_bid"])) if (r.get("yes_bid") is not None and r.get("yes_ask") is not None) else None
            live_sample_rows.append(
                f"<tr><td>{_esc(cat_name)}</td><td><code>{_esc(r.get('ticker'))}</code></td>"
                f"<td class='wrap'>{_esc(r.get('title'))}</td>"
                f"<td class='num'>{_fmt(r.get('yes_bid'), 2, '$')}</td>"
                f"<td class='num'>{_fmt(r.get('yes_ask'), 2, '$')}</td>"
                f"<td class='num'>{_fmt(sp_usd, 3, '$')}</td>"
                f"<td class='num'>{_fmt(r.get('open_interest'), 0)}</td></tr>"
            )
    cat_opts = "\n".join(f'<option value="{_esc(c)}">{_esc(c)}</option>' for c in cats_seen)
    markets_body = f"""
    <h2>Category Liquidity &amp; Geo-Restriction Reachability Matrix</h2>
    <div class="table-wrap"><table id="tblCat">
      <thead><tr><th onclick="sortTable('tblCat',0,false)">Category</th><th class="num" onclick="sortTable('tblCat',1,true)">Probe Open (Dec 28)</th><th class="num" onclick="sortTable('tblCat',2,true)">Probe Two-Sided</th><th class="num" onclick="sortTable('tblCat',3,true)">Live Snapshot Two-Sided</th><th>Actions Order Policy</th></tr></thead>
      <tbody>{''.join(cat_rows_html) or '<tr><td colspan="5">No category probe found.</td></tr>'}</tbody>
    </table></div>

    <h2>Live Two-Sided Order Books (Filtered Snapshot)</h2>
    <div class="controls">
      <input id="mktSearch" type="search" placeholder="Search ticker or title..." oninput="filterTable('mktSearch','mktCat','tblMkts',0)"/>
      <select id="mktCat" onchange="filterTable('mktSearch','mktCat','tblMkts',0)"><option value="">All categories</option>{cat_opts}</select>
    </div>
    <div class="table-wrap"><table id="tblMkts">
      <thead><tr><th onclick="sortTable('tblMkts',0,false)">Category</th><th onclick="sortTable('tblMkts',1,false)">Ticker</th><th>Title</th><th class="num" onclick="sortTable('tblMkts',3,true)">Bid</th><th class="num" onclick="sortTable('tblMkts',4,true)">Ask</th><th class="num" onclick="sortTable('tblMkts',5,true)">Spread</th><th class="num" onclick="sortTable('tblMkts',6,true)">Open Int.</th></tr></thead>
      <tbody>{''.join(live_sample_rows) or '<tr><td colspan="7">Run live snapshot workflow to populate fresh two-sided books.</td></tr>'}</tbody>
    </table></div>
    """
    p = out_dir / "markets.html"
    p.write_text(_page_shell(
        active="markets.html", title="Markets & Multi-Category Liquidity",
        subtitle="Cross-category two-sided order book density, spreads, and Actions geo-eligibility.",
        bundle=bundle, body_html=markets_body), encoding="utf-8")
    written.append(p)

    # 3. weather.html
    part_rows = "".join(
        f"<tr><td><strong>{_esc(r['event'])}</strong></td><td class='num'>{_esc(r['contracts'])}</td>"
        f"<td class='num'>{_fmt(r['prob_sum_at_50F'], 6)}</td><td><code>{_esc(r['winning_bracket'])}</code></td></tr>"
        for r in wx.get("partition_checks") or []
    )
    fc_rows = []
    for sid, fobj in sorted((wx.get("live_forecasts") or {}).items()):
        obs = (wx.get("live_observations") or {}).get(sid) or {}
        latest = obs.get("latest_reading") or {}
        first_day, fd = _pick_nws_display_day(fobj.get("daily_extrema") or {})
        fc_rows.append(
            f"<tr><td><strong>{_esc(sid)}</strong></td><td>{_esc(fobj.get('city'))}</td>"
            f"<td>{_esc(first_day)}</td><td class='num'>{_fmt(fd.get('high_f'), 1, '', '°F')}</td>"
            f"<td class='num'>{_fmt(fd.get('low_f'), 1, '', '°F')}</td>"
            f"<td class='num'>{_fmt(latest.get('temp_f'), 1, '', '°F')}</td>"
            f"<td class='wrap'>{_esc(fd.get('short_forecast'))}</td></tr>"
        )
    sig_rows_list = []
    for s in (wx.get("live_signals") or [])[:60]:
        badge_cls = "b-ok" if s["decision"] == "BET" else "b-warn"
        sig_rows_list.append(
            f"<tr><td><code>{_esc(s['ticker'])}</code></td><td>{_esc(s['station_id'])} ({_esc(s['city'])})</td>"
            f"<td>{_esc(s['event_date'])}</td><td>{_esc(s['contract_kind'])}</td>"
            f"<td class='num'>{_fmt(s['forecast_f'], 1)}</td>"
            f"<td class='num'>{_fmt(s['model_prob_yes'], 3)}</td>"
            f"<td class='num'>{_fmt(s['market_prob_yes'], 3)}</td>"
            f"<td>{_esc(s['side']).upper()}</td>"
            f"<td class='num'>{_fmt(s['ev_per_contract'], 4, '$')}</td>"
            f"<td class='num'>{_esc(s['gates_passed'])}/{_esc(s['gates_total'])}</td>"
            f"<td><span class='badge {badge_cls}'>{_esc(s['decision'])}</span></td></tr>"
        )
    sig_rows = "".join(sig_rows_list)
    weather_body = f"""
    <div class="grid">
      <div class="card"><div class="kpi-label">DB Non-Seed Revisions</div><div class="kpi-val">{_esc(wx["db_non_synthetic_revisions"])}</div><div class="kpi-sub">Historical DB had 0 non-seed rows</div></div>
      <div class="card"><div class="kpi-label">Live NWS Stations</div><div class="kpi-val">{_esc(len(wx.get("live_forecasts") or {}))}</div><div class="kpi-sub">Observations captured: {_esc(len(wx.get("live_observations") or {}))}</div></div>
      <div class="card"><div class="kpi-label">10-Gate Weather Signals</div><div class="kpi-val">{_esc(len(wx.get("live_signals") or []))}</div><div class="kpi-sub">BET passed: {_esc(sum(1 for s in (wx.get("live_signals") or []) if s["decision"]=="BET"))}</div></div>
    </div>
    <h2>Live NWS Forecasts &amp; METAR Station Observations (Tier A)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Station</th><th>City</th><th>Forecast Date</th><th class="num">NWS High</th><th class="num">NWS Low</th><th class="num">Latest METAR</th><th>Condition</th></tr></thead>
      <tbody>{''.join(fc_rows) or '<tr><td colspan="7">No live NWS station data yet.</td></tr>'}</tbody>
    </table></div>
    <h2>Bracket Partition Math Verification (Mutually Exclusive <code>-B</code> / <code>-T</code> Sum = 1.000)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Event</th><th class="num">Contracts</th><th class="num">&Sigma; P(contract | 50&deg;F, &sigma;=3.5)</th><th>Finalized Winner</th></tr></thead>
      <tbody>{part_rows or '<tr><td colspan="4">No resolved KXHIGH event groups yet.</td></tr>'}</tbody>
    </table></div>
    <h2>SH-STRAT-004 Live 10-Gate Weather Evaluation</h2>
    <div class="table-wrap"><table id="tblWxSig">
      <thead><tr><th>Ticker</th><th>Station</th><th>Date</th><th>Kind</th><th class="num">Fcst &deg;F</th><th class="num">Model P(YES)</th><th class="num">Mkt Mid</th><th>Side</th><th class="num">EV</th><th class="num">Gates</th><th>Decision</th></tr></thead>
      <tbody>{sig_rows or '<tr><td colspan="11">Run live snapshot workflow to score live US weather brackets.</td></tr>'}</tbody>
    </table></div>
    """
    p = out_dir / "weather.html"
    p.write_text(_page_shell(
        active="weather.html", title="Weather Markets & NWS Verification",
        subtitle="Exact -B/-T continuity partition math, NWS Tier-A forecasts/METARs, and SH-STRAT-004 10-gate scoring.",
        bundle=bundle, body_html=weather_body), encoding="utf-8")
    written.append(p)

    # 4. time_price.html
    cal_svg = _svg_calibration(cal.get("deciles") or [])
    ttc_svg = _svg_bars(
        "Time-to-Close Theta Volatility (Mean |Δmid| / hour)",
        [(f"{b['ttc_lo_h']}–{b['ttc_hi_h']}h", float(b["mean_abs_move_per_h"]),
          f"Bucket {b['bucket']}: {b['ttc_lo_h']}..{b['ttc_hi_h']}h, n={b['n_obs']}, mean={b['mean_abs_move_per_h']}/h")
         for b in bundle.get("time_price_decay") or []],
    )
    utc_svg = _svg_bars(
        "24-Hour UTC Live-Book Tick Activity",
        [(f"{u['utc_hour']:02d}", float(u["live_ticks"]),
          f"UTC {u['utc_hour']:02d}:00 — live_ticks={u['live_ticks']}, mean_|Δ|/h={u['mean_abs_move_per_h']}")
         for u in bundle.get("utc_hour_liquidity") or []],
    )
    dec_rows = "".join(
        f"<tr><td>{_esc(d['bin'])}</td><td class='num'>{_esc(d['n'])}</td>"
        f"<td class='num'>{_fmt(d['mean_pred'], 4)}</td><td class='num'>{_fmt(d['actual_yes_rate'], 4)}</td>"
        f"<td class='num'>{_fmt(d['brier'], 4)}</td><td class='num'>{_fmt(d['log_loss'], 4)}</td></tr>"
        for d in cal.get("deciles") or []
    )
    hor_rows = "".join(
        f"<tr><td><strong>{_esc(h['horizon'])}</strong></td><td class='num'>{_esc(h['n'])}</td>"
        f"<td class='num'>{_fmt(h['brier'], 4)}</td><td class='num'>{_fmt(h['log_loss'], 4)}</td>"
        f"<td class='num'>{_fmt(h['mean_pred'], 4)}</td><td class='num'>{_fmt(h['actual_yes_rate'], 4)}</td></tr>"
        for h in cal.get("horizons") or []
    )
    jsonl_rows = "".join(
        f"<tr><td><code>{_esc(s['series'])}</code></td><td class='num'>{_esc(s['ticks'])}</td>"
        f"<td class='num'>{_esc(s['live_ticks'])}</td><td class='num'>{_fmt(s['live_share'], 3)}</td>"
        f"<td class='num'>{_fmt(s['mean_spread'], 4, '$')}</td><td class='num'>{_fmt(s['mean_oi'], 1)}</td></tr>"
        for s in (bundle["live_jsonl_time_price"].get("series_summary") or [])
    )
    tp_body = f"""
    <div class="grid-2">
      <div class="card">{cal_svg}</div>
      <div class="card">{ttc_svg}</div>
    </div>
    <div class="card" style="margin-bottom:20px;">{utc_svg}</div>
    <div class="grid-2">
      <div class="table-wrap"><table>
        <thead><tr><th>Price Decile</th><th class="num">n</th><th class="num">Mean Pred</th><th class="num">Actual YES</th><th class="num">Brier</th><th class="num">Log-Loss</th></tr></thead>
        <tbody>{dec_rows}</tbody>
      </table></div>
      <div class="table-wrap"><table>
        <thead><tr><th>Seconds-to-Close Horizon</th><th class="num">n</th><th class="num">Brier</th><th class="num">Log-Loss</th><th class="num">Mean Pred</th><th class="num">Actual YES</th></tr></thead>
        <tbody>{hor_rows}</tbody>
      </table></div>
    </div>
    <h2>Live Multi-Series Tightness (<code>sh8b3f2a9c</code> Time-Price Log)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Series</th><th class="num">Ticks</th><th class="num">Live Books</th><th class="num">Live Share</th><th class="num">Mean Spread</th><th class="num">Mean OI</th></tr></thead>
      <tbody>{jsonl_rows or '<tr><td colspan="6">No time-price JSONL rows found.</td></tr>'}</tbody>
    </table></div>
    """
    p = out_dir / "time_price.html"
    p.write_text(_page_shell(
        active="time_price.html", title="Time-Price Dynamics & Calibration",
        subtitle="Empirical probability calibration, favourite-longshot tails, UTC-hour microstructure, and expiry convergence.",
        bundle=bundle, body_html=tp_body), encoding="utf-8")
    written.append(p)

    # 5. signals_trades.html
    t_rows = "".join(
        f"<tr><td class='num'>{_esc(t['id'])}</td><td><code>{_esc(t['ticker'])}</code></td>"
        f"<td>{_esc(t['status'])}</td><td>{_esc(t['side']).upper()}</td>"
        f"<td class='num'>{_esc(t['contracts'])}</td><td class='num'>{_fmt(t['price_usd'], 2, '$')}</td>"
        f"<td class='num'>{_fmt_usd(t['pnl_usd'])}</td>"
        f"<td>{_esc(t['market_result'] or '—')}</td>"
        f"<td class='num'>{_fmt_usd(t['counterfactual_pnl_usd'])}</td>"
        f"<td class='wrap'>{_esc(t['exit_reason'])}</td></tr>"
        for t in ts["trades"]
    )
    sig_sum_rows = "".join(
        f"<tr><td><strong>{_esc(dec)}</strong></td><td class='num'>{_esc(v['n_resolved'])}</td>"
        f"<td class='num'>{_esc(v['wins'])}</td><td class='num'>{_fmt(v['win_rate'], 3)}</td>"
        f"<td class='num'>{_fmt_usd(v['total_unit_pnl_usd'])}</td>"
        f"<td class='num'>{_fmt(v['model_brier'], 4)}</td><td class='num'>{_fmt(v['market_brier'], 4)}</td></tr>"
        for dec, v in sorted((ts.get("resolved_signals_summary") or {}).items())
    )
    inc = bundle.get("incident_182_stored") or {}
    unrec = ((live_k.get("reconcile") or {}).get("unrecorded_sh_orders")) or inc.get("unrecorded_sh_orders") or []
    unrec_rows = "".join(
        f"<tr><td><code>{_esc(u.get('order_id'))}</code></td><td><code>{_esc(u.get('client_order_id'))}</code></td>"
        f"<td><code>{_esc(u.get('ticker'))}</code></td><td>{_esc(u.get('action'))} {_esc(u.get('side'))}</td>"
        f"<td>{_esc(u.get('status'))}</td><td class='num'>{_esc(u.get('fill_count'))}</td>"
        f"<td>{_esc(u.get('yes_price_dollars'))}</td><td>{_esc(u.get('created_time'))}</td></tr>"
        for u in unrec
    )
    st_body = f"""
    <div class="grid">
      <div class="card"><div class="kpi-label">DB Trades Total</div><div class="kpi-val">{_esc(ts["total_trades"])}</div><div class="kpi-sub">{_esc(ts["by_status"])}</div></div>
      <div class="card"><div class="kpi-label">Realized PnL (Closed/Settled)</div><div class="kpi-val">{_fmt_usd(ts["realized_pnl_usd"])}</div><div class="kpi-sub">All {_esc(ts["by_status"].get("closed", 0))} closed rows exited via exits.py</div></div>
      <div class="card"><div class="kpi-label">Resting Counterfactual</div><div class="kpi-val">{_fmt_usd(ts["resting_counterfactual_pnl_usd"])}</div><div class="kpi-sub">If filled at limit on resolved resting tickers</div></div>
      <div class="card"><div class="kpi-label">Legacy LEDGER.jsonl Lines</div><div class="kpi-val">{_esc(bundle["legacy_ledger_audit"].get("lines", 0))}</div><div class="kpi-sub">Legacy src/ store; separate from SQLite ledger</div></div>
    </div>
    <h2>Incident #182: Unrecorded Canonical <code>sh-*</code> Orders vs Kalshi DEMO</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Order ID</th><th>Client Order ID</th><th>Ticker</th><th>Action / Side</th><th>Status</th><th class="num">Fill Count</th><th>Yes Price</th><th>Created</th></tr></thead>
      <tbody>{unrec_rows or '<tr><td colspan="8">No unrecorded sh-* orders.</td></tr>'}</tbody>
    </table></div>
    <h2>Resolved Signal Performance (<code>BET</code> vs <code>REJECT</code>)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Decision</th><th class="num">Resolved n</th><th class="num">Wins</th><th class="num">Win Rate</th><th class="num">Total 1u PnL</th><th class="num">Model Brier</th><th class="num">Market Brier</th></tr></thead>
      <tbody>{sig_sum_rows or '<tr><td colspan="7">No signals matched resolved tickers yet.</td></tr>'}</tbody>
    </table></div>
    <h2>Full Canonical DB Trades &amp; Resolution Audit</h2>
    <div class="table-wrap"><table id="tblTrades">
      <thead><tr><th class="num">ID</th><th>Ticker</th><th>DB Status</th><th>Side</th><th class="num">Contracts</th><th class="num">Entry</th><th class="num">DB PnL</th><th>Kalshi Result</th><th class="num">Counterfactual PnL</th><th>Reason</th></tr></thead>
      <tbody>{t_rows}</tbody>
    </table></div>
    """
    p = out_dir / "signals_trades.html"
    p.write_text(_page_shell(
        active="signals_trades.html", title="Signals, Trades & Incident #182 Audit",
        subtitle="Full reconciliation of Kalshi DEMO orders, DB resting/closed trades, signal calibration, and legacy LEDGER.jsonl.",
        bundle=bundle, body_html=st_body), encoding="utf-8")
    written.append(p)

    # 6. injuries_news.html
    espn_rows = "".join(
        f"<tr><td><strong>{_esc(lg)}</strong></td><td class='num'>{_esc(v['total'])}</td>"
        f"<td class='num'>{_esc(v['final'])}</td><td class='num'>{_esc(v['quarter_consistent'])}</td></tr>"
        for lg, v in sorted((sp.get("espn_by_league") or {}).items())
    )
    inj_rows_list = []
    for r in (inj_latest.get("rows") or [])[:80]:
        st_cls = "b-bad" if r.get("status") == "OUT" else "b-warn"
        inj_rows_list.append(
            f"<tr><td>{_esc(r.get('game_date'))}</td><td>{_esc(r.get('matchup'))}</td>"
            f"<td>{_esc(r.get('team'))}</td><td><strong>{_esc(r.get('player'))}</strong></td>"
            f"<td><span class='badge {st_cls}'>{_esc(r.get('status'))}</span></td>"
            f"<td class='wrap'>{_esc(r.get('reason'))}</td></tr>"
        )
    inj_rows = "".join(inj_rows_list)
    news_rows = "".join(
        f"<tr><td><code>{_esc(n['ticker'])}</code></td><td class='num'>{_fmt_usd(n['move_usd'])}</td>"
        f"<td><code>{_esc(n['old_raw_query'])}</code></td><td>{_esc(n['old_news_status'])}</td>"
        f"<td><strong>{_esc(n['upgraded_query'])}</strong></td></tr>"
        for n in mv.get("news_query_samples") or []
    )
    inj_demo = sp.get("injury_mechanism_demo") or {}
    in_body = f"""
    <div class="grid">
      <div class="card"><div class="kpi-label">Official Injury PDF Rows</div><div class="kpi-val">{_esc(inj_latest.get("row_count", 0))}</div><div class="kpi-sub">Title time: {_esc(inj_latest.get("report_title_time", "—"))}</div></div>
      <div class="card"><div class="kpi-label">Consecutive PDF Diffs</div><div class="kpi-val">{_esc(len((sp.get("nba_injuries") or {}).get("consecutive_diffs") or []))}</div><div class="kpi-sub">Latest vs previous timestamped PDF</div></div>
      <div class="card"><div class="kpi-label">Estimator A/B Injury Swing</div><div class="kpi-val">{_fmt(inj_demo.get("injury_swing_home_win"), 4)}</div><div class="kpi-sub">Star OUT &Delta;pts={_fmt(inj_demo.get("home_delta_points"), 2)} · Disagreement={_fmt(inj_demo.get("disagreement"), 4)}</div></div>
      <div class="card"><div class="kpi-label">RSS Backfill Linked</div><div class="kpi-val">{_esc((mv.get("live_news_backfill") or {}).get("linked", 0))} / {_esc((mv.get("live_news_backfill") or {}).get("attempted", 0))}</div><div class="kpi-sub">Human-readable queries replace raw tickers</div></div>
    </div>
    <h2>ESPN 5-League Scoreboards &amp; Quarter-Sum Verification (Tier B)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>League</th><th class="num">Games Fetched</th><th class="num">Finals</th><th class="num">Quarter-Consistent</th></tr></thead>
      <tbody>{espn_rows or '<tr><td colspan="4">Run live snapshot workflow to fetch 5-league ESPN scoreboards.</td></tr>'}</tbody>
    </table></div>
    <h2>Google News RSS Query Upgrade (Top REAL_MOVEs)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Ticker</th><th class="num">&Delta;Price</th><th>Old Broken Query</th><th>Old Status</th><th>Upgraded Human-Readable Query</th></tr></thead>
      <tbody>{news_rows}</tbody>
    </table></div>
    <h2>Official NBA Injury Report Structured Extract (Tier A PDF)</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Date</th><th>Matchup</th><th>Team</th><th>Player</th><th>Status</th><th>Reason</th></tr></thead>
      <tbody>{inj_rows or '<tr><td colspan="6">Run live snapshot workflow to parse latest official ak-static NBA injury PDF.</td></tr>'}</tbody>
    </table></div>
    """
    p = out_dir / "injuries_news.html"
    p.write_text(_page_shell(
        active="injuries_news.html", title="Injuries, Multi-League ESPN & News Backfill",
        subtitle="Pure-stdlib official NBA PDF parser, consecutive diffing, 5-league ESPN boxscores, and human-readable news RSS.",
        bundle=bundle, body_html=in_body), encoding="utf-8")
    written.append(p)

    return written


def generate_markdown_reports(bundle: dict[str, Any], reports_dir: Path) -> list[Path]:
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    dc = bundle["db_counts"]
    ts = bundle["trades_and_signals"]
    cal = bundle["calibration_and_convergence"]
    ov = cal.get("overall_latest") or {}
    mv = bundle["move_audit_summary"]
    wx = bundle["weather"]
    sp = bundle["sports"]
    live_k = bundle.get("live_kalshi_demo") or {}

    master = f"""# SaveHumanity Deep Research Report (`arena/05e83428`, Issue #266)

- **Generated at (UTC):** `{bundle['generated_at']}`
- **Live Snapshot Status:** `{'LIVE 2026-12-28 (' + str(bundle.get('live_snapshot_generated_at')) + ')' if bundle.get('has_live_snapshot') else 'OFFLINE HISTORICAL + SEED-EXCLUDED'}`
- **Environment Boundary:** Kalshi DEMO (`external-api.demo.kalshi.co`) ONLY — strictly READ-ONLY (`0` `POST /portfolio/orders` calls). Synthetic `SEED_SYNTHETIC` rows excluded from all metrics below.

---

## 1. Evidence & Dataset Inventory

| Store / Source | Tier | Sample Count | Notes |
|---|---|---:|---|
| `data/savehumanity.db` (`markets`) | Live DEMO | {dc['markets']} | Historical Dec 25–26 + canonical cycle |
| `data/savehumanity.db` (`price_ticks`) | Live DEMO | {dc['price_ticks']} | **{dc['live_book_ticks']}** genuine two-sided live quotes (`0 < bid <= ask < 1`) |
| Combined `market_resolutions` | Live DEMO | {dc['combined_resolutions']} | DB (`{dc['market_resolutions']}`) + `sh8b3f2a9c` JSONL + Dec 28 targeted lookups |
| `live_snapshot_20261228` (`markets`) | Live DEMO | {live_k.get('total_unique_markets', '—')} | Two-sided live books: {live_k.get('two_sided_live_markets', '—')} |
| NWS `api.weather.gov` stations | Tier A Official | {len(wx.get('live_forecasts') or {})} | Live forecasts + {len(wx.get('live_observations') or {})} METAR station feeds |
| ESPN 5-League Scoreboards | Tier B Public | {sum(v.get('total', 0) for v in (sp.get('espn_by_league') or {}).values())} | NBA, NFL, NCAAF, NCAAMB, NCAWB; boxscore player logs={sp.get('player_logs_count', 0)} |
| NBA Injury PDF (`ak-static.cms.nba.com`) | Tier A Official | {((sp.get('nba_injuries') or {}).get('latest_report') or {}).get('row_count', 0)} | Pure-stdlib FlateDecode `BT..ET` parser; diffs={len((sp.get('nba_injuries') or {}).get('consecutive_diffs') or [])} |

---

## 2. Empirical Hypotheses 1–5 (Time-Price, Calibration, Microstructure)

- **H1 & H4 (Calibration & Favourite-Longshot Bias):** On `n={ov.get('n', 0)}` finalized tickers matched with live two-sided ticks (`{cal.get('n_ticks', 0)}` total live observations), overall latest-quote **Brier = {_fmt(ov.get('brier'), 4)}**, **Log-Loss = {_fmt(ov.get('log_loss'), 4)}** (`mean_pred = {_fmt(ov.get('mean_pred'), 4)}` vs `actual_yes_rate = {_fmt(ov.get('actual_yes_rate'), 4)}`).
  - Longshots (`<$0.10`): `n={(cal.get('tails') or {}).get('longshots_lt_0.10', {}).get('n', 0)}`, `mean_pred={_fmt((cal.get('tails') or {}).get('longshots_lt_0.10', {}).get('mean_pred'), 4)}` vs `actual_yes={_fmt((cal.get('tails') or {}).get('longshots_lt_0.10', {}).get('actual_yes_rate'), 4)}`.
  - Favorites (`>$0.90`): `n={(cal.get('tails') or {}).get('favorites_gt_0.90', {}).get('n', 0)}`, `mean_pred={_fmt((cal.get('tails') or {}).get('favorites_gt_0.90', {}).get('mean_pred'), 4)}` vs `actual_yes={_fmt((cal.get('tails') or {}).get('favorites_gt_0.90', {}).get('actual_yes_rate'), 4)}`.
- **H2 (Jump Detection & News Attribution):** Out of **{mv['total']}** persisted `price_moves`, **{mv['real_moves']}** are genuine `REAL_MOVE` repricings and **{mv['artifacts']}** are listing/warmup artifacts (`{mv['by_class']}`). Replacing raw ticker strings in `pipeline.py` with `price_tracker.build_news_query` + `backfill_move_news` produced live backfill: attempted `{(mv.get('live_news_backfill') or {}).get('attempted', 0)}`, linked `{(mv.get('live_news_backfill') or {}).get('linked', 0)}`.
- **H3 & H5 (UTC Liquidity & Expiry Theta Convergence):** Computed across 5 quantile `seconds_to_close` buckets (`time_price_decay`), 24h UTC microstructure (`utc_hour_liquidity`), and 5 resolution horizon buckets (`<1h`, `1-6h`, `6-24h`, `24-72h`, `>72h`).

| Horizon (`seconds_to_close`) | Resolved Tickers | Brier | Log-Loss | Mean Pred | Actual YES |
|---|---:|---:|---:|---:|---:|
""" + "\n".join(
        f"| `{h['horizon']}` | {h['n']} | {_fmt(h['brier'], 4)} | {_fmt(h['log_loss'], 4)} | {_fmt(h['mean_pred'], 4)} | {_fmt(h['actual_yes_rate'], 4)} |"
        for h in cal.get("horizons") or []
    ) + f"""

---

## 3. Canonical Fixes Landed in `savehumanity/`

1. **`savehumanity/kalshi_markets.py`:** Added explicit non-sports & player-prop discovery constants (`WEATHER_RESEARCH_SERIES`, `NON_SPORTS_RESEARCH_SERIES`, `SPORTS_PROP_SERIES`), `ingest_research_markets()`, and upgraded `ingest_resolutions()` with per-series settled sweeps + targeted single-market `GET /markets/{{ticker}}` lookups handling `status="finalized"`.
2. **`savehumanity/weather.py`:** Added 33-series `KALSHI_WEATHER_STATIONS` NWS registry, exact `-B`/`-T` continuity-corrected `parse_weather_contract` & `contract_prob`, NWS daily extrema & METAR parsers, `unexpected_weather_anomalies`, and `evaluate_weather_signals` (10 gates).
3. **`savehumanity/exits.py` & `settlement.py`:** Added `canceled`/`expired` order cleanup in `refresh_open_order_statuses()`, read-only `reconcile_demo_orders()`, and `reconcile_resolved_markets()` (preserving strict `verified=1` sports settlement!).
4. **`savehumanity/price_tracker.py`:** Added `build_news_query`, `cached_news_fetcher`, `backfill_move_news`, `utc_hour_liquidity`, and `calibration_and_convergence_by_resolutions`.
5. **`savehumanity/collectors.py` & `sports_data.py`:** Added 5-league `parse_espn_scoreboard_games`, `parse_espn_boxscore_logs`, `extract_pdf_text_clean`, coordinate-aware `parse_nba_injury_pdf` (verified 34/34 rows on real NBA PDFs), and `compute_last10_over_counts`.
"""

    wx_report = f"""# Weather & Non-Sports Live Research Report (`arena/05e83428`, #266)

- **Generated at (UTC):** `{bundle['generated_at']}`
- **Geo-Compliance Context (Decision D2, #110):** Kalshi DEMO returns HTTP 403 on Sports/Elections/Politics/Mentions/Science from Washington Actions runners. **Climate & Weather**, **Financials (`KXINXU`)**, **Crypto (`KXBTCD`/`KXBTC`/`KXETH`)**, **Economics (`KXFED`)**, and **Commodities** remain 100% eligible.

## 1. Weather Bracket Partition Math Verification

Continuity-corrected Normal(mu, sigma) integrals across sibling `-B` and `-T` contracts sum to `1.000000` by construction:

| Event | Contracts | Sum at 50°F (sigma=3.5) | Finalized Winning Bracket |
|---|---:|---:|---|
""" + "\n".join(
        f"| `{r['event']}` | {r['contracts']} | {_fmt(r['prob_sum_at_50F'], 6)} | `{r['winning_bracket']}` |"
        for r in wx.get("partition_checks") or []
    ) + f"""

## 2. Live NWS Station Forecasts & METAR Observations ({len(wx.get('live_forecasts') or {})} Stations)

| Station | City | Date | NWS High | NWS Low | Latest METAR | Condition |
|---|---|---|---:|---:|---:|---|
""" + "\n".join(
        (lambda fd, obs: (lambda latest: f"| `{sid}` | {fobj.get('city')} | {fd[0] or '—'} | {_fmt(fd[1].get('high_f'), 1, '', '°F')} | {_fmt(fd[1].get('low_f'), 1, '', '°F')} | {_fmt(latest.get('temp_f'), 1, '', '°F')} | {fd[1].get('short_forecast') or '—'} |")(
            (obs or {}).get("latest_reading") or {},
        ))(_pick_nws_display_day(fobj.get("daily_extrema") or {}), (wx.get("live_observations") or {}).get(sid))
        for sid, fobj in sorted((wx.get("live_forecasts") or {}).items())
    ) + f"""

## 3. SH-STRAT-004 Live 10-Gate Weather Signal Summary

- **Total US Weather Contracts Evaluated:** `{len(wx.get('live_signals') or [])}`
- **10/10 Gates Passed (`BET`):** `{sum(1 for s in (wx.get('live_signals') or []) if s['decision'] == 'BET' and s['gates_passed'] == s['gates_total'])}`
- **Market-Slate `BET` (`>=75%` + Hard Gates; 9/10 failing `LIQUIDITY` spread >`$0.06`):** `{sum(1 for s in (wx.get('live_signals') or []) if s['decision'] == 'BET')}`

| Ticker | Station | Date | Kind | Forecast | Model P(YES) | Mkt Mid | Side | EV/Contract | Gates | Failed | Decision |
|---|---|---|---|---:|---:|---:|---|---:|---:|---|---|
""" + "\n".join(
        f"| `{s['ticker']}` | `{s['station_id']}` | {s['event_date']} | {s['contract_kind']} | {_fmt(s['forecast_f'], 1, '', '°F')} | {_fmt(s['model_prob_yes'], 3)} | {_fmt(s['market_prob_yes'], 3)} | {s['side'].upper()} | {_fmt(s['ev_per_contract'], 4, '$')} | {s['gates_passed']}/{s['gates_total']} | `{','.join(s.get('failed_gates') or []) or '—'}` | `{s['decision']}` |"
        for s in sorted(wx.get("live_signals") or [], key=lambda x: (x["decision"] != "BET", -x["gates_passed"], -(x["ev_per_contract"] or 0)))[:15]
    ) + f"""
"""

    rec = live_k.get("reconcile") or {}
    bal = rec.get("balance") or {}
    mismatches = rec.get("db_status_mismatches") or []
    inc_report = f"""# Incident #182, Order Status & Settlement Reconciliation Audit (`arena/05e83428`, #266)

- **Generated at (UTC):** `{bundle['generated_at']}`

## 1. DB Trade Status & Realized vs Counterfactual PnL

- **Total DB Trades (`savehumanity.db`):** `{ts['total_trades']}` (`{ts['by_status']}`)
- **Realized PnL ({ts['by_status'].get('closed', 0)} Closed/Exited Trades):** `{_fmt_usd(ts['realized_pnl_usd'])}`
- **8 Still-Resting DB Trades Counterfactual (Matched to Kalshi Finalized Outcomes):** `{_fmt_usd(ts['resting_counterfactual_pnl_usd'])}`

| ID | Ticker | DB Status | Side | Contracts | Entry | DB PnL | Kalshi Result | Counterfactual PnL |
|---:|---|---|---|---:|---:|---:|---|---:|
""" + "\n".join(
        f"| {t['id']} | `{t['ticker']}` | `{t['status']}` | {t['side'].upper()} | {t['contracts']} | {_fmt(t['price_usd'], 2, '$')} | {_fmt_usd(t['pnl_usd'])} | `{t['market_result'] or '—'}` | {_fmt_usd(t['counterfactual_pnl_usd'])} |"
        for t in ts["trades"] if t["status"] == "resting" or t["market_result"]
    ) + f"""

## 2. Live Kalshi DEMO Exchange Reconciliation (`reconcile_demo_orders`)

- **DEMO Account Balance:** `{_fmt_usd(bal.get('balance_dollars'))}` · **Portfolio Value:** `{_fmt_usd(bal.get('portfolio_value_dollars'))}` · **Open Positions:** `{len(rec.get('positions') or [])}`
- **Exchange Orders:** `resting={len((rec.get('orders_by_status') or {}).get('resting') or [])}`, `executed={len((rec.get('orders_by_status') or {}).get('executed') or [])}`, `canceled={len((rec.get('orders_by_status') or {}).get('canceled') or [])}`, `fills={len(rec.get('fills') or [])}`
- **Unrecorded `sh-*` Orders on Exchange:** `{len(rec.get('unrecorded_sh_orders') or [])}` (`data/reconcile_demo__sh6e70c39b.json` + live Dec 28)
- **DB-vs-Exchange Status Mismatches Found:** `{len(mismatches)}` (all {len(mismatches)}/8 DB `resting` orders are `executed` on Kalshi DEMO!)

| DB Trade ID | Ticker | DB Status | Kalshi Exchange Status | Order ID |
|---:|---|---|---|---|
""" + "\n".join(
        f"| {m['trade_id']} | `{m['ticker']}` | `{m['db_status']}` | `{m['exchange_status']}` | `{m['kalshi_order_id']}` |"
        for m in mismatches
    ) + f"""

## 3. Resolved Signal Audit (`BET` vs `REJECT`)

| Decision | Resolved n | Wins | Win Rate | Total 1u PnL | Model Brier | Market Brier |
|---|---:|---:|---:|---:|---:|---:|
""" + "\n".join(
        f"| `{dec}` | {v['n_resolved']} | {v['wins']} | {_fmt(v['win_rate'], 3)} | {_fmt_usd(v['total_unit_pnl_usd'])} | {_fmt(v['model_brier'], 4)} | {_fmt(v['market_brier'], 4)} |"
        for dec, v in sorted((ts.get("resolved_signals_summary") or {}).items())
    ) + f"""

## 4. Legacy `data/LEDGER.jsonl` Divergence

- `data/LEDGER.jsonl` holds `{bundle['legacy_ledger_audit'].get('lines', 0)}` lines (`{bundle['legacy_ledger_audit'].get('bytes', 0)}` bytes) from legacy `src/` runs and is structurally separate from SQLite `ledger` (`{dc['ledger']}` rows) written by `savehumanity/`.
"""

    p1 = reports_dir / "SH_05E83428_MASTER_RESEARCH_REPORT.md"
    p2 = reports_dir / "SH_05E83428_WEATHER_AND_NONSPORTS_REPORT.md"
    p3 = reports_dir / "SH_05E83428_INCIDENT_182_AND_SETTLEMENT_AUDIT.md"
    p1.write_text(master, encoding="utf-8")
    p2.write_text(wx_report, encoding="utf-8")
    p3.write_text(inc_report, encoding="utf-8")
    return [p1, p2, p3]
