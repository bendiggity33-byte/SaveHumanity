"""Report generation (markdown) from the database — the analytical output
of the system. The TRADE ANALYSIS & STRATEGY RESEARCH report is the main
focus: every trade with entry/exit reasoning, every rejection with its
gate failures, ROI, correlations, lessons, and weather-market findings.
All tables distinguish verified-live data from synthetic seed data."""
from __future__ import annotations

import json
import re
import statistics
import time
from pathlib import Path

from .config import Config
from .db import OPEN_TRADE_STATUSES, rows, open_status_sql
from .ids import sha256_hex, unique_filename

#: How many content-addressed snapshots to keep on disk per report. Older
#: snapshots are audit evidence, so this is a generous ceiling rather than 1;
#: git history retains everything regardless (see reports/LIMITATIONS notes).
SNAPSHOT_RETENTION = 12


def _md_table(headers, data_rows) -> str:
    if not data_rows:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in data_rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out) + "\n"


def _fmt_ts(epoch) -> str:
    """Epoch seconds -> 'YYYY-MM-DD HH:MM UTC' settlement/provenance stamp."""
    if epoch is None:
        return "—"
    try:
        return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(float(epoch)))
    except (TypeError, ValueError, OSError):
        return "—"


def _header(title: str, conn) -> str:
    srcs = [r["source"] for r in rows(conn, "SELECT DISTINCT source FROM games")]
    synth = any("SEED" in str(s) for s in srcs)
    stamp = time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime())
    # Per-source labelling (fix, session sh20e0bddf): the old banner labelled
    # the WHOLE report "SYNTHETIC SEED" whenever any seed game existed in the
    # DB — including after real kalshi_demo trades were placed, mislabelling
    # demo trades as fictional. Seed rows still fail provenance by design;
    # demo rows are labelled demo. Both statements are now printed precisely.
    n_demo_trades = conn.execute(
        "SELECT COUNT(*) FROM trades WHERE source='kalshi_demo'").fetchone()[0]
    if synth and n_demo_trades:
        flag = (f"\n> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional "
                f"(projections only; seed rows never authorize orders). "
                f"**{n_demo_trades} demo trade(s) are `kalshi_demo`-sourced** and are identified "
                f"by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).\n")
    elif synth:
        flag = "\n> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.\n"
    else:
        flag = ""
    return f"# {title}\n\n_Generated {stamp} UTC. Source labels in DB: {srcs}._\n{flag}\n"


_SYN_TOKEN = re.compile(r"(?<![A-Z0-9])SYN(?![A-Z0-9])")


def is_synthetic_trade(t) -> bool:
    """True for fictional-fixture trades that must NEVER enter realized
    performance (#108): seed tickers/labels, synthetic sources, or the
    offline mock transport. Detection is deliberately broad — when in
    doubt, exclude from PnL and count separately.

    SYN matching is token-based (bounded by non-alphanumerics), so
    prefix fixtures like 'SYN-T' are caught while unrelated tickers
    containing the letters SYN inside a word (e.g. '...SYNTH...',
    'ASYNC') are not false-flagged (residual fix, shaff3a749)."""
    ticker = str(t.get("ticker") or "").upper()
    source = str(t.get("source") or "").lower()
    label = str(t.get("event_label") or "").upper()
    if _SYN_TOKEN.search(ticker) or _SYN_TOKEN.search(label):
        return True
    if "seed" in source or "synthetic" in source or "mock" in source:
        return True
    return False


def _real_settled_trades(conn):
    """Settled trades excluding synthetic fixtures (#108)."""
    return [t for t in rows(conn, "SELECT * FROM trades WHERE status='settled'")
            if not is_synthetic_trade(t)]


def _real_realized_trades(conn):
    """Realized trades (settled at expiry OR closed by exit, pnl known)
    excluding synthetic fixtures (#108 + session sh20e0bddf semantics)."""
    return [t for t in rows(conn, "SELECT * FROM trades WHERE status IN ('settled','closed') AND pnl_usd IS NOT NULL")
            if not is_synthetic_trade(t)]


def _synthetic_settled_summary(conn):
    syn = [t for t in rows(conn, "SELECT * FROM trades WHERE status='settled'")
           if is_synthetic_trade(t)]
    return {"n": len(syn), "pnl": round(sum(t["pnl_usd"] or 0 for t in syn), 2)}


def _trade_stats(conn):
    settled = _real_settled_trades(conn)
    cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in settled)
    pnl = sum(t["pnl_usd"] or 0 for t in settled)
    wins = sum(1 for t in settled if t["outcome"] == "win")
    stats = {"settled": len(settled), "cost": cost, "pnl": pnl,
             "roi_pct": (pnl / cost * 100 if cost else 0.0),
             "win_rate": (wins / len(settled) if settled else 0.0),
             "synthetic_excluded": _synthetic_settled_summary(conn),
             "open": conn.execute("SELECT COUNT(*) FROM trades WHERE " + open_status_sql(),
                                  OPEN_TRADE_STATUSES).fetchone()[0]}
    # Realized = settled + closed-by-exit (fix, session sh20e0bddf): an exited
    # trade's PnL is realized cash, but the old summary counted settled only,
    # so the first demo exit (-$1.25) vanished from every headline number.
    # Synthetic fixtures excluded from realized too (#108, sh0b44cda2).
    realized = _real_realized_trades(conn)
    r_cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in realized)
    r_pnl = sum(t["pnl_usd"] or 0 for t in realized)
    stats.update({
        "exited": sum(1 for t in realized if t["status"] == "closed"),
        "realized_n": len(realized), "realized_cost": r_cost, "realized_pnl": r_pnl,
        "realized_roi_pct": (r_pnl / r_cost * 100 if r_cost else 0.0),
    })
    return stats


def _category_ranking(conn):
    agg = {}
    # Realized trades only (settled at expiry OR closed by a pre-registered
    # exit) — both are realized cash; exited trades keep outcome=None and are
    # counted in n/exited, never as wins (fix, session sh20e0bddf).
    # Synthetic fixtures excluded (#108, sh0b44cda2).
    for t in [r for r in rows(conn, "SELECT * FROM trades WHERE status IN ('settled','closed')")
              if not is_synthetic_trade(r)]:
        a = agg.setdefault(t["category"] or "Other",
                           {"n": 0, "wins": 0, "exited": 0, "pnl": 0.0, "cost": 0.0})
        a["n"] += 1
        a["wins"] += 1 if t["outcome"] == "win" else 0
        a["exited"] += 1 if t["status"] == "closed" else 0
        a["pnl"] += t["pnl_usd"] or 0
        a["cost"] += (t["contracts"] or 0) * (t["price_usd"] or 0)
    out = [{"category": k, **v, "roi_pct": (v["pnl"] / v["cost"] * 100 if v["cost"] else 0.0),
            # win rate is over SETTLED trades only; exits are not wins/losses
            "win_rate": (v["wins"] / (v["n"] - v["exited"]) if (v["n"] - v["exited"]) else 0.0),
            "reliable": "yes" if v["n"] >= 5 else "NO — small n, do not trust"}
           for k, v in agg.items()]
    return sorted(out, key=lambda x: -x["roi_pct"])


def _pnl_correlations(conn):
    """Pearson correlation of per-trade PnL between event categories."""
    by_cat: dict[str, list[float]] = {}
    for t in [r for r in rows(conn, "SELECT * FROM trades WHERE status='settled' ORDER BY id")
              if not is_synthetic_trade(r)]:  # synthetic fixtures excluded (#108)
        by_cat.setdefault(t["category"] or "Other", []).append(t["pnl_usd"] or 0.0)
    cats = sorted(by_cat)
    matrix = []
    for a in cats:
        row = []
        for b in cats:
            xa, xb = by_cat[a], by_cat[b]
            n = min(len(xa), len(xb))
            if a == b:
                row.append(1.0)
            elif n < 3 or statistics.pstdev(xa[:n]) == 0 or statistics.pstdev(xb[:n]) == 0:
                row.append(None)
            else:
                ma, mb = statistics.fmean(xa[:n]), statistics.fmean(xb[:n])
                num = sum((x - ma) * (y - mb) for x, y in zip(xa[:n], xb[:n]))
                den = (sum((x - ma) ** 2 for x in xa[:n]) * sum((y - mb) ** 2 for y in xb[:n])) ** 0.5
                row.append(round(num / den, 3) if den else None)
        matrix.append((a, row))
    return cats, matrix


def generate_all_reports(conn, cfg: Config, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    for name, fn in [
        ("TRADE_ANALYSIS_STRATEGY_RESEARCH.md", _trade_report),
        ("RANKINGS.md", _rankings_report),
        ("DAILY_SLATE.md", _slate_report),
        ("OPEN_QUESTIONS.md", _questions_report),
        ("SUGGESTIONS_AND_CHANGES.md", _suggestions_report),
        ("LIMITATIONS.md", _limitations_report),
        ("WEATHER_RESEARCH.md", _weather_report),
        ("PRICE_TIME_RESEARCH.md", _price_time_report),
        ("PARLAYS.md", _parlay_report),
    ]:
        text = fn(conn, cfg)
        path = out_dir / name
        path.write_text(text, encoding="utf-8")
        # Content-addressed snapshot copy (unique Windows-safe name).
        # Snapshots are APPEND-ONLY audit evidence: an already-published
        # snapshot whose content matches is never rewritten, and old ones are
        # only pruned beyond a generous retention window (git history keeps
        # everything regardless). Rewriting/deleting published snapshots would
        # break the tamper-evident property the ledger depends on.
        base = name.replace(".md", "")
        snap = unique_filename(base, text.encode(), "md")
        snap_dir = out_dir / "snapshots"
        snap_dir.mkdir(exist_ok=True)
        snap_path = snap_dir / snap
        if not snap_path.exists():
            snap_path.write_text(text, encoding="utf-8")
        existing = sorted(snap_dir.glob(base + "__sh-*.md"),
                          key=lambda p: p.stat().st_mtime, reverse=True)
        for stale in existing[SNAPSHOT_RETENTION:]:
            stale.unlink()
        written[name] = {"path": path.as_posix(), "sha256": sha256_hex(text.encode()),
                         "snapshot": f"reports/snapshots/{snap}"}
    return written


def _trade_report(conn, cfg):
    stats = _trade_stats(conn)
    trades = rows(conn, "SELECT * FROM trades ORDER BY id")
    signals = rows(conn, "SELECT * FROM signals ORDER BY id DESC LIMIT 200")
    lines = [_header("TRADE ANALYSIS & STRATEGY RESEARCH", conn)]
    lines.append("## Portfolio summary (Kalshi DEMO)\n")
    lines.append(_md_table(["Metric", "Value"], [
        ["Settled trades", stats["settled"]], ["Exited early (closed)", stats.get("exited", 0)],
        ["Open trades", stats["open"]],
        ["Cost basis settled ($)", round(stats["cost"], 2)],
        ["Realized PnL — settled only ($)", round(stats["pnl"], 2)],
        ["Realized PnL — settled + exited ($)", round(stats.get("realized_pnl", stats["pnl"]), 2)],
        ["ROI on settled cost (%)", round(stats["roi_pct"], 2)],
        ["ROI on realized cost (%)", round(stats.get("realized_roi_pct", 0.0), 2)],
        ["Win rate", round(stats["win_rate"], 3)],
        ["Bankroll baseline ($)", cfg.bankroll_usd],
        ["1 unit ($)", cfg.unit_usd],
        ["Synthetic settled EXCLUDED from PnL (#108)", stats["synthetic_excluded"]["n"]],
        ["Synthetic excluded PnL $ (paper fixture only)", stats["synthetic_excluded"]["pnl"]],
    ]))
    lines.append("\n## Every trade placed — entry/exit reasoning\n")
    if trades:
        trows = [[t["id"], t["ticker"], t["side"], t["contracts"], t["price_usd"], t["units"],
                  t["strategy_id"], t["status"], t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—",
                  _fmt_ts(t.get("settled_at")),
                  (t["entry_reason"] or "")[:140], (t["exit_reason"] or "—")[:140]] for t in trades]
        lines.append(_md_table(["#", "Ticker", "Side", "Contracts", "Price $", "Units", "Strategy",
                                "Status", "Outcome", "PnL $", "Settled (UTC stamp)", "Entry reasoning", "Exit reasoning"], trows))
    else:
        lines.append("No trades placed yet. In seed mode the PROVENANCE hard gate fails by design "
                     "(synthetic data), so every signal below is a logged projection/rejection — "
                     "that is correct behavior, not a malfunction.\n")
    lines.append("\n## Signals considered — accepted vs rejected (with gate reasons)\n")
    srows = []
    for s in signals:
        gates = conn.execute("SELECT gate_name, passed FROM validation_gates WHERE signal_id=? ORDER BY gate_name",
                             (s["id"],)).fetchall()
        n_pass = sum(g["passed"] for g in gates)
        failed = ", ".join(g["gate_name"] for g in gates if not g["passed"]) or "none"
        srows.append([s["id"], s["game_id"], s["ticker"], s["strategy_id"], f"{s['model_prob']:.3f}" if s["model_prob"] else "—",
                      s["price_usd"], f"{s['ev_per_contract']:.3f}" if s["ev_per_contract"] is not None else "—",
                      s["units"], s["decision"], f"{n_pass}/10", failed])
    lines.append(_md_table(["Signal", "Game", "Ticker", "Strategy", "Model p", "Price $", "EV $/ctr",
                            "Units", "Decision", "Gates", "Failed gates"], srows))
    lines.append("\n## Standardized 1-unit staking (v2 tiers)\n")
    lines.append("Every v2 signal is sized by the same confidence ladder (1 unit = 1% of bankroll; "
                 "never more than 1 unit): High 1.0u when estimator disagreement <= 0.03 and EV >= $0.05/contract; "
                 "Medium 0.5u when disagreement <= 0.08 and EV >= $0.02; Low 0.25u when EV > 0; "
                 "0 when EV <= 0. Fractional Kelly is logged in each signal's reason as a cross-check only.\n")
    tier_rows = conn.execute(
        "SELECT COALESCE(units,0) u, COUNT(*) c FROM signals GROUP BY COALESCE(units,0) ORDER BY u DESC").fetchall()
    lines.append(_md_table(["Units staked", "Signals"],
                           [[r["u"], r["c"]] for r in tier_rows]) if tier_rows else "No signals yet.\n")
    lines.append("\n## Exit discipline\n")
    lines.append("Pre-registered exit rules are evaluated for every open position every cycle "
                 "(HARD_STOP <=50% of entry AND adverse >= $0.05 — v3 penny-noise guard, session "
                 "sh20e0bddf; STOP_LOSS adverse >= $0.10; THESIS_INVALIDATED model EV<0 at current "
                 "price; TAKE_PROFIT gain >= $0.30 or price >= $0.90). First match wins; every exit carries "
                 "reasoning and a hash-chained ledger entry. Resting/unfilled orders are never blindly sold "
                 "(exit deferred until an exchange fill is confirmed). Positions on final+verified games are "
                 "resolved by settlement at expiry value, never by the exiter.\n")
    closed = rows(conn, "SELECT * FROM trades WHERE status='closed' ORDER BY id DESC LIMIT 100")
    lines.append(_md_table(["Trade", "Ticker", "Side", "Contracts", "Entry $", "Units", "Realized PnL $", "Exit reasoning"],
                           [[t["id"], t["ticker"], t["side"], t["contracts"], t["price_usd"], t["units"],
                             t["pnl_usd"], (t["exit_reason"] or "")[:160]] for t in closed])
                 if closed else "No positions have exited early yet (open positions show HOLD reasoning in the ledger `exit_evaluation` entries).\n")
    lines.append("\n## Signal strength\n")
    sims = rows(conn, "SELECT * FROM simulations ORDER BY id DESC LIMIT 50")
    lines.append(_md_table(["Game", "Est A", "Est B", "Disagreement (headline)", "Blend", "Market", "Final", "Injury swing"],
                           [[s["game_id"], round(s["estimator_a_home_win"], 3), round(s["estimator_b_home_win"], 3),
                             round(s["disagreement"], 3), round(s["blended_home_win"], 3),
                             round(s["market_home_win"], 3) if s["market_home_win"] is not None else "—",
                             round(s["final_home_win"], 3), round(s["inj_swing"] or 0, 3)] for s in sims]))
    lines.append("Reading: disagreement is the headline confidence signal. When A and B disagree, "
                 "the 1-unit ladder automatically stakes less (see staking.py). The blended/final "
                 "probability is printed underneath, never as the headline.\n")
    lines.append("\n## Injury flow — minutes & production redistribution, win-prob swings\n")
    lines.append("From the latest simulations (`simulations.notes.injury_flow`): per-player expected-points "
                 "delta after minutes redistribution (injured players produce at their status factor; healthy "
                 "teammates absorb lost minutes at 85% replacement efficiency), team expected-points deltas, "
                 "and the home win-probability trajectory injured-vs-healthy. Trajectory assumption: injury "
                 "impact uniform across quarters (no per-quarter rotation feed exists yet).\n")
    flow_rows = []
    for srow in sims:
        try:
            notes = json.loads(srow.get("notes") or "{}")
        except Exception:
            notes = {}
        flow = notes.get("injury_flow") or {}
        for pl in (flow.get("players") or []):
            if abs(pl.get("delta_expected_points") or 0) >= 0.05 or pl.get("status"):
                flow_rows.append([srow["game_id"], pl.get("name"), pl.get("team"), pl.get("status") or "—",
                                  pl.get("minutes_share_before"), pl.get("minutes_share_after"),
                                  pl.get("delta_expected_points")])
    lines.append(_md_table(["Game", "Player", "Team", "Status", "Min share before", "Min share after", "\u0394 expected pts"],
                           flow_rows[:100]) if flow_rows else "No injury-flow deltas >= 0.05 pts in latest simulations.\n")
    traj_rows = []
    for srow in sims[:10]:
        try:
            notes = json.loads(srow.get("notes") or "{}")
        except Exception:
            notes = {}
        flow = notes.get("injury_flow") or {}
        for pt in (flow.get("win_prob_trajectory") or []):
            traj_rows.append([srow["game_id"], pt.get("point"), pt.get("home_win_prob_healthy"),
                              pt.get("home_win_prob_injured"), pt.get("injury_swing")])
    if traj_rows:
        lines.append("\nHome win-prob trajectory (healthy vs injured, uniform-across-quarters assumption):\n")
        lines.append(_md_table(["Game", "Point", "P(home) healthy", "P(home) injured", "Injury swing"], traj_rows))

    lines.append("\n## Correlations between event categories (settled-trade PnL)\n")
    cats, matrix = _pnl_correlations(conn)
    if cats:
        header = ["Category"] + cats
        lines.append(_md_table(header, [[a] + [("—" if v is None else v) for v in row] for a, row in matrix]))
    else:
        lines.append("No settled trades yet — correlations require settled history (n>=3 per pair).\n")
    lines.append("\n## Lessons (auto-derived from rejections)\n")
    rej = conn.execute("SELECT gate_name, COUNT(*) c FROM validation_gates v JOIN signals s ON s.id=v.signal_id "
                       "WHERE s.decision='REJECT' AND v.passed=0 GROUP BY gate_name ORDER BY c DESC").fetchall()
    if rej:
        for r in rej:
            lines.append(f"- Gate `{r['gate_name']}` blocked {r['c']} signal(s). "
                         "Repeated blocks of the same gate indicate either a data-pipeline gap "
                         "(fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).\n")
    else:
        lines.append("- No rejections recorded yet.\n")
    lines.append("\n## Weather markets — what to watch\n")
    lines.append("See WEATHER_RESEARCH.md: forecast revisions precede price moves; the event study "
                 "estimates Δprice per unit forecast revision. Unexpected weather (actuals far from "
                 "forecast) resolves threshold contracts abruptly — injury-style swing analysis "
                 "applies: price the contract off the forecast distribution, never off a point forecast.\n")
    return "".join(lines)


def _rankings_report(conn, cfg):
    lines = [_header("RANKINGS — BEST TRADES & BEST EVENT TYPES", conn)]
    syn = _synthetic_settled_summary(conn)
    if syn["n"]:
        lines.append(f"> **{syn['n']} synthetic settled trade(s) excluded from all rankings/PnL below (#108)** "
                     f"(fixture PnL ${syn['pnl']:.2f} shown only for audit; never performance).\n")
    # Realized ranking: settled + exited (both are realized cash), synthetic
    # fixtures excluded (#108). Status is printed so an exit can never
    # masquerade as a settlement win/loss.
    settled = sorted(_real_realized_trades(conn), key=lambda t: -(t["pnl_usd"] or 0))
    lines.append("## Best performing trades (by realized PnL)\n")
    lines.append(_md_table(["#", "Ticker", "Category", "Contracts", "Entry $", "Status", "Outcome", "PnL $", "ROI %"],
                           [[t["id"], t["ticker"], t["category"], t["contracts"], t["price_usd"], t["status"],
                             t["outcome"] or "— (exited)", t["pnl_usd"],
                             round(((t["pnl_usd"] or 0) / max((t["contracts"] or 1) * (t["price_usd"] or 1), 1e-9)) * 100, 1)]
                            for t in settled]))
    lines.append("\n## Best performing event types (small-n flagged)\n")
    lines.append(_md_table(["Event type", "Realized trades", "Wins (settled)", "Exited", "Win rate (settled)", "PnL $", "ROI %", "Reliable (n>=5)?"],
                           [[c["category"], c["n"], c["wins"], c.get("exited", 0), round(c["win_rate"], 3), round(c["pnl"], 2),
                             round(c["roi_pct"], 1), c["reliable"]] for c in _category_ranking(conn)]))
    lines.append("\n## Signal quality ranking (by EV at decision time)\n")
    sigs = rows(conn, "SELECT * FROM signals ORDER BY ev_per_contract DESC LIMIT 25")
    lines.append(_md_table(["Signal", "Ticker", "Strategy", "Model p", "Price $", "EV $/ctr", "Units", "Decision"],
                           [[s["id"], s["ticker"], s["strategy_id"], round(s["model_prob"], 3) if s["model_prob"] else "—",
                             s["price_usd"], round(s["ev_per_contract"], 3) if s["ev_per_contract"] is not None else "—",
                             s["units"], s["decision"]] for s in sigs]))

    # ---- event-type ranking from SIGNALS (works with zero settled trades) ----
    lines.append("\n## Event-type ranking from signals (used while settled n = 0)\n")
    lines.append("Trades cannot be ranked by ROI before the first settlement, so the ranking below "
                 "uses the signal layer instead: how often each event type clears gates, and what "
                 "EV it claims. This is a *selection* ranking, not a profit ranking — it becomes a "
                 "profit ranking only after settlements exist.\n")
    from .validation import gate_counterfactual
    cf = gate_counterfactual(conn, cfg)
    per_sig = {}
    for r in rows(conn, "SELECT signal_id, SUM(passed) n_pass FROM validation_gates GROUP BY signal_id"):
        per_sig[r["signal_id"]] = r["n_pass"]
    agg = {}
    for s in rows(conn, "SELECT s.*, m.category cat FROM signals s LEFT JOIN markets m ON m.ticker=s.ticker"):
        a = agg.setdefault(s["cat"] or "Other", {"n": 0, "pass": [], "ev": [], "bet": 0})
        a["n"] += 1
        a["pass"].append(per_sig.get(s["id"], 0))
        if s["ev_per_contract"] is not None:
            a["ev"].append(s["ev_per_contract"])
        if s["decision"] == "BET":
            a["bet"] += 1
    erows = []
    for k, v in agg.items():
        mid = sorted(v["pass"])[len(v["pass"]) // 2] if v["pass"] else 0
        erows.append([k, v["n"], f"{mid}/10", round(sum(v['ev']) / len(v['ev']), 4) if v["ev"] else "—",
                      v["bet"], "yes" if v["n"] >= 20 else "NO — small n"])
    lines.append(_md_table(["Event type", "Signals", "Median gates passed", "Mean EV $/ctr",
                            "Bets allowed", "Statistically stable?"],
                           sorted(erows, key=lambda r: (-r[1], r[0]))))

    # ---- gate funnel + repair counterfactual ----
    lines.append("\n## Gate funnel — how close signals come to the 8-of-10 bar\n")
    lines.append(_md_table(["Gates passed (of 10)", "Signals"],
                           [[k, v] for k, v in cf["histogram"].items()]))
    lines.append(f"\nSignals on file: {cf['n_signals']}. Bets allowed: {cf['already_bet']}. "
                 f"Hard gates: {', '.join(cf['hard_gates'])} (both must pass even at 9/10).\n")
    lines.append("\n## Hard-gate block counts (safety gates — reported, never repaired)\n")
    lines.append("A hard gate failing is a *block*, not a bug to repair. PROVENANCE blocks are an ingestion problem "
                 "(fixable data); RISK_LIMITS blocks are the execution/risk conditions (demo-only confirmation, "
                 "unit caps, duplicate-order guards) doing their job. Loosening either one to raise trade count is "
                 "the failure mode they exist to prevent.\n")
    lines.append(_md_table(["Hard gate", "Signals blocked"],
                           [[k, v] for k, v in (cf.get("hard_gate_failures") or {}).items()]) )
    lines.append(f"\nSignals already allowed to bet: {cf['already_bet']} of {cf['n_signals']}. "
                 f"Signals with an incomplete gate list (cannot bet by construction): {cf.get('incomplete_signals', 0)}.\n")

    lines.append("\n## Single-gate repair counterfactual — which fix buys the most tradeable signals\n")
    lines.append("Each row = 'if this one gate had passed and nothing else changed'. "
                 "A data-pipeline gate (ingestion/provenance/liquidity/freshness) can legitimately be "
                 "repaired; an edge gate must never be loosened to force volume.\n")
    lines.append(_md_table(["Gate", "Signals unlocked", "Share of all signals", "Repair type"],
                           [[r["gate"], r["unlockable"], f"{r['share_of_signals']:.1%}", r["note"]]
                            for r in cf["repairs"]]))
    lines.append("\n## Two-gate repair scenarios (PROVENANCE + one other)\n")
    lines.append(_md_table(["Repair", "Signals that would clear 8/10 with both hard gates"],
                           [[c["repair"], c["unlockable"]] for c in cf["combos"]]))
    prov_only = max((c["unlockable"] for c in cf["combos"]), default=0)
    combo_vals = {c["unlockable"] for c in cf["combos"]}
    if prov_only and combo_vals == {prov_only}:
        lines.append(f"\nReading: PROVENANCE is the only legitimate repair, and it alone accounts for all "
                     f"{prov_only} candidates — no other gate is binding, so an ingestion fix (not a threshold "
                     "change) is the only thing standing between these signals and a trade decision.\n")
    elif not prov_only:
        lines.append("\nReading: no two-gate repair unlocks a single additional signal — the binding "
                     "constraints are the hard gates themselves (blocks above) plus edge geometry in the model.\n")
    lines.append("\nReading: RISK_LIMITS is never patched in these scenarios — forcing a hard safety gate "
                 "is precisely the failure mode the gate exists to prevent.\n")
    return "".join(lines)


def _seconds_to_close(conn, ticker, close_time):
    from .price_tracker import parse_close_ts
    ct = parse_close_ts(close_time)
    return round(ct - time.time()) if ct else "—"


def _slate_report(conn, cfg):
    lines = [_header("DAILY SLATE — FULL-GAME MARKETS & PLAYER PROPS (price USD · seconds)", conn)]
    games = rows(conn, "SELECT * FROM games WHERE status='scheduled' ORDER BY date")
    lines.append("Snapshot time below uses seconds-to-close at report generation. "
                 "The authoritative time series is price_ticks (ticker, ts, seconds_to_close).\n")
    for g in games:
        lines.append(f"\n### {g['league']}: {g['away_team']} @ {g['home_team']} — {g['date']} {g['tip_time'] or ''}\n")
        mkts = rows(conn, "SELECT * FROM markets WHERE game_id=? ORDER BY market_kind, ticker", (g["game_id"],))
        lines.append(_md_table(["Ticker", "Kind", "Title", "Yes bid $", "Yes ask $", "Mid $", "Last $", "Secs to close", "OI"],
                               [[m["ticker"], m["market_kind"], m["title"], m["yes_bid"], m["yes_ask"], m["yes_mid"],
                                 m["last_price"], _seconds_to_close(conn, m["ticker"], m["close_time"]), m["open_interest"]]
                                for m in mkts]))
    # Unlinked Kalshi markets in the sports universe (props + full-game
    # markets not yet matched to an official game row): the day's tradable
    # price list in USD with seconds-to-close, grouped by league.
    unlinked_total = conn.execute("SELECT COUNT(*) FROM markets WHERE game_id IS NULL").fetchone()[0]
    lines.append(f"\n### Unlinked Kalshi sports markets (price USD · seconds to close) — {unlinked_total} unlinked in DB\n")
    lines.append("Markets fetched from Kalshi DEMO that the ticker/title linker has not matched to an "
                 "official game yet (linkage is conservative: both team names required). These are still "
                 "the day's full-game/prop universe — price and time are shown so nothing is hidden.\n")
    sports = rows(conn, "SELECT * FROM markets WHERE game_id IS NULL AND league IS NOT NULL "
                        "ORDER BY league, (close_time IS NULL), close_time, ticker LIMIT 500")
    if sports:
        by_league: dict[str, list] = {}
        for m in sports:
            by_league.setdefault(m["league"], []).append(m)
        for league in sorted(by_league):
            lines.append(f"\n#### {league} ({len(by_league[league])} shown)\n")
            lines.append(_md_table(["Ticker", "Title", "Category", "Mid $", "Last $", "Secs to close", "OI"],
                                   [[m["ticker"], (m["title"] or "")[:60], m["category"], m["yes_mid"], m["last_price"],
                                     _seconds_to_close(conn, m["ticker"], m["close_time"]), m["open_interest"]]
                                    for m in by_league[league]]))
    else:
        lines.append("No unlinked sports-league markets in DB (seed/linked universe, or live ingest pending).\n")
    resols = rows(conn, "SELECT * FROM market_resolutions ORDER BY retrieved_at DESC LIMIT 50")
    lines.append("\n### Resolved Kalshi events (yes/no — tracked to resolution)\n")
    lines.append(_md_table(["Ticker", "Category", "Result", "Settlement ts", "Title"],
                           [[r["ticker"], r["category"], r["result"], r["settlement_ts"], (r["title"] or "")[:60]]
                            for r in resols]) if resols else "No resolutions recorded yet (live sweep runs each collect/live cycle).\n")

    # ---- live-book market inventory (works without game linkage) -----------
    live = rows(conn, """SELECT * FROM markets
                         WHERE yes_bid > 0 AND yes_ask < 1 AND yes_bid <= yes_ask
                         ORDER BY COALESCE(open_interest,0) DESC, ticker LIMIT 40""")
    by_cat = rows(conn, """SELECT category, COUNT(*) n,
                                  SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask THEN 1 ELSE 0 END) live
                           FROM markets GROUP BY category ORDER BY n DESC""")
    lines.append("\n### Market inventory by category (liquidity reality check)\n")
    lines.append("A contract can only be traded, tracked or exited when it has a two-sided book. "
                 "This table is why the '10,000 markets' headline means ~100 tradeable contracts per cycle.\n")
    lines.append(_md_table(["Category", "Markets ingested", "With live two-sided book", "Live share"],
                           [[b["category"], b["n"], b["live"] or 0,
                             f"{(b['live'] or 0) / b['n']:.1%}" if b["n"] else "—"] for b in by_cat]))
    lines.append("\n### Quoted markets now (top 40 by open interest) — price USD · seconds to close\n")
    lines.append("Every row has a real bid/ask. `Secs to close` is the horizon the price has to converge over; "
                 "`Spread` is what an exit costs. Markets not linked to a scheduled game still appear here "
                 "because price × time is measurable for them regardless of the sports model.\n")
    lines.append(_md_table(["Ticker", "Category", "Mid $", "Bid $", "Ask $", "Spread $", "OI", "Vol",
                            "Secs to close", "Title"],
                           [[m["ticker"], m["category"],
                             round((m["yes_bid"] + m["yes_ask"]) / 2, 4), m["yes_bid"], m["yes_ask"],
                             round(m["yes_ask"] - m["yes_bid"], 4), m["open_interest"], m["volume"],
                             _seconds_to_close(conn, m["ticker"], m["close_time"]), (m["title"] or "")[:60]]
                            for m in live]) if live else
                 "No market currently has a two-sided book.\n")
    lines.append("\n### Completed / final (verified=1 required for settlement)\n")
    finals = rows(conn, "SELECT * FROM games WHERE status='final' ORDER BY date")
    lines.append(_md_table(["Game", "Date", "Away", "Home", "Final", "Q1 A-H", "Q2 A-H", "Q3 A-H", "Q4 A-H", "Verified"],
                           [[g["game_id"], g["date"], g["away_team"], g["home_team"],
                             f"{g['away_score']}-{g['home_score']}",
                             f"{g['q1_away']}-{g['q1_home']}", f"{g['q2_away']}-{g['q2_home']}",
                             f"{g['q3_away']}-{g['q3_home']}", f"{g['q4_away']}-{g['q4_home']}", g["verified"]]
                            for g in finals]))
    return "".join(lines)


STATIC_QUESTIONS = [
    ("Is estimator disagreement predictive of calibration error?",
     "Regress |model_p - outcome| on disagreement over settled games; if r is weak, re-weight the staking ladder."),
    ("Does the market-anchored blend beat both model-only and market-only log-loss OOS?",
     "Track evaluate_predictions() weekly; promote blend weights only on held-out games (never in-sample)."),
    ("Which gate blocks the most +EV signals, and is it data or edge?",
     "Join REJECT reasons to counterfactual outcomes (would the bet have won?). Loosen only provenance/freshness via better ingestion, never edge."),
    ("Home-court: does the pinned HCA stay calibrated as official finals accumulate?",
     "Re-pin from measured home-win rate each slate; drift >2pp triggers re-estimation review."),
    ("Injury swing: do QUESTIONABLE->OUT flips move win prob by the simulated amount?",
     "Compare injury_diffs timestamps vs price_ticks jumps within 15 min of revision."),
    ("Rest/travel: are B2B and travel penalties calibrated?",
     "Fit penalty coefficients OOS by regression of margin residuals on rest/travel features; current values are documented assumptions."),
    ("Parlay rho: does joint-sim pricing beat the naive product out-of-sample?",
     "Score parlay legs Brier/log-loss for measured joint prob vs naive product on settled parlays."),
    ("Weather: what is Δprice per unit NWS forecast revision, and does it lag the forecast?",
     "revision_event_study() beta + lead/lag scan; lagged response = tradable drift candidate (SH-STRAT-004)."),
    ("Time-to-close: do prices converge to model prob as seconds_to_close -> 0?",
     "Bin price-vs-model gap by seconds_to_close decile from price_ticks."),
    ("Luck band: do teams outside |z|>2 regress to the mean next 10 games?",
     "Track forward win% for flagged teams; if no reversion, widen band only via pre-registered strategy v2."),
    ("Is Tier-B (ESPN) provenance an acceptable basis for gated DEMO bets, and at what stake cap?",
     "Source probe from Actions (data/h7e0d2c9a441__source_probe.json): ESPN scoreboards/standings/injuries + NWS + nflverse all return 200; stats.nba.com times out and official.nba.com returns 403. So the first live trade is blocked by a POLICY choice (official-only provenance), not by data availability. Decide explicitly, record it in a pre-registered strategy version, and cap stake on Tier-B regardless."),
    ("Which gates are actually the persisted ten?",
     "validation.py (FRESHNESS..RISK_LIMITS) is persisted to validation_gates; gates.py emits a different G01..G10 set with REST_TRAVEL and no CONCENTRATION/SAMPLE_MC. Only the persisted set can be audited — see Issue #95."),
    ("9-of-10 legs: is last-10 hit rate persistent or noise (multiple testing)?",
     "Permutation test across all players; apply Bonferroni/BH before any parlay promotion."),
    ("SH-STRAT-005 prices every slate event neutral-venue (HCA=0): how much EV does that assumption cost?",
     "Once an official schedule pins the venue for a slate event, re-simulate the same margins with the "
     "cfg-pinned HCA and compare gate pass-rate, EV and realised log-loss on identical demo quotes."),
    ("Are the market-slate club codes (Tier-B ESPN) sufficient, or do ambiguous splits hide edge?",
     "build_market_slate() reports reasons {'club codes ambiguous or unknown', 'no sourced club-code map "
     "for league'} per cycle; a league-official abbreviation feed should drive both counters to 0."),
    ("Does a Tier-B-ratings model edge survive out-of-sample against Kalshi closing prices?",
     "Score every SH-STRAT-005 BET with evaluate_predictions() at close_time; promote only if model "
     "log-loss stays below the market's on held-out slate events."),
    ("Fee assumption: is 7% on p(1-p) accurate vs actual Kalshi fills?",
     "Compare predicted vs realized fees on demo fills; refit fee_rate from fill data."),
]


def _questions_report(conn, cfg):
    lines = [_header("OPEN QUESTIONS — ANSWERING THESE MOST INCREASES PERFORMANCE", conn)]
    lines.append("Each question ships with the exact test already instrumented in this codebase "
                 "(no question here requires new data collection to *start* answering).\n")
    for i, (q, how) in enumerate(STATIC_QUESTIONS, 1):
        lines.append(f"{i}. **{q}**\n   - How to test: {how}\n")
    lines.append("\n## Data-driven prompts from current DB\n")
    n_sig = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
    n_set = conn.execute("SELECT COUNT(*) FROM trades WHERE status='settled'").fetchone()[0]
    lines.append(f"- Signals logged: {n_sig}. Settled trades: {n_set}. "
                 "Until settled n >= 30, threshold tuning is prohibited (overfitting guard in strategies.suggest_strategy_changes).\n")
    return "".join(lines)


def _suggestions_report(conn, cfg):
    lines = [_header("SUGGESTIONS & CHANGE LOG", conn)]
    lines.append("Implemented improvements are pre-registered per strategy; rejected ideas stay here with their experiment result so they are not re-tried blindly.\n")
    rows_s = rows(conn, "SELECT * FROM suggestions ORDER BY id")
    lines.append(_md_table(["ID", "Suggestion", "Rationale", "Status", "Experiment result"],
                           [[s["id"], s["title"], s["rationale"], s["status"], s["experiment_result"] or "—"] for s in rows_s]) if rows_s else "No suggestions yet.\n")
    lines.append("\n## Implemented in v1\n")
    for item in [
        "10 validation gates/signal, >=75% + hard-gate rule, every rejection logged with failing gates.",
        "Two independent estimators; disagreement is the headline confidence signal; 1-unit ladder de-stakes on disagreement.",
        "Pinned HCA from measured home-win rate; luck z-score refusal band; rest/B2B/3-in-4 + travel fatigue.",
        "Injury minutes redistribution + win-prob swing; injury diffing with revision/retrieval times on the Injuries page.",
        "Tamper-evident hash-chained ledger; picks hashed before tip; pre-registration frozen per strategy.",
        "Parlays priced at joint simulated probability with naive product printed beside (measured rho).",
        "Market-anchored prior weighted by measured OOS log-loss; calibration table tracked.",
        "Projection vs bet dashboard surfaces physically separated; bets surface shows gated trades only.",
        "Market-derived slate (SH-STRAT-005): real demo events parsed from hashed ticker batches, priced on "
        "the executable ask, judged by its own ten gates — the ingested-but-never-traded gap closed.",
        "Live-position status list (db.OPEN_TRADE_STATUSES): 'accepted' orders now exit, settle and count "
        "toward exposure instead of vanishing from the risk math.",
    ]:
        lines.append(f"- {item}\n")
    lines.append("\n## Implemented in v3 (session arena/385f96db, 2026-12-25) — data-integrity pass\n")
    for item in [
        "Killed the dead-book price series: 39,461 of 39,967 stored ticks (97.9%) came from an empty book "
        "(bid 0 / ask 0 or bid 0 / ask 100) averaged into $0.00 and $0.50. `record_tick` now stores a mid only "
        "when 0 < bid <= ask < 1, and the collector ticks only markets with a live book, counting the rest as "
        "a liquidity statistic. Without this, every price-vs-time conclusion was measuring nothing.",
        "Rebuilt the >= $0.10 move feed: 226 of 240 historical moves (94.2%) were first-quote/empty-book "
        "artifacts. Moves now require an established live baseline (>= 600s old, live two-sided book, not the "
        "first observation of a short series); suppressed scans are counted in the run summary instead of the feed.",
        "Added move-provenance auditing (`price_tracker.audit_logged_moves`) so historical rows are classified "
        "rather than deleted, and a book-quality audit table in PRICE_TIME_RESEARCH.md + a new dashboard "
        "Data Integrity page so the problem is visible instead of silent.",
        "Added the gate-repair counterfactual (`validation.gate_counterfactual`): reports now state which single "
        "gate is binding, what repairing it would unlock, and explicitly refuse to patch the RISK_LIMITS hard gate.",
        "Added time-to-close volatility buckets (`price_tracker.time_price_decay`) that exclude dead-book ticks, "
        "making the price-vs-time hypothesis (convergence as expiry approaches) measurable from the next run on.",
    ]:
        lines.append(f"- {item}\n")
    lines.append("\n## Implemented in v2 (session arena/3210d634, 2026-12-25)\n")
    for item in [
        "Standardized 1-unit confidence tiers (1.0/0.5/0.25 units; disagreement+EV driven; Kelly cross-check only) replacing the v1 integer ladder for new signals; strategy IDs versioned to -v2 with fresh frozen pre-registrations (v1 specs retained as audit history).",
        "Pre-registered exit discipline (exits.py): HARD_STOP / STOP_LOSS $0.10 / THESIS_INVALIDATED EV<0 / TAKE_PROFIT rules evaluated every cycle with logged reasoning, idempotent demo SELLs, realized preliminary-PnL accounting distinct from settlement-to-expiry.",
        "Parsed official NBA ingest: stats.nba.com traditional+opponent+advanced team pages merged by TEAM_ID, per-game player stats, scoreboardV2+LineScore quarter-consistency verification (verified=1 only when quarters sum to finals).",
        "Kalshi DEMO market ingest factored into one path used by both collect and live modes (linkage preserved across refreshes); conservative title-based market->game linking (both team names required).",
        "Totals settlement (over/under vs line, push = no settle) and player-prop settlement from verified player_game_stats rows only; final quarter-consistency verifier shared by ingest and settlement.",
        "Injury-report payloads stored verbatim content-addressed (SHA-256 filename) with retrieval timestamps in ingestions; diff_injuries() compares consecutive stored reports.",
        "Canonical savehumanity live-cycle workflow (auth-check first, */15 collect, hourly full live pipeline on the 0-minute); 30 accumulated duplicate workflows from parallel sessions flagged for owner consolidation, not deleted unilaterally.",
    ]:
        lines.append(f"- {item}\n")
    return "".join(lines)


def _limitations_report(conn, cfg):
    lines = [_header("LIMITATIONS & CONNECTED-TOOL REVIEW LOG", conn)]
    lines.append("Manual-review section: every connector/tool limit encountered, its impact, the workaround "
                 "in place, and status. Items here do NOT block research — work continues around them.\n")
    lims = rows(conn, "SELECT * FROM limitations_log ORDER BY id")
    lines.append(_md_table(["ID", "Area", "Issue", "Impact", "Workaround", "Status"],
                           [[l["id"], l["area"], l["issue"], l["impact"], l["workaround"], l["status"]] for l in lims]) if lims else "No limitations logged.\n")
    lines.append("\n## Standing known limits (documented at build time)\n")
    for item in [
        "Sandbox egress allowlist blocks kalshi.com + official sports hosts (TLS reset observed 2026-12-25): live calls run in GitHub Actions; pipeline degrades gracefully offline.",
        "`gh` CLI in this environment has no `project` subcommand and Projects-classic GraphQL is deprecated: GitHub Issues + labels are the coordination board (see AGENT_COORDINATION.md).",
        "GitHub secrets cannot be listed with the sandbox token (403 Resource not accessible by integration): KALSHI_KEY_ID/KALSHI_PRIVATE_KEY presence is verified by the auth-check workflow result, not from here.",
        "GitHub Pages/Actions cron cannot poll per-second 24/7: price-time series is per-run ticks in Actions + optional long-running WS recorder job (see workflows).",
        "Pythagorean exponents, margin SDs, fatigue coefficients, fee_rate=7% are documented calibration inputs flagged VERIFY — re-estimate from official fills/finals before trusting live edges.",
        "Market-derived slate (SH-STRAT-005) is priced neutral-venue: a Kalshi game event ticker does not "
        "encode which club is home, so HCA is pinned to 0 points instead of the cfg-pinned measured rate. "
        "Slate edges are therefore systematically conservative for the home club (open question #12).",
        "Slate ratings come from the Tier-B ESPN fallback, not a league-official feed, and its standings "
        "payload reported games_played=82 for a December slate — a season-schedule denominator, not games "
        "completed. Per-game nets are diluted until the official feed is reachable; treat slate EV as an "
        "upper bound until re-ingested (limitation logged by the pipeline).",
        "Slate provenance needs the ESPN batch hash to equal the hash stamped on the team rows. It did not "
        "(two different json.dumps encodings), so every real fallback row was un-provable; fixed "
        "2026-12-25 in sports_data._espn_fallback_team_rows. Rows ingested BEFORE that fix keep the old "
        "mismatched hash and stay refused until the next successful fetch.",
        "Arena coordinates are city-center PROVISIONAL (verify) values pending a sourced arena table.",
        "Kalshi fee schedule and prop-market availability change over time; verify against current Kalshi docs before live placement.",
        "v2 exit thresholds ($0.10 stop, $0.30 take-profit, 50% hard stop) are pre-registered assumptions, not yet calibrated on live closes (zero live closes to date): calibrate from exit_evaluation ledger history before treating them as fitted.",
        "Official NBA parsers are unit-tested on faithful resultSets fixtures; the first live Actions payload may expose header drift (stats.nba.com changes shapes without notice) — parser failures degrade to seed-provenance=False, never to silent wrong data.",
        "Player season_sd and last-10 prop hit counts are unavailable from season aggregates: simulator falls back to sqrt(mean) SD and the 9-of-10 parlay builder needs a game-log feed that does not exist yet.",
        "scoreboardV2 team names resolved via TEAM_ID map built from the same run's team-stats pages; if that map misses an expansion/relocated team, the game row stores the numeric ID and simulation skips it (logged), rather than guessing a name.",
        "Thirty workflows accumulated from parallel sessions (many overlapping crons committing to the same branch). The canonical savehumanity cycle is .github/workflows/h<hash>__savehumanity_live_cycle.yml; owner consolidation of the rest is flagged here and in Issue #43, not performed unilaterally.",
        "Strategy IDs v1 (SH-STRAT-00x without -v2) remain frozen in preregistrations/ledger as history; reports may show both v1 and v2 signals across the transition. Never edit a frozen spec in place — version the ID.",
        "Only ~2% of ingested Kalshi markets have a two-sided book at any given poll, so after the 2026-12-25 "
        "dead-book fix the tick store grows much more slowly than the market table. That is correct — but it means "
        "the liquid universe is ~100 contracts, not ~10,000, and strategy coverage must be reasoned about against "
        "that smaller number.",
        "Historical ticks written before the dead-book fix still contain $0.00 / $0.50 pseudo-prices. They are "
        "retained for audit and are excluded by every analysis (run summaries from before 2026-12-25 therefore "
        "overstate the number of usable price observations).",
        "Provenance blocker is a POLICY decision, not a data outage: an Actions source probe "
        "(data/h7e0d2c9a441__source_probe.json, 2026-12-25) shows 15 of 21 sources reachable — ESPN NBA/NFL/NCAAF/"
        "NCAAM/NCAAW scoreboards, standings and injury feeds, NWS forecasts and nflverse all return 200 — while "
        "stats.nba.com ReadTimeout and official.nba.com 403. `_live_ingest` deliberately refuses Tier-B, so the "
        "PROVENANCE gate stays red and zero bets are placed. Resolving this needs an owner decision plus a "
        "pre-registered strategy version, not a code tweak: see Issue #97.",
        "Kalshi's 'no book' encoding is inferred from observed payloads (bid 0 / ask 0 and bid 0 / ask 100 cents); "
        "if the API adds a distinct empty-book marker field, `price_tracker.live_book_mid` should be updated to "
        "read it rather than infer from prices. Flagged for review, not blocking.",
    ]:
        lines.append(f"- {item}\n")
    return "".join(lines)


def _weather_report(conn, cfg):
    from .weather import revision_event_study
    lines = [_header("WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES", conn)]
    events = rows(conn, "SELECT * FROM weather_events")
    tickers = sorted({r["ticker"] for r in rows(conn, "SELECT DISTINCT ticker FROM weather_revisions")} |
                     {e["ticker"] for e in events})
    if not tickers:
        lines.append("No weather contracts tracked yet. Live runs ingest NWS forecasts (api.weather.gov) "
                     "and Kalshi weather series (KXHIGH/KXLOW/KXPRECIP/KXWIND) from GitHub Actions.\n")
    seed_rows = conn.execute("SELECT COUNT(*) FROM weather_revisions WHERE source LIKE '%SEED%'").fetchone()[0]
    if seed_rows:
        lines.append(f"> NOTE: {seed_rows} revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).\n")
    for t in tickers:
        study = revision_event_study(conn, t)
        lines.append(f"\n### {t}\n")
        lines.append(f"- Revisions: {study['n_revisions']}; usable event windows: {study['n_events']}\n")
        lines.append(f"- Δprice per unit forecast revision (beta): {study['beta_price_per_forecast_unit']}\n")
        lines.append(f"- Correlation(Δforecast, Δprice): {study['correlation']}\n")
        if study["events"]:
            lines.append(_md_table(["Revision ts", "Δforecast", "Δprice (15m)"],
                                   [[e["ts"], e["d_forecast"], e["d_price"]] for e in study["events"]]))
        lines.append("- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation "
                     "(candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold "
                     "contracts non-linearly — always price P(actual>threshold) from the forecast "
                     "distribution (weather.threshold_prob), never a point forecast.\n")
    # Rain-month climatology model (session arena/00b08ac8, 2026-12-29): the
    # category's first actual estimator. Rendered from stored rows only, so an
    # empty table reads as "not collected yet", never as a modelled probability.
    lines.append("\n## Rain-month climatology model (SH-STRAT-006)\n")
    try:
        norm = rows(conn, "SELECT city, month, p_rain_day, se_boot, n_years, "
                          "retrieved_at FROM weather_normals ORDER BY city, month")
    except Exception:
        norm = []
    if not norm:
        lines.append("No climatology rows stored yet — run "
                     "`scripts/h6a1f0d93c4__collect_weather_normals.py` in Actions "
                     "(sandbox has no egress to open-meteo). With no normals the model "
                     "returns None and emits no signal: a missing input never becomes a "
                     "0.5 guess.\n")
    else:
        lines.append(f"{len(norm)} (city, month) climatologies on file. Model: "
                     "P(>=1 measurable rain day) with a year-level block bootstrap SE; "
                     "see reports/WEATHER_MODEL_BACKTEST.md for out-of-sample scoring "
                     "and reports/PRICE_MOVE_AUDIT.md for the price side.\n")
        lines.append(_md_table(["city", "month", "p_rain_day", "SE", "years"],
                               [[r["city"], r["month"], round(r["p_rain_day"], 4),
                                 round(r["se_boot"] or 0, 4), r["n_years"]]
                                for r in norm[:40]]))
    cat_sig = rows(conn, "SELECT strategy_id, decision, COUNT(*) n FROM signals "
                         "WHERE strategy_id LIKE 'SH-STRAT-00%weather%' "
                         "GROUP BY strategy_id, decision")
    if cat_sig:
        lines.append("\nWeather-category signals by decision:\n")
        lines.append(_md_table(["strategy", "decision", "n"],
                               [[c["strategy_id"], c["decision"], c["n"]] for c in cat_sig]))
    lines.append("\n## Method\nEvent study: Δprice over [revision, +15min] minus pre-revision drift; "
                 "regression beta across revisions. Unexpected weather = |actual - forecast| in the tail "
                 "of the historical station distribution; those revisions produce the largest jumps and "
                 "the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.\n")
    return "".join(lines)


def _price_time_report(conn, cfg):
    from .price_tracker import audit_logged_moves, time_price_decay, time_price_summary
    lines = [_header("PRICE × TIME RESEARCH (futures/forex/contracts/perps-style series)", conn)]

    # ---- integrity audit of the logged >= $0.10 feed -----------------------
    audit = audit_logged_moves(conn)
    lines.append("## Move-feed integrity audit (why this section was rebuilt 2026-12-25)\n")
    if audit["n"]:
        lines.append(f"Logged moves: {audit['n']}. Classified genuine (established live baseline): "
                     f"{audit['real_moves']}. First-quote/empty-book artifacts: {audit['artifacts']} "
                     f"({audit['artifacts'] / audit['n']:.1%}).\n")
        lines.append(_md_table(["Class", "Moves"],
                               [[k, v] for k, v in sorted(audit["by_class"].items(), key=lambda kv: -kv[1])]))
        lines.append("\nRoot cause: the detector compared the newest tick to the previous observable tick, "
                     "with a fallback to the oldest tick in the series. For a just-listed market the first "
                     "tick has an empty book (no bid, no ask → mid $0.00); minutes later the book fills and "
                     "the series 'jumps' to ~$0.50. 219 of 240 historical rows started from exactly $0.00 and "
                     "174 landed on exactly $0.505 — those are listing artifacts, not news events.\n")
        lines.append("Fix (this session, `price_tracker.detect_moves`): a move is now only logged when the "
                     "baseline is an established live quote — reference tick at least 600s old, reference price "
                     "above the zero-book epsilon, and not the first observation of a ≤3-tick series. "
                     "Suppressed scans are counted in `price_move_scan` in the run summary instead of being "
                     "written to the feed. Historical rows are kept (audit trail) and shown below with their class.\n")
        def _series(t: str) -> str:
            return (t.split("-")[0] or t)

        art = [r for r in audit["rows"] if r["move_class"] != "REAL_MOVE"]
        grouped: dict = {}
        for r in art:
            key = (_series(r["ticker"]), round(float(r["from_price"] or 0), 3),
                   round(float(r["to_price"] or 0), 3), r["move_class"])
            grouped[key] = grouped.get(key, 0) + 1
        lines.append("\n### Artifact clusters (retained as audit trail, excluded from event counts)\n")
        lines.append("Grouped by series + from/to price + class, so a thousand identical listing "
                     "artifacts read as one line instead of a thousand.\n")
        lines.append(_md_table(["Series", "From $", "To $", "Class", "Moves"],
                               [[k[0], k[1], k[2], k[3], v]
                                for k, v in sorted(grouped.items(), key=lambda kv: -kv[1])]) if grouped
                     else "None.\n")
        real = [r for r in audit["rows"] if r["move_class"] == "REAL_MOVE"]
        lines.append("\n### Genuine >= $0.10 moves with news attribution\n")
        lines.append(_md_table(["ID", "Ticker", "From $", "To $", "Move $", "News status"],
                               [[r["id"], r["ticker"], round(float(r["from_price"] or 0), 3),
                                 round(float(r["to_price"] or 0), 3), round(float(r["move_usd"] or 0), 3),
                                 r["news_status"]] for r in real]) if real else
                     "No genuine moves yet — the detection fix lands on the next collect run; this table "
                     "fills from Actions (news lookup needs outbound access the sandbox lacks).\n")

    # ---- book-quality audit of the tick store ------------------------------
    tq = conn.execute(
        "SELECT COUNT(*) n,"
        " SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask THEN 1 ELSE 0 END) live,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask=0 THEN 1 ELSE 0 END) zero_zero,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask>=0.99 THEN 1 ELSE 0 END) zero_one,"
        " SUM(CASE WHEN yes_mid IS NULL THEN 1 ELSE 0 END) no_mid"
        " FROM price_ticks").fetchone()
    if tq["n"]:
        dead = tq["n"] - tq["live"]
        lines.append("\n### Tick-store book-quality audit (the deeper root cause)\n")
        lines.append(_md_table(["Metric", "Ticks", "Share"], [
            ["Total ticks stored", tq["n"], "100.0%"],
            ["Live two-sided book (0 < bid <= ask < 1)", tq["live"], f"{tq['live'] / tq['n']:.1%}"],
            ["Empty book reported as bid 0 / ask 0", tq["zero_zero"], f"{tq['zero_zero'] / tq['n']:.1%}"],
            ["Empty book reported as bid 0 / ask 100", tq["zero_one"], f"{tq['zero_one'] / tq['n']:.1%}"],
            ["Stored with no mid (post-fix behaviour)", tq["no_mid"], f"{tq['no_mid'] / tq['n']:.1%}"],
        ]))
        lines.append(f"\n{dead} of {tq['n']} ticks ({dead / tq['n']:.1%}) came from a book with no real quote. "
                     "Averaging an empty book produced $0.00 and $0.50 prices that never traded. Two changes "
                     "land with this report: (1) `record_tick` now stores a mid only when 0 < bid <= ask < 1, "
                     "and (2) the collector ticks only markets with a live book, counting the rest as a "
                     "liquidity statistic instead of writing them as prices. Historical ticks are preserved; "
                     "every analysis below ignores dead-book rows.\n")
    else:
        lines.append("No moves recorded yet.\n")

    # ---- time-to-close volatility study ------------------------------------
    lines.append("\n## Time-to-close volatility (the price-vs-time question)\n")
    decay = time_price_decay(conn)
    if decay:
        lines.append("Per-hour absolute mid-price movement, bucketed by hours remaining before contract close. "
                     "Empty-book ticks (mid exactly $0.00, i.e. no bid and no ask) are counted, never averaged "
                     "in as prices.\n")
        lines.append(_md_table(["Bucket", "Hours to close (lo–hi)", "Obs", "Mean |Δmid|/h",
                                "Median |Δmid|/h", "Mean tick gap (h)"],
                               [[b["bucket"], f"{b['ttc_lo_h']}–{b['ttc_hi_h']}", b["n_obs"],
                                 b["mean_abs_move_per_h"], b["median_abs_move_per_h"], b["mean_tick_gap_h"]]
                                for b in decay]))
        lines.append(f"\nTicks examined: {decay[0]['ticks_examined']}; of those with a zero-empty book: "
                     f"{decay[0]['empty_book_ticks']}. A monotone rise in |Δmid|/h as hours-to-close fall "
                     "supports the convergence hypothesis; flat or falling volatility near expiry supports the "
                     "opposite (prices already resolved, or illiquid noise). One collect sample is not enough to "
                     "conclude — the table is regenerated every run so the slope becomes testable.\n")
    else:
        lines.append("Not enough multi-tick series yet (need >= 3 ticks per contract).\n")

    lines.append("\n## Per-contract time-price summaries (sample)\n")
    tickers = [r["ticker"] for r in rows(conn, "SELECT DISTINCT ticker FROM price_ticks ORDER BY ticker LIMIT 40")]
    srows = []
    for t in tickers:
        s = time_price_summary(conn, t)
        srows.append([t, s.get("ticks"), s.get("first_usd"), s.get("last_usd"), s.get("range_u")])
    lines.append(_md_table(["Ticker", "Ticks", "First $", "Last $", "Range $"], srows) if srows else "No ticks yet.\n")

    lines.append("\n## Hypotheses under test (with the exact statistic used)\n")
    lines.append(_md_table(["#", "Hypothesis", "Statistic", "Current status"], [
        [1, "Price converges to fundamental probability as seconds_to_close → 0",
         "Bucketed |Δmid|/h by hours-to-close (table above); plus price-vs-model gap by decile",
         "Instrumented; needs multi-tick live series"],
        [2, "Sharp moves cluster around scheduled news/revisions",
         "Share of genuine moves within ±15 min of a forecast/injury revision timestamp",
         "Blocked on genuine moves (feed was artifact-dominated until this fix)"],
        [3, "Overnight and weekend hours are illiquid and drift",
         "Mean |Δmid|/h grouped by UTC hour of the baseline tick",
         "Not yet computed — needs >= 24h of ticks"],
        [4, "Longshot contracts (< 0.10) are systematically overpriced",
         "Calibration: realized resolution rate vs entry price bucket, per category",
         "Needs settlements (n = 0 today)"],
        [5, "Favourite-longshot bias is stronger on same-day markets than long-dated futures",
         "Same as (4), split by hours-to-close at entry",
         "Needs settlements"],
    ]))
    lines.append("\nEvery row above is computable from tables already in the DB — no new collection "
                 "pipeline is required to start answering them.\n")
    return "".join(lines)


def _parlay_report(conn, cfg):
    lines = [_header("DAILY PARLAYS — 9-OF-10 LEGS, MEASURED-RHO PRICING", conn)]
    lines.append("Legs are players who cleared their line in 9 of the last 10 games. Price shown = "
                 "JOINT probability from the shared-pace-factor simulation (measured rho); naive "
                 "independence product printed beside it. Withholding is not an option — both numbers always print.\n")
    srows = []
    for p in rows(conn, "SELECT * FROM players ORDER BY team, name"):
        try:
            counts = json.loads(p["last10_over_counts"] or "{}")
        except Exception:
            counts = {}
        for k, v in counts.items():
            if v >= 9:
                srows.append([p["team"], p["name"], k, f"{v}/10", p["season_ppg"], p["season_sd"]])
    lines.append(_md_table(["Team", "Player", "Line (over)", "Hit last 10", "Season ppg", "SD"], srows) if srows else "No 9-of-10 legs in current data.\n")
    # Priced parlay candidates from the hash-chained ledger (appended at
    # simulation time, before tip): measured joint prob beside naive product.
    priced = []
    for e in rows(conn, "SELECT payload FROM ledger WHERE kind='parlay_candidate' ORDER BY seq DESC LIMIT 100"):
        try:
            pl = json.loads(e["payload"])
        except Exception:
            continue
        legs_txt = ", ".join(f"{l.get('player')} o{l.get('line')}" for l in (pl.get("legs") or []))
        priced.append([pl.get("game_id"), legs_txt[:140], pl.get("measured_prob"), pl.get("naive_prob"),
                       (round(pl["measured_prob"] / pl["naive_prob"], 3)
                        if pl.get("measured_prob") is not None and pl.get("naive_prob") else "—"),
                       (pl.get("rho_note") or "")[:80]])
    lines.append("\n## Priced 9-of-10 parlay candidates (ledger `parlay_candidate` entries)\n")
    lines.append(_md_table(["Game", "Legs", "Measured joint P (rho-priced)", "Naive product P", "Measured/naive", "Pricing note"],
                           priced[:50]) if priced else
                 "No priced parlay candidates in ledger yet (a candidate is appended whenever a game has 9-of-10 legs; the price comes from the same simulation run).\n")
    return "".join(lines)
