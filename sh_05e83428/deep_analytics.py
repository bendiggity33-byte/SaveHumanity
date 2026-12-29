"""Comprehensive offline + live analytical engine for SaveHumanity (arena/05e83428, #266)."""
from __future__ import annotations

import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from savehumanity.estimators import estimator_a, norm_cdf
from savehumanity.price_tracker import (
    audit_logged_moves,
    build_news_query,
    calibration_and_convergence_by_resolutions,
    is_live_book,
    time_price_decay,
    utc_hour_liquidity,
)
from savehumanity.simulation import simulate_game
from savehumanity.weather import (
    contract_prob,
    parse_weather_contract,
    station_for_weather_market,
)


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _open_readonly(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _combine_resolutions(conn: sqlite3.Connection, root: Path, live_snap: dict | None) -> dict[str, dict]:
    combined: dict[str, dict] = {}
    for r in conn.execute("SELECT * FROM market_resolutions WHERE result IN ('yes','no')").fetchall():
        combined[r["ticker"]] = {**dict(r), "source_store": "savehumanity.db"}
    for row in _read_jsonl(root / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"):
        t = row.get("ticker")
        res = str(row.get("result") or "").lower()
        if t and res in ("yes", "no"):
            combined[t] = {**row, "result": res, "source_store": "sh8b3f2a9c_resolutions.jsonl"}
    if live_snap:
        for row in (live_snap.get("kalshi_demo") or {}).get("resolutions") or []:
            t = row.get("ticker")
            res = str(row.get("result") or "").lower()
            if t and res in ("yes", "no"):
                combined[t] = {**row, "result": res, "source_store": "live_snapshot_20261228"}
    return combined


def _audit_trades_and_signals(
    conn: sqlite3.Connection,
    combined_res: dict[str, dict],
    espn_games: list[dict],
) -> dict[str, Any]:
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    by_status = Counter(t["status"] for t in trades)
    realized_pnl = round(sum(float(t["pnl_usd"] or 0.0) for t in trades if t["status"] in ("closed", "settled")), 2)

    # Match ESPN finals by (date, team_abbrev) best-effort for additional context
    espn_by_date_team: dict[tuple[str, str], dict] = {}
    for g in espn_games:
        d = g.get("date")
        if not d or g.get("status") != "final":
            continue
        for abbr in (g.get("home_abbrev"), g.get("away_abbrev")):
            if abbr:
                espn_by_date_team[(d, abbr.upper())] = g

    trade_rows = []
    resting_counterfactual = 0.0
    for t in trades:
        mr = combined_res.get(t["ticker"])
        res = mr["result"] if mr else None
        side = str(t["side"] or "yes").lower()
        contracts = int(t["contracts"] or 0)
        price = float(t["price_usd"] or 0.0)
        cf_pnl = None
        would_win = None
        if res in ("yes", "no"):
            would_win = (side == res)
            cf_pnl = round(((1.0 - price) * contracts) if would_win else (-price * contracts), 2)
            if t["status"] == "resting":
                resting_counterfactual += cf_pnl
        trade_rows.append({
            "id": t["id"], "ticker": t["ticker"], "status": t["status"],
            "side": side, "contracts": contracts, "price_usd": price,
            "pnl_usd": t["pnl_usd"], "outcome": t["outcome"],
            "kalshi_order_id": t.get("kalshi_order_id"),
            "market_result": res, "would_win": would_win,
            "counterfactual_pnl_usd": cf_pnl,
            "exit_reason": t.get("exit_reason"),
            "placed_at": t.get("placed_at"),
        })

    # Audit ALL non-synthetic signals against combined_res
    signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id").fetchall()]
    sig_dec_counts = Counter(s["decision"] for s in signals)
    resolved_by_dec: dict[str, list[dict]] = defaultdict(list)
    for s in signals:
        mr = combined_res.get(s["ticker"])
        if not mr:
            continue
        res = mr["result"]
        y_yes = 1 if res == "yes" else 0
        side = str(s["side"] or "yes").lower()
        held_won = (side == res)
        mp = s.get("model_prob")
        kp = s.get("market_prob")
        price = float(s.get("price_usd") or (kp if kp is not None else 0.5))
        unit_pnl = (1.0 - price) if held_won else -price
        brier_m = ((float(mp) - y_yes) ** 2) if mp is not None else None
        brier_k = ((float(kp) - y_yes) ** 2) if kp is not None else None
        resolved_by_dec[s["decision"]].append({
            "signal_id": s["id"], "ticker": s["ticker"], "strategy_id": s["strategy_id"],
            "side": side, "model_prob": mp, "market_prob": kp, "price_usd": price,
            "ev_per_contract": s.get("ev_per_contract"),
            "market_result": res, "held_won": held_won,
            "unit_pnl_usd": round(unit_pnl, 4),
            "brier_model": brier_m, "brier_market": brier_k,
        })

    signal_summary = {}
    for dec, items in resolved_by_dec.items():
        n = len(items)
        wins = sum(1 for x in items if x["held_won"])
        bm = [x["brier_model"] for x in items if x["brier_model"] is not None]
        bk = [x["brier_market"] for x in items if x["brier_market"] is not None]
        signal_summary[dec] = {
            "n_resolved": n,
            "wins": wins,
            "win_rate": round(wins / n, 4) if n else None,
            "total_unit_pnl_usd": round(sum(x["unit_pnl_usd"] for x in items), 3),
            "mean_unit_pnl_usd": round(sum(x["unit_pnl_usd"] for x in items) / n, 4) if n else None,
            "model_brier": round(sum(bm) / len(bm), 4) if bm else None,
            "market_brier": round(sum(bk) / len(bk), 4) if bk else None,
        }

    return {
        "total_trades": len(trades),
        "by_status": dict(by_status),
        "realized_pnl_usd": realized_pnl,
        "resting_counterfactual_pnl_usd": round(resting_counterfactual, 2),
        "trades": trade_rows,
        "signals_total": len(signals),
        "signal_decision_counts": dict(sig_dec_counts),
        "resolved_signals_summary": signal_summary,
        "resolved_bet_signals": resolved_by_dec.get("BET", []),
    }


def _analyze_live_time_price_jsonl(root: Path, combined_res: dict[str, dict]) -> dict[str, Any]:
    """Analyze sh8b3f2a9c_8753329b_time_price.jsonl (Dec 26-28 multi-series quotes)."""
    rows = _read_jsonl(root / "data" / "sh8b3f2a9c_8753329b_time_price.jsonl")
    if not rows:
        return {"n_rows": 0}
    by_series: dict[str, dict] = defaultdict(lambda: {"rows": 0, "live": 0, "spreads": [], "oi": []})
    resolved_pairs = []
    for r in rows:
        ser = str(r.get("series_ticker") or str(r.get("ticker", "")).split("-")[0])
        rec = by_series[ser]
        rec["rows"] += 1
        b, a = r.get("yes_bid"), r.get("yes_ask")
        if is_live_book(b, a):
            rec["live"] += 1
            rec["spreads"].append(float(a) - float(b))
            mid = (float(b) + float(a)) / 2.0
            mr = combined_res.get(r.get("ticker", ""))
            if mr:
                resolved_pairs.append((mid, 1 if mr["result"] == "yes" else 0, ser))
        if r.get("open_interest") is not None:
            rec["oi"].append(float(r["open_interest"]))

    series_table = []
    for ser, rec in sorted(by_series.items(), key=lambda kv: -kv[1]["live"]):
        sp = rec["spreads"]
        oi = rec["oi"]
        series_table.append({
            "series": ser,
            "ticks": rec["rows"],
            "live_ticks": rec["live"],
            "live_share": round(rec["live"] / rec["rows"], 3) if rec["rows"] else 0.0,
            "mean_spread": round(sum(sp) / len(sp), 4) if sp else None,
            "mean_oi": round(sum(oi) / len(oi), 1) if oi else None,
        })
    return {
        "n_rows": len(rows),
        "n_series": len(by_series),
        "n_resolved_live_obs": len(resolved_pairs),
        "series_summary": series_table[:25],
    }


def _weather_research_summary(conn: sqlite3.Connection, live_snap: dict | None, combined_res: dict[str, dict]) -> dict[str, Any]:
    db_wx_revs = conn.execute(
        "SELECT COUNT(*) FROM weather_revisions WHERE source NOT LIKE '%SEED%'"
    ).fetchone()[0]
    db_wx_acts = conn.execute(
        "SELECT COUNT(*) FROM weather_actuals WHERE source NOT LIKE '%SEED%'"
    ).fetchone()[0]

    # Verify KXHIGHNY-26DEC25 & 26DEC26 bracket partition math on resolved data
    partition_checks = []
    by_event: dict[str, list[dict]] = defaultdict(list)
    for t, mr in combined_res.items():
        if t.startswith("KXHIGH"):
            c = parse_weather_contract(t, mr.get("title"))
            if c and c.get("event_date"):
                by_event[f"{c['series']}-{c['event_date']}"].append({**c, "result": mr["result"], "title": mr.get("title")})

    for ev_key, contracts in sorted(by_event.items()):
        # Test Normal(mu=50, sigma=3.5) sum across all contracts in event
        if len(contracts) >= 5:
            total_p = sum(contract_prob(50.0, c, sigma=3.5) for c in contracts)
            winners = [c["ticker"] for c in contracts if c["result"] == "yes"]
            partition_checks.append({
                "event": ev_key,
                "contracts": len(contracts),
                "prob_sum_at_50F": round(total_p, 6),
                "winning_bracket": winners[0] if winners else None,
            })

    snap_wx = (live_snap or {}).get("weather") or {}
    return {
        "db_non_synthetic_revisions": db_wx_revs,
        "db_non_synthetic_actuals": db_wx_acts,
        "partition_checks": partition_checks[:10],
        "live_forecasts": snap_wx.get("forecasts") or {},
        "live_observations": snap_wx.get("observations") or {},
        "live_signals": snap_wx.get("signals") or [],
    }


def _injury_sensitivity_demo() -> dict[str, Any]:
    """Deterministic Estimator A/B + Monte Carlo injury-swing demonstration on
    explicit illustrative NBA rotation parameters (NOT live picks; demonstrates
    mechanism and disagreement gate clearly)."""
    home = {"games_played": 30, "points_for": 3480, "points_against": 3300}
    away = {"games_played": 30, "points_for": 3390, "points_against": 3330}
    est_a = estimator_a(home, away, "NBA", 0.56)
    hp = [
        {"player_id": "H1", "name": "Home Star", "team": "HOM", "season_ppg": 27.5, "season_sd": 6.5, "minutes_share": 0.35},
        {"player_id": "H2", "name": "Home Secondary", "team": "HOM", "season_ppg": 18.0, "season_sd": 5.0, "minutes_share": 0.30},
        {"player_id": "H3", "name": "Home Starter3", "team": "HOM", "season_ppg": 12.5, "season_sd": 4.2, "minutes_share": 0.22},
    ]
    ap = [
        {"player_id": "A1", "name": "Away Star", "team": "AWY", "season_ppg": 25.0, "season_sd": 6.0, "minutes_share": 0.34},
        {"player_id": "A2", "name": "Away Secondary", "team": "AWY", "season_ppg": 16.5, "season_sd": 4.8, "minutes_share": 0.29},
        {"player_id": "A3", "name": "Away Starter3", "team": "AWY", "season_ppg": 11.5, "season_sd": 4.0, "minutes_share": 0.21},
    ]
    rest = {"days_rest": 2, "back_to_back": False, "three_in_four": False}
    sim = simulate_game(
        league="NBA", home_players=hp, away_players=ap,
        home_base_ppg=116.0, away_base_ppg=113.0,
        exp_margin_a=est_a["expected_home_margin"],
        injuries={"H1": "OUT"}, home_rest=rest, away_rest=rest,
        n_sims=2000, seed=20261228,
    )
    return {
        "note": "Mechanism calibration demo (H1 star OUT): Estimator A static vs Estimator B injury redistribution",
        "est_a_home_win": round(sim["estimator_a_home_win"], 4),
        "est_b_home_win": round(sim["estimator_b_home_win"], 4),
        "disagreement": round(sim["disagreement"], 4),
        "injury_swing_home_win": round(sim["injury_swing_home_win"], 4),
        "home_delta_points": sim["injury_flow"]["home_delta_points"],
    }


def _ledger_audit(root: Path) -> dict[str, Any]:
    path = root / "data" / "LEDGER.jsonl"
    if not path.exists():
        return {"exists": False, "lines": 0}
    lines = 0
    kinds: Counter = Counter()
    last_ts = None
    with path.open(encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            lines += 1
            try:
                obj = json.loads(raw)
                kinds[obj.get("event") or obj.get("kind") or "unknown"] += 1
                last_ts = obj.get("ts") or obj.get("timestamp") or last_ts
            except Exception:
                kinds["parse_error"] += 1
    return {
        "exists": True, "lines": lines, "bytes": path.stat().st_size,
        "kinds": dict(kinds), "last_ts": last_ts,
        "note": "Written exclusively by legacy src/ workflows; canonical savehumanity/ writes SQLite ledger table.",
    }


def build_research_bundle(root: Path, snapshot_path: Path | None = None) -> dict[str, Any]:
    root = Path(root)
    db_path = root / "data" / "savehumanity.db"
    snap_p = snapshot_path or (root / "data" / "sh_05e83428" / "live_snapshot_20261228.json")
    live_snap = _read_json(snap_p)
    reconcile_182 = _read_json(root / "data" / "reconcile_demo__sh6e70c39b.json") or {}
    cat_probe = _read_json(root / "data" / "category_probe" / "category_probe__sh41d75d7f.json") or {}

    conn = _open_readonly(db_path)
    try:
        combined_res = _combine_resolutions(conn, root, live_snap)
        res_map_simple = {t: r["result"] for t, r in combined_res.items()}
        move_audit = audit_logged_moves(conn)
        decay = time_price_decay(conn, buckets=5)
        utc_liq = utc_hour_liquidity(conn)
        cal_conv = calibration_and_convergence_by_resolutions(conn, res_map_simple)
        espn_games = ((live_snap or {}).get("sports") or {}).get("espn_games") or []
        trades_sig = _audit_trades_and_signals(conn, combined_res, espn_games)
        wx_summary = _weather_research_summary(conn, live_snap, combined_res)
        jsonl_tp = _analyze_live_time_price_jsonl(root, combined_res)

        db_counts = {
            tbl: conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            for tbl in ("markets", "price_ticks", "price_moves", "signals", "trades",
                        "games", "market_resolutions", "weather_revisions", "weather_actuals", "ledger")
        }
        live_ticks_db = conn.execute(
            "SELECT COUNT(*) FROM price_ticks WHERE yes_bid > 0 AND yes_ask < 1 AND yes_bid <= yes_ask"
        ).fetchone()[0]

        # Sample news query upgrade comparison on top 10 REAL_MOVE rows
        news_query_samples = []
        for row in [r for r in move_audit["rows"] if r["move_class"] == "REAL_MOVE"][:10]:
            m = conn.execute("SELECT title, category FROM markets WHERE ticker=?", (row["ticker"],)).fetchone()
            title = m["title"] if m else None
            cat = m["category"] if m else None
            news_query_samples.append({
                "ticker": row["ticker"],
                "move_usd": round(float(row["move_usd"] or 0), 4),
                "old_raw_query": row["ticker"],
                "old_news_status": row["news_status"],
                "upgraded_query": build_news_query(row["ticker"], title=title, category=cat),
            })
    finally:
        conn.close()

    # Summarize ESPN 5-league games if present in snapshot
    espn_by_league: dict[str, dict] = defaultdict(lambda: {"total": 0, "final": 0, "quarter_consistent": 0})
    for g in espn_games:
        rec = espn_by_league[g["league"]]
        rec["total"] += 1
        if g["status"] == "final":
            rec["final"] += 1
            if g.get("quarter_consistent"):
                rec["quarter_consistent"] += 1

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "session": "arena/05e83428-savehumanity",
        "issue": "#266",
        "has_live_snapshot": live_snap is not None,
        "live_snapshot_generated_at": (live_snap or {}).get("generated_at"),
        "live_snapshot_errors": (live_snap or {}).get("errors") or [],
        "db_counts": {**db_counts, "live_book_ticks": live_ticks_db, "combined_resolutions": len(combined_res)},
        "move_audit_summary": {
            "total": move_audit["n"], "real_moves": move_audit["real_moves"],
            "artifacts": move_audit["artifacts"], "by_class": move_audit["by_class"],
            "news_query_samples": news_query_samples,
            "live_news_backfill": (live_snap or {}).get("news_backfill") or {},
        },
        "time_price_decay": decay,
        "utc_hour_liquidity": utc_liq,
        "calibration_and_convergence": cal_conv,
        "live_jsonl_time_price": jsonl_tp,
        "trades_and_signals": trades_sig,
        "incident_182_stored": reconcile_182,
        "live_kalshi_demo": (live_snap or {}).get("kalshi_demo") or {},
        "category_probe_20261228": {
            "generated_at": cat_probe.get("generated_at"),
            "open_markets_total": cat_probe.get("open_markets_total"),
            "categories": cat_probe.get("categories") or [],
        },
        "weather": wx_summary,
        "sports": {
            "espn_by_league": dict(espn_by_league),
            "player_logs_count": ((live_snap or {}).get("sports") or {}).get("player_logs_count", 0),
            "prop_baselines_sample": ((live_snap or {}).get("sports") or {}).get("prop_baselines_sample") or [],
            "nba_injuries": ((live_snap or {}).get("sports") or {}).get("nba_injuries") or {},
            "injury_mechanism_demo": _injury_sensitivity_demo(),
        },
        "legacy_ledger_audit": _ledger_audit(root),
    }
