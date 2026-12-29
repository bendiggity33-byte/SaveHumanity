"""SaveHumanity isolated research core (session arena-11840982).

This module is intentionally standard-library only.  It implements research,
simulation, validation gates, paper sizing, and audit utilities; it does not
place orders.  Synthetic fixtures are never represented as verified market data.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import math
import random
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

SESSION_ID = "arena-11840982-savehumanity"
GENESIS_HASH = "0" * 64
MAX_VALIDATION_GATES = 10
DEFAULT_REQUIRED_PASS_RATIO = 0.75
ONE_UNIT = 1.0
DEMO_REST_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_WS_BASE = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(value: Any) -> str:
    if isinstance(value, bytes):
        return hashlib.sha256(value).hexdigest()
    if not isinstance(value, str):
        value = canonical_json(value)
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def unique_filename(logical_name: str, session: str = SESSION_ID) -> str:
    """Return a Windows-safe name with a stable, collision-resistant suffix.

    The suffix is derived from the session and logical name, not from file
    contents, so renaming remains stable when a file is edited.  Only ASCII
    letters, digits, dot, underscore and hyphen are retained.
    """
    raw = logical_name.strip()
    suffix = hashlib.sha256((session + ":" + raw).encode("utf-8")).hexdigest()[:12]
    stem, dot, extension = raw.rpartition(".")
    if not dot or not stem:
        stem, extension = raw, ""
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", stem).strip(" ._-") or "artifact"
    stem = re.sub(r"_+", "_", stem)
    extension = re.sub(r"[^A-Za-z0-9]", "", extension).lower()
    # Avoid Windows reserved device names and trailing dot/space problems.
    if stem.split(".")[0].upper() in {
        "CON", "PRN", "AUX", "NUL", "COM1", "COM2", "COM3", "COM4",
        "COM5", "COM6", "COM7", "COM8", "COM9", "LPT1", "LPT2",
        "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
    }:
        stem = "artifact_" + stem
    stem = stem[:150].rstrip(" .")
    name = stem + "__" + suffix
    if extension:
        name += "." + extension
    if len(name.encode("utf-8")) > 180:
        raise ValueError("unique filename is too long for a safe Windows path")
    return name


def parse_timestamp(value: Any) -> datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        result = value
    elif isinstance(value, (int, float)):
        result = datetime.fromtimestamp(value, timezone.utc)
    else:
        text = str(value).strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            result = datetime.fromisoformat(text)
        except ValueError as exc:
            raise ValueError(f"invalid timestamp: {value!r}") from exc
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)
    return result.astimezone(timezone.utc)


def timestamp_seconds(value: Any) -> float | None:
    parsed = parse_timestamp(value)
    return parsed.timestamp() if parsed else None


def is_completed_game(game: Mapping[str, Any]) -> bool:
    if game.get("home_score") is None or game.get("away_score") is None:
        return False
    status = str(game.get("status", "final")).lower()
    return status in {"final", "settled", "completed", "complete"}


def measured_home_win_rate(games: Sequence[Mapping[str, Any]]) -> float:
    completed = [g for g in games if is_completed_game(g)]
    if not completed:
        raise ValueError("at least one completed game is required")
    home_wins = sum(
        1 for g in completed
        if float(g["home_score"]) > float(g["away_score"])
    )
    return home_wins / len(completed)


def _team_game(game: Mapping[str, Any], team: str) -> tuple[str, int, int] | None:
    if not is_completed_game(game):
        return None
    home = str(game.get("home_team", ""))
    away = str(game.get("away_team", ""))
    if home == team:
        return "home", int(game["home_score"]), int(game["away_score"])
    if away == team:
        return "away", int(game["away_score"]), int(game["home_score"])
    return None


class BetaBinomialEstimator:
    """Empirical team-record estimator with a measured home-rate prior."""

    name = "beta_binomial_team_record"

    def __init__(self, prior_strength: float = 20.0):
        if prior_strength <= 0:
            raise ValueError("prior_strength must be positive")
        self.prior_strength = float(prior_strength)

    def estimate(
        self,
        games: Sequence[Mapping[str, Any]],
        target_team: str,
        target_is_home: bool,
        home_win_rate: float | None = None,
    ) -> dict[str, Any]:
        home_rate = measured_home_win_rate(games) if home_win_rate is None else home_win_rate
        prior_p = home_rate if target_is_home else 1.0 - home_rate
        wins = losses = 0
        for game in games:
            item = _team_game(game, target_team)
            if item is None:
                continue
            _, target_score, opponent_score = item
            if target_score > opponent_score:
                wins += 1
            elif target_score < opponent_score:
                losses += 1
        sample_size = wins + losses
        probability = (
            wins + self.prior_strength * prior_p
        ) / (sample_size + self.prior_strength)
        return {
            "name": self.name,
            "probability": min(1.0, max(0.0, probability)),
            "sample_size": sample_size,
            "log_loss": None,
            "details": {
                "wins": wins,
                "losses": losses,
                "prior_strength": self.prior_strength,
                "prior_probability": prior_p,
                "home_win_rate_prior": home_rate,
            },
        }


class NormalMarginEstimator:
    """Independent normal score-margin estimator.

    Home-court advantage is pinned to the measured home-win rate through the
    inverse-normal transform.  It is not fitted as a free parameter.  Historical
    margins are neutralized with that pinned value before making a prediction.
    """

    name = "normal_neutral_margin"

    def estimate(
        self,
        games: Sequence[Mapping[str, Any]],
        target_team: str,
        target_is_home: bool,
        home_win_rate: float | None = None,
    ) -> dict[str, Any]:
        home_rate = measured_home_win_rate(games) if home_win_rate is None else home_win_rate
        relevant = [g for g in games if _team_game(g, target_team) is not None]
        if not relevant:
            probability = home_rate if target_is_home else 1.0 - home_rate
            return {
                "name": self.name,
                "probability": probability,
                "sample_size": 0,
                "log_loss": None,
                "details": {"reason": "no target-team history; measured-rate prior"},
            }
        raw_margins: list[float] = []
        for game in relevant:
            _, target_score, opponent_score = _team_game(game, target_team)  # type: ignore[misc]
            raw_margins.append(float(target_score - opponent_score))
        raw_sigma = statistics.pstdev(raw_margins) if len(raw_margins) > 1 else 1.0
        raw_sigma = max(raw_sigma, 1.0)
        bounded_rate = min(0.999, max(0.001, home_rate))
        home_edge = statistics.NormalDist().inv_cdf(bounded_rate) * raw_sigma
        adjusted: list[float] = []
        for game in relevant:
            location, target_score, opponent_score = _team_game(game, target_team)  # type: ignore[misc]
            margin = float(target_score - opponent_score)
            # A home team receives +home_edge; an away team receives -home_edge.
            signed_edge = home_edge if location == "home" else -home_edge
            adjusted.append(margin - signed_edge)
        sigma = statistics.pstdev(adjusted) if len(adjusted) > 1 else raw_sigma
        sigma = max(sigma, 1.0)
        neutral_mean = statistics.mean(adjusted)
        target_edge = home_edge if target_is_home else -home_edge
        predicted_margin = neutral_mean + target_edge
        probability = 0.5 * (1.0 + math.erf(predicted_margin / (sigma * math.sqrt(2.0))))
        return {
            "name": self.name,
            "probability": min(1.0, max(0.0, probability)),
            "sample_size": len(relevant),
            "log_loss": None,
            "details": {
                "measured_home_win_rate": home_rate,
                "pinned_home_edge_points": home_edge,
                "neutral_mean_margin": neutral_mean,
                "predicted_target_margin": predicted_margin,
                "sigma": sigma,
            },
        }


def combine_estimators(estimates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Blend underneath; disagreement remains the headline confidence signal."""
    if not estimates:
        raise ValueError("at least one estimator is required")
    probabilities = [float(e["probability"]) for e in estimates]
    losses = [e.get("log_loss") for e in estimates]
    if all(isinstance(x, (int, float)) and x >= 0 for x in losses):
        weights = [1.0 / (float(x) + 0.05) for x in losses]  # type: ignore[arg-type]
        total = sum(weights)
        weights = [x / total for x in weights]
        weighting = "out_of_sample_log_loss"
    else:
        weights = [1.0 / len(estimates)] * len(estimates)
        weighting = "equal_pending_out_of_sample_log_loss"
    blended = sum(p * w for p, w in zip(probabilities, weights))
    disagreement = max(probabilities) - min(probabilities)
    if disagreement <= 0.05:
        strength = "high"
    elif disagreement <= 0.12:
        strength = "medium"
    else:
        strength = "low"
    return {
        "blended_probability": min(1.0, max(0.0, blended)),
        "disagreement": disagreement,
        "headline_confidence_signal": disagreement,
        "signal_strength": strength,
        "weights": weights,
        "weighting_method": weighting,
        "estimator_count": len(estimates),
    }


def estimate_pair(
    games: Sequence[Mapping[str, Any]],
    target_team: str,
    target_is_home: bool = True,
) -> dict[str, Any]:
    home_rate = measured_home_win_rate(games)
    estimates = [
        BetaBinomialEstimator().estimate(games, target_team, target_is_home, home_rate),
        NormalMarginEstimator().estimate(games, target_team, target_is_home, home_rate),
    ]
    combined = combine_estimators(estimates)
    return {
        "measured_home_win_rate": home_rate,
        "estimators": estimates,
        **combined,
    }


def team_luck_z_score(
    games: Sequence[Mapping[str, Any]], team: str, home_win_rate: float | None = None
) -> dict[str, Any]:
    """Return a team luck z-score using measured home/away expectations."""
    home_rate = measured_home_win_rate(games) if home_win_rate is None else home_win_rate
    wins = 0
    expected = 0.0
    variance = 0.0
    sample_size = 0
    for game in games:
        item = _team_game(game, team)
        if item is None:
            continue
        location, target_score, opponent_score = item
        p = home_rate if location == "home" else 1.0 - home_rate
        wins += int(target_score > opponent_score)
        expected += p
        variance += p * (1.0 - p)
        sample_size += 1
    if variance <= 0:
        z_score = 0.0 if sample_size == 0 else None
    else:
        z_score = (wins - expected) / math.sqrt(variance)
    return {
        "team": team,
        "sample_size": sample_size,
        "wins": wins,
        "expected_wins": expected,
        "z_score": z_score,
        "outside_noise_band": z_score is not None and abs(z_score) > 2.0,
        "noise_band": [-2.0, 2.0],
    }


def player_stat_summary(player_stats: Mapping[str, Any]) -> dict[str, Any]:
    """Combine current and career season inputs with fixed, declared weights."""
    current = player_stats.get("current_season")
    career = player_stats.get("career_season")
    if not isinstance(current, Mapping) or not isinstance(career, Mapping):
        raise ValueError("current_season and career_season are required")
    try:
        current_mean = float(current["points_per_game"])
        career_mean = float(career["points_per_game"])
        current_std = float(current.get("points_std", current["points_per_game"] * 0.25))
        career_std = float(career.get("points_std", career["points_per_game"] * 0.25))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("player seasons need points_per_game and numeric points_std") from exc
    if min(current_mean, career_mean, current_std, career_std) < 0:
        raise ValueError("player statistics cannot be negative")
    current_weight, career_weight = 0.70, 0.30
    mean = current_weight * current_mean + career_weight * career_mean
    # Include between-season uncertainty rather than hiding it in a single mean.
    second_moment = (
        current_weight * (current_std ** 2 + current_mean ** 2)
        + career_weight * (career_std ** 2 + career_mean ** 2)
    )
    variance = max(0.0, second_moment - mean ** 2)
    return {
        "weighted_points_per_game": mean,
        "weighted_points_std": math.sqrt(variance),
        "current_weight": current_weight,
        "career_weight": career_weight,
        "current_season": dict(current),
        "career_season": dict(career),
    }


def simulate_player_prop(
    player_stats: Mapping[str, Any],
    line: float,
    side: str = "over",
    iterations: int = 5000,
    seed: int = 11840982,
) -> dict[str, Any]:
    if iterations < 100:
        raise ValueError("simulation needs at least 100 iterations")
    summary = player_stat_summary(player_stats)
    rng = random.Random(seed)
    mean = summary["weighted_points_per_game"]
    std = max(summary["weighted_points_std"], 0.1)
    over = under = push = 0
    values: list[float] = []
    for _ in range(iterations):
        value = max(0.0, rng.gauss(mean, std))
        values.append(value)
        if value > line:
            over += 1
        elif value < line:
            under += 1
        else:
            push += 1
    side = side.lower()
    if side not in {"over", "under"}:
        raise ValueError("player prop side must be over or under")
    return {
        "type": "player_prop",
        "line": float(line),
        "side": side,
        "iterations": iterations,
        "seed": seed,
        "mean": statistics.mean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0.0,
        "over_probability": over / iterations,
        "under_probability": under / iterations,
        "push_probability": push / iterations,
        "selected_probability": (over if side == "over" else under) / iterations,
        "input_summary": summary,
        "synthetic": bool(player_stats.get("synthetic", False)),
        "source_verified": bool(player_stats.get("source_verified", False)),
    }


def _score_values(games: Sequence[Mapping[str, Any]], location: str) -> list[float]:
    key = "home_score" if location == "home" else "away_score"
    return [float(g[key]) for g in games if is_completed_game(g) and g.get(key) is not None]


def simulate_game(
    games: Sequence[Mapping[str, Any]],
    home_team: str,
    away_team: str,
    target_team: str | None = None,
    target_is_home: bool = True,
    iterations: int = 5000,
    seed: int = 11840982,
    player_stats: Mapping[str, Any] | None = None,
    player_team: str | None = None,
    player_line: float | None = None,
    player_side: str = "over",
) -> dict[str, Any]:
    """Monte Carlo full-game simulation from historical score distributions.

    If player stats are supplied, a capped 0.25 * (weighted player PPG minus
    historical team PPG) adjustment is applied to that team's scoring mean.
    This heuristic is explicitly returned in model_assumptions and must pass
    out-of-sample validation before it can support a live candidate.
    """
    if iterations < 100:
        raise ValueError("simulation needs at least 100 iterations")
    completed = [g for g in games if is_completed_game(g)]
    home_values = _score_values(completed, "home")
    away_values = _score_values(completed, "away")
    if not home_values or not away_values:
        raise ValueError("completed home and away scores are required")
    home_mean = statistics.mean(home_values)
    away_mean = statistics.mean(away_values)
    home_std = max(statistics.pstdev(home_values) if len(home_values) > 1 else 5.0, 1.0)
    away_std = max(statistics.pstdev(away_values) if len(away_values) > 1 else 5.0, 1.0)
    assumptions = [
        "independent normal score draws rounded to integer scores",
        "ties are broken by one random point to represent overtime",
        "historical score distributions are a simplifying approximation",
    ]
    if player_stats is not None and player_team in {home_team, away_team}:
        summary = player_stat_summary(player_stats)
        if player_team == home_team:
            baseline = statistics.mean(home_values)
        else:
            baseline = statistics.mean(away_values)
        adjustment = max(-5.0, min(5.0, 0.25 * (summary["weighted_points_per_game"] - baseline)))
        if player_team == home_team:
            home_mean += adjustment
        else:
            away_mean += adjustment
        assumptions.append("capped heuristic player scoring adjustment: 0.25 * player/team PPG delta")
    else:
        adjustment = 0.0
    target_team = target_team or home_team
    if target_team not in {home_team, away_team}:
        raise ValueError("target_team must be one of the two teams")
    target_is_home = target_team == home_team
    rng = random.Random(seed)
    target_wins = 0
    home_wins = 0
    home_total = away_total = 0
    for _ in range(iterations):
        home_score = max(0, int(round(rng.gauss(home_mean, home_std))))
        away_score = max(0, int(round(rng.gauss(away_mean, away_std))))
        if home_score == away_score:
            if rng.random() < 0.5:
                home_score += 1
            else:
                away_score += 1
        home_total += home_score
        away_total += away_score
        home_win = home_score > away_score
        home_wins += int(home_win)
        target_wins += int((home_win if target_is_home else not home_win))
    result = {
        "type": "full_game",
        "home_team": home_team,
        "away_team": away_team,
        "target_team": target_team,
        "target_is_home": target_is_home,
        "iterations": iterations,
        "seed": seed,
        "home_win_probability": home_wins / iterations,
        "target_win_probability": target_wins / iterations,
        "home_score_mean": home_total / iterations,
        "away_score_mean": away_total / iterations,
        "input_home_mean": home_mean,
        "input_away_mean": away_mean,
        "input_home_std": home_std,
        "input_away_std": away_std,
        "player_adjustment": adjustment,
        "model_assumptions": assumptions,
        "synthetic": any(bool(g.get("synthetic", False)) for g in completed),
        "source_verified": all(
            bool(g.get("source_verified", False)) and not bool(g.get("synthetic", False))
            for g in completed
        ),
    }
    if player_stats is not None and player_line is not None:
        player_prop = simulate_player_prop(
            player_stats, player_line, player_side, iterations=iterations, seed=seed + 1
        )
        player_prop["player_id"] = player_stats.get("player_id", "unknown-player")
        result["player_prop"] = player_prop
    return result


def _side_probability(home_probability: float, side: str) -> float:
    side = side.upper()
    if side == "YES":
        return home_probability
    if side == "NO":
        return 1.0 - home_probability
    raise ValueError("market side must be YES or NO")


def one_unit_position_size(
    side_probability: float,
    expected_value: float,
    simulation: Mapping[str, Any] | None,
    max_units: float = ONE_UNIT,
) -> float:
    """Standardized base sizing: zero or one unit, never fractional Kelly sizing.

    Simulation and value checks determine eligibility; the unit itself is fixed
    at one so results are comparable across events.  Risk caps can only reduce
    the position to zero in this research implementation.
    """
    if max_units < ONE_UNIT:
        return 0.0
    if simulation is not None and int(simulation.get("iterations", 0)) < 1000:
        return 0.0
    if side_probability < 0.50 or expected_value <= 0:
        return 0.0
    return ONE_UNIT


def _gate(gate_id: str, passed: bool, reason: str, metrics: Mapping[str, Any], mandatory: bool = False) -> dict[str, Any]:
    return {
        "gate_id": gate_id,
        "passed": bool(passed),
        "mandatory": mandatory,
        "reason": reason,
        "metrics": dict(metrics),
    }


def evaluate_validation_gates(context: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate exactly ten gates and apply the 75% eligibility policy.

    At least 75% of all ten gates must pass. Provenance (G01), positive value
    (G04), risk (G06), out-of-sample performance (G07), and freshness/not-settled
    (G10) are mandatory and cannot be waived by the ratio.
    """
    event = context.get("event", {})
    games = context.get("games", [])
    model = context.get("model", {})
    market = context.get("market", {})
    backtest = context.get("backtest", {})
    risk = context.get("risk", {})
    simulation = context.get("simulation")
    side = str(context.get("side", "YES")).upper()
    now = parse_timestamp(context.get("now")) or parse_timestamp(utc_now())
    assert now is not None
    gates: list[dict[str, Any]] = []

    games_verified = bool(games) and all(
        bool(g.get("source_verified", False)) and not bool(g.get("synthetic", False))
        for g in games
    )
    simulation_provenance = simulation is None or (
        bool(simulation.get("source_verified", False)) and not bool(simulation.get("synthetic", False))
    )
    provenance = (
        bool(event.get("source_verified", False))
        and not bool(event.get("synthetic", False))
        and games_verified and simulation_provenance
    )
    gates.append(_gate(
        "G01_verified_provenance", provenance,
        "Event, historical inputs, and any simulation inputs must have verified, non-synthetic provenance."
        if provenance else "Verified non-synthetic provenance is missing; candidate is not eligible for a live/demo order.",
        {"event_source_verified": event.get("source_verified", False), "games_verified": games_verified, "simulation_verified": simulation_provenance},
        mandatory=True,
    ))

    min_history = int(context.get("min_history_games", 30))
    gates.append(_gate(
        "G02_minimum_history", len(games) >= min_history,
        f"Historical game count meets {min_history}." if len(games) >= min_history else f"Only {len(games)} historical games; {min_history} required.",
        {"sample_size": len(games), "minimum": min_history},
    ))

    disagreement = model.get("disagreement")
    simulation_disagreement = model.get("simulation_disagreement")
    max_disagreement = float(context.get("max_estimator_disagreement", 0.12))
    agreement = (
        disagreement is not None and float(disagreement) <= max_disagreement
        and (simulation_disagreement is None or float(simulation_disagreement) <= max_disagreement)
    )
    gates.append(_gate(
        "G03_estimator_disagreement", agreement,
        "Independent estimators and any simulation agree within the configured band." if agreement else "Estimator or simulation disagreement is missing or exceeds the band; disagreement is the headline confidence signal.",
        {"disagreement": disagreement, "simulation_disagreement": simulation_disagreement, "maximum": max_disagreement},
    ))

    yes_price = market.get("yes_price_cents")
    side_probability = context.get("side_probability", model.get("blended_probability"))
    if side == "NO" and side_probability is not None and "side_probability" not in context:
        side_probability = 1.0 - float(side_probability)
    expected_value = context.get("expected_value")
    if expected_value is None and side_probability is not None and yes_price is not None:
        contract_price = float(yes_price) if side == "YES" else 100.0 - float(yes_price)
        expected_value = float(side_probability) - contract_price / 100.0
    min_ev = float(context.get("min_expected_value", 0.03))
    ev_ok = expected_value is not None and float(expected_value) >= min_ev
    gates.append(_gate(
        "G04_positive_value", ev_ok,
        "Expected value meets the configured threshold." if ev_ok else "Expected value is missing, negative, or below threshold.",
        {"expected_value": expected_value, "minimum": min_ev, "side": side},
        mandatory=True,
    ))

    min_side_probability = float(context.get("min_side_probability", 0.60))
    confidence_ok = side_probability is not None and float(side_probability) >= min_side_probability
    gates.append(_gate(
        "G05_confidence_floor", confidence_ok,
        "Selected side clears the confidence floor." if confidence_ok else "Selected-side probability is below the confidence floor.",
        {"side_probability": side_probability, "minimum": min_side_probability},
    ))

    units = float(context.get("units", ONE_UNIT))
    max_units = float(risk.get("max_units", ONE_UNIT))
    max_notional = float(risk.get("max_notional_usd", 10.0))
    price_valid = yes_price is not None and 0 <= float(yes_price) <= 100
    contract_price = (float(yes_price) if side == "YES" else 100.0 - float(yes_price)) if price_valid else None
    notional = units * contract_price / 100.0 if contract_price is not None else None
    risk_ok = bool(
        price_valid and 0 < units <= max_units
        and notional is not None and notional <= max_notional
    )
    gates.append(_gate(
        "G06_risk_limit", risk_ok,
        "Position size and notional are inside risk limits." if risk_ok else "Position size/notional violates risk limits or is zero.",
        {"units": units, "max_units": max_units, "notional_usd": notional, "max_notional_usd": max_notional},
        mandatory=True,
    ))

    oos_ok = bool(
        backtest.get("out_of_sample", False)
        and backtest.get("source_verified", False)
        and not backtest.get("synthetic", False)
        and int(backtest.get("sample_size", 0)) >= 30
        and backtest.get("log_loss") is not None
        and float(backtest["log_loss"]) <= 0.65
        and backtest.get("roi") is not None
        and float(backtest["roi"]) >= 0
    )
    gates.append(_gate(
        "G07_out_of_sample_performance", oos_ok,
        "Out-of-sample backtest passes sample, log-loss, and ROI checks." if oos_ok else "A passing out-of-sample backtest is required; in-sample results do not qualify.",
        dict(backtest),
        mandatory=True,
    ))

    luck = model.get("luck_z_score")
    luck_z = luck.get("z_score") if isinstance(luck, Mapping) else luck
    luck_ok = luck_z is not None and abs(float(luck_z)) <= 2.0
    gates.append(_gate(
        "G08_luck_noise_band", luck_ok,
        "Team luck is inside the +/-2 z-score noise band." if luck_ok else "Team luck is outside the noise band or unavailable; strategy must not lean on that team.",
        {"z_score": luck_z, "noise_band": [-2.0, 2.0]},
    ))

    volume = market.get("volume")
    open_interest = market.get("open_interest")
    liquidity_ok = (
        volume is not None and open_interest is not None
        and float(volume) >= float(context.get("min_volume", 100))
        and float(open_interest) >= float(context.get("min_open_interest", 50))
    )
    gates.append(_gate(
        "G09_market_liquidity", liquidity_ok,
        "Market liquidity clears configured floors." if liquidity_ok else "Market volume/open interest is missing or below liquidity floors.",
        {"volume": volume, "open_interest": open_interest, "min_volume": context.get("min_volume", 100), "min_open_interest": context.get("min_open_interest", 50)},
    ))

    freshness_ok = False
    age_seconds = None
    data_timestamp = event.get("data_timestamp")
    try:
        data_time = parse_timestamp(data_timestamp)
        if data_time is not None:
            age_seconds = (now - data_time).total_seconds()
            freshness_ok = -60 <= age_seconds <= float(context.get("max_data_age_seconds", 900))
    except ValueError:
        freshness_ok = False
    not_settled = not bool(event.get("settled", False)) and not bool(event.get("final_score_verified", False))
    injury_age = None
    if event.get("injury_report_timestamp") is not None:
        try:
            injury_time = parse_timestamp(event["injury_report_timestamp"])
            injury_age = (now - injury_time).total_seconds() if injury_time else None
            freshness_ok = freshness_ok and injury_age is not None and -60 <= injury_age <= 3600
        except ValueError:
            freshness_ok = False
    freshness_ok = freshness_ok and not_settled
    gates.append(_gate(
        "G10_freshness_and_open_event", freshness_ok,
        "Data is fresh and the event is unresolved." if freshness_ok else "Data is stale, invalid, or the event is already settled.",
        {"age_seconds": age_seconds, "injury_age_seconds": injury_age, "settled": event.get("settled", False), "final_score_verified": event.get("final_score_verified", False)},
        mandatory=True,
    ))

    if len(gates) != MAX_VALIDATION_GATES:
        raise AssertionError("exactly ten validation gates are required")
    required_ratio = float(context.get("required_pass_ratio", DEFAULT_REQUIRED_PASS_RATIO))
    if not 0.75 <= required_ratio <= 1.0:
        raise ValueError("required_pass_ratio must be between 0.75 and 1.0")
    passed = sum(1 for g in gates if g["passed"])
    ratio = passed / len(gates)
    mandatory_ok = all(g["passed"] for g in gates if g["mandatory"])
    eligible = ratio >= required_ratio and mandatory_ok
    return {
        "gates": gates,
        "passed": passed,
        "total": len(gates),
        "passed_ratio": ratio,
        "required_pass_ratio": required_ratio,
        "mandatory_gates_passed": mandatory_ok,
        "eligible": eligible,
        "failed_gate_ids": [g["gate_id"] for g in gates if not g["passed"]],
        "policy": "At least 75% of ten gates; G01, G04, G06, G07 and G10 are mandatory. No order is placed by this function.",
    }


def assess_opportunity(
    event: Mapping[str, Any],
    games: Sequence[Mapping[str, Any]],
    market: Mapping[str, Any],
    *,
    side: str = "YES",
    backtest: Mapping[str, Any] | None = None,
    risk: Mapping[str, Any] | None = None,
    simulation: Mapping[str, Any] | None = None,
    now: Any = None,
    model: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a detailed accept/reject assessment without placing an order."""
    side = side.upper()
    if side not in {"YES", "NO"}:
        raise ValueError("side must be YES or NO")
    target_team = str(event.get("target_team") or event.get("home_team"))
    target_is_home = bool(event.get("target_is_home", target_team == event.get("home_team")))
    if model is None:
        model = estimate_pair(games, target_team, target_is_home)
    luck = team_luck_z_score(games, target_team, model.get("measured_home_win_rate"))
    target_probability = float(model["blended_probability"])
    yes_team = str(event.get("yes_team", target_team))
    if yes_team == target_team:
        yes_probability = target_probability
    elif yes_team in {event.get("home_team"), event.get("away_team")}:
        # The estimators estimate the target team; convert to the market's YES team.
        yes_probability = 1.0 - target_probability
    else:
        raise ValueError("yes_team must be one of the event teams")
    side_probability = yes_probability if side == "YES" else 1.0 - yes_probability
    simulation_disagreement = None
    if simulation is not None:
        simulation_target_probability = simulation.get("target_win_probability")
        if simulation_target_probability is not None:
            simulation_disagreement = abs(target_probability - float(simulation_target_probability))
    model = {
        **model,
        "luck_z_score": luck,
        "target_probability": target_probability,
        "yes_team": yes_team,
        "yes_probability": yes_probability,
        "simulation_disagreement": simulation_disagreement,
    }
    yes_price = market.get("yes_price_cents")
    if yes_price is None:
        raise ValueError("market yes_price_cents is required")
    yes_price = int(yes_price)
    if not 0 <= yes_price <= 100:
        raise ValueError("yes_price_cents must be between 0 and 100")
    contract_price = yes_price if side == "YES" else 100 - yes_price
    expected_value = side_probability - contract_price / 100.0
    roi = (side_probability * 100.0 - contract_price) / contract_price if contract_price else None
    units = one_unit_position_size(side_probability, expected_value, simulation, float((risk or {}).get("max_units", ONE_UNIT)))
    context = {
        "event": event,
        "games": games,
        "model": model,
        "market": market,
        "backtest": backtest or {},
        "risk": risk or {},
        "simulation": simulation,
        "side": side,
        "side_probability": side_probability,
        "expected_value": expected_value,
        "units": units,
        "now": now or utc_now(),
    }
    validation = evaluate_validation_gates(context)
    if not validation["eligible"]:
        units = 0.0
    reasoning = [
        f"{side} model probability={side_probability:.4f}; market price=${contract_price / 100.0:.2f}.",
        f"Expected value={expected_value:.4f} in probability units; expected ROI={roi if roi is None else round(roi * 100, 2)}%.",
        f"Target team={target_team}; YES team={yes_team}; two-estimator disagreement={float(model['disagreement']):.4f}; simulation disagreement={simulation_disagreement if simulation_disagreement is None else round(simulation_disagreement, 4)}. Disagreement is the primary confidence signal.",
        f"Validation passed {validation['passed']}/{validation['total']} gates ({validation['passed_ratio']:.1%}); mandatory gates passed={validation['mandatory_gates_passed']}.",
        "Sizing is a standardized one-unit paper/demo candidate only when all gates pass; no order is placed by this function.",
    ]
    concerns = [f"{g['gate_id']}: {g['reason']}" for g in validation["gates"] if not g["passed"]]
    return {
        "event_id": event.get("event_id"),
        "event_type": event.get("event_type", "unspecified"),
        "sport": event.get("sport", "unspecified"),
        "target_team": target_team,
        "yes_team": yes_team,
        "side": side,
        "price_cents": contract_price,
        "price_usd": contract_price / 100.0,
        "target_probability": target_probability,
        "yes_probability": yes_probability,
        "side_probability": side_probability,
        "simulation_disagreement": simulation_disagreement,
        "expected_value": expected_value,
        "expected_roi": roi,
        "units": units if validation["eligible"] else 0.0,
        "confidence_level": side_probability,
        "signal_strength": model.get("signal_strength", "low"),
        "estimator_disagreement": model.get("disagreement"),
        "validation": validation,
        "decision": "DEMO_CANDIDATE" if validation["eligible"] else "REJECT",
        "reasoning": reasoning,
        "concerns": concerns,
        "entry_reason": (
            "; ".join(reasoning) if validation["eligible"]
            else "Not entered. " + "; ".join(reasoning) + " Concerns: " + "; ".join(concerns)
        ),
        "exit_reason": "No exit because no order was placed.",
        "entry_timestamp": None,
        "exit_timestamp": None,
        "outcome": None,
        "profit_units": 0.0,
        "demo_only": True,
        "synthetic": bool(event.get("synthetic", False)),
        "source_verified": bool(event.get("source_verified", False)),
        "model": model,
        "simulation": simulation,
    }


def rank_trades(trades: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    ranked = [dict(t) for t in trades]
    def rank_value(trade: Mapping[str, Any], key: str) -> float:
        value = trade.get(key)
        return float(value) if value is not None else -999.0
    ranked.sort(key=lambda t: (rank_value(t, "expected_roi"), rank_value(t, "expected_value")), reverse=True)
    for index, trade in enumerate(ranked, 1):
        trade["rank"] = index
    return ranked


def summarize_event_types(trades: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for trade in trades:
        groups.setdefault(str(trade.get("event_type", "unspecified")), []).append(trade)
    rows = []
    for event_type, items in groups.items():
        settled = [t for t in items if t.get("outcome") in {"win", "loss", "push"}]
        wins = sum(t.get("outcome") == "win" for t in settled)
        losses = sum(t.get("outcome") == "loss" for t in settled)
        profit = sum(float(t.get("profit_units") or 0) for t in settled)
        staked = sum(float(t.get("stake_units") or t.get("units") or 0) for t in settled)
        rows.append({
            "event_type": event_type,
            "assessments": len(items),
            "eligible": sum(t.get("decision") == "DEMO_CANDIDATE" for t in items),
            "settled": len(settled),
            "wins": wins,
            "losses": losses,
            "profit_units": profit,
            "roi_percent": (profit / staked * 100) if staked else None,
            "average_gate_pass_ratio": (
                statistics.mean(float(t["validation"]["passed_ratio"]) for t in items if t.get("validation"))
                if any(t.get("validation") for t in items) else None
            ),
        })
    return sorted(rows, key=lambda r: (r["roi_percent"] is not None, r["roi_percent"] or -999), reverse=True)


def analyze_time_price(observations: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Measure price as a function of time and flag >= $0.10 moves."""
    rows = []
    for observation in observations:
        seconds = timestamp_seconds(observation.get("timestamp"))
        if seconds is None or observation.get("price_cents") is None:
            continue
        rows.append({**observation, "seconds": seconds, "price_cents": float(observation["price_cents"])})
    rows.sort(key=lambda r: r["seconds"])
    origin = rows[0]["seconds"] if rows else 0.0
    detail = [
        {
            "event_id": row.get("event_id"),
            "timestamp": row.get("timestamp"),
            "elapsed_seconds": row["seconds"] - origin,
            "price_cents": row["price_cents"],
            "price_usd": row["price_cents"] / 100.0,
            "news_url": row.get("news_url"),
        }
        for row in rows
    ]
    if len(rows) < 2:
        return {"observations": len(rows), "correlation": None, "slope_cents_per_hour": None, "jumps": [], "observations_detail": detail}
    x = [r["seconds"] - origin for r in rows]
    y = [r["price_cents"] for r in rows]
    mean_x, mean_y = statistics.mean(x), statistics.mean(y)
    covariance = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    variance_x = sum((a - mean_x) ** 2 for a in x)
    variance_y = sum((b - mean_y) ** 2 for b in y)
    correlation = covariance / math.sqrt(variance_x * variance_y) if variance_x and variance_y else None
    slope_per_second = covariance / variance_x if variance_x else None
    jumps = []
    for previous, current in zip(rows, rows[1:]):
        change = current["price_cents"] - previous["price_cents"]
        if abs(change) >= 10:
            jumps.append({
                "event_id": current.get("event_id"),
                "from_timestamp": previous.get("timestamp"),
                "to_timestamp": current.get("timestamp"),
                "from_price_cents": previous["price_cents"],
                "to_price_cents": current["price_cents"],
                "change_cents": change,
                "news_url": current.get("news_url"),
                "cause_status": "news link supplied; cause not independently verified" if current.get("news_url") else "no news link supplied; cause unverified",
            })
    return {
        "observations": len(rows),
        "correlation": correlation,
        "slope_cents_per_hour": slope_per_second * 3600 if slope_per_second is not None else None,
        "jumps": jumps,
        "observations_detail": detail,
        "jump_threshold_cents": 10,
        "warning": "Correlation does not establish causation; news links require independent verification.",
    }


def parlay_price(probabilities: Sequence[float], rho: float) -> dict[str, Any]:
    """Print naive and rho-adjusted parlay estimates side by side.

    The rho adjustment is a transparent two-event covariance approximation,
    extended by average pairwise covariance for larger parlays.  It is not a
    substitute for a measured joint distribution and must be backtested.
    """
    if len(probabilities) < 2:
        raise ValueError("a parlay needs at least two probabilities")
    if any(not 0 <= p <= 1 for p in probabilities) or not -1 <= rho <= 1:
        raise ValueError("probabilities must be in [0,1] and rho in [-1,1]")
    naive = math.prod(probabilities)
    covariances = []
    for i in range(len(probabilities)):
        for j in range(i + 1, len(probabilities)):
            p, q = probabilities[i], probabilities[j]
            covariances.append(math.sqrt(p * (1 - p) * q * (1 - q)))
    average_covariance = statistics.mean(covariances)
    adjustment = rho * (len(probabilities) - 1) * average_covariance
    correlated = min(min(probabilities), max(0.0, naive + adjustment))
    return {
        "probabilities": list(probabilities),
        "rho": rho,
        "naive_product": naive,
        "correlated_estimate": correlated,
        "adjustment": correlated - naive,
        "method": "average pairwise covariance approximation; requires measured out-of-sample rho",
    }


def market_anchored_prior(
    model_probability: float,
    closing_price_cents: float,
    model_log_loss: float,
    closing_log_loss: float,
) -> dict[str, Any]:
    """Blend model and closing line using measured out-of-sample log loss."""
    if min(model_log_loss, closing_log_loss) < 0:
        raise ValueError("log losses cannot be negative")
    if not 0 <= model_probability <= 1 or not 0 <= closing_price_cents <= 100:
        raise ValueError("probabilities and closing prices must be in range")
    model_weight = 1.0 / (model_log_loss + 0.05)
    closing_weight = 1.0 / (closing_log_loss + 0.05)
    total = model_weight + closing_weight
    model_weight /= total
    closing_weight /= total
    closing_probability = closing_price_cents / 100.0
    blended = model_weight * model_probability + closing_weight * closing_probability
    return {
        "model_probability": model_probability,
        "closing_probability": closing_probability,
        "model_weight": model_weight,
        "closing_weight": closing_weight,
        "blended_probability": blended,
        "model_log_loss": model_log_loss,
        "closing_log_loss": closing_log_loss,
        "weighting": "inverse out-of-sample log loss with 0.05 stabilizer",
    }


def diff_injury_reports(previous_text: str, current_text: str) -> dict[str, Any]:
    diff = list(difflib.unified_diff(
        previous_text.splitlines(), current_text.splitlines(),
        fromfile="previous_injury_report", tofile="current_injury_report", lineterm="",
    ))
    changes = [line for line in diff if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))]
    return {"changed_lines": changes, "unified_diff": diff, "change_count": len(changes)}


class HashChainLedger:
    """Append-only JSONL ledger with a SHA-256 hash chain.

    Hash chaining detects accidental or deliberate edits when the expected
    previous hash is independently retained; it is not a substitute for a
    trusted external timestamp or signature.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def entries(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def append(self, event_type: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        existing = self.entries()
        previous_hash = existing[-1]["hash"] if existing else GENESIS_HASH
        entry = {
            "sequence": len(existing) + 1,
            "timestamp": utc_now(),
            "event_type": event_type,
            "payload": dict(payload),
            "previous_hash": previous_hash,
        }
        entry["hash"] = sha256_hex(entry)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(canonical_json(entry) + "\n")
            handle.flush()
        return entry

    def verify(self) -> dict[str, Any]:
        previous = GENESIS_HASH
        errors: list[str] = []
        for index, entry in enumerate(self.entries(), 1):
            if entry.get("sequence") != index:
                errors.append(f"sequence mismatch at entry {index}")
            if entry.get("previous_hash") != previous:
                errors.append(f"previous hash mismatch at entry {index}")
            expected = dict(entry)
            claimed = expected.pop("hash", None)
            if sha256_hex(expected) != claimed:
                errors.append(f"content hash mismatch at entry {index}")
            previous = claimed
        return {"valid": not errors, "entries": len(self.entries()), "errors": errors, "head_hash": previous}

    def publish_pick(self, pick: Mapping[str, Any]) -> dict[str, Any]:
        pick_hash = sha256_hex(pick)
        entry = self.append("pick_hash_published", {"pick_hash": pick_hash, "pick": dict(pick)})
        return {"pick_hash": pick_hash, "publication_entry": entry}

    def settle_pick(self, pick_hash: str, result: Mapping[str, Any]) -> dict[str, Any]:
        published = [e for e in self.entries() if e.get("event_type") == "pick_hash_published" and e.get("payload", {}).get("pick_hash") == pick_hash]
        if not published:
            raise ValueError("pick hash was not published before settlement")
        final = result.get("official_final", {})
        if not final.get("source_verified") or final.get("home_score") is None or final.get("away_score") is None:
            raise ValueError("settlement requires verified official final scores")
        entry = self.append("pick_settled", {"pick_hash": pick_hash, "result": dict(result)})
        return {"settlement_entry": entry, "verification": self.verify()}


class PreregistrationStore:
    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def freeze(self, strategy: Mapping[str, Any]) -> dict[str, Any]:
        strategy_id = str(strategy.get("strategy_id", "unnamed_strategy"))
        filename = unique_filename("prereg_" + strategy_id + ".json")
        path = self.directory / filename
        payload = {
            "strategy_id": strategy_id,
            "frozen_at": utc_now(),
            "signal": strategy.get("signal"),
            "thresholds": strategy.get("thresholds", {}),
            "universe": strategy.get("universe", []),
            "settlement_rule": strategy.get("settlement_rule"),
            "demo_only": True,
        }
        if not payload["signal"] or not payload["settlement_rule"]:
            raise ValueError("signal and exact settlement_rule are required before freezing")
        envelope = {"preregistration": payload, "sha256": sha256_hex(payload)}
        try:
            with path.open("x", encoding="utf-8") as handle:
                handle.write(json.dumps(envelope, indent=2, sort_keys=True) + "\n")
            already_frozen = False
        except FileExistsError:
            already_frozen = True
            return {**json.loads(path.read_text(encoding="utf-8")), "path": str(path), "already_frozen": True}
        return {**envelope, "path": str(path), "already_frozen": already_frozen}

    def verify(self, envelope: Mapping[str, Any]) -> bool:
        return envelope.get("sha256") == sha256_hex(envelope.get("preregistration"))


class OfficialResultStore:
    """One verified final-score row per game, including quarter scores."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def rows(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def record_result(self, result: Mapping[str, Any]) -> dict[str, Any]:
        required = ["event_id", "date", "home_team", "away_team", "home_score", "away_score", "quarter_scores", "source_url"]
        missing = [key for key in required if result.get(key) is None]
        if missing or not result.get("source_verified"):
            raise ValueError(f"verified official final result required; missing={missing}")
        if str(result.get("status", "final")).lower() not in {"final", "settled", "completed"}:
            raise ValueError("only final games may be stored as official results")
        rows = [row for row in self.rows() if row.get("event_id") != result.get("event_id")]
        row = dict(result)
        row["verified_at"] = utc_now()
        rows.append(row)
        rows.sort(key=lambda r: (str(r.get("date")), str(r.get("event_id"))))
        self.path.write_text("".join(canonical_json(r) + "\n" for r in rows), encoding="utf-8")
        return row


def save_injury_pdf(directory: str | Path, logical_name: str, content: bytes, retrieved_at: str, source_url: str) -> dict[str, Any]:
    """Store an injury PDF with retrieval metadata and a content hash."""
    if not content.startswith(b"%PDF"):
        raise ValueError("injury report content must be a PDF")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    # Preserve the PDF extension and include content/retrieval identity so
    # consecutive reports cannot overwrite one another.
    logical_path = Path(logical_name)
    identity = sha256_hex({
        "content_sha256": sha256_hex(content),
        "retrieved_at": retrieved_at,
        "source_url": source_url,
    })[:12]
    suffix = logical_path.suffix.lower() or ".pdf"
    named = f"{logical_path.stem}.{identity}{suffix}"
    path = directory / unique_filename(named)
    with path.open("xb") as handle:
        handle.write(content)
    return {
        "path": str(path), "sha256": sha256_hex(content), "bytes": len(content),
        "retrieved_at": retrieved_at, "source_url": source_url,
    }


def _md(value: Any) -> str:
    if value is None:
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")


def _pct(value: Any) -> str:
    return "—" if value is None else f"{100 * float(value):.2f}%"


def generate_trade_report(
    trades: Sequence[Mapping[str, Any]],
    simulations: Sequence[Mapping[str, Any]] = (),
    time_price: Mapping[str, Any] | None = None,
    generated_at: str | None = None,
    data_as_of: str | None = None,
) -> str:
    """Generate the main trade-analysis report with rankings and open questions."""
    generated_at = generated_at or utc_now()
    ranked = rank_trades(trades)
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH",
        "",
        f"Generated: {generated_at}",
        f"Data as of: {data_as_of or generated_at}",
        "Scope: isolated research session `arena-11840982-savehumanity`.",
        "**Research/paper only. No real-money trades. No order is placed by report generation.**",
        "",
        "## Portfolio and decision summary",
        "",
        f"- Assessments recorded: **{len(trades)}**",
        f"- Eligible demo candidates: **{sum(t.get('decision') == 'DEMO_CANDIDATE' for t in trades)}**",
        f"- Verified demo orders placed by this module: **0** (the core is read-only/research-only)",
        f"- Ledger verification is required separately before using any ledger entry as evidence.",
        "",
        "## Ranked trades and assessments",
        "",
        "Ranking uses expected ROI first, then expected value. Rejected assessments remain visible so rejected opportunities can be studied.",
        "",
        "| Rank | Event | Type | Side | Price USD | Model side prob. | EV | Exp. ROI | Gates | Decision | Outcome | Entry reasoning | Exit reasoning |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|",
    ]
    if not ranked:
        lines.append("| — | No trades or assessments recorded | — | — | — | — | — | — | — | — | — | — | — |")
    for trade in ranked:
        validation = trade.get("validation", {})
        lines.append(
            "| {rank} | {event} | {type} | {side} | {price} | {prob} | {ev} | {roi} | {gates} | {decision} | {outcome} | {entry} | {exit} |".format(
                rank=trade.get("rank", "—"), event=_md(trade.get("event_id")), type=_md(trade.get("event_type")),
                side=_md(trade.get("side")), price=_md(trade.get("price_usd")), prob=_pct(trade.get("side_probability")),
                ev="—" if trade.get("expected_value") is None else f"{float(trade['expected_value']):.4f}",
                roi="—" if trade.get("expected_roi") is None else f"{100 * float(trade['expected_roi']):.2f}%",
                gates=f"{validation.get('passed', '—')}/{validation.get('total', '—')}",
                decision=_md(trade.get("decision")), outcome=_md(trade.get("outcome") or "not settled"),
                entry=_md(trade.get("entry_reason") or "; ".join(trade.get("reasoning", []))),
                exit=_md(trade.get("exit_reason") or "not applicable"),
            )
        )
    lines += [
        "",
        "### Validation gate audit",
        "",
        "Every gate is shown, including passes, so the 75% calculation can be reproduced.",
        "",
        "| Event | Gate | Passed | Mandatory | Reason | Metrics |",
        "|---|---|---|---|---|---|",
    ]
    gate_rows = 0
    for trade in ranked:
        for gate in trade.get("validation", {}).get("gates", []):
            gate_rows += 1
            lines.append(
                f"| {_md(trade.get('event_id'))} | {_md(gate.get('gate_id'))} | {gate.get('passed')} | {gate.get('mandatory')} | {_md(gate.get('reason'))} | {_md(gate.get('metrics'))} |"
            )
    if not gate_rows:
        lines.append("| No assessments | — | — | — | — | — |")
    lines += [
        "",
        "### Concerns and rejected opportunities",
        "",
    ]
    concerns = [(t.get("event_id"), c) for t in trades for c in t.get("concerns", [])]
    if concerns:
        for event_id, concern in concerns:
            lines.append(f"- **{event_id}:** {concern}")
    else:
        lines.append("- No gate concerns recorded.")
    lines += [
        "",
        "## Event-type ranking",
        "",
        "| Event type | Assessments | Eligible | Settled | Wins | Losses | Profit units | ROI | Avg. gate pass |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    event_rows = summarize_event_types(trades)
    if not event_rows:
        lines.append("| No event types recorded | 0 | 0 | 0 | 0 | 0 | 0 | — | — |")
    for row in event_rows:
        lines.append(
            f"| {_md(row['event_type'])} | {row['assessments']} | {row['eligible']} | {row['settled']} | {row['wins']} | {row['losses']} | {row['profit_units']:.4f} | {_pct((row['roi_percent'] or 0) / 100 if row['roi_percent'] is not None else None)} | {_pct(row['average_gate_pass_ratio'])} |"
        )
    lines += [
        "",
        "## Simulation results",
        "",
        "Synthetic simulations are labeled and are not evidence of a live edge.",
        "",
        "| Event | Type | Iterations | Target probability | Mean score / prop mean | Source verified | Synthetic |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    if not simulations:
        lines.append("| No simulations recorded | — | 0 | — | — | — | — |")
    for sim in simulations:
        probability = sim.get("target_win_probability", sim.get("selected_probability"))
        mean_value = sim.get("home_score_mean", sim.get("mean"))
        lines.append(f"| {_md(sim.get('event_id', sim.get('type')))} | {_md(sim.get('type'))} | {sim.get('iterations', '—')} | {_pct(probability)} | {_md(mean_value)} | {sim.get('source_verified', False)} | {sim.get('synthetic', False)} |")
    player_props = [sim["player_prop"] for sim in simulations if sim.get("player_prop")]
    if player_props:
        lines += [
            "",
            "### Player-prop simulations",
            "",
            "| Player / event | Line | Side | Selected probability | Mean | Source verified | Synthetic |",
            "|---|---:|---|---:|---:|---|---|",
        ]
        for prop in player_props:
            lines.append(
                f"| {_md(str(prop.get('event_id', 'event')) + ' / ' + str(prop.get('player_id', 'player prop')))} | {prop.get('line')} | {_md(prop.get('side'))} | {_pct(prop.get('selected_probability'))} | {_md(prop.get('mean'))} | {prop.get('source_verified', False)} | {prop.get('synthetic', False)} |"
            )
    if time_price:
        lines += [
            "",
            "## Time / price analysis",
            "",
            f"- Observations: **{time_price.get('observations', 0)}**",
            f"- Pearson correlation(time seconds, price cents): **{time_price.get('correlation')}**",
            f"- Slope: **{time_price.get('slope_cents_per_hour')} cents/hour**",
            f"- Absolute jumps >= $0.10: **{len(time_price.get('jumps', []))}**",
            "- A price jump is not attributed to news without an independently verified source.",
        ]
        for jump in time_price.get("jumps", []):
            lines.append(f"  - {jump.get('event_id')}: {jump.get('change_cents'):+.2f} cents; {jump.get('cause_status')}; news={jump.get('news_url') or 'none'}")
        lines += [
            "",
            "### Price observations in USD and elapsed seconds",
            "",
            "| Event | Timestamp | Elapsed seconds | Price USD | News URL |",
            "|---|---|---:|---:|---|",
        ]
        for row in time_price.get("observations_detail", []):
            lines.append(f"| {_md(row.get('event_id'))} | {_md(row.get('timestamp'))} | {row.get('elapsed_seconds')} | {float(row.get('price_usd', 0)):.2f} | {_md(row.get('news_url') or 'none')} |")
    lines += [
        "",
        "## Questions to answer to significantly increase performance",
        "",
        "1. Do the two estimators remain calibrated out of sample across each sport and event type?",
        "2. Which weather forecast revisions precede contract moves of at least $0.10, and which moves have no verified news cause?",
        "3. How do injury-report revision time and retrieval time affect minutes, game flow, and within-game win-probability swings?",
        "4. Does the one-unit policy outperform confidence-scaled sizing after costs and out-of-sample validation?",
        "5. What measured rho is required for each parlay, and how large is the error versus the naive product?",
        "6. Does the market-anchored prior improve log loss without leaking closing-line information?",
        "7. Which sports, player props, and event types have enough verified history for a 75% gate decision?",
        "8. How do rest, back-to-backs, three-in-four schedules, and travel distance change out-of-sample performance?",
        "9. Which low-performing ideas should be removed, and which replacement ideas have passed pre-registration?",
        "10. Can every published pick hash be verified after official final-score settlement?",
        "",
        "## Limitations and flagged for review",
        "",
        "- This isolated module does not modify the shared dashboard or master-link document owned by the integration agent.",
        "- Kalshi and official sports feeds are not reachable from this sandbox unless a separate verified connection succeeds.",
        "- No KALSHI credentials are present in the local environment; no live/demo authentication or order has been verified.",
        "- Synthetic fixtures demonstrate code paths only and must never be used as evidence of profitability.",
        "- The normal-margin and player-adjustment models are simplifying assumptions, not official statistics.",
        "- Hash chains detect tampering only when the head/hash is independently preserved; they are not external notarization.",
        "",
        "## Suggested changes for review",
        "",
        "- Keep projection and bet surfaces separate; publish estimator disagreement as the headline and the blend underneath.",
        "- Add verified official result feeds before enabling settlement or any order path.",
        "- Replace heuristic player adjustments with out-of-sample tested injury/minutes models.",
        "- Record every rejected idea and promote replacements only after pre-registration and out-of-sample tests.",
        "",
    ]
    return "\n".join(lines)
