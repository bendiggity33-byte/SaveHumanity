"""Realized settlement replay (session sh5b82e809).

Settles every stored demo signal against Kalshi's own
``market_resolutions.result`` and measures REALIZED PnL/ROI for the
emitted BET signals and for a frozen grid of 144 gate configurations
replayed through the real 1-unit staking ladder.

Frozen spec (written and hashed BEFORE any signal was joined to its
outcome in this session):
``strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v1.json`` / ``-v2.json``
(sha256 in sibling .sha256 files; refuses other specs and, by default,
other DB files than frozen).

Method in one line: qualification = gate_tournament.signal_qualifies,
staking = staking.confidence_tier_units + staking.order_plan,
settlement = market_resolutions.result. Nothing here writes to the DB.

CLI:
    python -m savehumanity.settlement_replay__sh5b82e809 \
        --db data/savehumanity.db \
        --out-md reports/SETTLEMENT_REPLAY__sh5b82e809.md \
        --out-json data/settlement_replay__sh5b82e809.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import statistics
import time
from pathlib import Path

from .config import Config
from .gate_tournament import GateConfig, load_signals, signal_qualifies
from .staking import confidence_tier_units, ev_per_contract, order_plan

SPEC_REL = "strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v1.json"
FEE_RATE = 0.07  # frozen assumption (config.fee_rate); labeled ASSUMED in outputs


# --------------------------------------------------------------------------
# small pure helpers (unit-tested)
# --------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _t_pdf(t: float, df: float) -> float:
    return math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)
                    - 0.5 * math.log(df * math.pi)
                    - (df + 1) / 2 * math.log1p(t * t / df))


def _adaptive_simpson(f, a: float, b: float, eps: float, maxdepth: int = 20) -> float:
    c = (a + b) / 2.0
    fa, fb, fc = f(a), f(b), f(c)
    whole = (b - a) * (fa + 4 * fc + fb) / 6.0

    def rec(a_, b_, eps_, whole_, fa_, fb_, fc_, depth):
        c_ = (a_ + b_) / 2.0
        left_c = (a_ + c_) / 2.0
        right_c = (c_ + b_) / 2.0
        flc, frc = f(left_c), f(right_c)
        left = (c_ - a_) * (fa_ + 4 * flc + fc_) / 6.0
        right = (b_ - c_) * (fc_ + 4 * frc + fb_) / 6.0
        if depth <= 0 or abs(left + right - whole_) <= 15 * eps_:
            return left + right + (left + right - whole_) / 15.0
        return (rec(a_, c_, eps_ / 2, left, fa_, fc_, flc, depth - 1)
                + rec(c_, b_, eps_ / 2, right, fc_, fb_, frc, depth - 1))

    return rec(a, b, eps, whole, fa, fb, fc, maxdepth)


def t_two_sided_p(t_stat: float, df: int) -> float:
    """Two-sided p-value for a Student-t statistic via adaptive Simpson
    integration of the t pdf (pure python; verified against standard
    t-table critical values in tests — an earlier incomplete-beta
    continued-fraction implementation failed closed-form checks
    I_x(1,1)=x and was replaced, see test file)."""
    if df <= 0 or math.isnan(t_stat):
        return 1.0
    t = abs(float(t_stat))
    if t == 0.0:
        return 1.0
    area = _adaptive_simpson(lambda u: _t_pdf(u, float(df)), 0.0, t, 1e-11)
    return min(1.0, max(0.0, 1.0 - 2.0 * area))


def _to_epoch(v) -> float | None:
    """Epoch seconds from float/int epoch or ISO-8601 string (market_resolutions
    stores settlement_ts/close_time as ISO strings, e.g.
    '2026-12-28T07:02:19.041592Z' — float() on those crashes; that latent v1
    bug is fixed here and logged in the v2 report)."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    from datetime import datetime, timezone
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _norm_team(name) -> str:
    return " ".join(str(name or "").split()).casefold()


def classify_settlement(sig: dict, res: dict | None) -> tuple[str, dict]:
    """Frozen join rules (spec v1). Returns (status, detail):
    status in {'settled', 'no_resolution', 'bad_result', 'lookahead',
    'bad_price'}; settled detail carries win/payoff fields."""
    if res is None:
        return "no_resolution", {}
    result = str(res.get("result") or "").strip().lower()
    if result not in ("yes", "no"):
        return "bad_result", {"result": res.get("result")}
    settle_ts = _to_epoch(res.get("settlement_ts"))
    if settle_ts is None:
        settle_ts = _to_epoch(res.get("close_time"))
    sig_ts = sig.get("ts")
    if settle_ts is not None and sig_ts is not None and settle_ts <= float(sig_ts):
        return "lookahead", {"settlement_ts": settle_ts, "signal_ts": sig_ts}
    price = sig.get("price_usd")
    if price is None or not (0.0 < float(price) < 1.0):
        return "bad_price", {"price_usd": price}
    side = str(sig.get("side") or "yes").strip().lower()
    if side not in ("yes", "no"):
        return "bad_result", {"side": sig.get("side")}
    win = (result == "yes") if side == "yes" else (result == "no")
    return "settled", {"win": win, "result": result, "side": side,
                       "settlement_ts": settle_ts}


def resolve_signal(sig: dict, ctx: dict, sources: tuple = ("resolutions", "finals"),
                   seed_exclude: bool = True) -> tuple[str, dict]:
    """Spec-v2 multi-source resolver. Priority S1 > S3 > S2, first match wins;
    a lookahead-tainted match excludes the signal from ALL sources.

    ctx keys: resolutions {ticker: row}, games {game_id: row},
    markets {ticker: {side_team, game_id}}, espn_finals {(date, frozenset): row}.
    Returns (status, detail); settled detail: win, source, evidence_ts.
    """
    side = str(sig.get("side") or "yes").strip().lower()
    sig_ts = float(sig["ts"]) if sig.get("ts") is not None else None
    ticker = sig.get("ticker") or ""
    game = ctx.get("games", {}).get(sig.get("game_id") or "")
    if seed_exclude and ("-SEED-" in ticker.upper()
                         or (game or {}).get("source") == "SEED_SYNTHETIC"):
        return "seed_excluded", {}

    def _held_win(winner_team) -> bool:
        held_wins = _norm_team(ctx["markets"].get(ticker, {}).get("side_team")) \
            == _norm_team(winner_team)
        return held_wins if side == "yes" else not held_wins

    def _leg_ok():
        return bool(ctx.get("markets", {}).get(ticker, {}).get("side_team"))

    # S1 — Kalshi's own resolution.
    if "resolutions" in sources:
        res = ctx.get("resolutions", {}).get(ticker)
        if res is not None:
            result = str(res.get("result") or "").strip().lower()
            if result in ("yes", "no"):
                ev_ts = _to_epoch(res.get("settlement_ts"))
                if ev_ts is None:
                    ev_ts = _to_epoch(res.get("close_time"))
                if ev_ts is not None and sig_ts is not None and ev_ts <= sig_ts:
                    return "lookahead", {"source": "S1_kalshi_resolution",
                                         "evidence_ts": ev_ts}
                win = (result == "yes") if side == "yes" else (result == "no")
                return "settled", {"win": win, "source": "S1_kalshi_resolution",
                                   "evidence_ts": ev_ts,
                                   "evidence_ts_missing": ev_ts is None}
    if "finals" not in sources:
        return "no_resolution", {}
    # S3 — main-DB final on the signal's own game row.
    if game is not None and game.get("status") == "final" \
            and game.get("source") != "SEED_SYNTHETIC" \
            and game.get("home_score") is not None and game.get("away_score") is not None:
        ev_ts = _to_epoch(game.get("retrieved_at"))
        if ev_ts is not None and sig_ts is not None and ev_ts <= sig_ts:
            return "lookahead", {"source": "S3_main_db_final", "evidence_ts": ev_ts}
        if int(game["home_score"]) == int(game["away_score"]):
            return "unresolved_tie", {"source": "S3_main_db_final"}
        if not _leg_ok():
            return "unresolved_leg_unknown", {"source": "S3_main_db_final"}
        winner = game["home_team"] if int(game["home_score"]) > int(game["away_score"]) \
            else game["away_team"]
        return "settled", {"win": _held_win(winner), "source": "S3_main_db_final",
                           "evidence_ts": ev_ts,
                           "game_verified": game.get("verified"),
                           "game_source": game.get("source")}
    # S2 — ESPN finals in the legacy sqlite DB, linked by date + both team names.
    if game is None:
        return "unresolved_no_game_link", {}
    key = (game.get("date"),
           frozenset({_norm_team(game.get("home_team")), _norm_team(game.get("away_team"))}))
    fin = ctx.get("espn_finals", {}).get(key)
    if fin is None:
        return "unresolved_no_evidence", {}
    ev_ts = _to_epoch(fin.get("fetched_at"))
    if ev_ts is not None and sig_ts is not None and ev_ts <= sig_ts:
        return "lookahead", {"source": "S2_espn_finals_sqlite", "evidence_ts": ev_ts}
    if int(fin["home_score"]) == int(fin["away_score"]):
        return "unresolved_tie", {"source": "S2_espn_finals_sqlite"}
    if not _leg_ok():
        return "unresolved_leg_unknown", {"source": "S2_espn_finals_sqlite"}
    winner = fin["home_team"] if int(fin["home_score"]) > int(fin["away_score"]) \
        else fin["away_team"]
    return "settled", {"win": _held_win(winner), "source": "S2_espn_finals_sqlite",
                       "evidence_ts": ev_ts, "espn_game_id": fin.get("game_id")}


def build_settlement_index(conn, finals_db_path=None, *, want_finals: bool = True) -> dict:
    """Load resolver indexes from an open main-DB connection (+ optional finals DB)."""
    resolutions = {}
    for r in conn.execute("SELECT ticker, result, settlement_ts, close_time, category "
                          "FROM market_resolutions").fetchall():
        row = dict(r)
        prev = resolutions.get(row["ticker"])
        if prev is None or ((_to_epoch(row.get("settlement_ts")) or 0)
                            > (_to_epoch(prev.get("settlement_ts")) or 0)):
            resolutions[row["ticker"]] = row
    games = {g["game_id"]: dict(g) for g in conn.execute(
        "SELECT game_id, date, away_team, home_team, away_score, home_score, "
        "status, source, verified, retrieved_at FROM games").fetchall()}
    markets = {}
    for r in conn.execute("SELECT ticker, side_team, game_id FROM markets").fetchall():
        markets[r["ticker"]] = {"side_team": r["side_team"], "game_id": r["game_id"]}
    espn_finals = {}
    if want_finals and finals_db_path is not None and Path(finals_db_path).exists():
        fconn = sqlite3.connect(f"file:{finals_db_path}?mode=ro", uri=True)
        fconn.row_factory = sqlite3.Row
        try:
            for r in fconn.execute(
                    "SELECT game_id, date, home_team, away_team, home_score, away_score, "
                    "status, source, fetched_at, sha256 FROM finals").fetchall():
                row = dict(r)
                if row.get("status") != "final" or row.get("home_score") is None \
                        or row.get("away_score") is None or not row.get("sha256") \
                        or not str(row.get("source") or "").startswith(
                            "https://site.api.espn.com"):
                    continue
                key = (row["date"],
                       frozenset({_norm_team(row["home_team"]), _norm_team(row["away_team"])}))
                espn_finals[key] = row
        finally:
            fconn.close()
    return {"resolutions": resolutions, "games": games, "markets": markets,
            "espn_finals": espn_finals}


def fee_per_contract(limit_price: float, fee_rate: float = FEE_RATE) -> float:
    """ASSUMED Kalshi-style fee on price*(1-price); symmetric in YES/NO terms."""
    return fee_rate * limit_price * (1.0 - limit_price)


def stake_bet(sig: dict, win: bool, base: Config) -> dict | None:
    """Realized PnL of the ladder stake this signal would have received.

    Mirrors gate_tournament._counterfactual_bet exactly (same tier call,
    same order_plan), then settles at the sent whole-cent limit price."""
    p, px = float(sig["model_prob"]), float(sig["price_usd"])
    ev = ev_per_contract(p, px, base.fee_rate)
    tier = confidence_tier_units(
        p_final=p, price_usd=px,
        disagreement=float(sig.get("disagreement") or 0.5),
        ev_usd=ev, cfg=base)
    plan = order_plan(tier["units"], base.unit_usd, px,
                      max_units=base.max_units_per_trade,
                      max_contracts=base.max_contracts_per_trade)
    if plan["contracts"] <= 0:
        return None
    limit_px = plan["limit_price_usd"]
    payoff = (1.0 if win else 0.0)
    gross_pc = payoff - limit_px
    fee_pc = fee_per_contract(limit_px, base.fee_rate)
    n = plan["contracts"]
    return {
        "signal_id": sig.get("id"), "ticker": sig.get("ticker"),
        "strategy_id": sig.get("strategy_id"), "ts": sig.get("ts"),
        "side": sig.get("side"), "win": bool(win),
        "contracts": n, "price": limit_px, "units": plan["units"],
        "tier": tier["tier"], "cost_usd": round(plan["cost_usd"], 4),
        "gross_pc": round(gross_pc, 6), "fee_pc": round(fee_pc, 6),
        "net_pc": round(gross_pc - fee_pc, 6),
        "gross_pnl_usd": round(n * gross_pc, 4),
        "fee_usd": round(n * fee_pc, 4),
        "net_pnl_usd": round(n * (gross_pc - fee_pc), 4),
    }


def max_drawdown(ordered_pnl: list[float]) -> float:
    """Max peak-to-trough decline of a cumulative PnL walk (0 if never falls)."""
    peak, worst, cum = float("-inf"), 0.0, 0.0
    for pnl in ordered_pnl:
        cum += pnl
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


MIN_BETS_FOR_P_VALUE = 10
DEGENERATE_SD = 1e-9


def summarize_bets(bets: list[dict], median_ts: float | None,
                   settlement_ts_by_id: dict) -> dict:
    """Frozen metrics for one config's realized bets."""
    n = len(bets)
    if n == 0:
        return {"n_bets": 0, "win_rate": None, "total_gross_pnl_usd": 0.0,
                "total_fee_usd": 0.0, "total_net_pnl_usd": 0.0,
                "total_cost_usd": 0.0, "roi_on_cost_net_pct": None,
                "mean_net_pc": None, "t_stat": None, "p_value": None,
                "max_drawdown_usd": 0.0, "halves": [], "stable": False}
    gross = sum(b["gross_pnl_usd"] for b in bets)
    fees = sum(b["fee_usd"] for b in bets)
    net = sum(b["net_pnl_usd"] for b in bets)
    cost = sum(b["cost_usd"] for b in bets)
    rets = [b["net_pnl_usd"] / b["cost_usd"] for b in bets if b["cost_usd"] > 0]
    t_stat, p_val = None, None
    # A t-test on a handful of bets is meaningless, and identical returns give a
    # floating-point sd of ~1e-17 (not 0), which produced t ~ -187 and spurious
    # "Bonferroni-significant" configs (2026-12-30: 24/144 configs, all n=3).
    # No p-value below MIN_BETS_FOR_P_VALUE or for a degenerate sd.
    if len(rets) >= MIN_BETS_FOR_P_VALUE:
        sd = statistics.stdev(rets)
        if sd > DEGENERATE_SD:
            t_stat = round(statistics.fmean(rets) / (sd / math.sqrt(len(rets))), 4)
            p_val = t_two_sided_p(t_stat, len(rets) - 1)
    ordered = sorted(bets, key=lambda b: (settlement_ts_by_id.get(b["signal_id"]) or 0,
                                          b["signal_id"] or 0))
    halves = []
    if median_ts is not None:
        for label, part in (("H1", [b for b in bets if (b["ts"] or 0) < median_ts]),
                            ("H2", [b for b in bets if (b["ts"] or 0) >= median_ts])):
            halves.append({
                "half": label, "n": len(part),
                "net_pnl_usd": round(sum(b["net_pnl_usd"] for b in part), 2),
                "roi_pct": round(100 * sum(b["net_pnl_usd"] for b in part)
                                 / sum(b["cost_usd"] for b in part), 2)
                if sum(b["cost_usd"] for b in part) > 0 else None})
    stable = (len(halves) == 2
              and all(h["n"] >= 3 and h["net_pnl_usd"] > 0 for h in halves))
    return {
        "n_bets": n,
        "win_rate": round(sum(1 for b in bets if b["win"]) / n, 4),
        "total_gross_pnl_usd": round(gross, 2),
        "total_fee_usd": round(fees, 2),
        "total_net_pnl_usd": round(net, 2),
        "total_cost_usd": round(cost, 2),
        "roi_on_cost_net_pct": round(100 * net / cost, 2) if cost > 0 else None,
        "mean_net_pc": round(statistics.fmean(b["net_pc"] for b in bets), 4),
        "t_stat": t_stat, "p_value": (round(p_val, 6) if p_val is not None else None),
        "max_drawdown_usd": max_drawdown([b["net_pnl_usd"] for b in ordered]),
        "halves": halves, "stable": stable,
    }


def calibration_table(settled: list[dict]) -> dict:
    """Decile calibration + Brier (model vs market), settled signals only.
    Each item: sig fields + 'win'."""
    buckets = []
    for lo in range(10):
        part = [s for s in settled
                if s.get("model_prob") is not None
                and lo / 10 <= float(s["model_prob"]) < (lo + 1) / 10 + (0.1 if lo == 9 else 0)]
        if not part:
            continue
        buckets.append({
            "bucket": f"[{lo/10:.1f},{min((lo+1)/10,1.0):.1f})", "n": len(part),
            "mean_model_prob": round(statistics.fmean(float(s["model_prob"]) for s in part), 4),
            "win_frequency": round(statistics.fmean(1.0 if s["win"] else 0.0 for s in part), 4)})

    def _b(rows, key):
        vals = [(float(r[key]) - (1.0 if r["win"] else 0.0)) ** 2
                for r in rows if r.get(key) is not None]
        return (round(statistics.fmean(vals), 4), len(vals)) if vals else (None, 0)

    mb, mn = _b(settled, "model_prob")
    kb, kn = _b(settled, "market_prob")
    by_strategy = {}
    for s in settled:
        by_strategy.setdefault(s.get("strategy_id") or "?", []).append(s)
    strat_rows = []
    for strat, part in sorted(by_strategy.items()):
        mb_s, mn_s = _b(part, "model_prob")
        kb_s, kn_s = _b(part, "market_prob")
        strat_rows.append({"strategy_id": strat, "n": len(part),
                           "win_rate": round(statistics.fmean(
                               1.0 if r["win"] else 0.0 for r in part), 4),
                           "brier_model": mb_s, "brier_model_n": mn_s,
                           "brier_market": kb_s, "brier_market_n": kn_s})
    return {"buckets": buckets, "brier_model": mb, "brier_model_n": mn,
            "brier_market": kb, "brier_market_n": kn, "by_strategy": strat_rows}


def frozen_grid() -> list[GateConfig]:
    """The 144-config grid frozen in spec v1 (6k x 3hard x 2ev x 2dis x 2px)."""
    hard_sets = (("prov+risk", ("provenance", "risk_limits")),
                 ("prov+risk+agr", ("provenance", "risk_limits", "agreement")),
                 ("market-hard", ("provenance", "risk_limits",
                                  "edge_vs_market", "edge_ev")))
    grid = []
    for hard_name, hard in hard_sets:
        for k in (5, 6, 7, 8, 9, 10):
            for min_ev in (0.0, 0.03):
                for max_dis in (0.15, None):
                    for min_px in (0.0, 0.10):
                        grid.append(GateConfig(
                            name=f"k{k}|{hard_name}|ev{min_ev}|dis{max_dis}|px{min_px}",
                            required_passes=k, hard_gates=hard,
                            min_ev_usd=min_ev, max_disagreement=max_dis,
                            min_entry_price_usd=min_px))
    assert len(grid) == 144, len(grid)
    return grid


# --------------------------------------------------------------------------
# DB-bound run
# --------------------------------------------------------------------------

def run_replay(db_path: str | Path, spec_path: str | Path | None = None,
               base: Config | None = None, allow_different_db: bool = False,
               sources: tuple | None = None,
               finals_db_path: str | Path | None = None) -> dict:
    base = base or Config()
    root = Path(__file__).resolve().parents[1]
    spec_path = Path(spec_path) if spec_path else root / SPEC_REL
    spec_raw = spec_path.read_bytes()
    spec = json.loads(spec_raw)
    spec_sha = hashlib.sha256(spec_raw).hexdigest()
    sidecar = spec_path.with_suffix(spec_path.suffix + ".sha256")
    deviations: list[str] = []
    if sidecar.exists():
        recorded = sidecar.read_text().split()[0]
        if recorded != spec_sha:
            raise ValueError(f"spec hash mismatch: file {spec_sha} != sidecar {recorded}")
    # Sources default follows the frozen spec: v1 = resolutions only,
    # v2 = resolutions + finals (S1>S3>S2). Explicit --sources overrides.
    if sources is None:
        sources = ("resolutions", "finals") if "v2" in str(spec.get("spec_id")) \
            else ("resolutions",)
    multi = "finals" in sources
    db_path = Path(db_path)
    db_sha = _sha256_file(db_path)
    frozen = spec.get("db_sha256_at_freeze")
    frozen_main = frozen if isinstance(frozen, str) else (frozen or {}).get(str(db_path)) \
        or (frozen or {}).get("data/savehumanity.db")
    db_deviation = None
    finals_sha = None
    if multi:
        finals_db_path = Path(finals_db_path) if finals_db_path else root / "data/savehumanity.sqlite3"
        if finals_db_path.exists():
            finals_sha = _sha256_file(finals_db_path)
    devs = []
    if frozen_main and db_sha != frozen_main:
        devs.append(f"main DB sha256 at run {db_sha} != frozen {frozen_main}")
    frozen_finals = (frozen or {}).get("data/savehumanity.sqlite3") if isinstance(frozen, dict) else None
    if multi and frozen_finals and finals_sha and finals_sha != frozen_finals:
        devs.append(f"finals DB sha256 at run {finals_sha} != frozen {frozen_finals}")
    if devs:
        db_deviation = "; ".join(devs)
        if not allow_different_db:
            raise ValueError(db_deviation + " (use --allow-different-db to proceed)")
        deviations.append(db_deviation)
        deviations.append("DEVIATION: v1 classify_settlement settlement_ts float() "
                          "would have crashed on ISO-string settlement_ts at first "
                          "real S1 match; v2 uses _to_epoch ISO parsing.")

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        ctx = build_settlement_index(conn, finals_db_path if multi else None,
                                     want_finals=multi)
        trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
        signal_game = {s["id"]: s.get("game_id") for s in signals}
    finally:
        conn.close()
    resolutions = ctx["resolutions"]

    counts = {"signals_total": len(signals)}
    settled: list[dict] = []
    settle_ts_by_id: dict[int, float] = {}
    for sig in signals:
        if multi:
            status, detail = resolve_signal(sig, ctx, sources=sources,
                                            seed_exclude=True)
            if status == "settled" and not (sig.get("price_usd") is not None
                                            and 0.0 < float(sig["price_usd"]) < 1.0):
                status, detail = "bad_price", {}
        else:
            status, detail = classify_settlement(sig, resolutions.get(sig.get("ticker")))
            detail = {**detail, "source": "S1_kalshi_resolution",
                      "evidence_ts": _to_epoch(detail.get("settlement_ts"))}
        counts[status] = counts.get(status, 0) + 1
        if status != "settled":
            continue
        item = dict(sig)
        item.update(detail)
        settled.append(item)
        if detail.get("evidence_ts") is not None:
            settle_ts_by_id[sig["id"]] = float(detail["evidence_ts"])
    counts["settled"] = len(settled)
    source_breakdown = {}
    for src in sorted({s.get("source") for s in settled}):
        rows = [s for s in settled if s.get("source") == src]
        source_breakdown[src] = {
            "n": len(rows),
            "win_rate": round(statistics.fmean(1.0 if r["win"] else 0.0 for r in rows), 4),
            "net_pnl_1contract": round(sum(
                (1.0 if r["win"] else 0.0) - float(r["price_usd"])
                - fee_per_contract(float(r["price_usd"]), base.fee_rate)
                for r in rows), 2)}
    if any(str(s.get("side")) not in ("yes", "no") for s in signals):
        deviations.append("signal side outside {yes,no} present; see classify counts")

    ts_all = sorted(float(s["ts"]) for s in settled if s.get("ts") is not None)
    median_ts = statistics.median(ts_all) if ts_all else None

    # per-contract baseline over ALL settled signals
    def pc_stats(rows):
        if not rows:
            return {"n": 0}
        gross = [((1.0 if r["win"] else 0.0) - float(r["price_usd"])) for r in rows]
        net = [g - fee_per_contract(float(r["price_usd"]), base.fee_rate)
               for g, r in zip(gross, rows)]
        return {"n": len(rows), "win_rate": round(statistics.fmean(
                    1.0 if r["win"] else 0.0 for r in rows), 4),
                "gross_pnl_per_contract": round(statistics.fmean(gross), 4),
                "net_pnl_per_contract": round(statistics.fmean(net), 4),
                "total_gross_pnl_1contract": round(sum(gross), 2),
                "total_net_pnl_1contract": round(sum(net), 2)}

    # baselines with staking replay
    def ladder_bets(rows):
        bets, skipped = [], 0
        for r in rows:
            b = stake_bet(r, bool(r["win"]), base)
            if b is None:
                skipped += 1
            else:
                bets.append(b)
        return bets, skipped

    stored_bet_rows = [s for s in settled if s.get("decision") == "BET"]
    stored_bets, stored_skipped = ladder_bets(stored_bet_rows)
    stored_summary = summarize_bets(stored_bets, median_ts, settle_ts_by_id)
    # per-ticker dedup sensitivity for STORED-BET (lowest signal id per ticker)
    seen_t: set[str] = set()
    dedup_rows = []
    for r in sorted(stored_bet_rows, key=lambda x: x.get("id") or 0):
        if r["ticker"] not in seen_t:
            seen_t.add(r["ticker"])
            dedup_rows.append(r)
    dedup_bets, _ = ladder_bets(dedup_rows)
    dedup_summary = summarize_bets(dedup_bets, median_ts, settle_ts_by_id)

    # frozen 144-config grid
    config_results = []
    alpha = 0.05 / 144
    for cfg in frozen_grid():
        rows = [s for s in settled if signal_qualifies(s, cfg)]
        bets, skipped = ladder_bets(rows)
        summ = summarize_bets(bets, median_ts, settle_ts_by_id)
        summ.update({"config": cfg.name, "description": cfg.describe(),
                     "required_passes": cfg.required_passes,
                     "hard_gates": list(cfg.hard_gates),
                     "min_ev_usd": cfg.min_ev_usd,
                     "max_disagreement": cfg.max_disagreement,
                     "min_entry_price_usd": cfg.min_entry_price_usd,
                     "skipped_no_contracts": skipped,
                     "significant_bonferroni": bool(
                         summ["p_value"] is not None and summ["p_value"] < alpha),
                     "bets": bets})
        config_results.append(summ)

    def rank_key(r):
        return (0 if r["stable"] else 1, -(r["total_net_pnl_usd"] or 0.0),
                -(r["n_bets"] or 0))

    ranked = sorted([r for r in config_results if r["n_bets"] > 0], key=rank_key)
    no_bets = [r for r in config_results if r["n_bets"] == 0]

    calibration = calibration_table(settled)

    # actual trades: hold-to-settlement counterfactual vs recorded exits.
    # v2 resolves trades through the same resolver (game link via the trade's
    # signal, else the market row), so S2/S3 finals count here too.
    trade_rows = []
    for t in trades:
        entry = {"trade_id": t.get("id"), "ticker": t.get("ticker"),
                 "side": t.get("side"), "contracts": t.get("contracts"),
                 "price_usd": t.get("price_usd"), "status": t.get("status"),
                 "recorded_pnl_usd": t.get("pnl_usd"),
                 "strategy_id": t.get("strategy_id")}
        ref = {"ticker": t.get("ticker"), "side": t.get("side"),
               "ts": t.get("placed_at"),
               "game_id": signal_game.get(t.get("signal_id"))
               or ctx["markets"].get(t.get("ticker"), {}).get("game_id")}
        if multi:
            status, detail = resolve_signal(ref, ctx, sources=sources,
                                            seed_exclude=False)
        else:
            status, detail = classify_settlement(
                ref, resolutions.get(t.get("ticker")))
            detail = {**detail, "source": "S1_kalshi_resolution"}
        if status != "settled":
            entry["hold_to_settlement"] = f"unresolved ({status})"
        else:
            win = bool(detail["win"])
            px = float(t["price_usd"])
            n = int(t["contracts"] or 0)
            gross = n * ((1.0 if win else 0.0) - px)
            fee = n * fee_per_contract(px, base.fee_rate)
            entry["hold_to_settlement"] = {
                "source": detail.get("source"), "win": win,
                "gross_pnl_usd": round(gross, 2), "fee_usd": round(fee, 2),
                "net_pnl_usd": round(gross - fee, 2)}
        trade_rows.append(entry)

    return {
        "spec_id": spec.get("spec_id"), "spec_sha256": spec_sha,
        "db_sha256_at_run": db_sha, "db_deviation": db_deviation,
        "finals_db_sha256_at_run": finals_sha,
        "sources_used": list(sources),
        "source_breakdown": source_breakdown,
        "distinct_settled_games": len({s.get("game_id") for s in settled}),
        "distinct_settled_tickers": len({s.get("ticker") for s in settled}),
        "ran_at_epoch": round(time.time(), 3),
        "fee_rate_assumed": base.fee_rate,
        "counts": counts,
        "median_signal_ts": median_ts,
        "per_contract_all_settled": pc_stats(settled),
        "stored_bet": {**stored_summary, "skipped_no_contracts": stored_skipped,
                       "bets": stored_bets},
        "stored_bet_dedup_per_ticker": dedup_summary,
        "configs_ranked": ranked,
        "configs_no_bets_count": len(no_bets),
        "configs_no_bets_names": [r["config"] for r in no_bets],
        "bonferroni_alpha": alpha,
        "calibration": calibration,
        "trades": trade_rows,
        "deviations": deviations,
    }


def _fmt_pct(v):
    return "n/a" if v is None else f"{v:.2f}%"


def render_markdown(p: dict) -> str:
    L = []
    L.append("# Settlement Replay — realized ROI vs Kalshi resolutions (sh5b82e809)")
    L.append("")
    L.append(f"- Frozen spec: `{p['spec_id']}` sha256 `{p['spec_sha256']}` "
             "(written before any outcome join; see `strategies_prereg/`)")
    L.append(f"- DB sha256 at run: `{p['db_sha256_at_run']}`"
             + (f" — DEVIATION: {p['db_deviation']}" if p.get("db_deviation") else " (matches freeze)"))
    L.append(f"- Fee assumption: {p['fee_rate_assumed']} * price*(1-price) per contract "
             "(project frozen assumption, labeled ASSUMED; gross shown alongside net)")
    L.append(f"- Settlement sources: {', '.join(p.get('sources_used') or [])} "
             "(S1 Kalshi resolution > S3 main-DB final > S2 ESPN finals DB; first match wins). "
             "Staking: real 1-unit ladder replay (`confidence_tier_units` + `order_plan`).")
    L.append("")
    if "v2" in str(p.get("spec_id")):
        L.append("- v1 record (single-source S1 only): **0/243 signals settled** — the generic "
                 "settled sweep captured zero KXNBAGAME moneyline resolutions (crowded out by "
                 "FX 15M/hourly series). v2 adds S3/S2 finals under frozen linkage rules; "
                 "v1 output remains in git history (`SETTLEMENT_REPLAY__sh5b82e809.md` at "
                 "the v1 commit) and its zero-coverage result is the reason v2 exists.")
        L.append("")
    L.append("## Coverage (frozen join rules)")
    L.append("")
    L.append("| class | n |")
    L.append("|---|---:|")
    _order = ("signals_total", "settled", "seed_excluded", "no_resolution",
              "bad_result", "lookahead", "bad_price", "unresolved_no_evidence",
              "unresolved_no_game_link", "unresolved_leg_unknown", "unresolved_tie")
    for k in _order:
        if k in p["counts"]:
            L.append(f"| {k} | {p['counts'][k]} |")
    for k in sorted(set(p["counts"]) - set(_order)):
        L.append(f"| {k} | {p['counts'][k]} |")
    if p.get("source_breakdown"):
        L.append("")
        L.append("### Per-source breakdown (settled pool)")
        L.append("")
        L.append("| source | n | win_rate | net $ (1 contract each) |")
        L.append("|---|---:|---:|---:|")
        for src, b in sorted(p["source_breakdown"].items()):
            L.append(f"| {src} | {b['n']} | {b['win_rate']:.3f} | {b['net_pnl_1contract']:+.2f} |")
    pc = p["per_contract_all_settled"]
    L.append("")
    L.append("## Per-contract baseline (ALL settled signals, 1 contract each)")
    L.append("")
    if pc.get("n"):
        L.append(f"- n={pc['n']} win_rate={pc['win_rate']:.3f} "
                 f"gross/contract=${pc['gross_pnl_per_contract']:+.4f} "
                 f"net/contract=${pc['net_pnl_per_contract']:+.4f} "
                 f"(1-contract totals: gross ${pc['total_gross_pnl_1contract']:+.2f}, "
                 f"net ${pc['total_net_pnl_1contract']:+.2f})")
    else:
        L.append("- no settled signals")
    sb = p["stored_bet"]
    L.append("")
    L.append("## STORED-BET baseline (signals actually emitted as BET, ladder stakes replayed)")
    L.append("")
    L.append(f"- n_bets={sb['n_bets']} (skipped_no_contracts={sb.get('skipped_no_contracts')}) "
             f"win_rate={sb['win_rate']} total_net=${sb['total_net_pnl_usd']:+.2f} "
             f"total_gross=${sb['total_gross_pnl_usd']:+.2f} fees=${sb['total_fee_usd']:.2f} "
             f"cost=${sb['total_cost_usd']:.2f} ROI_on_cost={_fmt_pct(sb['roi_on_cost_net_pct'])} "
             f"max_drawdown=${sb['max_drawdown_usd']:.2f} t={sb['t_stat']} p={sb['p_value']}")
    dd = p["stored_bet_dedup_per_ticker"]
    L.append(f"- Per-ticker dedup sensitivity (first signal per ticker): n={dd['n_bets']} "
             f"net=${dd['total_net_pnl_usd']:+.2f} ROI={_fmt_pct(dd['roi_on_cost_net_pct'])}")
    L.append("")
    L.append("## Gate-configuration grid — REALIZED settlement (144 frozen configs)")
    L.append("")
    L.append("Ranked: STABLE (n>=3 and net>0 in both walk-forward halves) first, "
             "then total net PnL. Full grid is in the JSON payload; top 20 shown. "
             f"Bonferroni alpha over 144 configs = {p['bonferroni_alpha']:.6f}.")
    L.append("")
    L.append("| # | config | n | win% | net $ | ROI% | maxDD $ | t | p | stable | sig* |")
    L.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|:--:|:--:|")
    for i, r in enumerate(p["configs_ranked"][:20], 1):
        L.append(f"| {i} | {r['config']} | {r['n_bets']} | "
                 f"{(100*r['win_rate'] if r['win_rate'] is not None else 0):.1f} | "
                 f"{r['total_net_pnl_usd']:+.2f} | {_fmt_pct(r['roi_on_cost_net_pct'])} | "
                 f"{r['max_drawdown_usd']:.2f} | {r['t_stat']} | {r['p_value']} | "
                 f"{'YES' if r['stable'] else 'no'} | "
                 f"{'YES' if r['significant_bonferroni'] else 'no'} |")
    L.append("")
    L.append(f"*sig = Bonferroni-significant across the 144-config grid. "
             f"Configs admitting zero settled bets: {p['configs_no_bets_count']}/144 "
             "(names in JSON).")
    n_stable = sum(1 for r in p["configs_ranked"] if r["stable"])
    n_pos = sum(1 for r in p["configs_ranked"] if r["total_net_pnl_usd"] > 0)
    n_sig = sum(1 for r in p["configs_ranked"] if r["significant_bonferroni"])
    L.append(f"- STABLE configs: {n_stable}; net-positive configs: {n_pos}/"
             f"{len(p['configs_ranked'])} with bets; Bonferroni-significant: {n_sig}.")
    L.append("")
    L.append("## Calibration (settled signals)")
    L.append("")
    cal = p["calibration"]
    L.append(f"- Brier model={cal['brier_model']} (n={cal['brier_model_n']}) vs "
             f"market={cal['brier_market']} (n={cal['brier_market_n']}) — lower is better.")
    L.append(f"- Effective sample: settled signals span "
             f"{p.get('distinct_settled_games')} distinct games / "
             f"{p.get('distinct_settled_tickers')} distinct tickers (signals repeat across "
             "cycles and both legs of an event are emitted). Calibration buckets at this "
             "scale are game-level noise — a 0/6 bucket and a 6/6 bucket are the same few "
             f"games seen from both legs. Do not read calibration into n={cal['brier_model_n']} "
             "signals from a handful of games.")
    L.append("")
    L.append("| bucket | n | mean model_prob | realized win freq |")
    L.append("|---|---:|---:|---:|")
    for b in cal["buckets"]:
        L.append(f"| {b['bucket']} | {b['n']} | {b['mean_model_prob']:.3f} | {b['win_frequency']:.3f} |")
    L.append("")
    L.append("| strategy | n | win_rate | Brier model | Brier market |")
    L.append("|---|---:|---:|---:|---:|")
    for r in cal["by_strategy"]:
        L.append(f"| {r['strategy_id']} | {r['n']} | {r['win_rate']:.3f} | "
                 f"{r['brier_model']} | {r['brier_market']} |")
    L.append("")
    L.append("## Actual demo trades vs resolutions (hold-to-settlement counterfactual)")
    L.append("")
    L.append("Recorded exit PnL is shown as stored; hold-to-settlement is a "
             "counterfactual at the recorded entry price/contracts (fee ASSUMED). "
             "Neither overwrites the other.")
    L.append("")
    L.append("| trade | ticker | side | contracts | price | status | recorded $ | hold net $ |")
    L.append("|---:|---|---|---:|---:|---|---:|---:|")
    for t in p["trades"]:
        hold = t["hold_to_settlement"]
        hold_s = f"{hold['net_pnl_usd']:+.2f}" if isinstance(hold, dict) else "unresolved"
        rec = t["recorded_pnl_usd"]
        L.append(f"| {t['trade_id']} | {t['ticker']} | {t['side']} | {t['contracts']} | "
                 f"{t['price_usd']} | {t['status']} | "
                 f"{'' if rec is None else f'{rec:+.2f}'} | {hold_s} |")
    L.append("")
    L.append("## Deviations")
    L.append("")
    if p["deviations"]:
        for d in p["deviations"]:
            L.append(f"- {d}")
    else:
        L.append("- none")
    L.append("")
    L.append("## Reading this honestly")
    L.append("")
    L.append("- n is small and configs were searched over a grid: treat any single "
             "config's ROI as a hypothesis, not a discovered edge. The STABLE and "
             "Bonferroni flags are the minimum guardrails; out-of-sample demo "
             "performance after this freeze is the real test.")
    L.append("- Model-implied EV (gate_tournament leaderboard) vs realized PnL here = "
             "the calibration gap of the simulators against the market. A persistent "
             "negative gap means the models, not the gates, need work.")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--spec", default=None)
    ap.add_argument("--out-md", default="reports/SETTLEMENT_REPLAY__sh5b82e809.md")
    ap.add_argument("--out-json", default="data/settlement_replay__sh5b82e809.json")
    ap.add_argument("--allow-different-db", action="store_true")
    args = ap.parse_args(argv)
    payload = run_replay(args.db, spec_path=args.spec,
                         allow_different_db=args.allow_different_db)
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(render_markdown(payload))
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(payload, indent=1, default=str))
    print(json.dumps({"counts": payload["counts"],
                      "stored_bet_net": payload["stored_bet"]["total_net_pnl_usd"],
                      "stored_bet_n": payload["stored_bet"]["n_bets"],
                      "top_config": (payload["configs_ranked"][0]["config"]
                                     if payload["configs_ranked"] else None),
                      "top_net": (payload["configs_ranked"][0]["total_net_pnl_usd"]
                                  if payload["configs_ranked"] else None)}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
