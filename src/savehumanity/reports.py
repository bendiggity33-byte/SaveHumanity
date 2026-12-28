"""Reports + GitHub Pages dashboard. Projection surface (safe to publish) is strictly separated
from Bet surface (gated) — never mixed."""
from __future__ import annotations
import hashlib, html, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path
from .config import ROOT
from .db import jdump
from .analysis import ranked_tables, price_time_correlation, QUESTIONS_DEFAULT, trade_stats
from .ledger import verify_chain

def _ts(epoch) -> str:
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).isoformat() if epoch else "—"

def _fileid(rel: str) -> str:
    return hashlib.sha256(rel.encode()).hexdigest()[:12]

def build_reports(c: sqlite3.Connection, summary: dict) -> dict:
    reports_dir = ROOT / "reports"; reports_dir.mkdir(exist_ok=True)
    docs_dir = ROOT / "docs"; docs_dir.mkdir(exist_ok=True)
    stats = trade_stats(c); ranked = ranked_tables(c); chain = verify_chain(c)
    picks = c.execute("SELECT * FROM picks ORDER BY sealed_epoch DESC LIMIT 200").fetchall()
    trades = c.execute("SELECT t.*, p.strategy_id, p.event_key, p.model_prob, p.market_prob, p.disagreement, p.ev FROM trades t LEFT JOIN picks p ON p.pick_id=t.pick_id ORDER BY t.ts_epoch DESC").fetchall()
    gates = c.execute("SELECT pick_id, gate_id, passed, detail FROM gate_results ORDER BY ts_epoch DESC LIMIT 500").fetchall()
    jumps = c.execute("SELECT * FROM jump_flags ORDER BY ts_epoch DESC LIMIT 50").fetchall()
    ticks = c.execute("SELECT ticker, COUNT(*) n, MIN(ts_epoch) mn, MAX(ts_epoch) mx FROM price_ticks GROUP BY ticker ORDER BY n DESC LIMIT 20").fetchall()
    props = summary.get("props") or {}
    # ---------- main trade analysis report ----------
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity\n")
    L.append(f"Generated {_ts(time.time())} UTC · Run `{summary.get('run_id')}` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**\n")
    L.append(f"Ledger verification: `ok={chain['ok']} count={chain['count']} head={chain['head_hash'][:16]}… broken={chain['broken_at']}`\n")
    L.append("## Portfolio (Kalshi demo / paper-labelled)\n")
    L.append(f"- Trades recorded: {stats['n_trades']} (paper/demo breakdown: {stats['by_mode']}) · Settled: {stats['n_settled']}")
    L.append(f"- Realized P&L: ${stats['pnl_dollars']:.2f} on ${stats['staked_dollars']:.2f} staked · ROI {stats['roi_pct']:.1f}% · Win rate {stats['win_rate']:.1%}")
    L.append(f"- Kalshi auth check: `{summary.get('kalshi_auth_check')}`")
    L.append(f"- Backtest OOS log-loss: `{summary.get('backtest_oos')}` (A vs B vs blend vs market vs anchored)")
    try:
        from .analysis import walkforward_oos as _wf
        _r = _wf(c, "NBA")
        if _r.get("ll_blend") is not None:
            L.append(f"- Walk-forward (leakage-free, prior-games-only): n={_r['n_scored']} llA={_r['ll_a']:.4f} llB={_r['ll_b']:.4f} llBlend={_r['ll_blend']:.4f} t(blend-A)={_r['t_blend_minus_a']} t(blend-B)={_r['t_blend_minus_b']} — full table: reports/BACKTEST_OOS.md, method: docs/SCIENTIFIC_METHOD.md")
    except Exception as _e:
        L.append(f"- Walk-forward unavailable: {_e}")
    L.append(f"- Pinned home win rate: {summary.get('home_win_rate_pinned')}")
    L.append("- Fees: EV/edge/settlement are net of the Kalshi taker fee 0.07·P·(1−P) per contract (official schedule eff. 2026-07-07, https://kalshi.com/docs/kalshi-fee-schedule.pdf); resting-order maker treatment varies by series multiplier — see LIMITATIONS.")
    L.append("\n## Ranked tables — best-performing trades & event types\n")
    L.append("| Rank | Ticker/Event | Settled trades | P&L $|")
    L.append("|---|---|---|---|")
    for i, (k, pnl, n) in enumerate(ranked["best_trades_by_ticker"], 1):
        L.append(f"| {i} | {k} | {n} | {pnl:.2f} |")
    if not ranked["best_trades_by_ticker"]: L.append("| — | (no settled trades yet — see Limitations) | 0 | 0 |")
    L.append("\n| Rank | Strategy | Settled | P&L $|")
    L.append("|---|---|---|---|")
    for i, (k, pnl, n) in enumerate(ranked["strategies_ranked"], 1):
        L.append(f"| {i} | {k} | {n} | {pnl:.2f} |")
    if not ranked["strategies_ranked"]: L.append("| — | (none settled yet) | 0 | 0 |")
    L.append("\n## Every trade — reasoning (entry/exit), price & time\n")
    L.append("| Time (UTC) | Mode | Ticker/Event | Side | Contracts | Price (¢) | Units | Status | Entry reasoning | Exit/settlement |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for t in trades:
        L.append(f"| {_ts(t['ts_epoch'])} | {t['mode']} | {t['ticker']} | {t['side']} | {t['contracts']} | {t['price_cents']} | {t['stake_units']} | {t['status']} | {str(t['entry_reason'])[:220]} | {str(t['exit_reason'] or 'open — settles from verified official final')[:160]} |")
    if not trades: L.append("| — | — | No trades placed this cycle (gates rejected all candidates — see next table) | | | | | | | |")
    L.append("\n## Every candidate pick — accepted or rejected, and why\n")
    L.append("Sealed in hash-chain ledger **before** tip; gates evaluated after sealing with hard gates non-waivable. ≥75% (≥8/10) + hard gates required.\n")
    L.append("| Pick (sealed UTC) | Event | Strat | Model p | Market p | Disagree | EV | Units | Secs sealed→tip | Surface |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for p in picks[:40]:
        secs = int(p['tip_epoch'] - p['sealed_epoch']) if p['tip_epoch'] else '—'
        L.append(f"| {p['pick_id']} {_ts(p['sealed_epoch'])} | {p['event_key']} | {p['strategy_id']} | {p['model_prob']} | {p['market_prob']} | {p['disagreement']} | {p['ev']} | {p['stake_units']} | {secs}s | {p['surface']} |")
    L.append("\n### Gate detail (latest)\n")
    L.append("| Pick | Gate | Pass | Detail |"); L.append("|---|---|---|---|")
    seen_picks = []
    for g in gates:
        if g["pick_id"] not in seen_picks: seen_picks.append(g["pick_id"])
        if len(seen_picks) > 3: break
        L.append(f"| {g['pick_id']} | {g['gate_id']} | {'✓' if g['passed'] else '✗'} | {g['detail']} |")
    wxc = summary.get("weather_cycle") or {}
    if wxc:
        L.append("\n## Weather cycle (sealed picks this run)\n")
        for sp in (wxc.get("sealed_picks") or []):
            L.append(f"- Weather pick {sp.get('pick_id')}: {sp.get('series')} {sp.get('ticker')} edge={sp.get('edge')} gates={sp.get('gates_passed')}/10 allow={sp.get('allow')} ({sp.get('why')})")
        if not wxc.get("sealed_picks"):
            L.append("- No weather bucket cleared the 4c fee-net edge threshold this cycle (reasons per series in summary; see WEATHER_DEEP_DIVE.md).")
    L.append("\n## Daily slate — player props (9-of-10) & parlay pricing\n")
    for cand in (props.get("candidates") or [])[:20]:
        L.append(f"- **{cand['player']}**: cleared median line in {cand['cleared_last10']}/10 · mean {cand['mean_last10']} · MC over-prob {cand['mc_over_prob']}")
    for sp in (props.get("sealed_prop_picks") or []):
        L.append(f"- Sealed prop pick {sp.get('pick_id')}: {sp.get('player')} matched={sp.get('matched')} ticker={sp.get('ticker')} gates={sp.get('gates_passed')}/10 allow={sp.get('allow')} {sp.get('reason_no_trade','')}")
    par = props.get("daily_parlay")
    if par:
        L.append(f"\n**Daily parlay (copula-priced):** fair P={par['fair_prob_copula']} vs naive product P={par['naive_product_prob']} · rho used={par['rho_used']} measured={par['rho_measured']}")
        for leg in par["legs"]: L.append(f"- {leg['player']} over {leg['line']} (p={leg['p_over']}, {leg['cleared_last10']}/10 last)")
    else:
        L.append("- No ≥9-of-10 parlay legs this cycle.")
    L.append("\n## Price × time (cents→USD, epoch seconds)\n")
    L.append("| Ticker | Ticks | First epoch s | Last epoch s | Corr(time,price) |")
    L.append("|---|---|---|---|---|")
    for t in ticks:
        corr = price_time_correlation(c, t["ticker"])
        L.append(f"| {t['ticker']} | {t['n']} | {t['mn']:.0f} | {t['mx']:.0f} | {corr['corr_time_price']} |")
    if not ticks: L.append("| — | 0 | Kalshi public reads unreachable in this environment (logged) — GitHub Actions populates | | |")
    L.append("\n### ≥$0.10 jumps (news investigation links)\n")
    for j in jumps:
        L.append(f"- `{j['ticker']}` at epoch {j['ts_epoch']:.0f}: ${j['prev_mid']} → ${j['mid']} (Δ ${j['delta']:+.2f}) · [news search]({j['news_search_url']})")
    if not jumps: L.append("- None flagged yet.")
    try:
        from .analysis import resolved_events_report as _res
        _rr = _res(c)
        L.append(f"\n## Live events tracked until resolution\n")
        L.append(f"- Verified finals stored: {_rr['verified_finals']} · still-open games: {_rr['open_games']} · settlements: {_rr['settlements_total']} (latest stamp {_ts(_rr['latest_settlement_epoch'])})")
        for row in _rr["by_outcome"]:
            L.append(f"- Settled outcome result_yes={row['result_yes']} won={row['won']}: n={row['n']}")
    except Exception as _e:
        L.append(f"\nResolved-events section unavailable: {_e}")
    L.append("\n## Weather markets — forecast vs price\n")
    L.append(f"Latest NYC forecast record: `{summary.get('weather_nyc')}`. Method: NWS official forecast (api.weather.gov) stored with timestamp; revisions correlated with Kalshi bucket midnight changes in analysis.py (`bucket_probs_normal`, sd flagged). Settlement always from Kalshi's named station/rules, never from forecast.")
    L.append("\n## Correlations & lessons\n")
    L.append("- Time-price correlation per ticker is tabulated above; with <3 ticks no claim is made (n/a, not zero).")
    L.append("- Estimator disagreement is the headline confidence signal; blends are printed underneath, never as a single headline rating.")
    L.append("- Rejected candidates are retained above specifically for false-reject (gate ablation) analysis.")
    L.append("\n## Questions to answer to significantly increase performance\n")
    for i, q in enumerate(QUESTIONS_DEFAULT, 1): L.append(f"{i}. {q}")
    L.append("\n## Suggestions & changes log\n")
    sugg = c.execute("SELECT title, rationale, test_result, status FROM suggestions ORDER BY ts_epoch DESC LIMIT 20").fetchall()
    for s in sugg: L.append(f"- **[{s['status']}] {s['title']}** — {s['rationale']} · Test: {s['test_result']}")
    if not sugg: L.append("- Seeded suggestions are in `docs/SUGGESTIONS.md`; implemented changes are git-committed with this report.")
    L.append("\n## Limitations (manual review)\n")
    lims = c.execute("SELECT ts_epoch, area, detail, workaround FROM limitations_log ORDER BY ts_epoch DESC LIMIT 30").fetchall()
    for lm in lims: L.append(f"- `{_ts(lm['ts_epoch'])}` **{lm['area']}**: {lm['detail']} Workaround: {lm['workaround']}")
    L.append("- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).")
    main_path = reports_dir / "TRADE_ANALYSIS_STRATEGY_RESEARCH.md"
    main_path.write_text("\n".join(L), encoding="utf-8")
    # ---------- dashboard (projection vs bet surfaces separated) ----------
    proj_rows = "".join(f"<tr><td>{html.escape(str(p['event_key']))}</td><td>{p['prob_a']}</td><td>{p['prob_b']}</td><td>{p['disagreement']}</td><td>{_ts(p['sealed_epoch'])}</td></tr>" for p in picks[:30])
    bet_rows = "".join(f"<tr><td>{html.escape(str(t['ticker']))}</td><td>{t['mode']}</td><td>{t['contracts']} @ {t['price_cents']}¢</td><td>{t['stake_units']}</td><td>{html.escape(str(t['status']))}</td></tr>" for t in trades[:30])
    _ir = c.execute("SELECT MAX(fetched_epoch) m, COUNT(*) n FROM injuries").fetchone()
    _sr = c.execute("SELECT MAX(settled_epoch) m, COUNT(*) n FROM settlements").fetchone()
    settle_stamp = (f"settlements: {_sr['n']}, latest stamp {_ts(_sr['m'])}" if _sr and _sr['m'] else "no settlements yet")
    inj_age = (f"latest injury rows: {_ir['n']} (newest fetched {_ts(_ir['m'])})" if _ir and _ir['m'] else "no injury reports stored yet — G07 fails closed until the official NBA PDF pipeline runs in GitHub Actions")
    html_doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SaveHumanity — Research Dashboard (Demo/Paper)</title>
<style>body{{font-family:system-ui;margin:2rem;max-width:1100px}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:.35rem .6rem}}.proj{{background:#eef6ff;padding:1rem;border-radius:8px}}.bet{{background:#fff3e6;padding:1rem;border-radius:8px}}</style></head><body>
<h1>SaveHumanity Research Dashboard</h1><p>Generated {_ts(time.time())} UTC · Kalshi DEMO/PAPER only — no real-money trading. Ledger head <code>{chain['head_hash'][:16]}…</code> ok={chain['ok']}.</p>
<section class="proj"><h2>PROJECTION surface (safe to publish — not bets)</h2><p>Headline = disagreement between independent Estimators A &amp; B. Blend printed underneath only.</p>
<table><tr><th>Event</th><th>P(A)</th><th>P(B)</th><th>Disagreement</th><th>Sealed</th></tr>{proj_rows or '<tr><td colspan=5>No picks sealed yet</td></tr>'}</table></section>
<section class="bet"><h2>BET surface (gated — ≥8/10 gates + hard gates, 1-unit staking)</h2>
<p>Portfolio: P&amp;L ${stats['pnl_dollars']:.2f} · ROI {stats['roi_pct']:.1f}% · Settled {stats['n_settled']}/{stats['n_trades']}</p>
<table><tr><th>Ticker/Event</th><th>Mode</th><th>Size @ price</th><th>Units</th><th>Status</th></tr>{bet_rows or '<tr><td colspan=5>No gated trades placed yet</td></tr>'}</table></section>
<section><h2>Injuries banner</h2><p>Revision/retrieval times are stored per PDF in <code>data/injury_pdfs/</code> + DB; freshness gate G07 fails closed when stale. Latest: {inj_age}.<br>Ledger settlement: {settle_stamp}.</p></section>
<p><a href="../reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md">Trade Analysis &amp; Strategy Research</a> · <a href="../reports/BACKTEST_OOS.md">Walk-forward backtest</a> · <a href="../reports/WEATHER_DEEP_DIVE.md">Weather deep dive</a> · <a href="LIMITATIONS.md">Limitations</a> · <a href="SUGGESTIONS.md">Suggestions</a> · <a href="../reports/VERIFICATION.md">Verification</a> · <a href="../reports/TIME_PRICE_STUDY.md">Time–price study</a></p>
<p>Daily slate files (DAILY_SLATE_YYYY-MM-DD.md) are generated in reports/ each cycle; see SUPREME MASTER RESEARCH LINKS for the full index.</p>
</body></html>"""
    (docs_dir / "index.html").write_text(html_doc, encoding="utf-8")
    wx_path = build_weather_deep_dive(c)
    slate_path = build_daily_slate(c, summary)
    return {"report": str(main_path), "dashboard": str(docs_dir / "index.html"), "daily_slate": str(slate_path), "weather_deep_dive": str(wx_path), "stats": stats, "chain": chain}

def build_daily_slate(c: sqlite3.Connection, summary: dict) -> Path:
    """Day's slate across NBA/NFL/NCAAF/NCAA WBB+MBB: games, latest Kalshi prices in USD,
    timestamps in epoch seconds (and seconds-ago), plus the injury banner times."""
    reports_dir = ROOT / "reports"; reports_dir.mkdir(exist_ok=True)
    today = datetime.now(timezone.utc).date().isoformat()
    L = [f"# Daily Slate — {today} (price USD · time epoch seconds)", "",
         f"Generated {_ts(time.time())} UTC · Demo/paper only.", ""]
    _ir = c.execute("SELECT MAX(fetched_epoch) m, COUNT(*) n FROM injuries").fetchone()
    L.append(f"Injury report: rows={_ir['n'] if _ir else 0}, newest retrieval {_ts(_ir['m']) if _ir and _ir['m'] else 'none stored'} (revision time = PDF fetched_epoch stored per row; see DB).")
    diffs = c.execute("SELECT * FROM injury_diffs ORDER BY ts_epoch DESC LIMIT 10").fetchall()
    for d in diffs:
        L.append(f"- Injury change {_ts(d['ts_epoch'])}: {d['player']} ({d['team']}) {d['from_status']} -> {d['to_status']}")
    L.append("")
    for league in ("NBA","NFL","NCAAF","NCAA_WBB","NCAA_MBB"):
        games = c.execute("SELECT * FROM games WHERE league=? AND (date>=? OR verified=1) ORDER BY date DESC LIMIT 25", (league, today)).fetchall()
        L.append(f"## {league} ({len(games)} games)")
        L.append("| Date | Away @ Home | Score (if final) | Status | Verified | Source | Secs since fetch |")
        L.append("|---|---|---|---|---|---|---|")
        for g in games:
            score = f"{g['away_score']}@{g['home_score']}" if g["verified"] else "—"
            L.append(f"| {g['date']} | {g['away_team']} @ {g['home_team']} | {score} | {g['status']} | {g['verified']} | {g['source']} | {int(time.time()-(g['fetched_epoch'] or time.time()))}s |")
        if not games: L.append("| — | No games stored (feed unreachable/logged) | | | | |")
        L.append("")
    L.append("## Latest Kalshi prices (USD, epoch seconds)")
    L.append("| Ticker | Series | Category | Yes mid $ | Bid $ | Ask $ | Ts epoch s | Secs ago |")
    L.append("|---|---|---|---|---|---|---|---|")
    ticks = c.execute("SELECT * FROM price_ticks ORDER BY ts_epoch DESC LIMIT 40").fetchall()
    # latest per ticker
    seen = {}
    for t in ticks: seen.setdefault(t["ticker"], t)
    for t in list(seen.values())[:30]:
        L.append(f"| {t['ticker']} | {t['series_ticker']} | {t['category']} | {t['yes_mid']} | {t['yes_bid']} | {t['yes_ask']} | {t['ts_epoch']:.0f} | {int(time.time()-t['ts_epoch'])}s |")
    if not seen: L.append("| — | No ticks ingested yet (Kalshi reads run in GitHub Actions; see limitations) | | | | | | |")
    L.append("")
    L.append("## Player props — 9-of-10 candidates (latest cycle)")
    props = (summary.get("props") or {}) if isinstance(summary, dict) else {}
    for cand in (props.get("candidates") or [])[:20]:
        L.append(f"- {cand['player']}: cleared {cand['cleared_last10']}/10 · line(proxy/live) {cand['line_median_proxy']} · MC over p={cand['mc_over_prob']}")
    par = props.get("daily_parlay")
    if par:
        L.append(f"\nDaily parlay: copula fair P={par['fair_prob_copula']} vs naive {par['naive_product_prob']} (rho={par['rho_used']})")
    out = reports_dir / f"DAILY_SLATE_{today}.md"
    out.write_text("\n".join(L), encoding="utf-8")
    return out


def build_weather_deep_dive(c: sqlite3.Connection) -> Path:
    """Weather markets: NWS forecast history + revisions, bucket probabilities for the latest
    forecast, and price-tick correlation for weather tickers. Settlement is always the Kalshi
    named station/rules — forecasts are inputs, never settlement (see LIMITATIONS L8)."""
    from .weather import bucket_probs_normal
    L = ["# Weather Deep Dive — forecasts vs prices (Kalshi demo)", "",
         f"Generated {_ts(time.time())} UTC. Source: NWS api.weather.gov (official) stored in `forecasts`.", ""]
    rows = c.execute("SELECT * FROM forecasts ORDER BY ts_epoch DESC LIMIT 100").fetchall()
    if not rows:
        L.append("No forecasts stored yet (NWS unreachable in sandbox; GitHub Actions populates). Collection is implemented in weather.record_forecasts.")
    by_city: dict = {}
    for r in rows: by_city.setdefault(r["series_ticker"], []).append(r)
    for series, fcs in by_city.items():
        L.append(f"## {series} — {fcs[0]['city']} ({len(fcs)} forecasts)")
        L.append("| Ts epoch s | Forecast high °F | Revision Δ°F | Source |")
        L.append("|---|---|---|---|")
        prev = None
        for f in reversed(fcs):
            d = "" if prev is None else f"{f['forecast_high_f']-prev:+.1f}"
            L.append(f"| {f['ts_epoch']:.0f} | {f['forecast_high_f']} | {d} | {f['source']} |")
            prev = f["forecast_high_f"]
        latest = fcs[0]["forecast_high_f"]
        L.append(f"\nLatest forecast {latest}°F → normal bucket probs (sd=3°F prior, calibrate vs observed revision error):")
        for k, v in bucket_probs_normal(latest).items(): L.append(f"- {k}: {v:.3f}")
        # price correlation for tickers in this series
        ticks = c.execute("SELECT ticker FROM price_ticks WHERE series_ticker=? GROUP BY ticker", (series,)).fetchall()
        for (tk,) in [(x["ticker"],) for x in ticks]:
            corr = price_time_correlation(c, tk)
            L.append(f"\nTicker {tk}: n_ticks={corr['n']}, corr(time,price)={corr['corr_time_price']}")
        L.append("")
    L.append("## Lessons / method")
    L.append("- Compare forecast revisions (Δ°F per epoch) against same-window mid-price changes for weather tickers once live ticks exist; a revision that does not move price is either already priced or the bucket grid is too coarse.")
    L.append("- Unexpected-weather moves (≥$0.10 jumps) are flagged in the main report with news-search links; cross-check against NWS alerts/revisions at that epoch before attributing causality.")
    out = ROOT / "reports" / "WEATHER_DEEP_DIVE.md"
    out.write_text("\n".join(L), encoding="utf-8")
    return out

def build_master_links(repo: str = "bendiggity33-byte/SaveHumanity", branch: str = "main") -> Path:
    """SUPREME MASTER RESEARCH LINKS — every file with a working GitHub link + file-id."""
    root = ROOT
    skip_dirs = {".git", "__pycache__", ".arena", ".pytest_cache"}
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and not any(part in skip_dirs for part in p.parts) and p.name != "SUPREME MASTER RESEARCH LINKS.md":
            files.append(p.relative_to(root).as_posix())
    lines = ["# SUPREME MASTER RESEARCH LINKS — SaveHumanity", "",
             f"Repo: https://github.com/{repo} · Canonical branch for links: `{branch}` (session branch pushes update it on merge).",
             "Demo-only Kalshi system. Never enter credentials in this document.", ""]
    groups: dict[str, list[str]] = {}
    for f in files:
        top = f.split("/")[0]; groups.setdefault(top, []).append(f)
    for top in sorted(groups):
        lines.append(f"## {top}/"); lines.append("")
        for f in groups[top]:
            url = f"https://github.com/{repo}/blob/{branch}/{f}"
            lines.append(f"- [{f}]({url}) — file-id `{_fileid(f)}`")
        lines.append("")
    lines += ["## Flagged for Review", "",
              "- docs/LIMITATIONS.md — tool/connector limitations requiring manual review.",
              "- Verify each link after merge to the linked branch; session-branch links 404 on `main` until merged (by design).", ""]
    out = root / "SUPREME MASTER RESEARCH LINKS.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
