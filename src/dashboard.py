"""Dashboard generator: a self-contained HTML report split into 'projection'
(safe to publish) and 'bet' (gated) surfaces that never mix.

The dashboard is rendered from the SQLite store + the generated reports so it
reflects the real, settled state of the system. It is written to
``dashboard/index.html`` and is deployable via GitHub Pages.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from src.ledger import Ledger

ROOT = Path(__file__).resolve().parent.parent
DASH = ROOT / "dashboard"


def _esc(v) -> str:
    return html.escape(str(v)) if v is not None else "-"


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    out = ["<table><thead><tr>"]
    for h in headers:
        out.append(f"<th>{_esc(h)}</th>")
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>")
        for c in r:
            out.append(f"<td>{_esc(c)}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def build_dashboard(ledger: Ledger | None = None, path: Path | None = None) -> Path:
    ledger = ledger or Ledger()
    q = ledger.queries()
    trades = q["trades"]
    jumps = q["price_jumps"]
    price_points = q["price_points"]
    integrity = ledger.integrity_report()

    # --- projection surface (safe to publish) --------------------------
    projection_rows = []
    for t in trades:
        if t.get("state") == "rejected":
            continue
        projection_rows.append([
            t.get("market_ticker"), t.get("event_title"), t.get("side"),
            t.get("entry_price"), t.get("prob_yes") if t.get("prob_yes") is not None else _ev(t),
            _ev(t), t.get("gates_passed"), t.get("gates_total"), t.get("state"),
        ])

    # --- bet surface (gated) -------------------------------------------
    bet_rows = []
    for t in trades:
        if t.get("state") in ("rejected",):
            bet_rows.append([
                t.get("market_ticker"), t.get("side"), t.get("entry_price"),
                t.get("units"), t.get("gates_passed"), t.get("gates_total"),
                t.get("state"), t.get("reasoning", "")[:80],
            ])

    # --- ranked best trades --------------------------------------------
    settled = [t for t in trades if t.get("state") == "settled"]
    settled.sort(key=lambda t: t.get("roi", -9), reverse=True)
    ranked_rows = [[
        t.get("market_ticker"), t.get("side"), t.get("entry_price"),
        t.get("exit_price"), t.get("units"), t.get("roi"), t.get("pnl"),
        t.get("state"),
    ] for t in settled]

    # --- event type performance ----------------------------------------
    by_type: dict[str, dict] = {}
    for t in trades:
        cat = t.get("event_title") or t.get("event_ticker") or "Unknown"
        a = by_type.setdefault(cat, {"n": 0, "ev": 0.0, "roi": [], "settled": 0})
        a["n"] += 1
        a["ev"] += _ev(t)
        if t.get("state") == "settled" and t.get("roi") is not None:
            a["roi"].append(t["roi"])
            a["settled"] += 1
    type_rows = []
    for cat, a in sorted(by_type.items(), key=lambda kv: -kv[1]["ev"]):
        avg_roi = sum(a["roi"]) / len(a["roi"]) if a["roi"] else None
        type_rows.append([cat, a["n"], round(a["ev"] / a["n"], 4), a["settled"],
                          round(avg_roi, 4) if avg_roi is not None else None])

    # --- price jumps (>= $0.10) with news links ------------------------
    jump_rows = [[j.get("ts"), j.get("market_ticker"), j.get("price_yes"),
                  j.get("move"), j.get("headline"), j.get("news_url")]
                 for j in jumps]

    # --- price as function of time (sampled) ---------------------------
    time_rows = [[p.get("ts"), p.get("market_ticker"), p.get("price_yes"),
                  p.get("price_no")] for p in price_points[:50]]

    summary = (ROOT / "reports" / "PIPELINE_SUMMARY.json")
    summary_json = ""
    if summary.exists():
        summary_json = summary.read_text(encoding="utf-8")

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity — Research &amp; Trading Dashboard</title>
<style>
  :root {{ --bg:#0d1117; --card:#161b22; --fg:#e6edf3; --mut:#8b949e; --acc:#58a6ff; --ok:#3fb950; --warn:#d29922; --bad:#f85149; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg); font-family:-apple-system,Segoe UI,Roboto,sans-serif; }}
  header {{ padding:24px 32px; border-bottom:1px solid #30363d; }}
  h1 {{ margin:0; font-size:22px; }} h2 {{ margin:28px 0 12px; font-size:16px; color:var(--acc); }}
  .sub {{ color:var(--mut); font-size:13px; margin-top:4px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; padding:0 32px; }}
  .card {{ background:var(--card); border:1px solid #30363d; border-radius:8px; padding:16px; }}
  .card .k {{ color:var(--mut); font-size:12px; }} .card .v {{ font-size:24px; font-weight:600; margin-top:4px; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:10px; font-size:11px; font-weight:600; }}
  .ok {{ background:rgba(63,185,80,.15); color:var(--ok); }}
  .bad {{ background:rgba(248,81,73,.15); color:var(--bad); }}
  .warn {{ background:rgba(210,153,34,.15); color:var(--warn); }}
  main {{ padding:0 32px 48px; }}
  table {{ width:100%; border-collapse:collapse; margin:8px 0 16px; font-size:13px; }}
  th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #21262d; }}
  th {{ color:var(--mut); font-weight:600; }}
  .surface {{ border-left:4px solid var(--acc); padding-left:16px; margin:16px 0; }}
  .surface.bet {{ border-left-color:var(--warn); }}
  .note {{ color:var(--mut); font-size:12px; margin:4px 0 12px; }}
  code {{ background:#21262d; padding:1px 6px; border-radius:4px; font-size:12px; }}
  a {{ color:var(--acc); }}
</style></head><body>
<header>
  <h1>SaveHumanity — Research &amp; Trading Dashboard</h1>
  <div class="sub">Self-improving research &amp; trading system · Kalshi demo account ·
  tamper-evident ledger · dual-estimator disagreement as the headline signal</div>
</header>

<div class="grid">
  <div class="card"><div class="k">Ledger records</div><div class="v">{integrity.get('records',0)}</div></div>
  <div class="card"><div class="k">Chain integrity</div>
    <div class="v"><span class="pill {'ok' if integrity.get('valid') else 'bad'}">{'VALID' if integrity.get('valid') else 'BROKEN'}</span></div></div>
  <div class="card"><div class="k">Trades evaluated</div><div class="v">{len(trades)}</div></div>
  <div class="card"><div class="k">Settled</div><div class="v">{len(settled)}</div></div>
  <div class="card"><div class="k">Price points tracked</div><div class="v">{len(price_points)}</div></div>
  <div class="card"><div class="k">Price jumps ≥$0.10</div><div class="v">{len(jumps)}</div></div>
</div>

<main>
<div class="surface">
  <h2>PROJECTION — safe to publish now</h2>
  <div class="note">Model projections and signal strength. These are not gated bets.</div>
  {_table(["Market","Event","Side","Price","Prob/EV","EV","Gates","State"], projection_rows) if projection_rows else '<div class="note">No projections yet.</div>'}
</div>

<div class="surface bet">
  <h2>BET — gated (validation gates must pass)</h2>
  <div class="note">Only opportunities that cleared the validation gates appear here. Rejected
  positions are logged with reasoning for analysis.</div>
  {_table(["Market","Side","Entry","Units","Gates","Total","State","Reasoning"], bet_rows) if bet_rows else '<div class="note">No gated bets yet.</div>'}
</div>

<h2>Ranked Best-Performing Trades</h2>
{_table(["Market","Side","Entry","Exit","Units","ROI","PnL","State"], ranked_rows) if ranked_rows else '<div class="note">No settled trades to rank yet.</div>'}

<h2>Performance by Event Type</h2>
{_table(["Event Type","Trades","Avg EV","Settled","Avg ROI"], type_rows) if type_rows else '<div class="note">No event-type data yet.</div>'}

<h2>Price Jumps ≥ $0.10 (with news links)</h2>
{_table(["Time","Market","Price","Move","Headline","News"], jump_rows) if jump_rows else '<div class="note">No tracked price jumps yet. Price-jump detection is active.</div>'}

<h2>Price as a Function of Time</h2>
<div class="note">Live 24/7 tracking target: price vs. time for sports, crypto and financial markets.</div>
{_table(["Time","Market","Yes","No"], time_rows) if time_rows else '<div class="note">No price series yet.</div>'}

<h2>Pipeline Summary</h2>
<pre><code>{_esc(summary_json[:4000]) if summary_json else '(run the pipeline to generate a summary)'}</code></pre>
</main>
</body></html>"""

    path = path or (DASH / "index.html")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
    return path


def _ev(t: dict) -> float:
    try:
        md = json.loads(t.get("metadata") or "{}")
        return float(md.get("ev", 0.0))
    except (json.JSONDecodeError, ValueError, TypeError):
        return 0.0


if __name__ == "__main__":
    p = build_dashboard()
    print("dashboard written to", p)
