#!/usr/bin/env python3
"""Build isolated dual-surface HTML dashboard for sh_6ba32357.

Reads:
  - data/sh_6ba32357__study_results.json
  - data/sh_6ba32357__gate_ablation_results.json
Writes:
  - dashboard/sh_6ba32357__index.html
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY_JSON = ROOT / "data" / "sh_6ba32357__study_results.json"
ABLATION_JSON = ROOT / "data" / "sh_6ba32357__gate_ablation_results.json"
OUT_HTML = ROOT / "dashboard" / "sh_6ba32357__index.html"


def build_html(study: dict, ablation: dict) -> str:
    led = study["ledger_audit"]
    sim = study["simulations"]
    pm = study["price_moves"]
    res = study["resolutions"]

    cat_rows = "\n".join(
        f"<tr><td>{html.escape(str(c['category']))}</td>"
        f"<td class='num'>{c['count']:,}</td>"
        f"<td class='num'>{c['avg_spread_usd'] if c['avg_spread_usd'] is not None else 'n/a'}</td>"
        f"<td class='num'>{c['total_volume']:,}</td>"
        f"<td class='num'>{c['total_open_interest']:,}</td></tr>"
        for c in study["markets_by_category"]
    )

    tick_rows = "\n".join(
        f"<tr><td>{html.escape(b['bucket'])}</td>"
        f"<td class='num'>{b['ticks']:,}</td>"
        f"<td class='num'>{b['avg_price_usd'] if b['avg_price_usd'] is not None else 'n/a'}</td>"
        f"<td class='num'>{b['avg_spread_usd'] if b['avg_spread_usd'] is not None else 'n/a'}</td></tr>"
        for b in study["price_ticks_curve"]
    )

    gate_rows = "\n".join(
        f"<tr><td><code>{html.escape(a['dropped_gate'])}</code></td>"
        f"<td class='num'>{a['times_failed']}</td>"
        f"<td class='num'>{a['eligible_75_without_gate']}</td>"
        f"<td class='num'>+{a['delta_vs_baseline']}</td></tr>"
        for a in ablation["gate_ablation"]
    )

    trade_rows = "\n".join(
        f"<tr><td class='num'>{t['trade_id']}</td>"
        f"<td><code>{html.escape(str(t['ticker']))}</code></td>"
        f"<td>{html.escape(str(t['side']))}</td>"
        f"<td>{html.escape(str(t['status']))}</td>"
        f"<td class='num'>{t['contracts']}</td>"
        f"<td class='num'>{t['price_usd']}</td>"
        f"<td class='num'>{t['units']}</td>"
        f"<td class='num'>{t['ev_per_contract'] if t['ev_per_contract'] is not None else 'n/a'}</td>"
        f"<td>{html.escape(t['gates_passed'])}</td>"
        f"<td>{html.escape(', '.join(t['failed_gates']) if t['failed_gates'] else 'none')}</td></tr>"
        for t in ablation["trades"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>SaveHumanity — Isolated Dual-Surface Dashboard (sh_6ba32357)</title>
<style>
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 0; background: #0f172a; color: #e2e8f0; line-height: 1.5; }}
  header {{ padding: 1.25rem 2rem; background: #1e293b; border-bottom: 1px solid #334155; }}
  header h1 {{ margin: 0 0 0.35rem 0; font-size: 1.35rem; }}
  .stamp {{ font-size: 0.85rem; color: #94a3b8; }}
  .badge {{ display: inline-block; padding: 0.15rem 0.5rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }}
  .ok {{ background: #065f46; color: #d1fae5; }}
  .proj {{ background: #1d4ed8; color: #dbeafe; }}
  .bet {{ background: #9a3412; color: #ffedd5; }}
  main {{ max-width: 1180px; margin: 0 auto; padding: 1.5rem 2rem 3rem; }}
  .surface {{ background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 1.25rem 1.5rem; margin-bottom: 1.5rem; }}
  .surface h2 {{ margin-top: 0; font-size: 1.15rem; display: flex; align-items: center; gap: 0.5rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.75rem; margin: 1rem 0; }}
  .kpi {{ background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 0.75rem 0.9rem; }}
  .kpi .label {{ font-size: 0.75rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.2rem; font-weight: 700; margin-top: 0.2rem; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 0.75rem; font-size: 0.86rem; }}
  th, td {{ padding: 0.45rem 0.6rem; border-bottom: 1px solid #334155; text-align: left; }}
  th {{ color: #cbd5e1; background: #0f172a; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82rem; color: #93c5fd; }}
  .note {{ font-size: 0.85rem; color: #cbd5e1; background: #0f172a; border-left: 3px solid #f59e0b; padding: 0.65rem 0.9rem; margin-top: 1rem; }}
</style>
</head>
<body>
<header>
  <h1>SaveHumanity — Dual-Surface Research Dashboard (<code>sh_6ba32357</code>)</h1>
  <div class="stamp">
    Ledger Seal: <span class="badge ok">{led['total_entries']} entries · {led['chain_links_broken']} broken links</span>
    &nbsp;|&nbsp; Generated UTC: <code>{html.escape(study['generated_at_utc'])}</code>
    &nbsp;|&nbsp; Issue #208 · Read-only DB audit
  </div>
</header>
<main>
  <section class="surface" id="projection-surface">
    <h2><span class="badge proj">PROJECTION</span> Safe-to-Publish Market &amp; Estimator Diagnostics</h2>
    <div class="kpis">
      <div class="kpi"><div class="label">Headline |A−B| Disagreement</div><div class="val">{sim['mean_disagreement']}</div></div>
      <div class="kpi"><div class="label">Disagreement SD / Max</div><div class="val">{sim['stdev_disagreement']} / {sim['max_disagreement']}</div></div>
      <div class="kpi"><div class="label">Markets Audited</div><div class="val">{study['table_counts'].get('markets', 0):,}</div></div>
      <div class="kpi"><div class="label">Price Moves ≥ $0.10</div><div class="val">{pm['total']:,}</div></div>
      <div class="kpi"><div class="label">Resolved Archive</div><div class="val">{res['total_resolutions']:,}</div></div>
    </div>
    <h3>Markets by Category</h3>
    <table>
      <thead><tr><th>Category</th><th class="num">Markets</th><th class="num">Avg Spread (USD)</th><th class="num">Total Volume</th><th class="num">Open Interest</th></tr></thead>
      <tbody>{cat_rows}</tbody>
    </table>
    <h3>Price-USD vs Seconds-to-Close Curve</h3>
    <table>
      <thead><tr><th>Bucket</th><th class="num">Ticks</th><th class="num">Avg Price (USD)</th><th class="num">Avg Spread (USD)</th></tr></thead>
      <tbody>{tick_rows}</tbody>
    </table>
  </section>

  <section class="surface" id="bet-surface">
    <h2><span class="badge bet">BET</span> Gated Validation Funnel &amp; Demo Trade Reasoning</h2>
    <div class="kpis">
      <div class="kpi"><div class="label">Signals Evaluated</div><div class="val">{ablation['signals_total']}</div></div>
      <div class="kpi"><div class="label">Eligible ≥ 75%</div><div class="val">{ablation['eligible_75_pct']}</div></div>
      <div class="kpi"><div class="label">Strict 10/10</div><div class="val">{ablation['eligible_strict_100_pct']}</div></div>
      <div class="kpi"><div class="label">Demo Trades Recorded</div><div class="val">{len(ablation['trades'])}</div></div>
      <div class="kpi"><div class="label">Mean Signal EV</div><div class="val">{ablation['mean_ev_per_contract']}</div></div>
    </div>
    <h3>Single-Gate Ablation (Bottleneck Ranking)</h3>
    <table>
      <thead><tr><th>Dropped Gate</th><th class="num">Times Failed</th><th class="num">Eligible ≥75% Without</th><th class="num">Delta</th></tr></thead>
      <tbody>{gate_rows}</tbody>
    </table>
    <h3>Every Demo Trade Reasoning Table</h3>
    <table>
      <thead><tr><th class="num">ID</th><th>Ticker</th><th>Side</th><th>Status</th><th class="num">Qty</th><th class="num">Price</th><th class="num">Units</th><th class="num">EV</th><th>Gates</th><th>Failed Gates</th></tr></thead>
      <tbody>{trade_rows}</tbody>
    </table>
    <div class="note">
      <strong>Flagged for Review:</strong> Demo trades have not yet been settled (<code>settlements=0</code> in this DB snapshot).
      Weather <code>actuals=0</code> in DB; sandbox TLS EOF limits affect direct NWS fetches. Zero new POST orders were placed.
    </div>
  </section>
</main>
</body>
</html>
"""


def main() -> None:
    study = json.loads(STUDY_JSON.read_text(encoding="utf-8"))
    ablation = json.loads(ABLATION_JSON.read_text(encoding="utf-8"))
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(study, ablation), encoding="utf-8")
    print(f"Wrote {OUT_HTML}")


if __name__ == "__main__":
    main()
