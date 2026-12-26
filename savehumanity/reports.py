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
from .db import (OPEN_TRADE_STATUSES, outcome_from_pnl, open_status_sql, real_performance_sql,
                 resolution_kind, resolved_sql, rows, synthetic_sql)
from .ids import sha256_hex, unique_filename


def resolved_predicate(alias: str = "") -> str:
    """SQL predicate for performance-resolved trades (settled OR exit-closed)."""
    return resolved_sql(alias)


def performance_predicate(alias: str = "") -> str:
    """Resolved AND non-synthetic: the only rows allowed to feed P&L/ROI."""
    return real_performance_sql(alias)

#: How many content-addressed snapshots to keep on disk per report. Older
#: snapshots are audit evidence, so this is a generous ceiling rather than 1;
#: git history retains everything regardless (see reports/LIMITATIONS notes).
SNAPSHOT_RETENTION = 12


_LEGACY_EXIT = re.compile(r"adverse=\$(-?\d+\.\d+) gain=\$(-?\d+\.\d+)")


def pretty_exit_reason(reason: str | None) -> str:
    """Render a stored exit reason without the old double-signed wording.

    Exits written before session cef4217e store "adverse=$a gain=$b" where
    b == -a, so a winning exit reads "adverse=$-0.11". The stored text is audit
    evidence and is NOT rewritten; it is normalised for display only: the pair
    collapses to one signed move with a direction word.
    """
    if not reason:
        return ""
    def _sub(m):
        gain = float(m.group(2))
        move = ("+" if gain > 0 else "-" if gain < 0 else "") + f"${abs(gain):.2f}"
        direction = "favourable" if gain > 0 else ("adverse" if gain < 0 else "unchanged")
        return f"move={move} {direction}"
    return _LEGACY_EXIT.sub(_sub, reason)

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
    flag = "\n> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.\n" if synth else ""
    return f"# {title}\n\n_Generated {stamp} UTC. Source labels in DB: {srcs}._\n{flag}\n"


def _trade_stats(conn):
    """Realized performance over EVERY resolved trade.

    Resolved = expiry settlement from a verified final (``status='settled'``)
    OR a pre-registered exit rule firing (``status='closed'``). Both realize
    PnL; only the first has an expiry payout. Counting only settlements hid
    every exited position from PnL/ROI/win-rate (see db.RESOLVED_PNL_PREDICATE).
    """
    resolved = rows(conn, f"SELECT * FROM trades WHERE {performance_predicate()} ORDER BY id")
    synthetic_excluded = conn.execute(
        f"SELECT COUNT(*) FROM trades WHERE {resolved_predicate()} AND {synthetic_sql()}"
    ).fetchone()[0]
    cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in resolved)
    pnl = sum(t["pnl_usd"] or 0 for t in resolved)
    wins = sum(1 for t in resolved if t["outcome"] == "win")
    losses = sum(1 for t in resolved if t["outcome"] == "loss")
    pushes = sum(1 for t in resolved if t["outcome"] == "push")
    by_kind: dict[str, dict] = {}
    for t in resolved:
        k = resolution_kind(t["status"])
        agg = by_kind.setdefault(k, {"n": 0, "pnl": 0.0, "cost": 0.0, "wins": 0})
        agg["n"] += 1
        agg["pnl"] += t["pnl_usd"] or 0.0
        agg["cost"] += (t["contracts"] or 0) * (t["price_usd"] or 0)
        agg["wins"] += 1 if t["outcome"] == "win" else 0
    return {"settled": len(resolved), "cost": cost, "pnl": pnl,
            "roi_pct": (pnl / cost * 100 if cost else 0.0),
            "win_rate": (wins / len(resolved) if resolved else 0.0),
            "wins": wins, "losses": losses, "pushes": pushes,
            "expiry": by_kind.get("expiry (verified final)", {"n": 0, "pnl": 0.0, "cost": 0.0, "wins": 0}),
            "exit": by_kind.get("exit rule", {"n": 0, "pnl": 0.0, "cost": 0.0, "wins": 0}),
            "by_kind": by_kind,
            "synthetic_excluded": synthetic_excluded,
            "open": conn.execute("SELECT COUNT(*) FROM trades WHERE " + open_status_sql(),
                                 OPEN_TRADE_STATUSES).fetchone()[0]}


def _category_ranking(conn):
    agg = {}
    for t in rows(conn, f"SELECT * FROM trades WHERE {performance_predicate()}"):
        a = agg.setdefault(t["category"] or "Other", {"n": 0, "wins": 0, "pnl": 0.0, "cost": 0.0})
        a["n"] += 1
        a["wins"] += 1 if t["outcome"] == "win" else 0
        a["pnl"] += t["pnl_usd"] or 0
        a["cost"] += (t["contracts"] or 0) * (t["price_usd"] or 0)
    out = [{"category": k, **v, "roi_pct": (v["pnl"] / v["cost"] * 100 if v["cost"] else 0.0),
            "win_rate": (v["wins"] / v["n"] if v["n"] else 0.0),
            "reliable": "yes" if v["n"] >= 5 else "NO — small n, do not trust"}
           for k, v in agg.items()]
    return sorted(out, key=lambda x: -x["roi_pct"])


def _strategy_ranking(conn):
    """Ranking by trade type = strategy_id x league (the 'event type' cut).

    Small-n is always labelled; a 1-trade bucket with a big ROI is noise and
    the report says so rather than promoting it.
    """
    agg: dict[tuple, dict] = {}
    for t in rows(conn, f"SELECT * FROM trades WHERE {performance_predicate()}"):
        key = ((t["strategy_id"] or "unknown"), (t["league"] or t["category"] or "Other"))
        a = agg.setdefault(key, {"strategy": key[0], "event_type": key[1], "n": 0,
                                 "wins": 0, "pnl": 0.0, "cost": 0.0})
        a["n"] += 1
        a["wins"] += 1 if t["outcome"] == "win" else 0
        a["pnl"] += t["pnl_usd"] or 0.0
        a["cost"] += (t["contracts"] or 0) * (t["price_usd"] or 0)
    out = []
    for a in agg.values():
        out.append({**a, "win_rate": round(a["wins"] / a["n"], 3) if a["n"] else 0.0,
                    "roi_pct": round(a["pnl"] / a["cost"] * 100, 2) if a["cost"] else 0.0,
                    "reliable": "yes" if a["n"] >= 5 else "NO — small n, do not trust"})
    return sorted(out, key=lambda x: (-x["roi_pct"], -x["n"]))


def _signal_decision_ranking(conn):
    """Which strategy converts signals into gated bets, and at what mean EV."""
    out = []
    for r in rows(conn, "SELECT strategy_id, COUNT(*) n, SUM(decision='BET') bets, "
                        "AVG(ev_per_contract) mean_ev, AVG(price_usd) mean_price, "
                        "AVG(units) mean_units, SUM(model_prob) sum_p FROM signals "
                        "GROUP BY strategy_id ORDER BY (SUM(decision='BET')*1.0/COUNT(*)) DESC"):
        out.append({"strategy": r["strategy_id"], "signals": r["n"], "bets": int(r["bets"] or 0),
                    "bet_rate": round((r["bets"] or 0) / r["n"], 3) if r["n"] else 0.0,
                    "mean_ev": round(r["mean_ev"], 4) if r["mean_ev"] is not None else None,
                    "mean_price": round(r["mean_price"], 3) if r["mean_price"] is not None else None,
                    "mean_units": round(r["mean_units"], 3) if r["mean_units"] is not None else None})
    return out


def _pnl_correlations(conn):
    """Pearson correlation of per-trade PnL between event categories."""
    by_cat: dict[str, list[float]] = {}
    for t in rows(conn, f"SELECT category, pnl_usd FROM trades WHERE {performance_predicate()} ORDER BY id"):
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
        ["Resolved trades (expiry + exit)", stats["settled"]],
        ["  · resolved at expiry (verified final)", stats["expiry"]["n"]],
        ["  · resolved by pre-registered exit rule", stats["exit"]["n"]],
        ["Open trades", stats["open"]],
        ["Wins / losses / pushes", f"{stats['wins']} / {stats['losses']} / {stats['pushes']}"],
        ["Synthetic rows excluded from performance", stats["synthetic_excluded"]],
        ["Cost basis resolved ($)", round(stats["cost"], 2)],
        ["Realized PnL ($)", round(stats["pnl"], 2)],
        ["ROI on resolved cost (%)", round(stats["roi_pct"], 2)],
        ["Win rate (pushes excluded)", round(stats["win_rate"], 3)],
        ["Bankroll baseline ($)", cfg.bankroll_usd],
        ["1 unit ($)", cfg.unit_usd],
    ]))
    lines.append("\n_Resolved = realized PnL on the row: an expiry settlement from a VERIFIED official "
                 "final, or a pre-registered exit rule that fired. Open positions have no realized "
                 "PnL and are excluded from every performance number above._\n")
    lines.append("\n## Every trade placed — entry/exit reasoning\n")
    if trades:
        trows = [[t["id"], t["ticker"], t["side"], t["contracts"], t["price_usd"], t["units"],
                  t["strategy_id"], t["status"], t["outcome"] or "—", t["pnl_usd"] if t["pnl_usd"] is not None else "—",
                  _fmt_ts(t.get("settled_at")),
                  (t["entry_reason"] or "")[:140],
                  (pretty_exit_reason(t["exit_reason"]) or "—")[:140]] for t in trades]
        lines.append(_md_table(["#", "Ticker", "Side", "Contracts", "Price $", "Units", "Strategy",
                                "Status", "Outcome", "PnL $", "Settled (UTC stamp)", "Entry reasoning", "Exit reasoning"], trows))
    else:
        lines.append("No trades placed yet. In seed mode the PROVENANCE hard gate fails by design "
                     "(synthetic data), so every signal below is a logged projection/rejection — "
                     "that is correct behavior, not a malfunction.\n")
    # Exit ladder vs hold-to-expiry: the exit rules are a DECISION and must be
    # scored like any other. Resolved only against verified official finals.
    from .counterfactual import exit_vs_hold
    cf = exit_vs_hold(conn, log_ledger=False)
    lines.append("\n## Exit ladder vs hold-to-expiry (counterfactual on identical positions)\n")
    lines.append("Every exit-closed position is re-priced as if it had been held to the **verified "
                 "official final** using the same settlement rule as the live settler. A position "
                 "without a verified final is reported as *pending*, never back-filled from a "
                 "market price.\n")
    s_ = cf["summary"]
    lines.append(_md_table(["Metric", "Value"], [
        ["Exit-closed positions", s_["exit_trades"]],
        ["Measured from verified official final", s_["measured_from_verified_final"]],
        ["Measured from exchange resolution", s_["measured_from_exchange_resolution"]],
        ["Pending (no verified final or resolution yet)", s_["pending_verified_final"]],
        ["Unresolvable (no linked game)", s_["unresolvable"]],
        ["Realized PnL on those positions ($)", s_["realized_pnl_total"]],
        ["Hold-to-resolution PnL ($)",
         s_["hold_pnl_total"] if (s_["measured_from_verified_final"] +
                                  s_["measured_from_exchange_resolution"]) else
         "not measurable yet (0 measured; the hold side is unmeasured, not $0.00)"],
        ["Delta (exit − hold) ($)",
         s_["delta_total"] if (s_["measured_from_verified_final"] +
                               s_["measured_from_exchange_resolution"]) else "—"],
        ["Verdict threshold", f"n >= {s_['min_n_for_verdict']} measured"],
    ]))
    if cf["by_rule"]:
        lines.append(_md_table(["Exit rule", "n", "from final", "from resolution", "Realized $",
                                "Hold $", "Delta $", "Verdict"],
                               [[b["rule"], b["n"], b["from_verified_final"],
                                 b["from_exchange_resolution"], b["realized_pnl"], b["hold_pnl"],
                                 b["delta"], b["verdict"]] for b in cf["by_rule"].values()]))
    else:
        lines.append("_No exit-closed position has a verified final yet, so the ladder is not yet "
                     "scored. The harness runs every cycle and resolves automatically when the "
                     "official finals feed covers each game._\n")
    if cf["unresolved"]:
        lines.append(_md_table(["Trade", "Ticker", "Status", "Why"],
                               [[u["trade_id"], u["ticker"], u["status"], u["why"]]
                                for u in cf["unresolved"][:20]]))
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
                 "(HARD_STOP <=50% of entry; STOP_LOSS adverse >= $0.10; THESIS_INVALIDATED model EV<0 at current "
                 "price; TAKE_PROFIT gain >= $0.30 or price >= $0.90). First match wins; every exit carries "
                 "reasoning and a hash-chained ledger entry. Positions on final+verified games are resolved by "
                 "settlement at expiry value, never by the exiter.\n")
    closed = rows(conn, "SELECT * FROM trades WHERE status='closed' ORDER BY id DESC LIMIT 100")
    lines.append(_md_table(["Trade", "Ticker", "Side", "Contracts", "Entry $", "Units", "Realized PnL $", "Exit reasoning"],
                           [[t["id"], t["ticker"], t["side"], t["contracts"], t["price_usd"], t["units"],
                             t["pnl_usd"], (pretty_exit_reason(t["exit_reason"]) or "")[:160]]
                            for t in closed])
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

    # --- within-game dynamics + injury TIMING (ingame.py) ------------------
    # The trajectory above assumes the injury impact is uniform across quarters,
    # which hides the real question: the same injury is worth less if it happens
    # late. This section prices that, plus how often a halftime lead survives.
    from .ingame import analyse_game
    timing_rows, flow_path_rows, comeback_rows = [], [], []
    seen_games, uninjured_skipped = set(), 0
    for srow in sims:
        if srow["game_id"] in seen_games:
            continue            # the 50 latest sims repeat games; keep the newest only
        seen_games.add(srow["game_id"])
        if len(seen_games) > 10:
            break
        try:
            notes = json.loads(srow.get("notes") or "{}")
        except Exception:
            notes = {}
        fl = notes.get("injury_flow") or {}
        if not fl:
            continue
        h0 = fl.get("home_expected_points_healthy")
        a0 = fl.get("away_expected_points_healthy")
        hi = fl.get("home_expected_points_injured")
        ai = fl.get("away_expected_points_injured")
        if h0 is None or a0 is None:
            continue
        if abs(float(hi or 0) - float(h0 or 0)) < 0.05 and abs(float(ai or 0) - float(a0 or 0)) < 0.05:
            uninjured_skipped += 1   # no injury in the report -> timing question is moot
            continue
        sd = float(srow.get("margin_sd") or 12.0) or 12.0
        res = analyse_game(home_exp_healthy=h0, away_exp_healthy=a0,
                           home_exp_injured=hi, away_exp_injured=ai, sd_full=sd,
                           n_games=2000)
        for sc in res["injury_timing"]["scenarios"]:
            timing_rows.append([srow["game_id"], sc["onset"], sc["final_expected_margin"],
                                sc["home_win_prob"]])
        for pt in res["healthy_path"]:
            flow_path_rows.append([srow["game_id"], pt["checkpoint"], pt["expected_margin"],
                                   pt["home_win_prob"]])
        cb = res["comeback_risk"]
        comeback_rows.append([srow["game_id"], cb["halftime_lead_lost_share"],
                              cb["mean_abs_half_to_final_swing"],
                              cb["max_abs_half_to_final_swing"]])
    if timing_rows:
        lines.append("\n### Injury timing: the same injury, three onset times\n")
        lines.append("The injury's expected-points effect applies only from onset onward, so an "
                     "injury at the half removes just the post-half part of the swing. Spread "
                     "across onsets is the dimension the uniform-trajectory assumption hides.\n")
        lines.append(_md_table(["Game", "Onset", "Final expected margin", "P(home win)"], timing_rows))
        lines.append("\n### Win probability along the clock (healthy expectation)\n")
        lines.append(_md_table(["Game", "Checkpoint", "Expected margin", "P(home win)"],
                               flow_path_rows[:25]))
        lines.append("\n### Game-flow risk (seeded Monte Carlo, model statement)\n")
        lines.append(_md_table(["Game", "Share of halftime leads lost", "Mean |half→final| swing",
                                "Max |half→final| swing"], comeback_rows))
        if not timing_rows:
            lines.append("\nNo latest simulation carries an injury that changes expected points "
                         f"({uninjured_skipped} game(s) had an empty or non-binding injury report), "
                         "so the timing question has nothing to price this cycle.\n")
        lines.append("\nReading: the same lead is worth much more late than early, and roughly a "
                     "quarter of simulated halftime leads are lost — which is exactly why a live "
                     "exit rule has to clear that hurdle before it is credited with skill. These "
                     "are model outputs on assumed quarter noise, not measurements.\n")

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
    lines = [_header("RANKINGS — BEST TRADES, TRADE TYPES & EVENT TYPES", conn)]
    stats = _trade_stats(conn)
    lines.append("Rankings are computed over **resolved** trades only (expiry settlement from a verified "
                 "final, or a pre-registered exit rule). Every bucket carries an explicit small-n label: "
                 "a bucket with n<5 is noise and must not be promoted into a strategy.\n")
    lines.append(_md_table(["Resolution", "Trades", "Wins", "PnL $", "ROI %"], [
        [k, v["n"], v["wins"], round(v["pnl"], 2),
         round(v["pnl"] / v["cost"] * 100, 1) if v["cost"] else "—"]
        for k, v in sorted(stats["by_kind"].items())] or [["none", 0, 0, 0.0, "—"]]))
    resolved = rows(conn, f"SELECT * FROM trades WHERE {performance_predicate()} ORDER BY pnl_usd DESC")
    lines.append("\n## Best performing trades (by realized PnL)\n")
    lines.append(_md_table(["#", "Ticker", "Category", "Contracts", "Entry $", "Resolution", "Outcome", "PnL $", "ROI %"],
                           [[t["id"], t["ticker"], t["category"], t["contracts"], t["price_usd"],
                             resolution_kind(t["status"]), t["outcome"] or outcome_from_pnl(t["pnl_usd"]),
                             t["pnl_usd"],
                             round((t["pnl_usd"] / max((t["contracts"] or 1) * (t["price_usd"] or 1), 1e-9)) * 100, 1)]
                            for t in resolved]))
    lines.append("\n## Worst performing trades (what to stop doing)\n")
    lines.append(_md_table(["#", "Ticker", "Strategy", "Exit rule / settlement", "Outcome", "PnL $"],
                           [[t["id"], t["ticker"], t["strategy_id"],
                             (pretty_exit_reason(t["exit_reason"]) or "")[:90],
                             t["outcome"] or "—", t["pnl_usd"]]
                            for t in sorted(resolved, key=lambda x: (x["pnl_usd"] or 0))[:10]]))
    lines.append("\n## Best performing trade types (strategy x league) — small-n flagged\n")
    lines.append(_md_table(["Strategy", "Event type", "Trades", "Wins", "Win rate", "PnL $", "ROI %", "Reliable (n>=5)?"],
                           [[s["strategy"], s["event_type"], s["n"], s["wins"], s["win_rate"],
                             round(s["pnl"], 2), s["roi_pct"], s["reliable"]]
                            for s in _strategy_ranking(conn)]))
    lines.append("\n## Best performing event types (category) — small-n flagged\n")
    lines.append(_md_table(["Event type", "Trades", "Wins", "Win rate", "PnL $", "ROI %", "Reliable (n>=5)?"],
                           [[c["category"], c["n"], c["wins"], round(c["win_rate"], 3), round(c["pnl"], 2),
                             round(c["roi_pct"], 1), c["reliable"]] for c in _category_ranking(conn)]))
    lines.append("\n## Signal → bet conversion by strategy (research throughput)\n")
    lines.append(_md_table(["Strategy", "Signals", "Bets", "Bet rate", "Mean EV $/ctr", "Mean price $", "Mean units"],
                           [[s["strategy"], s["signals"], s["bets"], s["bet_rate"], s["mean_ev"],
                             s["mean_price"], s["mean_units"]] for s in _signal_decision_ranking(conn)]))
    lines.append("\n## Signal quality ranking (by EV at decision time)\n")
    sigs = rows(conn, "SELECT * FROM signals ORDER BY ev_per_contract DESC LIMIT 25")
    lines.append(_md_table(["Signal", "Ticker", "Strategy", "Model p", "Price $", "EV $/ctr", "Units", "Decision"],
                           [[s["id"], s["ticker"], s["strategy_id"], round(s["model_prob"], 3) if s["model_prob"] else "—",
                             s["price_usd"], round(s["ev_per_contract"], 3) if s["ev_per_contract"] is not None else "—",
                             s["units"], s["decision"]] for s in sigs]))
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
    n_res = conn.execute(f"SELECT COUNT(*) FROM trades WHERE {resolved_predicate()}").fetchone()[0]
    n_open = conn.execute("SELECT COUNT(*) FROM trades WHERE " + open_status_sql(),
                          OPEN_TRADE_STATUSES).fetchone()[0]
    stats = _trade_stats(conn)
    lines.append(f"- Signals logged: {n_sig}. Resolved trades: {n_res} "
                 f"({stats['expiry']['n']} expiry, {stats['exit']['n']} exit). Open positions: {n_open}. "
                 "Until resolved n >= 30, threshold tuning is prohibited "
                 "(overfitting guard in strategies.suggest_strategy_changes).\n")
    if n_res:
        lines.append(f"- Realized PnL is ${stats['pnl']:.2f} on ${stats['cost']:.2f} cost basis "
                     f"(ROI {stats['roi_pct']:.1f}%, win rate {stats['win_rate']:.0%}). "
                     "**Question:** which single change (gate set, price floor, sizing tier) moves this "
                     "ROI the most on the *next* 30 resolved trades? Test with a pre-registered v2 "
                     "strategy id, never by editing frozen thresholds.\n")
    # Which gate is the binding constraint, and how close are the rejections?
    rej = rows(conn, "SELECT v.gate_name, COUNT(*) c FROM validation_gates v "
                     "JOIN signals s ON s.id=v.signal_id WHERE s.decision='REJECT' AND v.passed=0 "
                     "GROUP BY v.gate_name ORDER BY c DESC")
    if rej:
        top = rej[0]
        lines.append(f"- Binding constraint is gate `{top['gate_name']}` ({top['c']} rejections). "
                     f"**Question:** is that gate failing on *data quality* (fixable in ingestion) or on "
                     f"*absent edge* (not fixable by loosening)? Run deep_analysis.gate_profile(): "
                     f"failures that repeat with the same value string are pipeline gaps, failures spread "
                     f"across values are genuine edge gaps.\n")
    near = conn.execute(
        "SELECT COUNT(*) FROM (SELECT signal_id, SUM(passed) p FROM validation_gates "
        "GROUP BY signal_id HAVING p>=7)").fetchone()[0]
    if near:
        lines.append(f"- {near} signal(s) passed >=7/10 gates yet were rejected. "
                     "**Question:** would relaxing ONE gate (never PROVENANCE or RISK_LIMITS) have been "
                     "profitable, or did the failing gate correctly save capital? Track these near-misses "
                     "to resolution before touching any threshold.\n")
    # Time-vs-price evidence: is there anything to trade, or is it a null?
    try:
        from .time_edge import drift_after_signal
        dr = drift_after_signal(conn, max_tickers=500)
        if dr["tickers"] >= 10 and dr["share_moved_toward_model"] is not None:
            lines.append(f"- Price follows the model after the signal in only "
                         f"{dr['share_moved_toward_model']:.0%} of {dr['tickers']} signaled tickers "
                         f"(mean {dr['mean_move_toward_model_usd']:+.4f}/contract). **Question:** is the "
                         "model informative but already priced (no drift), or is the sample too thin/"
                         "stale to tell? Re-run once the two-sided tick history spans multiple "
                         "seconds-to-close buckets — a drift strategy must not be pre-registered on a "
                         "null.\n")
    except Exception:  # noqa: BLE001
        pass
    # Weather: forecasts are captured, actuals decide whether surprises matter.
    try:
        n_actuals = conn.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
        n_revs = conn.execute("SELECT COUNT(*) FROM weather_revisions").fetchone()[0]
        if n_revs and not n_actuals:
            lines.append(f"- {n_revs} weather forecast revision(s) are stored but 0 actual "
                         "observations, so \"unexpected weather\" cannot be measured yet. "
                         "**Question:** does a larger |actual − forecast| surprise produce a larger "
                         "contract move? Needs a live cycle (weather.ingest_nws_actuals) before any "
                         "SH-STRAT-004 drift variant is pre-registered.\n")
    except Exception:  # noqa: BLE001
        pass
    # Exit-ladder attribution: which rule is doing the work?
    ladder = rows(conn, "SELECT substr(exit_reason,1,instr(exit_reason||':',':')-1) rule, "
                        "COUNT(*) n, ROUND(SUM(pnl_usd),2) pnl FROM trades "
                        "WHERE status='closed' GROUP BY rule ORDER BY pnl DESC")
    if ladder:
        lines.append("- Exit-rule attribution so far: "
                     + "; ".join(f"`{r['rule']}` n={r['n']} PnL ${r['pnl']}" for r in ladder)
                     + ". **Question:** does the exit ladder beat simply holding to expiry? "
                     "Requires the same positions replayed to settlement on verified finals "
                     "(counterfactual harness, no new data needed).\n")
    # Price-level sanity: sub-5c asks carry huge notional for tiny cost.
    cheap = conn.execute("SELECT COUNT(*) FROM trades WHERE price_usd < 0.05").fetchone()[0]
    if cheap:
        lines.append(f"- {cheap} position(s) were entered below $0.05. At those prices a 1-cent move is "
                     "a >20% PnL swing and quotes are usually stale/thin. **Question:** should a minimum "
                     "executable-price floor (e.g. >=$0.05) be part of the frozen RISK_LIMITS gate "
                     "profile in the next pre-registration?\n")
    return "".join(lines)


def _suggestions_report(conn, cfg):
    lines = [_header("SUGGESTIONS & CHANGE LOG", conn)]
    lines.append("Implemented improvements are pre-registered per strategy; rejected ideas stay here with their experiment result so they are not re-tried blindly.\n")
    rows_s = rows(conn, "SELECT * FROM suggestions ORDER BY id")
    # Cycles before the dedupe fix could log the same rule-based suggestion many
    # times. Aggregate by title here (the individual rows stay in the DB as
    # audit history) so the reviewable list is readable.
    agg: dict[str, dict] = {}
    for s in rows_s:
        a = agg.setdefault(s["title"], {"first_id": s["id"], "n": 0, "rationale": s["rationale"],
                                        "status": s["status"], "result": None})
        a["n"] += 1
        a["rationale"] = s["rationale"] or a["rationale"]
        a["status"] = s["status"] or a["status"]
        a["result"] = s["experiment_result"] or a["result"]
    lines.append(_md_table(["First ID", "Suggestion", "Rationale (latest measurement)", "Logged", "Status", "Experiment result"],
                           [[a["first_id"], title, a["rationale"], f"{a['n']}x", a["status"],
                             a["result"] or "—"] for title, a in agg.items()]) if agg
                 else "No suggestions yet.\n")
    lines.append("\n_Suggestions are generated from measured conditions (each rationale quotes the "
                 "number that triggered it) and de-duplicated by title since session cef4217e. A "
                 "suggestion is never auto-applied: changing a threshold or gate requires a NEW frozen "
                 "strategy id._\n")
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
    ]:
        lines.append(f"- {item}\n")
    return "".join(lines)


def _weather_report(conn, cfg):
    from .weather import forecast_error_study, revision_event_study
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
    # --- actuals / unexpected weather ---------------------------------------
    actual_tickers = [r["ticker"] for r in rows(
        conn, "SELECT DISTINCT ticker FROM weather_actuals")]
    lines.append("\n## Actual observations → the \"unexpected weather\" leg\n")
    if not actual_tickers:
        lines.append("No actual observations recorded yet (`weather_actuals` is empty), so the "
                     "surprise → price leg of this study cannot be measured. The ingestion adapter "
                     "`weather.ingest_nws_actuals(conn, ticker, station_id)` is wired for live "
                     "Actions runs (api.weather.gov observations, no key); offline runs record "
                     "nothing rather than fabricating an actual.\n")
    for t in actual_tickers:
        st = forecast_error_study(conn, t)
        lines.append(f"\n### {t}\n")
        lines.append(f"- Actuals: {st['actuals']}; forecast references matched: {len(st['events'])}\n"
                     f"- Mean surprise (actual − forecast): {st['mean_surprise']}; max |surprise|: "
                     f"{st['max_surprise']}\n- Correlation(|surprise|, |Δprice|): "
                     f"{st['corr_surprise_vs_abs_dprice']}\n")
        if st["events"]:
            lines.append(_md_table(["Actual ts", "Forecast", "Actual", "Surprise", "Δprice (1h)",
                                    "Source"],
                                   [[e["ts"], e["forecast"], e["actual"], e["surprise"],
                                     "—" if e["d_price"] is None else e["d_price"], e["source"]]
                                    for e in st["events"]]))
        lines.append("- Interpretation: a positive surprise/|Δprice| correlation with a non-zero "
                     "mean surprise means weather surprises are being incorporated into the contract; "
                     "a null means the market had already priced the observation (or the book was "
                     "empty through the window, in which case Δprice is unavailable, not zero).\n")
    lines.append("\n## Method\nEvent study: Δprice over [revision, +15min] minus pre-revision drift; "
                 "regression beta across revisions. Unexpected weather = |actual - forecast| in the tail "
                 "of the historical station distribution; those revisions produce the largest jumps and "
                 "the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.\n")
    return "".join(lines)


def _price_time_report(conn, cfg):
    from .price_tracker import time_price_summary
    lines = [_header("PRICE × TIME RESEARCH (futures/forex/contracts/perps-style series)", conn)]
    # Quote quality first: a "move" from an empty book (bid=ask=0, mid=0.00) to
    # a real quote is quote initialisation, not news. Those rows stay in the DB
    # as audit evidence but are excluded from the watchlist below.
    qq = {r["quote_quality"] or "ok": r["n"] for r in rows(
        conn, "SELECT COALESCE(quote_quality,'ok') quote_quality, COUNT(*) n FROM price_moves GROUP BY 1")}
    artifact = (qq.get("stale_reference_no_quote", 0) + qq.get("empty_book_artifact", 0))
    total_moves = sum(qq.values())
    lines.append("## Quote quality of the sharp-move feed\n")
    lines.append(_md_table(["Quote quality", "Rows", "Meaning"], [
        ["ok", qq.get("ok", 0), "genuine move against a two-sided reference quote"],
        ["stale_reference_no_quote", qq.get("stale_reference_no_quote", 0),
         "pre-2026-12-26 artifact: reference was an empty book stored as mid 0.00 (0 → price)"],
        ["empty_book_artifact", qq.get("empty_book_artifact", 0),
         "pre-2026-12-26 artifact: target tick was an empty book stored as mid 0.50 (bid 0 / ask 1.00)"],
        ["total stored", total_moves, "all rows retained — nothing is deleted"],
    ]))
    lines.append(f"\n_Headline: **{qq.get('ok', 0)} verified ≥$0.10 moves** of {total_moves} stored "
                 f"alerts ({artifact} were quote-initialisation artifacts, i.e. "
                 f"{(artifact / total_moves * 100 if total_moves else 0):.0f}%). Fixed in "
                 f"`price_tracker.detect_moves` (two-sided reference required, ≥60s baseline)._\n")
    moves = rows(conn, "SELECT * FROM price_moves WHERE COALESCE(quote_quality,'ok')='ok' "
                       "ORDER BY ts DESC LIMIT 100")
    lines.append("\n## Sharp moves >= $0.10 (news-linked when lookup succeeds)\n")
    lines.append(_md_table(["ID", "Ticker", "From $", "To $", "Move $", "News status", "News links"],
                           [[m["id"], m["ticker"], m["from_price"], m["to_price"], m["move_usd"], m["news_status"],
                             (m["news_urls"] or "—")[:160]] for m in moves]) if moves else
                 "No verified >=$0.10 moves recorded yet (quote-initialisation artifacts excluded).\n")
    lines.append("\n## Per-contract time-price summaries\n")
    tickers = [r["ticker"] for r in rows(
        conn, "SELECT ticker, COUNT(*) n FROM price_ticks WHERE yes_mid IS NOT NULL AND yes_mid > 0 "
              "AND yes_mid < 1 GROUP BY ticker ORDER BY n DESC LIMIT 50")]
    srows = []
    for t in tickers:
        s = time_price_summary(conn, t)
        srows.append([t, s.get("ticks"), s.get("first_usd"), s.get("last_usd"), s.get("range_u")])
    lines.append(_md_table(["Ticker", "Ticks", "First $", "Last $", "Range $"], srows) if srows else
                 "No two-sided quotes recorded yet.\n")
    # ------------------------------------------------------------------
    # Time-vs-price edge studies (time_edge.py): the hypothesis under test is
    # that the simulation supports a position, i.e. that price moves toward the
    # model over time. Both studies are descriptive until n>=30 resolved.
    # ------------------------------------------------------------------
    from .time_edge import drift_after_signal, gap_by_time_bucket
    gap = gap_by_time_bucket(conn)
    drift = drift_after_signal(conn)
    lines.append("\n## Does price converge to the model as the clock runs down?\n")
    lines.append(f"Tickers with a stored signal: {gap['tickers_with_signals']} · used: "
                 f"{gap['tickers_used']} · quoted ticks: {gap['ticks']}. Gap = |market mid − "
                 f"model p| on the YES side, using the earliest signal per ticker as the "
                 f"anchor.\n")
    lines.append(_md_table(["Seconds to close", "Ticks", "Mean abs gap $", "Median abs gap $",
                            "Max abs gap $"],
                           [[b["bucket"], b["ticks"] or 0,
                             "—" if b["mean_abs_gap_usd"] is None else b["mean_abs_gap_usd"],
                             "—" if b["median_abs_gap_usd"] is None else b["median_abs_gap_usd"],
                             "—" if b["max_abs_gap_usd"] is None else b["max_abs_gap_usd"]]
                            for b in gap["buckets"]]))
    lines.append(f"\nCorrelation(seconds_to_close, |gap|) = **{gap['corr_seconds_to_close_vs_gap']}** "
                 f"(within 7 days: {gap['corr_bounded_7d']}). {gap['interpretation']}\n")
    lines.append("\n## Does the market drift toward the model after a signal?\n")
    lines.append(_md_table(["Metric", "Value"], [
        ["Tickers with ≥2 quoted ticks after the signal", drift["tickers"]],
        ["Mean move toward the model ($/contract)", drift["mean_move_toward_model_usd"]],
        ["Share of tickers that moved toward the model", drift["share_moved_toward_model"]],
        ["Median |move| ($/contract)", drift["median_abs_move_usd"]],
        ["Tickers with a non-zero move", drift["nonzero_moves"]],
    ]))
    lines.append(f"\n{drift['interpretation']}\n")
    if drift["detail"]:
        lines.append(_md_table(["Ticker", "Strategy", "Model p", "First $", "Last $", "Move $",
                                "Toward model $", "Ticks after"],
                               [[d["ticker"], d["strategy_id"], d["model_p_yes"], d["price_first"],
                                 d["price_last"], d["move_usd"], d["move_toward_model_usd"],
                                 d["ticks_after_signal"]] for d in drift["detail"][:25]]))
    lines.append("\nHypotheses tracked here: (1) convergence to model/fundamental prob as seconds_to_close→0; "
                 "(2) jump clustering around news/revision timestamps; (3) overnight illiquidity widening. "
                 "All are testable directly on price_ticks without new collection.\n")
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
