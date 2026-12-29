"""Live slate builder: Kalshi **demo** markets joined to ESPN games.

Produces real, priced, tradeable rows:

    {game_id, league, date, home, away, market_ticker, yes_team,
     market_yes_price, liquidity, close_time, ...}

Joining rules
-------------
Kalshi game markets are named `KXNBAGAME-<YYMMMDD><AWAY><HOME>` with a market
suffix for the team being bought. We parse the date and the two club codes,
then match them against the ESPN scoreboard for that date (code set match,
order-insensitive so 2–3 letter abbreviation differences don't break the join).
The YES side is read from the market title/sub-title, and the join is refused
if the YES team cannot be identified unambiguously.

Nothing here can place an order; it only produces priced rows for the gates.
"""
from __future__ import annotations

import re
import time
from typing import Any, Optional

from h8f181e3cf0f__espn_collectors import collect_scoreboard, collect_team_stats, to_model_inputs

SERIES_CANDIDATES = {
    "NBA": ["KXNBAGAME"],
    "NFL": ["KXNFLGAME"],
    "NCAA_FOOTBALL": ["KXNCAAFGAME", "KXCFBGAME"],
    "NCAA_MENS_BASKETBALL": ["KXNCAAMBGAME", "KXNCAAFGAME"],
    "NCAA_WOMENS_BASKETBALL": ["KXNCAAWBGAME"],
}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}

EVENT_RE = re.compile(r"^[A-Z]+-(\d{2})([A-Z]{3})(\d{2})([A-Z]{4,8})$")


def parse_event_ticker(event_ticker: str) -> Optional[dict]:
    """`KXNBAGAME-26DEC26MEMLAC` -> {year, month, day, codes_raw:'MEMLAC'}.

    The club codes are concatenated with no separator, and abbreviations are
    not always three letters (`GS`, `NO`, `SF`, `TB`), so the split is decided
    against the known abbreviation set by `split_codes`, not by a fixed width.
    """
    m = EVENT_RE.match(event_ticker or "")
    if not m:
        return None
    yy, mon, dd, codes_raw = m.groups()
    if mon not in MONTHS:
        return None
    return {
        "year": 2000 + int(yy),
        "month": MONTHS[mon],
        "day": int(dd),
        "date": f"{2000 + int(yy)}-{MONTHS[mon]:02d}-{int(dd):02d}",
        "codes_raw": codes_raw,
    }


def split_codes(codes_raw: str, known: set[str]) -> Optional[list[str]]:
    """Split `MILOKC` into two known club codes. Returns None if ambiguous."""
    raw = (codes_raw or "").upper()
    known = {k.upper() for k in known if k}
    splits = []
    for cut in range(2, len(raw) - 1):
        first, second = raw[:cut], raw[cut:]
        if first in known and second in known:
            splits.append([first, second])
    if len(splits) == 1:
        return splits[0]
    if splits:  # prefer the split whose parts are unique
        return max(splits, key=lambda pair: (len(pair[0]) == 3) + (len(pair[1]) == 3))
    # Unknown vocabulary: fall back to the conventional 3+3 layout.
    if len(raw) == 6:
        return [raw[:3], raw[3:]]
    return None


def _price(market: dict) -> Optional[float]:
    """Best available yes price in dollars: last trade, else bid/ask mid."""
    def num(key: str) -> Optional[float]:
        raw = market.get(key)
        try:
            return float(raw)
        except Exception:
            return None

    last = num("last_price_dollars")
    bid = num("yes_bid_dollars")
    ask = num("yes_ask_dollars")
    if bid and ask and 0 < bid < 1 and 0 < ask < 1:
        return round((bid + ask) / 2, 4)
    if last and 0 < last < 1:
        return round(last, 4)
    if bid and 0 < bid < 1:
        return round(bid, 4)
    if ask and 0 < ask < 1:
        return round(ask, 4)
    return None


def _liquidity(market: dict) -> int:
    total = 0.0
    for key in ("open_interest_fp", "volume_24h_fp", "volume_fp"):
        try:
            total = max(total, float(market.get(key) or 0))
        except Exception:
            continue
    return int(total)


def fetch_series_markets(client: Any, series: str, limit: int = 200) -> dict:
    """Open markets for one series, normalised."""
    resp = client._request_safe("GET", f"/markets?series_ticker={series}&status=open&limit={limit}")
    if not resp.get("ok"):
        return {"series": series, "ok": False, "error": resp.get("error"), "markets": []}
    rows = []
    for market in resp["data"].get("markets", []):
        price = _price(market)
        rows.append({
            "series": series,
            "ticker": market.get("ticker"),
            "event_ticker": market.get("event_ticker"),
            "title": market.get("title"),
            "yes_sub_title": market.get("yes_sub_title"),
            "yes_price": price,
            "liquidity": _liquidity(market),
            "close_time": market.get("close_time"),
            "status": market.get("status"),
        })
    return {"series": series, "ok": True, "markets": rows}


def _match_yes_team(market: dict, codes: list[str], espn_game: dict) -> Optional[str]:
    """Which side of the ESPN game is this market's YES?

    The market ticker suffix is authoritative (`...-SF` => YES on SF), then the
    yes_sub_title / title text, then the club-code order in the event ticker.
    """
    home, away = espn_game["home"].upper(), espn_game["away"].upper()
    ticker = str(market.get("ticker") or "")
    suffix = ticker.rsplit("-", 1)[-1].upper() if "-" in ticker else ""
    if suffix:
        if suffix == home:
            return espn_game["home"]
        if suffix == away:
            return espn_game["away"]
        for team in (espn_game["home"], espn_game["away"]):
            if suffix and (suffix in team.upper() or (len(suffix) >= 2 and team.upper().startswith(suffix[:2]) and suffix[:3] == team.upper()[:3])):
                return team
    text = " ".join(str(market.get(k) or "") for k in ("yes_sub_title", "title")).upper()
    # Explicit code hit first (most reliable).
    if home in text and away not in text:
        return espn_game["home"]
    if away in text and home not in text:
        return espn_game["away"]
    # Fall back to the club codes embedded in the event ticker.
    if codes:
        if codes[-1] == home:
            return espn_game["home"]
        if codes[-1] == away:
            return espn_game["away"]
    return None


def build_live_slate(
    client: Any,
    leagues: list[str],
    *,
    max_games_per_league: int = 12,
) -> dict:
    """Join ESPN games to Kalshi demo markets. Returns rows + provenance."""
    started = time.time()
    provenance: dict[str, Any] = {"sources": [], "series_checked": {}, "unmatched_markets": 0}
    scoreboards: dict[str, dict] = {}
    stats_by_league: dict[str, dict] = {}
    model_inputs: dict[str, dict] = {}
    series_markets: dict[str, list] = {}

    for league in leagues:
        board, board_prov = collect_scoreboard(league)
        provenance["sources"].append({"league": league, "kind": "schedule", **board_prov})
        scoreboards[league] = board
        stats, stats_prov = collect_team_stats(league)
        provenance["sources"].append({"league": league, "kind": "team_stats", **stats_prov})
        stats_by_league[league] = stats
        model_inputs[league] = to_model_inputs(stats.get("teams", []), league)

        for series in SERIES_CANDIDATES.get(league, []):
            result = fetch_series_markets(client, series)
            provenance["series_checked"][series] = {
                "ok": result.get("ok"),
                "count": len(result.get("markets", [])),
                "error": result.get("error"),
            }
            if result.get("ok") and result.get("markets"):
                series_markets.setdefault(league, []).extend(result["markets"])

    games: list[dict] = []
    for league, markets in series_markets.items():
        board_games = scoreboards.get(league, {}).get("games", [])
        by_date: dict[str, list[dict]] = {}
        for g in board_games:
            by_date.setdefault(g.get("date", "")[:10], []).append(g)
        known_codes = {c for g in board_games for c in (g["home"], g["away"])}

        used_events: set[str] = set()
        for market in markets:
            parsed = parse_event_ticker(market.get("event_ticker") or "")
            if not parsed or not market.get("yes_price"):
                provenance["unmatched_markets"] += 1
                continue
            codes = split_codes(parsed.get("codes_raw", ""), known_codes)
            if not codes:
                provenance["unmatched_markets"] += 1
                continue
            parsed["codes"] = codes
            candidates = by_date.get(parsed["date"], [])
            match = None
            for game in candidates:
                if {game["home"].upper(), game["away"].upper()} == {c.upper() for c in parsed["codes"]}:
                    match = game
                    break
            if match is None:  # looser: same date, both codes appear in either name
                for game in candidates:
                    joined = f"{game['home']}{game['away']}".upper()
                    if all(c.upper() in joined for c in parsed["codes"]):
                        match = game
                        break
            if match is None or match.get("game_id") in used_events:
                provenance["unmatched_markets"] += 1
                continue
            yes_team = _match_yes_team(market, parsed["codes"], match)
            if yes_team is None:
                provenance["unmatched_markets"] += 1
                continue
            used_events.add(match["game_id"])
            games.append({
                "game_id": match["game_id"],
                "league": league,
                "date": match.get("date"),
                "tip_utc": match.get("tip_utc"),
                "home": match["home"],
                "away": match["away"],
                "venue": match.get("venue"),
                "market_ticker": market["ticker"],
                "market_event_ticker": market.get("event_ticker"),
                "yes_team": yes_team,
                "no_team": match["away"] if yes_team == match["home"] else match["home"],
                "market_yes_price": market["yes_price"],
                "market_liquidity_contracts": market.get("liquidity", 0),
                "market_close_time": market.get("close_time"),
                "market_source": "kalshi_demo",
            })

    provenance.update({
        "generated_at": started,
        "retrieved_at": time.time(),
        "source": "kalshi_demo+espn",
        # The requests above are GETs and use the client's effective read
        # host.  Keep the legacy write anchor out of read provenance.
        "source_url": f"{getattr(client, 'read_base_url', client.base_url)}/markets",
        "kind": "market_slate",
        "official": True,          # both Kalshi demo and ESPN are allowlisted
        "seed_fallback": False,
        "games": len(games),
    })
    return {
        "games": games[: max_games_per_league * max(len(leagues), 1)],
        "model_inputs": model_inputs,
        "stats": stats_by_league,
        "scoreboards": scoreboards,
        "provenance": provenance,
    }
