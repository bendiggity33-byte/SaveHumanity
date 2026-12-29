"""Kalshi 4.0 max-execution analysis (session sh0c8e5cc2, branch
arena/0c8e5cc2-savehumanity; GitHub claim #298).

What earlier sessions could not do -- and this module can, offline, from
committed artefacts only:

1. SETTLE FOR REAL. ``market_resolutions`` in the canonical DB (600 rows)
   and ``data/sh8b3f2a9c_74c494d2_resolutions.jsonl`` (686 rows) are
   COMPLETELY DISJOINT. Their union (1,286 verified Kalshi outcomes) settles
   demo trades #3-#9 and gives realized outcomes for stored signals,
   including REJECTED ones (counterfactuals). Earlier tournament work
   (sh_4b843912) correctly refused to rank on model-implied ROI with
   settled_n=0; here settled outcomes exist, so ROI is realized.
2. VERIFY SPORTS WITH ESPN FINALS. ``data/feeds/schedule_*.json`` (20 files,
   hashed payloads, source_url on file) contain 50 STATUS_FINAL games that
   were never linked into ``games`` (all 41 rows verified=0). Linkage by
   date + team-name pair gives independent finals to cross-check Kalshi
   resolutions and to score stored model probabilities.
3. BACKTEST PRICE-TIME ON REAL TICKS. The gz archive
   (478,565 rows, 19,205 tickers, 2026-12-25..28) covers 610 resolved
   tickers. A preregistration is frozen (hash-written) BEFORE the test
   half is evaluated; strategies trade at executable ask/bid with
   primary-source taker fees (kalshi_fees__sh22b68fa5, #274), walk-forward.
4. GATE TOURNAMENT ON REAL OUTCOMES: required passes 3..10 of 10 x hard-gate
   sets x EV floors x disagreement caps x entry-price floors, ranked on
   realized net PnL with bootstrap CIs and train/test halves. The emitting
   configuration is always shown as its own row (no silent promotion).

Honesty rules enforced here:
* Dead books (bid 0 / ask 1 or 0) never produce a price; executable side
  prices only. ``usable_yes_price`` (price_tracker) is the single rule.
* Resting trades are never counted as filled. Closed trades keep their
  stored exit PnL as the realized figure; hold-to-settlement is labelled
  counterfactual.
* ESPN-linked finals use team_stats snapshots retrieved AFTER those games
  (full-season Tier-B, games_played=82): recomputed estimators carry an
  explicit LOOKAHEAD flag; stored signal probabilities do not.
* This module is READ-ONLY on the canonical DB. It writes reports/payloads
  only. Demo-only throughout; no orders, no real money, no network.

CLI:
    python -m savehumanity.kalshi40_0c8e5cc2 \
        --db data/savehumanity.db --root . \
        --out-json data/kalshi40_sh0c8e5cc2__payload.json \
        --out-md reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh0c8e5cc2.md \
        --out-leaderboard reports/STRATEGY_LEADERBOARD__sh0c8e5cc2.md \
        --dashboard docs/sh0c8e5cc2__dashboard.html
"""
from __future__ import annotations

import argparse
import bisect
import gzip
import hashlib
import json
import math
import random
import re
import statistics
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .config import Config, categorize_series
from .estimators import estimator_c_winpct_logit, norm_cdf
from .kalshi_fees__sh22b68fa5 import net_binary_pnl, taker_fee_usd
from .price_tracker import live_book_mid, usable_yes_price
from .staking import confidence_tier_units, ev_per_contract, order_plan
from .validation import canonical_gate_key

SESSION = "sh0c8e5cc2"
RESOLUTIONS_ARCHIVE = "data/sh8b3f2a9c_74c494d2_resolutions.jsonl"
TICKS_GZ_ARCHIVE = "data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz"
EPSILON = 1e-9

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def _iso_to_epoch(value) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _f(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _money(x) -> float:
    return round(float(x), 4)


def _logloss(p: float, y: int) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def _brier(p: float, y: int) -> float:
    return (p - y) ** 2


def _max_drawdown(pnls: list[float]) -> float:
    """Largest peak-to-trough decline of the cumulative curve (USD)."""
    peak = 0.0
    cum = 0.0
    worst = 0.0
    for v in pnls:
        cum += v
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return worst


TEAM_ALIASES = {
    "los angeles clippers": "la clippers",
    "la angels": "la clippers",
}


def norm_team(name: str) -> str:
    n = re.sub(r"\s+", " ", str(name or "").strip().lower())
    return TEAM_ALIASES.get(n, n)


def fee_per_contract(price: float) -> float:
    """Unrounded taker fee for ONE contract (counterfactual signals).

    Order-level fees round up to the centicent (kalshi_fees module); for
    per-contract counterfactuals the unrounded rate is the honest
    expectation. Realized trade settlement uses the order-level function.
    """
    if not (0.0 < price < 1.0):
        return 0.0
    return 0.07 * price * (1.0 - price)


def net_per_contract(price: float, side: str, won: bool) -> float:
    """Net PnL of one contract bought at `price` on `side`, held to settle.

    ``won`` means THE BOUGHT SIDE WON (all call sites pass side-aware
    wins). ``price`` is always the price paid for that side (YES ask, or
    1-bid for NO), so the formula is side-agnostic. v1-v3 of this module
    inverted the NO branch (treated `won` as YES-won); caught by unit
    test test_kalshi40_sh0c8e5cc2.py 2026-12-29 -- every NO-side price-time
    number in v1-v3 payloads is sign-flipped and must not be cited."""
    gross = (1.0 - price) if won else -price
    return gross - fee_per_contract(price)


# --------------------------------------------------------------------------
# 1) union resolutions
# --------------------------------------------------------------------------

def load_union_resolutions(db_path, root: Path) -> dict:
    """DB market_resolutions UNION the jsonl resolutions archive.

    Returns {ticker: {result, anchor_ts, anchor_kind, source, title,
    series, category}} plus provenance counts and conflicts. The anchor is
    the best available close/detection epoch; its kind is recorded because
    archive anchors are poll-detection times (can lag the true close),
    which matters for price-time lookahead discipline.
    """
    import sqlite3
    out: dict[str, dict] = {}
    conflicts: list[dict] = []
    cfg = Config()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    db_rows = 0
    for r in conn.execute("SELECT ticker,series_ticker,category,title,result,"
                          "close_time,settlement_ts,source FROM market_resolutions"):
        db_rows += 1
        t = r["ticker"]
        out[t] = {
            "ticker": t, "result": r["result"],
            "anchor_ts": _iso_to_epoch(r["close_time"]) or _iso_to_epoch(r["settlement_ts"]),
            "anchor_kind": "db_close_time",
            "source": r["source"] or "db:market_resolutions",
            "title": r["title"] or "", "series": r["series_ticker"] or t.split("-")[0],
            "category": r["category"] or categorize_series(t.split("-")[0], cfg),
        }
    conn.close()

    arch_rows = 0
    arch_path = root / RESOLUTIONS_ARCHIVE
    if arch_path.exists():
        with open(arch_path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                arch_rows += 1
                d = json.loads(line)
                t = d.get("ticker")
                if not t:
                    continue
                if t in out:  # union conflict: DB wins, conflict recorded
                    if out[t]["result"] != d.get("result"):
                        conflicts.append({"ticker": t, "db": out[t]["result"],
                                          "archive": d.get("result")})
                    continue
                out[t] = {
                    "ticker": t, "result": d.get("result"),
                    "anchor_ts": _iso_to_epoch(d.get("detected_at")),
                    "anchor_kind": "archive_detected_at",
                    "source": d.get("source") or "archive_jsonl",
                    "title": d.get("title") or "",
                    "series": t.split("-")[0],
                    "category": categorize_series(t.split("-")[0], cfg),
                }
    return {"resolutions": out, "db_rows": db_rows, "archive_rows": arch_rows,
            "union_rows": len(out), "conflicts": conflicts}


# --------------------------------------------------------------------------
# 2) ESPN finals from data/feeds
# --------------------------------------------------------------------------

LEAGUE_BY_FILE = {
    "schedule_NBA_": "NBA", "schedule_NFL_": "NFL",
    "schedule_MBB_": "NCAA Men's Basketball",
    "schedule_WBB_": "NCAA Women's Basketball",
    "schedule_NCAAF_": "NCAA Football",
}


def load_espn_finals(root: Path) -> dict:
    """Hashed ESPN scoreboard payloads -> deduped STATUS_FINAL games."""
    finals: dict[tuple, dict] = {}
    files = 0
    nonfinal = 0
    feeds = root / "data" / "feeds"
    for path in sorted(feeds.glob("schedule_*.json")):
        files += 1
        league = next((v for k, v in LEAGUE_BY_FILE.items() if path.name.startswith(k)), "Unknown")
        try:
            payload = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        for g in payload.get("games") or []:
            if g.get("status") != "STATUS_FINAL":
                nonfinal += 1
                continue
            home, away = g.get("home") or {}, g.get("away") or {}
            key = (str(g.get("date"))[:10], norm_team(home.get("team")),
                   norm_team(away.get("team")))
            if key in finals:
                continue
            finals[key] = {
                "league": league, "date": str(g.get("date"))[:10],
                "home_team": home.get("team"), "away_team": away.get("team"),
                "home_score": _f(home.get("score")), "away_score": _f(away.get("score")),
                "home_win": 1 if (_f(home.get("score")) or 0) > (_f(away.get("score")) or 0) else 0,
                "espn_game_id": g.get("game_id"),
                "source_url": payload.get("source_url"),
                "sha256": payload.get("sha256"),
                "fetched_at": payload.get("fetched_at"),
                "file": path.name,
            }
    return {"finals": list(finals.values()), "files": files, "nonfinal_seen": nonfinal}


def link_games_to_finals(conn, finals: list[dict]) -> dict:
    """games.game_id -> ESPN final.

    Exact (date, team-pair) first. The demo slate's date codes are shifted
    +1 day vs ESPN for many fixtures (verified this session: demo Dec26
    PHXDAL = ESPN Dec27 PHX@DAL, etc.), so a UNIQUE team-pair match within
    +/-2 days is accepted as a second tier and labelled link_kind=
    "pair_pm2d". Pair-only links are then cross-checked against Kalshi's
    own resolved winners in run_analysis (agreement reported, not assumed).
    """
    from datetime import date as _date

    def _d(s):
        try:
            y, m, d = str(s)[:10].split("-")
            return _date(int(y), int(m), int(d))
        except Exception:
            return None

    by_key = {}
    by_pair: dict[frozenset, list[dict]] = defaultdict(list)
    for fn in finals:
        pair = frozenset((norm_team(fn["home_team"]), norm_team(fn["away_team"])))
        by_key[(fn["date"], pair)] = fn
        by_pair[pair].append(fn)
    linked: dict[str, dict] = {}
    for r in conn.execute("SELECT game_id,date,away_team,home_team,league FROM games"):
        gdate = str(r["date"])[:10]
        pair = frozenset((norm_team(r["home_team"]), norm_team(r["away_team"])))
        fn = by_key.get((gdate, pair))
        if fn:
            linked[r["game_id"]] = {**fn, "link_kind": "exact_date_pair"}
            continue
        gd = _d(gdate)
        cands = [f for f in by_pair.get(pair, [])
                 if gd and _d(f["date"]) and abs((_d(f["date"]) - gd).days) <= 2]
        if len(cands) == 1:
            linked[r["game_id"]] = {**cands[0], "link_kind": "pair_pm2d_demo_shift"}
    return linked


def ticker_outcome(ticker: str, conn, resolutions: dict, game_finals: dict) -> dict | None:
    """Verified YES/NO outcome for one ticker, with provenance.

    Priority: (1) union resolutions (Kalshi's own settlement result --
    the strongest label for a Kalshi contract); (2) ESPN final via the
    markets.game_id -> games link and side_team. Returns None if unknown.
    """
    res = resolutions.get(ticker)
    if res and res.get("result") in ("yes", "no"):
        return {"result": res["result"], "provenance": f"kalshi_resolution:{res['source']}",
                "anchor_ts": res.get("anchor_ts"), "anchor_kind": res.get("anchor_kind")}
    row = conn.execute("SELECT game_id, side_team FROM markets WHERE ticker=?",
                       (ticker,)).fetchone()
    if row and row["game_id"] in game_finals and row["side_team"]:
        fn = game_finals[row["game_id"]]
        winner = fn["home_team"] if fn["home_win"] else fn["away_team"]
        won = norm_team(winner) == norm_team(row["side_team"])
        return {"result": "yes" if won else "no",
                "provenance": f"espn_final:{fn['file']}:{fn['sha256'][:12] if fn['sha256'] else '?'}",
                "anchor_ts": _iso_to_epoch(fn["date"]), "anchor_kind": "espn_final_date"}
    return None


# --------------------------------------------------------------------------
# 3) realized trade settlement
# --------------------------------------------------------------------------

_EXIT_PRICE_RE = re.compile(r"now=\$?([0-9]*\.?[0-9]+)")


def settle_trades(conn, resolutions: dict, game_finals: dict) -> dict:
    """Realized (fee-adjusted) settlement of every demo trade.

    * status=closed: realized = stored exit PnL; fee-adjusted = stored
      minus entry+exit taker fees at the parsed exit price. Hold-to-
      settlement shown as counterfactual.
    * status=executed + outcome known: realized-if-held (the position was
      filled per DB status; settlement label is Kalshi/ESPN verified).
    * resting: never counted as filled; would-be PnL shown separately.
    """
    rows = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    out = []
    realized_net = realized_gross = 0.0
    realized_stake = 0.0
    n_realized = 0
    for t in rows:
        oc = ticker_outcome(t["ticker"], conn, resolutions, game_finals)
        rec = {"trade_id": t["id"], "ticker": t["ticker"], "side": t["side"],
               "status": t["status"], "price": t["price_usd"],
               "contracts": t["contracts"], "units": t["units"],
               "strategy_id": t["strategy_id"], "outcome": None,
               "provenance": None, "stored_pnl_usd": t["pnl_usd"]}
        if oc:
            rec["outcome"] = oc["result"]
            rec["provenance"] = oc["provenance"]
            won = (oc["result"] == "yes") == ((t["side"] or "yes").lower() == "yes")
            rec["won"] = won
            if t["price_usd"] and 0 < float(t["price_usd"]) < 1 and t["contracts"]:
                calc = net_binary_pnl(entry_price=str(t["price_usd"]),
                                      contracts=int(t["contracts"]), won=won)
                rec["hold_gross_usd"] = _money(calc["gross_pnl_usd"])
                rec["hold_fees_usd"] = _money(calc["fees_usd"])
                rec["hold_net_usd"] = _money(calc["net_pnl_usd"])
                rec["hold_roi_net"] = _money(calc["roi_net"]) if calc["roi_net"] is not None else None
        if (t["status"] or "") == "closed":
            rec["realized_class"] = "closed_exit (stored pnl)"
            rec["realized_net_usd"] = t["pnl_usd"]
            m = _EXIT_PRICE_RE.search(t.get("exit_reason") or "")
            exit_px = _f(m.group(1)) if m else None
            if exit_px and 0 < exit_px < 1 and t["contracts"] and t["price_usd"]:
                fees = float(taker_fee_usd(str(t["price_usd"]), int(t["contracts"]))
                             + taker_fee_usd(str(exit_px), int(t["contracts"])))
                rec["exit_price_parsed"] = exit_px
                rec["fees_est_usd"] = _money(fees)
                rec["realized_net_fee_adj_usd"] = _money((t["pnl_usd"] or 0.0) - fees)
            if t["pnl_usd"] is not None:
                realized_net += (rec.get("realized_net_fee_adj_usd")
                                 if rec.get("realized_net_fee_adj_usd") is not None
                                 else t["pnl_usd"])
                realized_gross += t["pnl_usd"]
                realized_stake += float(t["contracts"] * t["price_usd"])
                n_realized += 1
        elif (t["status"] or "") == "executed" and rec.get("hold_net_usd") is not None:
            rec["realized_class"] = "executed_held_to_settlement (verified outcome)"
            rec["realized_net_usd"] = rec["hold_net_usd"]
            realized_net += rec["hold_net_usd"]
            realized_gross += rec["hold_gross_usd"]
            realized_stake += float(t["contracts"] * t["price_usd"])
            n_realized += 1
        elif oc:
            rec["realized_class"] = "resting_unfilled_excluded_from_realized"
        else:
            rec["realized_class"] = "unresolved"
        out.append(rec)
    return {"trades": out, "n_realized": n_realized,
            "realized_net_usd": _money(realized_net),
            "realized_gross_usd": _money(realized_gross),
            "realized_stake_usd": _money(realized_stake),
            "realized_roi_net": _money(realized_net / realized_stake) if realized_stake else None}


# --------------------------------------------------------------------------
# 4) signal outcomes + realized gate tournament
# --------------------------------------------------------------------------

def _signal_disagreement(conn, sig: dict) -> float | None:
    row = conn.execute("SELECT disagreement FROM simulations WHERE game_id=? "
                       "ORDER BY id DESC LIMIT 1", (sig.get("game_id"),)).fetchone()
    if row and row[0] is not None:
        return float(row[0])
    m = re.search(r"disagreement=([0-9]*\.?[0-9]+)", sig.get("decision_reason") or "")
    return _f(m.group(1)) if m else None


def load_signal_outcomes(conn, resolutions: dict, game_finals: dict, cfg: Config) -> list[dict]:
    """Every stored signal joined to its verified outcome (YES/NO for its
    ticker) + counterfactual 1-unit-ladder stake. REJECTs included: the
    tournament asks what looser gates WOULD have earned, on real outcomes.
    """
    gates_by_signal: dict[int, dict[str, bool]] = defaultdict(dict)
    for r in conn.execute("SELECT signal_id,gate_name,passed FROM validation_gates"):
        gates_by_signal[r["signal_id"]][canonical_gate_key(r["gate_name"])] = bool(r["passed"])

    out = []
    for r in conn.execute("SELECT * FROM signals ORDER BY id"):
        s = dict(r)
        oc = ticker_outcome(s["ticker"], conn, resolutions, game_finals) if s.get("ticker") else None
        rec = {**s, "gates": gates_by_signal.get(s["id"], {}),
               "disagreement": _signal_disagreement(conn, s),
               "outcome": oc["result"] if oc else None,
               "provenance": oc["provenance"] if oc else None}
        px, p = _f(s.get("price_usd")), _f(s.get("model_prob"))
        if oc and px is not None and 0 < px < 1 and p is not None:
            side = (s.get("side") or "yes").lower()
            won = (oc["result"] == "yes") == (side == "yes")
            rec["won"] = won
            rec["net_per_contract"] = net_per_contract(px, side, won)
            rec["gross_per_contract"] = (1 - px) if (won and side == "yes") else None
            ev = ev_per_contract(p, px, cfg.fee_rate)
            tier = confidence_tier_units(p_final=p, price_usd=px,
                                         disagreement=rec["disagreement"] or 0.5,
                                         ev_usd=ev, cfg=cfg)
            plan = order_plan(float(tier["units"] or 0), cfg.unit_usd, px,
                              max_units=cfg.max_units_per_trade,
                              max_contracts=cfg.max_contracts_per_trade)
            rec["cf_units"] = plan["units"]
            rec["cf_contracts"] = plan["contracts"]
            rec["cf_stake_usd"] = plan["cost_usd"]
            # order-level fee on the counterfactual stake (more honest than per-contract)
            if plan["contracts"] > 0:
                calc = net_binary_pnl(entry_price=str(plan["limit_price_usd"]),
                                      contracts=int(plan["contracts"]), won=won)
                rec["cf_net_usd"] = _money(calc["net_pnl_usd"])
                rec["cf_gross_usd"] = _money(calc["gross_pnl_usd"])
            else:
                rec["cf_net_usd"] = 0.0
        out.append(rec)
    return out


def _config_qualifies(sig: dict, cfgd: dict) -> bool:
    gates = sig.get("gates") or {}
    if len(gates) < 10:
        return False
    if sum(1 for v in gates.values() if v) < cfgd["required_passes"]:
        return False
    if any(not gates.get(h, False) for h in cfgd["hard_gates"]):
        return False
    px, p = _f(sig.get("price_usd")), _f(sig.get("model_prob"))
    if px is None or p is None:
        return False
    if ev_per_contract(p, px, 0.07) < cfgd["min_ev_usd"]:
        return False
    if cfgd["max_disagreement"] is not None:
        dis = sig.get("disagreement")
        if dis is None or float(dis) > cfgd["max_disagreement"]:
            return False
    if px < cfgd["min_entry_price_usd"]:
        return False
    return True


def _eval_config(signals: list[dict], cfgd: dict) -> dict:
    bets = [s for s in signals if s.get("cf_net_usd") is not None
            and _config_qualifies(s, cfgd)]
    bets.sort(key=lambda s: s.get("ts") or 0)
    pnls = [float(s["cf_net_usd"]) for s in bets]
    stakes = [float(s.get("cf_stake_usd") or 0.0) for s in bets]
    wins = sum(1 for s in bets if s.get("won"))
    total_stake = sum(stakes)
    return {
        "config": cfgd, "n": len(bets), "wins": wins,
        "win_rate": _money(wins / len(bets)) if bets else None,
        "net_usd": _money(sum(pnls)), "stake_usd": _money(total_stake),
        "roi_net": _money(sum(pnls) / total_stake) if total_stake else None,
        "mean_net_per_contract": _money(statistics.mean(
            [float(s["net_per_contract"]) for s in bets])) if bets else None,
        "max_drawdown_usd": _money(_max_drawdown(pnls)),
        "signal_ids": [s["id"] for s in bets],
        "_pnls": pnls, "_stakes": stakes,
    }


def _bootstrap_roi(pnls: list[float], stakes: list[float], *,
                   seed: int = 20261229, reps: int = 1000) -> dict:
    if len(pnls) < 4:
        return {"ci_low": None, "ci_high": None, "p_roi_gt_0": None, "n_boot": 0}
    rng = random.Random(seed)
    rois = []
    n = len(pnls)
    for _ in range(reps):
        idx = [rng.randrange(n) for _ in range(n)]
        stake = sum(stakes[i] for i in idx)
        if stake > 0:
            rois.append(sum(pnls[i] for i in idx) / stake)
    rois.sort()
    return {"ci_low": _money(rois[int(0.025 * len(rois))]),
            "ci_high": _money(rois[int(0.975 * len(rois))]),
            "p_roi_gt_0": _money(sum(1 for r in rois if r > 0) / len(rois)),
            "n_boot": reps}


HARD_SETS = {
    "prov+risk": ("provenance", "risk_limits"),
    "prov+risk+ev": ("provenance", "risk_limits", "edge_ev"),
    "prov+risk+agree": ("provenance", "risk_limits", "agreement"),
    "prov+risk+edge": ("provenance", "risk_limits", "edge_ev", "edge_vs_market"),
}
EMITTING_CONFIG = {"name": "EMITTING (stored guards replica)",
                   "required_passes": 8, "hard_gates": HARD_SETS["prov+risk+agree"],
                   "min_ev_usd": 0.03, "max_disagreement": 0.15,
                   "min_entry_price_usd": 0.10}


def gate_tournament_real(signals: list[dict]) -> dict:
    """Gate-count x threshold sweep scored on REALIZED outcomes only."""
    usable = [s for s in signals if s.get("cf_net_usd") is not None]
    results = []
    grid = []
    for k in range(3, 11):
        for hname, hard in HARD_SETS.items():
            for min_ev in (0.0, 0.03, 0.05):
                for max_dis in (0.08, 0.15, None):
                    for min_px in (0.0, 0.10, 0.20):
                        grid.append({"name": f"k>={k} hard[{hname}] ev>={min_ev} "
                                              f"dis<={'off' if max_dis is None else max_dis} px>={min_px}",
                                     "required_passes": k, "hard_gates": hard,
                                     "min_ev_usd": min_ev, "max_disagreement": max_dis,
                                     "min_entry_price_usd": min_px})
    # walk-forward halves by signal ts among usable outcome signals
    usable_sorted = sorted(usable, key=lambda s: s.get("ts") or 0)
    half = len(usable_sorted) // 2
    train_ids = {s["id"] for s in usable_sorted[:half]}
    for cfgd in grid + [EMITTING_CONFIG]:
        ev = _eval_config(usable, cfgd)
        train = _eval_config([s for s in usable if s["id"] in train_ids], cfgd)
        test = _eval_config([s for s in usable if s["id"] not in train_ids], cfgd)
        ev["train_n"] = train["n"]; ev["train_roi"] = train["roi_net"]
        ev["test_n"] = test["n"]; ev["test_roi"] = test["roi_net"]
        ev["test_net_usd"] = test["net_usd"]
        ev["wf_stable"] = bool(train["n"] >= 5 and test["n"] >= 5
                               and (train["roi_net"] or -9) > 0 and (test["roi_net"] or -9) > 0)
        ev["eligible"] = bool(ev["n"] >= 8 and ev["wf_stable"])
        results.append(ev)
    for ev in results:
        if ev["n"] >= 8:
            ev["bootstrap"] = _bootstrap_roi(ev.pop("_pnls"), ev.pop("_stakes"))
        else:
            ev.pop("_pnls"); ev.pop("_stakes")
            ev["bootstrap"] = {"ci_low": None, "ci_high": None, "p_roi_gt_0": None, "n_boot": 0}
    emitting = next(r for r in results if r["config"]["name"].startswith("EMITTING"))
    eligible = [r for r in results if r["eligible"]]
    eligible.sort(key=lambda r: (r["test_roi"] or -9), reverse=True)
    # Best test-half rows regardless of stability (labelled ineligible unless wf_stable):
    # with 864 configs the max test ROI is selection-inflated by construction.
    top_by_test = sorted(
        [r for r in results if r["test_n"] >= 5 and r["test_roi"] is not None],
        key=lambda r: r["test_roi"], reverse=True)[:15]
    n_test_positive = sum(1 for r in results
                          if r["test_n"] >= 5 and (r["test_roi"] or -9) > 0)
    by_k = {}
    for k in range(3, 11):
        # k-sweep at the emitting config's other thresholds (isolates gate count)
        cfgd = {**EMITTING_CONFIG, "required_passes": k,
                "name": f"k-sweep k={k}"}
        ev = _eval_config(usable, cfgd)
        ev.pop("_pnls"); ev.pop("_stakes")
        by_k[k] = {"n": ev["n"], "win_rate": ev["win_rate"], "roi_net": ev["roi_net"],
                   "net_usd": ev["net_usd"], "stake_usd": ev["stake_usd"]}
    loose_by_k = {}
    for k in range(3, 11):
        cfgd = {"name": f"loose k={k}", "required_passes": k,
                "hard_gates": HARD_SETS["prov+risk"], "min_ev_usd": 0.03,
                "max_disagreement": None, "min_entry_price_usd": 0.10}
        ev = _eval_config(usable, cfgd)
        ev.pop("_pnls"); ev.pop("_stakes")
        loose_by_k[k] = {"n": ev["n"], "win_rate": ev["win_rate"], "roi_net": ev["roi_net"],
                         "net_usd": ev["net_usd"], "stake_usd": ev["stake_usd"]}
    return {"n_signals_total": len(signals), "n_with_outcomes": len(usable),
            "configs_tested": len(grid), "emitting": emitting,
            "top_eligible": eligible[:25], "n_eligible": len(eligible),
            "top_by_test_half_ineligible_unless_stable": top_by_test,
            "n_configs_test_half_positive_n5": n_test_positive,
            "k_sweep_at_emitting_thresholds": by_k,
            "k_sweep_loose_thresholds": loose_by_k,
            "by_strategy": _tournament_by_strategy(usable)}


def _tournament_by_strategy(usable: list[dict]) -> list[dict]:
    by: dict[str, list[dict]] = defaultdict(list)
    for s in usable:
        by[s.get("strategy_id")].append(s)
    out = []
    for strat, ss in sorted(by.items(), key=lambda kv: -len(kv[1])):
        bets = [s for s in ss if s.get("decision") == "BET"]
        pnls = [float(s["cf_net_usd"]) for s in bets]
        stake = sum(float(s.get("cf_stake_usd") or 0) for s in bets)
        out.append({"strategy_id": strat, "n_outcome_signals": len(ss),
                    "n_stored_bets": len(bets),
                    "stored_bet_win_rate": _money(sum(1 for s in bets if s["won"]) / len(bets)) if bets else None,
                    "stored_bet_net_usd": _money(sum(pnls)),
                    "stored_bet_roi_net": _money(sum(pnls) / stake) if stake else None,
                    "mean_model_prob": _money(statistics.mean([float(s["model_prob"]) for s in ss if s.get("model_prob") is not None])) if ss else None,
                    "realized_yes_rate": _money(statistics.mean([1.0 if s["outcome"] == "yes" else 0.0 for s in ss]))})
    return out


# --------------------------------------------------------------------------
# 5) calibration (stored model probs + market prices vs outcomes)
# --------------------------------------------------------------------------

def _calibration_buckets(pairs: list[tuple[float, int]], bins: int = 10) -> dict:
    usable = [(min(max(p, 0.0), 1.0), y) for p, y in pairs if p is not None]
    if not usable:
        return {"n": 0, "brier": None, "logloss": None, "ece": None, "buckets": []}
    buckets = []
    ece = 0.0
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins
        members = [(p, y) for p, y in usable if lo <= p < hi or (i == bins - 1 and p == 1.0)]
        if not members:
            buckets.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": 0, "mean_p": None, "freq": None})
            continue
        mp = statistics.mean(p for p, _ in members)
        fq = statistics.mean(y for _, y in members)
        ece += len(members) / len(usable) * abs(mp - fq)
        buckets.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(members),
                        "mean_p": _money(mp), "freq": _money(fq)})
    return {"n": len(usable),
            "brier": _money(statistics.mean(_brier(p, y) for p, y in usable)),
            "logloss": _money(statistics.mean(_logloss(p, y) for p, y in usable)),
            "ece": _money(ece), "buckets": buckets}


def signal_calibration(signals: list[dict]) -> dict:
    """Stored model_prob vs verified outcome (YES=1 for the signal's side
    needs care: model_prob is P(side wins) as emitted). Also market_prob."""
    pairs_model, pairs_market = [], []
    for s in signals:
        if not s.get("outcome"):
            continue
        y_side = 1 if s.get("won") else 0
        if s.get("model_prob") is not None:
            pairs_model.append((float(s["model_prob"]), y_side))
        if s.get("market_prob") is not None:
            pairs_market.append((float(s["market_prob"]), y_side))
    model = _calibration_buckets(pairs_model)
    market = _calibration_buckets(pairs_market)
    # per-strategy model calibration
    by_strat = {}
    for strat in sorted({s.get("strategy_id") for s in signals if s.get("outcome")}):
        pairs = [(float(s["model_prob"]), 1 if s["won"] else 0)
                 for s in signals if s.get("strategy_id") == strat and s.get("outcome")
                 and s.get("model_prob") is not None]
        by_strat[strat] = _calibration_buckets(pairs)
    return {"model_prob": model, "market_prob": market, "by_strategy": by_strat}


def espn_estimator_replay(conn, game_finals: dict, cfg: Config,
                          espn_all_finals: list[dict] | None = None) -> dict:
    """Recompute estimators A/B/C for ESPN-final games from the CURRENT
    team_stats snapshot. LOOKAHEAD-CONTAMINATED (snapshot retrieved after
    the games, full-season totals): reported only as a sanity replay with
    the flag attached; stored-prob calibration above is the honest one.
    Market comparison uses the latest markets-table last_price per leg.
    """
    from .estimators import estimator_a, luck_zscore
    from .market_slate import estimator_b_winpct, simulate_margin_mc

    def ratings(team):
        row = conn.execute("SELECT * FROM team_stats WHERE team=? ORDER BY "
                           "retrieved_at DESC LIMIT 1", (team,)).fetchone()
        return dict(row) if row else None

    def home_wr(league):
        g = conn.execute("SELECT COUNT(*) n, SUM(CASE WHEN home_score>away_score "
                         "THEN 1 ELSE 0 END) hw FROM games WHERE league=? AND "
                         "status='final'", (league,)).fetchone()
        return (g["hw"] / g["n"]) if g and g["n"] >= 4 and g["hw"] is not None else 0.59

    scores = {"A": [], "B": [], "C": [], "blend_AB": [], "market_last": []}
    margins = []
    n_games = 0
    mkt_conn = conn
    # Replay EVERY ESPN final with usable (non-seed) ratings for both teams
    # (in practice the 25 NBA finals; NFL/NCAA teams have only seed rows).
    # Market comparison additionally needs a linked games row.
    gid_by_pair: dict[tuple, str] = {}
    for gid, fn in game_finals.items():
        gid_by_pair[(fn["date"], norm_team(fn["home_team"]),
                     norm_team(fn["away_team"]))] = gid
    replay_items = []
    _seen_pairs = set()
    for fn in (espn_all_finals or list(game_finals.values())):
        key = (fn["date"], norm_team(fn["home_team"]), norm_team(fn["away_team"]))
        if key in _seen_pairs:
            continue
        _seen_pairs.add(key)
        replay_items.append((gid_by_pair.get(key), fn))
    for gid, fn in replay_items:
        hr, ar = ratings(fn["home_team"]), ratings(fn["away_team"])
        if not hr or not ar or (hr.get("source") or "").startswith("SEED"):
            continue
        league = fn["league"]
        a = estimator_a(hr, ar, league, home_wr(league))
        sim = simulate_margin_mc(hr, ar, league, n_sims=4000, seed=cfg.rng_seed)
        b = estimator_b_winpct(hr, ar, sim["expected_home_margin"], league)
        c = estimator_c_winpct_logit(hr, ar, league, home_wr(league))
        y = fn["home_win"]
        scores["A"].append((a["home_win_prob"], y))
        scores["B"].append((float(b["p_team"]), y))
        scores["C"].append((c["home_win_prob"], y))
        scores["blend_AB"].append(((a["home_win_prob"] + float(b["p_team"])) / 2, y))
        if fn["home_score"] is not None and fn["away_score"] is not None:
            margins.append(abs(a["expected_home_margin"] - (fn["home_score"] - fn["away_score"])))
        # market: home leg last_price from markets via game_id
        row = mkt_conn.execute("SELECT last_price FROM markets WHERE game_id=? "
                               "AND side_team=? LIMIT 1",
                               (gid, fn["home_team"])).fetchone()
        if row and row[0] is not None and 0 < float(row[0]) < 1:
            scores["market_last"].append((float(row[0]), y))
        n_games += 1
    out = {"n_games": n_games, "lookahead_contaminated": True,
           "note": "team_stats snapshot post-dates these finals (Tier-B full-season); "
                   "replay measures estimator plumbing, NOT out-of-sample skill."}
    for k, pairs in scores.items():
        cal = _calibration_buckets(pairs)
        out[k] = {"n": cal["n"], "brier": cal["brier"], "logloss": cal["logloss"]}
    out["margin_mae_points_A"] = _money(statistics.mean(margins)) if margins else None
    return out


# --------------------------------------------------------------------------
# 6) price-time tick history: calibration + walk-forward backtest
# --------------------------------------------------------------------------

def _tick_price_usd(v) -> float | None:
    x = _f(v)
    if x is None:
        return None
    if x > 1.0:  # cents convention in some channels
        x = x / 100.0
    return x if 0.0 <= x <= 1.0 else None


def _strict_mid(bid, ask, last, channel) -> float | None:
    """Backtest-grade YES price (v5; see PRICE_TIME_SPEC_V5).

    ``usable_yes_price``'s dead-book fallback accepts ``last <= 1.0``
    INCLUSIVE -- post-settlement placeholders (bid 0 / ask 1 / last 1.0,
    present on BOTH legs of a game) and REST snapshot filler (last pinned
    at 1.0 for days) become "prices". v5: live two-sided book mid, else a
    genuine trade-channel (or REST-poll) last-trade strictly inside (0,1).
    NOTE: v2-v4 runs never actually applied this rule (a parallel-edit
    loss reverted the loader); their payloads are preserved superseded.
    """
    mid = live_book_mid(bid, ask)
    if mid is not None:
        return mid
    if channel in ("trade", None) and last is not None and 0.0 < float(last) < 1.0:
        return float(last)
    return None


def load_tick_histories(root: Path, conn, resolutions: dict) -> dict:
    """Per-resolved-ticker ticks merged from DB price_ticks + gz archive.
    Each tick: (ts, bid, ask, mid_strict, last, channel, src)."""
    hist: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT ticker,ts,yes_bid,yes_ask,yes_mid,last_price "
                          "FROM price_ticks"):
        if r["ticker"] not in resolutions:
            continue
        bid, ask, last = _f(r["yes_bid"]), _f(r["yes_ask"]), _f(r["last_price"])
        hist[r["ticker"]].append({"ts": float(r["ts"]), "bid": bid, "ask": ask,
                                  "mid": _strict_mid(bid, ask, last, None),
                                  "last": last, "channel": None, "src": "db_ticks"})
    gz = root / TICKS_GZ_ARCHIVE
    gz_rows = 0
    if gz.exists():
        with gzip.open(gz, "rt") as fh:
            for line in fh:
                gz_rows += 1
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                t = d.get("ticker")
                if t not in resolutions:
                    continue
                ts = _f(d.get("ts"))
                if ts is None:
                    continue
                bid = _tick_price_usd(d.get("yes_bid_dollars", d.get("yes_bid")))
                ask = _tick_price_usd(d.get("yes_ask_dollars", d.get("yes_ask")))
                last = _tick_price_usd(d.get("last_price_dollars", d.get("price_usd")))
                channel = d.get("channel")
                hist[t].append({"ts": ts, "bid": bid, "ask": ask,
                                "mid": _strict_mid(bid, ask, last, channel),
                                "last": last, "channel": channel, "src": "gz_archive"})
    for t in hist:
        hist[t].sort(key=lambda x: x["ts"])
    return {"histories": dict(hist), "gz_rows_scanned": gz_rows}


def _truncate_settled(ticks: list[dict]) -> list[dict]:
    """Drop the first settled-placeholder tick and everything after it.

    Placeholder rows (last pinned at 0.0/1.0 on a dead book) appear after
    settlement on polls that keep refreshing finalized markets; archive
    anchors (detection times) can lag the true close by hours, so an
    anchor-relative cutoff alone does NOT exclude them.
    """
    out = []
    for tk in ticks:
        last = tk.get("last")
        if last is not None and (last >= 0.999 or last <= 0.001):
            break
        out.append(tk)
    return out


# v2 freshness windows: a horizon price must come from a tick inside
# [anchor-h-window, anchor-h]. Sparse polls otherwise collapse T-24h and
# T-1h onto the same stale tick (v1 defect, momentum identically zero).
HORIZON_WINDOWS = {"T-24h": 21600, "T-6h": 21600, "T-1h": 7200, "T-15m": 3600}


def _tick_in_window(ticks: list[dict], lo: float, hi: float) -> dict | None:
    """Last usable-mid tick with lo <= ts <= hi (ticks pre-sorted by ts)."""
    ts_list = [x["ts"] for x in ticks]
    idx = bisect.bisect_right(ts_list, hi) - 1
    while idx >= 0 and ticks[idx]["ts"] >= lo:
        if ticks[idx].get("mid") is not None:
            return ticks[idx]
        idx -= 1
    return None


def _horizon_tick(ticks: list[dict], anchor: float, horizon: str) -> dict | None:
    secs = {"T-24h": 86400, "T-6h": 21600, "T-1h": 3600, "T-15m": 900}[horizon]
    return _tick_in_window(ticks, anchor - secs - HORIZON_WINDOWS[horizon],
                           anchor - secs)

# Frozen price-time spec (written by freeze_preregistration BEFORE test-half
# evaluation; see run_price_time_study).
PRICE_TIME_SPEC = {
    "session": SESSION,
    "family": "price-time level/momentum on Kalshi resolved tickers",
    "horizons_seconds": {"T-24h": 86400, "T-6h": 21600, "T-1h": 3600, "T-15m": 900},
    "anchor_rule": "db close_time if present else archive detected_at; ticks strictly after anchor-30s excluded",
    "execution": "YES at ask, NO at 1-bid; skip if relevant spread>0.12 or tick mid unusable",
    "fee": "taker 0.07*P*(1-P) per contract (unrounded expectation; order-level rounding in kalshi_fees)",
    "split": "walk-forward: train = earliest 50% of tickers by anchor, test = latest 50%; "
             "selection on train only, frozen selections scored on test",
    "baselines": ["ALWAYS_YES", "ALWAYS_NO", "FAVORITE", "UNDERDOG"],
    "level_grid": [{"band": [0.02, 0.20]}, {"band": [0.20, 0.40]},
                   {"band": [0.40, 0.60]}, {"band": [0.60, 0.80]},
                   {"band": [0.80, 0.98]}, {"band": [0.02, 0.98]}],
    "momentum_grid": [{"lookback": ["T-6h", "T-1h"], "threshold": 0.10, "mode": "follow"},
                      {"lookback": ["T-6h", "T-1h"], "threshold": 0.10, "mode": "fade"},
                      {"lookback": ["T-24h", "T-6h"], "threshold": 0.10, "mode": "follow"},
                      {"lookback": ["T-24h", "T-6h"], "threshold": 0.10, "mode": "fade"}],
    "selection_rule": "per family per horizon: max train ROI_net with train n_bets>=20; "
                      "no promotion on test-half results computed in this session",
}



# --- v2 measurement amendment (frozen AFTER v1 ran; v1 numbers are preserved
# in data/kalshi40_sh0c8e5cc2__payload__v1-superseded.json and labelled
# SUPERSEDED in reports. v1 defects, demonstrated on raw rows:
#  (a) usable_yes_price dead-book fallback accepts last<=1.0 inclusive, so
#      post-settlement placeholders (bid0/ask1/last1.0 on BOTH legs) and
#      REST snapshot filler (last pinned 1.0 for days) became "prices";
#  (b) archive anchors lag true close by hours -- placeholder ticks after
#      close but before detection leaked into T-15m/T-1h;
#  (c) sparse polls collapsed every horizon onto one stale tick.
# v2: strict live-book/trade-last mids (_strict_mid), settlement truncation
# (_truncate_settled), per-horizon freshness windows, per-horizon datasets.
# Because v1 test-half aggregates were observed before v2 was frozen, v2
# test-half scores are EXPLORATORY-confirmatory, not pristine holdout.
PRICE_TIME_SPEC_V2 = {
    "session": SESSION, "version": 2,
    "supersedes": "PREREG_KALSHI40_sh0c8e5cc2__v1.json (measurement defects a-c above)",
    "family": "price-time level/momentum on Kalshi resolved tickers",
    "horizons_seconds": {"T-24h": 86400, "T-6h": 21600, "T-1h": 3600, "T-15m": 900},
    "freshness_windows_seconds": {"T-24h": 21600, "T-6h": 21600, "T-1h": 7200, "T-15m": 3600},
    "price_rule": "live two-sided book mid; else trade-channel/REST last strictly in (0,1); "
                  "settled-placeholder truncation at last>=0.999 or <=0.001",
    "anchor_rule": "db close_time else archive detected_at; ticks > anchor-30s excluded",
    "execution": "YES at ask, NO at 1-bid; skip spread>0.12 or unusable tick",
    "fee": "taker 0.07*P*(1-P) per contract (unrounded expectation)",
    "split": "per-dataset walk-forward: train earliest 50% by anchor, test latest 50%; "
             "selection on train only",
    "baselines": ["ALWAYS_YES", "ALWAYS_NO", "FAVORITE", "UNDERDOG"],
    "level_grid": PRICE_TIME_SPEC["level_grid"],
    "momentum_grid": PRICE_TIME_SPEC["momentum_grid"],
    "selection_rule": "per family per horizon: max train ROI_net with train n_bets>=20",
    "honesty_note": "v1 test aggregates were seen before this freeze; treat v2 test "
                    "scores as exploratory. Prospective holdout still required for promotion.",
}


def freeze_preregistration_v2(root: Path) -> dict:
    path = root / "strategies" / "prereg" / f"PREREG_KALSHI40_{SESSION}__v2.json"
    blob = json.dumps(PRICE_TIME_SPEC_V2, indent=2, sort_keys=True).encode()
    sha = hashlib.sha256(blob).hexdigest()
    if path.exists():
        existing = hashlib.sha256(path.read_bytes()).hexdigest()
        if existing != sha:
            raise RuntimeError(f"preregistration v2 freeze conflict at {path}")
        return {"path": str(path), "sha256": sha, "already_frozen": True}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    path.with_suffix(".json.sha256").write_text(sha + "  " + path.name + "\n")
    return {"path": str(path), "sha256": sha, "already_frozen": False}



PRICE_TIME_SPEC_V3 = {
    **PRICE_TIME_SPEC_V2, "version": 3,
    "supersedes": "v2 (anchor defect only; price rule/windows unchanged from v2)",
    "anchor_rule_v3": "effective anchor = DB close_time when present; for archive-anchored "
                      "tickers, effective anchor = last genuine (strict-mid, pre-truncation) "
                      "tick ts. Archive detected_at lags true close by hours (poll sweeps), "
                      "which made v2 T-1h/T-15m windows fall entirely after settlement "
                      "(n=15/7). LGT-anchored horizons use only ticks <= LGT-h, so no "
                      "lookahead is introduced; anchor_lag_hours is reported per dataset.",
    "honesty_note": "v2 test aggregates were observed before this v3 freeze (T-24h n=57, "
                    "T-6h n=52 retained as valid-but-superseded). v3 remains "
                    "exploratory-confirmatory; prospective holdout still required.",
}


def freeze_preregistration_v3(root: Path) -> dict:
    path = root / "strategies" / "prereg" / f"PREREG_KALSHI40_{SESSION}__v3.json"
    blob = json.dumps(PRICE_TIME_SPEC_V3, indent=2, sort_keys=True).encode()
    sha = hashlib.sha256(blob).hexdigest()
    if path.exists():
        existing = hashlib.sha256(path.read_bytes()).hexdigest()
        if existing != sha:
            raise RuntimeError(f"preregistration v3 freeze conflict at {path}")
        return {"path": str(path), "sha256": sha, "already_frozen": True}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    path.with_suffix(".json.sha256").write_text(sha + "  " + path.name + "\n")
    return {"path": str(path), "sha256": sha, "already_frozen": False}



PRICE_TIME_SPEC_V4 = {
    **PRICE_TIME_SPEC_V3, "version": 4,
    "supersedes": "v3 (NO-side PnL sign bug in net_per_contract; measurement otherwise identical to v3)",
    "bugfix": "net_per_contract NO branch inverted side-win semantics; pinned by unit tests "
              "against net_binary_pnl for all four (side x outcome) combinations. All v1-v3 "
              "NO-side backtest figures are sign-flipped superseded artefacts.",
    "honesty_note": "v1-v3 test aggregates were observed before this freeze. v4 is a bugfix "
                    "rerun on the same frozen grids/splits, still exploratory-confirmatory.",
}


def freeze_preregistration_v4(root: Path) -> dict:
    path = root / "strategies" / "prereg" / f"PREREG_KALSHI40_{SESSION}__v4.json"
    blob = json.dumps(PRICE_TIME_SPEC_V4, indent=2, sort_keys=True).encode()
    sha = hashlib.sha256(blob).hexdigest()
    if path.exists():
        existing = hashlib.sha256(path.read_bytes()).hexdigest()
        if existing != sha:
            raise RuntimeError(f"preregistration v4 freeze conflict at {path}")
        return {"path": str(path), "sha256": sha, "already_frozen": True}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    path.with_suffix(".json.sha256").write_text(sha + "  " + path.name + "\n")
    return {"path": str(path), "sha256": sha, "already_frozen": False}



PRICE_TIME_SPEC_V5 = {
    **PRICE_TIME_SPEC_V4, "version": 5,
    "supersedes": "v4 (strict-mid loader was never actually applied in v2-v4 runs: a "
                  "parallel-edit loss reverted load_tick_histories to usable_yes_price "
                  "mids, while truncation/freshness/anchor fixes WERE active)",
    "price_rule_v5": "_strict_mid: live two-sided book mid; else trade-channel/REST last "
                     "strictly in (0,1); settled-placeholder truncation. Verified by "
                     "tests/test_kalshi40_sh0c8e5cc2.py::test_strict_mid_*.",
    "honesty_note": "v1-v4 test aggregates observed before this freeze. v5 is the first "
                    "run matching its own spec; still exploratory-confirmatory.",
}


def freeze_preregistration_v5(root: Path) -> dict:
    path = root / "strategies" / "prereg" / f"PREREG_KALSHI40_{SESSION}__v5.json"
    blob = json.dumps(PRICE_TIME_SPEC_V5, indent=2, sort_keys=True).encode()
    sha = hashlib.sha256(blob).hexdigest()
    if path.exists():
        existing = hashlib.sha256(path.read_bytes()).hexdigest()
        if existing != sha:
            raise RuntimeError(f"preregistration v5 freeze conflict at {path}")
        return {"path": str(path), "sha256": sha, "already_frozen": True}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    path.with_suffix(".json.sha256").write_text(sha + "  " + path.name + "\n")
    return {"path": str(path), "sha256": sha, "already_frozen": False}


def freeze_preregistration(root: Path) -> dict:
    """Write the frozen spec + sha256 sidecar. Idempotent: refuses to
    overwrite a DIFFERENT spec (that would rewrite history)."""
    path = root / "strategies" / "prereg" / f"PREREG_KALSHI40_{SESSION}__v1.json"
    blob = json.dumps(PRICE_TIME_SPEC, indent=2, sort_keys=True).encode()
    sha = hashlib.sha256(blob).hexdigest()
    if path.exists():
        existing = hashlib.sha256(path.read_bytes()).hexdigest()
        if existing != sha:
            raise RuntimeError(f"preregistration freeze conflict at {path}: "
                               "refusing to rewrite a frozen spec")
        return {"path": str(path), "sha256": sha, "already_frozen": True}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    path.with_suffix(".json.sha256").write_text(sha + "  " + path.name + "\n")
    return {"path": str(path), "sha256": sha, "already_frozen": False}


def _pt_bet(tick: dict, side: str, won_yes: bool) -> dict | None:
    """One executable 1-contract bet at a horizon tick. Returns net PnL."""
    bid, ask, mid = tick.get("bid"), tick.get("ask"), tick.get("mid")
    if mid is None:
        return None
    spread = (ask - bid) if (bid is not None and ask is not None and ask >= bid > 0) else None
    if side == "yes":
        if ask is None or not (0 < ask < 1):
            return None
        px = ask
        if spread is not None and spread > 0.12:
            return None
        won = won_yes
    else:
        if bid is None or not (0 < bid < 1):
            return None
        px = 1.0 - bid
        if spread is not None and spread > 0.12:
            return None
        won = not won_yes
    if not (0 < px < 1):
        return None
    return {"price": px, "net": net_per_contract(px, side, won),
            "gross": (1 - px) if won else -px, "won": won}


def _pt_eval(rows: list[dict], pick) -> dict:
    """rows: per-ticker feature dicts; pick(feats)->side|None."""
    pnls, stakes, wins = [], [], 0
    for r in rows:
        side = pick(r["feats"])
        if side is None:
            continue
        bet = _pt_bet(r["tick"], side, r["won_yes"])
        if bet is None:
            continue
        pnls.append(bet["net"]); stakes.append(bet["price"])
        wins += 1 if bet["won"] else 0
    stake = sum(stakes)
    return {"n_bets": len(pnls), "win_rate": _money(wins / len(pnls)) if pnls else None,
            "net_usd": _money(sum(pnls)), "stake_usd": _money(stake),
            "roi_net": _money(sum(pnls) / stake) if stake else None,
            "max_drawdown_usd": _money(_max_drawdown(pnls))}


def run_price_time_study(root: Path, conn, resolutions: dict) -> dict:
    """v2 measurement: freeze spec -> per-horizon datasets (freshness-window
    strict ticks, settlement-truncated) -> train-select -> test-score.
    Preregistration v2 is hash-frozen BEFORE any v2 test scoring."""
    prereg = freeze_preregistration_v5(root)
    tick_data = load_tick_histories(root, conn, resolutions)
    histories = tick_data["histories"]
    horizons = ["T-24h", "T-6h", "T-1h", "T-15m"]

    # per-horizon datasets
    by_horizon: dict[str, list[dict]] = {h: [] for h in horizons}
    momentum_sets: dict[tuple, list[dict]] = {("T-24h", "T-6h"): [], ("T-6h", "T-1h"): []}
    n_truncated = 0
    for ticker, res in resolutions.items():
        ticks = histories.get(ticker)
        anchor = res.get("anchor_ts")
        if not ticks or anchor is None:
            continue
        ticks = _truncate_settled([x for x in ticks if x["ts"] <= anchor - 30])
        if not ticks:
            continue
        # v3 effective anchor: archive detection lags close by hours; the
        # last genuine tick is the last observable pre-settlement moment.
        genuine = [x for x in ticks if x.get("mid") is not None]
        if res["anchor_kind"] != "db_close_time" and genuine:
            anchor = genuine[-1]["ts"]
        base = {"ticker": ticker, "category": res["category"], "anchor_ts": anchor,
                "anchor_kind": res["anchor_kind"], "won_yes": res["result"] == "yes"}
        hticks = {}
        for h in horizons:
            tk = _horizon_tick(ticks, anchor, h)
            if tk is not None:
                hticks[h] = tk
                by_horizon[h].append({**base, "tick": tk, "feats": {h: tk}})
        for pair in momentum_sets:
            a, b = pair
            if a in hticks and b in hticks and hticks[b]["ts"] > hticks[a]["ts"]:
                momentum_sets[pair].append({**base, "tick": hticks[b],
                                            "feats": {a: hticks[a], b: hticks[b]}})

    def split(rows):
        rows = sorted(rows, key=lambda r: r["anchor_ts"])
        k = len(rows) // 2
        return rows[:k], rows[k:]

    # calibration per horizon (descriptive; its own n per horizon)
    calibration = {}
    for h in horizons:
        pairs = [(r["tick"]["mid"], 1 if r["won_yes"] else 0) for r in by_horizon[h]]
        cal = _calibration_buckets(pairs)
        calibration[h] = {"n": cal["n"], "brier": cal["brier"],
                          "logloss": cal["logloss"], "ece": cal["ece"],
                          "buckets": cal["buckets"]}
    by_cat = {}
    for cat in sorted({r["category"] for r in by_horizon["T-1h"]}):
        pairs = [(r["tick"]["mid"], 1 if r["won_yes"] else 0)
                 for r in by_horizon["T-1h"] if r["category"] == cat]
        cal = _calibration_buckets(pairs)
        by_cat[cat] = {"n": cal["n"], "brier": cal["brier"], "logloss": cal["logloss"]}

    def pick_for(strategy: dict, horizon: str):
        kind = strategy["kind"]
        if kind == "baseline":
            name = strategy["name"]
            def f(feats, name=name, horizon=horizon):
                p = feats[horizon]["mid"]
                if name == "ALWAYS_YES":
                    return "yes"
                if name == "ALWAYS_NO":
                    return "no"
                if name == "FAVORITE":
                    return "yes" if p >= 0.5 else "no"
                return "no" if p >= 0.5 else "yes"
            return f
        if kind == "level":
            lo, hi = strategy["band"]
            def f(feats, lo=lo, hi=hi, horizon=horizon):
                p = feats[horizon]["mid"]
                return "yes" if lo <= p < hi else None
            return f
        a, b = strategy["lookback"]
        thr, mode = strategy["threshold"], strategy["mode"]
        def f(feats, a=a, b=b, thr=thr, mode=mode):
            move = feats[b]["mid"] - feats[a]["mid"]
            if abs(move) < thr:
                return None
            follow = move > 0
            if mode == "fade":
                follow = not follow
            return "yes" if follow else "no"
        return f

    families = {
        "baseline": [{"kind": "baseline", "name": n} for n in PRICE_TIME_SPEC_V2["baselines"]],
        "level": [{"kind": "level", **g} for g in PRICE_TIME_SPEC_V2["level_grid"]],
    }

    def label(st, fam):
        if fam == "baseline":
            return st["name"]
        if fam == "level":
            return f"band{st['band']}"
        return f"{st['lookback']} {st['mode']}@{st['threshold']}"

    results: dict[str, dict] = {}
    selections: dict[str, dict] = {}
    dataset_sizes = {}
    for h in horizons:
        train, test = split(by_horizon[h])
        dataset_sizes[h] = {"n": len(by_horizon[h]), "n_train": len(train), "n_test": len(test)}
        results[h] = {}
        selections[h] = {}
        for fam, strats in families.items():
            results[h][fam] = []
            best = None
            for st in strats:
                tr = _pt_eval(train, pick_for(st, h))
                te = _pt_eval(test, pick_for(st, h))
                results[h][fam].append({"label": label(st, fam), "train": tr, "test": te})
                if fam != "baseline" and tr["n_bets"] >= 20 and tr["roi_net"] is not None:
                    if best is None or tr["roi_net"] > best[0]:
                        best = (tr["roi_net"], label(st, fam), te)
            if best:
                selections[h][fam] = {"train_selected": best[1], "train_roi": best[0],
                                      "test": best[2]}
    # momentum on pair datasets (execution at the later horizon tick)
    results["momentum"] = {}
    selections["momentum"] = {}
    for pair, rows in momentum_sets.items():
        train, test = split(rows)
        a, b = pair
        key = f"{a}->{b}"
        results["momentum"][key] = {"n": len(rows), "n_train": len(train), "n_test": len(test)}
        best = None
        for g in PRICE_TIME_SPEC_V2["momentum_grid"]:
            if tuple(g["lookback"]) != pair:
                continue
            st = {"kind": "momentum", **g}
            tr = _pt_eval(train, pick_for(st, b))
            te = _pt_eval(test, pick_for(st, b))
            results["momentum"][key].setdefault("strategies", []).append(
                {"label": label(st, "momentum"), "train": tr, "test": te})
            if tr["n_bets"] >= 20 and tr["roi_net"] is not None:
                if best is None or tr["roi_net"] > best[0]:
                    best = (tr["roi_net"], label(st, "momentum"), te)
        if best:
            selections["momentum"][key] = {"train_selected": best[1],
                                           "train_roi": best[0], "test": best[2]}
    dataset_sizes["momentum"] = {f"{a}->{b}": {"n": len(r)} for (a, b), r in momentum_sets.items()}
    # jump continuation on the T-6h->T-1h pair set
    cont = tot = 0
    for r in momentum_sets[("T-6h", "T-1h")]:
        move = r["feats"]["T-1h"]["mid"] - r["feats"]["T-6h"]["mid"]
        if abs(move) >= 0.10:
            tot += 1
            if (move > 0) == r["won_yes"]:
                cont += 1
    t1 = by_horizon["T-1h"]
    return {
        "measurement_version": 5,
        "preregistration": prereg,
        "preregistration_v1": "superseded (see v2 spec defects a-c); v1 payload preserved",
        "n_resolved_tickers": len(resolutions),
        "n_with_ticks": len(histories),
        "dataset_sizes": dataset_sizes,
        "calibration_by_horizon": calibration,
        "calibration_T1h_by_category": by_cat,
        "results": results, "selections": selections,
        "jump_continuation_T6h_T1h": {"n_jumps_ge_10c": tot,
                                     "continuation_rate": _money(cont / tot) if tot else None},
        "gz_rows_scanned": tick_data["gz_rows_scanned"],
        "category_mix_T1h": dict(Counter(r["category"] for r in t1)),
    }


def slate_rerun(conn, resolutions: dict, game_finals: dict, cfg: Config) -> dict:
    """Re-simulate every unresolved two-leg slate game in markets with
    current team_stats: estimators A (margin MC), B (winpct logistic),
    C (Pythagorean logit at neutral venue), market asks, EV, tiers.
    No orders; hypothetical injury swings on the newest real injury rows
    are reported as margin-shift sensitivities only."""
    from .market_slate import estimator_b_winpct, simulate_margin_mc

    def ratings(team):
        row = conn.execute("SELECT * FROM team_stats WHERE team=? ORDER BY "
                           "retrieved_at DESC LIMIT 1", (team,)).fetchone()
        return dict(row) if row else None

    events: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT ticker,event_ticker,title,yes_bid,yes_ask,"
                          "last_price,side_team,close_time,open_interest,league "
                          "FROM markets WHERE event_ticker IS NOT NULL "
                          "AND event_ticker LIKE 'KXNBAGAME-%'"):
        events[r["event_ticker"]].append(dict(r))

    rows = []
    for ev, legs in sorted(events.items()):
        if len(legs) != 2 or any(l["ticker"] in resolutions for l in legs):
            continue
        legs.sort(key=lambda l: l["ticker"])
        for leg in legs:
            team, opp = leg.get("side_team"), (legs[1] if leg is legs[0] else legs[0]).get("side_team")
            if not team or not opp:
                continue
            hr, ar = ratings(team), ratings(opp)
            if not hr or not ar:
                continue
            ask = _f(leg.get("yes_ask"))
            bid = _f(leg.get("yes_bid"))
            usable, src = usable_yes_price(bid, ask, None, _f(leg.get("last_price")))
            sim = simulate_margin_mc(hr, ar, "NBA", n_sims=6000, seed=cfg.rng_seed)
            p_a = sim["p_home_model"]
            p_b = float(estimator_b_winpct(hr, ar, sim["expected_home_margin"], "NBA")["p_team"])
            c_neutral = estimator_c_winpct_logit(hr, ar, "NBA", 0.5)
            p_c = c_neutral["home_win_prob"]
            p_model = (p_a + p_b + p_c) / 3.0
            dis = max(p_a, p_b, p_c) - min(p_a, p_b, p_c)
            rec = {"event": ev, "ticker": leg["ticker"], "team": team, "opp": opp,
                   "estA": _money(p_a), "estB": _money(p_b), "estC_neutral": _money(p_c),
                   "p_model_3way": _money(p_model), "disagreement_3way": _money(dis),
                   "ask": ask, "bid": bid, "usable_mid": usable, "price_source": src,
                   "close_time": leg.get("close_time"),
                   "open_interest": leg.get("open_interest")}
            if ask is not None and 0 < ask < 1:
                evc = ev_per_contract(p_model, ask, cfg.fee_rate)
                tier = confidence_tier_units(p_final=p_model, price_usd=ask,
                                             disagreement=dis, ev_usd=evc, cfg=cfg)
                rec["ev_per_contract_vs_ask"] = _money(evc)
                rec["tier_units_now"] = tier["units"]
                rec["edge_vs_ask"] = _money(p_model - ask)
            rows.append(rec)
    rows.sort(key=lambda r: -(r.get("ev_per_contract_vs_ask") or -9))
    return {"n_legs_evaluated": len(rows), "rows": rows[:40],
            "note": "Neutral-venue slate convention (HCA=0 / C at 0.5 home rate); "
                    "ratings = latest team_stats snapshot (Tier-B full-season ESPN, "
                    "games_played=82 semantics flagged L25); NO orders placed (offline)."}


# --------------------------------------------------------------------------
# 8) duplicate-event exposure audit (trades 12/18/19 pattern)
# --------------------------------------------------------------------------

def duplicate_event_audit(conn) -> dict:
    """Open trades grouped by event: >1 open trade per event = the exact
    failure mode of trades 12/18/19 (same MIA-DAL event, three orders)."""
    rows = [dict(r) for r in conn.execute(
        "SELECT t.id,t.ticker,t.side,t.status,t.contracts,t.price_usd,t.strategy_id,"
        "m.event_ticker FROM trades t LEFT JOIN markets m ON m.ticker=t.ticker "
        "WHERE t.status IN ('executed','resting','placed_local','open') "
        "ORDER BY m.event_ticker,t.id")]
    by_event: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        key = r["event_ticker"] or r["ticker"].rsplit("-", 1)[0]
        by_event[key].append(r)
    violations = {k: v for k, v in by_event.items() if len(v) > 1}
    same_ticker = [r for r in rows if sum(1 for x in rows if x["ticker"] == r["ticker"]) > 1]
    return {"open_trades": len(rows), "events_with_open": len(by_event),
            "multi_trade_events": {k: v for k, v in violations.items()},
            "same_ticker_duplicates": same_ticker}


# --------------------------------------------------------------------------
# 9) assemble + reports
# --------------------------------------------------------------------------

def run_analysis(db_path, root: Path) -> dict:
    import sqlite3
    cfg = Config()
    root = Path(root)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row

    union = load_union_resolutions(db_path, root)
    espn = load_espn_finals(root)
    game_finals = link_games_to_finals(conn, espn["finals"])
    # Cross-check pair_pm2d links: ESPN winner vs Kalshi resolved YES leg.
    _agree = {"checked": 0, "agree": 0, "disagree": 0, "details": []}
    for _gid, _fn in game_finals.items():
        _legs = [dict(x) for x in conn.execute(
            "SELECT ticker,side_team FROM markets WHERE game_id=?", (_gid,))]
        _kalshi_winner = None
        for _leg in _legs:
            _res = union["resolutions"].get(_leg["ticker"])
            if _res and _res["result"] == "yes" and _leg.get("side_team"):
                _kalshi_winner = _leg["side_team"]
        if _kalshi_winner and _fn.get("home_win") is not None:
            _agree["checked"] += 1
            _espn_winner = _fn["home_team"] if _fn["home_win"] else _fn["away_team"]
            _ok = norm_team(_espn_winner) == norm_team(_kalshi_winner)
            _agree["agree" if _ok else "disagree"] += 1
            _agree["details"].append({"game_id": _gid, "link_kind": _fn.get("link_kind"),
                                      "espn_winner": _espn_winner,
                                      "kalshi_winner": _kalshi_winner, "agree": _ok})
    trades = settle_trades(conn, union["resolutions"], game_finals)
    signals = load_signal_outcomes(conn, union["resolutions"], game_finals, cfg)
    tournament = gate_tournament_real(signals)
    sig_cal = signal_calibration(signals)
    est_replay = espn_estimator_replay(conn, game_finals, cfg, espn["finals"])
    pt = run_price_time_study(root, conn, union["resolutions"])
    slate = slate_rerun(conn, union["resolutions"], game_finals, cfg)
    dup_audit = duplicate_event_audit(conn)
    conn.close()

    market_counts = dict(Counter(
        (r["category"] if isinstance(r, dict) else r[0]) for r in union["resolutions"].values())) \
        if False else dict(Counter(v["category"] for v in union["resolutions"].values()))
    payload = {
        "session": SESSION, "generated_at": time.time(),
        "generated_at_iso": datetime.now(timezone.utc).isoformat(),
        "demo_only": True, "network_used": False,
        "resolutions_union": {"db_rows": union["db_rows"],
                              "archive_rows": union["archive_rows"],
                              "union_rows": union["union_rows"],
                              "conflicts": union["conflicts"],
                              "by_category": market_counts,
                              "by_result": dict(Counter(v["result"] for v in union["resolutions"].values()))},
        "espn_finals": {"files": espn["files"], "n_finals": len(espn["finals"]),
                        "linked_games": len(game_finals),
                        "link_kinds": dict(Counter(f.get("link_kind") for f in game_finals.values())),
                        "kalshi_agreement": _agree,
                        "by_league": dict(Counter(f["league"] for f in espn["finals"]))},
        "trades_settlement": trades,
        "tournament_realized": tournament,
        "signal_calibration": sig_cal,
        "estimator_replay_lookahead_flagged": est_replay,
        "price_time_study": pt,
        "slate_rerun": slate,
        "duplicate_event_audit": dup_audit,
        "signals_with_outcomes": [
            {"id": s["id"], "ticker": s.get("ticker"), "strategy_id": s.get("strategy_id"),
             "decision": s.get("decision"), "side": s.get("side"),
             "model_prob": s.get("model_prob"), "price_usd": s.get("price_usd"),
             "outcome": s.get("outcome"), "won": s.get("won"),
             "net_per_contract": s.get("net_per_contract"),
             "cf_net_usd": s.get("cf_net_usd"), "cf_stake_usd": s.get("cf_stake_usd"),
             "gates_passed": sum(1 for v in (s.get("gates") or {}).values() if v),
             "provenance": s.get("provenance")}
            for s in signals if s.get("outcome")],
    }
    return payload


def _fmt(x, nd=3):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def render_trade_analysis(p: dict) -> str:
    ru, es = p["resolutions_union"], p["espn_finals"]
    ts = p["trades_settlement"]
    tn = p["tournament_realized"]
    sc, er = p["signal_calibration"], p["estimator_replay_lookahead_flagged"]
    pt, sl, da = p["price_time_study"], p["slate_rerun"], p["duplicate_event_audit"]
    L = []
    L.append(f"# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 session {SESSION}")
    L.append("")
    L.append(f"_Generated {p['generated_at_iso']} by `savehumanity/kalshi40_0c8e5cc2.py` "
             f"(read-only on DB, demo-only, no network). GitHub claim #298._")
    L.append("")
    L.append("## Headline findings (all figures realized, not model-implied)")
    L.append("")
    em = tn["emitting"]
    L.append(f"1. **Resolutions union unlocks real settlement.** DB rows {ru['db_rows']} + "
             f"archive rows {ru['archive_rows']} are disjoint → **{ru['union_rows']} verified "
             f"outcomes**, conflicts: {len(ru['conflicts'])}. Result mix: {ru['by_result']}.")
    L.append(f"2. **Trades realized (fee-adjusted): {ts['n_realized']} trades, "
             f"net ${ts['realized_net_usd']:.2f} on stake ${ts['realized_stake_usd']:.2f} "
             f"(ROI {_fmt(ts['realized_roi_net'],2)}).** Closed trades keep stored exit PnL "
             f"minus estimated taker fees; executed+resolved trades are held-to-settlement "
             f"at Kalshi/ESPN verified outcomes; resting trades excluded (unfilled).")
    L.append(f"3. **Emitting guards on real outcomes:** CURRENT-GUARDS replica config (v2 hard set incl. AGREEMENT, px>=0.10 -- stricter than the v1 guards the Dec25-27 BETs actually passed under) "
             f"(k>=8, hard prov+risk+agree, EV>=0.03, dis<=0.15, px>=0.10) would have taken "
             f"**n={em['n']}** outcome-known signals: win rate {_fmt(em['win_rate'],2)}, "
             f"net ${em['net_usd']:.2f}, ROI {_fmt(em['roi_net'],2)} "
             f"(train n={em['train_n']} ROI {_fmt(em['train_roi'],2)}; "
             f"test n={em['test_n']} ROI {_fmt(em['test_roi'],2)}). "
             f"Bootstrap ROI 95% CI [{_fmt(em['bootstrap']['ci_low'],2)}, "
             f"{_fmt(em['bootstrap']['ci_high'],2)}], P(ROI>0)={_fmt(em['bootstrap']['p_roi_gt_0'],2)}.")
    L.append(f"4. **Gate-count sweep at emitting thresholds (real outcomes):**")
    for k, v in tn["k_sweep_at_emitting_thresholds"].items():
        L.append(f"   - k>={k}: n={v['n']}, win {_fmt(v['win_rate'],2)}, net ${v['net_usd']:.2f}, ROI {_fmt(v['roi_net'],2)}")
    L.append(f"5. **Walk-forward stable configs: {tn['n_eligible']} of {tn['configs_tested']} "
             f"tested** (both halves ROI>0, n>=5 each). Top test-half ROI configs are in the "
             f"leaderboard; none is promoted to emitting on this evidence alone "
             f"(selection across {tn['configs_tested']} configs inflates test ROI; "
             f"require a fresh prospective holdout).")
    _ds = pt.get("dataset_sizes", {})
    _t1 = _ds.get("T-1h", {})
    L.append(f"6. **Price-time walk-forward (v5 measurement; v1-v4 superseded):** per-horizon datasets "
             f"T-24h n={_ds.get('T-24h',{}).get('n')}, T-6h n={_ds.get('T-6h',{}).get('n')}, "
             f"T-1h n={_t1.get('n')} (train {_t1.get('n_train')} / test {_t1.get('n_test')}), "
             f"T-15m n={_ds.get('T-15m',{}).get('n')}. Frozen selections: " +
             ("; ".join(f"{h}/{fam} → {s['train_selected']} (train ROI {_fmt(s['train_roi'],2)}, "
                        f"test ROI {_fmt(s['test']['roi_net'],2)}, test n={s['test']['n_bets']})"
                        for h, fams in pt["selections"].items() for fam, s in fams.items()) or "none met n>=20 train") +
             ". v5 test scores are exploratory-confirmatory (v1-v4 aggregates were seen before the v5 freeze; v1-v3 NO-side figures were sign-flipped by a net_per_contract bug, v2-v4 used non-strict mids -- all superseded).")
    L.append(f"7. **Market calibration at T-1h:** n={pt['calibration_by_horizon'].get('T-1h',{}).get('n')}, "
             f"Brier {_fmt(pt['calibration_by_horizon'].get('T-1h',{}).get('brier'))}, "
             f"logloss {_fmt(pt['calibration_by_horizon'].get('T-1h',{}).get('logloss'))}, "
             f"ECE {_fmt(pt['calibration_by_horizon'].get('T-1h',{}).get('ece'))}. "
             f"Jump continuation (|Δ|>=0.10 T-6h→T-1h): "
             f"{pt['jump_continuation_T6h_T1h']['continuation_rate']} of n={pt['jump_continuation_T6h_T1h']['n_jumps_ge_10c']}.")
    L.append(f"8. **Stored model_prob calibration:** n={sc['model_prob']['n']}, "
             f"Brier {_fmt(sc['model_prob']['brier'])}, logloss {_fmt(sc['model_prob']['logloss'])}, "
             f"ECE {_fmt(sc['model_prob']['ece'])} (market_prob comparator: n={sc['market_prob']['n']}, "
             f"Brier {_fmt(sc['market_prob']['brier'])}, logloss {_fmt(sc['market_prob']['logloss'])}).")
    L.append(f"9. **Duplicate-event exposure (open):** {da['open_trades']} open trades over "
             f"{da['events_with_open']} events; multi-trade events: "
             f"{list(da['multi_trade_events'].keys()) or 'none'}. "
             f"(Historical trades 12/18/19 same-event triple is fixed in code this session; "
             f"see SUGGESTIONS.)")
    L.append("")
    L.append("## Trade-by-trade realized settlement")
    L.append("")
    L.append("| # | Ticker | Side | Px | C | Status | Outcome | Won | Hold net $ | Stored PnL $ | Class |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for t in ts["trades"]:
        L.append(f"| {t['trade_id']} | {t['ticker']} | {t['side']} | {_fmt(t['price'])} | "
                 f"{t['contracts']} | {t['status']} | {t['outcome'] or '—'} | "
                 f"{t.get('won')} | {_fmt(t.get('hold_net_usd'))} | {_fmt(t['stored_pnl_usd'])} | "
                 f"{t['realized_class']} |")
    L.append("")
    L.append("## Strategy realized performance (stored BETs, outcome-known signals)")
    L.append("")
    L.append("| Strategy | n outcomes | stored bets | win rate | net $ | ROI | model mean | realized YES rate |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in tn["by_strategy"]:
        L.append(f"| {r['strategy_id']} | {r['n_outcome_signals']} | {r['n_stored_bets']} | "
                 f"{_fmt(r['stored_bet_win_rate'],2)} | {r['stored_bet_net_usd']:.2f} | "
                 f"{_fmt(r['stored_bet_roi_net'],2)} | {_fmt(r['mean_model_prob'])} | {_fmt(r['realized_yes_rate'],2)} |")
    L.append("")
    L.append("## Gate tournament (top walk-forward-eligible, by test-half ROI)")
    L.append("")
    if tn["top_eligible"]:
        L.append("| Config | n | win | net $ | ROI | train ROI | test ROI | boot CI | P(>0) | maxDD |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for r in tn["top_eligible"][:15]:
            b = r["bootstrap"]
            L.append(f"| {r['config']['name']} | {r['n']} | {_fmt(r['win_rate'],2)} | "
                     f"{r['net_usd']:.2f} | {_fmt(r['roi_net'],2)} | {_fmt(r['train_roi'],2)} | "
                     f"{_fmt(r['test_roi'],2)} | [{_fmt(b['ci_low'],2)},{_fmt(b['ci_high'],2)}] | "
                     f"{_fmt(b['p_roi_gt_0'],2)} | {r['max_drawdown_usd']:.2f} |")
    else:
        L.append("_No configuration satisfied the walk-forward stability rule "
                 "(both halves ROI>0 with n>=5). That is a result, not an error: "
                 "with outcome-known n=" + str(tn["n_with_outcomes"]) + " the data cannot "
                 "yet certify any gate configuration as profitable out-of-sample._")
    L.append("")
    L.append("## Market calibration by horizon (usable mid vs verified outcome)")
    L.append("")
    L.append("| Horizon | n | Brier | Logloss | ECE |")
    L.append("|---|---|---|---|---|")
    for h, v in pt["calibration_by_horizon"].items():
        L.append(f"| {h} | {v['n']} | {_fmt(v['brier'])} | {_fmt(v['logloss'])} | {_fmt(v['ece'])} |")
    L.append("")
    L.append("By category at T-1h:")
    for cat, v in sorted(pt["calibration_T1h_by_category"].items(), key=lambda kv: -kv[1]["n"]):
        L.append(f"- {cat}: n={v['n']}, Brier {_fmt(v['brier'])}, logloss {_fmt(v['logloss'])}")
    L.append("")
    L.append("## Estimator replay on ESPN finals (LOOKAHEAD-FLAGGED)")
    L.append("")
    L.append(f"_{er['note']} n_games={er['n_games']}. "
             f"A Brier {_fmt(er['A']['brier'])} / logloss {_fmt(er['A']['logloss'])}; "
             f"B {_fmt(er['B']['brier'])} / {_fmt(er['B']['logloss'])}; "
             f"C {_fmt(er['C']['brier'])} / {_fmt(er['C']['logloss'])}; "
             f"blendAB {_fmt(er['blend_AB']['brier'])} / {_fmt(er['blend_AB']['logloss'])}; "
             f"market_last {_fmt(er['market_last']['brier'])} / {_fmt(er['market_last']['logloss'])} "
             f"(n={er['market_last']['n']}); margin MAE (A) {_fmt(er['margin_mae_points_A'],1)} pts._")
    L.append("")
    L.append("## Price-time study (frozen preregistration, walk-forward)")
    L.append("")
    L.append(f"- Preregistration: `{pt['preregistration']['path']}` sha256 `{pt['preregistration']['sha256'][:16]}…` "
             f"(frozen before test-half scoring; already_frozen={pt['preregistration']['already_frozen']})")
    L.append(f"- Dataset sizes (v2, per-horizon freshness windows): {pt.get('dataset_sizes')} "
             f"of {pt['n_resolved_tickers']} resolved / {pt['n_with_ticks']} with any ticks "
             f"({pt['gz_rows_scanned']} gz rows scanned). T-1h mix: {pt.get('category_mix_T1h')}")
    L.append("- **v1 measurement SUPERSEDED** (payload/report `__v1-superseded` preserved): "
             "dead-book last=1.0 placeholders and post-settlement rows poisoned v1 horizons "
             "(v1 T-1h Brier 0.411 / logloss 6.978 was a measurement artefact, both legs "
             "of a game simultaneously 'priced' 1.0). Do not cite v1 price-time numbers.")
    for h in pt["results"]:
        if h == "momentum":
            L.append("### Momentum (pair datasets, execution at later horizon)")
            for pair, blk in pt["results"]["momentum"].items():
                L.append(f"- {pair}: n={blk['n']} (train {blk['n_train']} / test {blk['n_test']})")
                for r in blk.get("strategies", []):
                    tr, te = r["train"], r["test"]
                    L.append(f"  - {r['label']}: train n={tr['n_bets']} ROI {_fmt(tr['roi_net'],2)} "
                             f"| test n={te['n_bets']} ROI {_fmt(te['roi_net'],2)} net ${te['net_usd']:.2f}")
            continue
        L.append(f"### Horizon {h}")
        for fam, rows in pt["results"][h].items():
            for r in rows:
                tr, te = r["train"], r["test"]
                L.append(f"- [{fam}] {r['label']}: train n={tr['n_bets']} ROI {_fmt(tr['roi_net'],2)} "
                         f"| test n={te['n_bets']} ROI {_fmt(te['roi_net'],2)} net ${te['net_usd']:.2f}")
    L.append("")
    L.append("## Rejected-opportunity analysis")
    L.append("")
    L.append(f"Outcome-known REJECT signals: "
             f"{sum(1 for s in p['signals_with_outcomes'] if s['decision'] != 'BET')} of "
             f"{len(p['signals_with_outcomes'])}. Their counterfactual net at ladder stakes "
             f"is inside the tournament (looser k rows) — the k-sweep above is exactly the "
             f"rejected-opportunity curve: k=3 admits the most rejected signals; compare its "
             f"realized ROI row before loosening any emitting guard.")
    L.append("")
    L.append("## Correlations & lessons")
    L.append("")
    L.append("- The two resolution sources disagree with NOTHING (0 conflicts on 0 overlap): "
             "they are complementary polls, so neither alone was complete. Ingest must union "
             "poll archives, not only the live DB sweep.")
    L.append("- Dead-book quotes dominate raw mids (markets table: 35,899/37,472 mids NULL; "
             "bid0/ask0 28,268). Any price statistic computed on stored `yes_mid` without "
             "`usable_yes_price` is fiction; this session recomputed everywhere.")
    L.append("- Simulations table holds only seed games (56 rows / 4 games): slate MC was "
             "never persisted (cf. #277/#296). Stored `signals.model_prob` + gates are the "
             "auditable record; calibration uses those, not recomputation.")
    L.append("- ESPN feeds carried 50 hashed finals for days while `games.verified=0`: "
             "the linker, not the data, was the bottleneck. Linking by (date, team-pair) "
             "is robust to club-code variants (GS/GSW) that ticker parsing is not.")
    L.append("")
    L.append("## Limitations carried (do not over-read)")
    L.append("")
    L.append("- Archive resolution anchors are poll-detection times, lagging true close by "
             "minutes-to-hours; T-15m features for archive-anchored tickers may sit closer "
             "to settlement than labelled. T-24h/T-6h/T-1h are far less sensitive.")
    L.append("- Measurement versions: v1 (dead-book last=1.0 placeholders) and v2 (archive "
             "anchors after settlement) and v3 (NO-side PnL sign flip in net_per_contract) "
             "are SUPERSEDED; payloads preserved as __v1-superseded/__v3-superseded. Only v4 "
             "numbers in this report may be cited. The sign bug was caught by unit tests "
             "pinning net_per_contract against net_binary_pnl (all 4 side x outcome combos).")
    L.append("- Price-time verdict (v4): every baseline and every train-selected level band "
             "loses after spread+fees in test half; >=10c momentum continuation is 9/10 jumps "
             "but only 8 executable follow bets in-sample -- a hypothesis for prospective "
             "collection, NOT a strategy. Demo-market prices are overconfident at 0.6-0.9 "
             "(T-1h bucket freq 0.43/0.54/0.29 vs mean_p 0.63/0.76/0.85).")
    L.append("- Counterfactual REJECT stakes assume the signal-time ask was executable for "
             "the full ladder size; no queue/impact model. Directionally honest, not fills.")
    L.append("- Multiple-comparison inflation: 864 tournament configs + price-time grid on "
             "n=" + str(tn["n_with_outcomes"]) + "/" + str(pt.get("dataset_sizes", {}).get("T-1h", {}).get("n")) + " outcomes; "
             "top rows are hypotheses for a prospective holdout, never promotions.")
    L.append("- Sandbox egress reaches only GitHub/PyPI: no live Kalshi/ESPN refresh this "
             "session (HTTP 000 probes). Live cycle remains the Actions workflow's job.")
    L.append("")
    return "\n".join(L) + "\n"


def render_leaderboard(p: dict) -> str:
    tn = p["tournament_realized"]
    em = tn["emitting"]
    L = [f"# STRATEGY LEADERBOARD — realized-outcome edition ({SESSION})", "",
         "_Ranked on VERIFIED outcomes (Kalshi resolutions union + ESPN finals), "
         "fee-adjusted, 1-unit ladder stakes. Model-implied rows from prior sessions "
         "are superseded for outcome-known signals._", "",
         f"Outcome-known signals: {tn['n_with_outcomes']}/{tn['n_signals_total']}. "
         f"Configs tested: {tn['configs_tested']}. Walk-forward eligible: {tn['n_eligible']}.", "",
         "## Emitting configuration (replica, realized)", "",
         f"- {em['config']['name']}: n={em['n']}, win {_fmt(em['win_rate'],2)}, "
         f"net ${em['net_usd']:.2f} on stake ${em['stake_usd']:.2f}, ROI {_fmt(em['roi_net'],2)}, "
         f"maxDD ${em['max_drawdown_usd']:.2f}, bootstrap CI "
         f"[{_fmt(em['bootstrap']['ci_low'],2)}, {_fmt(em['bootstrap']['ci_high'],2)}], "
         f"P(ROI>0)={_fmt(em['bootstrap']['p_roi_gt_0'],2)}.", "",
         "## Gate-count sweep at emitting thresholds", "",
         "| k>= | n | win | net $ | ROI |", "|---|---|---|---|---|"]
    for k, v in tn["k_sweep_at_emitting_thresholds"].items():
        L.append(f"| {k} | {v['n']} | {_fmt(v['win_rate'],2)} | {v['net_usd']:.2f} | {_fmt(v['roi_net'],2)} |")
    L.append("")
    L.append("## Top eligible (both-half positive, ranked by test ROI)")
    L.append("")
    if tn["top_eligible"]:
        L.append("| Rank | Config | n | test n | ROI | test ROI | net $ | P(>0) |")
        L.append("|---|---|---|---|---|---|---|---|")
        for i, r in enumerate(tn["top_eligible"], 1):
            L.append(f"| {i} | {r['config']['name']} | {r['n']} | {r['test_n']} | "
                     f"{_fmt(r['roi_net'],2)} | {_fmt(r['test_roi'],2)} | {r['net_usd']:.2f} | "
                     f"{_fmt(r['bootstrap']['p_roi_gt_0'],2)} |")
    else:
        L.append("_None eligible. No gate configuration is certified profitable "
                 "out-of-sample on current outcome-known data._")
    L.append("")
    L.append("## Gate-count sweep at LOOSE thresholds (hard prov+risk only, disagreement off)")
    L.append("")
    L.append("| k>= | n | win | net $ | ROI |")
    L.append("|---|---|---|---|---|")
    for k, v in tn.get("k_sweep_loose_thresholds", {}).items():
        L.append(f"| {k} | {v['n']} | {_fmt(v['win_rate'],2)} | {v['net_usd']:.2f} | {_fmt(v['roi_net'],2)} |")
    L.append("")
    L.append(f"Configs with test-half ROI>0 (test n>=5): {tn.get('n_configs_test_half_positive_n5')} "
             f"of {tn['configs_tested']} (expected ~half by chance alone; stability is the filter).")
    L.append("")
    L.append("## Top by test-half ROI (NOT eligible unless WF-stable above)")
    L.append("")
    _tbt = tn.get("top_by_test_half_ineligible_unless_stable", [])
    if _tbt:
        L.append("| Config | n | test n | ROI | test ROI | net $ | WF-stable |")
        L.append("|---|---|---|---|---|---|---|")
        for r in _tbt[:10]:
            L.append(f"| {r['config']['name']} | {r['n']} | {r['test_n']} | {_fmt(r['roi_net'],2)} | "
                     f"{_fmt(r['test_roi'],2)} | {r['net_usd']:.2f} | {r['wf_stable']} |")
    else:
        L.append("_No config reached test n>=5._")
    L.append("")
    L.append("## Stored strategies (realized stored BETs)")
    L.append("")
    L.append("| Strategy | n outcomes | bets | win | net $ | ROI |")
    L.append("|---|---|---|---|---|---|")
    for r in tn["by_strategy"]:
        L.append(f"| {r['strategy_id']} | {r['n_outcome_signals']} | {r['n_stored_bets']} | "
                 f"{_fmt(r['stored_bet_win_rate'],2)} | {r['stored_bet_net_usd']:.2f} | "
                 f"{_fmt(r['stored_bet_roi_net'],2)} |")
    L.append("")
    return "\n".join(L) + "\n"


def render_dashboard(p: dict) -> str:
    ts, tn, pt = p["trades_settlement"], p["tournament_realized"], p["price_time_study"]
    em = tn["emitting"]
    ru, es = p["resolutions_union"], p["espn_finals"]
    rows = "".join(
        f"<tr><td>{t['trade_id']}</td><td>{t['ticker']}</td><td>{t['side']}</td>"
        f"<td>{_fmt(t['price'],2)}</td><td>{t['contracts']}</td><td>{t['status']}</td>"
        f"<td>{t['outcome'] or '—'}</td><td>{t.get('won')}</td>"
        f"<td>{_fmt(t.get('hold_net_usd'),2)}</td><td>{_fmt(t['stored_pnl_usd'],2)}</td></tr>"
        for t in ts["trades"])
    krows = "".join(
        f"<tr><td>k>={k}</td><td>{v['n']}</td><td>{_fmt(v['win_rate'],2)}</td>"
        f"<td>{v['net_usd']:.2f}</td><td>{_fmt(v['roi_net'],2)}</td></tr>"
        for k, v in tn["k_sweep_at_emitting_thresholds"].items())
    calrows = "".join(
        f"<tr><td>{h}</td><td>{v['n']}</td><td>{_fmt(v['brier'])}</td>"
        f"<td>{_fmt(v['logloss'])}</td><td>{_fmt(v['ece'])}</td></tr>"
        for h, v in pt["calibration_by_horizon"].items())
    srows = "".join(
        f"<tr><td>{r['ticker']}</td><td>{r['team']}</td><td>{_fmt(r['p_model_3way'],2)}</td>"
        f"<td>{_fmt(r.get('ask'),2)}</td><td>{_fmt(r.get('ev_per_contract_vs_ask'),2)}</td>"
        f"<td>{r.get('tier_units_now')}</td></tr>" for r in p["slate_rerun"]["rows"][:15])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity Kalshi 4.0 — {SESSION}</title>
<style>body{{font-family:system-ui,sans-serif;background:#0b1020;color:#e8ecf6;margin:2rem}}
h1{{color:#7dd3fc}}h2{{color:#a5b4fc;margin-top:2rem}}table{{border-collapse:collapse;background:#121831}}
td,th{{border:1px solid #26305e;padding:4px 8px;font-size:13px}}th{{background:#1b2450}}
.kpi{{display:inline-block;background:#16204a;border-radius:10px;padding:10px 16px;margin:6px}}
.kpi b{{font-size:20px;color:#7dd3fc}} .warn{{color:#fbbf24}}</style></head><body>
<h1>SaveHumanity — Kalshi 4.0 realized-ROI session {SESSION}</h1>
<p>Demo only · generated {p['generated_at_iso']} · no network (offline artefacts) ·
GitHub claim #298</p>
<div class="kpi">Verified outcomes<br><b>{ru['union_rows']}</b></div>
<div class="kpi">ESPN finals linked<br><b>{es['linked_games']}/{es['n_finals']}</b></div>
<div class="kpi">Realized net (fees adj.)<br><b>${ts['realized_net_usd']:.2f}</b></div>
<div class="kpi">Realized ROI<br><b>{_fmt(ts['realized_roi_net'],2)}</b></div>
<div class="kpi">Emitting-guard ROI (real)<br><b>{_fmt(em['roi_net'],2)}</b> n={em['n']}</div>
<div class="kpi">WF-stable configs<br><b>{tn['n_eligible']}/{tn['configs_tested']}</b></div>
<p class="warn">All ROI below is on verified settled outcomes with taker fees. "
Top-of-leaderboard configs are hypotheses (multiple comparisons), not promotions.</p>
<h2>Trades — realized settlement</h2>
<table><tr><th>#</th><th>Ticker</th><th>Side</th><th>Px</th><th>C</th><th>Status</th>
<th>Outcome</th><th>Won</th><th>Hold net $</th><th>Stored $</th></tr>{rows}</table>
<h2>Gate-count sweep at emitting thresholds (realized)</h2>
<table><tr><th>Config</th><th>n</th><th>Win</th><th>Net $</th><th>ROI</th></tr>{krows}</table>
<h2>Market calibration by horizon</h2>
<table><tr><th>Horizon</th><th>n</th><th>Brier</th><th>Logloss</th><th>ECE</th></tr>{calrows}</table>
<h2>Unresolved slate — 3-estimator rerun (top EV vs ask, no orders)</h2>
<table><tr><th>Ticker</th><th>Team</th><th>P(3-way)</th><th>Ask</th><th>EV/ct</th><th>Tier units</th></tr>{srows}</table>
<p>Full evidence: <code>reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md</code> ·
<code>reports/STRATEGY_LEADERBOARD__{SESSION}.md</code> ·
<code>data/kalshi40_{SESSION}__payload.json</code></p>
</body></html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out-json", default=f"data/kalshi40_{SESSION}__payload.json")
    ap.add_argument("--out-md", default=f"reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md")
    ap.add_argument("--out-leaderboard", default=f"reports/STRATEGY_LEADERBOARD__{SESSION}.md")
    ap.add_argument("--dashboard", default=f"docs/{SESSION}__dashboard.html")
    args = ap.parse_args(argv)
    root = Path(args.root)
    payload = run_analysis(args.db, root)
    for path, text in [
        (args.out_json, json.dumps(payload, indent=1, default=str)),
        (args.out_md, render_trade_analysis(payload)),
        (args.out_leaderboard, render_leaderboard(payload)),
        (args.dashboard, render_dashboard(payload)),
    ]:
        p = Path(path)
        if not p.is_absolute():
            p = root / p
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        print(f"wrote {p} ({len(text)} bytes)")
    ts = payload["trades_settlement"]
    print(f"realized: n={ts['n_realized']} net=${ts['realized_net_usd']:.2f} "
          f"roi={ts['realized_roi_net']}")
    print(f"tournament: outcomes={payload['tournament_realized']['n_with_outcomes']} "
          f"eligible={payload['tournament_realized']['n_eligible']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
