"""Cross-league event, market, and settlement identity primitives.

Session arena/24f09b77 (issue #312).  This module is deliberately pure and
fail-closed: missing or conflicting identity produces a rejection, never a
guessed team, league, market side, score, or settlement.

The functions here do not perform network I/O, write files, or place orders.
ESPN is labeled Tier-B (public feed), not represented as a league-direct
official source.  Strategy signals, thresholds, and staking are out of scope.
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
import re
from typing import Iterable


SETTLEMENT_SCHEMA = "sh24f09b77-exact-event-v1"

LEAGUE_SERIES = {
    "NBA": "KXNBAGAME",
    "NFL": "KXNFLGAME",
    "NCAAF": "KXNCAAFGAME",
    "NCAAMB": "KXNCAAMBGAME",
    "NCAAWB": "KXNCAAWBGAME",
}


def _upper(value) -> str:
    return str(value or "").strip().upper()


def _finite_number(value):
    """Return a finite float, or None for missing/bool/non-numeric values."""
    if value is None or isinstance(value, bool) or value == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def build_results_feed(events: Iterable[dict], expected_league: str | None = None) -> list[dict]:
    """Build final-result rows while preserving each event's own identity.

    ``expected_league`` is optional for a mixed-league batch.  If supplied,
    any mismatch raises ``ValueError`` rather than silently relabeling a row.
    Missing event/league/team identity also raises: such a row must never be
    allowed to reach settlement.
    """
    expected = _upper(expected_league) or None
    output = []
    for event in events or ():
        status = str(event.get("status") or "")
        if "FINAL" not in status.upper():
            continue
        event_id = str(event.get("event_id") or "").strip()
        league = _upper(event.get("league"))
        if not event_id:
            raise ValueError("final event is missing event_id")
        if not league:
            raise ValueError(f"final event {event_id} is missing league")
        if expected and league != expected:
            raise ValueError(
                f"final event {event_id} league {league} does not match expected {expected}"
            )
        home = event.get("home") or {}
        away = event.get("away") or {}
        home_abbr = _upper(home.get("abbr"))
        away_abbr = _upper(away.get("abbr"))
        if not home_abbr or not away_abbr or home_abbr == away_abbr:
            raise ValueError(f"final event {event_id} has invalid home/away identity")
        output.append({
            "date": event.get("date"),
            "league": league,
            "event_id": event_id,
            "status": status,
            "home": home_abbr,
            "away": away_abbr,
            "home_id": home.get("id"),
            "away_id": away.get("id"),
            "home_name": home.get("displayName") or home.get("name"),
            "away_name": away.get("displayName") or away.get("name"),
            "home_score": home.get("score"),
            "away_score": away.get("score"),
            "home_quarters": list(home.get("linescores") or []),
            "away_quarters": list(away.get("linescores") or []),
            "home_winner": home.get("winner"),
            "away_winner": away.get("winner"),
            "source": "ESPN public scoreboard",
            "source_tier": "Tier-B",
            "source_url": event.get("source_url") or "",
            "retrieved_at": event.get("retrieved_at") or "",
        })
    return output


def validate_final_result(result: dict) -> dict:
    """Validate final identity, numeric scores, linescores, and winner flags.

    Missing linescores are reported as ``missing`` and do not independently
    invalidate this research-summary validation.  Settlement separately
    requires ``linescore_status == "consistent"``.  If either side supplies
    linescores, both must be present, numeric, and sum to the final score.
    """
    errors: list[str] = []
    event_id = str(result.get("event_id") or "").strip()
    league = _upper(result.get("league"))
    home = _upper(result.get("home"))
    away = _upper(result.get("away"))
    status = str(result.get("status") or "")
    if not event_id:
        errors.append("missing event_id")
    if not league:
        errors.append("missing league")
    if not home or not away or home == away:
        errors.append("invalid home/away")
    if "FINAL" not in status.upper():
        errors.append("status is not final")

    home_score = _finite_number(result.get("home_score"))
    away_score = _finite_number(result.get("away_score"))
    if (home_score is None or home_score < 0
            or not float(home_score).is_integer()):
        errors.append("invalid home_score")
    if (away_score is None or away_score < 0
            or not float(away_score).is_integer()):
        errors.append("invalid away_score")

    home_lines = result.get("home_quarters")
    away_lines = result.get("away_quarters")
    home_supplied = home_lines not in (None, [])
    away_supplied = away_lines not in (None, [])
    linescore_status = "missing"
    if home_supplied or away_supplied:
        if not home_supplied or not away_supplied:
            linescore_status = "mismatch"
            errors.append("linescores supplied for only one side")
        else:
            home_values = [_finite_number(v) for v in home_lines]
            away_values = [_finite_number(v) for v in away_lines]
            if (not home_values or not away_values
                    or any(v is None or v < 0 or not float(v).is_integer()
                           for v in home_values + away_values)):
                linescore_status = "mismatch"
                errors.append("non-numeric, negative, or fractional linescore")
            elif home_score is not None and away_score is not None:
                if (not math.isclose(sum(home_values), home_score, abs_tol=1e-6)
                        or not math.isclose(sum(away_values), away_score, abs_tol=1e-6)):
                    linescore_status = "mismatch"
                    errors.append("linescore sum does not equal final score")
                else:
                    linescore_status = "consistent"

    winner = None
    if home_score is not None and away_score is not None and home_score >= 0 and away_score >= 0:
        winner = "home" if home_score > away_score else "away" if away_score > home_score else "tie"
    home_flag = result.get("home_winner")
    away_flag = result.get("away_winner")
    if home_flag is True and away_flag is True:
        errors.append("both winner flags are true")
    elif home_flag is True or away_flag is True:
        flagged = "home" if home_flag is True else "away"
        if winner != flagged:
            errors.append("winner flag conflicts with numeric score")

    return {
        "ok": not errors,
        "errors": errors,
        "event_id": event_id,
        "league": league,
        "home": home,
        "away": away,
        "home_score": home_score,
        "away_score": away_score,
        "winner": winner,
        "linescore_status": linescore_status,
    }


def validate_trade_market_identity(payload: dict) -> dict:
    """Verify that a YES_HOME trade names the exact home-leg ticker."""
    league = _upper(payload.get("league"))
    series = LEAGUE_SERIES.get(league)
    if not series:
        return {"ok": False, "reason": "unsupported_league"}
    home = _upper(payload.get("home"))
    away = _upper(payload.get("away"))
    date_code = _event_date_code(payload.get("event_date"))
    event_ticker = _upper(payload.get("market_event_ticker"))
    ticker = _upper(payload.get("ticker"))
    if not home or not away or home == away or not date_code:
        return {"ok": False, "reason": "invalid_market_event_identity"}
    if not event_ticker.startswith(f"{series}-{date_code}"):
        return {"ok": False, "reason": "market_league_or_date_mismatch"}
    market_series = _upper(payload.get("market_series_ticker"))
    if market_series and market_series != series:
        return {"ok": False, "reason": "market_series_mismatch"}
    codes = event_ticker[len(series) + 1 + len(date_code):]
    if codes not in (home + away, away + home):
        return {"ok": False, "reason": "market_teams_mismatch"}
    if ticker != event_ticker + "-" + home:
        return {"ok": False, "reason": "market_yes_side_mismatch"}
    return {"ok": True, "reason": "ok", "series": series,
            "event_ticker": event_ticker, "ticker": ticker, "yes_side": "home"}


def match_final_for_trade(payload: dict, results: Iterable[dict]) -> dict:
    """Match a trade to one exact final event; never fall back to team pair."""
    required = ("event_id", "league", "home", "away", "side", "client_order_id",
                "event_date", "ticker", "market_event_ticker")
    missing = [key for key in required if not str(payload.get(key) or "").strip()]
    if missing:
        return {"ok": False, "reason": "incomplete_trade_identity", "missing": missing}
    if _upper(payload.get("side")) != "YES_HOME":
        return {"ok": False, "reason": "unsupported_side", "side": payload.get("side")}
    market_identity = validate_trade_market_identity(payload)
    if not market_identity["ok"]:
        return market_identity

    event_id = str(payload["event_id"])
    candidates = [r for r in results or () if str(r.get("event_id") or "") == event_id]
    if not candidates:
        return {"ok": False, "reason": "final_not_found", "event_id": event_id}
    if len(candidates) != 1:
        return {"ok": False, "reason": "duplicate_final_event_id", "event_id": event_id}
    result = candidates[0]
    expected = {
        "league": _upper(payload["league"]),
        "home": _upper(payload["home"]),
        "away": _upper(payload["away"]),
    }
    actual = {
        "league": _upper(result.get("league")),
        "home": _upper(result.get("home")),
        "away": _upper(result.get("away")),
    }
    if actual != expected:
        return {
            "ok": False,
            "reason": "identity_mismatch",
            "event_id": event_id,
            "expected": expected,
            "actual": actual,
        }
    validation = validate_final_result(result)
    if not validation["ok"]:
        return {
            "ok": False,
            "reason": "invalid_final: " + "; ".join(validation["errors"]),
            "event_id": event_id,
            "validation": validation,
        }
    if validation["linescore_status"] != "consistent":
        return {
            "ok": False,
            "reason": "invalid_final: linescores missing or not independently consistent",
            "event_id": event_id,
            "validation": validation,
        }
    return {"ok": True, "reason": "ok", "result": result, "validation": validation,
            "market_identity": market_identity}


def verify_yes_book(market: dict, now: datetime | None = None) -> dict:
    """Validate an open, unexpired, two-sided YES book for a demo purchase.

    Kalshi payloads in the stored demo artefacts use ``*_dollars`` strings;
    older fixtures use integer cents.  Both are accepted, and if both are
    present they must agree.  The purchase price is always the ask.  Missing
    one side, a crossed book, non-finite/out-of-range prices, a non-open
    status, or a missing/past close time fails closed.
    """
    base = {
        "ok": False,
        "market_ticker": market.get("ticker"),
        "price_usd": None,
        "bid_usd": None,
        "ask_usd": None,
        "spread_usd": None,
    }
    status = _upper(market.get("status"))
    if status not in ("ACTIVE", "OPEN"):
        return {**base, "reason": "market_not_open", "status": market.get("status")}

    close_raw = market.get("close_time")
    if not close_raw:
        return {**base, "reason": "missing_close_time", "status": status}
    try:
        close = datetime.fromisoformat(str(close_raw).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return {**base, "reason": "invalid_close_time", "status": status}
    if close.tzinfo is None:
        return {**base, "reason": "naive_close_time", "status": status}
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        return {**base, "reason": "naive_validation_time", "status": status}
    if close <= current:
        return {**base, "reason": "market_closed_or_expired", "status": status,
                "close_time": close_raw}

    def price_pair(suffix: str, scale: float):
        bid = _finite_number(market.get("yes_bid" + suffix))
        ask = _finite_number(market.get("yes_ask" + suffix))
        if bid is None or ask is None:
            return None
        return bid * scale, ask * scale

    cents = price_pair("", 0.01)
    dollars = price_pair("_dollars", 1.0)
    cents_present = any(market.get(key) is not None for key in ("yes_bid", "yes_ask"))
    dollars_present = any(market.get(key) is not None
                          for key in ("yes_bid_dollars", "yes_ask_dollars"))
    if ((cents_present and cents is None) or (dollars_present and dollars is None)
            or (not cents_present and not dollars_present)):
        return {**base, "reason": "one_sided_or_missing_book", "status": status}
    if cents is not None and dollars is not None:
        if any(not math.isclose(a, b, abs_tol=1e-6) for a, b in zip(cents, dollars)):
            return {**base, "reason": "inconsistent_price_representations", "status": status}
    bid, ask = dollars if dollars is not None else cents
    if not (0.0 <= bid <= ask <= 1.0) or not (0.0 < ask < 1.0):
        return {**base, "reason": "invalid_or_crossed_book", "status": status,
                "bid_usd": bid, "ask_usd": ask}
    return {
        **base,
        "ok": True,
        "reason": "ok",
        "status": status,
        "close_time": close_raw,
        "price_usd": ask,
        "bid_usd": bid,
        "ask_usd": ask,
        "spread_usd": ask - bid,
    }


def measured_home_win_rate(events: Iterable[dict], league: str):
    """Decisive, valid final home-win rate for one league, or None."""
    wanted = _upper(league)
    outcomes = []
    for event in events or ():
        if _upper(event.get("league")) != wanted:
            continue
        if "FINAL" not in str(event.get("status") or "").upper():
            continue
        try:
            row = build_results_feed([event], expected_league=wanted)[0]
        except (ValueError, IndexError):
            continue
        validation = validate_final_result(row)
        if validation["ok"] and validation["winner"] in ("home", "away"):
            outcomes.append(validation["winner"] == "home")
    return sum(outcomes) / len(outcomes) if outcomes else None


def _event_date_code(value) -> str | None:
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return parsed.strftime("%y%b%d").upper()


def inspect_market(market: dict, event: dict) -> dict:
    """Verify league/date/teams/YES-side for a full-game moneyline market.

    Kalshi club codes must exactly concatenate to the ESPN event's two club
    abbreviations in either order.  Different code taxonomies simply do not
    match; no fuzzy substring or hand-written mapping is allowed.
    """
    base = {
        "market_ticker": market.get("ticker"),
        "event_ticker": market.get("event_ticker"),
        "eligible": False,
        "yes_side": None,
    }
    league = _upper(event.get("league"))
    series = LEAGUE_SERIES.get(league)
    if not series:
        return {**base, "reason": "unsupported_league"}
    event_id = str(event.get("event_id") or "").strip()
    if not event_id:
        return {**base, "reason": "missing_event_id"}
    home = _upper((event.get("home") or {}).get("abbr"))
    away = _upper((event.get("away") or {}).get("abbr"))
    if not home or not away or home == away:
        return {**base, "reason": "invalid_event_teams"}
    date_code = _event_date_code(event.get("date"))
    if not date_code:
        return {**base, "reason": "invalid_event_date"}

    ticker = _upper(market.get("ticker"))
    event_ticker = _upper(market.get("event_ticker"))
    market_series = _upper(market.get("series_ticker"))
    if market_series and market_series != series:
        return {**base, "reason": "series_mismatch"}
    if not ticker or not event_ticker:
        return {**base, "reason": "missing_market_ticker"}
    if not event_ticker.startswith(series + "-") or not ticker.startswith(event_ticker + "-"):
        return {**base, "reason": "league_or_event_ticker_mismatch"}
    market_type = _upper(market.get("market_type"))
    if market_type and market_type != "BINARY":
        return {**base, "reason": "not_binary"}
    title = str(market.get("title") or market.get("yes_sub_title") or market.get("subtitle") or "")
    if not re.search(r"\bwin(?:s)?\b", title, flags=re.IGNORECASE):
        return {**base, "reason": "not_verified_moneyline_title"}

    raw = event_ticker[len(series) + 1:]
    if not raw.startswith(date_code):
        return {**base, "reason": "event_date_mismatch"}
    codes = raw[len(date_code):]
    if codes not in (home + away, away + home):
        return {**base, "reason": "event_teams_mismatch"}
    suffix = ticker[len(event_ticker) + 1:]
    if suffix not in (home, away):
        return {**base, "reason": "yes_side_unverified"}
    return {
        **base,
        "eligible": True,
        "yes_side": "home" if suffix == home else "away",
        "reason": "ok",
        "league": league,
        "event_id": event_id,
        "event_date": event.get("date"),
        "home": home,
        "away": away,
    }


def find_home_market(event: dict, markets: Iterable[dict]) -> dict:
    """Return exactly one verified home-YES market, else a failed audit result."""
    home_matches = []
    away_matches = 0
    rejections: dict[str, int] = {}
    for market in markets or ():
        inspected = inspect_market(market, event)
        if not inspected["eligible"]:
            reason = inspected["reason"]
            rejections[reason] = rejections.get(reason, 0) + 1
        elif inspected["yes_side"] == "home":
            home_matches.append((market, inspected))
        else:
            away_matches += 1
    if len(home_matches) > 1:
        return {
            "market": None,
            "yes_side": None,
            "reason": "ambiguous_home_market",
            "candidates": [m.get("ticker") for m, _ in home_matches],
            "away_matches": away_matches,
            "rejections": rejections,
        }
    if home_matches:
        market, inspected = home_matches[0]
        return {
            "market": market,
            "yes_side": "home",
            "reason": "ok",
            "identity": inspected,
            "away_matches": away_matches,
            "rejections": rejections,
        }
    return {
        "market": None,
        "yes_side": None,
        "reason": "no_verified_home_moneyline",
        "away_matches": away_matches,
        "rejections": rejections,
    }
