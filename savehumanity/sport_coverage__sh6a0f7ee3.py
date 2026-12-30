"""Eight-sport coverage expansion: registry, pure models, read-only audits.

Session arena/6a0f7ee3, claim #388 (complements #376 arena/688f5eaf, whose
branch was never pushed and is therefore not visible to this session; #377
arena/b682dfa8 owns the pipeline position guard and is not duplicated here;
#385 arena/ca6cca3a owns the market backfill).

Scope of this module — RESEARCH ONLY. Nothing here places, cancels, or
hedges an order; every function is a pure calculation or a read-only SELECT.
New sports stay out of every emitting strategy until a sport-specific
strategy id is frozen (see ``betting_gate`` in the registry): the frozen
SH-STRAT-001/005 universes cover only NBA/NFL/NCAA, and expanding them
without a new frozen spec would violate the pre-registration freeze rule.

Why the models differ per sport (the existing margin model does not transfer):
  * NHL — binary game markets (KXNHLGAME, two complementary legs) fit the
    existing Normal-margin shape with goals as the unit. Margin SD and
    Pythagorean exponent are VERIFY priors in ``estimators.py``.
  * Soccer — Kalshi GAME markets are THREE-way (home / TIE / away; verified
    in the tracked DB, e.g. KXEFLL2GAME-27JAN01ACSSHR-{ACS,SHR,TIE}). A
    binary margin model cannot price a draw, so soccer uses an independent
    Poisson goal model. Soccer GAME series are deliberately NOT added to
    ``market_slate.GAME_SERIES_LEAGUE`` (which requires exactly two legs).
  * Tennis — set-based, player (not team) structure: Elo logistic.
  * Golf — outright FIELD markets (KXPGATOUR: "Masters Tournament: Brooks
    Koepka wins"): softmax over the field, no head-to-head estimator applies.
  * MMA / Boxing — single-fight binary: rating logistic. MMA has NO
    evidenced Kalshi series in the tracked DB (KXPREMMATCH is Premiership
    Rugby, not MMA) — no ticker is invented for it.
  * Cricket — format-dependent (T20/ODI/Test) runs/wickets margins; the
    Normal-margin shape is a crude VERIFY prior, research-only.
  * Rugby — points margin with a draw band (draws are possible in rugby
    union); VERIFY priors.

Evidence standard (repo rule): every Kalshi series below was verified
against titles of rows already in ``data/savehumanity.db``. A wrong series
name returns zero rows, never wrong rows — but this module still refuses to
list series without title evidence.
"""
from __future__ import annotations

import math
import sqlite3
import time

from .db import OPEN_TRADE_STATUSES, open_status_sql

# ---------------------------------------------------------------------------
# Registry. `status` is the onboarding phase (see module docstring):
#   research_only      — categorized + tracked; no model wired to a signal path
#   ingest_wired       — Tier-B data ingest wired (verified=0, projections only)
#   model_ready        — pure model exists; betting still gated on a frozen spec
# Betting (orders) requires `betting_gate` to be satisfied, which no sport
# below satisfies yet.
# ---------------------------------------------------------------------------
SPORT_REGISTRY: dict[str, dict] = {
    "NHL": {
        "category": "NHL",
        "kalshi_series": ["KXNHLGAME", "KXNHLGOAL", "KXNHLPTS", "KXNHLAST",
                          "KXNHLFIRSTGOAL", "KXNHLTEAMTOTAL", "KXNHLTOTAL",
                          "KXNHLSPREAD"],
        "kalshi_evidence": "KXNHLGAME titles: 'Nashville wins'/'Florida wins' "
                           "pairs (30 rows); props GOAL/PTS/AST/FIRSTGOAL "
                           "(3,465 NHL markets in tracked DB).",
        "espn_segment": ("hockey", "nhl"),
        "model_family": "normal_margin_goals",
        "structure": "binary (no draws; OT/SO decides)",
        "status": "ingest_wired",
        "betting_gate": "requires frozen SH-STRAT-007 (NHL) spec; "
                        "SH-STRAT-005 universe does not include NHL",
    },
    "Soccer": {
        "category": "Soccer",
        "kalshi_series": ["KXEPL", "KXENGNL", "KXBUNDESLIGA", "KXLALIGA",
                          "KXSERIEA", "KXEFL", "KXSCOTTISHPREM", "KXLIGAMX",
                          "KXLIGAPORTUGAL", "KXBOTOLA", "KXALEAGUE",
                          "KXUAEPL", "KXSAUDIPL", "KXTHAIL1", "KXISRPL"],
        "kalshi_evidence": "GAME series are 3-leg incl. TIE ('Tie is the "
                           "result'); totals/spreads/scores/BTTS series "
                           "(2,357 Soccer markets in tracked DB).",
        "espn_segment": None,  # multi-league (eng.1, esp.1, ...); no single key
        "model_family": "poisson_goals_3way",
        "structure": "3-way (home/draw/away)",
        "status": "model_ready",
        "betting_gate": "requires 3-way slate support + frozen spec; "
                        "binary slate must never price soccer",
    },
    "Tennis": {
        "category": "Tennis",
        "kalshi_series": ["KXITFMATCH", "KXITFWMATCH", "KXITFSETWINNER",
                          "KXITFWSETWINNER", "KXITFDOUBLES", "KXITFWDOUBLES",
                          "KXSIXKINGSMATCH"],
        "kalshi_evidence": "KXITFMATCH titles: 'Pyotr Nesterov wins' pairs; "
                           "KXSIXKINGSMATCH: 'Alexander Zverev wins' vs "
                           "'Novak Djokovic wins'. No ATP/WTA series "
                           "evidence in the demo DB.",
        "espn_segment": None,  # player structure; no team_stats path
        "model_family": "elo_logistic_sets",
        "structure": "binary (best-of sets)",
        "status": "model_ready",
        "betting_gate": "requires player-rating store + frozen spec",
    },
    "Golf": {
        "category": "Golf",
        "kalshi_series": ["KXPGATOUR"],
        "kalshi_evidence": "KXPGATOUR-MAST27-BKOE: 'Masters Tournament: "
                           "Brooks Koepka wins' (outright field market).",
        "espn_segment": None,  # field structure; no team_stats path
        "model_family": "field_softmax",
        "structure": "multi-competitor outright (field)",
        "status": "research_only",
        "betting_gate": "requires field model calibration + frozen spec",
    },
    "MMA": {
        "category": "MMA",
        "kalshi_series": [],
        "kalshi_evidence": "NO evidenced series in the tracked DB. "
                           "KXPREMMATCH is Premiership Rugby (Northampton "
                           "Saints v Harlequin FC), not MMA. No ticker is "
                           "invented; token heuristics classify future "
                           "UFC/MMA tickers if they appear.",
        "espn_segment": None,
        "model_family": "rating_logistic",
        "structure": "binary (single fight)",
        "status": "research_only",
        "betting_gate": "blocked on evidenced series + rating store + "
                        "frozen spec",
    },
    "Cricket": {
        "category": "Cricket",
        "kalshi_series": ["KXT20MATCH", "KXODIMATCH", "KXWODIMATCH", "KXWT20"],
        "kalshi_evidence": "KXT20MATCH: 'Melbourne Pirates wins' pairs; "
                           "KXODIMATCH/KXWODIMATCH: domestic ODI pairs "
                           "(incl. 'Uttarakhand Women wins').",
        "espn_segment": None,  # ESPNcricinfo is a separate API family
        "model_family": "normal_margin_runs",
        "structure": "binary (limited-overs; ties possible but rare)",
        "status": "research_only",
        "betting_gate": "requires format-specific calibration + frozen spec",
    },
    "Boxing": {
        "category": "Boxing",
        "kalshi_series": ["KXBOXING"],
        "kalshi_evidence": "KXBOXING titles: 'Jean Carlos Vargas wins' / "
                           "'Daiya Kira wins' pairs (8 rows).",
        "espn_segment": None,
        "model_family": "rating_logistic",
        "structure": "binary (single fight; draws possible but rare)",
        "status": "research_only",
        "betting_gate": "requires rating store + frozen spec",
    },
    "Rugby": {
        "category": "Rugby",
        "kalshi_series": ["KXPREMMATCH"],
        "kalshi_evidence": "KXPREMMATCH titles: 'Northampton Saints wins' / "
                           "'Harlequin FC wins', 'Gloucester wins' / "
                           "'Bristol Bears wins' (Premiership Rugby pairs).",
        "espn_segment": None,
        "model_family": "normal_margin_points_3way",
        "structure": "3-way (draws possible in rugby union)",
        "status": "research_only",
        "betting_gate": "requires league feed + calibration + frozen spec",
    },
}

# Sports whose Kalshi GAME markets are binary two-leg pairs and therefore
# *structurally* compatible with the market slate (betting still gated).
BINARY_SLATE_COMPATIBLE = ("NHL", "Tennis", "Boxing", "MMA")
# Sports with draws / multi-competitor structure: the binary slate must
# never price them (adding them to GAME_SERIES_LEAGUE would be a bug).
NONBINARY_STRUCTURES = ("Soccer", "Golf", "Cricket", "Rugby")


# ---------------------------------------------------------------------------
# Pure models. Each returns None on missing/invalid inputs (never raises on
# bad data, never invents a number) so callers fail closed.
# ---------------------------------------------------------------------------
def _logistic(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def _poisson_pmf(k: int, lam: float) -> float:
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    # log-space pmf for numerical safety at small k
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))


def soccer_poisson(home_xg: float | None, away_xg: float | None,
                   max_goals: int = 8) -> dict | None:
    """Independent-Poisson 3-way outcome probabilities (Dixon-Coles-lite).

    Returns {p_home, p_draw, p_away, expected_home_goals, expected_away_goals}
    or None when either expected-goals input is missing/invalid. The
    independent-Poisson assumption ignores the low-score correlation that
    Dixon-Coles rho corrects; that correction is future work and is NOT
    silently approximated here.
    """
    if home_xg is None or away_xg is None:
        return None
    try:
        hx, ax = float(home_xg), float(away_xg)
    except (TypeError, ValueError):
        return None
    if hx < 0 or ax < 0 or not (math.isfinite(hx) and math.isfinite(ax)):
        return None
    p_home = p_draw = p_away = 0.0
    for h in range(max_goals + 1):
        ph = _poisson_pmf(h, hx)
        for a in range(max_goals + 1):
            pa = _poisson_pmf(a, ax)
            joint = ph * pa
            if h > a:
                p_home += joint
            elif h == a:
                p_draw += joint
            else:
                p_away += joint
    total = p_home + p_draw + p_away
    if total <= 0:
        return None
    return {"p_home": p_home / total, "p_draw": p_draw / total,
            "p_away": p_away / total,
            "expected_home_goals": hx, "expected_away_goals": ax,
            "model": "independent Poisson (Dixon-Coles rho: future work)"}


def nhl_margin_prob(home_net_goals: float | None, away_net_goals: float | None,
                    hca_goals: float = 0.0, sd_goals: float = 2.5) -> float | None:
    """P(home wins) from per-game goal differentials (Normal margin).

    Mirrors ``estimators.estimator_a`` shape with goals as the unit; the
    caller should pass the pinned HCA (0 for neutral-venue slate pricing).
    ``sd_goals`` defaults to the VERIFY prior in estimators.MARGIN_SD["NHL"].
    """
    if home_net_goals is None or away_net_goals is None:
        return None
    try:
        exp_margin = (float(home_net_goals) - float(away_net_goals)) / 2.0 \
            + float(hca_goals)
        sd = float(sd_goals)
    except (TypeError, ValueError):
        return None
    if sd <= 0 or not math.isfinite(exp_margin):
        return None
    return 0.5 * (1.0 + math.erf((exp_margin / sd) / math.sqrt(2.0)))


def elo_win_prob(rating_a: float | None, rating_b: float | None,
                 scale: float = 400.0) -> float | None:
    """Elo logistic win probability (tennis sets, MMA, boxing).

    ``scale`` is the standard Elo divisor (400). Ratings must be measured
    from results; this function never fabricates them.
    """
    if rating_a is None or rating_b is None:
        return None
    try:
        diff = (float(rating_a) - float(rating_b)) / float(scale)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    if not math.isfinite(diff):
        return None
    return _logistic(diff * math.log(10.0))


def field_softmax(ratings: dict[str, float] | None) -> dict[str, float] | None:
    """Outright probabilities for a multi-competitor field (golf).

    Softmax over ratings (higher rating = stronger). Returns None for an
    empty/missing field. Probabilities sum to 1 by construction.
    """
    if not ratings:
        return None
    try:
        vals = {str(k): float(v) for k, v in ratings.items()}
    except (TypeError, ValueError):
        return None
    if not vals or any(not math.isfinite(v) for v in vals.values()):
        return None
    mx = max(vals.values())
    weights = {k: math.exp(v - mx) for k, v in vals.items()}
    total = sum(weights.values())
    if total <= 0:
        return None
    return {k: w / total for k, w in weights.items()}


def rugby_margin_3way(home_net: float | None, away_net: float | None,
                      hca_points: float = 0.0, sd_points: float = 14.0,
                      draw_band_points: float = 1.0) -> dict | None:
    """3-way Normal-margin probabilities for rugby (draws possible).

    P(draw) is the mass within +/- ``draw_band_points`` of zero margin.
    SD/band are VERIFY priors (see estimators.MARGIN_SD["Rugby"]).
    """
    if home_net is None or away_net is None:
        return None
    try:
        exp_margin = (float(home_net) - float(away_net)) / 2.0 + float(hca_points)
        sd = float(sd_points)
        band = float(draw_band_points)
    except (TypeError, ValueError):
        return None
    if sd <= 0 or band < 0 or not math.isfinite(exp_margin):
        return None

    def cdf(x: float) -> float:  # P(margin <= x)
        return 0.5 * (1.0 + math.erf(((x - exp_margin) / sd) / math.sqrt(2.0)))

    p_home = 1.0 - cdf(band)
    p_draw = cdf(band) - cdf(-band)
    p_away = cdf(-band)
    return {"p_home": p_home, "p_draw": p_draw, "p_away": p_away,
            "expected_home_margin": exp_margin,
            "model": "Normal margin with draw band (VERIFY priors)"}


def cricket_margin_prob(home_net_runs: float | None, away_net_runs: float | None,
                        sd_runs: float = 40.0) -> float | None:
    """Crude P(home wins) from run differentials (VERIFY prior, research-only).

    Limited-overs cricket win probability depends on wickets as well as
    runs; this Normal-margin shape is a deliberately crude prior whose
    calibration is future work. Returns None on missing inputs.
    """
    if home_net_runs is None or away_net_runs is None:
        return None
    try:
        exp_margin = (float(home_net_runs) - float(away_net_runs)) / 2.0
        sd = float(sd_runs)
    except (TypeError, ValueError):
        return None
    if sd <= 0 or not math.isfinite(exp_margin):
        return None
    return 0.5 * (1.0 + math.erf((exp_margin / sd) / math.sqrt(2.0)))


# ---------------------------------------------------------------------------
# Read-only audits (mode=ro connections; SELECTs only; no writes).
# ---------------------------------------------------------------------------
def _rows(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params)]


def audit_coverage(conn) -> dict:
    """Per-sport coverage: markets, books, resolutions, games, stats, signals.

    Read-only. Every count is derived from stored rows; sports with no rows
    report zeros (never an error) so the audit itself cannot crash a cycle.
    """
    out: dict[str, dict] = {}
    for sport, reg in SPORT_REGISTRY.items():
        cat = reg["category"]
        mkts = _rows(conn, "SELECT yes_bid, yes_ask, open_interest FROM markets "
                           "WHERE category=?", (cat,))
        n = len(mkts)
        two_sided = sum(1 for r in mkts
                        if r["yes_bid"] is not None and r["yes_ask"] is not None
                        and 0.0 < float(r["yes_bid"]) <= float(r["yes_ask"]) < 1.0)
        oi_positive = sum(1 for r in mkts if (r["open_interest"] or 0) > 0)
        resolutions = conn.execute(
            "SELECT count(*) FROM market_resolutions WHERE category=?",
            (cat,)).fetchone()[0]
        games = conn.execute(
            "SELECT count(*) FROM games WHERE league=?", (sport,)).fetchone()[0]
        stats = conn.execute(
            "SELECT count(*) FROM team_stats WHERE league=?",
            (sport,)).fetchone()[0]
        signals = conn.execute(
            "SELECT count(*) FROM signals s JOIN markets m ON m.ticker=s.ticker "
            "WHERE m.category=?", (cat,)).fetchone()[0]
        trades = conn.execute(
            "SELECT count(*) FROM trades WHERE category=?",
            (cat,)).fetchone()[0]
        # Series-level evidence: rows ingested before this session's
        # categorization carry category='Other' (golf/boxing/rugby), so the
        # stored-category count alone understates what exists. Count by the
        # evidenced series prefixes instead of trusting the stored label.
        series_markets = 0
        for prefix in reg["kalshi_series"]:
            series_markets += conn.execute(
                "SELECT count(*) FROM markets WHERE series_ticker LIKE ?",
                (prefix + "%",)).fetchone()[0]
        out[sport] = {
            "category": cat, "status": reg["status"],
            "markets": n, "series_markets": series_markets,
            "two_sided_rate": round(two_sided / n, 4) if n else None,
            "open_interest_positive": oi_positive,
            "resolutions": resolutions, "games": games,
            "team_stats_rows": stats, "signals": signals, "trades": trades,
            "betting_gate": reg["betting_gate"],
        }
    return out


def _finding(level: str, code: str, detail: str, **extra) -> dict:
    out = {"level": level, "code": code, "detail": detail}
    out.update(extra)
    return out


def _team_suffix(ticker: str) -> str:
    return str(ticker).rsplit("-", 1)[-1]


def _winning_team(ticker: str, side: str, pair_tickers: list[str]) -> str | None:
    """Team whose win pays this (ticker, side) holder, binary pairs only."""
    if len(pair_tickers) != 2:
        return None
    if (side or "yes").lower() == "yes":
        return _team_suffix(ticker)
    others = [t for t in pair_tickers if t != ticker]
    return _team_suffix(others[0]) if others else None


def audit_trade_position_integrity(conn, *, now_ts: float | None = None) -> dict:
    """Read-only trades<->positions correlation audit.

    Invariants (owner directive): every trade must correlate to a BET signal
    with matching ticker+side and to a stored market row; no event may carry
    open exposure on both outcomes (HEDGE) or stacked same-direction
    exposure (DUPLICATE); stale open trades (event date in the past) are
    flagged for the exit/settlement path. This audit never places, cancels,
    or hedges anything — it only reports. Complements #377's auditor
    (unmerged branch); integration should keep one.
    """
    now_ts = time.time() if now_ts is None else float(now_ts)
    findings: list[dict] = []
    trade_rows = _rows(
        conn,
        "SELECT t.id, t.signal_id, t.ticker, t.side, t.units, t.status, "
        "t.kalshi_order_id, t.source, t.strategy_id, t.placed_at, "
        "s.decision AS sig_decision, s.side AS sig_side, s.ticker AS sig_ticker, "
        "m.ticker AS market_ticker, m.event_ticker AS event_ticker, "
        "m.close_time AS close_time "
        "FROM trades t "
        "LEFT JOIN signals s ON s.id = t.signal_id "
        "LEFT JOIN markets m ON m.ticker = t.ticker")
    open_statuses = set(OPEN_TRADE_STATUSES)

    for t in trade_rows:
        missing = []
        if t["signal_id"] is None or t["sig_decision"] is None:
            missing.append("signal")
        if t["market_ticker"] is None:
            missing.append("market")
        if missing:
            findings.append(_finding(
                "ERROR", "ORPHAN_TRADE",
                f"trade {t['id']} ({t['ticker']}) has no correlating "
                f"{'/'.join(missing)} row",
                trade_id=t["id"], ticker=t["ticker"]))
            continue
        if (t["sig_decision"] != "BET" or t["sig_side"] != t["side"]
                or t["sig_ticker"] != t["ticker"]):
            findings.append(_finding(
                "ERROR", "SIGNAL_MISMATCH",
                f"trade {t['id']} ({t['ticker']} {t['side']}) does not "
                f"correlate to a BET signal with matching ticker+side "
                f"(signal {t['signal_id']}: decision={t['sig_decision']}, "
                f"side={t['sig_side']}, ticker={t['sig_ticker']})",
                trade_id=t["id"], signal_id=t["signal_id"],
                ticker=t["ticker"]))
        if (t["status"] in open_statuses and t["source"] == "kalshi_demo"
                and not t["kalshi_order_id"]):
            findings.append(_finding(
                "WARN", "UNCONFIRMED_EXCHANGE_ORDER",
                f"open trade {t['id']} ({t['ticker']}) has no "
                "kalshi_order_id; exchange fill unconfirmed",
                trade_id=t["id"], ticker=t["ticker"]))
        # Stale: close_time in the past but the trade is still open.
        if t["status"] in open_statuses and t["close_time"]:
            try:
                close_epoch = time.mktime(
                    time.strptime(str(t["close_time"])[:19], "%Y-%m-%dT%H:%M:%S"))
            except (ValueError, TypeError):
                close_epoch = None
            if close_epoch is not None and close_epoch < now_ts:
                findings.append(_finding(
                    "WARN", "STALE_OPEN_TRADE",
                    f"open trade {t['id']} ({t['ticker']}) closed "
                    f"{t['close_time']} but is still '{t['status']}'; "
                    "exit/settlement path must resolve it (never back-fill)",
                    trade_id=t["id"], ticker=t["ticker"],
                    close_time=t["close_time"]))

    by_event: dict[str, list[dict]] = {}
    for t in trade_rows:
        if t["status"] in open_statuses and t["event_ticker"]:
            by_event.setdefault(t["event_ticker"], []).append(t)
    for event_ticker, legs in sorted(by_event.items()):
        if len(legs) < 2:
            continue
        tickers = [r["ticker"] for r in _rows(
            conn, "SELECT ticker FROM markets WHERE event_ticker=?",
            (event_ticker,))]
        if len(tickers) == 2:
            by_team: dict[str, list[dict]] = {}
            for leg in legs:
                team = _winning_team(leg["ticker"], leg["side"], tickers)
                if team:
                    by_team.setdefault(team, []).append(leg)
            if len(by_team) > 1:
                ids = [leg["id"] for leg in legs]
                findings.append(_finding(
                    "ERROR", "HEDGE_PAIR",
                    f"event {event_ticker} has open exposure on BOTH "
                    f"outcomes {sorted(by_team)} via trades {ids}; hedging "
                    "is out of policy (never add an offsetting order)",
                    trade_ids=ids, event_ticker=event_ticker))
            for team, team_legs in sorted(by_team.items()):
                if len(team_legs) > 1:
                    units = sum(float(l["units"] or 0) for l in team_legs)
                    findings.append(_finding(
                        "WARN", "DUPLICATE_EXPOSURE",
                        f"event {event_ticker}: {len(team_legs)} open trades "
                        f"back {team} (trades {[l['id'] for l in team_legs]}, "
                        f"{units:.2f} units) — same outcome stacked",
                        trade_ids=[l["id"] for l in team_legs],
                        event_ticker=event_ticker, units_total=units))
        else:
            findings.append(_finding(
                "WARN", "NONBINARY_EVENT_STACK",
                f"event {event_ticker} has {len(legs)} open trades "
                f"{[l['id'] for l in legs]} on a non-binary event",
                trade_ids=[l["id"] for l in legs],
                event_ticker=event_ticker))

    bet_orphans = _rows(
        conn,
        "SELECT s.id, s.ticker FROM signals s LEFT JOIN trades t "
        "ON t.signal_id = s.id WHERE s.decision = 'BET' AND t.id IS NULL "
        "ORDER BY s.id")
    if bet_orphans:
        findings.append(_finding(
            "INFO", "BET_WITHOUT_TRADE",
            f"{len(bet_orphans)} BET signal(s) have no correlating trade "
            "(expected on failed/geo-blocked order attempts; verify each "
            f"has a limitations_log entry): "
            f"{[(b['id'], b['ticker']) for b in bet_orphans[:20]]}",
            signal_ids=[b["id"] for b in bet_orphans]))

    counts: dict[str, int] = {}
    for f in findings:
        counts[f["level"]] = counts.get(f["level"], 0) + 1
    return {
        "trades_total": len(trade_rows),
        "open_trades": sum(1 for t in trade_rows if t["status"] in open_statuses),
        "finding_counts_by_level": counts,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """Read-only CLI: python -m savehumanity.sport_coverage__sh6a0f7ee3 [--db P] [--json]

    Prints the 8-sport coverage table and the trade/position integrity audit
    for the given (default: tracked) database. Opens the DB read-only; no
    row is ever written and no order path is touched.
    """
    import argparse
    import json as _json
    import sys
    from pathlib import Path

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.db)
    if not path.exists():
        print(f"missing db: {path}", file=sys.stderr)
        return 2
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        coverage = audit_coverage(conn)
        integrity = audit_trade_position_integrity(conn)
    finally:
        conn.close()
    if args.json:
        print(_json.dumps({"coverage": coverage, "integrity": integrity}, indent=2))
        return 0
    print(f"# Coverage audit — {path}\n")
    print("| sport | status | markets(cat) | markets(series) | two-sided | "
          "resolutions | games | stats | signals | trades |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for sport, row in coverage.items():
        rate = "n/a" if row["two_sided_rate"] is None else f"{row['two_sided_rate']:.1%}"
        print(f"| {sport} | {row['status']} | {row['markets']} | "
              f"{row['series_markets']} | {rate} | "
              f"{row['resolutions']} | {row['games']} | {row['team_stats_rows']} | "
              f"{row['signals']} | {row['trades']} |")
    print("\n## Betting gates (nothing below is order-enabled)\n")
    for sport, row in coverage.items():
        print(f"- **{sport}**: {row['betting_gate']}")
    print("\n## Trade/position integrity\n")
    print(f"- trades: {integrity['trades_total']}, open: {integrity['open_trades']}")
    print(f"- findings by level: {integrity['finding_counts_by_level']}")
    for f in integrity["findings"]:
        print(f"- [{f['level']}] {f['code']}: {f['detail']}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())
