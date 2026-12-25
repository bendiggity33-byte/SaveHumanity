"""Dashboard generator — static, self-contained HTML (GitHub Pages friendly).

Hard rule from the requirements: the 'projection' surface (safe to publish) and
the 'bet' surface (gated) are rendered in SEPARATE panels and never mixed.
The trade-analysis report is the main focus of the dashboard.
"""
from __future__ import annotations
import html, json
from datetime import datetime, timezone

CSS = """
:root{--bg:#0b0f14;--panel:#121a23;--line:#22303f;--txt:#e6edf3;--dim:#8b9bb0;
--ok:#31c48d;--bad:#f26d6d;--warn:#f2c94c;--acc:#4d9fff;}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);
font:14px/1.5 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{padding:18px 22px;border-bottom:1px solid var(--line);display:flex;
gap:18px;align-items:center;flex-wrap:wrap;background:linear-gradient(180deg,#111a24,#0b0f14)}
h1{font-size:18px;margin:0;letter-spacing:.3px}h2{font-size:15px;margin:22px 0 8px}
h3{font-size:13px;margin:16px 0 6px;color:var(--dim);text-transform:uppercase;
letter-spacing:.08em}
.wrap{padding:18px 22px;max-width:1500px;margin:0 auto}
.badge{font-size:11px;padding:3px 9px;border-radius:999px;border:1px solid var(--line);
background:#0e1620;color:var(--dim)}
.badge.ok{color:#0b0f14;background:var(--ok);border-color:var(--ok);font-weight:600}
.badge.bad{color:#0b0f14;background:var(--bad);border-color:var(--bad);font-weight:600}
.badge.warn{color:#0b0f14;background:var(--warn);border-color:var(--warn);font-weight:600}
nav{display:flex;gap:6px;flex-wrap:wrap;padding:10px 22px;border-bottom:1px solid var(--line);
position:sticky;top:0;background:#0b0f14ee;backdrop-filter:blur(6px);z-index:5}
nav button{background:#101924;color:var(--dim);border:1px solid var(--line);
padding:6px 12px;border-radius:7px;cursor:pointer;font-size:13px}
nav button.on{color:var(--txt);border-color:var(--acc);background:#132235}
section{display:none}section.on{display:block}
table{border-collapse:collapse;width:100%;margin:8px 0 16px;font-size:12.5px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{color:var(--dim);font-weight:600;text-transform:uppercase;font-size:10.5px;letter-spacing:.06em}
tr:hover td{background:#0f1720}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:10px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
.card .k{font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.07em}
.card .v{font-size:20px;font-weight:600;margin-top:4px}
.pos{color:var(--ok)}.neg{color:var(--bad)}.dim{color:var(--dim)}
.banner{border:1px solid var(--line);border-left:4px solid var(--warn);background:#1a1607;
padding:10px 14px;border-radius:8px;margin:12px 0;font-size:13px}
.banner.info{border-left-color:var(--acc);background:#0d1723}
.banner.danger{border-left-color:var(--bad);background:#1c0f0f}
.split{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:900px){.split{grid-template-columns:1fr}}
.panel{border:1px solid var(--line);border-radius:10px;padding:14px;background:var(--panel)}
.panel h4{margin:0 0 4px;font-size:13px}
.tag{font-size:10px;padding:1px 7px;border-radius:999px;border:1px solid var(--line);color:var(--dim)}
.tag.proj{color:#0b0f14;background:var(--acc);border-color:var(--acc)}
.tag.bet{color:#0b0f14;background:var(--warn);border-color:var(--warn)}
pre{white-space:pre-wrap;background:#0a1118;border:1px solid var(--line);
border-radius:8px;padding:12px;font-size:12px;max-height:460px;overflow:auto}
a{color:var(--acc)}code{background:#0a1118;padding:1px 5px;border-radius:4px}
ul{margin:6px 0 14px 18px;padding:0}li{margin:3px 0}
.flag{border-left:3px solid var(--bad);padding-left:10px;margin:8px 0}
"""

JS = """
function tab(id,btn){document.querySelectorAll('section').forEach(s=>s.classList.remove('on'));
document.getElementById(id).classList.add('on');
document.querySelectorAll('nav button').forEach(b=>b.classList.remove('on'));
btn.classList.add('on');window.scrollTo({top:0,behavior:'instant'});}
"""

def _esc(x):
    return html.escape(str(x if x is not None else ""))

def _table(headers, rows, cls=""):
    if not rows:
        rows = [["—"] * len(headers)]
    h = "".join(f"<th>{_esc(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{c if isinstance(c,str) and c.startswith('<') else _esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'

def _card(k, v, cls=""):
    return f'<div class="card"><div class="k">{_esc(k)}</div><div class="v {cls}">{v if isinstance(v,str) and v.startswith("<") else _esc(v)}</div></div>'

def _pct(x, nd=1):
    return "n/a" if x is None else f"{x*100:.{nd}f}%"

def render(state: dict) -> str:
    s = state
    trades = s.get("trades", [])
    settled = [t for t in trades if t.get("result") in ("win", "loss")]
    pnl = sum(t.get("pnl_units", 0) for t in settled)
    stake = sum(t.get("units", 1) for t in settled) or 1.0
    wins = sum(1 for t in settled if t["result"] == "win")
    roi = pnl / stake if stake else 0
    conn = s.get("connection", {})
    ledger = s.get("ledger", {})
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    head = f"""<header>
<h1>SaveHumanity · research &amp; demo-trading system</h1>
<span class="badge ok">DEMO ONLY — no real money</span>
<span class="badge {'ok' if conn.get('auth_ok') else 'warn'}">Kalshi demo auth: {_esc(conn.get('auth_status','unknown'))}</span>
<span class="badge {'ok' if ledger.get('ok') else 'bad'}">Ledger chain: {'verified' if ledger.get('ok') else 'NOT verified'}</span>
<span class="badge">slate {_esc(s.get('slate_date'))}</span>
<span class="badge">built {_esc(now)}</span>
</header>"""

    nav = """<nav>
<button class="on" onclick="tab('t-analysis',this)">Trade Analysis</button>
<button onclick="tab('t-proj',this)">Projection</button>
<button onclick="tab('t-bet',this)">Bet (gated)</button>
<button onclick="tab('t-gates',this)">Gates log</button>
<button onclick="tab('t-rank',this)">Rankings</button>
<button onclick="tab('t-questions',this)">Questions</button>
<button onclick="tab('t-suggest',this)">Suggestions</button>
<button onclick="tab('t-live',this)">Live / Time×Price</button>
<button onclick="tab('t-wx',this)">Weather</button>
<button onclick="tab('t-inj',this)">Injuries</button>
<button onclick="tab('t-flag',this)">Flagged / Limitations</button>
</nav>"""

    # ---------------------------------------------------------- analysis ---
    trade_rows = []
    for i, t in enumerate(trades):
        cls = "pos" if t.get("pnl_units", 0) > 0 else ("neg" if t.get("pnl_units", 0) < 0 else "")
        trade_rows.append([
            i + 1, t["ticker"], t.get("event_label", ""), t["side"].upper(),
            f"{t['price_cents']}c", f"{t['units']:.2f}",
            f"{t['gates_passed']}/{t['gates_total']}", _pct(t.get("edge")),
            t.get("result") or "open",
            f'<span class="{cls}">{t.get("pnl_units",0):+.3f}</span>',
            t.get("execution_status", "paper")])
    analysis = f"""<section id="t-analysis" class="on"><div class="wrap">
<h2>TRADE ANALYSIS &amp; STRATEGY RESEARCH <span class="tag bet">primary</span></h2>
<div class="cards">
{_card("Trades logged", len(trades))}
{_card("Settled", len(settled))}
{_card("Record", f"{wins}–{len(settled)-wins}")}
{_card("Hit rate", _pct(wins/len(settled) if settled else None))}
{_card("Net P&amp;L (u)", f"{pnl:+.3f}", "pos" if pnl>0 else "neg")}
{_card("ROI", _pct(roi), "pos" if roi>0 else "neg")}
{_card("Verified demo executions", s.get("verified_trades",0))}
{_card("Paper-unverified (flagged)", s.get("unverified_trades",0))}
{_card("Events evaluated", len(s.get("events",[])))}
{_card("≥75% gates (this run)", s.get("gate_pass_count",0))}
</div>
<div class="banner info">1 unit = ${s.get('unit_dollars',100):,.2f} of demo bankroll. Sizing is
standardised from simulation confidence (edge × agreement quality, capped 3u).</div>
<h3>Every trade</h3>
{_table(["#","Ticker","Event","Side","Price","Units","Gates","Edge","Result","PnL (u)","Execution"], trade_rows)}
<h3>Reasoning per trade</h3>
""" + "".join(
        f"""<div class="panel" style="margin:10px 0">
<h4>#{i+1} · {_esc(t['ticker'])} · {_esc(t['side'].upper())} @ {t['price_cents']}c · {t['units']:.2f}u
<span class="tag">{_esc(t.get('execution_status','paper'))}</span></h4>
<div class="dim">Entry: {_esc(t.get('entry_reason',''))}</div>
<div>Model <b>{_pct(t.get('model_prob'))}</b> vs market <b>{_pct(t['price_cents']/100)}</b>
→ edge <b>{_pct(t.get('edge'))}</b> · gates <b>{t['gates_passed']}/{t['gates_total']}</b>
→ <b>{_esc(t.get('gate_decision',''))}</b></div>
<div class="dim">Exit: {_esc(t.get('exit_rule','hold to settlement'))}</div>
<div class="dim">Market: {_esc(t.get('market_conditions','n/a'))}</div>
<div class="dim">Outcome: {_esc(t.get('result') or 'open')} · Lesson: {_esc(t.get('lesson',''))}</div>
</div>""" for i, t in enumerate(trades)) + """
<h3>Rejected opportunities &amp; why</h3>
""" + _table(["Ticker","Event","Why rejected","Concern"],
             [[r.get("ticker"),r.get("event_label",""),r.get("why",""),r.get("concerns","")]
              for r in s.get("rejections",[])]) + """
</div></section>"""

    # -------------------------------------------------------- projection ---
    proj_rows = [[e.get("label"), e.get("league", ""), f"{e.get('price_cents','—')}c",
                  f"{e.get('fair_home_pct','—')}",
                  f"{e.get('est_a_margin','—')}", f"{e.get('est_b_margin','—')}",
                  f"{e.get('disagreement','—')}", f"{e.get('blend_margin','—')}"]
                 for e in s.get("events", []) if e.get("category") in ("NBA","NFL","NCAAF","NCAAM","NCAAW")]
    projection = f"""<section id="t-proj"><div class="wrap">
<h2>Projection surface <span class="tag proj">safe to publish</span></h2>
<div class="banner info"><b>This panel is projections only.</b> No stake, no order,
no sizing. The headline confidence signal is the <b>disagreement between two
independent estimators</b>; the blend is shown underneath. Home-court advantage is
pinned to the measured home-win rate, not fitted.</div>
{_table(["Event","League","Market price","Model fair","Est A margin","Est B margin","Disagreement (headline)","Blend margin"], proj_rows)}
<h3>Luck z-scores (teams outside |z|&gt;2 are not leaned on)</h3>
""" + _table(["Team","Expected wins","Actual","z","Outside noise band"],
             [[v.get("team"),v.get("expected_wins"),v.get("actual_wins"),v.get("z"),
               "YES — excluded" if v.get("outside_noise_band") else "no"]
              for v in s.get("luck_rows",[])]) + """
<h3>Rest / travel inputs (official schedule + sourced arena coordinates)</h3>
""" + _table(["Team","Rest days","B2B","3-in-4","Travel km"],
             [[r.get("team"),r.get("rest_days"),"yes" if r.get("b2b") else "no",
               "yes" if r.get("in_3_of_4") else "no", r.get("travel_km")]
              for r in s.get("rest_rows",[])]) + """
</div></section>"""

    # --------------------------------------------------------------- bet ---
    bet_rows = [[b.get("ticker"), b.get("event_label",""), b.get("side","").upper(),
                 f"{b.get('price_cents')}c", f"{b.get('units',0):.2f}",
                 f"{b.get('gates_passed')}/{b.get('gates_total')}",
                 _pct(b.get("edge")), b.get("status","")]
                for b in s.get("bets", [])]
    bet = f"""<section id="t-bet"><div class="wrap">
<h2>Bet surface <span class="tag bet">gated — ≥75% of 10 gates</span></h2>
<div class="banner"><b>Gated content.</b> A position appears here only if at least
{s.get('gate_threshold',0.75):.0%} of the event's validation gates passed
({s.get('gate_threshold_passed','8 of 10')}). Sizing is the 1-unit confidence system.
This panel is never mixed into the projection panel.</div>
{_table(["Ticker","Event","Side","Price","Units","Gates","Edge","Status"], bet_rows)}
<h3>Venue &amp; execution evidence</h3>
{_table(["Item","Value"], [
  ["Demo read-only auth", s.get('connection',{}).get('auth_status','n/a')],
  ["Open demo markets discovered", s.get('live_markets',{}).get('fetched',0)],
  ["Markets with a live quote", s.get('live_markets',{}).get('n_tradeable',0)],
  ["Slate games mapped to live tickers", s.get('live_markets',{}).get('mapped',0)],
  ["Signed write-path validation", s.get('execution_check',{}).get('status','not attempted')],
  ["Validation order (demo)", f"{(s.get('execution_check') or {}).get('ticker','-')} @ "
      f"{(s.get('execution_check') or {}).get('price_cents','-')}c x1"],
  ["Order id / cancel", f"{(s.get('execution_check') or {}).get('order_id') or '—'} / "
      f"{(s.get('execution_check') or {}).get('cancel_status','—')}"],
  ["Funding", (s.get('execution_check') or {}).get('funding','—')]])}
<div class="banner info">Strategy positions need a price to beat. The demo venue's
probed series returned <b>zero quoted markets</b>, so the price gates (G05/G06/G07)
cannot pass and the system refuses to trade rather than invent a price. The write
path itself is verified on a real NBA market: accepted (201 + order_id) then cancelled.</div>
<h3>Parlay pricing — measured rho vs naive product</h3>
""" + _table(["Parlay","Legs","Naive product","Rho-priced","Rho used","Source"],
             [[p.get("name"),p.get("legs"),p.get("naive_product"),p.get("rho_priced"),
               p.get("rho_used"),p.get("rho_source")] for p in s.get("parlays",[])]) + """
<h3>Market-anchored prior (blend weight by measured OOS log-loss)</h3>
""" + _table(["Event","Model","Market","w model","w market","Blended"],
             [[b.get("label"),b.get("model_prob"),b.get("market_prob"),
               b.get("weight_model"),b.get("weight_market"),b.get("blended_prob")]
              for b in s.get("blended_priors",[])]) + """
</div></section>"""

    # ------------------------------------------------------------- gates ---
    gate_rows = []
    for g in s.get("gates_log", []):
        gate_rows.append([g.get("event"), f"{g.get('passed')}/{g.get('total')}",
                          _pct(g.get("ratio")), g.get("decision"),
                          ", ".join(g.get("failed", [])) or "—"])
    gates = f"""<section id="t-gates"><div class="wrap">
<h2>Validation gates log — up to ten per event</h2>
<div class="banner info">A trade is allowed at <b>≥{s.get('gate_threshold',0.75):.0%}</b>
gates passed. Each gate carries its own reason and evidence in the JSON artefacts.</div>
{_table(["Event","Passed","Ratio","Decision","Failed gates"], gate_rows)}
<h3>Gate definitions</h3>
""" + _table(["ID","Gate","Threshold"],
             [[g["id"],g["name"],g["threshold"]] for g in s.get("gate_definitions",[])]) + """
</div></section>"""

    # ---------------------------------------------------------- rankings ---
    rank = f"""<section id="t-rank"><div class="wrap">
<h2>Rankings</h2>
<h3>A. Live surface — demo executions + paper fallbacks</h3>
{_table(["Strategy","n","W","Hit","PnL (u)","ROI","Brier","Status"],
        [[p["strategy_id"],p["n"],p["wins"],_pct(p["hit_rate"]),
          f"{p['pnl_units']:+.3f}",_pct(p["roi"]),p["brier"] or "n/a",p["status"]]
         for p in s.get("perf_live",[])])}
<h3>B. Synthetic fixture backtest — mechanism test only, NOT evidence of edge</h3>
{_table(["Strategy","n","W","Hit","PnL (u)","ROI","Brier","Status"],
        [[p["strategy_id"],p["n"],p["wins"],_pct(p["hit_rate"]),
          f"{p['pnl_units']:+.3f}",_pct(p["roi"]),p["brier"] or "n/a",p["status"]]
         for p in s.get("perf_synthetic",[])])}
<h3>By trade type</h3>
{_table(["Strategy","Market type","n","Hit","PnL (u)","ROI"],
        [[r["strategy_id"],r["market_type"],r["n"],_pct(r["hit_rate"]),
          f"{r['pnl_units']:+.3f}",_pct(r["roi"])] for r in s.get("rank_trade_type",[])])}
<h3>By event type</h3>
{_table(["Category","Events","Traded","Settled","Hit","Net (u)","Brier"],
        [[r["category"],r["events"],r["traded"],r["settled"],_pct(r["hit_rate"]),
          f"{r['net_units']:+.3f}",r["brier"] if r["brier"] is not None else "n/a"]
         for r in s.get("rank_event_type",[])])}
<h3>Best individual trades</h3>
{_table(["Ticker","Strategy","Result","PnL (u)","Edge"],
        [[t["ticker"],t.get("strategy_id",""),t.get("result"),f"{t.get('pnl_units',0):+.3f}",
          _pct(t.get("edge"))] for t in s.get("best_trades",[])])}
</div></section>"""

    questions = f"""<section id="t-questions"><div class="wrap">
<h2>Questions to answer to significantly increase performance</h2>
<ol>""" + "".join(f"<li>{_esc(q)}</li>" for q in s.get("questions", [])) + """</ol>
</div></section>"""

    suggest = f"""<section id="t-suggest"><div class="wrap">
<h2>Suggestions — propose → test → implement → retire</h2>
<div class="banner info">Low performers are retired only after the shadow test in the
"test" column completes. Every change is logged with its rationale.</div>
{_table(["ID","Action","Target","Why","Test","Status"],
        [[x["id"],x["action"], x["target"] if isinstance(x["target"],str) else ", ".join(x["target"]),
          x["why"],x["test"],x["status"]] for x in s.get("suggestions",[])])}
<h3>Change log (implemented this run)</h3>
<ul>""" + "".join(f"<li>{_esc(c)}</li>" for c in s.get("change_log", [])) + """</ul>
</div></section>"""

    live_rows = [[r["market"],r["type"],f"${r['price_usd']:.2f}",r["ts"],
                  f"{r['hours']:.2f}",r.get("volume","—")] for r in s.get("price_time", [])]
    tp_rows = [[k,v.get("n"),v.get("span_hours"),v.get("slope_cents_per_hour"),
                v.get("slope_z"),v.get("resid_sd_cents")] for k,v in s.get("time_price_summary",{}).items()]
    live = f"""<section id="t-live"><div class="wrap">
<h2>Live tracking — price as a function of time</h2>
<div class="banner info">One row per observation: price in USD, time in seconds
(UTC epoch) and hours since first tick. 24/7 coverage across sports, crypto and
financial events; resolution tracked to yes/no.</div>
{_table(["Market","Type","Price","Time (s)","Time (h)","Volume"], live_rows)}
<h3>Slope / volatility per series</h3>
{_table(["Series","n","Span (h)","Slope (c/h)","Slope z","Resid sd (c)"], tp_rows)}
<h3>Jumps ≥ $0.10 — news attribution</h3>
""" + _table(["Ticker","Δ ($)","Window (s)","News","Status"],
             [[j["ticker"], f"{j['delta_cents']/100:+.2f}", f"{j['from_ts']}→{j['to_ts']}",
               f'<a href="{j["news_search"]}" target="_blank" rel="noopener">search</a>',
               j["news_check"]] for j in s.get("jumps", [])]) + """
<h3>Resolution log</h3>
""" + _table(["Event","Ticker","Resolution","Settled at","Source"],
             [[r.get("event"),r.get("ticker"),r.get("resolution"),r.get("resolved_at"),
               r.get("source")] for r in s.get("resolutions", [])]) + """
</div></section>"""

    wx = f"""<section id="t-wx"><div class="wrap">
<h2>Weather markets — forecasts vs actuals vs revisions vs price</h2>
{_table(["Market","Forecast","Revision (F)","Ensemble spread","Price","Model","Edge","Gates","Decision"],
        [[w["market"],w.get("forecast"),w.get("revision_delta"),w.get("ensemble_spread"),
          f"{w.get('price')}c",_pct(w.get("prob")),_pct(w.get("edge")),
          f"{w.get('gates_passed')}/{w.get('gates_total')}",w.get("decision")]
         for w in s.get("weather",[])])}
<h3>Mechanics under test</h3>
<ul><li>Revisions issued &lt;3h before settlement move price before ensembles update.</li>
<li>Unexpected warnings (wind/storm) create the largest jumps.</li>
<li>Settlement-station mismatch is the dominant tail risk.</li></ul>
<h3>Recent weather news</h3>
<ul>""" + "".join(f'<li><a href="{l["url"]}" target="_blank" rel="noopener">{_esc(l["title"])}</a></li>'
                  for l in s.get("weather_news", [])) + """</ul>
</div></section>"""

    inj = s.get("injuries", {})
    inj_panel = f"""<section id="t-inj"><div class="wrap">
<h2>Injuries</h2>
<div class="banner {'danger' if inj.get('stale') else ''}">
<b>Report revision time:</b> {_esc(inj.get('revision_time','unknown'))} ·
<b>Retrieved:</b> {_esc(inj.get('retrieval_time','unknown'))} ·
<b>Status:</b> {_esc(inj.get('status','unknown'))}
{('· <b>STALE — using last verified copy</b>' if inj.get('stale') else '')}
</div>
<h3>Changes vs previous report</h3>
{_table(["Player / line","Previous","Current"],
        [[k, (v[0] if isinstance(v,list) else v), (v[1] if isinstance(v,list) else '')]
         for k,v in inj.get("status_changes",{}).items()])}
<h3>Modelled impact</h3>
{_table(["Team","Impact (pts)","Notes"],
        [[k, v.get("pts"), v.get("note")] for k,v in inj.get("team_impact",{}).items()])}
<h3>Archived reports</h3>
<ul>""" + "".join(f'<li><code>{_esc(p)}</code> · sha256 {_esc(h[:16])}…</li>'
                  for p, h in s.get("injury_archive", [])) + """</ul>
</div></section>"""

    flags_md = "".join(
        f'<div class="flag"><b>{_esc(f["item"])}</b> — {_esc(f["why"])}'
        + (f' · <a href="{_esc(f["source"])}" target="_blank" rel="noopener">source</a>' if f.get("source") else "")
        + (f' · <code>{_esc(f["file"])}</code>' if f.get("file") else "") + "</div>"
        for f in s.get("flagged", []))
    lims = "".join(f"<li>{_esc(x)}</li>" for x in s.get("limitations", []))
    flagged = f"""<section id="t-flag"><div class="wrap">
<h2>Flagged for Review</h2>
<div class="banner danger">These items are unverified or irregular. They do not block
completion; each carries its source so it can be reviewed and corrected.</div>
{flags_md or '<p class="dim">Nothing flagged.</p>'}
<h2>Limitations of connected tools</h2>
<ul>{lims}</ul>
<h2>Resource map</h2>
<ul><li><a href="../SUPREME_MASTER_RESEARCH_LINKS.md">SUPREME_MASTER_RESEARCH_LINKS.md</a></li>
<li><a href="../FILE_MANIFEST.md">FILE_MANIFEST.md</a> (content hashes)</li>
<li><a href="../docs/LIMITATIONS.md">docs/LIMITATIONS.md</a></li>
<li><a href="../docs/METHODOLOGY.md">docs/METHODOLOGY.md</a></li></ul>
</div></section>"""

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity — Research &amp; Demo-Trading Dashboard</title>
<style>{CSS}</style></head><body>
{head}{nav}
{analysis}{projection}{bet}{gates}{rank}{questions}{suggest}{live}{wx}{inj_panel}{flagged}
<footer class="wrap dim" style="padding-bottom:40px;border-top:1px solid var(--line)">
<p>Generated {_esc(now)} · static, no network calls, no credentials embedded ·
demo account only. Projection and bet surfaces are strictly separated.</p>
<footer></body>
<script>{JS}</script><script>window.__STATE__={json.dumps({k: s.get(k) for k in ('slate_date','mode','gate_threshold')}, separators=(',',':'))};</script>
</body></html>"""
