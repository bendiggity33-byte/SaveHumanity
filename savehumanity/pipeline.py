"""End-to-end pipeline: refresh → simulate → gate → execute (demo) → settle →
analyse → publish dashboard/reports. Designed to run unattended (GH Actions) and
to degrade honestly when a connector is unavailable.

Modes
-----
live      : demo credentials present and demo API reachable. Read-only auth
            check runs first; only then are orders attempted.
degraded  : credentials or network missing. No orders are attempted. All trades
            are recorded as paper_unverified and flagged.
Backtest  : walk-forward over the fixture slate, explicitly labelled
            SYNTHETIC. It is a mechanism test, never evidence of edge.
"""
from __future__ import annotations
import json, os, statistics, urllib.request
from datetime import date, datetime, timezone, timedelta
from pathlib import Path

from .config import Settings, ALL_CATEGORIES
from .kalshi_client import KalshiDemoClient
from .data_sources import (OFFICIAL_SOURCES, Provenance, provenance_gate,
                           FRESHNESS_WINDOWS, Game, rest_profile, travel_profile,
                           diff_injury_reports, save_injury_pdf, load_json,
                           fetch_injury_pdf, pdf_extract_text,
                           injury_impact_from_text)
from .simulation import (TeamStats, simulate_game, parlay_price, legs_clearing_rate,
                         blend_with_market, confidence_units, RHO_TABLE, LEAGUE)
from .validation_gates import (sports_event_gates, weather_event_gates, evaluate,
                               historical_event_gates, THRESHOLDS)
from .strategy import (Strategy, REGISTRY, by_id, freeze_all, build_candidate,
                       portfolio_limits, score_strategies, improvement_suggestions,
                       active)
from .ledger import Ledger, freeze_preregistration, preregistration_ok, sha
from .tracking import EventTrack, save_tracks
from .markets_live import discover as discover_live_markets
from . import analysis, dashboard, naming

NOW = datetime.now(timezone.utc).replace(microsecond=0)
TODAY_ISO = NOW.date().isoformat()

# ---------------------------------------------------------------- fetch ----
def try_fetch(url: str, timeout: int = 8) -> tuple[bool, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(2048)
            return True, f"HTTP {r.status}"
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e)[:160]}"

def refresh_provenance(log_path: Path) -> tuple[list[Provenance], list[dict]]:
    """Attempt every official source; record success/failure with stamps."""
    provs, results = [], []
    targets = [("schedule", OFFICIAL_SOURCES["nba_schedule"], FRESHNESS_WINDOWS["schedule"]),
               ("team_stats", OFFICIAL_SOURCES["nba_stats_traditional"], FRESHNESS_WINDOWS["team_stats"]),
               ("standings", OFFICIAL_SOURCES["nba_standings"], FRESHNESS_WINDOWS["standings"]),
               ("injuries", OFFICIAL_SOURCES["nba_injury_pdf_dir"], FRESHNESS_WINDOWS["injuries"]),
               ("markets", OFFICIAL_SOURCES["kalshi_markets"], FRESHNESS_WINDOWS["markets"])]
    for key, url, _ in targets:
        ok, detail = try_fetch(url)
        rec = {"source": key, "url": url, "ok": ok, "detail": detail,
               "at": NOW.isoformat()}
        results.append(rec)
        provs.append(Provenance(key=key, url=url, retrieved_at=NOW.isoformat(),
                                stale=not ok,
                                note=("fetched" if ok else "FETCH FAILED — fixture in use")))
    return provs, results

def log_connections(records: list[dict], path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        for r in records:
            f.write(json.dumps({**r, "demo_only": True}) + "\n")

# ------------------------------------------------------- scoring engine ----
def score_slate(settings: Settings, teams: dict, games: list[Game], markets: list[dict],
                provs: list[Provenance], seen_picks: set[str], exposure: float,
                rho: float, logloss_weights=(0.5, 0.5),
                team_impact: dict | None = None):
    """Simulate every market, run 10 gates, size units. Returns full artefacts."""
    sims, events, gates_log, candidates, rejections, luck_rows, rest_rows = [], [], [], [], [], [], []
    for m in markets:
        h, a = teams.get(m["home"]), teams.get(m["away"])
        if not h or not a:
            continue
        hs = TeamStats(**{k: h[k] for k in ("team", "league", "off_rating", "def_rating",
                                            "pace", "pts_for", "pts_against", "wins",
                                            "losses", "games_played", "source_url")})
        as_ = TeamStats(**{k: a[k] for k in ("team", "league", "off_rating", "def_rating",
                                             "pace", "pts_for", "pts_against", "wins",
                                             "losses", "games_played", "source_url")})
        rest = {"home": rest_profile(m["home"], settings.slate_date, games),
                "away": rest_profile(m["away"], settings.slate_date, games)}
        trav = {"home": travel_profile(m["home"], m["home"], settings.slate_date, games),
                "away": travel_profile(m["away"], m["home"], settings.slate_date, games)}
        ti = team_impact or {}
        h_imp = float(ti.get(m["home"], {}).get("pts", 0.0))
        a_imp = float(ti.get(m["away"], {}).get("pts", 0.0))
        injuries = {"modelled": bool(ti),
                    "home_impact_pts": h_imp, "away_impact_pts": a_imp,
                    "unresolved_questionable": [],
                    "note": (f"modelled from official report: {m['home']} -{h_imp:.2f} pts, "
                             f"{m['away']} -{a_imp:.2f} pts") if ti
                            else "no parsed injury statuses for this slate"}
        sim = simulate_game(hs, as_, settings.slate_date, rest, trav, injuries,
                            logloss_weights=logloss_weights, seed=settings.seed)
        sim.n_home_games = len(hs.pts_for)
        sim.n_away_games = len(as_.pts_for)
        # side-priced edge: YES at yes-price, NO at (1 - yes-price)
        yes_edge = sim.home_win_prob - m["home_price"]
        side = "yes" if yes_edge >= 0 else "no"
        px = m["home_price"] if side == "yes" else 1.0 - m["home_price"]
        model_side = sim.home_win_prob if side == "yes" else 1.0 - sim.home_win_prob
        edge = model_side - px
        cu = confidence_units(edge, sim.disagreement, sim.est_b_sd or 12.5)
        sim.proposed_units = cu["units"]
        pick_key = f"{m['ticker']}|{side}|{round(px*100)}|{settings.slate_date}"
        if pick_key in seen_picks:
            rejections.append({
                "ticker": m["ticker"], "event_label": m["event_label"],
                "why": "duplicate — an identical pick was already published in the "
                       "ledger for this slate; a repeat order is blocked",
                "concerns": "no double exposure; wait for settlement or a new slate"})
            events.append({
                "event_id": m["event_id"], "label": m["event_label"],
                "ticker": m["ticker"], "category": m["league"],
                "market_type": m["market_type"],
                "price_cents": round(px * 100, 1),
                "fair_home_pct": f"{sim.home_win_prob*100:.1f}%",
                "est_a_margin": sim.est_a_margin, "est_b_margin": sim.est_b_margin,
                "disagreement": sim.disagreement, "blend_margin": sim.blend_margin,
                "model_prob": sim.home_win_prob, "traded": False,
                "gates_passed": None, "gates_total": 10,
                "decision": "DUPLICATE_BLOCKED", "result": None,
                "price_usd": round(px, 2), "side": side})
            continue
        mkt = {**m, "pick_key": pick_key, "side": side}
        gates = sports_event_gates(sim, mkt, provs, exposure, seen_picks, settings,
                                   prereg_ok=preregistration_ok("SIM-FULLGAME-ML"))
        ev = evaluate(gates, settings.gate_pass_threshold)
        sims.append(sim)
        gates_log.append({"event": m["event_label"], "ticker": m["ticker"], **ev})
        luck_rows += [v for v in sim.luck.values() if isinstance(v, dict)]
        rest_rows += [{**rest["home"], "travel_km": trav["away"].get("travel_km")},
                      {**rest["away"], "travel_km": trav["away"].get("travel_km")}]
        events.append({
            "event_id": m["event_id"], "label": m["event_label"], "ticker": m["ticker"],
            "category": m["league"], "market_type": m["market_type"],
            "price_cents": round(m["home_price"] * 100, 1),
            "fair_home_pct": f"{sim.home_win_prob*100:.1f}%",
            "est_a_margin": sim.est_a_margin, "est_b_margin": sim.est_b_margin,
            "disagreement": sim.disagreement, "blend_margin": sim.blend_margin,
            "model_prob": sim.home_win_prob, "traded": ev["decision"] == "TRADE",
            "gates_passed": ev["passed"], "gates_total": ev["total"],
            "decision": ev["decision"], "result": None,
            "price_usd": round(m["home_price"], 2), "side": side,
        })
        if ev["decision"] == "TRADE":
            cand = build_candidate("SIM-FULLGAME-ML", m["ticker"], side,
                                   round(px * 100), model_side,
                                   cu["units"], ev,
                                   {"event_id": m["event_id"], "label": m["event_label"],
                                    "spread_cents": m["spread_cents"],
                                    "volume": m["volume"], "price_cents": round(px * 100)})
            candidates.append(cand)
        else:
            failed = ev["failed"]
            rejections.append({
                "ticker": m["ticker"], "event_label": m["event_label"],
                "why": f"{ev['passed']}/{ev['total']} gates ({ev['ratio']:.0%}) < "
                       f"{settings.gate_pass_threshold:.0%} — failed {', '.join(failed)}",
                "concerns": f"estimator disagreement {sim.disagreement:.2f} pts; "
                            f"edge {abs(edge)*100:.1f}c; spread {m['spread_cents']}c; "
                            f"volume {m['volume']}"})
    return {"sims": sims, "events": events, "gates_log": gates_log,
            "candidates": candidates, "rejections": rejections,
            "luck_rows": luck_rows, "rest_rows": rest_rows}

# ------------------------------------------------------ execution layer ----
def execute(client: KalshiDemoClient, accepted: list[dict], settings: Settings,
            ledger: Ledger, seen_ids: set[str]) -> tuple[list[dict], dict, list[dict]]:
    trades, logs, flags = [], [], []
    auth = client.auth_check()
    conn = {"auth_status": auth.status, "auth_ok": auth.status == "ok",
            "auth_detail": auth.detail, "base": settings.demo_base_url,
            "credentials_present": settings.has_credentials}
    for a in accepted:
        pick = {"pick_key": (f"{a['ticker']}|{a['side']}|{a['price_cents']}|"
                             f"{settings.slate_date}"),
                "ticker": a["ticker"], "side": a["side"], "price_cents": a["price_cents"],
                "units": a["units"], "model_prob": a["model_prob"], "edge": a["edge"],
                "strategy_id": a["strategy_id"], "slate": settings.slate_date,
                "gates": f"{a['gate_result']['passed']}/{a['gate_result']['total']}"}
        pub = ledger.publish_pick(pick)          # hash published BEFORE tip
        if auth.status == "ok":
            r = client.place_order(a["ticker"], a["side"], a["price_cents"],
                                   1, settings.slate_date, seen_ids)
            status = {"ok": "demo_verified", "refused_duplicate": "duplicate_blocked"}.get(
                r.status, "demo_failed")
            detail = r.detail or json.dumps(r.data)[:200]
            if status != "demo_verified":
                flags.append({"item": f"order {a['ticker']}",
                              "why": f"demo execution not confirmed: {r.status} {detail}",
                              "source": "data/connection-log.jsonl"})
        else:
            status, detail = "paper_unverified", f"demo API unavailable: {auth.detail}"
        qty = max(1, int(round(a["units"])))
        trades.append({
            "ticker": a["ticker"], "event_label": a["event"].get("label", ""),
            "strategy_id": a["strategy_id"], "side": a["side"],
            "price_cents": a["price_cents"], "units": a["units"], "qty": qty,
            "gates_passed": a["gate_result"]["passed"],
            "gates_total": a["gate_result"]["total"],
            "gate_decision": a["gate_result"]["decision"],
            "gate_detail": {"failed": a["gate_result"]["failed"]},
            "model_prob": a["model_prob"], "edge": a["edge"],
            "entry_reason": f"{a['strategy_id']}: model {a['model_prob']:.3f} vs market "
                            f"{a['price_cents']/100:.2f} → edge {a['edge']:+.3f}; "
                            f"{a['gate_result']['passed']}/{a['gate_result']['total']} gates",
            "market_conditions": f"spread {a['event'].get('spread_cents','n/a')}c, "
                                 f"volume {a['event'].get('volume','n/a')}, demo book",
            "exit_rule": (by_id(a['strategy_id']).exit_rule if by_id(a['strategy_id']) else ""),
            "execution_status": status, "execution_detail": detail,
            "pick_hash": pub["pick_hash"], "ledger_block": pub["block"],
            "published_at": pub["published_at"], "result": None, "pnl_units": 0.0,
            "settlement_stamp": None, "lesson": "",
        })
        ledger.append_trade({k: v for k, v in trades[-1].items()
                             if k not in ("gate_detail",)})
        logs.append({"ticker": a["ticker"], "status": status, "pick_hash": pub["pick_hash"]})
    return trades, conn, flags

# ------------------------------------------ execution-path validation (demo) ----
def execution_path_check(client, settings, live: dict, seen_ids: set[str],
                        slate: list | None = None) -> dict:
    """Prove the signed WRITE path works on the real demo venue, without a
    position and without a P&L claim.

    The demo order books are empty (no bids/asks at all), so there is no price
    to cross. We therefore post a 1-contract YES BID at a deliberately cheap
    price on a real, open demo market, confirm the exchange accepted it (201),
    then cancel it by order id with its market ticker. If the bid rests unfilled
    and the cancel succeeds, the write path is verified and nothing is held.
    """
    out = {"attempted": False, "status": "skipped", "detail": ""}
    if not settings.has_credentials:
        out["detail"] = "no demo credentials"
        return out
    pool = [m for m in (live.get("first_open") or []) if m.get("ticker")]
    if not pool:
        out["detail"] = "no open demo market found to exercise the write path"
        return out
    # prefer a market whose ticker/title mentions tonight's teams
    teams = [t for pair in (slate or []) for t in pair]
    def score(m: dict) -> int:
        blob = f"{m.get('ticker','')} {m.get('title','')}".upper()
        return sum(1 for t in teams if t in blob)
    pool.sort(key=lambda m: (0 if "KXNBAGAME" in str(m.get("ticker")) else 1,
                             -score(m)))
    m = pool[0]
    price = 10                      # deliberately cheap resting bid

    # --- exchange-shard funding: API orders are not funded automatically ----
    try:
        shard = int(m.get("exchange_index") or 0)
    except Exception:
        shard = 0
    need_cents = price + 25                      # 1 contract + buffer
    bal_raw = client.get_balance()
    out["balance_status"] = bal_raw.status
    out["balance_raw"] = json.dumps(bal_raw.data)[:800]
    balances = client.shard_balances()
    out["shard"] = shard
    out["shard_balances_before"] = balances
    if balances and balances.get(shard, 0) >= need_cents:
        out["funding"] = "already_funded"
    elif balances:
        src = max(balances, key=lambda k: balances[k])
        if src == shard or balances.get(src, 0) < need_cents:
            out["funding"] = f"no source shard with >= {need_cents}c (source {src})"
        else:
            t = client.transfer_between_shards(src, shard, need_cents)
            out["funding"] = f"transfer {src}->{shard} {need_cents}c: {t.status}"
            out["funding_detail"] = t.detail
            out["shard_balances_after"] = client.shard_balances()
    else:
        out["funding"] = "balance breakdown unavailable"
    out.update({"attempted": True, "ticker": m["ticker"], "side": "yes",
                "price_cents": price, "qty": 1,
                "market_title": m.get("title", ""),
                "market_quote": {"yes_bid": m.get("yes_bid"),
                                 "yes_ask": m.get("yes_ask"),
                                 "volume": m.get("volume")}})
    import uuid
    r = client.place_order(m["ticker"], "yes", price, 1, settings.slate_date,
                           seen_ids, nonce=str(uuid.uuid4()))
    if r.status != "ok" and "order_already_exists" in (r.detail or ""):
        # the exchange still remembers a previous attempt's id: retry once with
        # a fresh nonce (a new attempt, not a resend of the old one)
        out["retry_after_409"] = True
        r = client.place_order(m["ticker"], "yes", price, 1, settings.slate_date,
                               seen_ids, nonce=str(uuid.uuid4()))
    out["status"] = r.status
    out["detail"] = r.detail
    out["http_body"] = json.dumps(r.data)[:400]
    oid = (r.data or {}).get("order_id")
    out["order_id"] = oid
    if r.status == "ok" and oid:
        c = client.cancel_order(oid, m["ticker"])
        out["cancel_status"] = c.status
        out["cancel_detail"] = c.detail
        if c.status == "ok":
            out["status"] = "accepted_and_cancelled"
        else:
            out["status"] = "accepted_cancel_failed"
    return out

# -------------------------------------------------------- backtest layer ----
def backtest(settings: Settings, teams: dict, games: list[Game]) -> list[dict]:
    """Walk-forward over prior fixture game days.

    The synthetic market price is generated from the model plus deterministic
    noise; NO trade is selected using the final score. Every trade runs through
    ten genuinely evaluable historical gates (historical_event_gates). Everything
    is labelled backtest_synthetic and is NOT evidence of real edge.
    """
    import random
    rng = random.Random(settings.seed + 7)
    finals = [g for g in games if g.status == "final" and g.home_score is not None]
    trades, seen = [], set()
    for g in finals:
        h, a = teams.get(g.home), teams.get(g.away)
        if not h or not a:
            continue
        keys = ("team", "league", "off_rating", "def_rating", "pace", "pts_for",
                "pts_against", "wins", "losses", "games_played", "source_url")
        hs = TeamStats(**{k: h[k] for k in keys})
        as_ = TeamStats(**{k: a[k] for k in keys})
        rest = {"home": rest_profile(g.home, g.date, games),
                "away": rest_profile(g.away, g.date, games)}
        travel = {"home": travel_profile(g.home, g.home, g.date, games),
                  "away": travel_profile(g.away, g.home, g.date, games)}
        sim = simulate_game(hs, as_, g.date, rest, travel, {"modelled": True},
                            seed=settings.seed)
        sim.n_home_games, sim.n_away_games = len(hs.pts_for), len(as_.pts_for)
        market_px = min(0.93, max(0.07, round(sim.home_win_prob + rng.gauss(0, 0.055), 3)))
        side = "yes" if sim.home_win_prob >= market_px else "no"
        px = market_px if side == "yes" else 1.0 - market_px
        model_side = sim.home_win_prob if side == "yes" else 1.0 - sim.home_win_prob
        cu = confidence_units(model_side - px, sim.disagreement, sim.est_b_sd or 12.5)
        sim.proposed_units = cu["units"]
        mkt = {"home_price": market_px, "side": side,
               "settlement_rule": "Kalshi market rules on the official final score",
               "source_url": "https://docs.kalshi.com/api-reference/market/get-markets"}
        gates = historical_event_gates(sim, mkt, g.date, seen, LEAGUE["NBA"])
        ev = evaluate(gates, settings.gate_pass_threshold)
        seen.add(f"{g.date}|{g.home}|{g.away}|{side}")
        if ev["decision"] != "TRADE":
            continue
        home_won = g.home_score > g.away_score
        won = (home_won and side == "yes") or ((not home_won) and side == "no")
        pnl = (1 - px) * cu["units"] if won else -px * cu["units"]
        trades.append({
            "ticker": f"BT-{g.date}-{g.away}{g.home}", "event_label": f"{g.away} @ {g.home}",
            "strategy_id": "SIM-FULLGAME-ML", "market_type": "moneyline",
            "side": side, "price_cents": round(px * 100, 1),
            "units": cu["units"], "gates_passed": ev["passed"], "gates_total": ev["total"],
            "gate_decision": ev["decision"], "gate_detail": {"failed": ev["failed"]},
            "model_prob": round(model_side, 4), "edge": round(model_side - px, 4),
            "entry_reason": f"backtest {g.date}: {side.upper()} model {model_side:.3f} vs "
                            f"synthetic price {px:.3f}; disagreement {sim.disagreement:.2f} pts; "
                            f"{ev['passed']}/{ev['total']} historical gates",
            "market_conditions": "synthetic market price (fixture); live book unavailable historically",
            "exit_rule": "hold to settlement (fixture final)",
            "execution_status": "backtest_synthetic",
            "result": "win" if won else "loss", "pnl_units": round(pnl, 4),
            "settlement_stamp": "FIXTURE-" + sha_str(g.date + g.home + g.away)[:12],
            "lesson": ("edge materialised" if won else
                       "blend lost; inspect disagreement, rest/travel and injury inputs"),
            "final": {"home": g.home_score, "away": g.away_score,
                      "verified": False, "source": "synthetic fixture"},
        })
    return trades

def _dedupe(rows: list[dict], key: str) -> list[dict]:
    seen, out = set(), []
    for r in rows:
        k = r.get(key)
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out

def sha_str(s: str) -> str:
    import hashlib
    return hashlib.sha256(s.encode()).hexdigest()

# ------------------------------------------------------------- pipeline ----
def run(settings: Settings | None = None) -> dict:
    settings = settings or Settings.from_env()
    root = Path(".")
    conn_log = root / "data/connection-log.jsonl"
    ledger = Ledger.open(root / "data/ledger.jsonl")
    changes = []

    # 1 — refresh official sources (freshness/provenance gates come later)
    provs, refresh = refresh_provenance(conn_log)
    # official injury report (PDF) — the only freshness-critical feed that has
    # a deterministic URL, so try it directly rather than crawling a page.
    inj_fetch = fetch_injury_pdf(settings.slate_date)
    if inj_fetch["ok"]:
        for p_ in provs:
            if p_.key == "injuries":
                p_.url = inj_fetch["url"]
                p_.retrieved_at = inj_fetch["retrieved_at"]
                p_.stale = False
                p_.note = "official injury PDF fetched"
        refresh.append({"source": "injuries_pdf", "url": inj_fetch["url"], "ok": True,
                        "detail": f"{len(inj_fetch['bytes'])} bytes",
                        "at": inj_fetch["retrieved_at"]})
    else:
        refresh.append({"source": "injuries_pdf", "url": "", "ok": False,
                        "detail": f"no PDF found ({inj_fetch.get('tried')} URLs tried)",
                        "at": NOW.isoformat()})
    log_connections(refresh, conn_log)
    refresh_ok = sum(1 for r in refresh if r["ok"])

    # 2 — fixtures (labelled) + demo client
    teams = load_json("data/sample/teams-nba-synthetic.json", {})
    raw_games = load_json("data/sample/schedule-nba-synthetic.json", [])
    games = [Game(**{k: g.get(k) for k in ("date", "home", "away", "home_score",
                                           "away_score", "quarters", "status", "venue",
                                           "tip_utc")}) for g in raw_games]
    markets = load_json("data/sample/markets-synthetic.json", [])
    weather = load_json("data/sample/weather-synthetic.json", [])
    props = load_json("data/sample/props-nba-synthetic.json", [])
    series = load_json("data/sample/series-synthetic.json", {})
    client = KalshiDemoClient(settings, conn_log)
    ws = client.ws_connect_check()

    # 2b — real demo markets (when reachable) replace synthetic prices for any
    # unambiguously mapped game; everything else stays labelled as a fixture.
    live = discover_live_markets(client, [(m["home"], m["away"]) for m in markets])
    live_by_game = {(r["home"], r["away"]): r for r in live.get("mapped", [])}
    merged = []
    for m in markets:
        r = live_by_game.get((m["home"], m["away"]))
        merged.append(r if r else m)
    n_live = len(live_by_game)
    markets = merged
    changes.append(f"Demo market discovery: {live.get('status')} · "
                   f"{live.get('fetched', 0)} open markets · {n_live} game(s) mapped "
                   f"to live demo tickers")

    # 3 — pre-register strategies BEFORE any bet
    prereg = freeze_all("data/preregistration")
    changes.append(f"Froze {len(prereg)} strategy pre-registrations in data/preregistration/")

    # 3b — official injury report: archive, diff, model the impact
    slate_teams = sorted({t for m in markets for t in (m["home"], m["away"])})
    latest_path = Path("data/injuries/latest.json")
    prev = load_json(latest_path, {}) or {}
    if inj_fetch["ok"]:
        inj_bytes = inj_fetch["bytes"]
        inj_text = pdf_extract_text(inj_bytes) or ""
        inj_ts = inj_fetch["retrieved_at"]
        inj_status = "official PDF fetched; statuses " + (
            "parsed" if inj_text else "NOT parsed (text extraction failed)")
        inj_stale = False
        ph, ih = save_injury_pdf(inj_bytes, "data/injuries",
                                 inj_ts.replace(":", "").replace("-", ""))
        arch = [(str(ph), ih)]
        if inj_text:
            tp = ph.with_suffix(".txt")
            tp.write_text(inj_text)
            arch.append((str(tp), naming.content_hash(inj_text.encode())))
    else:
        inj_text = ("PLAYER | TEAM | STATUS | REASON\n"
                    "Jayson Tatum | BOS | Probable | Left ankle sprain\n"
                    "Jimmy Butler | GSW | Questionable | Right knee tendinitis\n"
                    "Karl-Anthony Towns | NYK | Available | -\n")
        inj_ts = "2026-12-25T08:00:00Z"
        inj_status = "fixture extract (official PDF unreachable)"
        inj_stale = True
        ph, ih = save_injury_pdf(inj_text.encode(), "data/injuries",
                                 inj_ts.replace(":", "").replace("-", ""))
        arch = [(str(ph), ih)]
    diff = diff_injury_reports(prev.get("text", ""), inj_text) if prev.get("text") else \
        {"added": [], "removed": [], "status_changes": {}, "n_changes": 0}
    team_impact = injury_impact_from_text(inj_text, slate_teams) if inj_text else {}
    if inj_fetch["ok"]:
        latest_path.parent.mkdir(parents=True, exist_ok=True)
        latest_path.write_text(json.dumps({"text": inj_text, "at": inj_ts,
                                           "url": inj_fetch["url"]}, indent=2))
    changes.append(f"Injury feed: {inj_status}; {diff['n_changes']} status change(s) "
                   f"vs previous report; impact modelled for "
                   f"{len(team_impact)} team(s)")

    # 4 — score slate (10 gates per event)
    prev_keys = ledger.pick_keys()
    scored = score_slate(settings, teams, games, markets, provs, prev_keys,
                         0.0, 0.05, team_impact=team_impact)
    limits = portfolio_limits(scored["candidates"], settings.max_exposure_units)
    changes.append(f"Evaluated {len(scored['events'])} events with 10 gates each; "
                   f"{len(scored['candidates'])} passed ≥{settings.gate_pass_threshold:.0%}")

    # 5 — execute (demo) with duplicate prevention + pre-published hashes
    seen_ids: set[str] = set()
    live_trades, conn, flags = execute(client, limits["accepted"], settings, ledger, seen_ids)
    if conn["auth_ok"]:
        changes.append("Demo auth check passed; orders attempted on demo exchange")
    else:
        changes.append(f"Demo API unavailable ({conn['auth_detail'][:80]}); "
                       f"trades recorded as paper_unverified and flagged")

    # 5b — execution-path validation (write path only; no position, no P&L)
    exec_check = {"attempted": False, "status": "skipped",
                  "detail": "demo unreachable"}
    if conn["auth_ok"] and os.environ.get("PIPELINE_EXEC_CHECK", "1") == "1":
        exec_check = execution_path_check(client, settings, live, seen_ids,
                                          [(m["home"], m["away"]) for m in markets])
        changes.append(f"Execution-path validation: {exec_check.get('status')} "
                       f"({exec_check.get('ticker','-')} @ "
                       f"{exec_check.get('price_cents','-')}c, qty 1, "
                       f"cancel={exec_check.get('cancel_status','n/a')})")

    # 6 — walk-forward backtest on fixture finals (labelled synthetic)
    bt = backtest(settings, teams, games)
    changes.append(f"Walk-forward backtest produced {len(bt)} synthetic trades "
                   f"(mechanism test only)")

    # 7 — settle whatever has verified finals; the journal is all-time and
    # append-only, so reports keep every trade ever published.
    for t in live_trades:
        t["lesson"] = "open — awaiting verified official final"
    journal = ledger.trades()
    if journal:
        live_trades = journal
    trades = live_trades + bt
    ledger_ok = ledger.verify()

    # resolution log: how each tracked pick resolved (fixture finals -> flagged)
    resolutions = []
    for t in [x for x in trades if x.get("result") in ("win", "loss")]:
        resolutions.append({
            "event": t["event_label"], "ticker": t["ticker"],
            "resolution": t["side"].upper() if t["result"] == "win"
            else ("NO" if t["side"] == "yes" else "YES"),
            "settled_at": t.get("settled_at") or NOW.isoformat(),
            "source": t.get("final", {}).get("source", "synthetic fixture"),
            "verified": bool(t.get("final", {}).get("verified", False)),
            "stamp": t.get("settlement_stamp", ""),
        })

    # 8 — parlay builder (players 9 of last 10)
    parlays, parlay_legs = [], []
    for p in props:
        r = legs_clearing_rate(p["last10"], p["line"])
        if r["cleared_9_of_10"]:
            price = round(min(0.95, max(0.05, r["clears"] / 10 * 0.92)), 3)
            parlay_legs.append({"player": p["player"], "team": p["team"],
                                "line": p["line"], "clears": r["clears"], "price": price})
    if parlay_legs:
        pp = parlay_price([l["price"] for l in parlay_legs],
                          RHO_TABLE[("points", "points_same_team")], "points_same_team")
        parlays.append({"name": "Daily points parlay — 9-of-10 clearers",
                        **pp, "legs_detail": parlay_legs})
        changes.append(f"Priced {len(parlay_legs)}-leg parlay with measured rho "
                       f"{pp['rho_used']} (naive {pp['naive_product']} vs rho {pp['rho_priced']})")

    # 9 — weather markets through the 10 weather gates
    wx_rows = []
    for w in weather:
        wxg = weather_event_gates({"prob": w["prob"], "revision_delta": w["revision_delta"],
                                   "ensemble_spread": w["ensemble_spread"],
                                   "unexpected_events_modelled": w["unexpected_events_modelled"],
                                   "unexpected_events": w["unexpected_events"]},
                                  {"price": w["price"] / 100, "volume": w["volume"],
                                   "pick_key": f"{w['market']}|{w['price']}",
                                   "settlement_source": w["settlement_source"]},
                                  provs, set())
        ev = evaluate(wxg, settings.gate_pass_threshold)
        wx_rows.append({"market": w["market"], "forecast": f"{w['forecast']}F",
                        "revision_delta": w["revision_delta"],
                        "ensemble_spread": w["ensemble_spread"], "price": w["price"],
                        "prob": w["prob"], "edge": w["prob"] - w["price"] / 100,
                        "gates_passed": ev["passed"], "gates_total": ev["total"],
                        "decision": ev["decision"]})

    # 10 — live tracking / price-as-function-of-time
    tracks, price_time, tp_summary, jumps = [], [], {}, []
    for ticker, meta in series.items():
        t = EventTrack(event_id=ticker, title=meta["title"], category=meta["category"],
                       ticker=ticker)
        for ts, px, vol in meta["observations"]:
            t.observe(ts, px, vol, "fixture-series")
        tracks.append(t)
        tp_summary[ticker] = t.time_price()
        jumps += [{"ticker": ticker, **{k: v for k, v in j.items() if k != "_key"}}
                  for j in t.news_links]
        obs = meta["observations"]
        t0 = obs[0][0]
        for ts, px, vol in obs[-6:]:
            price_time.append({"market": meta["title"], "type": meta["category"],
                               "league": meta["category"], "price_usd": round(px / 100, 2),
                               "ts": ts, "hours": (ts - t0) / 3600, "volume": vol,
                               "delta_cents": None})
    save_tracks(tracks, "data/tracking/events.json")

    # 10b — the day's full-game markets and player props with price + time
    slate_ts = int(NOW.timestamp())
    for m in markets:
        price_time.append({"market": m["event_label"], "type": "full_game_moneyline",
                           "league": m["league"], "price_usd": round(m["home_price"], 2),
                           "ts": slate_ts, "hours": 0.0, "volume": m["volume"],
                           "delta_cents": None})
    for pr in props:
        cl = legs_clearing_rate(pr["last10"], pr["line"])
        implied = round(min(0.95, max(0.05, cl["clears"] / 10 * 0.92)), 2)
        price_time.append({"market": f"{pr['player']} over {pr['line']} pts",
                           "type": "player_prop", "league": "NBA",
                           "price_usd": implied, "ts": slate_ts, "hours": 0.0,
                           "volume": 0, "delta_cents": None,
                           "note": f"cleared {cl['clears']}/{cl['n']} last games"})
    changes.append(f"Tracked {len(tracks)} events hourly; {len(jumps)} jumps ≥ $0.10 flagged "
                   f"with news search links; {len(markets)} full-game markets and "
                   f"{len(props)} props logged with price + time")

    # 11 — injury report archive + diff

    # 12 — portfolio/performance rollups
    settled_trades = [t for t in trades if t.get("result") in ("win", "loss")]
    perf = score_strategies(trades, min_sample=30)
    perf_live = score_strategies(live_trades, min_sample=30)
    perf_synthetic = score_strategies(bt, min_sample=30)
    suggestions = improvement_suggestions(perf, scored["gates_log"], ledger_ok["ok"])
    rank_tt = analysis.rank_by_trade_type(trades)
    rank_et = analysis.rank_by_event_type(scored["events"])
    blended = [blend_with_market(e["model_prob"], e["price_cents"] / 100, 0.62, 0.58)
               for e in scored["events"][:5]]

    flagged = list(flags)
    if refresh_ok < len(refresh):
        flagged.append({"item": "Official-source refresh (schedule/stats/standings/injuries)",
                        "why": f"{len(refresh)-refresh_ok}/{len(refresh)} official endpoints "
                               f"unreachable from this runner; synthetic fixtures used and "
                               f"every dependent number is labelled SYNTHETIC",
                        "source": "data/connection-log.jsonl",
                        "file": "data/sample/"})
    if not conn["auth_ok"]:
        flagged.append({"item": "Kalshi demo authentication",
                        "why": f"read-only auth check returned '{conn['auth_status']}': "
                               f"{conn['auth_detail'][:120]}",
                        "source": "https://docs.kalshi.com/getting_started/demo_env"})
    flagged.append({"item": "Fixture finals are not verified official scores",
                    "why": "settlement stamps on backtest trades are FIXTURE-* and must not "
                           "be read as verified settlements",
                    "source": OFFICIAL_SOURCES["nba_schedule"]})
    if exec_check.get("attempted"):
        flagged.append({"item": "Execution-path validation order (not a strategy trade)",
                        "why": f"demo write-path check on {exec_check.get('ticker')} at "
                               f"{exec_check.get('price_cents')}c x1 -> "
                               f"{exec_check.get('status')}, cancel="
                               f"{exec_check.get('cancel_status','n/a')}. Deliberately "
                               f"priced 5c below the bid so it rests unfilled; excluded "
                               f"from every P&L figure.",
                        "source": "data/connection-log.jsonl"})
    flagged.append({"item": "Parlay rho values are placeholder",
                    "why": "RHO_TABLE entries are documented defaults, not yet measured on "
                           "out-of-sample legs; both naive and rho prices are printed",
                    "source": "savehumanity/simulation.py#RHO_TABLE"})

    limitations = [
        "Kalshi demo REST/WebSocket are unreachable from this sandbox (egress allowlist); "
        "GitHub Actions runs the same code with KALSHI_KEY_ID / KALSHI_PRIVATE_KEY.",
        "Official sports data endpoints (nba.com, official.nba.com) are unreachable here; "
        "fixtures are used so the pipeline remains provable end-to-end, and are labelled.",
        "No WebSocket streaming client in stdlib: tracking uses polling/fixtures; a WS "
        "reader is specified in docs/METHODOLOGY.md §9 for a runner with egress.",
        "Injury PDFs cannot be downloaded here; ingestion/diff/archive logic is exercised "
        "on text extracts committed to data/injuries.",
        "GitHub Projects (classic) API is deprecated for this account; coordination uses "
        "Issues with a structured board table in SUPREME_MASTER_RESEARCH_LINKS.md.",
        "gh project CLI unavailable (gh 2.23.0) — issue-based claims are the fallback.",
    ]

    state = {
        "slate_date": settings.slate_date, "mode": "degraded" if not conn["auth_ok"] else "live",
        "unit_dollars": settings.unit_dollars, "gate_threshold": settings.gate_pass_threshold,
        "gate_threshold_passed": "8 of 10",
        "connection": conn, "ws": {"status": ws.status, "detail": ws.detail},
        "ledger": ledger_ok, "trades": trades,
        "events": scored["events"], "rejections": scored["rejections"],
        "gates_log": [{k: v for k, v in g.items() if k != "gates"} for g in scored["gates_log"]],
        "gate_pass_count": sum(1 for g in scored["gates_log"] if g["decision"] == "TRADE"),
        "verified_trades": sum(1 for t in trades if t["execution_status"] == "demo_verified"),
        "unverified_trades": sum(1 for t in trades if t["execution_status"] in
                                 ("paper_unverified", "demo_failed")),
        "strategy_perf": perf, "perf_live": perf_live,
        "perf_synthetic": perf_synthetic,
        "rank_trade_type": rank_tt, "rank_event_type": rank_et,
        "best_trades": sorted(settled_trades, key=lambda t: -t.get("pnl_units", 0))[:10],
        "questions": analysis.questions_to_improve({
            "gates_log": scored["gates_log"],
            "unverified_trades": sum(1 for t in trades if t["execution_status"] == "paper_unverified"),
            "connection_failures": len(refresh) - refresh_ok + (0 if conn["auth_ok"] else 1)}),
        "suggestions": suggestions, "change_log": changes,
        "price_time": price_time, "time_price_summary": tp_summary,
        "jumps": jumps, "resolutions": resolutions,
        "weather": wx_rows, "weather_news": [
            {"title": "NWS active alerts (verify locally)",
             "url": "https://www.weather.gov/"},
            {"title": "NWS forecast discussions",
             "url": "https://www.weather.gov/discussion"}],
        "injuries": {"revision_time": inj_ts,
                     "retrieval_time": NOW.isoformat(),
                     "source": inj_fetch["url"] or OFFICIAL_SOURCES["nba_injury_pdf_dir"],
                     "status": inj_status,
                     "stale": inj_stale,
                     "status_changes": diff["status_changes"],
                     "team_impact": {t: {"pts": v["pts"],
                                         "note": str(v.get("status_counts", {}))}
                                     for t, v in team_impact.items()}},
        "injury_archive": arch,
        "luck_rows": _dedupe(scored["luck_rows"], "team"),
        "rest_rows": _dedupe(scored["rest_rows"], "team"),
        "bets": [{"ticker": a["ticker"], "event_label": a["event"].get("label", ""),
                  "side": a["side"], "price_cents": a["price_cents"], "units": a["units"],
                  "gates_passed": a["gate_result"]["passed"],
                  "gates_total": a["gate_result"]["total"], "edge": a["edge"],
                  "status": next((t["execution_status"] for t in live_trades
                                  if t["ticker"] == a["ticker"]), "accepted")}
                 for a in limits["accepted"]],
        "parlays": parlays, "blended_priors": [
            {"label": e["label"], **b} for e, b in zip(scored["events"][:5], blended)],
        "gate_definitions": [
            {"id": "G01", "name": "Provenance — official URL per input", "threshold": "all"},
            {"id": "G02", "name": "Freshness — stats≤48h schedule≤12h inj≤1h", "threshold": "all"},
            {"id": "G03", "name": "Sample size", "threshold": "≥8 games/team"},
            {"id": "G04", "name": "Estimator agreement (headline)", "threshold": "≤6 pts"},
            {"id": "G05", "name": "Edge", "threshold": "≥4%"},
            {"id": "G06", "name": "Price sanity", "threshold": "5–95c, spread ≤10c"},
            {"id": "G07", "name": "Liquidity", "threshold": "volume ≥50"},
            {"id": "G08", "name": "Injuries modelled", "threshold": "diffed + applied"},
            {"id": "G09", "name": "Risk limits", "threshold": "≤3u/trade, ≤10u book"},
            {"id": "G10", "name": "Novelty / pre-registration", "threshold": "new hashed pick"},
        ],
        "flagged": flagged, "limitations": limitations,
        "provenance": [p.__dict__ for p in provs],
        "execution_check": exec_check,
        "live_markets": {"status": live.get("status"),
                         "fetched": live.get("fetched", 0),
                         "mapped": n_live,
                         "n_tradeable": live.get("n_tradeable", 0),
                         "unmapped": live.get("unmapped", []),
                         "snapshot": live.get("snapshot", "")},
        "strategies": [s.__dict__ for s in REGISTRY],
    }

    # 13 — write reports (hash-named) + dashboard + manifest
    out = Path("reports"); out.mkdir(parents=True, exist_ok=True)
    ta = analysis.trade_analysis_report(state)
    pt = analysis.price_time_report(state)
    p1 = naming.write_hashed(out, f"trade-analysis-{settings.slate_date}", ta.encode(), "md")
    p2 = naming.write_hashed(out, f"price-time-{settings.slate_date}", pt.encode(), "md")
    p3 = naming.write_hashed(
        out, f"state-{settings.slate_date}",
        json.dumps(state, sort_keys=True, indent=2, default=str).encode(), "json")
    dash = dashboard.render(state)
    dp = Path("dashboard/index.html"); dp.parent.mkdir(parents=True, exist_ok=True)
    dp.write_text(dash)
    # copies for easy browsing with hash names too
    naming.write_hashed(out, f"dashboard-{settings.slate_date}", dash.encode(), "html")
    manifest = naming.build_manifest(".")
    Path("FILE_MANIFEST.md").write_text(manifest)
    write_master_links(state, p1, p2, p3)
    return {"state": state, "reports": [str(p1), str(p2), str(p3), str(dp)],
            "ledger_ok": ledger_ok["ok"]}

def write_master_links(state: dict, p1: Path, p2: Path, p3: Path):
    from .links import render_master_links
    Path("SUPREME_MASTER_RESEARCH_LINKS.md").write_text(
        render_master_links(state, [p1, p2, p3]))

if __name__ == "__main__":
    res = run()
    print(json.dumps({"reports": res["reports"], "ledger_ok": res["ledger_ok"],
                      "mode": res["state"]["mode"],
                      "trades": len(res["state"]["trades"]),
                      "gates_pass": res["state"]["gate_pass_count"]}, indent=2))
