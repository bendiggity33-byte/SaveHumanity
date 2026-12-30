"""8-sport expansion: coverage measurement + trades↔positions correlation audit.

Session arena/cf6683c7, 2026-12-30. Read-only, offline, demo-only.

Scope: NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby.

Two questions are answered from the committed demo database (the caller opens
it ``mode=ro``; every query here is a SELECT):

1. **Coverage** — per expansion sport: how many markets / resolutions /
   games / signals / trades exist, which series carry them, and a readiness
   verdict. No sport is model-ready today: the ``games``/``team_stats`` and
   ``team_abbreviations`` tables carry NBA/NFL/NCAA only, so every expansion
   sport is ``MARKETS_ONLY_NO_MODEL_INPUTS`` at best. Nothing in this module
   enables ordering for any of them.

2. **Correlation** — the user-facing directive (2026-12-30) is: *"another
   agent may have placed trades you are not aware of. Make sure any trades
   placed have a correlating position; do not hedge positions to reduce
   risk."* This audit correlates every stored trade to (a) its linked
   signal — the local proxy for an exchange position — and (b) other open
   trades on the same event, flagging opposing exposure. It **reports only**:
   it never places, cancels, offsets or hedges an order, and every verdict
   ends in ``NO_AUTOMATIC_ACTION``. Remote (exchange-side) position state is
   NOT verifiable from this sandbox; ``reconcile_demo_orders__sh6e70c39b.py``
   is the authenticated read-only path for that and remains with the owner.

Hard guarantees (pinned by ``tests/test_sport_expansion__cf6683c7.py``):

* imports nothing from the order path (no kalshi_client, no signing, no
  place_order) and contains no network call;
* issues no writes (the module source contains no INSERT/UPDATE/DELETE/
  REPLACE statements);
* closes the one ambiguity a two-letter ticker diff can hide: tie-capable
  events (soccer/boxing/rugby/cricket-style "Tie is the result" legs) are
  flagged as *review* items — NO-A is not assumed to equal YES-B.

The legacy hash-ledger cross-check exists because the ``trades`` table is not
the only place orders were logged: ``data/LEDGER.jsonl`` carries ORDER_ATTEMPT
records from the legacy integration cycle, including 7 orders with
``status=SENT`` (2026-12-25, NBA player props, Kalshi DEMO exchange) that have
no ``trades`` rows and no locally verifiable positions. They are printed, not
acted on.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter, defaultdict

EXPANSION_SPORTS = ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby")

# Evidence registry. Series families below are those actually observed in the
# tracked demo DB (data/savehumanity.db, audited 2026-12-30, mode=ro) with
# titles verified. ``tie_possible=True`` means markets for the sport can
# resolve on a drawn/tied outcome, so complementary YES legs are NOT binary
# complements (NO-A != YES-B) and the rules column must be read before any
# direction logic is inferred.
SPORT_REGISTRY = {
    "NHL": {
        "categories": ("NHL",),
        "series_prefixes": ("KXNHL",),
        "observed_series": (
            "KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL", "KXNHL1P", "KXNHL2P",
            "KXNHL3P", "KXNHL1PTOTAL", "KXNHL2PTOTAL", "KXNHL3PTOTAL",
            "KXNHL1PSPREAD", "KXNHL2PSPREAD", "KXNHL3PSPREAD", "KXNHLGOAL",
            "KXNHLPTS", "KXNHLAST", "KXNHLFIRSTGOAL", "KXNHLTEAMTOTAL",
            "KXNHLF10G", "KXNHLOT", "KXNHLSAVE",
        ),
        "tie_possible": False,   # OT/shootout decides NHL game moneylines
        "market_shapes": ("game moneyline (2 legs)", "spread", "total",
                          "period lines 1P/2P/3P", "player props",
                          "first goal", "otyn/overtime", "saves", "F10G"),
        "model_inputs": ("none ingested — games/team_stats are NBA/NFL/NCAA only",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("35 resolutions stored (player-prop/period series only); "
                  "zero verified games; moneyline legs complementary but "
                  "totals include OT scoring — prop totals must be treated "
                  "as OT-inclusive."),
    },
    "Soccer": {
        "categories": ("Soccer",),
        "series_prefixes": ("KXEPL", "KXENGNL", "KXEFLL", "KXEFLCHAMPIONSHIP",
                            "KXSCOTTISHPREM", "KXSCOCHAMP", "KXBUNDESLIGA",
                            "KXLALIGA", "KXSERIEA", "KXSERIEB", "KXSERIEC",
                            "KXLIGAMX", "KXLIGAPORTUGAL", "KXVLEAGUE1",
                            "KXALEAGUE", "KXARGLNB", "KXBOTOLA", "KXTHAIL1",
                            "KXIDNSL", "KXBELGIANPL", "KXUAEPL", "KXISRPL",
                            "KXSAUDIPL", "KXAFCCL", "KXISRNLGAME",
                            "KXCOPPAITALIA", "KXCOPADOBRASIL", "KXTACAPORT",
                            "KXINDSL", "KXHKPL", "KXMYSL"),
        "tie_possible": True,    # rule-time draws; "Tie is the result" legs exist in DB
        "market_shapes": ("game (Reg Time, 3 outcomes incl. tie)",
                          "spread", "total", "BTTS", "first-to-score",
                          "1H/2H halves", "corners", "advance (knockout)"),
        "model_inputs": ("none ingested — no soccer schedule/team-stats rows",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("121 stored market titles contain 'Tie is the result'; "
                  "knockout ties extend to ET/pens per market rules. "
                  "NO-A never collapses to YES-B without reading the rules."),
    },
    "Tennis": {
        "categories": ("Tennis",),
        "series_prefixes": ("KXITF", "KXSIXKINGSMATCH"),
        "observed_series": ("KXITFMATCH", "KXITFWMATCH", "KXITFSETWINNER",
                            "KXITFWSETWINNER", "KXITFDOUBLES", "KXITFWDOUBLES",
                            "KXSIXKINGSMATCH"),
        "tie_possible": False,   # no draws, but retirement/walkover rules decide
        "market_shapes": ("match winner", "set winner", "doubles"),
        "model_inputs": ("none ingested — ITF fixtures/results not in games table",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("Resolutions 0. Retirement/walkover settlement follows "
                  "Kalshi market rules (often 'set 1 must complete'), not "
                  "the tour's scorecard — never infer settlement from a "
                  "partial."),
    },
    "Golf": {
        "categories": ("Golf",),
        "series_prefixes": ("KXPGATOUR",),
        "tie_possible": True,    # ties decided by playoff; 'first past the post' semantics per market rules
        "market_shapes": ("tournament winner (N-way)",),
        "model_inputs": ("none ingested — no field/ratings data for any tour",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("1 market (Masters: 'Brooks Koepka wins'). N-way winner "
                  "markets are NOT two-sided complements: losing one player "
                  "bets YES on every other player independently; portfolio "
                  "construction must model the field jointly or not at all."),
    },
    "MMA": {
        "categories": ("MMA",),
        "series_prefixes": (),
        "tie_possible": True,    # draws (rare) and no-contests are live outcomes
        "market_shapes": ("fight winner (2-way + draw/NC clauses)",),
        "model_inputs": ("none — no MMA series exists in the tracked demo DB",),
        "readiness": "NO_MARKETS",
        "notes": ("Zero MMA rows in the demo ingest (audited 2026-12-30). "
                  "No ticker may be invented for MMA; category stays empty "
                  "until the exchange lists one and titles are verified."),
    },
    "Cricket": {
        "categories": ("Cricket",),
        "series_prefixes": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        "observed_series": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        "tie_possible": True,    # ties and no-results (rain) are resolvable outcomes
        "market_shapes": ("match winner (3-way incl. tie/no-result)",),
        "model_inputs": ("none ingested — no squads/ratings/fixtures rows",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("70 markets stored. DLS/rain can void or re-grade match "
                  "winner; check market rules before any exposure direction "
                  "is assigned. KXWODIMATCH is women's domestic one-day "
                  "(Uttarakhand v Chhattisgarh)."),
    },
    "Boxing": {
        "categories": ("Boxing",),
        "series_prefixes": ("KXBOXING",),
        "tie_possible": True,    # draws and majority-draws are live outcomes
        "market_shapes": ("fight winner (2-way + draw clause)",),
        "model_inputs": ("none ingested — no ratings/tale-of-tape rows",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("8 markets (Vargas, Kira, Ioka, Gaballo titles verified). "
                  "Method/distance markets would need separate rules review."),
    },
    "Rugby": {
        "categories": ("Rugby",),
        "series_prefixes": ("KXPREMMATCH",),
        "observed_series": ("KXPREMMATCH",),
        "tie_possible": True,    # league draws; ET/pens in finals per market rules
        "market_shapes": ("match winner (2-way + draw clause)",),
        "model_inputs": ("none ingested — no fixtures/ratings rows",),
        "readiness": "NO_MODEL_INPUTS",
        "notes": ("4 markets (Northampton Saints / Harlequin FC / Gloucester / "
                  "Bristol Bears — English Premiership union). Rugby league "
                  "NRL tokens are accepted forward-looking in config but "
                  "unverified in the demo DB."),
    },
}

#: Trade statuses that carry live exposure in this system.
OPEN_TRADE_STATUSES = ("executed", "resting", "placed_local")
CLOSED_TRADE_STATUSES = ("closed", "settled", "canceled", "cancelled")


def _rows(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params)]


def _table_exists(conn, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def _game_winner_codes(markets_by_ticker: dict, tickers: list[str]) -> set[str] | None:
    """Return the two club codes of a two-leg match event, else None.

    Only applies to game-winner legs (series ends with 'GAME') that all live
    in the same series with exactly two distinct YES-side codes. Anything
    else (props, period markets, >2 legs, mixed series) is not normalizable.
    """
    series = set()
    codes = set()
    for tk in tickers:
        m = markets_by_ticker.get(tk) or {}
        ser = m.get("series_ticker") or tk.rsplit("-", 2)[0]
        if not str(ser).upper().endswith("GAME"):
            return None
        series.add(ser)
        codes.add(tk.split("-")[-1])
    if len(series) == 1 and len(codes) == 2:
        return codes
    return None


def coverage_audit(conn) -> dict:
    """Per-sport market/resolution/game/signal/trade counts + readiness verdict.

    ``conn`` must already be a read-only handle (mode=ro). Every query is a
    SELECT. Missing tables degrade to zeros with a note, never to a crash.

    Markets are counted two ways: as stored (``by_category``) and as the
    post-fix categorization would file them (``by_series_prefix``, from this
    module's registry, matched against the DB). The committed DB is not
    rewritten by this audit.
    """
    out = {}
    for sport, spec in SPORT_REGISTRY.items():
        cats = spec["categories"]
        placeholders = ",".join("?" * len(cats))
        markets_cat = _rows(conn,
                            f"SELECT series_ticker, COUNT(*) n FROM markets "
                            f"WHERE category IN ({placeholders}) "
                            f"GROUP BY series_ticker", cats) if _table_exists(conn, "markets") else []
        prefixes = spec["series_prefixes"]
        markets_prefix = []
        if prefixes and _table_exists(conn, "markets"):
            like = " OR ".join("series_ticker LIKE ?" for _ in prefixes)
            markets_prefix = _rows(conn,
                                   f"SELECT series_ticker, COUNT(*) n FROM markets "
                                   f"WHERE {like} GROUP BY series_ticker",
                                   tuple(p + "%" for p in prefixes))
        series_counts: dict[str, int] = defaultdict(int)
        for r in markets_prefix:
            series_counts[r["series_ticker"]] += r["n"]
        market_total = sum(r["n"] for r in markets_prefix) if prefixes else sum(
            r["n"] for r in markets_cat)
        res_cat = conn.execute(
            f"SELECT COUNT(*) FROM market_resolutions WHERE category IN ({placeholders})",
            cats).fetchone()[0] if _table_exists(conn, "market_resolutions") else 0
        res_prefix = 0
        if prefixes and _table_exists(conn, "market_resolutions"):
            like = " OR ".join("series_ticker LIKE ?" for _ in prefixes)
            res_prefix = conn.execute(
                f"SELECT COUNT(*) FROM market_resolutions WHERE {like}",
                tuple(p + "%" for p in prefixes)).fetchone()[0]
        resolutions = max(res_cat, res_prefix)
        games = 0
        if _table_exists(conn, "games"):
            # games.league uses NBA/NFL/NCAA labels today; count by name match
            # so a future soccer/NHL ingest is picked up automatically.
            games = conn.execute(
                f"SELECT COUNT(*) FROM games WHERE lower(league) IN ({placeholders})",
                tuple(c.lower() for c in cats)).fetchone()[0]
        signals = 0
        if _table_exists(conn, "signals") and _table_exists(conn, "markets"):
            signals = conn.execute(
                f"SELECT COUNT(*) FROM signals s JOIN markets m ON m.ticker=s.ticker "
                f"WHERE m.category IN ({placeholders})", cats).fetchone()[0]
        trades = 0
        if _table_exists(conn, "trades"):
            trades = conn.execute(
                f"SELECT COUNT(*) FROM trades WHERE category IN ({placeholders})",
                cats).fetchone()[0]
        if market_total == 0:
            verdict = "NO_MARKETS"
        elif games == 0 and signals == 0:
            verdict = "MARKETS_ONLY_NO_MODEL_INPUTS"
        else:
            verdict = "PARTIAL_MODEL_INPUTS"
        out[sport] = {
            "markets": market_total,
            "markets_as_stored_by_category": sum(r["n"] for r in markets_cat),
            "series_count": len(series_counts) if prefixes else len(markets_cat),
            "top_series": sorted(series_counts.items(), key=lambda kv: -kv[1])[:8],
            "resolutions": resolutions,
            "games": games,
            "signals": signals,
            "trades": trades,
            "tie_possible": spec["tie_possible"],
            "readiness": spec["readiness"],
            "verdict": verdict,
            "model_inputs": list(spec["model_inputs"]),
            "notes": spec["notes"],
        }
    aggregate = {
        "sports": list(EXPANSION_SPORTS),
        "sports_with_markets": sum(1 for v in out.values() if v["markets"]),
        "sports_model_ready": sum(1 for v in out.values() if v["verdict"] == "PARTIAL_MODEL_INPUTS"),
        "total_markets": sum(v["markets"] for v in out.values()),
        "total_resolutions": sum(v["resolutions"] for v in out.values()),
        "order_enablement": "PROHIBITED_UNTIL_MODEL_AND_PROVENANCE_GATES_PASS",
    }
    return {"sports": out, "aggregate": aggregate}


def _event_of(ticker: str) -> str:
    """KXNBAGAME-26DEC29LACIND-LAC -> KXNBAGAME-26DEC29LACIND."""
    parts = (ticker or "").split("-")
    return "-".join(parts[:-1]) if len(parts) >= 3 else (ticker or "")


def _is_tie_capable_market(title: str | None) -> bool:
    t = (title or "").lower()
    return ("tie is the result" in t) or ("reg time" in t) or ("draw" in t) or ("tied" in t)


def correlation_audit(conn) -> dict:
    """Correlate every stored trade to its signal + same-event open exposure.

    Reports only. Never emits an actionable instruction; every finding carries
    ``automatic_action: NO``.
    """
    if not _table_exists(conn, "trades"):
        return {"error": "trades table missing", "findings": [], "summary": {}}
    markets = {}
    if _table_exists(conn, "markets"):
        for r in _rows(conn, "SELECT ticker, event_ticker, series_ticker, category, title FROM markets"):
            markets[r["ticker"]] = r
    signals = {}
    if _table_exists(conn, "signals"):
        for r in _rows(conn, "SELECT id, decision, side, ticker, strategy_id FROM signals"):
            signals[r["id"]] = r

    trades = _rows(conn, "SELECT * FROM trades ORDER BY id")
    findings = []

    def add(trade_id, code, detail, severity="review"):
        findings.append({"trade_id": trade_id, "code": code, "severity": severity,
                         "detail": detail, "automatic_action": "NO"})

    open_rows = []
    for t in trades:
        tid = t["id"]
        sig = signals.get(t["signal_id"]) if t["signal_id"] is not None else None
        if sig is None:
            add(tid, "ORPHAN_TRADE",
                f"trade {tid} has no linked signal (signal_id={t['signal_id']}) — no correlated position proxy exists",
                "high")
            sig_ticker = None
            sig_side = None
            sig_decision = None
        else:
            sig_ticker, sig_side, sig_decision = sig["ticker"], sig["side"], sig["decision"]
            if sig_decision == "REJECT":
                add(tid, "REJECT_LINKED_ORDER",
                    f"trade {tid} ({t['source']}/{t['strategy_id']}) placed on a REJECT signal {t['signal_id']} — never order-eligible",
                    "high")
            if (t["ticker"] or "") != (sig_ticker or ""):
                add(tid, "TICKER_MISMATCH",
                    f"trade ticker {t['ticker']} != signal ticker {sig_ticker}", "high")
            if (t["side"] or "").lower() != (sig_side or "").lower():
                add(tid, "SIDE_FLIP",
                    f"trade side {t['side']} flips linked signal side {sig_side}", "high")
        if not t["kalshi_order_id"]:
            add(tid, "LOCAL_ONLY_ORDER",
                f"trade {tid} has no kalshi_order_id — a local placeholder, not an exchange order; no exchange position can correlate",
                "medium")
        if (t["status"] or "").lower() in OPEN_TRADE_STATUSES:
            open_rows.append((t, sig))

    # ---- event-level opposing/duplicate exposure (open trades only) ----
    by_event: dict[str, list] = defaultdict(list)
    for t, sig in open_rows:
        by_event[_event_of(t["ticker"] or "")].append((t, sig))
    event_findings = []
    for event, rows in sorted(by_event.items()):
        tie_capable = False
        titles = []
        for t, _ in rows:
            m = markets.get(t["ticker"])
            if m:
                titles.append(m.get("title") or "")
                if _is_tie_capable_market(m.get("title")):
                    tie_capable = True
        tickers = [t["ticker"] for t, _ in rows]
        codes = _game_winner_codes(markets, tickers)
        if codes is not None and not tie_capable:
            # Two-club match, rules exclude ties: normalize every order into
            # "contracts on outcome X". NO on leg A == YES on the other leg.
            exposure: dict[str, float] = defaultdict(float)
            for t, _ in rows:
                code = (t["ticker"] or "").split("-")[-1]
                other = next(iter(codes - {code}))
                sign = 1.0 if (t["side"] or "").lower() == "yes" else -1.0
                exposure[code if sign > 0 else other] += abs(sign) * float(t["contracts"] or 0)
            outcome_exp = {k: round(v, 4) for k, v in exposure.items() if abs(v) > 1e-9}
            pos = {k for k, v in outcome_exp.items() if v > 0}
            if len(pos) > 1:
                detail = {"event": event, "outcome_exposure_contracts": outcome_exp,
                          "tie_capable": False,
                          "titles_sample": sorted(set(titles))[:4],
                          "trades": [t["id"] for t, _ in rows],
                          "note": ("opposing outcomes held simultaneously on one event — "
                                   "a hedge whether or not it was intended; owner review required. "
                                   "No automatic offset will or should be created from this audit.")}
                add(None, "OPPOSING_EXPOSURE_REVIEW", json.dumps(detail, sort_keys=True), "high")
                event_findings.append(detail)
            elif len(rows) > 1:
                detail = {"event": event, "outcome_exposure_contracts": outcome_exp,
                          "tie_capable": False,
                          "titles_sample": sorted(set(titles))[:4],
                          "trades": [t["id"] for t, _ in rows],
                          "note": ("same outcome held via multiple open orders — stacked/duplicate "
                                   "exposure; REJECT-linked orders in the stack are never order-eligible")}
                add(None, "STACKED_OPEN_EXPOSURE", json.dumps(detail, sort_keys=True), "medium")
        else:
            # Tie-capable or non-normalizable legs (props, period markets,
            # >2 legs): never collapse NO-A into YES-B. Rules reviewed here:
            #   (a) net-YES exposure on two different legs of the same event =
            #       mutually exclusive outcomes held simultaneously;
            #   (b) any YES exposure and any NO exposure in the same event =
            #       complementarity unknown (draw/tie/NC clauses) or a same-leg
            #       YES+NO wash — owner review, never an action.
            yes_exp: dict[str, float] = defaultdict(float)
            no_exp: dict[str, float] = defaultdict(float)
            for t, _ in rows:
                code = (t["ticker"] or "").split("-")[-1]
                leg = yes_exp if (t["side"] or "").lower() == "yes" else no_exp
                leg[code] = leg.get(code, 0.0) + float(t["contracts"] or 0)
            yes_legs = {c for c, v in yes_exp.items() if v > 0}
            mixed = bool(yes_exp) and bool(no_exp)
            if len(yes_legs) >= 2 or (mixed and (len(rows) > 1)):
                raw = {**{f"YES:{c}": v for c, v in yes_exp.items()},
                       **{f"NO:{c}": v for c, v in no_exp.items()}}
                detail = {"event": event, "raw_leg_exposure_contracts": raw,
                          "tie_capable": tie_capable,
                          "titles_sample": sorted(set(titles))[:4],
                          "trades": [t["id"] for t, _ in rows],
                          "note": ("opposing/overlapping legs on a tie-capable event — "
                                   "complementarity NO-A == YES-B is NOT assumed; rules review "
                                   "required (ties/draws/no-results possible). No automatic action.")}
                add(None, "OPPOSING_EXPOSURE_REVIEW_TIE_CAPABLE",
                    json.dumps(detail, sort_keys=True), "high")
                event_findings.append(detail)
            elif len(rows) > 1 and len({t["ticker"] for t, _ in rows}) == 1:
                add(None, "DUPLICATE_OPEN_ORDER",
                    json.dumps({"event": event, "trades": [t["id"] for t, _ in rows],
                                "note": "multiple open orders on the same ticker+side — duplicate exposure risk"},
                               sort_keys=True), "medium")

    correlated = [t for t, s in open_rows
                  if s and s["decision"] == "BET"
                  and (t["ticker"] or "") == (s["ticker"] or "")
                  and (t["side"] or "").lower() == (s["side"] or "").lower()]
    summary = {
        "trades_total": len(trades),
        "trades_open": len(open_rows),
        "open_correlated_to_bet_signal": len(correlated),
        "open_reject_linked": sum(1 for _, s in open_rows if s and s["decision"] == "REJECT"),
        "open_orphan": sum(1 for _, s in open_rows if s is None),
        "open_side_flip": sum(1 for t, s in open_rows
                              if s and (t["side"] or "").lower() != (s["side"] or "").lower()),
        "open_local_only": sum(1 for t, _ in open_rows if not t["kalshi_order_id"]),
        "events_with_opposing_exposure": len(event_findings),
        "exchange_side_positions_verified": 0,  # offline; never asserted here
        "exchange_side_positions_note": ("Not verifiable offline. Authenticated read-only "
                                         "GET /portfolio/{positions,orders,fills} on the demo "
                                         "host is the only authoritative check; see "
                                         "scripts/reconcile_demo_orders__sh6e70c39b.py and issue #389."),
        "hedge_or_offset_action_taken": "NONE — audit is report-only by design",
        "verdict": "NO_AUTOMATIC_ACTION",
    }
    high = [f for f in findings if f["severity"] == "high"]
    return {"findings": findings, "high_severity_count": len(high),
            "summary": summary, "automatic_action": "NONE"}


def ledger_audit(ledger_path: str, conn=None) -> dict:
    """Cross-check legacy hash-ledger ORDER_ATTEMPT entries against the DB.

    The canonical hash-ledger (data/LEDGER.jsonl, ~17 MB, hash-chained) is the
    only place legacy integration cycles recorded their order attempts; the
    ``trades`` table does not carry them. On 2026-12-25 this ledger logged 7
    orders with status=SENT against the Kalshi DEMO exchange that have no
    ``trades`` rows — they are reported here (to the best of local evidence)
    and never acted on. Read-only: streams the file line by line.
    """
    counts: Counter = Counter()
    sent, failed_logged = [], []
    other_statuses = Counter()
    try:
        fh = open(ledger_path, "r", encoding="utf-8")
    except OSError as exc:
        return {"error": f"ledger not readable: {exc}", "automatic_action": "NONE"}
    with fh:
        for line in fh:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("type") != "ORDER_ATTEMPT":
                continue
            p = d.get("payload") or {}
            if isinstance(p, str):
                try:
                    p = json.loads(p)
                except json.JSONDecodeError:
                    p = {}
            st = (p.get("status") or "UNKNOWN").upper()
            counts[st] += 1
            body = p.get("body") or {}
            coid = p.get("client_order_id") or body.get("client_order_id")
            entry = {"ts": d.get("ts"), "ticker": p.get("ticker") or body.get("ticker"),
                     "side": body.get("side"), "count": body.get("count"),
                     "price": body.get("price"), "client_order_id": coid}
            if st == "SENT":
                sent.append(entry)
            elif st == "FAILED_LOGGED":
                failed_logged.append(entry)
            else:
                other_statuses[st] += 1

    db_coids = set()
    if conn is not None and _table_exists(conn, "trades"):
        db_coids = {r[0] for r in conn.execute(
            "SELECT client_order_id FROM trades WHERE client_order_id IS NOT NULL")}
    sent_missing = [e for e in sent if (e["client_order_id"] or "") not in db_coids]
    return {
        "order_attempt_total": sum(counts.values()),
        "status_counts": dict(counts),
        "sent": sent,
        "sent_count": len(sent),
        "failed_logged_count": len(failed_logged),
        "failed_logged": failed_logged[:25],
        "sent_missing_from_trades_table": sent_missing,
        "sent_missing_count": len(sent_missing),
        "sent_note": ("Status=SENT in the local ledger means the legacy cycle believed it "
                      "transmitted an order to the Kalshi DEMO exchange. Fill state, order "
                      "state and exchange-side positions are NOT verifiable from this "
                      "sandbox (egress is limited to GitHub/npm/PyPI). Each row above needs "
                      "an authenticated read-only reconciliation (GET /portfolio/orders, "
                      "/portfolio/fills, /portfolio/positions) by the owner; do NOT cancel, "
                      "offset or hedge from this report."),
        "automatic_action": "NONE",
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--ledger", default="data/LEDGER.jsonl",
                    help="legacy hash-ledger to cross-check for SENT orders missing from the trades table")
    ap.add_argument("--json", action="store_true", help="emit the full payload as JSON")
    ap.add_argument("--fail-on-findings", action="store_true",
                    help="exit 1 when any high-severity correlation finding exists "
                         "(report-only either way; nothing is ever ordered/cancelled)")
    args = ap.parse_args(argv)
    try:
        conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        print(f"cannot open DB read-only: {exc}", file=sys.stderr)
        return 2
    try:
        cov = coverage_audit(conn)
        corr = correlation_audit(conn)
        led = ledger_audit(args.ledger, conn) if args.ledger else None
    finally:
        conn.close()
    payload = {"coverage": cov, "correlation": corr}
    if led is not None:
        payload["ledger"] = led
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("== Coverage (markets / resolutions / games / signals / trades) ==")
        for sport in EXPANSION_SPORTS:
            v = cov["sports"][sport]
            print(f"  {sport:7s} markets={v['markets']:5d} series={v['series_count']:3d} "
                  f"res={v['resolutions']:3d} games={v['games']:2d} signals={v['signals']:2d} "
                  f"trades={v['trades']:2d} verdict={v['verdict']}")
        agg = cov["aggregate"]
        print(f"  TOTAL   markets={agg['total_markets']} resolutions={agg['total_resolutions']} "
              f"sports_with_markets={agg['sports_with_markets']}/{len(EXPANSION_SPORTS)} "
              f"model_ready={agg['sports_model_ready']}")
        s = corr.get("summary", {})
        print("== Correlation (trades vs signals/events; report-only) ==")
        for k, v in s.items():
            print(f"  {k}: {v}")
        print(f"  findings: {len(corr.get('findings', []))} "
              f"(high severity: {corr.get('high_severity_count', 0)})")
        print("  automatic_action: NONE — no order placed, cancelled or hedged by this audit")
        if led is not None:
            print("== Legacy hash-ledger cross-check (data/LEDGER.jsonl) ==")
            if "error" in led:
                print(f"  ledger unavailable: {led['error']}")
            else:
                print(f"  ORDER_ATTEMPT entries: {led['order_attempt_total']}  "
                      f"by status: {led['status_counts']}")
                print(f"  SENT: {led['sent_count']}  missing from trades table: "
                      f"{led['sent_missing_count']}")
                for e in led["sent"]:
                    print(f"    SENT {e['ts']} {e['ticker']} {e['side']} "
                          f"count={e['count']} price={e['price']} coid={e['client_order_id']}")
                print(f"  FAILED_LOGGED: {led['failed_logged_count']} "
                      "(invalid_price / geo 403 — see JSON for detail)")
                print("  exchange-side orders/fills/positions: NOT verifiable offline — owner "
                      "must reconcile read-only; do not cancel/offset/hedge from this report")
    fail = bool(corr.get("high_severity_count")) or bool(
        led and led.get("sent_missing_count"))
    if args.fail_on_findings and fail:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
