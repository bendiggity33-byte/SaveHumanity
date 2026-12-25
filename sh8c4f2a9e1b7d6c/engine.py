# SH-UID:unique_id('sh8c4f2a9e1b7d6c/engine.py')
"""End-to-end autonomous cycle:

official/sample slate -> two independent estimators -> Monte Carlo ->
market-anchored prior -> 10 validation gates -> 1-unit staking ->
hash-anchored pick (published pre-tip) -> Kalshi DEMO order (only when
auth_check passed; failures logged, cycle continues) -> trade log with
full reasoning -> settlement from official finals when available.

Also: player-prop evaluation for every player on the slate and the
9-of-last-10 daily parlay, priced with measured rho.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

from .config import SystemConfig
from .core import GameInput, MarketQuote, PlayerInput, TeamInput, utcnow
from .estimators import (
    blend_probabilities,
    disagreement,
    estimator_a_team_rating,
    estimator_b_player_minutes,
    game_rest,
    market_anchored_prior,
    team_luck,
)
from .gates import GateContext, evaluate_gates
from .kalshi import KalshiDemoClient
from .ledger import Ledger
from .parlay import build_nine_of_ten_parlay, measured_rho, price_parlay
from .schedule import load_arena_coordinates, travel_km
from .simulation import (
    adjusted_player_mean,
    cleared_last_n,
    minutes_impact_fraction,
    prop_over_probability,
    simulate_game,
    simulate_prop_mc,
    cover_probability,
    margin_from_p,
    total_over_probability,
)
from .staking import expected_value_per_unit, size_bet

STRATEGY_ID = "SH-SIM-GATE-v1"
PREREG_SPEC = {
    "strategy_id": STRATEGY_ID,
    "hypothesis": "Full-game simulation anchored prob, when >=75% of 10 validation gates pass, has positive EV vs Kalshi demo prices.",
    "signal": "anchored_p (two-estimator blend + market prior) - price >= gate.min_edge",
    "thresholds": "see config.GateConfig defaults at freeze time; required_fraction<=0.75",
    "universe": ["NBA", "NFL", "NCAA football", "NCAA men's basketball", "NCAA women's basketball",
                 "Kalshi demo: weather, culture, crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest"],
    "settlement_rule": "Official final score / Kalshi demo market result; settle only after verified finals; outcome_yes for the backed side.",
    "staking": "1-unit confidence system, 0.5-2.0 units (staking.py); demo dollars only.",
}

EXIT_PREREG_SPEC = {
    "strategy_id": "SH-EXIT-v1",
    "hypothesis": "Exits triggered at +/-15c adverse/favourable moves vs entry improve paper ROI vs hold-to-settle.",
    "signal": "tracked backed-side price move >= 15c from entry (tracker.evaluate_exit_review, 15c variant)",
    "thresholds": "flag at 15c; v1 (SH-SIM-GATE-v1) remains hold-to-settlement — flags are paper-evaluated only until this spec's own >=30 settled exits exist",
    "universe": "same as SH-SIM-GATE-v1",
    "settlement_rule": "paper exit at flagged price; settled picks still settle from official finals for the hold-to-settle counterfactual",
    "staking": "same 1-unit confidence sizes as entry; no re-entry",
}


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def load_sample_slate(path: Path) -> tuple[list[GameInput], dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    retrieved = _dt(raw.get("retrieved_at"))
    injury_rev = _dt(raw.get("injury_revision_at"))
    games = []
    for g in raw["games"]:
        def team(t):
            return TeamInput(
                name=t["name"], rating=t["rating"], wins=t["wins"], losses=t["losses"],
                point_diff_per_game=t["point_diff_per_game"],
                home_wins=t.get("home_wins", 0), home_games=t.get("home_games", 0),
                schedule=[_dt(s) for s in t.get("schedule", [])],
                arena=t.get("arena", t["name"]),
                players=[PlayerInput(**p) for p in t.get("players", [])],
            )
        m = g["market"]
        games.append(GameInput(
            league=g["league"], game_id=g["game_id"], home=team(g["home"]), away=team(g["away"]),
            tip_time=_dt(g["tip_time"]), source=g.get("source", "sample"),
            source_url=g.get("source_url", ""), retrieved_at=retrieved,
            data_retrieved_at=retrieved, injury_revision_at=injury_rev,
            market=MarketQuote(
                ticker=m["ticker"], category=m["category"], yes_price=m["yes_price"],
                yes_bid=m.get("yes_bid"), yes_ask=m.get("yes_ask"),
                event_ticker=m.get("event_ticker", ""), source=m.get("source", "sample"),
                total_line=m.get("total_line"), total_over_price=m.get("total_over_price"),
                spread_line=m.get("spread_line"), spread_price=m.get("spread_price"),
                source_url=m.get("source_url", ""), retrieved_at=retrieved,
            ),
        ))
    return games, raw


def load_official_results(csv_path: Path) -> list[dict]:
    import csv as _csv
    with open(csv_path, newline="", encoding="utf-8") as fh:
        return list(_csv.DictReader(fh))


class CycleResult:
    def __init__(self):
        self.game_evals: list[dict] = []
        self.prop_evals: list[dict] = []
        self.parlay: dict | None = None
        self.trades: list[dict] = []
        self.settlements: list[dict] = []
        self.ingest_log: list[dict] = []
        self.auth: dict = {}
        self.generated_at = utcnow().isoformat()
        self.sample_label = ""


def _client_order_id(ticker: str, strategy: str) -> str:
    """Deterministic idempotency key: same decision -> same id -> the
    demo exchange/ledger rejects a duplicate retry."""
    h = hashlib.sha256(f"{strategy}:{ticker}".encode()).hexdigest()[:20]
    return f"sh-{h}"


def run_cycle(games: list[GameInput], arenas: dict, ledger: Ledger,
              cfg: SystemConfig, client: KalshiDemoClient | None = None,
              trade_log_path: Path | None = None, now: datetime | None = None,
              place_demo_orders: bool = False, exec_mode: str = "paper") -> CycleResult:
    """exec_mode='paper': sample/offline data may record PAPER_SAMPLE trades
    (orders suppressed). exec_mode='live': only official-provenance data
    reaches the Kalshi DEMO order path (caller must pass auth-check first)."""
    now = now or utcnow()
    res = CycleResult()
    ledger.freeze_preregistration(STRATEGY_ID, PREREG_SPEC)
    ledger.freeze_preregistration("SH-EXIT-v1", EXIT_PREREG_SPEC)  # frozen before any exit evaluation
    open_tickers = {t["ticker"] for t in _read_jsonl(trade_log_path)
                    if t.get("status") in ("OPEN", "PAPER_SAMPLE")}
    all_players: list[PlayerInput] = []

    for game in games:
        rest_home, rest_away = game_rest(game)
        luck = team_luck(game)
        est_a = estimator_a_team_rating(game, rest_home, rest_away, arenas, cfg.sim)
        est_b = estimator_b_player_minutes(game, rest_home, rest_away, cfg.sim)
        blended = blend_probabilities(est_a, est_b, cfg.estimator_weights)
        mkt_p = game.market.yes_price if game.market else None
        anchored = market_anchored_prior(blended, mkt_p, cfg.market_prior_weight)
        dis = disagreement(est_a, est_b)
        sim = simulate_game(game, est_a.margin_mean, cfg.sim)
        max_impact = max(
            [minutes_impact_fraction(p) for t in (game.home, game.away) for p in t.players] or [0.0]
        )
        # two-sided decision: back YES(home) or NO(away), whichever the
        # anchored prior favours; gates/EV/staking all use the backed side.
        home_price = game.market.yes_price if game.market else 0.5
        side = "yes" if anchored >= home_price else "no"  # back whichever side has positive edge
        p_side = anchored if side == "yes" else 1.0 - anchored
        price_side = home_price if side == "yes" else 1.0 - home_price
        price = home_price
        ctx = GateContext(
            game=game, est_a=est_a, est_b=est_b, blended_p=blended, anchored_p=anchored,
            disagreement=dis, luck=luck, rest_home=rest_home, rest_away=rest_away,
            travel_home_km=travel_km(game.home, game.away.arena, arenas),
            travel_away_km=travel_km(game.away, game.home.arena, arenas),
            max_minutes_impact=max_impact, now=now, open_tickers=open_tickers,
            p_side=p_side, price_side=price_side,
            paper_sample_mode=(exec_mode == "paper"),
        )
        verdict = evaluate_gates(ctx, cfg.gates)
        edge = p_side - price_side
        ev = expected_value_per_unit(p_side, price_side, 1.0, cfg.staking.unit_dollars)
        stake = size_bet(p_side, price_side, edge, dis, verdict.passed_fraction, cfg.staking)
        decision = {
            "game_id": game.game_id, "league": game.league,
            "matchup": f"{game.away.name} @ {game.home.name}",
            "tip_time": game.tip_time.isoformat(),
            "p_a_team_rating": round(est_a.p_home_win, 4),
            "p_b_player_minutes": round(est_b.p_home_win, 4),
            "disagreement_HEADLINE": round(dis, 4),
            "p_blend_beneath": round(blended, 4),
            "p_market_anchored": round(anchored, 4),
            "sim_p_home_win": round(sim.p_home_win, 4),
            "market_price": price, "backed_side": side,
            "backed_team": game.home.name if side == "yes" else game.away.name,
            "p_side": round(p_side, 4), "price_side": round(price_side, 4),
            "edge": round(edge, 4),
            "ev_per_1_unit_demo_usd": round(ev, 2),
            "luck_home_z": round(luck["home"]["z"], 2),
            "luck_away_z": round(luck["away"]["z"], 2),
            "rest_home": rest_home, "rest_away": rest_away,
            "gates": [{"gate": r.name, "passed": r.passed, "evidence": r.evidence} for r in verdict.results],
            "gate_summary": verdict.summary(),
            "trade_allowed": verdict.trade_allowed,
            "stake_units": stake.units, "stake_tier": stake.tier,
            "confidence": round(stake.confidence, 3),
            "kelly_fraction_reporting_only": round(stake.kelly_fraction, 4),
            "detail_a": est_a.detail, "detail_b": est_b.detail,
            "totals": ({"total_line": game.market.total_line,
                        "model_total_mean": round(sim.total_mean, 2),
                        "p_over": round(total_over_probability(sim.total_mean, cfg.sim.total_sd, game.market.total_line), 4),
                        "market_over_price": game.market.total_over_price,
                        "edge_over": round(total_over_probability(sim.total_mean, cfg.sim.total_sd, game.market.total_line) - game.market.total_over_price, 4)}
                       if (game.market and game.market.total_line is not None and game.market.total_over_price is not None) else None),
            "spread": ({"spread_line": game.market.spread_line,
                        "anchored_margin_mean": round(margin_from_p(anchored, cfg.sim.margin_sd), 2),
                        "p_home_cover": round(cover_probability(margin_from_p(anchored, cfg.sim.margin_sd), cfg.sim.margin_sd, game.market.spread_line), 4),
                        "market_cover_price": game.market.spread_price,
                        "edge_cover": round(cover_probability(margin_from_p(anchored, cfg.sim.margin_sd), cfg.sim.margin_sd, game.market.spread_line) - game.market.spread_price, 4)}
                       if (game.market and game.market.spread_line is not None and game.market.spread_price is not None) else None),
        }
        res.game_evals.append(decision)

        # player props for every player on the slate
        for team in (game.home, game.away):
            for p in team.players:
                all_players.append(p)
                if p.line is not None:
                    res.prop_evals.append({
                        "player": p.name, "team": p.team, "game_id": game.game_id,
                        "line": p.line, "status": p.status,
                        "adj_mean": round(adjusted_player_mean(p), 2),
                        "p_over_analytic": round(prop_over_probability(p, cfg.sim), 4),
                        "p_over_mc": round(simulate_prop_mc(p, cfg.sim), 4),
                        "cleared_last_10": cleared_last_n(p, 10),
                        "market_price_if_any": p.market_price,
                    })

        if verdict.trade_allowed and game.market:
            coid = _client_order_id(game.market.ticker, STRATEGY_ID)
            pick = {
                "ticker": game.market.ticker, "side": side, "price": round(price_side, 4),
                "est_a_p_home": round(est_a.p_home_win, 4), "est_b_p_home": round(est_b.p_home_win, 4),
                "anchored_p": round(p_side, 4), "units": stake.units,
                "game_id": game.game_id, "league": game.league, "tip_time": game.tip_time.isoformat(),
                "client_order_id": coid,
            }
            entry = ledger.publish_pick(STRATEGY_ID, pick)  # hash published pre-tip
            is_sample = game.source == "sample"
            live_order = bool(exec_mode == "live" and place_demo_orders and client is not None
                              and not client.dry_run and not is_sample)
            order_result = {"skipped": "PAPER_SAMPLE: sample data never reaches the order path"
                            if (is_sample or exec_mode == "paper") else
                            "demo client not supplied / dry-run by default"}
            if live_order:
                try:
                    order_result = client.place_order(
                        ticker=game.market.ticker, side=side, count=stake.contracts,
                        yes_price_cents=int(round(price_side * 100)), client_order_id=coid)
                except Exception as exc:
                    order_result = {"error": f"{type(exc).__name__}: {exc}",
                                    "note": "logged; cycle continues with other work"}
            trade = {
                "ts": now.isoformat(), "ticker": game.market.ticker, "game_id": game.game_id, "league": game.league,
                "matchup": f"{game.away.name} @ {game.home.name}",
                "strategy": STRATEGY_ID, "pick_hash": entry["hash"],
                "published_at": entry["ts"], "side": side,
                "backed_team": decision["backed_team"],
                "price": round(price_side, 4), "anchored_p": round(p_side, 4),
                "disagreement": round(dis, 4), "edge": round(edge, 4),
                "est_a_p_home": round(est_a.p_home_win, 4), "est_b_p_home": round(est_b.p_home_win, 4),
                "gate_fraction": verdict.passed_fraction, "units": stake.units,
                "contracts": stake.contracts, "client_order_id": coid,
                "order_result": order_result,
                "status": "PAPER_SAMPLE" if (is_sample or exec_mode == "paper") else "OPEN",
                "outcome": None, "pnl_demo_usd": None,
                "reasoning_entry": (f"entered: {verdict.summary()}; backed {side.upper()} "
                                    f"({decision['backed_team']}) anchored p={p_side:.3f} "
                                    f"vs price {price_side:.2f} (edge {edge:+.3f}); disagreement "
                                    f"{dis:.3f}; sim p_home={sim.p_home_win:.3f}"),
                "reasoning_exit_rule": "settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration",
                "gates": decision["gates"],
            }
            res.trades.append(trade)
            open_tickers.add(game.market.ticker)
            if trade_log_path:
                _append_jsonl(trade_log_path, trade)

    # daily 9-of-10 parlay, priced with measured rho vs naive
    legs_meta = build_nine_of_ten_parlay(all_players, max_legs=4)
    if len(legs_meta) >= 2:
        by_name = {p.name: p for p in all_players}
        legs = [(m["player"], prop_over_probability(by_name[m["player"]], cfg.sim)) for m in legs_meta]
        rho = measured_rho(by_name[legs[0][0]].last10, by_name[legs[1][0]].last10)
        res.parlay = {"builder": "cleared line in >=9 of last 10 logged games",
                      "candidates": legs_meta, **price_parlay(legs, rho)}
    return res


def _read_jsonl(path: Path | None) -> list[dict]:
    if not path or not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def _append_jsonl(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj) + "\n")


def settle_from_official_results(trades: list[dict], results: list[dict],
                                 ledger: Ledger) -> list[dict]:
    """Settle only after verified finals. Sample rows settle sample picks
    (labelled); live rows must carry status containing 'verified'."""
    settlements = []
    by_key = {}
    for r in results:
        by_key[(r["home_team"], r["away_team"])] = r
        by_key[(r["away_team"], r["home_team"])] = r
    for t in trades:
        if t.get("outcome") is not None:
            continue
        # trade game_id like 2026-12-25-LAL-BOS is not a team-name key; only
        # settle when ticker/matchup mapping is explicit in the trade record.
        matchup = t.get("matchup", "")
        if "@" not in matchup:
            continue
        away, home = [s.strip() for s in matchup.split(" @ ", 1)]
        row = by_key.get((home, away))
        if not row or "verified" not in row.get("status", ""):
            continue
        fh, fa = int(row["final_home"]), int(row["final_away"])
        if fh == fa:
            continue  # tie/OT-pending: never settle; official final not yet decisive
        home_won = 1 if fh > fa else 0
        outcome = home_won  # picks are YES on the home side in v1
        cost = t["contracts"] * t["price"]
        pnl = (t["contracts"] * 1.0 - cost) if outcome else -cost
        entry = ledger.settle_pick(t["pick_hash"], outcome,
                                   f"official results feed {row['date']} {away}@{home} {fa}-{fh} ({row['status']})")
        # CLV: closing-line value vs the price we took (positive = beat the close).
        clv_cents = None
        closing_yes = row.get("closing_yes_price")
        if closing_yes not in (None, ""):
            closing_side = float(closing_yes) if t.get("side", "yes") == "yes" else 1.0 - float(closing_yes)
            clv_cents = round((closing_side - t["price"]) * 100, 2)
        settlements.append({**t, "outcome": outcome, "pnl_demo_usd": round(pnl, 2), "clv_cents": clv_cents,
                            "settlement_ledger_hash": entry["hash"],
                            "settled_at": entry["ts"]})
    return settlements
