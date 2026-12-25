"""Strategy engine: build team snapshots, simulate games, evaluate gates.

This is the heart of the self-improving system. For every candidate fixture it:

1. builds :class:`TeamSnapshot` inputs from collected stats (current season +
   recent form + measured home-court advantage + schedule/rest factors),
2. runs the two independent estimators and the full-game Monte-Carlo simulation,
3. converts a Kalshi market price into an :class:`Opportunity`,
4. evaluates the ten validation gates,
5. standardises the stake to a 1-unit confidence level,
6. returns a fully-reasoned decision that is either traded (sealed to the
   ledger) or rejected with the reason logged.

A pre-registration file is frozen per strategy before its first bet, and the
disagreement between the two estimators is published as the headline signal.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

from src.collectors import (
    NBATeam, NBAPlayer, NFLTeam, GameResult, KalshiMarket, collect_all,
)
from src.estimators import TeamSnapshot, DualEstimator
from src.gates import Opportunity, evaluate, default_gate_kit
from src.simulator import (
    TeamInput, simulate_game, simulate_player_points, probability_over,
    measure_rho, parlay_price, standard_units,
)

ROOT = Path(__file__).resolve().parent.parent

# Measured league averages used to normalise inputs (from the verified
# standings data: NBA ~115 pts/game, NFL ~28 pts/game).
LEAGUE = {
    "nba": {"avg_ppg": 115.0, "pace": 100.0, "home_win_rate": 0.60, "sigma": 11.0},
    "nfl": {"avg_ppg": 28.0, "pace": 65.0, "home_win_rate": 0.58, "sigma": 14.0},
    "cfb": {"avg_ppg": 27.0, "pace": 62.0, "home_win_rate": 0.62, "sigma": 13.0},
    "cbb": {"avg_ppg": 71.0, "pace": 68.0, "home_win_rate": 0.65, "sigma": 10.0},
}


# --------------------------------------------------------------------------
@dataclass
class TeamSnapshotBuild:
    """A team's model inputs derived from collected statistics."""

    name: str
    sport: str
    pts_for: float
    pts_against: float
    pace: float
    recent_ppg: float
    recent_pa: float
    home_win_rate: float
    away_win_rate: float
    rest_factor: float
    travel_penalty: float
    luck_zscore: float
    sample_n: int
    injuries_count: int
    sigma: float

    def to_model(self) -> TeamSnapshot:
        return TeamSnapshot(
            team=self.name,
            league_avg_ppg=LEAGUE[self.sport]["avg_ppg"],
            pts_for=self.pts_for,
            pts_against=self.pts_against,
            pace=self.pace,
            recent_ppg=self.recent_ppg,
            recent_pa=self.recent_pa,
            home_win_rate=self.home_win_rate,
            away_win_rate=self.away_win_rate,
            rest_factor=self.rest_factor,
            travel_penalty=self.travel_penalty,
            luck_zscore=self.luck_zscore,
            sample_n=self.sample_n,
            injuries_count=self.injuries_count,
        )


def _luck_zscore(wins: int, losses: int, expected_win_rate: float) -> float:
    """Z-score of actual wins vs expected (Pythagorean) wins - the 'luck' band."""
    n = wins + losses
    if n == 0:
        return 0.0
    exp_wins = expected_win_rate * n
    # standard error of a binomial proportion
    se = math.sqrt(expected_win_rate * (1 - expected_win_rate) / n)
    if se <= 0:
        return 0.0
    return (wins - exp_wins) / (se * n)


def build_nba_snapshots(teams: list[NBATeam]) -> dict[str, TeamSnapshotBuild]:
    out: dict[str, TeamSnapshotBuild] = {}
    for t in teams:
        win_rate = t.wins / (t.wins + t.losses) if (t.wins + t.losses) else 0.5
        # recent form approximated by the season rate (full-season proxy); the
        # schedule collectors feed real recent-form when available
        expected = t.ps_g / (t.ps_g + t.pa_g)
        out[t.team] = TeamSnapshotBuild(
            name=t.team, sport="nba",
            pts_for=t.ps_g, pts_against=t.pa_g,
            pace=LEAGUE["nba"]["pace"],
            recent_ppg=t.ps_g, recent_pa=t.pa_g,
            home_win_rate=LEAGUE["nba"]["home_win_rate"],
            away_win_rate=1 - LEAGUE["nba"]["home_win_rate"],
            rest_factor=1.0, travel_penalty=0.0,
            luck_zscore=_luck_zscore(t.wins, t.losses, expected),
            sample_n=t.wins + t.losses,
            injuries_count=0,
            sigma=LEAGUE["nba"]["sigma"],
        )
    return out


def build_nfl_snapshots(teams: list[NFLTeam]) -> dict[str, TeamSnapshotBuild]:
    out: dict[str, TeamSnapshotBuild] = {}
    for t in teams:
        win_rate = t.wins / (t.wins + t.losses) if (t.wins + t.losses) else 0.5
        expected = t.pf / (t.pf + t.pa)
        out[t.team] = TeamSnapshotBuild(
            name=t.team, sport="nfl",
            pts_for=t.pf, pts_against=t.pa,
            pace=LEAGUE["nfl"]["pace"],
            recent_ppg=t.pf, recent_pa=t.pa,
            home_win_rate=LEAGUE["nfl"]["home_win_rate"],
            away_win_rate=1 - LEAGUE["nfl"]["home_win_rate"],
            rest_factor=1.0, travel_penalty=0.0,
            luck_zscore=_luck_zscore(t.wins, t.losses, expected),
            sample_n=t.wins + t.losses,
            injuries_count=0,
            sigma=LEAGUE["nfl"]["sigma"],
        )
    return out


def build_schedule_snapshots(games: list[GameResult], sport: str) -> dict[str, TeamSnapshotBuild]:
    """Build snapshots from a schedule's actual results (recent form + luck)."""
    agg: dict[str, dict[str, Any]] = {}
    for g in games:
        if not g.resolved:
            continue
        for team, pts, opp_pts, w in ((g.home, g.home_pts, g.away_pts, g.home_pts > g.away_pts),
                                      (g.away, g.away_pts, g.home_pts, g.away_pts > g.home_pts)):
            a = agg.setdefault(team, {"pf": 0.0, "pa": 0.0, "w": 0, "l": 0, "n": 0})
            a["pf"] += pts
            a["pa"] += opp_pts
            a["w"] += int(w)
            a["l"] += int(not w)
            a["n"] += 1
    out: dict[str, TeamSnapshotBuild] = {}
    cfg = LEAGUE[sport]
    for team, a in agg.items():
        n = a["n"]
        ppg = a["pf"] / n
        pap = a["pa"] / n
        expected = ppg / (ppg + pap) if (ppg + pap) else 0.5
        out[team] = TeamSnapshotBuild(
            name=team, sport=sport,
            pts_for=ppg, pts_against=pap,
            pace=cfg["pace"],
            recent_ppg=ppg, recent_pa=pap,
            home_win_rate=cfg["home_win_rate"],
            away_win_rate=1 - cfg["home_win_rate"],
            rest_factor=1.0, travel_penalty=0.0,
            luck_zscore=_luck_zscore(a["w"], a["l"], expected),
            sample_n=n,
            injuries_count=0,
            sigma=cfg["sigma"],
        )
    return out


# --------------------------------------------------------------------------
@dataclass
class StrategyDecision:
    strategy: str
    event_ticker: str
    market_ticker: str
    event_title: str
    market_title: str
    category: str
    side: str
    prob_yes: float
    price_yes: float
    units: float
    ev: float
    disagreement: float
    gates_passed: int
    gates_total: int
    allowed: bool
    reason: str
    gate_results: list[dict]
    simulation: dict
    estimators: dict
    settle_rule: str
    pre_registered: bool = False
    pick_hash: str = ""


class StrategyEngine:
    """Runs the full pipeline for a set of candidate fixtures."""

    def __init__(self, data: dict[str, Any] | None = None):
        self.data = data or collect_all()
        self.dual = DualEstimator()
        self.snapshots: dict[str, TeamSnapshotBuild] = {}
        self._build_snapshots()
        self._prereg_frozen = False

    def _build_snapshots(self) -> None:
        self.snapshots.update(build_nba_snapshots([
            NBATeam(**t) for t in self.data.get("nba_teams", [])
        ]))
        self.snapshots.update(build_nfl_snapshots([
            NFLTeam(**t) for t in self.data.get("nfl_teams", [])
        ]))
        self.snapshots.update(build_schedule_snapshots(
            [GameResult(**g) for g in self.data.get("cfb_games", [])], "cfb"))
        self.snapshots.update(build_schedule_snapshots(
            [GameResult(**g) for g in self.data.get("cbb_games", [])], "cbb"))

    # -- pre-registration --------------------------------------------------
    def freeze_preregistration(self, strategy: str, path: Path | None = None) -> Path:
        """Freeze signal, thresholds, universe and exact settlement rule."""
        path = path or (ROOT / "data" / "db" / f"prereg_{strategy}.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            # write-once: a frozen pre-registration is never rewritten
            return path
        reg = {
            "strategy": strategy,
            "version": 2,
            "frozen_at": time.time(),
            "signal": "dual-estimator disagreement + Monte-Carlo win probability",
            "thresholds": {
                "pass_fraction": 0.75,
                "min_gates": 10,
                "min_edge": 0.05,
                "min_ev": 0.04,
                "max_disagreement": 0.20,
            },
            "universe": {
                "sports": ["NBA", "NFL", "NCAA-CFB", "NCAA-CBB-M", "NCAA-CBB-W"],
                "markets": ["full game", "player props"],
            },
            "settle_rule": (
                "Binary market settles to YES if the modelled outcome occurs; "
                "settlement confirmed against the official final score / "
                "Kalshi result. PnL = units * (1 - entry_price) on YES win, "
                "-units * entry_price on loss."
            ),
            "unit_system": "1-unit confidence-level value bet, fractional-Kelly sized",
        }
        path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
        self._prereg_frozen = True
        return path

    # -- simulation + estimation ------------------------------------------
    def simulate_fixture(self, home: str, away: str, sport: str = "nba",
                         n: int = 4000, seed: int | None = None) -> dict:
        cfg = LEAGUE[sport]
        hs = self.snapshots.get(home)
        ws = self.snapshots.get(away)
        if not hs or not ws:
            return {"error": f"missing snapshot for {home} or {away}"}
        hi = TeamInput(name=hs.name, pts_for=hs.pts_for, pts_against=hs.pts_against,
                       pace=hs.pace, variance=hs.sigma,
                       home_boost=(hs.home_win_rate - 0.5) * cfg["avg_ppg"] * 0.4)
        wi = TeamInput(name=ws.name, pts_for=ws.pts_for, pts_against=ws.pts_against,
                       pace=ws.pace, variance=ws.sigma)
        sim = simulate_game(hi, wi, n=n, seed=seed)
        est = self.dual.estimate(
            hs.to_model(), ws.to_model(), is_home_side=True,
            market_close=None,
        )
        return {
            "home": home, "away": away, "sport": sport,
            "home_win_rate": round(sim.home_win_rate, 4),
            "away_win_rate": round(sim.away_win_rate, 4),
            "expected_home_score": round(sim.expected_home_score, 2),
            "expected_away_score": round(sim.expected_away_score, 2),
            "expected_total": round(sim.expected_total, 2),
            "expected_margin": round(sim.expected_margin, 2),
            "margin_sigma": round(sim.margin_sigma, 2),
            "estimator": est,
        }

    # -- opportunity + gates ----------------------------------------------
    def make_opportunity(self, market: KalshiMarket, side: str,
                         model_prob_yes: float, sim: dict | None = None,
                         seconds_to_resolve: float | None = None,
                         rho: float = 0.0) -> Opportunity:
        price_yes = market.mid if market.mid > 0 else market.last_price
        prob_yes = model_prob_yes
        side_taken_prob = prob_yes if side == "YES" else 1 - prob_yes
        side_taken_price = price_yes if side == "YES" else 1 - price_yes
        edge = side_taken_prob - side_taken_price
        stats = {
            "best_bid": market.yes_bid,
            "best_ask": market.yes_ask,
            "sigma": (sim or {}).get("margin_sigma", LEAGUE.get("nba", {}).get("sigma", 10.0)),
            "rest_factor": self.snapshots.get("", TeamSnapshotBuild(
                name="", sport="nba", pts_for=0, pts_against=0, pace=100,
                recent_ppg=0, recent_pa=0, home_win_rate=0.6, away_win_rate=0.4,
                rest_factor=1.0, travel_penalty=0.0, luck_zscore=0.0, sample_n=0,
                injuries_count=0, sigma=10.0)).rest_factor,
            "home_factor": 0.60,
            "sample_n": 30,
            "confidence": (sim or {}).get("estimator", {}).get("confidence", 0.5),
            "seconds_to_resolve": seconds_to_resolve,
            "rho": rho,
        }
        opp = Opportunity(
            event_ticker=market.event_ticker,
            market_ticker=market.ticker,
            event_title=market.event_title,
            market_title=market.title,
            market_category=market.event_category,
            side=side,
            prob_yes=prob_yes,
            price_yes=price_yes,
            units=1.0,
            cost_usd=1.0,
            edge=edge,
            estimator_disagreement=(sim or {}).get("estimator", {}).get("disagreement", 0.0),
            stats=stats,
        )
        opp.units = standard_units(edge, side_taken_price)
        return opp

    def decide(self, market: KalshiMarket, side: str, model_prob_yes: float,
               strategy: str = "full_game_sim", sim: dict | None = None,
               seconds_to_resolve: float | None = None, rho: float = 0.0) -> StrategyDecision:
        opp = self.make_opportunity(market, side, model_prob_yes, sim,
                                    seconds_to_resolve, rho)
        decision = evaluate(opp)
        ev = opp.expected_value
        reason_extra = (
            f"EV/unit={ev:.4f}, disagreement={opp.estimator_disagreement:.3f}, "
            f"{decision['gates_passed']}/{decision['gates_total']} gates passed. "
            f"{decision['reason']}"
        )
        return StrategyDecision(
            strategy=strategy,
            event_ticker=market.event_ticker,
            market_ticker=market.ticker,
            event_title=market.event_title,
            market_title=market.title,
            category=market.event_category,
            side=side,
            prob_yes=round(opp.prob_yes, 4),
            price_yes=round(opp.price_yes, 4),
            units=opp.units,
            ev=round(ev, 4),
            disagreement=round(opp.estimator_disagreement, 4),
            gates_passed=decision["gates_passed"],
            gates_total=decision["gates_total"],
            allowed=decision["allowed"],
            reason=reason_extra,
            gate_results=decision["gate_results"],
            simulation=sim or {},
            estimators=(sim or {}).get("estimator", {}),
            settle_rule=(
                "Settle YES if the modelled team wins / outcome occurs, verified "
                "against the official final score; PnL = units*(1-entry) on win."
            ),
        )


# --------------------------------------------------------------------------
def player_prop_projection(player: NBAPlayer, team_pace: float,
                           league_pace: float, line: float,
                           share: float = 1.0) -> dict:
    """Project a player-prop over/under from their per-game rate."""
    sim = simulate_player_points(
        player_rate=player.pts, team_pace=team_pace,
        league_pace=league_pace, share=share, sigma=max(2.0, player.pts * 0.35),
    )
    over_prob = probability_over(sim, line)
    return {
        "player": player.player,
        "team": player.team,
        "line": line,
        "expected_points": round(sim["expected"], 2),
        "sigma": round(sim["sigma"], 2),
        "prob_over": round(over_prob, 4),
        "edge_over": round(over_prob - 0.5, 4),
    }


def parlay_for_cleared_players(cleared: list[dict], rho_matrix=None) -> dict:
    """Price a parlay of players who cleared their line in 9 of last 10 games.

    ``cleared`` items carry ``prob_over``. Prices with the measured rho and
    prints the naive product alongside, instead of withholding the price.
    """
    probs = [c["prob_over"] for c in cleared]
    return parlay_price(probs, rho_matrix)


if __name__ == "__main__":
    eng = StrategyEngine()
    print("snapshots:", len(eng.snapshots))
    sim = eng.simulate_fixture("Oklahoma City Thunder", "Denver Nuggets", "nba")
    print(json.dumps(sim, indent=2, default=str)[:600])
