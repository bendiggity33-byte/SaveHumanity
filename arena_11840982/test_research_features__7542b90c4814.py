#!/usr/bin/env python3
"""Tests for schedule, parlay, weather, backtest, and audit features."""
from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from research_features__7778d077b1d1 import (
    DuplicateOrderGuard,
    PriceObservationStore,
    analyze_weather_revisions,
    arena_distance_miles,
    load_arena_coordinates,
    price_daily_parlay,
    schedule_rest_features,
    screen_nine_of_ten,
    walk_forward_backtest,
)


class FeatureTests(unittest.TestCase):
    def test_walk_forward_backtest_is_disjoint_and_provenance_aware(self):
        records = []
        for index in range(60):
            records.append({
                "timestamp": f"2026-12-{index // 24 + 1:02d}T{index % 24:02d}:00:00Z",
                "probability": 0.60,
                "outcome": index % 2 == 0,
                "price_cents": 50,
                "source_verified": True,
                "synthetic": False,
            })
        result = walk_forward_backtest(records, initial_train=30, step=10)
        self.assertTrue(result["out_of_sample"])
        self.assertTrue(result["source_verified"])
        self.assertFalse(result["synthetic"])
        self.assertEqual(result["sample_size"], 30)
        self.assertEqual(len(result["folds"]), 3)
        for fold in result["folds"]:
            self.assertLess(fold["train_end_timestamp"], fold["test_start_timestamp"])
        records[0]["source_verified"] = False
        self.assertFalse(walk_forward_backtest(records, initial_train=30, step=10)["source_verified"])

    def test_nine_of_ten_screen_and_parlay_are_research_only(self):
        def player(player_id, clears, probability):
            return {
                "player_id": player_id, "current_probability": probability,
                "source_verified": True, "synthetic": False,
                "last_10": [
                    {"cleared": index < clears, "source_verified": True, "synthetic": False}
                    for index in range(10)
                ],
            }
        players = [player("A", 9, 0.8), player("B", 10, 0.7), player("C", 8, 0.9)]
        screened = screen_nine_of_ten(players)
        self.assertEqual([row["player_id"] for row in screened], ["B", "A"])
        result = price_daily_parlay(players, rho=0.2)
        self.assertEqual(result["priced_candidates"], 2)
        self.assertAlmostEqual(result["parlay"]["naive_product"], 0.56)
        self.assertFalse(result["order_eligible"])
        self.assertTrue(result["research_only"])

    def test_schedule_rest_and_three_in_four(self):
        schedule = [
            {"date": "2026-12-20T00:00:00Z", "home_team": "A", "away_team": "B", "source_verified": True},
            {"date": "2026-12-21T00:00:00Z", "home_team": "C", "away_team": "A", "source_verified": True},
            {"date": "2026-12-23T00:00:00Z", "home_team": "A", "away_team": "D", "source_verified": True},
            {"date": "2026-12-24T00:00:00Z", "home_team": "E", "away_team": "A", "source_verified": True},
        ]
        result = schedule_rest_features(schedule, "A", "2026-12-24")
        self.assertEqual(result["rest_days"], 1)
        self.assertTrue(result["back_to_back"])
        self.assertTrue(result["three_in_four"])
        self.assertEqual(result["games_in_four_day_window"], 3)
        with self.assertRaises(ValueError):
            schedule_rest_features(schedule, "A", "2026-12-25")

    def test_arena_coordinates_and_distance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "arenas.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["team", "arena", "latitude", "longitude", "source_url", "source_verified"])
                writer.writeheader()
                writer.writerow({"team": "A", "arena": "Origin", "latitude": 37.7749, "longitude": -122.4194, "source_url": "https://official.example.test/a", "source_verified": "true"})
                writer.writerow({"team": "B", "arena": "Destination", "latitude": 34.0522, "longitude": -118.2437, "source_url": "https://official.example.test/b", "source_verified": "true"})
            coordinates = load_arena_coordinates(path)
            result = arena_distance_miles(coordinates, "A", "B")
            self.assertTrue(result["source_verified"])
            self.assertGreater(result["distance_miles"], 300)
            self.assertLess(result["distance_miles"], 450)

    def test_weather_revision_actual_error_and_price_jump(self):
        observations = [
            {"timestamp": "2026-12-25T20:00:00Z", "forecast": {"temperature_f": 70}, "price_cents": 50},
            {"timestamp": "2026-12-25T20:10:00Z", "forecast": {"temperature_f": 75}, "actual": {"temperature_f": 80}, "price_cents": 61, "news_url": "https://example.test/weather"},
        ]
        result = analyze_weather_revisions(observations)
        self.assertEqual(result["revisions"][0]["forecast_revision"]["temperature_f"], 5)
        self.assertEqual(result["actual_errors"][0]["actual_minus_forecast"]["temperature_f"], 5)
        self.assertEqual(result["price_jumps"][0]["price_change_cents"], 11)
        self.assertFalse(result["price_jumps"][0]["cause_verified"])

    def test_price_store_and_duplicate_order_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prices = PriceObservationStore(root / "prices.jsonl")
            prices.append("E", "2026-12-25T20:00:00Z", 50)
            with self.assertRaises(ValueError):
                prices.append("E", "2026-12-25T20:00:00+00:00", 51)
            prices.append("E", "2026-12-25T20:10:00Z", 61)
            self.assertEqual(prices.analyze()["observations"], 2)
            guard = DuplicateOrderGuard(root / "order_claims.jsonl")
            claim = guard.claim("order-1", "E")
            self.assertEqual(claim["status"], "audit_claim_only_no_api_order")
            with self.assertRaises(ValueError):
                guard.claim("order-1", "E")


if __name__ == "__main__":
    unittest.main(verbosity=2)
