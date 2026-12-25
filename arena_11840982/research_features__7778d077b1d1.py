"""Additional research features for the isolated arena-11840982 module.

These functions analyze supplied data; they do not fetch official feeds or
submit orders.  All live-use claims remain blocked by the core provenance gates.
"""
from __future__ import annotations

import csv
import json
import math
import os
import statistics
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Mapping, Sequence

try:  # Support both direct-script and namespace-package imports.
    from .research_core__3810383b529b import (
        analyze_time_price,
        parse_timestamp,
        parlay_price,
        sha256_hex,
        utc_now,
    )
except ImportError:  # pragma: no cover - exercised by direct CLI/test imports
    from research_core__3810383b529b import (
        analyze_time_price,
        parse_timestamp,
        parlay_price,
        sha256_hex,
        utc_now,
    )


def _outcome_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in {0, 1}:
        return bool(value)
    if isinstance(value, str) and value.lower() in {"win", "yes", "true", "1"}:
        return True
    if isinstance(value, str) and value.lower() in {"loss", "no", "false", "0"}:
        return False
    raise ValueError(f"invalid binary outcome: {value!r}")


def binary_log_loss(probabilities: Sequence[float], outcomes: Sequence[Any]) -> float:
    if len(probabilities) != len(outcomes) or not probabilities:
        raise ValueError("probabilities and outcomes must have equal non-zero length")
    losses = []
    for probability, outcome in zip(probabilities, outcomes):
        p = min(1 - 1e-9, max(1e-9, float(probability)))
        y = float(_outcome_bool(outcome))
        losses.append(-(y * math.log(p) + (1 - y) * math.log(1 - p)))
    return statistics.mean(losses)


def _contract_result(record: Mapping[str, Any]) -> tuple[float, float]:
    """Return (profit USD, cost USD) for a binary contract research record."""
    price_cents = float(record["price_cents"])
    if not 0 < price_cents <= 100:
        raise ValueError("price_cents must be in (0, 100]")
    cost = price_cents / 100.0
    won = _outcome_bool(record["outcome"])
    return (1.0 - cost if won else -cost), cost


def walk_forward_backtest(
    records: Sequence[Mapping[str, Any]],
    initial_train: int = 30,
    step: int = 10,
) -> dict[str, Any]:
    """Chronological, disjoint walk-forward evaluation of fixed probabilities.

    Each record needs timestamp, probability, outcome, and price_cents.  The
    model is not refit inside this function; the test fold is strictly later
    than the training fold.  Aggregate log loss and ROI are computed only from
    test-fold records.  Synthetic/unverified inputs are returned as flags and
    cannot satisfy the core G07 gate.
    """
    if initial_train < 1 or step < 1:
        raise ValueError("initial_train and step must be positive")
    rows = sorted(
        [dict(r) for r in records if r.get("timestamp") is not None],
        key=lambda r: parse_timestamp(r["timestamp"]),
    )
    if len(rows) < initial_train + step:
        raise ValueError("not enough records for one train/test fold")
    folds = []
    all_test_records: list[Mapping[str, Any]] = []
    for start in range(initial_train, len(rows) - step + 1, step):
        train = rows[:start]
        test = rows[start:start + step]
        if not train or not test:
            continue
        # Force outcome/price validation before publishing a fold.
        for record in test:
            _contract_result(record)
            float(record["probability"])
        test_log_loss = binary_log_loss(
            [float(r["probability"]) for r in test], [r["outcome"] for r in test]
        )
        results = [_contract_result(r) for r in test]
        profit = sum(item[0] for item in results)
        cost = sum(item[1] for item in results)
        folds.append({
            "train_size": len(train),
            "test_size": len(test),
            "train_end_timestamp": train[-1]["timestamp"],
            "test_start_timestamp": test[0]["timestamp"],
            "test_end_timestamp": test[-1]["timestamp"],
            "test_log_loss": test_log_loss,
            "test_roi": profit / cost if cost else None,
            "test_profit_usd": profit,
            "test_cost_usd": cost,
            "out_of_sample": True,
        })
        all_test_records.extend(test)
    if not folds:
        raise ValueError("no walk-forward folds were produced")
    total_log_loss = binary_log_loss(
        [float(r["probability"]) for r in all_test_records],
        [r["outcome"] for r in all_test_records],
    )
    results = [_contract_result(r) for r in all_test_records]
    profit = sum(item[0] for item in results)
    cost = sum(item[1] for item in results)
    return {
        "out_of_sample": True,
        "folds": folds,
        "sample_size": len(all_test_records),
        "log_loss": total_log_loss,
        "roi": profit / cost if cost else None,
        "profit_usd": profit,
        "cost_usd": cost,
        "source_verified": all(bool(r.get("source_verified", False)) for r in rows),
        "synthetic": any(bool(r.get("synthetic", False)) for r in rows),
        "method": "chronological disjoint train/test folds; fixed probability records; no lookahead",
    }


def screen_nine_of_ten(players: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Screen players with exactly ten recent results and at least nine clears.

    `last_10` entries must explicitly contain `cleared`; no result is inferred
    from a score or a line.  Current probabilities must be supplied separately
    by a verified simulation before parlay pricing.
    """
    candidates = []
    for player in players:
        recent = player.get("last_10", [])
        if len(recent) != 10 or any("cleared" not in row for row in recent):
            continue
        cleared = sum(bool(row["cleared"]) for row in recent)
        if cleared < 9:
            continue
        verified = all(
            bool(row.get("source_verified", False)) and not bool(row.get("synthetic", False))
            for row in recent
        ) and bool(player.get("source_verified", False)) and not bool(player.get("synthetic", False))
        candidates.append({
            "player_id": player.get("player_id"),
            "cleared": cleared,
            "clear_rate": cleared / 10.0,
            "current_probability": player.get("current_probability"),
            "source_verified": verified,
            "synthetic": bool(player.get("synthetic", False)) or any(bool(row.get("synthetic", False)) for row in recent),
            "recent_results": [dict(row) for row in recent],
        })
    return sorted(candidates, key=lambda row: (row["cleared"], row["clear_rate"]), reverse=True)


def price_daily_parlay(players: Sequence[Mapping[str, Any]], rho: float) -> dict[str, Any]:
    """Screen 9-of-10 players and print naive/correlated parlay prices.

    This is a research screen only.  It never marks an order eligible: current
    probabilities and provenance still need the core validation gates.
    """
    candidates = screen_nine_of_ten(players)
    priced = [row for row in candidates if row.get("current_probability") is not None]
    result: dict[str, Any] = {
        "candidates": candidates,
        "priced_candidates": len(priced),
        "parlay": None,
        "research_only": True,
        "order_eligible": False,
        "reason": "Research screen only; current probabilities and all core gates require verification.",
    }
    if len(priced) >= 2:
        result["parlay"] = parlay_price([float(row["current_probability"]) for row in priced], rho)
        result["parlay"]["player_ids"] = [row["player_id"] for row in priced]
    elif len(priced) == 1:
        result["reason"] = "At least two priced candidates are required for a parlay."
    else:
        result["reason"] = "No candidates have an explicitly supplied current probability."
    return result


def _game_date(value: Any) -> datetime:
    parsed = parse_timestamp(value)
    if parsed is None:
        raise ValueError("game date is required")
    return parsed


def schedule_rest_features(
    schedule: Sequence[Mapping[str, Any]], team: str, target_date: Any
) -> dict[str, Any]:
    """Compute rest, back-to-back, and 3-in-4 flags from an official schedule.

    Back-to-back means the previous game was on the immediately preceding
    calendar day.  The 3-in-4 window includes the target date and the preceding
    three calendar days.  No rest value is inferred when the target is absent.
    """
    target = _game_date(target_date)
    games = sorted(
        [g for g in schedule if team in {g.get("home_team"), g.get("away_team")}],
        key=lambda g: _game_date(g.get("date")),
    )
    target_games = [g for g in games if _game_date(g["date"]).date() == target.date()]
    if not target_games:
        raise ValueError("target game is absent from the supplied schedule")
    previous = [g for g in games if _game_date(g["date"]).date() < target.date()]
    rest_days = None
    if previous:
        rest_days = (target.date() - _game_date(previous[-1]["date"]).date()).days
    window_start = target - timedelta(days=3)
    window_games = [g for g in games if window_start.date() <= _game_date(g["date"]).date() <= target.date()]
    return {
        "team": team,
        "target_date": target.date().isoformat(),
        "rest_days": rest_days,
        "back_to_back": rest_days == 1,
        "three_in_four": len(window_games) >= 3,
        "games_in_four_day_window": len(window_games),
        "window_start": window_start.date().isoformat(),
        "window_end": target.date().isoformat(),
        "source_verified": all(bool(g.get("source_verified", False)) for g in games),
        "synthetic": any(bool(g.get("synthetic", False)) for g in games),
    }


def haversine_distance_miles(
    origin: Mapping[str, float], destination: Mapping[str, float]
) -> float:
    """Great-circle distance between sourced arena coordinates."""
    lat1, lon1 = float(origin["latitude"]), float(origin["longitude"])
    lat2, lon2 = float(destination["latitude"]), float(destination["longitude"])
    if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90 and -180 <= lon1 <= 180 and -180 <= lon2 <= 180):
        raise ValueError("invalid latitude/longitude")
    radius_miles = 3958.7613
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return radius_miles * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def load_arena_coordinates(path: str | Path) -> list[dict[str, Any]]:
    """Load a CSV with team, arena, latitude, longitude, and source_url fields."""
    rows = []
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            required = {"team", "arena", "latitude", "longitude", "source_url"}
            if not required.issubset(row):
                raise ValueError(f"arena coordinate row missing {required - set(row)}")
            rows.append({
                **row,
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "source_verified": str(row.get("source_verified", "")).lower() == "true",
            })
    return rows


def arena_distance_miles(
    coordinates: Sequence[Mapping[str, Any]], origin_team: str, destination_team: str
) -> dict[str, Any]:
    origin = next((row for row in coordinates if row.get("team") == origin_team), None)
    destination = next((row for row in coordinates if row.get("team") == destination_team), None)
    if origin is None or destination is None:
        raise ValueError("both teams must have sourced arena coordinates")
    return {
        "origin_team": origin_team,
        "destination_team": destination_team,
        "origin_arena": origin.get("arena"),
        "destination_arena": destination.get("arena"),
        "distance_miles": haversine_distance_miles(origin, destination),
        "source_urls": [origin.get("source_url"), destination.get("source_url")],
        "source_verified": bool(origin.get("source_verified")) and bool(destination.get("source_verified")),
    }


def analyze_weather_revisions(observations: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Analyze forecast revisions, actual errors, and price jumps together.

    Observations contain timestamp, price_cents, a numeric `forecast` mapping,
    and optionally a numeric `actual` mapping.  Differences are descriptive;
    no weather cause is assigned without a verified news/source field.
    """
    rows = sorted(
        [dict(row) for row in observations if row.get("timestamp") is not None],
        key=lambda row: parse_timestamp(row["timestamp"]),
    )
    revisions = []
    actual_errors = []
    price_jumps = []
    for previous, current in zip(rows, rows[1:]):
        old_forecast = previous.get("forecast", {})
        new_forecast = current.get("forecast", {})
        fields = sorted(set(old_forecast) | set(new_forecast))
        revision = {
            field: float(new_forecast[field]) - float(old_forecast[field])
            for field in fields if field in old_forecast and field in new_forecast
        }
        price_change = float(current["price_cents"]) - float(previous["price_cents"]) if previous.get("price_cents") is not None and current.get("price_cents") is not None else None
        revisions.append({
            "from_timestamp": previous["timestamp"], "to_timestamp": current["timestamp"],
            "forecast_revision": revision, "price_change_cents": price_change,
        })
        if price_change is not None and abs(price_change) >= 10:
            price_jumps.append({
                "from_timestamp": previous["timestamp"], "to_timestamp": current["timestamp"],
                "price_change_cents": price_change, "news_url": current.get("news_url"),
                "cause_verified": bool(current.get("news_verified", False)),
            })
    for row in rows:
        if row.get("actual") is None:
            continue
        errors = {
            field: float(row["actual"][field]) - float(row["forecast"][field])
            for field in row["actual"] if field in row.get("forecast", {})
        }
        actual_errors.append({"timestamp": row["timestamp"], "actual_minus_forecast": errors})
    return {
        "observations": len(rows),
        "revisions": revisions,
        "actual_errors": actual_errors,
        "price_jumps": price_jumps,
        "jump_threshold_cents": 10,
        "causation_warning": "Forecast/actual relationships and news causes require independent verified sources.",
    }


class PriceObservationStore:
    """Append-only price observations with duplicate timestamp protection."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def rows(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def append(
        self, event_id: str, timestamp: Any, price_cents: float,
        news_url: str | None = None, source_verified: bool = False,
    ) -> dict[str, Any]:
        parsed_timestamp = parse_timestamp(timestamp)
        if parsed_timestamp is None:
            raise ValueError("timestamp is required")
        if not 0 <= float(price_cents) <= 100:
            raise ValueError("price_cents must be between 0 and 100")
        timestamp_text = parsed_timestamp.isoformat()
        if any(
            row.get("event_id") == event_id and parse_timestamp(row.get("timestamp")) == parsed_timestamp
            for row in self.rows()
        ):
            raise ValueError("duplicate event/timestamp observation")
        row = {
            "event_id": event_id, "timestamp": timestamp_text, "price_cents": float(price_cents),
            "news_url": news_url, "source_verified": bool(source_verified), "recorded_at": utc_now(),
        }
        row["hash"] = sha256_hex(row)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
        return row

    def analyze(self) -> dict[str, Any]:
        return analyze_time_price(self.rows())


class DuplicateOrderGuard:
    """Audit-only idempotency guard; it never sends an order to an API."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _rows(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def claim(self, order_id: str, event_id: str) -> dict[str, Any]:
        if not order_id or not event_id:
            raise ValueError("order_id and event_id are required")
        # O_EXCL makes the check-and-claim atomic across cooperating processes.
        # A stale lock fails closed for manual review rather than risking a duplicate.
        lock_path = self.path.with_name(self.path.name + ".lock")
        try:
            lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError as exc:
            raise ValueError("order claim lock is already held; retry or review manually") from exc
        try:
            if any(row.get("order_id") == order_id for row in self._rows()):
                raise ValueError(f"duplicate order id blocked: {order_id}")
            row = {"order_id": order_id, "event_id": event_id, "claimed_at": utc_now(), "status": "audit_claim_only_no_api_order"}
            row["hash"] = sha256_hex(row)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
            return row
        finally:
            os.close(lock_fd)
            try:
                lock_path.unlink()
            except FileNotFoundError:
                pass
