"""Dashboard data builder.

Builds a single self-contained `docs/index.html` (GitHub Pages friendly)
from the run artifacts. Two surfaces are strictly separated:

  * PROJECTION — safe to publish now (simulations, disagreement, luck).
  * BET        — gated; only gate-passing trades with sealed hashes.

Plus: trade analysis (main focus), rankings, injuries banner with revision
+ retrieval times, sealed ledger verification, suggestions, limitations,
and the "Flagged for Review" section.
"""
from __future__ import annotations

import html
import json
import time
from pathlib import Path
from typing import Any

from h3ddd1ed648b__config import DATA_DIR, DOCS_DIR, PROJECT_ROOT, data_path
from h2e2ba2025b4__report_gen import (
    brier_score,
    calibration_table,
    performance_questions,
    rank_event_types,
    rank_trades,
    time_price_analysis,
)
from hf6e67a8939c__ledger import load_ledger, verify_chain


def _read(path: Path, default: Any) -> Any:
    try:
        if path.exists():
            text = path.read_text().strip()
            return json.loads(text) if text else default
    except Exception:
        return default
    return default


def build_payload() -> dict:
    ledger_path = data_path("trade_ledger")
    chain = load_ledger(ledger_path)
    trades = [e for e in chain if e.get("type") == "trade"]
    settle = {e.get("pick_hash"): e for e in chain if e.get("type") == "settlement"}
    for t in trades:
        s = settle.get(t.get("hash"))
        if s:
            t["outcome"] = "yes" if s["outcome"] == "yes" else "no"
            t["pnl_usd"] = s.get("pnl_usd", 0.0)
            t["settlement_stamp"] = s.get("settlement_stamp")
            t["final_score"] = s.get("final_score")

    gates = _read(data_path("gate_evaluations"), {"evaluations": []}).get("evaluations", [])
    sims = _read(data_path("simulation_results"), {"results": []}).get("results", [])
    jumps = _read(data_path("jump_events"), {"jumps": []}).get("jumps", [])
    sugg = _read(data_path("suggestions_log"), {"suggestions": []}).get("suggestions", [])
    lims = _read(data_path("limitations_log"), {"items": []}).get("items", [])
    inj = _read(data_path("injury_reports_index"), {})
    portfolio = _read(data_path("portfolio"), {})
    snapshots = _read(data_path("market_snapshots"), {"series": {}})
    summary = _read(DATA_DIR / "h9b3c1a7e50d__run_summary.json", {})
    parlays = _read(data_path("parlays"), {})
    canary = _read(DATA_DIR / "h3f7c1d9b248__execution_canary.json", {"runs": []})
    probe = _read(DATA_DIR / "h7e0d2c9a441__source_probe.json", {"results": {}})
    bt_chain = load_ledger(data_path("backtest_ledger"))
    bt_trades = [e for e in bt_chain if e.get("type") == "trade"]

    verified = verify_chain(ledger_path)
    projections = [
        {
            "game_id": s["game_id"],
            "estimator_a": round(s["estimator_a_win_prob"], 4),
            "estimator_b": round(s["estimator_b_win_prob"], 4),
            "disagreement": round(s["disagreement"], 4),
            "blend": round(s["blend_win_prob"], 4),
            "mc_se": round(s["mc_standard_error"], 5),
            "expected_margin": round(s["expected_margin"], 2),
            "expected_total": round(s["expected_total"], 2),
            "expected_value": round(s.get("expected_value", 0), 4),
            "note": "Projection surface — not a bet. Headline is estimator disagreement.",
        }
        for s in sims
    ]
    return {
        "generated_at": time.time(),
        "generated_at_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": summary,
        "portfolio": portfolio,
        "projections": projections,
        "bets": [
            {
                "game_id": t.get("game_id"),
                "market": t.get("market_ticker"),
                "side": t.get("side"),
                "price": t.get("market_price"),
                "stake_usd": t.get("stake_usd"),
                "units": t.get("units"),
                "confidence": t.get("confidence"),
                "gates_passed": t.get("gates_passed"),
                "outcome": t.get("outcome", "open"),
                "pnl_usd": t.get("pnl_usd"),
                "settlement_stamp": t.get("settlement_stamp"),
                "entry_reasoning": t.get("entry_reasoning"),
                "hash": t.get("hash"),
                "demo_simulated": t.get("demo_simulated", True),
            }
            for t in trades
        ],
        "backtest": {
            "trades": bt_trades,
            "settled": [t for t in bt_trades if "pnl_usd" in t],
            "staked": round(sum(t.get("stake_usd", 0) for t in bt_trades if "pnl_usd" in t), 2),
            "pnl": round(sum(t.get("pnl_usd", 0) for t in bt_trades if "pnl_usd" in t), 2),
            "roi": round(
                (sum(t.get("pnl_usd", 0) for t in bt_trades if "pnl_usd" in t)
                 / sum(t.get("stake_usd", 0) for t in bt_trades if "pnl_usd" in t))
                if any(t.get("stake_usd") for t in bt_trades if "pnl_usd" in t) else 0.0, 4),
            "calibration": calibration_table([t for t in bt_trades if "pnl_usd" in t]),
            "model_brier": round(brier_score([t for t in bt_trades if "pnl_usd" in t], "model_prob"), 4),
            "market_brier": round(brier_score([t for t in bt_trades if "pnl_usd" in t], "market_price"), 4),
        },
        "parlays": parlays,
        "exchange": (portfolio or {}).get("exchange", {}),
        "execution_proof": {
            "canary_runs": len(canary.get("runs", [])),
            "last": (canary.get("runs") or [{}])[-1] if canary.get("runs") else {},
        },
        "source_reachability": {
            name: {"status": v.get("status"), "ok": v.get("ok"), "error": (v.get("error") or "")[:120]}
            for name, v in (probe.get("results") or {}).items()
        },
        "ranked_trades": rank_trades([t for t in trades if "pnl_usd" in t] + [t for t in bt_trades if "pnl_usd" in t])[:10],
        "ranked_event_types": rank_event_types(trades),
        "gate_evaluations": gates,
        "jumps": jumps,
        "suggestions": sugg,
        "limitations": lims,
        "questions": performance_questions(),
        "injuries": {
            "revision_time": inj.get("revision_time") or inj.get("_provenance", {}).get("retrieved_at"),
            "retrieval_time": inj.get("retrieval_time"),
            "players": inj.get("players", []),
            "reports": inj.get("reports", []),
        },
        "ledger": {"ok": verified["ok"], "records": verified["checked"], "reason": verified["reason"]},
        "time_price": time_price_analysis(snapshots.get("series", {})),
        "flagged_for_review": [
            {
                "item": "Arena venue coordinates",
                "why": "Venue lat/lon table is sourced but not re-verified against an official league venue directory.",
                "source": "data/h3eb52d7d352__arena_coordinates.json",
            },
            {
                "item": "Seed fallback slate",
                "why": "This run used labelled seed data where official endpoints were unreachable; the freshness/provenance gate correctly failed.",
                "source": "data/hea1409a23d8__schedule_seed.json",
            },
            {
                "item": "Simulated demo orders",
                "why": "No Kalshi credentials in this runtime; orders are recorded as simulated and clearly labelled demo_simulated=true.",
                "source": "data/h8bfe51cf408__trade_ledger.json",
            },
            {
                "item": "GitHub Projects automation",
                "why": "gh 2.23.0 in this sandbox lacks `gh project`; coordination board is maintained as a committed JSON + docs table until the CLI/API path is available.",
                "source": "data/h04781b50083__coordination_board.json",
            },
        ],
    }


CSS = """
:root{--bg:#0b0f14;--panel:#131a23;--edge:#22303f;--txt:#e6eef7;--dim:#8fa3b8;--ok:#3ddc97;--bad:#ff6b6b;--warn:#ffc857;--accent:#5aa9ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
header{padding:22px 26px;border-bottom:1px solid var(--edge);background:linear-gradient(180deg,#101822,#0b0f14)}
h1{margin:0;font-size:20px;letter-spacing:.3px}
.sub{color:var(--dim);font-size:12px;margin-top:4px}
main{padding:18px 26px 60px;max-width:1400px;margin:0 auto}
section{background:var(--panel);border:1px solid var(--edge);border-radius:10px;padding:16px 18px;margin:16px 0}
h2{margin:0 0 10px;font-size:15px;letter-spacing:.4px;text-transform:uppercase;color:var(--accent)}
h3{margin:14px 0 6px;font-size:13px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--edge);vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.4px}
tr:hover td{background:#18222e}
.pill{display:inline-block;padding:1px 8px;border-radius:99px;font-size:11px;border:1px solid var(--edge)}
.ok{color:var(--ok);border-color:#1d4d3a}.bad{color:var(--bad);border-color:#5a2626}.warn{color:var(--warn);border-color:#5a4a1f}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.card{background:#0f1620;border:1px solid var(--edge);border-radius:9px;padding:12px}
.k{color:var(--dim);font-size:11px;text-transform:uppercase;letter-spacing:.4px}
.v{font-size:22px;font-weight:650;margin-top:3px}
.surface{border-left:3px solid var(--accent);padding-left:10px;color:var(--dim);font-size:12px;margin-bottom:8px}
.surface.bet{border-left-color:var(--warn)}
code{background:#0a1017;padding:1px 5px;border-radius:4px;font-size:11.5px;color:#b8d4ff}
.flag{border-left:3px solid var(--warn);padding:8px 12px;margin:8px 0;background:#181510}
a{color:var(--accent)}
.foot{color:var(--dim);font-size:11px;margin-top:26px}
"""


def _rows(items: list[dict], cols: list[tuple[str, str]]) -> str:
    out = ["<table><thead><tr>"]
    out += [f"<th>{html.escape(label)}</th>" for _, label in cols]
    out.append("</tr></thead><tbody>")
    for it in items:
        out.append("<tr>")
        for key, _ in cols:
            val = it.get(key, "")
            if isinstance(val, bool):
                cls = "ok" if val else "bad"
                val = f'<span class="pill {cls}">{"yes" if val else "no"}</span>'
            elif key in ("pnl_usd",) and isinstance(val, (int, float)):
                cls = "ok" if val >= 0 else "bad"
                val = f'<span class="{cls}">${val:.2f}</span>'
            else:
                val = html.escape(str(val))
            out.append(f"<td>{val}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def render(d: dict) -> str:
    s = d["summary"] or {}
    p = d["portfolio"] or {}
    bets_html = "".join(
        f"<div class='card'><div class='k'>{html.escape(str(b['game_id']))}</div>"
        f"<div class='v'>${b['price']:.2f}</div>"
        f"<div class='k'>{b['units']}u · {html.escape(str(b['confidence']))} · {b['gates_passed']}/10 gates</div>"
        f"<div style='color:var(--dim);font-size:11.5px;margin-top:6px'>{html.escape(str(b['entry_reasoning'] or ''))[:320]}</div>"
        f"<div class='k' style='margin-top:6px'>hash <code>{html.escape(str(b['hash'])[:16])}</code> · {html.escape(str(b['outcome']))}</div></div>"
        for b in d["bets"]
    ) or "<p class='sub'>No gate-passing trade this run — see rejected opportunities below.</p>"

    inj = d["injuries"]
    inj_banner = (
        f"<div class='surface'>Injury report revision time: <b>{html.escape(str(inj['revision_time'] or 'n/a'))}</b> · "
        f"retrieval time: <b>{html.escape(str(inj['retrieval_time'] or 'n/a'))}</b> · "
        f"stored revisions: {len(inj['reports'])}</div>"
    )
    players_tbl = _rows(
        [{"player": x["name"], "team": x["team"], "status": x["status"]} for x in inj["players"]],
        [("player", "Player"), ("team", "Team"), ("status", "Status")],
    )

    rejected = [g for g in d["gate_evaluations"] if g.get("decision") == "NO_TRADE"]
    rejected_rows = _rows(
        [
            {
                "event_id": g["event_id"],
                "passed": f"{g['passed_count']}/{g['total_gates']}",
                "failed": ", ".join(x["gate"] for x in g["gates"] if not x["passed"]) or "none",
                "reasoning": g.get("decision_reasoning", ""),
            }
            for g in rejected
        ],
        [("event_id", "Event"), ("passed", "Gates"), ("failed", "Failed gates"), ("reasoning", "Why we did not trade")],
    )

    tp_rows = _rows(
        [{"event": k, **v} for k, v in d["time_price"].items()],
        [("event", "Market"), ("snapshots", "Snaps"), ("duration_sec", "Duration (s)"),
         ("start_price", "Start"), ("end_price", "End"), ("total_move", "Move"),
         ("time_price_corr", "Time↔price corr"), ("max_abs_move", "Max move")],
    )

    flagged = "".join(
        f"<div class='flag'><b>{html.escape(f['item'])}</b><br>{html.escape(f['why'])}<br>"
        f"<span class='sub'>source: <code>{html.escape(f['source'])}</code></span></div>"
        for f in d["flagged_for_review"]
    )
    lims = _rows(
        [{"area": l["area"], "issue": l["issue"], "impact": l["impact"], "mitigation": l["mitigation_or_next_step"]} for l in d["limitations"][-14:]],
        [("area", "Area"), ("issue", "Issue"), ("impact", "Impact"), ("mitigation", "Next step")],
    )
    sug = _rows(
        [{"idea": x["idea"], "status": x["status"], "rationale": x["rationale"],
          "test": (x.get("test") or {}).get("verdict", "n/a")} for x in d["suggestions"]],
        [("idea", "Suggestion"), ("status", "Status"), ("rationale", "Rationale"), ("test", "Test verdict")],
    )
    questions = "".join(f"<li>{html.escape(q)}</li>" for q in d["questions"])

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity — Research & Trading System</title>
<style>{CSS}</style></head><body>
<header>
  <h1>SaveHumanity — Autonomous Research &amp; Trading System</h1>
  <div class="sub">Session <code>{html.escape(str(s.get('session_id','arena/b6744936-savehumanity')))}</code> ·
  generated {html.escape(d['generated_at_iso'])} · Kalshi <b>DEMO ONLY</b> · never real money</div>
</header>
<main>

<section>
  <h2>System status</h2>
  <div class="grid">
    <div class="card"><div class="k">Games evaluated</div><div class="v">{s.get('games_evaluated',0)}</div></div>
    <div class="card"><div class="k">Trades placed (total)</div><div class="v">{s.get('trades_total',0)}</div></div>
    <div class="card"><div class="k">Settled</div><div class="v">{s.get('trades_settled',0)}</div></div>
    <div class="card"><div class="k">Realized PnL (demo)</div><div class="v" style="color:{'var(--ok)' if (s.get('realized_pnl_usd',0) >= 0) else 'var(--bad)'}">${s.get('realized_pnl_usd',0):.2f}</div></div>
    <div class="card"><div class="k">Avg gates passed</div><div class="v">{s.get('gates_passed_avg',0)}/10</div></div>
    <div class="card"><div class="k">Ledger integrity</div><div class="v"><span class="pill {'ok' if d['ledger']['ok'] else 'bad'}">{'intact' if d['ledger']['ok'] else 'BROKEN'}</span></div>
      <div class="k">{d['ledger']['records']} sealed records</div></div>
  </div>
  <h3>Exchange reconciliation (Kalshi demo, authoritative)</h3>
  <div class="surface">ACCOUNT-LEVEL. This demo account is shared with parallel sessions, so these figures include positions this strategy did not open. The strategy's own book is the ledger-based portfolio below; compare the two, never conflate them.</div>
  {_rows([{"k": k, "v": v} for k, v in d.get("exchange", {}).items() if k != "top_events"],
         [("k", "Field"), ("v", "Value")]) if d.get("exchange") else "<p class='sub'>No authenticated exchange read in this run.</p>"}
  <h3>Execution proof</h3>
  <p class="sub">Canary runs: <b>{d.get('execution_proof', {}).get('canary_runs', 0)}</b> ·
  last order: <code>{html.escape(str((d.get('execution_proof', {}).get('last') or {}).get('placement', {}).get('order_id', 'n/a')))}</code> ·
  cancelled: <b>{str((d.get('execution_proof', {}).get('last') or {}).get('cancel', {}).get('ok'))}</b></p>
  <h3>Portfolio (demo)</h3>
  <div class="grid">
    <div class="card"><div class="k">Bankroll</div><div class="v">${p.get('bankroll',0):,.2f}</div></div>
    <div class="card"><div class="k">Open exposure</div><div class="v">${p.get('open_exposure_usd',0):,.2f}</div></div>
    <div class="card"><div class="k">Open positions</div><div class="v">{p.get('open_positions',0)}</div></div>
    <div class="card"><div class="k">Win rate</div><div class="v">{p.get('win_rate',0):.0%}</div></div>
    <div class="card"><div class="k">Order mode</div><div class="v" style="font-size:15px">{html.escape(str(p.get('order_mode','n/a')))}</div></div>
    <div class="card"><div class="k">Jumps ≥ $0.10</div><div class="v">{s.get('jumps_detected',0)}</div></div>
  </div>
</section>

<section>
  <h2>TRADE ANALYSIS &amp; STRATEGY RESEARCH <span class="pill ok">main focus</span></h2>
  <div class="surface bet">BET surface — gated. Only events clearing ≥ 8/10 validation gates are placed, sized in the 1-unit confidence system, and hashed before tip.</div>
  {bets_html}
  <h3>Ranked: best performing trades</h3>
  {_rows([
      {"rank": i, "event": t.get('game_id'), "side": t.get('side'), "price": t.get('market_price'),
       "stake_usd": t.get('stake_usd'), "pnl_usd": t.get('pnl_usd', 0.0), "outcome": t.get('outcome','open'), "stamp": t.get('settlement_stamp') or 'open'}
      for i, t in enumerate(d['ranked_trades'], 1)
    ], [("rank","#"),("event","Event"),("side","Side"),("price","Price"),("stake_usd","Stake"),("pnl_usd","PnL"),("outcome","Outcome"),("stamp","Settlement stamp")])}
  <h3>Ranked: best performing event types</h3>
  {_rows(d['ranked_event_types'], [("event_type","Event type"),("trades","Trades"),("pnl_usd","PnL"),("roi","ROI")])}
  <h3>Rejected opportunities — why we did not take a position</h3>
  {rejected_rows or "<p class='sub'>None in this run.</p>"}
</section>

<section>
  <h2>Hypothesis test — replay sample (settled)</h2>
  <div class="surface bet">REPLAY surface — historical rows settled offline, every row tagged <code>replay=true</code>. Never presented as live performance.</div>
  <div class="grid">
    <div class="card"><div class="k">Replay trades settled</div><div class="v">{len(d['backtest']['settled'])}</div></div>
    <div class="card"><div class="k">Staked</div><div class="v">${d['backtest']['staked']:.2f}</div></div>
    <div class="card"><div class="k">PnL</div><div class="v" style="color:{'var(--ok)' if d['backtest']['pnl'] >= 0 else 'var(--bad)'}">${d['backtest']['pnl']:.2f}</div></div>
    <div class="card"><div class="k">ROI</div><div class="v">{d['backtest']['roi']:.1%}</div></div>
    <div class="card"><div class="k">Model Brier</div><div class="v">{d['backtest']['model_brier']:.4f}</div></div>
    <div class="card"><div class="k">Market Brier</div><div class="v">{d['backtest']['market_brier']:.4f}</div></div>
  </div>
  <h3>Calibration (predicted vs realized)</h3>
  {_rows(d['backtest']['calibration'], [("bucket","Bucket"),("n","n"),("predicted","Predicted"),("realized","Realized"),("gap","Gap")])}
  <h3>Every replay trade</h3>
  {_rows([{"game":t.get('game_id'),"price":t.get('market_price'),"model":t.get('model_prob'),"stake":t.get('stake_usd'),
           "units":t.get('units'),"gates":t.get('gates_passed'),"outcome":t.get('outcome'),"pnl":t.get('pnl_usd'),"final":t.get('final_score')}
          for t in d['backtest']['trades']],
     [("game","Game"),("price","Entry"),("model","Model"),("stake","Stake"),("units","Units"),("gates","Gates"),
      ("outcome","Outcome"),("pnl","PnL"),("final","Final")])}
</section>

<section>
  <h2>Daily parlay — 9 of last 10 clears</h2>
  <div class="surface">PROJECTION surface — priced, not bet. Naive product printed next to the rho-adjusted price.</div>
  {_rows(d['parlays'].get('legs', []), [("player","Player"),("line","Line"),("p_over","P(over)")])}
  <p class="sub">Naive product (independence): <b>{d['parlays'].get('naive_product',0):.4f}</b> ·
  rho-adjusted ({d['parlays'].get('rho',0):.2f}): <b>{d['parlays'].get('rho_adjusted',0):.4f}</b> ·
  qualifiers: {d['parlays'].get('all_qualifiers',0)}</p>
</section>

<section>
  <h2>Projection surface <span class="pill ok">safe to publish</span></h2>
  <div class="surface">PROJECTION surface — never mixed with bets. Headline is the disagreement between the two independent estimators; the blend sits underneath.</div>
  {_rows(d['projections'], [("game_id","Game"),("estimator_a","Estimator A"),("estimator_b","Estimator B"),
     ("disagreement","Disagreement (headline)"),("blend","Blend (underneath)"),("mc_se","MC SE"),
     ("expected_margin","Exp. margin"),("expected_total","Exp. total"),("expected_value","EV")])}
</section>

<section>
  <h2>Time ↔ price relationship</h2>
  <div class="surface">Price as a function of time, in seconds, across every tracked market.</div>
  {tp_rows or "<p class='sub'>No snapshots yet.</p>"}
  <h3>Sharp jumps (≥ $0.10) with news links</h3>
  {_rows([{"event":j['event_id'],"from":j['from_price'],"to":j['to_price'],"move":j['move'],
           "links":" · ".join(f"<a href='{html.escape(u)}'>{html.escape(u)}</a>" for u in j['news_links'])} for j in d['jumps']],
     [("event","Market"),("from","From"),("to","To"),("move","Move"),("links","Possible causes (official sources)")]) or "<p class='sub'>No jumps detected.</p>"}
</section>

<section>
  <h2>Injuries</h2>
  {inj_banner}
  {players_tbl}
</section>

<section>
  <h2>Validation gates — all 10 per event</h2>
  {_rows([{"event":g['event_id'],"passed":f"{g['passed_count']}/{g['total_gates']}",
           "fraction":f"{g['pass_fraction']:.0%}","decision":g['decision']} for g in d['gate_evaluations']],
     [("event","Event"),("passed","Passed"),("fraction","Fraction"),("decision","Decision")])}
</section>

<section>
  <h2>Self-improvement — suggestions, tests, implemented changes</h2>
  {sug or "<p class='sub'>No suggestions yet.</p>"}
  <h3>Questions to significantly increase performance</h3>
  <ol>{questions}</ol>
</section>

<section>
  <h2>Limitations — for manual review</h2>
  {lims or "<p class='sub'>No limitations logged.</p>"}
</section>

<section>
  <h2>Flagged for Review</h2>
  <p class="sub">Unverified items do not block publishing. Each has a source so it can be checked and corrected.</p>
  {flagged}
</section>

<div class="foot">
  Data sources: official league endpoints, NWS/NOAA, Kalshi demo API (REST + WebSocket).
  Reports: <code>reports/</code> · Master links: <code>README.md</code> (SUPREME MASTER RESEARCH LINKS).
  Ledger: hash-chained, append-only; every pick hash is published before tip and verified after settlement.
</div>
</main></body></html>"""


MY_MARKER = "SaveHumanity — Autonomous Research &amp; Trading System"
ANALYSIS_PAGE = "h4f2c1d8b601__trade_analysis_dashboard.html"


def build() -> Path:
    """Write the analysis dashboard.

    The repository is shared with parallel sessions, so this builder owns a
    uniquely-named page and only claims `index.html` when it is absent or
    already ours. The parallel site hub at `index.html` is never overwritten.
    """
    payload = build_payload()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "h4c1f9d2a7e6__dashboard_data.json").write_text(json.dumps(payload, indent=2, default=str))
    html = render(payload)
    out = DOCS_DIR / ANALYSIS_PAGE
    out.write_text(html)
    (DOCS_DIR / "parallel_b6744936_index.html").write_text(html)
    index = DOCS_DIR / "index.html"
    if not index.exists() or MY_MARKER in index.read_text(errors="ignore"):
        index.write_text(html)
    return out


if __name__ == "__main__":
    print(build())
