"""Deterministic synthetic fixtures for mechanism tests.

Every row is labelled ``synthetic_fixture`` and uses a ``seed-fixture://``
URL.  These are not official sports statistics, market quotes, or weather
observations.  They exist only to prove that the research pipeline works.
"""
from __future__ import annotations

import hashlib
import math
import random
from datetime import datetime, timedelta, timezone
from typing import Any

from .models import Observation, PAPER_EVIDENCE

LEAGUES = ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball")


def _iso(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def sample_observations(count: int = 60) -> list[Observation]:
    rng = random.Random(4262360)
    rows: list[Observation] = []
    base = datetime(2026, 11, 1, 18, 0, tzinfo=timezone.utc)
    for i in range(count):
        league = LEAGUES[i % len(LEAGUES)]
        home_strength = 5.0 + (i % 7) * 1.3 + rng.gauss(0, 2.0)
        away_strength = 4.0 + ((i * 3) % 7) * 1.1 + rng.gauss(0, 2.0)
        games = 24 + (i % 12)
        home_wins = min(games, max(5, round(games * (0.48 + home_strength / 100))))
        away_wins = min(games, max(5, round(games * (0.48 + away_strength / 100))))
        home_stats = {
            "games_played": games, "wins": home_wins,
            "points_for_per_game": 104.0 + home_strength * 2.0,
            "points_against_per_game": 104.0 - home_strength * 0.7,
        }
        away_stats = {
            "games_played": games, "wins": away_wins,
            "points_for_per_game": 104.0 + away_strength * 2.0,
            "points_against_per_game": 104.0 - away_strength * 0.7,
        }
        tip = base + timedelta(days=i * 2, hours=(i % 3))
        expected_home = 104.0 + (home_strength - away_strength) * 1.5 + 2.5
        expected_away = 104.0 - (home_strength - away_strength) * 1.5
        home_score = max(0, round(expected_home + rng.gauss(0, 10)))
        away_score = max(0, round(expected_away + rng.gauss(0, 10)))
        if home_score == away_score:
            home_score += 1
        market = min(0.92, max(0.08, 0.5 + (home_strength - away_strength) * 0.018 + rng.gauss(0, 0.035)))
        away_market = round(1.0 - market, 4)
        game_id = f"SYN-{i + 1:03d}"
        rows.append(Observation(
            game_id=game_id, date=tip.date().isoformat(), league=league,
            home=f"{league} Home {i // len(LEAGUES) + 1}",
            away=f"{league} Away {i // len(LEAGUES) + 1}",
            market_ticker=f"PAPER-{game_id}", market_home_price=round(market, 4),
            market_away_price=away_market,
            home_stats=home_stats, away_stats=away_stats,
            home_score=home_score, away_score=away_score, verified_final=True,
            evidence_class=PAPER_EVIDENCE,
            source_url=f"seed-fixture://synthetic/{game_id}",
            retrieved_at=_iso(tip - timedelta(hours=2)),
            evaluated_at=_iso(tip - timedelta(hours=1)), tip_time=_iso(tip),
            final_at=_iso(tip + timedelta(hours=2)),
            injury_status_known=True, injury_adjustment=0.0 if i % 9 else 0.7,
            relied_player_out_unpriced=False, spread_usd=0.04, open_interest=120,
            rest_home_days=2 + (i % 3), rest_away_days=1 + (i % 4),
            travel_home_miles=400 + (i % 5) * 250,
            travel_away_miles=800 + (i % 4) * 400,
            metadata={
                "event_type": "full_game_moneyline",
                "payload_sha256": hashlib.sha256(game_id.encode()).hexdigest(),
                "fixture_note": "SYNTHETIC — not official data; paper mechanism test only",
            },
        ))
    return rows


def sample_price_ticks() -> list[dict[str, Any]]:
    """Synthetic price/time observations, including two >= $0.10 moves."""
    base = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc).timestamp()
    prices = [0.40, 0.42, 0.41, 0.43, 0.54, 0.55, 0.45, 0.46]
    return [
        {"ticker": "PAPER-WEATHER", "ts": base + i * 300,
         "price_usd": price, "seconds_to_close": 86400 - i * 300,
         "source": "seed-fixture://synthetic-price-series"}
        for i, price in enumerate(prices)
    ]


def sample_weather_revisions() -> list[dict[str, Any]]:
    base = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc).timestamp()
    return [
        {"ticker": "PAPER-WEATHER", "ts": base + 300, "forecast_value": 60.0,
         "source": "seed-fixture://synthetic-weather"},
        {"ticker": "PAPER-WEATHER", "ts": base + 900, "forecast_value": 64.0,
         "source": "seed-fixture://synthetic-weather"},
        {"ticker": "PAPER-WEATHER", "ts": base + 1500, "forecast_value": 61.0,
         "source": "seed-fixture://synthetic-weather"},
    ]


def sample_weather_actuals() -> list[dict[str, Any]]:
    # After the final synthetic revision (base + 1500 seconds), so the
    # actual/forecast comparison uses a genuinely prior forecast.
    return [{"ticker": "PAPER-WEATHER", "ts": 1797769800.0, "actual_value": 67.0,
             "source": "seed-fixture://synthetic-weather-actual"}]
