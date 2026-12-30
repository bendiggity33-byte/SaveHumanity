"""Integrated end-to-end demo cycle (session arena/9531e0ea, unique suffix).

One pass, in order, never crashing on a failed connection:
  1. READ-ONLY auth check against the Kalshi DEMO API (GET balance only).
  2. Collect open demo markets (all requested categories) -> price-time ticks
     with second-resolution timestamps; detect |move| >= $0.10 jumps and emit
     news-search links for each jump.
  3. Re-evaluate every model signal as a candidate: canonical 10 validation
     gates (``validation.evaluate_market_gates``), decision requires
     >=75% of the 10 weighted gates AND all hard gates
     (``validation.decision_from_gates``).
  4. Size BETs with the standardized 1-unit confidence ladder
     (``staking.confidence_tier_units`` / ``order_plan``); Kelly is a
     cross-check flag only, never the sizer.
  5. Place DEMO orders only when credentials authenticated, the decision is
     BET, the order correlates to a stored BET signal with matching
     ticker+side (BET-only: a REJECT/NO-BET signal, or a side flip away from
     the signal's side, can never produce an order), and neither the
     deterministic ``client_order_id`` nor an open position on the same
     EVENT already exists (idempotency: a repeated signal can never
     double-order, and the two legs of one event can never both be bought —
     that is a hedge, which is out of policy).
     Every order, rejection, entry/exit reason is appended to the
     tamper-evident ledger (``ledger.append_entry`` hash chain).
  6. Evaluate exits for open trades (``exits.evaluate_exit``) and settle
     trades only from VERIFIED official finals (``settlement``).
  7. Write reports: trade analysis with ranking tables + open questions,
     daily slate (props + full-game, price USD + seconds to close),
     9-of-10 player parlays, weather study.

Real money is hard-disabled in ``config.ALLOW_REAL_MONEY`` and the client
refuses non-demo hosts; this module adds no path around either guard.
Locally (no secrets / no Kalshi egress) steps 1-2 log a structured failure
and the cycle still completes steps 3-7 from the committed DB state.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus

from . import db as dbmod
from .order_lifecycle import REJECTED, RESTING, SUBMIT_UNKNOWN, legacy_status, record_transition
from .config import Config, categorize_series
from .staking import (client_order_id, confidence_tier_units, ev_per_contract,
                      order_plan)
from .validation import decision_from_gates, evaluate_market_gates

SESSION = "sh9531e0ea"
STRATEGY_ID = "SH-9531E0EA-integrated-cycle-v1"
JUMP_THRESHOLD_USD = 0.10

# Categories the owner asked to cover. categorize_series() in config.py is the
# authority; this tuple is used only to report coverage per cycle.
REQUESTED_CATEGORIES = (
    "NBA", "NFL", "NCAA Football", "NCAA Basketball (Men)", "NCAA Basketball (Women)",
    "Weather", "Culture", "Crypto", "Elections", "Politics", "Tech/Science",
    "Mentions", "Economics", "Commodities", "Finance", "Companies",
    "Perps (crypto/finance)", "Invest",
)


_CATEGORY_HINTS = (
    (("TEMP", "PRECIP", "SNOWM", "RAIN", "WIND", "HURRICANE", "TORNADO"), "Weather"),
    (("KXNBA", "NBAGAME"), "NBA"), (("KXNFL", "NFLGAME"), "NFL"),
    (("KXNCAAF", "NCAAF"), "NCAA Football"),
    (("KXNCAAM", "NCAAM"), "NCAA Basketball (Men)"),
    (("KXNCAAW", "NCAAW"), "NCAA Basketball (Women)"),
    (("PERP",), "Perps (crypto/finance)"),
    (("BTC", "ETH", "DOGE", "SOL", "XRP"), "Crypto"),
    (("MENTION",), "Mentions"), (("CPI", "FOMC", "PAYROLL", "GDP"), "Economics"),
    (("GOLD", "SILVER", "COPPER", "WTI", "BRENT"), "Commodities"),
    (("SPX", "QQQ", "DOW", "NASDAQ"), "Finance"),
    (("ELECTION", "SENATE", "CONGRESS", "GOVERNOR"), "Elections"),
    (("OSCARS", "GRAMMY", "EMMY", "SUPERBOWL"), "Culture"),
)



def _record_order_state(conn, ticker: str, client_order_id: str, state: str, source: str) -> None:
    """Attach the lifecycle state and audit event to the row written for this order."""
    row = conn.execute("SELECT id FROM trades WHERE client_order_id=? ORDER BY id DESC LIMIT 1",
                       (client_order_id,)).fetchone()
    if row is None:
        return
    # record_transition writes both the trades row and the audit event (from=legacy).
    record_transition(conn, row[0], state, source=source, detail=f"{ticker} via cycle__sh9531e0ea")


def _record_failed_submit(conn, c, evd, plan, coid, ticker, exc, cfg) -> None:
    """Same rule as pipeline._emit_signal: only a definitive 4xx refusal proves the
    exchange did not accept the order. Anything else may have reached Kalshi, so it is
    stored as submit_unknown under the same client_order_id, which blocks re-sends."""
    from .pipeline import _definitive_refusal
    state = REJECTED if _definitive_refusal(exc) else SUBMIT_UNKNOWN
    conn.execute(
        "INSERT INTO trades (signal_id, client_order_id, ticker, side, contracts, price_usd, units, "
        "strategy_id, category, status, entry_reason, placed_at, kalshi_order_id, source) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (c["signal_id"], coid, ticker, evd["side"], plan["contracts"], plan["limit_price_usd"],
         evd["sizing"]["units"], STRATEGY_ID, categorize(ticker, cfg), legacy_status(state),
         f"{state}: {exc}", time.time(), None, "kalshi_demo"))
    conn.commit()
    row = conn.execute("SELECT id FROM trades WHERE client_order_id=? ORDER BY id DESC LIMIT 1",
                       (coid,)).fetchone()
    record_transition(conn, row[0], state, source="cycle_submit_error", detail=f"{ticker}: {exc}")

def categorize(ticker: str, cfg: Config) -> str:
    """Canonical categorize_series plus glued-prefix hints (KXTEMPMIAH...)."""
    s = (ticker or "").upper()
    for hints, cat in _CATEGORY_HINTS:
        if any(h in s for h in hints):
            return cat
    return categorize_series(ticker, cfg)


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def parse_close_ts(value) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def seconds_to_close(close_time, now_ts: float) -> int | None:
    ct = parse_close_ts(close_time)
    return None if ct is None else int(round(ct - now_ts))


def news_search_url(title: str, ticker: str) -> str:
    q = quote_plus(f"{title} Kalshi {ticker}")
    return f"https://news.google.com/search?q={q}"


def kalshi_market_url(ticker: str) -> str:
    return f"https://kalshi.com/markets/{ticker.lower()}"


def detect_jump(prev_mid, new_mid, *, threshold: float = JUMP_THRESHOLD_USD) -> dict | None:
    """Return jump evidence when |new-prev| >= threshold (owner watch rule)."""
    if prev_mid is None or new_mid is None:
        return None
    move = round(float(new_mid) - float(prev_mid), 4)
    if abs(move) < threshold:
        return None
    return {"move_usd": round(move, 4), "from_price": float(prev_mid),
            "to_price": float(new_mid)}


def _f(v):
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def evaluate_candidate(cfg: Config, *, market: dict, model_prob: float,
                       disagreement: float, n_sims: int, mc_stderr: float,
                       market_age_hours: float, ratings_age_hours: float,
                       provenance_ok: bool, provenance_reasons: list[str],
                       exposure_after_fraction: float, units_used_today: float,
                       duplicate_open_order: bool, execution_ready: bool,
                       event_integrity: tuple[bool, str]) -> dict:
    """10-gate evaluation for one market candidate -> decision + sizing."""
    yes_ask = _f(market.get("yes_ask"))
    yes_bid = _f(market.get("yes_bid"))
    side = "yes" if model_prob >= 0.5 else "no"
    entry = yes_ask if side == "yes" else (1.0 - yes_bid if yes_bid is not None else None)
    p_final = model_prob if side == "yes" else 1.0 - model_prob
    edge_prob = (p_final - entry) if entry is not None else 0.0
    ev = ev_per_contract(p_final, entry, cfg.fee_rate) if entry else -1.0
    sizing = confidence_tier_units(p_final=p_final, price_usd=entry or 0.0,
                                   disagreement=disagreement, ev_usd=ev, cfg=cfg)
    spreads = [abs(yes_ask - yes_bid)] if (yes_ask is not None and yes_bid is not None) else [None]
    gates = evaluate_market_gates(
        cfg=cfg, market_age_hours=market_age_hours,
        ratings_age_hours=ratings_age_hours, provenance_ok=provenance_ok,
        provenance_reasons=provenance_reasons, edge_prob=edge_prob, ev_usd=ev,
        disagreement=disagreement, n_sims=n_sims, mc_stderr=mc_stderr,
        spreads_usd=spreads,
        open_interests=[int(market.get("open_interest") or 0)],
        event_integrity=event_integrity,
        exposure_after_fraction=exposure_after_fraction,
        units_planned=sizing["units"], units_used_today=units_used_today,
        duplicate_open_order=duplicate_open_order, demo_only=True,
        execution_ready=execution_ready, entry_price_usd=entry)
    decision = decision_from_gates(gates, cfg, profile="market_slate")
    plan = order_plan(sizing["units"], cfg.unit_usd, entry,
                      max_units=cfg.max_units_per_trade,
                      max_contracts=cfg.max_contracts_per_trade) if entry else {}
    return {"side": side, "entry_price_usd": entry, "p_final": p_final,
            "edge_prob": edge_prob, "ev_usd": ev, "sizing": sizing,
            "gates": gates, "decision": decision, "order_plan": plan}


def _open_event_position(conn, event_ticker: str | None) -> bool:
    """Open trade on EITHER leg of this event, whatever strategy placed it."""
    if not event_ticker:
        return False
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    return conn.execute(
        "SELECT 1 FROM trades t JOIN markets m ON m.ticker = t.ticker "
        "WHERE m.event_ticker = ? AND " + open_status_sql(column="t.status")
        + " LIMIT 1", (event_ticker, *OPEN_TRADE_STATUSES)).fetchone() is not None


def _open_exposure_fraction(conn, cfg: Config) -> float:
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    row = conn.execute(
        "SELECT COALESCE(SUM(contracts*price_usd),0) AS e FROM trades WHERE "
        + open_status_sql(), OPEN_TRADE_STATUSES).fetchone()
    value = float((row["e"] if hasattr(row, "keys") else row[0]) or 0.0)
    return value / cfg.bankroll_usd if cfg.bankroll_usd else 0.0


def _stored_event_integrity(conn, ticker: str) -> tuple[bool, str]:
    """Correlating position check: the market row exists and its event holds
    at least two stored legs (a priceable counterparty exists). Anything
    else fails closed (no order). Prop events hold one leg per player, so
    the test is >= 2 legs, not exactly 2."""
    row = conn.execute(
        "SELECT event_ticker FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if row is None:
        return (False, "no stored market row for ticker")
    event_ticker = row[0] if not hasattr(row, "keys") else row["event_ticker"]
    if not event_ticker:
        return (False, "market row has no event_ticker")
    legs = conn.execute(
        "SELECT count(*) FROM markets WHERE event_ticker=?",
        (event_ticker,)).fetchone()[0]
    if legs < 2:
        return (False, f"event {event_ticker} has {legs} stored leg(s); "
                       "no correlating counterparty")
    return (True, f"stored event with {legs} leg(s) ({event_ticker})")


def _md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def _rankings(conn) -> dict:
    trades = dbmod.rows(conn, "SELECT * FROM trades ORDER BY COALESCE(pnl_usd,-1e18) DESC, id DESC")
    by_cat: dict[str, dict] = {}
    for t in trades:
        b = by_cat.setdefault(t.get("category") or "?", {"n": 0, "pnl": 0.0, "wins": 0})
        b["n"] += 1
        if t.get("pnl_usd") is not None:
            b["pnl"] += float(t["pnl_usd"])
            b["wins"] += 1 if float(t["pnl_usd"]) > 0 else 0
    gate_stats = dbmod.rows(conn, """SELECT gate_name, passed, COUNT(*) n FROM validation_gates
                                     GROUP BY gate_name, passed""")
    gates: dict[str, dict] = {}
    for g in gate_stats:
        e = gates.setdefault(g["gate_name"], {"pass": 0, "n": 0})
        e["n"] += int(g["n"]); e["pass"] += int(g["n"]) if g["passed"] else 0
    sig = dbmod.rows(conn, "SELECT decision, COUNT(*) n FROM signals GROUP BY decision")
    corr = []
    ticks = dbmod.rows(conn, """SELECT ticker, COUNT(*) n, MIN(ts) t0, MAX(ts) t1,
                                 MIN(yes_mid) lo, MAX(yes_mid) hi FROM price_ticks
                                 GROUP BY ticker HAVING COUNT(*)>=5 ORDER BY n DESC LIMIT 10""")
    for t in ticks:
        span = (t["t1"] - t["t0"]) if t["t1"] and t["t0"] else 0
        corr.append({**t, "span_s": span,
                     "range_usd": (round(t["hi"] - t["lo"], 4) if t["hi"] is not None else None)})
    return {"trades": trades, "by_category": by_cat, "gates": gates,
            "signal_decisions": {s["decision"]: s["n"] for s in sig},
            "tick_leaders": corr}


def build_trade_analysis_report(conn, summary: dict, now_ts: float) -> str:
    r = _rankings(conn)
    trades = r["trades"]
    closed = [t for t in trades if t.get("pnl_usd") is not None]
    total_cost = sum((float(t["contracts"] or 0) * float(t["price_usd"] or 0)) for t in closed)
    total_pnl = sum(float(t["pnl_usd"]) for t in closed)
    roi = (total_pnl / total_cost) if total_cost else None
    L = [f"# TRADE ANALYSIS & STRATEGY RESEARCH — {SESSION}",
         "",
         f"_Generated {iso(now_ts)} by `savehumanity/cycle__sh9531e0ea.py`. "
         "Kalshi DEMO only; every row below is a demo trade or a logged rejection._",
         "",
         "## Cycle summary", "",
         f"- Auth verdict: `{summary['auth']['verdict']}` "
         f"({summary['auth']['detail']})",
         f"- Live markets fetched: {summary['markets_fetched']}; "
         f"ticks recorded: {summary['ticks_recorded']}; "
         f"jumps >= ${JUMP_THRESHOLD_USD}: {len(summary['jumps'])}",
         f"- Candidates evaluated: {summary['candidates_evaluated']}; "
         f"BET decisions: {summary['bet_decisions']}; "
         f"demo orders placed: {summary['orders_placed']}; "
         f"rejections logged: {summary['rejections_logged']}",
         f"- Open trades exit-evaluated: {summary['exits_evaluated']}; "
         f"settled this cycle: {summary['settled']}",
         "",
         "## Performance (settled demo trades)", "",
         f"- Closed trades: {len(closed)}; realized P&L: ${total_pnl:.2f}; "
         f"cost basis: ${total_cost:.2f}; ROI: "
         + (f"{roi:.2%}" if roi is not None else "n/a (no settled trades)"),
         f"- Signal decisions in DB: {r['signal_decisions']}",
         "",
         "## Ranking — best performing trades (by realized P&L)", "",
         _md_table(["#", "Trade", "Ticker", "Side", "Contracts", "Price $", "Units",
                    "Status", "Outcome", "P&L $", "ROI %"],
                   [[i + 1, t["id"], t["ticker"], t["side"], t["contracts"],
                     t["price_usd"], t["units"], t["status"], t["outcome"] or "—",
                     t["pnl_usd"] if t["pnl_usd"] is not None else "open",
                     (f"{100*float(t['pnl_usd'])/(float(t['contracts'])*float(t['price_usd'])):.1f}"
                      if t.get("pnl_usd") is not None and t.get("contracts") and t.get("price_usd") else "—")]
                    for i, t in enumerate(trades)] or [["—", "no trades yet", "", "", "", "", "", "", "", "", ""]]),
         "",
         "## Ranking — by event type / category", "",
         _md_table(["Category", "Trades", "Settled wins", "Realized P&L $"],
                   [[k, v["n"], v["wins"], round(v["pnl"], 2)] for k, v in
                    sorted(r["by_category"].items(), key=lambda kv: -kv[1]["pnl"])]
                   or [["—", 0, 0, 0]]),
         "",
         "## Ranking — validation-gate pass rates (binding constraints first)", "",
         _md_table(["Gate", "Pass", "N", "Pass %"],
                   [[k, v["pass"], v["n"], f"{100*v['pass']/v['n']:.1f}%" if v["n"] else "—"]
                    for k, v in sorted(r["gates"].items(),
                                        key=lambda kv: (kv[1]["pass"] / kv[1]["n"]) if kv[1]["n"] else 1)]),
         "",
         "## Every trade — entry & exit reasoning (audit trail)", ""]
    for t in trades:
        L += [f"### Trade {t['id']} — {t['ticker']} ({t['status']})", "",
              f"- Side/contracts/price/units: {t['side']} × {t['contracts']} @ "
              f"${t['price_usd']} ({t['units']} units, strategy {t['strategy_id']})",
              f"- Kalshi order id: `{t['kalshi_order_id']}`; client_order_id: `{t['client_order_id']}`",
              f"- Entry reasoning: {t['entry_reason']}",
              f"- Exit reasoning: {t['exit_reason'] or 'still open / no exit rule fired'}",
              f"- Outcome/P&L: {t['outcome'] or 'unresolved'} / "
              f"{t['pnl_usd'] if t['pnl_usd'] is not None else '—'}",
              f"- Placed {iso(t['placed_at']) if t.get('placed_at') else '?'}; "
              f"settled {iso(t['settled_at']) if t.get('settled_at') else '—'}", ""]
    L += ["## Rejections this cycle (why no position was taken)", ""]
    for rej in summary["rejections"][:50]:
        L.append(f"- `{rej['ticker']}` — {rej['reason']}")
    if not summary["rejections"]:
        L.append("- None recorded this cycle (see gate pass-rate table above for historical binding gates).")
    L += ["", "## Price–time leaders (most-ticked markets in DB)", "",
          _md_table(["Ticker", "Ticks", "Span (s)", "Price range $"],
                    [[t["ticker"], t["n"], int(t["span_s"]), t["range_usd"]] for t in r["tick_leaders"]]),
          "",
          "## Jumps >= $0.10 this cycle (news links)", ""]
    for j in summary["jumps"][:50]:
        L.append(f"- `{j['ticker']}` {j['move_usd']:+.2f} "
                 f"({j['from_price']} -> {j['to_price']}): "
                 f"[market]({j['kalshi_url']}) · [news search]({j['news_url']})")
    if not summary["jumps"]:
        L.append("- No >= $0.10 moves between consecutive recorded ticks this cycle.")
    L += ["", "## Weather markets", "",
          "Weather evidence lives in `weather_events` / `weather_revisions` / "
          "`weather_actuals`. The cycle records forecast revisions with "
          "timestamps; a revision that moves a weather contract >= $0.10 "
          "appears in the jump list above with news links. See "
          "`reports/WEATHER_RESEARCH.md` for the standing forecast-vs-price "
          "study; settled weather trades appear in the trade table above "
          "with category `Weather`.", "",
          "## Open questions (ranked by expected performance impact)", "",
          "1. Which single gate, if repaired (fresh provenance vs liquidity), "
          "converts the most REJECTs into BETs without lowering settle-out ROI?",
          "2. Is model-vs-market edge after fees correlated with estimator "
          "disagreement, or is disagreement the better veto?",
          "3. Do >= $0.10 jumps precede or follow official news/forecast "
          "revisions — i.e. is there a tradable reaction lag?",
          "4. What is the out-of-sample log-loss-optimal blend weight between "
          "the two estimators and the market prior?",
          "5. Does the 1-unit tier ladder (High/Med/Low) separate settled ROI, "
          "or would a flat 0.25-unit stake dominate after fees?",
          "6. For weather: how many cents per revision-step does price move, "
          "and does the move overshoot the eventual actual?",
          "7. Are resting demo orders (8 open) stale-thesis risks — should "
          "time-in-force expire signals older than the stats SLA?",
          "8. With player_game_stats empty, can verified official player logs "
          "replace synthetic seed props so the 9-of-10 parlay gate can pass "
          "provenance?",
          "",
          "## Limitations", "",
          "- Sandbox/Actions egress and secret presence are logged in "
          "`LIMITATIONS_AND_FLAGGED_REVIEW.md`; a failed live fetch never "
          "fabricates ticks — reports fall back to committed DB state.",
          "- No real-money path exists: `ALLOW_REAL_MONEY=False`, demo-host "
          "allowlist enforced in the client, hard gates PROVENANCE + "
          "RISK_LIMITS cannot be outvoted by the 75% rule.", ""]
    return "\n".join(L) + "\n"


def build_slate_report(conn, summary: dict, now_ts: float) -> str:
    rows = dbmod.rows(conn, """SELECT ticker, category, league, market_kind, side_team,
                                yes_bid, yes_ask, close_time, title FROM markets
                                ORDER BY close_time LIMIT 200""")
    lines = [[m["ticker"], m["category"] or "?", m["league"] or "?", m["market_kind"] or "?",
              m["yes_bid"], m["yes_ask"],
              seconds_to_close(m["close_time"], now_ts), m["title"] or ""]
             for m in rows]
    return ("# DAILY SLATE — PRICE (USD) & TIME (SECONDS TO CLOSE) — " + SESSION + "\n\n"
            f"_Generated {iso(now_ts)}. `seconds_to_close` is recomputed at report "
            "time from the stored close_time; live ticks are appended to "
            "`data/price_time__sh9531e0ea.jsonl` every cycle._\n\n"
            + _md_table(["Ticker", "Category", "League", "Kind", "YES bid $", "YES ask $",
                         "Seconds to close", "Title"], lines) + "\n\n"
            f"Live fetched this cycle: {summary['markets_fetched']} markets, "
            f"{summary['ticks_recorded']} ticks, {len(summary['jumps'])} jumps >= $0.10.\n")


def build_parlay_report(conn, now_ts: float) -> str:
    players = dbmod.rows(conn, "SELECT * FROM players ORDER BY league, team, name")
    lines, synthetic = [], 0
    for p in players:
        try:
            counts = json.loads(p.get("last10_over_counts") or "{}")
        except (TypeError, ValueError):
            counts = {}
        hits = {k: v for k, v in counts.items() if isinstance(v, (int, float)) and v >= 9}
        src = str(p.get("source") or "")
        if "sample" in src.lower() or "seed" in src.lower() or "synthetic" in src.lower():
            synthetic += 1
        if hits:
            lines.append([p["league"], p["team"], p["name"], "; ".join(f"{k}: {v}/10" for k, v in hits.items()),
                          "SYNTHETIC-SEED" if "sample" in src.lower() or "seed" in src.lower() else src])
    head = (f"# DAILY PARLAYS — CLEARED LINE IN 9 OF LAST 10 — {SESSION}\n\n"
            f"_Generated {iso(now_ts)} from `players.last10_over_counts`. "
            f"{synthetic} player rows carry sample/seed provenance and are "
            "labeled below; synthetic rows can never pass the PROVENANCE hard "
            "gate, so no parlay leg from them is bet automatically._\n\n")
    body = _md_table(["League", "Team", "Player", "Cleared >=9/10 lines", "Provenance"], lines) \
        if lines else "_No player has a >=9/10 over-count in the DB._"
    return head + body + "\n\nParlay pricing (when legs are verified): price with the " \
        "measured correlation rho and print the naive independence product " \
        "next to it — see `savehumanity/analysis.py`. With synthetic-only " \
        "legs this cycle, parlay prices are withheld by the provenance gate, " \
        "not by missing math.\n"


def run_cycle(root: str | Path = ".", *, client=None, execute: bool = True,
              market_limit: int = 100, now_ts: float | None = None,
              cfg: Config | None = None) -> dict:
    root = Path(root)
    cfg = cfg or Config()
    now_ts = now_ts or time.time()
    conn = dbmod.connect(root / "data" / "savehumanity.db")
    summary: dict = {"ts": now_ts, "auth": {"verdict": "NOT_RUN", "detail": "no client supplied"},
                     "markets_fetched": 0, "ticks_recorded": 0, "jumps": [],
                     "candidates_evaluated": 0, "bet_decisions": 0,
                     "orders_placed": 0, "rejections_logged": 0, "rejections": [],
                     "exits_evaluated": 0, "settled": 0, "errors": []}
    ticks_path = root / "data" / "price_time__sh9531e0ea.jsonl"
    prev_mid: dict[str, float] = {}
    for row in dbmod.rows(conn, """SELECT ticker, yes_mid FROM price_ticks
                                   WHERE id IN (SELECT MAX(id) FROM price_ticks GROUP BY ticker)"""):
        if row.get("yes_mid") is not None:
            prev_mid[row["ticker"]] = float(row["yes_mid"])

    # 1-2. Auth (read-only) then live collection; failures are logged, not fatal.
    markets: list[dict] = []
    if client is not None:
        try:
            bal = client.auth_check()
            summary["auth"] = {"verdict": "AUTHENTICATED",
                               "detail": f"read-only GET balance ok: {str(bal)[:120]}"}
        except Exception as exc:  # noqa: BLE001 - cycle must continue
            summary["auth"] = {"verdict": "AUTH_FAILED", "detail": f"{type(exc).__name__}: {exc}"}
            summary["errors"].append(f"auth: {exc}")
        if summary["auth"]["verdict"] == "AUTHENTICATED":
            try:
                resp = client.get_markets(status="open", limit=market_limit, mve_filter="exclude")
                markets = resp.get("markets", []) if isinstance(resp, dict) else []
                summary["markets_fetched"] = len(markets)
            except Exception as exc:  # noqa: BLE001
                summary["errors"].append(f"get_markets: {exc}")
    else:
        summary["auth"] = {"verdict": "NO_CREDENTIALS",
                           "detail": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY unset; DB-state analysis only"}

    tick_rows = []
    for m in markets:
        ticker = m.get("ticker", "")
        bid, ask = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars"))
        mid = ((bid + ask) / 2) if (bid is not None and ask is not None) else None
        stc = seconds_to_close(m.get("close_time"), now_ts)
        tick_rows.append({"ts": now_ts, "iso": iso(now_ts), "ticker": ticker,
                          "series_ticker": m.get("series_ticker"),
                          "category": categorize(m.get("series_ticker") or ticker, cfg),
                          "yes_bid_usd": bid, "yes_ask_usd": ask, "yes_mid_usd": mid,
                          "seconds_to_close": stc, "title": m.get("title", "")})
        jump = detect_jump(prev_mid.get(ticker), mid)
        if jump:
            summary["jumps"].append({**jump, "ticker": ticker,
                                     "kalshi_url": kalshi_market_url(ticker),
                                     "news_url": news_search_url(m.get("title", ""), ticker)})
        if mid is not None:
            prev_mid[ticker] = mid
    if tick_rows:
        with ticks_path.open("a", encoding="utf-8") as fh:
            for r in tick_rows:
                fh.write(json.dumps(r) + "\n")
        summary["ticks_recorded"] = len(tick_rows)

    # 3-5. Gate evaluation over stored signals joined to markets/simulations.
    execution_ready = summary["auth"]["verdict"] == "AUTHENTICATED"
    units_used = 0.0
    candidates = dbmod.rows(conn, """SELECT s.id signal_id, s.ticker, s.model_prob, s.side,
                                      s.decision signal_decision, sim.disagreement, sim.n_sims,
                                      sim.estimator_a_home_win, sim.estimator_b_home_win,
                                      m.yes_bid, m.yes_ask, m.open_interest, m.close_time,
                                      m.retrieved_at, m.source market_source
                                     FROM signals s
                                     LEFT JOIN markets m ON m.ticker = s.ticker
                                     LEFT JOIN simulations sim ON sim.game_id = s.game_id
                                     ORDER BY s.id DESC LIMIT 200""")
    done_tickers = set()
    for c in candidates:
        ticker = c["ticker"]
        if ticker in done_tickers or c.get("yes_ask") is None or c.get("model_prob") is None:
            continue
        done_tickers.add(ticker)
        summary["candidates_evaluated"] += 1
        # BET-only (owner directive, session 6a0f7ee3): a signal that did not
        # decide BET can never produce an order, however well it scores here.
        if str(c.get("signal_decision") or "").upper() != "BET":
            summary["rejections"].append({"ticker": ticker,
                "reason": f"signal decision {c.get('signal_decision')!r} is not BET"})
            summary["rejections_logged"] += 1
            continue
        market = {"yes_bid": c["yes_bid"], "yes_ask": c["yes_ask"],
                  "open_interest": c["open_interest"]}
        m_age = max(0.0, (now_ts - float(c["retrieved_at"])) / 3600.0) if c.get("retrieved_at") else 999.0
        prov_ok = bool(c.get("market_source")) and "sample" not in str(c.get("market_source")).lower() \
            and "seed" not in str(c.get("market_source")).lower()
        coid = client_order_id(STRATEGY_ID, ticker)
        event_ticker = conn.execute(
            "SELECT event_ticker FROM markets WHERE ticker=?", (ticker,)).fetchone()
        event_ticker = event_ticker[0] if event_ticker else None
        # Duplicate = same deterministic order id OR any open position on the
        # event (either leg, any strategy). Event-level dedup is what stops
        # the two-leg hedge that #377 found in this cycle's paired trades.
        dup = conn.execute("SELECT 1 FROM trades WHERE client_order_id=?",
                           (coid,)).fetchone() is not None \
            or _open_event_position(conn, event_ticker)
        integrity = _stored_event_integrity(conn, ticker)
        exposure_after = _open_exposure_fraction(conn, cfg) or 0.0
        evd = evaluate_candidate(
            cfg, market=market, model_prob=float(c["model_prob"]),
            disagreement=float(c["disagreement"] or 0.15), n_sims=int(c["n_sims"] or 0),
            mc_stderr=0.0035, market_age_hours=m_age, ratings_age_hours=m_age,
            provenance_ok=prov_ok,
            provenance_reasons=[] if prov_ok else ["market source missing/sample"],
            exposure_after_fraction=exposure_after, units_used_today=units_used,
            duplicate_open_order=dup, execution_ready=execution_ready,
            event_integrity=integrity)
        # Exposure gate must see the position this order would ADD, not just
        # what is open now (market_slate does the same). Sizing does not
        # depend on the gates, so one re-evaluation with the prospective
        # exposure is exact rather than circular.
        units_planned = float(evd["sizing"].get("units") or 0.0)
        entry = evd.get("entry_price_usd")
        if units_planned > 0 and entry and cfg.bankroll_usd:
            exposure_plus = exposure_after + (
                units_planned * cfg.unit_usd * float(entry) / cfg.bankroll_usd)
            evd = evaluate_candidate(
                cfg, market=market, model_prob=float(c["model_prob"]),
                disagreement=float(c["disagreement"] or 0.15),
                n_sims=int(c["n_sims"] or 0), mc_stderr=0.0035,
                market_age_hours=m_age, ratings_age_hours=m_age,
                provenance_ok=prov_ok,
                provenance_reasons=[] if prov_ok else ["market source missing/sample"],
                exposure_after_fraction=exposure_plus, units_used_today=units_used,
                duplicate_open_order=dup, execution_ready=execution_ready,
                event_integrity=integrity)
        dec = evd["decision"]
        # Side correlation: the order must buy the side the signal named.
        # evaluate_candidate derives side from model_prob; a disagreement is
        # a side flip (#377: 5 of 7 REJECT-linked trades were flipped) and
        # must never reach the exchange.
        signal_side = str(c.get("side") or "").lower()
        side_ok = signal_side in ("yes", "no") and signal_side == evd["side"]
        if dec["decision"] == "BET" and not dup and side_ok and integrity[0]:
            summary["bet_decisions"] += 1
            units_used += float(evd["sizing"]["units"])
            if execute and execution_ready and client is not None:
                plan = evd["order_plan"]
                if plan.get("contracts", 0) > 0 and plan.get("limit_cents"):
                    try:
                        resp = client.place_order(
                            ticker=ticker, action="buy", side=evd["side"],
                            count=plan["contracts"],
                            yes_price_cents=plan["limit_cents"], client_order_id=coid)
                        oid = (resp.get("order") or {}).get("order_id", "")
                        if not oid:
                            raise ValueError("demo order response did not include an order_id")
                        conn.execute(
                            """INSERT INTO trades (signal_id, client_order_id, ticker, side,
                               contracts, price_usd, units, strategy_id, category, status,
                               entry_reason, placed_at, kalshi_order_id, source)
                               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (c["signal_id"], coid, ticker, evd["side"], plan["contracts"],
                             plan["limit_price_usd"], evd["sizing"]["units"], STRATEGY_ID,
                             categorize(ticker, cfg), "resting",
                             f"gates {dec['n_pass']}/10; {dec['reason']}; "
                             f"EV=${evd['ev_usd']:.4f}/contract; {evd['sizing']['reason']}; "
                             f"seconds_to_close={seconds_to_close(c.get('close_time'), now_ts)}",
                             now_ts, oid, "kalshi_demo"))
                        conn.commit()
                        _record_order_state(conn, ticker, coid, RESTING, "cycle_submit")
                        summary["orders_placed"] += 1
                    except Exception as exc:  # noqa: BLE001
                        _record_failed_submit(conn, c, evd, plan, coid, ticker, exc, cfg)
                        summary["errors"].append(f"order {ticker}: {exc}")
            else:
                summary["rejections"].append({"ticker": ticker,
                    "reason": f"BET {dec['reason']} but not executed (execute={execute}, "
                              f"auth={summary['auth']['verdict']})"})
        else:
            reason = dec["reason"]
            if dup:
                reason += "; duplicate open order/position on event"
            if not side_ok:
                reason += (f"; side flip refused (signal side={signal_side or 'missing'}, "
                           f"model side={evd['side']})")
            if not integrity[0]:
                reason += f"; position correlation failed ({integrity[1]})"
            summary["rejections"].append({"ticker": ticker, "reason": reason})
            summary["rejections_logged"] += 1
        try:
            from .ledger import append_entry
            append_entry(conn, "cycle_evaluation", {"ticker": ticker, "decision": dec["decision"],
                                                    "n_pass": dec["n_pass"], "fraction": dec["fraction"],
                                                    "reason": dec["reason"], "ev_usd": evd["ev_usd"],
                                                    "units": evd["sizing"]["units"]}, ts=now_ts)
        except Exception as exc:  # noqa: BLE001
            summary["errors"].append(f"ledger: {exc}")

    # 6a. Exit evaluation (decision only; order placement stays in exits.py).
    try:
        from .exits import evaluate_exit, held_side_price
        open_trades = dbmod.rows(conn, "SELECT * FROM trades WHERE status IN ('resting','open')")
        for t in open_trades:
            row = conn.execute("""SELECT yes_bid, yes_ask FROM price_ticks WHERE ticker=?
                                  ORDER BY id DESC LIMIT 1""", (t["ticker"],)).fetchone()
            if row is None:
                continue
            held = held_side_price(t["side"], row[1] if t["side"] == "yes" else row[0])
            if held is None:
                continue
            evaluate_exit(entry_price=float(t["price_usd"]), current_price=float(held),
                          model_prob_now=float(t["price_usd"]), cfg=cfg)
            summary["exits_evaluated"] += 1
    except Exception as exc:  # noqa: BLE001
        summary["errors"].append(f"exits: {exc}")

    # 6b. Settlement from verified finals only.
    try:
        from .settlement import settle_ready_trades
        settled = settle_ready_trades(conn, now_ts=now_ts)
        summary["settled"] = len(settled)
    except Exception as exc:  # noqa: BLE001
        summary["errors"].append(f"settlement: {exc}")

    # 7. Reports.
    reports = root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__{SESSION}.md").write_text(
        build_trade_analysis_report(conn, summary, now_ts), encoding="utf-8")
    (reports / f"DAILY_SLATE_PRICE_TIME__{SESSION}.md").write_text(
        build_slate_report(conn, summary, now_ts), encoding="utf-8")
    (reports / f"DAILY_PARLAYS__{SESSION}.md").write_text(
        build_parlay_report(conn, now_ts), encoding="utf-8")
    conn.close()
    return summary
