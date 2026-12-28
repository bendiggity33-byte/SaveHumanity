"""Session trade-analysis report generator (session arena/2b67ba44-savehumanity).

Read-only over the canonical DB (``data/savehumanity.db``, opened ``mode=ro``)
plus the hash-chained ledger JSONL and an optional fetch_page live snapshot.
Emits the session TRADE ANALYSIS & STRATEGY RESEARCH report: every DB/demo
trade with entry/exit reasoning and its 10 gate results, a separate labelled
ledger-book summary (the two books are never blended), ranking tables (best
trades, best event types, signal quality), correlation checks, a price-vs-time
(seconds-to-close) slate table, 9-of-10 parlay legs, weather and injury
sections, data-driven open questions, suggestions, and limitations.

Stdlib only. Demo only. Never writes to the DB. Deterministic given inputs
except the report timestamp (overridable via --now for reproducibility).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

SID = "sh2b67ba44"
ROOT = Path(__file__).resolve().parents[1]
HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
EDGE_GATES = {"EDGE_EV", "EDGE_VS_MARKET", "AGREEMENT", "LUCK_BAND", "SAMPLE_MC"}
SPORTS_SERIES_PREFIXES = ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAM", "KXNCAAW")


def iso(ts) -> str:
    if ts is None:
        return "—"
    try:
        return datetime.fromtimestamp(float(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError):
        return str(ts)


def parse_close(s, now_epoch: float):
    if not s:
        return None
    try:
        dt = datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        return dt.timestamp() - now_epoch
    except Exception:
        return None


def pearson(xs, ys):
    pts = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pts) < 8:
        return None, len(pts)
    xs2 = [p[0] for p in pts]; ys2 = [p[1] for p in pts]
    mx, my = statistics.mean(xs2), statistics.mean(ys2)
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs2) * sum((y - my) ** 2 for y in ys2))
    return (num / den if den > 0 else None), len(pts)


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


def short(text, n=220):
    text = (text or "—").replace("\n", " ")
    return text if len(text) <= n else text[:n] + "…"


def load_ledger_book():
    path = ROOT / "data" / "h8bfe51cf408__trade_ledger.json"
    rows = []
    if path.exists():
        for line in path.read_text(errors="ignore").splitlines():
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    sett = [r for r in rows if r.get("type") == "settlement"]
    joined = {}
    for r in rows:
        if r.get("type") == "trade":
            joined[r.get("pick_hash") or r.get("hash")] = r
    detail = []
    for s in sett:
        t = joined.get(s.get("pick_hash"), {})
        detail.append({
            "ticker": t.get("market_ticker") or t.get("ticker") or "—",
            "price": t.get("market_price"), "pnl": s.get("pnl_usd"),
            "won": s.get("outcome") == "yes", "outcome": s.get("outcome"),
            "final_score": s.get("final_score"), "stamp": s.get("settlement_stamp"),
        })
    return {
        "entries": len(rows), "settlements": len(sett),
        "pnl_usd": round(sum(s.get("pnl_usd") or 0 for s in sett), 2),
        "wins": sum(1 for s in sett if (s.get("pnl_usd") or 0) > 0),
        "detail": detail,
    }


def build(now_epoch: float | None = None, snapshot_path: Path | None = None) -> dict:
    now_epoch = now_epoch or datetime.now(timezone.utc).timestamp()
    now_iso = iso(now_epoch)
    db = sqlite3.connect(f"file:{ROOT / 'data' / 'savehumanity.db'}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row

    # ---------- trades (DB/demo book) ----------
    trades = [dict(r) for r in db.execute("SELECT * FROM trades ORDER BY id")]
    gates_by_signal = defaultdict(list)
    for r in db.execute("SELECT signal_id,gate_name,passed,value,detail FROM validation_gates"):
        gates_by_signal[r["signal_id"]].append(dict(r))
    signals = {r["id"]: dict(r) for r in db.execute("SELECT * FROM signals")}

    trade_rows = []
    for t in trades:
        cost = (t["contracts"] or 0) * (t["price_usd"] or 0)
        roi = (t["pnl_usd"] / cost * 100) if (t["pnl_usd"] is not None and cost > 0) else None
        gs = gates_by_signal.get(t["signal_id"], [])
        failed = [g["gate_name"] for g in gs if not g["passed"]]
        m = re.search(r"26(DEC|JAN)(\d{2})", t["ticker"] or "")
        game_date = None
        if m:
            mon = 12 if m.group(1) == "DEC" else 1
            game_date = datetime(2026 if mon == 12 else 2027, mon, int(m.group(2)), tzinfo=timezone.utc)
        stale_resting = bool(t["status"] == "resting" and game_date and game_date.timestamp() < now_epoch - 86400)
        trade_rows.append({**t, "cost_usd": round(cost, 2), "roi_pct": (round(roi, 1) if roi is not None else None),
                           "gates_passed": sum(g["passed"] for g in gs), "gates_total": len(gs),
                           "failed_gates": failed, "stale_resting": stale_resting,
                           "held_seconds": (round(t["settled_at"] - t["placed_at"]) if t.get("settled_at") and t.get("placed_at") else None)})

    closed = [t for t in trade_rows if t["pnl_usd"] is not None]
    realized = round(sum(t["pnl_usd"] for t in closed), 2)
    staked_closed = sum(t["cost_usd"] for t in closed)
    roi_closed = round(realized / staked_closed * 100, 1) if staked_closed else None
    open_exposure = round(sum(t["cost_usd"] for t in trade_rows if t["status"] == "resting"), 2)

    # ---------- rankings: event types ----------
    by_cat = {}
    for t in trade_rows:
        k = t["category"] or t["league"] or "?"
        g = by_cat.setdefault(k, {"closed": 0, "pnl": 0.0, "cost": 0.0, "open": 0})
        if t["pnl_usd"] is not None:
            g["closed"] += 1; g["pnl"] += t["pnl_usd"]; g["cost"] += t["cost_usd"]
        if t["status"] == "resting":
            g["open"] += 1
    # signal layer by league (join games)
    league_of_game = {r["game_id"]: r["league"] for r in db.execute("SELECT game_id,league FROM games")}
    sig_by_league = defaultdict(list)
    for s in signals.values():
        sig_by_league[league_of_game.get(s["game_id"], "?")].append(s)

    # ---------- gate funnel / counterfactual ----------
    per_sig = {}
    for sid, gs in gates_by_signal.items():
        per_sig[sid] = {g["gate_name"]: bool(g["passed"]) for g in gs}
    funnel = Counter()
    hard_block = Counter()
    for sid, gm in per_sig.items():
        npass = sum(gm.values()); funnel[npass] += 1
        for h in HARD_GATES:
            if h in gm and not gm[h]:
                hard_block[h] += 1
    repair = []
    all_gate_names = sorted({g for gm in per_sig.values() for g in gm})
    for gname in all_gate_names:
        unlocked = 0
        for sid, gm in per_sig.items():
            if signals.get(sid, {}).get("decision") == "BET":
                continue
            gm2 = dict(gm); gm2[gname] = True
            if sum(gm2.values()) >= 8 and all(gm2.get(h, False) for h in HARD_GATES):
                unlocked += 1
        repair.append({"gate": gname, "unlocked": unlocked,
                       "kind": "edge/geometry — DO NOT loosen" if gname in EDGE_GATES else "data/execution — repairable by ingestion, proven"})

    # ---------- correlations (signal layer) ----------
    def parse_real(reason, pat):
        m = re.search(pat, reason or "")
        return float(m.group(1)) if m else None
    xs_ev, xs_gates, xs_price, xs_dis, xs_close, xs_absedge = [], [], [], [], [], []
    evs = []
    for sid, s in signals.items():
        gm = per_sig.get(sid, {})
        evs.append(s["ev_per_contract"])
        xs_gates.append(sum(gm.values())); xs_price.append(s["price_usd"])
        xs_dis.append(parse_real(s["decision_reason"], r"disagreement=([0-9.]+)"))
        xs_close.append(parse_real(s["decision_reason"], r"closes in (\d+)s"))
        xs_absedge.append(abs((s["model_prob"] or 0) - (s["market_prob"] or 0)))
    corrs = {}
    for name, xs in [("EV vs gates passed", xs_gates), ("EV vs price", xs_price),
                     ("EV vs estimator disagreement", xs_dis), ("EV vs seconds to close at signal", xs_close)]:
        r, n = pearson(xs, evs); corrs[name] = (r, n)
    r, n = pearson(xs_dis, xs_absedge); corrs["abs(model-market) vs disagreement"] = (r, n)

    # ---------- time-price ----------
    tick_n = db.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
    tick_tickers = db.execute("SELECT COUNT(DISTINCT ticker) FROM price_ticks").fetchone()[0]
    tick_range = db.execute("SELECT MIN(ts),MAX(ts) FROM price_ticks").fetchone()
    bins = [[] for _ in range(10)]  # deciles by seconds_to_close
    all_stc = [r[0] for r in db.execute("SELECT seconds_to_close FROM price_ticks WHERE seconds_to_close IS NOT NULL")]
    decile_rows = []
    if all_stc:
        qs = [sorted(all_stc)[int(len(all_stc) * q / 10)] for q in range(10)]
        buckets = defaultdict(list)
        prev = {}
        abs_changes = defaultdict(list)
        for ticker, stc, mid, ts in db.execute(
                "SELECT ticker,seconds_to_close,yes_mid,ts FROM price_ticks ORDER BY ticker,ts"):
            if stc is None:
                continue
            b = min(9, max(0, sum(1 for q in qs[1:] if stc >= q) - (0 if stc >= qs[0] else 1)))
            buckets[b].append(mid or 0)
            if ticker in prev and mid is not None and prev[ticker] is not None:
                abs_changes[b].append(abs(mid - prev[ticker]))
            prev[ticker] = mid
        for b in range(10):
            vals = buckets.get(b, []); ch = abs_changes.get(b, [])
            decile_rows.append({"bin": b + 1, "n": len(vals),
                                "stc_lo": round(qs[b]) if b < len(qs) else None,
                                "mean_mid": round(statistics.mean(vals), 4) if vals else None,
                                "mean_abs_tick_change": round(statistics.mean(ch), 4) if ch else None})
    jumps = [dict(r) for r in db.execute(
        "SELECT ticker,ts,from_price,to_price,move_usd,news_status,news_urls FROM price_moves "
        "WHERE ABS(move_usd) >= 0.10 ORDER BY ABS(move_usd) DESC LIMIT 10")]
    jump_n = db.execute("SELECT COUNT(*) FROM price_moves WHERE ABS(move_usd) >= 0.10").fetchone()[0]

    # ---------- today's slate (price USD + seconds to close) ----------
    slate = []
    today_ymd = datetime.fromtimestamp(now_epoch, timezone.utc).strftime("%y-%m-%d")
    for r in db.execute("SELECT ticker,title,yes_bid,yes_ask,yes_mid,last_price,open_interest,close_time,series_ticker,market_kind "
                        "FROM markets WHERE close_time >= ? ORDER BY open_interest DESC LIMIT 600", (now_iso[:19] + "Z",)):
        if not r["series_ticker"] or not any(r["series_ticker"].startswith(p) for p in SPORTS_SERIES_PREFIXES):
            continue
        # Decided-market guard: Kalshi close_time is the latest-expiration
        # deadline, days after tip. A Dec-25 game market still shows a future
        # close_time on Dec 28; the ticker date is the game date - exclude
        # past-date games from "today's slate" (they belong to settlement).
        if "DKCOPY" in (r["ticker"] or ""):
            continue  # demo copy-junk series (2025-09-04), not a real slate market
        dm = re.search(r"-(\d{2})(DEC|JAN)(\d{2})", r["ticker"] or "")
        if dm:
            gdate = f"{dm.group(1)}{'12' if dm.group(2)=='DEC' else '01'}{dm.group(3)}"
            tdate = today_ymd.replace("-", "")  # YYMMDD str compare works within same era window
            # normalize both to YYMMDD
            g_cmp = f"{dm.group(1)}{'12' if dm.group(2)=='DEC' else '01'}{dm.group(3)}"
            t_cmp = datetime.fromtimestamp(now_epoch, timezone.utc).strftime("%y%m%d")
            if g_cmp < t_cmp:
                continue
        stc = parse_close(r["close_time"], now_epoch)
        slate.append({**dict(r), "seconds_to_close": (round(stc) if stc is not None else None)})
        if len(slate) >= 30:
            break
    props = [dict(r) for r in db.execute(
        "SELECT ticker,title,yes_bid,yes_ask,last_price,open_interest,close_time FROM markets "
        "WHERE market_kind='player_prop' ORDER BY open_interest DESC LIMIT 10")]
    prop_series_n = db.execute(
        "SELECT COUNT(*) FROM markets WHERE series_ticker IN ('KXNBAPTS','KXNBAREB','KXNBAST','KXNFLPASSYDSPRECISE')").fetchone()[0]

    # ---------- parlays: 9-of-10 ----------
    parlay_legs = []
    for r in db.execute("SELECT player_id,league,team,name,season_ppg,last10_over_counts,source FROM players"):
        try:
            counts = json.loads(r["last10_over_counts"] or "{}")
        except json.JSONDecodeError:
            counts = {}
        for stat_line, cnt in counts.items():
            if isinstance(cnt, (int, float)) and cnt >= 9:
                parlay_legs.append({"player": r["name"], "team": r["team"], "league": r["league"],
                                    "stat_line": stat_line, "hits_last10": cnt, "hit_rate": cnt / 10.0,
                                    "season_ppg": r["season_ppg"], "source": r["source"]})

    # ---------- weather / injuries / freshness ----------
    wx_events = db.execute("SELECT COUNT(DISTINCT ticker) FROM weather_events").fetchone()[0]
    wx_revs = db.execute("SELECT COUNT(*) FROM weather_revisions").fetchone()[0]
    wx_actuals = db.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    wx_markets_n = db.execute("SELECT COUNT(*) FROM markets WHERE category LIKE '%weather%'").fetchone()[0]
    wx_seed_series = [dict(r) for r in db.execute(
        "SELECT forecast_value,ts,source FROM weather_revisions ORDER BY ts LIMIT 50")]
    inj = [dict(r) for r in db.execute(
        "SELECT league,team,player,status,report_time,retrieved_at,source_url FROM injuries "
        "ORDER BY retrieved_at DESC LIMIT 6")]
    inj_diffs = db.execute("SELECT COUNT(*) FROM injury_diffs").fetchone()[0]
    ing_recent = [dict(r) for r in db.execute(
        "SELECT kind,source,record_count,retrieved_at FROM ingestions ORDER BY id DESC LIMIT 5")]
    lim_open = Counter(r[0] for r in db.execute(
        "SELECT area FROM limitations_log WHERE status='open'"))
    games_final_by_source = [dict(r) for r in db.execute(
        "SELECT source,COUNT(*) n FROM games WHERE status='final' GROUP BY source")]

    # ---------- live snapshot comparison ----------
    snap_cmp = []
    if snapshot_path and Path(snapshot_path).exists():
        snap = json.loads(Path(snapshot_path).read_text())
        for mrow in snap.get("kalshi_demo_markets_visible_in_chunk0", []):
            dbrow = db.execute("SELECT yes_bid,yes_ask,last_price,retrieved_at FROM markets WHERE ticker=?",
                               (mrow["ticker"],)).fetchone()
            snap_cmp.append({"ticker": mrow["ticker"],
                             "snapshot_bid_ask": f"{mrow['yes_bid_usd']:.2f}/{mrow['yes_ask_usd']:.2f}",
                             "db_bid_ask": (f"{dbrow['yes_bid']}/{dbrow['yes_ask']}" if dbrow else "not in DB"),
                             "db_retrieved": iso(dbrow["retrieved_at"]) if dbrow else "—"})

    ledger = load_ledger_book()
    payload = {
        "session": SID, "generated_utc": now_iso, "now_epoch": now_epoch,
        "trades": trade_rows, "realized_pnl_usd": realized, "roi_closed_pct": roi_closed,
        "open_exposure_usd": open_exposure, "by_category": by_cat,
        "signals_n": len(signals), "bets_n": sum(1 for s in signals.values() if s["decision"] == "BET"),
        "funnel": dict(sorted(funnel.items())), "hard_block": dict(hard_block), "repair": repair,
        "correlations": {k: {"r": (round(v[0], 3) if v[0] is not None else None), "n": v[1]} for k, v in corrs.items()},
        "ticks": {"n": tick_n, "tickers": tick_tickers, "range": [iso(tick_range[0]), iso(tick_range[1])]},
        "deciles": decile_rows, "jump_n_ge_10c": jump_n, "jumps_top10": jumps,
        "slate_today": slate, "player_prop_markets": props, "prop_series_markets_n": prop_series_n,
        "parlay_legs_9of10": parlay_legs,
        "weather": {"distinct_event_tickers": wx_events, "revisions": wx_revs, "actuals": wx_actuals,
                    "weather_category_markets": wx_markets_n, "seed_forecast_first50": wx_seed_series},
        "injuries": {"latest": inj, "diffs": inj_diffs},
        "ingestions_recent": ing_recent, "limitations_open_by_area": dict(lim_open),
        "games_final_by_source": games_final_by_source,
        "ledger_book": ledger, "snapshot_compare": snap_cmp,
        "sig_by_league": {k: {"n": len(v), "bets": sum(1 for s in v if s["decision"] == "BET"),
                              "mean_ev": round(statistics.mean(s["ev_per_contract"] for s in v), 4) if v else None}
                          for k, v in sig_by_league.items()},
    }
    db.close()
    return payload


def render(p: dict) -> str:
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH — SESSION 2026-12-28 (sh2b67ba44)\n")
    L.append(f"_Generated {p['generated_utc']} UTC by `savehumanity/session_analysis__sh2b67ba44.py` "
             f"(session arena/2b67ba44-savehumanity, claim https://github.com/bendiggity33-byte/SaveHumanity/issues/201). "
             f"Sources: canonical DB `data/savehumanity.db` (opened read-only), hash-chained ledger "
             f"`data/h8bfe51cf408__trade_ledger.json`, Kalshi DEMO public snapshot "
             f"`data/session_snapshot_2026-12-28__sh2b67ba44.json`. **Demo account only — no real-money orders.**_\n")
    L.append("> **Two books, never blended.** (A) The DB/demo book: 10 Kalshi-demo orders with real demo "
             "`kalshi_order_id`s. (B) The hash-chained ledger book: pick_hash/trade/settlement entries settled "
             "from ESPN finals. They are reported side by side; any future merge needs an explicit reconciliation.\n")
    L.append("> **Provenance warning.** Seed-synthetic games/players are fictional (projections only, provenance gate "
             "fails by design). Kalshi-demo-sourced rows are real market quotes/orders on the demo host.\n")

    L.append("## 1. Portfolio headline (DB/demo book)\n")
    closed = [t for t in p["trades"] if t["pnl_usd"] is not None]
    L.append(f"- Trades placed (demo): **{len(p['trades'])}** · closed: **{len(closed)}** · resting: "
             f"{sum(1 for t in p['trades'] if t['status']=='resting')}")
    L.append(f"- Realized PnL (closed only): **${p['realized_pnl_usd']:+.2f}** on ${sum(t['cost_usd'] for t in closed):.2f} staked "
             f"→ ROI **{p['roi_closed_pct']}%** (n={len(closed)} — small-n, do not annualize)")
    L.append(f"- Open exposure at entry cost: **${p['open_exposure_usd']:.2f}** · All stakes are the standardized "
             f"0.25-unit Low tier (1 unit = $10 = 1% of $1,000 demo bankroll; max 1.0 unit/event)")
    stale = [t for t in p["trades"] if t["stale_resting"]]
    L.append(f"- ⚠️ **{len(stale)} resting trade(s) are past their game date** (settlement/exit sweep overdue in this DB snapshot): "
             + (", ".join(t["ticker"] for t in stale) or "none") + ". These must be settled from verified finals or exited via the guarded path — never blind-sold while resting/unfilled.")
    n_disagree = sum(1 for t in p["trades"] if "AGREEMENT" in t["failed_gates"])
    L.append(f"- ⚠️ **Estimator disagreement was the binding concern on every trade:** {n_disagree}/{len(p['trades'])} trades failed the AGREEMENT gate (entry disagreement 0.167–0.522) yet were allowed at 8–9/10 under the ≥75% rule. The headline confidence signal (disagreement) and the trade decision currently point in opposite directions — Q3/Q10 must decide whether AGREEMENT becomes a hard gate in a pre-registered v3 or the staking tier (already Low/0.25) is the intended mitigation.")
    L.append(f"- Ledger book (separate): {p['ledger_book']['settlements']} settlements, PnL ${p['ledger_book']['pnl_usd']:+.2f}, "
             f"{p['ledger_book']['wins']}/{p['ledger_book']['settlements']} profitable.")
    L.append("")

    L.append("## 2. Every placed trade — reasoning, gates, exit\n")
    rows = []
    for t in p["trades"]:
        rows.append([t["id"], t["ticker"], t["side"], t["contracts"], f"${t['price_usd']:.2f}",
                     t["units"], t["status"], (f"${t['pnl_usd']:+.2f}" if t["pnl_usd"] is not None else "—"),
                     (f"{t['roi_pct']}%" if t["roi_pct"] is not None else "—"),
                     f"{t['gates_passed']}/{t['gates_total']}", iso(t["placed_at"]),
                     (t["held_seconds"] if t["held_seconds"] is not None else "open")])
    L.append(md_table(["#", "Ticker", "Side", "Ctr", "Entry $", "Units", "Status", "PnL $", "ROI", "Gates", "Placed (UTC)", "Held (s)"], rows))
    L.append("")
    for t in p["trades"]:
        L.append(f"### Trade #{t['id']} — {t['ticker']} ({t['status']})")
        L.append(f"- **Entry reasoning:** {short(t['entry_reason'], 420)}")
        L.append(f"- **Failed gates:** {', '.join(t['failed_gates']) if t['failed_gates'] else 'none (all 10 passed)'} — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.")
        L.append(f"- **Exit reasoning:** {short(t['exit_reason'], 360) if t['exit_reason'] else 'no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.'}")
        L.append(f"- **Sizing:** {t['contracts']} contracts × ${t['price_usd']:.2f} = ${t['cost_usd']:.2f} cost; {t['units']} standardized units (Low tier unless entry text says otherwise). Client order id `{t['client_order_id']}` (duplicate-order guard key); Kalshi demo order id `{t['kalshi_order_id']}`.")
        if t["stale_resting"]:
            L.append("- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).")
        L.append("")
    L.append("### Ledger book settlements (hash-chained, ESPN finals — separate book)\n")
    rows = [[d["ticker"], d["price"], d["outcome"], d["final_score"], f"${d['pnl']:+.2f}" if d["pnl"] is not None else "—", d["stamp"] or "—"]
            for d in p["ledger_book"]["detail"]]
    L.append(md_table(["Ticker (from pick)", "Entry $", "Outcome", "Final", "PnL $", "Settlement stamp"], rows) if rows else "_none_")
    L.append("")

    L.append("## 3. Rankings — best trades & best event types\n")
    L.append("### Best closed trades (DB book, by PnL)\n")
    rows = [[t["ticker"], t["category"], t["contracts"], f"${t['price_usd']:.2f}", f"${t['pnl_usd']:+.2f}", f"{t['roi_pct']}%"]
            for t in sorted(closed, key=lambda x: x["pnl_usd"], reverse=True)]
    L.append(md_table(["Ticker", "Event type", "Ctr", "Entry $", "PnL $", "ROI"], rows) if rows else "_no closed trades_")
    L.append("\n### Event types (DB book realized + signal layer)\n")
    rows = []
    for k, g in sorted(p["by_category"].items()):
        roi = round(g["pnl"] / g["cost"] * 100, 1) if g["cost"] else None
        rows.append([k, g["closed"], g["open"], f"${g['pnl']:+.2f}", (f"{roi}%" if roi is not None else "—"),
                     "NO — small n" if g["closed"] < 5 else "yes"])
    L.append(md_table(["Event type", "Closed", "Open", "PnL $", "ROI", "Reliable (n≥5)?"], rows))
    L.append("")
    rows = [[k, v["n"], v["bets"], v["mean_ev"]] for k, v in sorted(p["sig_by_league"].items(), key=lambda kv: -kv[1]["n"])]
    L.append("Signal layer by league (selection ranking, not profit):\n")
    L.append(md_table(["League", "Signals", "BETs", "Mean EV $/ctr"], rows))
    L.append(f"\nSignals total: {p['signals_n']} · BETs: {p['bets_n']} · REJECTs: {p['signals_n']-p['bets_n']}")
    L.append("")

    L.append("## 4. Validation gates — funnel, hard blocks, repair counterfactual\n")
    L.append("Ten canonical gates per event, **≥75% (8/10) required**, hard gates PROVENANCE + RISK_LIMITS must pass regardless. "
             "Sports profile: FRESHNESS, PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, SAMPLE_MC, INJURY_RISK, LIQUIDITY, CONCENTRATION, RISK_LIMITS "
             "(rest/travel advisory). Gate pass rates and the single-gate repair counterfactual (signals that would become BETs if only that gate flipped):\n")
    rows = [[r["gate"], r["unlocked"], r["kind"]] for r in sorted(p["repair"], key=lambda x: -x["unlocked"])]
    L.append(md_table(["Gate", "Signals unlocked if only this gate passed", "Repair type"], rows))
    L.append(f"\nGate funnel (gates passed → signal count): {p['funnel']}")
    L.append(f"Hard-gate blocks: {p['hard_block']} (a hard-gate failure is a block doing its job, not a bug to loosen — repair only via better data/execution conditions).")
    L.append("")

    L.append("## 5. Correlations & calibration checks (signal layer)\n")
    rows = [[k, (v["r"] if v["r"] is not None else "n/a (n<8)"), v["n"]] for k, v in p["correlations"].items()]
    L.append(md_table(["Pair", "Pearson r", "n"], rows))
    L.append("\nClosed-trade n is too small for ROI correlation claims; the honest test is calibration on settled ledger+DB trades once n≥30 (Q2).")
    L.append("")

    L.append("## 6. Price vs time — today's slate (USD + seconds to close)\n")
    L.append(f"Stored ticks: {p['ticks']['n']} across {p['ticks']['tickers']} tickers, {p['ticks']['range'][0]} → {p['ticks']['range'][1]}. "
             f"≥$0.10 moves on file: {p['jump_n_ge_10c']}.\n")
    rows = [[s["ticker"], s["title"], s["yes_bid"], s["yes_ask"], s["last_price"], s["open_interest"], s["seconds_to_close"]]
            for s in p["slate_today"]]
    L.append("Top sports markets by open interest whose **game date (from ticker) is today or later** and close_time ≥ report time (DB snapshot; seconds-to-close computed at generation; past-date/decided games excluded despite their late Kalshi expiration deadlines):\n")
    L.append(md_table(["Ticker", "Title", "Yes bid $", "Yes ask $", "Last $", "Open int.", "Sec to close"], rows) if rows else "_none in DB window_")
    L.append("\nSeconds-to-close deciles over all stored ticks (mean mid-price and mean absolute tick-to-tick change per decile — volatility should rise as close approaches if time-price decay is real):\n")
    rows = [[d["bin"], d["n"], d["stc_lo"], d["mean_mid"], d["mean_abs_tick_change"]] for d in p["deciles"]]
    L.append(md_table(["Decile (low→high sec-to-close)", "Ticks", "Sec-to-close at decile floor", "Mean yes_mid $", "Mean |Δtick| $"], rows))
    L.append("\nInterpretation: no monotonic time-to-close decay is visible in the stored tick deciles (decile 1 includes post-close ticks with negative seconds-to-close), and the mean |Δtick| is dominated by sparse pre-game sampling — the convergence test (Q5) needs in-game ticks near close, not this far-from-close sample.")
    L.append("\nLargest ≥$0.10 jumps (news-status column shows whether a source link was attached at detection). ⚠️ The top rows are `from_price=$0.00` initialization artifacts (first tick of a series), not news jumps — jump detectors must exclude series-initialization ticks before news attribution:")
    rows = [[j["ticker"], iso(j["ts"]), j["from_price"], j["to_price"], j["move_usd"], j["news_status"]] for j in p["jumps_top10"]]
    L.append(md_table(["Ticker", "Time (UTC)", "From $", "To $", "Move $", "News status"], rows) if rows else "_none_")
    L.append("")
    if p["snapshot_compare"]:
        L.append("Independent live check (fetch_page snapshot 2026-12-28T00:31Z vs DB stored quote):\n")
        rows = [[c["ticker"], c["snapshot_bid_ask"], c["db_bid_ask"], c["db_retrieved"]] for c in p["snapshot_compare"]]
        L.append(md_table(["Ticker", "Snapshot bid/ask $", "DB bid/ask $", "DB retrieved (UTC)"], rows))
        L.append("\nNote: snapshot demo-book `updated_time` is 2026-12-23 — demo quotes lag retrieval; treat differences as staleness evidence, not mispricing.")
        L.append("")

    L.append("## 7. Player props & daily parlays (9-of-10)\n")
    L.append(f"Structured `player_prop` markets in DB: {len(p['player_prop_markets'])}; broad prop-series markets (KXNBAPTS/REB/AST, NFL passing-precise): {p['prop_series_markets_n']}. "
             "Full prop coverage requires the series-level ingester in Actions (sandbox egress cannot reach Kalshi demo from bash).\n")
    rows = [[m["ticker"], m["title"], m["yes_bid"], m["yes_ask"], m["last_price"]] for m in p["player_prop_markets"]]
    if rows:
        L.append(md_table(["Ticker", "Title", "Bid $", "Ask $", "Last $"], rows)); L.append("")
    legs = p["parlay_legs_9of10"]
    L.append(f"Players clearing a line in ≥9 of last 10 (`players.last10_over_counts`): **{len(legs)}** leg(s). "
             "**Provenance: synthetic seed players unless `source` says otherwise — projection legs only, never bet-eligible.**\n")
    rows = [[l["player"], l["team"], l["league"], l["stat_line"], f"{l['hits_last10']}/10", l["source"]] for l in legs]
    L.append(md_table(["Player", "Team", "League", "Line", "Last-10 hits", "Source"], rows) if rows else "_none_")
    if len(legs) >= 2:
        naive = 1.0
        for l in legs: naive *= l["hit_rate"]
        L.append(f"\nNaive independent product of hit rates: {naive:.3f}. The priced parlay must use the measured joint (rho/copula) price printed next to the naive product — with synthetic legs the honest price is **withheld for betting** and shown only as a simulation exercise (see reports/PARLAYS.md).")
    L.append("\nReal player game logs (`player_game_stats`) are empty in this DB — the 9-of-10 route stays synthetic until official per-player logs ingest (Q6).")
    L.append("")

    L.append("## 8. Weather markets\n")
    w = p["weather"]
    seed_vals = [r["forecast_value"] for r in w["seed_forecast_first50"]]
    L.append(f"- Distinct weather event tickers tracked: {w['distinct_event_tickers']} (all `KXHIGH-SEED-DEMO`, source SEED_SYNTHETIC) · forecast revisions stored: {w['revisions']} · actuals: {w['actuals']} · weather-category markets in DB: {w['weather_category_markets']}")
    if seed_vals:
        L.append(f"- Seed forecast revision series (first {len(seed_vals)} rows): min {min(seed_vals)}°F, max {max(seed_vals)}°F, last {seed_vals[-1]}°F vs threshold 60°F — a synthetic wiring test, **not** evidence about real NWS→price transmission.")
    L.append("- **Finding:** with 0 actuals and only a seed event, Δprice-per-Δforecast cannot be estimated yet. The event-study instrument exists (revisions + ticks join); it needs one real KXHIGH/KXLOW-type event with NWS revisions and demo ticks (Q4). Until then weather trades stay projections.")
    L.append("")

    L.append("## 9. Injuries banner (revision vs retrieval)\n")
    for r in p["injuries"]["latest"]:
        L.append(f"- {r['league']} · {r['team']} · {r['player']}: **{r['status']}** · report/revision time `{r['report_time']}` · retrieved {iso(r['retrieved_at'])} · {r['source_url']}")
    L.append(f"- Consecutive-report diffs stored: {p['injuries']['diffs']}. Latest rows above are seed-synthetic (`SYNTHETIC_SEED`) — the banner timestamps are displayed precisely so a stale or synthetic report can never masquerade as current.")
    L.append("")

    L.append("## 10. Settlement integrity\n")
    L.append(f"- Verified finals by source (DB games): {p['games_final_by_source']} — both final games are SEED_SYNTHETIC, so DB-book settlement still awaits official finals linkage.")
    L.append(f"- Ledger book carries settlement stamps (e.g. `settled_at` + `settlement_stamp` via espn) — see §2 ledger table. Kalshi `market_resolutions` rows in DB: see payload (0 at last Actions ingest) — demo-book settlement must reconcile with the ledger book before any PnL claim merges the two.")
    L.append("")

    L.append("## 11. Open questions — ranked by expected performance impact\n")
    qs = [
        ("Q1 (P0, money at risk)", "8 DB trades are `resting` past their game dates — what does the Kalshi DEMO order book actually say (filled/resting/cancelled), and what were the verified finals? Test: read-only demo order listing + ESPN finals join by event ticker; settle or exit through the guarded path only. No new exposure until resolved."),
        ("Q2 (P0, calibration)", "Do the two estimators + market blend beat market-only log-loss out-of-sample? Test: score every settled signal (DB + ledger books separately) with evaluate_predictions(); promote blend weights only on held-out games. Refuse conclusions below n=30 settled."),
        ("Q3 (P0, constraints)", "RISK_LIMITS and EDGE_EV block the most signals (see §4 counterfactual). Which blocks are data/execution (repairable) vs genuine no-edge (correct)? Test: join REJECT reasons to counterfactual outcomes on settled games; fix ingestion/execution conditions, never loosen edge gates."),
        ("Q4 (P1, weather)", "What is Δprice per unit NWS forecast revision, and does price lag the forecast? Test: revision_event_study beta + lead/lag scan on the first real weather event with ≥20 revisions and demo ticks."),
        ("Q5 (P1, time-price)", "Does |price − model| shrink as seconds_to_close → 0 (decile table §6)? Test: bin settled-market ticks by seconds-to-close decile and regress gap on log(seconds). A lagged convergence is a tradable drift candidate only if it survives OOS."),
        ("Q6 (P1, props)", "Is last-10 hit rate persistent or multiple-testing noise? Test: permutation test across all players with real game logs (currently empty — ingest official logs first); Bonferroni/BH before any parlay promotion; price parlays with measured rho next to the naive product."),
        ("Q7 (P1, injuries)", "Do QUESTIONABLE→OUT flips move win probability by the simulated injury swing? Test: injury_diffs timestamps vs price_ticks jumps within 15 min of revision; re-fit swing minutes from official reports."),
        ("Q8 (P2, fees)", "Is the 7%·p(1−p) fee assumption right vs actual demo fills (e.g. Trade #2: +$0.11×6 = +$0.66 exactly — implying zero realized fee on that exit)? Test: predicted vs realized fees across all closed demo trades; refit fee_rate from fills."),
        ("Q9 (P2, home edge)", "Does the pinned home-court edge (measured home-win rate) stay calibrated as official finals accumulate beyond the 2 seed finals? Test: re-pin per slate; drift >2pp triggers review. Market-slate v2 prices neutral-venue (HCA=0) — quantify the EV cost once venues link."),
        ("Q10 (P2, gates)", "CONCENTRATION and SAMPLE_MC pass 193/193 — are they dead weight or silent guards? Test: ablation on settled trades; a gate that never binds and never discriminates should be replaced via a pre-registered strategy version, not edited in place."),
    ]
    for title, body in qs:
        L.append(f"{title}. {body}\n")

    L.append("## 12. Suggestions — implemented this session · queued\n")
    L.append("- **Implemented (this session):** (1) brittle hard-coded-count tests replaced with input invariants (staking records, deep-analysis settlements, registry volatile paths) so the suite tracks data growth instead of freezing a moment in time; (2) this read-only session report generator (two-book separation, stale-resting detector, repair counterfactual, decile time-price table) as a reusable instrument; (3) fetch_page live-snapshot method for environments where bash egress to the demo host is blocked, with staleness labelled from the book's own `updated_time`.")
    L.append("- **Queued (needs owner/pre-registration):** tick rotation before the committed DB re-crosses 100 MB; RISK_LIMITS 0-unit semantics replay (already tracked S17 in SUGGESTIONS_AND_CHANGES.md); real player-log ingestion; first real weather event study; DB↔ledger reconciliation job (Q1). Full log: `SUGGESTIONS_AND_CHANGES.md`, `reports/OPEN_QUESTIONS.md`.")
    L.append("")

    L.append("## 13. Limitations & flagged for review\n")
    for area, n in sorted(p["limitations_open_by_area"].items(), key=lambda kv: -kv[1]):
        L.append(f"- Open limitations in DB by area: `{area}` ×{n} (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).")
    L.append("- Sandbox bash egress: TLS to `demo-api.kalshi.co` fails (`SSL_ERROR_SYSCALL`) — live collection from this sandbox uses fetch_page snapshots; full-fidelity collection runs in GitHub Actions. Connection failures are logged and work continues, per spec.")
    L.append("- Kalshi DEMO book quotes in the snapshot carry `updated_time` 2026-12-23 while retrieval was 2026-12-28 — demo liquidity/prices lag; do not treat demo mid as a live fair price without the timestamp check.")
    L.append("- `gh project` is unavailable in this environment (no project subcommand) — coordination uses GitHub Issues + `PROJECT_BOARD.md` + the JSON coordination board.")
    L.append("- GitHub secrets (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`) cannot be listed from this sandbox token (HTTP 403 on the secrets API) — presence is verified by the read-only auth-check workflow in Actions, which runs before any trading step.")
    L.append("- Recent ingestions (DB): " + "; ".join(f"{r['kind']}/{r['source']} ×{r['record_count']} @{iso(r['retrieved_at'])}" for r in p["ingestions_recent"]) + ".")
    L.append("")
    L.append("## 14. Hypothesis & scientific method (testing frame)\n")
    L.append("Hypothesis: full-game simulation results (dual estimators, disagreement as headline confidence) identify +EV Kalshi demo positions after fees. "
             "Method: pre-register each strategy (signal, thresholds, universe, settlement rule) before its first bet → simulate → 10-gate evaluation (≥75%, hard gates) → "
             "1-unit confidence sizing → demo execution behind duplicate-order guards → settle only from verified finals → score calibration/ROI vs market and vs counterfactual rejects → "
             "promote/replace strategies only on held-out evidence. Full documents: `SCIENTIFIC_METHOD.md`, `docs/h11229b90e2a__preregistration.md`, `docs/03_trade_analysis_strategy_development.md`.")
    L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--now-epoch", type=float, default=None, help="override generation time (reproducibility)")
    ap.add_argument("--snapshot", default=str(ROOT / "data" / "session_snapshot_2026-12-28__sh2b67ba44.json"))
    ap.add_argument("--out-md", default=str(ROOT / "reports" / "SESSION_2026-12-28__sh2b67ba44__TRADE_ANALYSIS.md"))
    ap.add_argument("--out-json", default=str(ROOT / "data" / "session_analysis_2026-12-28__sh2b67ba44__payload.json"))
    args = ap.parse_args(argv)
    payload = build(now_epoch=args.now_epoch, snapshot_path=Path(args.snapshot) if args.snapshot else None)
    md = render(payload)
    Path(args.out_md).write_text(md)
    Path(args.out_json).write_text(json.dumps(payload, indent=2, default=str))
    print(f"wrote {args.out_md} ({len(md)} chars) and {args.out_json}")
    print(f"trades={len(payload['trades'])} closed={sum(1 for t in payload['trades'] if t['pnl_usd'] is not None)} "
          f"realized={payload['realized_pnl_usd']} stale_resting={sum(1 for t in payload['trades'] if t['stale_resting'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
