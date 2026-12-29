"""Isolated Kalshi 4.0 public-GET capture and exploratory research pack.

Session: arena/1191d303-savehumanity (issue #313).

This module deliberately does not import the canonical order client and does
not contain an order-placement path.  It reads only:

* the Kalshi DEMO public read host (open and settled market snapshots), and
* public ESPN scoreboards plus NWS forecast endpoints.

Every fetch has a URL allowlist, redirect refusal, bounded retries, a SHA-256
of the exact response bytes, and retrieval timestamps.  Raw payloads and
normalized rows are written as deterministic gzip JSONL files below an
operator-selected output directory.  ESPN is always labelled Tier B; it is
never promoted to an official-final or provenance-gate source by this pack.

The optional game-margin Monte Carlo is an exploratory, non-emitting baseline.
It requires exact Kalshi/ESPN date and team-code matches and explicit ESPN
season scoring averages.  Its margin volatility is a documented legacy
assumption, not a fitted or verified estimate.  No ROI, trade, or strategy
promotion is inferred from it.

CLI examples (network is expected to work in GitHub Actions, not this sandbox)::

    python -m savehumanity.kalshi40_1191d303 --mode all \
      --output-dir data/kalshi40_1191d303 \
      --report reports/KALSHI40_1191D303_TRADE_ANALYSIS.md

    python -m savehumanity.kalshi40_1191d303 --mode analyze \
      --output-dir data/kalshi40_1191d303

All network functions are injectable for offline tests.  No credentials are
read, printed, or required for these public GETs.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import math
import os
import random
import re
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlencode, urlsplit

from .config import ALLOW_REAL_MONEY, Config, categorize_series
from .estimators import MARGIN_SD, norm_cdf
from .ids import validate_windows_safe

SESSION = "arena/1191d303-savehumanity"
SCHEMA_VERSION = 1
KALSHI_READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
NWS_BASE = "https://api.weather.gov"
DEFAULT_OUTPUT_DIR = Path("data/kalshi40_1191d303")
DEFAULT_REPORT = Path("reports/KALSHI40_1191D303_TRADE_ANALYSIS.md")
USER_AGENT = "SaveHumanity-Kalshi40-1191d303/1.0 (public read-only research)"

ESPN_LEAGUES = {
    "NBA": ("basketball", "nba"),
    "NFL": ("football", "nfl"),
    "NCAAF": ("football", "college-football"),
    "NCAAMB": ("basketball", "mens-college-basketball"),
    "NCAWB": ("basketball", "womens-college-basketball"),
}
CATEGORY_TO_LEAGUE = {
    "NBA": "NBA",
    "NFL": "NFL",
    "NCAA Football": "NCAAF",
    "NCAA Men's Basketball": "NCAAMB",
    "NCAA Women's Basketball": "NCAWB",
}
LEAGUE_TO_MARGIN = {
    "NBA": "NBA",
    "NFL": "NFL",
    "NCAAF": "NCAA Football",
    "NCAAMB": "NCAA Men's Basketball",
    "NCAWB": "NCAA Women's Basketball",
}
CATEGORY_GROUPS = {
    "Elections/Politics": "Politics/Elections",
    "Perps (crypto/finance)": "Perps/Futures",
}
DEFAULT_CITIES = (
    ("New York", 40.7128, -74.0060),
    ("Chicago", 41.8781, -87.6298),
    ("Denver", 39.7392, -104.9903),
    ("Boston", 42.3601, -71.0589),
    ("Miami", 25.7617, -80.1918),
)

# Title hints are used only when the evidence-based series classifier returns
# Other.  They remain explicitly unverified and never change a canonical DB
# category.  Prefix classification always wins.
_TITLE_HINTS = (
    ("Weather", ("rain", "snow", "temperature", "precipitation", "hurricane", "tornado", "wind speed")),
    ("Culture", ("oscars", "grammy", "emmy", "box office", "daily views", "movie", "song")),
    ("Politics", ("president", "presidential", "election", "senate", "congress", "governor", "executive order")),
    ("Mentions", ("mention", "mentions", "mentioned")),
    ("Tech/Science", ("artificial intelligence", "nasa", "spacex", "quantum", "technology")),
    ("Economics", ("cpi", "inflation", "payroll", "unemployment", "gdp", "federal reserve")),
    ("Crypto", ("bitcoin", "ethereum", "cryptocurrency")),
    ("Commodities", ("gold price", "silver price", "crude oil", "natural gas")),
)

_MONTHS = {m: i for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1)}


def _ensure_demo_policy() -> None:
    """Fail closed if the repository's real-money switch is ever enabled."""
    if ALLOW_REAL_MONEY:
        raise RuntimeError("real-money mode is disabled for this research pack")


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _iso_now(value: datetime | None = None) -> str:
    value = value or datetime.now(timezone.utc)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _number(value: Any, *, lo: float | None = None, hi: float | None = None) -> float | None:
    """Parse a finite JSON number without accepting booleans or NaN."""
    if value is None or isinstance(value, bool):
        return None
    try:
        if isinstance(value, str):
            value = value.strip().replace(",", "")
            if not value:
                return None
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(result):
        return None
    if lo is not None and result < lo or hi is not None and result > hi:
        return None
    return result


def _int_or_float(value: Any) -> int | float | None:
    number = _number(value)
    if number is None:
        return None
    return int(number) if number.is_integer() else number


def _normalise_date(value: str | date | datetime) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value or "").strip()
    if re.fullmatch(r"\d{8}", text):
        return f"{text[:4]}-{text[4:6]}-{text[6:]}"
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError as exc:
        raise ValueError(f"invalid ISO date: {value!r}") from exc


def _default_dates(now: datetime | None = None) -> list[str]:
    today = (now or datetime.now(timezone.utc)).date()
    return [(today - timedelta(days=1)).isoformat(), today.isoformat(),
            (today + timedelta(days=1)).isoformat()]


def _source_info(url: str) -> tuple[str, str, str]:
    """Return (allowed base, provider, tier) for an exact source URL."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.username is not None or parsed.password is not None:
        raise ValueError("only HTTPS URLs without userinfo are allowed")
    if parsed.fragment:
        raise ValueError("URL fragments are not allowed")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("invalid URL port") from exc
    if port not in (None, 443):
        raise ValueError("only HTTPS port 443 is allowed")
    hostname = (parsed.hostname or "").lower()
    path = parsed.path.rstrip("/")
    if hostname == "external-api-read.demo.kalshi.co" and (
            path == "/trade-api/v2" or path.startswith("/trade-api/v2/")):
        return KALSHI_READ_BASE, "Kalshi DEMO public read API", "A"
    if hostname == "site.api.espn.com" and path.startswith("/apis/site/v2/sports/"):
        return ESPN_BASE, "ESPN public site API (Tier B)", "B"
    if hostname == "api.weather.gov" and (path == NWS_BASE or path.startswith("/")):
        return NWS_BASE, "US National Weather Service", "A"
    raise ValueError(f"source host is not allowlisted: {hostname or '<empty>'}")


def validate_source_url(url: str) -> str:
    """Validate and return a source URL; never follows a redirect."""
    _ensure_demo_policy()
    if not isinstance(url, str) or not url.strip():
        raise ValueError("source URL is empty")
    url = url.strip()
    _source_info(url)
    return url


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ARG002
        raise ValueError(f"refusing source redirect to {newurl}")


def _error_text(exc: BaseException) -> str:
    # Do not include response bodies, headers, or credentials in diagnostics.
    return f"{type(exc).__name__}: {str(exc)[:240]}"


def _transport_call(transport, url: str, timeout_s: float) -> tuple[int, bytes]:
    result = transport(url, timeout_s)
    if not isinstance(result, (tuple, list)) or len(result) != 2:
        raise TypeError("transport must return (http_status, bytes_or_json)")
    status, payload = result
    if isinstance(payload, bytes):
        raw = payload
    elif isinstance(payload, str):
        raw = payload.encode("utf-8")
    else:
        raw = _canonical_bytes(payload)
    return int(status), raw


def fetch_json(url: str, *, transport=None, timeout_s: float = 20.0,
               retries: int = 3, sleep=time.sleep) -> tuple[Any | None, dict]:
    """Fetch one JSON GET with provenance and fail-soft network behaviour.

    ``transport(url, timeout_s)`` is an optional test hook returning
    ``(status, bytes_or_json)``.  Real transports never send credentials and
    refuse every redirect.  Only GET is implemented in this module.
    """
    url = validate_source_url(url)
    base, provider, tier = _source_info(url)
    prov = {
        "source_url": url,
        "allowed_base": base,
        "provider": provider,
        "tier": tier,
        "retrieved_at": _iso_now(),
        "retrieved_at_epoch": time.time(),
        "http_status": None,
        "sha256": None,
        "payload_sha256": None,
        "bytes": 0,
        "attempts": 0,
        "error": None,
    }
    attempts = max(1, min(int(retries), 10))
    last_error = None
    for attempt in range(1, attempts + 1):
        prov["attempts"] = attempt
        prov["retrieved_at"] = _iso_now()
        prov["retrieved_at_epoch"] = time.time()
        status = None
        raw = None
        try:
            if transport is not None:
                status, raw = _transport_call(transport, url, timeout_s)
            else:
                request = urllib.request.Request(
                    url, headers={"Accept": "application/json", "User-Agent": USER_AGENT},
                    method="GET")
                opener = urllib.request.build_opener(_NoRedirect())
                with opener.open(request, timeout=timeout_s) as response:
                    status = int(response.status)
                    if response.geturl() != url:
                        raise ValueError("response origin or URL changed; redirect refused")
                    raw = response.read(25 * 1024 * 1024 + 1)
                    if len(raw) > 25 * 1024 * 1024:
                        raise ValueError("response exceeds 25 MiB safety limit")
        except urllib.error.HTTPError as exc:
            status = int(exc.code)
            try:
                raw = exc.read(1024 * 1024)
            except Exception:
                raw = b""
            last_error = f"HTTP {status}"
        except Exception as exc:  # network, redirect, transport, or size error
            last_error = _error_text(exc)
        prov["http_status"] = status
        if raw is not None:
            prov["bytes"] = len(raw)
            prov["sha256"] = _sha256(raw)
            prov["payload_sha256"] = prov["sha256"]
        transient = status is None or status == 429 or status >= 500
        if status is not None and 200 <= status < 300 and raw is not None:
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                prov["error"] = f"JSON parse failed: {type(exc).__name__}"
                return None, prov
            prov["error"] = None
            return payload, prov
        prov["error"] = last_error or f"HTTP {status}"
        if attempt < attempts and transient:
            sleep(min(4.0, 0.25 * (2 ** (attempt - 1))))
            continue
        return None, prov
    return None, prov


def _failure_provenance(url: str, exc: BaseException) -> dict:
    try:
        _, provider, tier = _source_info(url)
    except Exception:
        provider, tier = "unknown", "unknown"
    return {"source_url": url, "provider": provider, "tier": tier,
            "retrieved_at": _iso_now(), "http_status": None, "sha256": None,
            "payload_sha256": None, "bytes": 0, "attempts": 0,
            "error": _error_text(exc)}


def _payload_provenance(url: str, payload: Any) -> dict:
    """Provenance for an injected fetcher that returns a bare JSON object."""
    try:
        _, provider, tier = _source_info(url)
    except Exception:
        provider, tier = "unknown", "unknown"
    raw = _canonical_bytes(payload)
    return {
        "source_url": url, "allowed_base": url, "provider": provider, "tier": tier,
        "retrieved_at": _iso_now(), "retrieved_at_epoch": time.time(),
        "http_status": 200, "sha256": _sha256(raw), "payload_sha256": _sha256(raw),
        "bytes": len(raw), "attempts": 1, "error": None,
    }


def _collector_fetch(fetcher, url: str) -> tuple[Any | None, dict]:
    """Accept both fetch_json's (payload, provenance) and simple test fetchers.

    Production always uses fetch_json.  The second form keeps offline fixtures
    concise without weakening provenance: a bare payload gets a canonical
    payload hash and explicit synthetic-transport metadata.
    """
    result = fetcher(url)
    if (isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], dict)
            and any(key in result[1] for key in
                    ("source_url", "provider", "http_status", "payload_sha256", "sha256"))):
        return result
    return result, _payload_provenance(url, result)


def _kalshi_url(status: str, limit: int, cursor: str | None = None) -> str:
    params = {"status": status, "limit": str(limit)}
    if cursor:
        params["cursor"] = cursor
    return KALSHI_READ_BASE + "/markets?" + urlencode(params)


def _infer_series(market: dict) -> str:
    for key in ("series_ticker", "seriesTicker", "series"):
        value = market.get(key)
        if isinstance(value, str) and value:
            return value
    event = market.get("event_ticker") or market.get("eventTicker") or ""
    ticker = market.get("ticker") or ""
    source = event or ticker
    return source.split("-", 1)[0] if source else ""


def _event_date_from_ticker(value: str | None) -> str | None:
    if not value:
        return None
    match = re.search(r"(?<!\d)(\d{2})([A-Z]{3})(\d{2})(?!\d)", value.upper())
    if not match:
        return None
    yy, month, dd = match.groups()
    month_number = _MONTHS.get(month)
    if not month_number:
        return None
    try:
        return date(2000 + int(yy), month_number, int(dd)).isoformat()
    except ValueError:
        return None


def _title_hint(title: str) -> str | None:
    text = (title or "").lower()
    for category, words in _TITLE_HINTS:
        if any(word in text for word in words):
            return category
    return None


def normalize_market(market: dict, provenance: dict, *, page: int = 1) -> dict:
    """Normalize one Kalshi row while preserving raw quote fields."""
    if not isinstance(market, dict):
        raise ValueError("market row is not an object")
    ticker = str(market.get("ticker") or "").strip()
    if not ticker:
        raise ValueError("market row has no ticker")
    event_ticker = str(market.get("event_ticker") or market.get("eventTicker") or "") or None
    series = _infer_series(market)
    title = str(market.get("title") or "")
    category = categorize_series(series or ticker, Config())
    category_source = "series_prefix"
    if category == "Other":
        hint = _title_hint(title)
        if hint:
            category = hint
            category_source = "title_heuristic_unverified"
    bid = _number(market.get("yes_bid_dollars", market.get("yes_bid")), lo=0, hi=1)
    ask = _number(market.get("yes_ask_dollars", market.get("yes_ask")), lo=0, hi=1)
    usable = (bid is not None and ask is not None and bid > 0 and ask > 0
              and bid <= ask and ask < 1)
    mid = (bid + ask) / 2 if usable else None
    last = _number(market.get("last_price_dollars", market.get("last_price")), lo=0, hi=1)
    result = str(market.get("result") or "").lower()
    result = result if result in ("yes", "no") else None
    event_ticker = event_ticker or None
    side_team = None
    if event_ticker and ticker.startswith(event_ticker + "-"):
        side_team = ticker[len(event_ticker) + 1:].upper() or None
    is_mve = bool(market.get("mve_collection_ticker") or
                  (event_ticker or ticker).upper().startswith("KXMVE"))
    row = {
        "ticker": ticker,
        "event_ticker": event_ticker,
        "series_ticker": series or None,
        "title": title,
        "category": category,
        "category_group": CATEGORY_GROUPS.get(category, category),
        "category_source": category_source,
        "league": market.get("league") or None,
        "event_date": _event_date_from_ticker(event_ticker or ticker),
        "side_team": side_team,
        "market_kind": "multivariate" if is_mve else "binary",
        "status": market.get("status") or None,
        "result": result,
        "settlement_ts": market.get("settlement_ts") or None,
        "close_time": market.get("close_time") or None,
        "created_time": market.get("created_time") or None,
        "updated_time": market.get("updated_time") or None,
        "is_provisional": bool(market.get("is_provisional", False)),
        "yes_bid": bid,
        "yes_ask": ask,
        "yes_mid": mid,
        "usable_yes_price": usable,
        "last_price": last,
        "usable_last_price": last is not None and 0 < last < 1,
        "yes_bid_size": _number(market.get("yes_bid_size_fp", market.get("yes_bid_size"))),
        "yes_ask_size": _number(market.get("yes_ask_size_fp", market.get("yes_ask_size"))),
        "open_interest": _number(market.get("open_interest_fp", market.get("open_interest"))),
        "volume": _number(market.get("volume_fp", market.get("volume"))),
        "volume_24h": _number(market.get("volume_24h_fp", market.get("volume_24h"))),
        "price_ranges": market.get("price_ranges") or [],
        "source": "kalshi_demo_public_read",
        "source_url": provenance.get("source_url"),
        "retrieved_at": provenance.get("retrieved_at"),
        "retrieved_at_epoch": provenance.get("retrieved_at_epoch"),
        "payload_sha256": provenance.get("payload_sha256") or provenance.get("sha256"),
        "provenance_tier": provenance.get("tier", "A"),
        "page": page,
    }
    return row


def collect_kalshi_markets(*, fetcher=fetch_json, statuses=("open", "settled"),
                           max_pages: int = 50, limit: int = 100) -> dict:
    """Collect paginated open and/or settled DEMO markets, public GET only."""
    _ensure_demo_policy()
    if isinstance(statuses, str):
        statuses = (statuses,)
    statuses = tuple(dict.fromkeys(str(s) for s in statuses if str(s)))
    if not statuses:
        raise ValueError("at least one Kalshi status is required")
    max_pages = max(1, min(int(max_pages), 1000))
    limit = max(1, min(int(limit), 100))
    markets_by_ticker: dict[str, dict] = {}
    raw_pages: list[dict] = []
    pages: list[dict] = []
    errors: list[dict] = []
    complete = True
    duplicate_count = 0
    for status in statuses:
        cursor = None
        seen_cursors = set()
        status_complete = False
        for page_number in range(1, max_pages + 1):
            url = _kalshi_url(status, limit, cursor)
            try:
                payload, provenance = _collector_fetch(fetcher, url)
            except Exception as exc:  # injected transports may raise
                provenance = _failure_provenance(url, exc)
                payload = None
            if payload is None:
                errors.append({"source": "kalshi", "status_filter": status,
                               "url": url, "error": provenance.get("error") or "no payload"})
                complete = False
                break
            if not isinstance(payload, dict) or not isinstance(payload.get("markets"), list):
                errors.append({"source": "kalshi", "status_filter": status, "url": url,
                               "error": "response has no markets list"})
                complete = False
                break
            batch = payload["markets"]
            raw_pages.append({"kind": "kalshi_market_page", "status_filter": status,
                              "url": url, "payload": payload, "provenance": provenance})
            page_prov = dict(provenance)
            page_prov["page"] = page_number
            pages.append({k: page_prov.get(k) for k in
                          ("source_url", "retrieved_at", "http_status", "payload_sha256",
                           "bytes", "attempts", "error", "tier", "provider")} |
                         {"status_filter": status, "page": page_number, "count": len(batch)})
            for raw_market in batch:
                try:
                    row = normalize_market(raw_market, page_prov, page=page_number)
                except Exception as exc:
                    errors.append({"source": "kalshi", "status_filter": status,
                                   "url": url, "error": _error_text(exc)})
                    continue
                if row["ticker"] in markets_by_ticker:
                    duplicate_count += 1
                markets_by_ticker[row["ticker"]] = row
            next_cursor = payload.get("cursor")
            if not next_cursor or not batch:
                status_complete = True
                break
            if next_cursor in seen_cursors:
                errors.append({"source": "kalshi", "status_filter": status, "url": url,
                               "error": "repeated pagination cursor"})
                complete = False
                break
            seen_cursors.add(next_cursor)
            cursor = str(next_cursor)
        else:
            # The loop exhausted max_pages with a cursor still present.
            complete = False
        if not status_complete:
            complete = False
    return {
        "markets": [markets_by_ticker[key] for key in sorted(markets_by_ticker)],
        "raw_pages": raw_pages,
        "pages": pages,
        "errors": errors,
        "complete": complete,
        "duplicate_count": duplicate_count,
        "statuses": list(statuses),
    }


def _competitor_statistics(competitor: dict) -> dict[str, int | float]:
    result: dict[str, int | float] = {}
    for stat in competitor.get("statistics") or []:
        if not isinstance(stat, dict):
            continue
        name = stat.get("name") or stat.get("abbreviation")
        if not name:
            continue
        value = _int_or_float(stat.get("value"))
        if value is None:
            value = _int_or_float(stat.get("displayValue"))
        if value is not None:
            result[str(name)] = value
    return result


def _team_view(competitor: dict) -> dict:
    team = competitor.get("team") or {}
    stats = _competitor_statistics(competitor)
    return {
        "team_id": team.get("id") or competitor.get("id"),
        "name": team.get("displayName") or team.get("shortDisplayName") or team.get("name"),
        "abbr": team.get("abbreviation") or team.get("abbrev") or team.get("code"),
        "score": _int_or_float(competitor.get("score")),
        "statistics": stats,
        "avg_points": _number(stats.get("avgPoints", stats.get("points_per_game"))),
    }


def _provenance_fields(provenance: dict) -> dict:
    return {
        "source_url": provenance.get("source_url"),
        "retrieved_at": provenance.get("retrieved_at"),
        "retrieved_at_epoch": provenance.get("retrieved_at_epoch"),
        "payload_sha256": provenance.get("payload_sha256") or provenance.get("sha256"),
        "provenance_tier": provenance.get("tier", "B"),
    }


def parse_espn_scoreboard(payload: dict, *, league: str, requested_date: str,
                          provenance: dict) -> list[dict]:
    """Parse all ESPN event states, including in-progress games.

    ESPN remains Tier B.  A POST state without two scores is not called final.
    """
    if not isinstance(payload, dict):
        return []
    rows = []
    for event in payload.get("events") or []:
        if not isinstance(event, dict):
            continue
        competitions = event.get("competitions") or []
        competitors = (competitions[0].get("competitors") if competitions else []) or []
        by_side = {}
        for competitor in competitors:
            if not isinstance(competitor, dict):
                continue
            side = competitor.get("homeAway")
            if side in ("home", "away"):
                by_side[side] = _team_view(competitor)
        if "home" not in by_side or "away" not in by_side:
            continue
        home, away = by_side["home"], by_side["away"]
        if not home.get("name") or not away.get("name"):
            continue
        status_type = ((event.get("status") or {}).get("type") or {})
        state = str(status_type.get("state") or "").lower()
        scores_present = home.get("score") is not None and away.get("score") is not None
        if state == "post" and scores_present:
            status = "final"
        elif state == "in":
            status = "in_progress"
        elif state == "post":
            status = "post_unverified"
        else:
            status = "scheduled"
        competition = competitions[0]
        venue = competition.get("venue") or {}
        address = venue.get("address") or {}
        row = {
            "event_id": f"ESPN-{league}-{event.get('id') or requested_date}",
            "espn_event_id": str(event.get("id") or ""),
            "league": league,
            "date": str(event.get("date") or requested_date)[:10],
            "scoreboard_date": requested_date,
            "tip_time": event.get("date") or None,
            "status": status,
            "status_state": state or None,
            "status_detail": status_type.get("detail") or status_type.get("shortDetail") or None,
            "final_scores_present": bool(state == "post" and scores_present),
            "verified_final": False,
            "verification_status": "tier_b_not_official_final",
            "home_team": home["name"], "away_team": away["name"],
            "home_abbr": home.get("abbr"), "away_abbr": away.get("abbr"),
            "home_team_id": home.get("team_id"), "away_team_id": away.get("team_id"),
            "home_score": home.get("score"), "away_score": away.get("score"),
            "home_avg_points": home.get("avg_points"), "away_avg_points": away.get("avg_points"),
            "home_statistics": home.get("statistics") or {},
            "away_statistics": away.get("statistics") or {},
            "venue": venue.get("fullName"), "venue_city": address.get("city"),
            "venue_state": address.get("state"), "neutral_site": competition.get("neutralSite"),
            "source": "ESPN public site API (Tier B)",
            "verified_source": False,
        }
        row.update(_provenance_fields(provenance))
        rows.append(row)
    return rows


def collect_espn_scoreboards(*, fetcher=fetch_json, dates: Iterable[str] | None = None,
                             leagues: Iterable[str] = tuple(ESPN_LEAGUES)) -> dict:
    dates = [_normalise_date(d) for d in (dates or _default_dates())]
    leagues = tuple(dict.fromkeys(str(x).upper() for x in leagues))
    unknown = [x for x in leagues if x not in ESPN_LEAGUES]
    if unknown:
        raise ValueError(f"unsupported ESPN leagues: {unknown}")
    events: list[dict] = []
    feeds: list[dict] = []
    pages: list[dict] = []
    errors: list[dict] = []
    for league in leagues:
        sport, segment = ESPN_LEAGUES[league]
        for requested_date in dates:
            yyyymmdd = requested_date.replace("-", "")
            url = f"{ESPN_BASE}/{sport}/{segment}/scoreboard?dates={yyyymmdd}"
            try:
                payload, provenance = _collector_fetch(fetcher, url)
            except Exception as exc:
                payload, provenance = None, _failure_provenance(url, exc)
            if payload is None:
                errors.append({"source": "espn", "league": league, "date": requested_date,
                               "url": url, "error": provenance.get("error") or "no payload"})
                continue
            feeds.append({"kind": "espn_scoreboard", "league": league, "date": requested_date,
                          "url": url, "payload": payload, "provenance": provenance})
            pages.append({k: provenance.get(k) for k in
                          ("source_url", "retrieved_at", "http_status", "payload_sha256",
                           "bytes", "attempts", "error", "tier", "provider")} |
                         {"league": league, "date": requested_date,
                          "count": len(payload.get("events") or [])})
            events.extend(parse_espn_scoreboard(payload, league=league,
                                                requested_date=requested_date,
                                                provenance=provenance))
    # A repeated date/league request is not allowed to create duplicate rows.
    unique = {}
    for row in events:
        unique[row["event_id"]] = row
    return {"events": [unique[k] for k in sorted(unique)], "feeds": feeds,
            "pages": pages, "errors": errors}


def collect_nws_forecasts(*, fetcher=fetch_json,
                          cities: Iterable[tuple[str, float, float]] = DEFAULT_CITIES) -> dict:
    """Best-effort NWS point -> forecast collection with exact provenance."""
    _ensure_demo_policy()
    rows: list[dict] = []
    feeds: list[dict] = []
    pages: list[dict] = []
    errors: list[dict] = []
    for city, lat, lon in cities:
        point_url = f"{NWS_BASE}/points/{float(lat):.4f},{float(lon):.4f}"
        try:
            point, point_prov = _collector_fetch(fetcher, point_url)
        except Exception as exc:
            point, point_prov = None, _failure_provenance(point_url, exc)
        if not isinstance(point, dict):
            errors.append({"source": "nws", "city": city, "url": point_url,
                           "error": point_prov.get("error") or "invalid point payload"})
            continue
        feeds.append({"kind": "nws_point", "city": city, "url": point_url,
                      "payload": point, "provenance": point_prov})
        forecast_url = (point.get("properties") or {}).get("forecast")
        if not forecast_url:
            errors.append({"source": "nws", "city": city, "url": point_url,
                           "error": "point payload has no forecast URL"})
            continue
        try:
            forecast_url = validate_source_url(forecast_url)
            forecast, forecast_prov = _collector_fetch(fetcher, forecast_url)
        except Exception as exc:
            forecast, forecast_prov = None, _failure_provenance(str(forecast_url), exc)
        if not isinstance(forecast, dict):
            errors.append({"source": "nws", "city": city, "url": str(forecast_url),
                           "error": forecast_prov.get("error") or "invalid forecast payload"})
            continue
        feeds.append({"kind": "nws_forecast", "city": city, "url": forecast_url,
                      "payload": forecast, "provenance": forecast_prov})
        pages.append({k: forecast_prov.get(k) for k in
                      ("source_url", "retrieved_at", "http_status", "payload_sha256",
                       "bytes", "attempts", "error", "tier", "provider")} |
                     {"city": city, "kind": "forecast"})
        periods = ((forecast.get("properties") or {}).get("periods") or [])
        for period in periods:
            if not isinstance(period, dict):
                continue
            precipitation = period.get("probabilityOfPrecipitation") or {}
            row = {
                "city": city, "latitude": float(lat), "longitude": float(lon),
                "period_name": period.get("name"), "start_time": period.get("startTime"),
                "end_time": period.get("endTime"),
                "temperature": _number(period.get("temperature")),
                "temperature_unit": period.get("temperatureUnit"),
                "precipitation_probability": _number(precipitation.get("value"), lo=0, hi=100),
                "short_forecast": period.get("shortForecast"),
                "detailed_forecast": period.get("detailedForecast"),
                "wind_speed": period.get("windSpeed"), "wind_direction": period.get("windDirection"),
                "source": "US National Weather Service", "verified_source": True,
            }
            row.update(_provenance_fields(forecast_prov))
            rows.append(row)
    unique = {}
    for row in rows:
        unique[(row["city"], row["start_time"], row["period_name"])] = row
    return {"forecasts": [unique[k] for k in sorted(unique, key=lambda x: tuple(str(v) for v in x))],
            "feeds": feeds, "pages": pages, "errors": errors}


def _jsonl_bytes(rows: Iterable[dict]) -> bytes:
    return b"".join(_canonical_bytes(row) + b"\n" for row in rows)


def _gzip_bytes(payload: bytes) -> bytes:
    output = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as handle:
        handle.write(payload)
    return output.getvalue()


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    validate_windows_safe(path.name)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".",
                                         suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def _write_json(path: Path, value: Any) -> None:
    _atomic_write(path, (json.dumps(value, indent=2, sort_keys=True, default=str) + "\n").encode())


def read_jsonl_gz(path: str | Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


class CaptureStore:
    """Durable, content-addressed raw + normalized capture artifacts."""

    def __init__(self, root: str | Path, *, run_id: str | None = None,
                 generated_at: datetime | None = None):
        self.root = Path(root)
        self.generated_at = generated_at or datetime.now(timezone.utc)
        self.run_id = run_id or self.generated_at.strftime("%Y%m%dT%H%M%SZ")
        validate_windows_safe(self.run_id)

    def write_run(self, *, kalshi: dict, espn: dict, weather: dict | None = None) -> dict:
        weather = weather or {"forecasts": [], "feeds": [], "pages": [], "errors": []}
        raw_records = list(kalshi.get("raw_pages") or []) + list(espn.get("feeds") or []) + list(weather.get("feeds") or [])
        raw_payload = _jsonl_bytes(raw_records)
        market_payload = _jsonl_bytes(kalshi.get("markets") or [])
        event_payload = _jsonl_bytes(espn.get("events") or [])
        weather_payload = _jsonl_bytes(weather.get("forecasts") or [])
        artifacts = {
            "raw": f"raw/capture_{self.run_id}.jsonl.gz",
            "markets": f"markets/markets_{self.run_id}.jsonl.gz",
            "events": f"events/events_{self.run_id}.jsonl.gz",
            "weather": f"weather/weather_{self.run_id}.jsonl.gz",
        }
        _atomic_write(self.root / artifacts["raw"], _gzip_bytes(raw_payload))
        _atomic_write(self.root / artifacts["markets"], _gzip_bytes(market_payload))
        _atomic_write(self.root / artifacts["events"], _gzip_bytes(event_payload))
        _atomic_write(self.root / artifacts["weather"], _gzip_bytes(weather_payload))
        source_pages = list(kalshi.get("pages") or []) + list(espn.get("pages") or []) + list(weather.get("pages") or [])
        errors = list(kalshi.get("errors") or []) + list(espn.get("errors") or []) + list(weather.get("errors") or [])
        categories = Counter(row.get("category_group") or row.get("category") or "Other"
                             for row in kalshi.get("markets") or [])
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "session": SESSION,
            "run_id": self.run_id,
            "generated_at": _iso_now(self.generated_at),
            "demo_only": True,
            "credentials_used": False,
            "order_placement": "disabled",
            "kalshi_complete": kalshi.get("complete", False),
            "kalshi_statuses": kalshi.get("statuses", []),
            "counts": {
                "markets": len(kalshi.get("markets") or []),
                "usable_markets": sum(bool(row.get("usable_yes_price")) for row in kalshi.get("markets") or []),
                "settled_markets": sum(row.get("result") in ("yes", "no") for row in kalshi.get("markets") or []),
                "espn_events": len(espn.get("events") or []),
                "espn_final_events": sum(row.get("status") == "final" for row in espn.get("events") or []),
                "weather_periods": len(weather.get("forecasts") or []),
                "source_pages": len(source_pages),
                "errors": len(errors),
                "duplicate_markets": kalshi.get("duplicate_count", 0),
            },
            "categories": dict(sorted(categories.items())),
            "artifacts": artifacts,
            "artifact_sha256": {
                "raw_uncompressed": _sha256(raw_payload),
                "markets_uncompressed": _sha256(market_payload),
                "events_uncompressed": _sha256(event_payload),
                "weather_uncompressed": _sha256(weather_payload),
            },
            "sources": source_pages,
            "errors": errors,
            "limitations": [
                "ESPN rows are Tier B and verified_final=false; they never satisfy official provenance gates.",
                "Raw response hashes identify exact payloads; re-fetch freshness may differ on the next run.",
                "Public capture does not authenticate a demo account and does not inspect balances or orders.",
            ],
        }
        _write_json(self.root / "manifests" / f"manifest_{self.run_id}.json", manifest)
        _write_json(self.root / "latest_manifest.json", manifest)
        index_path = self.root / "index.json"
        try:
            index = json.loads(index_path.read_text()) if index_path.exists() else {"runs": []}
        except (OSError, json.JSONDecodeError):
            index = {"runs": []}
        runs = [r for r in index.get("runs", []) if r.get("run_id") != self.run_id]
        runs.append({"run_id": self.run_id, "generated_at": manifest["generated_at"],
                     "counts": manifest["counts"], "artifacts": artifacts})
        runs.sort(key=lambda r: (r.get("generated_at") or "", r.get("run_id") or ""))
        _write_json(index_path, {"schema_version": SCHEMA_VERSION, "session": SESSION, "runs": runs})
        readme = self.root / "README.md"
        if not readme.exists():
            _atomic_write(readme, (f"""# Kalshi 4.0 capture pack — {SESSION}

Public GET only; no credentials and no order path. Each run writes compressed
raw payloads, normalized market/event/weather JSONL, and a hashed manifest.
ESPN is Tier B, not an official-final source. See the latest manifest and
analysis report for freshness, errors, and exploratory-simulation limits.
""").encode())
        return manifest


def capture(*, output_dir: str | Path = DEFAULT_OUTPUT_DIR,
            dates: Iterable[str] | None = None, leagues: Iterable[str] = tuple(ESPN_LEAGUES),
            statuses: Iterable[str] = ("open", "settled"), max_pages: int = 50,
            limit: int = 100, include_weather: bool = True, fetcher=fetch_json,
            run_id: str | None = None, generated_at: datetime | None = None) -> dict:
    """Run one capture and return its sanitized manifest."""
    _ensure_demo_policy()
    generated_at = generated_at or datetime.now(timezone.utc)
    kalshi = collect_kalshi_markets(fetcher=fetcher, statuses=statuses,
                                    max_pages=max_pages, limit=limit)
    espn = collect_espn_scoreboards(fetcher=fetcher, dates=dates, leagues=leagues)
    weather = collect_nws_forecasts(fetcher=fetcher) if include_weather else None
    # The run id includes a content digest so identical-second captures cannot
    # silently overwrite a different raw payload.
    digest_input = _canonical_bytes({
        "k": [p.get("payload_sha256") for p in kalshi.get("pages", [])],
        "e": [p.get("payload_sha256") for p in espn.get("pages", [])],
        "w": [p.get("payload_sha256") for p in (weather or {}).get("pages", [])],
    })
    if run_id is None:
        run_id = generated_at.strftime("%Y%m%dT%H%M%SZ") + "-" + _sha256(digest_input)[:10]
    store = CaptureStore(output_dir, run_id=run_id, generated_at=generated_at)
    return store.write_run(kalshi=kalshi, espn=espn, weather=weather)


def _load_manifest(root: Path) -> dict:
    path = root / "latest_manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"no capture manifest at {path}; run capture first")
    return json.loads(path.read_text())


def _rows_for_artifact(root: Path, manifest: dict, key: str) -> list[dict]:
    relative = (manifest.get("artifacts") or {}).get(key)
    if not relative:
        return []
    path = root / relative
    return read_jsonl_gz(path) if path.exists() else []


def _category_summary(markets: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in markets:
        grouped[row.get("category_group") or row.get("category") or "Other"].append(row)
    result = []
    for category in sorted(grouped):
        rows = grouped[category]
        mids = [float(r["yes_mid"]) for r in rows if r.get("yes_mid") is not None]
        spreads = [float(r["yes_ask"]) - float(r["yes_bid"]) for r in rows
                   if r.get("usable_yes_price") and r.get("yes_bid") is not None and r.get("yes_ask") is not None]
        result.append({
            "category": category,
            "markets": len(rows),
            "usable_quotes": len(mids),
            "settled": sum(r.get("result") in ("yes", "no") for r in rows),
            "mean_yes_mid": round(sum(mids) / len(mids), 5) if mids else None,
            "median_yes_mid": round(sorted(mids)[len(mids) // 2], 5) if mids else None,
            "mean_spread": round(sum(spreads) / len(spreads), 5) if spreads else None,
            "open_interest": round(sum(float(r.get("open_interest") or 0) for r in rows), 2),
            "volume": round(sum(float(r.get("volume") or 0) for r in rows), 2),
        })
    return result


def _event_index(markets: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in markets:
        if row.get("event_ticker"):
            grouped[row["event_ticker"]].append(row)
    result = []
    for event_ticker in sorted(grouped):
        rows = grouped[event_ticker]
        result.append({
            "event_ticker": event_ticker,
            "event_date": next((r.get("event_date") for r in rows if r.get("event_date")), None),
            "categories": sorted({r.get("category_group") or r.get("category") or "Other" for r in rows}),
            "markets": len(rows),
            "usable_legs": sum(bool(r.get("usable_yes_price")) for r in rows),
            "settled_legs": sum(r.get("result") in ("yes", "no") for r in rows),
            "tickers": sorted(r["ticker"] for r in rows),
        })
    return result


def _ticker_parts(event_ticker: str) -> tuple[str, str] | None:
    """Return (event_date, team-block) for a standard Kalshi game event."""
    match = re.match(r"^[A-Z0-9]+-(\d{2}[A-Z]{3}\d{2})([A-Z0-9]+)$", event_ticker.upper())
    if not match:
        return None
    date_text, block = match.groups()
    parsed = _event_date_from_ticker(date_text)
    return (parsed, block) if parsed else None


def exploratory_game_simulations(*, events: list[dict], markets: list[dict],
                                 n_sims: int = 4000, seed: int = 19113031,
                                 max_events: int = 100) -> tuple[list[dict], dict]:
    """Run non-emitting margin MC only on exact, fully sourced matches.

    The model is intentionally narrow: ESPN season average points are the
    expected scores and the legacy league margin SD is an explicit assumption.
    It is not the canonical full-game player-rotation model and is never used
    for order decisions or ROI promotion.
    """
    by_event: dict[str, list[dict]] = defaultdict(list)
    for row in markets:
        if row.get("event_ticker"):
            by_event[row["event_ticker"]].append(row)
    simulations: list[dict] = []
    reasons = Counter()
    for event in sorted(events, key=lambda e: e.get("event_id") or ""):
        if event.get("status") != "scheduled":
            reasons["event_not_scheduled"] += 1
            continue
        league = event.get("league")
        if league not in ESPN_LEAGUES:
            reasons["unsupported_league"] += 1
            continue
        home_avg = _number(event.get("home_avg_points"))
        away_avg = _number(event.get("away_avg_points"))
        if home_avg is None or away_avg is None or home_avg <= 0 or away_avg <= 0:
            reasons["missing_scoring_average"] += 1
            continue
        home_abbr = str(event.get("home_abbr") or "").upper()
        away_abbr = str(event.get("away_abbr") or "").upper()
        if not home_abbr or not away_abbr:
            reasons["missing_team_code"] += 1
            continue
        candidates = []
        for event_ticker, rows in by_event.items():
            parts = _ticker_parts(event_ticker)
            if not parts:
                continue
            event_date, block = parts
            if event_date != event.get("scoreboard_date"):
                continue
            if block not in (away_abbr + home_abbr, home_abbr + away_abbr):
                continue
            if not any(CATEGORY_TO_LEAGUE.get(r.get("category")) == league for r in rows):
                continue
            candidates.append((event_ticker, rows))
        if len(candidates) != 1:
            reasons["no_unique_exact_market_match" if not candidates else "ambiguous_market_match"] += 1
            continue
        event_ticker, rows = candidates[0]
        home_rows = [r for r in rows if str(r.get("side_team") or "").upper() == home_abbr]
        away_rows = [r for r in rows if str(r.get("side_team") or "").upper() == away_abbr]
        if len(home_rows) != 1 or len(away_rows) != 1:
            reasons["missing_complementary_leg"] += 1
            continue
        home_market, away_market = home_rows[0], away_rows[0]
        if not home_market.get("usable_yes_price") or not away_market.get("usable_yes_price"):
            reasons["unusable_market_quote"] += 1
            continue
        home_mid = float(home_market["yes_mid"])
        away_mid = float(away_market["yes_mid"])
        consistency = abs(home_mid - (1 - away_mid))
        if consistency > 0.20:
            reasons["inconsistent_complementary_quotes"] += 1
            continue
        margin_key = LEAGUE_TO_MARGIN[league]
        margin_sd = float(MARGIN_SD.get(margin_key, 12.0))
        expected_margin = home_avg - away_avg
        rng = random.Random(seed + int(_sha256(event["event_id"].encode())[:8], 16))
        wins = ties = 0
        for _ in range(max(1, int(n_sims))):
            margin = rng.gauss(expected_margin, margin_sd)
            if margin > 0:
                wins += 1
            elif margin == 0:
                ties += 1
        n = max(1, int(n_sims))
        simulated = (wins + 0.5 * ties) / n
        analytic = norm_cdf(expected_margin / margin_sd)
        market_probability = (home_mid + (1 - away_mid)) / 2
        simulations.append({
            "event_id": event["event_id"], "league": league,
            "scoreboard_date": event.get("scoreboard_date"),
            "home_team": event.get("home_team"), "away_team": event.get("away_team"),
            "home_abbr": home_abbr, "away_abbr": away_abbr,
            "kalshi_event_ticker": event_ticker,
            "home_market_ticker": home_market["ticker"], "away_market_ticker": away_market["ticker"],
            "expected_home_points_espn_avg": home_avg, "expected_away_points_espn_avg": away_avg,
            "expected_margin": expected_margin, "margin_sd_assumption": margin_sd,
            "n_sims": n, "seed": seed,
            "simulated_home_win": round(simulated, 6),
            "analytic_home_win": round(analytic, 6),
            "mc_stderr": round(math.sqrt(max(simulated * (1 - simulated), 0) / n), 6),
            "market_home_prob_complement_avg": round(market_probability, 6),
            "home_market_mid": home_mid, "away_market_mid": away_mid,
            "complement_consistency_abs_diff": round(consistency, 6),
            "model_minus_market": round(simulated - market_probability, 6),
            "source_tiers": ["ESPN Tier B", "Kalshi DEMO A"],
            "assumptions": "independent normal margin; legacy MARGIN_SD; no home-court/injury adjustment",
            "eligible_for_trading": False,
            "strategy_id": "EXPLORATORY-NOT-REGISTERED",
        })
        if len(simulations) >= max(1, int(max_events)):
            break
    summary = {
        "n": len(simulations),
        "n_sims_per_event": int(n_sims),
        "eligible_for_trading": 0,
        "mean_abs_model_minus_market": (round(sum(abs(r["model_minus_market"]) for r in simulations) / len(simulations), 6)
                                         if simulations else None),
        "mean_abs_simulated_minus_analytic": (round(sum(abs(r["simulated_home_win"] - r["analytic_home_win"]) for r in simulations) / len(simulations), 6)
                                               if simulations else None),
        "skip_reasons": dict(sorted(reasons.items())),
        "warning": "Exploratory Tier-B baseline only; not a validated strategy, full-game player model, or ROI estimate.",
    }
    return simulations, summary


def analyze_capture(*, output_dir: str | Path = DEFAULT_OUTPUT_DIR,
                    n_sims: int = 4000, seed: int = 19113031,
                    max_simulation_events: int = 100) -> dict:
    root = Path(output_dir)
    manifest = _load_manifest(root)
    markets = _rows_for_artifact(root, manifest, "markets")
    events = _rows_for_artifact(root, manifest, "events")
    weather = _rows_for_artifact(root, manifest, "weather")
    simulations, simulation_summary = exploratory_game_simulations(
        events=events, markets=markets, n_sims=n_sims, seed=seed,
        max_events=max_simulation_events)
    categories = _category_summary(markets)
    event_index = _event_index(markets)
    status_counts = Counter(row.get("status") or "unknown" for row in events)
    weather_periods = len(weather)
    payload = {
        "schema_version": SCHEMA_VERSION,
        "session": SESSION,
        "generated_at": _iso_now(),
        "run_id": manifest.get("run_id"),
        "source_manifest": manifest,
        "counts": {
            "markets": len(markets), "events": len(events),
            "event_index": len(event_index), "weather_periods": weather_periods,
            "simulations": len(simulations),
            "errors": len(manifest.get("errors") or []),
        },
        "categories": categories,
        "event_status_counts": dict(sorted(status_counts.items())),
        "events": events,
        "event_index": event_index,
        "weather": weather,
        "simulations": simulations,
        "simulation_summary": simulation_summary,
        "limitations": list(manifest.get("limitations") or []) + [
            "No settlement outcome is inferred from an ESPN Tier-B final.",
            "Open/closed books with zero or one-sided quotes are not assigned a fictitious mid.",
            "Culture, politics, mentions, weather, and other categories are captured from demo markets; independent news verification is not yet implemented.",
            "Exploratory simulations are not registered strategies and must not be used for real or demo orders without a new preregistration and out-of-sample validation.",
        ],
    }
    return payload


def render_report(payload: dict) -> str:
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 capture pack (1191d303)",
        "",
        f"_Run `{payload.get('run_id')}` · generated {payload.get('generated_at')} · session `{SESSION}`._",
        "",
        "## Safety and provenance",
        "",
        "- Public GET only: Kalshi **DEMO read** markets plus ESPN scoreboards and NWS forecasts. No credentials, account balance, order, or real-money path is used.",
        "- Raw payloads and normalized rows are content-hashed in `data/kalshi40_1191d303/`; source URLs and retrieval timestamps are in each manifest.",
        "- ESPN is **Tier B**, never an official-final/provenance-gate substitute. Zero/one-sided books have no invented mid.",
        "- The game-margin Monte Carlo below is exploratory and non-emitting; it is not a registered strategy or an ROI result.",
        "",
        "## Capture inventory",
        "",
        f"- Markets: **{payload['counts']['markets']}**; indexed events: **{payload['counts']['event_index']}**; ESPN events: **{payload['counts']['events']}**; NWS periods: **{payload['counts']['weather_periods']}**.",
        f"- Source errors: **{payload['counts']['errors']}** (see manifest; failed feeds remain visible).",
        f"- Kalshi pagination complete: **{str(payload['source_manifest'].get('kalshi_complete', False)).lower()}**; "
        "if false, this is a bounded snapshot (page cap, cursor loop, or source error), not the full market universe.",
        "",
        "| Category group | Markets | Usable quotes | Settled | Mean YES mid | Mean spread |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in payload["categories"]:
        lines.append(f"| {row['category']} | {row['markets']} | {row['usable_quotes']} | {row['settled']} | "
                     f"{row['mean_yes_mid'] if row['mean_yes_mid'] is not None else '—'} | "
                     f"{row['mean_spread'] if row['mean_spread'] is not None else '—'} |")
    lines += ["", "## ESPN event states", "",
              f"Status counts: `{json.dumps(payload['event_status_counts'], sort_keys=True)}`.", "",
              "| League | Date | Status | Matchup | Venue | Source |", "|---|---|---|---|---|---|"]
    for event in payload["events"][:40]:
        lines.append(f"| {event.get('league')} | {event.get('scoreboard_date')} | {event.get('status')} | "
                     f"{event.get('away_team')} @ {event.get('home_team')} | {event.get('venue') or '—'} | Tier B |")
    if len(payload["events"]) > 40:
        lines.append(f"| … | … | … | {len(payload['events']) - 40} additional events in JSONL | … | … |")
    lines += ["", "## Exploratory game-margin Monte Carlo (not a strategy)", "",
              f"**{payload['simulation_summary']['n']}** exact matches; **0** eligible for trading. "
              f"Mean |model−market|: `{payload['simulation_summary']['mean_abs_model_minus_market']}`; "
              f"mean |MC−analytic|: `{payload['simulation_summary']['mean_abs_simulated_minus_analytic']}`.", "",
              payload["simulation_summary"]["warning"], "",
              "| Event | ESPN avg home/away | Margin SD assumption | Simulated home win | Market complement avg | MC stderr |",
              "|---|---:|---:|---:|---:|---:|"]
    for row in payload["simulations"][:30]:
        lines.append(f"| {row['away_abbr']} @ {row['home_abbr']} ({row['scoreboard_date']}) | "
                     f"{row['expected_home_points_espn_avg']:.1f}/{row['expected_away_points_espn_avg']:.1f} | "
                     f"{row['margin_sd_assumption']:.1f} | {row['simulated_home_win']:.4f} | "
                     f"{row['market_home_prob_complement_avg']:.4f} | {row['mc_stderr']:.4f} |")
    if not payload["simulations"]:
        lines.append("| — | — | — | — | — | — |")
    lines += ["", "Skip reasons: `" + json.dumps(payload["simulation_summary"]["skip_reasons"], sort_keys=True) + "`.", "",
              "## Suggestions & improvements / rejected opportunities", "",
              "- Preserve every failed source response and every unmatched event; do not silently fill missing quotes or team codes.",
              "- Next validation increment: join verified Kalshi settlements to these frozen snapshots, then run out-of-sample gate-count and fee-adjusted ROI tests. No threshold is changed here.",
              "- Independent news/culture/political event verification remains a flagged limitation; market titles alone are not news evidence.",
              "", "## Flagged for review", "",
              "- Legacy `MARGIN_SD` values and independent-normal margins are assumptions, not fitted parameters.",
              "- Exact team-code matching intentionally skips aliases and UTC/local-date mismatches rather than guessing.",
              "- Public capture is not an authenticated demo-account reconciliation; canonical order/fill reconciliation remains separate.",
              "", f"_Machine-readable payload: `{Path(payload.get('run_id') or '') and 'data/kalshi40_1191d303/analysis.json'}`._", ""]
    return "\n".join(lines)


def write_analysis(payload: dict, *, output_dir: str | Path = DEFAULT_OUTPUT_DIR,
                   report_path: str | Path | None = None) -> dict:
    root = Path(output_dir)
    _write_json(root / "analysis.json", payload)
    destination = Path(report_path) if report_path is not None else root / "report.md"
    _atomic_write(destination, render_report(payload).encode("utf-8"))
    return {"analysis_json": str(root / "analysis.json"), "report": str(destination)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("capture", "analyze", "all"), default="all")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--report", default=str(DEFAULT_REPORT))
    parser.add_argument("--dates", help="comma-separated ISO dates or YYYYMMDD; default yesterday/today/tomorrow UTC")
    parser.add_argument("--leagues", default=",".join(ESPN_LEAGUES))
    parser.add_argument("--statuses", default="open,settled")
    parser.add_argument("--max-pages", type=int, default=int(os.environ.get("SH_KALSHI_MAX_PAGES", "50")))
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--skip-weather", action="store_true")
    parser.add_argument("--n-sims", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=19113031)
    parser.add_argument("--max-simulation-events", type=int, default=100)
    args = parser.parse_args(argv)
    dates = args.dates.split(",") if args.dates else None
    leagues = [x.strip() for x in args.leagues.split(",") if x.strip()]
    statuses = [x.strip() for x in args.statuses.split(",") if x.strip()]
    try:
        if args.mode in ("capture", "all"):
            manifest = capture(output_dir=args.output_dir, dates=dates, leagues=leagues,
                               statuses=statuses, max_pages=args.max_pages, limit=args.limit,
                               include_weather=not args.skip_weather)
            print(json.dumps({"capture": manifest["run_id"], "counts": manifest["counts"],
                              "kalshi_complete": manifest["kalshi_complete"]}, sort_keys=True))
        if args.mode in ("analyze", "all"):
            payload = analyze_capture(output_dir=args.output_dir, n_sims=args.n_sims,
                                      seed=args.seed, max_simulation_events=args.max_simulation_events)
            paths = write_analysis(payload, output_dir=args.output_dir, report_path=args.report)
            print(json.dumps({"analysis": payload["counts"], "paths": paths}, sort_keys=True))
        return 0
    except (ValueError, OSError, FileNotFoundError) as exc:
        print(json.dumps({"error": _error_text(exc), "mode": args.mode}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
